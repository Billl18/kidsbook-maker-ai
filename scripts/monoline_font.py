"""
Pure-Vector Single-Line (Monoline Centerline) Preschool Tracing Font Engine.
Provides textbook kindergarten A-Z, a-z (single-story 'a' and 'g'), 0-9, and punctuation
with cubic Bezier + straight segment centerlines, sampled into uniform arc-length
circular dots scaled cleanly to any font size (eliminates double-wall outline clutter).
"""

from __future__ import annotations

import math
from typing import Iterable

from reportlab.lib import colors
from reportlab.pdfgen import canvas

# Coordinate system per glyph:
#   baseline y = 0.0, x-height y = 0.48, cap-height y = 0.72, descender y = -0.22
# Each glyph maps to (advance_width_norm, [stroke_ops, ...])
# Stroke op is list of segments: ("M", x, y), ("L", x, y), ("C", x1, y1, x2, y2, x, y)

def _c_arc(cx: float, cy: float, rx: float, ry: float, a0_deg: float, a1_deg: float, steps_per_quad: bool = True) -> list[tuple]:
    """Approximate elliptical arc into crisp cubic Bezier commands from a0 to a1 (math Y-up)."""
    total_rad = math.radians(a1_deg - a0_deg)
    n_seg = max(1, int(math.ceil(abs(total_rad) / (math.pi / 2.0))))
    dt = total_rad / n_seg
    alpha = (4.0 / 3.0) * math.tan(dt / 4.0)
    ops: list[tuple] = []
    a = math.radians(a0_deg)
    x0 = cx + rx * math.cos(a)
    y0 = cy + ry * math.sin(a)
    ops.append(("M", x0, y0))
    for _ in range(n_seg):
        a_next = a + dt
        ca, sa = math.cos(a), math.sin(a)
        cb, sb = math.cos(a_next), math.sin(a_next)
        x1 = cx + rx * (ca - alpha * sa)
        y1 = cy + ry * (sa + alpha * ca)
        x2 = cx + rx * (cb + alpha * sb)
        y2 = cy + ry * (sb - alpha * cb)
        x3 = cx + rx * cb
        y3 = cy + ry * sb
        ops.append(("C", x1, y1, x2, y2, x3, y3))
        a = a_next
    return ops


def _poly(*pts: tuple[float, float]) -> list[tuple]:
    ops: list[tuple] = [("M", pts[0][0], pts[0][1])]
    for x, y in pts[1:]:
        ops.append(("L", x, y))
    return ops


def _line(x0: float, y0: float, x1: float, y1: float) -> list[tuple]:
    return [("M", x0, y0), ("L", x1, y1)]


def _build_glyphs() -> dict[str, tuple[float, list[list[tuple]]]]:
    g: dict[str, tuple[float, list[list[tuple]]]] = {}
    CAP = 0.72
    XH = 0.48
    DESC = -0.20

    # Uppercase A - Z
    g["A"] = (0.58, [_line(0.05, 0.0, 0.29, CAP), _line(0.29, CAP, 0.53, 0.0), _line(0.14, 0.24, 0.44, 0.24)])
    g["B"] = (0.54, [
        _line(0.09, 0.0, 0.09, CAP),
        _line(0.09, CAP, 0.28, CAP) + _c_arc(0.28, 0.54, 0.16, 0.18, 90, -90)[1:] + _line(0.28, 0.36, 0.09, 0.36),
        _line(0.09, 0.36, 0.30, 0.36) + _c_arc(0.30, 0.18, 0.18, 0.18, 90, -90)[1:] + _line(0.30, 0.0, 0.09, 0.0),
    ])
    g["C"] = (0.54, [_c_arc(0.31, 0.36, 0.22, 0.36, 38, 322)])
    g["D"] = (0.56, [_line(0.09, 0.0, 0.09, CAP), _line(0.09, CAP, 0.25, CAP) + _c_arc(0.25, 0.36, 0.24, 0.36, 90, -90)[1:] + _line(0.25, 0.0, 0.09, 0.0)])
    g["E"] = (0.48, [_line(0.09, 0.0, 0.09, CAP), _line(0.09, CAP, 0.42, CAP), _line(0.09, 0.37, 0.36, 0.37), _line(0.09, 0.0, 0.42, 0.0)])
    g["F"] = (0.46, [_line(0.09, 0.0, 0.09, CAP), _line(0.09, CAP, 0.41, CAP), _line(0.09, 0.37, 0.35, 0.37)])
    g["G"] = (0.56, [_c_arc(0.31, 0.36, 0.22, 0.36, 36, 355), _line(0.33, 0.33, 0.52, 0.33), _line(0.52, 0.33, 0.52, 0.02)])
    g["H"] = (0.56, [_line(0.09, 0.0, 0.09, CAP), _line(0.47, 0.0, 0.47, CAP), _line(0.09, 0.37, 0.47, 0.37)])
    g["I"] = (0.28, [_line(0.14, 0.0, 0.14, CAP), _line(0.05, CAP, 0.23, CAP), _line(0.05, 0.0, 0.23, 0.0)])
    g["J"] = (0.44, [_line(0.12, CAP, 0.36, CAP), _line(0.36, CAP, 0.36, 0.20) + _c_arc(0.21, 0.20, 0.15, 0.20, 0, -165)[1:]])
    g["K"] = (0.52, [_line(0.09, 0.0, 0.09, CAP), _line(0.46, CAP, 0.09, 0.31), _line(0.20, 0.41, 0.47, 0.0)])
    g["L"] = (0.46, [_line(0.09, CAP, 0.09, 0.0), _line(0.09, 0.0, 0.41, 0.0)])
    g["M"] = (0.66, [_line(0.08, 0.0, 0.08, CAP), _line(0.08, CAP, 0.33, 0.22), _line(0.33, 0.22, 0.58, CAP), _line(0.58, CAP, 0.58, 0.0)])
    g["N"] = (0.56, [_line(0.09, 0.0, 0.09, CAP), _line(0.09, CAP, 0.47, 0.0), _line(0.47, 0.0, 0.47, CAP)])
    g["O"] = (0.60, [_c_arc(0.30, 0.36, 0.22, 0.36, 90, 450)])
    g["P"] = (0.50, [_line(0.09, 0.0, 0.09, CAP), _line(0.09, CAP, 0.27, CAP) + _c_arc(0.27, 0.53, 0.17, 0.19, 90, -90)[1:] + _line(0.27, 0.34, 0.09, 0.34)])
    g["Q"] = (0.60, [_c_arc(0.30, 0.36, 0.22, 0.36, 90, 450), _line(0.35, 0.18, 0.53, -0.04)])
    g["R"] = (0.52, [_line(0.09, 0.0, 0.09, CAP), _line(0.09, CAP, 0.27, CAP) + _c_arc(0.27, 0.54, 0.17, 0.18, 90, -90)[1:] + _line(0.27, 0.36, 0.09, 0.36), _line(0.27, 0.36, 0.46, 0.0)])
    g["S"] = (0.50, [_c_arc(0.26, 0.54, 0.17, 0.18, 25, 260), _c_arc(0.25, 0.18, 0.19, 0.18, 80, -155)])
    g["T"] = (0.52, [_line(0.04, CAP, 0.48, CAP), _line(0.26, CAP, 0.26, 0.0)])
    g["U"] = (0.56, [_line(0.09, CAP, 0.09, 0.22) + _c_arc(0.28, 0.22, 0.19, 0.22, 180, 360)[1:] + _line(0.47, 0.22, 0.47, CAP)])
    g["V"] = (0.54, [_line(0.06, CAP, 0.27, 0.0), _line(0.27, 0.0, 0.48, CAP)])
    g["W"] = (0.72, [_line(0.06, CAP, 0.19, 0.0), _line(0.19, 0.0, 0.36, 0.48), _line(0.36, 0.48, 0.53, 0.0), _line(0.53, 0.0, 0.66, CAP)])
    g["X"] = (0.52, [_line(0.06, CAP, 0.46, 0.0), _line(0.46, CAP, 0.06, 0.0)])
    g["Y"] = (0.52, [_line(0.06, CAP, 0.26, 0.34), _line(0.46, CAP, 0.26, 0.34), _line(0.26, 0.34, 0.26, 0.0)])
    g["Z"] = (0.50, [_line(0.06, CAP, 0.44, CAP), _line(0.44, CAP, 0.06, 0.0), _line(0.06, 0.0, 0.44, 0.0)])

    # Lowercase a - z (textbook preschool single-story 'a' & 'g')
    g["a"] = (0.48, [_c_arc(0.23, 0.24, 0.16, 0.24, 90, 450), _line(0.39, XH, 0.39, 0.0)])
    g["b"] = (0.48, [_line(0.09, CAP, 0.09, 0.0), _c_arc(0.25, 0.24, 0.16, 0.24, 90, 450)])
    g["c"] = (0.44, [_c_arc(0.25, 0.24, 0.17, 0.24, 38, 322)])
    g["d"] = (0.48, [_line(0.39, CAP, 0.39, 0.0), _c_arc(0.23, 0.24, 0.16, 0.24, 90, 450)])
    g["e"] = (0.46, [_line(0.07, 0.24, 0.39, 0.24) + _c_arc(0.23, 0.24, 0.16, 0.24, 0, 322)[1:]])
    g["f"] = (0.34, [_c_arc(0.27, 0.59, 0.12, 0.13, 35, 180) + _line(0.15, 0.59, 0.15, 0.0)[1:], _line(0.05, XH, 0.29, XH)])
    g["g"] = (0.48, [_c_arc(0.23, 0.24, 0.16, 0.24, 90, 450), _line(0.39, XH, 0.39, -0.05) + _c_arc(0.24, -0.05, 0.15, 0.15, 0, -155)[1:]])
    g["h"] = (0.48, [_line(0.09, CAP, 0.09, 0.0), _c_arc(0.24, 0.32, 0.15, 0.16, 180, 0) + _line(0.39, 0.32, 0.39, 0.0)[1:]])
    g["i"] = (0.24, [_line(0.12, XH, 0.12, 0.0), _line(0.12, 0.62, 0.12, 0.635)])
    g["j"] = (0.26, [_line(0.16, XH, 0.16, -0.06) + _c_arc(0.05, -0.06, 0.11, 0.13, 0, -145)[1:], _line(0.16, 0.62, 0.16, 0.635)])
    g["k"] = (0.44, [_line(0.09, CAP, 0.09, 0.0), _line(0.37, XH, 0.09, 0.21), _line(0.19, 0.30, 0.39, 0.0)])
    g["l"] = (0.24, [_line(0.12, CAP, 0.12, 0.0)])
    g["m"] = (0.68, [
        _line(0.08, XH, 0.08, 0.0),
        _c_arc(0.21, 0.34, 0.13, 0.14, 180, 0) + _line(0.34, 0.34, 0.34, 0.0)[1:],
        _c_arc(0.47, 0.34, 0.13, 0.14, 180, 0) + _line(0.60, 0.34, 0.60, 0.0)[1:],
    ])
    g["n"] = (0.48, [_line(0.09, XH, 0.09, 0.0), _c_arc(0.24, 0.33, 0.15, 0.15, 180, 0) + _line(0.39, 0.33, 0.39, 0.0)[1:]])
    g["o"] = (0.48, [_c_arc(0.24, 0.24, 0.16, 0.24, 90, 450)])
    g["p"] = (0.48, [_line(0.09, XH, 0.09, DESC), _c_arc(0.25, 0.24, 0.16, 0.24, 90, 450)])
    g["q"] = (0.48, [_line(0.39, XH, 0.39, DESC), _c_arc(0.23, 0.24, 0.16, 0.24, 90, 450)])
    g["r"] = (0.36, [_line(0.09, XH, 0.09, 0.0), _c_arc(0.23, 0.34, 0.14, 0.14, 180, 35)])
    g["s"] = (0.40, [_c_arc(0.21, 0.36, 0.13, 0.12, 25, 260), _c_arc(0.20, 0.12, 0.14, 0.12, 80, -155)])
    g["t"] = (0.32, [_line(0.15, CAP, 0.15, 0.12) + _c_arc(0.24, 0.12, 0.09, 0.12, 180, 305)[1:], _line(0.05, XH, 0.27, XH)])
    g["u"] = (0.48, [_line(0.09, XH, 0.09, 0.16) + _c_arc(0.24, 0.16, 0.15, 0.16, 180, 360)[1:], _line(0.39, XH, 0.39, 0.0)])
    g["v"] = (0.44, [_line(0.06, XH, 0.22, 0.0), _line(0.22, 0.0, 0.38, XH)])
    g["w"] = (0.62, [_line(0.06, XH, 0.16, 0.0), _line(0.16, 0.0, 0.31, 0.34), _line(0.31, 0.34, 0.46, 0.0), _line(0.46, 0.0, 0.56, XH)])
    g["x"] = (0.44, [_line(0.06, XH, 0.38, 0.0), _line(0.38, XH, 0.06, 0.0)])
    g["y"] = (0.46, [_line(0.07, XH, 0.23, 0.0), _line(0.39, XH, 0.13, DESC)])
    g["z"] = (0.42, [_line(0.06, XH, 0.36, XH), _line(0.36, XH, 0.06, 0.0), _line(0.06, 0.0, 0.36, 0.0)])

    # Digits 0 - 9
    g["0"] = (0.50, [_c_arc(0.25, 0.36, 0.17, 0.36, 90, 450)])
    g["1"] = (0.40, [_poly((0.10, 0.56), (0.24, CAP), (0.24, 0.0)), _line(0.10, 0.0, 0.36, 0.0)])
    g["2"] = (0.48, [_c_arc(0.24, 0.53, 0.16, 0.19, 175, -20), [("M", 0.39, 0.46), ("C", 0.36, 0.32, 0.14, 0.18, 0.07, 0.0), ("L", 0.42, 0.0)]])
    g["3"] = (0.48, [_c_arc(0.23, 0.55, 0.16, 0.17, 165, -90), _c_arc(0.24, 0.19, 0.17, 0.19, 90, -165)])
    g["4"] = (0.52, [_poly((0.36, 0.0), (0.36, CAP), (0.06, 0.22), (0.46, 0.22))])
    g["5"] = (0.48, [_poly((0.40, CAP), (0.12, CAP), (0.10, 0.39)), _c_arc(0.24, 0.21, 0.18, 0.21, 125, -150)])
    g["6"] = (0.48, [_c_arc(0.25, 0.36, 0.17, 0.36, 45, 270), _c_arc(0.25, 0.21, 0.17, 0.21, 90, 450)])
    g["7"] = (0.46, [_poly((0.06, CAP), (0.40, CAP), (0.16, 0.0))])
    g["8"] = (0.48, [_c_arc(0.24, 0.55, 0.14, 0.17, 90, 450), _c_arc(0.24, 0.19, 0.17, 0.19, 90, 450)])
    g["9"] = (0.48, [_c_arc(0.24, 0.51, 0.17, 0.21, 90, 450), _c_arc(0.25, 0.36, 0.17, 0.36, 0, -145)])

    # Punctuation
    g[" "] = (0.32, [])
    g["-"] = (0.34, [_line(0.08, 0.26, 0.26, 0.26)])
    g["+"] = (0.46, [_line(0.08, 0.30, 0.38, 0.30), _line(0.23, 0.15, 0.23, 0.45)])
    g["="] = (0.46, [_line(0.08, 0.37, 0.38, 0.37), _line(0.08, 0.23, 0.38, 0.23)])
    g["."] = (0.20, [_line(0.10, 0.02, 0.10, 0.035)])
    g[","] = (0.20, [_line(0.11, 0.05, 0.07, -0.05)])
    g["!"] = (0.24, [_line(0.12, CAP, 0.12, 0.20), _line(0.12, 0.02, 0.12, 0.035)])
    g["?"] = (0.44, [_c_arc(0.22, 0.54, 0.15, 0.18, 175, -35), _line(0.22, 0.36, 0.22, 0.20), _line(0.22, 0.02, 0.22, 0.035)])
    return g


MONOLINE_GLYPHS = _build_glyphs()


def measure_monoline_width(text: str, font_size: float) -> float:
    total = 0.0
    for ch in text:
        adv, _ = MONOLINE_GLYPHS.get(ch, (0.45, []))
        total += adv * font_size
    return total


def _sample_stroke_points(ops: list[tuple], scale: float, ox: float, oy: float) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    cur = (0.0, 0.0)
    for op in ops:
        kind = op[0]
        if kind == "M":
            cur = (ox + op[1] * scale, oy + op[2] * scale)
            pts.append(cur)
        elif kind == "L":
            cur = (ox + op[1] * scale, oy + op[2] * scale)
            pts.append(cur)
        elif kind == "C":
            p0 = cur
            p1 = (ox + op[1] * scale, oy + op[2] * scale)
            p2 = (ox + op[3] * scale, oy + op[4] * scale)
            p3 = (ox + op[5] * scale, oy + op[6] * scale)
            steps = 16
            for i in range(1, steps + 1):
                u = i / float(steps)
                m = 1.0 - u
                x = m * m * m * p0[0] + 3 * m * m * u * p1[0] + 3 * m * u * u * p2[0] + u * u * u * p3[0]
                y = m * m * m * p0[1] + 3 * m * m * u * p1[1] + 3 * m * u * u * p2[1] + u * u * u * p3[1]
                pts.append((x, y))
            cur = p3
    return pts


def _emit_uniform_dots(pts: list[tuple[float, float]], spacing: float) -> list[tuple[float, float]]:
    """Resample polyline along exact arc-length so every dot has uniform gap (never clumps at corners)."""
    if not pts:
        return []
    if len(pts) == 1:
        return [pts[0]]
    # Detect tiny single dot marker (e.g. dot over 'i' / 'j')
    total_len = 0.0
    seg_lens = []
    for i in range(1, len(pts)):
        d = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        seg_lens.append(d)
        total_len += d
    if total_len < spacing * 0.45:
        return [pts[0]]

    n_dots = max(2, int(round(total_len / spacing)))
    actual_step = total_len / n_dots
    dots = [pts[0]]
    target = actual_step
    acc = 0.0
    for i, d in enumerate(seg_lens):
        if d <= 1e-6:
            continue
        p0, p1 = pts[i], pts[i + 1]
        while acc + d >= target - 1e-5 and len(dots) <= n_dots:
            frac = (target - acc) / d
            frac = max(0.0, min(1.0, frac))
            dots.append((p0[0] + (p1[0] - p0[0]) * frac, p0[1] + (p1[1] - p0[1]) * frac))
            target += actual_step
        acc += d
    return dots


def draw_monoline_dotted_text(
    c: canvas.Canvas,
    text: str,
    x: float,
    baseline_y: float,
    font_size: float,
    stroke_color: str,
    solid_mode: bool = False,
    dot_radius: float | None = None,
    dot_spacing: float | None = None,
) -> float:
    """Render clean single-line dotted centerline text (or solid rounded monoline) scaled strictly to font_size."""
    c.saveState()
    col = colors.HexColor(stroke_color)
    r = dot_radius if dot_radius is not None else max(0.45, min(1.85, font_size * 0.0185))
    step = dot_spacing if dot_spacing is not None else max(2.1, r * 4.2)

    if solid_mode:
        c.setStrokeColor(col)
        c.setLineWidth(max(1.2, font_size * 0.075))
        c.setLineCap(1)
        c.setLineJoin(1)
    else:
        c.setFillColor(col)

    pen_x = x
    for ch in text:
        adv, strokes = MONOLINE_GLYPHS.get(ch, (0.45, []))
        for stroke in strokes:
            if solid_mode:
                p = c.beginPath()
                for op in stroke:
                    if op[0] == "M":
                        p.moveTo(pen_x + op[1] * font_size, baseline_y + op[2] * font_size)
                    elif op[0] == "L":
                        p.lineTo(pen_x + op[1] * font_size, baseline_y + op[2] * font_size)
                    elif op[0] == "C":
                        p.curveTo(
                            pen_x + op[1] * font_size, baseline_y + op[2] * font_size,
                            pen_x + op[3] * font_size, baseline_y + op[4] * font_size,
                            pen_x + op[5] * font_size, baseline_y + op[6] * font_size,
                        )
                c.drawPath(p, stroke=1, fill=0)
            else:
                pts = _sample_stroke_points(stroke, font_size, pen_x, baseline_y)
                dots = _emit_uniform_dots(pts, step)
                eff_r = r * 1.35 if len(dots) == 1 else r
                for dx, dy in dots:
                    c.circle(dx, dy, eff_r, stroke=0, fill=1)
        pen_x += adv * font_size

    c.restoreState()
    return pen_x - x
