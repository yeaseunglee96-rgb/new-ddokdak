<template>
  <!-- 똑디 안내 챗봇: 어느 화면에서나 우측 하단에 떠 있는 플로팅 위젯 -->
  <div class="fixed bottom-3 right-3 sm:bottom-6 sm:right-6 z-[60] flex flex-col items-end">
    <!-- 채팅 패널 -->
    <Transition name="chat-pop">
      <div
        v-if="open"
        class="mb-3 w-[92vw] max-w-[380px] h-[82vh] max-h-[720px] bg-white rounded-toss shadow-toss-lg border border-gray-200 flex flex-col overflow-hidden"
      >
        <!-- 헤더 -->
        <div class="flex items-center gap-3 px-4 py-3 bg-primary text-white flex-shrink-0">
          <div class="w-9 h-9 rounded-full bg-white flex items-center justify-center overflow-hidden flex-shrink-0">
            <img :src="logoUrl" alt="똑디" class="w-full h-full object-contain" />
          </div>
          <div class="flex-1 min-w-0">
            <p class="font-bold leading-tight flex items-center gap-1.5">
              똑디
              <span class="inline-block w-1.5 h-1.5 rounded-full bg-green-300" aria-hidden="true" />
            </p>
            <p class="text-[11px] text-white/80 leading-tight">언제든 편하게 물어보세요 😊</p>
          </div>
          <button class="p-1.5 rounded-lg hover:bg-white/15 transition-colors" aria-label="닫기" @click="open = false">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
              <line x1="6" y1="6" x2="18" y2="18" /><line x1="18" y1="6" x2="6" y2="18" />
            </svg>
          </button>
        </div>

        <!-- 메시지 영역 -->
        <div ref="scrollEl" class="flex-1 overflow-y-auto px-4 py-4 space-y-3 bg-gradient-to-b from-primary-light/50 via-white to-primary-light/30">
          <div
            v-for="(m, i) in messages"
            :key="i"
            class="flex flex-col"
            :class="m.role === 'user' ? 'items-end' : 'items-start'"
          >
            <div
              class="max-w-[80%] px-3.5 py-2.5 rounded-2xl text-[14px] leading-relaxed whitespace-pre-wrap break-words"
              :class="bubbleClass(m)"
            >
              <p>{{ m.text }}</p>
            </div>
            <!-- 페이지 이동 / 안내(개인정보·자산 업로드) — 말풍선 다음에 테두리 없이 글자만 -->
            <button
              v-if="m.navigate"
              class="mt-1.5 ml-1 inline-flex items-center gap-1 text-[13px] font-bold text-primary hover:underline underline-offset-2 transition-colors"
              @click="goNavigate(m.navigate)"
            >
              <span>{{ m.navigate.external ? '안내 페이지 열기' : '이 페이지로 이동' }}</span>
              <span aria-hidden="true">{{ m.navigate.external ? '↗' : '→' }}</span>
            </button>
          </div>

          <!-- 로딩(타이핑) -->
          <div v-if="loading" class="flex justify-start">
            <div class="px-4 py-3 rounded-2xl bg-white border border-gray-200">
              <span class="inline-flex gap-1">
                <span class="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce" style="animation-delay: 0ms" />
                <span class="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce" style="animation-delay: 150ms" />
                <span class="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce" style="animation-delay: 300ms" />
              </span>
            </div>
          </div>
        </div>

        <!-- 입력 영역 -->
        <form class="flex items-center gap-2 p-3 border-t border-gray-100 bg-white flex-shrink-0" @submit.prevent="send">
          <input
            v-model="draft"
            type="text"
            placeholder="똑디에게 편하게 물어보세요…"
            class="flex-1 px-3.5 py-2.5 rounded-full bg-gray-100 text-[14px] outline-none focus:ring-2 focus:ring-primary/40"
            :disabled="loading"
          />
          <button
            type="submit"
            class="w-10 h-10 rounded-full bg-primary text-white flex items-center justify-center disabled:opacity-40 hover:bg-primary-dark transition-colors flex-shrink-0"
            :disabled="loading || !draft.trim()"
            aria-label="보내기"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="22" y1="2" x2="11" y2="13" /><polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          </button>
        </form>
      </div>
    </Transition>

    <!-- 토글 버튼 -->
    <button
      class="flex items-center justify-center hover:scale-105 active:scale-95 transition-transform"
      :class="open ? 'w-10 h-10 sm:w-12 sm:h-12 rounded-full bg-white shadow-toss-lg text-gray-500' : 'w-16 h-16 sm:w-20 sm:h-20'"
      :aria-label="open ? '챗봇 닫기' : '챗봇 열기'"
      @click="toggle"
    >
      <span v-if="open" class="text-xl sm:text-2xl">✕</span>
      <img v-else :src="logoUrl" alt="똑디 챗봇 열기" class="w-full h-full object-contain drop-shadow-xl" />
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import logoUrl from '@/assets/chatbot-logo.png'

interface NavigateTo {
  name: string
  path: string
  external: boolean
}

interface ChatMsg {
  role: 'user' | 'assistant'
  text: string
  navigate?: NavigateTo | null
}

const CHATBOT_API_URL = import.meta.env.VITE_CHATBOT_API_URL || '/chatbot/api'

const router = useRouter()
const open = ref(false)
const loading = ref(false)
const draft = ref('')
const sessionId = ref<string | null>(null)
const scrollEl = ref<HTMLElement | null>(null)

const GREETING = `안녕하세요, 저는 똑디예요! 🐣
금융이 어렵게 느껴지셔도 괜찮아요.
제가 옆에서 차근차근 도와드릴게요.

이런 걸 물어보실 수 있어요 👇
  💡 금융 용어 · 예적금 상품이 궁금해요
  🧭 "퀴즈 풀러 가고 싶어" 처럼 페이지 이동
  📄 자산 등록 방법 · 개인정보 안내

무엇이든 편하게 말씀해 주세요 😊`

const messages = ref<ChatMsg[]>([
  { role: 'assistant', text: GREETING },
])

function bubbleClass(m: ChatMsg) {
  return m.role === 'user'
    ? 'bg-primary text-white rounded-br-md'
    : 'bg-white text-gray-800 border border-gray-200 rounded-bl-md'
}

function toggle() {
  open.value = !open.value
  if (open.value) scrollToBottom()
}

async function scrollToBottom() {
  await nextTick()
  if (scrollEl.value) scrollEl.value.scrollTop = scrollEl.value.scrollHeight
}

function goNavigate(nav: NavigateTo) {
  if (nav.external) {
    // 외부 안내 페이지(노션 등)는 새 탭으로 연다.
    window.open(nav.path, '_blank', 'noopener')
  } else {
    open.value = false
    router.push(nav.path)
  }
}

async function send() {
  const text = draft.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', text })
  draft.value = ''
  loading.value = true
  scrollToBottom()

  try {
    const { data } = await api.post(`${CHATBOT_API_URL}/chat/`, {
      session_id: sessionId.value,
      message: text,
    })
    sessionId.value = data.session_id
    messages.value.push({
      role: 'assistant',
      text: data.reply,
      navigate: data.action === 'NAVIGATE' ? data.navigate_to : null,
    })
  } catch {
    messages.value.push({
      role: 'assistant',
      text: '죄송해요, 지금은 응답을 받지 못했어요. 잠시 후 다시 시도해 주세요.',
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}
</script>

<style scoped>
.chat-pop-enter-active,
.chat-pop-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
  transform-origin: bottom right;
}
.chat-pop-enter-from,
.chat-pop-leave-to {
  opacity: 0;
  transform: scale(0.92) translateY(12px);
}
</style>
