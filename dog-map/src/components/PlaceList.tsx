import { useEffect, useRef } from 'react'
import { CATEGORY_META, INDOOR_LABEL, type Place } from '../types'

interface Props {
  places: Place[]
  selectedId: string | null
  onSelect: (id: string) => void
}

export function PlaceList({ places, selectedId, onSelect }: Props) {
  const listRef = useRef<HTMLUListElement>(null)

  // 지도 핀을 클릭했을 때 목록에서도 해당 항목이 보이도록 스크롤한다.
  useEffect(() => {
    if (!selectedId || !listRef.current) return
    const node = listRef.current.querySelector(`[data-place-id="${selectedId}"]`)
    node?.scrollIntoView({ block: 'nearest', behavior: 'smooth' })
  }, [selectedId])

  if (places.length === 0) {
    return <p className="empty">조건에 맞는 장소가 없습니다. 카테고리를 다시 선택해 보세요.</p>
  }

  return (
    <ul className="list" ref={listRef}>
      {places.map((place) => {
        const meta = CATEGORY_META[place.category]
        return (
          <li key={place.id} data-place-id={place.id}>
            <button
              type="button"
              className={`card${place.id === selectedId ? ' card--selected' : ''}`}
              style={{ '--card-color': meta.color } as React.CSSProperties}
              onClick={() => onSelect(place.id)}
            >
              <span className="card__head">
                <span className="card__name">{place.name}</span>
                <span className="card__badge">
                  {meta.emoji} {meta.label}
                </span>
              </span>
              <span className="card__address">{place.address}</span>
              <span className="card__desc">{place.description}</span>
              <span className="card__tags">
                <span className={`tag tag--${place.indoor}`}>{INDOOR_LABEL[place.indoor]}</span>
                <span className="tag">{place.sizeLimit}</span>
                {place.phone && <span className="tag">{place.phone}</span>}
              </span>
            </button>
          </li>
        )
      })}
    </ul>
  )
}
