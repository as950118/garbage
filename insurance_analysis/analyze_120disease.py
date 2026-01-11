#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook

wb = load_workbook('최남숙_태아보험_정리.xlsx')
ws = wb.active

print('='*80)
print('120대질병수술 관련 특약 분석')
print('='*80)

items = []
for row in ws.iter_rows(min_row=2, values_only=True):
    if row[0] and row[0] != '합계' and row[1]:
        if '120대질병수술' in str(row[1]):
            items.append({
                'num': row[0],
                'name': row[1],
                'amount': row[2],
                'pre': row[3] if isinstance(row[3], (int, float)) else 0,
                'post': row[4] if isinstance(row[4], (int, float)) else 0
            })

total_pre = 0
total_post = 0
for item in items:
    print(f'\n{item["num"]}. {item["name"]}')
    print(f'   가입금액: {item["amount"]}')
    print(f'   출생전: {item["pre"]:,}원, 출생후: {item["post"]:,}원')
    total_pre += item['pre']
    total_post += item['post']

print(f'\n{"="*80}')
print(f'120대질병수술 특약 합계:')
print(f'  출생전: {total_pre:,}원')
print(f'  출생후: {total_post:,}원')
print(f'  항목 수: {len(items)}개')

# 정헌진님과 비교
wb2 = load_workbook('정헌진님_태아보험_정리.xlsx')
ws2 = wb2.active

jeong_items = []
for row in ws2.iter_rows(min_row=2, values_only=True):
    if row[0] and row[0] != '합계' and row[1]:
        if '120대질병수술' in str(row[1]):
            jeong_items.append({
                'num': row[0],
                'name': row[1],
                'amount': row[2],
                'pre': row[3] if isinstance(row[3], (int, float)) else 0,
                'post': row[4] if isinstance(row[4], (int, float)) else 0
            })

print(f'\n{"="*80}')
print(f'정헌진님의 120대질병수술 특약:')
if jeong_items:
    jeong_total_pre = sum(item['pre'] for item in jeong_items)
    jeong_total_post = sum(item['post'] for item in jeong_items)
    print(f'  출생전: {jeong_total_pre:,}원')
    print(f'  출생후: {jeong_total_post:,}원')
    print(f'  항목 수: {len(jeong_items)}개')
    print(f'\n차이: 최남숙님이 출생후 {total_post - jeong_total_post:+,}원 더 높음')
else:
    print(f'  정헌진님은 120대질병수술 특약이 없습니다.')

# 제거 시 효과
print(f'\n{"="*80}')
print(f'120대질병수술 특약 제거 시 효과:')
print(f'{"="*80}')
print(f'현재 보험료: 출생후 100,751원')
print(f'제거 후 예상: 출생후 {100751 - total_post:,}원')
print(f'절감액: 출생후 {total_post:,}원 ({total_post/100751*100:.1f}% 절감)')

# 기본 보장과의 관계 확인
print(f'\n{"="*80}')
print(f'기본 보장 확인:')
print(f'{"="*80}')

# 기본계약이나 질병수술 관련 기본 보장 확인
basic_items = []
for row in ws.iter_rows(min_row=2, values_only=True):
    if row[0] and row[0] != '합계' and row[1]:
        name = str(row[1])
        if ('기본계약' in name or '질병수술' in name) and '120대' not in name:
            basic_items.append({
                'num': row[0],
                'name': name
            })

if basic_items:
    print('기본 질병수술 관련 보장:')
    for item in basic_items[:5]:
        print(f'  {item["num"]}. {item["name"][:60]}...')
else:
    print('  기본 질병수술 보장 확인 필요')

print(f'\n{"="*80}')
print(f'결론:')
print(f'{"="*80}')
print(f'1. 120대질병수술 특약은 선택 사항입니다.')
print(f'2. 제거 시 출생후 {total_post:,}원 절감 가능 ({total_post/100751*100:.1f}%)')
print(f'3. 정헌진님은 이 특약이 없거나 적게 가입되어 있습니다.')
print(f'4. 기본 보장(질병수술Ⅲ 등)이 있다면 중복 가능성이 있습니다.')
print(f'\n→ 제거 권장: 보험료 절감 효과가 크고, 기본 보장으로 대체 가능할 수 있습니다.')

