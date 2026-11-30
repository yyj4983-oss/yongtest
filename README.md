# 호정의 비서 보드

지니님의 하루를 한 화면에 모은 인터랙티브 PWA입니다. 아침 브리핑 때 `data.json` 하나만
새로 쓰고 밀어 올리면, 홈 화면에 깔아 둔 웹앱이 다음에 열릴 때 바로 새 내용을 보여 줍니다.

- 앱 주소: **https://yyj4983-oss.github.io/yongtest/**
- 저장소: https://github.com/yyj4983-oss/yongtest (`gh-pages` 브랜치를 배포에 쓴다)

## 파일

| 파일 | 역할 |
|---|---|
| `index.html` | 화면 전체(스타일·스크립트·방 그림 포함). `tools/build.py`가 만든 결과물이라 직접 고치지 않는다. |
| `data.json` | **여기만 고치면 된다.** 오늘 요약 + 네 묶음(영상·쇼츠 / 블로그 / 택배·구독·계정 / 경품·공모전·관심사) |
| `src/index.template.html` | 화면 템플릿(마크업·CSS·JS) |
| `room.svg` | 직접 그린 아이소메트릭 방. `tools/make_room_svg.py`가 만든다 |
| `manifest.json` · `sw.js` | 홈 화면 설치용 정보와 서비스 워커(네트워크 우선) |
| `icons/` | 192·512·180·32px PNG 아이콘 |
| `tools/build.py` | `room.svg` + `data.json` → `index.html` 조립 |
| `tools/make_room_svg.py` | 방 그림 다시 그리기(`--preview`로 확인용 HTML도 만든다) |
| `tools/make_icons.py` | 아이콘 다시 만들기 |
| `update_and_push.sh` | 데이터 확인 → 조립 → `gh-pages` 커밋·푸시(→ 필요하면 배포 확인까지) |

## 아침에 하는 일

```bash
cd /workspace/projects/pickle-dashboard
# 1) data.json 을 오늘 내용으로 고친다 (아래 형식)
# 2) 올린다
./update_and_push.sh -m "12/2 아침 브리핑 반영" --verify
```

`--data` 로 다른 경로의 JSON 을 넘기면 형식 검사 후 `data.json` 을 대신 채웁니다.

```bash
./update_and_push.sh --data /workspace/work/board-2026-12-02.json -m "12/2 아침 브리핑" --verify
```

## data.json 형식

```json
{
  "updatedAt": "2026-12-02T07:45:00+09:00",
  "updatedLabel": "12월 2일 오전 7시 45분",
  "today": {
    "dateLabel": "12월 2일 수요일",
    "headline": "오늘은 비번일입니다.",
    "place": "도화동",
    "weather": { "low": 1, "high": 9, "summary": "흐림", "dust": "미세먼지 보통", "advice": "" },
    "shift": { "label": "비번", "detail": "" },
    "alert": { "when": "12/4(금) 14:00", "text": "겹치는 일정이 있습니다." }
  },
  "sections": [
    {
      "id": "video", "emoji": "🎬", "title": "영상·쇼츠", "subtitle": "Minute Borders · 맛의 계보",
      "category": "work",
      "items": [
        { "id": "v1", "title": "…", "meta": "…", "status": "공개", "tone": "done",
          "links": [{ "label": "영상 보기", "href": "https://youtu.be/…" }] }
      ]
    }
  ]
}
```

- `category`: `work`(영상·블로그) / `life`(생활·택배) / `income`(수익·공모전) — 탭과 연결된다.
- `tone`: `done` `wait` `soon` `auto` `hold` — 상태 알약 색.
- 항목 `id` 는 화면에서 "챙김" 체크를 기억하는 열쇠라서, 같은 일이면 되도록 그대로 둔다.
- `alert` 는 없어도 된다.

## 방 그림 고치기

```bash
python3 tools/make_room_svg.py --preview   # room.svg + room-preview.html
python3 tools/build.py                     # index.html 에 반영
```

방 안의 물건을 누르면 그 자리로 이동한다. 연결은 `make_room_svg.py` 의 `id="hot-…"`
(`hot-video`, `hot-blog`, `hot-boxes`, `hot-income`, `hot-today`, `hot-window`, `hot-char`)와
`index.template.html` 의 `bindRoom()` 매핑표가 짝을 이룬다.

## 배포 구조에 대한 메모

`gh repo create` 는 이 GitHub 연결에 Administration 권한이 없어 막힌다(`Resource not
accessible by integration`). 그래서 기존 공개 저장소 `yongtest` 의 `gh-pages` 브랜치로
배포한다. GitHub Pages 는 `gh-pages` 브랜치를 자동으로 서비스하며, 주소는 저장소 이름을
따라 `https://yyj4983-oss.github.io/yongtest/` 가 된다.

## 공개 범위

공개 저장소다. 전화번호, 상세 주소, 이메일 원문, 계정 정보는 넣지 않는다. 동네 이름과
공개 블로그·유튜브 링크까지만 쓴다.
