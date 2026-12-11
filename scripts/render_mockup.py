#!/usr/bin/env python3
"""
Commercial Digital Product Mockup Renderer for KidsBook Maker:
Renders real PDF pages via PyMuPDF and composites 3 storefront thumbnails:
  1. 01_<slug>_cover.png (Full Sharp Front Cover for Storefront Display)
  2. 02_<slug>_thumbnail_mockup.png (Hero 3D Cover + Fanned Inside Spreads + Realistic Shadows + Badges)
  3. 03_<slug>_inside_preview.png (3x2 Clean 'What's Inside' Page Showcase for Marketplace Listings)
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
        # Realistic 3D hardcover book thickness: left curved spine + cream layered page edges right/bottom + sheen
        spine = Image.new("RGBA", (26, th), (0, 0, 0, 0))
        sd = ImageDraw.Draw(spine)
        for x in range(26):
            if x < 7:
                sd.line([(x, 0), (x, th)], fill=(15, 23, 42, int(68 * (1 - x / 7))))
            elif 8 <= x <= 14:
                sd.line([(x, 0), (x, th)], fill=(255, 255, 255, 115))
            elif 15 <= x <= 22:
                sd.line([(x, 0), (x, th)], fill=(15, 23, 42, 34))
        card = Image.alpha_composite(card, place_layer(card.size, spine, 0, 0))

        # Extrude physical 3D book page block (18px thick right edge + 14px bottom block)
        ext_r, ext_b = 20, 14
        book3d = Image.new("RGBA", (target_w + ext_r, th + ext_b), (0, 0, 0, 0))
        bd = ImageDraw.Draw(book3d)
        # Right paper block face with subtle page layers
        bd.polygon([(target_w - 1, 8), (target_w + ext_r - 1, 16), (target_w + ext_r - 1, th + ext_b - 1), (target_w - 1, th)], fill=(244, 240, 232, 255), outline=(148, 163, 184, 255))
        for px in range(4, ext_r - 3, 4):
            bd.line([(target_w + px, 10 + int(px * 0.35)), (target_w + px, th + int(px * 0.5))], fill=(203, 213, 225, 210), width=1)
        # Bottom paper block face
        bd.polygon([(6, th - 1), (target_w - 1, th - 1), (target_w + ext_r - 1, th + ext_b - 1), (18, th + ext_b - 1)], fill=(226, 220, 210, 255), outline=(148, 163, 184, 255))
        book3d.paste(card, (0, 0), card)
        card = book3d
        target_w, th = card.size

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
    lang: str = "id",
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
    if n >= 5:
        left_im = page_imgs[min(2, n - 1)]
        right_im = page_imgs[min(max(3, n // 2), n - 1)]
    elif n >= 3:
        left_im = page_imgs[1]
        right_im = page_imgs[2]
    else:
        left_im = cover_im
        right_im = cover_im

    is_land = cover_im.width > cover_im.height
    side_w = 600 if is_land else 510
    hero_w = 780 if is_land else 650

    left_card, (lw, lh) = add_page_shadow_and_rotate(left_im, target_w=side_w, angle_deg=9.5, shadow_offset=(-12, 24), shadow_blur=22, shadow_alpha=72)
    right_card, (rw, rh) = add_page_shadow_and_rotate(right_im, target_w=side_w, angle_deg=-9.5, shadow_offset=(14, 24), shadow_blur=22, shadow_alpha=72)
    hero_card, (hw, hh) = add_page_shadow_and_rotate(cover_im, target_w=hero_w, angle_deg=1.0, spine_effect=True, shadow_offset=(20, 32), shadow_blur=28, shadow_alpha=115)

    hero_y = int(h * 0.49 - hh / 2)
    hero_bot = hero_y + hh - 45

    # Grounded studio desk horizon + realistic book standing contact shadow directly under base
    if not bg_image:
        tbl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        td = ImageDraw.Draw(tbl)
        desk_top = max(int(h * 0.62), hero_bot - 95)
        td.rectangle([0, desk_top, w, h], fill=(238, 228, 214, 170))
        td.line([(0, desk_top), (w, desk_top)], fill=(214, 199, 180, 215), width=3)
        sh_rx = int(hero_w * 0.56)
        td.ellipse([w // 2 - sh_rx, hero_bot - 14, w // 2 + sh_rx, hero_bot + 44], fill=(15, 23, 42, 68))
        tbl = tbl.filter(ImageFilter.GaussianBlur(14))
        canvas_img = Image.alpha_composite(canvas_img, tbl)

    canvas_img = Image.alpha_composite(canvas_img, place_layer(canvas_img.size, left_card, int(w * 0.23 - lw / 2), int(h * 0.50 - lh / 2)))
    canvas_img = Image.alpha_composite(canvas_img, place_layer(canvas_img.size, right_card, int(w * 0.77 - rw / 2), int(h * 0.50 - rh / 2)))
    canvas_img = Image.alpha_composite(canvas_img, place_layer(canvas_img.size, hero_card, int(w * 0.50 - hw / 2), hero_y))

    draw = ImageDraw.Draw(canvas_img)
    f_badge = load_ui_font("Fredoka-Bold.ttf", 33)
    f_sub = load_ui_font("Nunito-Bold.ttf", 27)
    f_notice = load_ui_font("Fredoka-Bold.ttf", 26)

    # Top-left pages badge
    pill_l = badge_text.strip()
    bbox_l = draw.textbbox((0, 0), pill_l, font=f_badge)
    pw_l = (bbox_l[2] - bbox_l[0]) + 56
    draw.rounded_rectangle([64, 48, 64 + pw_l, 118], radius=35, fill=(15, 23, 42, 238))
    draw.text((64 + pw_l / 2, 83), pill_l, font=f_badge, fill=(255, 255, 255, 255), anchor="mm")

    # Top-right age & format badge
    pill_r = age_text.strip()
    bbox_r = draw.textbbox((0, 0), pill_r, font=f_badge)
    pw_r = (bbox_r[2] - bbox_r[0]) + 56
    draw.rounded_rectangle([w - 64 - pw_r, 48, w - 64, 118], radius=35, fill=(249, 115, 22, 245))
    draw.text((w - 64 - pw_r / 2, 83), pill_r, font=f_badge, fill=(255, 255, 255, 255), anchor="mm")

    # Mandatory Clear Digital Printable Notice Banner (NOT a physical book)
    notice_txt = (
        "DIGITAL PRINTABLE PRODUCT (PDF FILE)  •  PRINT AT HOME, NOT A PHYSICAL BOOK"
        if str(lang).lower() == "en"
        else "PRODUK DIGITAL PRINTABLE (FILE PDF)  •  BUKAN BUKU FISIK, SIAP PRINT SENDIRI"
    )
    bbox_n = draw.textbbox((0, 0), notice_txt, font=f_notice)
    nw = (bbox_n[2] - bbox_n[0]) + 76
    nx0 = (w - nw) // 2
    draw.rounded_rectangle([nx0, h - 148, nx0 + nw, h - 92], radius=28, fill=(16, 185, 129, 245))
    draw.text((w / 2, h - 120), notice_txt, font=f_notice, fill=(255, 255, 255, 255), anchor="mm")

    # Subtle bottom title pill
    if title:
        bbox_t = draw.textbbox((0, 0), title, font=f_sub)
        tw = (bbox_t[2] - bbox_t[0]) + 72
        tx0 = (w - tw) // 2
        draw.rounded_rectangle([tx0, h - 78, tx0 + tw, h - 24], radius=27, fill=(255, 255, 255, 245), outline=(203, 213, 225, 255), width=2)
        draw.text((w / 2, h - 51), title, font=f_sub, fill=(30, 41, 59, 255), anchor="mm")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas_img.convert("RGB").save(out_path, "PNG")
    print(f"[ok] Realistic 3D printable mockup written: {out_path}")


def place_layer(canvas_size: tuple[int, int], layer: Image.Image, x: int, y: int) -> Image.Image:
    blank = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    blank.paste(layer, (x, y), layer)
    return blank


def render_front_cover(pdf_path: Path, out_path: Path, dpi: int = 220) -> None:
    """Render clean full-page front cover PNG (01_<slug>_cover.png) for storefront main display."""
    doc = fitz.open(str(pdf_path))
    if len(doc) == 0:
        doc.close()
        raise ValueError(f"PDF has 0 pages: {pdf_path}")
    pix = doc[0].get_pixmap(dpi=dpi, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    print(f"[ok] Front cover storefront PNG written: {out_path}")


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
    parser = argparse.ArgumentParser(description="Render realistic 3D digital printable mockup + inside pages preview.")
    parser.add_argument("pdf", help="Path to finished book .pdf")
    parser.add_argument("--out-dir", default="output", help="Output directory")
    parser.add_argument("--lang", choices=["id", "en"], default="id", help="Localization for default badges & printable notice")
    parser.add_argument("--title", default=None, help="Short clean display title for bottom pill")
    parser.add_argument("--badge", default=None, help="Top-left highlight badge")
    parser.add_argument("--age", default=None, help="Top-right age/level badge")
    parser.add_argument("--inside-header", default=None, help="Header for 6-page sneak peek")
    parser.add_argument("--bg-image", default=None, help="Optional bright tabletop background image")
    parser.add_argument("--theme", choices=["warm", "sage", "sky", "lavender"], default="warm")
    args = parser.parse_args()

    is_en = args.lang == "en"
    title = args.title or ("Preschool Activity Book • A4 Printable" if is_en else "Buku Aktivitas Anak PAUD • Siap Cetak A4")
    badge = args.badge or ("20+ PAGES • PRINTABLE PDF" if is_en else "20+ HALAMAN • PDF SIAP CETAK")
    age = args.age or ("AGES 3–5 YEARS" if is_en else "USIA 3–5 TAHUN")
    inside_hdr = args.inside_header or ("Inside Book Summary Preview" if is_en else "Ringkasan Isi Halaman Buku")

    pdf_path = Path(args.pdf)
    slug = pdf_path.stem
    out_dir = Path(args.out_dir)
    bg_p = Path(args.bg_image) if args.bg_image else None

    render_front_cover(pdf_path, out_dir / f"01_{slug}_cover.png")
    render_hero_mockup(pdf_path, out_dir / f"02_{slug}_thumbnail_mockup.png", title, badge, age, bg_p, args.theme, lang=args.lang)
    render_inside_preview(pdf_path, out_dir / f"03_{slug}_inside_preview.png", inside_hdr, bg_p, args.theme)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
