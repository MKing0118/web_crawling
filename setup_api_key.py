"""Naver API 키 설정 헬퍼"""
import os

print("=" * 70)
print("Naver API 키 설정")
print("=" * 70)
print("\n1. https://developers.naver.com/ 에서 API 키를 발급받으세요")
print("2. 아래에 키를 입력하세요\n")

client_id = input("Client ID 입력: ").strip()
client_secret = input("Client Secret 입력: ").strip()

if not client_id or not client_secret:
    print("\n❌ 입력이 비어있습니다")
    exit(1)

env_content = f"""# Naver API 설정
NAVER_CLIENT_ID={client_id}
NAVER_CLIENT_SECRET={client_secret}
"""

with open(".env", "w", encoding="utf-8") as f:
    f.write(env_content)

print(f"\n✓ .env 파일이 업데이트되었습니다!")
print(f"  - Client ID: {client_id[:20]}...")
print(f"  - Client Secret: {client_secret[:20]}...")

print("\n이제 다음 명령으로 테스트할 수 있습니다:")
print("  python main.py --city 광주광역시")
