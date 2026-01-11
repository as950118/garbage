#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

# 최남숙님만 있는 특약 읽기
wb_comp = load_workbook("보험_비교_결과.xlsx")
ws_only1 = wb_comp['최남숙님만_있는_특약']

items = []
for row in ws_only1.iter_rows(min_row=2, values_only=True):
    if row[1]:
        items.append({
            'num': row[0],
            'name': row[1],
            'amount': row[2],
            'pre_birth': row[3] if isinstance(row[3], (int, float)) else 0,
            'post_birth': row[4] if isinstance(row[4], (int, float)) else 0
        })

# 특약 평가 (웹 검색 결과 기반)
evaluations = {
    '필수/매우추천': [
        '저체중아출생담보',  # 조산/저체중아 특약은 태아보험 필수
        '응급실내원진료비',  # 응급실 진료비는 흔한 상황
    ],
    '추천/일반적': [
        '120대질병수술',  # 질병수술비는 일반적으로 많이 가입
        '상해입원수술',  # 입원수술 특약은 일반적
        '상해통원수술',  # 통원수술도 일반적
        '질병입원수술',  # 질병 입원수술도 일반적
        '질병통원수술',  # 질병 통원수술도 일반적
        '암수술',  # 암수술은 일반적으로 많이 가입
        '암주요치료비',  # 암치료비는 일반적
        '골절수술',  # 골절수술은 어린이에게 흔함
        '5대골절수술',  # 주요 골절수술
        '화상수술',  # 화상은 어린이에게 흔함
    ],
    '선택적/상황별': [
        '로봇양수술',  # 고가 수술, 선택적
        '특정질환로봇수술',  # 특정 질환에 한정, 선택적
        '5대기관질병수술',  # 특정 기관 수술, 선택적
        '항암화학요법',  # 암 치료 관련, 선택적
        '암약물호르몬치료',  # 암 치료 관련, 선택적
        '특정외상성뇌출혈진단',  # 특정 질환, 선택적
        '척추측만증수술',  # 특정 질환, 선택적
        '출수염수술',  # 특정 질환, 선택적
        '회귀난치성질환수술',  # 특정 질환, 선택적
        '십자인대수술',  # 운동 관련, 선택적
        '질병약안연수술',  # 특정 수술, 선택적
        '다발성질병수술',  # 특정 상황, 선택적
    ],
    '비추천/중복가능': [
        '교통상해후유장해',  # 기본 상해보장과 중복 가능
        '깁스치료담보',  # 소액 보장, 비추천
        '편마비진단',  # 특정 질환, 선택적
        '특정귀여지럼증진단',  # 특정 질환, 선택적
    ]
}

def categorize_item(item_name):
    """특약을 카테고리별로 분류"""
    for category, keywords in evaluations.items():
        for keyword in keywords:
            if keyword in item_name:
                return category
    return '기타/미분류'

# 평가 결과 정리
results = {
    '필수/매우추천': [],
    '추천/일반적': [],
    '선택적/상황별': [],
    '비추천/중복가능': [],
    '기타/미분류': []
}

for item in items:
    category = categorize_item(item['name'])
    results[category].append(item)

# 엑셀 파일 생성
wb = Workbook()
ws = wb.active
ws.title = "특약평가"

# 헤더 스타일
header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)

headers = ["카테고리", "번호", "담보명", "가입금액", "출생전 보험료", "출생후 보험료", "평가"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

row = 2
category_order = ['필수/매우추천', '추천/일반적', '선택적/상황별', '비추천/중복가능', '기타/미분류']
category_colors = {
    '필수/매우추천': PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),
    '추천/일반적': PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"),
    '선택적/상황별': PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"),
    '비추천/중복가능': PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid"),
    '기타/미분류': PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
}

for category in category_order:
    for item in results[category]:
        ws.cell(row=row, column=1, value=category).fill = category_colors.get(category, PatternFill())
        ws.cell(row=row, column=2, value=item['num'])
        ws.cell(row=row, column=3, value=item['name'])
        ws.cell(row=row, column=4, value=item['amount'])
        ws.cell(row=row, column=5, value=item['pre_birth'])
        ws.cell(row=row, column=6, value=item['post_birth'])
        
        # 평가 내용
        if category == '필수/매우추천':
            eval_text = "태아보험 필수 특약, 일반적으로 많이 가입"
        elif category == '추천/일반적':
            eval_text = "일반적으로 많이 가입하는 특약"
        elif category == '선택적/상황별':
            eval_text = "개인 상황에 따라 선택, 고가 수술 대비용"
        elif category == '비추천/중복가능':
            eval_text = "기본 보장과 중복 가능하거나 소액 보장"
        else:
            eval_text = "평가 필요"
        
        ws.cell(row=row, column=7, value=eval_text)
        row += 1

# 합계 행
row += 1
ws.cell(row=row, column=1, value="합계").font = Font(bold=True)
ws.cell(row=row, column=2, value=len(items)).font = Font(bold=True)

# 카테고리별 합계
for category in category_order:
    if results[category]:
        total_pre = sum(item['pre_birth'] for item in results[category])
        total_post = sum(item['post_birth'] for item in results[category])
        row += 1
        ws.cell(row=row, column=1, value=f"{category} 합계").font = Font(bold=True)
        ws.cell(row=row, column=5, value=total_pre).font = Font(bold=True)
        ws.cell(row=row, column=6, value=total_post).font = Font(bold=True)

# 열 너비 조정
ws.column_dimensions['A'].width = 20
ws.column_dimensions['B'].width = 8
ws.column_dimensions['C'].width = 70
ws.column_dimensions['D'].width = 15
ws.column_dimensions['E'].width = 18
ws.column_dimensions['F'].width = 18
ws.column_dimensions['G'].width = 40

output_file = "최남숙님_특약_평가.xlsx"
wb.save(output_file)

# 콘솔 출력
print("=" * 80)
print("최남숙님만 있는 특약 평가 결과")
print("=" * 80)

for category in category_order:
    if results[category]:
        print(f"\n【{category}】 ({len(results[category])}개)")
        total_pre = sum(item['pre_birth'] for item in results[category])
        total_post = sum(item['post_birth'] for item in results[category])
        print(f"  출생전 보험료: {total_pre:,}원, 출생후 보험료: {total_post:,}원")
        for item in results[category][:5]:  # 처음 5개만 표시
            print(f"  - {item['name'][:50]}...")
        if len(results[category]) > 5:
            print(f"  ... 외 {len(results[category]) - 5}개")

print(f"\n✅ 평가 결과가 '{output_file}' 파일에 저장되었습니다!")

