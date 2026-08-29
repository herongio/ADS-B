# ADS-B

A Python project for working with ADS-B (Automatic Dependent Surveillance–Broadcast) data — the signals aircraft broadcast with their position, altitude, and identity.

## ADS-B 측정값 검사 대시보드

`dump1090` 같은 수신기가 이미 디코딩한 항공기 메시지(SBS/BaseStation 피드)를 받아, 고도·속도·위치·수직속도·스쿽 값이 물리적으로 타당한지 실시간으로 검사하고 웹 대시보드로 보여줍니다.

**검사 항목**
- 범위 검사: 고도, 지상속도, 수직속도, 위도/경도, 스쿽 코드가 유효 범위 안에 있는지
- 변화율 검사: 직전 값 대비 짧은 시간에 물리적으로 불가능한 고도/속도 변화나 위치 도약이 있는지 (디코딩 오류로 인한 순간적인 튐 값을 잡아냅니다)

### 실행하기

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

수신기가 없어도 샘플 데이터로 바로 확인할 수 있습니다 (기본값):

```bash
python -m adsb_check.app --source demo
```

실제 `dump1090` 수신기(SBS 포트, 기본 30003)에 연결하려면:

```bash
python -m adsb_check.app --source live --host <dump1090-host> --port 30003
```

브라우저에서 http://127.0.0.1:8000 접속하면 대시보드가 보입니다.

### 테스트

```bash
pytest
```

### 프로젝트 구조

```
adsb_check/
├── app.py            # Flask 앱: /api/aircraft, 대시보드 서빙
├── sbs_client.py      # dump1090 SBS 피드 연결 (실시간 또는 로그 재생)
├── sbs_parser.py       # SBS 텍스트 라인 파싱
├── validator.py        # 항공기별 상태 추적 + 유효성 검사
└── static/index.html   # 대시보드 화면
sample_data/sample_sbs.log  # 데모/테스트용 샘플 SBS 로그 (의도적인 이상값 포함)
```

## Roadmap

- [ ] Mode S 원시 메시지 디코딩 (지금은 dump1090이 이미 디코딩한 값을 검사)
- [ ] 이상 항공기 알림 (웹훅/이메일 등)
- [ ] 검사 이력 저장 및 통계
