<template>
  <div class="max-w-4xl mx-auto space-y-10 py-6">
    <div v-if="loading && !pet" class="py-40 text-center">
      <div class="animate-spin text-4xl mb-4 text-primary">🌀</div>
      <p class="text-gray-400 font-bold text-lg">나의 금융 메이트를 불러오는 중...</p>
    </div>

    <!-- 1. 입양 전 화면 -->
    <div v-else-if="!pet" class="toss-card text-center py-28 space-y-10 bg-white shadow-2xl">
      <div class="text-[120px] animate-bounce">🐕</div>
      <div class="space-y-4">
        <h2 class="text-4xl font-black text-gray-900 tracking-tight">나만의 금융 메이트를 입양하세요</h2>
        <p class="text-gray-500 font-medium text-xl leading-relaxed">
          퀴즈로 모은 <strong class="text-primary">100 포인트</strong>로 친구를 맞이할 수 있습니다.
        </p>
      </div>
      <button @click="handleAdopt" class="toss-btn-primary w-full max-w-xs h-16 text-xl font-black shadow-xl" :disabled="authStore.user?.points < 100">
        100P로 바로 입양하기
      </button>
    </div>

    <!-- 2. 입양 후 메인 화면 -->
    <div v-else class="space-y-8 animate-fade-in">
      <!-- 펫 마당 (Pure Grass Field) -->
      <div
        id="pet-yard"
        class="relative w-full bg-[#94d352] rounded-[2rem] md:rounded-[3rem] shadow-inner overflow-hidden bg-center bg-no-repeat"
        :style="yardBackgroundStyle"
      >
        
        <!-- 캐릭터 (이름/집 없이 강아지만 띄움) -->
        <div 
          id="moving-pet"
          class="absolute cursor-pointer transition-all duration-[2.5s] ease-linear flex flex-col items-center justify-end z-20"
          :style="petPositionStyle"
          @click="handlePetClick"
        >
          <!-- Individual Image (Using cut_ files) -->
          <img 
            :src="currentImageUrl" 
            alt="Pet"
            class="w-[120px] object-contain pointer-events-none transition-transform duration-300"
            :style="{ transform: `scaleX(${isFacingLeft ? -1 : 1})` }"
            :class="[animationClass]"
          />
          
          <!-- Accessory -->
          <div v-if="pet.equipped_icon && !hasOutfitImage" class="absolute top-2 right-4 text-5xl drop-shadow-lg z-30 pointer-events-none">
            {{ pet.equipped_icon }}
          </div>

          <!-- Heart Effect -->
          <transition-group name="heart-pop">
            <div v-for="h in hearts" :key="h.id" class="heart absolute text-4xl pointer-events-none z-50" :style="h.style">❤️</div>
          </transition-group>
        </div>

        <!-- HUD -->
        <div class="absolute top-8 left-8 bg-white/90 backdrop-blur-md px-6 py-4 rounded-[2rem] shadow-xl border border-white/50 flex items-center space-x-4">
          <div class="text-3xl">🐾</div>
          <div class="space-y-1">
            <div class="flex items-center space-x-2">
              <span class="text-2xl font-black text-gray-900 leading-none">Lv.{{ pet.level }}</span>
              <span class="text-xs font-black text-primary bg-primary-light px-2 py-0.5 rounded uppercase">Growth</span>
            </div>
            <div class="w-48 h-2.5 bg-gray-200/50 rounded-full overflow-hidden">
              <div class="h-full bg-primary transition-all duration-1000" :style="{ width: (pet.exp / (pet.level * 100)) * 100 + '%' }"></div>
            </div>
            <!-- 보유 먹이/장난감 개수 (레벨과 함께 표시) -->
            <div class="flex items-center gap-3 pt-1">
              <span class="flex items-center gap-1 text-sm font-black text-gray-700"><span class="text-base">🍖</span>{{ pet.food_count ?? 0 }}</span>
              <span class="flex items-center gap-1 text-sm font-black text-gray-700"><span class="text-base">🎾</span>{{ pet.toys_count ?? 0 }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 적립 안내 배너 (클릭 시 팝업 다시 보기) -->
      <button
        @click="showRewardGuide = true"
        class="w-full flex items-center justify-between gap-3 bg-primary-light/60 hover:bg-primary-light text-left rounded-2xl px-5 py-4 transition-colors"
      >
        <span class="flex items-center gap-3 font-black text-gray-800">
          <span class="text-2xl">🎁</span>
          <span>📰 금융 뉴스 읽기 · ▶️ 금융 유튜브 보기로 <span class="text-primary">먹이 🍖 와 장난감 🎾</span> 를 받아요!</span>
        </span>
        <span class="text-primary font-black shrink-0">안내 보기 →</span>
      </button>

      <!-- 인터랙션 그리드 -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <button v-for="btn in interactBtns" :key="btn.label" @click="btn.click" 
          :class="['toss-card flex flex-col items-center justify-center p-6 space-y-3 hover:scale-105 active:scale-95 transition-all', btn.disabled ? 'opacity-50 grayscale cursor-not-allowed' : 'cursor-pointer group']">
          <div class="text-4xl group-hover:rotate-12 transition-transform">{{ btn.icon }}</div>
          <span class="font-black text-gray-800">{{ btn.label }}</span>
        </button>
      </div>

      <router-link to="/buddy/shop" class="toss-card !bg-gray-900 flex items-center justify-between p-8 group hover:brightness-125">
        <div class="flex items-center space-x-6 text-white">
          <div class="text-5xl group-hover:scale-110 transition-transform">🛍️</div>
          <div class="text-left"><h3 class="text-2xl font-black mb-1">상점</h3><p class="text-gray-400 font-bold text-sm">옷과 배경 꾸미기</p></div>
        </div>
        <div class="text-white/50 text-4xl font-black">→</div>
      </router-link>
    </div>

    <!-- 먹이/장난감 적립 안내 팝업 -->
    <transition name="modal">
      <div v-if="showRewardGuide" class="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-gray-900/70 backdrop-blur-md" @click="closeRewardGuide">
        <div class="bg-white w-full max-w-md rounded-[2.5rem] p-8 shadow-2xl space-y-6 animate-modal-in" @click.stop>
          <div class="text-center space-y-2">
            <div class="text-6xl">🎁</div>
            <h3 class="text-2xl font-black text-gray-900">먹이 &amp; 장난감 받는 법</h3>
          </div>
          <div class="space-y-3">
            <div class="flex items-start gap-3 bg-gray-50 rounded-2xl p-4">
              <span class="text-3xl">📰</span>
              <p class="text-[15px] font-bold text-gray-700 leading-relaxed">
                <span class="text-primary font-black">금융 뉴스</span>를 읽으면 먹이 🍖 와 장난감 🎾 을 받아요.
              </p>
            </div>
            <div class="flex items-start gap-3 bg-gray-50 rounded-2xl p-4">
              <span class="text-3xl">▶️</span>
              <p class="text-[15px] font-bold text-gray-700 leading-relaxed">
                <span class="text-primary font-black">금융 유튜브</span>를 보면 먹이 🍖 와 장난감 🎾 을 받아요.
              </p>
            </div>
            <p class="text-[13px] font-bold text-gray-400 text-center leading-relaxed">
              모은 먹이로는 <b class="text-gray-600">밥 주기</b>, 장난감으로는 <b class="text-gray-600">놀아주기</b>를 할 수 있어요.<br />
              (하루에 먹이·장난감 각각 최대 5개까지 받을 수 있어요 멍!)
            </p>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <button @click="router.push({ name: 'buddy-news' })" class="py-3.5 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-2xl font-black transition-colors">📰 뉴스 읽기</button>
            <button @click="router.push({ name: 'video-search' })" class="py-3.5 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-2xl font-black transition-colors">▶️ 유튜브 보기</button>
          </div>
          <button @click="closeRewardGuide" class="toss-btn-primary w-full py-4 text-lg font-black shadow-xl">알겠다 멍!</button>
        </div>
      </div>
    </transition>

    <!-- 대화 모달 -->
    <transition name="modal">
      <div v-if="talkResult" class="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-gray-900/70 backdrop-blur-md" @click="talkResult = null">
        <div class="bg-white w-full max-w-xl rounded-[3rem] p-8 shadow-2xl space-y-6 animate-modal-in flex flex-col max-h-[85vh] overflow-hidden" @click.stop>
          <div class="flex justify-between items-center border-b pb-4 flex-shrink-0">
            <h3 class="text-2xl font-black text-primary">{{ talkResult.title }}</h3>
            <button @click="talkResult = null" class="w-10 h-10 rounded-full bg-gray-50 flex items-center justify-center text-gray-400 hover:bg-gray-100 transition-colors text-xl">✕</button>
          </div>
          <div class="overflow-y-auto pr-2 custom-scrollbar flex-1">
            <div class="text-[17px] font-bold text-gray-700 leading-relaxed bg-gray-50 p-8 rounded-[2rem] border-l-[10px] border-primary whitespace-pre-wrap shadow-inner">
              {{ talkResult.response }}
            </div>
          </div>
          <div class="flex-shrink-0">
            <button @click="talkResult = null" class="toss-btn-primary w-full py-5 text-xl font-black shadow-xl">확인했다 멍!</button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const router = useRouter()
const pet = ref<any>(null)
const talkResult = ref<any>(null)
const loading = ref(true)
const showRewardGuide = ref(false)

// 애니메이션 및 위치 상태
const petX = ref(200)
const petY = ref(250)
const petState = ref('idle') // idle, happy, eating, sitting, walking
const animFrame = ref(1)
const isFacingLeft = ref(false)
const hearts = ref<any[]>([])
let heartId = 0
let isBusy = false

// 이미지 경로 (cut_ 파일들)
const outfitImageMap: Record<string, { basic: string; happy: string[] }> = {
  bow: {
    basic: 'cut_bow_basic.png',
    happy: ['cut_bow_happy01.png', 'cut_bow_happy02.png', 'cut_bow_happy03.png'],
  },
  jacket: {
    basic: 'cut_jacket_basic.png',
    happy: ['cut_jacket_happy01.png', 'cut_jacket_happy02.png', 'cut_jacket_happy03.png'],
  },
}

const equippedOutfit = computed(() =>
  pet.value?.equipped_item ? outfitImageMap[pet.value.equipped_item] : null,
)
const hasOutfitImage = computed(() => Boolean(equippedOutfit.value))

const currentImageUrl = computed(() => {
  const base = '/static/buddy/image/'
  const outfit = equippedOutfit.value

  if (outfit) {
    if (petState.value === 'happy') {
      const frameIndex = Math.max(0, Math.min(animFrame.value - 1, outfit.happy.length - 1))
      return `${base}${outfit.happy[frameIndex]}`
    }

    if (petState.value !== 'eating') {
      return `${base}${outfit.basic}`
    }
  }

  // 1번 프레임이 누락된 경우를 대비해 2번부터 시작하거나 대체 로직 적용
  if (petState.value === 'happy') {
    return `${base}cut_happy${animFrame.value === 1 ? 2 : animFrame.value}.png`
  }
  if (petState.value === 'eating') {
    return `${base}cut_eating${animFrame.value === 1 ? 2 : animFrame.value}.png`
  }
  return `${base}cut_basic.png`
})

const petPositionStyle = computed(() => ({ left: `${petX.value}px`, top: `${petY.value}px` }))
const toStaticImageUrl = (imagePath?: string) => {
  if (!imagePath) return '/static/buddy/image/BUDDY_background_01.png'
  if (imagePath.startsWith('/static/') || imagePath.startsWith('http')) return imagePath
  if (imagePath.startsWith('static/')) return `/${imagePath}`
  return `/static/${imagePath.replace(/^\/+/, '')}`
}
const yardBackgroundStyle = computed(() => ({
  aspectRatio: '2742 / 1536',
  backgroundImage: `url('${toStaticImageUrl(pet.value?.equipped_background_image)}')`,
  backgroundSize: '100% 100%',
}))
const animationClass = computed(() => {
  if (petState.value === 'walking') return 'walking-anim'
  if (petState.value === 'happy') return 'joy-anim'
  return ''
})

const interactBtns = computed(() => [
  { icon: '🍖', label: `먹이 주기 (${pet.value?.food_count ?? 0})`, click: () => handleInteract('feed'), disabled: isBusy || (pet.value?.food_count ?? 0) <= 0 },
  { icon: '🎾', label: `놀아주기 (${pet.value?.toys_count ?? 0})`, click: () => handleInteract('play'), disabled: isBusy || (pet.value?.toys_count ?? 0) <= 0 },
  { icon: '📰', label: '금융 뉴스', click: () => router.push({ name: 'buddy-news' }), disabled: isBusy },
  { icon: '▶️', label: '금융 유튜브', click: () => router.push({ name: 'video-search' }), disabled: isBusy },
])

const closeRewardGuide = () => {
  showRewardGuide.value = false
  localStorage.setItem('buddyRewardGuideSeen', '1')
}

const fetchStatus = async () => {
  try {
    const response = await api.get('/buddy/api/status/')
    if (response.data.has_pet) pet.value = response.data
  } catch (error) { console.error(error) } finally { loading.value = false }
}

const handleAdopt = async () => {
  try {
    const response = await api.post('/buddy/api/adopt/', { pet_name: 'Mate' })
    pet.value = response.data
    pet.value.has_pet = true
    authStore.fetchUser()
  } catch { alert('포인트 부족!') }
}

const handleInteract = async (action: string) => {
  if (isBusy) return
  try {
    const response = await api.post(`/buddy/api/interact/${action}/`)
    pet.value = response.data.pet
    authStore.fetchUser()
    isBusy = true
    if (action === 'feed') triggerAnimState('eating', 3, 4000)
    else if (action === 'play') triggerAnimState('happy', 3, 4000)
  } catch {
    isBusy = false
    if (action === 'feed') alert('먹이가 없어요! 📰 금융 뉴스나 ▶️ 금융 유튜브를 보면 먹이를 받을 수 있어요 멍!')
    else if (action === 'play') alert('장난감이 없어요! 📰 금융 뉴스나 ▶️ 금융 유튜브를 보면 장난감을 받을 수 있어요 멍!')
  }
}


const handlePetClick = (e: MouseEvent) => {
  e.stopPropagation()
  if (isBusy) return
  triggerAnimState('happy', 3, 3000)
  popHearts()
}

const popHearts = () => {
  for (let i = 0; i < 5; i++) {
    const id = heartId++
    const style = { left: `${Math.random() * 80 + 20}px`, top: `${Math.random() * -50}px` }
    hearts.value.push({ id, style })
    setTimeout(() => hearts.value = hearts.value.filter(h => h.id !== id), 1000)
  }
}

// 개별 이미지 시퀀스 애니메이션 로직
let sequenceInterval: any
const triggerAnimState = (state: string, maxFrames: number, duration: number) => {
  petState.value = state
  animFrame.value = 1
  isBusy = true
  
  clearInterval(sequenceInterval)
  sequenceInterval = setInterval(() => {
    animFrame.value = (animFrame.value % maxFrames) + 1
  }, 200)

  setTimeout(() => {
    clearInterval(sequenceInterval)
    petState.value = 'idle'
    isBusy = false
  }, duration)
}

let moveInterval: any
const startMoveLoop = () => {
  moveInterval = setInterval(() => {
    if (isBusy || petState.value !== 'idle') return
    if (Math.random() < 0.6) {
      const maxX = 600, maxY = 150
      const nextX = Math.random() * maxX, nextY = Math.random() * maxY + 150
      isFacingLeft.value = nextX < petX.value
      petState.value = 'walking'
      petX.value = nextX
      petY.value = nextY
      setTimeout(() => { if (petState.value === 'walking') petState.value = 'idle' }, 2500)
    } else {
      petState.value = 'sitting'
      setTimeout(() => { if (petState.value === 'sitting') petState.value = 'idle' }, 3000)
    }
  }, 5000)
}

onMounted(() => {
  fetchStatus()
  startMoveLoop()
  // 먹이/장난감 적립 방법을 처음 방문 시 1회 팝업으로 안내
  if (!localStorage.getItem('buddyRewardGuideSeen')) showRewardGuide.value = true
})
onUnmounted(() => { clearInterval(moveInterval); clearInterval(sequenceInterval); })
</script>

<style scoped>
@keyframes real-walk {
  0%, 100% { transform: translateY(0) rotate(-2deg); }
  50% { transform: translateY(-10px) rotate(2deg); }
}
.walking-anim { animation: real-walk 0.6s infinite ease-in-out; }

@keyframes pet-joy {
  0%, 100% { transform: scale(1) translateY(0); }
  50% { transform: scale(1.1) translateY(-40px); }
}
.joy-anim { animation: pet-joy 0.5s infinite ease-out; }

.heart-pop-enter-active { transition: all 1s ease-out; }
.heart-pop-enter-from { transform: translateY(0) scale(0.5); opacity: 1; }
.heart-pop-enter-to { transform: translateY(-150px) scale(1.5); opacity: 0; }

@keyframes modal-in { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: translateY(0); } }
.animate-modal-in { animation: modal-in 0.4s cubic-bezier(0.16, 1, 0.3, 1); }
</style>
