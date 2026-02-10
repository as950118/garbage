#!/usr/bin/env python3
"""
SigNoz 기반 Connection Leak 조사 스크립트

- 로그 필터: severity_text in ['WARN'] body LIKE 'Connection leak detection triggered%'
  (옵션으로 service.name 추가 가능)
- 요청 형식: schemaVersion v1, formatOptions, stepInterval, having 등 일반 사용 형식
- 조회된 로그에서 trace_id 수집 후, 해당 trace 상세 조회 (선택)
- 스택트레이스(exception.stacktrace)에서 com.okestro 발생 위치 파싱 → 위치별 건수 출력
- 결과를 JSON/테이블로 출력

사용법:
  export SIGNOZ_URL="http://10.255.17.145:8080"
  export SIGNOZ_API_KEY="your-api-key"   # 선택 (Admin API Key)
  python signoz_connection_leak_investigation.py [--hours 24] [--fetch-traces] [--output result.json]
  # 서비스 미지정 시 전체 서비스(게이트웨이·모든 마이크로서비스) 기준 조회
  python signoz_connection_leak_investigation.py --service service-console-api   # 특정 서비스만 조회
  python signoz_connection_leak_investigation.py --package-prefix com.okestro    # 기본값, 우리 앱 위치만 집계
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone, timedelta
from typing import Any

try:
    import requests
except ImportError:
    print("Install: pip install requests", file=sys.stderr)
    sys.exit(1)

# 기본값 (사용자 제공 URL 기준)
DEFAULT_SIGNOZ_URL = "http://10.255.17.145:8080"
DEFAULT_SERVICE_NAME = "service-console-api"
# 실제 사용 요청 형식: AND 없이 공백 구분, "Connection leak detection triggered%"
LOG_FILTER_BASE = "severity_text in ['WARN'] body LIKE 'Connection leak detection triggered%'"
# service 이름 지정 시 앞에 추가 (옵션)
LOG_FILTER_WITH_SERVICE = "service.name in ['{service_name}'] " + LOG_FILTER_BASE
LOG_FILTER_EXPRESSION = LOG_FILTER_BASE  # 기본은 서비스 없음
LOG_FILTER_EXPRESSION_ALT = (
    "severity_text = 'WARN' AND "
    # "service.name = '{service_name}' AND "
    "body LIKE 'Connection leak detection triggered%'"
)
# UI Traces Explorer 와 동일하게 in ['...'] 사용 (= 만 쓰면 400 나는 경우 있음)
TRACE_FILTER_EXPRESSION = "trace_id in ['{trace_id}']"
# 스택트레이스에서 우리 앱 발생 위치로 인식할 패키지 접두사
APP_PACKAGE_PREFIX = "com.okestro"
# Java 스택 한 줄: "at com.okestro.xxx.ClassName.method(File.java:123)" (내부클래스 ClassName$Inner 포함)
_STACK_AT_RE = re.compile(
    r"\s*at\s+([a-zA-Z0-9_.$]+)\.([a-zA-Z0-9_<>$]+)\(([^:)]+)(?::(\d+))?\)"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="SigNoz에서 Connection leak 로그 조회 및 트레이스 연계 조사"
    )
    parser.add_argument(
        "--url",
        default=os.environ.get("SIGNOZ_URL", DEFAULT_SIGNOZ_URL),
        help="SigNoz base URL (default: env SIGNOZ_URL or %s)" % DEFAULT_SIGNOZ_URL,
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("SIGNOZ_API_KEY", "VymTO1BO0HkTbAvg05HJpokmjogegKRpwiQUzh7Ql2U="),
        help="SigNoz API Key (default: env SIGNOZ_API_KEY)",
    )
    parser.add_argument(
        "--service",
        default="",
        metavar="NAME",
        help="service.name 필터. 지정하지 않으면 전체 서비스(게이트웨이·모든 마이크로서비스) 기준 조회. 지정 시 해당 서비스만 조회. 예: --service service-console-api",
    )
    parser.add_argument(
        "--hours",
        type=float,
        default=24.0,
        help="Query time range in hours from now (default: 24)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Max number of log entries to fetch (default: 100)",
    )
    parser.add_argument(
        "--fetch-traces",
        action="store_true",
        help="Fetch trace details for each trace_id found in logs",
    )
    parser.add_argument(
        "--output",
        metavar="FILE",
        help="Write full result JSON to file",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print request/response summary",
    )
    parser.add_argument(
        "--dump-response",
        metavar="FILE",
        help="Save raw API response JSON to file (for debugging)",
    )
    parser.add_argument(
        "--filter-alt",
        action="store_true",
        help="Use alternative filter ( = instead of in [] )",
    )
    parser.add_argument(
        "--api-version",
        choices=("v4", "v5"),
        default="v5",
        help="SigNoz query_range API version (default: v5)",
    )
    parser.add_argument(
        "--package-prefix",
        default=APP_PACKAGE_PREFIX,
        help="Stack trace에서 발생 위치로 인식할 패키지 접두사 (default: com.okestro)",
    )
    return parser.parse_args()


def build_logs_payload(
    start_ms: int,
    end_ms: int,
    service_name: str,
    limit: int,
    use_alt_filter: bool = False,
    api_version: str = "v5",
) -> dict[str, Any]:
    # service_name 이 비어 있으면 service.name 조건 없이 조회 → 전체 서비스(게이트웨이 포함) 기준
    if use_alt_filter:
        expr = LOG_FILTER_EXPRESSION_ALT.format(service_name=service_name)
    elif service_name:
        expr = LOG_FILTER_WITH_SERVICE.format(service_name=service_name)
    else:
        expr = LOG_FILTER_BASE  # 전체 서비스

    # 실제 사용 요청 형식: schemaVersion, formatOptions, stepInterval, having
    common = {
        "schemaVersion": "v1",
        "start": start_ms,
        "end": end_ms,
        "variables": {},
        "formatOptions": {"formatTableResultForUI": False, "fillGaps": False},
    }
    spec = {
        "name": "A",
        "signal": "logs",
        "stepInterval": None,
        "disabled": False,
        "filter": {"expression": expr},
        "having": {"expression": ""},
    }

    if api_version == "v4":
        return {
            **common,
            "requestType": "raw",
            "compositeQuery": {
                "queryType": "builder",
                "builder": {
                    "queryData": [
                        {
                            "queryName": "A",
                            "dataSource": "logs",
                            "filter": {"expression": expr},
                            "orderBy": [
                                {"columnName": "timestamp", "order": "desc"},
                                {"columnName": "id", "order": "desc"},
                            ],
                            "limit": limit,
                            "offset": 0,
                        }
                    ]
                },
            },
        }

    # v5: 일반적으로 쓰는 형식
    spec["order"] = [
        {"key": {"name": "timestamp"}, "direction": "desc"},
        {"key": {"name": "id"}, "direction": "desc"},
    ]
    spec["offset"] = 0
    spec["limit"] = limit
    return {
        **common,
        "requestType": "raw",
        "compositeQuery": {
            "queries": [{"type": "builder_query", "spec": spec}],
        },
    }


def build_traces_payload(
    start_ms: int,
    end_ms: int,
    trace_id: str,
    limit: int = 50,
) -> dict[str, Any]:
    return {
        "schemaVersion": "v1",
        "start": start_ms,
        "end": end_ms,
        "requestType": "raw",
        "variables": {},
        "formatOptions": {"formatTableResultForUI": False, "fillGaps": False},
        "compositeQuery": {
            "queries": [
                {
                    "type": "builder_query",
                    "spec": {
                        "name": "A",
                        "signal": "traces",
                        "stepInterval": None,
                        "disabled": False,
                        "filter": {
                            "expression": TRACE_FILTER_EXPRESSION.format(
                                trace_id=trace_id
                            )
                        },
                        "having": {"expression": ""},
                        "selectFields": [
                            {"name": "serviceName"},
                            {"name": "name"},
                            {"name": "durationNano"},
                            {"name": "httpMethod"},
                            {"name": "responseStatusCode"},
                            {"name": "traceID"},
                            {"name": "spanID"},
                        ],
                        "order": [{"key": {"name": "timestamp"}, "direction": "desc"}],
                        "limit": limit,
                        "offset": 0,
                    },
                }
            ]
        },
    }


def _is_likely_log_entry(obj: Any) -> bool:
    """로그/스팬 엔트리로 보이는 dict인지 확인."""
    if not isinstance(obj, dict) or len(obj) == 0:
        return False
    # timestamp, body, attributes, trace_id 등 하나라도 있으면 로그로 간주 (다양한 필드명 대응)
    log_like_keys = (
        "timestamp", "body", "attributes", "trace_id", "traceId", "timestamp_nano",
        "message", "log", "time", "date", "spanId", "span_id", "resourceAttributes",
        "severity_text", "observedTimestamp",
    )
    return any(obj.get(k) is not None for k in log_like_keys)


def extract_log_list(response_json: dict[str, Any]) -> list[dict[str, Any]]:
    """SigNoz query_range raw 응답에서 로그 리스트 추출 (버전별 구조 대응)."""
    # 0) 동적 탐색: 응답 안의 모든 리스트 경로를 찾아서, 로그처럼 보이는 리스트면 사용
    for path, lst in _find_list_paths(response_json):
        if not isinstance(lst, list) or len(lst) == 0:
            continue
        first = lst[0]
        if isinstance(first, dict) and _is_likely_log_entry(first):
            return lst
        # data.results = [ { rows: [ { data: { trace_id, body, ... }, timestamp } ] } ] 형태 (SigNoz 실제 응답)
        if isinstance(first, dict):
            for key in ("rows", "list", "data", "logs"):
                inner = first.get(key)
                if isinstance(inner, list) and len(inner) > 0 and isinstance(inner[0], dict) and _is_likely_log_entry(inner[0]):
                    return inner
    # 1) 고정 경로 (SigNoz: data.data.results[0].rows)
    for path in (
        "data.data.results.0.rows",
        "data.A",
        "data.a",
        "data.result.0.list",
        "data.result.list",
        "result.0.list",
        "result",
        "data.result",
        "data.list",
        "list",
        "results.0.list",
        "results.0.data",
    ):
        cur = _get_by_path(response_json, path)
        if isinstance(cur, list):
            if len(cur) > 0 and isinstance(cur[0], dict):
                return cur
            if len(cur) == 0:
                return cur
    # 2) data 하위의 어떤 키든 리스트면 후보
    data = response_json.get("data") or response_json
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, list):
                if len(v) == 0:
                    return v
                if isinstance(v[0], dict) and _is_likely_log_entry(v[0]):
                    return v
    # 3) 최상위가 배열
    if isinstance(response_json, list):
        return response_json
    # 4) 재귀적으로 리스트 찾기 (한 단계만)
    for v in (response_json.values() if isinstance(response_json, dict) else []):
        if isinstance(v, list) and v and isinstance(v[0], dict) and _is_likely_log_entry(v[0]):
            return v
    return []


def extract_trace_list(response_json: dict[str, Any]) -> list[dict[str, Any]]:
    """트레이스 raw 응답에서 span 리스트 추출."""
    return extract_log_list(response_json)


def _find_list_paths(obj: Any, prefix: str = "", paths: list[tuple[str, list]] | None = None) -> list[tuple[str, list]]:
    """응답 전체를 재귀 탐색해 '리스트'가 나오는 모든 경로를 (path, list) 로 수집."""
    if paths is None:
        paths = []
    if isinstance(obj, list):
        paths.append((prefix or "root", obj))
        return paths
    if isinstance(obj, dict):
        for k, v in obj.items():
            seg = f"{prefix}.{k}" if prefix else k
            _find_list_paths(v, seg, paths)
    return paths


def _print_response_structure(obj: Any, prefix: str = "response", max_depth: int = 3) -> None:
    """응답 상위 구조만 출력 (0건일 때 디버깅용)."""
    if max_depth <= 0:
        return
    if isinstance(obj, dict):
        keys = list(obj.keys())[:15]
        print(f"\n[디버그] {prefix} keys: {keys}", file=sys.stderr)
        if "data" in obj and isinstance(obj["data"], dict):
            _print_response_structure(obj["data"], prefix + ".data", max_depth - 1)
        return
    if isinstance(obj, list):
        print(f"\n[디버그] {prefix} is list, len={len(obj)}", file=sys.stderr)
        if len(obj) > 0 and isinstance(obj[0], dict):
            print(f"[디버그] {prefix}[0] keys: {list(obj[0].keys())[:20]}", file=sys.stderr)
        return
    print(f"\n[디버그] {prefix} type={type(obj).__name__}", file=sys.stderr)


def _get_by_path(obj: Any, path: str):
    """path 예: 'data.A' 또는 'data.result.0.list' """
    cur = obj
    for seg in path.split("."):
        if cur is None:
            return None
        if seg.isdigit():
            idx = int(seg)
            cur = cur[idx] if isinstance(cur, list) and 0 <= idx < len(cur) else None
        else:
            cur = cur.get(seg) if isinstance(cur, dict) else None
    return cur


def get_stacktrace_from_entry(entry: dict[str, Any]) -> str | None:
    """로그 엔트리에서 exception.stacktrace 문자열 추출 (SigNoz: data.attributes_string)."""
    d = entry.get("data") or entry
    attrs = d.get("attributes_string") or d.get("attributes") or {}
    if isinstance(attrs, dict):
        return attrs.get("exception.stacktrace") or attrs.get("exception.stackTrace")
    return None


def parse_okestro_frames_from_stacktrace(
    stacktrace: str,
    package_prefix: str = APP_PACKAGE_PREFIX,
) -> list[dict[str, Any]]:
    """
    Java 스택트레이스 문자열에서 package_prefix(기본 com.okestro)로 시작하는 프레임만 파싱.
    반환: [ {"class": "full.ClassName", "method": "methodName", "file": "File.java", "line": 123, "frame": "at ..." }, ... ]
    """
    frames: list[dict[str, Any]] = []
    for line in (stacktrace or "").splitlines():
        line = line.strip()
        if not line.startswith("at "):
            continue
        m = _STACK_AT_RE.match(line)
        if not m:
            continue
        full_class, method, file_part, line_no = m.groups()
        if not full_class.startswith(package_prefix):
            continue
        frames.append({
            "class": full_class,
            "method": method,
            "file": file_part,
            "line": int(line_no) if line_no else None,
            "frame": line,
        })
    return frames


def get_root_app_location(entry: dict[str, Any], package_prefix: str = APP_PACKAGE_PREFIX) -> str | None:
    """
    로그 엔트리에서 스택트레이스를 파싱해, 우리 앱(package_prefix)의 **진입점** 위치 한 줄 반환.
    (스택 상단에서 처음 나오는 com.okestro 프레임 = 커넥션을 사용한 우리 코드)
    """
    raw = get_stacktrace_from_entry(entry)
    if not raw:
        return None
    frames = parse_okestro_frames_from_stacktrace(raw, package_prefix)
    if not frames:
        return None
    first = frames[0]
    return f"{first['class']}.{first['method']}({first['file']}:{first['line']})"


def get_trace_ids_from_logs(log_entries: list[dict[str, Any]]) -> list[str]:
    trace_ids: list[str] = []
    seen: set[str] = set()
    for entry in log_entries:
        if not isinstance(entry, dict):
            continue
        # SigNoz 실제 응답: row = { "data": { "trace_id", "body", ... }, "timestamp" }
        data = entry.get("data") or {}
        tid = (
            data.get("trace_id")
            or data.get("traceId")
            or entry.get("trace_id")
            or entry.get("traceId")
            or (entry.get("attributes") or {}).get("trace_id")
            or (entry.get("attributes") or {}).get("traceId")
        )
        if tid and tid not in seen:
            seen.add(tid)
            trace_ids.append(tid)
    return trace_ids


def query_signoz(
    base_url: str,
    payload: dict[str, Any],
    api_key: str,
    verbose: bool,
    api_version: str = "v5",
) -> dict[str, Any]:
    url = base_url.rstrip("/") + f"/api/{api_version}/query_range"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["SIGNOZ-API-KEY"] = api_key
    if verbose:
        print("POST", url, "payload keys:", list(payload.keys()), file=sys.stderr)
    resp = requests.post(url, json=payload, headers=headers, timeout=60)
    if resp.status_code == 400:
        print(f"ERROR : {resp.content}")
    resp.raise_for_status()
    return resp.json()


def main() -> int:
    args = parse_args()
    end = datetime.now(timezone.utc)
    start = end - timedelta(hours=args.hours)
    start_ms = int(start.timestamp() * 1000)
    end_ms = int(end.timestamp() * 1000)

    # 1) Connection leak 로그 조회
    logs_payload = build_logs_payload(
        start_ms, end_ms, args.service, args.limit,
        use_alt_filter=args.filter_alt,
        api_version=args.api_version,
    )
    try:
        logs_response = query_signoz(
            args.url, logs_payload, args.api_key, args.verbose,
            api_version=args.api_version,
        )
    except requests.RequestException as e:
        print("Logs query failed:", e, file=sys.stderr)
        if hasattr(e, "response") and e.response is not None:
            try:
                print(e.response.text[:500], file=sys.stderr)
            except Exception:
                pass
        return 1

    if args.dump_response:
        with open(args.dump_response, "w", encoding="utf-8") as f:
            json.dump(logs_response, f, ensure_ascii=False, indent=2)
        print("Raw response saved to:", args.dump_response, file=sys.stderr)

    log_entries = extract_log_list(logs_response)

    # 0건이면 응답 자동 저장 + 응답 내 모든 리스트 경로 출력 (파싱 실패 원인 찾기)
    if len(log_entries) == 0:
        debug_file = "signoz_last_response.json"
        try:
            with open(debug_file, "w", encoding="utf-8") as f:
                json.dump(logs_response, f, ensure_ascii=False, indent=2)
            print(f"\n[디버그] 응답 전체 저장됨: {debug_file}", file=sys.stderr)
        except Exception as e:
            print(f"\n[디버그] 응답 저장 실패: {e}", file=sys.stderr)
        print("\n[디버그] 응답 내 '리스트'가 있는 경로들:", file=sys.stderr)
        for path, lst in _find_list_paths(logs_response):
            size = len(lst) if isinstance(lst, list) else 0
            sample = ""
            if size > 0 and isinstance(lst, list) and isinstance(lst[0], dict):
                sample = " [0] keys: " + str(list(lst[0].keys())[:15])
            print(f"  {path!r}  len={size}{sample}", file=sys.stderr)
        print("  → 위 경로 중 로그 배열이 있으면 스크립트가 자동 인식하도록 수정 가능", file=sys.stderr)
    trace_ids = get_trace_ids_from_logs(log_entries)

    # 스택트레이스에서 우리 앱(package_prefix) 발생 위치 추출 및 건수 집계
    package_prefix = args.package_prefix
    location_counts: Counter = Counter()
    log_location_pairs: list[tuple[dict, str | None]] = []
    for entry in log_entries:
        root_loc = get_root_app_location(entry, package_prefix)
        log_location_pairs.append((entry, root_loc))
        if root_loc:
            location_counts[root_loc] += 1

    # 결과 정리
    summary = {
        "time_range": {
            "start_utc": start.isoformat(),
            "end_utc": end.isoformat(),
            "start_ms": start_ms,
            "end_ms": end_ms,
        },
        "service": args.service,
        "connection_leak_log_count": len(log_entries),
        "unique_trace_ids": trace_ids,
        "log_entries": log_entries,
        "leak_location_counts": dict(location_counts.most_common()),
        "leak_locations_per_log": [
            {"trace_id": (e.get("data") or {}).get("trace_id"), "root_location": loc}
            for e, loc in log_location_pairs
        ],
    }

    # 2) 선택: trace 상세 조회
    if args.fetch_traces and trace_ids:
        summary["traces"] = {}
        for tid in trace_ids[:20]:  # 최대 20개 trace만
            trace_payload = build_traces_payload(start_ms, end_ms, tid)
            try:
                trace_resp = query_signoz(
                    args.url, trace_payload, args.api_key, args.verbose,
                    api_version=args.api_version,
                )
                summary["traces"][tid] = extract_trace_list(trace_resp)
            except requests.RequestException as e:
                summary["traces"][tid] = {"error": str(e)}

    # 출력
    print("=== Connection Leak 조사 요약 ===")
    print("기간(UTC):", summary["time_range"]["start_utc"], "~", summary["time_range"]["end_utc"])
    print("서비스:", summary["service"] or "(전체 서비스 · 게이트웨이 포함)")
    print("Connection leak 로그 건수:", summary["connection_leak_log_count"])
    print("발견된 trace_id 수:", len(summary["unique_trace_ids"]))
    if summary["unique_trace_ids"]:
        print("trace_id 목록:", ", ".join(summary["unique_trace_ids"][:10]))
        if len(summary["unique_trace_ids"]) > 10:
            print("  ... 외", len(summary["unique_trace_ids"]) - 10, "개")

    # 우리 앱(package_prefix) 스택트레이스 기반 발생 위치
    if location_counts:
        print(f"\n--- 우리 앱({package_prefix}) 발생 위치 (위치별 건수) ---")
        for loc, count in location_counts.most_common(20):
            print(f"  {count:5d}건  {loc}")
        if len(location_counts) > 20:
            print(f"  ... 외 {len(location_counts) - 20}개 위치")

    if log_entries:
        print("\n--- 최근 로그 샘플 (body / 발생 위치) ---")
        for i, (entry, root_loc) in enumerate(log_location_pairs[:5]):
            d = entry.get("data") or entry
            ts = entry.get("timestamp") or d.get("timestamp") or d.get("timestamp_nano")
            body = d.get("body", "") or entry.get("body", "")
            if isinstance(ts, (int, float)):
                try:
                    ts = datetime.fromtimestamp(ts / 1000.0 if ts > 1e12 else ts, tz=timezone.utc).isoformat()
                except Exception:
                    pass
            loc_str = root_loc or "(스택 없음)"
            print(f"  [{i+1}] {ts}")
            print(f"       위치: {loc_str}")
            print(f"       body: {str(body)[:100]}")

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print("\n전체 결과 저장:", args.output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
