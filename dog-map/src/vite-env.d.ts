/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_KAKAO_MAP_KEY?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}

// 카카오 지도 SDK는 공식 타입 패키지를 제공하지 않아 전역으로만 선언한다.
declare global {
  interface Window {
    kakao: any
  }
}

export {}
