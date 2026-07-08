"""소규모 테스트 스크립트"""
import sys
import logging
from crawler.region import get_dong_list
from crawler.search import search_restaurants

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    city = "광주광역시"
    logger.info(f"테스트 시작: {city}")

    try:
        dongs = get_dong_list(city)
        logger.info(f"대상 동네: {len(dongs)}개")

        test_dong = dongs[0]
        logger.info(f"\n[테스트] {test_dong}에서 맛집 5개 수집 시도...")

        restaurants = search_restaurants(test_dong, headless=True)

        if restaurants:
            logger.info(f"✓ 수집 성공: {len(restaurants)}개 맛집")
            for i, r in enumerate(restaurants[:3], 1):
                logger.info(f"  {i}. {r['name']} ({r['category']})")
        else:
            logger.warning(f"✗ 수집 실패: {test_dong}")

    except Exception as e:
        logger.error(f"테스트 실패: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
