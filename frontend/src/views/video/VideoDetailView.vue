<template>
  <div class="max-w-5xl mx-auto space-y-8 py-6 animate-fade-in">
    <div class="flex items-center gap-3">
      <button @click="router.push({ name: 'buddy' })" class="flex items-center gap-1.5 text-sm font-bold text-gray-500 hover:text-primary transition-colors">
        <span>🏡</span> <span>마당으로 돌아가기</span>
      </button>
      <span class="text-gray-200">|</span>
      <button @click="router.back()" class="flex items-center gap-1.5 text-sm font-bold text-gray-500 hover:text-primary transition-colors">
        <span>←</span> <span>이전으로 돌아가기</span>
      </button>
    </div>

    <!-- 버디 보상 안내: 유튜브를 보면 먹이/장난감 적립 -->
    <transition name="reward-fade">
      <div v-if="rewardNotice" class="flex items-center gap-3 rounded-2xl border border-primary/20 bg-primary-light/60 px-5 py-4">
        <span class="text-2xl">🎁</span>
        <span class="font-black text-gray-800">{{ rewardNotice }}</span>
      </div>
    </transition>

    <div v-if="loading" class="py-40 text-center space-y-4">
      <div class="animate-spin text-5xl inline-block text-primary">🌀</div>
      <p class="text-xl font-black text-gray-300 italic">영상 정보를 가져오고 있어요...</p>
    </div>

    <div v-else-if="video" class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Video Player Column -->
      <div class="lg:col-span-2 space-y-6">
        <div class="toss-card !p-0 overflow-hidden shadow-2xl">
          <div class="aspect-video w-full">
            <iframe 
              :src="`https://www.youtube.com/embed/${video.id}`" 
              frameborder="0" 
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
              allowfullscreen
              class="w-full h-full"
            ></iframe>
          </div>
        </div>

        <div class="toss-card space-y-4">
          <h1 class="text-2xl font-black text-gray-900 leading-tight">{{ video.snippet.title }}</h1>
          <div class="flex items-center justify-between py-2 border-y border-gray-100">
            <div class="flex items-center space-x-3">
              <div class="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center font-black text-primary">
                {{ video.snippet.channelTitle.charAt(0) }}
              </div>
              <div class="flex flex-col">
                <span class="font-black text-gray-900">{{ video.snippet.channelTitle }}</span>
                <span class="text-xs font-bold text-gray-400">구독자 {{ formatCount(video.statistics?.subscriberCount) }}</span>
              </div>
            </div>
            <button 
              @click="toggleChannel"
              :class="isChannelSaved ? 'bg-gray-100 text-gray-500' : 'bg-secondary text-[#0C447C]'"
              class="px-5 py-2.5 rounded-xl font-black text-sm transition-all active:scale-95"
            >
              {{ isChannelSaved ? '채널 저장됨' : '채널 저장' }}
            </button>
          </div>
          <div class="bg-gray-50 p-6 rounded-2xl">
            <p class="text-[15px] font-medium text-gray-600 leading-relaxed whitespace-pre-wrap">
              {{ video.snippet.description }}
            </p>
          </div>
        </div>
      </div>

      <!-- Action Column -->
      <div class="space-y-6">
        <div class="toss-card space-y-6">
          <h3 class="text-xl font-black text-gray-900">똑디 코칭</h3>
          <p class="text-sm font-bold text-gray-500 leading-relaxed">
            이 영상의 내용을 잘 이해하셨나요? 나중에 다시 보려면 저장해보세요.
          </p>
          <button 
            @click="toggleVideo"
            :class="isVideoSaved ? 'bg-gray-100 text-gray-500 border-none' : 'toss-btn-primary w-full'"
            class="w-full py-4 rounded-2xl font-black transition-all"
          >
            {{ isVideoSaved ? '저장 취소' : '나중에 볼 영상 저장' }}
          </button>
        </div>

        <div class="toss-card !bg-secondary-light border-none p-8">
          <div class="text-4xl mb-4">💡</div>
          <h4 class="text-lg font-black text-[#0C447C] mb-2">알고 계셨나요?</h4>
          <p class="text-sm font-bold text-[#0C447C]/70 leading-relaxed">
            금융 영상을 시청하고 퀴즈를 풀면 더 많은 포인트를 얻을 수 있어요!
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import { getVideoDetail } from '@/api/youtube'
import { rememberDataCard } from '@/utils/recentDataCards'

const route = useRoute()
const router = useRouter()
const videoId = route.params.id as string
const video = ref<any>(null)
const loading = ref(true)

const savedVideos = ref<any[]>(JSON.parse(localStorage.getItem('savedVideos') || '[]'))
const savedChannels = ref<any[]>(JSON.parse(localStorage.getItem('savedChannels') || '[]'))

const isVideoSaved = computed(() => savedVideos.value.some(v => v.id === videoId))
const isChannelSaved = computed(() => video.value && savedChannels.value.some(c => c.id === video.value.snippet.channelId))

const fetchDetail = async () => {
  try {
    video.value = await getVideoDetail(videoId)
    rememberVideoCard()
  } catch (error) {
    console.error('Video detail fetch failed', error)
  } finally {
    loading.value = false
  }
}

const rememberVideoCard = () => {
  if (!video.value) return
  rememberDataCard({
    card_type: 'video',
    external_id: videoId,
    title: video.value.snippet.title,
    subtitle: video.value.snippet.channelTitle,
    url: `/video/${videoId}`,
    payload: {
      thumbnail: video.value.snippet.thumbnails?.high?.url,
      channelTitle: video.value.snippet.channelTitle,
    },
  })
}

const toggleVideo = () => {
  if (isVideoSaved.value) {
    savedVideos.value = savedVideos.value.filter(v => v.id !== videoId)
  } else {
    savedVideos.value.push({
      id: videoId,
      title: video.value.snippet.title,
      thumbnail: video.value.snippet.thumbnails.high.url,
      channelTitle: video.value.snippet.channelTitle
    })
    rememberVideoCard()
  }
  localStorage.setItem('savedVideos', JSON.stringify(savedVideos.value))
}

const toggleChannel = () => {
  const channelId = video.value.snippet.channelId
  if (isChannelSaved.value) {
    savedChannels.value = savedChannels.value.filter(c => c.id !== channelId)
  } else {
    savedChannels.value.push({
      id: channelId,
      title: video.value.snippet.channelTitle
    })
  }
  localStorage.setItem('savedChannels', JSON.stringify(savedChannels.value))
}

const formatCount = (count: string | undefined) => {
  if (!count) return '비공개'
  const num = parseInt(count)
  if (num >= 10000) return `${(num / 10000).toFixed(1)}만명`
  if (num >= 1000) return `${(num / 1000).toFixed(1)}천명`
  return `${num}명`
}

// 유튜브를 보면(영상 상세 진입 시) 버디 먹이·장난감 적립
const rewardNotice = ref('')
const claimBuddyReward = async () => {
  try {
    const { data } = await api.post('/buddy/api/reward/', { activity: 'youtube' })
    if (data.has_pet && (data.granted_food || data.granted_toys)) {
      rewardNotice.value =
        `금융 유튜브를 봐서 먹이 🍖+${data.granted_food}, 장난감 🎾+${data.granted_toys} 받았어요! ` +
        `(오늘 먹이 ${data.food_earned_today}/${data.daily_food_cap} · 장난감 ${data.toys_earned_today}/${data.daily_toy_cap})`
    }
  } catch {
    /* 펫이 없거나 적립 실패 시 조용히 무시 */
  }
}

onMounted(() => {
  fetchDetail()
  claimBuddyReward()
})
</script>
