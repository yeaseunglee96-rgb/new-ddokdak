<template>
  <div class="max-w-7xl mx-auto space-y-8 py-6 animate-fade-in">
    <div class="flex flex-col md:flex-row justify-between items-end gap-4 px-2">
      <div class="space-y-2">
        <h1 class="text-4xl font-black text-gray-900 tracking-tight">금융신경망</h1>
        <p class="text-lg font-bold text-gray-500">당신의 금융 지식이 어떻게 연결되어 있는지 보여줍니다.</p>
      </div>
      <button @click="startSimulation" class="px-5 py-2.5 bg-white border-2 border-gray-100 rounded-xl text-sm font-black text-gray-600 hover:bg-gray-50 hover:border-gray-200 transition-all shadow-sm flex items-center gap-2">
        <span>🔄</span> 그래프 다시 정렬
      </button>
    </div>

    <!-- Overall Status Header -->
    <div class="toss-card bg-white border border-gray-100 p-8 md:p-10 flex flex-col md:flex-row items-center justify-between overflow-hidden relative shadow-lg shadow-indigo-100/50">
      <div class="absolute inset-0 bg-gradient-to-r from-indigo-50/50 to-white/20 pointer-events-none"></div>
      <div class="space-y-5 z-10 w-full md:w-2/3">
        <div class="flex items-center gap-3">
          <span class="px-3 py-1 bg-indigo-100 text-indigo-600 rounded-full text-[11px] font-black uppercase tracking-widest">지식 이해도</span>
        </div>
        <div class="flex items-baseline gap-1">
          <span class="text-6xl font-black tracking-tighter text-indigo-600">{{ (knowledgeScore * 100).toFixed(0) }}</span>
          <span class="text-3xl text-indigo-300 font-black">%</span>
        </div>
        <div class="bg-gray-50/80 p-5 rounded-2xl border border-gray-100 backdrop-blur-sm">
          <h4 class="text-[15px] font-black text-gray-900 mb-1 flex items-center gap-2"><span>💬</span> 똑디의 코멘트</h4>
          <p class="text-gray-600 font-bold leading-relaxed text-sm">
            {{ insightBody }}
          </p>
        </div>
      </div>
      <div class="relative z-10 hidden md:flex items-center justify-center">
        <div class="w-48 h-48 rounded-full border-[8px] border-indigo-50 flex items-center justify-center text-7xl shadow-xl bg-white animate-float">
          📊
        </div>
      </div>
    </div>

    <!-- Interactive Knowledge Graph -->
    <div class="grid grid-cols-1 lg:grid-cols-4 gap-6 h-[850px]">
      <!-- Graph View -->
      <div class="lg:col-span-3 toss-card !p-0 overflow-hidden bg-[#F8FAFC] border-2 border-gray-100 relative shadow-inner flex flex-col">
        <!-- Dot Pattern Background -->
        <div class="absolute inset-0 opacity-[0.03] pointer-events-none" style="background-image: radial-gradient(#000 2px, transparent 0); background-size: 30px 30px;"></div>
        
        <div v-if="loading" class="absolute inset-0 z-20 bg-white/80 backdrop-blur-sm flex flex-col items-center justify-center space-y-4">
           <div class="animate-spin text-5xl text-indigo-500 font-black">🌀</div>
           <p class="text-indigo-600 font-black tracking-widest text-sm animate-pulse">그래프 정렬 중...</p>
        </div>
        
        <v-network-graph
          v-if="Object.keys(nodes).length > 0"
          :nodes="nodes"
          :edges="edges"
          v-model:layouts="layouts"
          :configs="configs"
          :event-handlers="eventHandlers"
          class="w-full h-full cursor-grab active:cursor-grabbing relative z-10"
        />

        <!-- Legend Overlay -->
        <div class="absolute bottom-6 left-6 p-5 bg-white/95 backdrop-blur-md shadow-xl rounded-2xl border border-gray-100 flex flex-col gap-4 z-20 pointer-events-none">
          <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest">이해도</p>
          <div class="flex flex-col gap-3">
            <div class="flex items-center gap-3"><div class="w-5 h-5 rounded-full border-[5px] border-[#4F46E5] bg-white shadow-sm shadow-indigo-200"></div><span class="text-xs font-bold text-gray-700">완전 이해 (80%↑)</span></div>
            <div class="flex items-center gap-3"><div class="w-5 h-5 rounded-full border-[5px] border-[#38BDF8] bg-white shadow-sm shadow-sky-100"></div><span class="text-xs font-bold text-gray-700">학습 중 (40%↑)</span></div>
            <div class="flex items-center gap-3"><div class="w-5 h-5 rounded-full border-[5px] border-[#CBD5E1] bg-white"></div><span class="text-xs font-bold text-gray-700">기초 단계</span></div>
            <div class="flex items-center gap-3"><div class="w-5 h-5 rounded-full border-[3px] border-dashed border-gray-300 bg-gray-50"></div><span class="text-xs font-bold text-gray-400">학습 필요</span></div>
          </div>
        </div>
      </div>

      <!-- Detail View -->
      <div class="toss-card flex flex-col h-full transition-all relative overflow-hidden bg-white border-2" :class="selectedNode ? 'border-indigo-500 shadow-2xl' : 'border-dashed border-gray-200'">
        <div v-if="selectedNode" class="space-y-6 animate-fade-in h-full flex flex-col relative z-10">
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <span class="text-[10px] font-black text-indigo-600 bg-indigo-50 border border-indigo-100 px-3 py-1.5 rounded-xl uppercase tracking-widest">{{ selectedNode.category }}</span>
              <span v-if="!selectedNode.is_unlocked" class="text-[10px] font-black bg-red-50 text-red-500 px-3 py-1.5 rounded-xl border border-red-100">학습 필요</span>
            </div>
            <h2 class="text-3xl font-black text-gray-900 leading-tight" :class="{'text-gray-400': !selectedNode.is_unlocked}">{{ selectedNode.name }}</h2>
          </div>

          <div class="space-y-6 flex-1 overflow-y-auto pr-2 custom-scrollbar">
            <div class="bg-gray-50 p-6 rounded-2xl border border-gray-100">
              <p class="text-[14px] font-bold text-gray-600 leading-relaxed">{{ selectedNode.description || '이 개념에 대한 설명을 준비 중입니다.' }}</p>
            </div>

            <div v-if="selectedNode.is_unlocked" class="grid grid-cols-2 gap-3">
              <div class="bg-indigo-50/50 p-5 rounded-2xl border border-indigo-100 flex flex-col items-center justify-center">
                <p class="text-[10px] font-black text-indigo-400 uppercase mb-1 tracking-widest">나의 이해도</p>
                <p class="text-3xl font-black text-indigo-600">{{ (selectedNode.mastery * 100).toFixed(0) }}<span class="text-sm ml-0.5">%</span></p>
              </div>
              <div class="bg-gray-50 p-5 rounded-2xl border border-gray-100 flex flex-col items-center justify-center">
                <p class="text-[10px] font-black text-gray-400 uppercase mb-1 tracking-widest">퀴즈 풀이 횟수</p>
                <p class="text-3xl font-black text-gray-700">{{ selectedNode.attempts }}<span class="text-sm ml-0.5">회</span></p>
              </div>
            </div>

            <div class="space-y-3">
              <h4 class="text-sm font-black text-gray-900 flex items-center gap-2">
                <span>💡</span> 보완 가이드
              </h4>
              <div class="bg-white border-2 p-5 rounded-2xl" :class="getCoachingColor(selectedNode)">
                <p class="text-[13px] font-bold text-gray-700 leading-relaxed">"{{ getCoachingMessage }}"</p>
              </div>
            </div>
          </div>

          <div class="pt-4 border-t border-gray-100 flex flex-col gap-3 bg-white">
            <button @click="$router.push('/quiz')" class="w-full py-4 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-black shadow-lg shadow-indigo-200 transition-all active:scale-95" :class="{'opacity-70 grayscale': selectedNode.mastery >= 0.8}">
              {{ selectedNode.is_unlocked ? '퀴즈 다시 풀기' : '이 개념 학습 시작하기' }}
            </button>
            <button @click="selectedNodeId = null" class="w-full py-3 text-sm font-bold text-gray-400 hover:bg-gray-50 rounded-xl transition-colors">차트 닫기</button>
          </div>
        </div>

        <div v-else class="h-full flex flex-col items-center justify-center text-center space-y-6 px-8">
          <div class="text-6xl text-gray-200 animate-bounce">📈</div>
          <div class="space-y-2">
            <p class="text-lg font-black text-gray-600">노드를 클릭하여 확인하세요</p>
            <p class="text-sm font-bold text-gray-400 leading-relaxed">지도 위의 노드를 클릭하면<br/>해당 영역의 상세 정보를 볼 수 있습니다.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '@/api'
import { VNetworkGraph, defineConfigs } from 'v-network-graph'
import 'v-network-graph/lib/style.css'
import { forceSimulation, forceLink, forceManyBody, forceCollide, forceCenter } from 'd3-force'

const nodes = ref<any>({})
const edges = ref<any>({})
const layouts = ref<any>({ nodes: {} })
const knowledgeScore = ref(0)
const loading = ref(true)
const selectedNodeId = ref<string | null>(null)

const selectedNode = computed(() => selectedNodeId.value ? nodes.value[selectedNodeId.value] : null)

const fetchGraph = async () => {
  try {
    const response = await api.get('/graph/api/')
    nodes.value = response.data.nodes
    
    const links = response.data.links
    const formattedEdges: any = {}
    links.forEach((link: any, index: number) => {
      formattedEdges[`edge${index}`] = { source: link.source, target: link.target, type: link.type }
    })
    edges.value = formattedEdges
    knowledgeScore.value = response.data.score

    // 레이아웃 계산
    startSimulation()

  } catch (error) {
    console.error('Graph fetch failed', error)
  } finally {
    loading.value = false
  }
}

// D3 Force Simulation (단일 렌더링으로 겹침 완벽 방지)
const startSimulation = () => {
  const graphNodes = Object.keys(nodes.value).map((id: string) => ({ 
    id, 
    x: (Math.random() - 0.5) * 400,
    y: (Math.random() - 0.5) * 400 
  }))
  
  const graphLinks = Object.values(edges.value).map((e: any) => ({ source: e.source, target: e.target }))

  // 물리 엔진 설정 후 자동 애니메이션(tick)을 정지시킵니다.
  const simulation = forceSimulation(graphNodes as any)
    .force('link', forceLink(graphLinks).id((d: any) => d.id).distance(150)) // 선 길이 확보
    .force('charge', forceManyBody().strength(-3000)) // 노드끼리 아주 강하게 밀어내기 (글자 안겹치게)
    .force('collide', forceCollide().radius(70).iterations(3)) // 충돌 반경 크게 설정
    .force('center', forceCenter(0, 0)) // 중앙으로 모으기
    .stop()

  // 브라우저 렌더링 전, 백그라운드에서 레이아웃을 300번 연산하여 최종 위치를 찾습니다. (수 밀리초 소요)
  for (let i = 0; i < 300; ++i) {
    simulation.tick()
  }

  // 계산된 최종 위치를 뷰(Vue)에 한 번만 적용합니다. (화면 깜빡임 방지)
  const newLayouts = { nodes: {} as any }
  graphNodes.forEach((node: any) => {
    newLayouts.nodes[node.id] = { x: node.x, y: node.y }
  })
  layouts.value = newLayouts
}

// Graph Visual Configurations
const configs = defineConfigs({
  view: {
    zoomEnabled: true,
    panEnabled: true,
    minZoom: 0.1,
    maxZoom: 3.0,
    autoPanAndZoomOnLoad: 'fit-content'
  },
  node: {
    selectable: true,
    normal: {
      type: 'circle',
      radius: (node: any) => node.is_unlocked ? 28 : 22,
      color: '#FFFFFF',
      strokeWidth: (node: any) => node.is_unlocked ? 6 : 3,
      strokeColor: (node: any) => {
        if (!node.is_unlocked) return '#CBD5E1'
        if (node.mastery >= 0.8) return '#4F46E5'
        if (node.mastery >= 0.4) return '#38BDF8'
        return '#94A3B8'
      },
      strokeDasharray: (node: any) => node.is_unlocked ? '0' : '4 4'
    },
    hover: {
      color: '#F8FAFC',
      radius: (node: any) => node.is_unlocked ? 32 : 26,
    },
    label: {
      visible: true,
      fontFamily: 'Pretendard, sans-serif',
      fontSize: 16,
      fontWeight: '900',
      color: (node: any) => node.is_unlocked ? '#1E293B' : '#94A3B8',
      margin: 6,
      direction: 'south',
      background: {
        visible: true,
        color: 'rgba(255, 255, 255, 0.9)', // 텍스트 뒷배경 불투명하게 처리하여 선명도 상승
        padding: { vertical: 4, horizontal: 8 },
        borderRadius: 8,
      }
    }
  },
  edge: {
    normal: {
      color: '#CBD5E1',
      width: (edge: any) => edge.type === 'includes' ? 3 : 2,
      dasharray: (edge: any) => edge.type === 'related' ? '8 8' : '0',
      type: 'curve' // 곡선 처리로 부드러운 느낌 추가
    },
    hover: {
      color: '#818CF8',
      width: 4
    },
    marker: {
      target: {
        type: 'arrow',
        width: 8,
        height: 8,
        color: '#94A3B8'
      }
    }
  }
})

const eventHandlers = {
  'node:click': ({ node }: any) => {
    selectedNodeId.value = node
  }
}

// Insight Logic
const insightBody = computed(() => {
  const nodesArr = Object.values(nodes.value) as any[]
  if (nodesArr.length === 0) return "데이터를 불러오는 중입니다."
  
  const unlocked = nodesArr.filter(n => n.is_unlocked)
  const locked = nodesArr.filter(n => !n.is_unlocked)
  
  if (unlocked.length === 0) {
    return "아직 정복한 지식이 없습니다. 퀴즈를 풀고 지식 지도를 밝혀보세요!"
  }
  
  const weakNode = unlocked.sort((a, b) => a.mastery - b.mastery)[0]
  if (locked.length > 0 && weakNode && weakNode.mastery > 0.6) {
    return `기존 지식이 탄탄합니다. 이제 새로운 영역인 '${locked[0].name}' 개념에 도전해 영역을 넓혀보세요.`
  } else if (weakNode) {
    return `현재 가장 보완이 필요한 부분은 '${weakNode.name}' 입니다. 퀴즈를 통해 기초 공사를 튼튼히 다지세요.`
  }
  
  return "꾸준한 학습으로 금융 지식 로드맵을 완성해 보세요."
})

const getCoachingColor = (node: any) => {
  if (!node.is_unlocked) return 'border-gray-200'
  if (node.mastery >= 0.8) return 'border-indigo-500'
  if (node.mastery >= 0.4) return 'border-sky-400'
  return 'border-slate-300'
}

const getCoachingMessage = computed(() => {
  if (!selectedNode.value) return ""
  if (!selectedNode.value.is_unlocked) return "이 개념은 아직 학습하지 않았습니다. 관련 퀴즈를 풀고 잠금을 해제하세요!"
  
  const m = selectedNode.value.mastery
  if (m >= 0.8) return "이 개념은 완벽히 이해하셨네요! 연결된 다른 노드들을 공략하여 지식의 스펙트럼을 넓혀보세요."
  if (m >= 0.4) return "절반 이상 이해했습니다! 정답률을 조금만 더 높이면 완벽히 내 것으로 만들 수 있습니다."
  return "오답률이 높습니다. 설명 텍스트를 다시 한 번 읽어보고 기초 퀴즈에 재도전해 보세요."
})

onMounted(fetchGraph)
</script>

<style scoped>
.animate-float {
  animation: float 6s ease-in-out infinite;
}
@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-15px); }
}

.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #E2E8F0;
  border-radius: 10px;
}
</style>
