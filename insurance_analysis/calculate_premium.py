#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook

# 최남숙님 파일 읽기
file1 = "최남숙_태아보험_정리.xlsx"
comparison_file = "보험_비교_결과.xlsx"

# 최남숙님 전체 데이터 읽기
wb1 = load_workbook(file1)
ws1 = wb1.active

# 전체 보험료 합계 찾기
total_pre_birth = 0
total_post_birth = 0

for row in ws1.iter_rows(min_row=2, values_only=True):
    if row[0] == '합계':
        total_pre_birth = row[3] if row[3] else 0
        total_post_birth = row[4] if row[4] else 0
        break
    elif row[0] and isinstance(row[0], (int, float)):
        if isinstance(row[3], (int, float)) and row[3] != '-':
            total_pre_birth += row[3]
        if isinstance(row[4], (int, float)) and row[4] != '-':
            total_post_birth += row[4]

print(f"최남숙님 현재 전체 보험료:")
print(f"  출생전: {total_pre_birth:,}원")
print(f"  출생후: {total_post_birth:,}원")

# 최남숙님만 있는 특약 목록 읽기
wb_comp = load_workbook(comparison_file)
ws_only1 = wb_comp['최남숙님만_있는_특약']

only1_pre_birth = 0
only1_post_birth = 0
only1_items = []

for row in ws_only1.iter_rows(min_row=2, values_only=True):
    if row[1]:  # 담보명이 있으면
        pre = row[3] if len(row) > 3 else 0
        post = row[4] if len(row) > 4 else 0
        
        # 보험료 값 처리
        if isinstance(pre, (int, float)):
            only1_pre_birth += pre
        elif pre == '-':
            pass
        else:
            try:
                only1_pre_birth += int(str(pre).replace(',', ''))
            except:
                pass
        
        if isinstance(post, (int, float)):
            only1_post_birth += post
        elif post == '-':
            pass
        else:
            try:
                only1_post_birth += int(str(post).replace(',', ''))
            except:
                pass
        
        only1_items.append({
            'name': row[1],
            'pre': pre,
            'post': post
        })

print(f"\n최남숙님만 있는 특약 보험료:")
print(f"  출생전: {only1_pre_birth:,}원")
print(f"  출생후: {only1_post_birth:,}원")
print(f"  항목 수: {len(only1_items)}개")

# 제거 후 보험료 계산
remaining_pre_birth = total_pre_birth - only1_pre_birth
remaining_post_birth = total_post_birth - only1_post_birth

print(f"\n{'='*80}")
print(f"최남숙님만 있는 특약 제거 후 보험료:")
print(f"{'='*80}")
print(f"  출생전: {remaining_pre_birth:,}원 (기존 {total_pre_birth:,}원 - {only1_pre_birth:,}원)")
print(f"  출생후: {remaining_post_birth:,}원 (기존 {total_post_birth:,}원 - {only1_post_birth:,}원)")
print(f"\n  절감액:")
print(f"    출생전: {only1_pre_birth:,}원 ({only1_pre_birth/total_pre_birth*100:.1f}% 절감)")
print(f"    출생후: {only1_post_birth:,}원 ({only1_post_birth/total_post_birth*100:.1f}% 절감)")

# 정헌진님 보험료와 비교
wb2 = load_workbook("정헌진님_태아보험_정리.xlsx")
ws2 = wb2.active

jeong_pre_birth = 0
jeong_post_birth = 0

for row in ws2.iter_rows(min_row=2, values_only=True):
    if row[0] == '합계':
        jeong_pre_birth = row[3] if row[3] else 0
        jeong_post_birth = row[4] if row[4] else 0
        break
    elif row[0] and isinstance(row[0], (int, float)):
        if isinstance(row[3], (int, float)) and row[3] != '-':
            jeong_pre_birth += row[3]
        if isinstance(row[4], (int, float)) and row[4] != '-':
            jeong_post_birth += row[4]

print(f"\n{'='*80}")
print(f"정헌진님 보험료 (비교용):")
print(f"{'='*80}")
print(f"  출생전: {jeong_pre_birth:,}원")
print(f"  출생후: {jeong_post_birth:,}원")

print(f"\n{'='*80}")
print(f"비교 요약:")
print(f"{'='*80}")
print(f"최남숙님 (특약 제거 후):")
print(f"  출생전: {remaining_pre_birth:,}원")
print(f"  출생후: {remaining_post_birth:,}원")
print(f"\n정헌진님:")
print(f"  출생전: {jeong_pre_birth:,}원")
print(f"  출생후: {jeong_post_birth:,}원")
print(f"\n차이:")
print(f"  출생전: {remaining_pre_birth - jeong_pre_birth:+,}원")
print(f"  출생후: {remaining_post_birth - jeong_post_birth:+,}원")

