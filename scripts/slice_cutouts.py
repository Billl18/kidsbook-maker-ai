#!/usr/bin/env python3
"""
Cutout Slicer & Background Remover for KidsBook Maker:
- Slices sticker pack sheets (by --cols/--rows OR automatic island detection) or single assets.
- Uses border BFS flood-fill matte removal so white interiors (eyes, teeth, clouds) stay 100% opaque!
- Supports --coloring mode to clean B&W coloring illustrations cleanly while preserving line clarity.
- Tight-crops every cutout and writes assets_manifest.json with exact original (width, height, aspect_ratio).
"""

from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def edge_floodfill_remove_bg(rgb_img: Image.Image, white_thresh: int = 236, sat_thresh: int = 28) -> Image.Image:
    """Remove connected near-white background starting ONLY from image borders."""
    arr = np.array(rgb_img.convert("RGB"))
    h, w, _ = arr.shape
    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)

    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    is_bg_candidate = (cmin >= white_thresh) & ((cmax - cmin) <= sat_thresh)

    bg_mask = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    for x in range(w):
        if is_bg_candidate[0, x] and not bg_mask[0, x]:
            bg_mask[0, x] = True
            q.append((0, x))
        if is_bg_candidate[h - 1, x] and not bg_mask[h - 1, x]:
            bg_mask[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_candidate[y, 0] and not bg_mask[y, 0]:
            bg_mask[y, 0] = True
            q.append((y, 0))
        if is_bg_candidate[y, w - 1] and not bg_mask[y, w - 1]:
            bg_mask[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx] and is_bg_candidate[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    # Softly de-fringe 1px border transition where luminance is near-white
    alpha_img = Image.fromarray(alpha, mode="L").filter(ImageFilter.MinFilter(3))
    alpha_soft = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(0.8))
    alpha_arr = np.minimum(alpha, np.array(alpha_soft))
    # Keep solid interior 100% opaque while softening edge
    interior = np.array(alpha_img) == 255
    alpha_arr[interior] = 255

    rgba = np.dstack([arr, alpha_arr])
    return Image.fromarray(rgba, mode="RGBA")


def clean_coloring_lineart(rgb_img: Image.Image) -> Image.Image:
    """Clean a coloring illustration into crisp black ink on pure white (removes faint gray smudge)."""
    gray = np.array(rgb_img.convert("L")).astype(np.float32)
    # Contrast stretch: >215 -> pure 255 white, <105 -> crisp dark ink
    norm = np.clip((gray - 95.0) / (220.0 - 95.0), 0.0, 1.0)
    # Slight gamma to keep line weight bold and smooth
    out = np.clip((norm ** 0.9) * 255.0, 0, 255).astype(np.uint8)
    rgb = np.dstack([out, out, out])
    return Image.fromarray(rgb, mode="RGB")


def tight_crop_rgba(img: Image.Image, pad: int = 8) -> Image.Image | None:
    bbox = img.getbbox()
    if not bbox:
        return None
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(img.width, x1 + pad)
    y1 = min(img.height, y1 + pad)
    return img.crop((x0, y0, x1, y1))


def tight_crop_coloring(img: Image.Image, pad: int = 16) -> Image.Image | None:
    arr = np.array(img.convert("L"))
    ys, xs = np.nonzero(arr < 235)
    if len(ys) == 0:
        return None
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(img.width, int(xs.max()) + pad + 1)
    y1 = min(img.height, int(ys.max()) + pad + 1)
    return img.crop((x0, y0, x1, y1))


def find_islands(rgba: Image.Image, min_area: int = 900, merge_gap: int = 18) -> list[tuple[int, int, int, int]]:
    """Find separated illustration bounding boxes on a sticker sheet."""
    alpha = np.array(rgba)[:, :, 3] > 20
    # Dilate mask so close parts (e.g. eye sparkle or detached halo) stay grouped with same character
    mask_img = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(merge_gap | 1))
    m = np.array(mask_img) > 0
    h, w = m.shape
    visited = np.zeros((h, w), dtype=bool)
    boxes: list[tuple[int, int, int, int]] = []

    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if m[y, x] and not visited[y, x]:
                q: deque[tuple[int, int]] = deque([(y, x)])
                visited[y, x] = True
                x0 = x1 = x
                y0 = y1 = y
                cnt = 0
                while q:
                    cy, cx = q.popleft()
                    cnt += 1
                    if cx < x0: x0 = cx
                    if cx > x1: x1 = cx
                    if cy < y0: y0 = cy
                    if cy > y1: y1 = cy
                    for ny in range(max(0, cy - 2), min(h, cy + 3), 2):
                        for nx in range(max(0, cx - 2), min(w, cx + 3), 2):
                            if m[ny, nx] and not visited[ny, nx]:
                                visited[ny, nx] = True
                                q.append((ny, nx))
                area = (x1 - x0) * (y1 - y0)
                if area >= min_area and (x1 - x0) >= 24 and (y1 - y0) >= 24:
                    boxes.append((max(0, x0 - 4), max(0, y0 - 4), min(w, x1 + 4), min(h, y1 + 4)))

    # Sort top-to-bottom row bands, left-to-right within row
    if not boxes:
        return []
    avg_h = float(np.median([b[3] - b[1] for b in boxes]))
    row_tol = max(40.0, avg_h * 0.55)
    boxes.sort(key=lambda b: (int(((b[1] + b[3]) / 2.0) // row_tol), b[0]))
    return boxes


def make_shadow_silhouette(rgba: Image.Image, color: tuple[int, int, int] = (30, 41, 59)) -> Image.Image:
    alpha = rgba.split()[3]
    shadow = Image.new("RGBA", rgba.size, (*color, 255))
    shadow.putalpha(alpha)
    return shadow


def process_assets(
    input_path: Path,
    out_dir: Path,
    mode: str,
    cols: int,
    rows: int,
    names: list[str],
    make_shadows: bool,
    coloring: bool,
    manifest_path: Path | None,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    src = Image.open(input_path).convert("RGB")

    crops: list[tuple[str, Image.Image]] = []
    if coloring:
        cleaned = clean_coloring_lineart(src)
        if mode == "grid" and cols > 0 and rows > 0:
            cw = cleaned.width / cols
            ch = cleaned.height / rows
            idx = 0
            for r in range(rows):
                for c in range(cols):
                    box = (int(c * cw + 6), int(r * ch + 6), int((c + 1) * cw - 6), int((r + 1) * ch - 6))
                    sub = tight_crop_coloring(cleaned.crop(box))
                    if sub and sub.width >= 30 and sub.height >= 30:
                        nm = names[idx] if idx < len(names) else f"{input_path.stem}_{idx + 1:02d}"
                        crops.append((nm, sub))
                    idx += 1
        else:
            sub = tight_crop_coloring(cleaned)
            if sub:
                nm = names[0] if names else input_path.stem
                crops.append((nm, sub))
    else:
        if mode == "scene":
            # Full painted scene (e.g. storybook background): keep artwork intact, cap oversize pixels cleanly
            max_dim = 1600
            im_s = src
            if max(im_s.width, im_s.height) > max_dim:
                r = max_dim / float(max(im_s.width, im_s.height))
                im_s = im_s.resize((max(1, int(round(im_s.width * r))), max(1, int(round(im_s.height * r)))), Image.Resampling.LANCZOS)
            nm = names[0] if names else input_path.stem
            crops.append((nm, im_s))
        elif mode == "single":
            rgba = edge_floodfill_remove_bg(src)
            sub = tight_crop_rgba(rgba)
            if sub:
                nm = names[0] if names else input_path.stem
                crops.append((nm, sub))
        elif mode == "grid" and cols > 0 and rows > 0:
            cw = src.width / cols
            ch = src.height / rows
            idx = 0
            for r in range(rows):
                for c in range(cols):
                    box = (int(c * cw + 4), int(r * ch + 4), int((c + 1) * cw - 4), int((r + 1) * ch - 4))
                    rgba = edge_floodfill_remove_bg(src.crop(box))
                    sub = tight_crop_rgba(rgba)
                    if sub and sub.width >= 24 and sub.height >= 24:
                        nm = names[idx] if idx < len(names) else f"{input_path.stem}_{idx + 1:02d}"
                        crops.append((nm, sub))
                    idx += 1
        else:
            # Auto island detection
            rgba = edge_floodfill_remove_bg(src)
            boxes = find_islands(rgba)
            for idx, box in enumerate(boxes):
                sub = tight_crop_rgba(rgba.crop(box))
                if sub and sub.width >= 24 and sub.height >= 24:
                    nm = names[idx] if idx < len(names) else f"{input_path.stem}_{idx + 1:02d}"
                    crops.append((nm, sub))

    manifest = {}
    if manifest_path and manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))

    for nm, img_out in crops:
        slug = nm.strip().lower().replace(" ", "_")
        out_file = out_dir / f"{slug}.png"
        img_out.save(out_file, "PNG", optimize=True)
        entry = {
            "path": str(out_file),
            "width": img_out.width,
            "height": img_out.height,
            "aspect_ratio": round(img_out.width / max(1, img_out.height), 4),
            "coloring": coloring,
        }
        if make_shadows and not coloring and img_out.mode == "RGBA":
            sh_file = out_dir / f"{slug}_shadow.png"
            make_shadow_silhouette(img_out).save(sh_file, "PNG")
            entry["shadow_path"] = str(sh_file)
        manifest[slug] = entry

    if manifest_path:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"[ok] Extracted {len(crops)} asset(s) from {input_path.name} -> {out_dir}")
    for nm, im in crops:
        print(f"     - {nm.strip().lower().replace(' ', '_')}: {im.width}x{im.height}px")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Slice & background-remove kids book cutout assets.")
    parser.add_argument("input", help="Source image path (sticker pack, coloring sheet, or single scene).")
    parser.add_argument("--out-dir", default="work/cutouts", help="Directory for output transparent PNGs.")
    parser.add_argument("--mode", choices=["islands", "grid", "single", "scene"], default="islands")
    parser.add_argument("--cols", type=int, default=0, help="Grid columns if --mode grid.")
    parser.add_argument("--rows", type=int, default=0, help="Grid rows if --mode grid.")
    parser.add_argument("--names", default="", help="Comma-separated asset slugs in left-to-right, top-to-bottom order.")
    parser.add_argument("--make-shadows", action="store_true", help="Also generate matching silhouette shadows.")
    parser.add_argument("--coloring", action="store_true", help="Clean as crisp black-on-white coloring line-art.")
    parser.add_argument("--manifest", default="work/assets_manifest.json", help="JSON manifest path to update.")
    args = parser.parse_args()

    names = [s.strip() for s in args.names.split(",") if s.strip()] if args.names else []
    process_assets(
        Path(args.input),
        Path(args.out_dir),
        args.mode,
        args.cols,
        args.rows,
        names,
        args.make_shadows,
        args.coloring,
        Path(args.manifest) if args.manifest else None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
