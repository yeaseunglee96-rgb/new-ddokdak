<template>
  <main class="login-page">
    <section class="login-card">
      <div class="login-header">
        <img :src="chatbotLogo" alt="Ddokdak Finance" class="brand-logo" />
        <h1>만나서 반가워요.</h1>
        <p>
          이메일과 비밀번호를 입력해<br />
          내 금융 코칭 페이지로 이동하세요
        </p>
      </div>

      <form class="login-form" @submit.prevent="handleLogin">
        <label class="field">
          <span>이메일</span>
          <input
            v-model.trim="username"
            type="text"
            autocomplete="username"
            placeholder="가입한 이메일을 입력하세요"
            required
          />
        </label>

        <label class="field">
          <span>Password</span>
          <input
            v-model="password"
            type="password"
            autocomplete="current-password"
            placeholder="비밀번호를 입력하세요"
            required
          />
        </label>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

        <button type="submit" class="login-button" :disabled="loading">
          {{ loading ? '로그인 중...' : '로그인' }}
        </button>
      </form>

      <div class="signup-link">
        <span>아직 계정이 없나요?</span>
        <router-link to="/signup">회원가입</router-link>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'
import chatbotLogo from '@/assets/chatbot-logo.png'

const username = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')
const router = useRouter()
const authStore = useAuthStore()

const handleLogin = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await api.post('/accounts/api/login/', {
      username: username.value,
      password: password.value,
    })
    authStore.user = response.data
    authStore.isAuthenticated = true
    router.push('/')
  } catch {
    errorMessage.value = '아이디 또는 비밀번호를 확인해주세요.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: grid;
  place-items: center;
  min-height: calc(100vh - 140px);
  padding: 32px 16px;
}

.login-card {
  width: min(100%, 420px);
  padding: 34px;
  border: 1px solid #edf0f4;
  border-radius: 8px;
  background: #ffffff;
  box-shadow: 0 24px 70px rgba(31, 41, 55, 0.12);
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.brand-logo {
  display: block;
  width: 108px;
  height: auto;
  margin: 0 auto 20px;
  object-fit: contain;
}

.login-header h1 {
  margin: 0;
  color: #111827;
  font-size: 28px;
  font-weight: 900;
  letter-spacing: 0;
}

.login-header p {
  margin: 10px 0 0;
  color: #6b7280;
  font-size: 15px;
  font-weight: 700;
  line-height: 1.6;
}

.login-form {
  display: grid;
  gap: 18px;
}

.field {
  display: grid;
  gap: 8px;
}

.field span {
  color: #6b7280;
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.field input {
  width: 100%;
  height: 50px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 0 15px;
  color: #111827;
  background: #fbfcfe;
  font-size: 15px;
  font-weight: 800;
  outline: none;
  transition: border-color 160ms ease, box-shadow 160ms ease, background 160ms ease;
}

.field input:focus {
  border-color: #7f77dd;
  background: #ffffff;
  box-shadow: 0 0 0 4px rgba(127, 119, 221, 0.12);
}

.error-message {
  margin: -4px 0 0;
  color: #dc2626;
  font-size: 13px;
  font-weight: 800;
}

.login-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 52px;
  border-radius: 8px;
  background: #7f77dd;
  color: #ffffff;
  font-size: 15px;
  font-weight: 900;
  box-shadow: 0 16px 30px rgba(127, 119, 221, 0.24);
  transition: transform 160ms ease, background 160ms ease, opacity 160ms ease;
}

.login-button:hover:not(:disabled) {
  transform: translateY(-1px);
  background: #6d64d5;
}

.login-button:disabled {
  cursor: not-allowed;
  opacity: 0.65;
}

.signup-link {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
  margin-top: 28px;
  padding-top: 24px;
  border-top: 1px solid #f0f2f5;
  color: #9ca3af;
  font-size: 14px;
  font-weight: 800;
}

.signup-link a {
  color: #7f77dd;
  font-weight: 900;
}
</style>
