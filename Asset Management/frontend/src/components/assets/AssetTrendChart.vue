<script setup lang="ts">
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  CategoryScale,
  Chart as ChartJS,
  Filler,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from 'chart.js'
import type { DashboardTrendPoint } from '@/types/assets'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Filler, Tooltip)

const props = defineProps<{ trend: DashboardTrendPoint[] }>()

function gradientFill(ctx: any) {
  const { chart } = ctx
  const { ctx: canvasCtx, chartArea } = chart
  if (!chartArea) return 'rgba(124, 58, 237, 0.15)'
  const gradient = canvasCtx.createLinearGradient(0, chartArea.top, 0, chartArea.bottom)
  gradient.addColorStop(0, 'rgba(124, 58, 237, 0.35)')
  gradient.addColorStop(1, 'rgba(124, 58, 237, 0)')
  return gradient
}

const chartData = computed(() => ({
  labels: props.trend.map((p) => new Date(p.captured_at).toLocaleDateString('ko-KR', { month: 'short', day: 'numeric' })),
  datasets: [
    {
      label: '총자산',
      data: props.trend.map((p) => p.total_amount),
      borderColor: '#7c3aed',
      backgroundColor: gradientFill,
      pointBackgroundColor: '#7c3aed',
      pointBorderColor: '#ffffff',
      pointBorderWidth: 2,
      pointRadius: 4,
      pointHoverRadius: 6,
      tension: 0.35,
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
        label: (ctx: any) => `${(ctx.parsed.y as number).toLocaleString('ko-KR')}원`,
      },
    },
  },
  scales: {
    y: {
      grid: { color: '#f1f5f9' },
      ticks: {
        callback: (tickValue: string | number) => `${(Number(tickValue) / 10000).toLocaleString('ko-KR')}만`,
      },
    },
    x: {
      grid: { display: false },
    },
  },
}
</script>

<template>
  <Line :data="chartData" :options="chartOptions" />
</template>
