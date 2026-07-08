# 네이버 맛집 크롤러 - Naver REST API 버전

네이버 REST API를 사용하여 특정 도시의 동네별 맛집 정보를 수집하는 크롤러입니다.

> **프로젝트 상태**: ✅ STEP 1-7 완료 | 🔑 Naver REST API 연동 완료

---

## 📝 초기 설정 (필수!)

### 1️⃣ 의존성 설치

```bash
pip install -r requirements.txt
```

### 2️⃣ Naver API 키 발급받기

**https://developers.naver.com/ 에서 진행:**

1. 로그인 / 회원가입
2. 상단 메뉴 → **"내 애플리케이션"** 클릭
3. **"새로운 애플리케이션 등록"** 버튼 클릭
4. 다음과 같이 설정:
   - 애플리케이션 이름: `맛집크롤러` (자유)
   - 사용할 API: **"검색"** 선택
     - **"Local"** 체크 ✓ (매우 중요!)
   - 개발 환경: **"Web Dynamic & Server"** 선택
   - 이용약관 동의 ✓
   - **"등록"** 클릭
5. 등록 후 표시되는 화면에서:
   - **Client ID** 복사
   - **Client Secret** 복사

### 3️⃣ API 키 설정

#### 방법 A: 대화형 설정 (권장) ⭐

```bash
python setup_api_key.py
```

프롬프트에 따라 Client ID와 Secret을 입력하면 자동으로 `.env` 파일에 저장됩니다.

#### 방법 B: 직접 편집

`.env` 파일을 텍스트 에디터로 열어서:

```
NAVER_CLIENT_ID=your_actual_client_id_here
NAVER_CLIENT_SECRET=your_actual_client_secret_here
```

로 수정합니다.

---

## 🚀 사용 방법

### 테스트 (API 연동 확인)

```bash
python test_api.py
```

결과:
```
✓ 수집 성공: 100개 맛집

상위 5개:

  1. 광주첫마디한우
     카테고리: 한식
     주소: 광주 광산구 첨단로...
     전화: 062-123-4567
     URL: https://map.naver.com/...
```

### 실제 크롤링

```bash
# 광주광역시 맛집 검색
python main.py --city "광주광역시"

# 서울특별시 맛집 검색
python main.py --city "서울특별시"
```

### 실행 결과

```
output/광주광역시_맛집_20260708_143810.csv
```

이 CSV 파일을 엑셀로 열면 다음과 같은 형태입니다:

| name | category | dong | address | phone | url |
|------|----------|------|---------|-------|-----|
| 광주첫마디한우 | 한식 | 광산구 | 광주 광산구 첨단로... | 062-123-4567 | https://map.naver.com/... |
| 맛있는카페 | 카페 | 광산구 | 광주 광산구 월남로... | 062-234-5678 | https://map.naver.com/... |

---

## 📊 출력 파일

### CSV 파일 구조

```
{도시명}_맛집_{YYYYMMDDhhmmss}.csv
```

### 컬럼 설명

| 컬럼 | 설명 | 예시 |
|------|------|------|
| name | 맛집 상호명 | 광주첫마디한우 |
| category | 음식 카테고리 | 한식, 카페, 중식 |
| dong | 동네 | 광산구, 남구 |
| address | 지번 주소 | 광주 광산구 첨단동... |
| road_address | 도로명 주소 | 광주 광산구 첨단로... |
| phone | 전화번호 | 062-123-4567 |
| url | 네이버 맛집 페이지 | https://map.naver.com/... |

**URL 클릭 시 네이버 지도에서 맛집 상세 정보를 볼 수 있습니다!** ✅

---

## 🎯 지원하는 도시

- 광주광역시
- 서울특별시
- 대구광역시
- 대전광역시
- 부산광역시
- 인천광역시

### 도시 추가하기

`crawler/region.py` 파일을 열어서 `dong_list_by_city` 딕셔너리에 추가:

```python
dong_list_by_city = {
    "새로운도시": ["동1", "동2", "동3", ...],
    # 기존 도시들...
}
```

---

## ⚠️ 주의사항

### 보안

- **절대 .env 파일을 GitHub에 업로드하지 마세요**
- `.gitignore`에 이미 `.env`가 포함되어 있습니다
- Client Secret을 누구와도 공유하지 마세요

### API 한도

- **일일 100,000건** 요청 가능 (기본값)
- 한 번의 크롤링으로 도시당 최대 100개 검색 결과 수집
- 요청 사이에 자동으로 딜레이가 적용됩니다

### 기술적 주의

- 동네별로 순차 검색하므로 여러 도시는 시간이 소요됩니다
- 네트워크 에러 시 자동으로 재시도합니다 (최대 3회)

---

## 🔧 문제 해결

### "API 인증 실패 (401)" 오류

**원인**: Client ID/Secret이 잘못됨

**해결책**:
```bash
python setup_api_key.py
```

다시 설정하거나, Naver Developers에서 키 재확인

### "검색어 오류 (400)" 오류

**원인**: 도시명이 잘못되었거나 검색 불가능

**해결책**: 지원하는 도시 목록 확인 및 정확한 도시명 입력

### "요청 제한 (429)" 오류

**원인**: 일일 API 요청 한도 초과

**해결책**: 내일 다시 시도하거나, Naver Developers에서 한도 증가 신청

### CSV 파일이 생성되지 않음

**확인사항**:
1. API 키가 올바른지 확인: `python test_api.py`
2. 도시명이 정확한지 확인
3. `output/` 폴더 존재 확인

---

## 📝 예제

### 예제 1: 광주광역시 검색

```bash
python main.py --city "광주광역시"
```

**결과**: `output/광주광역시_맛집_*.csv` 생성
- 5개 동네 (광산구, 남구, 동구, 북구, 서구)
- 각 동네별로 최대 100개 맛집
- 약 2-3분 소요

### 예제 2: 파이프라인 검증 (Mock 데이터)

```bash
python test_pipeline.py
```

실제 API 없이 전체 파이프라인이 작동하는지 확인

---

## 📊 프로젝트 파일 구조

```
c:\apps\web_crawling\
├── crawler/
│   ├── __init__.py
│   ├── region.py          # 도시 → 동네 추출
│   ├── search.py          # Naver REST API 검색 ✅
│   └── parser.py          # 데이터 정규화
├── utils/
│   ├── __init__.py
│   └── csv_writer.py      # CSV 저장 (utf-8-sig)
├── main.py                # CLI 메인 스크립트
├── setup_api_key.py       # API 키 설정 헬퍼
├── test_api.py            # API 기능 테스트
├── test_pipeline.py       # 파이프라인 검증 (Mock)
├── .env                   # Naver API 키 (중요!)
├── .env.example           # 설정 템플릿
├── .gitignore             # .env 제외
├── requirements.txt       # 의존성
├── pyproject.toml
├── README.md              # 이전 문서
└── README_API.md          # 이 파일
```

---

## ✅ 검증 체크리스트

- [ ] Naver Developers에서 API 키 발급
- [ ] `python setup_api_key.py` 실행하여 .env 설정
- [ ] `python test_api.py` 실행하여 API 연동 확인
- [ ] `python main.py --city "광주광역시"` 실행
- [ ] `output/` 폴더에 CSV 파일 생성 확인
- [ ] 엑셀에서 CSV 열기 및 URL 클릭 테스트

모두 완료하면 **실제 맛집 데이터 크롤링 완료!** 🎉

---

## 📞 문의

문제가 발생하면:
1. `TEST_REPORT.md` 확인
2. `python test_api.py` 실행하여 API 상태 확인
3. .env 파일의 Client ID/Secret 재확인
