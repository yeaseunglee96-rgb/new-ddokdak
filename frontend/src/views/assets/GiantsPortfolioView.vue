<template>
  <div class="space-y-10">
    <AssetTabs />

    <div class="flex flex-col md:flex-row md:items-end justify-between gap-6 px-2">
      <div class="space-y-2">
        <h2 class="text-3xl font-black text-gray-900 tracking-tight">거인들의 주식</h2>
        <p class="text-lg font-medium text-gray-400">내 주식 비중과 세계적인 투자 거물들의 보유 종목을 비교해 보세요.</p>
      </div>
      <div class="bg-blue-50 px-5 py-2.5 rounded-2xl border border-blue-100 shadow-sm shadow-blue-100/50">
        <span class="text-blue-500 font-black text-sm">💡 13F 최신 공시 반영</span>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-[300px_1fr] gap-8 items-start">
      <!-- Investor Sidebar -->
      <aside class="space-y-3 max-h-[600px] overflow-y-auto pr-2 custom-scrollbar">
        <div
          v-for="inv in investors"
          :key="inv.cik"
          :class="['toss-card !p-5 cursor-pointer border-2 transition-all duration-300',
                  selectedCik === inv.cik ? 'border-blue-500 bg-blue-50/50 ring-4 ring-blue-500/10' : 'border-gray-100 hover:border-gray-300']"
          @click="selectInvestor(inv.cik)"
        >
          <div class="flex items-start justify-between">
            <h4 class="text-lg font-black text-gray-900" :class="{ 'text-blue-600': selectedCik === inv.cik }">{{ inv.name }}</h4>
            <span v-if="selectedCik === inv.cik" class="text-blue-500 font-black">✓</span>
          </div>
          <p class="text-xs font-medium text-gray-500 mt-2 leading-relaxed">{{ inv.desc }}</p>
        </div>
      </aside>

      <!-- Investor Main Content -->
      <section v-if="!loadingPortfolio && investorPortfolio.length > 0" class="min-w-0 animate-fade-in">
        <div class="toss-card !p-8 space-y-8 overflow-hidden bg-white shadow-xl shadow-gray-200/50 border border-gray-100">
          <div class="flex flex-col md:flex-row gap-8 items-center justify-center">
            <!-- My Stock Chart (Mini) -->
            <div class="bg-gray-50 p-6 rounded-[2rem] border border-gray-100 flex flex-col items-center w-full md:w-1/2 relative overflow-hidden group">
              <h4 class="font-black text-gray-700 mb-4 tracking-widest text-sm uppercase relative z-10">내 주식 비중</h4>
              <div v-if="myStockHoldings.length > 0" class="w-48 h-48 relative z-10 group-hover:scale-105 transition-transform">
                <Doughnut :data="myChartData" :options="miniChartOptions" />
              </div>
              <div v-else class="w-48 h-48 flex items-center justify-center relative z-10">
                <p class="text-xs font-bold text-gray-400 text-center">주식/ETF 자산을<br/>등록하면 확인 가능합니다.</p>
              </div>
            </div>

            <div class="text-4xl text-gray-200 font-black hidden md:block">VS</div>

            <!-- Investor Asset Chart -->
            <div class="bg-blue-50/50 p-6 rounded-[2rem] border border-blue-100 flex flex-col items-center w-full md:w-1/2 relative overflow-hidden group">
              <h4 class="font-black text-blue-600 mb-4 tracking-widest text-sm uppercase relative z-10">{{ selectedInvestorName }}</h4>
              <div class="w-48 h-48 relative z-10 group-hover:scale-105 transition-transform">
                <Doughnut :data="investorChartData" :options="miniChartOptions" />
              </div>
            </div>
          </div>

          <!-- Table -->
          <div class="pt-6 border-t border-gray-100">
            <h3 class="text-xl font-black text-gray-900 mb-6">{{ selectedInvestorName }}의 TOP 10 종목</h3>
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
                  <tr v-for="(item, index) in investorPortfolio" :key="item.symbol" class="group hover:bg-blue-50/50 transition-colors">
                    <td class="py-4 px-2 font-black text-blue-400 text-lg">#{{ index + 1 }}</td>
                    <td class="py-4 px-2">
                      <router-link :to="{ name: 'etf-detail', params: { ticker: item.symbol } }" class="flex flex-col">
                        <span class="text-base font-black text-gray-900 group-hover:text-blue-600 transition-colors">{{ item.symbol }}</span>
                        <span class="text-[10px] font-bold text-gray-400 uppercase tracking-tighter">{{ item.tickeralias }}</span>
                      </router-link>
                    </td>
                    <td class="py-4 px-2 text-right font-bold text-gray-700">
                      ${{ formatInvestorNumber(item.value) }}
                    </td>
                    <td class="py-4 px-2 text-right">
                      <div class="flex flex-col items-end space-y-1">
                        <span class="font-black text-gray-900">{{ calculateInvestorPercent(item.value) }}%</span>
                        <div class="w-16 h-1.5 bg-gray-100 rounded-full overflow-hidden">
                          <div class="h-full bg-blue-500" :style="{ width: calculateInvestorPercent(item.value) + '%' }"></div>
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

      <div v-else-if="loadingPortfolio" class="col-span-full py-40 text-center space-y-4">
        <div class="animate-spin text-5xl inline-block text-blue-500">🌀</div>
        <p class="text-xl font-black text-gray-400">거물 투자자의 포트폴리오를 불러오는 중...</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import api from '@/api'
import AssetTabs from '@/components/assets/AssetTabs.vue'
import { useAssetStore } from '@/stores/assets'
import { Doughnut } from 'vue-chartjs'
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import type { ChartData, ChartOptions } from 'chart.js'

ChartJS.register(ArcElement, Tooltip, Legend)

const assetStore = useAssetStore()

// "내 주식 비중"은 실제 보유자산(내 자산 대시보드와 동일한 데이터)의 주식/ETF 항목만 사용한다.
const myStockHoldings = computed(() =>
  (assetStore.dashboard?.detailed_breakdown ?? []).filter(
    (item) => item.asset_type === 'STOCK' || item.asset_type === 'ETF',
  ),
)

const MY_STOCK_COLORS = ['#534AB7', '#7F77DD', '#85B7EB', '#A7D8F0', '#C9E8FA', '#E5E8EB']

const miniChartOptions: ChartOptions<'doughnut'> = {
  responsive: true,
  maintainAspectRatio: true,
  cutout: '75%',
  plugins: {
    legend: { display: false },
    tooltip: { enabled: false },
  },
}

const myChartData = computed<ChartData<'doughnut', number[], string>>(() => ({
  labels: myStockHoldings.value.map((item) => item.label),
  datasets: [{
    data: myStockHoldings.value.map((item) => item.amount),
    backgroundColor: myStockHoldings.value.map((_, i) => MY_STOCK_COLORS[i % MY_STOCK_COLORS.length]),
    hoverOffset: 10,
    borderWidth: 0,
    borderRadius: 5,
  }],
}))

// --- Investor Portfolio Logic ---
const investors = ref<any[]>([])
const selectedCik = ref('0001067983')
const investorPortfolio = ref<any[]>([])
const loadingPortfolio = ref(false)

const fetchPortfolio = async (cik: string) => {
  loadingPortfolio.value = true
  try {
    const response = await api.get('/portfolio/api/', { params: { cik } })
    investors.value = response.data.investors
    investorPortfolio.value = response.data.portfolio
    selectedCik.value = response.data.selected_cik
  } catch (error) {
    console.error('Failed to fetch portfolio', error)
  } finally {
    loadingPortfolio.value = false
  }
}

const selectInvestor = (cik: string) => {
  if (loadingPortfolio.value) return
  fetchPortfolio(cik)
}

const selectedInvestorName = computed(() => {
  return investors.value.find((i) => i.cik === selectedCik.value)?.name || '투자자'
})

const totalInvestorValue = computed(() => {
  return investorPortfolio.value.reduce((acc, curr) => acc + curr.value, 0)
})

const calculateInvestorPercent = (value: number) => {
  if (totalInvestorValue.value === 0) return '0.0'
  return ((value / totalInvestorValue.value) * 100).toFixed(1)
}

const formatInvestorNumber = (num: number) => {
  if (num >= 1000000000) return (num / 1000000000).toFixed(1) + 'B'
  if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M'
  return num.toLocaleString()
}

const investorChartData = computed<ChartData<'doughnut', number[], string>>(() => ({
  labels: investorPortfolio.value.map((p) => p.symbol),
  datasets: [{
    data: investorPortfolio.value.map((p) => p.value),
    backgroundColor: [
      '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe', '#dbeafe',
      '#1e40af', '#1d4ed8', '#2563eb', '#3b82f6', '#60a5fa',
    ],
    hoverOffset: 10,
    borderWidth: 0,
    borderRadius: 5,
  }],
}))

onMounted(() => {
  if (!assetStore.dashboard) assetStore.loadDashboard()
  fetchPortfolio(selectedCik.value)
})
</script>


<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 6px; height: 6px; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #e5e8eb; border-radius: 10px; }
.animate-fade-in { animation: fadeIn 0.5s cubic-bezier(0.16, 1, 0.3, 1); }
@keyframes fadeIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
</style>
