#!/usr/bin/env python3
"""
Commercial Digital Product Mockup Renderer for KidsBook Maker:
Renders real PDF pages via PyMuPDF and composites:
  1. <slug>_thumbnail_mockup.png (Hero 3D Cover + Fanned Inside Spreads + Realistic Shadows + Badges)
  2. <slug>_inside_preview.png (3x2 Clean 'What's Inside' Page Showcase for Marketplace Listings)
"""

from __future__ import annotations

import argparse
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "fonts"


def load_ui_font(name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fp = FONTS_DIR / name
    if fp.is_file():
        return ImageFont.truetype(str(fp), size=size)
    return ImageFont.load_default()


def make_bright_studio_bg(w: int, h: int, bg_image: Path | None, theme: str) -> Image.Image:
    if bg_image and bg_image.is_file():
        bg = Image.open(bg_image).convert("RGB")
        scale = max(w / bg.width, h / bg.height)
        nw, nh = int(round(bg.width * scale)), int(round(bg.height * scale))
        bg = bg.resize((nw, nh), Image.Resampling.LANCZOS)
        left, top = (nw - w) // 2, (nh - h) // 2
        img = bg.crop((left, top, left + w, top + h)).convert("RGBA")
        # Gentle airy bright lift so book shadows pop cleanly
        img = Image.alpha_composite(img, Image.new("RGBA", (w, h), (255, 252, 248, 52))).convert("RGB")
        return img

    palettes = {
        "warm": ((253, 246, 236), (247, 232, 214)),
        "sage": ((240, 250, 244), (221, 243, 231)),
        "sky": ((239, 248, 255), (218, 238, 254)),
        "lavender": ((250, 244, 253), (242, 228, 249)),
    }
    top_c, bot_c = palettes.get(theme, palettes["warm"])
    img = Image.new("RGB", (w, h), top_c)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top_c[i] * (1 - t) + bot_c[i] * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=c)

    # Subtle airy corner pastel accents (non-intrusive)
    rgba = img.convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([-180, -180, 460, 460], fill=(255, 255, 255, 110))
    od.ellipse([w - 420, h - 420, w + 180, h + 180], fill=(255, 255, 255, 95))
    return Image.alpha_composite(rgba, ov).convert("RGB")


def add_page_shadow_and_rotate(
    page_img: Image.Image,
    target_w: int,
    angle_deg: float,
    spine_effect: bool = False,
    shadow_offset: tuple[int, int] = (18, 26),
    shadow_blur: int = 24,
    shadow_alpha: int = 85,
) -> tuple[Image.Image, tuple[int, int]]:
    """Resize crisp page, optionally add subtle spine highlight, rotate, and compute matching drop shadow."""
    ratio = page_img.height / max(1, page_img.width)
    th = int(round(target_w * ratio))
    card = page_img.resize((target_w, th), Image.Resampling.LANCZOS).convert("RGBA")

    # Crisp thin paper border
    bdr = ImageDraw.Draw(card)
    bdr.rectangle([0, 0, target_w - 1, th - 1], outline=(203, 213, 225, 210), width=3)

    if spine_effect:
        # Subtle book spine shadow + crease highlight along left binding edge
        spine = Image.new("RGBA", (22, th), (0, 0, 0, 0))
        sd = ImageDraw.Draw(spine)
        for x in range(22):
            if x < 6:
                a = int(42 * (1 - x / 6))
                sd.line([(x, 0), (x, th)], fill=(15, 23, 42, a))
            elif 8 <= x <= 12:
                sd.line([(x, 0), (x, th)], fill=(255, 255, 255, 70))
            elif 13 <= x <= 17:
                sd.line([(x, 0), (x, th)], fill=(15, 23, 42, 20))
        card = Image.alpha_composite(card, place_layer(card.size, spine, 0, 0))

    # Create padded shadow canvas before rotation
    pad = shadow_blur * 2 + 40
    sh_canvas = Image.new("RGBA", (target_w + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sh_draw = ImageDraw.Draw(sh_canvas)
    sh_draw.rectangle([pad + shadow_offset[0], pad + shadow_offset[1], pad + shadow_offset[0] + target_w, pad + shadow_offset[1] + th], fill=(15, 23, 42, shadow_alpha))
    sh_canvas = sh_canvas.filter(ImageFilter.GaussianBlur(shadow_blur))

    card_canvas = Image.new("RGBA", sh_canvas.size, (0, 0, 0, 0))
    card_canvas.paste(card, (pad, pad))

    if abs(angle_deg) > 0.05:
        sh_rot = sh_canvas.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        card_rot = card_canvas.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    else:
        sh_rot, card_rot = sh_canvas, card_canvas

    combined = Image.alpha_composite(sh_rot, card_rot)
    return combined, combined.size


def render_hero_mockup(
    pdf_path: Path,
    out_path: Path,
    title: str,
    badge_text: str,
    age_text: str,
    bg_image: Path | None,
    theme: str,
) -> None:
    doc = fitz.open(str(pdf_path))
    n = len(doc)
    page_imgs = []
    for i in range(n):
        pix = doc[i].get_pixmap(dpi=210, alpha=False)
        page_imgs.append(Image.frombytes("RGB", [pix.width, pix.height], pix.samples))
    doc.close()

    w, h = 2000, 1500
    canvas_img = make_bright_studio_bg(w, h, bg_image, theme).convert("RGBA")

    cover_im = page_imgs[0]
    # Pick 2 visually distinct inside pages (skip owner page if >= 4 pages)
    if n >= 5:
        left_im = page_imgs[min(2, n - 1)]
        right_im = page_imgs[min(max(3, n // 2), n - 1)]
    elif n >= 3:
        left_im = page_imgs[1]
        right_im = page_imgs[2]
    else:
        left_im = cover_im
        right_im = cover_im

    left_card, (lw, lh) = add_page_shadow_and_rotate(left_im, target_w=540, angle_deg=10.5, shadow_offset=(-12, 24), shadow_blur=22, shadow_alpha=72)
    right_card, (rw, rh) = add_page_shadow_and_rotate(right_im, target_w=540, angle_deg=-10.5, shadow_offset=(14, 24), shadow_blur=22, shadow_alpha=72)
    hero_card, (hw, hh) = add_page_shadow_and_rotate(cover_im, target_w=680, angle_deg=1.2, spine_effect=True, shadow_offset=(16, 30), shadow_blur=28, shadow_alpha=105)

    # Paste fanned left & right spreads behind hero cover
    canvas_img = Image.alpha_composite(canvas_img, place_layer(canvas_img.size, left_card, int(w * 0.24 - lw / 2), int(h * 0.54 - lh / 2)))
    canvas_img = Image.alpha_composite(canvas_img, place_layer(canvas_img.size, right_card, int(w * 0.76 - rw / 2), int(h * 0.54 - rh / 2)))
    canvas_img = Image.alpha_composite(canvas_img, place_layer(canvas_img.size, hero_card, int(w * 0.50 - hw / 2), int(h * 0.53 - hh / 2)))

    # Crisp corner marketing pills (high contrast, clean vector UI)
    draw = ImageDraw.Draw(canvas_img)
    f_badge = load_ui_font("Fredoka-Bold.ttf", 34)
    f_sub = load_ui_font("Nunito-Bold.ttf", 28)

    # Top-left pages badge
    pill_l = badge_text.strip()
    bbox_l = draw.textbbox((0, 0), pill_l, font=f_badge)
    pw_l = (bbox_l[2] - bbox_l[0]) + 56
    draw.rounded_rectangle([64, 52, 64 + pw_l, 122], radius=35, fill=(15, 23, 42, 235))
    draw.text((64 + pw_l / 2, 87), pill_l, font=f_badge, fill=(255, 255, 255, 255), anchor="mm")

    # Top-right age & format badge
    pill_r = age_text.strip()
    bbox_r = draw.textbbox((0, 0), pill_r, font=f_badge)
    pw_r = (bbox_r[2] - bbox_r[0]) + 56
    draw.rounded_rectangle([w - 64 - pw_r, 52, w - 64, 122], radius=35, fill=(249, 115, 22, 245))
    draw.text((w - 64 - pw_r / 2, 87), pill_r, font=f_badge, fill=(255, 255, 255, 255), anchor="mm")

    # Subtle bottom ribbon label
    if title:
        bbox_t = draw.textbbox((0, 0), title, font=f_sub)
        tw = (bbox_t[2] - bbox_t[0]) + 72
        tx0 = (w - tw) // 2
        draw.rounded_rectangle([tx0, h - 98, tx0 + tw, h - 38], radius=30, fill=(255, 255, 255, 242), outline=(203, 213, 225, 255), width=2)
        draw.text((w / 2, h - 68), title, font=f_sub, fill=(30, 41, 59, 255), anchor="mm")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas_img.convert("RGB").save(out_path, "PNG")
    print(f"[ok] Commercial hero mockup written: {out_path}")


def place_layer(canvas_size: tuple[int, int], layer: Image.Image, x: int, y: int) -> Image.Image:
    blank = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    blank.paste(layer, (x, y), layer)
    return blank


def render_inside_preview(pdf_path: Path, out_path: Path, header_text: str, bg_image: Path | None, theme: str) -> None:
    doc = fitz.open(str(pdf_path))
    n = len(doc)
    # Pick up to 6 diverse inside pages (skip cover index 0 if n > 6)
    start = 1 if n > 6 else 0
    if n - start <= 6:
        indices = list(range(start, n))
    else:
        step = (n - 1 - start) / 5.0
        indices = [start + int(round(i * step)) for i in range(6)]

    w, h = 2000, 1500
    canvas_img = make_bright_studio_bg(w, h, bg_image, theme).convert("RGBA")
    draw = ImageDraw.Draw(canvas_img)

    f_hdr = load_ui_font("Fredoka-Bold.ttf", 44)
    bbox = draw.textbbox((0, 0), header_text, font=f_hdr)
    hw = bbox[2] - bbox[0]
    draw.text(((w - hw) // 2, 46), header_text, font=f_hdr, fill=(30, 41, 59, 255))

    cols, rows = 3, 2
    area_top = 128
    pad_x, pad_y = 70, 36
    cell_w = (w - pad_x * (cols + 1)) // cols
    cell_h = (h - area_top - pad_y * (rows + 1)) // rows

    for idx, pno in enumerate(indices):
        pix = doc[pno].get_pixmap(dpi=160, alpha=False)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        # Fit target width so height <= cell_h
        max_tw = min(cell_w - 40, int((cell_h - 40) * (im.width / max(1, im.height))))
        card, (cw, ch) = add_page_shadow_and_rotate(im, target_w=max_tw, angle_deg=0.0, shadow_offset=(8, 14), shadow_blur=14, shadow_alpha=75)
        r, c_i = divmod(idx, cols)
        cx = pad_x + c_i * (cell_w + pad_x) + (cell_w - cw) // 2
        cy = area_top + pad_y + r * (cell_h + pad_y) + (cell_h - ch) // 2
        canvas_img = Image.alpha_composite(canvas_img, place_layer(canvas_img.size, card, cx, cy))

    doc.close()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas_img.convert("RGB").save(out_path, "PNG")
    print(f"[ok] Inside 6-page showcase written: {out_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 3D fanned digital product mockup + inside pages preview.")
    parser.add_argument("pdf", help="Path to finished book .pdf")
    parser.add_argument("--out-dir", default="output", help="Output directory")
    parser.add_argument("--title", default="Buku Aktivitas Anak PAUD", help="Short clean display title for bottom pill")
    parser.add_argument("--badge", default="20+ HALAMAN • PDF SIAP CETAK", help="Top-left highlight badge")
    parser.add_argument("--age", default="USIA 3–5 TAHUN", help="Top-right age/level badge")
    parser.add_argument("--inside-header", default="Intip Isi Halaman Buku", help="Header for 6-page sneak peek")
    parser.add_argument("--bg-image", default=None, help="Optional bright tabletop background image")
    parser.add_argument("--theme", choices=["warm", "sage", "sky", "lavender"], default="warm")
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    slug = pdf_path.stem
    out_dir = Path(args.out_dir)
    bg_p = Path(args.bg_image) if args.bg_image else None

    render_hero_mockup(pdf_path, out_dir / f"{slug}_thumbnail_mockup.png", args.title, args.badge, args.age, bg_p, args.theme)
    render_inside_preview(pdf_path, out_dir / f"{slug}_inside_preview.png", args.inside_header, bg_p, args.theme)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
