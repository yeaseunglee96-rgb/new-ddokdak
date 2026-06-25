<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import AssetPassbook from '@/components/assets/AssetPassbook.vue'
import AssetTabs from '@/components/assets/AssetTabs.vue'
import { useAssetStore } from '@/stores/assets'
import {
  ASSET_TYPE_LABELS,
  ASSET_TYPE_ORDER,
  CATEGORY_LABELS,
  CATEGORY_ORDER,
  ITEMIZED_ASSET_TYPES,
  type Asset,
  type AssetCategory,
  type AssetType,
} from '@/types/assets'

const store = useAssetStore()

onMounted(() => {
  store.loadAssets()
})

const grouped = computed(() => {
  return CATEGORY_ORDER.map((category) => ({
    category,
    label: CATEGORY_LABELS[category],
    items: store.assets.filter((a) => a.category === category),
  })).filter((g) => g.items.length > 0)
})

function isItemized(assetType: AssetType) {
  return ITEMIZED_ASSET_TYPES.includes(assetType)
}

const editingId = ref<number | null>(null)
const editDraft = reactive({
  item_name: '',
  amount: 0,
  asset_type: 'OTHER' as AssetType,
  quantity: null as number | null,
  current_price: null as number | null,
})

function startEdit(asset: Asset) {
  editingId.value = asset.id
  editDraft.item_name = asset.item_name
  editDraft.amount = asset.amount
  editDraft.asset_type = asset.asset_type
  editDraft.quantity = asset.quantity
  editDraft.current_price = asset.current_price
}

async function saveEdit(asset: Asset) {
  if (editDraft.item_name.trim() === '' || !Number.isFinite(editDraft.amount)) {
    store.error = '항목명과 금액을 모두 입력해주세요.'
    return
  }
  try {
    await store.editAsset(asset.id, {
      item_name: editDraft.item_name,
      amount: editDraft.amount,
      asset_type: editDraft.asset_type,
      quantity: editDraft.quantity,
      current_price: editDraft.current_price,
    })
    editingId.value = null
  } catch {
    // store.error에 표시됨, 수정 모드는 유지해서 재시도할 수 있게 함
  }
}

async function handleDelete(id: number) {
  if (!confirm('이 자산 항목을 삭제할까요?')) return
  await store.removeAsset(id)
}

// 메모는 본문 수정과 별개로 펼쳐서 작성할 수 있게 분리
const expandedMemoId = ref<number | null>(null)
const memoDraft = ref('')

function toggleMemo(asset: Asset) {
  if (expandedMemoId.value === asset.id) {
    expandedMemoId.value = null
    return
  }
  expandedMemoId.value = asset.id
  memoDraft.value = asset.memo
}

async function saveMemo(asset: Asset) {
  try {
    await store.editAsset(asset.id, { memo: memoDraft.value })
    expandedMemoId.value = null
  } catch {
    // store.error에 표시됨
  }
}

const showAddForm = ref(false)
const newItem = reactive({
  category: 'HOLD_INVEST' as AssetCategory,
  asset_type: 'OTHER' as AssetType,
  group: '',
  institution: '',
  item_name: '',
  amount: 0,
  quantity: null as number | null,
  current_price: null as number | null,
  memo: '',
})

async function handleAdd() {
  if (newItem.item_name.trim() === '' || !Number.isFinite(newItem.amount)) {
    store.error = '항목명과 금액을 모두 입력해주세요.'
    return
  }
  try {
    await store.addAsset({ ...newItem })
    newItem.group = ''
    newItem.institution = ''
    newItem.item_name = ''
    newItem.amount = 0
    newItem.quantity = null
    newItem.current_price = null
    newItem.memo = ''
    showAddForm.value = false
  } catch {
    // store.error에 표시됨
  }
}
</script>

<template>
  <div>
    <AssetTabs />

    <AssetPassbook :assets="store.assets" class="mb-6" />

    <p v-if="store.error" class="text-sm text-red-500 mb-3">{{ store.error }}</p>

    <div class="bg-white rounded-2xl shadow-sm p-6 flex flex-col gap-6">
      <div v-for="group in grouped" :key="group.category">
        <h3 class="text-sm font-semibold text-gray-900 mb-2">{{ group.label }}</h3>
        <div class="overflow-x-auto">
          <table class="w-full text-[11px] font-mono text-gray-900">
            <thead class="text-gray-400 text-[10px]">
              <tr>
                <th class="text-left px-3 py-2 font-medium whitespace-nowrap border-b border-gray-300">유형</th>
                <th class="text-left px-3 py-2 font-medium whitespace-nowrap border-b border-gray-300">기관</th>
                <th class="text-left px-3 py-2 font-medium whitespace-nowrap border-b border-gray-300">항목명</th>
                <th class="text-right px-3 py-2 font-medium whitespace-nowrap border-b border-gray-300">수량</th>
                <th class="text-right px-3 py-2 font-medium whitespace-nowrap border-b border-gray-300">현재가(원)</th>
                <th class="text-right px-3 py-2 font-medium whitespace-nowrap border-b border-gray-300">금액(원)</th>
                <th class="px-3 py-2 border-b border-gray-300"></th>
              </tr>
            </thead>
            <tbody>
              <template v-for="asset in group.items" :key="asset.id">
                <tr class="border-b border-dotted border-gray-300">
                  <td class="px-3 py-2.5">
                    <select
                      v-if="editingId === asset.id"
                      v-model="editDraft.asset_type"
                      class="border border-gray-200 rounded px-2 py-1 font-sans"
                    >
                      <option v-for="t in ASSET_TYPE_ORDER" :key="t" :value="t">{{ ASSET_TYPE_LABELS[t] }}</option>
                    </select>
                    <span v-else class="text-gray-900 whitespace-nowrap">{{ asset.asset_type_display }}</span>
                  </td>
                  <td class="px-3 py-2.5 text-gray-900 whitespace-nowrap">{{ asset.institution || '-' }}</td>
                  <td class="px-3 py-2.5">
                    <input
                      v-if="editingId === asset.id"
                      v-model="editDraft.item_name"
                      class="w-full border border-gray-200 rounded px-2 py-1 font-sans"
                    />
                    <span v-else class="text-gray-900">{{ asset.item_name }}</span>
                  </td>
                  <td class="px-3 py-2.5 text-right">
                    <input
                      v-if="editingId === asset.id && isItemized(editDraft.asset_type)"
                      v-model.number="editDraft.quantity"
                      type="number"
                      class="w-16 text-right border border-gray-200 rounded px-2 py-1 font-sans"
                    />
                    <span v-else-if="asset.quantity !== null" class="text-gray-900">{{ asset.quantity }}</span>
                    <span v-else class="text-gray-300">-</span>
                  </td>
                  <td class="px-3 py-2.5 text-right">
                    <input
                      v-if="editingId === asset.id && isItemized(editDraft.asset_type)"
                      v-model.number="editDraft.current_price"
                      type="number"
                      class="w-24 text-right border border-gray-200 rounded px-2 py-1 font-sans"
                    />
                    <span v-else-if="asset.current_price !== null" class="text-gray-900">{{ Number(asset.current_price).toLocaleString('ko-KR') }}</span>
                    <span v-else class="text-gray-300">-</span>
                  </td>
                  <td class="px-3 py-2.5 text-right">
                    <input
                      v-if="editingId === asset.id"
                      v-model.number="editDraft.amount"
                      type="number"
                      class="w-28 text-right border border-gray-200 rounded px-2 py-1 font-sans"
                    />
                    <span v-else class="text-gray-900 font-semibold">{{ asset.amount.toLocaleString('ko-KR') }}</span>
                  </td>
                  <td class="px-3 py-2.5 text-right whitespace-nowrap font-sans">
                    <template v-if="editingId === asset.id">
                      <button class="text-xs text-primary mr-2" @click="saveEdit(asset)">저장</button>
                      <button class="text-xs text-gray-400" @click="editingId = null">취소</button>
                    </template>
                    <template v-else>
                      <button
                        class="text-xs mr-2"
                        :class="asset.memo ? 'text-primary' : 'text-gray-400 hover:text-primary'"
                        @click="toggleMemo(asset)"
                      >
                        메모{{ asset.memo ? '✓' : '' }}
                      </button>
                      <button class="text-xs text-gray-400 hover:text-primary mr-2" @click="startEdit(asset)">수정</button>
                      <button class="text-xs text-gray-400 hover:text-red-500" @click="handleDelete(asset.id)">삭제</button>
                    </template>
                  </td>
                </tr>
                <tr v-if="expandedMemoId === asset.id" class="border-b border-dotted border-gray-300">
                  <td colspan="7" class="px-3 py-3 font-sans">
                    <textarea
                      v-model="memoDraft"
                      rows="2"
                      placeholder="이 자산에 대한 메모를 적어보세요"
                      class="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-primary"
                    />
                    <div class="flex gap-2 mt-2">
                      <button class="text-xs bg-primary text-white px-3 py-1.5 rounded" @click="saveMemo(asset)">저장</button>
                      <button class="text-xs text-gray-400 px-3 py-1.5" @click="expandedMemoId = null">취소</button>
                    </div>
                  </td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>
      </div>

      <p v-if="store.assets.length === 0 && !store.loading" class="text-sm text-gray-400">
        등록된 자산이 없습니다. 우측 상단 "자산 등록하기"로 캡쳐 이미지를 업로드해보세요.
      </p>

      <div>
        <button
          v-if="!showAddForm"
          class="text-sm text-primary hover:underline"
          @click="showAddForm = true"
        >
          + 항목 직접 추가
        </button>
        <div v-else class="flex flex-wrap gap-2 items-end border-t border-gray-100 pt-4">
          <select v-model="newItem.category" class="border border-gray-200 rounded px-2 py-1 text-sm">
            <option v-for="c in CATEGORY_ORDER" :key="c" :value="c">{{ CATEGORY_LABELS[c] }}</option>
          </select>
          <select v-model="newItem.asset_type" class="border border-gray-200 rounded px-2 py-1 text-sm">
            <option v-for="t in ASSET_TYPE_ORDER" :key="t" :value="t">{{ ASSET_TYPE_LABELS[t] }}</option>
          </select>
          <input v-model="newItem.group" placeholder="그룹(예: 은행)" class="border border-gray-200 rounded px-2 py-1 text-sm w-28" />
          <input v-model="newItem.institution" placeholder="기관명" class="border border-gray-200 rounded px-2 py-1 text-sm w-28" />
          <input v-model="newItem.item_name" placeholder="항목명" class="border border-gray-200 rounded px-2 py-1 text-sm flex-1 min-w-32" />
          <input
            v-if="isItemized(newItem.asset_type)"
            v-model.number="newItem.quantity"
            type="number"
            placeholder="수량"
            class="border border-gray-200 rounded px-2 py-1 text-sm w-20"
          />
          <input
            v-if="isItemized(newItem.asset_type)"
            v-model.number="newItem.current_price"
            type="number"
            placeholder="현재가"
            class="border border-gray-200 rounded px-2 py-1 text-sm w-24"
          />
          <input v-model.number="newItem.amount" type="number" placeholder="금액" class="border border-gray-200 rounded px-2 py-1 text-sm w-28" />
          <button class="bg-primary text-white text-sm px-3 py-1.5 rounded" @click="handleAdd">추가</button>
          <button class="text-sm text-gray-400 px-3 py-1.5" @click="showAddForm = false">취소</button>
        </div>
      </div>
    </div>
  </div>
</template>
