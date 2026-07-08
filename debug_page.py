"""네이버 지도 페이지 구조 디버깅"""
import time
from playwright.sync_api import sync_playwright
from urllib.parse import quote

city = "광주광역시"
dong = "광산구"
category = "맛집"

search_query = f"{dong} {category}"
search_url = f"https://map.naver.com/v5/search/{quote(search_query)}"

print(f"검색 URL: {search_url}\n")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto(search_url, wait_until="domcontentloaded")
    time.sleep(5)

    html = page.content()

    with open("c:/apps/web_crawling/page_debug.html", "w", encoding="utf-8") as f:
        f.write(html)

    print("[OK] HTML saved: page_debug.html")

    all_items = page.locator("div, li, ul, a").all()
    print(f"전체 요소: {len(all_items)}개")

    divs = page.locator("div").all()
    print(f"div 요소: {len(divs)}개")

    potential_items = page.locator("[class*='item'], [class*='place'], [class*='result'], [class*='list']").all()
    print(f"잠재적 아이템: {len(potential_items)}개")

    for selector in [
        "div[class*='item_']",
        "li[class*='place']",
        "div[class*='search']",
        "div[role='option']",
        "div[role='listitem']"
    ]:
        items = page.locator(selector).all()
        print(f"  {selector}: {len(items)}개")

    browser.close()
