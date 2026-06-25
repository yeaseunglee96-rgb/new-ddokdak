<template>
  <div class="space-y-10">
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-6">
      <div class="space-y-2">
        <h1 class="text-4xl font-black text-gray-900 tracking-tight">거인들의 포트폴리오</h1>
        <p class="text-lg font-medium text-gray-400">세계적인 투자 거물 10인의 최신 보유 종목을 한눈에 확인하세요.</p>
      </div>
      <div class="bg-primary-light px-4 py-2 rounded-2xl border border-primary/10">
        <span class="text-primary font-black text-sm">💡 13F 최신 공시 반영</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-[360px_1fr] gap-8 items-start">
      <!-- Sidebar -->
      <aside class="space-y-3 max-h-[700px] overflow-y-auto pr-2 custom-scrollbar">
        <div 
          v-for="inv in investors" 
          :key="inv.cik" 
          :class="['toss-card !p-5 cursor-pointer border-2 transition-all duration-300', 
                   selectedCik === inv.cik ? 'border-primary bg-primary-light/10 ring-4 ring-primary/5' : 'border-transparent hover:border-gray-200']"
          @click="selectInvestor(inv.cik)"
        >
          <div class="flex items-start justify-between">
            <h4 class="text-lg font-black text-gray-900" :class="{ 'text-primary': selectedCik === inv.cik }">{{ inv.name }}</h4>
            <span v-if="selectedCik === inv.cik" class="text-primary">●</span>
          </div>
          <p class="text-sm font-medium text-gray-500 mt-2 leading-relaxed">{{ inv.desc }}</p>
        </div>
      </aside>

      <!-- Main Content -->
      <section v-if="!loading && portfolio.length > 0" class="min-w-0 animate-fade-in">
        <div class="toss-card !p-6 md:!p-10 space-y-10 overflow-hidden">
          <div class="flex items-center justify-between border-b border-gray-50 pb-8">
            <h3 class="text-xl md:text-2xl font-black text-gray-900 truncate pr-4">{{ selectedInvestorName }}의 TOP 10</h3>
            <div class="flex-shrink-0 flex items-center space-x-2 text-gray-400 font-bold text-sm">
              <span class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
              <span class="hidden sm:inline">실시간 분석 완료</span>
            </div>
          </div>
          
          <div class="grid grid-cols-1 xl:grid-cols-[320px_1fr] gap-12 items-center">
            <!-- Chart -->
            <div class="bg-gray-50/50 p-6 rounded-[3rem] border border-gray-100 flex items-center justify-center overflow-hidden">
              <div class="w-full max-w-[280px]">
                <Doughnut :data="chartData" :options="chartOptions" />
              </div>
            </div>
            
            <!-- Table -->
            <div class="overflow-x-auto w-full custom-scrollbar">
              <table class="w-full min-w-[500px]">
                <thead>
                  <tr class="text-gray-400 text-xs font-black uppercase tracking-widest border-b border-gray-50">
                    <th class="text-left pb-4 px-2">순위</th>
                    <th class="text-left pb-4 px-2">종목명</th>
                    <th class="text-right pb-4 px-2">자산 가치</th>
                    <th class="text-right pb-4 px-2">비중</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-gray-50">
                  <tr v-for="(item, index) in portfolio" :key="item.symbol" class="group hover:bg-gray-50/50 transition-colors">
                    <td class="py-5 px-2 font-black text-primary text-lg">#{{ index + 1 }}</td>
                    <td class="py-5 px-2">
                      <router-link :to="{ name: 'etf-detail', params: { ticker: item.symbol } }" class="flex flex-col">
                        <span class="text-lg font-black text-gray-900 group-hover:text-primary transition-colors">{{ item.symbol }}</span>
                        <span class="text-xs font-bold text-gray-400 uppercase tracking-tighter">{{ item.tickeralias }}</span>
                      </router-link>
                    </td>
                    <td class="py-5 px-2 text-right font-bold text-gray-700">
                      ${{ formatNumber(item.value) }}
                    </td>
                    <td class="py-5 px-2 text-right">
                      <div class="flex flex-col items-end space-y-1">
                        <span class="font-black text-gray-900">{{ calculatePercent(item.value) }}%</span>
                        <div class="w-16 h-1 bg-gray-100 rounded-full overflow-hidden">
                          <div class="h-full bg-primary" :style="{ width: calculatePercent(item.value) + '%' }"></div>
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      <div v-else-if="loading" class="col-span-full py-40 text-center space-y-4">
        <div class="animate-spin text-5xl inline-block text-primary">🌀</div>
        <p class="text-xl font-black text-gray-300">데이터를 분석하고 있습니다...</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '@/api'
import { Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend
} from 'chart.js'
import type { ChartData, ChartOptions } from 'chart.js'

ChartJS.register(ArcElement, Tooltip, Legend)

const investors = ref<any[]>([])
const selectedCik = ref('0001067983')
const portfolio = ref<any[]>([])
const loading = ref(false)

const fetchPortfolio = async (cik: string) => {
  loading.value = true
  try {
    const response = await api.get('/portfolio/api/', { params: { cik } })
    investors.value = response.data.investors
    portfolio.value = response.data.portfolio
    selectedCik.value = response.data.selected_cik
  } catch (error) {
    console.error('Failed to fetch portfolio', error)
  } finally {
    loading.value = false
  }
}

const selectInvestor = (cik: string) => {
  if (loading.value) return
  fetchPortfolio(cik)
}

const selectedInvestorName = computed(() => {
  return investors.value.find(i => i.cik === selectedCik.value)?.name || '투자자'
})

const totalValue = computed(() => {
  return portfolio.value.reduce((acc, curr) => acc + curr.value, 0)
})

const calculatePercent = (value: number) => {
  if (totalValue.value === 0) return '0'
  return ((value / totalValue.value) * 100).toFixed(1)
}

const formatNumber = (num: number) => {
  if (num >= 1000000000) return (num / 1000000000).toFixed(1) + 'B'
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M'
  return num.toLocaleString()
}

const chartData = computed<ChartData<'doughnut', number[], string>>(() => ({
  labels: portfolio.value.map(p => p.symbol),
  datasets: [{
    data: portfolio.value.map(p => p.value),
    backgroundColor: [
      '#3182f6', '#4e9afc', '#60a5fa', '#93c5fd', '#bfdbfe',
      '#1e40af', '#1d4ed8', '#2563eb', '#3b82f6', '#60a5fa'
    ],
    hoverOffset: 20,
    borderWidth: 0,
    borderRadius: 8
  }]
}))

const chartOptions: ChartOptions<'doughnut'> = {
  responsive: true,
  maintainAspectRatio: true,
  cutout: '75%',
  plugins: {
    legend: { display: false },
    tooltip: {
      padding: 16,
      backgroundColor: '#191f28',
      titleFont: { size: 14, weight: 'bold' },
      bodyFont: { size: 14 },
      displayColors: false,
      callbacks: {
        label: (context: any) => {
          const val = context.raw as number
          const percent = ((val / totalValue.value) * 100).toFixed(1)
          return `${context.label}: ${percent}%`
        }
      }
    }
  }
}

onMounted(() => fetchPortfolio(selectedCik.value))
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #e5e8eb; border-radius: 10px; }
.animate-fade-in { animation: fadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1); }
@keyframes fadeIn { from { opacity: 0; transform: translateX(20px); } to { opacity: 1; transform: translateX(0); } }
</style>
