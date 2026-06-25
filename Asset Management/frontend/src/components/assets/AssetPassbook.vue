<script setup lang="ts">
import { computed } from 'vue'
import { BookOpen } from 'lucide-vue-next'
import { ASSET_TYPE_COLORS, type Asset } from '@/types/assets'

const props = defineProps<{ assets: Asset[] }>()

interface PassbookRow {
  key: number
  no: number
  date: string
  name: string
  assetTypeLabel: string
  assetTypeColor: string
  amount: number
  balance: number
  isLatest: boolean
}

function formatDate(value: string) {
  const d = new Date(value)
  const yy = String(d.getFullYear()).slice(2)
  const mm = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${yy}.${mm}.${dd}`
}

// 보유 중인 자산 하나하나를 통장에 찍힌 한 줄처럼 보여준다.
// 잔액 칸은 위에서부터 쌓아 내려온 누적 합계라 마지막 줄이 총자산과 같다.
const rows = computed<PassbookRow[]>(() => {
  const list = props.assets
  if (list.length === 0) return []

  const latestId = list.reduce((latest, a) => (a.updated_at > latest.updated_at ? a : latest), list[0]).id

  let running = 0
  return list.map((asset, i) => {
    running += asset.amount
    return {
      key: asset.id,
      no: i + 1,
      date: formatDate(asset.updated_at),
      name: asset.institution ? `${asset.institution} ${asset.item_name}` : asset.item_name,
      assetTypeLabel: asset.asset_type_display,
      assetTypeColor: ASSET_TYPE_COLORS[asset.asset_type] ?? '#94a3b8',
      amount: asset.amount,
      balance: running,
      isLatest: asset.id === latestId,
    }
  })
})
</script>

<template>
  <div class="w-full rounded-2xl shadow-sm overflow-hidden" style="background-color: #fbf7ea">
    <!-- 표지 -->
    <div class="bg-gradient-to-br from-primary to-primary-dark text-white px-6 py-5">
      <div class="flex items-center gap-1.5 mb-1 opacity-80">
        <BookOpen :size="14" />
        <p class="text-[10px] tracking-[0.2em] font-semibold">FINGUARD PASSBOOK</p>
      </div>
      <div class="flex items-center gap-2">
        <p class="text-base font-bold">내 자산 통장</p>
        <span class="text-[10px] bg-white/20 rounded px-1.5 py-0.5">자산종합관리</span>
      </div>
      <p v-if="rows.length" class="text-xs font-mono mt-2 opacity-90">
        보유 자산 합계
        <span class="text-lg font-bold tracking-tight">{{ rows[rows.length - 1].balance.toLocaleString('ko-KR') }}</span>원
      </p>
    </div>

    <!-- 내지: 자산 목록 -->
    <div class="relative px-6">
      <!-- 장부 용지의 빨간 마진선 -->
      <div class="absolute top-0 bottom-0 left-9 w-px bg-red-300/70" />

      <div v-if="rows.length > 0">
        <div
          class="relative grid grid-cols-[24px_60px_1fr_90px_100px] gap-3 px-1 py-2 text-[10px] text-gray-400 border-b border-gray-300 font-mono whitespace-nowrap"
        >
          <span>No</span>
          <span>등록일자</span>
          <span>내용</span>
          <span class="text-right">금액</span>
          <span class="text-right">누적잔액</span>
        </div>
        <TransitionGroup tag="div" name="passbook-print">
          <div
            v-for="row in rows"
            :key="row.key"
            class="relative grid grid-cols-[24px_60px_1fr_90px_100px] gap-3 px-1 py-2.5 text-[11px] border-b border-dotted border-gray-300 font-mono leading-tight"
            :class="row.isLatest ? 'bg-primary-light' : ''"
          >
            <span class="text-gray-400">{{ row.no }}</span>
            <span class="text-gray-500 whitespace-nowrap">{{ row.date }}</span>
            <span class="text-gray-700 flex items-center gap-1.5 min-w-0">
              <span
                class="text-[9px] px-1 py-0.5 rounded font-sans flex-shrink-0"
                :style="{ backgroundColor: row.assetTypeColor + '1A', color: row.assetTypeColor }"
              >
                {{ row.assetTypeLabel }}
              </span>
              <span class="truncate">{{ row.name }}</span>
            </span>
            <span class="text-right text-red-500 whitespace-nowrap">{{ row.amount.toLocaleString('ko-KR') }}</span>
            <span class="text-right text-gray-900 font-semibold whitespace-nowrap">{{ row.balance.toLocaleString('ko-KR') }}</span>

            <!-- 정리필 인주 도장: 칸 안 숫자를 가리지 않도록 카드 바깥 여백 쪽에 살짝 걸쳐서 찍음 -->
            <span
              v-if="row.isLatest"
              class="absolute -right-4 top-1/2 -translate-y-1/2 -rotate-12 h-6 w-6 rounded-full border-2 border-red-500/80 text-red-500/80 flex items-center justify-center text-[6px] font-bold font-sans bg-red-500/5 leading-none"
            >
              정리필
            </span>
          </div>
        </TransitionGroup>
      </div>
      <p v-else class="text-xs text-gray-400 text-center py-8">
        아직 등록된 자산이 없습니다.<br />자산을 등록하면 통장처럼 내역이 쌓여요.
      </p>
    </div>
    <div class="h-3 bg-gradient-to-b from-black/5 to-transparent" />
  </div>
</template>

<style scoped>
.passbook-print-enter-active {
  transition: all 0.4s ease;
}
.passbook-print-enter-from {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
