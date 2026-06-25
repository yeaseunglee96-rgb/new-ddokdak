<template>
  <div class="mx-auto max-w-6xl py-6">
    <div class="mb-8 flex items-center justify-between gap-4">
      <button
        type="button"
        class="text-sm font-black text-gray-400 transition-colors hover:text-primary"
        @click="$router.push({ name: 'buddy' })"
      >
        ← 버디 마당
      </button>
      <button
        type="button"
        class="rounded-2xl bg-gray-100 px-4 py-2 text-sm font-black text-gray-500 transition-colors hover:bg-gray-200"
        :disabled="loading"
        @click="fetchNews"
      >
        새로고침
      </button>
    </div>

    <!-- 버디 보상 안내: 뉴스를 읽으면 먹이/장난감 적립 -->
    <transition name="reward-fade">
      <div v-if="rewardNotice" class="mb-6 flex items-center gap-3 rounded-2xl border border-primary/20 bg-primary-light/60 px-5 py-4">
        <span class="text-2xl">🎁</span>
        <span class="font-black text-gray-800">{{ rewardNotice }}</span>
      </div>
    </transition>

    <section class="mb-8">
      <div class="mb-4 text-sm font-black text-gray-400">{{ todayLabel }}</div>
      <div class="mb-5 flex flex-wrap items-center gap-3">
        <span class="rounded-full bg-gray-900 px-4 py-2 text-sm font-black text-white">금융 뉴스</span>
        <span class="rounded-full bg-primary-light px-4 py-2 text-sm font-black text-primary">데일리 TOP10</span>
      </div>
      <h1 class="text-4xl font-black tracking-tight text-gray-950 md:text-6xl">
        한국 금융 뉴스 TOP 10
      </h1>
      <p class="mt-4 max-w-2xl text-lg font-bold leading-relaxed text-gray-500">
        코스피, 원화, 한국은행, 국내 대표 기업 이슈를 짧게 훑고 중요한 배경 질문까지 바로 확인하세요.
      </p>
    </section>

    <div v-if="loading" class="py-28 text-center">
      <div class="inline-block animate-spin text-5xl text-primary">🌀</div>
      <p class="mt-4 text-lg font-black text-gray-300">오늘의 금융 뉴스를 모으고 있어요...</p>
    </div>

    <div v-else-if="errorMessage" class="rounded-[2rem] bg-red-50 px-6 py-16 text-center">
      <p class="font-black text-red-500">{{ errorMessage }}</p>
    </div>

    <div v-else-if="curatedNews.length" class="space-y-10">
      <section class="rounded-[1.5rem] border border-gray-200 bg-white p-6 dark:bg-[#1e2536] dark:border-gray-700 dark:text-gray-100">
        <div class="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div class="flex items-center gap-3">
            <h2 class="text-2xl font-black text-gray-950">실시간 한국 금융 랭킹</h2>
            <span class="rounded-lg bg-gray-100 px-3 py-1 text-xs font-black text-gray-500 dark:bg-gray-700 dark:text-gray-100">
              {{ updatedAt || '방금 전' }}
            </span>
          </div>
          <span class="text-sm font-black text-gray-400">전체보기 ›</span>
        </div>
        <ol class="grid gap-x-8 gap-y-3 md:grid-cols-2">
          <li
            v-for="(item, index) in curatedNews"
            :key="`rank-${item.url || item.title}`"
            class="grid grid-cols-[28px_1fr] items-start gap-3"
          >
            <span class="rounded-md bg-gray-100 text-center text-sm font-black text-gray-500 dark:bg-gray-700 dark:text-gray-100">{{ index + 1 }}</span>
            <a
              :href="item.url || undefined"
              target="_blank"
              rel="noopener noreferrer"
              class="line-clamp-1 text-sm font-black text-gray-950 hover:text-primary"
            >
              {{ item.title }}
            </a>
          </li>
        </ol>
      </section>

      <section class="rounded-[1.5rem] border border-gray-200 bg-white p-6 dark:bg-[#1e2536] dark:border-gray-700 dark:text-gray-100">
        <div class="mb-6 flex items-center gap-3">
          <h2 class="text-2xl font-black text-gray-950">오늘 가장 중요한 이슈</h2>
          <span class="rounded-lg bg-primary px-3 py-1 text-sm font-black text-white">데일리 TOP10</span>
        </div>

        <a
          :href="leadNews.url || undefined"
          target="_blank"
          rel="noopener noreferrer"
          class="grid gap-7 md:grid-cols-[1.1fr_1fr]"
        >
          <div class="overflow-hidden rounded-2xl bg-gray-900 text-white">
            <div class="relative aspect-[16/9] bg-gray-800">
              <img
                v-if="leadNews.image_url"
                :src="leadNews.image_url"
                :alt="leadNews.title"
                class="h-full w-full object-cover"
              >
              <div v-else class="flex h-full w-full items-center justify-center bg-gradient-to-br from-gray-900 to-gray-700 text-5xl font-black text-white/30">
                NEWS
              </div>
              <div class="absolute left-4 top-4 rounded-lg bg-white px-3 py-1 text-sm font-black text-primary dark:bg-gray-800">
                1위 | 한국 금융
              </div>
            </div>
            <div class="px-8 py-7">
              <h3 class="text-3xl font-black leading-tight">{{ leadNews.cardTitle }}</h3>
              <p class="mt-6 border-t border-white/20 pt-5 text-lg font-black leading-relaxed text-white/80">
                {{ leadNews.leadingQuestion }}
              </p>
            </div>
          </div>

          <div class="space-y-4">
            <div class="flex flex-wrap items-center gap-2 text-xs font-black text-gray-400">
              <span>{{ leadNews.publisher || '금융 뉴스' }}</span>
              <span v-if="leadNews.published_at">·</span>
              <span v-if="leadNews.published_at">{{ leadNews.published_at }}</span>
            </div>
            <p class="text-lg font-bold leading-relaxed text-gray-600">{{ leadNews.summaryLine }}</p>
            <ul class="space-y-3 pt-2">
              <li
                v-for="(point, pointIndex) in leadNews.points"
                :key="point"
                class="grid grid-cols-[28px_1fr] gap-3 text-sm font-black text-gray-700"
              >
                <span class="rounded-md bg-gray-100 text-center text-gray-500 dark:bg-gray-700 dark:text-gray-100">{{ pointIndex + 1 }}</span>
                <span>{{ point }}</span>
              </li>
            </ul>
            <p class="rounded-2xl bg-gray-50 px-5 py-4 text-sm font-bold leading-relaxed text-gray-500 dark:bg-[#161b26]">
              {{ leadNews.context }}
            </p>
          </div>
        </a>
      </section>

      <section>
        <div class="mb-5 flex items-center justify-between">
          <h2 class="text-2xl font-black text-gray-950">한국 경제 TOP10</h2>
          <span class="text-sm font-black text-gray-400">금융 뉴스 기준</span>
        </div>
        <div class="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
          <a
            v-for="item in curatedNews.slice(1)"
            :key="`card-${item.url || item.title}`"
            :href="item.url || undefined"
            target="_blank"
            rel="noopener noreferrer"
            class="group overflow-hidden rounded-[1.5rem] border border-gray-200 bg-white transition-all hover:-translate-y-1 hover:shadow-xl dark:bg-[#1e2536] dark:border-gray-700"
          >
            <div class="aspect-[4/3] bg-gray-100">
              <img
                v-if="item.image_url"
                :src="item.image_url"
                :alt="item.title"
                class="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
              >
              <div v-else class="flex h-full w-full items-center justify-center bg-gray-900 text-3xl font-black text-white/30">
                NEWS
              </div>
            </div>
            <div class="flex min-h-[230px] flex-col justify-between p-5">
              <div>
                <div class="mb-4 inline-flex rounded-lg bg-pink-50 px-3 py-1 text-sm font-black text-pink-500 dark:bg-pink-900/40 dark:text-pink-300">
                {{ item.rank }}위 | 금융
                </div>
                <h3 class="line-clamp-3 text-xl font-black leading-snug text-gray-950 group-hover:text-primary">
                  {{ item.cardTitle }}
                </h3>
                <p class="mt-4 line-clamp-3 text-sm font-bold leading-relaxed text-gray-500">
                  {{ item.summaryLine }}
                </p>
              </div>
              <div class="mt-6 flex items-center gap-2 text-xs font-black text-gray-400">
                <span class="rounded-md bg-gray-100 px-2 py-1 dark:bg-gray-700 dark:text-gray-100">▶</span>
                <span class="line-clamp-1">{{ item.leadingQuestion }}</span>
              </div>
            </div>
          </a>
        </div>
      </section>
    </div>

    <div v-else class="rounded-[2rem] bg-gray-50 px-6 py-20 text-center dark:bg-[#161b26]">
      <p class="font-black text-gray-400">표시할 금융 뉴스가 없습니다.</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import api from '@/api'
import { rememberDataCard } from '@/utils/recentDataCards'

type FinanceNewsItem = {
  title: string
  publisher?: string
  published_at?: string
  summary?: string
  url?: string
  image_url?: string
  source?: string
}

const newsItems = ref<FinanceNewsItem[]>([])
const updatedAt = ref('')
const loading = ref(false)
const errorMessage = ref('')

const fallbackUpdatedAt = computed(() => newsItems.value[0]?.published_at || '')
const todayLabel = new Intl.DateTimeFormat('ko-KR', {
  month: '2-digit',
  day: '2-digit',
  weekday: 'long',
}).format(new Date())

const splitSentences = (text: string) =>
  text
    .split(/(?<=[.!?。！？])\s+|[·•]\s*/g)
    .map((part) => part.trim())
    .filter(Boolean)

const truncate = (text: string, maxLength: number) =>
  text.length > maxLength ? `${text.slice(0, maxLength - 1)}…` : text

const makeQuestion = (item: FinanceNewsItem) => {
  const subject = truncate(item.title.replace(/[“”"']/g, ''), 34)
  return `${subject}, 왜 지금 중요할까요?`
}

const curateItem = (item: FinanceNewsItem, index: number) => {
  const summarySource = item.summary || item.title
  const sentences = splitSentences(summarySource)
  const points = [
    truncate(sentences[0] || item.title, 58),
    truncate(sentences[1] || `${item.publisher || '금융 뉴스'}가 주목한 핵심 금융 이슈입니다.`, 58),
    truncate(sentences[2] || '시장 심리와 자산 가격 흐름을 함께 확인할 필요가 있습니다.', 58),
  ]

  return {
    ...item,
    rank: index + 1,
    publisher: item.source === 'naver' ? '네이버 뉴스' : item.publisher,
    cardTitle: truncate(item.title, index === 0 ? 56 : 44),
    leadingQuestion: makeQuestion(item),
    summaryLine: truncate(item.summary || item.title, 90),
    points,
    context: '이 이슈는 금리, 경기 기대, 투자 심리에 영향을 줄 수 있어 오늘 시장 흐름을 읽는 단서가 됩니다.',
  }
}

const curatedNews = computed(() => newsItems.value.map(curateItem))
const leadNews = computed(() => curatedNews.value[0])

const rememberNewsCards = () => {
  curatedNews.value.slice(0, 5).forEach((item) => {
    rememberDataCard({
      card_type: 'news',
      external_id: item.url || item.title,
      title: item.cardTitle || item.title,
      subtitle: `${item.publisher || '금융 뉴스'}${item.published_at ? ` · ${item.published_at}` : ''}`,
      url: item.url || '',
      payload: {
        rank: item.rank,
        summary: item.summaryLine,
        image_url: item.image_url,
      },
    })
  })
}

const fetchNews = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await api.get('/buddy/api/news/')
    newsItems.value = response.data.items || []
    updatedAt.value = response.data.updated_at || fallbackUpdatedAt.value
    rememberNewsCards()
  } catch (error) {
    console.error('Finance news fetch failed', error)
    newsItems.value = []
    updatedAt.value = ''
    errorMessage.value = '금융 뉴스를 불러오지 못했습니다. 서버의 금융 뉴스 연결 상태를 확인해주세요.'
  } finally {
    loading.value = false
  }
}

// 뉴스를 읽으면(이 페이지 방문 시) 버디 먹이·장난감 적립
const rewardNotice = ref('')
const claimBuddyReward = async () => {
  try {
    const { data } = await api.post('/buddy/api/reward/', { activity: 'news' })
    if (data.has_pet && (data.granted_food || data.granted_toys)) {
      rewardNotice.value =
        `금융 뉴스를 읽어 먹이 🍖+${data.granted_food}, 장난감 🎾+${data.granted_toys} 받았어요! ` +
        `(오늘 먹이 ${data.food_earned_today}/${data.daily_food_cap} · 장난감 ${data.toys_earned_today}/${data.daily_toy_cap})`
    }
  } catch {
    /* 펫이 없거나 적립 실패 시 조용히 무시 */
  }
}

onMounted(async () => {
  await fetchNews()
  claimBuddyReward()
})
</script>
