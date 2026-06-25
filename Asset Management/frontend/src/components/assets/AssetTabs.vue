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
]
</script>

<template>
  <div class="flex items-center justify-between mb-6">
    <nav class="flex gap-1 bg-white rounded-xl p-1 shadow-sm w-fit">
      <button
        v-for="tab in tabs"
        :key="tab.name"
        class="px-4 py-2 rounded-lg text-sm font-medium transition-colors"
        :class="route.name === tab.name ? 'bg-primary text-white' : 'text-gray-500 hover:bg-gray-100'"
        @click="router.push({ name: tab.name })"
      >
        {{ tab.label }}
      </button>
    </nav>

    <button
      class="flex items-center gap-1.5 bg-primary text-white text-sm font-medium px-4 py-2 rounded-xl shadow-sm hover:bg-primary-dark"
      @click="store.openUploadModal()"
    >
      <Plus :size="16" />
      자산 등록하기
    </button>
  </div>
</template>
