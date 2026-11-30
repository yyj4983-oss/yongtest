#!/usr/bin/env python3
"""호정의 비서 보드 — 아이소메트릭 방 SVG 생성기.

좌표계
  바닥의 두 축을 (p, q) 로 잡는다. p 는 오른쪽 벽을 따라(뒤 모서리 → 오른쪽 모서리),
  q 는 왼쪽 벽을 따라(뒤 모서리 → 왼쪽 모서리) 늘어난다.
      P(p, q, h) = (500 + 2p - 2q, 300 + p + q - h)
  h 는 바닥에서 잰 높이(위로 갈수록 커진다).

  벽면은 <g transform="matrix(1, -0.5, 0, 1, 60, 520)"> 처럼 평면을 펴서 그린다.
  그러면 벽 위의 물건은 보통 사각형 좌표로 다룰 수 있다(위쪽이 음수 y).

사용법
  python3 tools/make_room_svg.py            -> room.svg
  python3 tools/make_room_svg.py --preview  -> room-preview.html (스크린숏 확인용)
"""
from __future__ import annotations

import sys
from pathlib import Path

W, H = 1000, 850
VIEW = "0 -50 1000 762"


def P(p: float, q: float, h: float = 0.0) -> tuple[float, float]:
    return (500 + 2 * p - 2 * q, 300 + p + q - h)


def pts(seq) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in seq)


def poly(seq, fill="none", stroke="none", sw=0.0, cls="", extra="") -> str:
    c = f' class="{cls}"' if cls else ""
    s = f' stroke="{stroke}" stroke-width="{sw:.1f}" stroke-linejoin="round"' if stroke != "none" else ""
    return f'<polygon points="{pts(seq)}" fill="{fill}"{s}{c}{extra}/>'


def box(p0, p1, q0, q1, top, bottom=0.0, top_fill="", right_fill="", left_fill="",
        stroke="none", sw=0.0, cls="", extra="") -> str:
    """아이소메트릭 상자. 앞 모서리(k2)가 화면 아래쪽."""
    b1 = P(p1, q0, bottom); b2 = P(p1, q1, bottom); b3 = P(p0, q1, bottom)
    t1 = P(p1, q0, top);    t2 = P(p1, q1, top);    t3 = P(p0, q1, top)
    t0 = P(p0, q0, top)
    out = []
    out.append(poly([t0, t1, t2, t3], top_fill, stroke, sw, cls, extra))
    out.append(poly([b1, b2, t2, t1], right_fill, stroke, sw, cls, extra))
    out.append(poly([b3, b2, t2, t3], left_fill, stroke, sw, cls, extra))
    return "".join(out)


def plane(x0, y0, skew, body) -> str:
    """벽면/화면 평면을 편 좌표계로 감싼다. skew=-0.5 이면 왼쪽 벽, +0.5면 오른쪽 벽."""
    return f'<g transform="matrix(1,{skew},0,1,{x0:.1f},{y0:.1f})">{body}</g>'


# ---------------------------------------------------------------- 벽·바닥
def build() -> str:
    o = []
    add = o.append

    add(f'<svg viewBox="{VIEW}" xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-label="호정의 방 그림. 모니터, 책상, 택배 상자, 달력, 창문, 아이디어 보드, 호정 캐릭터를 누르면 그 자리로 이동합니다.">')

    # ---- defs
    add("<defs>")
    add('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="var(--sky-1)"/><stop offset="1" stop-color="var(--sky-2)"/></linearGradient>')
    add('<linearGradient id="screen" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="var(--screen-1)"/><stop offset="1" stop-color="var(--screen-2)"/></linearGradient>')
    add('<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="var(--floor-1)"/><stop offset="1" stop-color="var(--floor-2)"/></linearGradient>')
    add('<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">'
        '<stop offset="0" stop-color="var(--glow)"/><stop offset="1" stop-color="var(--glow)" stop-opacity="0"/></radialGradient>')
    add('<radialGradient id="lampLight" cx="0.5" cy="0.5" r="0.5">'
        '<stop offset="0" stop-color="var(--warm)" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="var(--warm)" stop-opacity="0"/></radialGradient>')
    add("</defs>")

    # ---- 바닥
    add(poly([P(0, 0), P(220, 0), P(220, 220), P(0, 220)], "url(#floor)"))
    for q in range(20, 220, 26):
        a, b = P(0, q), P(220, q)
        add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
            f'stroke="var(--floor-line)" stroke-width="1.1" opacity=".55"/>')
    for p in range(22, 220, 22):
        a, b = P(p, 0), P(p, 220)
        add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
            f'stroke="var(--floor-line)" stroke-width="1.1" opacity=".35"/>')

    # ---- 벽
    add(poly([P(0, 220), P(0, 220, 340), P(0, 0, 340), P(0, 0)], "var(--wall-left)"))
    add(poly([P(0, 0), P(0, 0, 340), P(220, 0, 340), P(220, 0)], "var(--wall-right)"))
    # 벽 모서리 음영
    add(poly([P(0, 220), P(0, 0), P(0, 0, 340), P(0, 220, 340)], "none",
             stroke="var(--line)", sw=2))
    add(poly([P(0, 0), P(220, 0), P(220, 0, 340), P(0, 0, 340)], "none",
             stroke="var(--line)", sw=2))
    add(f'<line x1="{P(0,0,340)[0]}" y1="{P(0,0,340)[1]}" x2="{P(0,0)[0]}" y2="{P(0,0)[1]}" '
        f'stroke="var(--line)" stroke-width="2"/>')
    # 걸레받이
    add(poly([P(0, 220), P(0, 220, 16), P(0, 0, 16), P(0, 0)], "var(--skirting)"))
    add(poly([P(0, 0), P(0, 0, 16), P(220, 0, 16), P(220, 0)], "var(--skirting)"))

    # ================================================= 오른쪽 벽 (창문)
    right = []
    # 창틀 바깥
    right.append('<rect x="104" y="-306" width="196" height="182" rx="6" fill="var(--trim)"/>')
    right.append('<rect x="112" y="-298" width="180" height="166" rx="4" fill="url(#sky)"/>')
    # 구름 · 해
    right.append('<g class="sky-deco">'
                 '<circle cx="150" cy="-268" r="17" fill="var(--sun)"/>'
                 '<ellipse cx="215" cy="-255" rx="26" ry="11" fill="var(--cloud)" opacity=".95"/>'
                 '<ellipse cx="239" cy="-243" rx="19" ry="8" fill="var(--cloud)" opacity=".8"/>'
                 '<ellipse cx="240" cy="-216" rx="22" ry="9" fill="var(--cloud)" opacity=".6"/>'
                 '</g>')
    # 밤하늘 별
    right.append('<g class="stars" opacity="0">'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="var(--star)"/>'
                           for x, y, r in [(130, -286, 1.6), (168, -282, 1.2), (196, -290, 1.8),
                                           (232, -284, 1.3), (258, -272, 1.6), (146, -250, 1.1),
                                           (206, -240, 1.4), (268, -246, 1.2), (176, -226, 1.5)])
                 + "</g>")
    # 창살
    right.append('<rect x="199" y="-298" width="6" height="166" fill="var(--trim)"/>')
    right.append('<rect x="112" y="-222" width="180" height="6" fill="var(--trim)"/>')
    # 창대
    right.append('<rect x="98" y="-124" width="208" height="12" rx="3" fill="var(--trim-dark)"/>')
    # 커튼
    right.append('<path d="M104 -306 q26 60 10 182 l-26 0 q10 -96 -4 -182 z" fill="var(--curtain)" opacity=".9"/>')
    right.append('<path d="M300 -306 q-26 60 -10 182 l26 0 q-10 -96 4 -182 z" fill="var(--curtain)" opacity=".9"/>')
    # 액자
    right.append('<rect x="322" y="-286" width="86" height="66" rx="4" fill="var(--trim)"/>')
    right.append('<rect x="330" y="-278" width="70" height="50" rx="2" fill="var(--art)"/>')
    right.append('<path d="M336 -238 l16 -18 12 12 14 -20 16 26 z" fill="var(--art-2)"/>')
    right.append('<circle cx="350" cy="-266" r="6" fill="var(--sun)"/>')
    add(plane(500, 300, 0.5, '<g class="hot" id="hot-window"><title>날씨</title>' + "".join(right) + "</g>"))

    # ================================================= 왼쪽 벽 (달력 · 아이디어 보드)
    left_cal = []
    lc = left_cal
    # 달력
    lc.append('<rect x="54" y="-302" width="104" height="146" rx="5" fill="var(--paper)"/>')
    lc.append('<rect x="54" y="-302" width="104" height="30" rx="5" fill="var(--accent)"/>')
    lc.append('<rect x="54" y="-284" width="104" height="12" fill="var(--accent)"/>')
    lc.append('<rect x="70" y="-310" width="8" height="14" rx="4" fill="var(--trim-dark)"/>')
    lc.append('<rect x="134" y="-310" width="8" height="14" rx="4" fill="var(--trim-dark)"/>')
    lc.append('<text x="106" y="-272" font-size="17" font-weight="700" text-anchor="middle" '
                'fill="var(--ink)" font-family="system-ui, sans-serif">12</text>')
    for r in range(4):
        for c in range(5):
            x = 64 + c * 19
            y = -246 + r * 21
            hot = (r == 0 and c == 2)
            lc.append(f'<rect x="{x}" y="{y}" width="13" height="13" rx="2.5" '
                        f'fill="{"var(--accent)" if hot else "var(--paper-line)"}"/>')
    lc.append('<circle cx="118" cy="-236" r="12" fill="none" stroke="var(--pin-red)" stroke-width="2.6"/>')
    # 아이디어 보드
    left_board = []
    lb = left_board
    lc.append('<rect x="206" y="-292" width="168" height="136" rx="5" fill="var(--cork)"/>')
    lc.append('<rect x="206" y="-292" width="168" height="136" rx="5" fill="none" stroke="var(--cork-dark)" stroke-width="4"/>')
    notes = [
        ("var(--note-1)", 222, -276, 44, 40, -3),
        ("var(--note-2)", 278, -282, 40, 34, 2),
        ("var(--note-3)", 330, -270, 36, 44, 1),
        ("var(--note-1)", 232, -222, 50, 34, 2),
        ("var(--note-4)", 296, -230, 42, 44, -2),
        ("var(--note-3)", 348, -212, 24, 30, 3),
    ]
    for fill, x, y, w, h, rot in notes:
        lc.append(f'<g transform="rotate({rot} {x + w/2} {y + h/2})">'
                    f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}"/>'
                    f'<circle cx="{x + w/2}" cy="{y + 5}" r="3" fill="var(--pin-red)"/>'
                    f'<line x1="{x+7}" y1="{y+16}" x2="{x+w-7}" y2="{y+16}" stroke="var(--ink-soft)" stroke-width="1.6" opacity=".55"/>'
                    f'<line x1="{x+7}" y1="{y+23}" x2="{x+w-11}" y2="{y+23}" stroke="var(--ink-soft)" stroke-width="1.6" opacity=".4"/>'
                    f'</g>')
    # 실·압정
    lc.append('<path d="M244 -272 q40 -22 60 12" fill="none" stroke="var(--pin-red)" stroke-width="1.4" opacity=".7"/>')
    add(plane(60, 520, -0.5, '<g class="hot" id="hot-today"><title>오늘 일정·날씨</title>' + "".join(left_cal) +
         '</g><g class="hot" id="hot-income"><title>경품·공모전·관심사</title>' + "".join(left_board) + "</g>"))

    # ================================================= 바닥 물건
    # 러그 (캐릭터 아래)
    add('<ellipse cx="452" cy="524" rx="176" ry="78" fill="var(--rug-2)"/>')
    add('<ellipse cx="452" cy="518" rx="160" ry="68" fill="var(--rug-1)"/>')
    add('<ellipse cx="452" cy="518" rx="120" ry="48" fill="none" stroke="var(--rug-3)" stroke-width="3" opacity=".8"/>')

    # 책장(왼쪽 벽)
    add(box(0, 44, 62, 176, 92, 0, "var(--wood-top)", "var(--wood-dark)", "var(--wood)", stroke="var(--wood-line)", sw=1.2))
    for hh in (36, 64):
        a, b = P(44, 62, hh), P(44, 176, hh)
        add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="var(--wood-line)" stroke-width="1.4" opacity=".8"/>')
        a2, b2 = P(0, 176, hh), P(44, 176, hh)
        add(f'<line x1="{a2[0]:.1f}" y1="{a2[1]:.1f}" x2="{b2[0]:.1f}" y2="{b2[1]:.1f}" stroke="var(--wood-line)" stroke-width="1.4" opacity=".8"/>')
    # 서랍 손잡이
    for hh in (48, 78):
        c = P(44, 96, hh); c2 = P(44, 140, hh)
        add(f'<line x1="{c[0]:.1f}" y1="{c[1]:.1f}" x2="{c2[0]:.1f}" y2="{c2[1]:.1f}" stroke="var(--metal)" stroke-width="3" stroke-linecap="round"/>')
    # 책
    for (p0, p1, q0, q1, hgt, fill) in [(6, 12, 74, 98, 130, "var(--book-1)"),
                                        (13, 19, 74, 96, 124, "var(--book-2)"),
                                        (20, 25, 76, 92, 134, "var(--book-3)"),
                                        (10, 24, 112, 132, 106, "var(--book-2)"),
                                        (12, 22, 140, 166, 100, "var(--book-1)")]:
        add(box(p0, p1, q0, q1, hgt, 92, fill, fill, fill))
    # 작은 화분(책장 위)
    add(box(30, 40, 152, 168, 118, 92, "var(--pot)", "var(--pot-dark)", "var(--pot)"))
    add('<g transform="translate(-310,77)">'
        '<path d="M560 300 q-18 -22 -6 -40 q10 -14 4 -26 q18 10 16 30 q-2 18 8 26" fill="var(--leaf)"/>'
        '<path d="M560 300 q18 -18 30 -6 q10 8 6 20 q-16 4 -30 -6" fill="var(--leaf-2)"/>'
        '</g>')

    add('<g class="hot" id="hot-boxes"><title>택배·구독·계정</title>')
    # 택배 상자 더미 (앞 왼쪽)
    add(box(12, 64, 148, 202, 58, 0, "var(--box-top)", "var(--box-dark)", "var(--box)", stroke="var(--box-line)", sw=1))
    add(box(20, 58, 156, 194, 40, 58, "var(--box-top)", "var(--box-dark)", "var(--box)", stroke="var(--box-line)", sw=1))
    add(box(72, 114, 170, 206, 46, 0, "var(--box-top)", "var(--box-dark)", "var(--box)", stroke="var(--box-line)", sw=1))
    # 테이프 자국
    for (pa, pb, qa, qb, base, hh) in [(38, 38, 148, 202, 0, 58), (39, 39, 156, 194, 58, 98), (93, 93, 170, 206, 0, 46)]:
        v = P(pa, qa, base); v2 = P(pb, qb, base)
        add(f'<line x1="{v[0]:.1f}" y1="{v[1]:.1f}" x2="{v2[0]:.1f}" y2="{v2[1]:.1f}" stroke="var(--tape)" stroke-width="2.4" opacity=".8"/>')
    # 위쪽 화살표 표시
    cx, cy = P(44, 172, 41)
    add(f'<path d="M{cx:.1f} {cy-8:.1f} l7 9 h-4 v8 h-6 v-8 h-4 z" fill="var(--box-mark)" opacity=".85"/>')

    add('</g>')

    # 화분(왼쪽 앞)
    add(box(4, 28, 190, 214, 44, 0, "var(--pot)", "var(--pot-dark)", "var(--pot)"))
    add('<g class="plant-sway">'
        '<path d="M132 470 q-30 -50 -14 -92 q26 20 26 74 z" fill="var(--leaf)"/>'
        '<path d="M132 470 q0 -64 28 -98 q12 42 -8 88 z" fill="var(--leaf-2)"/>'
        '<path d="M132 470 q32 -26 62 -18 q-14 32 -54 32 z" fill="var(--leaf)"/>'
        '<path d="M132 470 q-28 -16 -58 -6 q16 26 54 18 z" fill="var(--leaf-2)"/>'
        '<path d="M132 470 q-8 -56 -30 -78 q-14 40 6 70 z" fill="var(--leaf)"/>'
        '</g>')

    # 책상 위 작은 화분
    add(box(198, 208, 8, 22, 124, 96, "var(--pot)", "var(--pot-dark)", "var(--pot)"))
    add('<g transform="translate(-30,94)">'
        '<path d="M908 300 q-14 -20 -4 -34 q12 8 10 24 z" fill="var(--leaf)"/>'
        '<path d="M908 300 q8 -22 24 -26 q0 20 -16 28 z" fill="var(--leaf-2)"/>'
        '</g>')

    # 책상
    add(box(70, 205, 0, 66, 86, 0, "var(--wood-top)", "var(--wood-dark)", "var(--wood)", stroke="var(--wood-line)", sw=1.2))
    add(box(70, 205, 0, 66, 96, 86, "var(--wood-hi)", "var(--wood-mid)", "var(--wood-light)", stroke="var(--wood-line)", sw=1.2))
    # 서랍
    a, b = P(205, 8, 70), P(205, 58, 70)
    add(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="var(--wood-line)" stroke-width="1.6"/>')
    for hh in (28, 52):
        c1 = P(205, 20, hh); c2 = P(205, 46, hh)
        add(f'<line x1="{c1[0]:.1f}" y1="{c1[1]:.1f}" x2="{c2[0]:.1f}" y2="{c2[1]:.1f}" stroke="var(--metal)" stroke-width="3.2" stroke-linecap="round"/>')

    add('<g class="hot" id="hot-blog"><title>블로그</title>')
    # 노트북(블로그) — 책상 왼쪽
    add(box(80, 118, 22, 48, 104, 96, "var(--lap-top)", "var(--lap)", "var(--lap)"))
    # 노트북 화면 (뒤쪽으로 열림): q=22 평면
    scr = P(80, 22, 104)
    add(f'<g transform="matrix(1,0.5,0,1,{scr[0]:.1f},{scr[1]:.1f})">'
        f'<rect x="0" y="-34" width="76" height="34" rx="2" fill="var(--lap-screen)"/>'
        f'<rect x="4" y="-30" width="30" height="3" rx="1.5" fill="var(--paper)" opacity=".85"/>'
        f'<rect x="4" y="-24" width="52" height="3" rx="1.5" fill="var(--paper)" opacity=".55"/>'
        f'<rect x="4" y="-18" width="44" height="3" rx="1.5" fill="var(--paper)" opacity=".45"/>'
        f'<rect x="4" y="-12" width="58" height="3" rx="1.5" fill="var(--paper)" opacity=".35"/>'
        f'</g>')

    add('</g>')
    add('<g class="hot" id="hot-video"><title>영상·쇼츠</title>')
    # 모니터 (쇼츠·블로그)
    add(box(158, 174, 18, 28, 104, 96, "var(--metal)", "var(--metal-dark)", "var(--metal)"))
    add(box(144, 188, 12, 30, 196, 96, "var(--mon-top)", "var(--mon)", "var(--mon)"))
    m0 = P(144, 30, 196)
    add(f'<g transform="matrix(1,0.5,0,1,{m0[0]:.1f},{m0[1]:.1f})">'
        f'<rect x="0" y="0" width="88" height="84" rx="4" fill="var(--mon)"/>'
        f'<rect x="4" y="5" width="80" height="74" rx="3" fill="url(#screen)"/>'
        f'<rect x="10" y="14" width="42" height="4" rx="2" fill="var(--paper)" opacity=".5"/>'
        f'<rect x="10" y="22" width="28" height="3" rx="1.5" fill="var(--paper)" opacity=".28"/>'
        f'<circle cx="27" cy="50" r="11" fill="var(--accent)" opacity=".92"/>'
        f'<path d="M23.6 44.2 l11 5.8 -11 5.8 z" fill="var(--screen-1)"/>'
        f'<rect x="46" y="68" width="6" height="14" rx="2" fill="var(--screen-bar)" opacity=".85"/>'
        f'<rect x="55" y="62" width="6" height="20" rx="2" fill="var(--screen-bar)" opacity=".95"/>'
        f'<rect x="64" y="73" width="6" height="9" rx="2" fill="var(--screen-bar)" opacity=".7"/>'
        f'<rect x="73" y="57" width="6" height="25" rx="2" fill="var(--accent)" opacity=".9"/>'
        f'<rect x="82" y="65" width="6" height="17" rx="2" fill="var(--screen-bar)" opacity=".8"/>'
        f'<rect x="10" y="72" width="74" height="2.5" rx="1.5" fill="var(--paper)" opacity=".14"/>'
        f'</g>')
    # 화면 빛
    add(f'<ellipse cx="{P(150,32,152)[0]:.1f}" cy="{P(150,32,152)[1]:.1f}" rx="150" ry="86" fill="url(#glow)" opacity=".5" class="screen-glow"/>')

    add('</g>')
    add('<g class="hot" data-target="income" aria-label="경품·공모전·관심사로 가기"><title>경품·공모전·관심사</title>')
    # 스마트폰 (책상 위, 오른쪽)
    add(box(196, 205, 44, 60, 100, 96, "var(--phone)", "var(--phone)", "var(--phone)"))
    ph = P(196, 60, 100)
    add(f'<g transform="matrix(1,0.5,0,1,{ph[0]:.1f},{ph[1]:.1f})">'
        f'<rect x="0" y="-2" width="16" height="13" rx="2" fill="var(--phone-screen)"/>'
        f'</g>')

    add('</g>')
    # ================================================= 캐릭터 (호정)
    add(_character(452, 520))

    add("</svg>")
    return "".join(o)


def _character(cx: float, feet: float) -> str:
    """하늘색 ㅎ 캐릭터. cx, feet 는 바닥에 닿는 점."""
    g = [f'<g class="char-anchor" transform="translate({cx:.1f},{feet:.1f})">', '<g class="char hot" id="hot-char" aria-label="호정과 인사하기"><title>호정 — 오늘 챙길 것 전부 보기</title>']
    g.append('<ellipse cx="0" cy="2" rx="46" ry="14" fill="var(--shadow)" opacity=".55"/>')
    # 몸
    g.append('<path d="M-34 -66 q-6 40 4 62 q14 8 30 8 q16 0 30 -8 q10 -22 4 -62 q-16 -12 -34 -12 q-18 0 -34 12 z" '
             'fill="var(--char-body)"/>')
    g.append('<path d="M-34 -66 q-6 40 4 62 q6 4 12 6 q-10 -30 -4 -68 z" fill="var(--char-body-2)" opacity=".55"/>')
    # 팔
    g.append('<path d="M-36 -58 q-16 12 -14 30 q1 8 9 8 q7 0 7 -9 q-1 -14 8 -22 z" fill="var(--char-body)"/>')
    g.append('<path d="M36 -58 q16 12 14 30 q-1 8 -9 8 q-7 0 -7 -9 q1 -14 -8 -22 z" fill="var(--char-body-2)"/>')
    # 발
    g.append('<ellipse cx="-14" cy="-2" rx="13" ry="8" fill="var(--char-foot)"/>')
    g.append('<ellipse cx="14" cy="-2" rx="13" ry="8" fill="var(--char-foot)"/>')
    # ㅎ 배지
    g.append('<circle cx="0" cy="-34" r="16.5" fill="var(--char-face)"/>')
    g.append('<line x1="-5" y1="-41" x2="5" y2="-41" stroke="var(--char-accent)" stroke-width="2.8" stroke-linecap="round"/>')
    g.append('<line x1="-8" y1="-36" x2="8" y2="-36" stroke="var(--char-accent)" stroke-width="2.8" stroke-linecap="round"/>')
    g.append('<circle cx="0" cy="-28" r="4.6" fill="none" stroke="var(--char-accent)" stroke-width="2.2"/>')
    # 머리
    g.append('<circle cx="0" cy="-104" r="43" fill="var(--char-face)"/>')
    g.append('<path d="M-43 -108 q-2 -46 43 -46 q45 0 43 46 q-10 -22 -43 -22 q-33 0 -43 22 z" fill="var(--char-body)"/>')
    g.append('<path d="M-30 -142 q16 -12 30 -4 q-6 10 -18 10 q-10 0 -12 -6 z" fill="var(--char-body-2)"/>')
    # 눈
    g.append('<ellipse cx="-15" cy="-106" rx="4.6" ry="5.6" fill="var(--ink)"/>')
    g.append('<ellipse cx="15" cy="-106" rx="4.6" ry="5.6" fill="var(--ink)"/>')
    g.append('<circle cx="-13.4" cy="-108" r="1.6" fill="var(--paper)"/>')
    g.append('<circle cx="16.6" cy="-108" r="1.6" fill="var(--paper)"/>')
    # 볼 · 입
    g.append('<ellipse cx="-26" cy="-94" rx="6.4" ry="4" fill="var(--blush)" opacity=".8"/>')
    g.append('<ellipse cx="26" cy="-94" rx="6.4" ry="4" fill="var(--blush)" opacity=".8"/>')
    g.append('<path d="M-6 -92 q6 7 12 0" fill="none" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round"/>')
    g.append("</g></g>")
    return "".join(g)


CSS = """
:root{
  --wall-left:#f6efe6; --wall-right:#ecdfd0; --floor-1:#e9d8c3; --floor-2:#dfc9ae;
  --floor-line:#c9ae8d; --line:#d9c6ad; --skirting:#d8c3a8;
  --wood-top:#d9a26a; --wood-hi:#e2b077; --wood-mid:#c1894f; --wood:#a9713c; --wood-dark:#8d5a2c;
  --wood-light:#b87a45; --wood-line:#8a5527;
  --trim:#fbf7f1; --trim-dark:#d5c3aa; --curtain:#f3d9d2;
  --sky-1:#bfe6ff; --sky-2:#eaf7ff; --sun:#ffd479; --cloud:#ffffff; --star:#fff7cf;
  --paper:#fffdf9; --paper-line:#e8e0d3; --accent:#3aa7e0; --accent-2:#1f7fb8;
  --ink:#20323f; --ink-soft:#5d7683;
  --cork:#e3c49a; --cork-dark:#caa676; --note-1:#ffe9a8; --note-2:#ffc9c9; --note-3:#c9e7ff; --note-4:#d6f0d0;
  --pin-red:#e2564d;
  --rug-1:#d7ecfa; --rug-2:#bcdff4; --rug-3:#a6d2ec;
  --box:#d7a86b; --box-top:#ecc794; --box-dark:#bd8b4f; --box-line:#a3713a; --tape:#f0dcb4; --box-mark:#8a5a26;
  --pot:#c17a56; --pot-dark:#9e5c3c; --leaf:#5d9a6b; --leaf-2:#7fb98a;
  --metal:#5d6b76; --metal-dark:#475460;
  --mon:#2b3742; --mon-top:#394754;
  --screen-1:#123a5c; --screen-2:#0c2437; --screen-bar:#7fd2f2;
  --lap:#4c5866; --lap-top:#5f6c7a; --lap-screen:#1b3346;
  --phone:#37424e; --phone-screen:#8fe0ff;
  --char-body:#79cdf0; --char-body-2:#57b6de; --char-face:#f2fbff; --char-foot:#5fb3d8;
  --char-accent:#1d6f9c; --blush:#ffb3b8; --shadow:#8a6d4f;
  --book-1:#e2725b; --book-2:#5b8fc9; --book-3:#7fb069;
  --glow:#ffe9a8; --warm:#ffd58a; --art:#d9ecf9; --art-2:#8fbcd8;
}
body.dark{
  --wall-left:#2c3a45; --wall-right:#243039; --floor-1:#3a3a3f; --floor-2:#2f2f34;
  --floor-line:#4a4a52; --line:#3d4a55; --skirting:#33414c;
  --wood-top:#7b5231; --wood-hi:#8d5f3a; --wood-mid:#684327; --wood:#55351d; --wood-dark:#472b16;
  --wood-light:#5f3c22; --wood-line:#3a2210;
  --trim:#3d4a55; --trim-dark:#2b3641; --curtain:#5b4148;
  --sky-1:#0e2437; --sky-2:#1b3f5c; --sun:#ffe7a3; --cloud:#c9d8e4; --star:#fff6c9;
  --paper:#3a4750; --paper-line:#4a5862; --accent:#59b8e8; --accent-2:#2f90c5;
  --ink:#eef4f8; --ink-soft:#a9bcc7;
  --cork:#5a4530; --cork-dark:#6b5238; --note-1:#8a7a3a; --note-2:#8a4f4f; --note-3:#3a5f7a; --note-4:#3f6b4a;
  --rug-1:#2f4658; --rug-2:#26394a; --rug-3:#3b5770;
  --box:#8a6134; --box-top:#a3763f; --box-dark:#6f4a24; --box-line:#5a3a1a; --tape:#a98c5c; --box-mark:#e0c08a;
  --pot:#7a4a33; --pot-dark:#5f3626; --leaf:#3f7350; --leaf-2:#548c62;
  --metal:#4a5762; --metal-dark:#37424c;
  --mon:#1f2830; --mon-top:#2a343d;
  --screen-1:#0b2c46; --screen-2:#061826; --screen-bar:#5fc3ea;
  --lap:#2d3742; --lap-top:#3b4652; --lap-screen:#0d2233;
  --phone:#232b33; --phone-screen:#63c7ef;
  --char-body:#5fb8dd; --char-body-2:#4a9fc4; --char-face:#dbeeff; --char-foot:#3f8fb0;
  --char-accent:#17556f; --blush:#c9808a; --shadow:#1a1d22;
  --book-1:#9c4a3a; --book-2:#3f6b9c; --book-3:#5a8a4a;
  --glow:#ffd58a; --warm:#ffcf7a; --art:#274152; --art-2:#3d6076;
}
*{box-sizing:border-box}
body{margin:0;background:#f2f5f8;font-family:system-ui,-apple-system,'Apple SD Gothic Neo','Malgun Gothic','Noto Sans KR',sans-serif;color:#20323f;display:grid;place-items:center;min-height:100vh}
body.dark{background:#141b21;color:#eef4f8}
.wrap{width:min(1000px,100%);padding:0}
svg{width:100%;height:auto;display:block}
.sky-deco{transition:opacity .4s}
.stars{transition:opacity .4s}
body.night .stars{opacity:1}
body.night .sky-deco{opacity:.25}
"""

PREVIEW = """<!doctype html><html lang="ko"><head><meta charset="utf-8">
<title>room preview</title><style>%s</style></head><body class="%s">
<div class="wrap">%s</div>
<script>
 const h=new Date().getHours(); if(h<6||h>=19) document.body.classList.add('night');
</script></body></html>"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    svg = build()
    (root / "room.svg").write_text(svg, encoding="utf-8")
    if "--preview" in sys.argv:
        (root / "room-preview.html").write_text(PREVIEW % (CSS, "", svg), encoding="utf-8")
        (root / "room-preview-dark.html").write_text(
            PREVIEW % (CSS, "dark night", svg), encoding="utf-8")
    print(f"room.svg {len(svg)} bytes")


if __name__ == "__main__":
    main()
