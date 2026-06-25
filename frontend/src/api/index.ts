import axios from 'axios'

const api = axios.create({
  baseURL: '', // Vite Proxy 사용 (상대 경로)
  withCredentials: true, // 세션 쿠키 전송 허용
  xsrfCookieName: 'csrftoken',
  xsrfHeaderName: 'X-CSRFToken',
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status

    // 세션 만료 또는 미인증 → 로그인 페이지로 이동
    if (status === 401) {
      const currentPath = window.location.pathname
      if (currentPath !== '/login' && currentPath !== '/signup') {
        window.location.href = '/login'
      }
    }

    // 서버 오류는 콘솔에만 기록 (각 컴포넌트가 자체 catch로 UI 처리)
    if (status >= 500) {
      console.error(`[API ${status}]`, error.config?.url, error.response?.data)
    }

    return Promise.reject(error)
  },
)

export default api
