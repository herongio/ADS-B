import { useCallback, useMemo, useState } from 'react'
import { CategoryFilter } from './components/CategoryFilter'
import { KakaoMap } from './components/KakaoMap'
import { PlaceList } from './components/PlaceList'
import { PLACES } from './data/places'
import { useKakaoLoader } from './hooks/useKakaoLoader'
import { CATEGORY_ORDER, type Category } from './types'

function countByCategory() {
  return CATEGORY_ORDER.reduce(
    (acc, category) => {
      acc[category] = PLACES.filter((place) => place.category === category).length
      return acc
    },
    {} as Record<Category, number>,
  )
}

export default function App() {
  const [active, setActive] = useState<Set<Category>>(new Set())
  const [query, setQuery] = useState('')
  const [selectedId, setSelectedId] = useState<string | null>(null)

  const status = useKakaoLoader(import.meta.env.VITE_KAKAO_MAP_KEY)
  const counts = useMemo(countByCategory, [])

  const places = useMemo(() => {
    const keyword = query.trim().toLowerCase()
    return PLACES.filter((place) => {
      if (active.size > 0 && !active.has(place.category)) return false
      if (!keyword) return true
      return (
        place.name.toLowerCase().includes(keyword) ||
        place.address.toLowerCase().includes(keyword) ||
        place.description.toLowerCase().includes(keyword)
      )
    })
  }, [active, query])

  const toggle = useCallback((category: Category) => {
    setActive((prev) => {
      const next = new Set(prev)
      if (next.has(category)) next.delete(category)
      else next.add(category)
      return next
    })
  }, [])

  const reset = useCallback(() => setActive(new Set()), [])
  const select = useCallback((id: string | null) => setSelectedId(id), [])

  return (
    <div className="app">
      <header className="header">
        <h1 className="header__title">
          <span aria-hidden="true">🐾</span> 멍맵
        </h1>
        <p className="header__sub">반려견과 함께 갈 수 있는 장소를 지도에서 찾아보세요.</p>
      </header>

      <div className="layout">
        <aside className="sidebar">
          <input
            className="search"
            type="search"
            value={query}
            placeholder="장소, 주소 검색"
            onChange={(event) => setQuery(event.target.value)}
            aria-label="장소 검색"
          />
          <CategoryFilter counts={counts} active={active} onToggle={toggle} onReset={reset} />
          <p className="result-count">{places.length}곳</p>
          <PlaceList places={places} selectedId={selectedId} onSelect={select} />
        </aside>

        <main className="map-area">
          {status === 'ready' && <KakaoMap places={places} selectedId={selectedId} onSelect={select} />}
          {status === 'loading' && <div className="map-notice">지도를 불러오는 중입니다…</div>}
          {status === 'no-key' && (
            <div className="map-notice map-notice--setup">
              <h2>카카오맵 키가 필요합니다</h2>
              <ol>
                <li>
                  <a href="https://developers.kakao.com" target="_blank" rel="noreferrer">
                    카카오 개발자 콘솔
                  </a>
                  에서 앱을 만들고 <strong>JavaScript 키</strong>를 발급받으세요.
                </li>
                <li>
                  플랫폼 &gt; Web 에 <code>http://localhost:5173</code> 을 등록하세요.
                </li>
                <li>
                  <code>.env.example</code> 을 <code>.env</code> 로 복사하고{' '}
                  <code>VITE_KAKAO_MAP_KEY</code> 값을 채운 뒤 개발 서버를 다시 시작하세요.
                </li>
              </ol>
              <p>키가 없어도 왼쪽 목록과 카테고리 필터는 그대로 사용할 수 있습니다.</p>
            </div>
          )}
          {status === 'error' && (
            <div className="map-notice map-notice--error">
              지도 SDK를 불러오지 못했습니다. 키 값과 등록된 도메인을 확인해 주세요.
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
