<template>
  <div class="mx-auto max-w-6xl space-y-5 py-4">
    <!-- 헤더 배너 -->
    <section class="page-banner">
      <div class="mb-3 flex items-center justify-between gap-3">
        <div>
          <h1 class="text-2xl font-black">커뮤니티</h1>
          <p class="mt-1 text-sm font-bold text-primary/70 dark:text-[#a0aec8]">금융 분야별 이야기와 인기 글을 한눈에 확인하세요.</p>
        </div>
      </div>
      <div v-if="loading" class="flex flex-wrap gap-2">
        <div v-for="i in 6" :key="i" class="h-9 w-24 animate-pulse rounded-full bg-gray-100 dark:bg-gray-800"></div>
      </div>
      <div v-else class="flex flex-wrap gap-2">
        <button
          v-for="asset in assets"
          :key="asset.id"
          type="button"
          class="field-chip"
          @click="goToBoard(asset.id)"
        >
          <span>{{ asset.category }}</span>
          <strong>{{ postCountByAsset[asset.id] || 0 }}</strong>
        </button>
      </div>
    </section>

    <!-- 로딩 스켈레톤 -->
    <div v-if="loading" class="feed-layout">
      <div class="flex flex-col gap-4">
        <div v-for="i in 3" :key="i" class="h-40 animate-pulse rounded-2xl bg-gray-100 dark:bg-gray-800"></div>
      </div>
      <div class="space-y-3">
        <div class="h-44 animate-pulse rounded-2xl bg-gray-100 dark:bg-gray-800"></div>
        <div class="h-44 animate-pulse rounded-2xl bg-gray-100 dark:bg-gray-800"></div>
      </div>
    </div>

    <!-- 피드 레이아웃 -->
    <div v-else class="feed-layout">
      <!-- 왼쪽: 전체 글 목록 (피드 카드) -->
      <main class="feed-main">
        <!-- 정렬 탭 -->
        <div class="sort-bar">
          <div class="sort-tabs">
            <button
              v-for="option in sortOptions"
              :key="option.value"
              type="button"
              :class="['sort-tab', sortMode === option.value ? 'is-active' : '']"
              @click="setSortMode(option.value)"
            >
              {{ option.label }}
            </button>
          </div>
          <span class="text-xs font-bold text-gray-400">{{ sortedPosts.length }}개</span>
        </div>

        <!-- 피드 카드 -->
        <article
          v-for="post in paginatedPosts"
          :key="post.id"
          class="feed-post"
        >
          <div class="feed-author">
            <div class="flex items-center gap-2 min-w-0">
              <span class="category-badge">{{ assetMap[post.asset_id]?.category || '기타' }}</span>
              <span class="feed-author-name">{{ post.author?.nickname || post.author?.username || '익명' }}</span>
            </div>
            <span class="feed-time">{{ formatRelative(post.created_at) }}</span>
          </div>

          <button type="button" class="feed-content" @click="goToDetail(post)">
            <h2>{{ displayTitle(post.title) }}</h2>
            <p>{{ post.content }}</p>
            <div v-if="post.image" class="feed-image">
              <img :src="post.image" :alt="post.title" />
            </div>
          </button>

          <div class="feed-actions">
            <button
              type="button"
              :class="['feed-action', post.is_liked ? 'is-liked' : '']"
              @click.stop="toggleLike(post)"
            >
              {{ post.is_liked ? '❤️' : '🤍' }} {{ post.like_count || 0 }}
            </button>
            <span class="feed-action">댓글 {{ post.comment_count || 0 }}</span>
            <span class="feed-action">조회 {{ post.view_count || 0 }}</span>
          </div>
        </article>

        <div v-if="!sortedPosts.length" class="rounded-2xl bg-white dark:bg-[#1e2536] py-20 text-center text-sm font-bold text-gray-400">
          아직 작성된 글이 없습니다.
        </div>

        <!-- 페이지네이션 -->
        <div v-if="totalPages > 1" class="pagination">
          <button
            v-for="page in totalPages"
            :key="page"
            type="button"
            :class="['page-button', currentPage === page ? 'is-active' : '']"
            @click="currentPage = page"
          >
            {{ page }}
          </button>
        </div>
      </main>

      <!-- 오른쪽: 인기글 + 추천글 사이드바 -->
      <aside class="popular-sidebar">
        <section class="board-panel">
          <div class="panel-head">
            <h2>인기 게시글</h2>
            <span>좋아요 기준</span>
          </div>
          <ul v-if="popularPosts.length" class="mt-3 space-y-1.5">
            <li v-for="post in popularPosts.slice(0, 5)" :key="post.id">
              <button type="button" class="compact-row" @click="goToDetail(post)">
                <span class="compact-count">❤️ {{ post.like_count || 0 }}</span>
                <span class="compact-title-line">
                  <span class="compact-category">{{ assetMap[post.asset_id]?.category || '기타' }}</span>
                  <span class="compact-title">{{ displayTitle(post.title) }}</span>
                </span>
              </button>
            </li>
          </ul>
          <div v-else class="py-8 text-center text-sm font-bold text-gray-400">아직 인기 게시글이 없습니다.</div>
        </section>

        <section class="board-panel">
          <div class="panel-head">
            <h2>추천 게시글</h2>
            <span>Platinum 이상</span>
          </div>
          <ul v-if="recommendedPosts.length" class="mt-3 space-y-1.5">
            <li v-for="post in recommendedPosts" :key="post.id">
              <button type="button" class="recommended-row" @click="goToDetail(post)">
                <span class="recommended-heading">
                  <span class="recommended-tier" :class="getTierBadgeClass(post.author?.knowledge_score)">
                    {{ formatLearningTier(post.author?.knowledge_score) }}
                  </span>
                  <span class="recommended-title">{{ displayTitle(post.title) }}</span>
                </span>
                <span class="recommended-meta">
                  <span>❤️ {{ post.like_count || 0 }}</span>
                  <span>조회 {{ post.view_count || 0 }}</span>
                </span>
              </button>
            </li>
          </ul>
          <div v-else class="py-8 text-center text-sm font-bold text-gray-400">
            아직 추천 게시글이 없습니다.
          </div>
        </section>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { formatLearningTier, getTierBadgeClass } from '@/utils/userLevel'

const assets = ref<any[]>([])
const posts = ref<any[]>([])
const loading = ref(true)
const sortMode = ref<'likes' | 'views' | 'time'>('likes')
const currentPage = ref(1)
const pageSize = 20
const router = useRouter()

const sortOptions = [
  { value: 'likes', label: '좋아요순' },
  { value: 'views', label: '조회순' },
  { value: 'time', label: '등록순' },
] as const

const assetMap = computed<Record<string, any>>(() =>
  Object.fromEntries(assets.value.map((asset) => [asset.id, asset])),
)

const postCountByAsset = computed<Record<string, number>>(() => {
  return posts.value.reduce((counts, post) => {
    counts[post.asset_id] = (counts[post.asset_id] || 0) + 1
    return counts
  }, {} as Record<string, number>)
})

const popularPosts = computed(() =>
  [...posts.value]
    .sort((a, b) => {
      const byLikes = (b.like_count || 0) - (a.like_count || 0)
      if (byLikes) return byLikes
      return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    })
    .slice(0, 10),
)

const recommendedPosts = computed(() =>
  posts.value
    .filter((post) => (post.author?.knowledge_score || 0) >= 0.75)
    .sort((a, b) => {
      const byTier = (b.author?.knowledge_score || 0) - (a.author?.knowledge_score || 0)
      if (byTier) return byTier
      const byLikes = (b.like_count || 0) - (a.like_count || 0)
      if (byLikes) return byLikes
      return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    })
    .slice(0, 5),
)

const sortedPosts = computed(() =>
  [...posts.value].sort((a, b) => {
    if (sortMode.value === 'likes') {
      const byLikes = (b.like_count || 0) - (a.like_count || 0)
      if (byLikes) return byLikes
    }
    if (sortMode.value === 'views') {
      const byViews = (b.view_count || 0) - (a.view_count || 0)
      if (byViews) return byViews
    }
    return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  }),
)

const totalPages = computed(() => Math.ceil(sortedPosts.value.length / pageSize))

const paginatedPosts = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return sortedPosts.value.slice(start, start + pageSize)
})

const fetchCommunity = async () => {
  loading.value = true
  try {
    const [assetResponse, postResponse] = await Promise.all([
      api.get('/community/api/assets/'),
      api.get('/community/api/posts/'),
    ])
    assets.value = assetResponse.data
    posts.value = postResponse.data
  } catch (error) {
    console.error('Failed to fetch community', error)
  } finally {
    loading.value = false
  }
}

const goToBoard = (assetId: string) => {
  router.push({ name: 'board', params: { assetId } })
}

const goToDetail = (post: any) => {
  router.push({ name: 'post-detail', params: { assetId: post.asset_id, postId: post.id } })
}

const toggleLike = async (post: any) => {
  try {
    const response = await api.post(`/community/api/posts/${post.id}/like/`)
    post.is_liked = response.data.is_liked
    post.like_count = response.data.like_count
  } catch (error: any) {
    if (error.response?.status === 403) alert('로그인 후 좋아요를 누를 수 있습니다.')
    else console.error('Failed to toggle like', error)
  }
}

const setSortMode = (mode: 'likes' | 'views' | 'time') => {
  sortMode.value = mode
  currentPage.value = 1
}

watch(sortedPosts, () => {
  if (currentPage.value > totalPages.value) currentPage.value = Math.max(totalPages.value, 1)
})

const formatRelative = (value: string) => {
  const diff = Date.now() - new Date(value).getTime()
  const minutes = Math.max(1, Math.floor(diff / 60000))
  if (minutes < 60) return `${minutes}분전`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}시간전`
  return new Date(value).toLocaleDateString('ko-KR', { month: '2-digit', day: '2-digit' })
}

const displayTitle = (title: string) => title.replace(/^\s*\[[^\]]+\]\s*/, '')

onMounted(fetchCommunity)
</script>

<style scoped>
/* ── 필드 칩 ── */
.field-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  min-height: 2.25rem;
  padding: 0 0.9rem;
  border: 1px solid #e9d5ff;
  border-radius: 999px;
  background: #fff;
  color: #6d28d9;
  font-size: 0.9rem;
  font-weight: 900;
  transition: all 0.18s ease;
}
.field-chip strong { color: #a78bfa; font-size: 0.75rem; }
.field-chip:hover { background: #7c3aed; color: white; border-color: #7c3aed; }
.field-chip:hover strong { color: #ede9fe; }

/* ── 피드 레이아웃 ── */
.feed-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  align-items: start;
  gap: 1.25rem;
}
.feed-main {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
.popular-sidebar {
  position: sticky;
  top: 5.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

/* ── 정렬 탭 바 ── */
.sort-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0 0.25rem;
}
.sort-tabs {
  display: inline-flex;
  gap: 0.35rem;
  padding: 0.2rem;
  border-radius: 999px;
  background: #f3f4f6;
}
.sort-tab {
  min-width: 4.25rem;
  min-height: 2rem;
  border-radius: 999px;
  color: #6b7280;
  font-size: 0.78rem;
  font-weight: 900;
}
.sort-tab.is-active { background: #7c3aed; color: #fff; }

/* ── 피드 게시글 카드 ── */
.feed-post {
  border: 1px solid #e5e7eb;
  border-radius: 1.25rem;
  background: #fff;
  padding: 1.25rem;
}
.feed-author {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}
.category-badge {
  color: #7c3aed;
  font-size: 0.8rem;
  font-weight: 900;
  flex-shrink: 0;
}
.feed-author-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #374151;
  font-size: 0.82rem;
  font-weight: 700;
}
.feed-time {
  color: #9ca3af;
  font-size: 0.78rem;
  font-weight: 800;
  white-space: nowrap;
}
.feed-content {
  display: block;
  width: 100%;
  margin-top: 0.85rem;
  text-align: left;
}
.feed-content h2 {
  color: #111827;
  font-size: 1.05rem;
  font-weight: 900;
  line-height: 1.45;
}
.feed-content p {
  display: -webkit-box;
  margin-top: 0.5rem;
  overflow: hidden;
  color: #4b5563;
  font-size: 0.9rem;
  font-weight: 700;
  line-height: 1.75;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 4;
  white-space: pre-wrap;
}
.feed-image {
  margin-top: 0.85rem;
  overflow: hidden;
  border: 1px solid #f3f4f6;
  border-radius: 1rem;
}
.feed-image img { width: 100%; max-height: 360px; object-fit: cover; }
.feed-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-top: 0.85rem;
  padding-top: 0.75rem;
  border-top: 1px solid #f3f4f6;
}
.feed-action {
  color: #9ca3af;
  font-size: 0.88rem;
  font-weight: 900;
}
.feed-action.is-liked { color: #ef4444; }

/* ── 사이드바 패널 ── */
.board-panel {
  border: 1px solid #e5e7eb;
  border-radius: 1rem;
  background: #fff;
  padding: 1rem;
}
.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}
.panel-head h2 { margin: 0; color: #111827; font-size: 1rem; font-weight: 900; }
.panel-head span { color: #a1a1aa; font-size: 0.78rem; font-weight: 800; }

/* ── 인기글 compact-row ── */
.compact-row {
  display: grid;
  grid-template-columns: 2.75rem minmax(0, 1fr);
  align-items: center;
  gap: 0.5rem;
  width: 100%;
  min-height: 1.75rem;
  color: #111827;
  text-align: left;
}
.compact-count {
  color: #ef4444;
  font-size: 0.82rem;
  font-weight: 900;
  white-space: nowrap;
}
.compact-title-line {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  min-width: 0;
}
.compact-category {
  flex: 0 0 auto;
  color: #7c3aed;
  font-size: 0.8rem;
  font-weight: 900;
}
.compact-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 0.88rem;
  font-weight: 700;
}

/* ── 추천글 recommended-row ── */
.recommended-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 0.35rem 0.5rem;
  width: 100%;
  min-height: 3.25rem;
  text-align: left;
}
.recommended-heading {
  grid-column: 1 / 2;
  display: flex;
  align-items: center;
  gap: 0.6rem;
  min-width: 0;
}
.recommended-tier {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 22px;
  padding: 4px 9px;
  border-radius: 999px;
  color: #111827;
  font-size: 11px;
  font-weight: 900;
  line-height: 1;
  box-shadow: 0 6px 14px rgba(15,23,42,0.12);
}
.recommended-title {
  min-width: 0;
  overflow: hidden;
  color: #111827;
  font-size: 0.88rem;
  font-weight: 800;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.recommended-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.15rem;
  grid-column: 2 / 3;
  grid-row: 1 / 3;
  color: #9ca3af;
  font-size: 0.72rem;
  font-weight: 900;
}
.recommended-meta span:first-child { color: #ef4444; }
.tier-badge-platinum { background: linear-gradient(135deg, #f5fbff, #85d4e8 48%, #c7f0ea); }
.tier-badge-diamond  { background: linear-gradient(135deg, #e7f7ff, #9be7ff 38%, #d8c7ff 72%, #ffffff); }

/* ── 페이지네이션 ── */
.pagination {
  display: flex;
  justify-content: center;
  gap: 0.35rem;
  padding: 0.75rem 0;
}
.page-button {
  min-width: 2.25rem;
  min-height: 2.25rem;
  border-radius: 0.75rem;
  color: #6b7280;
  font-size: 0.85rem;
  font-weight: 900;
}
.page-button:hover,
.page-button.is-active { background: #7c3aed; color: #fff; }

/* ── 반응형 ── */
@media (max-width: 768px) {
  .feed-layout { grid-template-columns: 1fr; }
  .popular-sidebar { position: static; order: -1; }
}

/* ── 다크모드 ── */
.dark .field-chip { background: #1e2536 !important; border-color: #3d4566 !important; color: #c4b8ff !important; }
.dark .field-chip strong { color: #b8b2f5 !important; }
.dark .board-panel { background: #1e2536 !important; border-color: #29304a !important; }
.dark .panel-head h2 { color: #f0f4ff !important; }
.dark .panel-head span { color: #8090b0 !important; }
.dark .feed-post { background: #1e2536 !important; border-color: #29304a !important; }
.dark .feed-content h2 { color: #f0f4ff !important; }
.dark .feed-content p { color: #a0aec8 !important; }
.dark .feed-author-name { color: #a0aec8 !important; }
.dark .feed-time { color: #6b7499 !important; }
.dark .feed-actions { border-color: #29304a !important; }
.dark .feed-image { border-color: #29304a !important; }
.dark .category-badge { color: #c4b8ff !important; }
.dark .sort-tabs { background: #1e2536 !important; }
.dark .sort-tab { color: #a0aec8 !important; }
.dark .sort-tab.is-active { background: #7F77DD !important; color: white !important; }
.dark .compact-row { color: #e2e8f0 !important; }
.dark .compact-title { color: #e2e8f0 !important; }
.dark .compact-category { color: #a78bfa !important; }
.dark .recommended-row { color: #e2e8f0 !important; }
.dark .recommended-title { color: #e2e8f0 !important; }
.dark .recommended-tier { color: #f0f4ff !important; }
.dark .recommended-meta { color: #6b7499 !important; }
.dark .page-button { color: #a0aec8 !important; background: #1e2536 !important; }
.dark .page-button.is-active { background: #7F77DD !important; color: white !important; }
</style>
