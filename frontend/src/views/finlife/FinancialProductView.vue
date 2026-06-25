<template>
  <div class="space-y-4 py-6 animate-fade-in max-w-7xl mx-auto px-4">
    <div class="page-banner !py-5 flex flex-col md:flex-row md:items-end justify-between gap-6">
      <div class="space-y-2">
        <h1 class="text-4xl font-black tracking-tight">예금/적금 상품 조회</h1>
        <p class="text-lg font-medium text-primary/70 dark:text-[#94a3b8]">전국 은행의 모든 예금 및 적금 상품을 조회하여 최고의 금리를 찾아보세요.</p>
      </div>
      <div class="flex gap-3 flex-shrink-0">
        <RouterLink
          :to="{ name: 'bank-map' }"
          class="bg-secondary text-white font-black px-6 py-3 rounded-2xl shadow-lg shadow-secondary/20 hover:scale-105 active:scale-95 transition-all whitespace-nowrap"
        >
          🗺️ 근처 은행 찾기
        </RouterLink>
        <button @click="updateData" class="bg-primary text-white font-black px-6 py-3 rounded-2xl shadow-lg shadow-primary/20 hover:scale-105 active:scale-95 transition-all whitespace-nowrap">
          최신 데이터 갱신하기
        </button>
      </div>
    </div>

    <!-- Tabs -->
    <div class="flex space-x-2 border-b-2 border-gray-100 mt-6">
      <button
        @click="setTab('deposit')"
        :class="activeTab === 'deposit' ? 'border-b-4 border-primary text-gray-900 font-black' : 'text-gray-400 font-bold hover:text-gray-600'"
        class="pb-3 px-6 transition-all text-xl"
      >
        정기예금
      </button>
      <button
        @click="setTab('saving')"
        :class="activeTab === 'saving' ? 'border-b-4 border-primary text-gray-900 font-black' : 'text-gray-400 font-bold hover:text-gray-600'"
        class="pb-3 px-6 transition-all text-xl"
      >
        적금
      </button>
    </div>

    <!-- 검색 / 필터 / 정렬 (F1303-2 서버사이드) -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div class="relative">
        <span class="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400">🔍</span>
        <input
          v-model="search"
          type="text"
          placeholder="상품명 또는 은행명 검색"
          class="w-full pl-11 pr-4 py-3 rounded-2xl border-2 border-gray-100 font-bold text-gray-700 focus:border-primary focus:outline-none transition-all"
        />
      </div>
      <select v-model="korCoNm" class="w-full px-4 py-3 rounded-2xl border-2 border-gray-100 font-bold text-gray-700 focus:border-primary focus:outline-none transition-all">
        <option value="">전체 은행</option>
        <option v-for="bank in bankOptions" :key="bank" :value="bank">{{ bank }}</option>
      </select>
      <select v-model="ordering" class="w-full px-4 py-3 rounded-2xl border-2 border-gray-100 font-bold text-gray-700 focus:border-primary focus:outline-none transition-all">
        <option value="-max_intr_rate2">최고 우대 금리순</option>
        <option value="-max_save_trm">저축 기간 긴 순</option>
        <option value="fin_prdt_nm">상품명 가나다순</option>
      </select>
    </div>

    <!-- Top Rate Highlight -->
    <div v-if="topProduct" class="toss-card !bg-secondary-light border-none p-10 flex flex-col md:flex-row items-center justify-between gap-8">
      <div class="space-y-4">
        <span class="bg-secondary text-white text-xs font-black px-3 py-1 rounded-lg uppercase tracking-widest">
          Best {{ activeTab === 'deposit' ? 'Deposit' : 'Saving' }} Rate
        </span>
        <h2 class="text-3xl font-black text-[#0C447C]">
          현재 고객님께 추천하는 최고 금리 상품은 <br class="hidden sm:block"/>
          <span class="text-primary underline decoration-4 underline-offset-8">{{ topProduct.fin_prdt_nm }}</span> 입니다.
        </h2>
        <p class="text-[#0C447C] font-bold text-lg opacity-80">{{ topProduct.kor_co_nm }} | 최고 연 {{ getMaxRate(topProduct) }}%</p>
      </div>
      <div class="text-7xl">💰</div>
    </div>

    <!-- Product Grid -->
    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div v-for="i in 4" :key="i" class="h-64 bg-gray-100 animate-pulse rounded-[2rem]"></div>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <!-- 카드 클릭 → 상세 페이지로 라우팅 (F1303-2⑤) -->
      <RouterLink
        v-for="product in displayProducts"
        :key="product.fin_prdt_cd"
        :to="{ name: 'product-detail', params: { type: activeTab, finPrdtCd: product.fin_prdt_cd } }"
        class="toss-card flex flex-col justify-between group h-full cursor-pointer hover:scale-[1.02] transition-transform"
      >
        <div class="space-y-6">
          <div class="flex justify-between items-start">
            <div class="space-y-1">
              <p class="text-xs font-black text-primary uppercase tracking-widest">{{ product.kor_co_nm }}</p>
              <h3 class="text-2xl font-black text-gray-900 group-hover:text-primary transition-colors leading-tight">{{ product.fin_prdt_nm }}</h3>
            </div>
            <div class="text-right flex-shrink-0 ml-4">
              <p class="text-[10px] font-black text-gray-400 uppercase tracking-tighter">Max Rate</p>
              <p class="text-3xl font-black text-primary tracking-tighter">{{ getMaxRate(product) }}%</p>
            </div>
          </div>

          <div class="space-y-3 bg-gray-50 p-6 rounded-2xl border border-gray-100 flex-1">
            <div class="flex justify-between text-sm">
              <span class="text-gray-400 font-bold min-w-[60px]">가입 방법</span>
              <span class="text-gray-700 font-black text-right truncate pl-2">{{ product.join_way }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-gray-400 font-bold min-w-[60px]">우대 조건</span>
              <span class="text-gray-700 font-black text-right line-clamp-1 pl-2">{{ product.spcl_cnd }}</span>
            </div>
          </div>
        </div>

        <div class="mt-8 pt-6 border-t border-gray-50 flex items-center justify-between">
          <div class="flex flex-wrap gap-2 max-w-[70%]">
            <span v-for="trm in getUniqueTerms(product.options)" :key="trm" class="text-[10px] font-black bg-white border border-gray-200 px-2 py-1 rounded text-gray-400">
              {{ trm }}개월
            </span>
          </div>
          <span class="text-sm font-black text-gray-900 group-hover:text-primary transition-all whitespace-nowrap">상세 보기 →</span>
        </div>
      </RouterLink>

      <div v-if="!loading && displayProducts.length === 0" class="toss-card py-40 text-center md:col-span-2">
        <p class="text-gray-400 font-black text-xl">조건에 맞는 금융 상품이 없습니다.<br/>검색어를 바꾸거나 [최신 데이터 갱신하기] 버튼을 눌러주세요.</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import api from '@/api'

const activeTab = ref<'deposit' | 'saving'>('deposit')
const products = ref<any[]>([])
const depositTopRate = ref<any>(null)
const savingTopRate = ref<any>(null)
const loading = ref(true)

// 검색/필터/정렬 상태 (서버사이드 처리)
const search = ref('')
const korCoNm = ref('')
const ordering = ref('-max_intr_rate2')
const bankOptions = ref<string[]>([])

let searchTimer: ReturnType<typeof setTimeout> | null = null

const displayProducts = computed(() => products.value)

const topProduct = computed(() => {
  return activeTab.value === 'deposit' ? depositTopRate.value : savingTopRate.value
})

const getUniqueTerms = (options: any[]) => {
  if (!options) return []
  const terms = options.map(o => o.save_trm)
  return [...new Set(terms)].sort((a, b) => a - b)
}

const getMaxRate = (product: any) => {
  if (product.max_intr_rate2 != null) return Number(product.max_intr_rate2).toFixed(2)
  if (!product.options || product.options.length === 0) return '0.00'
  return Math.max(...product.options.map((o: any) => o.intr_rate2 || 0)).toFixed(2)
}

// 목록 조회 — F1303-2 필터/검색/정렬 엔드포인트
const fetchProducts = async () => {
  loading.value = true
  try {
    const res = await api.get(`/finlife/api/products/${activeTab.value}/`, {
      params: {
        search: search.value || undefined,
        kor_co_nm: korCoNm.value || undefined,
        ordering: ordering.value || undefined,
      },
    })
    products.value = res.data
  } catch (error) {
    console.error('Failed to fetch financial products', error)
    products.value = []
  } finally {
    loading.value = false
  }
}

// 최고 금리 상품(하이라이트) + 은행 필터 옵션은 탭 전환 시 1회 로드
const fetchTabMeta = async () => {
  try {
    const topUrl = activeTab.value === 'deposit' ? '/finlife/api/top-rate/' : '/finlife/api/top-saving-rate/'
    const [topRes, allRes] = await Promise.all([
      api.get(topUrl),
      api.get(`/finlife/api/products/${activeTab.value}/`),
    ])
    if (activeTab.value === 'deposit') depositTopRate.value = topRes.data
    else savingTopRate.value = topRes.data
    bankOptions.value = [...new Set(allRes.data.map((p: any) => p.kor_co_nm))].sort() as string[]
  } catch (error) {
    console.error('Failed to fetch tab meta', error)
  }
}

const setTab = (tab: 'deposit' | 'saving') => {
  if (activeTab.value === tab) return
  activeTab.value = tab
  korCoNm.value = ''
  search.value = ''
  fetchTabMeta()
  fetchProducts()
}

const updateData = async () => {
  loading.value = true
  try {
    const depositResponse = await api.post('/finlife/api/save-deposit-products/')
    const savingResponse = await api.post('/finlife/api/save-saving-products/')
    const createdProducts =
      depositResponse.data.products_created + savingResponse.data.products_created
    const createdOptions =
      depositResponse.data.options_created + savingResponse.data.options_created
    alert(`데이터 저장 완료\n신규 상품 ${createdProducts}건 / 신규 옵션 ${createdOptions}건`)
    await fetchTabMeta()
    await fetchProducts()
  } catch (error: any) {
    const detail = error.response?.data?.error || error.response?.data?.detail
    alert(detail ? `데이터 업데이트 실패: ${detail}` : '데이터 업데이트에 실패했습니다.')
    loading.value = false
  }
}

// 검색어는 디바운스, 은행/정렬은 즉시 재조회
watch(search, () => {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(fetchProducts, 350)
})
watch([korCoNm, ordering], fetchProducts)

onMounted(() => {
  fetchTabMeta()
  fetchProducts()
})
</script>
