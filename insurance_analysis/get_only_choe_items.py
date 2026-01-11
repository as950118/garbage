#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook

comparison_file = "보험_비교_결과.xlsx"
wb_comp = load_workbook(comparison_file)
ws_only1 = wb_comp['최남숙님만_있는_특약']

items = []
for row in ws_only1.iter_rows(min_row=2, values_only=True):
    if row[1]:  # 담보명이 있으면
        items.append({
            'num': row[0],
            'name': row[1],
            'amount': row[2],
            'pre_birth': row[3],
            'post_birth': row[4]
        })

print("최남숙님만 있는 특약 목록:")
print("=" * 80)
for item in items:
    print(f"{item['num']}. {item['name']}")
    print(f"   가입금액: {item['amount']}, 출생전: {item['pre_birth']}, 출생후: {item['post_birth']}")

