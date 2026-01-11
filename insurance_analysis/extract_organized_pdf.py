#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pdfplumber
import re

pdf_path = "최남숙 태아보험_organized.pdf"

try:
    with pdfplumber.open(pdf_path) as pdf:
        print(f"PDF 총 페이지 수: {len(pdf.pages)}\n")
        
        # 모든 페이지에서 표 추출
        all_tables = []
        for page_num, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()
            if tables:
                print(f"페이지 {page_num}에서 {len(tables)}개의 표를 찾았습니다.")
                all_tables.extend(tables)
        
        # 표 데이터 출력
        for table_idx, table in enumerate(all_tables, 1):
            print(f"\n표 {table_idx} (총 {len(table)}행):")
            for row_idx, row in enumerate(table[:15], 1):  # 처음 15행만 출력
                print(f"  행 {row_idx}: {row}")
            if len(table) > 15:
                print(f"  ... (총 {len(table)}행 중 15행만 표시)")
                
except Exception as e:
    print(f"오류 발생: {e}")
    import traceback
    traceback.print_exc()

