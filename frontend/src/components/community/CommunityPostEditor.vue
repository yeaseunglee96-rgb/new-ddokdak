<template>
  <form class="toss-card !p-7 space-y-5" @submit.prevent="submit">
    <div class="flex flex-wrap gap-2">
      <button
        v-for="type in postTypes"
        :key="type.value"
        type="button"
        class="rounded-xl px-4 py-2 text-sm font-black"
        :class="form.post_type === type.value ? 'bg-primary text-white' : 'bg-gray-100 text-gray-500'"
        @click="selectType(type.value)"
      >
        {{ type.label }}
      </button>
    </div>

    <div class="rounded-2xl bg-primary/5 p-5">
      <p class="text-sm font-black text-primary">{{ communityGuide.title }}</p>
      <p class="mt-1 text-sm font-bold text-gray-500">{{ activeGuideText }}</p>
    </div>

    <div class="write-editor">
      <div class="write-field write-field-title">
        <div class="write-label-row">
          <label class="write-label">제목</label>
          <span class="write-count">{{ form.title.length }}/200</span>
        </div>
        <input
          v-model.trim="form.title"
          class="write-title-input"
          maxlength="200"
          placeholder="제목을 입력하세요"
          required
        />
      </div>

      <div class="write-field">
        <div class="write-label-row">
          <label class="write-label">내용</label>
          <span class="write-count">{{ form.content.length }}자</span>
        </div>
        <textarea
          v-model.trim="form.content"
          class="write-content-input"
          :placeholder="contentPlaceholder"
          required
        />
      </div>
    </div>

    <div v-if="form.post_type === 'poll'" class="poll-editor">
      <div class="write-label-row">
        <label class="write-label text-violet-700">투표 질문</label>
        <span class="write-count">{{ form.poll_question.length }}/120</span>
      </div>
      <input
        v-model.trim="form.poll_question"
        class="poll-question-input"
        maxlength="120"
        placeholder="이 주제에 대해 어떻게 볼까요?"
        required
      />
      <p class="poll-help">찬성, 반대 선택지가 자동 생성됩니다. 지식 건강도 60% 이상부터 생성할 수 있습니다.</p>
    </div>

    <div class="rounded-2xl border border-gray-100 dark:border-gray-700 dark:bg-[#1e2536] p-5">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p class="font-black text-gray-800 dark:text-gray-100">이미지 첨부</p>
          <p class="text-xs font-bold text-gray-400">학습 자료, 차트, 상품 비교 화면 등을 1장 첨부할 수 있습니다.</p>
        </div>
        <label class="cursor-pointer rounded-2xl bg-gray-100 dark:bg-gray-700 dark:text-gray-300 px-5 py-3 text-sm font-black text-gray-500 hover:bg-gray-200 dark:hover:bg-gray-600">
          이미지 선택
          <input type="file" accept="image/*" class="hidden" @change="handleImageChange" />
        </label>
      </div>
      <div v-if="imagePreview" class="mt-4 overflow-hidden rounded-2xl border border-gray-100 dark:border-gray-700">
        <img :src="imagePreview" class="max-h-72 w-full object-cover" />
        <button type="button" class="w-full bg-gray-50 dark:bg-gray-800 py-3 text-sm font-black text-red-400" @click="clearImage">이미지 제거</button>
      </div>
    </div>

    <div>
      <p class="mb-2 text-sm font-black text-gray-700 dark:text-gray-300">진단 코드 / 지식 태그</p>
      <div class="flex max-h-32 flex-wrap gap-2 overflow-y-auto">
        <button
          v-for="tag in tags"
          :key="tag.id"
          type="button"
          class="rounded-full border px-3 py-1.5 text-xs font-bold"
          :class="form.knowledge_tag_ids.includes(tag.id) ? 'border-primary bg-primary/10 text-primary' : 'border-gray-200 text-gray-400'"
          @click="toggleTag(tag)"
        >
          {{ tag.category }} · {{ tag.name }}
        </button>
      </div>
    </div>

    <DataCardPicker v-model="form.data_cards" />

    <div class="flex justify-end gap-3">
      <button type="button" class="rounded-2xl bg-gray-100 px-6 py-3 font-bold text-gray-500" @click="$emit('cancel')">취소</button>
      <button class="toss-btn-primary !px-8 !py-3" :disabled="submitting">{{ submitting ? '등록 중...' : '등록하기' }}</button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import api from '@/api'
import DataCardPicker from '@/components/community/DataCardPicker.vue'
import type { RecentDataCard } from '@/utils/recentDataCards'

interface Tag { id: number; code: string; name: string; category: string }

const props = defineProps<{ assetId: string }>()
const emit = defineEmits<{ created: []; cancel: [] }>()
const tags = ref<Tag[]>([])
const submitting = ref(false)
const imageFile = ref<File | null>(null)
const imagePreview = ref('')
const postTypes = [
  { value: 'discussion', label: '지식 공유' },
  { value: 'journal', label: '투자 경험' },
  { value: 'poll', label: '투표' },
]

const form = reactive({
  asset_id: props.assetId,
  post_type: 'discussion',
  title: '',
  content: '',
  poll_question: '',
  knowledge_tag_ids: [] as number[],
  diagnosis_codes: [] as string[],
  data_cards: [] as RecentDataCard[],
})

const communityGuides: Record<string, { title: string; description: string; discussionPrompt: string; journalTemplate: string; pollPrompt: string }> = {
  'finance-general': {
    title: '일반 금융 글쓰기',
    description: '생활 금융, 경제 뉴스, 소비와 저축 습관을 쉽게 풀어 공유해보세요.',
    discussionPrompt: '금융 생활에서 배운 개념이나 뉴스 해석을 공유해주세요.',
    journalTemplate: '생활 금융에서 실천한 학습 경험을 기록해주세요.',
    pollPrompt: '금융 의사결정에 대한 의견을 물어보세요.',
  },
  securities: {
    title: '증권 글쓰기',
    description: '주식, ETF, 공시, 시장 지표에 대한 근거 중심 의견을 남겨보세요.',
    discussionPrompt: '종목이나 ETF 판단에 도움이 된 증권 지식을 공유해주세요.',
    journalTemplate: '학습 후 실제 종목/ETF를 어떻게 살펴봤는지 기록해주세요.',
    pollPrompt: '특정 종목이나 ETF에 대한 찬성/반대 의견을 물어보세요.',
  },
  bonds: {
    title: '채권 글쓰기',
    description: '금리, 국채, 회사채, 듀레이션 같은 채권 개념을 중심으로 작성해보세요.',
    discussionPrompt: '채권 가격과 금리 변화에 대한 이해를 공유해주세요.',
    journalTemplate: '채권 학습 후 국채 ETF나 안정형 상품을 검토한 경험을 기록해주세요.',
    pollPrompt: '금리 상황에서 채권을 어떻게 볼지 투표로 물어보세요.',
  },
  'deposit-saving': {
    title: '예금/적금 글쓰기',
    description: '상품 비교, 우대금리, 만기 전략, 저축 계획을 정리해보세요.',
    discussionPrompt: '예금/적금 상품 선택 기준이나 비교 포인트를 공유해주세요.',
    journalTemplate: '저축 목표와 선택한 상품 조건, 느낀 점을 기록해주세요.',
    pollPrompt: '특정 상품이나 가입 전략에 대한 의견을 투표로 받아보세요.',
  },
  insurance: {
    title: '보험 글쓰기',
    description: '보장 범위, 보험료, 약관, 위험 관리 관점에서 작성해보세요.',
    discussionPrompt: '보험 약관이나 보장 구조에서 배운 점을 공유해주세요.',
    journalTemplate: '보험 학습 후 본인의 보장 상태를 점검한 경험을 기록해주세요.',
    pollPrompt: '보험 가입, 유지, 조정 판단에 대한 의견을 물어보세요.',
  },
  'real-estate': {
    title: '부동산 글쓰기',
    description: '주거, 전월세, 대출, 금리, 시장 흐름을 금융 관점으로 다뤄보세요.',
    discussionPrompt: '부동산 금융과 대출, 금리 흐름에 대한 생각을 공유해주세요.',
    journalTemplate: '부동산 학습 후 주거 계획이나 대출 조건을 점검한 경험을 기록해주세요.',
    pollPrompt: '부동산 관련 선택지에 대한 의견을 물어보세요.',
  },
}

const communityGuide = computed(() => communityGuides[props.assetId] || communityGuides['finance-general'])

const activeGuideText = computed(() => {
  const guide = communityGuide.value
  if (form.post_type === 'journal') return guide.journalTemplate
  if (form.post_type === 'poll') return guide.pollPrompt
  return guide.discussionPrompt
})

const contentPlaceholder = computed(() => {
  const guide = communityGuide.value
  if (form.post_type === 'journal') {
    return `${guide.journalTemplate}\n\n오늘 배운 개념:\n\n실행한 투자 처방:\n\n느낀 점:\n\n다음 학습 목표:\n`
  }
  if (form.post_type === 'poll') {
    return `${guide.pollPrompt}\n\n판단 근거:\n\n참고한 데이터:\n`
  }
  return `${guide.discussionPrompt}\n\n핵심 요약:\n\n근거:\n\n함께 이야기하고 싶은 점:\n`
})

const selectType = (type: string) => {
  form.post_type = type
  form.poll_question = ''
}

const toggleTag = (tag: Tag) => {
  const index = form.knowledge_tag_ids.indexOf(tag.id)
  if (index >= 0) {
    form.knowledge_tag_ids.splice(index, 1)
    form.diagnosis_codes = form.diagnosis_codes.filter((code) => code !== tag.code)
  } else {
    form.knowledge_tag_ids.push(tag.id)
    form.diagnosis_codes.push(tag.code)
  }
}

const handleImageChange = (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  imageFile.value = file
  imagePreview.value = URL.createObjectURL(file)
}

const clearImage = () => {
  if (imagePreview.value) URL.revokeObjectURL(imagePreview.value)
  imageFile.value = null
  imagePreview.value = ''
}

const submit = async () => {
  submitting.value = true
  try {
    const payload = new FormData()
    payload.append('asset_id', form.asset_id)
    payload.append('post_type', form.post_type)
    payload.append('title', form.title)
    payload.append('content', form.content)
    payload.append('poll_question', form.poll_question)
    payload.append('knowledge_tag_ids', JSON.stringify(form.knowledge_tag_ids))
    payload.append('diagnosis_codes', JSON.stringify(form.diagnosis_codes))
    payload.append('data_cards', JSON.stringify(form.data_cards))
    if (imageFile.value) payload.append('image', imageFile.value)

    await api.post('/community/api/posts/', payload, { headers: { 'Content-Type': 'multipart/form-data' } })
    emit('created')
  } catch (error: any) {
    const detail = error.response?.data?.detail || error.response?.data?.post_type || '게시글 등록에 실패했습니다.'
    alert(Array.isArray(detail) ? detail[0] : detail)
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  try {
    tags.value = (await api.get('/community/api/posts/diagnosis-tags/')).data
  } catch {
    tags.value = []
  }
})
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
.write-content-input,
.poll-question-input {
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
.write-content-input::placeholder,
.poll-question-input::placeholder {
  color: #a1a1aa;
  font-weight: 800;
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

.poll-editor {
  border: 1px solid #e9d5ff;
  border-radius: 1.25rem;
  background: #faf7ff;
  padding: 1.25rem;
  box-shadow: 0 12px 30px rgba(124, 58, 237, 0.05);
}

.poll-question-input {
  min-height: 3rem;
  border-bottom: 1px solid #e9d5ff;
  color: #111827;
  font-size: 1.05rem;
  line-height: 1.45;
}

.poll-editor:focus-within {
  border-color: #c4b5fd;
  box-shadow: 0 0 0 4px rgba(124, 58, 237, 0.08), 0 12px 30px rgba(124, 58, 237, 0.06);
}

.poll-help {
  margin-top: 0.8rem;
  color: #8b5cf6;
  font-size: 0.78rem;
  font-weight: 800;
  line-height: 1.5;
}

/* ── Dark mode ── */
.dark .write-editor {
  background: #1e2536 !important;
  border-color: #29304a !important;
  box-shadow: 0 14px 36px rgba(0,0,0,0.3);
}
.dark .write-field-title {
  border-bottom-color: #29304a !important;
}
.dark .write-label {
  color: #a0aec8 !important;
}
.dark .write-count {
  color: #5a6888 !important;
}
.dark .write-title-input,
.dark .write-content-input,
.dark .poll-question-input {
  color: #f0f4ff !important;
  background: transparent !important;
}
.dark .write-title-input::placeholder,
.dark .write-content-input::placeholder,
.dark .poll-question-input::placeholder {
  color: #5a6888 !important;
}
.dark .write-editor:focus-within {
  border-color: #7F77DD !important;
  box-shadow: 0 0 0 3px rgba(127,119,221,0.2), 0 14px 36px rgba(0,0,0,0.3) !important;
}
.dark .poll-editor {
  background: rgba(127,119,221,0.08) !important;
  border-color: rgba(127,119,221,0.3) !important;
}
.dark .poll-question-input {
  border-bottom-color: rgba(127,119,221,0.3) !important;
}
.dark .poll-help {
  color: #c4b8ff !important;
}
</style>
