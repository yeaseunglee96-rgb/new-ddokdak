<template>
  <div class="etf-page">
    <section class="market-strip" aria-label="시장 주요 지표">
      <div class="strip-track" :style="tickerTrackStyle">
        <button
          v-for="item in tickerItems"
          :key="`${item.ticker}-${item.name}`"
          type="button"
          class="ticker-pill"
          @click="goToDetail(item.ticker)"
        >
          <span class="ticker-name">{{ item.name }}</span>
          <span class="ticker-value">{{ formatPrice(item.price, item.ticker, item.currency) }}</span>
          <span :class="['ticker-change', item.change >= 0 ? 'up' : 'down']">
            {{ formatChange(item.change_percent) }}
          </span>
        </button>
      </div>
    </section>

    <section class="overview-section">
      <div class="section-heading page-banner">
        <div>
          <p class="eyebrow">Market Snapshot</p>
          <h1>주식/ETF</h1>
        </div>
        <p class="heading-copy">국내외 주요 지표와 시가총액 상위 종목을 확인하고, 종목명이나 티커로 바로 검색하세요.</p>
      </div>

      <div v-if="overviewLoading" class="overview-grid">
        <div v-for="i in 2" :key="i" class="overview-panel skeleton-panel"></div>
      </div>

      <div v-else class="overview-grid">
        <div class="overview-panel">
          <div class="panel-title-row">
            <div>
              <p class="panel-kicker">Korea</p>
              <h2>한국 시가총액 TOP 3</h2>
            </div>
          </div>
          <div class="ranking-list">
            <button
              v-for="(stock, index) in overview.top_market_cap.korea"
              :key="stock.ticker"
              type="button"
              class="ranking-row"
              @click="goToDetail(stock.ticker)"
            >
              <span class="rank">{{ index + 1 }}</span>
              <span class="rank-main">
                <strong>{{ stock.name }}</strong>
                <em>{{ stock.ticker }}</em>
              </span>
              <span class="rank-price">
                <strong>{{ formatPrice(stock.price, stock.ticker, stock.currency) }}</strong>
                <em :class="stock.change >= 0 ? 'up' : 'down'">{{ formatChange(stock.change_percent) }}</em>
              </span>
            </button>
          </div>
        </div>

        <div class="overview-panel">
          <div class="panel-title-row">
            <div>
              <p class="panel-kicker">United States</p>
              <h2>미국 시가총액 TOP 3</h2>
            </div>
          </div>
          <div class="ranking-list">
            <button
              v-for="(stock, index) in overview.top_market_cap.usa"
              :key="stock.ticker"
              type="button"
              class="ranking-row"
              @click="goToDetail(stock.ticker)"
            >
              <span class="rank">{{ index + 1 }}</span>
              <span class="rank-main">
                <strong>{{ stock.name }}</strong>
                <em>{{ stock.ticker }}</em>
              </span>
              <span class="rank-price">
                <strong>{{ formatPrice(stock.price, stock.ticker, stock.currency) }}</strong>
                <em :class="stock.change >= 0 ? 'up' : 'down'">{{ formatChange(stock.change_percent) }}</em>
              </span>
            </button>
          </div>
        </div>
      </div>
    </section>

    <section class="search-section">
      <div class="search-header">
        <div>
          <p class="eyebrow">Search</p>
          <h2>연관 주식 종목 찾기</h2>
        </div>
      </div>

      <div class="search-shell">
        <input
          v-model="query"
          type="text"
          placeholder="종목명 또는 티커를 입력하세요. 예: 삼성, 한화, TSLA, QQQ"
          class="search-input"
          @keyup.enter="handleSearch"
        />
        <button type="button" class="search-button" @click="handleSearch">검색</button>
      </div>

      <div v-if="loading" class="result-grid">
        <div v-for="i in 9" :key="i" class="result-card skeleton-card"></div>
      </div>

      <div v-else-if="error" class="empty-state">
        <p>{{ error }}</p>
        <button type="button" class="retry-button" @click="handleSearch">다시 시도</button>
      </div>

      <div v-else class="result-grid">
        <button
          v-for="stock in etfs"
          :key="stock.ticker"
          type="button"
          class="result-card"
          @click="goToDetail(stock.ticker)"
        >
          <span class="result-category">{{ stock.category }}</span>
          <strong>{{ stock.name }}</strong>
          <em>{{ stock.ticker }}</em>
          <span class="result-price">{{ formatPrice(stock.price || 0, stock.ticker, stock.currency) }}</span>
          <span :class="['result-change', stock.change >= 0 ? 'up' : 'down']">
            {{ formatChange(stock.change_percent || 0) }}
          </span>
        </button>
      </div>

      <div v-if="!loading && etfs.length === 0" class="empty-state">
        <p>검색 결과가 없습니다.</p>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { rememberDataCard } from '@/utils/recentDataCards'

type MarketItem = {
  name: string
  ticker: string
  category: string
  price: number
  change: number
  change_percent: number
  currency?: string
  is_realtime: boolean
}

type Overview = {
  indices: MarketItem[]
  top_market_cap: {
    korea: MarketItem[]
    usa: MarketItem[]
  }
}

const emptyOverview: Overview = {
  indices: [],
  top_market_cap: {
    korea: [],
    usa: [],
  },
}

const query = ref('')
const etfs = ref<MarketItem[]>([])
const overview = ref<Overview>(emptyOverview)
const loading = ref(true)
const overviewLoading = ref(true)
const error = ref<string | null>(null)
const router = useRouter()

const tickerItems = computed(() => {
  const items = overview.value.indices.length ? overview.value.indices : []
  return [...items, ...items]
})

const tickerTrackStyle = computed(() => ({
  '--ticker-count': Math.max(overview.value.indices.length, 1).toString(),
}))

const fetchOverview = async () => {
  overviewLoading.value = true
  try {
    const response = await api.get('/etf/api/overview/')
    overview.value = response.data
  } catch (err) {
    console.error('Failed to fetch market overview', err)
  } finally {
    overviewLoading.value = false
  }
}

const fetchEtfs = async (q = '') => {
  loading.value = true
  error.value = null
  try {
    const response = await api.get('/etf/api/', { params: { q } })
    etfs.value = response.data
  } catch (err) {
    console.error('Failed to fetch ETFs', err)
    error.value = '데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.'
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  etfs.value = []
  fetchEtfs(query.value)
}

const rememberMarketItem = (item: MarketItem) => {
  rememberDataCard({
    card_type: 'stock',
    external_id: item.ticker,
    title: item.name,
    subtitle: `${item.category} · 현재가 ${formatPrice(item.price || 0, item.ticker, item.currency)} · ${formatChange(item.change_percent || 0)}`,
    url: `/etf/${item.ticker}`,
    payload: {
      ticker: item.ticker,
      price: item.price,
      change_percent: item.change_percent,
    },
  })
}

const goToDetail = (ticker: string) => {
  if (ticker.startsWith('^') || ticker === 'KOSPI' || ticker === 'KOSDAQ') return
  const item = [
    ...etfs.value,
    ...overview.value.top_market_cap.korea,
    ...overview.value.top_market_cap.usa,
  ].find((stock) => stock.ticker === ticker)
  if (item) rememberMarketItem(item)
  router.push({ name: 'etf-detail', params: { ticker } })
}

const formatPrice = (price: number, ticker = '', currency = '') => {
  const isKrw = currency
    ? currency === 'KRW'
    : ticker.endsWith('.KS') || ticker.endsWith('.KQ') || ticker === 'KOSPI' || ticker === 'KOSDAQ'

  if (isKrw) {
    const maximumFractionDigits = price > 1000 ? 0 : 2
    return `${new Intl.NumberFormat('ko-KR', { maximumFractionDigits }).format(price)}원`
  }
  return `$${new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(price)}`
}

const formatChange = (value: number) => {
  const sign = value > 0 ? '+' : ''
  return `${sign}${value.toFixed(2)}%`
}

onMounted(() => {
  fetchOverview()
  fetchEtfs()
})
</script>

<style scoped>
.etf-page {
  display: flex;
  flex-direction: column;
  gap: 40px;
}

.market-strip {
  width: 100%;
  overflow: hidden;
  border: 1px solid #e5e8ee;
  background: #ffffff;
  border-radius: 8px;
}

.strip-track {
  display: flex;
  width: max-content;
  animation: tickerMove calc(var(--ticker-count) * 5s) linear infinite;
}

.market-strip:hover .strip-track {
  animation-play-state: paused;
}

.ticker-pill {
  display: grid;
  grid-template-columns: auto auto auto;
  align-items: center;
  gap: 10px;
  min-width: 220px;
  height: 52px;
  padding: 0 18px;
  border: 0;
  border-right: 1px solid #edf0f4;
  background: transparent;
  text-align: left;
  cursor: default;
}

.ticker-name,
.ticker-value {
  font-size: 14px;
  font-weight: 800;
  color: #191f28;
}

.ticker-change,
.result-change,
.rank-price em {
  font-size: 13px;
  font-weight: 900;
}

.up {
  color: #e5484d;
}

.down {
  color: #2563eb;
}

.overview-section,
.search-section {
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.section-heading,
.search-header {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 20px;
}

.eyebrow,
.panel-kicker {
  margin: 0 0 6px;
  color: #3182f6;
  font-size: 12px;
  font-weight: 900;
  text-transform: uppercase;
}

h1,
h2 {
  margin: 0;
  color: #191f28;
  letter-spacing: 0;
}

h1 {
  font-size: 42px;
  font-weight: 950;
}

h2 {
  font-size: 22px;
  font-weight: 900;
}

.heading-copy {
  max-width: 520px;
  margin: 0;
  color: #6b7280;
  font-size: 15px;
  font-weight: 700;
  line-height: 1.6;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.overview-panel {
  display: flex;
  min-height: 278px;
  flex-direction: column;
  gap: 18px;
  padding: 24px;
  border: 1px solid #e5e8ee;
  border-radius: 8px;
  background: #ffffff;
}

.ranking-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.ranking-row {
  display: grid;
  grid-template-columns: 34px minmax(0, 1fr) auto;
  align-items: center;
  gap: 14px;
  width: 100%;
  min-height: 58px;
  padding: 12px;
  border: 1px solid #eef1f5;
  border-radius: 8px;
  background: #f9fafb;
  text-align: left;
  cursor: pointer;
}

.ranking-row:hover,
.result-card:hover {
  border-color: rgba(49, 130, 246, 0.35);
  background: #f6faff;
}

.rank {
  display: flex;
  width: 30px;
  height: 30px;
  align-items: center;
  justify-content: center;
  border-radius: 999px;
  background: #191f28;
  color: #ffffff;
  font-weight: 900;
}

.rank-main,
.rank-price {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}

.rank-main strong,
.rank-price strong,
.result-card strong {
  overflow: hidden;
  color: #191f28;
  font-size: 15px;
  font-weight: 900;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rank-main em,
.rank-price em,
.result-card em {
  color: #8b95a1;
  font-size: 12px;
  font-style: normal;
  font-weight: 800;
}

.rank-price em.up {
  color: #e5484d;
}

.rank-price em.down {
  color: #2563eb;
}

.rank-price {
  align-items: end;
}

.search-shell {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 96px;
  gap: 10px;
  padding: 8px;
  border: 1px solid #d9e2ec;
  border-radius: 8px;
  background: #ffffff;
  box-shadow: 0 16px 40px rgba(15, 23, 42, 0.06);
}

.search-input {
  min-width: 0;
  height: 50px;
  border: 0;
  outline: 0;
  padding: 0 14px;
  color: #191f28;
  font-size: 16px;
  font-weight: 800;
}

.search-button,
.retry-button {
  height: 50px;
  border: 0;
  border-radius: 8px;
  background: #3182f6;
  color: #ffffff;
  font-weight: 900;
  cursor: pointer;
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.result-card {
  display: grid;
  min-height: 154px;
  grid-template-rows: auto auto auto 1fr auto;
  gap: 6px;
  padding: 18px;
  border: 1px solid #e8edf3;
  border-radius: 8px;
  background: #ffffff;
  text-align: left;
  cursor: pointer;
}

.result-category {
  width: fit-content;
  padding: 3px 8px;
  border-radius: 999px;
  background: #edf6ff;
  color: #3182f6;
  font-size: 11px;
  font-weight: 900;
}

.result-price {
  align-self: end;
  color: #191f28;
  font-size: 22px;
  font-weight: 950;
}

.empty-state {
  display: flex;
  min-height: 180px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 14px;
  border: 1px solid #e5e8ee;
  border-radius: 8px;
  background: #ffffff;
  color: #6b7280;
  font-weight: 800;
}

.skeleton-panel,
.skeleton-card {
  position: relative;
  overflow: hidden;
  background: #eef2f7;
}

.skeleton-card {
  min-height: 154px;
}

.skeleton-panel::after,
.skeleton-card::after {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.72), transparent);
  animation: shimmer 1.4s infinite;
  content: "";
}

@keyframes tickerMove {
  from {
    transform: translateX(0);
  }
  to {
    transform: translateX(-50%);
  }
}

@keyframes shimmer {
  from {
    transform: translateX(-100%);
  }
  to {
    transform: translateX(100%);
  }
}

@media (max-width: 900px) {
  .section-heading,
  .search-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .overview-grid,
  .result-grid {
    grid-template-columns: 1fr;
  }

  h1 {
    font-size: 34px;
  }
}

@media (max-width: 560px) {
  .ticker-pill {
    min-width: 190px;
  }

  .search-shell {
    grid-template-columns: 1fr;
  }

  .search-button {
    width: 100%;
  }

  .ranking-row {
    grid-template-columns: 30px minmax(0, 1fr);
  }

  .rank-price {
    grid-column: 2;
    align-items: flex-start;
  }
}

/* ── Dark mode overrides ──
   scoped 블록 안의 .dark .X는 Vue가 .dark .X[data-v-xxx]로 컴파일해
   원본 .X[data-v-xxx]보다 specificity(0,3,0)>(0,2,0)가 높아 항상 이김.
   h1/h2처럼 element selector인 경우 !important로 확실하게 적용.
*/
.dark .market-strip {
  background: #1e2536 !important;
  border-color: #2d3748 !important;
}

.dark .ticker-pill {
  border-right-color: #2d3748 !important;
}

.dark .ticker-name,
.dark .ticker-value {
  color: #e2e8f0 !important;
}

.dark h1,
.dark h2 {
  color: #f1f5f9 !important;
}

.dark .eyebrow,
.dark .panel-kicker {
  color: #60a5fa !important;
}

.dark .heading-copy {
  color: #94a3b8 !important;
}

.dark .overview-panel {
  background: #1e2536 !important;
  border-color: #2d3748 !important;
}

.dark .ranking-row {
  background: #263044 !important;
  border-color: #2d3748 !important;
}

.dark .ranking-row:hover {
  background: #1e3a5f !important;
  border-color: rgba(49, 130, 246, 0.45) !important;
}

.dark .rank {
  background: #e2e8f0 !important;
  color: #1e2536 !important;
}

.dark .rank-main strong,
.dark .rank-price strong,
.dark .result-card strong {
  color: #f1f5f9 !important;
}

.dark .rank-main em,
.dark .result-card em {
  color: #64748b !important;
}

.dark .search-shell {
  background: #1e2536 !important;
  border-color: #2d3748 !important;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.3) !important;
}

.dark .search-input {
  background: transparent !important;
  color: #f1f5f9 !important;
}

.dark .search-input::placeholder {
  color: #64748b;
}

.dark .result-card {
  background: #1e2536 !important;
  border-color: #2d3748 !important;
}

.dark .result-card:hover {
  background: #1e3a5f !important;
  border-color: rgba(49, 130, 246, 0.45) !important;
}

.dark .result-category {
  background: #1e3a5f !important;
  color: #60a5fa !important;
}

.dark .result-price {
  color: #f1f5f9 !important;
}

.dark .empty-state {
  background: #1e2536 !important;
  border-color: #2d3748 !important;
  color: #94a3b8 !important;
}

.dark .skeleton-panel,
.dark .skeleton-card {
  background: #263044 !important;
}

.dark .skeleton-panel::after,
.dark .skeleton-card::after {
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.06), transparent);
}
</style>
