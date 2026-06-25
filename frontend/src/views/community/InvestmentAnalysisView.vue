<template>
  <div v-if="loading" class="loading">AI가 당신의 투자 성향을 분석 중입니다...</div>
  
  <div v-else-if="result" class="analysis-view">
    <div class="card analysis-card">
      <div class="header">
        <span class="badge">AI 분석 리포트</span>
        <h2>{{ result.nickname || result.username }} 님의 투자 성향 분석</h2>
      </div>

      <div class="analysis-content">
        <div class="summary-box">
          <p>{{ result.analysis_result }}</p>
        </div>
        
        <div class="stats">
          <strong>분석 대상 게시글 수:</strong> {{ result.post_count }}개
        </div>
      </div>

      <div class="footer">
        <button @click="goBack" class="btn btn-secondary">프로필로 돌아가기</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'

const route = useRoute()
const router = useRouter()
const username = route.params.username as string

const result = ref<any>(null)
const loading = ref(true)

const fetchAnalysis = async () => {
  try {
    const response = await api.get(`/community/api/analysis/${username}/`)
    result.value = response.data
  } catch (error) {
    console.error('Failed to fetch analysis', error)
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.push({ name: 'profile', params: { username } })
}

onMounted(fetchAnalysis)
</script>

<style scoped>
.analysis-card { max-width: 800px; margin: 1.5rem auto; padding: 1.5rem; }
@media (min-width: 640px) { .analysis-card { margin: 3rem auto; padding: 3rem; } }
.header { text-align: center; margin-bottom: 2rem; }
.header h2 { margin-top: 1rem; font-size: 1.4rem; line-height: 1.4; word-break: keep-all; }
@media (min-width: 640px) { .header h2 { font-size: 2rem; } }
.summary-box { background: #f8f9fa; padding: 1.25rem; border-radius: 1rem; border-left: 4px solid var(--color-primary); line-height: 1.8; font-size: 1rem; margin-bottom: 2rem; }
@media (min-width: 640px) { .summary-box { padding: 2rem; font-size: 1.2rem; border-left-width: 6px; } }
.stats { text-align: right; color: var(--color-text-muted); }
.footer { margin-top: 2rem; text-align: center; }
.loading { text-align: center; padding: 5rem; }
</style>
