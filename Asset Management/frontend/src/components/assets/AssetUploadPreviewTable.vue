<script setup lang="ts">
import { computed } from 'vue'
import {
  ASSET_TYPE_LABELS,
  ASSET_TYPE_ORDER,
  CATEGORY_LABELS,
  CATEGORY_ORDER,
  ITEMIZED_ASSET_TYPES,
  type OCRPreviewItem,
} from '@/types/assets'

const props = defineProps<{ items: OCRPreviewItem[] }>()
const emit = defineEmits<{ remove: [index: number] }>()

const grouped = computed(() => {
  return CATEGORY_ORDER.map((category) => ({
    category,
    label: CATEGORY_LABELS[category],
    items: props.items
      .map((item, index) => ({ item, index }))
      .filter(({ item }) => item.category === category),
  })).filter((group) => group.items.length > 0)
})

function isItemized(item: OCRPreviewItem) {
  return ITEMIZED_ASSET_TYPES.includes(item.asset_type)
}
</script>

<template>
  <div class="flex flex-col gap-5">
    <div v-for="group in grouped" :key="group.category">
      <h3 class="text-sm font-semibold text-gray-700 mb-2">{{ group.label }}</h3>
      <div class="overflow-x-auto border border-gray-200 rounded-lg">
        <table class="w-full text-sm">
          <thead class="bg-gray-50 text-gray-500">
            <tr>
              <th class="text-left px-3 py-2 font-medium whitespace-nowrap">상태</th>
              <th class="text-left px-3 py-2 font-medium whitespace-nowrap">유형</th>
              <th class="text-left px-3 py-2 font-medium whitespace-nowrap">기관</th>
              <th class="text-left px-3 py-2 font-medium whitespace-nowrap">항목명</th>
              <th class="text-right px-3 py-2 font-medium whitespace-nowrap">수량</th>
              <th class="text-right px-3 py-2 font-medium whitespace-nowrap">현재가(원)</th>
              <th class="text-right px-3 py-2 font-medium whitespace-nowrap">금액(원)</th>
              <th class="px-3 py-2"></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="{ item, index } in group.items" :key="index" class="border-t border-gray-100">
              <td class="px-3 py-2 whitespace-nowrap">
                <span
                  class="text-xs px-2 py-0.5 rounded-full whitespace-nowrap"
                  :class="item.is_update ? 'bg-blue-100 text-blue-600' : 'bg-green-100 text-green-600'"
                >
                  {{ item.is_update ? '갱신' : '신규' }}
                </span>
              </td>
              <td class="px-3 py-2">
                <select v-model="item.asset_type" class="border-none bg-transparent focus:outline-none">
                  <option v-for="t in ASSET_TYPE_ORDER" :key="t" :value="t">{{ ASSET_TYPE_LABELS[t] }}</option>
                </select>
              </td>
              <td class="px-3 py-2">
                <input v-model="item.institution" class="w-full border-none bg-transparent focus:outline-none" />
              </td>
              <td class="px-3 py-2">
                <input v-model="item.item_name" class="w-full border-none bg-transparent focus:outline-none" />
              </td>
              <td class="px-3 py-2 text-right">
                <input
                  v-if="isItemized(item)"
                  v-model.number="item.quantity"
                  type="number"
                  class="w-16 text-right border-none bg-transparent focus:outline-none"
                />
                <span v-else class="text-gray-300">-</span>
              </td>
              <td class="px-3 py-2 text-right">
                <input
                  v-if="isItemized(item)"
                  v-model.number="item.current_price"
                  type="number"
                  class="w-24 text-right border-none bg-transparent focus:outline-none"
                />
                <span v-else class="text-gray-300">-</span>
              </td>
              <td class="px-3 py-2 text-right">
                <input
                  v-model.number="item.amount"
                  type="number"
                  class="w-28 text-right border-none bg-transparent focus:outline-none"
                />
              </td>
              <td class="px-3 py-2 text-right">
                <button class="text-xs text-gray-400 hover:text-red-500" @click="emit('remove', index)">삭제</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <p v-if="grouped.length === 0" class="text-sm text-gray-400">추출된 항목이 없습니다.</p>
  </div>
</template>
