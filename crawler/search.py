"""네이버 지도 검색 로직"""
import time
import random
import logging
from typing import List, Dict
from playwright.sync_api import sync_playwright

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

                search_query = f"{dong} {category}"
                logger.info(f"[{dong}] 검색어: {search_query}")

                try:
                    from urllib.parse import quote
                    search_url = f"https://map.naver.com/v5/search/{quote(search_query)}"
                    logger.info(f"[{dong}] 네이버 지도 접속: {search_url}")

                    page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
                    time.sleep(5)

                    try:
                        page.wait_for_load_state("networkidle", timeout=10000)
                    except:
                        logger.debug(f"[{dong}] networkidle 타임아웃 (무시)")

                except Exception as e:
                    logger.error(f"[{dong}] 페이지 로딩 중 에러: {e}")
                    browser.close()
                    retry_count += 1
                    if retry_count < max_retries:
                        time.sleep(random.uniform(2, 4))
                    continue

                try:
                    time.sleep(8)
                    try:
                        page.wait_for_load_state("networkidle", timeout=15000)
                    except:
                        time.sleep(5)

                    last_count = 0
                    scroll_count = 0
                    max_scroll = 10

                    while scroll_count < max_scroll:
                        try:
                            selectors = [
                                "div.item_restaurant",
                                "div.item_cafe",
                                "li.item_restaurant",
                                "div[class*='item_']",
                                "div[class*='PlaceLI']"
                            ]

                            items = []
                            for selector in selectors:
                                found = page.locator(selector).all()
                                if found:
                                    items.extend(found)
                                    break

                            current_count = len(items)
                            if current_count == last_count:
                                scroll_count += 1
                            else:
                                scroll_count = 0
                                last_count = current_count

                            logger.info(f"[{dong}] 발견된 항목: {current_count}개")

                            page.evaluate("""
                                const scrollers = [
                                    document.querySelector('.list_scroll'),
                                    document.querySelector('.item_scroll'),
                                    document.querySelector('div[class*="scroll"]'),
                                    document.querySelector('ul'),
                                    document.querySelector('.api_cs_scroll')
                                ];
                                for (let scroller of scrollers) {
                                    if (scroller) {
                                        scroller.scrollTop = scroller.scrollHeight;
                                        break;
                                    }
                                }
                            """)

                            time.sleep(random.uniform(0.8, 1.5))

                        except Exception as e:
                            logger.debug(f"[{dong}] 스크롤 중 에러: {e}")
                            scroll_count += 1

                    items = page.locator("div[class*='item_'], li[class*='item_']").all()
                    logger.info(f"[{dong}] 최종 항목 수: {len(items)}개")

                    if not items:
                        logger.warning(f"[{dong}] 적절한 셀렉터를 찾지 못했습니다. HTML 구조 확인 필요")
                        page_content = page.content()
                        logger.debug(f"페이지 HTML 길이: {len(page_content)}")

                    seen_urls = set()

                    for idx, item in enumerate(items[:50]):
                        try:
                            name = None
                            url = None
                            category_text = None

                            item_text = item.text_content()
                            if not item_text or len(item_text) < 2:
                                continue

                            name_candidates = [
                                ("a.name", None),
                                ("a.item_name", None),
                                (".name a", None),
                                ("span.name", None),
                                ("a[class*='name']", None),
                                ("a", "title"),
                                ("span", None),
                                (".item_title", None),
                                (".place-name", None)
                            ]

                            for selector, attr in name_candidates:
                                try:
                                    elem = item.locator(selector)
                                    if elem.count() > 0:
                                        if attr:
                                            name = elem.first.get_attribute(attr)
                                        else:
                                            name = elem.first.text_content()
                                        if name and len(name.strip()) > 1:
                                            break
                                except:
                                    continue

                            link_candidates = [
                                "a[href*='/place/']",
                                "a[href*='naver']",
                                "a[href]"
                            ]

                            for link_sel in link_candidates:
                                try:
                                    link_elem = item.locator(link_sel)
                                    if link_elem.count() > 0:
                                        url = link_elem.first.get_attribute("href")
                                        if url and url.startswith("http"):
                                            break
                                except:
                                    continue

                            cat_candidates = [
                                ".category",
                                ".item_category",
                                ".item_type",
                                "[class*='category']",
                                ".tag",
                                ".item_desc"
                            ]

                            for cat_sel in cat_candidates:
                                try:
                                    cat_elem = item.locator(cat_sel)
                                    if cat_elem.count() > 0:
                                        category_text = cat_elem.first.text_content()
                                        if category_text:
                                            break
                                except:
                                    continue

                            if name and len(name.strip()) > 1:
                                name = name.strip()
                                if url and url not in seen_urls:
                                    seen_urls.add(url)
                                    restaurant_data = {
                                        "name": name,
                                        "category": category_text.strip() if category_text else "맛집",
                                        "dong": dong,
                                        "url": url if url else ""
                                    }
                                    restaurants.append(restaurant_data)
                                    logger.debug(f"[{dong}] 추출: {name}")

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
