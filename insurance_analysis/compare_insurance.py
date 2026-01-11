#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook
from collections import defaultdict

# 두 엑셀 파일 읽기
file1 = "최남숙_태아보험_정리.xlsx"
file2 = "정헌진님_태아보험_정리.xlsx"

def read_insurance_data(filename):
    """엑셀 파일에서 보험 데이터 읽기"""
    wb = load_workbook(filename)
    ws = wb.active
    
    data = {}
    # 헤더 행 건너뛰고 데이터 읽기
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[0] or row[0] == '합계':
            break
        
        num = row[0]
        name = row[1] if len(row) > 1 else ''
        amount = row[2] if len(row) > 2 else ''
        pre_birth = row[3] if len(row) > 3 else ''
        post_birth = row[4] if len(row) > 4 else ''
        maturity = row[5] if len(row) > 5 else ''
        
        if name:
            # 담보명을 키로 사용 (번호는 다를 수 있으므로)
            # 담보명의 핵심 부분만 추출하여 비교
            key = normalize_name(name)
            data[key] = {
                'num': num,
                'name': name,
                'amount': amount,
                'pre_birth': pre_birth,
                'post_birth': post_birth,
                'maturity': maturity
            }
    
    return data

def normalize_name(name):
    """담보명을 정규화하여 비교 가능하게 만듦"""
    if not name:
        return ''
    
    # 괄호 안의 세부 내용 제거하고 핵심 키워드만 추출
    # 예: "로봇양수술(다빈치및레보아이)(갑상선암및전립선암 제외)(최초 1회한)(갱신형)담보" 
    # -> "로봇양수술"
    
    # 주요 키워드 추출
    keywords = []
    
    # 주요 질병/수술 키워드
    key_terms = [
        '로봇양수술', '특정질환로봇수술', '조혈모세포이식수술', '심뇌혈관질환수술',
        '출수염수술', '척추측만증수술', '모아모아병개두수술', '회귀난치성질환수술',
        '어린이개홍심장수술', '어린이심장시술', '특정선천이상', '120대질병수술',
        '다발성질병수술', '5대기관질병수술', '인공와우이식수술', '질병약안연수술',
        '십자인대수술', '항암방사선', '암약물호르몬치료', '8대장애진단',
        '5대장기이식수술', '각막이식수술', '깁스치료', '응급실내원진료비',
        '편마비진단', '특정귀여지럼증진단', '암주요치료비', '의료사고법률비용',
        '무배당일상생활중배상책임', '저체중아출생', '저체중아입원일당',
        '선천장해출생', '신생아질병입원일당',
        '기본계약', '보험료납입면제', '보험료납입지원', '골절진단',
        '화상진단', '중증화상', '상해수술', '질병후유장해', '암진단',
        '뇌혈관질환', '심혈관질환', '뇌전증', '뇌성마비', '어린이특정감염병',
        '카티', '질병수술'
    ]
    
    for term in key_terms:
        if term in name:
            keywords.append(term)
            break
    
    if keywords:
        return keywords[0]
    
    # 키워드를 찾지 못한 경우 원본 이름의 앞부분 사용
    # 괄호 전까지의 텍스트 추출
    match = name.split('(')[0].strip()
    return match if match else name[:30]

# 데이터 읽기
print("엑셀 파일 읽는 중...")
data1 = read_insurance_data(file1)
data2 = read_insurance_data(file2)

print(f"\n최남숙님 파일: {len(data1)}개 담보")
print(f"정헌진님 파일: {len(data2)}개 담보\n")

# 1. 특약 자체가 다른 것들 (한쪽에만 있는 특약)
only_in_file1 = {}
only_in_file2 = {}

for key, value in data1.items():
    if key not in data2:
        only_in_file1[key] = value

for key, value in data2.items():
    if key not in data1:
        only_in_file2[key] = value

# 2. 보장금액이 다른 것들 (양쪽에 모두 있지만 가입금액이 다른 것)
different_amount = {}

for key in data1:
    if key in data2:
        amount1 = str(data1[key]['amount']).strip()
        amount2 = str(data2[key]['amount']).strip()
        
        if amount1 != amount2:
            different_amount[key] = {
                'name': data1[key]['name'],
                'file1': {
                    'amount': amount1,
                    'pre_birth': data1[key]['pre_birth'],
                    'post_birth': data1[key]['post_birth']
                },
                'file2': {
                    'amount': amount2,
                    'pre_birth': data2[key]['pre_birth'],
                    'post_birth': data2[key]['post_birth']
                }
            }

# 결과 출력 및 엑셀 파일 생성
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

wb = Workbook()

# 1. 최남숙님에만 있는 특약
ws1 = wb.create_sheet("최남숙님만_있는_특약", 0)
headers = ["번호", "담보명", "가입금액", "출생전 보험료", "출생후 보험료", "납기/만기"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws1.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

row = 2
for key, value in sorted(only_in_file1.items(), key=lambda x: x[1]['num']):
    ws1.cell(row=row, column=1, value=value['num'])
    ws1.cell(row=row, column=2, value=value['name'])
    ws1.cell(row=row, column=3, value=value['amount'])
    ws1.cell(row=row, column=4, value=value['pre_birth'])
    ws1.cell(row=row, column=5, value=value['post_birth'])
    ws1.cell(row=row, column=6, value=value['maturity'])
    row += 1

# 2. 정헌진님에만 있는 특약
ws2 = wb.create_sheet("정헌진님만_있는_특약", 1)
for col_idx, header in enumerate(headers, start=1):
    cell = ws2.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

row = 2
for key, value in sorted(only_in_file2.items(), key=lambda x: x[1]['num']):
    ws2.cell(row=row, column=1, value=value['num'])
    ws2.cell(row=row, column=2, value=value['name'])
    ws2.cell(row=row, column=3, value=value['amount'])
    ws2.cell(row=row, column=4, value=value['pre_birth'])
    ws2.cell(row=row, column=5, value=value['post_birth'])
    ws2.cell(row=row, column=6, value=value['maturity'])
    row += 1

# 3. 보장금액이 다른 특약
ws3 = wb.create_sheet("보장금액_차이", 2)
headers_diff = ["담보명", "최남숙님 가입금액", "정헌진님 가입금액", 
                "최남숙님 출생전", "정헌진님 출생전",
                "최남숙님 출생후", "정헌진님 출생후"]
for col_idx, header in enumerate(headers_diff, start=1):
    cell = ws3.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

row = 2
for key, value in sorted(different_amount.items()):
    ws3.cell(row=row, column=1, value=value['name'])
    ws3.cell(row=row, column=2, value=value['file1']['amount'])
    ws3.cell(row=row, column=3, value=value['file2']['amount'])
    ws3.cell(row=row, column=4, value=value['file1']['pre_birth'])
    ws3.cell(row=row, column=5, value=value['file2']['pre_birth'])
    ws3.cell(row=row, column=6, value=value['file1']['post_birth'])
    ws3.cell(row=row, column=7, value=value['file2']['post_birth'])
    row += 1

# 기본 시트 삭제
if 'Sheet' in wb.sheetnames:
    wb.remove(wb['Sheet'])

# 열 너비 조정
for ws in [ws1, ws2, ws3]:
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 70
    ws.column_dimensions['C'].width = 15
    for col in ['D', 'E', 'F', 'G']:
        if col in ws.column_dimensions:
            ws.column_dimensions[col].width = 18

output_file = "보험_비교_결과.xlsx"
wb.save(output_file)

# 콘솔 출력
print("=" * 80)
print("📊 비교 결과 요약")
print("=" * 80)
print(f"\n1️⃣ 최남숙님에만 있는 특약: {len(only_in_file1)}개")
if only_in_file1:
    for key, value in sorted(only_in_file1.items(), key=lambda x: x[1]['num'])[:10]:
        print(f"   - {value['num']}. {value['name'][:50]}...")
    if len(only_in_file1) > 10:
        print(f"   ... 외 {len(only_in_file1) - 10}개")

print(f"\n2️⃣ 정헌진님에만 있는 특약: {len(only_in_file2)}개")
if only_in_file2:
    for key, value in sorted(only_in_file2.items(), key=lambda x: x[1]['num'])[:10]:
        print(f"   - {value['num']}. {value['name'][:50]}...")
    if len(only_in_file2) > 10:
        print(f"   ... 외 {len(only_in_file2) - 10}개")

print(f"\n3️⃣ 보장금액이 다른 특약: {len(different_amount)}개")
if different_amount:
    for key, value in sorted(different_amount.items())[:10]:
        print(f"   - {value['name'][:50]}...")
        print(f"     최남숙님: {value['file1']['amount']} / 정헌진님: {value['file2']['amount']}")
    if len(different_amount) > 10:
        print(f"   ... 외 {len(different_amount) - 10}개")

print(f"\n✅ 상세 비교 결과가 '{output_file}' 파일에 저장되었습니다!")
print(f"   - 시트1: 최남숙님만_있는_특약 ({len(only_in_file1)}개)")
print(f"   - 시트2: 정헌진님만_있는_특약 ({len(only_in_file2)}개)")
print(f"   - 시트3: 보장금액_차이 ({len(different_amount)}개)")

