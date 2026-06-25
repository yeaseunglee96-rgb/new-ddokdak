<template>
  <div v-if="asset" class="mx-auto max-w-6xl space-y-5 py-4">
    <section class="page-banner !py-5">
      <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <button type="button" class="mb-2 text-sm font-black text-primary/60 hover:text-primary" @click="router.push({ name: 'community' })">
            ← 커뮤니티 홈
          </button>
          <h1 class="text-2xl font-black">{{ asset.category }} 커뮤니티</h1>
          <p class="mt-1 max-w-2xl text-sm font-bold text-primary/70 dark:text-[#a0aec8]">{{ asset.description }}</p>
        </div>
        <button class="toss-btn-primary !px-6 !py-3" @click="showEditor = !showEditor">
          {{ showEditor ? '작성 취소' : '글쓰기' }}
        </button>
      </div>

      <div class="flex flex-wrap gap-2">
        <button
          v-for="item in assets"
          :key="item.id"
          type="button"
          :class="['field-chip', item.id === assetId ? 'is-active' : '']"
          @click="goToBoard(item.id)"
        >
          <span>{{ item.category }}</span>
          <strong>{{ postCountByAsset[item.id] || 0 }}</strong>
        </button>
      </div>
    </section>

    <CommunityPostEditor v-if="showEditor" :asset-id="assetId" @cancel="showEditor = false" @created="handleCreated" />

    <div class="feed-layout">
      <main class="feed-main">
        <PostTypeTabs v-model="activeType" @update:model-value="fetchAssetPosts" />

        <article
          v-for="post in posts"
          :key="post.id"
          class="feed-post"
        >
          <div class="feed-author">
            <AuthorBadge
              :author="post.author"
              :mastery-snapshot="post.author_mastery_snapshot"
              :show-mastery="false"
              size="sm"
            />
            <span class="feed-time">{{ formatRelative(post.created_at) }}</span>
          </div>

          <button type="button" class="feed-content" @click="goToDetail(post.id)">
            <div class="flex flex-wrap items-center gap-2">
              <span v-if="post.poll" class="type-badge !border-violet-100 !text-violet-500">투표 진행</span>
            </div>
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
              @click="toggleLike(post)"
            >
              {{ post.is_liked ? '❤️' : '🤍' }} {{ post.like_count || 0 }}
            </button>
            <button type="button" class="feed-action" @click="goToDetail(post.id)">
              댓글 {{ post.comment_count || 0 }}
            </button>
            <span class="feed-action">조회 {{ post.view_count || 0 }}</span>
          </div>
        </article>

        <div v-if="!posts.length" class="rounded-2xl bg-white dark:bg-[#1e2536] py-20 text-center text-sm font-bold text-gray-400">
          아직 작성된 글이 없습니다.
        </div>
      </main>

      <aside class="popular-sidebar">
        <section class="board-panel">
          <div class="panel-head">
            <h2>{{ asset.category }} 인기글</h2>
            <span>좋아요 기준</span>
          </div>
          <ul v-if="assetPopularPosts.length" class="space-y-2">
            <li v-for="post in assetPopularPosts" :key="post.id">
              <button type="button" class="compact-row" @click="goToDetail(post.id)">
                <span class="compact-count">❤️ {{ post.like_count || 0 }}</span>
                <span class="compact-title">{{ displayTitle(post.title) }}</span>
                <span class="compact-time">{{ formatRelative(post.created_at) }}</span>
              </button>
            </li>
          </ul>
          <div v-else class="py-12 text-center text-sm font-bold text-gray-400">아직 분야 인기글이 없습니다.</div>
        </section>

        <section class="board-panel">
          <div class="panel-head">
            <h2>추천 게시글</h2>
            <span>Platinum 이상</span>
          </div>
          <ul v-if="recommendedPosts.length" class="space-y-2">
            <li v-for="post in recommendedPosts" :key="post.id">
              <button type="button" class="recommended-row" @click="goToDetail(post.id)">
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
          <div v-else class="py-12 text-center text-sm font-bold text-gray-400">
            아직 추천 게시글이 없습니다.
          </div>
        </section>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import AuthorBadge from '@/components/community/AuthorBadge.vue'
import CommunityPostEditor from '@/components/community/CommunityPostEditor.vue'
import PostTypeTabs from '@/components/community/PostTypeTabs.vue'
import { formatLearningTier, getTierBadgeClass } from '@/utils/userLevel'

const route = useRoute()
const router = useRouter()
const assetId = computed(() => route.params.assetId as string)
const assets = ref<any[]>([])
const asset = ref<any>(null)
const posts = ref<any[]>([])
const allPosts = ref<any[]>([])
const showEditor = ref(false)
const activeType = ref('')

const postCountByAsset = computed<Record<string, number>>(() => {
  return allPosts.value.reduce((counts, post) => {
    counts[post.asset_id] = (counts[post.asset_id] || 0) + 1
    return counts
  }, {} as Record<string, number>)
})

const sortPopular = (items: any[]) =>
  [...items].sort((a, b) => {
    const byLikes = (b.like_count || 0) - (a.like_count || 0)
    if (byLikes) return byLikes
    return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  })

const assetPopularPosts = computed(() => sortPopular(posts.value).slice(0, 5))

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

const fetchAssets = async () => {
  assets.value = (await api.get('/community/api/assets/')).data
}

const fetchAsset = async () => {
  asset.value = (await api.get(`/community/api/${assetId.value}/`)).data.asset
}

const fetchAssetPosts = async () => {
  posts.value = (await api.get('/community/api/posts/', {
    params: { asset_id: assetId.value, post_type: activeType.value || undefined },
  })).data
}

const fetchAllPosts = async () => {
  allPosts.value = (await api.get('/community/api/posts/')).data
}

const refreshBoard = async () => {
  await Promise.all([fetchAsset(), fetchAssetPosts(), fetchAllPosts()])
}

const handleCreated = async () => {
  showEditor.value = false
  await refreshBoard()
}

const goToBoard = (nextAssetId: string) => {
  router.push({ name: 'board', params: { assetId: nextAssetId } })
}

const goToDetail = (postId: number) => router.push({ name: 'post-detail', params: { assetId: assetId.value, postId } })

const toggleLike = async (post: any) => {
  try {
    const response = await api.post(`/community/api/posts/${post.id}/like/`)
    post.is_liked = response.data.is_liked
    post.like_count = response.data.like_count
    const allPost = allPosts.value.find((item) => item.id === post.id)
    if (allPost) {
      allPost.is_liked = response.data.is_liked
      allPost.like_count = response.data.like_count
    }
  } catch (error: any) {
    if (error.response?.status === 403) alert('로그인 후 좋아요를 누를 수 있습니다.')
    else console.error('Failed to toggle like', error)
  }
}

const formatRelative = (value: string) => {
  const diff = Date.now() - new Date(value).getTime()
  const minutes = Math.max(1, Math.floor(diff / 60000))
  if (minutes < 60) return `${minutes}분전`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}시간전`
  return new Date(value).toLocaleDateString('ko-KR', { month: '2-digit', day: '2-digit' })
}

const displayTitle = (title: string) => title.replace(/^\s*\[[^\]]+\]\s*/, '')


watch(assetId, async () => {
  showEditor.value = false
  activeType.value = ''
  await refreshBoard()
})

onMounted(async () => {
  await fetchAssets()
  await refreshBoard()
})
</script>

<style scoped>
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
.field-chip strong {
  color: #a78bfa;
  font-size: 0.75rem;
}
.field-chip:hover,
.field-chip.is-active {
  background: #7c3aed;
  color: #fff;
  border-color: #7c3aed;
}
.field-chip:hover strong,
.field-chip.is-active strong {
  color: #ede9fe;
}
.board-panel {
  border: 1px solid #e5e7eb;
  border-radius: 1rem;
  background: #fff;
  padding: 1rem;
}
.feed-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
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
.feed-post {
  border: 1px solid #e5e7eb;
  border-radius: 1.25rem;
  background: #fff;
}
.feed-post {
  padding: 1.25rem;
}
.feed-author {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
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
  margin-top: 1rem;
  text-align: left;
}
.feed-content h2 {
  margin-top: 0.8rem;
  color: #111827;
  font-size: 1.15rem;
  font-weight: 900;
  line-height: 1.45;
}
.feed-content p {
  display: -webkit-box;
  margin-top: 0.65rem;
  overflow: hidden;
  color: #4b5563;
  font-size: 0.95rem;
  font-weight: 700;
  line-height: 1.8;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 5;
  white-space: pre-wrap;
}
.feed-image {
  margin-top: 1rem;
  overflow: hidden;
  border: 1px solid #f3f4f6;
  border-radius: 1rem;
}
.feed-image img {
  width: 100%;
  max-height: 420px;
  object-fit: cover;
}
.feed-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-top: 1rem;
  padding-top: 0.85rem;
  border-top: 1px solid #f3f4f6;
}
.feed-action {
  color: #9ca3af;
  font-size: 0.9rem;
  font-weight: 900;
}
.feed-action.is-liked {
  color: #ef4444;
}
.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}
.panel-head h2 {
  margin: 0;
  color: #111827;
  font-size: 1rem;
  font-weight: 900;
}
.panel-head span {
  color: #a1a1aa;
  font-size: 0.78rem;
  font-weight: 800;
}
.panel-head + ul {
  margin-top: 0.75rem;
}
.compact-row {
  display: grid;
  grid-template-columns: 2.25rem minmax(0, 1fr) auto;
  align-items: center;
  gap: 0.5rem;
  width: 100%;
  min-height: 1.75rem;
  color: #111827;
  text-align: left;
}
.compact-count {
  color: #7c3aed;
  font-size: 0.82rem;
  font-weight: 900;
}
.compact-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 0.9rem;
  font-weight: 700;
}
.compact-time {
  color: #a1a1aa;
  font-size: 0.75rem;
  font-weight: 800;
}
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
  box-shadow: 0 6px 14px rgba(15, 23, 42, 0.12);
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
.recommended-meta span:first-child {
  color: #ef4444;
}
.tier-badge-platinum {
  background: linear-gradient(135deg, #f5fbff, #85d4e8 48%, #c7f0ea);
}
.tier-badge-diamond {
  background: linear-gradient(135deg, #e7f7ff, #9be7ff 38%, #d8c7ff 72%, #ffffff);
}
.post-row {
  display: grid;
  grid-template-columns: 4rem 2rem minmax(0, 1fr) 7rem 5rem;
  align-items: center;
  gap: 0.75rem;
  width: 100%;
  min-height: 2.8rem;
  padding: 0 1.25rem;
  text-align: left;
}
.post-row:hover {
  background: #fafafa;
}
.type-badge {
  display: inline-flex;
  justify-content: center;
  border: 1px solid #dbeafe;
  border-radius: 999px;
  color: #0284c7;
  font-size: 0.8rem;
  font-weight: 900;
}
.like-button {
  color: #7c3aed;
  font-size: 0.8rem;
  font-weight: 900;
  text-align: right;
}
.like-button.is-liked {
  color: #ef4444;
}
.post-title,
.author-name,
.post-time {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.post-title {
  color: #111827;
  font-size: 0.95rem;
  font-weight: 700;
}
.author-name,
.post-time {
  color: #9ca3af;
  font-size: 0.8rem;
  font-weight: 700;
}
@media (max-width: 768px) {
  .feed-layout {
    grid-template-columns: 1fr;
  }
  .popular-sidebar {
    position: static;
    order: -1;
  }
  .post-row {
    grid-template-columns: 3.75rem 1.75rem minmax(0, 1fr);
    padding: 0.65rem 1rem;
  }
  .author-name,
  .post-time {
    display: none;
  }
}
.dark .board-panel { background: #1e2536 !important; border-color: #29304a !important; }
.dark .field-chip { background: #1e2536 !important; border-color: #3d4566 !important; color: #c4b8ff !important; }
.dark .field-chip strong { color: #b8b2f5 !important; }
.dark .field-chip.is-active { background: #534AB7 !important; color: white !important; }
.dark .feed-post { background: #1e2536 !important; border-color: #29304a !important; }
.dark .feed-content h2 { color: #f0f4ff !important; }
.dark .feed-content p { color: #a0aec8 !important; }
.dark .feed-time { color: #6b7499 !important; }
.dark .sort-tabs { background: #1e2536 !important; }
.dark .sort-tab { color: #a0aec8 !important; }
.dark .sort-tab.is-active { background: #7F77DD !important; color: white !important; }
.dark .panel-head h2 { color: #f0f4ff !important; }
.dark .panel-head span { color: #8090b0 !important; }
.dark .feed-image { border-color: #29304a !important; }
.dark .feed-tag { color: #c4b8ff !important; }
.dark .popular-item { border-color: #29304a !important; }
.dark .popular-title { color: #f0f4ff !important; }
.dark .popular-meta { color: #8090b0 !important; }
/* 인기/추천 게시글 텍스트 */
.dark .compact-row { color: #e2e8f0 !important; }
.dark .compact-title { color: #e2e8f0 !important; }
.dark .compact-count { color: #a78bfa !important; }
.dark .compact-time { color: #6b7499 !important; }
.dark .recommended-row { color: #e2e8f0 !important; }
.dark .recommended-title { color: #e2e8f0 !important; }
.dark .recommended-tier { color: #f0f4ff !important; }
.dark .recommended-meta { color: #6b7499 !important; }
.dark .post-title { color: #e2e8f0 !important; }
.dark .post-row:hover { background: #1a2235 !important; }
</style>
