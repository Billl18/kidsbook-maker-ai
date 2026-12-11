#!/usr/bin/env python3
"""
Universal Preschool E-Book PDF Builder (300 DPI Vector + High-Res Cutouts):
Supports all 7 book modes (A4 Portrait & Landscape, ID & EN):
  focus_writing | focus_reading | focus_math | focus_coloring | themed_bundle | storybook | comic_storybook
Includes fontTools->ReportLab vector dotted tracing, solvable mazes, comic speech bubbles,
exact-count math/matching validators, 5 visual presets, and PyMuPDF QA contact sheets.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import fitz  # PyMuPDF
from PIL import Image
from fontTools.ttLib import TTFont
from monoline_font import draw_monoline_dotted_text, measure_monoline_width
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLTTFont
from reportlab.pdfgen import canvas

FONTS_DIR = ROOT / "fonts"

PRESETS = {
    "sunny_pastel": {
        "page_bg": "#FFFDF7",
        "accent": "#F97316",
        "accent2": "#0EA5E9",
        "card_bg": "#FFF7ED",
        "card_border": "#FDBA74",
        "title": "#1E293B",
        "body": "#334155",
        "trace_stroke": "#64748B",
        "guide_line": "#94A3B8",
        "cover_bg": "#FEF3C7",
    },
    "botanical_sage": {
        "page_bg": "#FAFDF9",
        "accent": "#10B981",
        "accent2": "#F59E0B",
        "card_bg": "#ECFDF5",
        "card_border": "#6EE7B7",
        "title": "#1E293B",
        "body": "#334155",
        "trace_stroke": "#64748B",
        "guide_line": "#94A3B8",
        "cover_bg": "#D1FAE5",
    },
    "ocean_playful": {
        "page_bg": "#F8FCFF",
        "accent": "#0284C7",
        "accent2": "#FB7185",
        "card_bg": "#E0F2FE",
        "card_border": "#7DD3FC",
        "title": "#0F172A",
        "body": "#334155",
        "trace_stroke": "#64748B",
        "guide_line": "#94A3B8",
        "cover_bg": "#BAE6FD",
    },
    "berry_storybook": {
        "page_bg": "#FFFBFD",
        "accent": "#EC4899",
        "accent2": "#8B5CF6",
        "card_bg": "#FDF2F8",
        "card_border": "#F9A8D4",
        "title": "#1E1B4B",
        "body": "#374151",
        "trace_stroke": "#64748B",
        "guide_line": "#94A3B8",
        "cover_bg": "#FCE7F3",
    },
    "ink_saver_clean": {
        "page_bg": "#FFFFFF",
        "accent": "#334155",
        "accent2": "#64748B",
        "card_bg": "#F8FAFC",
        "card_border": "#94A3B8",
        "title": "#0F172A",
        "body": "#1E293B",
        "trace_stroke": "#64748B",
        "guide_line": "#94A3B8",
        "cover_bg": "#E0F2FE",
    },
}


def hex_c(h: str) -> colors.Color:
    return colors.HexColor(h)


def register_fonts() -> dict[str, str]:
    mapping = {
        "TitleFont": FONTS_DIR / "Fredoka-Bold.ttf",
        "BodyFont": FONTS_DIR / "Nunito-Regular.ttf",
        "BodyBold": FONTS_DIR / "Nunito-Bold.ttf",
        "HandFont": FONTS_DIR / "PatrickHand-Regular.ttf",
    }
    registered = {}
    for alias, fp in mapping.items():
        if fp.is_file():
            pdfmetrics.registerFont(RLTTFont(alias, str(fp)))
            registered[alias] = str(fp)
    return registered


def draw_fit_image(
    c: canvas.Canvas,
    img_path: str | Path,
    box_x: float,
    box_y: float,
    box_w: float,
    box_h: float,
    align_x: str = "center",
    align_y: str = "center",
) -> tuple[float, float, float, float]:
    """Draw image preserving exact natural aspect ratio inside (box_x, box_y, box_w, box_h) with auto-300DPI cap."""
    p = Path(img_path)
    if not p.is_file():
        raise FileNotFoundError(f"Missing asset image: {p}")
    with Image.open(p) as im:
        im.load()
        iw, ih = im.size
        # Cap oversized assets cleanly to keep PDF light (<6MB) while preserving 300+ DPI print sharpness
        max_dim = 1500
        if max(iw, ih) > max_dim:
            ratio = max_dim / float(max(iw, ih))
            im = im.resize((max(1, int(round(iw * ratio))), max(1, int(round(ih * ratio)))), Image.Resampling.LANCZOS)
            iw, ih = im.size

        has_alpha = im.mode in ("RGBA", "LA") or ("transparency" in im.info)
        buf = io.BytesIO()
        if not has_alpha and p.suffix.lower() in (".jpg", ".jpeg"):
            im.convert("RGB").save(buf, format="JPEG", quality=90, optimize=True)
            buf.seek(0)
            reader = ImageReader(buf)
        elif not has_alpha and im.mode == "RGB" and max(iw, ih) >= 700:
            # High-detail painted storybook scene -> light high-quality JPEG stream
            im.save(buf, format="JPEG", quality=90, optimize=True)
            buf.seek(0)
            reader = ImageReader(buf)
        else:
            reader = ImageReader(im)

    scale = min(box_w / max(1, iw), box_h / max(1, ih))
    dw = iw * scale
    dh = ih * scale

    if align_x == "center":
        dx = box_x + (box_w - dw) / 2.0
    elif align_x == "right":
        dx = box_x + box_w - dw
    else:
        dx = box_x

    if align_y == "center":
        dy = box_y + (box_h - dh) / 2.0
    elif align_y == "top":
        dy = box_y + box_h - dh
    else:
        dy = box_y

    c.drawImage(reader, dx, dy, width=dw, height=dh, mask="auto")
    return dx, dy, dw, dh


def _emit_quad_to_cubic(path, p0, q, p2):
    c1 = (p0[0] + (2.0 / 3.0) * (q[0] - p0[0]), p0[1] + (2.0 / 3.0) * (q[1] - p0[1]))
    c2 = (p2[0] + (2.0 / 3.0) * (q[0] - p2[0]), p2[1] + (2.0 / 3.0) * (q[1] - p2[1]))
    path.curveTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])


class _TT2RLPathPen:
    """Minimal fontTools glyph outline recorder converted cleanly to ReportLab PDF vector path."""

    def __init__(self, rl_path, scale: float, ox: float, oy: float):
        self.p = rl_path
        self.s = scale
        self.ox = ox
        self.oy = oy
        self.cur = (0.0, 0.0)
        self.start = (0.0, 0.0)

    def _pt(self, pt):
        return (self.ox + pt[0] * self.s, self.oy + pt[1] * self.s)

    def moveTo(self, pt):
        x, y = self._pt(pt)
        self.p.moveTo(x, y)
        self.cur = (x, y)
        self.start = (x, y)

    def lineTo(self, pt):
        x, y = self._pt(pt)
        self.p.lineTo(x, y)
        self.cur = (x, y)

    def qCurveTo(self, *points):
        pts = [self._pt(pt) if pt is not None else None for pt in points]
        if not pts:
            return
        if pts[-1] is None:
            # Closed quadratic contour (only off-curve points)
            offs = pts[:-1]
            if not offs:
                return
            first_on = ((offs[-1][0] + offs[0][0]) / 2.0, (offs[-1][1] + offs[0][1]) / 2.0)
            self.p.moveTo(first_on[0], first_on[1])
            self.cur = first_on
            for i, q in enumerate(offs):
                nxt = offs[(i + 1) % len(offs)]
                on = ((q[0] + nxt[0]) / 2.0, (q[1] + nxt[1]) / 2.0)
                _emit_quad_to_cubic(self.p, self.cur, q, on)
                self.cur = on
            self.p.close()
            return

        on_end = pts[-1]
        offs = pts[:-1]
        for i, q in enumerate(offs):
            if i == len(offs) - 1:
                _emit_quad_to_cubic(self.p, self.cur, q, on_end)
                self.cur = on_end
            else:
                nq = offs[i + 1]
                mid = ((q[0] + nq[0]) / 2.0, (q[1] + nq[1]) / 2.0)
                _emit_quad_to_cubic(self.p, self.cur, q, mid)
                self.cur = mid

    def curveTo(self, *points):
        if len(points) == 3:
            p1, p2, p3 = self._pt(points[0]), self._pt(points[1]), self._pt(points[2])
            self.p.curveTo(p1[0], p1[1], p2[0], p2[1], p3[0], p3[1])
            self.cur = p3

    def closePath(self):
        self.p.close()

    def endPath(self):
        pass


def draw_vector_dotted_text(
    c: canvas.Canvas,
    tt_font: TTFont,
    text: str,
    x: float,
    baseline_y: float,
    font_size: float,
    stroke_color: str,
    solid_mode: bool = False,
    dash: tuple[float, float] | None = None,
    line_width: float | None = None,
) -> float:
    """Draw razor-sharp dashed vector glyph outlines (or solid reference text) scaled proportionally to font_size."""
    cmap = tt_font.getBestCmap() or {}
    hmtx = tt_font["hmtx"]
    gset = tt_font.getGlyphSet()
    upem = float(tt_font["head"].unitsPerEm)
    scale = font_size / upem

    eff_lw = float(line_width) if line_width is not None else max(0.36, min(1.85, font_size * 0.016))
    eff_dash = list(dash) if dash is not None else [max(1.2, font_size * 0.050), max(1.1, font_size * 0.046)]

    c.saveState()
    if solid_mode:
        c.setFillColor(hex_c(stroke_color))
        c.setStrokeColor(hex_c(stroke_color))
    else:
        c.setStrokeColor(hex_c(stroke_color))
        c.setLineWidth(eff_lw)
        c.setDash(eff_dash, 0)
        c.setLineCap(1)

    pen_x = x
    for ch in text:
        gname = cmap.get(ord(ch))
        if gname is None or gname not in gset:
            pen_x += font_size * 0.45
            continue
        adv_w, _ = hmtx[gname]
        if ch != " ":
            rl_path = c.beginPath()
            pen = _TT2RLPathPen(rl_path, scale, pen_x, baseline_y)
            gset[gname].draw(pen)
            if solid_mode:
                c.drawPath(rl_path, stroke=0, fill=1, fillMode=1)
            else:
                c.drawPath(rl_path, stroke=1, fill=0)
        pen_x += adv_w * scale

    c.restoreState()
    return pen_x - x


def measure_tt_width(tt_font: TTFont, text: str, font_size: float) -> float:
    cmap = tt_font.getBestCmap() or {}
    hmtx = tt_font["hmtx"]
    scale = font_size / float(tt_font["head"].unitsPerEm)
    w = 0.0
    for ch in text:
        gname = cmap.get(ord(ch))
        w += (hmtx[gname][0] * scale) if gname else (font_size * 0.45)
    return w


def measure_trace_width(tt_font: TTFont, text: str, font_size: float, trace_style: str = "single_line") -> float:
    if trace_style == "single_line":
        return measure_monoline_width(text, font_size)
    return measure_tt_width(tt_font, text, font_size)


def draw_trace_text(
    c: canvas.Canvas,
    tt_font: TTFont,
    text: str,
    x: float,
    baseline_y: float,
    font_size: float,
    color_hex: str,
    *,
    trace_style: str = "single_line",
    solid_mode: bool = False,
) -> float:
    """Unified dispatcher for preschool tracing ('single_line' dotted centerline vs 'outline' thicken)."""
    if trace_style == "single_line":
        return draw_monoline_dotted_text(c, text, x, baseline_y, font_size, color_hex, solid_mode=solid_mode)
    return draw_vector_dotted_text(c, tt_font, text, x, baseline_y, font_size, color_hex, solid_mode=solid_mode)


def draw_page_chrome(c: canvas.Canvas, pw: float, ph: float, preset: dict, title: str, instruction: str, page_num: int, show_chrome: bool = True):
    c.saveState()
    c.setFillColor(hex_c(preset["page_bg"]))
    c.rect(0, 0, pw, ph, stroke=0, fill=1)

    if show_chrome:
        m = 36
        # Soft corner rounded frame
        c.setStrokeColor(hex_c(preset["card_border"]))
        c.setLineWidth(1.5)
        c.roundRect(m, m, pw - 2 * m, ph - 2 * m, 14, stroke=1, fill=0)

        # Header banner
        banner_h = 54
        c.setFillColor(hex_c(preset["card_bg"]))
        c.roundRect(m + 10, ph - m - banner_h - 10, pw - 2 * m - 20, banner_h, 10, stroke=0, fill=1)

        c.setFillColor(hex_c(preset["title"]))
        c.setFont("TitleFont", 20)
        c.drawString(m + 24, ph - m - 36, title)

        if instruction:
            c.setFillColor(hex_c(preset["body"]))
            c.setFont("BodyFont", 11.5)
            c.drawString(m + 24, ph - m - 54, instruction)

        # Footer page badge
        c.setFillColor(hex_c(preset["accent"]))
        c.circle(pw / 2, m - 4, 12, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("TitleFont", 10)
        c.drawCentredString(pw / 2, m - 7.5, str(page_num))
    c.restoreState()


def draw_3line_handwriting_guide(c: canvas.Canvas, x0: float, x1: float, base_y: float, cap_h: float, color_hex: str):
    c.saveState()
    c.setStrokeColor(hex_c(color_hex))
    c.setLineWidth(1.0)
    c.line(x0, base_y, x1, base_y)
    c.line(x0, base_y + cap_h, x1, base_y + cap_h)
    c.setDash([4, 4], 0)
    c.line(x0, base_y + cap_h * 0.52, x1, base_y + cap_h * 0.52)
    c.restoreState()


def wrap_text_lines(text: str, font_name: str, font_size: float, max_w: float) -> list[str]:
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if pdfmetrics.stringWidth(cand, font_name, font_size) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def generate_solvable_maze(cols: int, rows: int, seed: int) -> list[list[dict]]:
    rng = random.Random(seed)
    grid = [[{"N": True, "S": True, "E": True, "W": True, "vis": False} for _ in range(cols)] for _ in range(rows)]
    stack = [(0, 0)]
    grid[0][0]["vis"] = True
    dirs = [("N", 0, -1, "S"), ("S", 0, 1, "N"), ("E", 1, 0, "W"), ("W", -1, 0, "E")]
    while stack:
        cx, cy = stack[-1]
        nbrs = []
        for d, dx, dy, opp in dirs:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < cols and 0 <= ny < rows and not grid[ny][nx]["vis"]:
                nbrs.append((d, nx, ny, opp))
        if not nbrs:
            stack.pop()
            continue
        d, nx, ny, opp = rng.choice(nbrs)
        grid[cy][cx][d] = False
        grid[ny][nx][opp] = False
        grid[ny][nx]["vis"] = True
        stack.append((nx, ny))
    # Open entrance top-left and exit bottom-right
    grid[0][0]["W"] = False
    grid[rows - 1][cols - 1]["E"] = False
    return grid


def render_page(c: canvas.Canvas, pw: float, ph: float, preset: dict, page: dict, page_num: int, assets: dict, tt_trace: TTFont, lang: str):
    ptype = page["type"]
    m = 36

    if ptype == "cover":
        c.saveState()
        c.setFillColor(hex_c(preset["cover_bg"]))
        c.rect(0, 0, pw, ph, stroke=0, fill=1)

        # Decorative top arc & white card frame
        c.setFillColor(hex_c(preset["accent"]))
        c.circle(pw * 0.15, ph * 0.92, 90, stroke=0, fill=1)
        c.setFillColor(hex_c(preset["accent2"]))
        c.circle(pw * 0.88, ph * 0.88, 70, stroke=0, fill=1)

        card_m = 42
        c.setFillColor(colors.white)
        c.setStrokeColor(hex_c(preset["accent"]))
        c.setLineWidth(4)
        c.roundRect(card_m, card_m, pw - 2 * card_m, ph - 2 * card_m, 26, stroke=1, fill=1)

        # Universal top pill inside PDF cover (NO PAUD/TK/age brackets inside book pages!)
        age_txt = page.get("age_badge", "Edisi Belajar & Kreatif" if lang == "id" else "Learn & Create Series")
        if age_txt:
            c.setFillColor(hex_c(preset["accent"]))
            pill_w = max(170, len(age_txt) * 8.2 + 28)
            c.roundRect(pw / 2 - pill_w / 2, ph - 106, pill_w, 32, 16, stroke=0, fill=1)
            c.setFillColor(colors.white)
            c.setFont("TitleFont", 14)
            c.drawCentredString(pw / 2, ph - 95, age_txt)

        # Cover title (auto-wrap)
        title_txt = page.get("title", "Buku Pintar Anak")
        title_lines = wrap_text_lines(title_txt, "TitleFont", 38, pw - 140)
        ty = ph - 160
        c.setFillColor(hex_c(preset["title"]))
        c.setFont("TitleFont", 38)
        for ln in title_lines[:2]:
            c.drawCentredString(pw / 2, ty, ln)
            ty -= 46

        if page.get("subtitle"):
            c.setFillColor(hex_c(preset["body"]))
            c.setFont("BodyBold", 17)
            c.drawCentredString(pw / 2, ty - 4, page["subtitle"])

        # Hero illustration
        hero_key = page.get("hero_asset")
        if hero_key and hero_key in assets:
            draw_fit_image(c, assets[hero_key]["path"], 90, 125, pw - 180, ph - 390)

        # Bottom series footer pill (universal, NO PAUD/TK/Preschool tag inside book)
        footer = page.get("footer", "Seri Aktivitas Belajar Kreatif" if lang == "id" else "Creative Learning Activity Series")
        c.setFillColor(hex_c(preset["card_bg"]))
        c.roundRect(80, 62, pw - 160, 38, 19, stroke=0, fill=1)
        c.setFillColor(hex_c(preset["accent2"]))
        c.setFont("BodyBold", 14)
        c.drawCentredString(pw / 2, 76, footer)
        c.restoreState()
        return

    if ptype == "owner_page":
        draw_page_chrome(c, pw, ph, preset, page.get("title", "Milikku!" if lang == "id" else "This Book Belongs To"), "", page_num)
        c.setFillColor(hex_c(preset["card_bg"]))
        c.setStrokeColor(hex_c(preset["card_border"]))
        c.setLineWidth(2)
        if pw > ph:
            # Landscape balanced 2-column owner card
            box_w = pw * 0.46
            c.roundRect(64, ph * 0.25, box_w, ph * 0.50, 20, stroke=1, fill=1)
            c.setFillColor(hex_c(preset["title"]))
            c.setFont("TitleFont", 24)
            c.drawCentredString(64 + box_w / 2, ph * 0.58, "Nama / Name:" if lang == "id" else "Name:")
            c.setStrokeColor(hex_c(preset["accent"]))
            c.setDash([5, 4], 0)
            c.line(96, ph * 0.43, 64 + box_w - 32, ph * 0.43)
            c.setDash([], 0)
            if page.get("asset") and page["asset"] in assets:
                draw_fit_image(c, assets[page["asset"]]["path"], 64 + box_w + 28, ph * 0.20, pw - (64 + box_w + 92), ph * 0.58)
        else:
            c.roundRect(80, ph * 0.42, pw - 160, 220, 20, stroke=1, fill=1)
            c.setFillColor(hex_c(preset["title"]))
            c.setFont("TitleFont", 24)
            c.drawCentredString(pw / 2, ph * 0.42 + 165, "Nama / Name:" if lang == "id" else "Name:")
            c.setStrokeColor(hex_c(preset["accent"]))
            c.setDash([5, 4], 0)
            c.line(120, ph * 0.42 + 95, pw - 120, ph * 0.42 + 95)
            c.setDash([], 0)
            if page.get("asset") and page["asset"] in assets:
                draw_fit_image(c, assets[page["asset"]]["path"], pw / 2 - 110, 95, 220, 200)
        return

    draw_page_chrome(c, pw, ph, preset, page.get("title", ""), page.get("instruction", ""), page_num)
    content_top = ph - m - 82
    content_bot = m + 36
    content_w = pw - 2 * m - 36
    left_x = m + 18

    if ptype == "tracing_lines":
        items = page.get("lines", ["straight", "wave", "zigzag", "bumps", "arch"])
        row_h = (content_top - content_bot) / max(1, len(items))
        for idx, style in enumerate(items):
            cy = content_top - (idx + 0.5) * row_h
            lx0, lx1 = left_x + 76, left_x + content_w - 64
            # Start dot + optional icon
            if page.get("start_assets") and idx < len(page["start_assets"]):
                ak = page["start_assets"][idx]
                if ak in assets:
                    draw_fit_image(c, assets[ak]["path"], left_x + 4, cy - 26, 56, 52)
            else:
                c.setFillColor(hex_c(preset["accent"]))
                c.circle(left_x + 34, cy, 14, stroke=0, fill=1)

            c.saveState()
            c.setStrokeColor(hex_c(preset["trace_stroke"]))
            c.setLineWidth(3.0)
            c.setDash([6, 6], 0)
            c.setLineCap(1)
            p = c.beginPath()
            p.moveTo(lx0, cy)
            steps = 60
            span = lx1 - lx0
            amp = min(22.0, row_h * 0.25)
            for s in range(1, steps + 1):
                t = s / steps
                px = lx0 + t * span
                if style == "straight":
                    py = cy
                elif style == "wave":
                    py = cy + math.sin(t * math.pi * 6) * amp
                elif style == "zigzag":
                    tri = abs(((t * 6) % 2) - 1) * 2 - 1
                    py = cy + tri * amp
                elif style == "bumps":
                    py = cy + abs(math.sin(t * math.pi * 5)) * amp - amp * 0.4
                else:
                    py = cy + math.cos(t * math.pi * 4) * amp
                p.lineTo(px, py)
            c.drawPath(p, stroke=1, fill=0)
            c.restoreState()

            # Star endpoint
            c.setFillColor(hex_c(preset["accent2"]))
            c.circle(lx1 + 28, cy, 12, stroke=0, fill=1)

    elif ptype in ("tracing_letters", "tracing_numbers", "tracing_words"):
        char_big = page.get("hero_text", "A")
        trace_row_text = page.get("trace_text", char_big)
        sub_word = page.get("word_label", "")
        t_style = page.get("trace_style") or preset.get("_trace_style", "single_line")
        hero_h = 154

        # Top showcase box (extra vertical clearance when word_label sits below descenders g/j/p/q/y)
        c.setFillColor(hex_c(preset["card_bg"]))
        c.setStrokeColor(hex_c(preset["card_border"]))
        c.setLineWidth(1.5)
        c.roundRect(left_x, content_top - hero_h, content_w, hero_h, 14, stroke=1, fill=1)

        if sub_word:
            draw_vector_dotted_text(c, tt_trace, char_big, left_x + 28, content_top - 80, 74, preset["accent"], solid_mode=True)
            c.setFillColor(hex_c(preset["body"]))
            c.setFont("TitleFont", 22)
            c.drawString(left_x + 30, content_top - 138, sub_word)
        else:
            draw_vector_dotted_text(c, tt_trace, char_big, left_x + 28, content_top - 108, 92, preset["accent"], solid_mode=True)

        ak = page.get("asset")
        if ak and ak in assets:
            draw_fit_image(c, assets[ak]["path"], left_x + content_w - 145, content_top - hero_h + 10, 125, hero_h - 20)

        # Tracing practice rows
        rows_area_top = content_top - hero_h - 20
        num_rows = int(page.get("rows", 4))
        row_h = (rows_area_top - content_bot) / max(1, num_rows)
        cap_h = min(64.0, row_h * 0.62)
        fsize = cap_h / 0.72
        item_w = measure_trace_width(tt_trace, trace_row_text, fsize, t_style)
        gap_w = max(24.0, fsize * 0.45)

        for r in range(num_rows):
            base_y = rows_area_top - (r + 0.78) * row_h
            draw_3line_handwriting_guide(c, left_x + 6, left_x + content_w - 6, base_y, cap_h, preset["guide_line"])

            # Repeat tracing word/letter across line
            reps = max(1, int((content_w - 24) // (item_w + gap_w)))
            blank_from = page.get("fade_after_row", 99)
            cx = left_x + 16
            for i in range(reps):
                if r >= blank_from and i > 0:
                    break
                is_solid = (i == 0 and r == 0)
                draw_trace_text(
                    c, tt_trace, trace_row_text, cx, base_y, fsize,
                    preset["title"] if is_solid else preset["trace_stroke"],
                    trace_style=t_style,
                    solid_mode=is_solid,
                )
                cx += item_w + gap_w

    elif ptype == "tracing_grid":
        default_alpha = [f"{chr(65 + i)}{chr(97 + i)}" for i in range(26)]
        items = page.get("items", default_alpha)
        cols = int(page.get("cols", 4))
        t_style = page.get("trace_style") or preset.get("_trace_style", "single_line")
        rows_g = max(1, math.ceil(len(items) / cols))
        cell_w = content_w / cols
        cell_h = (content_top - content_bot) / rows_g
        cap_h = min(cell_h * 0.56, cell_w * 0.42)
        fsize = cap_h / 0.72

        # Outer grid box & inner clean cell borders
        c.saveState()
        c.setStrokeColor(hex_c(preset["card_border"]))
        c.setLineWidth(1.2)
        c.rect(left_x, content_bot, content_w, content_top - content_bot, stroke=1, fill=0)
        for rr in range(1, rows_g):
            gy = content_top - rr * cell_h
            c.line(left_x, gy, left_x + content_w, gy)
        for cc in range(1, cols):
            gx = left_x + cc * cell_w
            c.line(gx, content_bot, gx, content_top)
        c.restoreState()

        for idx, tok in enumerate(items):
            rr, cc = divmod(idx, cols)
            cx0 = left_x + cc * cell_w
            cy0 = content_top - (rr + 1) * cell_h
            tw = measure_trace_width(tt_trace, tok, fsize, t_style)
            tx = cx0 + (cell_w - tw) / 2.0
            ty = cy0 + (cell_h - cap_h) / 2.0 + fsize * 0.09
            draw_trace_text(c, tt_trace, tok, tx, ty, fsize, preset["trace_stroke"], trace_style=t_style, solid_mode=False)

    elif ptype == "coloring":
        label_h = 92 if page.get("word_label") else 10
        ak = page.get("asset")
        if ak and ak in assets:
            draw_fit_image(c, assets[ak]["path"], left_x + 12, content_bot + label_h, content_w - 24, (content_top - content_bot) - label_h - 8)
        lbl = page.get("word_label", "")
        if lbl:
            t_style = page.get("trace_style") or preset.get("_trace_style", "single_line")
            draw_3line_handwriting_guide(c, left_x + 40, left_x + content_w - 40, content_bot + 16, 48, preset["guide_line"])
            lw = measure_trace_width(tt_trace, lbl, 58, t_style)
            draw_trace_text(c, tt_trace, lbl, left_x + (content_w - lw) / 2, content_bot + 16, 58, preset["trace_stroke"], trace_style=t_style, solid_mode=False)

    elif ptype in ("counting", "math_ops"):
        exercises = page.get("exercises", [])
        n_ex = len(exercises)
        row_h = (content_top - content_bot - 12 * max(0, n_ex - 1)) / max(1, n_ex)
        for idx, ex in enumerate(exercises):
            ry = content_top - (idx + 1) * row_h - idx * 12
            c.setFillColor(hex_c(preset["card_bg"]))
            c.setStrokeColor(hex_c(preset["card_border"]))
            c.setLineWidth(1.5)
            c.roundRect(left_x, ry, content_w, row_h, 14, stroke=1, fill=1)

            if ptype == "counting":
                ak = ex["asset"]
                cnt = int(ex["count"])
                # Integrity check
                choices = ex["choices"]
                if cnt not in choices or len(set(choices)) != len(choices):
                    raise ValueError(f"Counting validation failed on page {page_num}: count={cnt}, choices={choices}")
                # Left 68%: exactly cnt items in neat grid
                area_w = content_w * 0.66 - 24
                cols = min(5, max(1, cnt))
                rows_i = math.ceil(cnt / cols)
                cw = area_w / cols
                ch = (row_h - 20) / rows_i
                for i in range(cnt):
                    rr, cc = divmod(i, cols)
                    draw_fit_image(c, assets[ak]["path"], left_x + 16 + cc * cw + 4, ry + row_h - 10 - (rr + 1) * ch + 4, cw - 8, ch - 8)
                # Right 32%: 3 circle choices
                cx0 = left_x + content_w * 0.68
                step = (content_w * 0.30) / max(1, len(choices))
                for j, val in enumerate(choices):
                    bx = cx0 + (j + 0.5) * step
                    by = ry + row_h / 2
                    c.setFillColor(colors.white)
                    c.setStrokeColor(hex_c(preset["accent2"]))
                    c.setLineWidth(2)
                    c.circle(bx, by, 22, stroke=1, fill=1)
                    c.setFillColor(hex_c(preset["title"]))
                    c.setFont("TitleFont", 20)
                    c.drawCentredString(bx, by - 7, str(val))
            else:
                # math_ops: A op B = [ ]
                a_cnt, b_cnt, op = int(ex["a"]), int(ex["b"]), ex.get("op", "+")
                ak = ex["asset"]
                w_grp = content_w * 0.30
                for g_idx, (gx, g_cnt) in enumerate([(left_x + 14, a_cnt), (left_x + 14 + w_grp + 46, b_cnt)]):
                    cols = min(5, max(1, g_cnt))
                    rows_i = math.ceil(g_cnt / cols)
                    cw = w_grp / cols
                    ch = (row_h - 20) / rows_i
                    for i in range(g_cnt):
                        rr, cc = divmod(i, cols)
                        draw_fit_image(c, assets[ak]["path"], gx + cc * cw + 3, ry + row_h - 10 - (rr + 1) * ch + 3, cw - 6, ch - 6)
                c.setFillColor(hex_c(preset["accent"]))
                c.setFont("TitleFont", 34)
                c.drawCentredString(left_x + 14 + w_grp + 23, ry + row_h / 2 - 11, op)
                c.drawCentredString(left_x + 14 + w_grp * 2 + 68, ry + row_h / 2 - 11, "=")
                # Answer box
                bx = left_x + content_w - 86
                by = ry + row_h / 2 - 32
                c.setFillColor(colors.white)
                c.setStrokeColor(hex_c(preset["accent2"]))
                c.setLineWidth(2.5)
                c.roundRect(bx, by, 64, 64, 12, stroke=1, fill=1)

    elif ptype == "matching_lines":
        pairs = page.get("pairs", [])
        n_p = len(pairs)
        rng = random.Random(page.get("seed", page_num * 97))
        left_items = list(pairs)
        right_items = list(pairs)
        if n_p > 1:
            for _ in range(8):
                rng.shuffle(right_items)
                if any(right_items[i]["id"] != left_items[i]["id"] for i in range(n_p)):
                    break

        row_h = (content_top - content_bot) / max(1, n_p)
        box_w = content_w * 0.34
        for idx in range(n_p):
            cy = content_top - (idx + 0.5) * row_h
            bh = min(row_h - 16, 125)
            by = cy - bh / 2
            li = left_items[idx]
            ri = right_items[idx]

            # Left card + anchor dot
            c.setFillColor(hex_c(preset["card_bg"]))
            c.setStrokeColor(hex_c(preset["card_border"]))
            c.setLineWidth(1.5)
            c.roundRect(left_x, by, box_w, bh, 14, stroke=1, fill=1)
            if li.get("asset") and li["asset"] in assets:
                draw_fit_image(c, assets[li["asset"]]["path"], left_x + 10, by + 8, box_w - 20, bh - 16)
            elif li.get("text"):
                c.setFillColor(hex_c(preset["title"]))
                c.setFont("TitleFont", 22)
                c.drawCentredString(left_x + box_w / 2, cy - 8, li["text"])
            c.setFillColor(hex_c(preset["accent"]))
            c.circle(left_x + box_w + 18, cy, 7, stroke=0, fill=1)

            # Right card + anchor dot
            rx = left_x + content_w - box_w
            c.setFillColor(colors.white)
            c.setStrokeColor(hex_c(preset["accent2"]))
            c.setLineWidth(1.5)
            c.roundRect(rx, by, box_w, bh, 14, stroke=1, fill=1)
            if ri.get("right_type") == "shadow" and ri.get("asset") in assets and assets[ri["asset"]].get("shadow_path"):
                draw_fit_image(c, assets[ri["asset"]]["shadow_path"], rx + 10, by + 8, box_w - 20, bh - 16)
            elif ri.get("right_text"):
                c.setFillColor(hex_c(preset["title"]))
                c.setFont("TitleFont", 22)
                c.drawCentredString(rx + box_w / 2, cy - 8, ri["right_text"])
            c.setFillColor(hex_c(preset["accent2"]))
            c.circle(rx - 18, cy, 7, stroke=0, fill=1)

    elif ptype == "reading_phonics":
        cards = page.get("cards", [])
        variant = page.get("variant", "syllable_cards")
        if variant == "syllable_cards":
            cols = 2
            rows_c = max(1, math.ceil(len(cards) / cols))
            cw = (content_w - 18) / cols
            ch = (content_top - content_bot - 16 * (rows_c - 1)) / rows_c
            for idx, card in enumerate(cards):
                rr, cc = divmod(idx, cols)
                cx = left_x + cc * (cw + 18)
                cy = content_top - (rr + 1) * ch - rr * 16
                c.setFillColor(hex_c(preset["card_bg"]))
                c.setStrokeColor(hex_c(preset["card_border"]))
                c.setLineWidth(1.5)
                c.roundRect(cx, cy, cw, ch, 16, stroke=1, fill=1)
                if card.get("asset") in assets:
                    draw_fit_image(c, assets[card["asset"]]["path"], cx + 16, cy + ch * 0.38, cw - 32, ch * 0.54)
                # Syllables colored nicely
                syls = card.get("syllables", [card.get("word", "")])
                word_txt = " - ".join(syls)
                c.setFont("TitleFont", 26)
                c.setFillColor(hex_c(preset["title"]))
                c.drawCentredString(cx + cw / 2, cy + ch * 0.22, word_txt)
                # Dotted trace below (respects trace_style + proportionally scaled thin stroke!)
                plain = "".join(syls)
                t_style = card.get("trace_style") or page.get("trace_style") or preset.get("_trace_style", "single_line")
                pw_t = measure_trace_width(tt_trace, plain, 28, t_style)
                draw_trace_text(c, tt_trace, plain, cx + (cw - pw_t) / 2, cy + 16, 28, preset["trace_stroke"], trace_style=t_style, solid_mode=False)
        else:
            # pick_word: picture + 3 word pills
            n_c = len(cards)
            row_h = (content_top - content_bot - 12 * max(0, n_c - 1)) / max(1, n_c)
            for idx, card in enumerate(cards):
                ry = content_top - (idx + 1) * row_h - idx * 12
                c.setFillColor(hex_c(preset["card_bg"]))
                c.setStrokeColor(hex_c(preset["card_border"]))
                c.roundRect(left_x, ry, content_w, row_h, 14, stroke=1, fill=1)
                if card.get("asset") in assets:
                    draw_fit_image(c, assets[card["asset"]]["path"], left_x + 14, ry + 10, content_w * 0.28, row_h - 20)
                opts = card["options"]
                if card["answer"] not in opts or len(set(opts)) != len(opts):
                    raise ValueError(f"Reading validation failed on page {page_num}: {card}")
                pw_btn = (content_w * 0.64 - 24) / len(opts)
                bx0 = left_x + content_w * 0.33
                for j, opt in enumerate(opts):
                    bx = bx0 + j * (pw_btn + 10)
                    c.setFillColor(colors.white)
                    c.setStrokeColor(hex_c(preset["accent2"]))
                    c.setLineWidth(1.8)
                    c.roundRect(bx, ry + row_h / 2 - 22, pw_btn, 44, 12, stroke=1, fill=1)
                    c.setFillColor(hex_c(preset["title"]))
                    c.setFont("TitleFont", 18)
                    c.drawCentredString(bx + pw_btn / 2, ry + row_h / 2 - 6, opt)

    elif ptype == "pattern_sequence":
        rows = page.get("patterns", [])
        row_h = (content_top - content_bot - 14 * max(0, len(rows) - 1)) / max(1, len(rows))
        for idx, pat in enumerate(rows):
            ry = content_top - (idx + 1) * row_h - idx * 14
            c.setFillColor(hex_c(preset["card_bg"]))
            c.setStrokeColor(hex_c(preset["card_border"]))
            c.roundRect(left_x, ry, content_w, row_h, 14, stroke=1, fill=1)
            seq = pat["sequence"] + [None]  # last is question box
            slot_w = (content_w - 24) / len(seq)
            for j, ak in enumerate(seq):
                sx = left_x + 12 + j * slot_w + 4
                sw = slot_w - 8
                sy = ry + 12
                sh = row_h - 24
                if ak is None:
                    c.setFillColor(colors.white)
                    c.setStrokeColor(hex_c(preset["accent"]))
                    c.setDash([4, 4], 0)
                    c.roundRect(sx, sy, sw, sh, 10, stroke=1, fill=1)
                    c.setDash([], 0)
                    c.setFillColor(hex_c(preset["accent"]))
                    c.setFont("TitleFont", 26)
                    c.drawCentredString(sx + sw / 2, sy + sh / 2 - 9, "?")
                elif ak in assets:
                    draw_fit_image(c, assets[ak]["path"], sx, sy, sw, sh)

    elif ptype == "maze":
        cols = int(page.get("cols", 6))
        rows = int(page.get("rows", 6))
        grid = generate_solvable_maze(cols, rows, seed=page.get("seed", page_num * 31))
        maze_size = min(content_w - 110, content_top - content_bot - 90)
        mx0 = left_x + (content_w - maze_size) / 2
        my0 = content_bot + (content_top - content_bot - maze_size) / 2
        cw = maze_size / cols
        ch = maze_size / rows

        c.saveState()
        c.setStrokeColor(hex_c(preset["accent2"]))
        c.setLineWidth(4.0)
        c.setLineCap(1)
        for r in range(rows):
            for col in range(cols):
                cell = grid[r][col]
                x0 = mx0 + col * cw
                y_top = my0 + (rows - r) * ch
                y_bot = y_top - ch
                if cell["N"]: c.line(x0, y_top, x0 + cw, y_top)
                if cell["S"]: c.line(x0, y_bot, x0 + cw, y_bot)
                if cell["W"]: c.line(x0, y_bot, x0, y_top)
                if cell["E"]: c.line(x0 + cw, y_bot, x0 + cw, y_top)
        c.restoreState()

        if page.get("start_asset") in assets:
            draw_fit_image(c, assets[page["start_asset"]]["path"], max(left_x, mx0 - 68), my0 + maze_size - 68, 62, 62)
        if page.get("goal_asset") in assets:
            draw_fit_image(c, assets[page["goal_asset"]]["path"], min(left_x + content_w - 64, mx0 + maze_size + 6), my0 + 4, 62, 62)

    elif ptype == "story_page":
        ak = page.get("asset")
        story_txt = page.get("text", "")
        fsize = float(page.get("font_size", 18))
        if pw > ph:
            # Landscape side-by-side storybook spread
            art_w = content_w * 0.58
            txt_w = content_w * 0.38
            ch = content_top - content_bot
            if ak and ak in assets:
                c.setFillColor(hex_c(preset["card_bg"]))
                c.setStrokeColor(hex_c(preset["card_border"]))
                c.setLineWidth(2)
                c.roundRect(left_x, content_bot, art_w, ch, 18, stroke=1, fill=1)
                draw_fit_image(c, assets[ak]["path"], left_x + 12, content_bot + 12, art_w - 24, ch - 24)
            tx0 = left_x + art_w + content_w * 0.04
            c.setFillColor(colors.white)
            c.setStrokeColor(hex_c(preset["accent"]))
            c.setLineWidth(2)
            c.roundRect(tx0, content_bot, txt_w, ch, 18, stroke=1, fill=1)
            lines = wrap_text_lines(story_txt, "BodyBold", fsize, txt_w - 40)
            line_gap = fsize * 1.48
            start_y = content_bot + ch / 2 + (len(lines) - 1) * line_gap / 2 - fsize * 0.3
            c.setFillColor(hex_c(preset["title"]))
            c.setFont("BodyBold", fsize)
            for i, ln in enumerate(lines):
                c.drawCentredString(tx0 + txt_w / 2, start_y - i * line_gap, ln)
        else:
            # Portrait top illustration + spacious bottom story card
            art_h = (content_top - content_bot) * 0.65
            txt_h = (content_top - content_bot) * 0.31
            if ak and ak in assets:
                c.setFillColor(hex_c(preset["card_bg"]))
                c.setStrokeColor(hex_c(preset["card_border"]))
                c.setLineWidth(2)
                c.roundRect(left_x, content_top - art_h, content_w, art_h, 18, stroke=1, fill=1)
                draw_fit_image(c, assets[ak]["path"], left_x + 12, content_top - art_h + 12, content_w - 24, art_h - 24)

            c.setFillColor(colors.white)
            c.setStrokeColor(hex_c(preset["accent"]))
            c.setLineWidth(2)
            c.roundRect(left_x, content_bot, content_w, txt_h, 16, stroke=1, fill=1)

            lines = wrap_text_lines(story_txt, "BodyBold", fsize, content_w - 48)
            line_gap = fsize * 1.45
            start_y = content_bot + txt_h / 2 + (len(lines) - 1) * line_gap / 2 - fsize * 0.3
            c.setFillColor(hex_c(preset["title"]))
            c.setFont("BodyBold", fsize)
            for i, ln in enumerate(lines):
                c.drawCentredString(left_x + content_w / 2, start_y - i * line_gap, ln)

    elif ptype == "comic_page":
        # Child-friendly comic story page: short narration banner + 2-4 graphic panels + clean speech bubbles
        cur_top = content_top
        narration = page.get("narration", "").strip()
        if narration:
            n_size = float(page.get("narration_size", 14.5))
            n_lines = wrap_text_lines(narration, "BodyBold", n_size, content_w - 36)[:2]
            nar_h = len(n_lines) * (n_size * 1.35) + 18
            c.setFillColor(hex_c("#FEF9C3"))
            c.setStrokeColor(hex_c("#1E293B"))
            c.setLineWidth(2.2)
            c.roundRect(left_x, cur_top - nar_h, content_w, nar_h, 12, stroke=1, fill=1)
            c.setFillColor(hex_c("#1E293B"))
            c.setFont("BodyBold", n_size)
            ny0 = cur_top - 12 - n_size * 0.85
            for i, ln in enumerate(n_lines):
                c.drawCentredString(left_x + content_w / 2, ny0 - i * n_size * 1.35, ln)
            cur_top -= (nar_h + 12)

        panels = page.get("panels", [])
        np = len(panels)
        if np <= 0:
            return
        if pw > ph:
            cols = min(3, np) if np != 4 else 2
        else:
            cols = 1 if np <= 2 else 2
        rows_c = math.ceil(np / cols)
        gap_x, gap_y = 14.0, 14.0
        pan_w = (content_w - gap_x * (cols - 1)) / cols
        pan_h = (cur_top - content_bot - gap_y * (rows_c - 1)) / rows_c

        for idx, pan in enumerate(panels):
            rr, cc = divmod(idx, cols)
            # Span last panel full width cleanly on odd 3-panel portrait strip
            span_full = (cols == 2 and np == 3 and idx == 2)
            w_this = content_w if span_full else pan_w
            px0 = left_x if span_full else (left_x + cc * (pan_w + gap_x))
            py0 = cur_top - (rr + 1) * pan_h - rr * gap_y

            c.setFillColor(hex_c(preset["card_bg"]))
            c.setStrokeColor(hex_c("#1E293B"))
            c.setLineWidth(2.6)
            c.roundRect(px0, py0, w_this, pan_h, 14, stroke=1, fill=1)

            cap_h = 0.0
            cap_txt = pan.get("caption", "").strip()
            if cap_txt:
                c_size = 12.0
                c_lines = wrap_text_lines(cap_txt, "BodyBold", c_size, w_this - 24)[:2]
                cap_h = len(c_lines) * (c_size * 1.3) + 12

            ak = pan.get("asset")
            if ak and ak in assets:
                draw_fit_image(c, assets[ak]["path"], px0 + 6, py0 + cap_h + 6, w_this - 12, pan_h - cap_h - 12)

            if cap_txt:
                c.setFillColor(colors.white)
                c.setStrokeColor(hex_c("#1E293B"))
                c.setLineWidth(1.6)
                c.roundRect(px0 + 6, py0 + 6, w_this - 12, cap_h - 4, 8, stroke=1, fill=1)
                c.setFillColor(hex_c("#0F172A"))
                c.setFont("BodyBold", c_size)
                cy0 = py0 + cap_h - 12 - c_size * 0.2
                for j, cln in enumerate(c_lines):
                    c.drawCentredString(px0 + w_this / 2, cy0 - j * c_size * 1.3, cln)

            for bub in pan.get("bubbles", []):
                btxt = bub.get("text", "").strip()
                if not btxt:
                    continue
                bf = float(bub.get("font_size", 12.5))
                max_bw = min(w_this * 0.62, 210.0)
                blines = wrap_text_lines(btxt, "BodyBold", bf, max_bw - 24)[:3]
                txt_w_max = max((pdfmetrics.stringWidth(l, "BodyBold", bf) for l in blines), default=40.0)
                bw = max(68.0, min(max_bw, txt_w_max + 26.0))
                bh = len(blines) * (bf * 1.28) + 16.0
                bx_center = px0 + float(bub.get("x", 0.5)) * w_this
                by_center = py0 + cap_h + float(bub.get("y", 0.72)) * (pan_h - cap_h)
                bx0 = max(px0 + 10.0, min(px0 + w_this - bw - 10.0, bx_center - bw / 2))
                by0 = max(py0 + cap_h + 18.0, min(py0 + pan_h - bh - 10.0, by_center - bh / 2))
                tail_dir = bub.get("tail", "bl")

                # Tail geometry pointing cleanly from bubble bottom/top edge
                tip_dx = -16.0 if "l" in tail_dir else (16.0 if "r" in tail_dir else 0.0)
                base_cx = bx0 + (bw * 0.30 if "l" in tail_dir else (bw * 0.70 if "r" in tail_dir else bw * 0.50))
                if tail_dir.startswith("t"):
                    t_pts = [(base_cx - 7, by0 + bh - 2), (base_cx + 7, by0 + bh - 2), (base_cx + tip_dx, by0 + bh + 16)]
                else:
                    t_pts = [(base_cx - 7, by0 + 2), (base_cx + 7, by0 + 2), (base_cx + tip_dx, by0 - 16)]

                # 1. Black comic outline pass (pill + tail)
                c.saveState()
                c.setFillColor(hex_c("#1E293B"))
                c.setStrokeColor(hex_c("#1E293B"))
                c.setLineWidth(3.6)
                c.setLineJoin(1)
                tp = c.beginPath()
                tp.moveTo(*t_pts[0]); tp.lineTo(*t_pts[1]); tp.lineTo(*t_pts[2]); tp.close()
                c.drawPath(tp, stroke=1, fill=1)
                c.roundRect(bx0, by0, bw, bh, min(16.0, bh / 2), stroke=1, fill=1)
                # 2. Clean seamless white fill interior pass on top
                c.setFillColor(colors.white)
                tp2 = c.beginPath()
                tp2.moveTo(*t_pts[0]); tp2.lineTo(*t_pts[1]); tp2.lineTo(*t_pts[2]); tp2.close()
                c.drawPath(tp2, stroke=0, fill=1)
                c.roundRect(bx0 + 0.5, by0 + 0.5, bw - 1.0, bh - 1.0, min(15.5, (bh - 1.0) / 2), stroke=0, fill=1)
                # 3. Bubble text
                c.setFillColor(hex_c("#0F172A"))
                c.setFont("BodyBold", bf)
                ty0 = by0 + bh / 2 + (len(blines) - 1) * (bf * 1.24) / 2 - bf * 0.34
                for j, bln in enumerate(blines):
                    c.drawCentredString(bx0 + bw / 2, ty0 - j * (bf * 1.24), bln)
                c.restoreState()

        # Frame redraw cleanly around each panel
        c.saveState()
        c.setStrokeColor(hex_c("#1E293B"))
        c.setLineWidth(2.6)
        for idx in range(np):
            rr, cc = divmod(idx, cols)
            span_full = (cols == 2 and np == 3 and idx == 2)
            w_this = content_w if span_full else pan_w
            px0 = left_x if span_full else (left_x + cc * (pan_w + gap_x))
            py0 = cur_top - (rr + 1) * pan_h - rr * gap_y
            c.roundRect(px0, py0, w_this, pan_h, 14, stroke=1, fill=0)
        c.restoreState()

    elif ptype == "certificate":
        c.setFillColor(hex_c(preset["card_bg"]))
        c.setStrokeColor(hex_c(preset["accent"]))
        c.setLineWidth(4)
        c.roundRect(left_x + 10, content_bot + 16, content_w - 20, content_top - content_bot - 30, 22, stroke=1, fill=1)
        is_land_cert = pw > ph
        c.setFillColor(hex_c(preset["accent"]))
        c.setFont("TitleFont", 34)
        c.drawCentredString(pw / 2, content_top - (68 if is_land_cert else 90), page.get("headline", "HEBAT! KAMU LUAR BIASA!" if lang == "id" else "AWESOME JOB!"))
        c.setFillColor(hex_c(preset["body"]))
        c.setFont("BodyBold", 18)
        c.drawCentredString(pw / 2, content_top - (104 if is_land_cert else 132), page.get("subline", "Kamu sudah menyelesaikan seluruh buku ini." if lang == "id" else "You completed the entire workbook!"))
        sy = content_top - (168 if is_land_cert else 245)
        star_offsets = (-155, 0, 155) if is_land_cert else (-120, 0, 120)
        for sx_off in star_offsets:
            sx = pw / 2 + sx_off
            c.setFillColor(colors.white)
            c.setStrokeColor(hex_c(preset["accent2"]))
            c.setLineWidth(3)
            p = c.beginPath()
            for k in range(10):
                r_star = 34 if (is_land_cert and k % 2 == 0) else (44 if k % 2 == 0 else (15 if is_land_cert else 19))
                ang = math.radians(90 + k * 36)
                px = sx + r_star * math.cos(ang)
                py = sy + r_star * math.sin(ang)
                if k == 0: p.moveTo(px, py)
                else: p.lineTo(px, py)
            p.close()
            c.drawPath(p, stroke=1, fill=1)
        if page.get("asset") in assets:
            ah = 128 if is_land_cert else 175
            aw = 170 if is_land_cert else 200
            ay = content_bot + 30 if is_land_cert else content_bot + 50
            draw_fit_image(c, assets[page["asset"]]["path"], pw / 2 - aw / 2, ay, aw, ah)


def render_qa_contact_sheets(pdf_path: Path, out_dir: Path, slug: str, is_landscape: bool = False) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    n = len(doc)
    per_sheet = 6
    sheets_out = []
    cols, rows = (2, 3) if is_landscape else (3, 2)
    thumb_w, thumb_h = (620, 440) if is_landscape else (460, 620)
    pad = 24

    for s_idx in range(0, n, per_sheet):
        batch = range(s_idx, min(n, s_idx + per_sheet))
        sheet_img = Image.new("RGB", (cols * thumb_w + (cols + 1) * pad, rows * thumb_h + (rows + 1) * pad), (241, 245, 249))
        for j, pno in enumerate(batch):
            pix = doc[pno].get_pixmap(dpi=120, alpha=False)
            im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            r, c_i = divmod(j, cols)
            ox = pad + c_i * (thumb_w + pad) + (thumb_w - im.width) // 2
            oy = pad + r * (thumb_h + pad) + (thumb_h - im.height) // 2
            sheet_img.paste(im, (ox, oy))
        out_p = out_dir / f"{slug}_qa_sheet_{s_idx // per_sheet + 1}.png"
        sheet_img.save(out_p, "PNG")
        sheets_out.append(out_p)
    doc.close()
    print(f"[ok] Rendered {len(sheets_out)} QA contact sheet(s) covering {n} PDF pages")
    return sheets_out


def build_ebook(config_path: Path) -> Path:
    cfg = json.loads(config_path.read_text(encoding="utf-8-sig"))
    lang = cfg.get("lang", "id")
    paper = str(cfg.get("paper", "A4")).lower()
    orient = str(cfg.get("orientation", "landscape" if "landscape" in paper else "portrait")).lower()
    base_size = A4 if "a4" in paper or lang == "id" else letter
    pagesize = landscape(base_size) if orient == "landscape" else base_size
    pw, ph = pagesize

    slug = cfg.get("slug", "ebook_paud")
    out_dir = Path(cfg.get("out_dir", f"output/{slug}"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_pdf = out_dir / f"{slug}.pdf"

    preset_name = cfg.get("preset", "sunny_pastel")
    preset = dict(PRESETS.get(preset_name, PRESETS["sunny_pastel"]))
    preset["_trace_style"] = cfg.get("trace_style", "single_line")

    manifest_path = Path(cfg["assets_manifest"]) if "assets_manifest" in cfg else None
    assets = json.loads(manifest_path.read_text(encoding="utf-8-sig")) if (manifest_path and manifest_path.is_file()) else {}

    reg = register_fonts()
    tt_trace = TTFont(reg["TitleFont"])
    try:
        from fontTools.ttLib.removeOverlaps import removeOverlaps
        removeOverlaps(tt_trace)
    except Exception:
        pass

    c = canvas.Canvas(str(out_pdf), pagesize=pagesize)
    c.setTitle(cfg.get("title", slug))
    pages = cfg.get("pages", [])
    if not pages:
        raise ValueError("book_config.json has empty 'pages' list.")

    for idx, page in enumerate(pages, start=1):
        render_page(c, pw, ph, preset, page, idx, assets, tt_trace, lang)
        c.showPage()
    c.save()
    # Built-in lossless PDF compression & stream cleanup (eliminates external optimize_pdf.py steps)
    opt_tmp = out_pdf.with_suffix(".opt.pdf")
    doc_opt = fitz.open(str(out_pdf))
    doc_opt.save(str(opt_tmp), garbage=4, deflate=True, clean=True)
    doc_opt.close()
    opt_tmp.replace(out_pdf)
    print(f"[ok] Built Optimized E-Book PDF: {out_pdf} | pages={len(pages)} | preset={preset_name} | size={out_pdf.stat().st_size} bytes")

    qa_dir = Path(cfg.get("qa_dir", out_dir))
    render_qa_contact_sheets(out_pdf, qa_dir, slug, is_landscape=(pw > ph))
    return out_pdf


def main() -> int:
    parser = argparse.ArgumentParser(description="Build preschool workbook/storybook PDF + QA contact sheets.")
    parser.add_argument("config", help="Path to book_config.json")
    args = parser.parse_args()
    build_ebook(Path(args.config))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
