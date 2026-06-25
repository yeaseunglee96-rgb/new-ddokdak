<template>
  <div v-if="post" class="mx-auto max-w-3xl space-y-7">
    <article class="toss-card !p-8 sm:!p-10">
      <header class="flex items-start justify-between gap-4 border-b border-gray-100 pb-6">
        <div>
          <AuthorBadge
            :author="post.author"
            :mastery-snapshot="post.author_mastery_snapshot"
            mastery-label="작성 당시 지식 건강도"
            size="lg"
          />
          <p class="mt-2 text-xs font-bold text-gray-300">{{ formatDate(post.created_at) }}</p>
        </div>
        <div v-if="post.is_owner" class="flex gap-2">
          <button class="text-sm font-bold text-primary" @click="editing = !editing">수정</button>
          <button class="text-sm font-bold text-red-400" @click="removePost">삭제</button>
        </div>
      </header>

      <div v-if="editing" class="mt-7 space-y-5">
        <div class="write-editor">
          <div class="write-field write-field-title">
            <div class="write-label-row">
              <label class="write-label">제목</label>
              <span class="write-count">{{ editForm.title.length }}/200</span>
            </div>
            <input
              v-model.trim="editForm.title"
              class="write-title-input"
              maxlength="200"
              placeholder="제목을 입력하세요"
              required
            />
          </div>

          <div class="write-field">
            <div class="write-label-row">
              <label class="write-label">내용</label>
              <span class="write-count">{{ editForm.content.length }}자</span>
            </div>
            <textarea
              v-model.trim="editForm.content"
              class="write-content-input"
              placeholder="내용을 입력하세요"
              required
            />
          </div>
        </div>
        <div class="flex justify-end gap-3">
          <button type="button" class="rounded-2xl bg-gray-100 px-6 py-3 font-bold text-gray-500" @click="editing = false">취소</button>
          <button type="button" class="toss-btn-primary !px-8 !py-3" @click="updatePost">저장</button>
        </div>
      </div>
      <div v-else class="mt-7">
        <h1 class="text-3xl font-black text-gray-900">{{ post.title }}</h1>
        <div v-if="post.image" class="mt-7 overflow-hidden rounded-2xl border border-gray-100">
          <img :src="post.image" class="max-h-[520px] w-full object-cover" />
        </div>
        <div class="mt-7 whitespace-pre-wrap font-medium leading-8 text-gray-600">{{ post.content }}</div>
      </div>

      <button
        type="button"
        :class="['mt-7 inline-flex items-center rounded-2xl px-5 py-3 text-sm font-black transition-colors', post.is_liked ? 'bg-red-50 text-red-500' : 'bg-gray-100 text-gray-500 hover:bg-gray-200']"
        @click="toggleLike"
      >
        {{ post.is_liked ? '❤️' : '🤍' }} 좋아요 {{ post.like_count || 0 }}
      </button>

      <div class="mt-7 flex flex-wrap gap-2">
        <span v-for="code in post.diagnosis_codes" :key="code" class="rounded-full bg-primary/10 px-3 py-1.5 text-xs font-bold text-primary"># {{ code }}</span>
      </div>

      <div v-if="post.data_cards.length" class="mt-8 grid gap-3 sm:grid-cols-2">
        <a
          v-for="card in post.data_cards"
          :key="card.id"
          :href="card.url || undefined"
          target="_blank"
          class="rounded-2xl border border-primary/15 bg-primary/5 p-4"
        >
          <span class="text-xs font-black uppercase text-primary">{{ card.card_type }}</span>
          <p class="mt-1 font-black text-gray-800">{{ card.title }}</p>
          <p class="mt-1 text-xs font-bold text-gray-400">{{ card.subtitle }}</p>
        </a>
      </div>
      <PollChart v-if="post.poll" class="mt-8" :poll="post.poll" @vote="vote" />
    </article>

    <section class="toss-card !p-7">
      <h2 class="text-xl font-black text-gray-900">댓글 {{ post.comments.length }}</h2>
      <form class="mt-5 flex gap-2" @submit.prevent="createComment">
        <input v-model.trim="commentContent" class="toss-input flex-1" placeholder="근거와 배려를 담아 의견을 남겨주세요." required />
        <button class="toss-btn-primary !px-5 !py-3">등록</button>
      </form>
      <div class="mt-6 space-y-4">
        <div v-for="comment in post.comments" :key="comment.id" class="rounded-2xl bg-gray-50 p-5">
          <div class="flex justify-between gap-3">
            <AuthorBadge :author="comment.author" :mastery-snapshot="comment.author_mastery_snapshot" mastery-label="건강도" size="sm" />
            <div v-if="comment.is_owner" class="flex gap-2">
              <button class="text-xs font-black text-primary" @click="startCommentEdit(comment)">수정</button>
              <button class="text-xs font-black text-red-400" @click="removeComment(comment.id)">삭제</button>
            </div>
          </div>
          <div v-if="editingCommentId === comment.id" class="mt-3 flex gap-2">
            <input v-model="editingCommentContent" class="toss-input flex-1" />
            <button class="toss-btn-primary !px-4 !py-2" @click="updateComment(comment.id)">저장</button>
          </div>
          <p v-else class="mt-3 whitespace-pre-wrap font-medium text-gray-600">{{ comment.content }}</p>
        </div>
      </div>
    </section>
    <button class="w-full py-3 font-black text-gray-400" @click="goBack">목록으로</button>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import AuthorBadge from '@/components/community/AuthorBadge.vue'
import PollChart from '@/components/community/PollChart.vue'

const route = useRoute()
const router = useRouter()
const assetId = route.params.assetId as string
const postId = route.params.postId as string
const post = ref<any>(null)
const editing = ref(false)
const editForm = reactive({ title: '', content: '' })
const commentContent = ref('')
const editingCommentId = ref<number | null>(null)
const editingCommentContent = ref('')

const fetchPost = async () => {
  post.value = (await api.get(`/community/api/posts/${postId}/`)).data
  editForm.title = post.value.title
  editForm.content = post.value.content
}

const updatePost = async () => {
  post.value = (await api.patch(`/community/api/posts/${postId}/`, editForm)).data
  editing.value = false
}

const removePost = async () => {
  if (!confirm('게시글을 삭제할까요?')) return
  await api.delete(`/community/api/posts/${postId}/`)
  goBack()
}

const createComment = async () => {
  await api.post('/community/api/comments/', { post: Number(postId), content: commentContent.value })
  commentContent.value = ''
  await fetchPost()
}

const removeComment = async (id: number) => {
  if (!confirm('댓글을 삭제할까요?')) return
  await api.delete(`/community/api/comments/${id}/`)
  await fetchPost()
}

const startCommentEdit = (comment: any) => {
  editingCommentId.value = comment.id
  editingCommentContent.value = comment.content
}

const updateComment = async (id: number) => {
  await api.patch(`/community/api/comments/${id}/`, { content: editingCommentContent.value })
  editingCommentId.value = null
  editingCommentContent.value = ''
  await fetchPost()
}

const vote = async (choice: string) => {
  if (!post.value.poll) return
  post.value.poll = (await api.post(`/community/api/polls/${post.value.poll.id}/vote/`, { choice })).data
}

const toggleLike = async () => {
  try {
    const response = await api.post(`/community/api/posts/${postId}/like/`)
    post.value.is_liked = response.data.is_liked
    post.value.like_count = response.data.like_count
  } catch (error: any) {
    if (error.response?.status === 403) alert('로그인 후 좋아요를 누를 수 있습니다.')
    else console.error('Failed to toggle like', error)
  }
}

const formatDate = (value: string) => new Date(value).toLocaleString('ko-KR')
const goBack = () => router.push({ name: 'board', params: { assetId } })

onMounted(fetchPost)
</script>

<style scoped>
.write-editor {
  overflow: hidden;
  border: 1px solid #e5e7eb;
  border-radius: 1.25rem;
  background: #fff;
  box-shadow: 0 14px 36px rgba(15, 23, 42, 0.05);
}

.write-field {
  padding: 1.25rem;
}

.write-field-title {
  border-bottom: 1px solid #f3f4f6;
}

.write-label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.65rem;
}

.write-label {
  color: #374151;
  font-size: 0.86rem;
  font-weight: 900;
}

.write-count {
  color: #a1a1aa;
  font-size: 0.75rem;
  font-weight: 800;
}

.write-title-input,
.write-content-input {
  width: 100%;
  border: 0;
  outline: 0;
  background: transparent;
  color: #111827;
  font-weight: 800;
}

.write-title-input {
  min-height: 3rem;
  font-size: 1.35rem;
  line-height: 1.35;
}

.write-title-input::placeholder,
.write-content-input::placeholder {
  color: #c4c4c7;
}

.write-content-input {
  min-height: 15rem;
  resize: vertical;
  font-size: 0.98rem;
  font-weight: 700;
  line-height: 1.85;
}

.write-editor:focus-within {
  border-color: #c4b5fd;
  box-shadow: 0 0 0 4px rgba(124, 58, 237, 0.08), 0 14px 36px rgba(15, 23, 42, 0.06);
}
</style>
