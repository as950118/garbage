# SigNoz Connection Leak 조사

SigNoz 로그/트레이스를 이용해 **Connection leak** 발생 건을 조사하는 방법과 자동화 스크립트 사용법입니다.

## 수동 조회 (UI)

- **로그**: WARN, `service-console-api`, `body`에 "Connection leak detection" 포함  
  - 예: Logs Explorer → `severity_text in ['WARN']` AND `service.name in ['service-console-api']` AND `body LIKE 'Connection leak detection%'`
- **트레이스**: 로그에서 확인한 `trace_id`로 Traces Explorer에서 검색

## 자동화 스크립트

`signoz_connection_leak_investigation.py`는 위 조건의 로그를 SigNoz API로 조회하고, 필요 시 해당 `trace_id`의 트레이스까지 가져와 요약/파일로 출력합니다.

### 설치

```bash
pip install -r docs/scripts/requirements-signoz-investigation.txt
# 또는
pip install requests
```

### 환경 변수 (선택)

| 변수 | 설명 |
|------|------|
| `SIGNOZ_URL` | SigNoz URL (기본: `http://10.255.17.145:8080`) |
| `SIGNOZ_API_KEY` | API Key (Admin 권한 권장, 없으면 인증 없이 요청) |

### 실행 예시

```bash
cd /path/to/okestro-cmp-java

# 최근 24시간 · 전체 서비스(게이트웨이·모든 마이크로서비스) 기준 조회
python docs/scripts/signoz_connection_leak_investigation.py

# 최근 1주일, 트레이스까지 조회 후 JSON 저장 (역시 전체 서비스)
python docs/scripts/signoz_connection_leak_investigation.py \
  --hours 168 \
  --fetch-traces \
  --output connection_leak_report.json

# 특정 서비스만 조회
python docs/scripts/signoz_connection_leak_investigation.py \
  --service service-console-api \
  --hours 24 \
  --limit 200 \
  --verbose
```

### 옵션

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--url` | SigNoz base URL | `SIGNOZ_URL` 또는 `http://10.255.17.145:8080` |
| `--api-key` | API Key | `SIGNOZ_API_KEY` |
| `--service` | service.name 필터. **지정하지 않으면 전체 서비스**(게이트웨이·모든 마이크로서비스) 기준 | 없음(전체) |
| `--hours` | 조회 구간 (시간) | `24` |
| `--limit` | 최대 로그 건수 | `100` |
| `--fetch-traces` | 로그에서 찾은 trace_id로 트레이스 조회 | 비활성 |
| `--output FILE` | 전체 결과 JSON 저장 경로 | 없음 |
| `--verbose` | 요청/응답 요약 출력 | 비활성 |
| `--dump-response FILE` | API raw 응답 JSON 저장 (0건일 때 구조 확인용) | 없음 |
| `--filter-alt` | 필터를 `= 'value'` 형식으로 사용 (일부 버전 대응) | 비활성 |
| `--api-version` | `v4` 또는 `v5` | `v5` |

### 로그가 0건으로 나올 때 (UI에는 많은 경우)

1. **응답 구조 확인**: `--dump-response resp.json` 으로 저장한 뒤 JSON 키 구조 확인  
2. **필터 변경 시도**: `--filter-alt`  
3. **API 버전 변경**: `--api-version v4`  
4. 스크립트 실행 시 stderr에 `[디버그] response keys: ...`, `response.data keys: ...` 가 출력되면, 그 키 경로를 알려주시면 파싱 로직을 추가할 수 있습니다.

### API 참고

- SigNoz **Query Range API**: `POST {SIGNOZ_URL}/api/v5/query_range`
- 인증: 헤더 `SIGNOZ-API-KEY: {key}` (Admin에서 발급)
- 로그: `requestType: "raw"`, `signal: "logs"`, filter에 `severity_text`, `service.name`, `body LIKE 'Connection leak detection%'`
- 트레이스: `signal: "traces"`, filter에 `trace_id = '...'`

응답 구조는 SigNoz 버전에 따라 다를 수 있으므로, 결과가 비어 있으면 `--verbose`로 payload/응답을 확인하고 필요 시 스크립트 내 `extract_log_list`/`extract_trace_list`를 수정하면 됩니다.

---

## 발생 시점별 시각화 (result.json 기반)

`result.json`을 만든 뒤, **발생 시점별** 막대/라인 차트를 그리려면:

```bash
pip install matplotlib   # 필요 시
python docs/scripts/visualize_connection_leak_by_time.py result.json
# 기본: 1시간 구간, connection_leak_by_time.png 저장
```

| 옵션 | 설명 |
|------|------|
| `--output`, `-o` | 저장 이미지 경로 (default: connection_leak_by_time.png) |
| `--bucket`, `-b` | 시간 구간: `10m`, `1h`, `6h`, `1d` (default: 1h) |
| `--by-service` | 서비스별 누적 막대 그래프 추가 |
| `--top-locations N` | 상위 N개 발생 위치 시계열 라인 차트 추가 |
| `--no-total` | 전체 시점별 막대 그래프 생략 |

예:

```bash
# 10분 구간, 서비스별 + 상위 5개 위치 시계열
python docs/scripts/visualize_connection_leak_by_time.py result.json -b 10m --by-service --top-locations 5 -o leak_report.png
```
