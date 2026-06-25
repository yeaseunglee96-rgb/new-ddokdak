<template>
  <div class="space-y-6">
    <!-- 검색 영역 -->
    <div class="toss-card !p-6 space-y-4">
      <div class="flex flex-col md:flex-row gap-3">
        <input
          v-model="addressQuery"
          @keyup.enter="searchByAddress"
          type="text"
          :placeholder="targetBankName
            ? `위치를 입력하면 그 주변 ${targetBankName} 지점을 찾습니다 (예: 강남역)`
            : '주소 또는 장소를 입력하세요 (예: 서울 강남구 / 강남역)'"
          class="toss-input flex-1"
        />
        <div class="flex gap-3">
          <button
            type="button"
            @click="searchByAddress"
            :disabled="loading"
            class="bg-primary text-white font-black px-6 py-3 rounded-2xl shadow-lg shadow-primary/20 hover:scale-105 active:scale-95 transition-all disabled:opacity-50 disabled:hover:scale-100 whitespace-nowrap"
          >
            주소 검색
          </button>
          <button
            type="button"
            @click="searchByCurrentLocation"
            :disabled="loading"
            class="bg-secondary text-white font-black px-6 py-3 rounded-2xl shadow-lg shadow-secondary/20 hover:scale-105 active:scale-95 transition-all disabled:opacity-50 disabled:hover:scale-100 whitespace-nowrap"
          >
            📍 현재 위치
          </button>
        </div>
      </div>
      <div class="flex items-center gap-3">
        <label class="text-sm font-bold text-gray-400">검색 반경</label>
        <select v-model.number="radius" class="toss-input !w-auto !py-2" @change="research">
          <option v-for="r in RADIUS_OPTIONS" :key="r" :value="r">
            {{ r < 1000 ? r + 'm' : r / 1000 + 'km' }}
          </option>
        </select>
        <span v-if="centerLabel" class="text-sm font-bold text-gray-500 ml-auto truncate">
          기준 위치: <span class="text-primary">{{ centerLabel }}</span>
        </span>
      </div>
    </div>

    <!-- 은행 검색 오류 -->
    <div v-if="error" class="bg-red-50 border-2 border-red-200 rounded-2xl p-5 text-center">
      <p class="font-bold text-red-600">⚠️ {{ error }}</p>
    </div>

    <!-- 경로 안내 영역 (요약 카드 / 로딩 / 오류 / 안내문구) — 지도를 가리지 않도록 상단 배치 -->
    <div v-if="routeLoading" class="toss-card !p-5 flex items-center gap-3 !bg-primary-light !border-primary/30">
      <span class="w-3 h-3 rounded-full bg-primary animate-ping"></span>
      <p class="font-black text-primary-dark">선택한 은행까지의 경로를 조회하고 있습니다...</p>
    </div>

    <div v-else-if="routeError" class="bg-red-50 border-2 border-red-200 rounded-2xl p-5 text-center">
      <p class="font-bold text-red-600">🚗 {{ routeError }}</p>
    </div>

    <div v-else-if="routeSummary && selectedBank" class="toss-card !p-6 !bg-secondary-light !border-secondary/30">
      <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div class="space-y-1 min-w-0">
          <p class="text-xs font-black text-secondary uppercase tracking-widest">자동차 경로</p>
          <p class="font-black text-gray-900 truncate">
            {{ centerLabel || '현재 위치' }} <span class="text-primary">→</span> {{ selectedBank.name }}
          </p>
        </div>
        <div class="flex items-center gap-4 flex-shrink-0">
          <div class="text-center">
            <p class="text-[10px] font-black text-gray-400 uppercase">거리</p>
            <p class="text-lg font-black text-primary">{{ formatDistance(routeSummary.distance) }}</p>
          </div>
          <div class="text-center">
            <p class="text-[10px] font-black text-gray-400 uppercase">소요</p>
            <p class="text-lg font-black text-primary">{{ formatDuration(routeSummary.duration) }}</p>
          </div>
          <div class="text-center">
            <p class="text-[10px] font-black text-gray-400 uppercase">통행료</p>
            <p class="text-lg font-black text-gray-700">{{ formatFare(routeSummary.fare) ?? '정보 없음' }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 검색 완료 안내 문구 (경로 미조회 상태) -->
    <div v-else-if="searched && banks.length > 0" class="bg-primary-light/60 border border-primary/20 rounded-2xl px-5 py-3">
      <p class="text-sm font-bold text-primary-dark text-center">
        🚗 은행 마커 또는 "경로 안내" 버튼을 선택하면 해당 은행까지의 자동차 경로가 표시됩니다.
      </p>
    </div>

    <!-- 콘텐츠: 결과 목록 + 지도 -->
    <div class="grid grid-cols-1 lg:grid-cols-[380px_1fr] gap-6">
      <!-- 결과 목록 (데스크톱 좌측 / 모바일 지도 아래) -->
      <div class="order-2 lg:order-1 space-y-3">
        <div class="flex items-center justify-between px-1">
          <h2 class="text-lg font-black text-gray-900">{{ targetBankName ? `${targetBankName} 지점` : '검색 결과' }}</h2>
          <span v-if="banks.length" class="text-sm font-bold text-gray-400">{{ banks.length }}곳</span>
        </div>

        <!-- 로딩 -->
        <div v-if="loading" class="space-y-3">
          <div v-for="i in 4" :key="i" class="h-28 bg-gray-100 animate-pulse rounded-2xl"></div>
        </div>

        <!-- 빈 결과 안내 -->
        <div v-else-if="searched && banks.length === 0" class="toss-card py-16 text-center">
          <p class="text-gray-400 font-black whitespace-pre-line">{{ emptyMessage }}</p>
        </div>

        <!-- 결과 카드 목록 -->
        <div v-else class="space-y-3 lg:max-h-[640px] lg:overflow-y-auto custom-scrollbar lg:pr-1">
          <div
            v-for="bank in banks"
            :key="bank.id"
            @click="focusBank(bank)"
            :class="[
              'toss-card !p-5 transition-all cursor-pointer',
              selectedId === bank.id ? '!border-primary ring-2 ring-primary/20' : 'hover:!border-primary/40',
            ]"
          >
            <div class="flex justify-between items-start gap-3">
              <div class="space-y-1 min-w-0">
                <h3 class="font-black text-gray-900 truncate">{{ bank.name }}</h3>
                <p class="text-sm font-medium text-gray-500 truncate">{{ bank.address }}</p>
              </div>
              <span class="flex-shrink-0 text-sm font-black text-primary bg-primary-light px-3 py-1 rounded-full">
                {{ formatDistance(bank.distance) }}
              </span>
            </div>
            <div class="mt-4 flex items-center justify-between">
              <span class="text-xs font-black text-gray-400">지도에서 보기</span>
              <button
                type="button"
                @click.stop="requestRoute(bank)"
                :disabled="routeLoading"
                class="text-xs font-black text-white bg-primary px-4 py-2 rounded-xl hover:scale-105 active:scale-95 transition-all disabled:opacity-50 disabled:hover:scale-100"
              >
                🚗 경로 안내
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 지도 (데스크톱 우측 / 모바일 상단) -->
      <div class="order-1 lg:order-2 relative">
        <div ref="mapEl" :class="['w-full rounded-3xl overflow-hidden border border-gray-100 shadow-sm bg-gray-100', mapHeightClass]"></div>
        <!-- 지도 로딩 오버레이 -->
        <div v-if="mapLoading" class="absolute inset-0 flex items-center justify-center bg-gray-50/80 rounded-3xl">
          <p class="font-black text-gray-400 animate-pulse">지도를 불러오는 중...</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { loadKakaoMaps } from '@/utils/kakaoMap'
import api from '@/api'

// compact: 임베드(상세 페이지) 시 지도 높이를 낮춰 페이지에 자연스럽게 녹인다.
// bankName: 지정 시 해당 은행(예: '국민은행') 지점만 키워드로 검색한다(상세 페이지용).
// autoLocate: 마운트 시 사용자의 현재 위치를 기준으로 검색한다(거부/실패 시 역삼 기본).
// minResults: 최소 표시 지점 수. 부족하면 검색 반경을 단계적으로 넓혀 재검색한다.
const props = defineProps<{
  compact?: boolean
  bankName?: string
  autoLocate?: boolean
  minResults?: number
}>()
const mapHeightClass = computed(() =>
  props.compact ? 'h-[360px] lg:h-[480px]' : 'h-[420px] lg:h-[640px]',
)
// 검색 대상 은행명(공백 정리). 없으면 빈 문자열 → 모든 은행(BK9) 검색.
const targetBankName = computed(() => (props.bankName || '').trim())
// 빈 결과 안내 문구 — 은행 지정 검색이면 해당 은행 기준으로 안내.
const emptyMessage = computed(() =>
  targetBankName.value
    ? `주변에 '${targetBankName.value}' 지점이 없습니다.\n인터넷전문은행이거나 검색 반경 밖일 수 있어요. 반경을 넓히거나 다른 위치로 검색해 보세요.`
    : '주변에 은행이 없습니다.\n검색 반경을 넓히거나 다른 위치로 검색해 보세요.',
)

// --- 상수 ----------------------------------------------------------------
// 출발지 고정값(F1306-2). 위도/경도를 명확한 키로 관리.
const MULTICAMPUS_YEOKSAM = {
  name: '멀티캠퍼스 역삼',
  latitude: 37.5012743,
  longitude: 127.039585,
}
const SEARCH_RADIUS = 2000 // m — 기본 검색 반경(2km). Kakao 허용 0~20000
const RADIUS_OPTIONS = [500, 1000, 2000, 3000, 5000, 10000, 20000]
const DEFAULT_CENTER = { lat: MULTICAMPUS_YEOKSAM.latitude, lng: MULTICAMPUS_YEOKSAM.longitude }
const BANK_CATEGORY_CODE = 'BK9' // Kakao Local 은행 카테고리 코드
const ROUTE_COLOR = '#7F77DD' // FinGuard 대표색(--color-primary)

// ATM·무인점포 등 '상품 상담 불가' 지점은 검색/경로에서 제외 (place_name·category_name 기준)
const ATM_EXCLUDE_RE = /ATM|자동화|입출금|365|무인/i
function isConsultableBranch(p: any): boolean {
  const text = `${p?.place_name ?? ''} ${p?.category_name ?? ''}`
  return !ATM_EXCLUDE_RE.test(text)
}
// 출발지(현재 위치) 배지 HTML
function originBadge(label: string): string {
  return `<div style="background:#534AB7;color:#fff;padding:4px 9px;border-radius:9px;font-size:11px;font-weight:800;white-space:nowrap;box-shadow:0 2px 6px rgba(83,74,183,.4);">🚩 출발: ${label}</div>`
}

interface BankResult {
  id: string
  name: string
  address: string // 도로명 우선, 없으면 지번
  phone: string
  lat: number
  lng: number
  distance: number // m (직선거리)
}
interface RouteSummary {
  distance: number // m
  duration: number // s
  fare: { taxi?: number; toll?: number } | null
}

// --- 상태 ----------------------------------------------------------------
const mapEl = ref<HTMLElement | null>(null)
const addressQuery = ref('')
const radius = ref(SEARCH_RADIUS)
const banks = ref<BankResult[]>([])
const selectedId = ref<string | null>(null)
const selectedBank = ref<BankResult | null>(null)
const loading = ref(false)
const mapLoading = ref(true)
const error = ref('')
const searched = ref(false)
const centerLabel = ref('')
// 경로 안내 상태
const routeLoading = ref(false)
const routeError = ref('')
const routeSummary = ref<RouteSummary | null>(null)

// Kakao 객체(반응형 불필요 → 일반 변수)
let kakao: any = null
let map: any = null
let places: any = null
let geocoder: any = null
let infowindow: any = null
let centerMarker: any = null // 검색 기준 위치(이동)
let originOverlay: any = null // 출발지 멀티캠퍼스 역삼(고정) — 은행 마커 배열과 분리 관리
let routePolyline: any = null // 현재 경로 1개만 보관
let bankMarkers = new Map<string, any>() // id → marker (목록 ↔ 마커 동기화)
let center = { ...DEFAULT_CENTER }
// 중복/경합 요청 방어
let routeReqId = 0
let routeAbort: AbortController | null = null
// autoLocate(현재위치 자동검색)가 사용자의 주소/위치 검색을 뒤늦게 덮어쓰지 않도록 가드
let userInteracted = false

// --- 포맷 유틸 -----------------------------------------------------------
function formatDistance(m: number): string {
  if (m < 1000) return `${Math.round(m)}m`
  return `${(m / 1000).toFixed(1)}km`
}
function formatDuration(sec: number): string {
  if (sec < 60) return `${Math.round(sec)}초`
  const min = Math.round(sec / 60)
  if (min < 60) return `${min}분`
  const h = Math.floor(min / 60)
  const m = min % 60
  return m ? `${h}시간 ${m}분` : `${h}시간`
}
function formatFare(fare: RouteSummary['fare']): string | null {
  const toll = fare?.toll
  if (toll == null) return null
  return `${toll.toLocaleString()}원`
}

// 직선거리(직접 검색 거리 없을 때만, m)
function haversine(a: { lat: number; lng: number }, b: { lat: number; lng: number }): number {
  const R = 6371000
  const toRad = (d: number) => (d * Math.PI) / 180
  const dLat = toRad(b.lat - a.lat)
  const dLng = toRad(b.lng - a.lng)
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(a.lat)) * Math.cos(toRad(b.lat)) * Math.sin(dLng / 2) ** 2
  return 2 * R * Math.asin(Math.sqrt(h))
}

// --- 마커/경로 정리 ------------------------------------------------------
function clearBankMarkers() {
  bankMarkers.forEach((m) => m.setMap(null))
  bankMarkers.clear()
}
function removeRoutePolyline() {
  if (routePolyline) {
    routePolyline.setMap(null)
    routePolyline = null
  }
}
// 은행 재검색 시 경로 관련 상태 일괄 초기화 (출발지 오버레이는 유지)
function resetRouteState() {
  removeRoutePolyline()
  routeSummary.value = null
  routeError.value = ''
  routeLoading.value = false
  selectedBank.value = null
  routeReqId++ // 진행 중 응답 무효화
  routeAbort?.abort()
  routeAbort = null
}

// --- 은행 검색(BK9 카테고리) — F1306-1 ----------------------------------
function searchBanks(target: { lat: number; lng: number }, label: string, overrideRadius?: number) {
  if (!places || !kakao) return
  const usedRadius = overrideRadius ?? radius.value
  center = { ...target }
  centerLabel.value = label
  error.value = ''
  loading.value = true
  selectedId.value = null

  // F1306-2: 재검색 시 이전 경로/요약/오류/선택 초기화
  resetRouteState()

  // 기존 결과/마커 초기화(빈 결과여도 이전 마커가 남지 않도록)
  clearBankMarkers()
  banks.value = []
  infowindow?.close()

  const loc = new kakao.maps.LatLng(target.lat, target.lng)
  centerMarker.setPosition(loc)
  map.setCenter(loc)
  // 출발지(현재 위치) 배지를 검색 기준점으로 이동·갱신 — 경로 출발지와 일치
  originOverlay?.setPosition(loc)
  originOverlay?.setContent(originBadge(label))

  // Kakao Local 검색 콜백 (categorySearch / keywordSearch 공통)
  const handleResults = (data: any[], status: any) => {
    if (status === kakao.maps.services.Status.ERROR) {
      loading.value = false
      searched.value = true
      error.value = '은행 검색 중 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.'
      return
    }

    // ATM/무인점포 제외 후의 '상담 가능 지점'만 사용
    const found = (status === kakao.maps.services.Status.OK ? (data || []) : [])
      .filter(isConsultableBranch)

    // 최소 표시 개수 보장: 부족하면 검색 반경을 한 단계 넓혀 재검색 (거리순 N개 확보)
    if (props.minResults && found.length < props.minResults) {
      const nextRadius = RADIUS_OPTIONS.find((r) => r > usedRadius)
      if (nextRadius) {
        radius.value = nextRadius
        searchBanks(target, label, nextRadius)
        return
      }
    }

    loading.value = false
    searched.value = true

    if (!found.length) {
      banks.value = []
      return
    }

    const bounds = new kakao.maps.LatLngBounds()
    bounds.extend(loc)

    const results: BankResult[] = found.map((p) => {
      const lat = Number(p.y)
      const lng = Number(p.x)
      const distance = p.distance ? Number(p.distance) : haversine(target, { lat, lng })
      const bank: BankResult = {
        id: p.id,
        name: p.place_name,
        address: p.road_address_name || p.address_name || '주소 정보 없음',
        phone: p.phone || '',
        lat,
        lng,
        distance,
      }

      const marker = new kakao.maps.Marker({
        map,
        position: new kakao.maps.LatLng(lat, lng),
        title: bank.name,
      })
      // F1306-2: 마커 클릭 → 선택 + 인포윈도우 + 경로 요청
      kakao.maps.event.addListener(marker, 'click', () => requestRoute(bank))
      bankMarkers.set(bank.id, marker)
      bounds.extend(marker.getPosition())
      return bank
    })

    results.sort((a, b) => a.distance - b.distance)
    banks.value = results
    map.setBounds(bounds)
  }

  const options: any = {
    location: loc,
    radius: usedRadius,
    sort: kakao.maps.services.SortBy.DISTANCE,
  }

  if (targetBankName.value) {
    // 상세 페이지: 해당 상품 은행 지점만 키워드 검색 (은행 카테고리로 한정)
    places.keywordSearch(targetBankName.value, handleResults, {
      ...options,
      category_group_code: BANK_CATEGORY_CODE,
    })
  } else {
    // 일반: 주변 모든 은행(BK9 카테고리) 검색
    places.categorySearch(BANK_CATEGORY_CODE, handleResults, options)
  }
}

// 인포윈도우 갱신(기존 객체 재사용). opts 로 로딩/경로요약 표시 분기.
function openInfo(bank: BankResult, opts: { loading?: boolean; summary?: RouteSummary | null } = {}) {
  const marker = bankMarkers.get(bank.id)
  if (!marker || !infowindow) return
  selectedId.value = bank.id

  let routeLine = ''
  if (opts.loading) {
    routeLine = `<div style="font-size:12px; color:#7F77DD; font-weight:700; margin-top:6px;">경로를 조회하는 중입니다…</div>`
  } else if (opts.summary) {
    routeLine = `<div style="font-size:12px; color:#7F77DD; font-weight:700; margin-top:6px;">
        🚗 ${centerLabel.value || '현재 위치'}에서 ${formatDistance(opts.summary.distance)} · 약 ${formatDuration(opts.summary.duration)}
      </div>`
  }
  const content = `
    <div style="padding:10px 12px; min-width:190px; font-family:inherit;">
      <div style="font-weight:800; color:#534AB7; font-size:14px; margin-bottom:4px;">${bank.name}</div>
      <div style="font-size:12px; color:#6B7684; line-height:1.5;">${bank.address}</div>
      ${routeLine}
    </div>`
  infowindow.setContent(content)
  infowindow.open(map, marker)
}

// 목록 카드 클릭 → 지도 이동 + 정보만(경로 요청 X)
function focusBank(bank: BankResult) {
  const marker = bankMarkers.get(bank.id)
  if (!marker || !map) return
  selectedId.value = bank.id
  map.panTo(marker.getPosition())
  openInfo(bank, { summary: selectedBank.value?.id === bank.id ? routeSummary.value : null })
}

// vertexes( [lng,lat,lng,lat,...] ) → LatLng(lat,lng) 경로 변환
function buildRoutePath(sections: any[]): any[] {
  const path: any[] = []
  for (const section of sections || []) {
    for (const road of section?.roads || []) {
      const vx = road?.vertexes
      if (!Array.isArray(vx)) continue
      const len = vx.length - (vx.length % 2) // 홀수 길이 방어
      for (let i = 0; i < len; i += 2) {
        const lng = vx[i]
        const lat = vx[i + 1]
        if (typeof lng === 'number' && typeof lat === 'number') {
          path.push(new kakao.maps.LatLng(lat, lng)) // LatLng 은 (위도, 경도)
        }
      }
    }
  }
  return path
}

function drawRoute(path: any[]) {
  removeRoutePolyline()
  routePolyline = new kakao.maps.Polyline({
    path,
    strokeWeight: 6,
    strokeColor: ROUTE_COLOR,
    strokeOpacity: 0.85,
    strokeStyle: 'solid',
  })
  routePolyline.setMap(map)
}

// 출발지 + 목적지 + 전체 경로가 모두 보이도록 범위 조절
function fitRouteBounds(path: any[], bank: BankResult) {
  const bounds = new kakao.maps.LatLngBounds()
  bounds.extend(new kakao.maps.LatLng(center.lat, center.lng)) // 출발지(현재 위치)
  bounds.extend(new kakao.maps.LatLng(bank.lat, bank.lng))
  path.forEach((p) => bounds.extend(p))
  map.setBounds(bounds)
}

function mapRouteError(e: any): string {
  const serverMsg = e?.response?.data?.error
  if (serverMsg) return serverMsg
  if (e?.response?.status === 429) return '경로 요청이 많습니다. 잠시 후 다시 시도해 주세요.'
  if (!e?.response) return '네트워크 오류로 경로를 가져오지 못했습니다.'
  return '선택한 은행까지의 자동차 경로를 찾을 수 없습니다.'
}

// --- 경로 안내 핵심 (마커/목록 버튼 공통) ---------------------------------
async function requestRoute(bank: BankResult | null) {
  // 1) 은행 미선택
  if (!bank) {
    routeError.value = '경로를 확인할 은행을 먼저 선택해 주세요.'
    return
  }
  // 14) 지도 미준비
  if (!map || !kakao) {
    routeError.value = '지도 준비가 완료되지 않았습니다. 잠시 후 다시 시도해 주세요.'
    return
  }
  // 2/3) 목적지 좌표 검증
  if (
    typeof bank.lat !== 'number' ||
    typeof bank.lng !== 'number' ||
    Number.isNaN(bank.lat) ||
    Number.isNaN(bank.lng)
  ) {
    routeError.value = '선택한 은행의 위치 정보가 올바르지 않습니다.'
    return
  }

  selectedId.value = bank.id
  selectedBank.value = bank
  map.panTo(new kakao.maps.LatLng(bank.lat, bank.lng))
  openInfo(bank, { loading: true })

  // 새 요청 시작 → 기존 경로 제거 + 상태 초기화
  removeRoutePolyline()
  routeSummary.value = null
  routeError.value = ''
  routeLoading.value = true

  const myId = ++routeReqId
  routeAbort?.abort()
  routeAbort = new AbortController()

  try {
    const res = await api.get('/maps/api/directions/', {
      // x=경도(lng), y=위도(lat). 출발지는 현재 검색 기준점(현재 위치)
      params: {
        origin_x: center.lng,
        origin_y: center.lat,
        origin_name: centerLabel.value || '현재 위치',
        destination_x: bank.lng,
        destination_y: bank.lat,
        destination_name: bank.name,
      },
      signal: routeAbort.signal,
    })
    if (myId !== routeReqId) return // 최신 요청만 반영(연속 클릭 경합 방지)

    const data = res.data
    if (data.result_code !== 0) {
      routeError.value = data.result_msg || '경로를 찾을 수 없습니다.'
      openInfo(bank)
      return
    }
    const path = buildRoutePath(data.sections)
    if (!path.length) {
      routeError.value = '경로를 표시할 좌표가 없습니다.'
      openInfo(bank)
      return
    }
    drawRoute(path)
    routeSummary.value = {
      distance: data.summary?.distance ?? 0,
      duration: data.summary?.duration ?? 0,
      fare: data.summary?.fare ?? null,
    }
    fitRouteBounds(path, bank)
    openInfo(bank, { summary: routeSummary.value })
  } catch (e: any) {
    if (myId !== routeReqId) return
    if (e?.code === 'ERR_CANCELED' || e?.name === 'CanceledError') return // 취소된 이전 요청
    routeError.value = mapRouteError(e)
    openInfo(bank)
  } finally {
    if (myId === routeReqId) routeLoading.value = false
  }
}

// --- 검색 진입점 (F1306-1) ----------------------------------------------
function searchByCurrentLocation() {
  if (!navigator.geolocation) {
    error.value = '이 브라우저는 위치 기능을 지원하지 않습니다. 주소로 검색해 주세요.'
    return
  }
  userInteracted = true
  loading.value = true
  navigator.geolocation.getCurrentPosition(
    (pos) => searchBanks({ lat: pos.coords.latitude, lng: pos.coords.longitude }, '현재 위치'),
    () => {
      loading.value = false
      error.value = '위치 권한이 거부되었습니다. 주소를 직접 입력해 검색해 주세요.'
    },
    { enableHighAccuracy: true, timeout: 8000 },
  )
}

function searchByAddress() {
  const query = addressQuery.value.trim()
  if (!query) {
    error.value = '주소 또는 장소명을 입력해 주세요.'
    return
  }
  if (!geocoder || !kakao) return
  userInteracted = true
  error.value = ''
  loading.value = true

  geocoder.addressSearch(query, (result: any[], status: any) => {
    if (status === kakao.maps.services.Status.OK && result.length) {
      searchBanks({ lat: Number(result[0].y), lng: Number(result[0].x) }, query)
      return
    }
    places.keywordSearch(query, (data: any[], kwStatus: any) => {
      if (kwStatus === kakao.maps.services.Status.OK && data.length) {
        searchBanks({ lat: Number(data[0].y), lng: Number(data[0].x) }, data[0].place_name)
      } else {
        loading.value = false
        error.value = '주소를 찾을 수 없습니다. 더 정확한 주소나 장소명을 입력해 주세요.'
      }
    })
  })
}

function research() {
  if (searched.value) searchBanks(center, centerLabel.value || '기준 위치')
}

// 상세 페이지에서 대상 은행명이 (비동기 로드 등으로) 바뀌면 현재 위치 기준 재검색
watch(targetBankName, () => {
  if (map && kakao) searchBanks(center, centerLabel.value || '역삼(기본 위치)')
})

// --- 라이프사이클 --------------------------------------------------------
onMounted(async () => {
  try {
    kakao = await loadKakaoMaps()
    if (!mapEl.value) return
    map = new kakao.maps.Map(mapEl.value, {
      center: new kakao.maps.LatLng(DEFAULT_CENTER.lat, DEFAULT_CENTER.lng),
      level: 5,
    })
    places = new kakao.maps.services.Places()
    geocoder = new kakao.maps.services.Geocoder()
    infowindow = new kakao.maps.InfoWindow({ zIndex: 10 })
    centerMarker = new kakao.maps.Marker({
      map,
      position: new kakao.maps.LatLng(DEFAULT_CENTER.lat, DEFAULT_CENTER.lng),
      image: new kakao.maps.MarkerImage(
        'https://t1.daumcdn.net/localimg/localimages/07/mapapidoc/markerStar.png',
        new kakao.maps.Size(24, 35),
      ),
      title: '기준 위치',
    })
    // 출발지(현재 위치) 배지 — 검색 기준점을 따라 이동(searchBanks 에서 위치/문구 갱신).
    originOverlay = new kakao.maps.CustomOverlay({
      position: new kakao.maps.LatLng(DEFAULT_CENTER.lat, DEFAULT_CENTER.lng),
      yAnchor: 1.5,
      zIndex: 6,
      content: originBadge('현재 위치'),
    })
    originOverlay.setMap(map)

    mapLoading.value = false

    // autoLocate: 현재 위치를 기준으로 검색(거부/실패/미지원 시 역삼 기본값으로 폴백)
    if (props.autoLocate && navigator.geolocation) {
      loading.value = true
      navigator.geolocation.getCurrentPosition(
        // 사용자가 이미 직접 검색했다면(주소/현재위치 버튼) 자동 결과로 덮어쓰지 않음
        (pos) => { if (!userInteracted) searchBanks({ lat: pos.coords.latitude, lng: pos.coords.longitude }, '현재 위치') },
        () => { if (!userInteracted) searchBanks(DEFAULT_CENTER, '역삼(기본 위치)') },
        { enableHighAccuracy: true, timeout: 8000 },
      )
    } else {
      searchBanks(DEFAULT_CENTER, '역삼(기본 위치)')
    }
  } catch (e: any) {
    mapLoading.value = false
    error.value = e?.message || '지도를 불러오지 못했습니다.'
  }
})

onBeforeUnmount(() => {
  // 경로/마커/오버레이/요청 정리(이탈 후 잔존 방지)
  routeAbort?.abort()
  removeRoutePolyline()
  clearBankMarkers()
  originOverlay?.setMap(null)
  infowindow?.close()
  map = null
  places = null
  geocoder = null
})
</script>
