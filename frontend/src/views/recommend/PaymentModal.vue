<template>
  <div class="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4" @click.self="$emit('close')">
    <div class="toss-card !p-8 max-w-md w-full space-y-6 bg-white dark:!bg-[#1e2536] max-h-[90vh] overflow-y-auto">
      <div class="flex items-center justify-between">
        <h3 class="text-xl font-black text-gray-900 dark:text-gray-100">토큰 충전</h3>
        <button @click="$emit('close')" class="text-gray-400 hover:text-gray-600 text-2xl leading-none">&times;</button>
      </div>

      <div v-if="pending" class="toss-card !bg-amber-50 dark:!bg-[rgba(217,119,6,0.1)] border-none !p-6 space-y-2">
        <p class="font-black text-amber-700 dark:text-amber-400">충전 신청이 승인 대기중입니다.</p>
        <p class="text-sm text-amber-600 dark:text-amber-400">입금 확인 후 관리자가 승인하면 토큰이 지급됩니다.</p>
      </div>

      <template v-else>
        <!-- 안내문 -->
        <div class="toss-card !bg-primary-light dark:!bg-[rgba(127,119,221,0.12)] border-none !p-5 space-y-1 text-sm">
          <p class="font-black text-primary">처방전 1회 발행 = {{ tokenCost }}토큰 소모</p>
          <p class="font-bold text-primary/70">가입 시 무료 5회 제공, 이후 토큰이 필요해요. 아래에서 충전할 금액을 선택해 주세요.</p>
        </div>

        <!-- 가격표 -->
        <div class="space-y-2">
          <p class="text-xs font-black text-gray-400 uppercase tracking-widest">가격표</p>
          <button
            v-for="pkg in packages" :key="pkg.multiple"
            @click="selectPackage(pkg)"
            class="w-full flex items-center justify-between toss-card !p-4 transition-all"
            :class="selectedMultiple === pkg.multiple && !isCustom ? 'border-primary border-2' : ''"
          >
            <div class="text-left">
              <p class="font-black text-gray-900 dark:text-gray-100">{{ pkg.tokens.toLocaleString() }}토큰</p>
              <p class="text-xs font-bold text-gray-400">처방전 {{ pkg.multiple }}회분</p>
            </div>
            <p class="font-black text-lg text-gray-900 dark:text-gray-100">{{ pkg.amount.toLocaleString() }}원</p>
          </button>

          <button
            @click="isCustom = true"
            class="w-full flex items-center justify-between toss-card !p-4 transition-all"
            :class="isCustom ? 'border-primary border-2' : ''"
          >
            <p class="font-black text-gray-700 dark:text-gray-300">직접 입력</p>
            <p class="text-xs font-bold text-gray-400">원하는 토큰 수만큼</p>
          </button>
        </div>

        <label v-if="isCustom" class="block space-y-2">
          <span class="text-sm font-black text-gray-600 dark:text-gray-300">충전할 토큰 수 ({{ tokenCost }}의 배수)</span>
          <input
            v-model.number="customTokens"
            type="number"
            :min="tokenCost"
            :step="tokenCost"
            class="w-full h-12 border-2 border-gray-100 rounded-xl px-4 font-bold focus:border-primary outline-none"
          />
        </label>

        <!-- 선택 결과: 금액 + 계좌 안내 -->
        <div class="toss-card !bg-gray-50 dark:!bg-[#1a2235] border-none !p-6 space-y-2 text-sm">
          <div class="flex items-center justify-between">
            <span class="font-bold text-gray-500 dark:text-gray-400">충전 토큰</span>
            <span class="font-black text-gray-900 dark:text-gray-100">{{ requestedTokens.toLocaleString() }}토큰</span>
          </div>
          <div class="flex items-center justify-between">
            <span class="font-bold text-gray-500 dark:text-gray-400">결제 금액</span>
            <span class="font-black text-primary text-lg">{{ amountWon.toLocaleString() }}원</span>
          </div>
          <hr class="border-gray-200 dark:border-gray-700" />
          <p class="font-bold text-gray-500 dark:text-gray-400">아래 계좌로 입금 후 신청해 주세요.</p>
          <p class="font-black text-gray-900 dark:text-gray-100 text-lg">{{ bankName || '계좌 정보 안내 예정' }} {{ accountNumber }}</p>
          <p class="font-bold text-gray-600 dark:text-gray-300">예금주: {{ accountHolder || '-' }}</p>
        </div>

        <p v-if="errorMessage" class="text-sm font-bold text-red-500">{{ errorMessage }}</p>

        <button class="toss-btn-primary w-full" :disabled="submitting" @click="submit">
          {{ submitting ? '신청 중...' : '입금 완료, 충전 신청하기' }}
        </button>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import api from '@/api'

const props = defineProps<{
  bankName: string
  accountNumber: string
  accountHolder: string
  tokenCost: number
  pricePerUnit: number
  initialPending: boolean
}>()

const emit = defineEmits<{ close: []; requested: [] }>()

const pending = ref(props.initialPending)
const submitting = ref(false)
const errorMessage = ref('')

const PACKAGE_MULTIPLES = [1, 3, 5, 10]
const packages = computed(() =>
  PACKAGE_MULTIPLES.map((multiple) => ({
    multiple,
    tokens: props.tokenCost * multiple,
    amount: props.pricePerUnit * multiple,
  })),
)

const selectedMultiple = ref(PACKAGE_MULTIPLES[0])
const isCustom = ref(false)
const customTokens = ref(props.tokenCost)

const selectPackage = (pkg: { multiple: number }) => {
  isCustom.value = false
  selectedMultiple.value = pkg.multiple
}

const requestedTokens = computed(() =>
  isCustom.value ? customTokens.value || 0 : props.tokenCost * selectedMultiple.value,
)

const amountWon = computed(() =>
  Math.round((requestedTokens.value / props.tokenCost) * props.pricePerUnit),
)

const submit = async () => {
  errorMessage.value = ''
  if (!requestedTokens.value || requestedTokens.value <= 0) {
    errorMessage.value = '충전할 토큰 수를 입력해 주세요.'
    return
  }
  submitting.value = true
  try {
    await api.post('/recommend/api/prescription/charge-request/', { tokens: requestedTokens.value })
    pending.value = true
    emit('requested')
  } catch (error) {
    errorMessage.value = '신청에 실패했습니다. 잠시 후 다시 시도해 주세요.'
    console.error('Token charge request failed', error)
  } finally {
    submitting.value = false
  }
}
</script>
