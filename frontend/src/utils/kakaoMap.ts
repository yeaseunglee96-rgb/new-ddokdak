/**
 * Kakao Maps SDK 단일 로더.
 *
 * - 스크립트를 한 번만 삽입한다(컴포넌트가 재마운트돼도 중복 로딩 없음).
 * - JavaScript 키는 import.meta.env.VITE_KAKAO_MAP_API_KEY 로 주입(하드코딩 금지).
 * - services 라이브러리(Places/Geocoder)를 함께 로드한다.
 * - 반환 Promise 는 캐싱되어 동시 호출에도 한 번만 실제 로딩된다.
 */
const KAKAO_SDK_ID = 'kakao-maps-sdk'
let kakaoPromise: Promise<any> | null = null

export function loadKakaoMaps(): Promise<any> {
  if (kakaoPromise) return kakaoPromise

  kakaoPromise = new Promise((resolve, reject) => {
    // 이미 SDK 객체가 있는 경우(다른 경로로 로드됨)
    if (window.kakao && window.kakao.maps) {
      window.kakao.maps.load(() => resolve(window.kakao))
      return
    }

    const appKey = import.meta.env.VITE_KAKAO_MAP_API_KEY
    if (!appKey) {
      kakaoPromise = null
      reject(new Error('VITE_KAKAO_MAP_API_KEY 가 설정되지 않았습니다. frontend/.env 를 확인하세요.'))
      return
    }

    const onLoad = () => window.kakao.maps.load(() => resolve(window.kakao))
    const onError = () => {
      kakaoPromise = null
      reject(new Error('Kakao Maps SDK 를 불러오지 못했습니다. 네트워크 또는 키/도메인 설정을 확인하세요.'))
    }

    // 이미 스크립트 태그가 삽입돼 있으면 재사용(중복 삽입 방지)
    const existing = document.getElementById(KAKAO_SDK_ID) as HTMLScriptElement | null
    if (existing) {
      existing.addEventListener('load', onLoad)
      existing.addEventListener('error', onError)
      return
    }

    const script = document.createElement('script')
    script.id = KAKAO_SDK_ID
    script.async = true
    script.src =
      `https://dapi.kakao.com/v2/maps/sdk.js?appkey=${appKey}&libraries=services&autoload=false`
    script.addEventListener('load', onLoad)
    script.addEventListener('error', onError)
    document.head.appendChild(script)
  })

  return kakaoPromise
}
