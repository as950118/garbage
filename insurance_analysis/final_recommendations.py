#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, PatternFill

# 보장금액 차이 데이터 읽기
wb_comp = load_workbook("보험_비교_결과.xlsx")
ws_diff = wb_comp['보장금액_차이']

adjust_items = []
for row in ws_diff.iter_rows(min_row=2, values_only=True):
    if row[0]:
        name1 = row[0]
        name2 = row[1]
        amount1 = str(row[2])
        amount2 = str(row[3])
        pre1 = row[4] if isinstance(row[4], (int, float)) else 0
        pre2 = row[5] if isinstance(row[5], (int, float)) else 0
        post1 = row[6] if isinstance(row[6], (int, float)) else 0
        post2 = row[7] if isinstance(row[7], (int, float)) else 0
        
        # 금액 비교
        def parse_amount(amt_str):
            amt_str = str(amt_str).replace(',', '').replace('원', '').strip()
            if '천만' in amt_str or '1천만' in amt_str:
                return 10000000
            elif '백만' in amt_str:
                num = amt_str.replace('백만원', '').replace('백만', '').strip()
                try:
                    return int(num) * 1000000
                except:
                    return 0
            elif '만' in amt_str:
                num = amt_str.replace('만원', '').replace('만', '').strip()
                try:
                    return int(num) * 10000
                except:
                    return 0
            elif '천' in amt_str:
                num = amt_str.replace('천원', '').replace('천', '').strip()
                try:
                    return int(num) * 1000
                except:
                    return 0
            return 0
        
        val1 = parse_amount(amount1)
        val2 = parse_amount(amount2)
        
        if val1 > val2 and val1 > 0 and val2 > 0:
            ratio = val1 / val2
            adjust_items.append({
                'name': name1,
                'current_amount': amount1,
                'recommended_amount': amount2,
                'current_value': val1,
                'recommended_value': val2,
                'pre_save': pre1 - pre2,
                'post_save': post1 - post2,
                'ratio': ratio
            })

# 최남숙님만 있는 특약 중 제거 권장
ws_only1 = wb_comp['최남숙님만_있는_특약']
remove_items = []

remove_candidates = {
    '교통상해후유장해': '기본 상해보장과 중복 가능',
    '깁스치료담보': '소액 보장, 효율성 낮음',
    '편마비진단': '필요성 낮음',
    '특정귀여지럼증진단': '필요성 낮음',
    '화상수술Ⅱ': '기본 보장으로 충분할 수 있음',
    '골절수술Ⅱ': '기본 보장으로 충분할 수 있음',
    '5대골절수술Ⅱ': '기본 보장으로 충분할 수 있음',
    '암수술Ⅱ': '암진단 특약과 중복 가능',
}

high_premium_remove = [
    '상해입원수술Ⅱ',
    '상해통원수술Ⅱ',
    '질병입원수술Ⅱ',
    '질병통원수술Ⅱ',
]

for row in ws_only1.iter_rows(min_row=2, values_only=True):
    if row[1]:
        name = str(row[1])
        pre = row[3] if isinstance(row[3], (int, float)) else 0
        post = row[4] if isinstance(row[4], (int, float)) else 0
        
        should_remove = False
        reason = ""
        
        for candidate, candidate_reason in remove_candidates.items():
            if candidate in name:
                should_remove = True
                reason = candidate_reason
                break
        
        # 고보험료 항목 체크
        if not should_remove:
            for high_prem in high_premium_remove:
                if high_prem in name and post >= 2500:
                    should_remove = True
                    reason = f"보험료 과도 (출생후 {post:,}원), 기본 보장으로 충분할 수 있음"
                    break
        
        if should_remove:
            remove_items.append({
                'name': name,
                'amount': row[2],
                'pre': pre,
                'post': post,
                'reason': reason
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

row += 1
ws1.cell(row=row, column=1, value="합계").font = Font(bold=True)
ws1.cell(row=row, column=3, value=total_pre_save).font = Font(bold=True)
ws1.cell(row=row, column=4, value=total_post_save).font = Font(bold=True)
ws1.cell(row=row, column=6, value=total_post_save).font = Font(bold=True)

# 시트2: 가입금액 조정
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
    ws2.cell(row=row, column=6, value=f"정헌진님보다 {item['ratio']:.1f}배 높음")
    total_pre_save2 += item['pre_save']
    total_post_save2 += item['post_save']
    row += 1

if adjust_items:
    row += 1
    ws2.cell(row=row, column=1, value="합계").font = Font(bold=True)
    ws2.cell(row=row, column=4, value=total_pre_save2).font = Font(bold=True)
    ws2.cell(row=row, column=5, value=total_post_save2).font = Font(bold=True)

if 'Sheet' in wb.sheetnames:
    wb.remove(wb['Sheet'])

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
print("최남숙님 보험 조정 권장사항 (최종)")
print("=" * 80)

print(f"\n【1. 제거 권장 항목】 ({len(remove_items)}개)")
print(f"출생전 절감: {total_pre_save:,}원")
print(f"출생후 절감: {total_post_save:,}원")
print("\n주요 제거 항목:")
for item in remove_items[:8]:
    print(f"  ✓ {item['name'][:55]}...")
    print(f"    출생후 {item['post']:,}원 절감 - {item['reason']}")

print(f"\n【2. 가입금액 조정 권장 항목】 ({len(adjust_items)}개)")
if adjust_items:
    print(f"출생전 절감: {total_pre_save2:,}원")
    print(f"출생후 절감: {total_post_save2:,}원")
    print("\n주요 조정 항목:")
    for item in adjust_items:
        print(f"  ✓ {item['name'][:55]}...")
        print(f"    {item['current_amount']} → {item['recommended_amount']}")
        print(f"    출생후 {item['post_save']:,}원 절감 (정헌진님보다 {item['ratio']:.1f}배 높음)")
else:
    print("  (가입금액 조정 권장 항목 없음)")

print(f"\n{'='*80}")
print(f"【총 절감 효과】")
print(f"{'='*80}")
print(f"제거 권장: 출생후 {total_post_save:,}원 절감")
print(f"가입금액 조정: 출생후 {total_post_save2:,}원 절감")
print(f"총 절감: 출생후 {total_post_save + total_post_save2:,}원 절감")
print(f"\n현재 보험료: 출생후 100,751원")
adjusted = 100751 - total_post_save - total_post_save2
print(f"조정 후 예상: 출생후 {adjusted:,}원")
print(f"목표 범위(5~6만원) 달성: {'✅' if adjusted <= 60000 else '❌ (추가 조정 필요)'}")

if adjusted > 60000:
    additional_needed = adjusted - 60000
    print(f"\n⚠️  추가로 약 {additional_needed:,}원 더 절감 필요")
    print(f"   → 고보험료 특약(120대질병수술, 5대기관질병수술 등) 추가 검토 권장")

print(f"\n✅ 상세 권장사항이 '{output_file}' 파일에 저장되었습니다!")

