"""네이버 맛집 크롤러 메인 실행"""
import argparse
import logging
import time
import sys
from tqdm import tqdm

from crawler.region import get_dong_list
from crawler.search import search_restaurants
from crawler.parser import enrich_with_rating
from utils.csv_writer import save_to_csv

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crawler.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def crawl_restaurants(
    city: str,
    headless: bool = True
):
    """
    메인 크롤링 함수

    Args:
        city: 도시명
        headless: 헤드리스 모드 여부
        limit_per_dong: 동네당 최대 수집 개수
    """
    logger.info(f"크롤링 시작: {city}")
    start_time = time.time()

    try:
        dongs = get_dong_list(city)
        logger.info(f"수집 대상 동네: {len(dongs)}개 - {', '.join(dongs)}")

        all_restaurants = []
        success_count = 0
        failed_count = 0

        for dong in tqdm(dongs, desc="동네 진행률"):
            try:
                logger.info(f"[{dong}] 맛집 검색 시작")
                restaurants = search_restaurants(dong, headless=headless)

                if restaurants:
                    all_restaurants.extend(restaurants)
                    success_count += 1
                    logger.info(f"[{dong}] {len(restaurants)}개 맛집 발견")
                else:
                    logger.warning(f"[{dong}] 검색 결과 없음")

            except Exception as e:
                failed_count += 1
                logger.error(f"[{dong}] 크롤링 실패: {e}")
                continue

        if all_restaurants:
            logger.info(f"상세정보 수집 중... (총 {len(all_restaurants)}개)")
            all_restaurants = enrich_with_rating(all_restaurants)

            csv_path = save_to_csv(all_restaurants, city)
            logger.info(f"CSV 저장 완료: {csv_path}")

        elapsed_time = time.time() - start_time
        logger.info(f"\n크롤링 완료!")
        logger.info(f"  - 소요 시간: {elapsed_time:.1f}초")
        logger.info(f"  - 성공한 동네: {success_count}개")
        logger.info(f"  - 실패한 동네: {failed_count}개")
        logger.info(f"  - 총 수집 맛집: {len(all_restaurants)}개")

    except Exception as e:
        logger.error(f"크롤링 중 예외 발생: {e}", exc_info=True)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="네이버 지도에서 도시별 맛집 정보를 수집하는 크롤러"
    )
    parser.add_argument(
        "--city",
        type=str,
        required=True,
        help='도시명 (예: "광주광역시")'
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        default=False,
        help="헤드리스 모드 실행 (기본값: False)"
    )
    parser.add_argument(
        "--limit-per-dong",
        type=int,
        default=30,
        help="동네당 최대 수집 개수 (기본값: 30)"
    )

    args = parser.parse_args()

    crawl_restaurants(
        city=args.city,
        headless=args.headless
    )


if __name__ == "__main__":
    main()
