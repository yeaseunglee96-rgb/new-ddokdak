<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const username = ref('')
const password = ref('')
const error = ref('')
const authStore = useAuthStore()
const router = useRouter()

async function handleSubmit() {
  error.value = ''
  try {
    await authStore.login(username.value, password.value)
    router.push({ name: 'asset-dashboard' })
  } catch (err: any) {
    error.value = err?.response?.data?.detail ?? '로그인에 실패했습니다.'
  }
}
</script>

<template>
  <div class="max-w-sm mx-auto mt-16 bg-white rounded-2xl shadow p-6">
    <h1 class="text-lg font-semibold text-gray-900 mb-4">로그인</h1>
    <form class="flex flex-col gap-3" @submit.prevent="handleSubmit">
      <input
        v-model="username"
        type="text"
        placeholder="아이디"
        class="border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-primary"
      />
      <input
        v-model="password"
        type="password"
        placeholder="비밀번호"
        class="border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-primary"
      />
      <p v-if="error" class="text-sm text-red-500">{{ error }}</p>
      <button type="submit" class="bg-primary text-white rounded-lg py-2 text-sm font-medium hover:bg-primary-dark">
        로그인
      </button>
    </form>
  </div>
</template>
