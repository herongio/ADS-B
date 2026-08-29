# 🐾 멍맵 (dog-map)

반려견과 함께 갈 수 있는 장소를 카카오맵 위에서 찾아보는 웹 앱입니다.

- 카테고리별(공원 · 카페 · 음식점 · 동물병원 · 호텔 · 용품샵) 지도 마커
- 카테고리 다중 필터 + 이름/주소 키워드 검색
- 목록 ↔ 지도 양방향 선택 (핀 클릭 시 목록 스크롤, 카드 클릭 시 지도 이동)
- 실내 동반 가능 여부 · 견종 크기 제한 표시

## 기술 스택

Vite 5 · React 18 · TypeScript 5 · 카카오맵 JavaScript SDK

## 시작하기

```bash
npm install
cp .env.example .env    # VITE_KAKAO_MAP_KEY 값을 채워 주세요
npm run dev             # http://localhost:5173
```

### 카카오맵 키 발급

1. [카카오 개발자 콘솔](https://developers.kakao.com)에서 애플리케이션을 만듭니다.
2. **앱 키 > JavaScript 키**를 복사해 `.env` 의 `VITE_KAKAO_MAP_KEY` 에 넣습니다.
3. **플랫폼 > Web** 에 `http://localhost:5173` 을 등록합니다. 등록하지 않으면 SDK가 거부됩니다.

키가 없어도 앱은 실행되며, 지도 영역에 설정 안내가 표시되고 목록/필터는 정상 동작합니다.

## 스크립트

| 명령 | 설명 |
| --- | --- |
| `npm run dev` | 개발 서버 |
| `npm run build` | 타입 검사 후 프로덕션 빌드 |
| `npm run preview` | 빌드 결과 미리보기 |
| `npm run typecheck` | 타입 검사만 실행 |

## 구조

```
src/
  components/
    CategoryFilter.tsx      카테고리 칩 필터
    KakaoMap.tsx            지도 · 커스텀 오버레이 핀 관리
    PlaceList.tsx           장소 카드 목록
  data/places.ts            샘플 장소 데이터
  hooks/useKakaoLoader.ts   카카오 SDK 1회 로딩
  types.ts                  Place 타입과 카테고리 메타데이터
  App.tsx                   필터 · 검색 · 선택 상태
```

## 데이터에 대해

`src/data/places.ts` 의 장소 정보는 **UI 확인용 샘플 데이터**입니다. 좌표와 동반 조건은
실제 운영 정보와 다를 수 있습니다. 실서비스에서는 공공데이터포털의 "반려동물 동반 가능
시설" 데이터셋이나 자체 DB로 교체하세요.

## 다음 단계 아이디어

- 장소 상세 페이지와 사용자 리뷰
- 현재 위치 기반 주변 검색 및 거리순 정렬
- 산책 경로 기록
