export type Category = 'park' | 'cafe' | 'restaurant' | 'hospital' | 'hotel' | 'shop'

/** 실내 동반 가능 여부. 야외 전용 장소는 'outdoor-only'. */
export type IndoorPolicy = 'allowed' | 'outdoor-only' | 'unknown'

export interface Place {
  id: string
  name: string
  category: Category
  /** 위도 */
  lat: number
  /** 경도 */
  lng: number
  address: string
  description: string
  indoor: IndoorPolicy
  /** 동반 가능한 견종 크기 안내 */
  sizeLimit: string
  phone?: string
}

export interface CategoryMeta {
  label: string
  emoji: string
  color: string
}

export const CATEGORY_META: Record<Category, CategoryMeta> = {
  park: { label: '공원 · 놀이터', emoji: '🌳', color: '#2f9e6b' },
  cafe: { label: '카페', emoji: '☕', color: '#b3763a' },
  restaurant: { label: '음식점', emoji: '🍽️', color: '#d05a4a' },
  hospital: { label: '동물병원', emoji: '🏥', color: '#3a72c4' },
  hotel: { label: '호텔 · 숙소', emoji: '🛏️', color: '#7a5cc4' },
  shop: { label: '용품샵 · 미용', emoji: '🛍️', color: '#c2853a' },
}

export const CATEGORY_ORDER: Category[] = ['park', 'cafe', 'restaurant', 'hospital', 'hotel', 'shop']

export const INDOOR_LABEL: Record<IndoorPolicy, string> = {
  allowed: '실내 동반 가능',
  'outdoor-only': '야외(테라스)만 가능',
  unknown: '동반 조건 확인 필요',
}
