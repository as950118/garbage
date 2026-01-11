#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import load_workbook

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
        
        if name:
            data.append({
                'num': num,
                'name': name,
                'amount': amount
            })
    
    return data

# 데이터 읽기
data1 = read_insurance_data(file1)
data2 = read_insurance_data(file2)

print("=" * 80)
print("특정 담보 검색")
print("=" * 80)

# 모아모아병개두수술담보 검색
print("\n1. 모아모아병개두수술담보 검색:")
print("\n최남숙님 파일:")
for item in data1:
    if '모아모아' in item['name'] or '개두수술' in item['name']:
        print(f"  번호: {item['num']}, 담보명: {item['name']}, 금액: {item['amount']}")

print("\n정헌진님 파일:")
for item in data2:
    if '모아모아' in item['name'] or '개두수술' in item['name']:
        print(f"  번호: {item['num']}, 담보명: {item['name']}, 금액: {item['amount']}")

# 어린이개홍심장수술담보 검색
print("\n2. 어린이개홍심장수술담보 검색:")
print("\n최남숙님 파일:")
for item in data1:
    if '개홍심장' in item['name'] or '어린이' in item['name'] and '심장' in item['name']:
        print(f"  번호: {item['num']}, 담보명: {item['name']}, 금액: {item['amount']}")

print("\n정헌진님 파일:")
for item in data2:
    if '개홍심장' in item['name'] or '어린이' in item['name'] and '심장' in item['name']:
        print(f"  번호: {item['num']}, 담보명: {item['name']}, 금액: {item['amount']}")

# 모든 담보명 출력 (비교용)
print("\n" + "=" * 80)
print("최남숙님 파일의 모든 담보명:")
print("=" * 80)
for item in data1:
    print(f"{item['num']:3d}. {item['name']}")

print("\n" + "=" * 80)
print("정헌진님 파일의 모든 담보명:")
print("=" * 80)
for item in data2:
    print(f"{item['num']:3d}. {item['name']}")

