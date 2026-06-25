<script setup lang="ts">
import { ref, computed } from 'vue'
import { UploadCloud, X } from 'lucide-vue-next'
import { useAssetStore } from '@/stores/assets'
import AssetUploadPreviewTable from './AssetUploadPreviewTable.vue'

const store = useAssetStore()

const selectedFile = ref<File | null>(null)
const previewUrl = ref<string | null>(null)
const isDragging = ref(false)
const successMessage = ref<string | null>(null)
const fileInputRef = ref<HTMLInputElement | null>(null)

const busy = computed(() => store.analyzing || store.saving)

function reset() {
  selectedFile.value = null
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value)
  previewUrl.value = null
  successMessage.value = null
  store.resetOcrDraft()
}

function handleClose() {
  if (busy.value) return
  store.closeUploadModal()
  reset()
}

function setFile(file: File | null) {
  if (!file) return
  selectedFile.value = file
  successMessage.value = null
  store.resetOcrDraft()
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value)
  previewUrl.value = URL.createObjectURL(file)
}

function handleFileInputChange(event: Event) {
  const input = event.target as HTMLInputElement
  setFile(input.files?.[0] ?? null)
}

function handleDrop(event: DragEvent) {
  isDragging.value = false
  setFile(event.dataTransfer?.files?.[0] ?? null)
}

function openFilePicker() {
  fileInputRef.value?.click()
}

async function handleAnalyze() {
  if (!selectedFile.value) return
  try {
    await store.runOcr(selectedFile.value)
  } catch {
    // store.error에 표시됨
  }
}

async function handleConfirm() {
  try {
    const result = await store.confirmOcr()
    if (result) {
      successMessage.value = `신규 ${result.created}건 / 갱신 ${result.updated}건 등록 완료`
      setTimeout(() => {
        store.closeUploadModal()
        reset()
      }, 1200)
    }
  } catch {
    // store.error에 표시됨
  }
}

function removeItem(index: number) {
  store.ocrItems.splice(index, 1)
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="store.showUploadModal"
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
      @click.self="handleClose"
    >
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto flex flex-col">
        <div class="flex items-center justify-between px-5 py-4 border-b border-gray-100">
          <h2 class="text-base font-semibold text-gray-900">자산 등록</h2>
          <button v-if="!busy" class="text-gray-400 hover:text-gray-600" @click="handleClose">
            <X :size="20" />
          </button>
        </div>

        <div class="p-5 flex flex-col gap-4">
          <div v-if="store.saving" class="flex flex-col items-center gap-3 py-10 text-center">
            <div class="h-8 w-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
            <p class="text-sm font-medium text-gray-800">자산으로 등록되는 동안 페이지를 벗어나지 마세요.</p>
          </div>

          <div v-else-if="successMessage" class="flex flex-col items-center gap-2 py-10 text-center">
            <p class="text-sm font-medium text-green-600">{{ successMessage }}</p>
          </div>

          <div v-else-if="store.analyzing" class="flex flex-col items-center gap-3 py-10 text-center">
            <div class="h-8 w-8 border-2 border-primary border-t-transparent rounded-full animate-spin" />
            <p class="text-sm text-gray-600">캡쳐 이미지를 분석하고 있어요...</p>
          </div>

          <template v-else-if="store.ocrItems.length > 0">
            <p class="text-sm text-gray-500">추출된 항목을 확인하고 필요하면 수정한 뒤 저장하세요.</p>
            <AssetUploadPreviewTable :items="store.ocrItems" @remove="removeItem" />
            <p v-if="store.error" class="text-sm text-red-500">{{ store.error }}</p>
            <div class="flex gap-2 pt-1">
              <button class="bg-primary text-white text-sm font-medium px-4 py-2 rounded-lg" @click="handleConfirm">
                저장
              </button>
              <button class="text-sm text-gray-500 px-4 py-2 rounded-lg hover:bg-gray-100" @click="reset">
                다시 업로드
              </button>
            </div>
          </template>

          <template v-else>
            <input
              ref="fileInputRef"
              type="file"
              accept="image/*"
              class="hidden"
              @change="handleFileInputChange"
            />
            <div
              class="border-2 border-dashed rounded-xl py-10 px-4 flex flex-col items-center gap-3 text-center cursor-pointer transition-colors"
              :class="isDragging ? 'border-primary bg-primary-light' : 'border-gray-200 hover:border-primary/50'"
              @click="openFilePicker"
              @dragover.prevent="isDragging = true"
              @dragleave.prevent="isDragging = false"
              @drop.prevent="handleDrop"
            >
              <template v-if="previewUrl">
                <img :src="previewUrl" class="max-h-48 rounded-lg border border-gray-200" />
                <p class="text-xs text-gray-400">다른 사진을 선택하려면 다시 클릭하세요</p>
              </template>
              <template v-else>
                <UploadCloud :size="32" class="text-gray-400" />
                <p class="text-sm font-medium text-gray-700">사진을 드래그하거나 클릭해서 선택하세요</p>
                <p class="text-xs text-gray-400">네이버페이 "내 자산" 화면을 캡쳐한 스크린샷을 올려주세요</p>
              </template>
            </div>

            <p v-if="store.error" class="text-sm text-red-500">{{ store.error }}</p>

            <button
              v-if="selectedFile"
              class="bg-primary text-white text-sm font-medium px-4 py-2 rounded-lg self-start"
              @click="handleAnalyze"
            >
              OCR 분석하기
            </button>
          </template>
        </div>
      </div>
    </div>
  </Teleport>
</template>
