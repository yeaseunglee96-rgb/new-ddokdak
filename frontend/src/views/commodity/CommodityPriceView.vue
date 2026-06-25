<template>
  <div class="space-y-4">
    <div class="page-banner !py-5">
      <p class="mb-1.5 text-xs font-black uppercase tracking-[0.15em] text-primary">Commodity &amp; Asset Markets</p>
      <h1 class="text-3xl font-black tracking-tight sm:text-4xl">주요 자산 시세</h1>
      <p class="mt-2 font-medium text-primary/70 dark:text-[#94a3b8]">금·은·가상화폐·부동산 지수를 한곳에서 확인하세요.</p>
    </div>

    <!-- 탭 -->
    <div class="flex gap-1 rounded-2xl bg-gray-100 dark:bg-[#1a2235] p-1 w-fit mt-4">
      <button
        v-for="tab in TABS"
        :key="tab.value"
        @click="activeTab = tab.value"
        class="flex items-center gap-2 rounded-xl px-5 py-2.5 text-sm font-black transition-all"
        :class="activeTab === tab.value
          ? 'bg-white dark:bg-[#1e2536] text-primary shadow-sm'
          : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'"
      >
        <span>{{ tab.icon }}</span>{{ tab.label }}
      </button>
    </div>

    <Transition name="tab-fade" mode="out-in" class="mt-2">
      <ChartComponent      v-if="activeTab === 'metal'"      key="metal" />
      <CryptoComponent     v-else-if="activeTab === 'crypto'" key="crypto" />
      <RealEstateComponent v-else                             key="re" />
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import ChartComponent      from '@/components/commodity/ChartComponent.vue'
import CryptoComponent     from '@/components/commodity/CryptoComponent.vue'
import RealEstateComponent from '@/components/commodity/RealEstateComponent.vue'

type TabValue = 'metal' | 'crypto' | 'realestate'
const TABS: { value: TabValue; label: string; icon: string }[] = [
  { value: 'metal',      label: '금·은',   icon: '🪙' },
  { value: 'crypto',     label: '가상화폐', icon: '₿'  },
  { value: 'realestate', label: '부동산',   icon: '🏠' },
]
const activeTab = ref<TabValue>('metal')
</script>

<style scoped>
.tab-fade-enter-active,
.tab-fade-leave-active { transition: opacity 0.18s, transform 0.18s; }
.tab-fade-enter-from  { opacity: 0; transform: translateY(6px); }
.tab-fade-leave-to    { opacity: 0; transform: translateY(-4px); }
</style>
