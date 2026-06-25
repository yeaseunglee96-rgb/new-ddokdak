<template>
  <div class="min-h-screen flex flex-col transition-colors duration-300">
    <header class="sticky top-0 z-50 bg-white/70 dark:bg-[#0d1117]/80 backdrop-blur-xl border-b border-[#AFA9EC]/20 dark:border-white/10 transition-colors duration-300">
      <div class="max-w-6xl mx-auto px-6 h-20 flex items-center justify-between gap-4">
        <div class="flex items-center gap-1 min-w-0">
          <router-link to="/" class="flex items-center gap-2 group flex-shrink-0">
            <!-- 똑닥 캐릭터 로고 -->
            <img
              src="/logo-character.png"
              alt="똑닥 캐릭터"
              class="h-14 w-auto flex-shrink-0 group-hover:scale-105 transition-transform duration-300 drop-shadow-sm"
              aria-hidden="true"
            />
            <!-- 똑닥 로고 네임 (sm 이상에서 노출) -->
            <img
              src="/logo-name.png"
              alt="똑닥 — 내 손 안의 금융 주치의"
              class="hidden sm:block h-14 w-auto flex-shrink-0"
            />
          </router-link>

          <!-- Desktop nav: 충분한 너비가 보장되는 xl(1280px) 이상에서만 한 줄로 표시 -->
          <nav ref="desktopNavRef" class="hidden xl:flex items-center gap-1 ml-4">
          <template v-for="entry in navEntries" :key="entry.text">
            <div v-if="isGroup(entry)" class="relative">
              <button
                @click="toggleGroup(entry.text)"
                type="button"
                class="text-[14px] font-bold text-gray-500 hover:text-primary hover:bg-primary-pale/20 transition-all duration-200 whitespace-nowrap px-3 py-2 rounded-full flex items-center gap-1"
                :class="openGroup === entry.text ? '!text-primary !bg-primary-pale/30' : ''"
              >
                {{ entry.text }}
                <span class="text-[10px] transition-transform duration-200" :class="openGroup === entry.text ? 'rotate-180' : ''">▾</span>
              </button>
              <Transition name="dropdown">
                <div
                  v-if="openGroup === entry.text"
                  class="absolute top-full left-1/2 -translate-x-1/2 mt-2 bg-white/90 dark:bg-[#1e2536]/95 backdrop-blur-xl rounded-2xl shadow-xl border border-gray-100 dark:border-white/10 py-2 min-w-[210px] z-20"
                >
                  <router-link
                    v-for="child in entry.children" :key="child.to" :to="child.to"
                    @click="openGroup = null"
                    class="flex items-center gap-2.5 text-sm font-bold text-gray-600 hover:text-primary hover:bg-primary-pale/15 transition-all px-4 py-2.5 whitespace-nowrap"
                    active-class="!text-primary !bg-primary-pale/25"
                  >
                    <span class="text-base">{{ child.icon }}</span>{{ child.text }}
                  </router-link>
                </div>
              </Transition>
            </div>
            <router-link v-else :to="entry.to"
              class="text-[14px] font-bold text-gray-500 hover:text-primary hover:bg-primary-pale/20 transition-all duration-200 whitespace-nowrap px-3 py-2 rounded-full"
              active-class="!text-primary !bg-primary-pale/30">
              {{ entry.text }}
            </router-link>
          </template>
          </nav>
        </div>

        <div class="flex items-center gap-2 sm:gap-3 flex-shrink-0">
          <template v-if="authStore.isAuthenticated && authStore.user">
            <router-link :to="{ name: 'profile', params: { username: authStore.user.username } }" class="flex items-center gap-2 sm:gap-3 bg-gray-100 py-1.5 px-2.5 sm:px-4 rounded-full hover:bg-gray-200 transition-colors">
              <div class="hidden sm:flex flex-col items-end">
                <span class="text-[11px] font-bold text-gray-500 leading-none">{{ formatUserLevel(authStore.user.level) }}</span>
                <span class="text-sm font-bold text-gray-800">{{ authStore.user.points }}P</span>
              </div>
              <div
                class="w-9 h-9 rounded-full overflow-hidden bg-white border-[3px] flex-shrink-0 shadow-sm"
                :style="getTierRingStyle(authStore.user.knowledge_score)"
              >
                <img v-if="authStore.user.profile_image" :src="getMediaUrl(authStore.user.profile_image)" class="w-full h-full object-cover" />
                <div v-else class="w-full h-full flex items-center justify-center font-bold text-primary">{{ authStore.user.nickname?.charAt(0) || 'U' }}</div>
              </div>
            </router-link>
            <button @click="handleLogout" class="hidden sm:inline text-sm font-semibold text-gray-400 hover:text-red-500 transition-colors">로그아웃</button>
          </template>
          <template v-else>
            <router-link to="/login" class="text-sm font-bold text-gray-600 px-3 sm:px-4 py-2 hover:bg-gray-100 rounded-xl transition-colors whitespace-nowrap">로그인</router-link>
            <router-link to="/signup" class="text-sm font-bold bg-primary text-white px-4 sm:px-5 py-2.5 rounded-xl shadow-lg shadow-primary/20 hover:scale-105 active:scale-95 transition-all whitespace-nowrap">시작하기</router-link>
          </template>

          <!-- Hamburger: xl 미만에서만 노출, 네비게이션 메뉴 전담 -->
          <button
            @click="mobileOpen = !mobileOpen"
            class="xl:hidden relative w-10 h-10 flex items-center justify-center rounded-xl hover:bg-gray-100 active:scale-90 transition-all flex-shrink-0"
            :aria-expanded="mobileOpen"
            aria-label="메뉴 열기"
          >
            <div class="w-5 h-4 relative">
              <span class="absolute left-0 w-5 h-[2px] bg-gray-700 rounded-full transition-all duration-300" :class="mobileOpen ? 'top-[7px] rotate-45' : 'top-0'"></span>
              <span class="absolute left-0 top-[7px] w-5 h-[2px] bg-gray-700 rounded-full transition-all duration-300" :class="mobileOpen ? 'opacity-0' : 'opacity-100'"></span>
              <span class="absolute left-0 w-5 h-[2px] bg-gray-700 rounded-full transition-all duration-300" :class="mobileOpen ? 'top-[7px] -rotate-45' : 'top-[14px]'"></span>
            </div>
          </button>
        </div>
      </div>

      <!-- Mobile/Tablet 드로어: xl 미만 전 구간에서 햄버거로 토글, 모든 메뉴를 빠짐없이 노출 -->
      <Transition name="drawer">
        <nav v-if="mobileOpen" class="xl:hidden border-t border-[#AFA9EC]/20 dark:border-white/10 bg-white/95 dark:bg-[#0d1117]/95 backdrop-blur-xl">
          <div class="max-w-6xl mx-auto px-6 py-4 grid grid-cols-2 sm:grid-cols-3 gap-2">
            <router-link
              v-for="link in navLeaves" :key="link.to" :to="link.to"
              @click="mobileOpen = false"
              class="flex items-center gap-2.5 text-[15px] font-bold text-gray-600 hover:text-primary hover:bg-primary-pale/15 transition-all px-3 py-3 rounded-2xl"
              active-class="!text-primary !bg-primary-pale/25"
            >
              <span class="text-lg">{{ link.icon }}</span>
              <span class="whitespace-nowrap">{{ link.text }}</span>
            </router-link>
          </div>
        </nav>
      </Transition>
    </header>

    <main class="flex-1 max-w-6xl mx-auto w-full px-3 sm:px-6 py-6 sm:py-10">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- 자산 캡쳐 OCR 업로드 모달 — 어느 화면에서든 열 수 있도록 전역 마운트 -->
    <AssetUploadModal />

    <!-- 똑디 안내 챗봇 위젯 — 어느 화면에서든 우측 하단에 전역 마운트 -->
    <ChatbotWidget />

    <!-- 페이지별 챗봇 힌트 말풍선 (홈 제외) -->
    <Transition name="hint-bubble">
      <div
        v-if="showHint && hintMessage"
        class="page-hint-bubble"
        @click="showHint = false"
        role="status"
        aria-live="polite"
      >
        <span class="hint-dot"></span>
        {{ hintMessage }}
        <span class="hint-tail"></span>
        <button class="hint-x" @click.stop="showHint = false" aria-label="닫기">✕</button>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'

// ── 페이지별 챗봇 힌트 ─────────────────────────────────────────────────────
const PAGE_HINTS: Record<string, string> = {
  '/etf':       '주식·ETF 시세와 차트를 확인해 보세요!',
  '/finlife':   '예금·적금 금리를 한눈에 비교해 보세요!',
  '/commodity': '금·은·코인·부동산 시세를 확인하세요!',
  '/quiz':      '퀴즈로 금융 지식 레벨을 올려보세요!',
  '/graph':     '내 금융 지식 분야를 그래프로 봐보세요!',
  '/community': '다른 투자자들과 토론해 보세요!',
  '/assets':    '자산을 등록하고 포트폴리오를 관리해요!',
  '/recommend': 'AI 맞춤 금융 처방전을 받아보세요!',
  '/buddy':     '포인트로 나만의 버디를 입양하세요!',
  '/bank-map':  '내 주변 가까운 은행을 찾아보세요!',
}
const HINT_SKIP_PREFIXES = ['/', '/login', '/signup', '/profile']

const hintMessage = ref<string | null>(null)
const showHint = ref(false)
let hintShowTimer: ReturnType<typeof setTimeout> | null = null
let hintHideTimer: ReturnType<typeof setTimeout> | null = null

function resolveHint(path: string): string | null {
  if (HINT_SKIP_PREFIXES.some(p => p === path)) return null
  for (const [prefix, msg] of Object.entries(PAGE_HINTS)) {
    if (path === prefix || path.startsWith(prefix + '/')) return msg
  }
  return null
}
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'
import { formatUserLevel, getTierRingStyle } from '@/utils/userLevel'
import AssetUploadModal from '@/components/assets/AssetUploadModal.vue'
import ChatbotWidget from '@/components/chatbot/ChatbotWidget.vue'

const authStore = useAuthStore()
const themeStore = useThemeStore()
themeStore.init()
const router = useRouter()
const route = useRoute()
const mobileOpen = ref(false)

type NavLeaf = { to: string; text: string; icon: string }
type NavGroup = { text: string; icon: string; children: NavLeaf[] }
type NavEntry = NavLeaf | NavGroup

const isGroup = (entry: NavEntry): entry is NavGroup => 'children' in entry

// 페이지/라우트는 그대로 두고 내비게이션 메뉴 구성만 그룹으로 묶음 (기존 기능/코드 변경 없음)
const navEntries: NavEntry[] = [
  { text: '금융', icon: '💱', children: [
    { to: '/etf', text: '주식/ETF', icon: '📈' },
    { to: '/finlife', text: '예금/적금 상품 조회', icon: '🏦' },
    { to: '/commodity', text: '기타 주요 자산', icon: '🪙' },
  ] },
  { text: '퀴즈', icon: '🧠', children: [
    { to: '/quiz', text: '퀴즈 풀기', icon: '🧠' },
    { to: '/graph', text: '마이 퀴즈', icon: '🕸️' },
  ] },
  { to: '/community', text: '커뮤니티', icon: '💬' },
  { to: '/assets', text: '내 자산', icon: '💰' },
  { to: '/recommend', text: '처방전', icon: '📋' },
  { to: '/buddy', text: '버디', icon: '🐣' },
]

// 모바일 드로어는 그룹 없이 모든 메뉴를 빠짐없이 한 번에 노출
const navLeaves = computed<NavLeaf[]>(() => navEntries.flatMap((entry) => (isGroup(entry) ? entry.children : [entry])))

const openGroup = ref<string | null>(null)
const desktopNavRef = ref<HTMLElement | null>(null)
const toggleGroup = (text: string) => {
  openGroup.value = openGroup.value === text ? null : text
}
const handleClickOutsideNav = (event: MouseEvent) => {
  if (openGroup.value && desktopNavRef.value && !desktopNavRef.value.contains(event.target as Node)) {
    openGroup.value = null
  }
}

const handleLogout = async () => {
  await authStore.logout()
  router.push('/login')
}

const getMediaUrl = (url: string) => {
  if (!url) return ''
  if (url.startsWith('http')) return url
  if (url.startsWith('profile/')) return `/media/${url}`
  return url.startsWith('/') ? url : `/${url}`
}

watch(() => route.fullPath, () => {
  mobileOpen.value = false
  openGroup.value = null
})

watch(() => route.path, (path) => {
  if (hintShowTimer) clearTimeout(hintShowTimer)
  if (hintHideTimer) clearTimeout(hintHideTimer)
  showHint.value = false

  const hint = resolveHint(path)
  if (!hint) return

  hintShowTimer = setTimeout(() => {
    hintMessage.value = hint
    showHint.value = true
    hintHideTimer = setTimeout(() => { showHint.value = false }, 5500)
  }, 1400)
})

onMounted(() => {
  authStore.fetchUser()
  document.addEventListener('click', handleClickOutsideNav)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutsideNav)
  if (hintShowTimer) clearTimeout(hintShowTimer)
  if (hintHideTimer) clearTimeout(hintHideTimer)
})
</script>

<style>
/* ── 페이지 힌트 말풍선 ── */
.page-hint-bubble {
  position: fixed;
  bottom: 5rem;
  right: 5rem;
  z-index: 58;
  max-width: calc(100vw - 2rem);
  display: flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.55rem 2.2rem 0.55rem 1rem;
  background: #ffffff;
  color: #1e1b4b;
  font-size: 0.8rem;
  font-weight: 800;
  border-radius: 1.2rem 1.2rem 0.25rem 1.2rem;
  box-shadow: 0 8px 28px rgba(127,119,221,0.22), 0 2px 8px rgba(0,0,0,0.08);
  border: 1.5px solid rgba(127,119,221,0.25);
  cursor: pointer;
  white-space: nowrap;
  user-select: none;
}
.dark .page-hint-bubble {
  background: #1e2536;
  color: #e2e8f0;
  border-color: rgba(127,119,221,0.35);
}
.hint-dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background: #7F77DD;
  flex-shrink: 0;
  animation: hintPing 1.6s ease-in-out infinite;
}
@keyframes hintPing {
  0%,100% { opacity: 1; transform: scale(1); }
  50%      { opacity: 0.45; transform: scale(1.5); }
}
.hint-tail {
  position: absolute;
  bottom: -8px; right: 16px;
  width: 0; height: 0;
  border-left: 8px solid transparent;
  border-top: 8px solid #ffffff;
  filter: drop-shadow(0 2px 2px rgba(127,119,221,0.12));
}
.dark .hint-tail { border-top-color: #1e2536; }
.hint-x {
  position: absolute;
  top: 50%; right: 0.55rem;
  transform: translateY(-50%);
  font-size: 0.7rem;
  color: #a0aec8;
  line-height: 1;
  padding: 2px 3px;
}
.hint-x:hover { color: #7F77DD; }

/* 모바일: 힌트 버블을 상단 중앙으로 이동 */
@media (max-width: 639px) {
  .page-hint-bubble {
    bottom: auto;
    top: 5rem;
    right: 50%;
    transform: translateX(50%);
    border-radius: 1.2rem;
    font-size: 0.75rem;
  }
  .hint-tail { display: none; }
}

/* 힌트 등장/퇴장 */
.hint-bubble-enter-active { animation: hintIn 0.38s cubic-bezier(0.16,1,0.3,1); }
.hint-bubble-leave-active { animation: hintIn 0.22s cubic-bezier(0.16,1,0.3,1) reverse; }
@keyframes hintIn {
  from { opacity: 0; transform: translateX(16px) scale(0.88); }
  to   { opacity: 1; transform: translateX(0) scale(1); }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

.drawer-enter-active,
.drawer-leave-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
  transform-origin: top;
}
.drawer-enter-from,
.drawer-leave-to {
  opacity: 0;
  transform: scaleY(0.96) translateY(-6px);
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}
.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translate(-50%, -4px);
}
</style>
