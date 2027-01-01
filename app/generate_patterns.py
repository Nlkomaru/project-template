"""Generate deterministic geometric preview PNGs and a light-theme gallery."""

from __future__ import annotations

import argparse
import html
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Exact project light-only palette
BG_DEFAULT = "#ffffff"
BG_SECONDARY = "#141924"
BG_SECONDARY_HOVER = "#1e2536"
BG_PLATE = "#fafbfc"
BG_WASH = "#f2f4f6"
FG_DEFAULT = "#000000"
FG_SUB = "#646d78"
FG_FAINT = "#b4bac1"
BORDER_RULE = "#eaedf0"
BORDER_UNDERLINE = "#d4d8dd"
ACCENT_DEFAULT = "#dc2626"

WIDTH = 1200
HEIGHT = 900
SCALE = 2
HI_W = WIDTH * SCALE
HI_H = HEIGHT * SCALE

MARGIN_X = 60
PANEL_TOP = 112
PANEL_BOTTOM = 816
PANEL_LEFT = MARGIN_X
PANEL_RIGHT = WIDTH - MARGIN_X
PANEL_RADIUS = 10
CENTER_X = (PANEL_LEFT + PANEL_RIGHT) / 2
CENTER_Y = (PANEL_TOP + PANEL_BOTTOM) / 2

GOLDEN_ANGLE_DEG = 137.507764
GOLDEN_ANGLE_RAD = math.radians(GOLDEN_ANGLE_DEG)
SPIRO_FILENAME = "spirograph_lattice.png"
PHYLLO_FILENAME = "phyllotaxis_constellation.png"
INDEX_FILENAME = "index.html"


def _hex_rgba(value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    s = value.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), alpha)


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    return ImageFont.load_default(size * SCALE)


def _clip_sha(sha: str, limit: int = 24) -> str:
    return sha if len(sha) <= limit else f"{sha[: limit - 3]}..."


def _draw_chrome(
    draw: ImageDraw.ImageDraw,
    *,
    title: str,
    sha: str,
    footer_left: str,
) -> None:
    title_font = _font(26)
    meta_font = _font(12)
    footer_font = _font(11)

    draw.text(
        (MARGIN_X * SCALE, 56 * SCALE),
        title,
        font=title_font,
        fill=_hex_rgba(FG_DEFAULT),
    )

    sha_text = _clip_sha(sha)
    sb = draw.textbbox((0, 0), sha_text, font=meta_font)
    draw.text(
        ((WIDTH - MARGIN_X) * SCALE - (sb[2] - sb[0]), 66 * SCALE),
        sha_text,
        font=meta_font,
        fill=_hex_rgba(FG_SUB),
    )

    # Subtle bottom rule & footer metadata
    rule_y = 836 * SCALE
    draw.line(
        (MARGIN_X * SCALE, rule_y, (WIDTH - MARGIN_X) * SCALE, rule_y),
        fill=_hex_rgba(BORDER_RULE),
        width=SCALE,
    )
    draw.text(
        (MARGIN_X * SCALE, 850 * SCALE),
        footer_left,
        font=footer_font,
        fill=_hex_rgba(FG_SUB),
    )
    footer_right = f"{WIDTH} x {HEIGHT} RGB"
    rb = draw.textbbox((0, 0), footer_right, font=footer_font)
    draw.text(
        ((WIDTH - MARGIN_X) * SCALE - (rb[2] - rb[0]), 850 * SCALE),
        footer_right,
        font=footer_font,
        fill=_hex_rgba(FG_SUB),
    )


def _hypotrochoid(
    major_r: int, minor_r: int, pen_d: float, target_radius: float, steps: int
) -> list[tuple[float, float]]:
    turns = minor_r // math.gcd(major_r, minor_r)
    t = np.linspace(0.0, 2.0 * np.pi * turns, steps, endpoint=True)
    diff = major_r - minor_r
    raw_x = diff * np.cos(t) + pen_d * np.cos((diff / minor_r) * t)
    raw_y = diff * np.sin(t) - pen_d * np.sin((diff / minor_r) * t)
    peak = float(np.max(np.hypot(raw_x, raw_y)))
    scale = (target_radius / peak) * SCALE
    xs = CENTER_X * SCALE + raw_x * scale
    ys = CENTER_Y * SCALE + raw_y * scale
    return list(zip(xs.tolist(), ys.tolist()))


def _epitrochoid(
    major_r: int, minor_r: int, pen_d: float, target_radius: float, steps: int
) -> list[tuple[float, float]]:
    turns = minor_r // math.gcd(major_r, minor_r)
    t = np.linspace(0.0, 2.0 * np.pi * turns, steps, endpoint=True)
    total = major_r + minor_r
    raw_x = total * np.cos(t) - pen_d * np.cos((total / minor_r) * t)
    raw_y = total * np.sin(t) - pen_d * np.sin((total / minor_r) * t)
    peak = float(np.max(np.hypot(raw_x, raw_y)))
    scale = (target_radius / peak) * SCALE
    xs = CENTER_X * SCALE + raw_x * scale
    ys = CENTER_Y * SCALE + raw_y * scale
    return list(zip(xs.tolist(), ys.tolist()))


def _draw_registration_cross(
    draw: ImageDraw.ImageDraw, cx: float, cy: float, arm: float, color: tuple[int, int, int, int]
) -> None:
    x, y, a = cx * SCALE, cy * SCALE, arm * SCALE
    draw.line((x - a, y, x + a, y), fill=color, width=SCALE)
    draw.line((x, y - a, x, y + a), fill=color, width=SCALE)


def render_spirograph_lattice(sha: str) -> Image.Image:
    base = Image.new("RGBA", (HI_W, HI_H), _hex_rgba(BG_DEFAULT))
    draw = ImageDraw.Draw(base)

    _draw_chrome(
        draw,
        title="Spirograph Lattice",
        sha=sha,
        footer_left="H(15, 7, 11.2) + H(12, 5, 7.6) + E(5, 2, 3.6)",
    )

    px1, py1 = PANEL_LEFT * SCALE, PANEL_TOP * SCALE
    px2, py2 = PANEL_RIGHT * SCALE, PANEL_BOTTOM * SCALE
    draw.rounded_rectangle(
        (px1, py1, px2, py2),
        radius=PANEL_RADIUS * SCALE,
        fill=_hex_rgba(BG_PLATE),
        outline=_hex_rgba(BORDER_RULE),
        width=SCALE,
    )

    # Coordinate grid clipped inside the inset plate
    grid_layer = Image.new("RGBA", (HI_W, HI_H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid_layer)
    step = 36
    x = CENTER_X % step
    while x < WIDTH:
        if PANEL_LEFT < x < PANEL_RIGHT:
            gdraw.line((x * SCALE, py1, x * SCALE, py2), fill=_hex_rgba(BORDER_RULE), width=SCALE)
        x += step
    y = CENTER_Y % step
    while y < HEIGHT:
        if PANEL_TOP < y < PANEL_BOTTOM:
            gdraw.line((px1, y * SCALE, px2, y * SCALE), fill=_hex_rgba(BORDER_RULE), width=SCALE)
        y += step

    # Major axes & polar guides
    cx, cy = CENTER_X * SCALE, CENTER_Y * SCALE
    gdraw.line((px1, cy, px2, cy), fill=_hex_rgba(BORDER_UNDERLINE), width=SCALE)
    gdraw.line((cx, py1, cx, py2), fill=_hex_rgba(BORDER_UNDERLINE), width=SCALE)

    for radius in (96, 192, 288):
        r = radius * SCALE
        gdraw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=_hex_rgba(BORDER_RULE, 220), width=SCALE)

    for deg in range(0, 360, 30):
        ang = math.radians(deg)
        x1 = cx + math.cos(ang) * 32 * SCALE
        y1 = cy + math.sin(ang) * 32 * SCALE
        x2 = cx + math.cos(ang) * 304 * SCALE
        y2 = cy + math.sin(ang) * 304 * SCALE
        gdraw.line((x1, y1, x2, y2), fill=_hex_rgba(BORDER_UNDERLINE, 110), width=SCALE)

    # Axis ticks along major axes
    for offset in range(-432, 433, 36):
        if offset == 0:
            continue
        tick = (6 if offset % 108 == 0 else 3) * SCALE
        tx = cx + offset * SCALE
        if px1 + 12 * SCALE < tx < px2 - 12 * SCALE:
            gdraw.line((tx, cy - tick, tx, cy + tick), fill=_hex_rgba(FG_FAINT, 180), width=SCALE)
    for offset in range(-288, 289, 36):
        if offset == 0:
            continue
        tick = (6 if offset % 108 == 0 else 3) * SCALE
        ty = cy + offset * SCALE
        if py1 + 12 * SCALE < ty < py2 - 12 * SCALE:
            gdraw.line((cx - tick, ty, cx + tick, ty), fill=_hex_rgba(FG_FAINT, 180), width=SCALE)

    mask = Image.new("L", (HI_W, HI_H), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (px1, py1, px2, py2),
        radius=PANEL_RADIUS * SCALE,
        fill=255,
    )
    base.alpha_composite(Image.composite(grid_layer, Image.new("RGBA", (HI_W, HI_H), (0, 0, 0, 0)), mask))

    # Multi-harmonic rosettes on an overlay for crisp alpha blending
    overlay = Image.new("RGBA", (HI_W, HI_H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    outer_lace = _hypotrochoid(15, 4, 6.2, 294.0, 2400)
    odraw.line(outer_lace, fill=_hex_rgba(FG_FAINT, 155), width=2)

    inner_weave = _hypotrochoid(12, 5, 7.6, 260.0, 2400)
    odraw.line(inner_weave, fill=_hex_rgba(BG_SECONDARY_HOVER, 105), width=3)

    primary = _hypotrochoid(15, 7, 11.2, 288.0, 3200)
    odraw.line(primary, fill=_hex_rgba(BG_SECONDARY, 235), width=4)

    accent_orbit = _epitrochoid(5, 2, 3.6, 212.0, 2200)
    odraw.line(accent_orbit, fill=_hex_rgba(ACCENT_DEFAULT, 235), width=5)

    # Symmetric anchor dots on the 5 outer peaks of the crimson orbit (cos(2.5*t) == -1)
    for k in range(5):
        ang = 2.0 * math.pi * (2 * k + 1) / 5.0
        total = 7.0
        raw_x = total * math.cos(ang) - 3.6 * math.cos((total / 2.0) * ang)
        raw_y = total * math.sin(ang) - 3.6 * math.sin((total / 2.0) * ang)
        norm_scale = (212.0 / 10.6) * SCALE
        ax = cx + raw_x * norm_scale
        ay = cy + raw_y * norm_scale
        r_outer = 7 * SCALE
        r_inner = 3 * SCALE
        odraw.ellipse(
            (ax - r_outer, ay - r_outer, ax + r_outer, ay + r_outer),
            fill=_hex_rgba(ACCENT_DEFAULT),
            outline=_hex_rgba(BG_PLATE),
            width=2 * SCALE,
        )
        odraw.ellipse(
            (ax - r_inner, ay - r_inner, ax + r_inner, ay + r_inner),
            fill=_hex_rgba(BG_PLATE),
        )

    # Center origin marker
    r_c = 5 * SCALE
    odraw.ellipse(
        (cx - r_c, cy - r_c, cx + r_c, cy + r_c),
        fill=_hex_rgba(BG_SECONDARY),
        outline=_hex_rgba(BG_PLATE),
        width=2 * SCALE,
    )
    r_dot = 2 * SCALE
    odraw.ellipse((cx - r_dot, cy - r_dot, cx + r_dot, cy + r_dot), fill=_hex_rgba(ACCENT_DEFAULT))

    base.alpha_composite(overlay)

    # Subtle registration marks & side legend inside plate
    draw = ImageDraw.Draw(base)
    reg = _hex_rgba(BORDER_UNDERLINE)
    for rx, ry in (
        (PANEL_LEFT + 22, PANEL_TOP + 22),
        (PANEL_RIGHT - 22, PANEL_TOP + 22),
        (PANEL_LEFT + 22, PANEL_BOTTOM - 22),
        (PANEL_RIGHT - 22, PANEL_BOTTOM - 22),
    ):
        _draw_registration_cross(draw, rx, ry, 5, reg)

    note_font = _font(11)
    legend_x = (PANEL_LEFT + 28) * SCALE
    legend_y = (PANEL_BOTTOM - 68) * SCALE
    draw.line((legend_x, legend_y + 7 * SCALE, legend_x + 18 * SCALE, legend_y + 7 * SCALE), fill=_hex_rgba(BG_SECONDARY), width=5)
    draw.text((legend_x + 26 * SCALE, legend_y), "Hypotrochoid  H(15, 7)", font=note_font, fill=_hex_rgba(FG_SUB))
    draw.line((legend_x, legend_y + 27 * SCALE, legend_x + 18 * SCALE, legend_y + 27 * SCALE), fill=_hex_rgba(ACCENT_DEFAULT), width=5)
    draw.text((legend_x + 26 * SCALE, legend_y + 20 * SCALE), "Harmonic Orbit  E(5, 2)", font=note_font, fill=_hex_rgba(FG_SUB))

    axis_label = "r = 1.00  ·  origin (0, 0)"
    ab = draw.textbbox((0, 0), axis_label, font=note_font)
    draw.text(
        ((PANEL_RIGHT - 28) * SCALE - (ab[2] - ab[0]), (PANEL_BOTTOM - 48) * SCALE),
        axis_label,
        font=note_font,
        fill=_hex_rgba(FG_FAINT),
    )

    return base.convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)


def render_phyllotaxis_constellation(sha: str) -> Image.Image:
    base = Image.new("RGBA", (HI_W, HI_H), _hex_rgba(BG_DEFAULT))
    draw = ImageDraw.Draw(base)

    _draw_chrome(
        draw,
        title="Phyllotaxis Constellation",
        sha=sha,
        footer_left=f"Golden Angle  {GOLDEN_ANGLE_DEG:.6f}°  n = 280  k in {{13, 21, 34}}",
    )

    px1, py1 = PANEL_LEFT * SCALE, PANEL_TOP * SCALE
    px2, py2 = PANEL_RIGHT * SCALE, PANEL_BOTTOM * SCALE
    draw.rounded_rectangle(
        (px1, py1, px2, py2),
        radius=PANEL_RADIUS * SCALE,
        fill=_hex_rgba(BG_SECONDARY),
    )

    overlay = Image.new("RGBA", (HI_W, HI_H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    cx, cy = CENTER_X * SCALE, CENTER_Y * SCALE

    # Subtle polar guide rings & axes
    for radius in (100, 200, 296):
        r = radius * SCALE
        odraw.ellipse(
            (cx - r, cy - r, cx + r, cy + r),
            outline=(255, 255, 255, 20),
            width=SCALE,
        )
    odraw.line((px1 + 36 * SCALE, cy, px2 - 36 * SCALE, cy), fill=(255, 255, 255, 12), width=SCALE)
    odraw.line((cx, py1 + 28 * SCALE, cx, py2 - 28 * SCALE), fill=(255, 255, 255, 12), width=SCALE)

    # Golden-angle seed coordinates
    node_count = 280
    max_r = 294.0
    indices = np.arange(node_count, dtype=np.float64)
    radii = max_r * np.sqrt(indices / float(node_count - 1)) * SCALE
    angles = indices * GOLDEN_ANGLE_RAD
    xs = cx + radii * np.cos(angles)
    ys = cy + radii * np.sin(angles)
    points = list(zip(xs.tolist(), ys.tolist()))

    # Nearest-neighbor Fibonacci parastichy arms
    for step, alpha, width in ((34, 24, 2), (13, 38, 2), (21, 56, 3)):
        color = (255, 255, 255, alpha)
        for i in range(node_count - step):
            odraw.line((points[i], points[i + step]), fill=color, width=width)

    # Crimson trace along one primary 21-spiral arm
    for i in range(0, node_count - 21, 21):
        odraw.line((points[i], points[i + 21]), fill=_hex_rgba(ACCENT_DEFAULT, 185), width=4)

    fibonacci_anchors = {1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233}
    for i, (px, py) in enumerate(points):
        progress = i / float(node_count - 1)
        if i in fibonacci_anchors:
            halo_r = (8.5 + 3.0 * progress) * SCALE
            core_r = (4.6 + 1.8 * progress) * SCALE
            odraw.ellipse(
                (px - halo_r, py - halo_r, px + halo_r, py + halo_r),
                fill=_hex_rgba(ACCENT_DEFAULT, 42),
                outline=_hex_rgba(ACCENT_DEFAULT, 165),
                width=2,
            )
            odraw.ellipse(
                (px - core_r, py - core_r, px + core_r, py + core_r),
                fill=_hex_rgba(ACCENT_DEFAULT),
                outline=(255, 255, 255, 235),
                width=2,
            )
        else:
            r = (2.1 + 2.4 * (progress**0.6)) * SCALE
            alpha = int(125 + 110 * progress)
            odraw.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, alpha))

    base.alpha_composite(overlay)

    # Quiet editorial annotations in the dark navy wings
    draw = ImageDraw.Draw(base)
    note_font = _font(11)
    dim_white = (255, 255, 255, 130)
    faint_white = (255, 255, 255, 78)

    left_x = (PANEL_LEFT + 30) * SCALE
    draw.text((left_x, (PANEL_TOP + 30) * SCALE), f"angle = {GOLDEN_ANGLE_DEG:.6f}°", font=note_font, fill=dim_white)
    draw.text((left_x, (PANEL_TOP + 50) * SCALE), "r = c · sqrt(n)", font=note_font, fill=faint_white)

    draw.text((left_x, (PANEL_BOTTOM - 68) * SCALE), "Spiral arms:  k = 13 / 21 / 34", font=note_font, fill=faint_white)
    dot_y = (PANEL_BOTTOM - 40) * SCALE
    draw.ellipse(
        (left_x, dot_y + 1 * SCALE, left_x + 10 * SCALE, dot_y + 11 * SCALE),
        fill=_hex_rgba(ACCENT_DEFAULT),
        outline=(255, 255, 255, 220),
        width=2,
    )
    draw.text((left_x + 18 * SCALE, dot_y - 1 * SCALE), "Fibonacci anchors", font=note_font, fill=dim_white)

    right_text = "F = {1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233}"
    rt = draw.textbbox((0, 0), right_text, font=note_font)
    draw.text(
        ((PANEL_RIGHT - 30) * SCALE - (rt[2] - rt[0]), (PANEL_BOTTOM - 41) * SCALE),
        right_text,
        font=note_font,
        fill=faint_white,
    )
    count_text = "N = 280 SEEDS"
    ct = draw.textbbox((0, 0), count_text, font=note_font)
    draw.text(
        ((PANEL_RIGHT - 30) * SCALE - (ct[2] - ct[0]), (PANEL_TOP + 30) * SCALE),
        count_text,
        font=note_font,
        fill=dim_white,
    )

    return base.convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)


def render_index_html(sha: str) -> str:
    safe_sha = html.escape(sha, quote=True)
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="color-scheme" content="light" />
    <title>Preview Artifacts — {safe_sha}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link
      rel="stylesheet"
      href="https://fonts.googleapis.com/css2?family=Nunito:wght@400..700&display=swap"
    />
    <style>
      :root {{
        color-scheme: light;
        --bg-default: oklch(1 0 0);
        --bg-secondary: oklch(0.2137 0.0231 265.53);
        --bg-secondary-hover: oklch(0.2659 0.0335 266.89);
        --bg-plate: oklch(0.9876 0.0017 247.84);
        --bg-wash: oklch(0.9662 0.0034 247.86);
        --fg-default: oklch(0 0 0);
        --fg-secondary: oklch(1 0 0);
        --fg-sub: oklch(0.531 0.0205 253.45);
        --fg-faint: oklch(0.7863 0.012 252.11);
        --border-rule: oklch(0.9447 0.0052 247.88);
        --border-underline: oklch(0.8806 0.0081 253.86);
        --accent-default: oklch(0.5771 0.2152 27.33);
        --ease-sweep: cubic-bezier(0.22, 0.9, 0.3, 1);
      }}

      * {{
        box-sizing: border-box;
      }}

      html,
      body {{
        margin: 0;
        background: var(--bg-default);
        color: var(--fg-default);
        font-family: "Nunito", ui-sans-serif, system-ui, -apple-system, sans-serif;
        -webkit-font-smoothing: antialiased;
      }}

      main {{
        max-width: 1120px;
        margin: 0 auto;
        padding: 48px 24px 64px;
      }}

      header {{
        display: flex;
        flex-wrap: wrap;
        align-items: baseline;
        justify-content: space-between;
        gap: 12px;
        padding-bottom: 24px;
        border-bottom: 1px solid var(--border-rule);
      }}

      h1 {{
        margin: 0;
        font-size: clamp(26px, 3.8vw, 34px);
        font-weight: 600;
        letter-spacing: -0.02em;
        line-height: 1.15;
      }}

      .commit-ref {{
        margin: 0;
        font-size: 14px;
        color: var(--fg-sub);
        font-variant-numeric: tabular-nums;
      }}

      .lead {{
        margin: 24px 0 40px;
        max-width: 64ch;
        font-size: 15px;
        line-height: 1.7;
        color: var(--fg-sub);
      }}

      .grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
        gap: 36px;
      }}

      .item {{
        display: flex;
        flex-direction: column;
        gap: 14px;
      }}

      .item figure {{
        margin: 0;
        background: var(--bg-default);
        border: 1px solid var(--border-rule);
        border-radius: 20px;
        corner-shape: squircle;
        overflow: hidden;
      }}

      .item img {{
        display: block;
        width: 100%;
        height: auto;
        aspect-ratio: 4 / 3;
      }}

      .item-body {{
        display: flex;
        flex-direction: column;
        gap: 6px;
      }}

      .item h2 {{
        margin: 0;
        font-size: 18px;
        font-weight: 600;
        letter-spacing: -0.01em;
      }}

      .item p {{
        margin: 0;
        font-size: 14px;
        line-height: 1.65;
        color: var(--fg-sub);
      }}

      .sweep-link {{
        position: relative;
        display: inline-block;
        width: fit-content;
        margin-top: 4px;
        color: var(--fg-default);
        text-decoration: none;
        font-size: 14px;
        font-weight: 500;
        padding-bottom: 3px;
        background-image:
          linear-gradient(var(--accent-default), var(--accent-default)),
          linear-gradient(var(--border-underline), var(--border-underline));
        background-size: 0% 2px, 100% 1px;
        background-position: 0 100%, 0 100%;
        background-repeat: no-repeat;
        transition:
          background-size 0.34s var(--ease-sweep),
          color 0.24s var(--ease-sweep);
      }}

      .sweep-link:hover,
      .sweep-link:focus-visible {{
        color: var(--accent-default);
        background-size: 100% 2px, 100% 1px;
        outline: none;
      }}

      .sweep-link:focus-visible {{
        box-shadow: 0 0 0 3px oklch(0.9705 0.0129 17.38);
        border-radius: 5px;
        corner-shape: squircle;
      }}

      footer {{
        margin-top: 56px;
        padding-top: 20px;
        border-top: 1px solid var(--border-rule);
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        gap: 12px;
        font-size: 13px;
        color: var(--fg-sub);
      }}

      @media (prefers-reduced-motion: reduce) {{
        .sweep-link {{
          transition: none;
        }}
      }}
    </style>
  </head>
  <body>
    <main>
      <header>
        <h1>Preview Artifacts</h1>
        <p class="commit-ref">Commit {safe_sha}</p>
      </header>

      <p class="lead">
        Deterministic geometric reference renders generated as a stack-agnostic template placeholder for visual CI previews.
      </p>

      <section class="grid" aria-label="Generated preview images">
        <article class="item">
          <figure>
            <img
              src="{SPIRO_FILENAME}"
              alt="Spirograph Lattice multi-harmonic hypotrochoid and epitrochoid rosette"
              width="{WIDTH}"
              height="{HEIGHT}"
            />
          </figure>
          <div class="item-body">
            <h2>Spirograph Lattice</h2>
            <p>Multi-harmonic hypotrochoids H(15, 7) and H(12, 5) with a crimson E(5, 2) accent orbit.</p>
            <a class="sweep-link" href="{SPIRO_FILENAME}">Open {SPIRO_FILENAME}</a>
          </div>
        </article>

        <article class="item">
          <figure>
            <img
              src="{PHYLLO_FILENAME}"
              alt="Phyllotaxis Constellation golden-angle spiral with Fibonacci anchor nodes"
              width="{WIDTH}"
              height="{HEIGHT}"
            />
          </figure>
          <div class="item-body">
            <h2>Phyllotaxis Constellation</h2>
            <p>Golden-angle ({GOLDEN_ANGLE_DEG:.6f}°) seed lattice with k ∈ {{13, 21, 34}} spiral arms and Fibonacci anchors.</p>
            <a class="sweep-link" href="{PHYLLO_FILENAME}">Open {PHYLLO_FILENAME}</a>
          </div>
        </article>
      </section>

      <footer>
        <span>Commit {safe_sha}</span>
        <a class="sweep-link" href="./{INDEX_FILENAME}">Permalink</a>
      </footer>
    </main>
  </body>
</html>
"""


def generate(out_dir: Path, sha: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    render_spirograph_lattice(sha).save(out_dir / SPIRO_FILENAME, format="PNG")
    render_phyllotaxis_constellation(sha).save(out_dir / PHYLLO_FILENAME, format="PNG")
    (out_dir / INDEX_FILENAME).write_text(render_index_html(sha), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("preview-artifacts"))
    parser.add_argument("--sha", default="local")
    args = parser.parse_args()
    generate(args.out_dir, args.sha)


if __name__ == "__main__":
    main()
