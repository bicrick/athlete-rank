#!/usr/bin/env python3
"""Rasterize public/og-share.png (1200×630) with embedded Newsreader + IBM Plex."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(__file__).resolve().parent / "fonts"
OUT = ROOT / "public" / "og-share.png"

W, H = 1200, 630
PAPER = (243, 244, 241)
INK = (28, 36, 32)
INK_SOFT = (90, 100, 94)
ACCENT = (36, 92, 69)
PANEL = (252, 252, 250)
RULE = (207, 213, 207)


def load(path: Path, size: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(path), size)
    # Fail loudly if we somehow fell back
    assert "Newsreader" in f.getname()[0] or "IBM" in f.getname()[0], f.getname()
    return f


def measure(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.ImageFont):
    b = draw.textbbox((0, 0), text, font=fnt)
    return b[2] - b[0], b[3] - b[1]


def main() -> None:
    rankings = json.loads((ROOT / "public" / "data" / "rankings.json").read_text())
    thr = rankings.get("fieldDominanceThreshold", 1.5)
    athletes = sorted(rankings["athletes"], key=lambda a: -a["total_norm"])[:8]

    title_font = load(FONTS / "Newsreader-DisplaySemiBold.ttf", 50)
    dek_font = load(FONTS / "Newsreader-DisplayRegular.ttf", 25)
    label_font = load(FONTS / "IBMPlexSans-Medium.ttf", 17)
    name_font = load(FONTS / "IBMPlexSans-Medium.ttf", 21)
    rank_font = load(FONTS / "IBMPlexMono-Medium.ttf", 19)
    score_font = load(FONTS / "IBMPlexMono-Medium.ttf", 19)

    print("title font:", title_font.getname())
    print("dek font:", dek_font.getname())

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    for i in range(90):
        y = int(H * i / 90)
        t = i / 90
        r = int(243 - 10 * (1 - t))
        g = int(244 - 5 * (1 - t))
        b = int(241 - 8 * (1 - t))
        draw.rectangle([0, y, W, y + H // 90 + 1], fill=(r, g, b))

    draw.rectangle([40, 40, 46, H - 40], fill=ACCENT)

    draw.multiline_text(
        (72, 38),
        "The Most Dominant Athletes\nof All Time, by the Numbers",
        font=title_font,
        fill=INK,
        spacing=4,
    )
    draw.text(
        (72, 160),
        "How far above the field — not just ahead of second place.",
        font=dek_font,
        fill=INK_SOFT,
    )

    # Panel: leave outer margin; generous inner padding
    panel_l, panel_t, panel_r, panel_b = 64, 210, W - 64, H - 36
    draw.rectangle([panel_l, panel_t, panel_r, panel_b], fill=PANEL, outline=RULE, width=2)

    pad_x, pad_y = 32, 26
    inner_l = panel_l + pad_x
    inner_r = panel_r - pad_x
    inner_t = panel_t + pad_y
    inner_b = panel_b - pad_y

    caption = f"Field dominance · normalized · threshold {thr:g}"
    draw.text((inner_l, inner_t), caption, font=label_font, fill=INK_SOFT)
    _, cap_h = measure(draw, caption, label_font)

    n_rows = 7
    rows = athletes[:n_rows]

    # Fixed columns: rank | name | bar | score
    rank_w = 34
    name_w = max(measure(draw, a["name"], name_font)[0] for a in rows)
    score_w = max(measure(draw, f"{a['total_norm']:.1f}", score_font)[0] for a in rows)
    score_margin = 8  # breathing room from panel inner right
    gap_name_bar = 22
    gap_bar_score = 16

    name_x = inner_l + rank_w
    bar_left = name_x + name_w + gap_name_bar
    score_right = inner_r - score_margin
    bar_right = score_right - score_w - gap_bar_score
    assert bar_right - bar_left >= 160, (bar_left, bar_right)

    row_top = inner_t + cap_h + 20
    avail = inner_b - row_top
    row_h = avail / n_rows
    bar_h = 15
    max_score = rows[0]["total_norm"]

    for i, a in enumerate(rows):
        y_mid = row_top + row_h * (i + 0.5)

        rank = str(i + 1)
        _, rh = measure(draw, rank, rank_font)
        draw.text((inner_l, y_mid - rh / 2 - 1), rank, font=rank_font, fill=INK_SOFT)

        _, nh = measure(draw, a["name"], name_font)
        draw.text((name_x, y_mid - nh / 2 - 1), a["name"], font=name_font, fill=INK)

        bw = max(10, int((bar_right - bar_left) * (a["total_norm"] / max_score)))
        by0 = int(y_mid - bar_h / 2)
        # Clamp bar end so it never enters score column
        bar_end = min(bar_left + bw, bar_right)
        draw.rectangle([bar_left, by0, bar_end, by0 + bar_h], fill=ACCENT)

        score = f"{a['total_norm']:.1f}"
        sw, sh = measure(draw, score, score_font)
        sx = score_right - sw
        assert sx >= bar_right + gap_bar_score - 1
        assert sx + sw <= panel_r - pad_x + 0.5
        draw.text((sx, y_mid - sh / 2 - 1), score, font=score_font, fill=ACCENT)

        # Vertical bounds check
        assert by0 + bar_h <= panel_b - 8
        assert y_mid + max(nh, sh, rh) / 2 <= panel_b - 6

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes) rows={n_rows}")
    print(
        f"geometry bar=[{bar_left},{bar_right}] score_right={score_right} "
        f"panel=[{panel_l},{panel_t},{panel_r},{panel_b}]"
    )


if __name__ == "__main__":
    main()
