# 작업 목록 — Guide 명세 격차 해소

> 출처: `Guide/관통프로젝트_종합_가이드.pdf`, `Guide/(26_0622) 관통템플릿_[파이썬]_[금융]_[15기]_[13회차].pdf`
> 상세 계획: `C:\Users\SSAFY\.claude\plans\soft-mixing-blanket.md`

## 현황 요약

| 요구사항 | 상태 |
|---|---|
| F1301 메인 페이지 | 완료 |
| F1302 회원 커스터마이징 | 완료 |
| F1303-1~3 예적금 저장/목록/상세 | 완료 |
| F1304 현물(금/은) 상품 시각화 | 완료 |
| F1305-1~2 관심종목(유튜브) | 완료 |
| F1306-1 근처 은행 검색(Kakao Maps) | 완료 |
| F1306-2 경로 안내(심화) | 후속 작업 |
| F1307 커뮤니티 CRUD | 완료 |
| F1308 프로필 페이지 | 완료 |
| F1309 금융 상품 추천 | 완료 |
| F1311 생성형 AI 활용(심화) | 부분 충족 |
| NF1301 README(ERD/아키텍처/AI활용) | 후속 작업 |

## 작업 목록

### [x] 1. commodity 앱 생성 및 금/은 데이터 적재 — 완료
- `skeleton/commodity` 앱 구현 확인됨 (`models.py`/`views.py`/`urls.py`/`migrations` 존재)

### [x] 2. 현물 상품 시각화 프론트엔드 구현 — 완료
- `frontend/src/views/commodity/CommodityPriceView.vue` 구현 확인됨

### [x] 3. 근처 은행 검색(Kakao Maps) 구현 — 완료
- `frontend/src/views/bank/BankMapView.vue`로 구현됨 (계획 시점 명세였던 `bankmap/` 경로 대신 `bank/` 경로 사용)

### [x] 4. 메인 페이지(F1301) 보완 — 완료
- `frontend/src/views/HomeView.vue` 구현 확인됨

## 후속 작업 (이번 범위 제외)
- F1306-2 경로 안내 (Kakao Mobility API, 심화 — 별도 키 승인 필요)
- NF1301 README 갱신 (ERD, 아키텍처, 추천 알고리즘 설명, 생성형 AI 활용 내용) — 핵심 기능 완료 후 일괄 작성

## 검증 방법
1. `python manage.py loaddata commodity_prices` → `runserver` → `/commodity/api/prices/?asset=gold` 응답 확인
2. `npm run dev` → `/commodity`(날짜 필터·차트·빈 데이터 안내), `/bankmap`(주소 검색→마커), `/`(카드 이동) 직접 확인
3. 브라우저 콘솔/네트워크 탭에서 Kakao SDK 로드 오류, API 키 누락 여부 확인
4. 
