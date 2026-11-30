#!/usr/bin/env python3
"""index.html 조립 — room.svg 와 data.json 을 템플릿에 넣는다.

    python3 tools/build.py

- src/index.template.html 의 <!--ROOM--> 자리에 room.svg 를 넣는다.
- /*SNAPSHOT*/null/*END*/ 자리에 data.json 을 그대로 넣는다(오프라인 첫 화면용).
room.svg 나 data.json 을 고친 뒤에는 이 스크립트를 다시 돌린다.
"""
from __future__ import annotations

import json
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

    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"index.html {len(html):,} bytes · 항목 {sum(len(s['items']) for s in data['sections'])}건")


if __name__ == "__main__":
    main()
