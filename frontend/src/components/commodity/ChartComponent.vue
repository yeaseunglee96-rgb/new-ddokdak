<template>
  <section class="space-y-6">
    <div class="toss-card !p-5 sm:!p-6">
      <div class="grid gap-5 lg:grid-cols-[auto_1fr_auto] lg:items-end">
        <fieldset>
          <legend class="mb-3 text-sm font-black text-gray-700">자산 선택</legend>
          <div class="flex rounded-2xl bg-gray-100 p-1">
            <label
              v-for="asset in assets"
              :key="asset.value"
              class="cursor-pointer rounded-xl px-5 py-3 text-sm font-black transition-all"
              :class="assetType === asset.value
                ? 'bg-white text-primary shadow-sm'
                : 'text-gray-400 hover:text-gray-600'"
            >
              <input
                v-model="assetType"
                class="sr-only"
                type="radio"
                name="asset-type"
                :value="asset.value"
              />
              {{ asset.label }}
            </label>
          </div>
        </fieldset>

        <div class="grid gap-4 sm:grid-cols-2">
          <label class="space-y-2">
            <span class="text-sm font-black text-gray-700">시작일</span>
            <input
              v-model="startDate"
              type="date"
              :min="availableStart"
              :max="endDate || availableEnd"
              class="w-full rounded-2xl border border-gray-200 bg-white px-4 py-3 font-bold text-gray-700 outline-none transition focus:border-primary focus:ring-4 focus:ring-primary/10"
            />
          </label>
          <label class="space-y-2">
            <span class="text-sm font-black text-gray-700">종료일</span>
            <input
              v-model="endDate"
              type="date"
              :min="startDate || availableStart"
              :max="availableEnd"
              class="w-full rounded-2xl border border-gray-200 bg-white px-4 py-3 font-bold text-gray-700 outline-none transition focus:border-primary focus:ring-4 focus:ring-primary/10"
            />
          </label>
        </div>

        <button
          type="button"
          class="toss-btn-secondary !py-3.5"
          :disabled="loading || (!startDate && !endDate)"
          @click="resetPeriod"
        >
          전체 기간
        </button>
      </div>
    </div>

    <div class="toss-card relative min-h-[420px] !p-5 sm:!p-8">
      <div class="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <p class="text-sm font-black text-primary">{{ selectedAsset.label }}</p>
          <h2 class="mt-1 text-2xl font-black text-gray-900">현물 가격 추이</h2>
          <p class="mt-2 text-sm font-medium text-gray-400">
            {{ periodLabel }} · {{ prices.length }}개 데이터
          </p>
        </div>
        <p class="rounded-xl bg-gray-50 px-4 py-2 text-sm font-bold text-gray-500">
          단위: USD
        </p>
      </div>

      <div v-if="loading" class="flex h-[310px] items-center justify-center">
        <div class="h-10 w-10 animate-spin rounded-full border-4 border-primary/20 border-t-primary"></div>
      </div>

      <div
        v-else-if="errorMessage"
        class="flex h-[310px] flex-col items-center justify-center gap-4 text-center"
      >
        <span class="text-4xl">⚠️</span>
        <p class="font-bold text-gray-500">{{ errorMessage }}</p>
        <button type="button" class="toss-btn-primary !py-3" @click="fetchPrices">다시 시도</button>
      </div>

      <div
        v-else-if="prices.length === 0"
        class="flex h-[310px] items-center justify-center text-center"
      >
        <p class="font-bold text-gray-400">선택한 조건에 해당하는 데이터가 없습니다.</p>
      </div>

      <div v-else class="h-[310px]">
        <canvas ref="chartCanvas" aria-label="금과 은 현물 가격 변동 차트"></canvas>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  CategoryScale,
  Chart,
  Filler,
  Legend,
  LinearScale,
  LineController,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  type ChartConfiguration,
} from 'chart.js'

import api from '@/api'

Chart.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  LineController,
  Filler,
  Title,
  Tooltip,
  Legend,
)

type AssetType = 'gold' | 'silver'
interface PricePoint {
  date: string
  price: number
}
interface PriceResponse {
  asset_type: AssetType
  count: number
  prices: PricePoint[]
}

const assets = [
  { value: 'gold' as const, label: '금 Gold', color: '#D99A16', background: 'rgba(217, 154, 22, 0.14)' },
  { value: 'silver' as const, label: '은 Silver', color: '#718096', background: 'rgba(113, 128, 150, 0.14)' },
]

const assetType = ref<AssetType>('gold')
const startDate = ref('')
const endDate = ref('')
const availableStart = ref('')
const availableEnd = ref('')
const prices = ref<PricePoint[]>([])
const loading = ref(false)
const errorMessage = ref('')
const chartCanvas = ref<HTMLCanvasElement | null>(null)
let chart: Chart | null = null
let requestSequence = 0
let debounceTimer: ReturnType<typeof setTimeout> | null = null

const selectedAsset = computed(
  () => assets.find((asset) => asset.value === assetType.value) ?? assets[0],
)
const periodLabel = computed(() => {
  if (!prices.value.length) return '조회 결과 없음'
  return `${prices.value[0].date} ~ ${prices.value[prices.value.length - 1].date}`
})

const destroyChart = () => {
  // 재조회 전 기존 Chart 인스턴스를 반드시 제거하여 canvas 중첩을 막는다.
  chart?.destroy()
  chart = null
}

const renderChart = async () => {
  destroyChart()
  if (!prices.value.length) return

  await nextTick()
  if (!chartCanvas.value) return

  const config: ChartConfiguration<'line'> = {
    type: 'line',
    data: {
      labels: prices.value.map((item) => item.date),
      datasets: [{
        label: `${selectedAsset.value.label} 종가`,
        data: prices.value.map((item) => item.price),
        borderColor: selectedAsset.value.color,
        backgroundColor: selectedAsset.value.background,
        borderWidth: 2.5,
        pointRadius: prices.value.length > 60 ? 0 : 2.5,
        pointHoverRadius: 5,
        tension: 0.25,
        fill: true,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { intersect: false, mode: 'index' },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (context) =>
              `${context.dataset.label}: $${Number(context.parsed.y).toLocaleString('en-US')}`,
          },
        },
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { maxTicksLimit: 10, maxRotation: 0 },
        },
        y: {
          beginAtZero: false,
          ticks: {
            callback: (value) => `$${Number(value).toLocaleString('en-US')}`,
          },
        },
      },
    },
  }
  chart = new Chart(chartCanvas.value, config)
}

const fetchPrices = async () => {
  const currentRequest = ++requestSequence
  loading.value = true
  errorMessage.value = ''
  destroyChart()

  try {
    const response = await api.get<PriceResponse>('/commodity/api/prices/', {
      params: {
        asset_type: assetType.value,
        start_date: startDate.value || undefined,
        end_date: endDate.value || undefined,
      },
    })

    // 빠르게 필터를 바꿨을 때 이전 요청이 최신 결과를 덮어쓰지 않게 한다.
    if (currentRequest !== requestSequence) return
    prices.value = response.data.prices

    if (!startDate.value && !endDate.value && prices.value.length) {
      availableStart.value = prices.value[0].date
      availableEnd.value = prices.value[prices.value.length - 1].date
    }
    // canvas는 loading 분기가 끝난 뒤 DOM에 생기므로 먼저 로딩 상태를 해제한다.
    loading.value = false
    await renderChart()
  } catch (error: any) {
    if (currentRequest !== requestSequence) return
    prices.value = []
    errorMessage.value =
      error.response?.data?.detail ?? '가격 데이터를 불러오는 중 오류가 발생했습니다.'
    loading.value = false
  }
}

const scheduleFetch = () => {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchPrices, 250)
}

const resetPeriod = () => {
  startDate.value = ''
  endDate.value = ''
}

watch([assetType, startDate, endDate], scheduleFetch)
onMounted(fetchPrices)
onBeforeUnmount(() => {
  if (debounceTimer) clearTimeout(debounceTimer)
  destroyChart()
})
</script>
