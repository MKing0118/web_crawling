"""네이버 지도 검색 로직"""
import time
import random
import logging
from typing import List, Dict, Optional
from playwright.sync_api import sync_playwright, Page

logger = logging.getLogger(__name__)


def search_restaurants(
    dong: str,
    category: str = "맛집",
    headless: bool = True,
    max_retries: int = 2
) -> List[Dict]:
    """
    Playwright로 네이버 지도에서 맛집 정보 수집

    Args:
        dong: 동네명 (예: "봉선동")
        category: 카테고리 (기본값: "맛집")
        headless: 헤드리스 모드 여부
        max_retries: 최대 재시도 횟수

    Returns:
        맛집 정보 리스트
    """
    restaurants = []
    retry_count = 0

    while retry_count < max_retries:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=headless)
                page = browser.new_page()

                logger.info(f"[{dong}] 네이버 지도 접속 중...")
                page.goto("https://map.naver.com", wait_until="networkidle", timeout=30000)
                time.sleep(2)

                search_query = f"{dong} {category}"
                logger.info(f"[{dong}] 검색어: {search_query}")

                try:
                    search_input = page.wait_for_selector(
                        "input[placeholder*='검색'], input.input_search, input[type='text']",
                        timeout=10000
                    )
                    search_input.fill(search_query)
                    time.sleep(random.uniform(1.0, 1.5))
                    search_input.press("Enter")
                    time.sleep(3)

                    page.wait_for_load_state("networkidle")

                except Exception as e:
                    logger.error(f"[{dong}] 검색창을 찾을 수 없습니다: {e}")
                    browser.close()
                    retry_count += 1
                    if retry_count < max_retries:
                        time.sleep(random.uniform(2, 4))
                    continue

                try:
                    last_count = 0
                    scroll_count = 0
                    max_scroll = 15

                    while scroll_count < max_scroll:
                        try:
                            items = page.locator("div.item_restaurant, div.item_cafe, li.item_restaurant").all()
                            current_count = len(items)

                            if current_count == last_count:
                                scroll_count += 1
                            else:
                                scroll_count = 0
                                last_count = current_count

                            logger.info(f"[{dong}] 발견된 항목: {current_count}개")

                            page.evaluate("""
                                const list = document.querySelector('.list_scroll') ||
                                           document.querySelector('.item_scroll') ||
                                           document.querySelector('div.api_cs_scroll');
                                if (list) list.scrollTop = list.scrollHeight;
                            """)

                            time.sleep(random.uniform(0.8, 1.5))

                        except Exception as e:
                            logger.debug(f"[{dong}] 스크롤 중 에러: {e}")
                            scroll_count += 1

                    items = page.locator("div.item_restaurant, div.item_cafe, li.item_restaurant").all()
                    logger.info(f"[{dong}] 최종 항목 수: {len(items)}개")

                    seen_urls = set()

                    for idx, item in enumerate(items[:50]):
                        try:
                            name = None
                            url = None
                            category_text = None

                            name_locator = item.locator("a.name, a.item_name, .name a, span.name")
                            if name_locator.count() > 0:
                                name = name_locator.first.text_content()

                            link_elem = item.locator("a[href*='place']")
                            if link_elem.count() > 0:
                                url = link_elem.first.get_attribute("href")

                            cat_locator = item.locator(".category, .item_category, .item_type")
                            if cat_locator.count() > 0:
                                category_text = cat_locator.first.text_content()

                            if name:
                                name = name.strip()
                                if url and url not in seen_urls:
                                    seen_urls.add(url)
                                    restaurant_data = {
                                        "name": name,
                                        "category": category_text.strip() if category_text else "맛집",
                                        "dong": dong,
                                        "url": url
                                    }
                                    restaurants.append(restaurant_data)

                        except Exception as e:
                            logger.debug(f"[{dong}] 항목 파싱 실패: {e}")
                            continue

                except Exception as e:
                    logger.error(f"[{dong}] 리스트 처리 중 에러: {e}")

                browser.close()
                logger.info(f"[{dong}] 수집 완료: {len(restaurants)}개")
                return restaurants

        except Exception as e:
            retry_count += 1
            logger.error(f"[{dong}] 검색 실패 (시도 {retry_count}/{max_retries}): {e}")
            if retry_count < max_retries:
                time.sleep(random.uniform(2, 5))
                continue
            else:
                logger.error(f"[{dong}] 최대 재시도 횟수 초과")
                return []

    return restaurants


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    restaurants = search_restaurants("봉선동", headless=False)
    print(f"\n수집된 맛집 수: {len(restaurants)}")
    for r in restaurants[:5]:
        print(r)
