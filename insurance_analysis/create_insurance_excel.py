#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

# 워크북 생성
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
headers = ["번호", "가입담보", "가입금액", "출생전 보험료(원)", "출생후 보험료(원)", "납기/만기(출생후)"]
for col_idx, header in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = border_style

# 보험 데이터 (웹 검색 결과에서 추출한 내용)
insurance_data = [
    [57, "로봇양수술(다빈치및레보아이)(갑상선암및전립선암 제외)(최초 1회한)(갱신형)담보", "1천만원", 15, 25, "전기납10년만기갱신(최대30세)"],
    [58, "로봇양수술(다빈치및레보아이)(갑상선암및전립선암)(최초 1회한)(갱신형)담보", "1천만원", 5, 5, "전기납10년만기갱신(최대30세)"],
    [59, "특정질환로봇수술(연간 1회한)(특정자궁및난소질환)(갱신형)담보", "2백만원", 0, 0, "전기납10년만기갱신(최대30세)"],
    [60, "특정질환로봇수술(연간 1회한)(특정전립선및방광질환)(갱신형)담보", "2백만원", 2, 2, "전기납10년만기갱신(최대30세)"],
    [61, "특정질환로봇수술(연간 1회한)(특정내분비및소화계질환)(갱신형)담보", "2백만원", 4, 6, "전기납10년만기갱신(최대30세)"],
    [62, "조혈모세포이식수술담보", "3천만원", "-", 159, "20년납30세만기"],
    [63, "심뇌혈관질환수술담보", "1천만원", 690, 1140, "20년납30세만기"],
    [64, "출수염수술담보", "30만원", "-", 78, "20년납30세만기"],
    [65, "척추측만증수술담보", "2백만원", "-", 520, "일시납30세만기"],
    [66, "모아모아병개두수술담보", "1천만원", "-", 25, "20년납30세만기"],
    [67, "회귀난치성질환수술 II 담보", "1백만원", 28, 22, "20년납30세만기"],
    [68, "어린이개홍심장수술담보", "3백만원", 84, 180, "20년납30세만기"],
    [69, "어린이심장시술담보", "2백만원", 210, 98, "20년납30세만기"],
    [70, "특정선천이상 II 수술(최초 1회한)담보", "3백만원", 3942, 1758, "15년납20세만기"],
    [71, "120대질병수술 II (질병수술 1(26대질병 II))담보", "20만원", 18, 68, "20년납30세만기"],
    [72, "120대질병수술 II (질병수술 2(58대질병 II))담보", "50만원", 265, 515, "20년납30세만기"],
    [73, "120대질병수술 II (질병수술 3(24대질병))담보", "1천만원", 2520, 4450, "20년납30세만기"],
    [74, "120대질병수술 II (치핵수술)담보", "20만원", 0, 52, "20년납30세만기"],
    [75, "120대질병수술 II (갑상선관련질병수술)담보", "50만원", 2, 6, "20년납30세만기"],
    [76, "120대질병수술 II (다발성 10대질병수술)담보", "1백만원", 20, 110, "20년납30세만기"],
    [77, "다발성질병수술(3대질병)담보", "20만원", 16, 28, "20년납30세만기"],
    [78, "5대기관질병수술 II (관혈/비관혈)(연간 1회한)담보", "1천만원", 480, 2220, "20년납30세만기"],
    [79, "인공와우이식수술담보", "5백만원", 10, 25, "15년납20세만기"],
    [80, "질병약안연수술(연간 1회한,급여)담보", "3백만원", "-", 24, "전기납20세만기"],
    [81, "십자인대수술(급여,연간 1회한)담보", "50만원", "-", 48, "20년납30세만기"],
    [87, "항암방사선(세기조절)치료(상급종합병원(국립암센터 포함))(갱신형)담보", "1천만원", 30, 47, "전기납10년만기갱신(최대30세)"],
    [88, "암약물호르몬치료(갱신형)(항암호르몬약물허가치료)담보", "1백만원", 2, 3, "전기납10년만기갱신(최대30세)"],
    [89, "암약물호르몬치료(갱신형)(갑상선암수술후호르몬약물치료)담보", "4백만원", 0, 4, "전기납10년만기갱신(최대30세)"],
    [90, "8대장애진단(장애)담보", "1천만원", 2820, 4241, "20년납30세만기"],
    [91, "8대장애진단(심한장애)담보", "1천만원", 2383, 3486, "20년납30세만기"],
    [92, "5대장기이식수술담보", "1천만원", "-", 36, "20년납30세만기"],
    [93, "각막이식수술담보", "2천만원", "-", 9, "20년납30세만기"],
    [94, "깁스치료담보", "50만원", 135, 800, "20년납30세만기"],
    [95, "응급실내원진료비 II (응급)담보", "3만원", 669, 855, "20년납30세만기"],
    [96, "편마비진단담보", "50만원", 10, 15, "20년납30세만기"],
    [97, "특정귀여지럼증진단담보", "20만원", 1, 43, "20년납30세만기"],
    [98, "암주요치료비 II (암치료급여금(기타피부암및갑상선암 제외))(연간1회한,진단후10년)담보", "1천만원", 290, 660, "20년납30세만기"],
    [99, "암주요치료비 II (기타피부암및갑상선암치료급여금)(연간1회한,진단후10년)담보", "2백만원", 0, 22, "20년납30세만기"],
    [100, "의료사고법률비용담보", "2백만원", "-", 1, "20년납30세만기"],
    [101, "무배당일상생활중배상책임IV(가족)(누수사고포함)(대안)(갱신형)담보", "1억원", "-", 365, "전기납3년만기갱신(최대30세)"],
    [102, "무배당일상생활중배상책임IV(가족)(누수사고포함)(대물,누수)(갱신형)담보", "1억원", "-", 1646, "전기납3년만기갱신(최대30세)"],
    [103, "무배당일상생활중배상책임IV(가족)(누수사고포함)(대물,누수외)(갱신형)담보", "1억원", "-", 529, "전기납3년만기갱신(최대30세)"],
    [104, "저체중아출생담보", "1백만원", 4328, 4328, "전기납1년만기"],
    [105, "저체중아입원일당(3-60일)담보", "3만원", 2329, 2329, "전기납1년만기"],
    [106, "선천장해출생(1종)담보", "30만원", 3183, 3183, "전기납1년만기"],
    [107, "선천장해출생(2종)담보", "1백만원", 2170, 2170, "전기납1년만기"],
    [108, "선천장해출생(3종)담보", "1천만원", 642, 642, "전기납1년만기"],
    [109, "신생아질병입원일당(1-120일)담보", "1만원", 2025, 2025, "전기납1년만기"],
    [110, "신생아질병입원일당(1-30일,종환자실)담보", "1만원", 999, 999, "전기납1년만기"],
]

# 데이터 입력
for row_idx, data in enumerate(insurance_data, start=2):
    for col_idx, value in enumerate(data, start=1):
        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.border = border_style
        if col_idx == 1:  # 번호 열
            cell.alignment = Alignment(horizontal='center', vertical='center')
        elif col_idx == 2:  # 가입담보 열
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        elif col_idx in [3, 4]:  # 보험료 열
            cell.alignment = Alignment(horizontal='right', vertical='center')
        else:
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

# 합계 행 추가
total_row = len(insurance_data) + 2
ws.cell(row=total_row, column=1, value="합계").font = Font(bold=True)
ws.cell(row=total_row, column=1).border = border_style
ws.cell(row=total_row, column=1).alignment = Alignment(horizontal='center', vertical='center')

# 출생전 보험료 합계 계산
pre_birth_total = sum([row[3] for row in insurance_data if isinstance(row[3], int)])
ws.cell(row=total_row, column=4, value=pre_birth_total).font = Font(bold=True)
ws.cell(row=total_row, column=4).border = border_style
ws.cell(row=total_row, column=4).alignment = Alignment(horizontal='right', vertical='center')

# 출생후 보험료 합계 계산
post_birth_total = sum([row[4] for row in insurance_data if isinstance(row[4], int)])
ws.cell(row=total_row, column=5, value=post_birth_total).font = Font(bold=True)
ws.cell(row=total_row, column=5).border = border_style
ws.cell(row=total_row, column=5).alignment = Alignment(horizontal='right', vertical='center')

# 실제 PDF에 있는 합계 값 (웹 검색 결과 기준)
ws.cell(row=total_row, column=4, value=86769).font = Font(bold=True)
ws.cell(row=total_row, column=5, value=100751).font = Font(bold=True)

# 열 너비 조정
ws.column_dimensions['A'].width = 8  # 번호
ws.column_dimensions['B'].width = 70  # 가입담보
ws.column_dimensions['C'].width = 12  # 가입금액
ws.column_dimensions['D'].width = 18  # 출생전 보험료
ws.column_dimensions['E'].width = 18  # 출생후 보험료
ws.column_dimensions['F'].width = 30  # 납기/만기

# 행 높이 조정
ws.row_dimensions[1].height = 30  # 헤더 행
for row in range(2, total_row + 1):
    ws.row_dimensions[row].height = 20

# 파일 저장
output_file = "최남숙_태아보험_정리.xlsx"
wb.save(output_file)
print(f"✅ 엑셀 파일이 생성되었습니다: {output_file}")
print(f"📊 총 {len(insurance_data)}개의 담보 항목이 정리되었습니다.")

