<template>
  <section class="space-y-6">
    <!-- 컨트롤 -->
    <div class="toss-card !p-5 sm:!p-6">
      <div class="flex flex-wrap items-end gap-5">
        <fieldset>
          <legend class="mb-3 text-sm font-black text-gray-700 dark:text-gray-300">자산 선택</legend>
          <div class="flex rounded-2xl bg-gray-100 dark:bg-[#1a2235] p-1 gap-1">
            <label
              v-for="a in ASSETS"
              :key="a.value"
              class="cursor-pointer rounded-xl px-5 py-2.5 text-sm font-black transition-all"
              :class="asset === a.value ? 'bg-white dark:bg-[#1e2536] text-primary shadow-sm' : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'"
            >
              <input v-model="asset" class="sr-only" type="radio" name="crypto-asset" :value="a.value" />
              {{ a.icon }} {{ a.label }}
            </label>
          </div>
        </fieldset>

        <fieldset>
          <legend class="mb-3 text-sm font-black text-gray-700 dark:text-gray-300">기간</legend>
          <div class="flex rounded-2xl bg-gray-100 dark:bg-[#1a2235] p-1 gap-0.5">
            <label
              v-for="r in RANGES"
              :key="r.value"
              class="cursor-pointer rounded-xl px-3.5 py-2.5 text-xs font-black transition-all"
              :class="range === r.value ? 'bg-white dark:bg-[#1e2536] text-primary shadow-sm' : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'"
            >
              <input v-model="range" class="sr-only" type="radio" name="crypto-range" :value="r.value" />
              {{ r.label }}
            </label>
          </div>
        </fieldset>
      </div>
    </div>

    <!-- 요약 스탯 -->
    <div v-if="info" class="grid grid-cols-2 sm:grid-cols-4 gap-3">
      <div v-for="stat in stats" :key="stat.label" class="toss-card !p-4 space-y-1">
        <p class="text-xs font-black text-gray-400 dark:text-gray-500 uppercase tracking-wide">{{ stat.label }}</p>
        <p class="text-lg font-black" :class="stat.color || 'text-gray-900 dark:text-gray-100'">{{ stat.value }}</p>
      </div>
    </div>

    <!-- 차트 -->
    <div class="toss-card relative min-h-[420px] !p-5 sm:!p-8">
      <div class="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <p class="text-sm font-black" :style="{ color: selectedAsset.color }">{{ selectedAsset.label }}</p>
          <h2 class="mt-1 text-2xl font-black text-gray-900 dark:text-gray-100">가격 추이</h2>
          <p class="mt-1 text-sm font-medium text-gray-400">{{ periodLabel }}</p>
        </div>
        <span class="rounded-xl bg-gray-50 dark:bg-[#1a2235] px-4 py-2 text-sm font-bold text-gray-500 dark:text-gray-400">단위: USD</span>
      </div>

      <div v-if="loading" class="flex h-[310px] items-center justify-center">
        <div class="h-10 w-10 animate-spin rounded-full border-4 border-primary/20 border-t-primary"></div>
      </div>
      <div v-else-if="error" class="flex h-[310px] flex-col items-center justify-center gap-4 text-center">
        <span class="text-4xl">⚠️</span>
        <p class="font-bold text-gray-500">{{ error }}</p>
        <button class="toss-btn-primary !py-3" @click="fetch">다시 시도</button>
      </div>
      <div v-else-if="!prices.length" class="flex h-[310px] items-center justify-center">
        <p class="font-bold text-gray-400">데이터가 없습니다.</p>
      </div>
      <div v-else class="h-[310px]">
        <canvas ref="chartCanvas"></canvas>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  CategoryScale, Chart, Filler, LinearScale,
  LineController, LineElement, PointElement, Tooltip,
  type ChartConfiguration,
} from 'chart.js'
import api from '@/api'

Chart.register(CategoryScale, LinearScale, PointElement, LineElement, LineController, Filler, Tooltip)

interface PricePoint { date: string; price: number }
interface CryptoResponse {
  asset: string; label: string; unit: string; color: string; count: number
  prices: PricePoint[]; current_price: number | null; prev_close: number | null
  day_high: number | null; day_low: number | null
  week52_high: number | null; week52_low: number | null
}

const ASSETS = [
  { value: 'bitcoin',  label: 'Bitcoin',  icon: '₿', color: '#F7931A', bg: 'rgba(247,147,26,0.12)' },
  { value: 'ethereum', label: 'Ethereum', icon: 'Ξ', color: '#627EEA', bg: 'rgba(98,126,234,0.12)' },
]
const RANGES = [
  { value: '1mo', label: '1M' },
  { value: '3mo', label: '3M' },
  { value: '6mo', label: '6M' },
  { value: '1y',  label: '1Y' },
  { value: '2y',  label: '2Y' },
  { value: '5y',  label: '5Y' },
]

const asset = ref<'bitcoin' | 'ethereum'>('bitcoin')
const range = ref('1mo')
const prices = ref<PricePoint[]>([])
const info = ref<CryptoResponse | null>(null)
const loading = ref(false)
const error = ref('')
const chartCanvas = ref<HTMLCanvasElement | null>(null)
let chart: Chart | null = null

const selectedAsset = computed(() => ASSETS.find(a => a.value === asset.value) ?? ASSETS[0])
const periodLabel = computed(() => prices.value.length
  ? `${prices.value[0].date} ~ ${prices.value[prices.value.length - 1].date}` : '')

const fmt = (v: number | null | undefined, decimals = 0) =>
  v == null ? '-' : `$${Number(v).toLocaleString('en-US', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}`

const changeColor = computed(() => {
  if (!info.value?.current_price || !info.value?.prev_close) return 'text-gray-900 dark:text-gray-100'
  return info.value.current_price >= info.value.prev_close ? 'text-green-600' : 'text-red-500'
})

const changePct = computed(() => {
  const cur = info.value?.current_price, prev = info.value?.prev_close
  if (!cur || !prev) return '-'
  const pct = ((cur - prev) / prev) * 100
  return `${pct >= 0 ? '+' : ''}${pct.toFixed(2)}%`
})

const stats = computed(() => [
  { label: '현재가', value: fmt(info.value?.current_price, 2), color: changeColor.value },
  { label: '전일 대비', value: changePct.value, color: changeColor.value },
  { label: '당일 고가', value: fmt(info.value?.day_high, 2) },
  { label: '당일 저가', value: fmt(info.value?.day_low, 2) },
])

const destroyChart = () => { chart?.destroy(); chart = null }

const renderChart = async () => {
  destroyChart()
  if (!prices.value.length) return
  await nextTick()
  if (!chartCanvas.value) return
  const a = selectedAsset.value
  const config: ChartConfiguration<'line'> = {
    type: 'line',
    data: {
      labels: prices.value.map(p => p.date),
      datasets: [{ label: a.label, data: prices.value.map(p => p.price), borderColor: a.color, backgroundColor: a.bg, borderWidth: 2.5, pointRadius: prices.value.length > 60 ? 0 : 2, pointHoverRadius: 5, tension: 0.25, fill: true }],
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      interaction: { intersect: false, mode: 'index' },
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => `${ctx.dataset.label}: $${Number(ctx.parsed.y).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` } },
      },
      scales: {
        x: { grid: { display: false }, ticks: { maxTicksLimit: 10, maxRotation: 0 } },
        y: { beginAtZero: false, ticks: { callback: v => `$${Number(v).toLocaleString('en-US')}` } },
      },
    },
  }
  chart = new Chart(chartCanvas.value, config)
}

const fetch = async () => {
  loading.value = true; error.value = ''; destroyChart()
  try {
    const { data } = await api.get<CryptoResponse>('/commodity/api/crypto/', { params: { asset: asset.value, range: range.value } })
    info.value = data; prices.value = data.prices
    loading.value = false; await renderChart()
  } catch (e: any) {
    error.value = e.response?.data?.detail ?? '가격 데이터를 불러오는 중 오류가 발생했습니다.'
    loading.value = false
  }
}

watch([asset, range], fetch)
onMounted(fetch)
onBeforeUnmount(destroyChart)
</script>
