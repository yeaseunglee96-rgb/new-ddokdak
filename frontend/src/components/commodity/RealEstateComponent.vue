<template>
  <section class="space-y-6">
    <!-- 설명 배너 -->
    <div class="rounded-2xl border border-amber-200 bg-amber-50 dark:border-amber-800/40 dark:bg-amber-900/10 px-5 py-4 flex gap-3 items-start">
      <span class="text-xl flex-shrink-0">🏠</span>
      <div class="text-sm">
        <p class="font-black text-amber-800 dark:text-amber-400">REIT ETF 지수 기반 부동산 시장 동향</p>
        <p class="mt-0.5 font-medium text-amber-700/80 dark:text-amber-500/80">
          실시간 부동산 실거래가는 별도 공공API가 필요합니다. 대신 상장 REIT ETF 시세로 부동산 시장 흐름을 제공합니다.
          정확한 실거래가는
          <a href="https://rt.molit.go.kr" target="_blank" rel="noopener" class="underline underline-offset-2 font-black">국토교통부 실거래가 공개시스템</a>을 이용하세요.
        </p>
      </div>
    </div>

    <!-- 컨트롤 -->
    <div class="toss-card !p-5 sm:!p-6">
      <div class="flex flex-wrap items-end gap-5">
        <fieldset>
          <legend class="mb-3 text-sm font-black text-gray-700 dark:text-gray-300">지수 선택</legend>
          <div class="flex rounded-2xl bg-gray-100 dark:bg-[#1a2235] p-1 gap-1">
            <label
              v-for="a in ASSETS"
              :key="a.value"
              class="cursor-pointer rounded-xl px-4 py-2.5 text-sm font-black transition-all"
              :class="asset === a.value ? 'bg-white dark:bg-[#1e2536] text-primary shadow-sm' : 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'"
            >
              <input v-model="asset" class="sr-only" type="radio" name="re-asset" :value="a.value" />
              {{ a.flag }} {{ a.label }}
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
              <input v-model="range" class="sr-only" type="radio" name="re-range" :value="r.value" />
              {{ r.label }}
            </label>
          </div>
        </fieldset>
      </div>
    </div>

    <!-- 스탯 -->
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
          <p class="text-sm font-black text-primary">{{ selectedAsset.label }}</p>
          <h2 class="mt-1 text-2xl font-black text-gray-900 dark:text-gray-100">REIT ETF 가격 추이</h2>
          <p class="mt-1 text-sm font-medium text-gray-400">{{ periodLabel }}</p>
        </div>
        <span class="rounded-xl bg-gray-50 dark:bg-[#1a2235] px-4 py-2 text-sm font-bold text-gray-500 dark:text-gray-400">
          단위: {{ selectedAsset.unit }}
        </span>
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

    <!-- 부동산 참고 지표 (정적 카드) -->
    <div>
      <p class="mb-3 text-xs font-black text-gray-400 dark:text-gray-500 uppercase tracking-widest">참고 지표 (2024 기준, 출처: 한국부동산원)</p>
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div v-for="kpi in KPI_CARDS" :key="kpi.label" class="toss-card !p-4 space-y-1.5">
          <p class="text-xs font-black text-gray-400 dark:text-gray-500">{{ kpi.label }}</p>
          <p class="text-base font-black text-gray-900 dark:text-gray-100">{{ kpi.value }}</p>
          <p class="text-[11px] font-medium text-gray-400 dark:text-gray-500">{{ kpi.note }}</p>
        </div>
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
interface REResponse {
  asset: string; label: string; unit: string; count: number
  prices: PricePoint[]; current_price: number | null; prev_close: number | null
  day_high: number | null; day_low: number | null
  week52_high: number | null; week52_low: number | null
}

const ASSETS = [
  { value: 'kr-reit', label: '한국 REITs', flag: '🇰🇷', unit: 'KRW', color: '#7F77DD', bg: 'rgba(127,119,221,0.12)' },
  { value: 'us-reit', label: '미국 REITs',  flag: '🇺🇸', unit: 'USD', color: '#2563EB', bg: 'rgba(37,99,235,0.12)' },
]
const RANGES = [
  { value: '1mo', label: '1M' },
  { value: '3mo', label: '3M' },
  { value: '6mo', label: '6M' },
  { value: '1y',  label: '1Y' },
  { value: '2y',  label: '2Y' },
  { value: '5y',  label: '5Y' },
]
const KPI_CARDS = [
  { label: '전국 아파트 매매지수', value: '125.3', note: '2021년=100 기준' },
  { label: '서울 아파트 평균 매매가', value: '약 9.6억원', note: '2024년 기준' },
  { label: '전세가율 (서울)', value: '약 51%', note: '매매가 대비' },
  { label: '주간 가격 변동', value: '실시간 조회', note: '→ 한국부동산원 사이트' },
]

const asset = ref<'kr-reit' | 'us-reit'>('kr-reit')
const range = ref('1y')
const prices = ref<PricePoint[]>([])
const info = ref<REResponse | null>(null)
const loading = ref(false)
const error = ref('')
const chartCanvas = ref<HTMLCanvasElement | null>(null)
let chart: Chart | null = null

const selectedAsset = computed(() => ASSETS.find(a => a.value === asset.value) ?? ASSETS[0])
const periodLabel = computed(() => prices.value.length
  ? `${prices.value[0].date} ~ ${prices.value[prices.value.length - 1].date}` : '')

const isKRW = computed(() => selectedAsset.value.unit === 'KRW')
const fmtPrice = (v: number | null | undefined) => {
  if (v == null) return '-'
  return isKRW.value
    ? `${Number(v).toLocaleString('ko-KR')}원`
    : `$${Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

const changeColor = computed(() => {
  const cur = info.value?.current_price, prev = info.value?.prev_close
  if (!cur || !prev) return 'text-gray-900 dark:text-gray-100'
  return cur >= prev ? 'text-green-600' : 'text-red-500'
})
const changePct = computed(() => {
  const cur = info.value?.current_price, prev = info.value?.prev_close
  if (!cur || !prev) return '-'
  const pct = ((cur - prev) / prev) * 100
  return `${pct >= 0 ? '+' : ''}${pct.toFixed(2)}%`
})

const stats = computed(() => [
  { label: '현재가', value: fmtPrice(info.value?.current_price), color: changeColor.value },
  { label: '전일 대비', value: changePct.value, color: changeColor.value },
  { label: '52주 최고', value: fmtPrice(info.value?.week52_high) },
  { label: '52주 최저', value: fmtPrice(info.value?.week52_low) },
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
        tooltip: { callbacks: { label: ctx => `${ctx.dataset.label}: ${fmtPrice(ctx.parsed.y)}` } },
      },
      scales: {
        x: { grid: { display: false }, ticks: { maxTicksLimit: 10, maxRotation: 0 } },
        y: { beginAtZero: false, ticks: { callback: v => fmtPrice(Number(v)) } },
      },
    },
  }
  chart = new Chart(chartCanvas.value, config)
}

const fetch = async () => {
  loading.value = true; error.value = ''; destroyChart()
  try {
    const { data } = await api.get<REResponse>('/commodity/api/realestate/', { params: { asset: asset.value, range: range.value } })
    info.value = data; prices.value = data.prices
    loading.value = false; await renderChart()
  } catch (e: any) {
    error.value = e.response?.data?.detail ?? '데이터를 불러오는 중 오류가 발생했습니다.'
    loading.value = false
  }
}

watch([asset, range], fetch)
onMounted(fetch)
onBeforeUnmount(destroyChart)
</script>
