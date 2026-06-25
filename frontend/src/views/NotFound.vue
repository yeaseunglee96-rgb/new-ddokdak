<template>
  <div class="max-w-2xl mx-auto py-16 px-4 text-center space-y-8 animate-fade-in">
    <div class="page-banner !rounded-3xl py-14 px-8 space-y-3">
      <p class="text-6xl">🔍</p>
      <h1 class="text-6xl font-black">404</h1>
      <p class="text-xl font-bold">페이지를 찾을 수 없습니다</p>
    </div>

    <p class="text-gray-500 font-medium text-base leading-relaxed">
      요청하신 주소 <code class="bg-gray-100 text-primary px-2 py-0.5 rounded-lg text-sm font-mono">{{ currentPath }}</code>는<br/>
      존재하지 않거나 이동된 페이지입니다.
    </p>

    <div class="flex gap-3 justify-center flex-wrap">
      <button
        @click="router.back()"
        class="toss-btn-secondary !py-3 !px-6 !rounded-2xl !text-base"
      >
        ← 이전 페이지
      </button>
      <button
        @click="router.push({ name: 'home' })"
        class="toss-btn-primary !py-3 !px-6 !rounded-2xl !text-base"
      >
        🏠 홈으로 가기
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const currentPath = route.fullPath
</script>
