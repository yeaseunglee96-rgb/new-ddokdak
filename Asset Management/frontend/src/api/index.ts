import axios from 'axios'

const api = axios.create({
  baseURL: '', // Vite Proxy 사용 (상대 경로)
  withCredentials: true, // 세션 쿠키 전송 허용
  xsrfCookieName: 'csrftoken',
  xsrfHeaderName: 'X-CSRFToken',
})

export default api
