<template>
  <div class="max-w-4xl mx-auto space-y-8 py-6 animate-fade-in">
    <div class="space-y-2 flex justify-between items-end">
      <div>
        <h1 class="text-4xl font-black text-gray-900 tracking-tight">똑디 금융 영상 검색</h1>
        <p class="text-lg font-medium text-gray-500">배우고 싶은 금융 키워드를 검색해보세요.</p>
      </div>
      <div class="flex space-x-4">
        <button
          @click="router.push({ name: 'buddy' })"
          class="text-sm font-bold text-gray-500 hover:text-primary transition-colors flex items-center gap-1"
        >
          <span>🏡</span> 마당으로 돌아가기
        </button>
        <router-link to="/saved" class="text-sm font-bold text-gray-500 hover:text-primary transition-colors flex items-center gap-1">
          <span>📥</span> 나중에 볼 영상
        </router-link>
        <router-link to="/channels" class="text-sm font-bold text-gray-500 hover:text-primary transition-colors flex items-center gap-1">
          <span>📺</span> 관심 채널
        </router-link>
      </div>
    </div>

    <!-- Search Bar -->
    <div class="relative group">
      <input
        v-model="searchQuery"
        @keyup.enter="handleSearch"
        type="text"
        placeholder="예: 예적금 금리 비교, ETF 투자 기초"
        class="w-full h-18 pl-6 pr-20 rounded-3xl bg-gray-100 border-2 border-transparent focus:bg-white focus:border-primary focus:ring-4 focus:ring-primary/10 text-xl font-bold transition-all outline-none"
      >
      <button
        @click="handleSearch"
        class="absolute right-3 top-3 bottom-3 px-6 bg-primary text-white rounded-2xl font-black shadow-lg shadow-primary/20 hover:scale-105 active:scale-95 transition-all"
      >
        검색
      </button>
    </div>

    <div v-if="loading" class="py-20 text-center space-y-4">
      <div class="animate-spin text-5xl inline-block text-primary">🌀</div>
      <p class="text-xl font-black text-gray-300 italic">영상을 찾아보고 있어요...</p>
    </div>

    <div v-else-if="errorMessage" class="toss-card py-20 text-center">
      <p class="text-red-500 font-black">{{ errorMessage }}</p>
    </div>

    <template v-else-if="videos.length > 0">
      <p class="text-xs font-black uppercase tracking-[0.15em] text-primary">
        {{ isDefault ? '🎯 추천 금융 영상' : '🔍 검색 결과' }}
      </p>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div
          v-for="video in videos"
          :key="video.id.videoId"
          @click="goToDetail(video.id.videoId)"
          class="toss-card group cursor-pointer hover:scale-[1.02] transition-transform overflow-hidden !p-0"
        >
          <div class="aspect-video relative overflow-hidden">
            <img :src="video.snippet.thumbnails.high.url" class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500" />
            <div class="absolute inset-0 bg-black/20 group-hover:bg-black/0 transition-colors"></div>
          </div>
          <div class="p-6 space-y-2">
            <h3 class="text-lg font-black text-gray-900 line-clamp-2 leading-tight group-hover:text-primary transition-colors">
              {{ video.snippet.title }}
            </h3>
            <p class="text-sm font-bold text-gray-400">{{ video.snippet.channelTitle }}</p>
          </div>
        </div>
      </div>
    </template>

    <div v-else-if="searched" class="toss-card py-20 text-center">
      <p class="text-gray-400 font-black">검색 결과가 없습니다. 다른 키워드로 검색해보세요!</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { searchVideos } from '@/api/youtube'

const router = useRouter()
const route = useRoute()
const searchQuery = ref('')
const videos = ref<any[]>([])
const loading = ref(false)
const searched = ref(false)
const isDefault = ref(false)
const errorMessage = ref('')

const handleSearch = async () => {
  if (!searchQuery.value.trim()) return

  loading.value = true
  searched.value = true
  isDefault.value = false
  errorMessage.value = ''
  try {
    videos.value = await searchVideos(searchQuery.value)
  } catch (error) {
    console.error('YouTube search failed', error)
    videos.value = []
    errorMessage.value = 'YouTube API 요청에 실패했습니다. VITE_YOUTUBE_API_KEY 설정을 확인해주세요.'
  } finally {
    loading.value = false
  }
}

const loadDefaultVideos = async () => {
  loading.value = true
  try {
    videos.value = await searchVideos('한국 금융 재테크 기초', 4)
    isDefault.value = true
  } catch {
    videos.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (route.query.q) {
    searchQuery.value = route.query.q as string
    handleSearch()
  } else {
    loadDefaultVideos()
  }
})

const goToDetail = (videoId: string) => {
  router.push({ name: 'video-detail', params: { id: videoId } })
}
</script>
