export const LEVEL_POINT_THRESHOLDS = [
  0, 50, 120, 220, 350, 520, 720, 950, 1200, 1500,
  1830, 2200, 2600, 3030, 3500, 4000, 4550, 5150, 5800, 6500,
  7250, 8050, 8900, 9800, 10750, 11750, 12800, 13900, 15100, 16400,
]

const LEGACY_LEVEL_NUMBER_BY_NAME: Record<string, number> = {
  bronze: 1,
  silver: 2,
  gold: 3,
  platinum: 4,
  diamond: 5,
  '브론즈': 1,
  '실버': 2,
  '골드': 3,
  '플래티넘': 4,
  '다이아몬드': 5,
}

export const normalizeUserLevel = (level?: string | number | null) => {
  if (typeof level === 'number') return Math.max(1, Math.min(30, level))
  if (level === null || level === undefined || level === '') return 1

  const raw = String(level).trim()
  const numeric = Number(raw)
  if (Number.isFinite(numeric) && numeric > 0) return Math.max(1, Math.min(30, Math.floor(numeric)))

  return LEGACY_LEVEL_NUMBER_BY_NAME[raw.toLowerCase()] ?? LEGACY_LEVEL_NUMBER_BY_NAME[raw] ?? 1
}

export const calculateUserLevel = (points?: number | null) => {
  const safePoints = Math.max(0, points || 0)
  let level = 1

  LEVEL_POINT_THRESHOLDS.forEach((threshold, index) => {
    if (safePoints >= threshold) level = index + 1
  })

  return level
}

export const getLevelRange = (level: number) => {
  const normalized = Math.max(1, Math.min(30, Math.floor(level || 1)))
  return {
    min: LEVEL_POINT_THRESHOLDS[normalized - 1],
    max: normalized >= 30 ? null : LEVEL_POINT_THRESHOLDS[normalized],
  }
}

export const formatUserLevel = (level?: string | number | null) => {
  return `Lv. ${normalizeUserLevel(level)}`
}

export const getTierKeyFromScore = (score?: number | null) => {
  const percent = Math.round((score || 0) * 100)
  if (percent >= 90) return 'diamond'
  if (percent >= 75) return 'platinum'
  if (percent >= 60) return 'gold'
  if (percent >= 40) return 'silver'
  return 'bronze'
}

export const formatLearningTier = (score?: number | null) => {
  const tierKey = getTierKeyFromScore(score)
  return {
    bronze: 'Bronze',
    silver: 'Silver',
    gold: 'Gold',
    platinum: 'Platinum',
    diamond: 'Diamond',
  }[tierKey]
}

export const getTierBorderColor = (score?: number | null) => {
  const tierKey = getTierKeyFromScore(score)
  return {
    bronze: '#B87345',
    silver: '#AEB8C6',
    gold: '#F3B72F',
    platinum: '#7DD3FC',
    diamond: '#A78BFA',
  }[tierKey]
}

export const getTierBadgeClass = (score?: number | null) => {
  return `tier-badge-${getTierKeyFromScore(score)}`
}

export const getTierGradient = (score?: number | null) => {
  const tierKey = getTierKeyFromScore(score)
  return {
    bronze: 'linear-gradient(135deg, #F7D3AD 0%, #B87345 55%, #7C4A2D 100%)',
    silver: 'linear-gradient(135deg, #FFFFFF 0%, #AEB8C6 55%, #7B8794 100%)',
    gold: 'linear-gradient(135deg, #FFF7C2 0%, #F3B72F 52%, #B7791F 100%)',
    platinum: 'linear-gradient(135deg, #F0F9FF 0%, #BAE6FD 38%, #7DD3FC 72%, #E0F2FE 100%)',
    diamond: 'linear-gradient(135deg, #E0F2FE 0%, #7DD3FC 34%, #A78BFA 72%, #F5F3FF 100%)',
  }[tierKey]
}

export const getTierRingStyle = (score?: number | null) => {
  const color = getTierBorderColor(score)
  return {
    borderColor: color,
    boxShadow: `0 0 0 1px rgba(255,255,255,0.72), 0 0 16px ${color}73`,
  }
}
