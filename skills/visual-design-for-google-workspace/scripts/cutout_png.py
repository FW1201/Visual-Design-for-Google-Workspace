#!/usr/bin/env python3
"""Local visual asset inspector and chroma/solid-background PNG cutout tool for demolab-gslides."""

from __future__ import annotations

import argparse
from collections import deque
import json
import math
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageFilter


def parse_hex_color(value: str) -> tuple[int, int, int]:
    s = value.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {value}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def estimate_border_bg_color(rgb: np.ndarray) -> np.ndarray:
    h, w, _ = rgb.shape
    band = max(2, min(12, min(h, w) // 40))
    samples = np.concatenate(
        [
            rgb[:band, :, :].reshape(-1, 3),
            rgb[-band:, :, :].reshape(-1, 3),
            rgb[:, :band, :].reshape(-1, 3),
            rgb[:, -band:, :].reshape(-1, 3),
        ],
        axis=0,
    )
    return np.median(samples, axis=0).astype(np.float32)


def border_connected_mask(candidate: np.ndarray) -> np.ndarray:
    h, w = candidate.shape
    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    for x in range(w):
        if candidate[0, x] and not visited[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if candidate[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(1, h - 1):
        if candidate[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if candidate[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        if cy > 0 and candidate[cy - 1, cx] and not visited[cy - 1, cx]:
            visited[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < h and candidate[cy + 1, cx] and not visited[cy + 1, cx]:
            visited[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and candidate[cy, cx - 1] and not visited[cy, cx - 1]:
            visited[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < w and candidate[cy, cx + 1] and not visited[cy, cx + 1]:
            visited[cy, cx + 1] = True
            q.append((cy, cx + 1))

    return visited


def cmd_inspect(args: argparse.Namespace) -> None:
    path = Path(args.input)
    img = Image.open(path)
    rgba = img.convert("RGBA")
    arr = np.array(rgba)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]

    total = h * w
    opaque_pct = round(float(np.sum(alpha >= 245)) / total * 100.0, 2)
    transparent_pct = round(float(np.sum(alpha <= 10)) / total * 100.0, 2)
    has_alpha = transparent_pct > 0.5

    # Extract top dominant colors from non-transparent pixels
    rgb_img = img.convert("RGB")
    thumb = rgb_img.copy()
    thumb.thumbnail((160, 160))
    pal = thumb.quantize(colors=5, method=Image.Quantize.MEDIANCUT)
    palette = pal.getpalette()
    counts = sorted(pal.getcolors() or [], reverse=True)
    dominant = []
    for _, idx in counts[:4]:
        r, g, b = palette[idx * 3 : idx * 3 + 3]
        dominant.append(rgb_to_hex((r, g, b)))

    ratio = round(w / h, 4) if h else 0.0
    if ratio > 1.1:
        orientation = "landscape"
    elif ratio < 0.9:
        orientation = "portrait"
    else:
        orientation = "square"

    report = {
        "input": str(path),
        "width": w,
        "height": h,
        "aspect_ratio": ratio,
        "orientation": orientation,
        "has_alpha": has_alpha,
        "opaque_pct": opaque_pct,
        "transparent_pct": transparent_pct,
        "dominant_colors": dominant,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


def cmd_remove_bg(args: argparse.Namespace) -> None:
    in_path = Path(args.input)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(in_path).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    rgb = arr[:, :, :3]
    orig_alpha = arr[:, :, 3]

    if args.bg_color.lower() == "auto":
        bg = estimate_border_bg_color(rgb)
    else:
        bg = np.array(parse_hex_color(args.bg_color), dtype=np.float32)

    dist = np.linalg.norm(rgb - bg[None, None, :], axis=2)
    tol = float(args.tolerance)
    soft_band = max(14.0, tol * 0.45)

    # Detect pure magenta or pure green chroma screen for enclosed-hole keying + spill suppression
    is_magenta_chroma = (bg[0] > 200 and bg[2] > 200 and bg[1] < 60)
    is_green_chroma = (bg[1] > 200 and bg[0] < 60 and bg[2] < 60)

    if args.chroma or is_magenta_chroma or is_green_chroma:
        if is_magenta_chroma:
            # Magenta excess: min(R, B) - G. White/gray/Google 4-colors all have excess <= 0!
            excess = np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1]
            alpha = orig_alpha.copy()
            core = (dist <= tol) | (excess >= 65.0)
            alpha[core] = 0.0
            fringe = (~core) & (excess > 14.0)
            if np.any(fringe):
                t = 1.0 - np.clip((excess[fringe] - 14.0) / (65.0 - 14.0), 0.0, 1.0)
                alpha[fringe] = np.minimum(alpha[fringe], t * 255.0)
            # Spill suppression: neutralize any remaining pink/purple rim on semi-transparent or edge pixels
            if not args.no_despill:
                spill = excess > 6.0
                if np.any(spill):
                    # Pull R and B down toward G + 4 so edges become clean neutral white/charcoal
                    target = rgb[:, :, 1] + 4.0
                    rgb[:, :, 0] = np.where(spill, np.minimum(rgb[:, :, 0], target), rgb[:, :, 0])
                    rgb[:, :, 2] = np.where(spill, np.minimum(rgb[:, :, 2], target), rgb[:, :, 2])
        elif is_green_chroma:
            excess = rgb[:, :, 1] - np.maximum(rgb[:, :, 0], rgb[:, :, 2])
            alpha = orig_alpha.copy()
            core = (dist <= tol) | (excess >= 65.0)
            alpha[core] = 0.0
            fringe = (~core) & (excess > 14.0)
            if np.any(fringe):
                t = 1.0 - np.clip((excess[fringe] - 14.0) / (65.0 - 14.0), 0.0, 1.0)
                alpha[fringe] = np.minimum(alpha[fringe], t * 255.0)
            if not args.no_despill:
                spill = excess > 6.0
                if np.any(spill):
                    target = np.maximum(rgb[:, :, 0], rgb[:, :, 2]) + 4.0
                    rgb[:, :, 1] = np.where(spill, np.minimum(rgb[:, :, 1], target), rgb[:, :, 1])
        else:
            alpha = orig_alpha.copy()
            core = dist <= tol
            alpha[core] = 0.0
            fringe = (~core) & (dist <= tol + soft_band)
            if np.any(fringe):
                t = np.clip((dist[fringe] - tol) / soft_band, 0.0, 1.0)
                alpha[fringe] = np.minimum(alpha[fringe], t * 255.0)
    else:
        # Border-connected solid background mask (preserves interior whites/arks when bg is white/dark)
        bg_core = border_connected_mask(dist <= tol)
        bg_soft_candidates = dist <= (tol + soft_band)
        bg_extended = border_connected_mask(bg_soft_candidates)
        fringe = bg_extended & (~bg_core)

        alpha = orig_alpha.copy()
        alpha[bg_core] = 0.0
        if np.any(fringe):
            t = np.clip((dist[fringe] - tol) / soft_band, 0.0, 1.0)
            alpha[fringe] = np.minimum(alpha[fringe], t * 255.0)

        if not args.no_despill:
            edge_mask = (alpha > 0.0) & (alpha < 250.0)
            if np.any(edge_mask):
                a_norm = np.clip(alpha[edge_mask] / 255.0, 0.12, 1.0)[:, None]
                unmixed = (rgb[edge_mask] - (1.0 - a_norm) * bg[None, :]) / a_norm
                rgb[edge_mask] = np.clip(unmixed, 0.0, 255.0)

    # Gentle feathering on alpha channel if requested
    if args.feather > 0:
        alpha_img = Image.fromarray(np.clip(alpha, 0, 255).astype(np.uint8), mode="L")
        blurred = alpha_img.filter(ImageFilter.GaussianBlur(radius=float(args.feather)))
        blurred_arr = np.array(blurred, dtype=np.float32)
        # Keep strictly interior opaque pixels untouched, only smooth the boundary
        boundary = (blurred_arr > 0) & (blurred_arr < 255)
        alpha[boundary] = np.minimum(alpha[boundary], blurred_arr[boundary])

    # Clear RGB of fully transparent pixels for clean PNG compression
    rgb[alpha <= 1.0] = 0.0
    alpha[alpha <= 1.0] = 0.0

    out_arr = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
    out_img = Image.fromarray(out_arr, mode="RGBA")

    if args.trim:
        bbox = out_img.getbbox()
        if bbox:
            pad = max(0, int(args.pad))
            x0 = max(0, bbox[0] - pad)
            y0 = max(0, bbox[1] - pad)
            x1 = min(out_img.width, bbox[2] + pad)
            y1 = min(out_img.height, bbox[3] + pad)
            out_img = out_img.crop((x0, y0, x1, y1))

    if args.max_dim and max(out_img.width, out_img.height) > args.max_dim:
        scale = args.max_dim / float(max(out_img.width, out_img.height))
        new_size = (
            max(1, int(round(out_img.width * scale))),
            max(1, int(round(out_img.height * scale))),
        )
        out_img = out_img.resize(new_size, Image.Resampling.LANCZOS)

    out_img.save(out_path, format="PNG", optimize=True)

    final_alpha = np.array(out_img)[:, :, 3]
    total = final_alpha.size
    report = {
        "output": str(out_path),
        "width": out_img.width,
        "height": out_img.height,
        "aspect_ratio": round(out_img.width / out_img.height, 4) if out_img.height else 0.0,
        "bg_color_hex": rgb_to_hex((int(bg[0]), int(bg[1]), int(bg[2]))),
        "opaque_pct": round(float(np.sum(final_alpha >= 245)) / total * 100.0, 2),
        "transparent_pct": round(float(np.sum(final_alpha <= 10)) / total * 100.0, 2),
        "semi_transparent_pct": round(
            float(np.sum((final_alpha > 10) & (final_alpha < 245))) / total * 100.0, 2
        ),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect visual assets and create RGBA PNG cutouts from solid-background images."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ins = sub.add_parser("inspect", help="Inspect dimensions, aspect ratio, alpha, and dominant colors.")
    p_ins.add_argument("--input", required=True, help="Path to image file.")
    p_ins.set_defaults(func=cmd_inspect)

    p_rm = sub.add_parser("remove-bg", help="Remove solid/chroma background via border-connected flood-fill.")
    p_rm.add_argument("--input", required=True, help="Input image path.")
    p_rm.add_argument("--output", required=True, help="Output RGBA PNG path.")
    p_rm.add_argument("--bg-color", default="auto", help="Hex color (#00FF00) or 'auto' to sample border.")
    p_rm.add_argument("--tolerance", type=float, default=38.0, help="RGB distance tolerance (default: 38).")
    p_rm.add_argument("--feather", type=float, default=1.0, help="Edge feather radius in px (default: 1.0).")
    p_rm.add_argument("--chroma", action="store_true", help="Force global keying (clears enclosed holes too).")
    p_rm.add_argument("--no-despill", action="store_true", help="Disable chroma halo despill on edges.")
    p_rm.add_argument("--trim", action="store_true", help="Trim outer transparent padding.")
    p_rm.add_argument("--pad", type=int, default=4, help="Padding in px kept around trimmed subject (default: 4).")
    p_rm.add_argument("--max-dim", type=int, default=1600, help="Max width/height in px (default: 1600).")
    p_rm.set_defaults(func=cmd_remove_bg)

    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
