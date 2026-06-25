import { defineStore } from 'pinia'
import {
  confirmAssetCapture,
  createAsset,
  deleteAsset,
  fetchAssets,
  fetchDashboard,
  updateAsset,
  uploadAssetCapture,
} from '@/api/assets'
import type { Asset, AssetCategory, AssetType, DashboardData, OCRPreviewItem } from '@/types/assets'

// DRF 검증 에러는 {detail: "..."} 형태가 아니라 {필드명: ["에러"]} 형태로 오는 경우가 많아,
// 단순히 detail만 보면 항상 "실패했습니다" 같은 모호한 메시지로 떨어진다. 중첩 구조를 뒤져 실제 메시지를 찾는다.
function extractErrorMessage(err: any, fallback: string): string {
  const data = err?.response?.data
  if (!data) return fallback
  if (typeof data === 'string') return data
  if (typeof data.detail === 'string') return data.detail

  const flatten = (value: any): string | null => {
    if (typeof value === 'string') return value
    if (Array.isArray(value)) {
      for (const entry of value) {
        const found = flatten(entry)
        if (found) return found
      }
      return null
    }
    if (value && typeof value === 'object') {
      for (const key of Object.keys(value)) {
        const found = flatten(value[key])
        if (found) return found
      }
    }
    return null
  }

  return flatten(data) ?? fallback
}

function isValidOcrItems(items: OCRPreviewItem[]): boolean {
  return items.every((item) => item.item_name.trim() !== '' && Number.isFinite(item.amount))
}

export const useAssetStore = defineStore('assets', {
  state: () => ({
    assets: [] as Asset[],
    dashboard: null as DashboardData | null,
    ocrUploadId: null as string | null,
    ocrItems: [] as OCRPreviewItem[],
    loading: false,
    analyzing: false,
    saving: false,
    error: null as string | null,
    showUploadModal: false,
  }),
  actions: {
    async loadAssets(category?: AssetCategory) {
      this.loading = true
      try {
        const { data } = await fetchAssets(category)
        this.assets = data
      } finally {
        this.loading = false
      }
    },

    async loadDashboard() {
      this.loading = true
      try {
        const { data } = await fetchDashboard()
        this.dashboard = data
      } finally {
        this.loading = false
      }
    },

    async addAsset(payload: {
      category: AssetCategory
      asset_type: AssetType
      group: string
      institution: string
      item_name: string
      amount: number
      quantity: number | null
      current_price: number | null
      memo: string
    }) {
      this.error = null
      try {
        const { data } = await createAsset(payload)
        this.assets.push(data)
      } catch (err: any) {
        this.error = extractErrorMessage(err, '추가에 실패했습니다.')
        throw err
      }
    },

    async editAsset(id: number, payload: Partial<Pick<Asset, 'category' | 'asset_type' | 'group' | 'institution' | 'item_name' | 'amount' | 'quantity' | 'current_price' | 'memo'>>) {
      this.error = null
      try {
        const { data } = await updateAsset(id, payload)
        const idx = this.assets.findIndex((a) => a.id === id)
        if (idx !== -1) this.assets[idx] = data
      } catch (err: any) {
        this.error = extractErrorMessage(err, '수정에 실패했습니다.')
        throw err
      }
    },

    async removeAsset(id: number) {
      await deleteAsset(id)
      this.assets = this.assets.filter((a) => a.id !== id)
    },

    async runOcr(image: File) {
      this.analyzing = true
      this.error = null
      try {
        const { data } = await uploadAssetCapture(image)
        this.ocrUploadId = data.upload_id
        this.ocrItems = data.items
      } catch (err: any) {
        this.error = extractErrorMessage(err, 'OCR 분석에 실패했습니다.')
        throw err
      } finally {
        this.analyzing = false
      }
    },

    async confirmOcr() {
      if (!this.ocrUploadId) return
      this.error = null

      if (!isValidOcrItems(this.ocrItems)) {
        this.error = '항목명과 금액을 모두 입력해주세요. (금액 칸이 비어 있으면 저장할 수 없어요)'
        return
      }

      this.saving = true
      try {
        const { data } = await confirmAssetCapture(this.ocrUploadId, this.ocrItems)
        this.ocrUploadId = null
        this.ocrItems = []
        // 모달이 어느 화면 위에서 열렸든 대시보드/관리 화면이 바로 최신값을 보도록 갱신
        await Promise.all([this.loadAssets(), this.loadDashboard()])
        return data
      } catch (err: any) {
        this.error = extractErrorMessage(err, '저장에 실패했습니다.')
        throw err
      } finally {
        this.saving = false
      }
    },

    resetOcrDraft() {
      this.ocrUploadId = null
      this.ocrItems = []
      this.error = null
    },

    openUploadModal() {
      this.showUploadModal = true
    },

    closeUploadModal() {
      this.showUploadModal = false
      this.resetOcrDraft()
    },
  },
})
