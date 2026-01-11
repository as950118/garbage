# 보험 분석 파일 모음

이 폴더에는 태아보험 비교 및 분석 작업에서 생성된 모든 파일이 포함되어 있습니다.

## 파일 구조

### 📊 Excel 파일 (분석 결과)
- `보험_비교_결과.xlsx` - 두 보험의 비교 결과 (3개 시트)
- `최남숙_태아보험_정리.xlsx` - 최남숙님 보험 데이터 정리
- `정헌진님_태아보험_정리.xlsx` - 정헌진님 보험 데이터 정리
- `최남숙님_보험_조정_권장사항.xlsx` - 제거/조정 권장 항목
- `최남숙님_특약_평가.xlsx` - 특약 평가 결과
- `최남숙님_특약_재평가.xlsx` - 보험료 대비 재평가
- `삭제요청.xlsx` - 삭제 요청 항목

### 📄 PDF 파일 (원본)
- `최남숙 태아보험.pdf` - 최남숙님 보험 원본 PDF
- `최남숙 태아보험_organized.pdf` - 최남숙님 보험 정리본 PDF
- `정헌진님 태아 굿앤굿어린이종합보험Q(...).pdf` - 정헌진님 보험 원본 PDF

### 🐍 Python 스크립트 (분석 도구)

#### 데이터 추출
- `extract_pdf_data.py` - PDF에서 데이터 추출 (최남숙님)
- `extract_pdf_data2.py` - PDF에서 데이터 추출 (정헌진님)
- `extract_organized_pdf.py` - 정리된 PDF에서 데이터 추출

#### 엑셀 파일 생성
- `create_insurance_excel.py` - 최남숙님 보험 엑셀 생성 (초기)
- `create_insurance_excel2.py` - 정헌진님 보험 엑셀 생성
- `create_organized_excel.py` - 최남숙님 보험 엑셀 생성 (organized PDF 기반)

#### 비교 분석
- `compare_insurance.py` - 보험 비교 (초기 버전)
- `compare_insurance_improved.py` - 보험 비교 (개선 버전, 한글 표기 변형 처리)
- `verify_comparison.py` - 비교 결과 검증

#### 보험료 분석
- `calculate_premium.py` - 보험료 계산 및 비교
- `analyze_premium_level.py` - 보험료 수준 분석
- `analyze_premium_reason.py` - 보험료가 비싼 이유 분석

#### 특약 분석
- `evaluate_insurance_items.py` - 특약 평가
- `re_evaluate_with_premium.py` - 보험료 대비 재평가
- `analyze_120disease.py` - 120대질병수술 특약 분석
- `get_only_choe_items.py` - 최남숙님만 있는 특약 추출

#### 권장사항
- `analyze_removal_and_adjustment.py` - 제거/조정 항목 분석
- `final_recommendations.py` - 최종 권장사항

## 주요 분석 결과 요약

### 보험료 비교
- 최남숙님: 출생후 100,751원 (고액 수준)
- 정헌진님: 출생후 49,750원 (적정 수준)
- 차이: 약 2배

### 주요 발견사항
1. 최남숙님만 있는 특약: 38개 (출생후 31,965원)
2. 가입금액이 높은 항목: 6개 (출생후 약 2,513원 차이)
3. 중복/불필요 특약: 약 16,524원

### 권장 조정사항
- 제거 권장: 12개 항목 (출생후 16,604원 절감)
- 가입금액 조정: 6개 항목 (출생후 2,513원 절감)
- 총 절감 가능: 출생후 19,117원 이상

## 사용 방법

1. **엑셀 파일 확인**: 분석 결과는 Excel 파일에서 확인 가능
2. **스크립트 재실행**: Python 스크립트를 수정하여 재분석 가능
3. **PDF 원본**: 원본 PDF 파일은 참고용으로 보관

## 주의사항

- 모든 분석은 제공된 PDF 데이터를 기반으로 수행되었습니다
- 실제 보험 약관과 다를 수 있으니 보험사 확인이 필요합니다
- 보험료는 계약 조건에 따라 변동될 수 있습니다

