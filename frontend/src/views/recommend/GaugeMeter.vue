<template>
  <div class="flex flex-col items-center gap-0.5">
    <svg viewBox="0 0 120 68" class="w-24 sm:w-28">
      <path d="M10,60 A50,50 0 0,1 110,60" fill="none" stroke="rgba(255,255,255,0.25)" stroke-width="10" stroke-linecap="round" />
      <path
        d="M10,60 A50,50 0 0,1 110,60" fill="none" :stroke="color" stroke-width="10" stroke-linecap="round"
        :stroke-dasharray="ARC_LENGTH"
        :stroke-dashoffset="ARC_LENGTH * (1 - pct / 100)"
        class="transition-all duration-700 ease-out"
      />
      <text x="60" y="56" text-anchor="middle" class="fill-white font-black" style="font-size: 22px;">
        {{ value !== null && value !== undefined ? value : '-' }}
      </text>
    </svg>
    <span class="text-[10px] font-bold uppercase tracking-widest text-white/80">{{ label }}</span>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ value: number | null; label: string; color?: string }>()

const ARC_LENGTH = Math.PI * 50 // 반지름 50인 반원의 둘레 ≈ 157.08
const pct = computed(() => Math.max(0, Math.min(100, props.value ?? 0)))
const color = computed(() => props.color || '#ffffff')
</script>
