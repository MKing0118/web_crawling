# 네이버 맛집 크롤러

네이버 REST API를 사용하여 특정 도시의 동네별 맛집 정보를 수집하는 크롤러입니다.

> **프로젝트 상태**: ✅ STEP 1-7 완료 | 🔑 Naver REST API 연동 완료

## 기능

- 도시명 입력 → 해당 도시의 동/읍/면 단위로 맛집 검색
- 각 맛집의 상호명, 카테고리, 별점, 리뷰 수, 주소 등 수집
- CSV 파일로 동네별 정렬 및 별점 높은 순 저장

## 기술 스택

- **Python 3.11+**
- **Playwright** - 웹 크롤링
- **Pandas** - 데이터 처리 및 CSV 저장
- **tqdm** - 진행률 표시

## 설치

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. Playwright 브라우저 설치

```bash
playwright install chromium
```

## 사용법

### 기본 실행

```bash
python main.py --city "광주광역시"
```

### 옵션

- `--city` (필수): 도시명 (예: "광주광역시", "서울특별시")
- `--headless`: 헤드리스 모드 (기본값: False, 브라우저 화면 표시)

### 예제

```bash
# 헤드리스 모드로 실행
python main.py --city "부산광역시" --headless

# 브라우저 화면 보며 실행 (기본값)
python main.py --city "대구광역시"
```

## 출력

크롤링 완료 후 `output/` 폴더에 CSV 파일이 저장됩니다:

- 파일명: `{도시명}_맛집_{YYYYMMDDhhmmss}.csv`
- 컬럼: 동네, 상호명, 카테고리, 별점, 리뷰수, 주소, 전화번호, 영업시간, URL

## 로그

- `crawler.log`: 크롤링 과정의 상세 로그
- `failed_items.log`: 수집 실패한 항목 목록

## 주의사항

- 네이버의 과도한 요청 차단 방지를 위해 요청 사이에 랜덤 딜레이(1.5~3초)를 적용합니다
- 네이버 지도 페이지 구조 변경 시 셀렉터 업데이트가 필요할 수 있습니다
- 첫 실행 시 Playwright 브라우저 설치에 시간이 소요될 수 있습니다

## 지원하는 도시

- 광주광역시
- 서울특별시
- 대구광역시
- 대전광역시
- 부산광역시
- 인천광역시

(추가 도시는 `crawler/region.py`의 `dong_list_by_city` 딕셔너리에 행정동 목록을 추가하면 됩니다)
