<template>
  <div class="flex items-center gap-3">
    <div
      :class="avatarClass"
      :style="getTierRingStyle(author.knowledge_score)"
    >
      <img v-if="author.profile_image" :src="author.profile_image" class="h-full w-full object-cover" />
      <span v-else>{{ authorInitial }}</span>
    </div>
    <div>
      <p :class="nameClass">{{ author.nickname || author.username }}</p>
      <div class="mt-1 flex flex-wrap items-center gap-2">
        <span class="text-xs font-bold text-gray-400">{{ formatUserLevel(author.level) }}</span>
        <span class="community-tier-badge" :class="getTierBadgeClass(author.knowledge_score)">
          {{ formatLearningTier(author.knowledge_score) }}
        </span>
      </div>
      <p v-if="showMastery" class="mt-1 text-[11px] font-bold text-gray-300">
        {{ masteryLabel }} {{ Math.round((masterySnapshot ?? author.knowledge_score ?? 0) * 100) }}%
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { formatLearningTier, formatUserLevel, getTierBadgeClass, getTierRingStyle } from '@/utils/userLevel'

const props = withDefaults(defineProps<{
  author: any
  masterySnapshot?: number
  masteryLabel?: string
  size?: 'sm' | 'md' | 'lg'
  showMastery?: boolean
}>(), {
  masteryLabel: '지식 건강도',
  size: 'md',
  showMastery: true,
})

const authorInitial = computed(() => props.author?.nickname?.[0] || props.author?.username?.[0] || 'U')
const avatarClass = computed(() => {
  const sizes = {
    sm: 'h-11 w-11 border-[3px] leading-[36px] text-sm',
    md: 'h-12 w-12 border-[3px] leading-[42px]',
    lg: 'h-14 w-14 border-[4px] leading-[46px]',
  }
  return `${sizes[props.size]} overflow-hidden rounded-full bg-primary/10 text-center font-black text-primary shadow-sm`
})
const nameClass = computed(() => props.size === 'sm' ? 'text-sm font-black text-gray-800' : 'font-black text-gray-900')
</script>

<style scoped>
.community-tier-badge {
  display: inline-flex;
  align-items: center;
  min-height: 22px;
  padding: 4px 9px;
  border-radius: 999px;
  color: #111827;
  font-size: 11px;
  font-weight: 900;
  line-height: 1;
  box-shadow: 0 6px 14px rgba(15, 23, 42, 0.12);
}

.tier-badge-bronze {
  background: linear-gradient(135deg, #f7d3ad, #b87345);
}

.tier-badge-silver {
  background: linear-gradient(135deg, #f8fafc, #aeb8c6);
}

.tier-badge-gold {
  background: linear-gradient(135deg, #fff2a8, #f3b72f);
}

.tier-badge-platinum {
  background: linear-gradient(135deg, #f5fbff, #85d4e8 48%, #c7f0ea);
}

.tier-badge-diamond {
  background: linear-gradient(135deg, #e7f7ff, #9be7ff 38%, #d8c7ff 72%, #ffffff);
}
</style>
