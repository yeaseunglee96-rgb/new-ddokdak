import { ASSET_TYPE_COLORS, type DashboardBreakdownItem } from '@/types/assets'

// 같은 유형(예: 주식)이면 종목이 몇 개든 항상 같은 색을 쓴다. 유형 단위로만 구분되게.
export function breakdownColors(breakdown: DashboardBreakdownItem[]): string[] {
  return breakdown.map((item) => ASSET_TYPE_COLORS[item.asset_type] ?? '#94a3b8')
}
