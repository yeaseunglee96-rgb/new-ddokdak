/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Kakao Developers JavaScript 키 (REST 키 아님) */
  readonly VITE_KAKAO_MAP_API_KEY: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}

interface Window {
  kakao: any
}
