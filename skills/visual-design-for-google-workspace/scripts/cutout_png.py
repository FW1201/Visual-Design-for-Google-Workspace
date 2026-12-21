#!/usr/bin/env python3
"""Local visual asset inspector, WCAG 2.1 hex & pixel-region Copy-Pocket contrast checker, Nano Banana 3 native-RGBA cleaner, and fallback chroma/solid-background PNG cutout tool for visual-design-for-google-workspace."""

from __future__ import annotations

import argparse
from collections import deque
import json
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
    try:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    except ValueError as exc:
        raise ValueError(f"Invalid hex color: {value}") from exc


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(v: int) -> float:
        c = v / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def _border_band_width(h: int, w: int) -> int:
    return max(1, min(12, max(2, min(h, w) // 40), h, w))


def estimate_border_bg_color(rgb: np.ndarray, alpha: np.ndarray | None = None) -> np.ndarray:
    h, w, _ = rgb.shape
    band = _border_band_width(h, w)
    samples = np.concatenate(
        [
            rgb[:band, :, :].reshape(-1, 3),
            rgb[-band:, :, :].reshape(-1, 3),
            rgb[:, :band, :].reshape(-1, 3),
            rgb[:, -band:, :].reshape(-1, 3),
        ],
        axis=0,
    )
    if alpha is not None:
        a_samples = np.concatenate(
            [
                alpha[:band, :].ravel(),
                alpha[-band:, :].ravel(),
                alpha[:, :band].ravel(),
                alpha[:, -band:].ravel(),
            ],
            axis=0,
        )
        opaque = samples[a_samples >= 128.0]
        if opaque.shape[0] > 0:
            samples = opaque
    return np.median(samples, axis=0).astype(np.float32)


def compute_border_transparent_pct(alpha: np.ndarray) -> float:
    h, w = alpha.shape
    band = _border_band_width(h, w)
    samples = np.concatenate(
        [
            alpha[:band, :].ravel(),
            alpha[-band:, :].ravel(),
            alpha[:, :band].ravel(),
            alpha[:, -band:].ravel(),
        ],
        axis=0,
    )
    if samples.size == 0:
        return 0.0
    return round(float(np.sum(samples <= 10)) / samples.size * 100.0, 2)


def recommend_chroma_bg(opaque_rgb: np.ndarray) -> str:
    """Recommend the lowest-collision chroma background color for foreground pixels."""
    if opaque_rgb.size == 0:
        return "#FF00FF"
    rgb_f = opaque_rgb.astype(np.float32)
    r, g, b = rgb_f[:, 0], rgb_f[:, 1], rgb_f[:, 2]
    magenta_excess = np.minimum(r, b) - g
    green_excess = g - np.maximum(r, b)
    magenta_frac = float(np.mean(magenta_excess > 25.0))
    green_frac = float(np.mean(green_excess > 25.0))
    white_frac = float(np.mean((r > 225.0) & (g > 225.0) & (b > 225.0)))

    if magenta_frac < 0.02:
        return "#FF00FF"
    if green_frac < 0.02:
        return "#00FF00"
    if white_frac < 0.05:
        return "#FFFFFF"
    candidates = [
        (magenta_frac, "#FF00FF"),
        (green_frac, "#00FF00"),
        (white_frac, "#FFFFFF"),
    ]
    candidates.sort(key=lambda item: item[0])
    return candidates[0][1]


def dilate_mask(mask: np.ndarray, radius: int) -> np.ndarray:
    if radius <= 0 or not np.any(mask):
        return mask.copy()
    size = 2 * radius + 1
    mask_img = Image.fromarray((mask.astype(np.uint8) * 255), mode="L")
    dilated = mask_img.filter(ImageFilter.MaxFilter(size=size))
    return np.array(dilated) > 0


def bleed_edge_rgb(rgb: np.ndarray, alpha: np.ndarray, passes: int = 3) -> np.ndarray:
    """Dilate foreground RGB into adjacent transparent pixels (2-3 px) before zeroing far transparent pixels.

    Eliminates dark/black halos when straight-alpha PNGs are scaled or composited by browsers/Slides/PDF engines.
    """
    h, w = alpha.shape
    out = rgb.astype(np.float32).copy()
    valid = alpha > 1.0
    if not np.any(valid):
        out[:, :] = 0.0
        return out
    if np.all(valid):
        return out

    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    for _ in range(max(0, passes)):
        acc = np.zeros((h, w, 3), dtype=np.float32)
        cnt = np.zeros((h, w), dtype=np.float32)
        for dy, dx in offsets:
            y0_src = max(0, -dy)
            y1_src = h - max(0, dy)
            x0_src = max(0, -dx)
            x1_src = w - max(0, dx)
            y0_dst = max(0, dy)
            y1_dst = h - max(0, -dy)
            x0_dst = max(0, dx)
            x1_dst = w - max(0, -dx)
            if y1_src <= y0_src or x1_src <= x0_src:
                continue
            v_slice = valid[y0_src:y1_src, x0_src:x1_src]
            acc[y0_dst:y1_dst, x0_dst:x1_dst] += out[y0_src:y1_src, x0_src:x1_src] * v_slice[:, :, None]
            cnt[y0_dst:y1_dst, x0_dst:x1_dst] += v_slice.astype(np.float32)
        fill = (~valid) & (cnt > 0)
        if not np.any(fill):
            break
        out[fill] = acc[fill] / cnt[fill][:, None]
        valid[fill] = True

    out[~valid] = 0.0
    return out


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


def _extract_dominant_colors(opaque_rgb: np.ndarray, max_colors: int = 4) -> list[str]:
    n = opaque_rgb.shape[0]
    if n == 0:
        return []
    if n > 25600:
        idx = np.linspace(0, n - 1, 25600, dtype=np.int64)
        sample = opaque_rgb[idx]
    else:
        sample = opaque_rgb
    m = sample.shape[0]
    # 1-row grid (width <= 25600 < Pillow's 65535 limit) preserves 100% of sampled pixels without tail truncation
    grid = sample.reshape(1, m, 3).astype(np.uint8)
    rgb_img = Image.fromarray(grid, mode="RGB")
    n_quant = max(1, min(max_colors + 1, m))
    pal = rgb_img.quantize(colors=n_quant, method=Image.Quantize.MEDIANCUT)
    palette = pal.getpalette() or []
    counts = sorted(pal.getcolors() or [], reverse=True)
    dominant: list[str] = []
    seen: set[str] = set()
    for _, idx in counts:
        if idx * 3 + 3 > len(palette):
            continue
        r, g, b = palette[idx * 3 : idx * 3 + 3]
        hx = rgb_to_hex((r, g, b))
        if hx not in seen:
            seen.add(hx)
            dominant.append(hx)
        if len(dominant) >= max_colors:
            break
    return dominant


def cmd_inspect(args: argparse.Namespace) -> None:
    path = Path(args.input)
    img = Image.open(path)
    rgba = img.convert("RGBA")
    arr = np.array(rgba)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]

    total = h * w
    opaque_pct = round(float(np.sum(alpha >= 245)) / total * 100.0, 2) if total else 0.0
    transparent_pct = round(float(np.sum(alpha <= 10)) / total * 100.0, 2) if total else 0.0
    border_transparent_pct = compute_border_transparent_pct(alpha)
    has_alpha = transparent_pct > 0.5

    # Filter opaque pixels (alpha >= 128) before MEDIANCUT so transparent pixels never poison dominant colors
    opaque_rgb = arr[alpha >= 128][:, :3]
    dominant = _extract_dominant_colors(opaque_rgb, max_colors=4)
    recommended_bg = recommend_chroma_bg(opaque_rgb)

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
        "border_transparent_pct": border_transparent_pct,
        "dominant_colors": dominant,
        "recommended_chroma_bg": recommended_bg,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


def cmd_contrast(args: argparse.Namespace) -> None:
    fg_rgb = parse_hex_color(args.fg)
    bg_rgb = parse_hex_color(args.bg)
    ratio = wcag_contrast_ratio(fg_rgb, bg_rgb)
    report = {
        "fg": rgb_to_hex(fg_rgb),
        "bg": rgb_to_hex(bg_rgb),
        "contrast_ratio": round(ratio, 2),
        "wcag_aa_normal": ratio >= 4.5,
        "wcag_aa_large": ratio >= 3.0,
        "wcag_aaa_normal": ratio >= 7.0,
        "wcag_aaa_large": ratio >= 4.5,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


def _parse_four_floats(raw: str, label: str) -> tuple[float, float, float, float]:
    parts = [p.strip() for p in raw.split(",")]
    if len(parts) != 4:
        raise ValueError(f"{label} must have 4 comma-separated numbers, got: {raw}")
    try:
        vals = tuple(float(p) for p in parts)
    except ValueError as exc:
        raise ValueError(f"Invalid numeric values in {label}: {raw}") from exc
    return (vals[0], vals[1], vals[2], vals[3])


def cmd_check_region(args: argparse.Namespace) -> None:
    """Audit pixel-level WCAG 2.1 contrast and Copy-Pocket luminance calmness over a background image region."""
    img_path = Path(args.image)
    fg_rgb = parse_hex_color(args.fg)
    underlay_rgb = np.array(parse_hex_color(args.bg_underlay), dtype=np.float32)

    img = Image.open(img_path).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    img_h, img_w, _ = arr.shape

    alpha = arr[:, :, 3:4] / 255.0
    comp_rgb = arr[:, :, :3] * alpha + underlay_rgb[None, None, :] * (1.0 - alpha)

    if args.rect is not None:
        rx, ry, rw, rh = _parse_four_floats(args.rect, "--rect")
        if rw <= 0 or rh <= 0:
            raise ValueError(f"--rect width and height must be > 0, got: {args.rect}")
        x0, y0, x1, y1 = rx, ry, rx + rw, ry + rh
    else:
        x0, y0, x1, y1 = _parse_four_floats(args.box, "--box")
        if x1 <= x0 or y1 <= y0:
            raise ValueError(f"--box requires x1 > x0 and y1 > y0, got: {args.box}")

    canvas_spec = args.canvas.strip().lower()
    if canvas_spec == "pixels":
        scale_x, scale_y = 1.0, 1.0
    elif canvas_spec == "norm":
        scale_x, scale_y = float(img_w), float(img_h)
    else:
        c_parts = [p.strip() for p in canvas_spec.split(",")]
        if len(c_parts) != 2:
            raise ValueError(f"--canvas must be 'W,H' (e.g. '720,405'), 'pixels', or 'norm', got: {args.canvas}")
        try:
            cw, ch = float(c_parts[0]), float(c_parts[1])
        except ValueError as exc:
            raise ValueError(f"Invalid --canvas dimensions: {args.canvas}") from exc
        if cw <= 0 or ch <= 0:
            raise ValueError(f"--canvas dimensions must be > 0, got: {args.canvas}")
        scale_x, scale_y = img_w / cw, img_h / ch

    px0 = max(0, min(img_w - 1, int(round(x0 * scale_x))))
    py0 = max(0, min(img_h - 1, int(round(y0 * scale_y))))
    px1 = max(px0 + 1, min(img_w, int(round(x1 * scale_x))))
    py1 = max(py0 + 1, min(img_h, int(round(y1 * scale_y))))

    crop = comp_rgb[py0:py1, px0:px1, :]
    c_norm = np.clip(crop / 255.0, 0.0, 1.0)
    lin = np.where(c_norm <= 0.04045, c_norm / 12.92, ((c_norm + 0.055) / 1.055) ** 2.4)
    bg_luma = 0.2126 * lin[:, :, 0] + 0.7152 * lin[:, :, 1] + 0.0722 * lin[:, :, 2]

    fg_luma = relative_luminance(fg_rgb)
    lighter = np.maximum(bg_luma, fg_luma)
    darker = np.minimum(bg_luma, fg_luma)
    ratios = (lighter + 0.05) / (darker + 0.05)

    is_large = (args.font_size >= 18.0) or (args.font_size >= 14.0 and bool(args.bold))
    req_ratio = 3.0 if is_large else 4.5
    local_floor = req_ratio * 0.85

    median_ratio = float(np.median(ratios))
    p15_ratio = float(np.percentile(ratios, 15))

    # 2x3 spatial sub-cell audit (catches localized glare/shadow blobs inside the text box)
    worst_subcell_ratio = float("inf")
    worst_subcell = "r0c0"
    row_splits = np.array_split(ratios, min(2, ratios.shape[0]), axis=0)
    for r_idx, r_slice in enumerate(row_splits):
        col_splits = np.array_split(r_slice, min(3, r_slice.shape[1]), axis=1)
        for c_idx, cell in enumerate(col_splits):
            if cell.size == 0:
                continue
            cell_med = float(np.median(cell))
            if cell_med < worst_subcell_ratio:
                worst_subcell_ratio = cell_med
                worst_subcell = f"r{r_idx}c{c_idx}"

    # Bottom-30% last-line horizon/prop collision audit
    bot_start = max(0, int(ratios.shape[0] * 0.70))
    last_line_slice = ratios[bot_start:, :]
    last_line_p20 = float(np.percentile(last_line_slice, 20)) if last_line_slice.size else median_ratio

    bg_luma_mean = float(np.mean(bg_luma))
    bg_luma_std = float(np.std(bg_luma))

    reasons: list[str] = []
    if median_ratio < req_ratio:
        reasons.append(f"median contrast {median_ratio:.2f}:1 < required {req_ratio:.2f}:1")
    if p15_ratio < local_floor:
        reasons.append(f"p15 tail contrast {p15_ratio:.2f}:1 < localized floor {local_floor:.2f}:1")
    if worst_subcell_ratio < local_floor:
        reasons.append(f"subcell {worst_subcell} median {worst_subcell_ratio:.2f}:1 < localized floor {local_floor:.2f}:1")
    if last_line_p20 < local_floor:
        reasons.append(
            f"bottom-30% last-line p20 contrast {last_line_p20:.2f}:1 < localized floor {local_floor:.2f}:1 (horizon/prop collision)"
        )
    if (not args.allow_busy_bg) and (bg_luma_std > args.max_luma_std):
        reasons.append(
            f"background luminance std {bg_luma_std:.3f} > max {args.max_luma_std:.3f} (busy Copy Pocket / edge crossing text)"
        )

    passed = len(reasons) == 0
    report = {
        "image": str(img_path),
        "fg": rgb_to_hex(fg_rgb),
        "pixel_box": [px0, py0, px1, py1],
        "font_size_pt": round(float(args.font_size), 1),
        "bold": bool(args.bold),
        "is_large_text": is_large,
        "required_ratio": req_ratio,
        "localized_floor_ratio": round(local_floor, 2),
        "median_ratio": round(median_ratio, 2),
        "p15_ratio": round(p15_ratio, 2),
        "worst_subcell": worst_subcell,
        "worst_subcell_ratio": round(worst_subcell_ratio, 2),
        "last_line_p20_ratio": round(last_line_p20, 2),
        "bg_luma_mean": round(bg_luma_mean, 3),
        "bg_luma_std": round(bg_luma_std, 3),
        "passed": passed,
        "reasons": reasons,
    }
    if not passed:
        report["remediation"] = (
            "Regenerate base plate with a taller, calmer Copy Pocket extending past the last text line, "
            "reposition the textbox into the calm zone, or add a solid/tinted backing surface."
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict and not passed:
        raise SystemExit(1)


def despeckle_alpha(alpha: np.ndarray, radius: int = 8, min_neighbors: int = 24) -> tuple[np.ndarray, int]:
    """Remove tiny isolated alpha speckles using a fast 2D integral-image box sum (ported from DemoLab cleanRgbaLayer)."""
    mask = (alpha > 10.0).astype(np.int32)
    h, w = mask.shape
    if h == 0 or w == 0 or not np.any(mask):
        return alpha.copy(), 0
    r = max(1, int(radius))
    padded = np.pad(mask, ((r, r), (r, r)), mode="constant", constant_values=0)
    csum = np.pad(padded, ((1, 0), (1, 0)), mode="constant", constant_values=0).cumsum(axis=0).cumsum(axis=1)
    win = 2 * r + 1
    neighbors = csum[win:, win:] - csum[:-win, win:] - csum[win:, :-win] + csum[:-win, :-win]
    drop = (alpha > 0.0) & (neighbors < int(min_neighbors))
    removed = int(np.sum(drop))
    out = alpha.copy()
    if removed > 0:
        out[drop] = 0.0
    return out, removed


def cmd_clean_rgba(args: argparse.Namespace) -> None:
    """Clean a Nano Banana 3 native transparent RGBA PNG (despeckle, edge RGB bleed, optional trim/resize/flip-x)."""
    in_path = Path(args.input)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(in_path).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3]

    border_transparent_pct = compute_border_transparent_pct(alpha)
    raw_transparent_pct = round(float(np.sum(alpha <= 10.0)) / alpha.size * 100.0, 2) if alpha.size else 0.0
    native_alpha_detected = raw_transparent_pct > 1.0 or border_transparent_pct > 10.0

    speckles_removed = 0
    if native_alpha_detected and not args.no_despeckle:
        alpha, speckles_removed = despeckle_alpha(
            alpha,
            radius=int(args.despeckle_radius),
            min_neighbors=int(args.min_neighbors),
        )

    alpha[alpha <= 1.0] = 0.0
    rgb = bleed_edge_rgb(rgb, alpha, passes=3)

    out_arr = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
    out_img = Image.fromarray(out_arr, mode="RGBA")

    trimmed = False
    if args.trim and native_alpha_detected:
        alpha_ch = np.array(out_img)[:, :, 3]
        ys, xs = np.where(alpha_ch >= 12)
        if ys.size > 0 and xs.size > 0:
            pad = max(0, int(args.pad))
            x0 = max(0, int(xs.min()) - pad)
            y0 = max(0, int(ys.min()) - pad)
            x1 = min(out_img.width, int(xs.max()) + 1 + pad)
            y1 = min(out_img.height, int(ys.max()) + 1 + pad)
            out_img = out_img.crop((x0, y0, x1, y1))
            trimmed = True

    if args.max_dim and max(out_img.width, out_img.height) > args.max_dim:
        scale = args.max_dim / float(max(out_img.width, out_img.height))
        new_size = (
            max(1, int(round(out_img.width * scale))),
            max(1, int(round(out_img.height * scale))),
        )
        out_img = out_img.resize(new_size, Image.Resampling.LANCZOS)
        resized_arr = np.array(out_img, dtype=np.float32)
        r_rgb = bleed_edge_rgb(resized_arr[:, :, :3], resized_arr[:, :, 3], passes=3)
        r_alpha = np.where(resized_arr[:, :, 3] <= 1.0, 0.0, resized_arr[:, :, 3])
        out_img = Image.fromarray(
            np.dstack([np.clip(r_rgb, 0, 255), np.clip(r_alpha, 0, 255)]).astype(np.uint8),
            mode="RGBA",
        )

    if args.flip_x:
        out_img = out_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    out_img.save(out_path, format="PNG", optimize=True)

    final_alpha = np.array(out_img)[:, :, 3]
    total = final_alpha.size
    report = {
        "output": str(out_path),
        "width": out_img.width,
        "height": out_img.height,
        "aspect_ratio": round(out_img.width / out_img.height, 4) if out_img.height else 0.0,
        "native_alpha_detected": native_alpha_detected,
        "border_transparent_pct": border_transparent_pct,
        "speckles_removed": speckles_removed,
        "trimmed": trimmed,
        "flipped_x": bool(args.flip_x),
        "opaque_pct": round(float(np.sum(final_alpha >= 245)) / total * 100.0, 2) if total else 0.0,
        "transparent_pct": round(float(np.sum(final_alpha <= 10)) / total * 100.0, 2) if total else 0.0,
        "semi_transparent_pct": round(
            float(np.sum((final_alpha > 10) & (final_alpha < 245))) / total * 100.0, 2
        )
        if total
        else 0.0,
    }
    if not native_alpha_detected:
        report["warning"] = (
            "Input image appears fully opaque (no native alpha channel detected). "
            "Use 'remove-bg' fallback for solid/chroma-background images."
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict and not native_alpha_detected:
        raise SystemExit(1)


def cmd_remove_bg(args: argparse.Namespace) -> None:
    in_path = Path(args.input)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(in_path).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    rgb = arr[:, :, :3]
    orig_alpha = arr[:, :, 3]

    border_transparent_pct = compute_border_transparent_pct(orig_alpha)
    already_transparent = (
        border_transparent_pct > 50.0
        and args.bg_color.lower() == "auto"
        and not args.force
        and not args.chroma
    )

    if already_transparent:
        alpha = orig_alpha.copy()
        bg_hex: str | None = None
        skipped_bg_removal = True
        # Still dilate edge RGB into adjacent transparent pixels so downstream scaling has no dark halo
        alpha[alpha <= 1.0] = 0.0
        rgb = bleed_edge_rgb(rgb, alpha, passes=3)
    else:
        skipped_bg_removal = False
        if args.bg_color.lower() == "auto":
            bg = estimate_border_bg_color(rgb, orig_alpha)
        else:
            bg = np.array(parse_hex_color(args.bg_color), dtype=np.float32)
        bg_hex = rgb_to_hex((int(round(float(bg[0]))), int(round(float(bg[1]))), int(round(float(bg[2])))))

        dist = np.linalg.norm(rgb - bg[None, None, :], axis=2)
        tol = float(args.tolerance)
        soft_band = max(14.0, tol * 0.45)

        # Detect pure magenta or pure green chroma screen for enclosed-hole keying + scoped spill suppression
        is_magenta_chroma = bool(bg[0] > 200 and bg[2] > 200 and bg[1] < 60)
        is_green_chroma = bool(bg[1] > 200 and bg[0] < 60 and bg[2] < 60)

        if args.chroma or is_magenta_chroma or is_green_chroma:
            if is_magenta_chroma:
                # Magenta excess: min(R, B) - G. White/gray/Google 4-colors all have excess <= 0.
                excess = np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1]
                alpha = orig_alpha.copy()
                core_cand = (dist <= tol) | (excess >= 65.0)
                if args.border_only:
                    core = border_connected_mask(core_cand)
                    extended = border_connected_mask(core_cand | (excess > 14.0))
                    fringe = extended & (~core)
                else:
                    core = core_cand
                    fringe = (~core) & (excess > 14.0)
                alpha[core] = 0.0
                if np.any(fringe):
                    t = 1.0 - np.clip((excess[fringe] - 14.0) / (65.0 - 14.0), 0.0, 1.0)
                    alpha[fringe] = np.minimum(alpha[fringe], t * 255.0)
                # Scoped spill suppression: only near removed/semi-transparent boundary so interior brand colors stay intact
                # Subtract only the magenta spill component (excess - 4) from R and B so red/blue/orange edges retain true hue
                if not args.no_despill:
                    despill_zone = dilate_mask(alpha < 250.0, radius=5)
                    spill = despill_zone & (excess > 6.0)
                    if np.any(spill):
                        spill_amt = np.where(spill, np.maximum(0.0, excess - 4.0), 0.0)
                        rgb[:, :, 0] = np.clip(rgb[:, :, 0] - spill_amt, 0.0, 255.0)
                        rgb[:, :, 2] = np.clip(rgb[:, :, 2] - spill_amt, 0.0, 255.0)
            elif is_green_chroma:
                excess = rgb[:, :, 1] - np.maximum(rgb[:, :, 0], rgb[:, :, 2])
                alpha = orig_alpha.copy()
                core_cand = (dist <= tol) | (excess >= 65.0)
                if args.border_only:
                    core = border_connected_mask(core_cand)
                    extended = border_connected_mask(core_cand | (excess > 14.0))
                    fringe = extended & (~core)
                else:
                    core = core_cand
                    fringe = (~core) & (excess > 14.0)
                alpha[core] = 0.0
                if np.any(fringe):
                    t = 1.0 - np.clip((excess[fringe] - 14.0) / (65.0 - 14.0), 0.0, 1.0)
                    alpha[fringe] = np.minimum(alpha[fringe], t * 255.0)
                if not args.no_despill:
                    despill_zone = dilate_mask(alpha < 250.0, radius=5)
                    spill = despill_zone & (excess > 6.0)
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
                if not args.no_despill:
                    edge_mask = (alpha > 0.0) & (alpha < 250.0)
                    if np.any(edge_mask):
                        a_norm = np.clip(alpha[edge_mask] / 255.0, 0.12, 1.0)[:, None]
                        unmixed = (rgb[edge_mask] - (1.0 - a_norm) * bg[None, :]) / a_norm
                        rgb[edge_mask] = np.clip(unmixed, 0.0, 255.0)
        else:
            # Border-connected solid background mask (preserves interior whites/darks when bg is white/dark)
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
            boundary = (blurred_arr > 0) & (blurred_arr < 255)
            alpha[boundary] = np.minimum(alpha[boundary], blurred_arr[boundary])

        # Dilate edge foreground RGB 3 px into adjacent transparent pixels before zeroing far transparent pixels
        alpha[alpha <= 1.0] = 0.0
        rgb = bleed_edge_rgb(rgb, alpha, passes=3)

    out_arr = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
    out_img = Image.fromarray(out_arr, mode="RGBA")

    if args.trim:
        alpha_ch = np.array(out_img)[:, :, 3]
        ys, xs = np.where(alpha_ch >= 12)
        if ys.size > 0 and xs.size > 0:
            pad = max(0, int(args.pad))
            x0 = max(0, int(xs.min()) - pad)
            y0 = max(0, int(ys.min()) - pad)
            x1 = min(out_img.width, int(xs.max()) + 1 + pad)
            y1 = min(out_img.height, int(ys.max()) + 1 + pad)
            out_img = out_img.crop((x0, y0, x1, y1))

    if args.max_dim and max(out_img.width, out_img.height) > args.max_dim:
        scale = args.max_dim / float(max(out_img.width, out_img.height))
        new_size = (
            max(1, int(round(out_img.width * scale))),
            max(1, int(round(out_img.height * scale))),
        )
        out_img = out_img.resize(new_size, Image.Resampling.LANCZOS)
        # Re-bleed edge RGB after resize because Pillow premultiplies/zeros alpha==0 pixels during LANCZOS
        resized_arr = np.array(out_img, dtype=np.float32)
        r_rgb = bleed_edge_rgb(resized_arr[:, :, :3], resized_arr[:, :, 3], passes=3)
        r_alpha = np.where(resized_arr[:, :, 3] <= 1.0, 0.0, resized_arr[:, :, 3])
        out_img = Image.fromarray(
            np.dstack([np.clip(r_rgb, 0, 255), np.clip(r_alpha, 0, 255)]).astype(np.uint8),
            mode="RGBA",
        )

    if args.flip_x:
        out_img = out_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    out_img.save(out_path, format="PNG", optimize=True)

    final_alpha = np.array(out_img)[:, :, 3]
    total = final_alpha.size
    report = {
        "output": str(out_path),
        "width": out_img.width,
        "height": out_img.height,
        "aspect_ratio": round(out_img.width / out_img.height, 4) if out_img.height else 0.0,
        "bg_color_hex": bg_hex,
        "border_transparent_pct": border_transparent_pct,
        "skipped_bg_removal": skipped_bg_removal,
        "flipped_x": bool(args.flip_x),
        "opaque_pct": round(float(np.sum(final_alpha >= 245)) / total * 100.0, 2) if total else 0.0,
        "transparent_pct": round(float(np.sum(final_alpha <= 10)) / total * 100.0, 2) if total else 0.0,
        "semi_transparent_pct": round(
            float(np.sum((final_alpha > 10) & (final_alpha < 245))) / total * 100.0, 2
        )
        if total
        else 0.0,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect visual assets, check WCAG 2.1 contrast, and create RGBA PNG cutouts from solid/chroma backgrounds."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ins = sub.add_parser("inspect", help="Inspect dimensions, aspect ratio, alpha, dominant colors, and recommended chroma bg.")
    p_ins.add_argument("--input", required=True, help="Path to image file.")
    p_ins.set_defaults(func=cmd_inspect)

    p_con = sub.add_parser("contrast", help="Compute WCAG 2.1 contrast ratio and AA/AAA pass/fail for fg/bg hex colors.")
    p_con.add_argument("--fg", required=True, help="Foreground hex color (e.g. #1967D2).")
    p_con.add_argument("--bg", required=True, help="Background hex color (e.g. #E8F0FE).")
    p_con.set_defaults(func=cmd_contrast)

    p_reg = sub.add_parser(
        "check-region",
        help="Audit pixel-level WCAG 2.1 contrast, bottom-30%% last-line legibility, and Copy-Pocket calmness on an image region.",
    )
    p_reg.add_argument("--image", required=True, help="Path to background plate or slide PNG.")
    p_reg.add_argument("--fg", required=True, help="Text foreground hex color (e.g. #202124 or #FFFFFF).")
    region_group = p_reg.add_mutually_exclusive_group(required=True)
    region_group.add_argument("--rect", help="Textbox region as 'x,y,w,h' in --canvas units (matches gslides x,y,width,height).")
    region_group.add_argument("--box", help="Textbox region as 'x0,y0,x1,y1' corners in --canvas units.")
    p_reg.add_argument(
        "--canvas",
        default="720,405",
        help="Coordinate system for --rect/--box: 'W,H' (default '720,405' for Slides pt), 'pixels', or 'norm' (0..1).",
    )
    p_reg.add_argument("--font-size", type=float, default=14.0, help="Text font size in pt (default: 14.0).")
    p_reg.add_argument("--bold", action="store_true", help="Mark text as bold (>=14pt bold uses 3.0:1 large-text threshold).")
    p_reg.add_argument("--max-luma-std", type=float, default=0.20, help="Max background luminance std dev (default: 0.20).")
    p_reg.add_argument("--allow-busy-bg", action="store_true", help="Skip background luminance std dev busyness check.")
    p_reg.add_argument("--bg-underlay", default="#FFFFFF", help="Underlay hex color if image has alpha (default: #FFFFFF).")
    p_reg.add_argument("--strict", action="store_true", help="Exit with code 1 if region fails contrast or busyness checks.")
    p_reg.set_defaults(func=cmd_check_region)

    p_clean = sub.add_parser(
        "clean-rgba",
        help="Clean a Nano Banana 3 native transparent RGBA PNG (despeckle, 3px RGB edge bleed, optional --trim/--flip-x).",
    )
    p_clean.add_argument("--input", required=True, help="Input native RGBA PNG path.")
    p_clean.add_argument("--output", required=True, help="Output cleaned RGBA PNG path.")
    p_clean.add_argument("--no-despeckle", action="store_true", help="Skip isolated alpha speckle removal.")
    p_clean.add_argument("--despeckle-radius", type=int, default=8, help="Window radius in px for speckle filter (default: 8).")
    p_clean.add_argument("--min-neighbors", type=int, default=24, help="Min opaque neighbors in window to keep pixel (default: 24).")
    p_clean.add_argument("--trim", action="store_true", help="Trim outer transparent padding (use for standalone objects; omit for full-frame borders).")
    p_clean.add_argument("--pad", type=int, default=4, help="Padding in px kept around trimmed subject (default: 4).")
    p_clean.add_argument("--max-dim", type=int, default=1600, help="Max width/height in px (default: 1600).")
    p_clean.add_argument("--flip-x", action="store_true", help="Mirror horizontally (useful for opposite-corner placement when lighting permits).")
    p_clean.add_argument("--strict", action="store_true", help="Exit with code 1 if input has no native alpha transparency.")
    p_clean.set_defaults(func=cmd_clean_rgba)

    p_rm = sub.add_parser("remove-bg", help="Fallback: remove solid/chroma background via border-connected flood-fill or global keying.")
    p_rm.add_argument("--input", required=True, help="Input image path.")
    p_rm.add_argument("--output", required=True, help="Output RGBA PNG path.")
    p_rm.add_argument("--bg-color", default="auto", help="Hex color (#FF00FF, #00FF00, #FFFFFF) or 'auto' to sample border.")
    p_rm.add_argument("--tolerance", type=float, default=38.0, help="RGB distance tolerance (default: 38).")
    p_rm.add_argument("--feather", type=float, default=1.0, help="Edge feather radius in px (default: 1.0).")
    mode_group = p_rm.add_mutually_exclusive_group()
    mode_group.add_argument("--chroma", action="store_true", help="Force global keying (clears enclosed holes too).")
    mode_group.add_argument("--border-only", action="store_true", help="Restrict removal to border-connected regions (preserves enclosed interior colors).")
    p_rm.add_argument("--force", action="store_true", help="Force background removal even if border is already >50%% transparent.")
    p_rm.add_argument("--no-despill", action="store_true", help="Disable chroma halo despill / edge unmixing.")
    p_rm.add_argument("--trim", action="store_true", help="Trim outer transparent padding (alpha >= 12).")
    p_rm.add_argument("--pad", type=int, default=4, help="Padding in px kept around trimmed subject (default: 4).")
    p_rm.add_argument("--max-dim", type=int, default=1600, help="Max width/height in px (default: 1600).")
    p_rm.add_argument("--flip-x", action="store_true", help="Mirror cutout horizontally (useful for opposite-corner placement when lighting permits).")
    p_rm.set_defaults(func=cmd_remove_bg)

    args = parser.parse_args()
    try:
        args.func(args)
    except ValueError as exc:
        raise SystemExit(f"Error: {exc}") from exc
    return 0


if __name__ == "__main__":
    sys.exit(main())
