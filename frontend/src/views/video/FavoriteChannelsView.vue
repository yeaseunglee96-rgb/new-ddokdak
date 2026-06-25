<template>
  <div class="max-w-4xl mx-auto space-y-8 py-6 animate-fade-in">
    <div class="space-y-2">
      <h1 class="text-4xl font-black text-gray-900 tracking-tight">내가 좋아하는 채널</h1>
      <p class="text-lg font-medium text-gray-500">믿고 보는 금융 전문가들을 관리하세요.</p>
    </div>

    <div v-if="savedChannels.length > 0" class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div 
        v-for="channel in savedChannels" 
        :key="channel.id"
        class="toss-card flex flex-col items-center text-center space-y-4 hover:scale-[1.05] transition-transform"
      >
        <div class="w-20 h-20 rounded-full bg-primary/10 flex items-center justify-center text-3xl font-black text-primary">
          {{ channel.title.charAt(0) }}
        </div>
        <div class="space-y-1">
          <h3 class="text-lg font-black text-gray-900 line-clamp-1">{{ channel.title }}</h3>
          <p class="text-xs font-bold text-gray-400">저장된 채널</p>
        </div>
        <button 
          @click="removeChannel(channel.id)"
          class="text-sm font-bold text-red-400 hover:text-red-600 transition-colors"
        >
          삭제하기
        </button>
      </div>
    </div>

    <div v-else class="toss-card py-40 text-center space-y-6">
      <div class="text-6xl">📺</div>
      <div class="space-y-2">
        <p class="text-xl font-black text-gray-900">등록된 채널 없음</p>
        <p class="text-gray-400 font-bold">좋아하는 금융 채널을 저장해보세요.</p>
      </div>
      <button @click="$router.push({ name: 'video-search' })" class="toss-btn-primary !px-10">채널 찾으러 가기</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const savedChannels = ref<any[]>(JSON.parse(localStorage.getItem('savedChannels') || '[]'))

const removeChannel = (id: string) => {
  savedChannels.value = savedChannels.value.filter(c => c.id !== id)
  localStorage.setItem('savedChannels', JSON.stringify(savedChannels.value))
}
</script>
