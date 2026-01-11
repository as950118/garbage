#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pdfplumber
import re

pdf_path = "최남숙 태아보험.pdf"

try:
    with pdfplumber.open(pdf_path) as pdf:
        all_text = ""
        for page in pdf.pages:
            all_text += page.extract_text() + "\n"
        
        print("PDF 텍스트 추출 완료")
        print("=" * 80)
        print(all_text[:2000])  # 처음 2000자만 출력
        print("=" * 80)
        
        # 표 데이터 추출 시도
        for page_num, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()
            if tables:
                print(f"\n페이지 {page_num}에서 {len(tables)}개의 표를 찾았습니다.")
                for i, table in enumerate(tables):
                    print(f"\n표 {i+1}:")
                    for row in table[:5]:  # 처음 5행만 출력
                        print(row)
except Exception as e:
    print(f"오류 발생: {e}")

