<template>
  <div class="max-w-4xl mx-auto space-y-10 py-6 animate-fade-in">
    <div class="page-banner flex flex-col sm:flex-row sm:items-end justify-between gap-4">
      <div class="space-y-2">
        <h1 class="text-4xl font-black tracking-tight">처방전</h1>
        <p class="text-lg font-medium text-primary/70 dark:text-[#94a3b8]">내 데이터만으로 분석한 맞춤 처방전과 시황분석입니다.</p>
      </div>
      <div v-if="tokenStatus" class="flex items-center gap-3">
        <span class="text-sm font-bold text-gray-500 bg-gray-100 px-4 py-2 rounded-full">
          무료 {{ tokenStatus.free_prescriptions_remaining }}회 · 토큰 {{ tokenStatus.tokens }}개
        </span>
        <button
          @click="showPaymentModal = true"
          class="text-sm font-black text-primary bg-primary-light px-4 py-2 rounded-full hover:bg-primary/20 transition-colors"
        >
          토큰 충전
        </button>
      </div>
    </div>

    <!-- 탭 전환 -->
    <div class="flex gap-2 border-b-2 border-gray-100">
      <button
        v-for="tab in (['prescription', 'market'] as const)"
        :key="tab"
        @click="activeTab = tab"
        class="px-5 py-3 font-black text-sm transition-colors -mb-0.5 border-b-4"
        :class="activeTab === tab ? 'border-primary text-primary' : 'border-transparent text-gray-400 hover:text-gray-600'"
      >
        {{ tab === 'prescription' ? '처방전' : '시황분석' }}
      </button>
    </div>

    <!-- 처방전 탭 -->
    <div v-if="activeTab === 'prescription'" class="space-y-8">
      <!-- 처방전 슬립 -->
      <div class="toss-card !p-0 overflow-hidden border-2 border-dashed border-primary/30 dark:border-[rgba(127,119,221,0.3)] dark:!bg-[#151d2e]">
        <div class="bg-primary-light dark:bg-[rgba(127,119,221,0.18)] !p-6 flex flex-wrap items-center justify-between gap-4 border-b-2 border-dashed border-primary/30 dark:border-[rgba(127,119,221,0.3)]">
          <div class="flex items-center gap-3">
            <span class="text-3xl font-black text-primary italic">Rx</span>
            <div>
              <h3 class="text-xl font-black text-gray-900 dark:text-gray-100">처방전</h3>
              <p class="text-xs font-bold text-gray-400">
                {{ authStore.user?.nickname || authStore.user?.username }} 님 · Lv.{{ authStore.user?.level }}
              </p>
            </div>
          </div>
          <div class="flex gap-2">
            <button class="toss-btn-secondary !w-auto !py-2.5 !px-5 text-sm" @click="showHistoryModal = true; fetchHistory()">이전 처방전</button>
            <button class="toss-btn-primary !w-auto !py-2.5 !px-6" :disabled="generating" @click="generatePrescription">
              {{ generating ? '분석 중...' : prescription ? '다시 발행' : '처방전 발행하기' }}
            </button>
          </div>
        </div>

        <div v-if="prescription" class="!p-8 space-y-6">
          <p class="text-xs font-bold text-gray-400">
            {{ formatDate(prescription.created_at) }} · {{ prescription.cost_type === 'free' ? '무료' : '토큰 사용' }} 발행
          </p>

          <div class="space-y-1">
            <p class="text-xs font-black text-gray-400 uppercase tracking-widest">진단 소견</p>
            <p class="font-bold text-gray-700 dark:text-gray-300 leading-relaxed">{{ prescription.recommendation?.diagnosis }}</p>
          </div>

          <div v-if="prescription.recommendation?.prescription_items?.length" class="space-y-2">
            <p class="text-xs font-black text-gray-400 uppercase tracking-widest">처방 내역</p>
            <div
              v-for="(item, i) in prescription.recommendation.prescription_items" :key="i"
              class="flex items-start gap-3 toss-card !bg-gray-50 dark:!bg-[#1e2a3e] border-none !p-4"
            >
              <span class="text-xl">💊</span>
              <div class="flex-1 space-y-1">
                <div class="flex items-center gap-2 flex-wrap">
                  <span class="font-black text-gray-900 dark:text-gray-100">{{ item.name }}</span>
                  <span class="bg-secondary-light dark:bg-[rgba(96,165,250,0.15)] text-[#0C447C] dark:text-blue-300 text-xs font-black px-2.5 py-1 rounded-full">{{ item.dosage }}</span>
                </div>
                <p class="text-sm font-bold text-gray-500 dark:text-gray-400">{{ item.instruction }}</p>
              </div>
            </div>
          </div>

          <div v-if="prescription.recommendation?.precautions?.length" class="toss-card !bg-amber-50 dark:!bg-[rgba(217,119,6,0.1)] border-none !p-5 space-y-1">
            <p class="text-xs font-black text-amber-600 dark:text-amber-400 uppercase tracking-widest">⚠️ 주의사항</p>
            <ul class="space-y-1">
              <li v-for="(p, i) in prescription.recommendation.precautions" :key="i" class="text-sm font-bold text-amber-700 dark:text-amber-400">· {{ p }}</li>
            </ul>
          </div>

          <p v-if="prescription.recommendation?.follow_up" class="text-sm font-bold text-gray-400 italic border-t-2 border-dashed border-gray-100 dark:border-gray-700 pt-4">
            📅 {{ prescription.recommendation.follow_up }}
          </p>
        </div>
        <p v-else class="text-gray-400 font-bold italic py-12 text-center">아직 발행한 처방전이 없습니다. 위 버튼을 눌러 발행해 보세요.</p>
      </div>

      <!-- 지식수준 기반 빠른 진단 (무료·무제한, 기존 기능) -->
      <div class="space-y-6 pt-4 border-t-2 border-gray-100">
        <h3 class="text-xl font-black text-gray-900">📊 지식수준 기반 빠른 진단 <span class="text-xs font-bold text-gray-400">(무료·무제한)</span></h3>

        <div v-if="quickLoading && !quickResult" class="toss-card !p-12 space-y-4 animate-pulse">
          <div class="h-4 w-24 bg-gray-100 rounded-full"></div>
          <div class="h-6 w-2/3 bg-gray-100 rounded-full"></div>
        </div>

        <div v-else-if="quickResult" class="space-y-6">
          <div class="toss-card border-none bg-gradient-to-br from-primary to-primary-dark text-white !p-10 relative overflow-hidden">
            <div class="absolute -top-10 -right-10 w-48 h-48 rounded-full bg-white/10 blur-2xl"></div>
            <div class="relative flex flex-col md:flex-row gap-10 items-center">
              <!-- 계기판: 지식점수 / 퀴즈 정답률(달성률) / 자산 다각화도 -->
              <div class="flex gap-2 sm:gap-4 flex-shrink-0">
                <GaugeMeter :value="knowledgeScorePct" label="지식 점수" color="#ffffff" />
                <GaugeMeter :value="quickResult.quiz_accuracy_pct" label="퀴즈 달성률" color="#FDE68A" />
                <GaugeMeter :value="quickResult.diversification_pct" label="자산 다각화도" color="#86EFAC" />
              </div>
              <div class="flex-1 space-y-3 text-center md:text-left">
                <span
                  class="inline-block px-3 py-1 rounded-lg text-xs font-black uppercase tracking-widest"
                  :class="quickResult.status === '충분' ? 'bg-emerald-400/30 text-white' : 'bg-amber-400/30 text-white'"
                >
                  분석 상태: {{ quickResult.status }}
                </span>
                <h4 class="text-xl sm:text-2xl font-black leading-tight">"{{ quickResult.summary }}"</h4>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="toss-card space-y-4 !p-8 border-t-8 border-primary">
              <div class="flex items-center space-x-3">
                <span class="text-2xl">🎯</span>
                <h4 class="text-lg font-black text-gray-900">핵심 자산 전략</h4>
              </div>
              <p class="font-bold text-gray-600 leading-relaxed italic">"{{ quickResult.strategy }}"</p>
            </div>

            <div class="toss-card space-y-4 !p-8 border-t-8 border-secondary">
              <div class="flex items-center space-x-3">
                <span class="text-2xl">💎</span>
                <h4 class="text-lg font-black text-gray-900">추천 상품/자산</h4>
              </div>
              <div class="flex flex-wrap gap-3">
                <component
                  :is="assetLink(asset) ? 'router-link' : 'span'"
                  v-for="asset in quickResult.recommended_assets" :key="asset"
                  :to="assetLink(asset) || undefined"
                  class="bg-secondary-light text-[#0C447C] px-4 py-2 rounded-2xl font-black shadow-sm transition-all"
                  :class="assetLink(asset) ? 'hover:scale-105 hover:shadow-md cursor-pointer' : ''"
                >
                  {{ asset }}<span v-if="assetLink(asset)" class="ml-1">→</span>
                </component>
              </div>
            </div>
          </div>

          <div class="toss-card !bg-primary-light dark:!bg-[rgba(127,119,221,0.12)] dark:border dark:border-[rgba(127,119,221,0.3)] border-none p-8 flex flex-col md:flex-row items-center gap-6 group">
            <div class="text-5xl group-hover:rotate-12 transition-transform">🎓</div>
            <div class="space-y-1 flex-1">
              <h4 class="font-black text-primary dark:text-[#c4b8ff]">똑닥의 지식 강화 팁</h4>
              <p class="text-sm font-bold text-primary/80 dark:text-[#a899f0] leading-relaxed">{{ quickResult.learning_tip }}</p>
            </div>
            <button @click="$router.push('/quiz')" class="toss-btn-primary !py-2.5 !px-5 flex-shrink-0">학습하러 가기</button>
          </div>

          <!-- 맞춤 학습 사이트 바로가기 (보유 자산 분류 기반) -->
          <div class="space-y-4">
            <h4 class="text-lg font-black text-gray-900">📚 맞춤 학습 사이트 바로가기</h4>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <a
                v-for="category in (quickResult.learning_categories || DEFAULT_LEARNING_CATEGORIES)" :key="category"
                :href="LEARNING_SITES[category]?.url" target="_blank" rel="noopener"
                class="toss-card !p-5 flex items-center gap-4 hover:scale-[1.02] hover:shadow-md transition-all group"
              >
                <span class="text-3xl">{{ LEARNING_SITES[category]?.emoji }}</span>
                <div class="flex-1">
                  <p class="font-black text-gray-900 group-hover:text-primary transition-colors">{{ LEARNING_SITES[category]?.title }}</p>
                  <p class="text-xs font-bold text-gray-400">{{ LEARNING_SITES[category]?.description }}</p>
                </div>
                <span class="text-gray-300 group-hover:text-primary transition-colors">→</span>
              </a>
            </div>
          </div>
        </div>

        <div v-else class="toss-card py-16 text-center space-y-4">
          <p class="text-4xl">🧐</p>
          <p class="text-gray-400 font-black">빠른 진단 결과를 불러올 수 없습니다.</p>
          <button @click="fetchQuickRecommendation()" class="toss-btn-primary !w-auto mx-auto">다시 시도하기</button>
        </div>
      </div>
    </div>

    <!-- 시황분석 탭 -->
    <div v-else class="space-y-6">
      <div v-if="prescription" class="toss-card !p-10 space-y-6 border-t-8 border-secondary">
        <h3 class="text-2xl font-black text-gray-900">시황 리스크 리포트</h3>
        <p class="text-gray-600 font-bold leading-relaxed">{{ prescription.market_report?.report_summary }}</p>

        <div v-if="prescription.market_report?.risks?.length" class="space-y-4">
          <div v-for="(risk, i) in prescription.market_report.risks" :key="i" class="toss-card !bg-gray-50 border-none !p-6 space-y-2">
            <div class="flex items-center gap-2">
              <span class="bg-amber-100 text-amber-700 text-xs font-black px-2.5 py-1 rounded-full">{{ risk.category }}</span>
              <h4 class="font-black text-gray-900">{{ risk.title }}</h4>
            </div>
            <p class="text-sm text-gray-600 font-bold">{{ risk.description }}</p>
            <div v-if="risk.related_holdings?.length" class="flex flex-wrap gap-2">
              <span v-for="h in risk.related_holdings" :key="h" class="text-xs font-bold text-gray-500 bg-white px-2.5 py-1 rounded-full border border-gray-200">
                관련 자산: {{ h }}
              </span>
            </div>
          </div>
        </div>
      </div>
      <p v-else class="toss-card py-24 text-center text-gray-400 font-bold italic">먼저 처방전을 발행하면 시황분석도 함께 생성됩니다.</p>
    </div>

    <!-- 이전 처방전 히스토리 모달 -->
    <Teleport to="body">
      <div v-if="showHistoryModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm" @click.self="showHistoryModal = false">
        <div class="bg-white rounded-3xl shadow-2xl w-full max-w-2xl max-h-[85vh] flex flex-col mx-4">
          <div class="flex items-center justify-between px-8 py-5 border-b border-gray-100">
            <h3 class="text-xl font-black text-gray-900">이전 처방전</h3>
            <button class="text-gray-400 hover:text-gray-700 text-2xl font-black leading-none" @click="showHistoryModal = false">×</button>
          </div>
          <div class="overflow-y-auto flex-1 p-6 space-y-3">
            <div v-if="historyLoading" class="py-16 text-center">
              <div class="animate-spin text-4xl inline-block text-primary">🌀</div>
            </div>
            <div v-else-if="!prescriptionHistory.length" class="py-16 text-center text-gray-400 font-bold">발행된 처방전이 없습니다.</div>
            <button
              v-else
              v-for="item in prescriptionHistory" :key="item.id"
              class="w-full text-left toss-card !p-5 hover:border-primary/40 border-2 border-transparent transition-all"
              @click="loadHistoryItem(item)"
            >
              <div class="flex items-center justify-between gap-4">
                <div class="space-y-1">
                  <p class="font-black text-gray-900 text-sm">{{ formatDate(item.created_at) }}</p>
                  <p class="text-xs font-bold text-gray-400">
                    Lv.{{ item.tier_at_creation }} · {{ item.cost_type === 'free' ? '무료' : '토큰 사용' }}
                  </p>
                  <p v-if="item.recommendation?.diagnosis" class="text-sm font-bold text-gray-600 line-clamp-2">{{ item.recommendation.diagnosis }}</p>
                </div>
                <span class="text-gray-300 flex-shrink-0">→</span>
              </div>
            </button>
          </div>
        </div>
      </div>
    </Teleport>

    <PaymentModal
      v-if="showPaymentModal && tokenStatus"
      :bank-name="tokenStatus.payment_bank_name"
      :account-number="tokenStatus.payment_account_number"
      :account-holder="tokenStatus.payment_account_holder"
      :token-cost="tokenStatus.prescription_token_cost"
      :price-per-unit="tokenStatus.token_price_per_unit_won"
      :initial-pending="tokenStatus.has_pending_charge_request"
      @close="showPaymentModal = false"
      @requested="fetchTokenStatus"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'
import PaymentModal from './PaymentModal.vue'
import GaugeMeter from './GaugeMeter.vue'

const authStore = useAuthStore()

type Prescription = {
  id: number
  created_at: string
  tier_at_creation: number
  cost_type: 'free' | 'token'
  recommendation: any
  market_report: any
}

type TokenStatus = {
  free_prescriptions_remaining: number
  tokens: number
  has_pending_charge_request: boolean
  prescription_token_cost: number
  token_price_per_unit_won: number
  payment_bank_name: string
  payment_account_number: string
  payment_account_holder: string
}

const activeTab = ref<'prescription' | 'market'>('prescription')
const tokenStatus = ref<TokenStatus | null>(null)
const prescription = ref<Prescription | null>(null)
const generating = ref(false)
const showPaymentModal = ref(false)
const showHistoryModal = ref(false)
const prescriptionHistory = ref<Prescription[]>([])
const historyLoading = ref(false)

// 지식수준 기반 빠른 진단 (기존 기능, 무료·무제한 — /recommend/api/ 그대로 사용)
const quickResult = ref<any>(null)
const quickLoading = ref(true)

const knowledgeScorePct = computed(() => Math.round((authStore.user?.knowledge_score || 0) * 100))

const ASSET_LINKS: Record<string, string> = {
  'ETF': '/etf', '주식': '/etf', '배당주': '/etf', '리츠': '/etf',
  '국채': '/finlife', '국공채': '/finlife', '채권': '/finlife', '펀드': '/finlife',
  '예금': '/finlife', '적금': '/finlife', '예적금': '/finlife',
  'CMA': '/finlife', 'MMDA': '/finlife', 'MMF': '/finlife',
}
// LLM이 생성한 자유 텍스트라 위 키워드에 안 걸리는 표현도 나올 수 있으므로,
// 완전히 매칭이 없을 때는 클릭이 막히는 대신 예금/적금 비교 페이지로 보낸다.
const DEFAULT_ASSET_LINK = '/finlife'
const assetLink = (asset: string) => {
  const hit = Object.keys(ASSET_LINKS).find((key) => asset.includes(key))
  return hit ? ASSET_LINKS[hit] : DEFAULT_ASSET_LINK
}

// 분류(quiz.CATEGORY_CHOICES와 동일한 6분류)별 공식/공신력 있는 학습 사이트 — 보유 자산 비중이
// 큰 분류부터 보여준다(quickResult.learning_categories, 백엔드에서 정렬해 내려줌).
const LEARNING_SITES: Record<string, { title: string; url: string; description: string; emoji: string }> = {
  '일반': { title: '금융감독원 e-금융교육센터', url: 'https://www.fss.or.kr/edu/main/main.do', description: '금융 기초 지식 전반', emoji: '🏛️' },
  '증권': { title: '전국투자자교육협의회', url: 'https://www.kcie.or.kr/', description: '주식·펀드·ETF 투자교육', emoji: '📈' },
  '채권': { title: '한국은행 경제교육', url: 'https://www.bok.or.kr/portal/submain/submain/ecEdu.do?viewType=SUBMAIN&menuNo=200131', description: '채권·금리·경제 기초', emoji: '🏦' },
  '예금/적금': { title: '금융소비자 정보포털 파인', url: 'https://fine.fss.or.kr/', description: '예적금 상품 비교·금융정보', emoji: '💰' },
  '보험': { title: '내보험다모아', url: 'https://www.e-insmarket.or.kr/', description: '보험 비교·가입 정보', emoji: '🛡️' },
  '부동산': { title: '한국부동산원', url: 'https://www.reb.or.kr/', description: '부동산 정보·통계', emoji: '🏠' },
}
const DEFAULT_LEARNING_CATEGORIES = ['일반', '증권', '채권', '예금/적금', '보험', '부동산']

const formatDate = (iso: string) => new Date(iso).toLocaleString('ko-KR', { dateStyle: 'medium', timeStyle: 'short' })

const fetchHistory = async () => {
  historyLoading.value = true
  try {
    const response = await api.get('/recommend/api/prescription/history/')
    prescriptionHistory.value = response.data
  } catch (error) {
    console.error('History fetch failed', error)
  } finally {
    historyLoading.value = false
  }
}

const loadHistoryItem = (item: Prescription) => {
  prescription.value = item
  activeTab.value = 'prescription'
  showHistoryModal.value = false
}

const fetchQuickRecommendation = async () => {
  quickLoading.value = true
  try {
    const response = await api.get('/recommend/api/')
    quickResult.value = response.data
  } catch (error) {
    console.error('Quick recommendation fetch failed', error)
    quickResult.value = null
  } finally {
    quickLoading.value = false
  }
}

const fetchTokenStatus = async () => {
  const response = await api.get('/recommend/api/prescription/token-status/')
  tokenStatus.value = response.data
}

const generatePrescription = async () => {
  generating.value = true
  try {
    const response = await api.post('/recommend/api/prescription/generate/')
    prescription.value = response.data
    await fetchTokenStatus()
  } catch (error: any) {
    if (error.response?.status === 402) {
      showPaymentModal.value = true
    } else {
      console.error('Prescription generate failed', error)
    }
  } finally {
    generating.value = false
  }
}

onMounted(async () => {
  await Promise.all([fetchTokenStatus(), fetchQuickRecommendation()])
})
</script>
