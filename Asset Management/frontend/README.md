# 똑닥 자산관리 프론트엔드

`Asset Management` 폴더는 똑닥의 자산 등록·대시보드 기능을 분리해 개발한 모듈입니다. 통합 앱(`../../frontend`)에 합쳐진 자산관리 화면의 원형이며, Django 자산관리 백엔드(`../backend`)와 연동됩니다.

---

## 기술 스택

- **Framework**: Vue 3, TypeScript, Vite
- **State/Routing**: Pinia, Vue Router
- **Styling**: Tailwind CSS v4
- **Visualization**: Chart.js, vue-chartjs
- **API Client**: axios
- **Icons**: lucide-vue-next

---

## 주요 기능

- 로그인/회원 화면
- 자산 대시보드
- 자산 직접 등록 및 수정
- 업로드 이미지 기반 자산 입력 보조
- 자산 유형별 색상, 차트, 추이 시각화

---

## 실행 방법

### Backend
```powershell
cd "Asset Management\backend"
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

기본 주소: `http://localhost:8000`

### Frontend
```powershell
cd "Asset Management\frontend"
npm install
npm run dev
```

기본 주소: `http://localhost:5173`

---

## 빌드

```powershell
npm run build
```

빌드 결과물은 `dist/`에 생성됩니다.

---

## 참고

서비스 공식 명칭은 **똑닥(Ddokdak)** 입니다. 새 기능 개발과 문서화는 루트의 통합 프로젝트 구조(`skeleton`, `frontend`)를 기준으로 진행합니다.
