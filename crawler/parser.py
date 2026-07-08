"""상세페이지 파싱 모듈"""
import time
import random
import logging
from typing import Dict, List, Optional
from playwright.sync_api import Page

logger = logging.getLogger(__name__)


def get_rating_detail(place_url: str, page: Page, max_retries: int = 2) -> Dict:
    """
    맛집 상세 페이지에서 별점 및 상세정보 수집

    Args:
        place_url: 플레이스 URL
        page: Playwright Page 객체
        max_retries: 최대 재시도 횟수

    Returns:
        별점 및 상세정보 딕셔너리
    """
    result = {
        "rating": None,
        "review_count": 0,
        "address": None,
        "phone": None,
        "hours": None
    }

    retry_count = 0
    while retry_count < max_retries:
        try:
            page.goto(place_url, wait_until="networkidle", timeout=15000)
            time.sleep(random.uniform(1.0, 2.0))

            try:
                rating_elem = page.locator(".score").first
                if rating_elem.count() > 0:
                    result["rating"] = rating_elem.text_content().strip()
            except:
                pass

            try:
                review_elem = page.locator(".item_count")
                if review_elem.count() > 0:
                    result["review_count"] = review_elem.text_content().strip()
            except:
                pass

            try:
                address_elem = page.locator(".address")
                if address_elem.count() > 0:
                    result["address"] = address_elem.text_content().strip()
            except:
                pass

            try:
                phone_elem = page.locator(".phone")
                if phone_elem.count() > 0:
                    result["phone"] = phone_elem.text_content().strip()
            except:
                pass

            return result

        except Exception as e:
            retry_count += 1
            logger.warning(f"상세 페이지 로딩 실패 (시도 {retry_count}/{max_retries}): {e}")
            if retry_count >= max_retries:
                logger.error(f"상세 페이지 최대 재시도 횟수 초과: {place_url}")
                with open("failed_items.log", "a", encoding="utf-8") as f:
                    f.write(f"{place_url}\n")
            time.sleep(random.uniform(1, 3))

    return result


def enrich_with_rating(restaurant_list: List[Dict]) -> List[Dict]:
    """
    맛집 목록에 상세정보(별점 등) 추가

    Args:
        restaurant_list: 맛집 정보 리스트

    Returns:
        상세정보가 추가된 맛집 리스트
    """
    from playwright.sync_api import sync_playwright

    enriched_list = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for idx, restaurant in enumerate(restaurant_list, 1):
            logger.info(f"상세정보 수집: {idx}/{len(restaurant_list)} - {restaurant.get('name', 'N/A')}")

            if restaurant.get("url"):
                try:
                    detail = get_rating_detail(restaurant["url"], page)
                    restaurant.update(detail)
                except Exception as e:
                    logger.error(f"상세정보 수집 실패: {restaurant.get('name')} - {e}")

            time.sleep(random.uniform(0.5, 1.5))
            enriched_list.append(restaurant)

        browser.close()

    return enriched_list
