import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './assets/css/main.css'

const app = createApp(App)

app.use(createPinia())
app.use(router)

// Vue 컴포넌트 렌더링/라이프사이클 에러 전역 캐치
app.config.errorHandler = (err, _instance, info) => {
  console.error('[Vue]', info, err)
}

app.mount('#app')
