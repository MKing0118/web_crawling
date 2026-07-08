"""Naver API 테스트"""
import logging
from crawler.search import search_restaurants

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("\n" + "=" * 60)
print("Naver API 테스트")
print("=" * 60 + "\n")

restaurants = search_restaurants("광산구", "맛집")

if restaurants:
    print(f"\n✓ 수집 성공: {len(restaurants)}개 맛집\n")
    print("상위 5개:")
    for i, r in enumerate(restaurants[:5], 1):
        print(f"\n  {i}. {r['name']}")
        print(f"     카테고리: {r['category']}")
        print(f"     주소: {r['address']}")
        if r['phone']:
            print(f"     전화: {r['phone']}")
        print(f"     URL: {r['url']}")
else:
    print("\n❌ API 키를 확인하세요")
    print("   1. setup_api_key.py 실행")
    print("   2. 또는 .env 파일 직접 편집")
