<template>
  <div class="max-w-2xl mx-auto py-10">
    <!-- 로딩 -->
    <div v-if="loading" class="py-20 text-center">
      <div class="animate-spin text-4xl mb-4 text-primary">🌀</div>
      <p class="text-gray-400 font-bold text-lg">레벨 진단을 준비 중입니다...</p>
    </div>

    <!-- 진단 문항 풀이 -->
    <div v-else-if="!result && current" class="toss-card !p-12 space-y-10">
      <div class="space-y-4">
        <div class="flex items-center space-x-2">
          <span class="bg-primary-light text-primary text-xs font-black px-3 py-1 rounded-full uppercase tracking-widest">레벨 진단</span>
          <span class="text-gray-400 font-bold text-sm">{{ index + 1 }} / {{ questions.length }}</span>
          <div class="h-1 flex-1 bg-gray-100 rounded-full overflow-hidden">
            <div class="h-full bg-primary transition-all duration-300" :style="{ width: progressPct + '%' }"></div>
          </div>
        </div>
        <h2 class="text-2xl md:text-3xl font-black text-gray-900 leading-tight">
          {{ current.question }}
        </h2>
        <p class="text-gray-500 font-medium text-base">정답을 모르겠다면 가장 가깝다고 생각하는 답을 골라주세요.</p>
      </div>

      <div class="grid grid-cols-1 gap-4">
        <label
          v-for="(option, optIndex) in current.options"
          :key="optIndex"
          class="group relative flex items-center p-5 rounded-3xl border-2 cursor-pointer transition-all duration-200 active:scale-[0.98]"
          :class="selected === optIndex ? 'border-primary bg-primary-light/30 shadow-md' : 'border-gray-100 bg-gray-50 hover:border-gray-200'"
        >
          <input type="radio" name="answer" :value="optIndex" v-model="selected" class="hidden" />
          <div
            class="w-7 h-7 rounded-full border-2 mr-5 flex items-center justify-center transition-all duration-200 shrink-0"
            :class="selected === optIndex ? 'bg-primary border-primary text-white scale-110' : 'bg-white border-gray-200 text-transparent'"
          >
            <span class="text-xs font-black">✓</span>
          </div>
          <span class="text-lg font-bold transition-colors duration-200" :class="selected === optIndex ? 'text-primary' : 'text-gray-700'">
            {{ option }}
          </span>
        </label>
      </div>

      <div class="pt-4 flex items-center gap-3">
        <button
          v-if="index > 0"
          @click="goPrev"
          class="px-6 py-4 rounded-2xl border-2 border-gray-200 font-bold text-gray-500 hover:bg-gray-50 transition"
        >이전</button>
        <button
          @click="goNext"
          class="toss-btn-primary flex-1 shadow-2xl shadow-primary/30 flex items-center justify-center space-x-3 text-lg py-4"
          :disabled="selected === null"
        >
          <span>{{ isLast ? '결과 보기' : '다음' }}</span>
          <span class="text-2xl">→</span>
        </button>
      </div>
    </div>

    <!-- 평가 결과 -->
    <div v-else-if="result" class="toss-card !p-12 text-center space-y-8 animate-fade-in">
      <div class="space-y-3">
        <p class="text-sm font-black text-primary uppercase tracking-widest">나의 금융 레벨</p>
        <div class="text-6xl font-black text-primary">{{ result.level }}</div>
        <p class="text-gray-500 font-bold text-lg">
          18문제 중 <span class="text-gray-900 font-black">{{ result.score }}</span>문제 정답
        </p>
      </div>

      <!-- 점수 게이지 -->
      <div class="h-3 bg-gray-100 rounded-full overflow-hidden">
        <div class="h-full bg-primary transition-all duration-700" :style="{ width: scorePct + '%' }"></div>
      </div>

      <div class="bg-gray-100 p-7 rounded-[2.5rem] text-left border-l-[12px] border-primary/20">
        <h4 class="text-xs font-black text-primary uppercase tracking-widest mb-3">맞춤 코칭</h4>
        <p class="text-lg font-bold text-gray-800 leading-relaxed">{{ result.message }}</p>
      </div>

      <!-- 카테고리별 정답 -->
      <div v-if="result.categories?.length" class="grid grid-cols-2 sm:grid-cols-3 gap-3 text-left">
        <div
          v-for="c in result.categories"
          :key="c.category"
          class="bg-gray-50 rounded-2xl p-4 border border-gray-100"
        >
          <p class="text-xs font-black text-gray-400 mb-1">{{ c.category }}</p>
          <p class="text-lg font-black text-gray-800">{{ c.correct }} / {{ c.total }}</p>
        </div>
      </div>

      <div class="pt-2 space-y-3">
        <button @click="goHome" class="toss-btn-primary w-full text-lg py-5 shadow-2xl shadow-primary/30">똑닥 시작하기</button>
        <router-link to="/graph" class="block text-gray-400 font-bold hover:text-gray-600 transition-colors py-2">내 금융신경망 보러가기</router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'

interface DiagnosticQuestion {
  id: number
  category: string
  type: string
  level: number
  question: string
  options: string[]
}

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(true)
const questions = ref<DiagnosticQuestion[]>([])
const index = ref(0)
const answers = ref<Record<number, number>>({})
const result = ref<any>(null)

const current = computed(() => questions.value[index.value] || null)
const isLast = computed(() => index.value === questions.value.length - 1)
const progressPct = computed(() =>
  questions.value.length ? Math.round(((index.value) / questions.value.length) * 100) : 0
)
const scorePct = computed(() =>
  result.value && result.value.total ? Math.round((result.value.score / result.value.total) * 100) : 0
)

// 현재 문항의 선택값(저장된 답안과 동기화)
const selected = computed<number | null>({
  get: () => (current.value && answers.value[current.value.id] !== undefined ? answers.value[current.value.id] : null),
  set: (val) => {
    if (current.value && val !== null) answers.value[current.value.id] = val
  },
})

const fetchQuestions = async () => {
  loading.value = true
  try {
    const { data } = await api.get('/accounts/api/diagnostic/')
    questions.value = data.questions
  } catch (error) {
    console.error('Failed to load diagnostic', error)
  } finally {
    loading.value = false
  }
}

const goPrev = () => {
  if (index.value > 0) index.value -= 1
}

const goNext = async () => {
  if (selected.value === null) return
  if (isLast.value) {
    await submit()
  } else {
    index.value += 1
  }
}

const submit = async () => {
  loading.value = true
  try {
    const { data } = await api.post('/accounts/api/diagnostic/submit/', { answers: answers.value })
    result.value = data
    // 진단 레벨이 사용자 정보에 저장되었으므로 갱신
    authStore.fetchUser()
  } catch (error) {
    console.error('Failed to submit diagnostic', error)
  } finally {
    loading.value = false
  }
}

const goHome = () => {
  router.push('/')
}

onMounted(fetchQuestions)
</script>

<style scoped>
.animate-fade-in { animation: fadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1); }
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
