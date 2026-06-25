<script setup lang="ts">
import { computed, onMounted } from 'vue'
import AssetTabs from '@/components/assets/AssetTabs.vue'
import AssetCategoryPieChart from '@/components/assets/AssetCategoryPieChart.vue'
import AssetRadarChart from '@/components/assets/AssetRadarChart.vue'
import AssetTrendChart from '@/components/assets/AssetTrendChart.vue'
import { useAssetStore } from '@/stores/assets'
import { ASSET_TYPE_COLORS } from '@/types/assets'
import { breakdownColors } from '@/utils/assetColors'

const store = useAssetStore()

onMounted(() => {
  store.loadDashboard()
})

const dotColors = computed(() =>
  store.dashboard ? breakdownColors(store.dashboard.detailed_breakdown) : [],
)

const diffLabel = computed(() => {
  const d = store.dashboard
  if (!d || d.diff_amount === null) return null
  const sign = d.diff_amount >= 0 ? '▲' : '▼'
  const percent = d.diff_percent !== null ? `(${Math.abs(d.diff_percent)}%)` : ''
  return `직전 갱신보다 ${sign}${Math.abs(d.diff_amount).toLocaleString('ko-KR')}원 ${percent}`
})

const diffColor = computed(() => {
  const d = store.dashboard
  if (!d || d.diff_amount === null) return ''
  return d.diff_amount >= 0 ? 'text-red-500' : 'text-blue-500'
})
</script>

<template>
  <div>
    <AssetTabs />

    <div v-if="store.dashboard" class="flex flex-col gap-6">
      <div class="bg-white rounded-2xl shadow-sm p-6">
        <p class="text-sm text-gray-500 mb-1">내 자산</p>
        <p class="text-3xl font-bold text-gray-900">
          {{ store.dashboard.total_amount.toLocaleString('ko-KR') }}원
        </p>
        <p v-if="diffLabel" class="text-sm mt-1" :class="diffColor">{{ diffLabel }}</p>
      </div>

      <div class="bg-white rounded-2xl shadow-sm p-6">
        <p class="text-sm font-semibold text-gray-700 mb-3">자산 세부 비중</p>
        <div v-if="store.dashboard.detailed_breakdown.length > 0" class="flex flex-col gap-4">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4 items-center">
            <div class="max-w-xs mx-auto w-full">
              <AssetCategoryPieChart :breakdown="store.dashboard.detailed_breakdown" />
            </div>
            <div class="max-w-xs mx-auto w-full">
              <AssetRadarChart :breakdown="store.dashboard.detailed_breakdown" />
            </div>
          </div>
          <ul class="text-sm divide-y divide-gray-100">
            <li
              v-for="(item, index) in store.dashboard.detailed_breakdown"
              :key="`${item.category}-${item.label}`"
              class="flex justify-between items-center py-1.5"
            >
              <span class="flex items-center gap-2 min-w-0">
                <span class="h-2 w-2 rounded-full flex-shrink-0" :style="{ backgroundColor: dotColors[index] }" />
                <span
                  class="text-[11px] px-1.5 py-0.5 rounded-md font-medium flex-shrink-0"
                  :style="{ backgroundColor: ASSET_TYPE_COLORS[item.asset_type] + '1A', color: ASSET_TYPE_COLORS[item.asset_type] }"
                >
                  {{ item.asset_type_display }}
                </span>
                <span class="text-gray-600 truncate">{{ item.label }}</span>
              </span>
              <span class="text-gray-900 font-medium flex-shrink-0">{{ item.amount.toLocaleString('ko-KR') }}원</span>
            </li>
          </ul>
        </div>
        <p v-else class="text-sm text-gray-400">등록된 자산이 없습니다.</p>
      </div>

      <div class="bg-white rounded-2xl shadow-sm p-6">
        <p class="text-sm font-semibold text-gray-700 mb-3">총자산 추이</p>
        <AssetTrendChart v-if="store.dashboard.trend.length > 0" :trend="store.dashboard.trend" />
        <p v-else class="text-sm text-gray-400">자산 등록을 2회 이상 진행하면 추이가 표시됩니다.</p>
      </div>
    </div>

    <div v-else-if="!store.loading" class="bg-white rounded-2xl shadow-sm p-10 flex flex-col items-center gap-3 text-center">
      <p class="text-sm text-gray-400">아직 등록된 자산이 없습니다.</p>
      <button
        class="bg-primary text-white text-sm font-medium px-4 py-2 rounded-lg"
        @click="store.openUploadModal()"
      >
        자산 등록하기
      </button>
    </div>
  </div>
</template>
