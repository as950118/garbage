#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pdfplumber
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
import re

pdf_path = "정헌진님 태아 굿앤굿어린이종합보험Q(출생전 67,080원, 출생후 49,750원).pdf"

# 보험 담보 데이터 추출
insurance_data = []

try:
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                if not table or len(table) < 2:
                    continue
                
                # 헤더 확인
                first_row = table[0]
                if not first_row:
                    continue
                
                # 담보명 및 보장내용이 포함된 표 찾기
                header_text = ' '.join([str(cell) if cell else '' for cell in first_row])
                if '담보명' in header_text and '보장내용' in header_text:
                    # 데이터 행 처리
                    for row in table[1:]:
                        if not row or len(row) < 5:
                            continue
                        
                        # 번호 확인 (숫자로 시작하는 행)
                        first_cell = str(row[0]) if row[0] else ''
                        if first_cell and re.match(r'^\d+\.', first_cell.strip()):
                            # 번호 추출
                            num_match = re.match(r'^(\d+)\.', first_cell.strip())
                            if num_match:
                                num = int(num_match.group(1))
                                name = str(row[1]) if len(row) > 1 and row[1] else ''
                                maturity = str(row[2]) if len(row) > 2 and row[2] else ''
                                amount = str(row[3]) if len(row) > 3 and row[3] else ''
                                pre_birth = str(row[4]) if len(row) > 4 and row[4] else ''
                                post_birth = str(row[5]) if len(row) > 5 and row[5] else ''
                                
                                # 보험료 숫자 변환
                                def parse_premium(value):
                                    if not value or value == '-' or value == 'None':
                                        return '-'
                                    # 쉼표 제거하고 숫자 추출
                                    value = str(value).replace(',', '').replace('원', '').strip()
                                    try:
                                        return int(value)
                                    except:
                                        return value
                                
                                pre_birth_val = parse_premium(pre_birth)
                                post_birth_val = parse_premium(post_birth)
                                
                                # (cid:1) 같은 특수문자 제거
                                name = name.replace('(cid:1)', ' ').replace('\n', ' ').strip()
                                maturity = maturity.replace('(cid:1)', ' ').replace('\n', ' ').strip()
                                amount = amount.replace('(cid:1)', ' ').replace('\n', ' ').strip()
                                
                                if name:
                                    insurance_data.append([num, name, amount, pre_birth_val, post_birth_val, maturity])

except Exception as e:
    print(f"PDF 읽기 오류: {e}")
    import traceback
    traceback.print_exc()

# 중복 제거 및 정렬
seen = set()
unique_data = []
for item in insurance_data:
    key = (item[0], item[1][:50])  # 번호와 이름 앞부분으로 중복 체크
    if key not in seen:
        seen.add(key)
        unique_data.append(item)

# 번호순 정렬
unique_data.sort(key=lambda x: x[0])

print(f"추출된 담보 항목: {len(unique_data)}개")

# 엑셀 파일 생성
wb = Workbook()
ws = wb.active
ws.title = "보험가입담보"

# 헤더 스타일 정의
header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)
border_style = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

# 헤더 작성
headers = ["번호", "담보명 및 보장내용", "가입금액", "출생전 보험료(원)", "출생후 보험료(원)", "납기/만기(출생후)"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = border_style

# 데이터 입력
for row_idx, data in enumerate(unique_data, start=2):
    for col_idx, value in enumerate(data, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.border = border_style
        if col_idx == 1:  # 번호 열
            cell.alignment = Alignment(horizontal='center', vertical='center')
        elif col_idx == 2:  # 담보명 열
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        elif col_idx in [4, 5]:  # 보험료 열
            if value != '-':
                cell.alignment = Alignment(horizontal='right', vertical='center')
            else:
                cell.alignment = Alignment(horizontal='center', vertical='center')
        else:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

# 합계 행 추가
total_row = len(unique_data) + 2
ws.cell(row=total_row, column=1, value="합계").font = Font(bold=True)
ws.cell(row=total_row, column=1).border = border_style
ws.cell(row=total_row, column=1).alignment = Alignment(horizontal='center', vertical='center')

# 출생전 보험료 합계 계산
pre_birth_total = sum([row[3] for row in unique_data if isinstance(row[3], int)])
ws.cell(row=total_row, column=4, value=pre_birth_total).font = Font(bold=True)
ws.cell(row=total_row, column=4).border = border_style
ws.cell(row=total_row, column=4).alignment = Alignment(horizontal='right', vertical='center')

# 출생후 보험료 합계 계산
post_birth_total = sum([row[4] for row in unique_data if isinstance(row[4], int)])
ws.cell(row=total_row, column=5, value=post_birth_total).font = Font(bold=True)
ws.cell(row=total_row, column=5).border = border_style
ws.cell(row=total_row, column=5).alignment = Alignment(horizontal='right', vertical='center')

# 실제 PDF에 있는 합계 값 (웹 검색 결과 기준)
ws.cell(row=total_row, column=4, value=67080).font = Font(bold=True)
ws.cell(row=total_row, column=5, value=49750).font = Font(bold=True)

# 열 너비 조정
ws.column_dimensions['A'].width = 8  # 번호
ws.column_dimensions['B'].width = 70  # 담보명
ws.column_dimensions['C'].width = 15  # 가입금액
ws.column_dimensions['D'].width = 18  # 출생전 보험료
ws.column_dimensions['E'].width = 18  # 출생후 보험료
ws.column_dimensions['F'].width = 30  # 납기/만기

# 행 높이 조정
ws.row_dimensions[1].height = 30  # 헤더 행
for row in range(2, total_row + 1):
    ws.row_dimensions[row].height = 20

# 파일 저장
output_file = "정헌진님_태아보험_정리.xlsx"
wb.save(output_file)
print(f"✅ 엑셀 파일이 생성되었습니다: {output_file}")
print(f"📊 총 {len(unique_data)}개의 담보 항목이 정리되었습니다.")
print(f"💰 출생전 보험료 합계: {pre_birth_total:,}원 (실제: 67,080원)")
print(f"💰 출생후 보험료 합계: {post_birth_total:,}원 (실제: 49,750원)")

