<template>
  <div v-if="loading" class="py-40 text-center space-y-4 animate-pulse">
    <div class="text-4xl">...</div>
    <p class="text-gray-400 font-bold">프로필 정보를 불러오고 있습니다.</p>
  </div>

  <div v-else-if="person" class="max-w-6xl mx-auto px-4 py-6 space-y-8 animate-fade-in">
    <section class="profile-hero">
      <div v-if="isOwnProfile" class="flex flex-row gap-2 items-center absolute top-5 right-5 z-10">
        <!-- 다크모드 토글 -->
        <button
          type="button"
          class="flex items-center gap-1.5 px-3 py-2 rounded-xl text-sm font-bold transition-all bg-white/70 dark:bg-gray-800/70 backdrop-blur-md border border-gray-200 dark:border-white/10 hover:border-primary text-gray-600 dark:text-gray-200"
          @click="themeStore.toggle()"
          :title="themeStore.isDark ? '라이트 모드로 전환' : '다크 모드로 전환'"
        >
          <span>{{ themeStore.isDark ? '☀️' : '🌙' }}</span>
          <span class="hidden sm:inline">{{ themeStore.isDark ? '라이트 모드' : '다크 모드' }}</span>
        </button>
        <button type="button" class="edit-button" @click="goToEditProfile">
          회원 정보 수정
        </button>
      </div>

      <div class="hero-avatar-wrap">
        <div class="avatar" :style="getTierRingStyle(person.knowledge_score)">
          <img v-if="person.profile_image" :src="getMediaUrl(person.profile_image)" class="w-full h-full object-cover" />
          <span v-else>{{ person.nickname?.charAt(0) || person.username?.charAt(0) || 'U' }}</span>
        </div>
      </div>

      <div class="hero-content">
        <div class="hero-title-row">
          <h1>{{ person.nickname || person.username }}</h1>
          <span class="level-pill">{{ formatUserLevel(person.level) }}</span>
          <button
            type="button"
            class="tier-button"
            :class="tierButton.className"
            :aria-expanded="showTierDetails"
            @click="showTierDetails = !showTierDetails"
          >
            <span class="tier-mark">{{ tierButton.mark }}</span>
            <span class="tier-copy">
              <span class="tier-label">{{ tierButton.label }}</span>
              <span class="tier-sub">{{ tierButton.caption }}</span>
            </span>
          </button>
        </div>

        <p class="hero-meta">가입일: {{ formatDate(person.date_joined) }}</p>

        <div class="metric-grid">
          <div class="metric">
            <span>포인트</span>
            <strong>{{ person.points }}P</strong>
          </div>
          <div class="metric">
            <span>나이</span>
            <strong>{{ person.age || '-' }}</strong>
          </div>
          <div class="metric">
            <span>투자 경험</span>
            <strong>{{ person.investment_experience || '-' }}</strong>
          </div>
        </div>

        <div class="interest-strip">
          <span class="interest-label">관심 금융 분야</span>
          <div class="flex flex-wrap gap-2">
            <span v-for="tag in interestList" :key="tag" class="interest-chip">{{ tag }}</span>
            <span v-if="interestList.length === 0" class="text-sm font-bold text-white/55">설정된 분야가 없습니다.</span>
          </div>
        </div>

        <div v-if="showTierDetails" class="tier-panel">
          <div class="flex items-center justify-between gap-4">
            <div>
              <p class="text-xs font-black uppercase tracking-wider text-white/55">Learning Tier</p>
              <p class="text-lg font-black text-white">
                {{ tierButton.label }}
                <span class="text-sm text-white/60">{{ learningTierSummary.overall_score }}%</span>
              </p>
            </div>
            <button type="button" class="tier-panel-close" aria-label="닫기" @click="showTierDetails = false">x</button>
          </div>

          <div class="mt-5 grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div v-for="item in categoryTierDetails" :key="item.category" class="tier-field-row">
              <div class="flex items-center justify-between gap-3">
                <div>
                  <p class="text-sm font-black text-white">{{ item.category }}</p>
                  <p class="text-[11px] font-bold text-white/50">{{ item.correct }} / {{ item.total }} 정답</p>
                </div>
                <span class="field-tier-badge" :class="item.className">{{ item.label }}</span>
              </div>
              <div class="mt-3 h-1.5 overflow-hidden rounded-full bg-white/12">
                <div class="h-full rounded-full bg-white/90 transition-all duration-700" :style="{ width: item.score + '%' }"></div>
              </div>
            </div>
          </div>
        </div>

        <div>
          <div class="flex justify-between items-end gap-4 mb-2">
            <p class="text-sm font-black text-white/70">레벨 진행률</p>
            <p class="text-sm font-black text-white/85">
              {{ nextLevelPoints === 0 ? '최고 레벨입니다' : `다음 레벨까지 ${nextLevelPoints}P` }}
            </p>
          </div>
          <div class="h-2 w-full bg-white/20 rounded-full overflow-hidden">
            <div class="h-full bg-white transition-all duration-1000" :style="{ width: progress + '%' }"></div>
          </div>
        </div>
      </div>
    </section>

    <section class="toss-card space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-3 border-b border-gray-100 pb-4">
        <h2 class="text-xl font-black text-gray-900">가입 금융 상품</h2>
        <p class="text-sm font-bold text-gray-400">총 {{ financialProducts.length }}개 상품</p>
      </div>

      <div v-if="financialProducts.length" class="chart-shell">
        <Bar :data="rateChartData" :options="rateChartOptions" />
      </div>
      <div v-else class="empty-box">가입한 금융 상품이 없습니다.</div>

      <div v-if="financialProducts.length" class="product-table-scroll overflow-x-auto">
        <table class="w-full min-w-[720px] text-left">
          <thead>
            <tr class="text-xs font-black text-gray-400 uppercase tracking-widest border-b border-gray-100">
              <th class="py-3 pr-4">상품</th>
              <th class="py-3 px-4">구분</th>
              <th class="py-3 px-4">기간</th>
              <th class="py-3 px-4">기본 금리</th>
              <th class="py-3 px-4">최고 금리</th>
              <th class="py-3 pl-4">가입일</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-50">
            <tr v-for="item in financialProducts" :key="item.id" class="align-top">
              <td class="py-4 pr-4">
                <p class="font-black text-gray-900 leading-tight">{{ item.product_name }}</p>
                <p class="text-sm font-bold text-gray-400 mt-1">{{ item.bank_name }}</p>
              </td>
              <td class="py-4 px-4">
                <span class="type-badge" :class="item.type">{{ item.type_label }}</span>
              </td>
              <td class="py-4 px-4 font-bold text-gray-700">{{ item.save_trm }}개월</td>
              <td class="py-4 px-4 font-bold text-gray-700">{{ formatRate(item.intr_rate) }}</td>
              <td class="py-4 px-4 font-black text-primary">{{ formatRate(item.intr_rate2) }}</td>
              <td class="py-4 pl-4 font-bold text-gray-500">{{ formatDate(item.joined_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="toss-card space-y-6">
      <div class="flex items-center justify-between gap-3 border-b border-gray-100 pb-4">
        <h2 class="text-xl font-black text-gray-900">활동 기록</h2>
        <button v-if="isOwnProfile" @click="goToAnalysis" class="text-sm font-black text-primary hover:text-primary-dark">
          AI 분석
        </button>
      </div>

      <div class="activity-scroll divide-y divide-gray-50">
        <div
          v-for="post in posts"
          :key="post.id"
          class="activity-row group cursor-pointer active:scale-[0.99] transition-transform"
          @click="goToPost(post)"
        >
          <h3 class="activity-title group-hover:text-primary">{{ post.title }}</h3>
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-gray-300 uppercase tracking-tighter">{{ post.asset_id }}</span>
            <span class="text-xs font-bold text-gray-300">{{ formatDate(post.created_at) }}</span>
          </div>
        </div>
        <div v-if="posts.length === 0" class="py-16 text-center">
          <p class="text-gray-300 font-black">아직 작성한 게시글이 없습니다.</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Bar } from 'vue-chartjs'
import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip,
} from 'chart.js'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'
import { calculateUserLevel, formatUserLevel, getLevelRange, getTierRingStyle } from '@/utils/userLevel'

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend)

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const themeStore = useThemeStore()

const person = ref<any>(null)
const posts = ref<any[]>([])
const loading = ref(true)
const showTierDetails = ref(false)

const tierMeta: Record<string, { label: string; caption: string; mark: string; className: string }> = {
  bronze: { label: 'Bronze', caption: '기초 학습', mark: 'B', className: 'tier-bronze' },
  silver: { label: 'Silver', caption: '꾸준한 학습', mark: 'S', className: 'tier-silver' },
  gold: { label: 'Gold', caption: '탄탄한 이해', mark: 'G', className: 'tier-gold' },
  platinum: { label: 'Platinum', caption: '상급 학습자', mark: 'P', className: 'tier-platinum' },
  diamond: { label: 'Diamond', caption: '금융 마스터', mark: 'D', className: 'tier-diamond' },
}

const isOwnProfile = computed(() => authStore.user?.username === route.params.username)
const financialProducts = computed(() => person.value?.financial_products?.items || [])
const interestList = computed(() => {
  if (!person.value?.interest_stocks) return []
  return person.value.interest_stocks.split(',').map((s: string) => s.trim()).filter(Boolean)
})

const rateChartData = computed(() => ({
  labels: financialProducts.value.map((item: any) => item.product_name),
  datasets: [
    {
      label: '기본 금리',
      data: financialProducts.value.map((item: any) => item.intr_rate || 0),
      backgroundColor: '#7CC7A6',
      borderRadius: 6,
    },
    {
      label: '최고 우대 금리',
      data: financialProducts.value.map((item: any) => item.intr_rate2 || item.intr_rate || 0),
      backgroundColor: '#7F77DD',
      borderRadius: 6,
    },
  ],
}))

const rateChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom' as const,
      labels: {
        boxWidth: 12,
        boxHeight: 12,
        font: { weight: 'bold' as const },
      },
    },
    tooltip: {
      callbacks: {
        label: (context: any) => `${context.dataset.label}: ${Number(context.raw).toFixed(2)}%`,
      },
    },
  },
  scales: {
    x: {
      ticks: { font: { weight: 'bold' as const } },
      grid: { display: false },
    },
    y: {
      beginAtZero: true,
      title: {
        display: true,
        text: '금리(%)',
        font: { weight: 'bold' as const },
      },
    },
  },
}

const learningTierSummary = computed(() => {
  const score = Math.round((person.value?.knowledge_score || 0) * 100)
  const fallbackTier = score >= 90 ? 'diamond' : score >= 75 ? 'platinum' : score >= 60 ? 'gold' : score >= 40 ? 'silver' : 'bronze'

  return person.value?.learning_tier_summary || {
    overall_score: score,
    overall_tier: fallbackTier,
    categories: [],
  }
})

const tierButton = computed(() => {
  const tierKey = String(learningTierSummary.value.overall_tier || 'bronze').toLowerCase()
  return tierMeta[tierKey] || tierMeta.bronze
})

const categoryTierDetails = computed(() => {
  return (learningTierSummary.value.categories || []).map((item: any) => {
    const meta = tierMeta[String(item.tier || 'bronze').toLowerCase()] || tierMeta.bronze
    return { ...item, label: meta.label, className: meta.className }
  })
})

const nextLevelPoints = computed(() => {
  const points = person.value?.points || 0
  const level = calculateUserLevel(points)
  const range = getLevelRange(level)
  return range.max === null ? 0 : Math.max(0, range.max - points)
})

const progress = computed(() => {
  const pts = person.value?.points || 0
  const level = calculateUserLevel(pts)
  const range = getLevelRange(level)
  if (range.max === null) return 100
  return Math.min(100, Math.max(0, ((pts - range.min) / (range.max - range.min)) * 100))
})

const fetchProfile = async () => {
  const username = route.params.username as string
  if (!username) return

  loading.value = true
  showTierDetails.value = false
  try {
    const response = await api.get(`/accounts/api/profile/${username}/`)
    person.value = response.data
    posts.value = response.data.posts || []
  } catch (error) {
    console.error('Profile fetch failed', error)
  } finally {
    loading.value = false
  }
}

const getMediaUrl = (url: string) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  if (url.startsWith('profile/')) return `/media/${url}`
  return url.startsWith('/') ? url : `/${url}`
}

const formatDate = (dateStr: string) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  })
}

const formatRate = (rate: number | null | undefined) => {
  if (rate === null || rate === undefined) return '-'
  return `${Number(rate).toFixed(2)}%`
}

const goToEditProfile = () => {
  router.push({ name: 'profile-edit', params: { username: route.params.username } })
}

const goToPost = (post: any) => {
  router.push({ name: 'post-detail', params: { assetId: post.asset_id, postId: post.id } })
}

const goToAnalysis = () => {
  router.push({ name: 'investment-analysis', params: { username: route.params.username } })
}

onMounted(fetchProfile)
watch(() => route.params.username, fetchProfile)
</script>

<style scoped>
.animate-fade-in { animation: fadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1); }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

.profile-hero {
  position: relative;
  display: flex;
  align-items: center;
  gap: 36px;
  padding: 40px;
  border-radius: 8px;
  background: linear-gradient(135deg, #4f46b8, #256f8a);
  color: white;
  box-shadow: 0 22px 55px rgba(31, 41, 55, 0.16);
}

@media (max-width: 767px) {
  .profile-hero {
    flex-direction: column;
    padding: 32px;
  }
}

.edit-button {
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.16);
  color: white;
  padding: 9px 14px;
  font-size: 13px;
  font-weight: 900;
  transition: background 160ms ease, transform 160ms ease;
}

:global(.dark) .edit-button {
  background: rgba(255, 255, 255, 0.18);
  color: white;
}

.edit-button:hover {
  background: rgba(255, 255, 255, 0.24);
  transform: translateY(-1px);
}

.hero-avatar-wrap {
  display: flex;
  justify-content: center;
  flex: 0 0 160px;
}

.avatar {
  display: grid;
  place-items: center;
  width: 130px;
  height: 130px;
  overflow: hidden;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
  color: white;
  font-size: 42px;
  font-weight: 900;
  box-shadow: 0 18px 42px rgba(15, 23, 42, 0.18);
}

.hero-content {
  flex: 1 1 auto;
  min-width: 0;
  display: grid;
  gap: 16px;
}

.hero-title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding-right: 140px;
}

@media (max-width: 767px) {
  .hero-title-row {
    justify-content: center;
    padding-right: 0;
    padding-top: 24px;
  }
}

.hero-title-row h1 {
  margin: 0;
  color: white;
  font-size: 34px;
  font-weight: 900;
  letter-spacing: 0;
}

.hero-meta {
  color: rgba(255, 255, 255, 0.75);
  font-weight: 800;
}

@media (max-width: 767px) {
  .hero-meta {
    text-align: center;
  }
}

.level-pill {
  border-radius: 999px;
  background: white;
  color: #7f77dd;
  padding: 4px 12px;
  font-size: 12px;
  font-weight: 900;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

@media (max-width: 639px) {
  .metric-grid {
    grid-template-columns: 1fr;
  }
}

.metric {
  min-height: 72px;
  padding: 14px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
}

.metric span,
.interest-label {
  display: block;
  color: rgba(255, 255, 255, 0.62);
  font-size: 12px;
  font-weight: 900;
}

.metric strong {
  display: block;
  margin-top: 6px;
  color: white;
  font-size: 20px;
  font-weight: 900;
}

.interest-strip {
  display: grid;
  gap: 8px;
  padding: 14px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.08);
}

.interest-chip {
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.16);
  color: white;
  padding: 6px 10px;
  font-size: 12px;
  font-weight: 900;
}

.chart-shell {
  height: 320px;
  padding: 16px;
  border: 1px solid #eef0f4;
  border-radius: 8px;
  background: #fbfcfe;
}

.empty-box {
  display: grid;
  place-items: center;
  min-height: 220px;
  border: 1px dashed #d9dde5;
  border-radius: 8px;
  color: #9ca3af;
  font-weight: 900;
}

.product-table-scroll {
  max-height: 248px;
  overflow: auto;
  padding-right: 8px;
}

.activity-scroll {
  max-height: 270px;
  overflow-y: auto;
  padding-right: 8px;
}

.activity-row {
  padding: 12px 0;
}

.activity-row:first-child { padding-top: 0; }
.activity-row:last-child { padding-bottom: 0; }

.activity-title {
  margin-bottom: 5px;
  overflow: hidden;
  color: #1f2937;
  font-size: 15px;
  font-weight: 900;
  line-height: 1.25;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: color 160ms ease;
}

.product-table-scroll::-webkit-scrollbar,
.activity-scroll::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.product-table-scroll::-webkit-scrollbar-track,
.activity-scroll::-webkit-scrollbar-track {
  background: #f4f6f8;
  border-radius: 999px;
}

.product-table-scroll::-webkit-scrollbar-thumb,
.activity-scroll::-webkit-scrollbar-thumb {
  background: #d5d9e2;
  border-radius: 999px;
}

.product-table-scroll::-webkit-scrollbar-thumb:hover,
.activity-scroll::-webkit-scrollbar-thumb:hover {
  background: #b8bfcc;
}

.type-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 72px;
  padding: 6px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 900;
}

.type-badge.deposit {
  background: #e9f7f1;
  color: #16845c;
}

.type-badge.saving {
  background: #eef0ff;
  color: #5b55bc;
}

.tier-button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 38px;
  padding: 5px 12px 5px 6px;
  border: 1px solid rgba(255, 255, 255, 0.34);
  border-radius: 999px;
  color: #111827;
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.18);
  transition: transform 160ms ease, box-shadow 160ms ease;
}

.tier-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 16px 34px rgba(15, 23, 42, 0.24);
}

.tier-mark {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.84);
  font-size: 12px;
  font-weight: 900;
}

.tier-copy {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1.05;
}

.tier-label {
  font-size: 12px;
  font-weight: 900;
  letter-spacing: 0;
}

.tier-sub {
  margin-top: 2px;
  font-size: 10px;
  font-weight: 800;
  color: rgba(17, 24, 39, 0.62);
  white-space: nowrap;
}

.tier-panel {
  width: min(100%, 620px);
  padding: 18px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 8px;
  background: rgba(17, 24, 39, 0.24);
  box-shadow: 0 16px 34px rgba(15, 23, 42, 0.16);
}

.tier-panel-close {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
  color: rgba(255, 255, 255, 0.82);
  font-size: 14px;
  font-weight: 900;
}

.tier-field-row {
  min-height: 84px;
  padding: 14px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.08);
}

.field-tier-badge {
  flex-shrink: 0;
  min-width: 76px;
  padding: 5px 8px;
  border-radius: 999px;
  text-align: center;
  color: #111827;
  font-size: 11px;
  font-weight: 900;
}

.tier-bronze { background: linear-gradient(135deg, #f7d3ad, #b87345); }
.tier-silver { background: linear-gradient(135deg, #f8fafc, #aeb8c6); }
.tier-gold { background: linear-gradient(135deg, #fff2a8, #f3b72f); }
.tier-platinum { background: linear-gradient(135deg, #f5fbff, #85d4e8 48%, #c7f0ea); }
.tier-diamond { background: linear-gradient(135deg, #e7f7ff, #9be7ff 38%, #d8c7ff 72%, #ffffff); }
</style>
