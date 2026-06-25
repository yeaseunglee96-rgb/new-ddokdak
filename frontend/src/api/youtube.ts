import axios from 'axios'

const YOUTUBE_API_KEY = import.meta.env.VITE_YOUTUBE_API_KEY
const YOUTUBE_BASE_URL = 'https://www.googleapis.com/youtube/v3'

const youtubeApi = axios.create({
  baseURL: YOUTUBE_BASE_URL,
  params: {
    key: YOUTUBE_API_KEY,
  },
})

export const searchVideos = async (query: string, maxResults = 10) => {
  if (!YOUTUBE_API_KEY) {
    throw new Error('Missing VITE_YOUTUBE_API_KEY')
  }

  const response = await youtubeApi.get('/search', {
    params: {
      part: 'snippet',
      maxResults,
      q: query,
      type: 'video',
    },
  })
  return response.data.items
}

export const getVideoDetail = async (videoId: string) => {
  if (!YOUTUBE_API_KEY) {
    throw new Error('Missing VITE_YOUTUBE_API_KEY')
  }

  const response = await youtubeApi.get('/videos', {
    params: {
      part: 'snippet,contentDetails,statistics',
      id: videoId,
    },
  })
  return response.data.items[0]
}

export default youtubeApi
