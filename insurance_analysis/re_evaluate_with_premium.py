#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, PatternFill

# 최남숙님만 있는 특약 읽기
wb_comp = load_workbook("보험_비교_결과.xlsx")
ws_only1 = wb_comp['최남숙님만_있는_특약']

items = []
for row in ws_only1.iter_rows(min_row=2, values_only=True):
    if row[1]:
        pre = row[3] if isinstance(row[3], (int, float)) else 0
        post = row[4] if isinstance(row[4], (int, float)) else 0
        items.append({
            'num': row[0],
            'name': row[1],
            'amount': row[2],
            'pre_birth': pre,
            'post_birth': post
        })

# 보험료 대비 효율성 재평가
evaluations = {
    '필수_유지': [
        '저체중아출생담보',  # 태아보험 필수
    ],
    '효율적_유지': [
        '응급실내원진료비',  # 저렴하고 실용적
    ],
    '고보험료_재검토': [
        '120대질병수술',  # 보험료 높음 (출생후 5,000원 이상)
        '5대기관질병수술',  # 보험료 높음 (출생후 2,220원)
        '상해입원수술',  # 보험료 높음 (출생후 2,740원)
        '상해통원수술',  # 보험료 높음 (출생후 3,880원)
        '질병입원수술',  # 보험료 높음 (출생후 2,600원)
        '질병통원수술',  # 보험료 높음 (출생후 3,600원)
        '암주요치료비',  # 보험료 높음 (출생후 660원)
    ],
    '선택적_제거검토': [
        '로봇양수술',  # 고가 수술, 보험료는 저렴하지만 필요성 낮음
        '특정질환로봇수술',  # 특정 질환 한정
        '항암화학요법',  # 암 치료 관련, 선택적
        '암약물호르몬치료',  # 암 치료 관련, 선택적
        '특정외상성뇌출혈진단',  # 특정 질환
        '척추측만증수술',  # 특정 질환
        '출수염수술',  # 특정 질환
        '회귀난치성질환수술',  # 특정 질환
        '십자인대수술',  # 운동 관련
        '질병약안연수술',  # 특정 수술
        '다발성질병수술',  # 특정 상황
    ],
    '제거_권장': [
        '교통상해후유장해',  # 기본 보장과 중복
        '깁스치료담보',  # 소액 보장
        '편마비진단',  # 특정 질환, 보험료 낮지만 필요성 낮음
        '특정귀여지럼증진단',  # 특정 질환, 필요성 낮음
        '골절수술',  # 보험료 높음 (출생후 1,740원), 기본 보장으로 충분할 수 있음
        '5대골절수술',  # 보험료 높음 (출생후 240원)
        '화상수술',  # 보험료 낮지만 필요성 낮음
        '암수술',  # 보험료 높음 (출생후 400원), 암진단 특약과 중복 가능
    ]
}

def categorize_item(item_name, post_birth):
    """보험료 대비 효율성을 고려하여 재분류"""
    for category, keywords in evaluations.items():
        for keyword in keywords:
            if keyword in item_name:
                # 고보험료 항목은 별도 체크
                if category == '고보험료_재검토' and post_birth >= 2000:
                    return category
                elif category in ['제거_권장', '선택적_제거검토']:
                    return category
                elif category in ['필수_유지', '효율적_유지']:
                    return category
    return '기타/재검토'

# 재평가 결과
results = {
    '필수_유지': [],
    '효율적_유지': [],
    '고보험료_재검토': [],
    '선택적_제거검토': [],
    '제거_권장': [],
    '기타/재검토': []
}

for item in items:
    category = categorize_item(item['name'], item['post_birth'])
    results[category].append(item)

# 엑셀 파일 생성
wb = Workbook()
ws = wb.active
ws.title = "보험료대비_재평가"

header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)

headers = ["평가", "번호", "담보명", "가입금액", "출생전", "출생후", "권장사항"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

row = 2
category_order = ['필수_유지', '효율적_유지', '고보험료_재검토', '선택적_제거검토', '제거_권장', '기타/재검토']
category_colors = {
    '필수_유지': PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),
    '효율적_유지': PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"),
    '고보험료_재검토': PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"),
    '선택적_제거검토': PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid"),
    '제거_권장': PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid"),
}

for category in category_order:
    for item in results[category]:
        ws.cell(row=row, column=1, value=category).fill = category_colors.get(category, PatternFill())
        ws.cell(row=row, column=2, value=item['num'])
        ws.cell(row=row, column=3, value=item['name'])
        ws.cell(row=row, column=4, value=item['amount'])
        ws.cell(row=row, column=5, value=item['pre_birth'])
        ws.cell(row=row, column=6, value=item['post_birth'])
        
        if category == '필수_유지':
            eval_text = "태아보험 필수, 반드시 유지"
        elif category == '효율적_유지':
            eval_text = "보험료 대비 효율적, 유지 권장"
        elif category == '고보험료_재검토':
            eval_text = f"보험료 높음(출생후 {item['post_birth']:,}원), 필요성 재검토"
        elif category == '선택적_제거검토':
            eval_text = "개인 상황에 따라 제거 검토"
        elif category == '제거_권장':
            eval_text = "제거 권장 (중복 또는 필요성 낮음)"
        else:
            eval_text = "재검토 필요"
        
        ws.cell(row=row, column=7, value=eval_text)
        row += 1

# 합계
row += 1
ws.cell(row=row, column=1, value="합계").font = Font(bold=True)
ws.cell(row=row, column=2, value=len(items)).font = Font(bold=True)

for category in category_order:
    if results[category]:
        total_pre = sum(item['pre_birth'] for item in results[category])
        total_post = sum(item['post_birth'] for item in results[category])
        row += 1
        ws.cell(row=row, column=1, value=f"{category} 합계").font = Font(bold=True)
        ws.cell(row=row, column=5, value=total_pre).font = Font(bold=True)
        ws.cell(row=row, column=6, value=total_post).font = Font(bold=True)

ws.column_dimensions['A'].width = 20
ws.column_dimensions['B'].width = 8
ws.column_dimensions['C'].width = 70
ws.column_dimensions['D'].width = 15
ws.column_dimensions['E'].width = 18
ws.column_dimensions['F'].width = 18
ws.column_dimensions['G'].width = 40

output_file = "최남숙님_특약_재평가.xlsx"
wb.save(output_file)

# 콘솔 출력
print("=" * 80)
print("보험료 대비 효율성 재평가 결과")
print("=" * 80)

total_remove_pre = 0
total_remove_post = 0

for category in category_order:
    if results[category]:
        total_pre = sum(item['pre_birth'] for item in results[category])
        total_post = sum(item['post_birth'] for item in results[category])
        
        if category in ['제거_권장', '선택적_제거검토', '고보험료_재검토']:
            total_remove_pre += total_pre
            total_remove_post += total_post
        
        print(f"\n【{category}】 ({len(results[category])}개)")
        print(f"  출생전: {total_pre:,}원, 출생후: {total_post:,}원")
        for item in results[category][:3]:
            print(f"  - {item['name'][:50]}... (출생후 {item['post_birth']:,}원)")

print(f"\n{'='*80}")
print(f"제거 검토 항목 합계:")
print(f"  출생전: {total_remove_pre:,}원")
print(f"  출생후: {total_remove_post:,}원")
print(f"\n제거 시 예상 보험료:")
print(f"  출생전: {86769 - total_remove_pre:,}원")
print(f"  출생후: {100751 - total_remove_post:,}원")

print(f"\n✅ 재평가 결과가 '{output_file}' 파일에 저장되었습니다!")

