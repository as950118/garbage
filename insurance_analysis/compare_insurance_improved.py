#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import re

# 두 엑셀 파일 읽기
file1 = "최남숙_태아보험_정리.xlsx"
file2 = "정헌진님_태아보험_정리.xlsx"

def read_insurance_data(filename):
    """엑셀 파일에서 보험 데이터 읽기"""
    wb = load_workbook(filename)
    ws = wb.active
    
    data = []
    # 헤더 행 건너뛰고 데이터 읽기
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[0] or row[0] == '합계':
            break
        
        num = row[0]
        name = str(row[1]) if len(row) > 1 and row[1] else ''
        amount = str(row[2]) if len(row) > 2 and row[2] else ''
        pre_birth = row[3] if len(row) > 3 else ''
        post_birth = row[4] if len(row) > 4 else ''
        maturity = row[5] if len(row) > 5 else ''
        
        if name:
            data.append({
                'num': num,
                'name': name,
                'amount': amount,
                'pre_birth': pre_birth,
                'post_birth': post_birth,
                'maturity': maturity
            })
    
    return data

def normalize_name(name):
    """담보명을 정규화하여 비교 가능하게 만듦 - 개선된 버전"""
    if not name:
        return ''
    
    # 한글 표기 변형 처리
    name = name.replace('모야모야', '모아모아')
    name = name.replace('개흉', '개홍')
    name = name.replace('Ⅱ', 'II').replace('Ⅳ', 'IV')
    name = name.replace(' ', '').replace('~', '-')
    
    # 괄호와 그 안의 내용 제거 (세부 조건 제거)
    # 하지만 핵심 키워드는 보존
    name_clean = re.sub(r'\([^)]*\)', '', name)
    name_clean = name_clean.replace('담보', '').strip()
    
    # 핵심 키워드 추출
    key_patterns = [
        r'(모아모아병개두수술)',
        r'(어린이개홍심장수술)',
        r'(어린이심장시술)',
        r'(회귀난치성질환수술)',
        r'(특정선천이상.*수술)',
        r'(120대질병수술)',
        r'(다발성질병수술)',
        r'(5대기관질병수술)',
        r'(인공와우이식수술)',
        r'(질병약안연수술)',
        r'(십자인대수술)',
        r'(항암방사선.*치료)',
        r'(암약물호르몬치료)',
        r'(8대장애진단)',
        r'(5대장기이식수술)',
        r'(각막이식수술)',
        r'(깁스치료)',
        r'(응급실내원진료비)',
        r'(편마비진단)',
        r'(특정귀여지럼증진단)',
        r'(암주요치료비)',
        r'(의료사고법률비용)',
        r'(무배당일상생활중배상책임)',
        r'(저체중아출생)',
        r'(저체중아입원일당)',
        r'(선천장해출생)',
        r'(신생아질병입원일당)',
        r'(기본계약)',
        r'(보험료납입면제)',
        r'(보험료납입지원)',
        r'(골절진단)',
        r'(화상진단)',
        r'(중증화상)',
        r'(상해수술)',
        r'(질병후유장해)',
        r'(암진단)',
        r'(뇌혈관질환)',
        r'(심혈관질환)',
        r'(뇌전증진단)',
        r'(뇌성마비진단)',
        r'(어린이특정감염병진단)',
        r'(카티.*항암약물)',
        r'(질병수술)',
        r'(질병입원일당)',
        r'(질병입원수술)',
        r'(질병통원수술)',
        r'(로봇양수술)',
        r'(특정질환로봇수술)',
        r'(조혈모세포이식수술)',
        r'(심뇌혈관질환수술)',
        r'(출수염수술)',
        r'(척추측만증수술)',
    ]
    
    for pattern in key_patterns:
        match = re.search(pattern, name_clean)
        if match:
            return match.group(1)
    
    # 패턴 매칭 실패 시 원본의 핵심 부분만 추출
    # 숫자, 로마자, 괄호 제거 후 앞부분
    core = re.sub(r'[0-9ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+', '', name_clean)
    core = re.sub(r'\(.*?\)', '', core)
    core = core.split()[0] if core.split() else name_clean[:20]
    return core[:30]

# 데이터 읽기
print("엑셀 파일 읽는 중...")
data1_list = read_insurance_data(file1)
data2_list = read_insurance_data(file2)

# 정규화된 키를 사용하여 딕셔너리 생성
data1 = {}
for item in data1_list:
    key = normalize_name(item['name'])
    # 같은 키가 여러 개 있을 수 있으므로 리스트로 저장
    if key not in data1:
        data1[key] = []
    data1[key].append(item)

data2 = {}
for item in data2_list:
    key = normalize_name(item['name'])
    if key not in data2:
        data2[key] = []
    data2[key].append(item)

print(f"\n최남숙님 파일: {len(data1_list)}개 담보 (정규화 후 {len(data1)}개 그룹)")
print(f"정헌진님 파일: {len(data2_list)}개 담보 (정규화 후 {len(data2)}개 그룹)\n")

# 1. 특약 자체가 다른 것들 (한쪽에만 있는 특약)
only_in_file1 = {}
only_in_file2 = {}

for key, items in data1.items():
    if key not in data2:
        only_in_file1[key] = items

for key, items in data2.items():
    if key not in data1:
        only_in_file2[key] = items

# 2. 보장금액이 다른 것들 (양쪽에 모두 있지만 가입금액이 다른 것)
different_amount = {}

for key in data1:
    if key in data2:
        # 각 파일의 첫 번째 항목 비교 (같은 담보는 보통 하나)
        item1 = data1[key][0]
        item2 = data2[key][0]
        
        amount1 = str(item1['amount']).strip()
        amount2 = str(item2['amount']).strip()
        
        if amount1 != amount2:
            different_amount[key] = {
                'name1': item1['name'],
                'name2': item2['name'],
                'file1': {
                    'amount': amount1,
                    'pre_birth': item1['pre_birth'],
                    'post_birth': item1['post_birth']
                },
                'file2': {
                    'amount': amount2,
                    'pre_birth': item2['pre_birth'],
                    'post_birth': item2['post_birth']
                }
            }

# 결과 출력 및 엑셀 파일 생성
wb = Workbook()

# 1. 최남숙님에만 있는 특약
ws1 = wb.create_sheet("최남숙님만_있는_특약", 0)
headers = ["번호", "담보명", "가입금액", "출생전 보험료", "출생후 보험료", "납기/만기"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws1.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

row = 2
for key, items in sorted(only_in_file1.items()):
    for item in items:
        ws1.cell(row=row, column=1, value=item['num'])
        ws1.cell(row=row, column=2, value=item['name'])
        ws1.cell(row=row, column=3, value=item['amount'])
        ws1.cell(row=row, column=4, value=item['pre_birth'])
        ws1.cell(row=row, column=5, value=item['post_birth'])
        ws1.cell(row=row, column=6, value=item['maturity'])
        row += 1

# 2. 정헌진님에만 있는 특약
ws2 = wb.create_sheet("정헌진님만_있는_특약", 1)
for col_idx, header in enumerate(headers, start=1):
    cell = ws2.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

row = 2
for key, items in sorted(only_in_file2.items()):
    for item in items:
        ws2.cell(row=row, column=1, value=item['num'])
        ws2.cell(row=row, column=2, value=item['name'])
        ws2.cell(row=row, column=3, value=item['amount'])
        ws2.cell(row=row, column=4, value=item['pre_birth'])
        ws2.cell(row=row, column=5, value=item['post_birth'])
        ws2.cell(row=row, column=6, value=item['maturity'])
        row += 1

# 3. 보장금액이 다른 특약
ws3 = wb.create_sheet("보장금액_차이", 2)
headers_diff = ["담보명(최남숙)", "담보명(정헌진)", "최남숙님 가입금액", "정헌진님 가입금액", 
                "최남숙님 출생전", "정헌진님 출생전",
                "최남숙님 출생후", "정헌진님 출생후"]
for col_idx, header in enumerate(headers_diff, start=1):
    cell = ws3.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

row = 2
for key, value in sorted(different_amount.items()):
    ws3.cell(row=row, column=1, value=value['name1'])
    ws3.cell(row=row, column=2, value=value['name2'])
    ws3.cell(row=row, column=3, value=value['file1']['amount'])
    ws3.cell(row=row, column=4, value=value['file2']['amount'])
    ws3.cell(row=row, column=5, value=value['file1']['pre_birth'])
    ws3.cell(row=row, column=6, value=value['file2']['pre_birth'])
    ws3.cell(row=row, column=7, value=value['file1']['post_birth'])
    ws3.cell(row=row, column=8, value=value['file2']['post_birth'])
    row += 1

# 기본 시트 삭제
if 'Sheet' in wb.sheetnames:
    wb.remove(wb['Sheet'])

# 열 너비 조정
for ws in [ws1, ws2, ws3]:
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 70
    if ws == ws3:
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        for col in ['E', 'F', 'G', 'H']:
            ws.column_dimensions[col].width = 18
    else:
        ws.column_dimensions['C'].width = 15
        for col in ['D', 'E', 'F']:
            ws.column_dimensions[col].width = 18

output_file = "보험_비교_결과.xlsx"
wb.save(output_file)

# 통계 계산
only1_count = sum(len(items) for items in only_in_file1.values())
only2_count = sum(len(items) for items in only_in_file2.values())

# 콘솔 출력
print("=" * 80)
print("📊 비교 결과 요약 (개선된 버전)")
print("=" * 80)
print(f"\n1️⃣ 최남숙님에만 있는 특약: {only1_count}개 (그룹: {len(only_in_file1)}개)")
if only_in_file1:
    for key, items in sorted(only_in_file1.items())[:10]:
        print(f"   - {items[0]['name'][:50]}...")
    if len(only_in_file1) > 10:
        print(f"   ... 외 {len(only_in_file1) - 10}개 그룹")

print(f"\n2️⃣ 정헌진님에만 있는 특약: {only2_count}개 (그룹: {len(only_in_file2)}개)")
if only_in_file2:
    for key, items in sorted(only_in_file2.items())[:10]:
        print(f"   - {items[0]['name'][:50]}...")
    if len(only_in_file2) > 10:
        print(f"   ... 외 {len(only_in_file2) - 10}개 그룹")

print(f"\n3️⃣ 보장금액이 다른 특약: {len(different_amount)}개")
if different_amount:
    for key, value in sorted(different_amount.items())[:10]:
        print(f"   - {value['name1'][:40]}... / {value['name2'][:40]}...")
        print(f"     최남숙님: {value['file1']['amount']} / 정헌진님: {value['file2']['amount']}")
    if len(different_amount) > 10:
        print(f"   ... 외 {len(different_amount) - 10}개")

print(f"\n✅ 상세 비교 결과가 '{output_file}' 파일에 저장되었습니다!")
print(f"   - 시트1: 최남숙님만_있는_특약 ({only1_count}개)")
print(f"   - 시트2: 정헌진님만_있는_특약 ({only2_count}개)")
print(f"   - 시트3: 보장금액_차이 ({len(different_amount)}개)")

