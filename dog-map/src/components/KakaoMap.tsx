import { useEffect, useRef } from 'react'
import { CATEGORY_META, type Place } from '../types'

interface Props {
  places: Place[]
  selectedId: string | null
  onSelect: (id: string | null) => void
}

const SEOUL_CENTER = { lat: 37.5665, lng: 126.978 }

function pinElement(place: Place, selected: boolean, onClick: () => void): HTMLElement {
  const meta = CATEGORY_META[place.category]
  const el = document.createElement('button')
  el.type = 'button'
  el.className = `map-pin${selected ? ' map-pin--selected' : ''}`
  el.style.setProperty('--pin-color', meta.color)
  el.setAttribute('aria-label', place.name)
  el.innerHTML = `<span class="map-pin__emoji">${meta.emoji}</span>`
  el.addEventListener('click', (event) => {
    event.stopPropagation()
    onClick()
  })
  return el
}

export function KakaoMap({ places, selectedId, onSelect }: Props) {
  const containerRef = useRef<HTMLDivElement>(null)
  const mapRef = useRef<any>(null)
  const overlaysRef = useRef<any[]>([])

  // 지도 인스턴스는 한 번만 만든다.
  useEffect(() => {
    if (!containerRef.current || mapRef.current) return
    const { kakao } = window
    const map = new kakao.maps.Map(containerRef.current, {
      center: new kakao.maps.LatLng(SEOUL_CENTER.lat, SEOUL_CENTER.lng),
      level: 8,
    })
    map.addControl(new kakao.maps.ZoomControl(), kakao.maps.ControlPosition.RIGHT)
    kakao.maps.event.addListener(map, 'click', () => onSelect(null))
    mapRef.current = map
  }, [onSelect])

  // 필터 결과가 바뀔 때마다 핀을 다시 그리고 보이는 영역을 맞춘다.
  useEffect(() => {
    const map = mapRef.current
    if (!map) return
    const { kakao } = window

    overlaysRef.current.forEach((overlay) => overlay.setMap(null))
    overlaysRef.current = places.map((place) => {
      const overlay = new kakao.maps.CustomOverlay({
        position: new kakao.maps.LatLng(place.lat, place.lng),
        content: pinElement(place, place.id === selectedId, () => onSelect(place.id)),
        yAnchor: 1,
        zIndex: place.id === selectedId ? 10 : 1,
      })
      overlay.setMap(map)
      return overlay
    })

    if (places.length === 0) return
    const bounds = new kakao.maps.LatLngBounds()
    places.forEach((place) => bounds.extend(new kakao.maps.LatLng(place.lat, place.lng)))
    map.setBounds(bounds, 60, 60, 60, 60)
  }, [places, selectedId, onSelect])

  // 목록에서 고른 장소로 지도를 이동시킨다.
  useEffect(() => {
    const map = mapRef.current
    if (!map || !selectedId) return
    const place = places.find((item) => item.id === selectedId)
    if (!place) return
    map.panTo(new window.kakao.maps.LatLng(place.lat, place.lng))
  }, [selectedId, places])

  useEffect(() => {
    return () => {
      overlaysRef.current.forEach((overlay) => overlay.setMap(null))
      overlaysRef.current = []
    }
  }, [])

  return <div className="map" ref={containerRef} role="application" aria-label="반려견 동반 장소 지도" />
}
