#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pdfplumber
import re

pdf_path = "정헌진님 태아 굿앤굿어린이종합보험Q(출생전 67,080원, 출생후 49,750원).pdf"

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
            for row_idx, row in enumerate(table[:10], 1):  # 처음 10행만 출력
                print(f"  행 {row_idx}: {row}")
            if len(table) > 10:
                print(f"  ... (총 {len(table)}행 중 10행만 표시)")
        
        # 텍스트 추출도 시도
        print("\n" + "="*80)
        print("텍스트 추출:")
        for page_num, page in enumerate(pdf.pages[:3], 1):  # 처음 3페이지만
            text = page.extract_text()
            if text:
                print(f"\n페이지 {page_num}:")
                print(text[:500])  # 처음 500자만
                
except Exception as e:
    print(f"오류 발생: {e}")
    import traceback
    traceback.print_exc()

