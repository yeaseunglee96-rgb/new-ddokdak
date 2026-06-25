<template>
  <section class="rounded-3xl bg-gray-50 p-6">
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h3 class="text-lg font-black text-gray-900">{{ poll.question }}</h3>
        <p class="mt-1 text-xs font-bold text-gray-400">총 {{ poll.total_votes }}표</p>
      </div>
      <span v-if="poll.my_choice" class="rounded-full bg-primary/10 px-3 py-1 text-xs font-black text-primary">
        내 선택: {{ resultLabel(poll.my_choice) }}
      </span>
    </div>

    <div class="mt-6 space-y-4">
      <div v-for="result in orderedResults" :key="result.choice" class="space-y-2">
        <div class="flex items-center justify-between text-sm font-black">
          <span :class="result.choice === 'agree' ? 'text-blue-600' : 'text-red-500'">{{ result.label }}</span>
          <span class="text-gray-500">{{ result.percent }}% · {{ result.count }}표</span>
        </div>
        <div class="h-3 overflow-hidden rounded-full bg-white">
          <div
            class="h-full rounded-full transition-all duration-500"
            :class="result.choice === 'agree' ? 'bg-blue-500' : 'bg-red-400'"
            :style="{ width: `${result.percent}%` }"
          ></div>
        </div>
      </div>
    </div>

    <div class="mt-6 grid grid-cols-2 gap-3">
      <button
        v-for="result in orderedResults"
        :key="`button-${result.choice}`"
        type="button"
        class="rounded-2xl py-3 text-sm font-black transition-colors"
        :class="buttonClass(result.choice)"
        :disabled="poll.is_closed"
        @click="$emit('vote', result.choice)"
      >
        {{ result.label }}
      </button>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Result { choice: string; label: string; count: number; percent: number }
interface Poll { question: string; total_votes: number; is_closed: boolean; my_choice: string | null; results: Result[] }

const props = defineProps<{ poll: Poll }>()
defineEmits<{ vote: [choice: string] }>()

const orderedResults = computed(() => {
  const order = ['agree', 'disagree']
  return [...props.poll.results].sort((a, b) => order.indexOf(a.choice) - order.indexOf(b.choice))
})

const resultLabel = (choice: string) => props.poll.results.find((item) => item.choice === choice)?.label || choice

const buttonClass = (choice: string) => {
  if (props.poll.my_choice === choice) {
    return choice === 'agree' ? 'bg-blue-500 text-white' : 'bg-red-400 text-white'
  }
  return 'bg-white text-gray-500 hover:bg-gray-100 disabled:opacity-60'
}
</script>
