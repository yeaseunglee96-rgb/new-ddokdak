<script setup lang="ts">
import { computed } from 'vue'
import { Doughnut } from 'vue-chartjs'
import { ArcElement, Chart as ChartJS, Tooltip } from 'chart.js'
import type { DashboardBreakdownItem } from '@/types/assets'
import { breakdownColors } from '@/utils/assetColors'

ChartJS.register(ArcElement, Tooltip)

const props = defineProps<{ breakdown: DashboardBreakdownItem[] }>()

const total = computed(() => props.breakdown.reduce((sum, b) => sum + b.amount, 0))

const chartData = computed(() => ({
  labels: props.breakdown.map((b) => b.label),
  datasets: [
    {
      data: props.breakdown.map((b) => b.amount),
      backgroundColor: breakdownColors(props.breakdown),
      borderWidth: 2,
      borderColor: '#ffffff',
      hoverOffset: 6,
    },
  ],
}))

// 범례는 대시보드 목록(카테고리 태그 포함)이 대신하므로 차트 자체 범례는 끄고 도넛만 깔끔하게 보여준다.
const chartOptions = {
  responsive: true,
  cutout: '68%',
  plugins: {
    legend: { display: false },
    tooltip: {
      callbacks: {
        label: (ctx: any) => {
          const value = ctx.parsed as number
          const percent = total.value ? ((value / total.value) * 100).toFixed(1) : '0'
          return `${ctx.label}: ${value.toLocaleString('ko-KR')}원 (${percent}%)`
        },
      },
    },
  },
}
</script>

<template>
  <div class="relative">
    <Doughnut :data="chartData" :options="chartOptions" />
    <div class="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
      <p class="text-xs text-gray-400">총자산</p>
      <p class="text-base font-bold text-gray-900">{{ total.toLocaleString('ko-KR') }}원</p>
    </div>
  </div>
</template>
