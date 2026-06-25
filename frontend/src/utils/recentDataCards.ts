export interface RecentDataCard {
  card_type: 'deposit' | 'saving' | 'stock' | 'dart' | 'news' | 'video' | 'prescription'
  external_id: string
  title: string
  subtitle?: string
  url?: string
  payload?: Record<string, unknown>
}

const STORAGE_KEY = 'ddokdi_recent_data_cards'

export const rememberDataCard = (card: RecentDataCard) => {
  const cards: RecentDataCard[] = (() => {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    } catch {
      return []
    }
  })()

  const deduplicated = cards.filter(
    (item) => !(item.card_type === card.card_type && item.external_id === card.external_id),
  )
  localStorage.setItem(STORAGE_KEY, JSON.stringify([card, ...deduplicated].slice(0, 10)))
}

export const getRecentDataCards = () => {
  const cards: RecentDataCard[] = (() => {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    } catch {
      return []
    }
  })()

  const savedVideos: RecentDataCard[] = (() => {
    try {
      const videos = JSON.parse(localStorage.getItem('savedVideos') || '[]') as any[]
      return videos.map((video) => ({
        card_type: 'video',
        external_id: String(video.id),
        title: video.title,
        subtitle: video.channelTitle || '나중에 볼 영상',
        url: `/video/${video.id}`,
        payload: {
          thumbnail: video.thumbnail,
          channelTitle: video.channelTitle,
        },
      }))
    } catch {
      return []
    }
  })()

  const merged = [...cards, ...savedVideos].filter((card) => card.external_id && card.title)
  const seen = new Set<string>()
  return merged.filter((card) => {
    const key = `${card.card_type}-${card.external_id}`
    if (seen.has(key)) return false
    seen.add(key)
    return true
  }).slice(0, 10)
}
