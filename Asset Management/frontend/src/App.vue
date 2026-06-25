<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import AssetUploadModal from '@/components/assets/AssetUploadModal.vue'

const authStore = useAuthStore()
const router = useRouter()

async function handleLogout() {
  await authStore.logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <header class="bg-white border-b border-gray-200">
      <div class="max-w-3xl mx-auto px-4 py-3 flex items-center justify-between">
        <span class="font-semibold text-gray-900">자산 관리</span>
        <div v-if="authStore.isAuthenticated" class="flex items-center gap-3 text-sm text-gray-500">
          <span>{{ authStore.username }}</span>
          <button class="text-primary hover:underline" @click="handleLogout">로그아웃</button>
        </div>
      </div>
    </header>
    <main class="max-w-3xl mx-auto px-4 py-6">
      <router-view />
    </main>
    <AssetUploadModal />
  </div>
</template>
