<template>
  <div class="shop-view">
    <div class="header">
      <h2>상점</h2>
      <p>보유 포인트: <strong>{{ userPoints }} P</strong></p>
    </div>

    <div v-if="loading" class="loading">아이템 목록을 불러오는 중...</div>

    <template v-else>
      <section class="shop-section">
        <h3>의상</h3>
        <div class="items-grid">
          <div v-for="item in items" :key="item.id" class="card item-card">
            <div class="item-preview">
              <img
                v-if="getItemPreview(item.id)"
                :src="getItemPreview(item.id)"
                :alt="`${item.name} preview`"
              >
              <span v-else class="item-icon">{{ item.icon }}</span>
            </div>
            <div class="item-info">
              <h4>{{ item.name }}</h4>
              <p class="price">{{ item.price }} P</p>
            </div>
            
            <div class="actions">
              <template v-if="item.owned">
                <button 
                  @click="handleEquip(item.id)" 
                  :class="['btn', item.equipped ? 'btn-secondary' : 'btn-primary']"
                >
                  {{ item.equipped ? '해제하기' : '장착하기' }}
                </button>
              </template>
              <button 
                v-else 
                @click="handleBuy(item.id)" 
                class="btn btn-primary"
                :disabled="userPoints < item.price"
              >
                구매하기
              </button>
            </div>
          </div>
        </div>
      </section>

      <section class="shop-section">
        <h3>배경</h3>
        <div class="items-grid">
          <div v-for="background in backgrounds" :key="background.id" class="card item-card">
            <div
              class="background-preview"
              :style="{ backgroundImage: `url('${getBackgroundPreview(background)}')` }"
            />
            <div class="item-info">
              <h4>{{ background.name }}</h4>
              <p class="price">{{ background.price === 0 ? '기본 제공' : `${background.price} P` }}</p>
            </div>
            
            <div class="actions">
              <button v-if="background.equipped" class="btn btn-secondary" disabled>
                적용 중
              </button>
              <button
                v-else-if="background.owned"
                @click="handleEquipBackground(background.id)"
                class="btn btn-primary"
              >
                적용하기
              </button>
              <button
                v-else
                @click="handleBuyBackground(background.id)"
                class="btn btn-primary"
                :disabled="userPoints < background.price"
              >
                구매하기
              </button>
            </div>
          </div>
        </div>
      </section>
    </template>

    <div class="footer">
      <router-link to="/buddy" class="btn btn-secondary">마당으로 돌아가기</router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '@/api'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const items = ref<any[]>([])
const backgrounds = ref<any[]>([])
const userPoints = ref(0)
const loading = ref(false)

const itemPreviews: Record<string, string> = {
  bow: '/static/buddy/image/cut_bow_basic.png',
  jacket: '/static/buddy/image/cut_jacket_basic.png',
}

const getItemPreview = (itemId: string) => itemPreviews[itemId]
const getBackgroundPreview = (background: any) => {
  const imagePath = background.image || ''
  if (imagePath.startsWith('/static/') || imagePath.startsWith('http')) return imagePath
  if (imagePath.startsWith('static/')) return `/${imagePath}`
  return `/static/${imagePath.replace(/^\/+/, '')}`
}

const fetchShop = async () => {
  loading.value = true
  try {
    const response = await api.get('/buddy/api/shop/')
    items.value = response.data.items
    backgrounds.value = response.data.backgrounds || []
    userPoints.value = response.data.user_points
  } catch (error) {
    console.error('Failed to fetch shop', error)
  } finally {
    loading.value = false
  }
}

const handleBuy = async (itemId: string) => {
  try {
    await api.post(`/buddy/api/buy/${itemId}/`)
    authStore.fetchUser()
    fetchShop()
  } catch (error: any) {
    alert(error.response?.data?.error || '구매 실패')
  }
}

const handleEquip = async (itemId: string) => {
  try {
    await api.post(`/buddy/api/equip/${itemId}/`)
    fetchShop()
  } catch (error: any) {
    alert(error.response?.data?.error || '장착 실패')
  }
}

const handleBuyBackground = async (backgroundId: string) => {
  try {
    await api.post(`/buddy/api/buy-background/${backgroundId}/`)
    authStore.fetchUser()
    fetchShop()
  } catch (error: any) {
    alert(error.response?.data?.error || '배경 구매 실패')
  }
}

const handleEquipBackground = async (backgroundId: string) => {
  try {
    await api.post(`/buddy/api/equip-background/${backgroundId}/`)
    fetchShop()
  } catch (error: any) {
    alert(error.response?.data?.error || '배경 적용 실패')
  }
}

onMounted(fetchShop)
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}
.header p { font-size: 1.2rem; }
.shop-section {
  margin-top: 2rem;
}
.shop-section h3 {
  margin: 0 0 1rem;
  font-size: 1.25rem;
  font-weight: 800;
}
.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1.5rem;
}
.item-card {
  text-align: center;
  padding: 2rem;
}
.item-preview {
  display: flex;
  align-items: flex-end;
  justify-content: center;
  height: 150px;
  margin-bottom: 1rem;
}
.item-preview img {
  max-width: 130px;
  max-height: 145px;
  object-fit: contain;
}
.item-icon {
  font-size: 4rem;
}
.background-preview {
  width: 100%;
  aspect-ratio: 16 / 10;
  border-radius: 1rem;
  background-position: center;
  background-repeat: no-repeat;
  background-size: cover;
  box-shadow: inset 0 0 0 1px rgba(0,0,0,0.08);
  margin-bottom: 1rem;
}
.item-info h4 { margin: 0.5rem 0; }
.item-info .price {
  color: var(--color-primary);
  font-weight: 800;
  font-size: 1.1rem;
  margin-bottom: 1.5rem;
}
.actions button {
  width: 100%;
}
.actions button:disabled {
  cursor: not-allowed;
  opacity: 0.7;
}
.footer {
  margin-top: 3rem;
  text-align: center;
}
.loading { text-align: center; padding: 5rem; }
</style>
