#!/usr/bin/env python3
"""Line-icon generator for visual-design-for-google-workspace.

Each preset is defined once with simple vector primitives in a 24x24 grid and is
exported both as a clean `.svg` (for reuse/editing) and as a 4x supersampled,
box-downsampled, halo-free transparent `.png` (Google Slides / Docs cannot embed
SVG directly).

Pure Python + Pillow; no cairo/rsvg/Xcode/NumPy required.

Examples:
  python3 svg_icons.py list
  python3 svg_icons.py list --aliases
  python3 svg_icons.py render --preset prompt --color "#1967D2" --badge "#E8F0FE" --out icons/ic_prompt
  python3 svg_icons.py render --preset terminal --color "#8AB4F8" --badge-bg "#2D3138" --badge-border "#5F6368" --out icons/ic_term_dark
  python3 svg_icons.py batch --manifest icons.json --out-dir icons/
     manifest: [{"id": "ic_blue_prompt", "preset": "prompt", "color": "#1967D2",
                 "badge_bg": "#E8F0FE", "badge_border": "#AECBFA", "badge_border_width": 1.0,
                 "badge_shape": "rounded", "size": 256}, ...]
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

from PIL import Image, ImageDraw

# Primitive formats (24x24 grid):
#   ("line", x1, y1, x2, y2)
#   ("poly", [(x, y), ...], closed_bool)
#   ("circle", cx, cy, r)
#   ("dot", cx, cy, r)                  filled circle
#   ("rect", x, y, w, h, rx)
#   ("arc", cx, cy, r, start_deg, end_deg)   degrees, clockwise from 3 o'clock (screen coords)
#   ("earc", cx, cy, rx, ry, start_deg, end_deg) elliptical arc
PRESETS: dict[str, list[tuple]] = {
    "prompt": [("poly", [(3, 5), (21, 5), (21, 17), (8, 17), (4, 20.5), (4, 17), (3, 17)], True),
               ("poly", [(8, 9), (10.5, 11), (8, 13)], False), ("line", 12.5, 13, 16, 13)],
    "context": [("poly", [(3, 6), (9, 6), (11, 8), (21, 8), (21, 19), (3, 19)], True),
                ("line", 7, 12.5, 17, 12.5), ("line", 7, 15.5, 14, 15.5)],
    "harness": [("circle", 12, 12, 3), ("circle", 12, 12, 7.5),
                ("line", 12, 2, 12, 4.5), ("line", 12, 19.5, 12, 22),
                ("line", 2, 12, 4.5, 12), ("line", 19.5, 12, 22, 12)],
    "cloud": [("arc", 8, 14, 4, 90, 270), ("arc", 12.5, 10, 5, 180, 330), ("arc", 17, 14, 4, 270, 450),
              ("line", 8, 18, 17, 18)],
    "laptop": [("rect", 5, 5, 14, 10, 1.5), ("line", 2.5, 18.5, 21.5, 18.5), ("line", 5, 15, 3, 18.5),
               ("line", 19, 15, 21, 18.5)],
    "shield": [("poly", [(12, 3), (19.5, 6), (19.5, 12), (12, 21), (4.5, 12), (4.5, 6)], True),
               ("poly", [(8.5, 12), (11, 14.5), (15.5, 9.5)], False)],
    "lock": [("rect", 5, 10.5, 14, 10, 2), ("arc", 12, 10.5, 4.5, 180, 360), ("dot", 12, 15.5, 1.2)],
    "markdown": [("poly", [(6, 3), (14, 3), (19, 8), (19, 21), (6, 21)], True), ("poly", [(14, 3), (14, 8), (19, 8)], False),
                 ("line", 9, 13, 16, 13), ("line", 9, 16.5, 14, 16.5)],
    "doc": [("poly", [(6, 3), (14, 3), (19, 8), (19, 21), (6, 21)], True), ("poly", [(14, 3), (14, 8), (19, 8)], False),
            ("line", 9, 12, 16, 12), ("line", 9, 15, 16, 15), ("line", 9, 18, 13, 18)],
    "slides": [("rect", 3, 4, 18, 13, 1.5), ("line", 12, 17, 12, 20.5), ("line", 8, 20.5, 16, 20.5),
               ("rect", 7, 8, 10, 5, 0.8)],
    "sheet": [("rect", 4, 3, 16, 18, 1.5), ("line", 4, 9, 20, 9), ("line", 4, 15, 20, 15), ("line", 10, 3, 10, 21)],
    "drive": [("poly", [(8.5, 3.5), (15.5, 3.5), (21.5, 14), (18, 20), (6, 20), (2.5, 14)], True),
              ("line", 8.5, 3.5, 14.5, 14), ("line", 2.5, 14, 21.5, 14)],
    "plugin": [("rect", 5, 9, 14, 11, 2), ("line", 9, 9, 9, 4), ("line", 15, 9, 15, 4), ("line", 12, 20, 12, 22.5)],
    "sliders": [("line", 4, 6, 20, 6), ("line", 4, 12, 20, 12), ("line", 4, 18, 20, 18),
                ("dot", 9, 6, 2.2), ("dot", 15, 12, 2.2), ("dot", 7, 18, 2.2)],
    "bolt": [("poly", [(13, 2.5), (5, 13.5), (11.5, 13.5), (10.5, 21.5), (19, 10.5), (12.5, 10.5)], True)],
    "layers": [("poly", [(12, 3), (21, 8), (12, 13), (3, 8)], True), ("poly", [(3, 12.5), (12, 17.5), (21, 12.5)], False),
               ("poly", [(3, 16.5), (12, 21.5), (21, 16.5)], False)],
    "sparkles": [("poly", [(10, 3), (11.8, 8.2), (17, 10), (11.8, 11.8), (10, 17), (8.2, 11.8), (3, 10), (8.2, 8.2)], True),
                 ("line", 18, 15, 18, 21), ("line", 15, 18, 21, 18)],
    "network": [("circle", 12, 5, 2.5), ("circle", 5, 18, 2.5), ("circle", 19, 18, 2.5),
                ("line", 11, 7.3, 6, 15.8), ("line", 13, 7.3, 18, 15.8), ("line", 7.5, 18, 16.5, 18)],
    "users": [("circle", 9, 8, 3.5), ("arc", 9, 20, 6, 180, 360), ("circle", 17, 9, 2.6), ("arc", 17, 19.5, 4.5, 200, 340)],
    "check": [("circle", 12, 12, 9), ("poly", [(8, 12.3), (11, 15.3), (16.5, 9)], False)],
    "book": [("poly", [(12, 6), (6, 4), (3, 4), (3, 19), (6, 19), (12, 21), (18, 19), (21, 19), (21, 4), (18, 4)], True),
             ("line", 12, 6, 12, 21)],
    "browser": [("rect", 3, 4, 18, 16, 2), ("line", 3, 9, 21, 9), ("dot", 6, 6.5, 0.8), ("dot", 8.6, 6.5, 0.8)],
    "globe": [("circle", 12, 12, 9), ("line", 3, 12, 21, 12),
              ("poly", [(12, 3), (8.5, 7.5), (8, 12), (8.5, 16.5), (12, 21)], False),
              ("poly", [(12, 3), (15.5, 7.5), (16, 12), (15.5, 16.5), (12, 21)], False)],
    "interview": [("poly", [(3, 4), (15, 4), (15, 12), (8, 12), (5, 14.5), (5, 12), (3, 12)], True),
                  ("poly", [(17, 8), (21, 8), (21, 16), (19.5, 16), (19.5, 18.5), (16.5, 16), (10, 16), (10, 14)], False)],
    "plan": [("rect", 5, 4, 14, 17, 2), ("rect", 9, 2.5, 6, 3, 1), ("poly", [(8, 11), (9.5, 12.5), (12, 10)], False),
             ("line", 13.5, 11.5, 16, 11.5), ("poly", [(8, 16), (9.5, 17.5), (12, 15)], False), ("line", 13.5, 16.5, 16, 16.5)],
    "rocket": [("poly", [(12, 2.5), (16, 7), (16, 15), (8, 15), (8, 7)], True), ("circle", 12, 9.5, 1.8),
               ("poly", [(8, 12), (5, 15), (5, 18), (8, 16.5)], True), ("poly", [(16, 12), (19, 15), (19, 18), (16, 16.5)], True),
               ("line", 10.5, 18, 10.5, 21), ("line", 13.5, 18, 13.5, 21)],
    "film": [("rect", 3, 5, 18, 14, 2), ("poly", [(10, 9), (15, 12), (10, 15)], True)],
    "storyboard": [("rect", 3, 4, 8, 6.5, 1), ("rect", 13, 4, 8, 6.5, 1), ("rect", 3, 13.5, 8, 6.5, 1), ("rect", 13, 13.5, 8, 6.5, 1)],
    "database": [("earc", 12, 6, 7, 2.8, 0, 360), ("line", 5, 6, 5, 18), ("line", 19, 6, 19, 18),
                 ("earc", 12, 12, 7, 2.8, 0, 180), ("earc", 12, 18, 7, 2.8, 0, 180)],
    "code": [("poly", [(8, 7), (3, 12), (8, 17)], False), ("poly", [(16, 7), (21, 12), (16, 17)], False), ("line", 13.5, 5, 10.5, 19)],
    "github": [("circle", 12, 12, 9), ("poly", [(9, 20.5), (9, 17), (7.5, 15.5), (7.5, 11), (9, 9), (15, 9), (16.5, 11),
                                                (16.5, 15.5), (15, 17), (15, 20.5)], False)],
    "qr": [("rect", 3, 3, 7, 7, 1), ("rect", 14, 3, 7, 7, 1), ("rect", 3, 14, 7, 7, 1), ("dot", 6.5, 6.5, 1.2),
           ("dot", 17.5, 6.5, 1.2), ("dot", 6.5, 17.5, 1.2), ("line", 14, 14, 14, 17), ("line", 17, 17, 21, 17),
           ("line", 17, 21, 21, 21), ("line", 21, 14, 21, 17)],
    "arrow": [("line", 3, 12, 20, 12), ("poly", [(14, 6), (20, 12), (14, 18)], False)],
    "target": [("circle", 12, 12, 9), ("circle", 12, 12, 5), ("dot", 12, 12, 1.6)],
    "bulb": [("arc", 12, 10, 6.5, 140, 400), ("line", 9.5, 16, 9.5, 18), ("line", 14.5, 16, 14.5, 18),
             ("line", 9.5, 18, 14.5, 18), ("line", 10.5, 21, 13.5, 21)],
    # v2.1 production presets (17 new presets -> 52 total)
    "camera": [("rect", 3, 7, 18, 13, 2), ("poly", [(8, 7), (9.5, 4.5), (14.5, 4.5), (16, 7)], False),
               ("circle", 12, 13.5, 3.5), ("dot", 17.5, 10, 0.9)],
    "swarm": [("circle", 12, 12, 2.5), ("circle", 5, 6, 2), ("circle", 19, 6, 2),
              ("circle", 5, 18, 2), ("circle", 19, 18, 2),
              ("line", 10.1, 10.4, 6.5, 7.3), ("line", 13.9, 10.4, 17.5, 7.3),
              ("line", 10.1, 13.6, 6.5, 16.7), ("line", 13.9, 13.6, 17.5, 16.7)],
    "terminal": [("rect", 3, 4, 18, 16, 2), ("poly", [(7, 9.5), (10.5, 12.5), (7, 15.5)], False),
                 ("line", 12.5, 15.5, 17, 15.5)],
    "question": [("circle", 12, 12, 9), ("arc", 12, 9.5, 2.5, 195, 390),
                 ("poly", [(14.16, 10.75), (12, 12.4), (12, 13.8)], False), ("dot", 12, 16.8, 1.0)],
    "chart": [("line", 3.5, 20, 20.5, 20), ("rect", 5.5, 13, 3.2, 7, 0.6),
              ("rect", 10.4, 7.5, 3.2, 12.5, 0.6), ("rect", 15.3, 10.5, 3.2, 9.5, 0.6)],
    "calendar": [("rect", 3.5, 5.5, 17, 15.5, 2), ("line", 3.5, 10.5, 20.5, 10.5),
                 ("line", 8, 3, 8, 7), ("line", 16, 3, 16, 7),
                 ("dot", 8, 14, 1.0), ("dot", 12, 14, 1.0), ("dot", 16, 14, 1.0),
                 ("dot", 8, 17.5, 1.0), ("dot", 12, 17.5, 1.0)],
    "clock": [("circle", 12, 12, 9), ("poly", [(12, 7), (12, 12), (16, 14)], False)],
    "mail": [("rect", 3, 5.5, 18, 13, 2), ("poly", [(3.8, 6.5), (12, 13), (20.2, 6.5)], False)],
    "warning": [("poly", [(12, 3.5), (21, 19.5), (3, 19.5)], True),
                ("line", 12, 9.5, 12, 14), ("dot", 12, 17, 1.0)],
    "info": [("circle", 12, 12, 9), ("dot", 12, 8, 1.1), ("line", 12, 11, 12, 16.5)],
    "table": [("rect", 3, 4.5, 18, 15, 1.5), ("line", 3, 9.5, 21, 9.5), ("line", 3, 14.5, 21, 14.5),
              ("line", 9, 9.5, 9, 19.5), ("line", 15, 9.5, 15, 19.5)],
    "pencil": [("poly", [(15.5, 4), (20, 8.5), (8.5, 20), (4, 20), (4, 15.5)], True),
               ("line", 13, 6.5, 17.5, 11)],
    "folder": [("poly", [(3, 6), (9.5, 6), (11.5, 8.5), (21, 8.5), (21, 19), (3, 19)], True)],
    "upload": [("poly", [(4, 15), (4, 19.5), (20, 19.5), (20, 15)], False),
               ("line", 12, 15, 12, 4.5), ("poly", [(7.5, 9), (12, 4.5), (16.5, 9)], False)],
    "download": [("poly", [(4, 15), (4, 19.5), (20, 19.5), (20, 15)], False),
                 ("line", 12, 4.5, 12, 15), ("poly", [(7.5, 10.5), (12, 15), (16.5, 10.5)], False)],
    "link": [("arc", 7.5, 12, 4, 90, 270), ("line", 7.5, 8, 10.5, 8), ("line", 7.5, 16, 10.5, 16),
             ("arc", 16.5, 12, 4, 270, 450), ("line", 13.5, 8, 16.5, 8), ("line", 13.5, 16, 16.5, 16),
             ("line", 8.5, 12, 15.5, 12)],
    "settings": [("circle", 12, 12, 3.0), ("circle", 12, 12, 6.6),
                 ("line", 18.8, 12, 21.6, 12), ("line", 16.8, 16.8, 18.8, 18.8),
                 ("line", 12, 18.8, 12, 21.6), ("line", 7.2, 16.8, 5.2, 18.8),
                 ("line", 5.2, 12, 2.4, 12), ("line", 7.2, 7.2, 5.2, 5.2),
                 ("line", 12, 5.2, 12, 2.4), ("line", 16.8, 7.2, 18.8, 5.2)],
}

ALIASES: dict[str, str] = {
    "sheets": "sheet",
    "video": "film",
    "qrcode": "qr",
    "lightbulb": "bulb",
    "docs": "doc",
    "gear": "harness",
}


def resolve_preset(name: str) -> str:
    key = name.strip().lower()
    key = ALIASES.get(key, key)
    if key not in PRESETS:
        raise SystemExit(f"unknown preset '{name}'. Run `list --aliases` to see presets and aliases.")
    return key


def _hex(c: str) -> tuple[int, int, int]:
    s = c.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {c}")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _arc_points(cx, cy, r, a0, a1, steps=48):
    if a1 == a0:
        a1 = a0 + 360
    n = max(8, int(steps * abs(a1 - a0) / 360))
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _earc_points(cx, cy, rx, ry, a0, a1, steps=48):
    if a1 == a0:
        a1 = a0 + 360
    n = max(8, int(steps * abs(a1 - a0) / 360))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---------------------------------------------------------------- SVG output
def to_svg(
    preset: str,
    color: str,
    badge_bg: str | None,
    badge_shape: str,
    stroke: float,
    size: int = 256,
    badge_border: str | None = None,
    badge_border_width: float = 1.0,
) -> str:
    canonical = resolve_preset(preset)
    prims = PRESETS[canonical]
    inner_scale, inner_off = (0.52, 5.76) if badge_bg else (1.0, 0.0)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none">']
    if badge_bg:
        use_border = bool(badge_border and float(badge_border_width) > 0)
        bw = float(badge_border_width) if use_border else 0.0
        border_attr = f' stroke="{badge_border}" stroke-width="{bw:g}"' if use_border else ""
        if badge_shape == "circle":
            r = 11.5 - (bw / 2.0)
            parts.append(f'  <circle cx="12" cy="12" r="{r:.3g}" fill="{badge_bg}"{border_attr}/>')
        else:
            inset = 0.5 + (bw / 2.0)
            side = 24.0 - 2.0 * inset
            rx = max(1.0, 5.5 - (bw / 2.0))
            parts.append(
                f'  <rect x="{inset:.3g}" y="{inset:.3g}" width="{side:.3g}" height="{side:.3g}" '
                f'rx="{rx:.3g}" fill="{badge_bg}"{border_attr}/>'
            )
    parts.append(f'  <g transform="translate({inner_off:.3f} {inner_off:.3f}) scale({inner_scale:.4f})" '
                 f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">')
    for p in prims:
        k = p[0]
        if k == "line":
            parts.append(f'    <line x1="{p[1]}" y1="{p[2]}" x2="{p[3]}" y2="{p[4]}"/>')
        elif k == "poly":
            pts = " ".join(f"{x},{y}" for x, y in p[1])
            parts.append(f'    <{"polygon" if p[2] else "polyline"} points="{pts}"/>')
        elif k == "circle":
            parts.append(f'    <circle cx="{p[1]}" cy="{p[2]}" r="{p[3]}"/>')
        elif k == "dot":
            parts.append(f'    <circle cx="{p[1]}" cy="{p[2]}" r="{p[3]}" fill="{color}" stroke="none"/>')
        elif k == "rect":
            parts.append(f'    <rect x="{p[1]}" y="{p[2]}" width="{p[3]}" height="{p[4]}" rx="{p[5]}"/>')
        elif k == "arc":
            pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in _arc_points(*p[1:]))
            parts.append(f'    <polyline points="{pts}"/>')
        elif k == "earc":
            pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in _earc_points(*p[1:]))
            parts.append(f'    <polyline points="{pts}"/>')
    parts.append("  </g>")
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------- PNG output
def to_png(
    preset: str,
    color: str,
    badge_bg: str | None,
    badge_shape: str,
    stroke: float,
    size: int,
    badge_border: str | None = None,
    badge_border_width: float = 1.0,
) -> Image.Image:
    canonical = resolve_preset(preset)
    ss = 4
    S = size * ss
    use_border = bool(badge_bg and badge_border and float(badge_border_width) > 0)
    # Match transparent background RGB to outer edge color (border > badge > stroke) to prevent straight-alpha dark halo
    if use_border:
        edge_rgb = _hex(badge_border)
    elif badge_bg:
        edge_rgb = _hex(badge_bg)
    else:
        edge_rgb = _hex(color)

    img = Image.new("RGBA", (S, S), edge_rgb + (0,))
    d = ImageDraw.Draw(img)
    unit = S / 24.0
    if badge_bg:
        bg = _hex(badge_bg) + (255,)
        outline = _hex(badge_border) + (255,) if use_border else None
        outline_w = max(1, int(round(float(badge_border_width) * unit))) if use_border else 0
        box = [0.5 * unit, 0.5 * unit, 23.5 * unit, 23.5 * unit]
        if badge_shape == "circle":
            d.ellipse(box, fill=bg, outline=outline, width=outline_w)
        else:
            d.rounded_rectangle(box, radius=5.5 * unit, fill=bg, outline=outline, width=outline_w)
        sc, off = 0.52, 5.76
    else:
        sc, off = 1.0, 0.0
    col = _hex(color) + (255,)
    w = max(1, int(round(stroke * sc * unit)))
    rad = w / 2.0

    def P(x, y):
        return ((off + x * sc) * unit, (off + y * sc) * unit)

    def cap(pt):
        d.ellipse([pt[0] - rad, pt[1] - rad, pt[0] + rad, pt[1] + rad], fill=col)

    def path(pts, closed):
        q = [P(x, y) for x, y in pts]
        if closed:
            q = q + [q[0]]
        for a, b in zip(q, q[1:]):
            d.line([a, b], fill=col, width=w)
        for pt in q:
            cap(pt)

    for p in PRESETS[canonical]:
        k = p[0]
        if k == "line":
            path([(p[1], p[2]), (p[3], p[4])], False)
        elif k == "poly":
            path(p[1], p[2])
        elif k == "circle":
            path(_arc_points(p[1], p[2], p[3], 0, 360, 96), False)
        elif k == "dot":
            c = P(p[1], p[2])
            r = p[3] * sc * unit
            d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=col)
        elif k == "rect":
            x, y, ww, hh, rx = p[1:]
            if rx <= 0:
                path([(x, y), (x + ww, y), (x + ww, y + hh), (x, y + hh)], True)
            else:
                pts = (_arc_points(x + ww - rx, y + rx, rx, 270, 360, 24) + _arc_points(x + ww - rx, y + hh - rx, rx, 0, 90, 24)
                       + _arc_points(x + rx, y + hh - rx, rx, 90, 180, 24) + _arc_points(x + rx, y + rx, rx, 180, 270, 24))
                path(pts, True)
        elif k == "arc":
            path(_arc_points(*p[1:], steps=96), False)
        elif k == "earc":
            path(_earc_points(*p[1:], steps=96), False)

    # Exact 4x4 BOX downsample avoids Lanczos negative-lobe ringing on crisp vector edges
    out = img.resize((size, size), Image.Resampling.BOX)
    # Pillow premultiplies/zeros RGB where alpha==0 during resize; restore edge_rgb to eliminate dark halo on scaling
    _, _, _, alpha_ch = out.split()
    zero_mask = alpha_ch.point(lambda v: 255 if v == 0 else 0)
    bg_clean = Image.new("RGBA", (size, size), edge_rgb + (0,))
    out.paste(bg_clean, (0, 0), zero_mask)
    return out


def render(
    preset: str,
    color: str,
    badge_bg: str | None,
    badge_shape: str,
    out_base: Path,
    stroke: float = 2.1,
    size: int = 256,
    badge_border: str | None = None,
    badge_border_width: float = 1.0,
) -> Path:
    canonical = resolve_preset(preset)
    out_base.parent.mkdir(parents=True, exist_ok=True)
    out_base.with_suffix(".svg").write_text(
        to_svg(canonical, color, badge_bg, badge_shape, stroke, size=size,
               badge_border=badge_border, badge_border_width=badge_border_width),
        encoding="utf-8",
    )
    to_png(canonical, color, badge_bg, badge_shape, stroke, size,
           badge_border=badge_border, badge_border_width=badge_border_width).save(
        out_base.with_suffix(".png"), optimize=True
    )
    return out_base.with_suffix(".png")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    l_cmd = sub.add_parser("list", help="List available icon presets.")
    l_cmd.add_argument("--aliases", action="store_true", help="Also print preset aliases.")

    r = sub.add_parser("render", help="Render a single preset to .svg and .png.")
    r.add_argument("--preset", required=True)
    r.add_argument("--color", default="#1967D2")
    r.add_argument("--badge", "--badge-bg", dest="badge", default=None, help="badge background hex, omit for bare icon")
    r.add_argument("--badge-border", default=None, help="optional badge border hex (useful for dark-mode icons)")
    r.add_argument("--badge-border-width", type=float, default=1.0, help="badge border width in 24px grid units (default: 1.0)")
    r.add_argument("--badge-shape", choices=["rounded", "circle"], default="rounded")
    r.add_argument("--stroke", type=float, default=2.1)
    r.add_argument("--size", type=int, default=256)
    r.add_argument("--out", required=True, help="output path without extension")

    b = sub.add_parser("batch", help="Render a batch of icons from a JSON manifest.")
    b.add_argument("--manifest", required=True)
    b.add_argument("--out-dir", required=True)
    b.add_argument("--size", type=int, default=256)
    a = ap.parse_args()

    try:
        if a.cmd == "list":
            print("\n".join(sorted(PRESETS)))
            if a.aliases:
                print("\n# Aliases")
                for alias, target in sorted(ALIASES.items()):
                    print(f"{alias} -> {target}")
        elif a.cmd == "render":
            print(render(a.preset, a.color, a.badge, a.badge_shape, Path(a.out), a.stroke, a.size,
                         badge_border=a.badge_border, badge_border_width=a.badge_border_width))
        else:
            items = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
            for it in items:
                badge_bg = it.get("badge_bg") if "badge_bg" in it else it.get("badge")
                item_size = int(it.get("size", a.size))
                print(render(
                    it["preset"],
                    it.get("color", "#1967D2"),
                    badge_bg,
                    it.get("badge_shape", "rounded"),
                    Path(a.out_dir) / it["id"],
                    float(it.get("stroke", 2.1)),
                    item_size,
                    badge_border=it.get("badge_border"),
                    badge_border_width=float(it.get("badge_border_width", 1.0)),
                ))
    except ValueError as exc:
        raise SystemExit(f"Error: {exc}") from exc
    return 0


if __name__ == "__main__":
    sys.exit(main())
