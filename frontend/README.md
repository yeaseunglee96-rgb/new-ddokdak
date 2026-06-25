# 똑닥 프론트엔드 (Vue 3)

똑닥(Ddokdak)의 통합 사용자 화면입니다. 금융 초보자와 중장년층이 자산 현황, 금융상품, ETF/주식 정보, 퀴즈, 지식 그래프, AI Buddy를 한 흐름에서 사용할 수 있도록 구성했습니다.

---

## 기술 스택

- **Framework**: Vue 3, TypeScript, Vite
- **State/Routing**: Pinia, Vue Router
- **Styling**: Tailwind CSS v4, CSS
- **Visualization**: Chart.js, vue-chartjs, v-network-graph, D3-force
- **API Client**: axios
- **Icons**: lucide-vue-next

---

## 주요 화면

| 경로 | 화면 |
| :--- | :--- |
| `/` | 홈 |
| `/login`, `/signup`, `/profile/:username` | 인증/프로필 |
| `/assets`, `/assets/manage` | 자산 대시보드와 자산 관리 |
| `/diagnosis`, `/recommend` | 포트폴리오 진단과 추천 |
| `/quiz` | 금융 퀴즈 |
| `/graph` | 지식 그래프 |
| `/buddy`, `/buddy/news`, `/buddy/shop` | AI Buddy, 금융 뉴스, 상점 |
| `/finlife`, `/finlife/:type/:finPrdtCd`, `/finlife/banks` | 예금/적금 비교와 주변 은행 |
| `/etf`, `/etf/:ticker` | ETF/주식 조회와 상세 분석 |
| `/commodity` | 원자재 가격 |
| `/search`, `/video/:id`, `/saved`, `/channels` | 유튜브 학습 추천 |
| `/community`, `/community/:assetId`, `/community/:assetId/:postId` | 커뮤니티 |

일부 화면은 로그인 상태가 필요합니다.

---

## 실행 방법

```powershell
cd frontend
npm install
npm run dev
```

기본 주소: `http://localhost:5173`

백엔드는 `../skeleton`에서 `python manage.py runserver`로 먼저 실행합니다.

---

## 환경 변수

`.env.example`을 참고해 `.env`를 구성합니다.

대표 항목:
- 백엔드 API 기본 URL
- 지도/외부 서비스 연동 키
- 프론트엔드에서 사용하는 공개 설정값

---

## 빌드와 점검

```powershell
npm run build
npm run lint
```

빌드 결과물은 `dist/`에 생성됩니다.
