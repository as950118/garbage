#!/usr/bin/env python3
# -*- coding: utf-8 -*-

print("=" * 80)
print("태아보험 보험료 수준 분석")
print("=" * 80)

# 현재 보험료
choe_pre = 86769
choe_post = 100751
jeong_pre = 67080
jeong_post = 49750

print(f"\n【현재 보험료】")
print(f"최남숙님: 출생전 {choe_pre:,}원, 출생후 {choe_post:,}원")
print(f"정헌진님: 출생전 {jeong_pre:,}원, 출생후 {jeong_post:,}원")

print(f"\n【일반적인 태아보험 보험료 범위 (2025년 기준)】")
print(f"  - 추천 범위: 월 5~6만원대")
print(f"  - 평균 범위: 월 7~9만원")
print(f"  - 고액 범위: 월 10만원 이상")

print(f"\n【보험료 수준 평가】")
print(f"최남숙님:")
if choe_post <= 60000:
    level = "적정 수준"
elif choe_post <= 90000:
    level = "평균 수준"
elif choe_post <= 100000:
    level = "평균 상위 수준"
else:
    level = "고액 수준"
print(f"  출생후 {choe_post:,}원 → {level} (일반 추천 범위 초과)")

print(f"\n정헌진님:")
if jeong_post <= 60000:
    level = "적정 수준"
elif jeong_post <= 90000:
    level = "평균 수준"
else:
    level = "평균 상위 수준"
print(f"  출생후 {jeong_post:,}원 → {level} (일반 추천 범위 내)")

print(f"\n【비교 분석】")
print(f"최남숙님 보험료가 정헌진님보다:")
print(f"  - 출생전: {choe_pre - jeong_pre:+,}원 ({((choe_pre/jeong_pre)-1)*100:.1f}% 높음)")
print(f"  - 출생후: {choe_post - jeong_post:+,}원 ({((choe_post/jeong_post)-1)*100:.1f}% 높음)")

print(f"\n【결론】")
print(f"최남숙님의 출생후 보험료 {choe_post:,}원은:")
print(f"  ❌ 일반 추천 범위(5~6만원)보다 약 2배 높음")
print(f"  ⚠️  평균 범위(7~9만원) 상한선을 초과")
print(f"  ⚠️  정헌진님보다 약 2배 높음")
print(f"\n  → 보험료가 과도하게 높은 편입니다.")
print(f"  → 특약을 조정하여 보험료를 낮추는 것을 권장합니다.")

