<template>
  <div class="home-root" :class="{ dark: themeStore.isDark }">

    <!-- ──────────────── HERO ──────────────── -->
    <section class="hero-section">
      <!-- 모핑 배경 오브 -->
      <div class="orb orb-1" aria-hidden="true"></div>
      <div class="orb orb-2" aria-hidden="true"></div>
      <div class="orb orb-3" aria-hidden="true"></div>

      <!-- 그리드 오버레이 -->
      <div class="hero-grid" aria-hidden="true"></div>

      <div class="hero-inner">
        <!-- 로그인 상태 -->
        <template v-if="authStore.isAuthenticated && authStore.user">
          <div class="hero-badge">
            <span class="badge-dot"></span>
            WELCOME BACK
          </div>
          <h1 class="hero-title">
            {{ authStore.user.nickname || authStore.user.username }}님,<br/>
            오늘도 한 걸음 더<br/>
            <span class="gradient-text">똑똑해져요</span> 💡
          </h1>
          <p class="hero-sub">퀴즈를 풀수록 금융신경망이 채워지고, 버디가 함께 성장해요.</p>

          <!-- 유저 스탯 — liquid glass 카드 -->
          <div class="stat-row">
            <div class="glass-stat">
              <span class="stat-icon">🏅</span>
              <div>
                <p class="stat-label">레벨</p>
                <p class="stat-value">{{ formatUserLevel(authStore.user.level) }}</p>
              </div>
              <span class="home-tier-badge" :class="homeTier.className">{{ homeTier.label }}</span>
            </div>
            <div class="glass-stat">
              <span class="stat-icon">💰</span>
              <div>
                <p class="stat-label">포인트</p>
                <p class="stat-value">{{ authStore.user.points }}P</p>
              </div>
            </div>
            <div class="glass-stat">
              <span class="stat-icon">🐣</span>
              <div>
                <p class="stat-label">버디</p>
                <p class="stat-value">{{ authStore.user.has_pet ? authStore.user.pet_name : '없음' }}</p>
              </div>
            </div>
          </div>

          <div class="hero-cta-row">
            <router-link to="/quiz" class="cta-primary">
              퀴즈 풀러가기 <span class="cta-arrow">→</span>
            </router-link>
            <router-link to="/assets" class="cta-glass">내 자산 보기</router-link>
          </div>
        </template>

        <!-- 비로그인 -->
        <template v-else>
          <div class="hero-badge">
            <span class="badge-dot"></span>
            FINANCIAL COACH
          </div>
          <h1 class="hero-title">
            금융, 혼자<br/>공부하지 마세요.<br/>
            <span class="gradient-text">똑닥</span>과 함께해요.
          </h1>
          <p class="hero-sub">
            실시간 예금·적금 비교부터 AI 맞춤 투자 가이드까지 —
            금융 공부의 처음과 끝을 똑닥 하나로.
          </p>
          <div class="hero-cta-row">
            <router-link to="/signup" class="cta-primary">
              무료로 시작하기 <span class="cta-arrow">→</span>
            </router-link>
            <router-link to="/login" class="cta-glass">로그인</router-link>
          </div>
        </template>

        <!-- 스크롤 힌트 -->
        <div class="scroll-hint">
          <div class="scroll-mouse"><div class="scroll-wheel"></div></div>
          <span>스크롤하여 더 보기</span>
        </div>
      </div>
    </section>

    <!-- ──────────────── STATS STRIP ──────────────── -->
    <section class="stats-strip reveal">
      <div class="stats-glass">
        <div v-for="stat in stats" :key="stat.label" class="stat-item">
          <p class="stat-num">{{ stat.value }}</p>
          <p class="stat-desc">{{ stat.label }}</p>
        </div>
      </div>
    </section>

    <!-- ──────────────── FEATURE SHOWCASE ──────────────── -->
    <section class="showcase-section reveal">
      <div class="section-header">
        <h2 class="section-title">똑닥이 할 수 있는 일</h2>
        <p class="section-sub">필요한 기능을 바로 선택해서 시작해보세요.</p>
        <div class="showcase-controls">
          <button class="ctrl-btn" @click="prevSlide">◀</button>
          <button class="ctrl-btn" @click="nextSlide">▶</button>
          <button class="ctrl-btn-pause" @click="paused = !paused">
            {{ paused ? '▶' : '⏸' }}
          </button>
        </div>
      </div>

      <!-- 진행바 -->
      <div class="progress-bar-wrap">
        <div class="progress-bar" :key="progressKey"
          :style="{ width: progressPct + '%', transition: paused ? 'none' : `width ${SLIDE_INTERVAL}ms linear` }">
        </div>
      </div>

      <!-- 메인 쇼케이스 카드 (liquid glass) -->
      <div class="showcase-stage" @mouseenter="paused = true" @mouseleave="paused = false">
        <Transition :name="slideDir" mode="out-in">
          <router-link
            :key="currentSlide"
            :to="features[currentSlide].to"
            class="showcase-card"
            @click="stopSlider"
          >
            <!-- 배경 오브 -->
            <div class="card-orb" :style="{ background: features[currentSlide].orbColor }"></div>

            <div class="showcase-content">
              <div class="feature-icon-wrap" :style="{ background: features[currentSlide].iconBg }">
                <span class="feature-icon-big">{{ features[currentSlide].icon }}</span>
              </div>
              <div class="feature-text">
                <span class="feature-tag">{{ features[currentSlide].tag }}</span>
                <h3 class="feature-name">{{ features[currentSlide].title }}</h3>
                <p class="feature-desc">{{ features[currentSlide].description }}</p>
                <span class="feature-link">바로가기 →</span>
              </div>
            </div>

            <!-- 슬라이드 번호 -->
            <span class="slide-counter">{{ String(currentSlide + 1).padStart(2,'0') }} / {{ String(features.length).padStart(2,'0') }}</span>
          </router-link>
        </Transition>
      </div>

      <!-- 닷 + 미니 아이콘 그리드 -->
      <div class="dot-row">
        <button v-for="(_, i) in features" :key="i"
          class="dot-btn" :class="{ active: i === currentSlide }"
          @click="goToSlide(i)">
        </button>
      </div>

      <div class="mini-grid">
        <button
          v-for="(f, i) in features" :key="f.to"
          class="mini-card" :class="{ 'mini-active': i === currentSlide }"
          @click="goToSlide(i)">
          <span class="mini-icon">{{ f.icon }}</span>
          <span class="mini-label">{{ f.title }}</span>
        </button>
      </div>
    </section>

    <!-- ──────────────── BENTO GRID (하이라이트 3개) ──────────────── -->
    <section class="bento-section reveal">
      <h2 class="section-title">지금 바로 시작할 수 있어요</h2>
      <div class="bento-grid">
        <router-link to="/quiz" class="bento-card bento-large">
          <div class="bento-orb"></div>
          <span class="bento-tag">DAILY</span>
          <div class="bento-icon">🧠</div>
          <h3 class="bento-title">오늘의 퀴즈</h3>
          <p class="bento-desc">매일 새로운 금융 퀴즈로<br/>지식을 쌓고 포인트를 모으세요.</p>
          <span class="bento-cta">도전하기 →</span>
        </router-link>

        <router-link to="/recommend" class="bento-card bento-medium">
          <div class="bento-orb bento-orb-purple"></div>
          <span class="bento-tag">AI</span>
          <div class="bento-icon">📋</div>
          <h3 class="bento-title">AI 처방전</h3>
          <p class="bento-desc">내 상황에 맞는 맞춤 투자 가이드</p>
          <span class="bento-cta">받아보기 →</span>
        </router-link>

        <router-link to="/assets" class="bento-card bento-medium">
          <div class="bento-orb bento-orb-blue"></div>
          <span class="bento-tag">ASSET</span>
          <div class="bento-icon">💰</div>
          <h3 class="bento-title">내 자산</h3>
          <p class="bento-desc">포트폴리오 등록 및 분석</p>
          <span class="bento-cta">확인하기 →</span>
        </router-link>

        <router-link to="/etf" class="bento-card bento-wide">
          <div class="bento-orb bento-orb-green"></div>
          <span class="bento-tag">MARKET</span>
          <div class="bento-icon">📈</div>
          <h3 class="bento-title">주식 / ETF</h3>
          <p class="bento-desc">실시간 시세와 차트를 한눈에</p>
          <span class="bento-cta">조회하기 →</span>
        </router-link>
      </div>
    </section>

    <!-- ──────────────── CTA (비로그인) ──────────────── -->
    <section v-if="!authStore.isAuthenticated" class="cta-section reveal">
      <div class="cta-glass-card">
        <div class="cta-orb"></div>
        <h2 class="cta-title">지금 바로 시작해서<br/>나만의 금융 지식 지도를 만들어보세요</h2>
        <p class="cta-sub">회원가입은 1분도 걸리지 않아요.</p>
        <router-link to="/signup" class="cta-primary mx-auto">
          무료로 시작하기 <span class="cta-arrow">→</span>
        </router-link>
      </div>
    </section>

    <!-- 챗봇 말풍선 -->
    <Transition name="bubble">
      <button
        v-if="showBubble"
        class="chatbot-bubble"
        @click="showGuide = true; showBubble = false"
        aria-label="똑닥 사용 방법 보기"
      >
        <span class="bubble-dot"></span>
        똑닥! 사용 방법을 알아볼까요?
        <span class="bubble-tail"></span>
      </button>
    </Transition>

    <!-- 사용 가이드 모달 -->
    <Transition name="guide-fade">
      <div v-if="showGuide" class="guide-overlay" @click.self="showGuide = false">
        <div class="guide-modal">
          <div class="guide-header">
            <span class="guide-logo">똑닥</span>
            <h2 class="guide-title">사용 방법 &amp; 주요 기능</h2>
            <button class="guide-close" @click="showGuide = false" aria-label="닫기">✕</button>
          </div>
          <div class="guide-body">
            <div class="guide-item">
              <span class="guide-icon">🧠</span>
              <div>
                <p class="guide-item-title">퀴즈로 금융 지식 쌓기</p>
                <p class="guide-item-desc">매일 금융 퀴즈를 풀며 지식 점수를 높이세요. 900개 문항이 준비되어 있어요.</p>
              </div>
            </div>
            <div class="guide-item">
              <span class="guide-icon">📋</span>
              <div>
                <p class="guide-item-title">맞춤 처방전 발행</p>
                <p class="guide-item-desc">내 자산과 퀴즈 성과를 분석해 AI가 맞춤 금융 처방전을 발행해 드려요.</p>
              </div>
            </div>
            <div class="guide-item">
              <span class="guide-icon">📈</span>
              <div>
                <p class="guide-item-title">주식/ETF 조회</p>
                <p class="guide-item-desc">국내외 주요 종목과 ETF를 실시간으로 확인하고 커뮤니티에서 토론하세요.</p>
              </div>
            </div>
            <div class="guide-item">
              <span class="guide-icon">💰</span>
              <div>
                <p class="guide-item-title">내 자산 관리</p>
                <p class="guide-item-desc">보유 자산을 등록하고 포트폴리오 현황을 한눈에 파악하세요.</p>
              </div>
            </div>
            <div class="guide-item">
              <span class="guide-icon">🐣</span>
              <div>
                <p class="guide-item-title">버디와 함께 성장</p>
                <p class="guide-item-desc">퀴즈 포인트로 나만의 금융 버디를 입양하고 함께 성장하세요.</p>
              </div>
            </div>
            <div class="guide-item">
              <span class="guide-icon">💬</span>
              <div>
                <p class="guide-item-title">AI 챗봇 상담</p>
                <p class="guide-item-desc">우측 하단 챗봇 버튼을 눌러 언제든 금융 궁금증을 해결하세요.</p>
              </div>
            </div>
          </div>
          <div class="guide-footer">
            <button class="guide-cta" @click="showGuide = false">시작하기 →</button>
          </div>
        </div>
      </div>
    </Transition>

    <footer class="home-footer">
      <div class="home-footer-inner">
        <p class="home-footer-company">주식회사 GOOD데이</p>
        <div class="home-footer-meta">
          <span>사업자명: 예승과 준형</span>
          <span class="home-footer-sep">·</span>
          <span>이메일: jun394647@gmail.com</span>
          <span class="home-footer-sep">·</span>
          <span>주소: 삼성전기 부산 사업장</span>
        </div>
        <p class="home-footer-copy">© 2026 GOOD데이. All rights reserved.</p>
      </div>
    </footer>

  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onBeforeUnmount, ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'
import { formatUserLevel } from '@/utils/userLevel'

const authStore = useAuthStore()
const themeStore = useThemeStore()

const homeTier = computed(() => {
  const score = Math.round((authStore.user?.knowledge_score || 0) * 100)
  if (score >= 90) return { label: 'Diamond', className: 'tier-diamond' }
  if (score >= 75) return { label: 'Platinum', className: 'tier-platinum' }
  if (score >= 60) return { label: 'Gold', className: 'tier-gold' }
  if (score >= 40) return { label: 'Silver', className: 'tier-silver' }
  return { label: 'Bronze', className: 'tier-bronze' }
})

const stats = [
  { value: '900+', label: '고정 퀴즈 문항' },
  { value: 'Live', label: '예금·적금 실시간 데이터' },
  { value: 'AI', label: '맞춤형 투자 가이드' },
  { value: '1:1', label: '약점 기반 지식 그래프' },
]

const features = [
  { to: '/quiz',      icon: '🧠', tag: 'DAILY QUEST',  title: '퀴즈 풀기',       description: '900개 고정 문항으로 금융 지식을 테스트하고 포인트를 모으세요.',       orbColor: 'radial-gradient(circle, rgba(127,119,221,0.4), transparent)', iconBg: 'rgba(127,119,221,0.15)' },
  { to: '/etf',       icon: '📈', tag: 'MARKET',       title: '주식/ETF',        description: '관심 종목과 ETF 시세, 뉴스, 투자 정보를 한눈에 조회하세요.',         orbColor: 'radial-gradient(circle, rgba(59,130,246,0.4), transparent)',   iconBg: 'rgba(59,130,246,0.15)' },
  { to: '/recommend', icon: '📋', tag: 'AI COACH',     title: '처방전',          description: '내 상황과 약점을 분석해 만든 AI 맞춤 투자 가이드를 받아보세요.',      orbColor: 'radial-gradient(circle, rgba(167,139,250,0.4), transparent)', iconBg: 'rgba(167,139,250,0.15)' },
  { to: '/finlife',   icon: '🏦', tag: 'FINLIFE',      title: '예금/적금 조회',  description: '금융감독원 공시 데이터로 실시간 예금·적금 상품을 비교하세요.',        orbColor: 'radial-gradient(circle, rgba(52,211,153,0.4), transparent)',  iconBg: 'rgba(52,211,153,0.15)' },
  { to: '/assets',    icon: '💰', tag: 'MY ASSET',     title: '내 자산',         description: '보유 자산을 등록하고 거인 투자자와 포트폴리오를 비교해보세요.',        orbColor: 'radial-gradient(circle, rgba(251,191,36,0.4), transparent)',  iconBg: 'rgba(251,191,36,0.15)' },
  { to: '/buddy',     icon: '🐣', tag: 'BUDDY',        title: '버디',            description: '학습할수록 함께 성장하는 나만의 금융 메이트를 키워보세요.',            orbColor: 'radial-gradient(circle, rgba(251,146,60,0.4), transparent)',  iconBg: 'rgba(251,146,60,0.15)' },
  { to: '/graph',     icon: '🕸️', tag: 'NEURO MAP',    title: '금융신경망',      description: '퀴즈 풀이 이력을 바탕으로 나의 금융 지식 지도를 시각화해요.',        orbColor: 'radial-gradient(circle, rgba(99,102,241,0.4), transparent)',  iconBg: 'rgba(99,102,241,0.15)' },
  { to: '/commodity', icon: '🪙', tag: 'COMMODITY',    title: '금·은 시세',      description: '기간을 선택해 금과 은의 가격 변동을 차트로 확인하세요.',              orbColor: 'radial-gradient(circle, rgba(234,179,8,0.4), transparent)',   iconBg: 'rgba(234,179,8,0.15)' },
  { to: '/community', icon: '💬', tag: 'COMMUNITY',    title: '커뮤니티',        description: '종목별 게시판에서 다른 투자자들과 의견을 나눠보세요.',                orbColor: 'radial-gradient(circle, rgba(236,72,153,0.4), transparent)',  iconBg: 'rgba(236,72,153,0.15)' },
]

// ── 슬라이더 ──
const SLIDE_INTERVAL = 4500
const currentSlide = ref(0)
const paused = ref(false)
const showBubble = ref(false)
const showGuide = ref(false)

const progressKey = ref(0)
const progressPct = ref(0)
const slideDir = ref<'slide-next' | 'slide-prev'>('slide-next')
let sliderTimer: ReturnType<typeof setInterval> | null = null

const startProgress = () => {
  progressPct.value = 0
  progressKey.value++
  requestAnimationFrame(() => requestAnimationFrame(() => { progressPct.value = 100 }))
}

const goToSlide = (i: number) => {
  slideDir.value = i > currentSlide.value ? 'slide-next' : 'slide-prev'
  currentSlide.value = i
  restartSlider()
}
const nextSlide = () => {
  slideDir.value = 'slide-next'
  currentSlide.value = (currentSlide.value + 1) % features.length
  restartSlider()
}
const prevSlide = () => {
  slideDir.value = 'slide-prev'
  currentSlide.value = (currentSlide.value - 1 + features.length) % features.length
  restartSlider()
}
const stopSlider = () => { if (sliderTimer) { clearInterval(sliderTimer); sliderTimer = null } }
const startSlider = () => {
  stopSlider(); startProgress()
  sliderTimer = setInterval(() => {
    if (!paused.value) { slideDir.value = 'slide-next'; currentSlide.value = (currentSlide.value + 1) % features.length; startProgress() }
  }, SLIDE_INTERVAL)
}
const restartSlider = () => startSlider()

// ── Intersection Observer ──
let observer: IntersectionObserver | null = null
let bubbleTimer: ReturnType<typeof setTimeout> | null = null
onMounted(() => {
  startSlider()
  observer = new IntersectionObserver((entries) => {
    entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('revealed'); observer?.unobserve(e.target) } })
  }, { threshold: 0.08 })
  document.querySelectorAll('.reveal').forEach(el => observer?.observe(el))
  bubbleTimer = setTimeout(() => { showBubble.value = true }, 2000)
})
onBeforeUnmount(() => {
  stopSlider()
  observer?.disconnect()
  if (bubbleTimer) clearTimeout(bubbleTimer)
})
</script>

<style scoped>
/* ══════════════════════════════════════════════
   ROOT & TOKENS
══════════════════════════════════════════════ */
.home-root {
  --home-bg: #ffffff;
  --home-surface: rgba(255,255,255,0.8);
  --home-border: rgba(127,119,221,0.18);
  --home-text: #1e1b4b;
  --home-sub: #4c4476;
  --home-muted: #8b8abf;
  --home-primary: #6d5ce7;
  --home-primary-glow: rgba(109,92,231,0.45);
  --home-orb1: #a78bfa;
  --home-orb2: #60a5fa;
  --home-orb3: #34d399;
  --home-card-shadow:
    0 8px 32px rgba(109,92,231,0.10),
    0 1px 0 rgba(255,255,255,0.95) inset,
    0 0 0 1px rgba(255,255,255,0.6) inset;
  background: #ffffff;
  color: var(--home-text);
  min-height: 100vh;
}

.home-root.dark {
  --home-bg: #080b14;
  --home-surface: rgba(255,255,255,0.04);
  --home-border: rgba(255,255,255,0.08);
  --home-text: #f0f4ff;
  --home-sub: #94a3b8;
  --home-muted: #64748b;
  --home-orb1: rgba(167,139,250,0.6);
  --home-orb2: rgba(96,165,250,0.5);
  --home-orb3: rgba(52,211,153,0.4);
  --home-card-shadow: 0 8px 40px rgba(0,0,0,0.5), 0 1px 0 rgba(255,255,255,0.06) inset;
  background: #080b14;
}

/* ══════════════════════════════════════════════
   HERO
══════════════════════════════════════════════ */
.hero-section {
  position: relative;
  min-height: 65vh;
  display: flex;
  align-items: center;
  overflow: hidden;
  border-radius: 2rem;
  margin-bottom: 4rem;
  background: linear-gradient(135deg, #ddd6fe 0%, #ede9fe 35%, #c7d2fe 65%, #bfdbfe 100%);
}

.dark .hero-section {
  background: linear-gradient(135deg, #0d0b1e 0%, #080b14 50%, #050d1a 100%);
  border-radius: 0;
}

/* ── 히어로 입장 애니메이션 ── */
@keyframes heroFadeUp {
  from { opacity: 0; transform: translateY(36px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes heroFadeIn {
  from { opacity: 0; }
  to   { opacity: 1; }
}
@keyframes badgeSlide {
  from { opacity: 0; transform: translateX(-20px); }
  to   { opacity: 1; transform: translateX(0); }
}

.hero-badge {
  animation: badgeSlide 0.55s cubic-bezier(0.16,1,0.3,1) both;
  animation-delay: 0.05s;
}
.hero-title {
  animation: heroFadeUp 0.75s cubic-bezier(0.16,1,0.3,1) both;
  animation-delay: 0.18s;
}
.hero-sub {
  animation: heroFadeUp 0.65s cubic-bezier(0.16,1,0.3,1) both;
  animation-delay: 0.35s;
}
.stat-row {
  animation: heroFadeUp 0.6s cubic-bezier(0.16,1,0.3,1) both;
  animation-delay: 0.48s;
}
.hero-cta-row {
  animation: heroFadeUp 0.6s cubic-bezier(0.16,1,0.3,1) both;
  animation-delay: 0.56s;
}
.scroll-hint {
  animation: heroFadeIn 0.7s ease both;
  animation-delay: 0.9s;
}

/* 다크모드 히어로 타이틀 글로우 */
.dark .hero-title {
  animation: heroFadeUp 0.75s cubic-bezier(0.16,1,0.3,1) both,
             titleGlow 3s ease-in-out 1.5s infinite alternate;
  animation-delay: 0.18s, 0s;
}
@keyframes titleGlow {
  from { text-shadow: 0 0 0 transparent; }
  to   { text-shadow: 0 0 40px rgba(127,119,221,0.18); }
}

/* ── 모핑 오브 (등장 → 플로팅 체인 애니메이션) ── */
/* CSS var로 다크/라이트 각 오브 최종 불투명도 제어 */
.orb-1 { --orb-opacity: 0.22; }
.orb-2 { --orb-opacity: 0.18; }
.orb-3 { --orb-opacity: 0.15; }
.dark .orb-1 { --orb-opacity: 0.55; }
.dark .orb-2 { --orb-opacity: 0.45; }
.dark .orb-3 { --orb-opacity: 0.38; }

.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
}
.orb-1 {
  width: 500px; height: 500px;
  background: var(--home-orb1);
  top: -150px; right: -100px;
  animation: orbEntry 1.8s cubic-bezier(0.16,1,0.3,1) both,
             orbFloat 9s ease-in-out 1.8s infinite;
}
.orb-2 {
  width: 350px; height: 350px;
  background: var(--home-orb2);
  bottom: -100px; left: -50px;
  animation: orbEntry 1.8s cubic-bezier(0.16,1,0.3,1) 0.3s both,
             orbFloat 9s ease-in-out 2.1s infinite;
}
.orb-3 {
  width: 250px; height: 250px;
  background: var(--home-orb3);
  top: 40%; right: 20%;
  animation: orbEntry 1.8s cubic-bezier(0.16,1,0.3,1) 0.6s both,
             orbFloat 9s ease-in-out 2.4s infinite;
}
@keyframes orbEntry {
  from { opacity: 0; transform: scale(0.55); }
  to   { opacity: var(--orb-opacity); transform: scale(1); }
}
@keyframes orbFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33%       { transform: translate(30px, -40px) scale(1.08); }
  66%       { transform: translate(-20px, 20px) scale(0.95); }
}

/* 그리드 오버레이 */
.hero-grid {
  position: absolute; inset: 0;
  background-image:
    linear-gradient(rgba(127,119,221,0.06) 1px, transparent 1px),
    linear-gradient(90deg, rgba(127,119,221,0.06) 1px, transparent 1px);
  background-size: 60px 60px;
  mask-image: radial-gradient(ellipse 80% 80% at 50% 50%, black 40%, transparent 100%);
}

.hero-inner {
  position: relative; z-index: 10;
  padding: 4rem 3.5rem;
  max-width: 760px;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  font-weight: 900;
  letter-spacing: 0.18em;
  color: var(--home-primary);
  text-transform: uppercase;
  background: rgba(127,119,221,0.1);
  border: 1px solid rgba(127,119,221,0.25);
  padding: 6px 14px;
  border-radius: 999px;
  margin-bottom: 1.5rem;
  backdrop-filter: blur(8px);
}
.badge-dot {
  width: 7px; height: 7px;
  background: var(--home-primary);
  border-radius: 50%;
  animation: pulse 2s ease-in-out infinite;
}
@keyframes pulse { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:0.5;transform:scale(0.8)} }

.hero-title {
  font-size: clamp(2.4rem, 6vw, 4rem);
  font-weight: 900;
  line-height: 1.15;
  color: var(--home-text);
  margin-bottom: 1.25rem;
  letter-spacing: -0.02em;
}
.gradient-text {
  background: linear-gradient(135deg, #7F77DD 0%, #85B7EB 50%, #6ee7b7 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradientShift 4s ease-in-out infinite;
  background-size: 200% 200%;
}
@keyframes gradientShift {
  0%,100% { background-position: 0% 50%; }
  50%      { background-position: 100% 50%; }
}
.hero-sub {
  font-size: 1.1rem;
  font-weight: 500;
  color: var(--home-sub);
  line-height: 1.7;
  max-width: 520px;
  margin-bottom: 2.5rem;
}

/* stat 카드 (liquid glass) */
.stat-row { display: flex; flex-wrap: wrap; gap: 0.75rem; margin-bottom: 2rem; }
.glass-stat {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0.875rem 1.25rem;
  background: var(--home-surface);
  border: 1px solid var(--home-border);
  border-radius: 1.25rem;
  backdrop-filter: blur(28px) saturate(200%);
  -webkit-backdrop-filter: blur(28px) saturate(200%);
  box-shadow: var(--home-card-shadow);
  transition: transform 0.2s;
}
.glass-stat:hover { transform: translateY(-2px); }
/* 라이트모드: 카드 상단에 흰색 반사광 강조 */
.home-root:not(.dark) .glass-stat {
  background: #ffffff;
  border-color: rgba(127,119,221,0.18);
  border-top-color: rgba(127,119,221,0.25);
  box-shadow: 0 4px 20px rgba(127,119,221,0.08);
}
.stat-icon { font-size: 1.5rem; }
.stat-label { font-size: 10px; font-weight: 700; color: var(--home-muted); text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 2px; }
.stat-value { font-size: 1rem; font-weight: 900; color: var(--home-text); }

/* CTA 버튼 */
.hero-cta-row { display: flex; flex-wrap: wrap; gap: 0.75rem; }
.cta-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0.875rem 1.75rem;
  background: linear-gradient(135deg, #7F77DD 0%, #534AB7 100%);
  color: white;
  font-weight: 900;
  font-size: 0.95rem;
  border-radius: 1rem;
  box-shadow: 0 4px 20px rgba(127,119,221,0.4);
  transition: all 0.2s;
  text-decoration: none;
}
.cta-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 30px rgba(127,119,221,0.5); }
.cta-arrow { transition: transform 0.2s; }
.cta-primary:hover .cta-arrow { transform: translateX(4px); }

.cta-glass {
  display: inline-flex;
  align-items: center;
  padding: 0.875rem 1.5rem;
  background: var(--home-surface);
  border: 1px solid var(--home-border);
  border-radius: 1rem;
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  color: var(--home-text);
  font-weight: 700;
  font-size: 0.95rem;
  transition: all 0.2s;
  text-decoration: none;
}
.cta-glass:hover { background: rgba(127,119,221,0.12); border-color: rgba(127,119,221,0.4); }

/* 스크롤 힌트 */
.scroll-hint {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 3rem;
  color: var(--home-muted);
  font-size: 12px;
  font-weight: 600;
}
.scroll-mouse {
  width: 22px; height: 34px;
  border: 2px solid var(--home-muted);
  border-radius: 11px;
  display: flex;
  justify-content: center;
  padding-top: 5px;
}
.scroll-wheel {
  width: 3px; height: 7px;
  background: var(--home-muted);
  border-radius: 999px;
  animation: scrollWheel 1.8s ease-in-out infinite;
}
@keyframes scrollWheel { 0%,100%{opacity:1;transform:translateY(0)} 50%{opacity:0.3;transform:translateY(6px)} }

/* ── 스크롤 reveal 전환 ── */
.reveal {
  opacity: 0;
  transform: translateY(28px);
  transition: opacity 0.75s cubic-bezier(0.16,1,0.3,1),
              transform 0.75s cubic-bezier(0.16,1,0.3,1);
}
.reveal.revealed {
  opacity: 1;
  transform: translateY(0);
}

/* ══════════════════════════════════════════════
   STATS STRIP
══════════════════════════════════════════════ */
.stats-strip { margin-bottom: 4rem; }
.stats-glass {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1px;
  background: var(--home-border);
  border: 1px solid var(--home-border);
  border-radius: 1.5rem;
  overflow: hidden;
  backdrop-filter: blur(28px) saturate(200%);
  -webkit-backdrop-filter: blur(28px) saturate(200%);
  box-shadow: var(--home-card-shadow);
}
@media (max-width: 640px) { .stats-glass { grid-template-columns: repeat(2, 1fr); } }
.stat-item {
  padding: 1.5rem;
  background: var(--home-surface);
  text-align: center;
  backdrop-filter: blur(28px);
  -webkit-backdrop-filter: blur(28px);
}
.home-root:not(.dark) .stat-item {
  background: #ffffff;
  border: 1px solid rgba(127,119,221,0.14);
  box-shadow: 0 2px 12px rgba(127,119,221,0.07);
}
.stat-num { font-size: 1.75rem; font-weight: 900; color: var(--home-primary); margin-bottom: 4px; }
.stat-desc { font-size: 12px; font-weight: 600; color: var(--home-sub); }

/* stat-item 스태거 */
.stat-item {
  transition: opacity 0.55s ease, transform 0.55s ease;
  opacity: 0;
  transform: translateY(16px);
}
.stats-strip.revealed .stat-item { opacity: 1; transform: none; }
.stats-strip.revealed .stat-item:nth-child(2) { transition-delay: 0.09s; }
.stats-strip.revealed .stat-item:nth-child(3) { transition-delay: 0.18s; }
.stats-strip.revealed .stat-item:nth-child(4) { transition-delay: 0.27s; }

/* ══════════════════════════════════════════════
   SHOWCASE
══════════════════════════════════════════════ */
.showcase-section {
  margin-bottom: 4rem;
  transition: opacity 0.8s ease, transform 0.8s ease;
}
.showcase-section.reveal { opacity: 0; transform: translateY(28px); }
.showcase-section.revealed { opacity: 1; transform: translateY(0); }
.section-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 1rem;
  flex-wrap: wrap;
  gap: 1rem;
}
.section-title { font-size: 1.75rem; font-weight: 900; color: var(--home-text); margin-bottom: 0.25rem; }
.section-sub { font-size: 0.95rem; font-weight: 500; color: var(--home-sub); }
.showcase-controls { display: flex; gap: 8px; }
.ctrl-btn {
  width: 36px; height: 36px;
  background: var(--home-surface);
  border: 1px solid var(--home-border);
  border-radius: 50%;
  font-size: 11px;
  color: var(--home-text);
  cursor: pointer;
  backdrop-filter: blur(12px);
  transition: all 0.2s;
}
.ctrl-btn:hover { border-color: var(--home-primary); color: var(--home-primary); }
.ctrl-btn-pause {
  width: 36px; height: 36px;
  background: rgba(127,119,221,0.12);
  border: 1px solid rgba(127,119,221,0.3);
  border-radius: 50%;
  font-size: 11px;
  color: var(--home-primary);
  cursor: pointer;
  transition: all 0.2s;
}

.progress-bar-wrap {
  height: 2px;
  background: var(--home-border);
  border-radius: 999px;
  overflow: hidden;
  margin-bottom: 1rem;
}
.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, var(--home-primary), #85B7EB);
  border-radius: 999px;
  width: 0%;
}

/* showcase 카드 (liquid glass) */
.showcase-stage {
  position: relative;
  overflow: hidden;
  border-radius: 2rem;
  margin-bottom: 1.25rem;
}
.showcase-card {
  display: block;
  position: relative;
  overflow: hidden;
  background: var(--home-surface);
  border: 1px solid var(--home-border);
  border-radius: 2rem;
  backdrop-filter: blur(28px) saturate(200%);
  -webkit-backdrop-filter: blur(28px) saturate(200%);
  box-shadow: var(--home-card-shadow);
  padding: 3rem 3.5rem;
  text-decoration: none;
  transition: transform 0.3s, box-shadow 0.3s;
  cursor: pointer;
}
/* 라이트모드 showcase: 상단 반사광 + 더 투명한 유리 */
.home-root:not(.dark) .showcase-card {
  background: #ffffff;
  border-color: rgba(127,119,221,0.16);
  border-top-color: rgba(127,119,221,0.22);
  box-shadow: 0 4px 24px rgba(127,119,221,0.08);
}
.showcase-card:hover {
  transform: scale(1.005);
  box-shadow: 0 20px 70px rgba(109,92,231,0.25), 0 1px 0 rgba(255,255,255,0.95) inset;
}
.dark .showcase-card:hover {
  box-shadow: 0 16px 60px rgba(127,119,221,0.25), 0 1px 0 rgba(255,255,255,0.06) inset;
}

.card-orb {
  position: absolute;
  width: 400px; height: 400px;
  right: -100px; top: -100px;
  border-radius: 50%;
  filter: blur(60px);
  opacity: 0.6;
  pointer-events: none;
}
.showcase-content {
  display: flex;
  align-items: center;
  gap: 2.5rem;
  position: relative; z-index: 1;
}
@media (max-width: 640px) {
  .showcase-content { flex-direction: column; align-items: flex-start; gap: 1.5rem; }
  .showcase-card { padding: 2rem; }
}
.feature-icon-wrap {
  width: 100px; height: 100px;
  border-radius: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255,255,255,0.2);
}
.feature-icon-big { font-size: 3rem; }
.feature-text { flex: 1; }
.feature-tag {
  font-size: 10px;
  font-weight: 900;
  letter-spacing: 0.18em;
  color: var(--home-primary);
  text-transform: uppercase;
  margin-bottom: 0.5rem;
  display: block;
}
.feature-name {
  font-size: 2.25rem;
  font-weight: 900;
  color: var(--home-text);
  margin-bottom: 0.75rem;
  letter-spacing: -0.02em;
}
.feature-desc {
  font-size: 1rem;
  font-weight: 500;
  color: var(--home-sub);
  line-height: 1.7;
  max-width: 480px;
  margin-bottom: 1.25rem;
}
.feature-link {
  font-size: 0.95rem;
  font-weight: 900;
  color: var(--home-primary);
  display: inline-flex;
  align-items: center;
  gap: 4px;
  transition: gap 0.2s;
}
.showcase-card:hover .feature-link { gap: 8px; }

.slide-counter {
  position: absolute;
  bottom: 1.25rem;
  right: 1.75rem;
  font-size: 11px;
  font-weight: 900;
  color: var(--home-muted);
  letter-spacing: 0.1em;
  z-index: 1;
}

/* 닷 */
.dot-row { display: flex; justify-content: center; gap: 6px; margin-bottom: 1.25rem; }
.dot-btn {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: var(--home-border);
  border: none;
  cursor: pointer;
  transition: all 0.3s;
}
.dot-btn.active { width: 24px; border-radius: 4px; background: var(--home-primary); }

/* 미니 그리드 */
.mini-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.5rem;
}
@media (min-width: 640px)  { .mini-grid { grid-template-columns: repeat(5, 1fr); } }
@media (min-width: 1024px) { .mini-grid { grid-template-columns: repeat(9, 1fr); } }
.mini-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 0.75rem 0.5rem;
  background: var(--home-surface);
  border: 1px solid var(--home-border);
  border-radius: 1rem;
  cursor: pointer;
  transition: all 0.2s;
  backdrop-filter: blur(12px);
}
.mini-card:hover, .mini-card.mini-active {
  border-color: var(--home-primary);
  background: rgba(127,119,221,0.1);
}
.mini-icon { font-size: 1.25rem; }
.mini-label { font-size: 10px; font-weight: 700; color: var(--home-sub); text-align: center; line-height: 1.3; }

/* 슬라이드 트랜지션 */
.slide-next-enter-active, .slide-next-leave-active,
.slide-prev-enter-active, .slide-prev-leave-active {
  transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}
.slide-next-enter-from { opacity: 0; transform: translateX(40px) scale(0.98); }
.slide-next-leave-to  { opacity: 0; transform: translateX(-40px) scale(0.98); }
.slide-prev-enter-from { opacity: 0; transform: translateX(-40px) scale(0.98); }
.slide-prev-leave-to  { opacity: 0; transform: translateX(40px) scale(0.98); }

/* ══════════════════════════════════════════════
   BENTO GRID
══════════════════════════════════════════════ */
.bento-section { margin-bottom: 4rem; }
.bento-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  grid-template-rows: auto auto;
  gap: 1rem;
  margin-top: 1.5rem;
}
@media (min-width: 768px) {
  .bento-grid {
    grid-template-columns: repeat(3, 1fr);
    grid-template-rows: auto;
  }
}
.bento-card {
  position: relative;
  overflow: hidden;
  padding: 2rem;
  background: var(--home-surface);
  border: 1px solid var(--home-border);
  border-radius: 1.75rem;
  backdrop-filter: blur(28px) saturate(200%);
  -webkit-backdrop-filter: blur(28px) saturate(200%);
  box-shadow: var(--home-card-shadow);
  text-decoration: none;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1),
              opacity 0.6s cubic-bezier(0.16,1,0.3,1),
              translate 0.6s cubic-bezier(0.16,1,0.3,1);
  opacity: 0;
  translate: 0 22px;
}
/* 라이트모드 bento card: 더 투명 + 반사광 */
.home-root:not(.dark) .bento-card {
  background: #ffffff;
  border-color: rgba(127,119,221,0.14);
  box-shadow: 0 2px 16px rgba(127,119,221,0.07);
}
.bento-card:hover { transform: translateY(-4px) scale(1.01); box-shadow: 0 20px 60px rgba(109,92,231,0.22); }
/* bento reveal 스태거 */
.bento-section.revealed .bento-card { opacity: 1; translate: 0 0; }
.bento-section.revealed .bento-card:nth-child(2) { transition-delay: 0.1s; }
.bento-section.revealed .bento-card:nth-child(3) { transition-delay: 0.18s; }
.bento-section.revealed .bento-card:nth-child(4) { transition-delay: 0.26s; }

.bento-large { grid-column: span 2; }
@media (min-width: 768px) { .bento-large { grid-column: span 1; grid-row: span 2; } }
.bento-wide  { grid-column: span 2; }

.bento-orb {
  position: absolute;
  width: 200px; height: 200px;
  border-radius: 50%;
  filter: blur(50px);
  pointer-events: none;
  right: -60px; top: -60px;
  background: radial-gradient(circle, rgba(127,119,221,0.4), transparent);
}
.bento-orb-purple { background: radial-gradient(circle, rgba(167,139,250,0.4), transparent); }
.bento-orb-blue   { background: radial-gradient(circle, rgba(59,130,246,0.4), transparent); }
.bento-orb-green  { background: radial-gradient(circle, rgba(52,211,153,0.4), transparent); }

.bento-tag {
  font-size: 9px;
  font-weight: 900;
  letter-spacing: 0.18em;
  color: var(--home-primary);
  text-transform: uppercase;
  position: relative; z-index: 1;
}
.bento-icon { font-size: 2.25rem; margin: 0.25rem 0; position: relative; z-index: 1; }
.bento-title { font-size: 1.25rem; font-weight: 900; color: var(--home-text); position: relative; z-index: 1; }
.bento-desc { font-size: 0.85rem; font-weight: 500; color: var(--home-sub); line-height: 1.6; position: relative; z-index: 1; flex: 1; }
.bento-cta {
  font-size: 0.85rem;
  font-weight: 900;
  color: var(--home-primary);
  margin-top: 0.5rem;
  position: relative; z-index: 1;
  transition: letter-spacing 0.2s;
}
.bento-card:hover .bento-cta { letter-spacing: 0.04em; }

/* ══════════════════════════════════════════════
   CTA SECTION
══════════════════════════════════════════════ */
.cta-section { margin-bottom: 2rem; }
.cta-glass-card {
  position: relative;
  overflow: hidden;
  text-align: center;
  padding: 5rem 2rem;
  background: var(--home-surface);
  border: 1px solid var(--home-border);
  border-radius: 2rem;
  backdrop-filter: blur(28px) saturate(200%);
  -webkit-backdrop-filter: blur(28px) saturate(200%);
  box-shadow: var(--home-card-shadow);
}
.home-root:not(.dark) .cta-glass-card {
  background: #ffffff;
  border-color: rgba(127,119,221,0.16);
  box-shadow: 0 4px 24px rgba(127,119,221,0.08);
}
.cta-orb {
  position: absolute;
  width: 600px; height: 600px;
  background: radial-gradient(circle, rgba(127,119,221,0.2) 0%, transparent 70%);
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  pointer-events: none;
  animation: ctaOrb 6s ease-in-out infinite;
}
@keyframes ctaOrb { 0%,100%{transform:translate(-50%,-50%) scale(1)} 50%{transform:translate(-50%,-50%) scale(1.15)} }
.cta-title {
  font-size: clamp(1.5rem, 4vw, 2.25rem);
  font-weight: 900;
  color: var(--home-text);
  line-height: 1.3;
  margin-bottom: 0.75rem;
  position: relative; z-index: 1;
}
.cta-sub {
  font-size: 1rem;
  font-weight: 500;
  color: var(--home-sub);
  margin-bottom: 2rem;
  position: relative; z-index: 1;
}
.cta-primary.mx-auto { display: inline-flex; position: relative; z-index: 1; }

/* ══════════════════════════════════════════════
   REVEAL
══════════════════════════════════════════════ */
.reveal { opacity: 0; transform: translateY(24px); transition: opacity 0.6s ease, transform 0.6s ease; }
.reveal.revealed { opacity: 1; transform: translateY(0); }

/* ══════════════════════════════════════════════
   TIER BADGES
══════════════════════════════════════════════ */
.home-tier-badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 10px;
  font-weight: 900;
  color: #111827;
  white-space: nowrap;
}
.tier-bronze  { background: linear-gradient(135deg, #f7d3ad, #b87345); }
.tier-silver  { background: linear-gradient(135deg, #f8fafc, #aeb8c6); }
.tier-gold    { background: linear-gradient(135deg, #fff2a8, #f3b72f); }
.tier-platinum{ background: linear-gradient(135deg, #f5fbff, #85d4e8 48%, #c7f0ea); }
.tier-diamond { background: linear-gradient(135deg, #e7f7ff, #9be7ff 38%, #d8c7ff 72%, #ffffff); }

/* ══════════════════════════════════════════════
   CHATBOT BUBBLE
══════════════════════════════════════════════ */
.chatbot-bubble {
  position: fixed;
  bottom: 5rem;
  right: 6rem;
  z-index: 59;
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.6rem 1.1rem;
  background: #ffffff;
  color: #1e1b4b;
  font-size: 0.82rem;
  font-weight: 800;
  border-radius: 1.5rem 1.5rem 0.25rem 1.5rem;
  box-shadow: 0 8px 28px rgba(127,119,221,0.22), 0 2px 8px rgba(0,0,0,0.08);
  border: 1.5px solid rgba(127,119,221,0.25);
  cursor: pointer;
  white-space: nowrap;
  transition: transform 0.2s, box-shadow 0.2s;
}
.chatbot-bubble:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 36px rgba(127,119,221,0.3);
}
.dark .chatbot-bubble {
  background: #1e2536;
  color: #e2e8f0;
  border-color: rgba(127,119,221,0.35);
}
.bubble-dot {
  width: 7px; height: 7px;
  border-radius: 50%;
  background: #7F77DD;
  animation: bubblePing 1.8s ease-in-out infinite;
  flex-shrink: 0;
}
@keyframes bubblePing {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(1.4); }
}
/* 말풍선 꼬리 (CSS 트릭) */
.bubble-tail {
  position: absolute;
  bottom: -8px; right: 18px;
  width: 0; height: 0;
  border-left: 8px solid transparent;
  border-right: 0px solid transparent;
  border-top: 8px solid #ffffff;
  filter: drop-shadow(0 2px 2px rgba(127,119,221,0.15));
}
.dark .bubble-tail { border-top-color: #1e2536; }

/* 버블 등장/퇴장 트랜지션 */
.bubble-enter-active { animation: bubbleIn 0.4s cubic-bezier(0.16, 1, 0.3, 1); }
.bubble-leave-active { animation: bubbleIn 0.25s cubic-bezier(0.16, 1, 0.3, 1) reverse; }
@keyframes bubbleIn {
  from { opacity: 0; transform: translateX(20px) scale(0.85); }
  to   { opacity: 1; transform: translateX(0) scale(1); }
}

/* ══════════════════════════════════════════════
   USAGE GUIDE MODAL
══════════════════════════════════════════════ */
.guide-overlay {
  position: fixed; inset: 0;
  z-index: 200;
  background: rgba(0,0,0,0.45);
  backdrop-filter: blur(4px);
  display: flex; align-items: center; justify-content: center;
  padding: 1rem;
}
.guide-modal {
  width: 100%; max-width: 480px;
  max-height: 88vh; overflow-y: auto;
  background: #ffffff;
  border-radius: 2rem;
  box-shadow: 0 24px 64px rgba(0,0,0,0.18);
  overflow: hidden;
}
.dark .guide-modal {
  background: #1a2235;
  border: 1px solid rgba(127,119,221,0.2);
}
.guide-header {
  display: flex; align-items: center; gap: 0.75rem;
  padding: 1.5rem 1.75rem 1rem;
  border-bottom: 1px solid rgba(127,119,221,0.12);
  background: linear-gradient(135deg, #ddd6fe 0%, #ede9fe 50%, #c7d2fe 100%);
  position: relative;
}
.dark .guide-header {
  background: linear-gradient(135deg, rgba(127,119,221,0.15) 0%, rgba(13,17,23,0.95) 100%);
  border-bottom-color: rgba(127,119,221,0.2);
}
.guide-logo {
  font-size: 1rem; font-weight: 900;
  background: linear-gradient(135deg, #7F77DD, #60a5fa);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text;
}
.guide-title {
  flex: 1; margin: 0;
  font-size: 1.1rem; font-weight: 900;
  color: #1e1b4b;
}
.dark .guide-title { color: #f0f4ff; }
.guide-close {
  font-size: 1.1rem; color: #6b7280;
  transition: color 0.15s;
}
.guide-close:hover { color: #374151; }
.dark .guide-close { color: #6b7499; }
.dark .guide-close:hover { color: #e2e8f0; }

.guide-body {
  padding: 1.25rem 1.75rem;
  display: flex; flex-direction: column; gap: 1.1rem;
}
.guide-item {
  display: flex; align-items: flex-start; gap: 1rem;
}
.guide-icon {
  font-size: 1.5rem; flex-shrink: 0;
  width: 2.5rem; height: 2.5rem;
  display: flex; align-items: center; justify-content: center;
  background: rgba(127,119,221,0.08); border-radius: 0.75rem;
}
.guide-item-title {
  font-size: 0.9rem; font-weight: 900; color: #1e1b4b; margin-bottom: 0.2rem;
}
.dark .guide-item-title { color: #e2e8f0; }
.guide-item-desc {
  font-size: 0.78rem; font-weight: 600; color: #6b7280; line-height: 1.6;
}
.dark .guide-item-desc { color: #8090b0; }

.guide-footer {
  padding: 1rem 1.75rem 1.5rem;
  border-top: 1px solid rgba(127,119,221,0.1);
  text-align: right;
}
.guide-cta {
  background: #7F77DD; color: white;
  font-size: 0.9rem; font-weight: 900;
  padding: 0.65rem 1.75rem;
  border-radius: 999px;
  box-shadow: 0 4px 16px rgba(127,119,221,0.3);
  transition: transform 0.2s, box-shadow 0.2s;
}
.guide-cta:hover { transform: translateY(-1px); box-shadow: 0 8px 24px rgba(127,119,221,0.4); }

/* 가이드 모달 트랜지션 */
.guide-fade-enter-active { transition: opacity 0.25s, transform 0.25s cubic-bezier(0.16,1,0.3,1); }
.guide-fade-leave-active { transition: opacity 0.2s, transform 0.2s; }
.guide-fade-enter-from  { opacity: 0; transform: scale(0.95) translateY(8px); }
.guide-fade-leave-to    { opacity: 0; transform: scale(0.95) translateY(8px); }

/* ══════════════════════════════════════════════
   FOOTER
══════════════════════════════════════════════ */
.home-footer {
  margin-top: 3rem;
  border-top: 1px solid rgba(127,119,221,0.14);
  padding: 2.5rem 1.5rem;
  text-align: center;
}
.home-root.dark .home-footer {
  border-top-color: rgba(255,255,255,0.07);
}
.home-footer-inner {
  max-width: 48rem;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  align-items: center;
}
.home-footer-company {
  font-size: 0.9rem;
  font-weight: 900;
  color: var(--home-text);
  letter-spacing: 0.02em;
}
.home-footer-meta {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.25rem 0.5rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--home-muted);
}
.home-footer-sep {
  color: var(--home-border);
  user-select: none;
}
.home-footer-copy {
  font-size: 0.72rem;
  font-weight: 500;
  color: var(--home-muted);
  margin-top: 0.25rem;
  opacity: 0.7;
}

/* ══════════════════════════════════════════════
   모바일 반응형 (< 640px)
══════════════════════════════════════════════ */
@media (max-width: 639px) {
  .hero-section { min-height: auto; border-radius: 1.5rem; margin-bottom: 2rem; }
  .hero-inner { padding: 2rem 1.5rem; }
  .hero-title { font-size: clamp(1.8rem, 8vw, 2.5rem); word-break: keep-all; }
  .hero-sub   { font-size: 0.92rem; margin-bottom: 1.5rem; }
  .hero-cta-row { gap: 0.5rem; }
  .cta-primary, .cta-glass { padding: 0.75rem 1.25rem; font-size: 0.88rem; }

  .orb-1 { width: 250px; height: 250px; }
  .orb-2 { width: 180px; height: 180px; }
  .orb-3 { display: none; }

  .stats-strip { margin-bottom: 2rem; }
  .stat-num    { font-size: 1.35rem; }
  .stat-item   { padding: 1rem; }

  .section-title { font-size: 1.35rem; }
  .feature-name  { font-size: 1.6rem; }
  .feature-desc  { font-size: 0.92rem; }

  .bento-large { grid-column: span 2; grid-row: span 1; }

  .cta-glass-card { padding: 3rem 1.5rem; }
  .cta-title { font-size: 1.35rem; }

  .chatbot-bubble { right: 4.8rem; bottom: 4.6rem; font-size: 0.75rem; padding: 0.5rem 0.9rem; white-space: normal; max-width: calc(100vw - 6rem); }
}
</style>
