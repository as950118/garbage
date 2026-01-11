#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

# 두 파일 읽기
wb1 = load_workbook("최남숙_태아보험_정리.xlsx")
wb2 = load_workbook("정헌진님_태아보험_정리.xlsx")
wb_comp = load_workbook("보험_비교_결과.xlsx")

ws1 = wb1.active
ws2 = wb2.active
ws_diff = wb_comp['보장금액_차이']

# 최남숙님 데이터
choe_data = {}
for row in ws1.iter_rows(min_row=2, values_only=True):
    if row[0] and row[0] != '합계':
        choe_data[row[0]] = {
            'name': row[1],
            'amount': str(row[2]) if row[2] else '',
            'pre': row[3] if isinstance(row[3], (int, float)) else 0,
            'post': row[4] if isinstance(row[4], (int, float)) else 0
        }

# 정헌진님 데이터
jeong_data = {}
for row in ws2.iter_rows(min_row=2, values_only=True):
    if row[0] and row[0] != '합계':
        jeong_data[row[0]] = {
            'name': row[1],
            'amount': str(row[2]) if row[2] else '',
            'pre': row[3] if isinstance(row[3], (int, float)) else 0,
            'post': row[4] if isinstance(row[4], (int, float)) else 0
        }

# 보장금액 차이 데이터
diff_data = []
for row in ws_diff.iter_rows(min_row=2, values_only=True):
    if row[0]:
        diff_data.append({
            'name1': row[0],
            'name2': row[1],
            'amount1': row[2],
            'amount2': row[3],
            'pre1': row[4],
            'pre2': row[5],
            'post1': row[6],
            'post2': row[7]
        })

# 최남숙님만 있는 특약
ws_only1 = wb_comp['최남숙님만_있는_특약']
only_choe = []
for row in ws_only1.iter_rows(min_row=2, values_only=True):
    if row[1]:
        only_choe.append({
            'num': row[0],
            'name': row[1],
            'amount': row[2],
            'pre': row[3] if isinstance(row[3], (int, float)) else 0,
            'post': row[4] if isinstance(row[4], (int, float)) else 0
        })

# 분석 결과
remove_items = []  # 제거 권장
adjust_items = []  # 가입금액 조정 권장

# 1. 최남숙님만 있는 특약 중 제거 권장
remove_candidates = [
    '교통상해후유장해',  # 기본 보장과 중복
    '깁스치료담보',  # 소액 보장
    '편마비진단',  # 필요성 낮음
    '특정귀여지럼증진단',  # 필요성 낮음
    '화상수술Ⅱ',  # 보험료 낮지만 필요성 낮음
    '골절수술Ⅱ',  # 기본 보장과 중복 가능
    '5대골절수술Ⅱ',  # 기본 보장과 중복 가능
    '암수술Ⅱ',  # 암진단 특약과 중복 가능
]

for item in only_choe:
    should_remove = False
    reason = ""
    
    for candidate in remove_candidates:
        if candidate in item['name']:
            should_remove = True
            if '교통' in candidate:
                reason = "기본 상해보장과 중복 가능"
            elif '깁스' in candidate:
                reason = "소액 보장, 효율성 낮음"
            elif '골절' in candidate or '화상' in candidate:
                reason = "기본 보장으로 충분할 수 있음"
            elif '암수술' in candidate:
                reason = "암진단 특약과 중복 가능"
            else:
                reason = "필요성 낮음"
            break
    
    # 고보험료이지만 필요성 낮은 항목
    if not should_remove and item['post'] >= 2000:
        if '상해입원수술' in item['name'] or '상해통원수술' in item['name']:
            if item['post'] >= 2500:
                should_remove = True
                reason = f"보험료 과도 ({item['post']:,}원), 기본 보장으로 충분할 수 있음"
        elif '질병입원수술' in item['name'] or '질병통원수술' in item['name']:
            if item['post'] >= 2500:
                should_remove = True
                reason = f"보험료 과도 ({item['post']:,}원), 기본 보장으로 충분할 수 있음"
    
    if should_remove:
        remove_items.append({
            'name': item['name'],
            'amount': item['amount'],
            'pre': item['pre'],
            'post': item['post'],
            'reason': reason
        })

# 2. 가입금액 조정 권장 (정헌진님과 비교)
for diff in diff_data:
    amount1 = str(diff['amount1']).replace(',', '').replace('원', '').strip()
    amount2 = str(diff['amount2']).replace(',', '').replace('원', '').strip()
    
    # 금액 비교 (간단한 추출)
    def extract_amount(amt_str):
        if '천만' in amt_str or '1천만' in amt_str:
            return 10000000
        elif '천만' in amt_str or '천' in amt_str:
            num = amt_str.replace('천만원', '').replace('만원', '').replace('천원', '').replace('원', '').strip()
            try:
                if '천만' in amt_str:
                    return int(num) * 10000000
                elif '만' in amt_str:
                    return int(num) * 10000
                elif '천' in amt_str:
                    return int(num) * 1000
                else:
                    return int(num)
            except:
                return 0
        elif '만' in amt_str:
            num = amt_str.replace('만원', '').replace('원', '').strip()
            try:
                return int(num) * 10000
            except:
                return 0
        elif '백만' in amt_str:
            num = amt_str.replace('백만원', '').replace('원', '').strip()
            try:
                return int(num) * 1000000
            except:
                return 0
        return 0
    
    val1 = extract_amount(amount1)
    val2 = extract_amount(amount2)
    
    if val1 > val2 and val1 > 0 and val2 > 0:
        ratio = val1 / val2
        if ratio >= 2:  # 2배 이상 차이
            adjust_items.append({
                'name': diff['name1'],
                'current_amount': amount1,
                'recommended_amount': amount2,
                'current_value': val1,
                'recommended_value': val2,
                'pre_save': diff['pre1'] - diff['pre2'],
                'post_save': diff['post1'] - diff['post2'],
                'reason': f"정헌진님보다 {ratio:.1f}배 높음"
            })

# 엑셀 파일 생성
wb = Workbook()

# 시트1: 제거 권장
ws1 = wb.create_sheet("제거_권장", 0)
headers = ["담보명", "가입금액", "출생전 보험료", "출생후 보험료", "제거 이유", "절감액"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws1.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

row = 2
total_pre_save = 0
total_post_save = 0
for item in remove_items:
    ws1.cell(row=row, column=1, value=item['name'])
    ws1.cell(row=row, column=2, value=item['amount'])
    ws1.cell(row=row, column=3, value=item['pre'])
    ws1.cell(row=row, column=4, value=item['post'])
    ws1.cell(row=row, column=5, value=item['reason'])
    ws1.cell(row=row, column=6, value=item['post'])
    total_pre_save += item['pre']
    total_post_save += item['post']
    row += 1

# 합계
row += 1
ws1.cell(row=row, column=1, value="합계").font = Font(bold=True)
ws1.cell(row=row, column=3, value=total_pre_save).font = Font(bold=True)
ws1.cell(row=row, column=4, value=total_post_save).font = Font(bold=True)
ws1.cell(row=row, column=6, value=total_post_save).font = Font(bold=True)

# 시트2: 가입금액 조정 권장
ws2 = wb.create_sheet("가입금액_조정", 1)
headers = ["담보명", "현재 가입금액", "권장 가입금액", "출생전 절감", "출생후 절감", "조정 이유"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws2.cell(row=1, column=col_idx, value=header)
    cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

row = 2
total_pre_save2 = 0
total_post_save2 = 0
for item in adjust_items:
    ws2.cell(row=row, column=1, value=item['name'])
    ws2.cell(row=row, column=2, value=item['current_amount'])
    ws2.cell(row=row, column=3, value=item['recommended_amount'])
    ws2.cell(row=row, column=4, value=item['pre_save'])
    ws2.cell(row=row, column=5, value=item['post_save'])
    ws2.cell(row=row, column=6, value=item['reason'])
    total_pre_save2 += item['pre_save']
    total_post_save2 += item['post_save']
    row += 1

# 합계
row += 1
ws2.cell(row=row, column=1, value="합계").font = Font(bold=True)
ws2.cell(row=row, column=4, value=total_pre_save2).font = Font(bold=True)
ws2.cell(row=row, column=5, value=total_post_save2).font = Font(bold=True)

# 기본 시트 삭제
if 'Sheet' in wb.sheetnames:
    wb.remove(wb['Sheet'])

# 열 너비 조정
for ws in [ws1, ws2]:
    ws.column_dimensions['A'].width = 70
    ws.column_dimensions['B'].width = 15
    ws.column_dimensions['C'].width = 18
    ws.column_dimensions['D'].width = 18
    ws.column_dimensions['E'].width = 40
    if ws == ws2:
        ws.column_dimensions['F'].width = 30

output_file = "최남숙님_보험_조정_권장사항.xlsx"
wb.save(output_file)

# 콘솔 출력
print("=" * 80)
print("최남숙님 보험 조정 권장사항")
print("=" * 80)

print(f"\n【1. 제거 권장 항목】 ({len(remove_items)}개)")
print(f"출생전 절감: {total_pre_save:,}원")
print(f"출생후 절감: {total_post_save:,}원")
for item in remove_items:
    print(f"\n  - {item['name'][:60]}...")
    print(f"    가입금액: {item['amount']}, 출생후 보험료: {item['post']:,}원")
    print(f"    제거 이유: {item['reason']}")

print(f"\n【2. 가입금액 조정 권장 항목】 ({len(adjust_items)}개)")
print(f"출생전 절감: {total_pre_save2:,}원")
print(f"출생후 절감: {total_post_save2:,}원")
for item in adjust_items:
    print(f"\n  - {item['name'][:60]}...")
    print(f"    현재: {item['current_amount']} → 권장: {item['recommended_amount']}")
    print(f"    출생후 절감: {item['post_save']:,}원 ({item['reason']})")

print(f"\n{'='*80}")
print(f"【총 절감 효과】")
print(f"{'='*80}")
print(f"제거 권장: 출생후 {total_post_save:,}원 절감")
print(f"가입금액 조정: 출생후 {total_post_save2:,}원 절감")
print(f"총 절감: 출생후 {total_post_save + total_post_save2:,}원 절감")
print(f"\n현재 보험료: 출생후 100,751원")
print(f"조정 후 예상: 출생후 {100751 - total_post_save - total_post_save2:,}원")
print(f"목표 범위(5~6만원) 달성: {'✅' if (100751 - total_post_save - total_post_save2) <= 60000 else '❌'}")

print(f"\n✅ 상세 권장사항이 '{output_file}' 파일에 저장되었습니다!")

