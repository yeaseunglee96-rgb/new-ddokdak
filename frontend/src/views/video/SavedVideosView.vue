<template>
  <div class="max-w-4xl mx-auto space-y-8 py-6 animate-fade-in">
    <div class="space-y-2">
      <h1 class="text-4xl font-black text-gray-900 tracking-tight">나중에 볼 영상</h1>
      <p class="text-lg font-medium text-gray-500">저장해둔 금융 지식들을 확인해보세요.</p>
    </div>

    <div v-if="savedVideos.length > 0" class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div 
        v-for="video in savedVideos" 
        :key="video.id"
        class="toss-card group overflow-hidden !p-0"
      >
        <div class="aspect-video relative overflow-hidden cursor-pointer" @click="goToDetail(video.id)">
          <img :src="video.thumbnail" class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500" />
          <div class="absolute inset-0 bg-black/20 group-hover:bg-black/0 transition-colors"></div>
        </div>
        <div class="p-6 space-y-4">
          <div class="space-y-1">
            <h3 @click="goToDetail(video.id)" class="text-lg font-black text-gray-900 line-clamp-2 leading-tight cursor-pointer hover:text-primary transition-colors">
              {{ video.title }}
            </h3>
            <p class="text-sm font-bold text-gray-400">{{ video.channelTitle }}</p>
          </div>
          <button 
            @click="removeVideo(video.id)"
            class="w-full py-3 bg-gray-50 text-gray-400 font-bold rounded-xl hover:bg-red-50 hover:text-red-500 transition-colors"
          >
            목록에서 삭제
          </button>
        </div>
      </div>
    </div>

    <div v-else class="toss-card py-40 text-center space-y-6">
      <div class="text-6xl">📥</div>
      <div class="space-y-2">
        <p class="text-xl font-black text-gray-900">등록된 비디오 없음</p>
        <p class="text-gray-400 font-bold">도움이 되는 금융 영상들을 저장해보세요.</p>
      </div>
      <button @click="$router.push({ name: 'video-search' })" class="toss-btn-primary !px-10">영상 검색하러 가기</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const savedVideos = ref<any[]>(JSON.parse(localStorage.getItem('savedVideos') || '[]'))

const removeVideo = (id: string) => {
  savedVideos.value = savedVideos.value.filter(v => v.id !== id)
  localStorage.setItem('savedVideos', JSON.stringify(savedVideos.value))
}

const goToDetail = (id: string) => {
  router.push({ name: 'video-detail', params: { id } })
}
</script>
