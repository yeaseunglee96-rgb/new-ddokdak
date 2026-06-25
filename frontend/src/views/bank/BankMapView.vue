<template>
  <div class="space-y-8 py-6 animate-fade-in">
    <!-- 예금/적금 상품 조회로 돌아가기 (이 화면은 상품 조회의 하위 기능) -->
    <RouterLink
      :to="{ name: 'financial-products' }"
      class="inline-flex items-center gap-1 text-sm font-black text-gray-400 hover:text-primary transition-colors"
    >
      ← 예금/적금 상품 조회로
    </RouterLink>

    <!-- 페이지 제목 -->
    <div class="space-y-2">
      <h1 class="text-4xl font-black text-gray-900 tracking-tight">근처 은행 찾기</h1>
      <p class="text-lg font-medium text-gray-500">현재 위치나 주소로 주변 은행 지점을 찾고, 자동차 경로를 확인하세요.</p>
    </div>

    <!-- 은행 검색 + 경로 안내 (재사용 패널) — 현재 위치 기준 검색/경로 -->
    <BankMapPanel auto-locate />
  </div>
</template>

<script setup lang="ts">
import BankMapPanel from '@/components/bank/BankMapPanel.vue'
</script>
