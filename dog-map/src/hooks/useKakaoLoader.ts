import { useEffect, useState } from 'react'

export type LoaderStatus = 'no-key' | 'loading' | 'ready' | 'error'

const SDK_ID = 'kakao-maps-sdk'

/**
 * 카카오 지도 SDK를 한 번만 로드한다.
 * autoload=false 로 받아온 뒤 kakao.maps.load() 콜백에서 준비 완료를 알린다.
 */
export function useKakaoLoader(appKey: string | undefined): LoaderStatus {
  const [status, setStatus] = useState<LoaderStatus>(() => (appKey ? 'loading' : 'no-key'))

  useEffect(() => {
    if (!appKey) {
      setStatus('no-key')
      return
    }

    if (window.kakao?.maps?.Map) {
      setStatus('ready')
      return
    }

    const done = () => window.kakao.maps.load(() => setStatus('ready'))
    const fail = () => setStatus('error')

    const existing = document.getElementById(SDK_ID) as HTMLScriptElement | null
    const script = existing ?? document.createElement('script')

    script.addEventListener('load', done)
    script.addEventListener('error', fail)

    if (!existing) {
      script.id = SDK_ID
      script.async = true
      script.src = `https://dapi.kakao.com/v2/maps/sdk.js?appkey=${appKey}&autoload=false&libraries=services`
      document.head.appendChild(script)
    }

    return () => {
      script.removeEventListener('load', done)
      script.removeEventListener('error', fail)
    }
  }, [appKey])

  return status
}
