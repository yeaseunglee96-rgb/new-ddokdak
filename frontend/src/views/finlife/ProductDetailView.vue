<template>
  <div class="max-w-4xl mx-auto px-4 py-6 animate-fade-in">
    <!-- 뒤로가기 -->
    <button @click="goBack" class="mb-6 text-sm font-black text-gray-400 hover:text-primary transition-colors">
      ← 상품 목록으로
    </button>

    <div v-if="loading" class="space-y-6">
      <div class="h-40 bg-gray-100 animate-pulse rounded-[2rem]"></div>
      <div class="h-64 bg-gray-100 animate-pulse rounded-[2rem]"></div>
    </div>

    <div v-else-if="!product" class="toss-card py-40 text-center">
      <p class="text-gray-400 font-black text-xl">상품 정보를 찾을 수 없습니다.</p>
    </div>

    <template v-else>
      <!-- 헤더 -->
      <div class="toss-card !bg-secondary-light border-none p-8 mb-8 flex flex-col md:flex-row justify-between items-start gap-6">
        <div class="space-y-3">
          <span class="text-sm font-black text-primary uppercase tracking-widest bg-primary-light px-3 py-1 rounded-full">
            {{ product.kor_co_nm }} | {{ type === 'deposit' ? '정기예금' : '적금' }}
          </span>
          <h1 class="text-4xl font-black text-[#0C447C] leading-tight">{{ product.fin_prdt_nm }}</h1>
          <p class="text-[#0C447C] font-bold opacity-80">가입 대상: {{ product.join_member }}</p>
        </div>
        <div class="text-right flex-shrink-0">
          <p class="text-xs font-black text-gray-400 uppercase tracking-widest mb-1">최고 우대 금리</p>
          <p class="text-5xl font-black text-primary tracking-tighter">{{ maxRate }}%</p>
        </div>
      </div>

      <!-- 로그인 안내 -->
      <div v-if="!isAuthenticated" class="bg-amber-50 border-2 border-amber-200 rounded-2xl p-5 mb-8 flex items-center justify-between gap-4">
        <p class="font-bold text-amber-700 text-sm">🔒 가입은 로그인 후 이용할 수 있습니다.</p>
        <RouterLink :to="{ name: 'login' }" class="bg-amber-500 text-white font-black px-5 py-2.5 rounded-xl hover:scale-105 active:scale-95 transition-all whitespace-nowrap">
          로그인하기
        </RouterLink>
      </div>

      <!-- 기간별 금리 옵션 + 가입하기 (F1303-3) -->
      <div class="space-y-4 mb-8">
        <h3 class="text-xl font-black text-gray-900 flex items-center gap-2"><span>📊</span> 가입 기간별 금리 안내</h3>
        <div class="bg-white border border-gray-100 rounded-3xl overflow-hidden shadow-sm">
          <table class="w-full text-left">
            <thead class="bg-gray-50 border-b border-gray-100">
              <tr>
                <th class="py-4 px-6 text-xs font-black text-gray-500 uppercase tracking-widest">가입 기간</th>
                <th v-if="type === 'saving'" class="py-4 px-6 text-xs font-black text-gray-500 uppercase tracking-widest">적립 유형</th>
                <th class="py-4 px-6 text-xs font-black text-gray-500 uppercase tracking-widest">기본 금리</th>
                <th class="py-4 px-6 text-xs font-black text-primary uppercase tracking-widest">최고 우대 금리</th>
                <th class="py-4 px-6 text-xs font-black text-gray-500 uppercase tracking-widest text-right">가입</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-for="opt in sortedOptions" :key="opt.id" class="hover:bg-gray-50/50 transition-colors">
                <td class="py-4 px-6 font-black text-gray-900">{{ opt.save_trm }}개월</td>
                <td v-if="type === 'saving'" class="py-4 px-6 font-bold text-gray-600">{{ opt.rsrv_type_nm }}</td>
                <td class="py-4 px-6 font-bold text-gray-600">{{ opt.intr_rate > 0 ? opt.intr_rate + '%' : '-' }}</td>
                <td class="py-4 px-6 font-black text-primary text-lg">{{ opt.intr_rate2 > 0 ? opt.intr_rate2 + '%' : '-' }}</td>
                <td class="py-4 px-6 text-right">
                  <!-- ③ 로그인 사용자에게만 가입 버튼 노출 -->
                  <template v-if="isAuthenticated">
                    <button
                      v-if="!subscriptions[opt.id]"
                      @click="subscribe(opt)"
                      :disabled="pending === opt.id"
                      class="bg-primary text-white text-sm font-black px-4 py-2 rounded-xl hover:scale-105 active:scale-95 transition-all disabled:opacity-50"
                    >
                      {{ pending === opt.id ? '처리 중...' : '가입하기' }}
                    </button>
                    <button
                      v-else
                      @click="unsubscribe(opt)"
                      :disabled="pending === opt.id"
                      class="bg-gray-100 text-gray-500 text-sm font-black px-4 py-2 rounded-xl hover:bg-red-50 hover:text-red-500 transition-all disabled:opacity-50"
                    >
                      ✓ 가입됨 (취소)
                    </button>
                  </template>
                  <span v-else class="text-xs font-bold text-gray-300">로그인 필요</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- 상세 정보 -->
      <div class="space-y-6">
        <div class="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm space-y-4">
          <h4 class="text-sm font-black text-gray-400 uppercase tracking-widest flex items-center gap-2"><span>✨</span> 우대 조건</h4>
          <div class="bg-gray-50 p-4 rounded-xl">
            <p class="text-[15px] font-bold text-gray-700 leading-relaxed whitespace-pre-wrap break-words">{{ product.spcl_cnd || '별도 우대 조건 없음' }}</p>
          </div>
        </div>

        <div class="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm space-y-4">
          <h4 class="text-sm font-black text-gray-400 uppercase tracking-widest flex items-center gap-2"><span>📝</span> 가입 방법</h4>
          <div class="flex flex-wrap gap-2">
            <span v-for="way in (product.join_way || '').split(',')" :key="way" class="bg-gray-100 text-gray-600 font-bold px-3 py-1.5 rounded-lg text-sm">
              {{ way.trim() }}
            </span>
          </div>
        </div>

        <!-- 근처 은행 찾기 + 경로 안내 (F1306) — 가입 방법 아래 배치 -->
        <div class="bg-white p-6 rounded-3xl border border-gray-100 shadow-sm space-y-5">
          <div class="space-y-1">
            <h4 class="text-sm font-black text-gray-400 uppercase tracking-widest flex items-center gap-2"><span>🗺️</span> 근처 은행 찾기 &amp; 경로 안내</h4>
            <p class="text-sm font-bold text-gray-500">현재 위치를 기준으로 {{ product.kor_co_nm }} 지점을 가까운 순으로 찾고, 자동차 경로를 확인해 보세요.</p>
          </div>
          <BankMapPanel compact :bank-name="product.kor_co_nm" auto-locate :min-results="3" />
        </div>

        <div class="bg-gray-100/50 p-6 rounded-3xl border border-gray-100 space-y-4">
          <h4 class="text-sm font-black text-gray-500 uppercase tracking-widest flex items-center gap-2"><span>⚠️</span> 유의 사항</h4>
          <p class="text-sm font-bold text-gray-600 leading-relaxed whitespace-pre-wrap break-words">{{ product.etc_note || '별도 유의 사항 없음' }}</p>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'
import BankMapPanel from '@/components/bank/BankMapPanel.vue'
import { rememberDataCard } from '@/utils/recentDataCards'

const route = useRoute()
const router = useRouter()
const { isAuthenticated } = storeToRefs(useAuthStore())

const type = computed(() => route.params.type as 'deposit' | 'saving')
const finPrdtCd = computed(() => route.params.finPrdtCd as string)

const product = ref<any>(null)
const loading = ref(true)
const pending = ref<number | null>(null)
// { [optionId]: subscriptionId } — 가입 여부 + 취소용 구독 PK
const subscriptions = ref<Record<number, number>>({})

const sortedOptions = computed(() => {
  if (!product.value?.options) return []
  return [...product.value.options].sort((a, b) => a.save_trm - b.save_trm)
})

const maxRate = computed(() => {
  if (product.value?.max_intr_rate2 != null) return Number(product.value.max_intr_rate2).toFixed(2)
  if (!product.value?.options?.length) return '0.00'
  return Math.max(...product.value.options.map((o: any) => o.intr_rate2 || 0)).toFixed(2)
})

const fetchProduct = async () => {
  loading.value = true
  try {
    const res = await api.get(`/finlife/api/products/${type.value}/${finPrdtCd.value}/`)
    product.value = res.data
    rememberDataCard({
      card_type: type.value,
      external_id: finPrdtCd.value,
      title: product.value.fin_prdt_nm,
      subtitle: `${product.value.kor_co_nm} · 최고 우대 금리 ${maxRate.value}%`,
      url: `/finlife/${type.value}/${finPrdtCd.value}`,
      payload: {
        company: product.value.kor_co_nm,
        max_rate: maxRate.value,
      },
    })
  } catch (error) {
    console.error('Failed to fetch product detail', error)
    product.value = null
  } finally {
    loading.value = false
  }
}

// 내 가입 목록 → 이 상품 옵션의 가입 상태 매핑
const fetchSubscriptions = async () => {
  if (!isAuthenticated.value) return
  try {
    const res = await api.get(`/finlife/api/subscriptions/${type.value}/`)
    const map: Record<number, number> = {}
    res.data.forEach((s: any) => { map[s.option] = s.id })
    subscriptions.value = map
  } catch (error) {
    console.error('Failed to fetch subscriptions', error)
  }
}

const subscribe = async (opt: any) => {
  pending.value = opt.id
  try {
    const res = await api.post(`/finlife/api/subscriptions/${type.value}/`, { option: opt.id })
    subscriptions.value = { ...subscriptions.value, [opt.id]: res.data.id }
  } catch (error: any) {
    if (error.response?.status === 400) alert('이미 가입한 옵션입니다.')
    else if (error.response?.status === 403) alert('로그인이 필요합니다.')
    else alert('가입 처리 중 오류가 발생했습니다.')
  } finally {
    pending.value = null
  }
}

const unsubscribe = async (opt: any) => {
  const subId = subscriptions.value[opt.id]
  if (!subId) return
  pending.value = opt.id
  try {
    await api.delete(`/finlife/api/subscriptions/${type.value}/${subId}/`)
    const next = { ...subscriptions.value }
    delete next[opt.id]
    subscriptions.value = next
  } catch {
    alert('가입 취소 중 오류가 발생했습니다.')
  } finally {
    pending.value = null
  }
}

const goBack = () => {
  if (window.history.length > 1) router.back()
  else router.push({ name: 'financial-products' })
}

onMounted(async () => {
  await fetchProduct()
  await fetchSubscriptions()
})
</script>
