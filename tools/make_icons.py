#!/usr/bin/env python3
"""앱 아이콘 생성 — icons/icon-192.png, icon-512.png, apple-touch-icon.png, favicon-32.png

    python3 tools/make_icons.py

1024px 로 그린 뒤 줄여서 가장자리를 부드럽게 만든다.
maskable 아이콘으로도 쓸 수 있게 그림은 가운데 60% 안에 둔다.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 1024
ROOT = Path(__file__).resolve().parent.parent


def grad() -> Image.Image:
    top, bottom = (150, 213, 245), (23, 118, 176)
    img = Image.new("RGB", (S, S))
    d = ImageDraw.Draw(img)
    for y in range(S):
        t = (y / (S - 1)) ** 0.9
        d.line([(0, y), (S, y)], fill=tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.convert("RGBA")


def rounded_mask(radius: int) -> Image.Image:
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=radius, fill=255)
    return m


def main() -> None:
    base = grad()

    glow = Image.new("RGBA", (S, S), (255, 255, 255, 0))
    ImageDraw.Draw(glow).ellipse([S * 0.04, S * 0.02, S * 0.96, S * 0.98], fill=(255, 255, 255, 60))
    base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(80)))

    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- 방
    cx, cy = S * 0.5, S * 0.575
    hw, hh = S * 0.30, S * 0.15
    wh = S * 0.215
    back = (cx, cy - hh)
    left = (cx - hw, cy)
    right = (cx + hw, cy)
    front = (cx, cy + hh)
    top = (cx, cy - hh - wh)
    l_top = (cx - hw, cy - wh)
    r_top = (cx + hw, cy - wh)

    d.polygon([left, back, top, l_top], fill=(255, 255, 255, 246))
    d.polygon([back, right, r_top, top], fill=(255, 255, 255, 206))
    d.polygon([left, front, right, back], fill=(255, 255, 255, 160))
    d.line([left, front, right, back, left], fill=(255, 255, 255, 255), width=int(S * 0.009), joint="curve")

    # 바닥 좌표: point(f, g) = back + f*(right-back) + g*(left-back)
    R = (right[0] - back[0], right[1] - back[1])
    L = (left[0] - back[0], left[1] - back[1])

    def pt(f: float, g: float, up: float = 0.0) -> tuple[float, float]:
        return (back[0] + f * R[0] + g * L[0], back[1] + f * R[1] + g * L[1] - up)

    def iso_box(f0, f1, g0, g1, h, top_c, right_c, left_c):
        k0, k1, k2, k3 = pt(f0, g0), pt(f1, g0), pt(f1, g1), pt(f0, g1)
        d.polygon([(k0[0], k0[1] - h), (k1[0], k1[1] - h), (k2[0], k2[1] - h), (k3[0], k3[1] - h)], fill=top_c)
        d.polygon([k1, k2, (k2[0], k2[1] - h), (k1[0], k1[1] - h)], fill=right_c)
        d.polygon([k3, k2, (k2[0], k2[1] - h), (k3[0], k3[1] - h)], fill=left_c)

    # 왼쪽 벽의 작은 화면(모니터)
    w0 = (left[0] + S * 0.035, left[1] - S * 0.045)
    w1 = (back[0] - S * 0.045, back[1] - S * 0.045)
    thick = S * 0.115
    d.polygon([w0, w1, (w1[0], w1[1] - thick), (w0[0], w0[1] - thick)], fill=(38, 134, 188, 255))
    inset = S * 0.016
    d.polygon([(w0[0] + inset, w0[1] - thick + inset), (w1[0] - inset, w1[1] - thick + inset),
               (w1[0] - inset, w1[1] - inset), (w0[0] + inset, w0[1] - inset)], fill=(24, 84, 124, 255))

    # 캐릭터 (ㅎ)
    r = S * 0.098
    ccx, ccy = pt(0.50, 0.62)
    ccy -= r * 0.10
    d.ellipse([ccx - r, ccy - r * 1.02, ccx + r, ccy + r * 1.02], fill=(255, 255, 255, 252))
    d.ellipse([ccx - r * 0.80, ccy - r * 0.82, ccx + r * 0.80, ccy + r * 0.82], fill=(88, 184, 224, 255))
    er = r * 0.125
    for sign in (-1, 1):
        ex = ccx + sign * r * 0.31
        d.ellipse([ex - er, ccy - er * 0.6, ex + er, ccy + er * 1.7], fill=(255, 255, 255, 255))
    d.arc([ccx - r * 0.26, ccy + r * 0.10, ccx + r * 0.26, ccy + r * 0.52], 20, 160,
          fill=(255, 255, 255, 255), width=int(S * 0.010))

    base = Image.alpha_composite(base, layer)

    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(base, (0, 0), rounded_mask(int(S * 0.225)))

    icons = ROOT / "icons"
    icons.mkdir(exist_ok=True)
    out.resize((512, 512), Image.LANCZOS).save(icons / "icon-512.png", optimize=True)
    out.resize((192, 192), Image.LANCZOS).save(icons / "icon-192.png", optimize=True)
    out.resize((180, 180), Image.LANCZOS).save(icons / "apple-touch-icon.png", optimize=True)
    out.resize((32, 32), Image.LANCZOS).save(icons / "favicon-32.png", optimize=True)
    for f in sorted(icons.iterdir()):
        print(f.name, f.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
