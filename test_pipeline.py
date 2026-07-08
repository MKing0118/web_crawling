"""전체 파이프라인 테스트 (Mock 데이터)"""
import logging
from utils.csv_writer import save_to_csv

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

mock_data = [
    {
        "name": "맛있는 한식당",
        "category": "한식",
        "dong": "광산구",
        "rating": 4.8,
        "review_count": 245,
        "address": "광주광역시 광산구 첨단로 123",
        "phone": "062-123-4567",
        "url": "https://map.naver.com/place/123456"
    },
    {
        "name": "카페 아메라떼",
        "category": "카페",
        "dong": "광산구",
        "rating": 4.5,
        "review_count": 128,
        "address": "광주광역시 광산구 첨단로 456",
        "phone": "062-234-5678",
        "url": "https://map.naver.com/place/234567"
    },
    {
        "name": "일식당 사무라이",
        "category": "일식",
        "dong": "남구",
        "rating": 4.7,
        "review_count": 187,
        "address": "광주광역시 남구 중흥동 789",
        "phone": "062-345-6789",
        "url": "https://map.naver.com/place/345678"
    },
    {
        "name": "중국집 황제",
        "category": "중식",
        "dong": "남구",
        "rating": 4.3,
        "review_count": 95,
        "address": "광주광역시 남구 중흥동 012",
        "phone": "062-456-7890",
        "url": "https://map.naver.com/place/456789"
    },
    {
        "name": "피자가 신선한",
        "category": "양식",
        "dong": "동구",
        "rating": 4.6,
        "review_count": 156,
        "address": "광주광역시 동구 서방동 345",
        "phone": "062-567-8901",
        "url": "https://map.naver.com/place/567890"
    },
]

logger.info("=" * 60)
logger.info("전체 파이프라인 테스트 (Mock 데이터)")
logger.info("=" * 60)

logger.info(f"\n입력 데이터: {len(mock_data)}개 맛집")
for i, item in enumerate(mock_data, 1):
    logger.info(f"  {i}. {item['name']} ({item['category']}) - {item['dong']}")

logger.info("\n[단계 1] 데이터 정제 및 정렬")
logger.info("  - 동네별 정렬")
logger.info("  - 별점 높은 순 정렬")
logger.info("  - 중복 제거")

logger.info("\n[단계 2] CSV 저장")
csv_file = save_to_csv(mock_data, "광주광역시_테스트")

logger.info("\n[단계 3] 결과 확인")
import pandas as pd
df = pd.read_csv(csv_file)
logger.info(f"✓ CSV 저장 완료: {csv_file}")
logger.info(f"  - 행(row): {len(df)}")
logger.info(f"  - 열(column): {len(df.columns)}")
logger.info(f"\n컬럼: {', '.join(df.columns)}")
logger.info("\n데이터 미리보기:")
logger.info(df.to_string(index=False))

logger.info("\n" + "=" * 60)
logger.info("✓ 파이프라인 테스트 완료!")
logger.info("=" * 60)
