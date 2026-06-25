<template>
  <div v-if="loading" class="py-40 text-center space-y-4">
    <div class="animate-spin text-5xl inline-block text-primary">🌀</div>
    <p class="text-xl font-black text-gray-300 tracking-tight">실시간 데이터를 불러오고 있습니다...</p>
  </div>

  <div v-else-if="data && !data.error" class="space-y-8 animate-fade-in">
    <!-- Header -->
    <div class="toss-card !p-10 flex flex-col md:flex-row md:items-end justify-between gap-8">
      <div class="space-y-4">
        <div class="flex items-center space-x-3">
          <span class="bg-primary text-white text-[11px] font-black px-3 py-1 rounded-lg uppercase tracking-widest shadow-lg shadow-primary/20">
            {{ data.etf.category }}
          </span>
          <span v-if="data.holding" class="bg-emerald-500 text-white text-[11px] font-black px-3 py-1 rounded-lg uppercase tracking-widest">
            💼 내 보유 종목
          </span>
          <span v-else-if="data.etf.is_featured" class="bg-amber-400 text-white text-[11px] font-black px-3 py-1 rounded-lg uppercase tracking-widest">
            ⭐ 추천 종목
          </span>
          <span class="text-gray-300 font-bold tracking-widest">{{ data.etf.ticker }}</span>
        </div>
        <h2 class="text-4xl font-black text-gray-900 tracking-tight leading-none">{{ data.etf.name }}</h2>
      </div>

      <div class="text-left md:text-right space-y-1">
        <p class="text-gray-400 font-bold text-sm">현재가</p>
        <div class="text-5xl font-black text-primary tracking-tighter">
          {{ formatPrice(data.current_price) }}
        </div>
        <p class="text-lg font-black" :class="data.change_percent >= 0 ? 'text-red-500' : 'text-blue-500'">
          {{ data.change_percent >= 0 ? '▲' : '▼' }} {{ Math.abs(data.change_percent).toFixed(2) }}%
        </p>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
      <!-- Candlestick Chart Card -->
      <div class="toss-card !p-10 space-y-8">
        <div class="flex items-center justify-between">
          <h3 class="text-xl font-black text-gray-900">최근 1개월 캔들차트</h3>
          <div class="bg-gray-100 px-3 py-1 rounded-full text-xs font-bold text-gray-500">Live Chart</div>
        </div>
        <div v-if="ohlcData.length" class="h-[320px] w-full">
          <Chart type="candlestick" :data="candlestickData" :options="candlestickOptions" />
        </div>
        <div v-else class="h-[320px] flex items-center justify-center text-gray-400 font-bold">
          차트 데이터를 불러올 수 없습니다.
        </div>

        <!-- 보유 종목 / 추천 종목 안내 -->
        <div v-if="data.holding" class="bg-emerald-50 p-5 rounded-3xl border-2 border-emerald-100 flex items-start gap-3">
          <span class="text-2xl">💼</span>
          <div>
            <p class="text-[15px] font-bold text-emerald-700">현재 보유 중인 종목입니다.</p>
            <p class="text-sm font-bold text-emerald-600">
              보유금액 {{ formatWon(data.holding.amount) }}<span v-if="data.holding.quantity"> · {{ data.holding.quantity }}주</span>
            </p>
          </div>
        </div>
        <div v-else-if="data.etf.is_featured" class="bg-amber-50 p-5 rounded-3xl border-2 border-amber-100 flex items-start gap-3">
          <span class="text-2xl">⭐</span>
          <p class="text-[15px] font-bold text-amber-700">많은 사용자가 관심 있게 보는 추천 종목입니다.</p>
        </div>
      </div>

      <!-- 종목 정보 Card -->
      <div class="toss-card !p-10 space-y-6">
        <h3 class="text-xl font-black text-gray-900">종목 정보</h3>
        <div class="grid grid-cols-2 gap-4">
          <div v-for="info in stockInfoRows" :key="info.label" class="bg-gray-50 p-4 rounded-2xl space-y-1 border border-gray-100">
            <p class="text-gray-400 text-xs font-bold uppercase tracking-tighter">{{ info.label }}</p>
            <p class="text-lg font-black text-gray-900">{{ info.value }}</p>
          </div>
        </div>
        <p v-if="!stockInfoRows.length" class="text-gray-400 font-bold text-sm py-6 text-center">
          상세 정보를 불러올 수 없습니다.
        </p>
      </div>
    </div>

    <!-- 관련 뉴스 -->
    <div v-if="data.news?.length" class="toss-card !p-10 space-y-6">
      <h3 class="text-xl font-black text-gray-900">관련 뉴스</h3>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <a
          v-for="article in data.news" :key="article.url" :href="article.url" target="_blank" rel="noopener"
          class="bg-gray-50 p-5 rounded-2xl border border-gray-100 hover:border-primary/30 transition-colors space-y-2 block"
        >
          <p class="text-xs font-bold text-gray-400">{{ article.publisher }} · {{ article.published_at }}</p>
          <p class="font-black text-gray-900 leading-snug line-clamp-2">{{ article.title }}</p>
          <p class="text-sm text-gray-500 line-clamp-2">{{ article.summary }}</p>
        </a>
      </div>
    </div>

    <!-- 연관 종목 -->
    <div v-if="data.related_stocks?.items?.length" class="toss-card !p-10 space-y-6">
      <h3 class="text-xl font-black text-gray-900">{{ data.related_stocks.label }}</h3>
      <div class="flex flex-wrap gap-3">
        <button
          v-for="stock in data.related_stocks.items" :key="stock.ticker"
          @click="goToDetail(stock.ticker)"
          class="flex items-center gap-3 bg-gray-50 hover:bg-primary-light border border-gray-100 hover:border-primary/30 transition-colors rounded-2xl px-5 py-3"
        >
          <span class="font-black text-gray-900">{{ stock.name }}</span>
          <span class="text-sm font-bold" :class="stock.change_percent >= 0 ? 'text-red-500' : 'text-blue-500'">
            {{ stock.change_percent >= 0 ? '+' : '' }}{{ stock.change_percent.toFixed(2) }}%
          </span>
        </button>
      </div>
    </div>
  </div>

  <div v-else class="py-40 text-center space-y-2">
    <p class="text-xl font-black text-gray-300">종목 정보를 찾을 수 없습니다.</p>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import { rememberDataCard } from '@/utils/recentDataCards'
import { Chart } from 'vue-chartjs'
import {
  Chart as ChartJS,
  LinearScale,
  TimeScale,
  Tooltip,
  Legend,
} from 'chart.js'
import {
  CandlestickController,
  CandlestickElement,
} from 'chartjs-chart-financial'
import 'chartjs-adapter-date-fns'

ChartJS.register(LinearScale, TimeScale, Tooltip, Legend, CandlestickController, CandlestickElement)

const route = useRoute()
const router = useRouter()
const ticker = route.params.ticker as string
const data = ref<any>(null)
const loading = ref(true)

const fetchDetail = async () => {
  try {
    const response = await api.get(`/etf/api/${ticker}/`)
    data.value = response.data
    if (!data.value.error) {
      rememberDataCard({
        card_type: 'stock',
        external_id: data.value.etf.ticker,
        title: data.value.etf.name,
        subtitle: `${data.value.etf.category} · 현재가 ${formatPrice(data.value.current_price)}`,
        url: `/etf/${data.value.etf.ticker}`,
        payload: {
          ticker: data.value.etf.ticker,
          current_price: data.value.current_price,
        },
      })
    }
  } catch (error) {
    console.error('Failed to fetch ETF detail', error)
    data.value = { error: true }
  } finally {
    loading.value = false
  }
}

const isKrw = computed(() => (data.value?.etf?.currency || 'KRW') === 'KRW')

const formatPrice = (price: number) => {
  if (isKrw.value) {
    return `${new Intl.NumberFormat('ko-KR', { maximumFractionDigits: 0 }).format(price)}원`
  }
  return `$${new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(price)}`
}

const formatWon = (amount: number) => {
  // 보유 자산 금액은 항상 원화 기록(assets.Asset)이라 종목 자체의 거래 화폐(isKrw)와 무관하게 고정 표기
  return `${new Intl.NumberFormat('ko-KR', { maximumFractionDigits: 0 }).format(amount)}원`
}

const formatCompactAmount = (amount: number) => {
  if (isKrw.value) {
    return `${new Intl.NumberFormat('ko-KR', { notation: 'compact', maximumFractionDigits: 1 }).format(amount)}원`
  }
  return `$${new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 1 }).format(amount)}`
}

const ohlcData = computed(() => data.value?.chart_data?.ohlc || [])

const candlestickData = computed(() => ({
  datasets: [
    {
      label: data.value?.etf?.name || '',
      data: ohlcData.value.map((item: any) => ({ x: item.t, o: item.o, h: item.h, l: item.l, c: item.c })),
      // 국내 증시 관례: 상승=빨강, 하락=파랑 (이 앱 ETFIndexView.vue의 .up/.down 색과 동일하게 통일)
      borderColors: { up: '#e5484d', down: '#2563eb', unchanged: '#9ca3af' },
      backgroundColors: { up: '#e5484d', down: '#2563eb', unchanged: '#9ca3af' },
    },
  ],
}))

const candlestickOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: {
    x: { type: 'time' as const, time: { unit: 'day' as const }, ticks: { font: { size: 11, weight: 'bold' as const } } },
    y: { ticks: { font: { size: 12, weight: 'bold' as const }, color: '#b0b8c1' } },
  },
}

const stockInfoRows = computed(() => {
  const rows: { label: string; value: string }[] = []
  const info = data.value?.stock_info || {}
  const meta = data.value?.chart_data?.meta || {}
  const limits = data.value?.price_limits

  if (info.englishName) rows.push({ label: '영문명', value: info.englishName })
  if (info.market) rows.push({ label: '시장', value: info.market })
  if (meta.fullExchangeName) rows.push({ label: '거래소', value: meta.fullExchangeName })
  if (info.listDate) rows.push({ label: '상장일', value: info.listDate })
  if (info.sharesOutstanding && data.value?.current_price) {
    rows.push({ label: '시가총액(추정)', value: formatCompactAmount(Number(info.sharesOutstanding) * data.value.current_price) })
  }
  if (meta.regularMarketDayHigh != null) rows.push({ label: '당일 고가', value: formatPrice(meta.regularMarketDayHigh) })
  if (meta.regularMarketDayLow != null) rows.push({ label: '당일 저가', value: formatPrice(meta.regularMarketDayLow) })
  if (meta.fiftyTwoWeekHigh != null) rows.push({ label: '52주 최고', value: formatPrice(meta.fiftyTwoWeekHigh) })
  if (meta.fiftyTwoWeekLow != null) rows.push({ label: '52주 최저', value: formatPrice(meta.fiftyTwoWeekLow) })
  if (meta.regularMarketVolume != null) rows.push({ label: '거래량', value: new Intl.NumberFormat('ko-KR').format(meta.regularMarketVolume) })
  if (meta.chartPreviousClose != null) rows.push({ label: '전일 종가', value: formatPrice(meta.chartPreviousClose) })
  if (limits?.upperLimitPrice) rows.push({ label: '상한가', value: formatPrice(Number(limits.upperLimitPrice)) })
  if (limits?.lowerLimitPrice) rows.push({ label: '하한가', value: formatPrice(Number(limits.lowerLimitPrice)) })

  return rows
})

const goToDetail = (newTicker: string) => {
  router.push({ name: 'etf-detail', params: { ticker: newTicker } })
}

onMounted(fetchDetail)
</script>

<style scoped>
.animate-fade-in { animation: fadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1); }
@keyframes fadeIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
