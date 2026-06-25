export type AssetCategory = 'HOLD_INVEST' | 'INSURANCE_PENSION' | 'REAL_ESTATE_ETC'

export const CATEGORY_LABELS: Record<AssetCategory, string> = {
  HOLD_INVEST: '보유·투자',
  INSURANCE_PENSION: '보험·연금',
  REAL_ESTATE_ETC: '부동산 및 기타',
}

export const CATEGORY_ORDER: AssetCategory[] = ['HOLD_INVEST', 'INSURANCE_PENSION', 'REAL_ESTATE_ETC']

// 카테고리별 추이(누적 영역) 차트 색상
export const CATEGORY_COLORS: Record<AssetCategory, string> = {
  HOLD_INVEST: '#7c3aed',
  INSURANCE_PENSION: '#0ea5e9',
  REAL_ESTATE_ETC: '#f59e0b',
}

export type AssetType =
  | 'DEPOSIT'
  | 'SAVINGS'
  | 'FOREIGN_CURRENCY'
  | 'STOCK'
  | 'ETF'
  | 'FUND'
  | 'CRYPTO'
  | 'INSURANCE'
  | 'PENSION'
  | 'REAL_ESTATE'
  | 'VEHICLE'
  | 'OTHER'

export const ASSET_TYPE_LABELS: Record<AssetType, string> = {
  DEPOSIT: '예금',
  SAVINGS: '적금',
  FOREIGN_CURRENCY: '외화예금',
  STOCK: '주식',
  ETF: 'ETF',
  FUND: '펀드',
  CRYPTO: '가상자산',
  INSURANCE: '보험',
  PENSION: '연금',
  REAL_ESTATE: '부동산',
  VEHICLE: '자동차',
  OTHER: '기타',
}

export const ASSET_TYPE_ORDER: AssetType[] = [
  'DEPOSIT', 'SAVINGS', 'FOREIGN_CURRENCY', 'STOCK', 'ETF', 'FUND',
  'CRYPTO', 'INSURANCE', 'PENSION', 'REAL_ESTATE', 'VEHICLE', 'OTHER',
]

// 유형별로 서로 충분히 다른 색을 줘서 비중 차트/태그에서 한눈에 구분되게 한다.
export const ASSET_TYPE_COLORS: Record<AssetType, string> = {
  DEPOSIT: '#3b82f6',
  SAVINGS: '#10b981',
  FOREIGN_CURRENCY: '#06b6d4',
  STOCK: '#7c3aed',
  ETF: '#ec4899',
  FUND: '#f59e0b',
  CRYPTO: '#f97316',
  INSURANCE: '#84cc16',
  PENSION: '#6366f1',
  REAL_ESTATE: '#ef4444',
  VEHICLE: '#64748b',
  OTHER: '#78716c',
}

// 수량/현재가를 같이 보여주는 유형 (개별 종목성 자산)
export const ITEMIZED_ASSET_TYPES: AssetType[] = ['STOCK', 'ETF', 'FUND', 'CRYPTO']

export interface Asset {
  id: number
  category: AssetCategory
  category_display: string
  asset_type: AssetType
  asset_type_display: string
  group: string
  institution: string
  item_name: string
  amount: number
  quantity: number | null
  current_price: number | null
  memo: string
  snapshot_date: string
  created_at: string
  updated_at: string
}

export interface OCRPreviewItem {
  category: AssetCategory
  asset_type: AssetType
  group: string
  institution: string
  item_name: string
  amount: number
  quantity: number | null
  current_price: number | null
  is_update: boolean
  existing_amount: number | null
}

export interface DashboardBreakdownItem {
  category: AssetCategory
  category_display: string
  asset_type: AssetType
  asset_type_display: string
  label: string
  amount: number
}

export interface OCRUploadResponse {
  upload_id: string
  items: OCRPreviewItem[]
}

export interface OCRConfirmResponse {
  created: number
  updated: number
  total_amount: number
  category_totals: Partial<Record<AssetCategory, number>>
  snapshot: {
    id: number
    captured_at: string
    total_amount: number
    category_totals: Partial<Record<AssetCategory, number>>
    source_image: string | null
  }
}

export interface DashboardTrendPoint {
  captured_at: string
  total_amount: number
  category_totals: Partial<Record<AssetCategory, number>>
}

export interface DashboardData {
  total_amount: number
  category_totals: Partial<Record<AssetCategory, number>>
  detailed_breakdown: DashboardBreakdownItem[]
  diff_amount: number | null
  diff_percent: number | null
  trend: DashboardTrendPoint[]
  last_updated: string | null
}
