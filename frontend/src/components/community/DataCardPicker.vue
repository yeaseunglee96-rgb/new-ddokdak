<template>
  <div class="rounded-2xl border border-dashed border-primary/30 p-5">
    <div class="flex items-center justify-between gap-3">
      <div>
        <p class="font-black text-gray-800">똑디 데이터 불러오기</p>
        <p class="text-xs font-bold text-gray-400">최근 조회한 뉴스, 영상, 상품, 종목, 처방 카드를 첨부합니다.</p>
      </div>
      <button type="button" class="toss-btn-secondary !px-4 !py-2.5 text-sm" @click="loadRecentCards">
        불러오기
      </button>
    </div>

    <div v-if="modelValue.length" class="mt-4 space-y-2">
      <div
        v-for="(card, index) in modelValue"
        :key="`${card.card_type}-${card.external_id}-${index}`"
        class="flex items-center justify-between rounded-xl bg-gray-50 px-4 py-3"
      >
        <div>
          <span class="text-xs font-black text-primary">{{ card.card_type }}</span>
          <p class="font-bold text-gray-700">{{ card.title }}</p>
          <p v-if="card.subtitle" class="text-xs font-bold text-gray-400">{{ card.subtitle }}</p>
        </div>
        <button type="button" class="text-sm font-black text-red-400" @click="removeCard(index)">삭제</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { getRecentDataCards, type RecentDataCard } from '@/utils/recentDataCards'

const props = defineProps<{ modelValue: RecentDataCard[] }>()
const emit = defineEmits<{ 'update:modelValue': [cards: RecentDataCard[]] }>()

const loadRecentCards = () => {
  try {
    const cards = getRecentDataCards()
    emit('update:modelValue', cards.slice(0, 5))
    if (!cards.length) alert('최근 조회한 똑디 데이터가 없습니다.')
  } catch {
    alert('저장된 최근 조회 데이터를 읽지 못했습니다.')
  }
}

const removeCard = (index: number) => {
  emit('update:modelValue', props.modelValue.filter((_, currentIndex) => currentIndex !== index))
}
</script>
