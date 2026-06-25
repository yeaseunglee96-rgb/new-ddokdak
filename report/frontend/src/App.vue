<template>
  <div v-if="checkingSession" class="h-screen flex items-center justify-center text-gray-400 font-bold">
    불러오는 중...
  </div>

  <div v-else-if="!username" class="h-screen flex items-center justify-center bg-slate-50">
    <div class="w-full max-w-sm bg-white rounded-2xl shadow-lg border border-gray-100 p-8 space-y-5">
      <div class="space-y-1 text-center">
        <h1 class="text-2xl font-black text-gray-900">금융신경망</h1>
        <p class="text-sm text-gray-400 font-bold">지식 그래프 프로토타입 로그인</p>
      </div>

      <form class="space-y-3" @submit.prevent="handleLogin">
        <input
          v-model="form.username"
          type="text"
          placeholder="아이디"
          class="w-full px-4 py-3 rounded-xl border border-gray-200 text-sm font-bold focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
        <input
          v-model="form.password"
          type="password"
          placeholder="비밀번호"
          class="w-full px-4 py-3 rounded-xl border border-gray-200 text-sm font-bold focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
        <p v-if="error" class="text-rose-500 text-xs font-bold">{{ error }}</p>
        <button
          type="submit"
          class="w-full py-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-black transition-colors"
        >
          로그인
        </button>
      </form>

      <button
        class="w-full py-3 bg-gray-50 hover:bg-gray-100 text-gray-500 rounded-xl font-bold text-sm border border-gray-100 transition-colors"
        @click="handleDemoLogin"
      >
        데모 계정으로 바로 체험하기 (demo / demo1234)
      </button>
    </div>
  </div>

  <NeuroMapView v-else :username="username" @logout="handleLogout" />
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import api from './api'
import NeuroMapView from './NeuroMapView.vue'

const checkingSession = ref(true)
const username = ref<string | null>(null)
const error = ref('')
const form = reactive({ username: '', password: '' })

const checkSession = async () => {
  const { data } = await api.get('/accounts/api/session/')
  username.value = data.username
}

const handleLogin = async () => {
  error.value = ''
  try {
    const { data } = await api.post('/accounts/api/login/', { ...form })
    username.value = data.username
  } catch {
    error.value = '아이디 또는 비밀번호가 올바르지 않습니다.'
  }
}

const handleDemoLogin = async () => {
  form.username = 'demo'
  form.password = 'demo1234'
  await handleLogin()
}

const handleLogout = async () => {
  await api.post('/accounts/api/logout/')
  username.value = null
}

onMounted(async () => {
  await checkSession()
  checkingSession.value = false
})
</script>
