"""도시 → 동네(행정동) 리스트 추출 모듈"""
import re
from typing import List


def normalize_dong_name(dong: str) -> str:
    """동 이름 정규화 (중복/오타 방지)"""
    dong = dong.strip()
    dong = re.sub(r'\s+', ' ', dong)
    return dong


def get_dong_list(city: str) -> List[str]:
    """
    입력된 도시명의 행정동 목록 반환

    Args:
        city: 도시명 (예: "광주광역시")

    Returns:
        행정동 목록
    """
    dong_list_by_city = {
        "광주광역시": [
            "광산구", "남구", "동구", "북구", "서구"
        ],
        "서울특별시": [
            "강남구", "강동구", "강북구", "강서구", "관악구",
            "광진구", "구로구", "금천구", "노원구", "도봉구",
            "동대문구", "동작구", "마포구", "성북구", "성동구",
            "서대문구", "서초구", "송파구", "양천구", "영등포구",
            "용산구", "중구", "중랑구"
        ],
        "대구광역시": [
            "남구", "달서구", "달성군", "동구", "북구", "서구", "수성구", "중구"
        ],
        "대전광역시": [
            "대덕구", "동구", "서구", "유성구", "중구"
        ],
        "부산광역시": [
            "강서구", "금정구", "남구", "동구", "동래구", "부산진구",
            "북구", "사상구", "사하구", "서구", "수영구", "연제구",
            "영도구", "중구"
        ],
        "인천광역시": [
            "계양구", "남동구", "동구", "미추홀구", "옹진군", "중구"
        ],
    }

    if city not in dong_list_by_city:
        raise ValueError(f"지원하지 않는 도시입니다: {city}")

    dongs = dong_list_by_city[city]
    return [normalize_dong_name(d) for d in dongs]


if __name__ == "__main__":
    city = "광주광역시"
    dongs = get_dong_list(city)
    print(f"\n{city} 행정동 목록:")
    for i, dong in enumerate(dongs, 1):
        print(f"  {i}. {dong}")
    print(f"\n총 {len(dongs)}개 행정동")
