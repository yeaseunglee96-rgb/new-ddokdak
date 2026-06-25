<template>
  <div class="max-w-7xl mx-auto space-y-6 py-6 px-4">
    <!-- Insight Card -->
    <div class="bg-white dark:bg-[#1e2536] border border-gray-100 dark:border-gray-700 rounded-2xl shadow-sm p-6 grid md:grid-cols-2 gap-6">
      <div class="space-y-3">
        <div class="flex items-center gap-3">
          <div class="flex flex-col items-center justify-center w-16 h-16 rounded-2xl bg-indigo-50 dark:bg-indigo-900/40 shrink-0">
            <span class="text-xl font-black text-indigo-600 dark:text-indigo-300 leading-none">{{ Math.round(score * 100) }}<span class="text-xs">%</span></span>
          </div>
          <div>
            <p class="text-xs font-black text-indigo-500 dark:text-indigo-400 uppercase tracking-widest">전체 이해도</p>
            <p class="text-[12px] font-bold text-gray-400 dark:text-gray-400 break-keep">600문항 중 실제로 풀어본 개념을 기준으로 계산해요.</p>
          </div>
        </div>
        <div
          v-for="(msg, i) in insightMessages"
          :key="i"
          class="flex items-start gap-2.5 rounded-xl p-3 border text-[13px] font-bold text-gray-700 dark:text-gray-200 leading-relaxed break-keep"
          :class="insightMeta(msg.kind).classes"
        >
          <span class="text-base leading-none shrink-0">{{ insightMeta(msg.kind).icon }}</span>
          <span>{{ msg.text }}</span>
        </div>
      </div>

      <div class="space-y-2">
        <p class="text-xs font-black text-gray-400 dark:text-gray-400 uppercase tracking-widest">분야별 이해도</p>
        <div class="h-64">
          <Radar v-if="chartData" :data="chartData" :options="chartOptions" />
        </div>
      </div>
    </div>

    <!-- Graph -->
    <div class="h-[560px] bg-[#F8FAFC] dark:bg-[#111827] border-2 border-gray-100 dark:border-gray-700 rounded-2xl overflow-hidden relative shadow-inner">
      <div v-if="loading" class="absolute inset-0 z-20 bg-white/80 dark:bg-gray-900/80 flex items-center justify-center text-indigo-500 dark:text-indigo-400 font-black">
        그래프를 정렬하는 중...
      </div>
      <v-network-graph
        v-if="Object.keys(nodes).length > 0"
        ref="graphRef"
        :nodes="graphNodes"
        :edges="graphEdges"
        v-model:layouts="layouts"
        :configs="configs"
        :event-handlers="eventHandlers"
        class="w-full h-full"
      >
        <template #override-node="{ nodeId, config }">
          <circle
            :r="config.radius"
            :fill="config.color"
            :stroke="config.strokeColor"
            :stroke-width="config.strokeWidth"
            :stroke-dasharray="config.strokeDasharray"
          />
          <text
            text-anchor="middle"
            dominant-baseline="central"
            :font-size="nodeInnerFontSize(nodeId, config.radius)"
            font-weight="900"
            :fill="nodeInnerColor(nodeId)"
            style="pointer-events: none; user-select: none"
          >{{ nodeInnerLabel(nodeId) }}</text>
        </template>
      </v-network-graph>

      <div class="absolute bottom-4 left-4 p-4 bg-white/95 dark:bg-gray-800/95 rounded-xl border border-gray-100 dark:border-gray-700 shadow-md text-[11px] space-y-1.5 max-h-[280px] overflow-y-auto">
        <p class="font-black text-gray-400 dark:text-gray-400 uppercase tracking-widest mb-1">분야</p>
        <div v-for="(d, key) in domains" :key="key" class="flex items-center gap-2">
          <span class="w-3 h-3 rounded-full" :style="{ backgroundColor: d.color }" />
          <span class="font-bold text-gray-600 dark:text-gray-300">{{ d.label }}</span>
        </div>
      </div>
      <div class="absolute bottom-4 right-4 p-3 bg-white/95 dark:bg-gray-800/95 rounded-xl border border-gray-100 dark:border-gray-700 shadow-md text-[11px] font-bold text-gray-400 dark:text-gray-400">
? = 아직 안 푼 개념 · 숫자 = 이해도 %
      </div>
    </div>

    <!-- Detail Modal (노드/워드클라우드 클릭 시 팝업) -->
    <div
      v-if="selectedNode && !quizConceptKey"
      class="fixed inset-0 bg-black/40 flex items-center justify-center z-40 p-4"
      @click.self="selectedNodeId = null"
    >
      <div class="bg-white dark:bg-[#1e2536] rounded-2xl shadow-2xl max-w-md w-full max-h-[85vh] flex flex-col overflow-hidden">
        <div class="flex justify-between items-start px-6 pt-6">
          <span
            class="inline-block text-[10px] font-black px-2.5 py-1 rounded-lg uppercase tracking-widest"
            :style="{ backgroundColor: domainColor(selectedNode.domain) + '1A', color: domainColor(selectedNode.domain) }"
          >
            {{ domains[selectedNode.domain]?.label }}
          </span>
          <button class="text-gray-300 dark:text-gray-500 hover:text-gray-500 dark:hover:text-gray-300 text-xl leading-none -mt-1" @click="selectedNodeId = null">✕</button>
        </div>

        <div class="flex-1 overflow-y-auto px-6 pb-2 pt-3 space-y-5 custom-scrollbar">
          <h2 class="text-2xl font-black text-gray-900 dark:text-gray-100">{{ selectedNode.name }}</h2>

          <p class="text-sm font-bold text-gray-500 dark:text-gray-300 leading-relaxed bg-gray-50 dark:bg-gray-700/50 rounded-xl p-4">
            {{ selectedNode.description }}
          </p>

          <div v-if="selectedNode.is_unlocked" class="grid grid-cols-2 gap-2">
            <div class="bg-indigo-50/60 dark:bg-indigo-900/30 rounded-xl p-3 text-center">
              <p class="text-[10px] font-black text-indigo-400 dark:text-indigo-300 uppercase">이해도</p>
              <p class="text-xl font-black text-indigo-600 dark:text-indigo-300">{{ Math.round(selectedNode.mastery * 100) }}%</p>
            </div>
            <div class="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-3 text-center">
              <p class="text-[10px] font-black text-gray-400 dark:text-gray-400 uppercase">풀이 횟수</p>
              <p class="text-xl font-black text-gray-700 dark:text-gray-200">{{ selectedNode.attempts }}회</p>
            </div>
          </div>
          <p v-else class="text-xs font-bold text-gray-400 dark:text-gray-500">아직 풀어본 퀴즈가 없는 개념이에요.</p>

          <!-- 실제 DB 풀이 기록: 이 매크로 개념 안에서 어떤 세부 weakness를 맞았고 틀렸는지 -->
          <div v-if="selectedNode.is_unlocked" class="space-y-2">
            <p class="text-[11px] font-black text-gray-400 dark:text-gray-400 uppercase tracking-widest">실제로 풀어본 세부 개념</p>
            <div v-if="historyLoading" class="text-xs font-bold text-gray-300 dark:text-gray-500">불러오는 중...</div>
            <div v-else-if="conceptHistory.length === 0" class="text-xs font-bold text-gray-300 dark:text-gray-500">기록이 없어요.</div>
            <div v-else class="space-y-1.5">
              <div
                v-for="item in conceptHistory"
                :key="item.question_id"
                class="flex items-start gap-2 text-[12px] font-bold leading-snug"
              >
                <span :class="item.is_correct ? 'text-emerald-500' : 'text-rose-400'">{{ item.is_correct ? '✓' : '✕' }}</span>
                <span :class="item.is_correct ? 'text-gray-600 dark:text-gray-300' : 'text-gray-400 dark:text-gray-500'">{{ item.weakness }}</span>
              </div>
            </div>
          </div>

          <!-- 재생목록 자막에서 이 개념 구간을 찾아 타임라인 추천. 새 창 대신 바로 임베드 재생 -->
          <div v-if="conceptVideos.length || videosLoading" class="space-y-2">
            <p class="text-[11px] font-black text-gray-400 dark:text-gray-400 uppercase tracking-widest">관련 영상 타임라인</p>
            <div v-if="videosLoading" class="text-xs font-bold text-gray-300 dark:text-gray-500">영상 찾는 중...</div>
            <template v-else>
              <div v-if="playingVideo" class="rounded-xl overflow-hidden bg-black aspect-video">
                <iframe
                  :key="playingVideo.video_id + playingVideo.start_seconds"
                  class="w-full h-full"
                  :src="embedUrl(playingVideo)"
                  title="추천 영상"
                  frameborder="0"
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                  allowfullscreen
                ></iframe>
              </div>
              <button
                v-for="video in conceptVideos"
                :key="video.video_id + video.start_seconds"
                class="w-full flex items-start gap-2 text-[12px] rounded-xl px-3 py-2 transition-colors text-left"
                :class="playingVideo === video ? 'bg-indigo-50 dark:bg-indigo-900/40 text-indigo-600 dark:text-indigo-300' : 'bg-gray-50 dark:bg-gray-700/50 text-gray-600 dark:text-gray-300 hover:bg-indigo-50 dark:hover:bg-indigo-900/30 hover:text-indigo-600 dark:hover:text-indigo-300'"
                @click="playingVideo = video"
              >
                <span class="mt-0.5">▶</span>
                <span class="flex-1 min-w-0">
                  <span class="block font-bold leading-snug">{{ video.point }}</span>
                  <span class="block text-[10px] font-bold text-gray-400 dark:text-gray-500 truncate">{{ video.video_title }}</span>
                </span>
                <span class="text-gray-400 dark:text-gray-500 shrink-0">{{ formatTimestamp(video.start_seconds) }}</span>
              </button>
            </template>
          </div>

          <div v-if="nodeRoleBadges(selectedNode.key).length" class="space-y-1.5">
            <span
              v-for="badge in nodeRoleBadges(selectedNode.key)"
              :key="badge"
              class="inline-block text-[11px] font-black bg-gray-50 dark:bg-gray-700/50 text-gray-500 dark:text-gray-300 border border-gray-100 dark:border-gray-600 px-2 py-1 rounded-lg mr-1"
            >
              {{ badge }}
            </span>
          </div>
        </div>

        <div class="px-6 pb-6 pt-3">
          <button
            class="w-full py-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-black transition-colors"
            @click="openQuiz(selectedNode.key)"
          >
            {{ selectedNode.is_unlocked ? '퀴즈 다시 풀기' : '이 개념 학습 시작하기' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Word Cloud: 가운데일수록 잘 아는 개념(크게), 바깥일수록 모르는 개념(작게) -->
    <div class="bg-white dark:bg-[#1e2536] border border-gray-100 dark:border-gray-700 rounded-2xl shadow-sm p-6">
      <p class="text-xs font-black text-gray-400 dark:text-gray-400 uppercase tracking-widest mb-1">개념 워드클라우드</p>
      <p class="text-[13px] font-bold text-gray-400 dark:text-gray-400 mb-2">
        가운데에 가까울수록 잘 아는 개념, 바깥일수록 모르는 개념이에요.
        <span v-if="hiddenWordCloudCount > 0" class="text-gray-300">
          (화면이 좁아 잘 아는 {{ visibleWordCloudItems.length }}개만 표시 중 · 창을 넓히면 {{ hiddenWordCloudCount }}개 더 보여요)
        </span>
      </p>
      <div ref="wordCloudContainer" class="relative w-full overflow-hidden" :style="{ height: `${wordCloudSize.height}px` }">
        <button
          v-for="item in visibleWordCloudItems"
          :key="item.key"
          :ref="(el) => setWordCloudButtonRef(item.key, el)"
          class="absolute -translate-x-1/2 -translate-y-1/2 whitespace-nowrap font-black leading-none transition-transform hover:scale-110 p-0 border-0"
          :style="{
            left: `${wordCloudPositions[item.key]?.x ?? wordCloudSize.width / 2}px`,
            top: `${wordCloudPositions[item.key]?.y ?? wordCloudSize.height / 2}px`,
            fontSize: `${item.fontSize}px`,
            color: item.color,
            opacity: wordCloudReady && item.attempts > 0 ? 1 : wordCloudReady ? 0.35 : 0,
          }"
          @click="selectedNodeId = item.key"
        >
          {{ item.name }}
        </button>
      </div>
    </div>

    <!-- Quiz Modal -->
    <div v-if="quizConceptKey" class="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
      <div class="bg-white dark:bg-[#1e2536] rounded-2xl shadow-2xl max-w-lg w-full p-7 space-y-5">
        <div v-if="quizLoading" class="text-center py-10 font-bold text-gray-400 dark:text-gray-500">문제를 불러오는 중...</div>

        <template v-else-if="quizResult">
          <div class="space-y-3">
            <p class="text-2xl font-black" :class="quizResult.is_correct ? 'text-indigo-600 dark:text-indigo-400' : 'text-rose-500 dark:text-rose-400'">
              {{ quizResult.is_correct ? '정답입니다!' : '오답이에요' }}
            </p>
            <p class="text-sm font-bold text-gray-600 dark:text-gray-300 leading-relaxed bg-gray-50 dark:bg-gray-700/50 rounded-xl p-4">
              {{ quizResult.explanation }}
            </p>
            <p class="text-xs font-bold text-indigo-500 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-900/30 rounded-xl p-3">{{ quizResult.feedback }}</p>
          </div>
          <button class="w-full py-3 bg-gray-900 dark:bg-gray-700 hover:bg-black dark:hover:bg-gray-600 text-white rounded-xl font-black" @click="closeQuiz">
            닫기
          </button>
        </template>

        <template v-else-if="quizQuestion">
          <div class="space-y-1">
            <span class="text-[11px] font-black text-indigo-500 dark:text-indigo-400 uppercase">{{ quizQuestion.concept_name }}</span>
            <p class="text-base font-bold text-gray-900 dark:text-gray-100 leading-relaxed">{{ quizQuestion.question }}</p>
          </div>
          <div class="space-y-2">
            <button
              v-for="opt in quizQuestion.options"
              :key="opt.id"
              class="w-full text-left px-4 py-3 rounded-xl border-2 font-bold text-sm transition-colors dark:text-gray-200"
              :class="selectedOptionId === opt.id ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/30' : 'border-gray-100 dark:border-gray-600 hover:border-gray-200 dark:hover:border-gray-500'"
              @click="selectedOptionId = opt.id"
            >
              {{ opt.content }}
            </button>
          </div>
          <div class="flex gap-2">
            <button class="flex-1 py-3 bg-gray-50 dark:bg-gray-700 text-gray-400 dark:text-gray-300 rounded-xl font-black" @click="closeQuiz">취소</button>
            <button
              class="flex-1 py-3 bg-indigo-600 hover:bg-indigo-700 disabled:bg-gray-200 dark:disabled:bg-gray-600 text-white rounded-xl font-black"
              :disabled="!selectedOptionId"
              @click="submitAnswer"
            >
              제출
            </button>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import api from '@/api'
import { VNetworkGraph, defineConfigs } from 'v-network-graph'
import 'v-network-graph/lib/style.css'
import { forceSimulation, forceLink, forceManyBody, forceCollide, forceCenter } from 'd3-force'
import { Radar } from 'vue-chartjs'
import {
  Chart as ChartJS,
  RadialLinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
} from 'chart.js'

ChartJS.register(RadialLinearScale, PointElement, LineElement, Filler, Tooltip)

interface NodeData {
  key: string
  name: string
  domain: string
  description: string
  mastery: number
  attempts: number
  is_unlocked: boolean
}
interface EdgeData {
  source: string
  target: string
  type: 'prerequisite' | 'related'
}
interface DomainInfo {
  label: string
  color: string
}
interface Insights {
  weakest: string | null
  hub: string | null
  next_recommended: string | null
  domain_summary: { domain: string; label: string; color: string; avg_mastery: number; coverage: number }[]
  messages: { kind: 'weakest' | 'hub' | 'next' | 'empty'; text: string }[]
}

const nodes = ref<Record<string, NodeData>>({})
const edges = ref<EdgeData[]>([])
const domains = ref<Record<string, DomainInfo>>({})
const score = ref(0)
const insights = ref<Insights | null>(null)
const loading = ref(true)
const selectedNodeId = ref<string | null>(null)
const layouts = ref<any>({ nodes: {} })
const graphRef = ref<InstanceType<typeof VNetworkGraph> | null>(null)

const selectedNode = computed(() => (selectedNodeId.value ? nodes.value[selectedNodeId.value] : null))
const insightMessages = computed(() => insights.value?.messages ?? [])

const INSIGHT_META: Record<string, { icon: string; classes: string }> = {
  weakest: { icon: '⚠️', classes: 'bg-rose-50/70 dark:bg-rose-900/30 border-rose-100 dark:border-rose-800 dark:text-rose-300' },
  hub: { icon: '🔗', classes: 'bg-amber-50/70 dark:bg-amber-900/30 border-amber-100 dark:border-amber-800 dark:text-amber-300' },
  next: { icon: '🎯', classes: 'bg-indigo-50/70 dark:bg-indigo-900/30 border-indigo-100 dark:border-indigo-800 dark:text-indigo-300' },
  empty: { icon: '✨', classes: 'bg-slate-50 dark:bg-slate-800/50 border-slate-100 dark:border-slate-700 dark:text-slate-300' },
}
const insightMeta = (kind: string) => INSIGHT_META[kind] ?? INSIGHT_META.empty
const domainSummary = computed(() => insights.value?.domain_summary ?? [])

// 분야별 이해도 레이더(스타) 차트. 축 순서는 매번 흔들리지 않도록 도메인 정의 순서로 고정한다.
const chartData = computed(() => {
  const domainKeys = Object.keys(domains.value)
  if (domainKeys.length === 0) return null
  const byDomain = Object.fromEntries(domainSummary.value.map((d) => [d.domain, d]))
  return {
    labels: domainKeys.map((k) => domains.value[k].label),
    datasets: [
      {
        label: '이해도',
        data: domainKeys.map((k) => Math.round((byDomain[k]?.avg_mastery ?? 0) * 100)),
        backgroundColor: 'rgba(79, 70, 229, 0.12)',
        borderColor: '#4F46E5',
        borderWidth: 2,
        pointBackgroundColor: domainKeys.map((k) => domains.value[k].color),
        pointBorderColor: '#fff',
        pointRadius: 4,
        pointHoverRadius: 6,
      },
    ],
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    r: {
      min: 0,
      max: 100,
      ticks: { stepSize: 25, showLabelBackdrop: false, color: '#94A3B8', font: { size: 9 } },
      grid: { color: '#E2E8F0' },
      angleLines: { color: '#E2E8F0' },
      pointLabels: { font: { size: 11, weight: 700 as const }, color: '#475569' },
    },
  },
  plugins: {
    legend: { display: false },
    tooltip: {
      callbacks: { label: (ctx: any) => ` ${ctx.label}: ${ctx.formattedValue}%` },
    },
  },
}

const domainColor = (domain: string) => domains.value[domain]?.color ?? '#94A3B8'

const hexToRgba = (hex: string, alpha: number) => {
  const h = hex.replace('#', '')
  const r = parseInt(h.substring(0, 2), 16)
  const g = parseInt(h.substring(2, 4), 16)
  const b = parseInt(h.substring(4, 6), 16)
  return `rgba(${r}, ${g}, ${b}, ${alpha.toFixed(2)})`
}

// 엣지(시냅스) 색: 출발 개념의 분야 색을 쓰고, 두 노드의 평균 이해도가 높을수록(=많이 활성화된
// 시냅스일수록) 더 밝고 선명하게, 둘 다 안 배운 상태면 거의 안 보일 만큼 옅게 표시한다.
const edgeColor = (edge: { source: string; target: string }) => {
  const source = nodes.value[edge.source]
  const target = nodes.value[edge.target]
  if (!source || !target) return 'rgba(148, 163, 184, 0.3)'
  const avgMastery = (source.mastery + target.mastery) / 2
  const opacity = 0.12 + avgMastery * 0.75
  return hexToRgba(domainColor(source.domain), opacity)
}

// 서로 다른 분야를 잇는 엣지는 점선으로, 같은 분야 안의 엣지는 실선으로 표시해 분야 경계를 드러낸다.
const edgeDasharray = (edge: { source: string; target: string }) => {
  const source = nodes.value[edge.source]
  const target = nodes.value[edge.target]
  if (source && target && source.domain !== target.domain) return '7 6'
  return '0'
}

// 노드 원 안을 채우는 내용: 학습한 개념은 이해도(%) 숫자, 안 배운 개념은 물음표
// (이모지는 SVG <text>에서 브라우저마다 깨져 보일 수 있어 일반 글자만 사용한다)
const nodeInnerLabel = (nodeId: string) => {
  const n = nodes.value[nodeId]
  if (!n) return ''
  return n.is_unlocked ? `${Math.round(n.mastery * 100)}` : '?'
}
const nodeInnerColor = (nodeId: string) => {
  const n = nodes.value[nodeId]
  if (!n) return '#94A3B8'
  return n.is_unlocked ? domainColor(n.domain) : '#CBD5E1'
}
const nodeInnerFontSize = (_nodeId: string, radius: number) => Math.max(10, Math.min(19, radius * 0.6))

// 워드클라우드: 이해도가 높을수록 글씨가 크게 보이도록 폰트 크기를 매핑 (13px ~ 50px)
// fontSize 내림차순으로 정렬해 두면, 배치 알고리즘에서 인덱스 0번이 가장 잘 아는 개념이 되고
// 그 순서대로 중심에서 바깥으로 나선형 배치를 한다.
const wordCloudItems = computed(() =>
  Object.values(nodes.value)
    .map((n) => ({
      key: n.key,
      name: n.name,
      attempts: n.attempts,
      color: domainColor(n.domain),
      fontSize: Math.round(11 + n.mastery * 19),
    }))
    .sort((a, b) => b.fontSize - a.fontSize)
)

// 창이 좁아지면 다 욱여넣는 대신 잘 아는(글씨 큰) 개념 위주로 일부만 보여준다.
// wordCloudItems가 이미 fontSize 내림차순이라 slice만 하면 항상 "가장 잘 아는 것부터" 남는다.
const wordCloudVisibleCount = computed(() => {
  const w = wordCloudSize.value.width
  const total = wordCloudItems.value.length
  if (w >= 880) return total
  if (w >= 700) return Math.min(total, 38)
  if (w >= 550) return Math.min(total, 28)
  if (w >= 420) return Math.min(total, 20)
  return Math.min(total, 14)
})
const visibleWordCloudItems = computed(() => wordCloudItems.value.slice(0, wordCloudVisibleCount.value))
const hiddenWordCloudCount = computed(() => wordCloudItems.value.length - visibleWordCloudItems.value.length)

// --- 워드클라우드 배치 (Vogel/피보나치 나선 + 충돌 시 같은 각도로 바깥으로 밀어내기) ---
const wordCloudContainer = ref<HTMLElement | null>(null)
const wordCloudPositions = ref<Record<string, { x: number; y: number }>>({})
const wordCloudSize = ref({ width: 900, height: 620 })
const wordCloudReady = ref(false)
const GOLDEN_ANGLE = 2.399963229728653

// 버튼이 실제로 DOM에 그려진 뒤의 진짜 크기(offsetWidth/Height)를 모아둔다.
// 이전엔 canvas.measureText로 폭을 "추정"했는데, 실제 <button>의 폰트 폴백/패딩과
// 어긋나서 절반 가까운 단어가 서로 겹쳤다. 추정 대신 실측을 써서 그 문제를 없앤다.
const wordCloudButtonEls: Record<string, HTMLElement> = {}
const setWordCloudButtonRef = (key: string, el: any) => {
  if (el) wordCloudButtonEls[key] = el as HTMLElement
  else delete wordCloudButtonEls[key]
}

const WORD_CLOUD_PAD = 9

const buildWordCloudLayout = (
  items: { key: string; name: string }[],
  width: number,
  height: number,
  sizes: Record<string, { w: number; h: number }>
) => {
  const cx = width / 2
  const cy = height / 2
  const placed: { x: number; y: number; w: number; h: number }[] = []
  const positions: Record<string, { x: number; y: number }> = {}

  const overlapsAny = (x: number, y: number, w: number, h: number) =>
    placed.some(
      (p) =>
        !(
          x + w / 2 + WORD_CLOUD_PAD < p.x - p.w / 2 ||
          p.x + p.w / 2 + WORD_CLOUD_PAD < x - w / 2 ||
          y + h / 2 + WORD_CLOUD_PAD < p.y - p.h / 2 ||
          p.y + p.h / 2 + WORD_CLOUD_PAD < y - h / 2
        )
    )

  // items는 fontSize 내림차순(잘 아는 개념이 먼저)이라, 큰 단어부터 중심에 놓고
  // 작은 단어를 바깥으로 보낸다. 경계 제한(타원 cap)을 두지 않고 빈 자리를 찾을 때까지
  // 아르키메데스 나선으로 계속 바깥으로 나아가므로 "자리를 못 찾아 겹친 채 포기"하는 경우가 없다.
  // (박스 안에 다 들어가도록 높이는 recomputeWordCloudLayout에서 단어 총면적에 맞춰 잡는다.)
  items.forEach((item, i) => {
    const { w, h } = sizes[item.key] ?? { w: 60, h: 24 }

    let angle = i * GOLDEN_ANGLE // 시작 방향을 단어마다 흩어 첫 충돌을 줄인다
    let radius = 0
    let x = cx
    let y = cy
    let guard = 0
    while (overlapsAny(x, y, w, h) && guard < 8000) {
      angle += 0.25
      radius += 1.5 // 촘촘한 나선 — 빈틈을 빠짐없이 훑어 가장 가까운 빈 자리를 찾는다
      x = cx + radius * Math.cos(angle)
      y = cy + radius * Math.sin(angle)
      guard++
    }

    placed.push({ x, y, w, h })
    positions[item.key] = { x, y }
  })

  return positions
}

const recomputeWordCloudLayout = async () => {
  const width = wordCloudContainer.value?.clientWidth || wordCloudSize.value.width

  // visibleWordCloudItems가 바뀌었을 수 있으니, 새 버튼들이 DOM에 실제로 그려진 뒤에 측정한다.
  await nextTick()
  const sizes: Record<string, { w: number; h: number }> = {}
  let totalArea = 0
  visibleWordCloudItems.value.forEach((item) => {
    const el = wordCloudButtonEls[item.key]
    const s = el
      ? { w: el.offsetWidth + 10, h: el.offsetHeight + 6 }
      : { w: item.name.length * item.fontSize * 0.62 + 16, h: item.fontSize * 1.4 }
    sizes[item.key] = s
    totalArea += (s.w + WORD_CLOUD_PAD) * (s.h + WORD_CLOUD_PAD)
  })

  // 나선은 중심 기준 원형으로 채워지므로, 단어 총면적(여백 포함)을 담을 원의 지름을 높이로 잡는다.
  // 1.5배 여유를 둬 나선이 박스 밖으로 새지 않게 하고(겹침 없이 다 들어가도록), 300~720px로 제한한다.
  const packRadius = Math.sqrt((totalArea * 1.5) / Math.PI)
  const height = Math.max(300, Math.min(720, Math.round(packRadius * 2 + 24)))
  wordCloudSize.value = { width, height }

  wordCloudPositions.value = buildWordCloudLayout(visibleWordCloudItems.value, width, height, sizes)
  wordCloudReady.value = true
}

let resizeTimer: ReturnType<typeof setTimeout> | undefined
const handleWindowResize = () => {
  clearTimeout(resizeTimer)
  resizeTimer = setTimeout(() => {
    recomputeWordCloudLayout()
    graphRef.value?.fitToContents()
  }, 150)
}

// --- 선택한 개념의 실제 풀이 기록 (DB의 QuizAttempt -> 세부 weakness 목록) ---
const conceptHistory = ref<{ question_id: number; weakness: string; level: number; is_correct: boolean }[]>([])
const historyLoading = ref(false)

watch(selectedNodeId, async (key) => {
  conceptHistory.value = []
  if (!key || !nodes.value[key]?.is_unlocked) return
  historyLoading.value = true
  try {
    const { data } = await api.get('/neuromap/api/concept/history/', { params: { concept: key } })
    conceptHistory.value = data.items
  } finally {
    historyLoading.value = false
  }
})

// --- 선택한 개념과 매칭된 추천 영상 타임라인 (지정 재생목록 자막 -> 키워드 매칭 결과) ---
interface ConceptVideo {
  video_id: string
  video_title: string
  start_seconds: number
  end_seconds: number
  point: string
}
const conceptVideos = ref<ConceptVideo[]>([])
const videosLoading = ref(false)
const playingVideo = ref<ConceptVideo | null>(null)

watch(selectedNodeId, async (key) => {
  conceptVideos.value = []
  playingVideo.value = null
  if (!key) return
  videosLoading.value = true
  try {
    const { data } = await api.get('/neuromap/api/concept/videos/', { params: { concept: key } })
    conceptVideos.value = data.items
    playingVideo.value = data.items[0] ?? null
  } finally {
    videosLoading.value = false
  }
})

// 새 창 대신 모달 안에서 그 구간만 바로 재생 (end로 구간 끝나면 멈춤)
const embedUrl = (video: ConceptVideo) =>
  `https://www.youtube.com/embed/${video.video_id}?start=${video.start_seconds}&end=${video.end_seconds}&autoplay=1&rel=0`

const formatTimestamp = (totalSeconds: number) => {
  const m = Math.floor(totalSeconds / 60)
  const s = totalSeconds % 60
  return `${m}:${String(s).padStart(2, '0')}`
}

const nodeRoleBadges = (key: string) => {
  const badges: string[] = []
  if (insights.value?.weakest === key) badges.push('가장 취약한 영역')
  if (insights.value?.hub === key) badges.push('보완하면 파급효과가 큰 영역')
  if (insights.value?.next_recommended === key) badges.push('다음 학습 추천')
  return badges
}

const graphNodes = computed(() => {
  const result: Record<string, any> = {}
  for (const [key, n] of Object.entries(nodes.value)) {
    result[key] = { ...n, name: n.name }
  }
  return result
})

const graphEdges = computed(() => {
  const result: Record<string, any> = {}
  edges.value.forEach((e, i) => {
    result[`e${i}`] = { source: e.source, target: e.target, type: e.type }
  })
  return result
})

const fetchGraph = async () => {
  loading.value = true
  const { data } = await api.get('/neuromap/api/')
  nodes.value = data.nodes
  edges.value = data.links
  domains.value = data.domains
  score.value = data.score
  insights.value = data.insights
  runLayout()
  loading.value = false
  await nextTick()
  recomputeWordCloudLayout()
}

const runLayout = () => {
  // 시뮬레이션 노드에 실제 노드 반지름(configs와 동일 공식)과 이름을 함께 싣는다 —
  // 충돌 반경을 노드 크기 + 라벨 폭까지 고려해 노드 원과 이름이 서로 겹치지 않도록 하기 위함.
  const nodeRadius = (n: NodeData) => (n.is_unlocked ? 18 + n.mastery * 22 : 16)
  const simNodes = Object.entries(nodes.value).map(([id, n]) => ({
    id,
    name: n.name,
    r: nodeRadius(n),
    x: (Math.random() - 0.5) * 600,
    y: (Math.random() - 0.5) * 600,
  }))
  const simLinks = edges.value.map((e) => ({ source: e.source, target: e.target }))

  // 라벨(개념 이름)은 노드 아래(south)에 그려지고 폰트는 그래프 좌표계에서 약 12단위.
  // 한글 한 글자 폭을 ~12단위로 보고 '라벨 절반폭 + 여백'을 확보해, 가로로 인접한 이름끼리
  // 겹치지 않게 한다. 노드 반지름이 더 큰(이해도 높은) 노드는 그만큼 더 넓게 벌린다.
  const LABEL_FONT_UNIT = 12
  const collideRadius = (d: any) => {
    const labelHalfWidth = (d.name.length * LABEL_FONT_UNIT) / 2
    return Math.max(d.r + 18, labelHalfWidth + 22, 70)
  }

  const simulation = forceSimulation(simNodes as any)
    .force('link', forceLink(simLinks).id((d: any) => d.id).distance(135).strength(0.4))
    .force('charge', forceManyBody().strength(-1200))
    .force('collide', forceCollide().radius(collideRadius).iterations(8))
    .force('center', forceCenter(0, 0))
    .stop()

  for (let i = 0; i < 800; ++i) simulation.tick()

  const newLayouts: any = { nodes: {} }
  simNodes.forEach((n: any) => {
    newLayouts.nodes[n.id] = { x: n.x, y: n.y }
  })
  layouts.value = newLayouts

  nextTick(() => {
    graphRef.value?.fitToContents()
    setTimeout(() => graphRef.value?.fitToContents(), 120)
  })
}

const configs = defineConfigs({
  view: { zoomEnabled: true, panEnabled: true, minZoom: 0.1, maxZoom: 3, autoPanAndZoomOnLoad: 'fit-content' },
  node: {
    selectable: true,
    normal: {
      type: 'circle',
      radius: (node: any) => (node.is_unlocked ? 18 + node.mastery * 22 : 16),
      color: (node: any) => (node.is_unlocked ? '#FFFFFF' : '#F1F5F9'),
      strokeWidth: (node: any) => (node.is_unlocked ? 8 : 4),
      strokeColor: (node: any) => domainColor(node.domain),
      strokeDasharray: (node: any) => (node.is_unlocked ? '0' : '3 3'),
    },
    hover: { color: '#F8FAFC' },
    label: {
      visible: true,
      fontSize: 12,
      fontWeight: '900',
      color: (node: any) => (node.is_unlocked ? '#1E293B' : '#94A3B8'),
      direction: 'south',
      margin: 4,
      background: { visible: true, color: 'rgba(255,255,255,0.9)', padding: { vertical: 2, horizontal: 6 }, borderRadius: 6 },
    },
  },
  edge: {
    normal: {
      color: (edge: any) => edgeColor(edge),
      width: (edge: any) => (edge.type === 'prerequisite' ? 3 : 2),
      dasharray: (edge: any) => edgeDasharray(edge),
    },
    hover: { color: '#818CF8', width: 4 },
    marker: {
      target: {
        type: (edge: any) => (edge.type === 'prerequisite' ? 'arrow' : 'none'),
        width: 6,
        height: 6,
        color: (edge: any) => edgeColor(edge),
      },
    },
  },
})

const eventHandlers = {
  'node:click': ({ node }: any) => {
    selectedNodeId.value = node
  },
}

// --- Quiz modal ---
const quizConceptKey = ref<string | null>(null)
const quizLoading = ref(false)
const quizQuestion = ref<any>(null)
const selectedOptionId = ref<number | null>(null)
const quizResult = ref<any>(null)

const openQuiz = async (conceptKey: string) => {
  quizConceptKey.value = conceptKey
  quizLoading.value = true
  quizQuestion.value = null
  quizResult.value = null
  selectedOptionId.value = null
  const { data } = await api.get('/neuromap/api/quiz/question/', { params: { concept: conceptKey } })
  quizQuestion.value = data
  quizLoading.value = false
}

const submitAnswer = async () => {
  const { data } = await api.post('/neuromap/api/quiz/answer/', { option_id: selectedOptionId.value })
  quizResult.value = data
}

const closeQuiz = async () => {
  quizConceptKey.value = null
  await fetchGraph()
}

onMounted(() => {
  fetchGraph()
  window.addEventListener('resize', handleWindowResize)
})
onUnmounted(() => window.removeEventListener('resize', handleWindowResize))
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #e2e8f0;
  border-radius: 10px;
}

.dark .custom-scrollbar::-webkit-scrollbar-thumb {
  background: #374151;
}
</style>
