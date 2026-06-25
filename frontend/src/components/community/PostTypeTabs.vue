<template>
  <div class="flex flex-wrap gap-2">
    <button
      v-for="type in postTypes"
      :key="type.value"
      type="button"
      class="rounded-full px-4 py-2 text-sm font-black transition-colors"
      :class="modelValue === type.value ? 'bg-primary text-white' : 'bg-gray-100 text-gray-500 hover:bg-gray-200'"
      @click="$emit('update:modelValue', type.value)"
    >
      {{ type.label }}
    </button>
  </div>
</template>

<script setup lang="ts">
defineProps<{ modelValue: string }>()
defineEmits<{ 'update:modelValue': [value: string] }>()

const postTypes = [
  { value: '', label: '전체' },
  { value: 'discussion', label: '지식 공유' },
  { value: 'journal', label: '투자 경험' },
  { value: 'poll', label: '투표' },
]
</script>
