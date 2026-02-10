#!/usr/bin/env python3
"""
result.json (SigNoz connection leak 조사 결과) 기반 발생 시점별 시각화.

사용법:
  pip install matplotlib  # 필요 시
  python docs/scripts/visualize_connection_leak_by_time.py result.json
  python docs/scripts/visualize_connection_leak_by_time.py result.json --bucket 10m --output leak_by_time.png
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
except ImportError:
    print("Install: pip install matplotlib", file=sys.stderr)
    sys.exit(1)


def parse_ts(entry: dict) -> datetime | None:
    """로그 엔트리에서 datetime 추출."""
    ts = entry.get("timestamp")
    if isinstance(ts, str):
        try:
            # ISO 형식 끝의 Z → +00:00
            s = ts.replace("Z", "+00:00")
            return datetime.fromisoformat(s)
        except Exception:
            pass
    d = entry.get("data") or {}
    ts_nano = d.get("timestamp")
    if isinstance(ts_nano, (int, float)):
        try:
            sec = ts_nano / 1e9 if ts_nano > 1e15 else ts_nano / 1000.0
            return datetime.fromtimestamp(sec, tz=timezone.utc)
        except Exception:
            pass
    return None


def service_name(entry: dict) -> str:
    """entry에서 service.name 추출."""
    d = entry.get("data") or {}
    res = d.get("resources_string") or {}
    return res.get("service.name") or res.get("serviceName") or "(unknown)"


def short_location(loc: str | None, max_len: int = 50) -> str:
    """발생 위치 문자열을 짧게 (클래스.메서드 위주)."""
    if not loc:
        return "(unknown)"
    # com.okestro.xxx.yyy.ClassName.method(File.java:123) → ClassName.method
    m = re.search(r"\.([A-Za-z0-9_$]+)\.([a-zA-Z0-9_<>$]+)\([^)]+\)$", loc)
    if m:
        return f"{m.group(1)}.{m.group(2)}"
    return loc[:max_len] + "..." if len(loc) > max_len else loc


def load_result(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def bucket_key(dt: datetime, bucket_minutes: int) -> datetime:
    """datetime을 bucket 경계로 내림 (UTC)."""
    from datetime import timedelta
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    delta = (dt - epoch).total_seconds()
    bucket_sec = bucket_minutes * 60
    return epoch + timedelta(seconds=(int(delta // bucket_sec) * bucket_sec))


def parse_bucket(s: str) -> int:
    """'10m', '1h', '1d' → 분."""
    s = s.strip().lower()
    if s.endswith("m"):
        return int(s[:-1]) if s[:-1] else 60
    if s.endswith("h"):
        return int(s[:-1] or 1) * 60
    if s.endswith("d"):
        return int(s[:-1] or 1) * 24 * 60
    return int(s)  # 분으로 간주


def main() -> int:
    parser = argparse.ArgumentParser(description="result.json 기반 Connection leak 발생 시점별 시각화")
    parser.add_argument("input", nargs="?", default="result.json", help="result.json 경로 (default: result.json)")
    parser.add_argument("--output", "-o", default="connection_leak_by_time.png", help="저장할 이미지 경로")
    parser.add_argument("--bucket", "-b", default="1h", help="시간 구간: 10m, 1h, 6h, 1d (default: 1h)")
    parser.add_argument("--by-service", action="store_true", help="서비스별 누적 막대 그래프 추가")
    parser.add_argument("--top-locations", type=int, default=0, metavar="N", help="상위 N개 발생 위치 시계열 라인 추가 (0=미사용)")
    parser.add_argument("--no-total", action="store_true", help="전체 시점별 막대 그래프 생략")
    args = parser.parse_args()

    data = load_result(args.input)
    log_entries = data.get("log_entries") or []
    locations_per_log = data.get("leak_locations_per_log") or []

    if not log_entries:
        print("log_entries가 비어 있습니다.", file=sys.stderr)
        return 1

    bucket_min = parse_bucket(args.bucket)
    # 시점별 건수
    time_counts: dict[datetime, int] = defaultdict(int)
    time_by_service: dict[datetime, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    time_by_location: dict[datetime, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    for i, entry in enumerate(log_entries):
        dt = parse_ts(entry)
        if not dt:
            continue
        bk = bucket_key(dt, bucket_min)
        time_counts[bk] += 1
        time_by_service[bk][service_name(entry)] += 1
        loc = (locations_per_log[i] or {}).get("root_location") if i < len(locations_per_log) else None
        if loc:
            time_by_location[bk][loc] += 1

    if not time_counts:
        print("파싱된 시점이 없습니다.", file=sys.stderr)
        return 1

    buckets = sorted(time_counts.keys())
    counts = [time_counts[b] for b in buckets]

    n_plots = 1
    if args.by_service:
        n_plots += 1
    if args.top_locations > 0 and time_by_location:
        n_plots += 1
    if args.no_total:
        n_plots -= 1

    fig, axes = plt.subplots(n_plots, 1, figsize=(12, 4 * n_plots), squeeze=False)
    axes = axes.flatten()
    idx = 0

    # 1) 시점별 전체 건수
    if not args.no_total:
        ax = axes[idx]
        ax.bar(buckets, counts, width=(bucket_min / 60 / 24) * 0.8, align="edge", color="steelblue", edgecolor="navy", alpha=0.85)
        ax.set_ylabel("Count")
        ax.set_title("Connection leak by time (count per bucket)")
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M", tz=timezone.utc))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")
        ax.grid(axis="y", alpha=0.3)
        idx += 1

    # 2) 서비스별 누적
    if args.by_service and time_by_service:
        ax = axes[idx]
        services = sorted({s for per in time_by_service.values() for s in per})
        bottom = [0.0] * len(buckets)
        colors = plt.cm.Set3([i / max(len(services), 1) for i in range(len(services))])
        for si, svc in enumerate(services):
            vals = [time_by_service[b].get(svc, 0) for b in buckets]
            ax.bar(buckets, vals, width=(bucket_min / 60 / 24) * 0.8, align="edge", bottom=bottom, label=svc[:30], color=colors[si])
            bottom = [b + v for b, v in zip(bottom, vals)]
        ax.set_ylabel("Count")
        ax.set_title("By service (stacked)")
        ax.legend(loc="upper left", fontsize=8)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M", tz=timezone.utc))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")
        ax.grid(axis="y", alpha=0.3)
        idx += 1

    # 3) 상위 N개 발생 위치 시계열
    if args.top_locations > 0 and time_by_location:
        ax = axes[idx]
        loc_totals = defaultdict(int)
        for per in time_by_location.values():
            for loc, c in per.items():
                loc_totals[loc] += c
        top_locs = sorted(loc_totals.keys(), key=lambda x: -loc_totals[x])[: args.top_locations]
        colors = plt.cm.tab10([i / 10.0 for i in range(len(top_locs))])
        for li, loc in enumerate(top_locs):
            vals = [time_by_location[b].get(loc, 0) for b in buckets]
            ax.plot(buckets, vals, "o-", label=short_location(loc), color=colors[li], markersize=4)
        ax.set_ylabel("Count")
        ax.set_title(f"Top {args.top_locations} leak locations over time")
        ax.legend(loc="upper left", fontsize=7)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M", tz=timezone.utc))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")
        ax.grid(alpha=0.3)
        idx += 1

    for i in range(idx, len(axes)):
        fig.delaxes(axes[i])
    fig.tight_layout()
    fig.savefig(args.output, dpi=150, bbox_inches="tight")
    print("저장:", args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
