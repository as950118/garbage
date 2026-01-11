#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook
from collections import defaultdict

# 두 파일 읽기
wb1 = load_workbook("최남숙_태아보험_정리.xlsx")
wb2 = load_workbook("정헌진님_태아보험_정리.xlsx")
wb_comp = load_workbook("보험_비교_결과.xlsx")

ws1 = wb1.active
ws2 = wb2.active
ws_only1 = wb_comp['최남숙님만_있는_특약']
ws_diff = wb_comp['보장금액_차이']

# 최남숙님 데이터
choe_items = []
for row in ws1.iter_rows(min_row=2, values_only=True):
    if row[0] and row[0] != '합계':
        choe_items.append({
            'num': row[0],
            'name': row[1],
            'amount': str(row[2]) if row[2] else '',
            'pre': row[3] if isinstance(row[3], (int, float)) else 0,
            'post': row[4] if isinstance(row[4], (int, float)) else 0
        })

# 정헌진님 데이터
jeong_items = []
for row in ws2.iter_rows(min_row=2, values_only=True):
    if row[0] and row[0] != '합계':
        jeong_items.append({
            'num': row[0],
            'name': row[1],
            'amount': str(row[2]) if row[2] else '',
            'pre': row[3] if isinstance(row[3], (int, float)) else 0,
            'post': row[4] if isinstance(row[4], (int, float)) else 0
        })

# 최남숙님만 있는 특약
only_choe = []
for row in ws_only1.iter_rows(min_row=2, values_only=True):
    if row[1]:
        only_choe.append({
            'name': row[1],
            'amount': row[2],
            'pre': row[3] if isinstance(row[3], (int, float)) else 0,
            'post': row[4] if isinstance(row[4], (int, float)) else 0
        })

# 보험료 차이 분석
print("=" * 80)
print("최남숙님 보험료가 비싼 이유 분석")
print("=" * 80)

# 1. 최남숙님만 있는 특약들의 보험료
only_choe_pre = sum(item['pre'] for item in only_choe)
only_choe_post = sum(item['post'] for item in only_choe)

print(f"\n【1. 최남숙님만 있는 특약】 ({len(only_choe)}개)")
print(f"출생전: {only_choe_pre:,}원 ({only_choe_pre/86769*100:.1f}%)")
print(f"출생후: {only_choe_post:,}원 ({only_choe_post/100751*100:.1f}%)")

# 고보험료 항목 상위 10개
high_premium = sorted(only_choe, key=lambda x: x['post'], reverse=True)[:10]
print(f"\n고보험료 특약 Top 10:")
for i, item in enumerate(high_premium, 1):
    print(f"  {i}. {item['name'][:50]}...")
    print(f"     출생후 {item['post']:,}원")

# 2. 가입금액이 높은 항목들
print(f"\n【2. 가입금액이 정헌진님보다 높은 항목】")
diff_items = []
for row in ws_diff.iter_rows(min_row=2, values_only=True):
    if row[0]:
        amount1 = str(row[2])
        amount2 = str(row[3])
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
            return 0
        
        val1 = parse_amount(amount1)
        val2 = parse_amount(amount2)
        
        if val1 > val2 and val1 > 0:
            diff_items.append({
                'name': row[0],
                'amount1': amount1,
                'amount2': amount2,
                'post1': post1,
                'post2': post2,
                'ratio': val1 / val2 if val2 > 0 else 0
            })

total_diff_post = sum(item['post1'] - item['post2'] for item in diff_items)
print(f"총 {len(diff_items)}개 항목")
print(f"출생후 보험료 차이: {total_diff_post:,}원")

for item in sorted(diff_items, key=lambda x: x['post1'] - x['post2'], reverse=True)[:5]:
    print(f"\n  - {item['name'][:50]}...")
    print(f"    가입금액: {item['amount1']} vs {item['amount2']} ({item['ratio']:.1f}배)")
    print(f"    보험료 차이: {item['post1'] - item['post2']:+,}원")

# 3. 특약 개수 비교
print(f"\n【3. 특약 개수 비교】")
print(f"최남숙님: {len(choe_items)}개 특약")
print(f"정헌진님: {len(jeong_items)}개 특약")
print(f"차이: {len(choe_items) - len(jeong_items)}개 (최남숙님이 {len(choe_items) - len(jeong_items)}개 더 많음)")

# 4. 카테고리별 보험료 분석
print(f"\n【4. 카테고리별 보험료 분석 (최남숙님만 있는 특약)】")

categories = {
    '수술 관련': ['수술', '로봇', '이식수술'],
    '입원/통원': ['입원', '통원'],
    '암 관련': ['암', '항암', '호르몬'],
    '질병 관련': ['질병', '120대', '다발성'],
    '상해 관련': ['상해', '골절', '화상', '교통'],
    '기타': []
}

category_premium = defaultdict(lambda: {'count': 0, 'pre': 0, 'post': 0})

for item in only_choe:
    categorized = False
    for cat, keywords in categories.items():
        if cat == '기타':
            continue
        for keyword in keywords:
            if keyword in item['name']:
                category_premium[cat]['count'] += 1
                category_premium[cat]['pre'] += item['pre']
                category_premium[cat]['post'] += item['post']
                categorized = True
                break
        if categorized:
            break
    if not categorized:
        category_premium['기타']['count'] += 1
        category_premium['기타']['pre'] += item['pre']
        category_premium['기타']['post'] += item['post']

for cat in sorted(category_premium.keys(), key=lambda x: category_premium[x]['post'], reverse=True):
    data = category_premium[cat]
    if data['count'] > 0:
        print(f"  {cat}: {data['count']}개, 출생후 {data['post']:,}원 ({data['post']/only_choe_post*100:.1f}%)")

# 5. 종합 분석
print(f"\n{'='*80}")
print(f"【종합 분석】")
print(f"{'='*80}")

total_choe_pre = sum(item['pre'] for item in choe_items)
total_choe_post = sum(item['post'] for item in choe_items)
total_jeong_pre = sum(item['pre'] for item in jeong_items)
total_jeong_post = sum(item['post'] for item in jeong_items)

print(f"\n최남숙님 보험료가 비싼 주요 이유:")
print(f"\n1. 최남숙님만 있는 특약: 출생후 {only_choe_post:,}원 ({only_choe_post/total_choe_post*100:.1f}%)")
print(f"   → {len(only_choe)}개의 추가 특약으로 인한 보험료 증가")

print(f"\n2. 가입금액이 높은 항목: 출생후 약 {total_diff_post:,}원 차이")
print(f"   → 같은 특약이라도 가입금액이 높아 보험료 증가")

print(f"\n3. 특약 개수 차이: 최남숙님 {len(choe_items)}개 vs 정헌진님 {len(jeong_items)}개")
print(f"   → {len(choe_items) - len(jeong_items)}개 더 많은 특약")

print(f"\n4. 고보험료 특약 집중:")
high_total = sum(item['post'] for item in high_premium[:5])
print(f"   → 상위 5개 특약만으로 출생후 {high_total:,}원 ({high_total/total_choe_post*100:.1f}%)")

print(f"\n5. 중복/불필요 특약:")
overlap_items = ['상해입원수술', '상해통원수술', '질병입원수술', '질병통원수술', 
                 '골절수술', '교통상해', '깁스치료', '암수술']
overlap_total = sum(item['post'] for item in only_choe 
                   if any(overlap in item['name'] for overlap in overlap_items))
print(f"   → 중복/불필요 특약으로 추정되는 항목: 출생후 약 {overlap_total:,}원")

print(f"\n{'='*80}")
print(f"【결론】")
print(f"{'='*80}")
print(f"최남숙님의 보험료가 비싼 이유는:")
print(f"1. 불필요한 특약이 많이 추가됨 ({len(only_choe)}개, {only_choe_post:,}원)")
print(f"2. 같은 특약도 가입금액이 과도하게 높게 설정됨")
print(f"3. 기본 보장과 중복되는 특약들이 포함됨")
print(f"4. 고보험료 특약들이 집중적으로 가입됨")
print(f"\n→ 특약을 선별하고 가입금액을 조정하면 보험료를 크게 절감할 수 있습니다.")

