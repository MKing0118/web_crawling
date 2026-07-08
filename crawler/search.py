"""네이버 REST API를 사용한 맛집 검색"""
import os
import logging
import time
import random
import requests
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")

NAVER_API_URL = "https://openapi.naver.com/v1/search/local.json"


def validate_api_keys():
    """API 키 검증"""
    if not NAVER_CLIENT_ID or not NAVER_CLIENT_SECRET:
        raise ValueError(
            "Naver API 키가 설정되지 않았습니다.\n"
            "1. .env 파일 생성\n"
            "2. NAVER_CLIENT_ID와 NAVER_CLIENT_SECRET 입력\n"
            "3. https://developers.naver.com/ 에서 발급받기"
        )


def search_restaurants(
    dong: str,
    category: str = "맛집",
    headless: bool = True,
    max_retries: int = 3
) -> List[Dict]:
    """
    Naver REST API로 맛집 정보 수집

    Args:
        dong: 동네명 (예: "광산구")
        category: 카테고리 (기본값: "맛집")
        headless: 사용하지 않음 (호환성 유지)
        max_retries: 최대 재시도 횟수

    Returns:
        맛집 정보 리스트
    """
    try:
        validate_api_keys()
    except ValueError as e:
        logger.error(str(e))
        return []

    restaurants = []
    retry_count = 0
    start_index = 1

    while retry_count < max_retries:
        try:
            search_query = f"{dong} {category}"
            logger.info(f"[{dong}] 검색어: {search_query}")

            params = {
                "query": search_query,
                "display": 100,
                "start": start_index,
                "sort": "comment"
            }

            headers = {
                "X-Naver-Client-Id": NAVER_CLIENT_ID,
                "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
            }

            logger.info(f"[{dong}] API 요청 시작...")
            response = requests.get(
                NAVER_API_URL,
                params=params,
                headers=headers,
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                items = data.get("items", [])

                logger.info(f"[{dong}] 발견된 항목: {len(items)}개")

                for item in items:
                    try:
                        restaurant = {
                            "name": item.get("title", "").replace("<b>", "").replace("</b>", ""),
                            "category": item.get("category", "맛집"),
                            "dong": dong,
                            "address": item.get("address", ""),
                            "road_address": item.get("roadAddress", ""),
                            "phone": item.get("telephone", ""),
                            "url": item.get("link", ""),
                            "rating": None,
                            "review_count": 0
                        }

                        if restaurant["name"]:
                            restaurants.append(restaurant)
                            logger.debug(f"[{dong}] 추출: {restaurant['name']}")

                    except Exception as e:
                        logger.debug(f"[{dong}] 항목 파싱 실패: {e}")
                        continue

                logger.info(f"[{dong}] 총 {len(restaurants)}개 수집 완료")
                return restaurants

            elif response.status_code == 400:
                logger.error(f"[{dong}] 검색어 오류 (400)")
                break

            elif response.status_code == 401:
                logger.error(f"[{dong}] API 인증 실패 (401) - 키 확인 필요")
                logger.error("NAVER_CLIENT_ID와 NAVER_CLIENT_SECRET을 확인하세요")
                break

            elif response.status_code == 429:
                retry_count += 1
                wait_time = random.uniform(2, 5)
                logger.warning(f"[{dong}] 요청 제한 (429) - {wait_time:.1f}초 대기 후 재시도...")
                time.sleep(wait_time)
                continue

            else:
                logger.error(f"[{dong}] API 오류: {response.status_code}")
                retry_count += 1
                time.sleep(random.uniform(1, 3))
                continue

        except requests.exceptions.Timeout:
            retry_count += 1
            logger.warning(f"[{dong}] 타임아웃 (시도 {retry_count}/{max_retries})")
            time.sleep(random.uniform(1, 3))

        except requests.exceptions.RequestException as e:
            retry_count += 1
            logger.error(f"[{dong}] 요청 실패: {e} (시도 {retry_count}/{max_retries})")
            time.sleep(random.uniform(1, 3))

        except Exception as e:
            retry_count += 1
            logger.error(f"[{dong}] 예상치 못한 오류: {e}")
            time.sleep(random.uniform(1, 3))

    logger.warning(f"[{dong}] 최대 재시도 횟수 초과")
    return restaurants


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    restaurants = search_restaurants("광산구")
    print(f"\n수집된 맛집 수: {len(restaurants)}")
    for r in restaurants[:5]:
        print(f"  - {r['name']} ({r['category']}) - {r['address']}")
