#!/usr/bin/env python3
"""index.html 조립 — room.svg 와 data.json 을 템플릿에 넣는다.

    python3 tools/build.py

- src/index.template.html 의 <!--ROOM--> 자리에 room.svg 를 넣는다.
- /*SNAPSHOT*/null/*END*/ 자리에 data.json 을 그대로 넣는다(오프라인 첫 화면용).
room.svg 나 data.json 을 고친 뒤에는 이 스크립트를 다시 돌린다.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    template = (ROOT / "src" / "index.template.html").read_text(encoding="utf-8")
    room = (ROOT / "room.svg").read_text(encoding="utf-8").strip()
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))

    if "<!--ROOM-->" not in template:
        raise SystemExit("템플릿에 <!--ROOM--> 자리가 없습니다")
    html = template.replace("<!--ROOM-->", room)

    snapshot = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html = html.replace("/*SNAPSHOT*/null/*END*/", snapshot)

    # 배포 확인용 빌드 표식 — update_and_push.sh --verify 가 이 값을 배포 주소에서 찾는다
    stamp = datetime.now(timezone(timedelta(hours=9))).strftime('%Y-%m-%dT%H:%M:%S+09:00')
    html = html.replace('<meta charset="utf-8">',
                        '<meta charset="utf-8">\n<meta name="build" content="' + stamp + '">', 1)

    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"build {stamp} · index.html {len(html):,} bytes · 항목 {sum(len(s['items']) for s in data['sections'])}건")


if __name__ == "__main__":
    main()
