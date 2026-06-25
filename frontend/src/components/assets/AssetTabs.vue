<script setup lang="ts">
import { Plus } from 'lucide-vue-next'
import { useRoute, useRouter } from 'vue-router'
import { useAssetStore } from '@/stores/assets'

const route = useRoute()
const router = useRouter()
const store = useAssetStore()

const tabs = [
  { name: 'asset-dashboard', label: '대시보드' },
  { name: 'asset-manage', label: '자산 관리' },
  { name: 'asset-giants', label: '거인들의 주식' },
]
</script>

<template>
  <div class="flex items-center justify-between gap-2 mb-6">
    <nav class="flex gap-1 bg-white rounded-xl p-1 shadow-sm overflow-x-auto flex-shrink min-w-0 scrollbar-hide">
      <button
        v-for="tab in tabs"
        :key="tab.name"
        class="px-3 sm:px-4 py-2 rounded-lg text-sm font-medium transition-colors whitespace-nowrap flex-shrink-0"
        :class="route.name === tab.name ? 'bg-primary text-white' : 'text-gray-500 hover:bg-gray-100'"
        @click="router.push({ name: tab.name })"
      >
        {{ tab.label }}
      </button>
    </nav>

    <button
      class="flex items-center gap-1.5 bg-primary text-white text-sm font-medium px-3 sm:px-4 py-2 rounded-xl shadow-sm hover:bg-primary-dark flex-shrink-0"
      @click="store.openUploadModal()"
    >
      <Plus :size="16" />
      <span class="hidden sm:inline">자산 등록하기</span>
    </button>
  </div>
</template>
