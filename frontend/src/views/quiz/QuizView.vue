<template>
  <div class="max-w-2xl mx-auto py-6 sm:py-10 pb-24 sm:pb-10">
    <div v-if="loading" class="py-20 text-center">
      <div class="animate-spin text-4xl mb-4 text-primary">🌀</div>
      <p class="text-gray-400 font-bold text-lg">새로운 퀴즈를 준비 중입니다...</p>
    </div>

    <div v-else-if="quiz && !result" class="toss-card !p-5 sm:!p-10 space-y-6 sm:space-y-8">
      <!-- Header: 카테고리 + 타이머 -->
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <span class="bg-primary-light text-primary text-xs font-black px-3 py-1.5 rounded-full uppercase tracking-widest">
            {{ quiz.category || 'QUIZ' }}
          </span>
          <span v-if="quiz.level" class="text-xs font-bold px-2.5 py-1.5 rounded-full"
            :class="quiz.level <= 1 ? 'bg-emerald-100 text-emerald-600' : quiz.level <= 3 ? 'bg-amber-100 text-amber-600' : 'bg-red-100 text-red-600'">
            Lv.{{ quiz.level }}
          </span>
        </div>
        <!-- 타이머 -->
        <div class="flex items-center gap-1.5 text-gray-400">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke-width="2"/><path stroke-linecap="round" stroke-width="2" d="M12 6v6l4 2"/></svg>
          <span class="font-black text-sm tabular-nums">{{ formattedTime }}</span>
        </div>
      </div>

      <!-- 문제 -->
      <div class="space-y-3">
        <h2 class="text-2xl font-black text-gray-900 leading-snug">
          {{ quiz.question }}
        </h2>
        <p class="text-sm font-medium text-gray-400">정답을 선택하고 제출 버튼을 눌러주세요.</p>
      </div>

      <!-- 선택지 -->
      <div class="grid grid-cols-1 gap-3">
        <label
          v-for="(option, index) in quiz.options"
          :key="index"
          class="group relative flex items-center p-5 rounded-2xl border-2 cursor-pointer transition-all duration-200 active:scale-[0.98]"
          :class="selectedAnswer === index
            ? 'border-primary bg-primary-light/40 shadow-md shadow-primary/10'
            : 'border-gray-100 bg-gray-50 hover:border-primary/30 hover:bg-primary-light/10'"
        >
          <input type="radio" name="answer" :value="index" v-model="selectedAnswer" class="hidden">
          <div
            class="w-8 h-8 rounded-xl flex items-center justify-center text-sm font-black flex-shrink-0 mr-4 transition-all duration-200"
            :class="selectedAnswer === index ? 'bg-primary text-white' : 'bg-white text-gray-400 border-2 border-gray-200'"
          >
            {{ (['①','②','③','④'] as const)[index as 0|1|2|3] }}
          </div>
          <span class="font-bold transition-colors duration-200 leading-snug"
            :class="selectedAnswer === index ? 'text-primary' : 'text-gray-700'">
            {{ option }}
          </span>
          <span v-if="selectedAnswer === index" class="ml-auto text-primary font-black text-lg flex-shrink-0">✓</span>
        </label>
      </div>

      <!-- 제출 버튼 -->
      <button
        @click="handleSubmit"
        class="toss-btn-primary w-full flex items-center justify-center gap-3 text-lg py-4 transition-all"
        :class="selectedAnswer === null ? 'opacity-40 cursor-not-allowed' : 'shadow-xl shadow-primary/25'"
        :disabled="selectedAnswer === null"
      >
        <span>정답 제출하기</span>
        <span>→</span>
      </button>
    </div>

    <!-- 결과 화면 -->
    <div v-else-if="result" class="toss-card !p-10 space-y-8 animate-fade-in relative overflow-hidden">
      <!-- Confetti (정답일 때) -->
      <div v-if="result.is_correct" class="confetti-wrap" aria-hidden="true">
        <span v-for="i in 30" :key="i" class="confetti-dot" :style="confettiStyle(i)"></span>
      </div>

      <!-- 이모지 + 제목 -->
      <div class="text-center space-y-4 relative z-10">
        <div class="text-8xl leading-none" :class="result.is_correct ? 'animate-bounce' : 'animate-shake'">
          {{ result.is_correct ? '🎊' : '😢' }}
        </div>
        <h2 class="text-3xl font-black" :class="result.is_correct ? 'text-primary' : 'text-gray-800'">
          {{ result.is_correct ? '정답입니다!' : '아쉽게도 틀렸어요' }}
        </h2>
        <p class="text-sm font-bold text-gray-400">소요 시간: {{ formattedTime }}</p>
      </div>

      <!-- 선택지 결과 표시 -->
      <div class="grid grid-cols-1 gap-2 relative z-10">
        <div
          v-for="(option, index) in quiz.options"
          :key="index"
          class="flex items-center p-4 rounded-2xl border-2 transition-all"
          :class="getResultOptionClass(index as number)"
        >
          <div class="w-7 h-7 rounded-lg flex items-center justify-center text-xs font-black flex-shrink-0 mr-3"
            :class="getResultBadgeClass(index as number)">
            {{ index === Number(result.correct_index) ? '✓' : (index === selectedAnswer && !result.is_correct ? '✗' : (['①','②','③','④'] as const)[index as 0|1|2|3]) }}
          </div>
          <span class="font-bold text-sm leading-snug" :class="index === result.correct_index ? 'text-emerald-700' : 'text-gray-500'">
            {{ option }}
          </span>
        </div>
      </div>

      <!-- AI 해설 -->
      <div class="bg-gray-50 p-6 rounded-2xl border-l-4 border-primary/40 relative z-10">
        <h4 class="text-xs font-black text-primary uppercase tracking-widest mb-2">해설</h4>
        <p class="text-base font-bold text-gray-700 leading-relaxed">{{ result.explanation }}</p>
      </div>

      <!-- 포인트 -->
      <div v-if="result.is_correct" class="relative z-10 text-center">
        <div class="inline-block py-4 px-10 bg-gradient-to-r from-primary to-primary-dark rounded-2xl shadow-xl shadow-primary/20">
          <p class="text-white text-xl font-black">💰 +10 포인트 적립!</p>
        </div>
      </div>

      <!-- 다음 액션 -->
      <div class="space-y-3 relative z-10">
        <button @click="resetQuiz" class="toss-btn-primary w-full text-lg py-4">다른 퀴즈 도전하기</button>
        <router-link to="/buddy" class="block text-center text-gray-400 font-bold hover:text-gray-600 transition-colors py-2">나의 버디 보러가기</router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'

const quiz = ref<any>(null)
const loading = ref(false)
const result = ref<any>(null)
const selectedAnswer = ref<number | null>(null)
const authStore = useAuthStore()

// 타이머
const elapsed = ref(0)
let timerInterval: ReturnType<typeof setInterval> | null = null

const formattedTime = computed(() => {
  const m = Math.floor(elapsed.value / 60)
  const s = elapsed.value % 60
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
})

const startTimer = () => {
  stopTimer()
  elapsed.value = 0
  timerInterval = setInterval(() => { elapsed.value++ }, 1000)
}

const stopTimer = () => {
  if (timerInterval) { clearInterval(timerInterval); timerInterval = null }
}

// 정답/오답 선택지 스타일
const getResultOptionClass = (index: number) => {
  const correctIdx = Number(result.value?.correct_index)
  if (index === correctIdx) return 'border-emerald-400 bg-emerald-50'
  if (index === selectedAnswer.value && !result.value?.is_correct) return 'border-red-300 bg-red-50'
  return 'border-gray-100 bg-white'
}

const getResultBadgeClass = (index: number) => {
  const correctIdx = Number(result.value?.correct_index)
  if (index === correctIdx) return 'bg-emerald-500 text-white'
  if (index === selectedAnswer.value && !result.value?.is_correct) return 'bg-red-400 text-white'
  return 'bg-gray-100 text-gray-400'
}

// 컨페티
const confettiStyle = (i: number) => {
  const colors = ['#534AB7', '#7F77DD', '#378ADD', '#85B7EB', '#FDE68A', '#86EFAC', '#FCA5A5']
  return {
    left: `${(i * 37) % 100}%`,
    top: `${(i * 23) % 40}%`,
    background: colors[i % colors.length],
    animationDelay: `${(i * 0.1) % 1.5}s`,
    animationDuration: `${0.8 + (i % 5) * 0.2}s`,
    width: `${6 + (i % 4) * 2}px`,
    height: `${6 + (i % 4) * 2}px`,
  }
}

const fetchQuiz = async () => {
  loading.value = true
  try {
    const response = await api.get('/quiz/api/')
    quiz.value = response.data
    result.value = null
    selectedAnswer.value = null
    startTimer()
  } catch (error) {
    console.error('Failed to fetch quiz', error)
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  if (selectedAnswer.value === null) return
  stopTimer()
  try {
    const response = await api.post('/quiz/api/check/', { answer: selectedAnswer.value })
    result.value = response.data
    if (response.data.is_correct) authStore.fetchUser()
  } catch (error) {
    console.error('Failed to submit answer', error)
  }
}

const resetQuiz = () => fetchQuiz()

onMounted(fetchQuiz)
onUnmounted(stopTimer)
</script>

<style scoped>
.animate-fade-in { animation: fadeIn 0.5s cubic-bezier(0.16, 1, 0.3, 1); }
@keyframes fadeIn { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }

.animate-shake { animation: shake 0.5s cubic-bezier(0.36, 0.07, 0.19, 0.97); }
@keyframes shake {
  10%, 90% { transform: translateX(-2px); }
  20%, 80% { transform: translateX(4px); }
  30%, 50%, 70% { transform: translateX(-6px); }
  40%, 60% { transform: translateX(6px); }
}

.confetti-wrap { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
.confetti-dot {
  position: absolute;
  border-radius: 2px;
  animation: confettiFall linear forwards;
}
@keyframes confettiFall {
  0%   { transform: translateY(-20px) rotate(0deg); opacity: 1; }
  100% { transform: translateY(120px) rotate(360deg); opacity: 0; }
}
</style>
