import api from '@/api'
import type {
  Asset,
  AssetCategory,
  DashboardData,
  OCRConfirmResponse,
  OCRPreviewItem,
  OCRUploadResponse,
} from '@/types/assets'

export function fetchAssets(category?: AssetCategory) {
  return api.get<Asset[]>('/assets/api/', { params: category ? { category } : {} })
}

export function createAsset(payload: Omit<Asset, 'id' | 'category_display' | 'asset_type_display' | 'snapshot_date' | 'created_at' | 'updated_at'>) {
  return api.post<Asset>('/assets/api/', payload)
}

export function updateAsset(id: number, payload: Partial<Pick<Asset, 'category' | 'asset_type' | 'group' | 'institution' | 'item_name' | 'amount' | 'quantity' | 'current_price' | 'memo'>>) {
  return api.patch<Asset>(`/assets/api/${id}/`, payload)
}

export function deleteAsset(id: number) {
  return api.delete(`/assets/api/${id}/`)
}

export function uploadAssetCapture(image: File) {
  const formData = new FormData()
  formData.append('image', image)
  // Content-Type을 직접 지정하지 않아야 axios/브라우저가 multipart boundary를 자동으로 채운다.
  // 직접 'multipart/form-data'를 지정하면 boundary가 빠져 Django가 FILES를 못 읽는다.
  return api.post<OCRUploadResponse>('/assets/api/ocr/upload/', formData)
}

export function confirmAssetCapture(uploadId: string, items: OCRPreviewItem[]) {
  const payload = {
    upload_id: uploadId,
    items: items.map(({ category, asset_type, group, institution, item_name, amount, quantity, current_price }) => ({
      category,
      asset_type,
      group,
      institution,
      item_name,
      amount,
      quantity,
      current_price,
    })),
  }
  return api.post<OCRConfirmResponse>('/assets/api/ocr/confirm/', payload)
}

export function fetchDashboard() {
  return api.get<DashboardData>('/assets/api/dashboard/')
}
