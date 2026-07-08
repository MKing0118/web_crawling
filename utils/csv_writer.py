"""CSV 저장 유틸리티"""
import os
import logging
from datetime import datetime
from typing import List, Dict
import pandas as pd

logger = logging.getLogger(__name__)


def save_to_csv(data: List[Dict], city: str) -> str:
    """
    맛집 데이터를 CSV 파일로 저장

    Args:
        data: 맛집 정보 리스트
        city: 도시명

    Returns:
        저장된 파일 경로
    """
    os.makedirs("output", exist_ok=True)

    df = pd.DataFrame(data)

    df = df.drop_duplicates(subset=["name", "dong"], keep="first")

    if "rating" in df.columns:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        df = df.sort_values(
            ["dong", "rating"],
            ascending=[True, False],
            na_position="last"
        )
    else:
        df = df.sort_values("dong", ascending=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"output/{city}_맛집_{timestamp}.csv"

    df.to_csv(filename, encoding="utf-8-sig", index=False)
    logger.info(f"CSV 저장 완료: {filename}")

    unique_dongs = df["dong"].nunique()
    total_restaurants = len(df)

    summary = f"\n{'='*60}\n"
    summary += f"[OK] 수집 완료!\n"
    summary += f"  - 총 {unique_dongs}개 동네\n"
    summary += f"  - 총 {total_restaurants}개 맛집\n"
    summary += f"  - 저장 경로: {filename}\n"
    summary += f"{'='*60}\n"

    try:
        print(summary)
    except UnicodeEncodeError:
        logger.info(summary)

    return filename
