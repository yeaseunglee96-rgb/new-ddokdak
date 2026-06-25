<script setup lang="ts">
import { computed } from 'vue'
import { Radar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  Filler,
  LineElement,
  PointElement,
  RadialLinearScale,
  Tooltip,
} from 'chart.js'
import { ASSET_TYPE_LABELS, ASSET_TYPE_ORDER, type AssetType, type DashboardBreakdownItem } from '@/types/assets'

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip)

const props = defineProps<{ breakdown: DashboardBreakdownItem[] }>()

// 같은 유형(예: 주식)에 여러 종목이 있으면 합쳐서 유형별 비중을 축으로 삼는다.
const typeTotals = computed(() => {
  const totals: Partial<Record<AssetType, number>> = {}
  for (const item of props.breakdown) {
    totals[item.asset_type] = (totals[item.asset_type] ?? 0) + item.amount
  }
  return ASSET_TYPE_ORDER
    .filter((t) => (totals[t] ?? 0) > 0)
    .map((t) => ({ type: t, label: ASSET_TYPE_LABELS[t], amount: totals[t] ?? 0 }))
})

const chartData = computed(() => ({
  labels: typeTotals.value.map((t) => t.label),
  datasets: [
    {
      label: '보유 금액',
      data: typeTotals.value.map((t) => t.amount),
      backgroundColor: 'rgba(124, 58, 237, 0.25)',
      borderColor: '#7c3aed',
      pointBackgroundColor: '#7c3aed',
      pointRadius: 3,
      fill: true,
    },
  ],
}))

const chartOptions = {
  responsive: true,
  plugins: {
    legend: { display: false },
    tooltip: {
      callbacks: {
        label: (ctx: any) => `${(ctx.parsed.r as number).toLocaleString('ko-KR')}원`,
      },
    },
  },
  scales: {
    r: {
      ticks: { display: false },
      grid: { color: '#e5e7eb' },
      angleLines: { color: '#e5e7eb' },
      pointLabels: { font: { size: 10 } },
    },
  },
}
</script>

<template>
  <Radar v-if="typeTotals.length >= 3" :data="chartData" :options="chartOptions" />
  <p v-else class="text-sm text-gray-400 text-center py-10">유형이 3개 이상일 때 표시됩니다.</p>
</template>
