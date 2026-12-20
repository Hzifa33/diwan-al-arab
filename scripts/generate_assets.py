#!/usr/bin/env python3
"""
Generates the complete standalone visual design suite for Diwan Al-Arab (ديوان العرب).
Royal Andalusian Deep-Emerald & Warm Gold Editorial Manuscript Aesthetic.
All cards, badges, and rounded UI elements use supersampled LANCZOS anti-aliasing.
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"

# Palette — Royal Andalusian Deep-Emerald & Antique Gold
BG_DARK = (8, 16, 14, 255)
BG_INNER = (12, 24, 20, 255)
BG_CARD = (16, 31, 26, 246)
BG_CARD_DEEP = (11, 22, 18, 255)
BG_PILL = (22, 43, 36, 255)

GOLD_BRIGHT = (246, 224, 174, 255)
GOLD_MAIN = (214, 176, 106, 255)
GOLD_MUTED = (154, 118, 58, 255)
GOLD_LINE = (168, 132, 70, 105)

EMERALD_ACCENT = (62, 196, 150, 255)
CREAM_TEXT = (247, 243, 234, 255)
MUTED_TEXT = (182, 196, 188, 255)
DIM_TEXT = (130, 148, 140, 255)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS_DIR / name), size)


# Standard 1x canvas fonts (for 1600px wide banners/diagrams)
F_RUQAA_HERO = font("ArefRuqaa-Bold.ttf", 78)
F_AMIRI_WATER = font("Amiri-Regular.ttf", 38)
F_AMIRI_SUB = font("Amiri-Bold.ttf", 30)
F_AR_H1 = font("IBMPlexSansArabic-Bold.ttf", 38)
F_AR_H2 = font("IBMPlexSansArabic-Bold.ttf", 25)
F_AR_H3 = font("IBMPlexSansArabic-SemiBold.ttf", 20)
F_AR_BODY = font("IBMPlexSansArabic-Regular.ttf", 17)
F_AR_SM = font("IBMPlexSansArabic-Medium.ttf", 16)
F_AR_STAT = font("IBMPlexSansArabic-Bold.ttf", 36)

F_EN_H2 = font("Inter.ttf", 24)
F_EN_H3 = font("Inter.ttf", 19)
F_EN_BODY = font("Inter.ttf", 16)
F_MONO = font("JetBrainsMono.ttf", 15)
F_MONO_SM = font("JetBrainsMono.ttf", 13)


def text_width(txt: str, fnt: ImageFont.FreeTypeFont, rtl: bool = False) -> int:
    dummy = Image.new("RGBA", (16, 16))
    d = ImageDraw.Draw(dummy)
    kwargs = {"direction": "rtl"} if rtl else {}
    bbox = d.textbbox((0, 0), txt, font=fnt, **kwargs)
    return bbox[2] - bbox[0]


def draw_diamond(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, fill=GOLD_MAIN, outline=None) -> None:
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    draw.polygon(pts, fill=fill, outline=outline)


def make_manuscript_canvas(w: int, h: int, radius: int = 28, lattice_alpha: int = 18) -> Image.Image:
    """Creates an anti-aliased framed dark-emerald manuscript canvas with subtle geometric lattice & radial glow."""
    panel = Image.new("RGBA", (w, h), BG_DARK)
    pdraw = ImageDraw.Draw(panel)

    # Subtle diagonal Andalusian geometric lattice
    step = 68
    lattice_col = (34, 64, 54, lattice_alpha)
    for x in range(-h, w + h, step):
        pdraw.line([(x, 0), (x + h, h)], fill=lattice_col, width=1)
        pdraw.line([(x, h), (x + h, 0)], fill=lattice_col, width=1)

    # Soft radial emerald-gold center glow
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    cx, cy = w // 2, int(h * 0.34)
    rx, ry = int(w * 0.44), int(h * 0.44)
    gdraw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(32, 84, 66, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    panel = Image.alpha_composite(panel, glow)

    # Supersampled 2x rounded mask + double border for silky corners
    S = 2
    border_hi = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(border_hi)
    bdraw.rounded_rectangle([2, 2, w * S - 3, h * S - 3], radius=radius * S, outline=GOLD_MUTED, width=2 * S)
    bdraw.rounded_rectangle([28, 28, w * S - 29, h * S - 29], radius=(radius - 8) * S, outline=(214, 176, 106, 105), width=S)
    for dx, dy in [(28, 28), (w - 29, 28), (28, h - 29), (w - 29, h - 29)]:
        draw_diamond(bdraw, dx * S, dy * S, 6 * S, fill=GOLD_MAIN)
    border_smooth = border_hi.resize((w, h), Image.Resampling.LANCZOS)

    mask_hi = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(mask_hi).rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=radius * S, fill=255)
    mask = mask_hi.resize((w, h), Image.Resampling.LANCZOS)

    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.paste(panel, (0, 0), mask)
    base = Image.alpha_composite(base, border_smooth)
    return base


def paste_elevated_card(
    canvas: Image.Image,
    x0: int,
    y0: int,
    w: int,
    h: int,
    radius: int = 18,
    fill=BG_CARD,
    outline=(214, 176, 106, 125),
    outline_w: int = 1,
    accent=None,
) -> None:
    """Draws a 2x-supersampled anti-aliased card with optional soft top radial glow & accent bar."""
    S = 2
    cw, ch = w * S, h * S
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    inner = Image.new("RGBA", (cw, ch), fill)
    if accent is not None:
        glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([int(cw * 0.12), -int(ch * 0.55), int(cw * 0.88), int(ch * 0.55)], fill=(accent[0], accent[1], accent[2], 34))
        glow = glow.filter(ImageFilter.GaussianBlur(28 * S))
        inner = Image.alpha_composite(inner, glow)

    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=radius * S, fill=255)
    card.paste(inner, (0, 0), mask)

    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([S, S, cw - 1 - S, ch - 1 - S], radius=radius * S, outline=outline, width=outline_w * S)
    if accent is not None:
        bar_margin = int(cw * 0.18)
        cd.rounded_rectangle([bar_margin, S, cw - bar_margin, S + 3 * S], radius=2 * S, fill=accent)

    smooth = card.resize((w, h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(smooth, (x0, y0))


def draw_fitted_pill(
    canvas: Image.Image,
    cx: int,
    cy: int,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    text_col=GOLD_BRIGHT,
    bg_col=BG_PILL,
    border_col=GOLD_MUTED,
    pad_x: int = 16,
    h: int = 32,
    rtl: bool = False,
) -> tuple[int, int]:
    """Draws an auto-sized anti-aliased capsule centered at (cx, cy). Returns (x0, x1)."""
    tw = text_width(text, fnt, rtl=rtl)
    pw = tw + pad_x * 2
    S = 2
    pill_hi = Image.new("RGBA", (pw * S, h * S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill_hi)
    pd.rounded_rectangle([S, S, pw * S - 1 - S, h * S - 1 - S], radius=(h // 2) * S, fill=bg_col, outline=border_col, width=S)
    pill_smooth = pill_hi.resize((pw, h), Image.Resampling.LANCZOS)
    x0, y0 = cx - pw // 2, cy - h // 2
    canvas.alpha_composite(pill_smooth, (x0, y0))
    draw = ImageDraw.Draw(canvas)
    kwargs = {"direction": "rtl"} if rtl else {}
    draw.text((cx, cy), text, font=fnt, fill=text_col, anchor="mm", **kwargs)
    return (x0, x0 + pw)


def draw_emblem(im: Image.Image, cx: int, cy: int, size: int = 88) -> None:
    """Draws a 2x-supersampled 8-point Rub el Hizb + Open Diwan Codex emblem."""
    S = 2
    box = (size + 16) * S
    em = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    d = ImageDraw.Draw(em)
    mid = box // 2
    half = (size * S) // 2
    d.rounded_rectangle(
        [mid - half, mid - half, mid + half, mid + half],
        radius=22 * S,
        fill=(14, 29, 24, 255),
        outline=GOLD_MAIN,
        width=2 * S,
    )
    r = int(size * S * 0.29)
    sq1 = [(mid - r, mid - r), (mid + r, mid - r), (mid + r, mid + r), (mid - r, mid + r)]
    d.polygon(sq1, outline=GOLD_MAIN, width=2 * S)
    rd = int(r * math.sqrt(2))
    sq2 = [(mid, mid - rd), (mid + rd, mid), (mid, mid + rd), (mid - rd, mid)]
    d.polygon(sq2, outline=GOLD_BRIGHT, width=2 * S)

    bw, bh = int(size * S * 0.165), int(size * S * 0.175)
    d.polygon(
        [(mid - S, mid - bh // 2), (mid - bw, mid - bh // 2 - 2 * S), (mid - bw, mid + bh // 2), (mid - S, mid + bh // 2 + 2 * S)],
        fill=CREAM_TEXT,
    )
    d.polygon(
        [(mid + S, mid - bh // 2), (mid + bw, mid - bh // 2 - 2 * S), (mid + bw, mid + bh // 2), (mid + S, mid + bh // 2 + 2 * S)],
        fill=GOLD_BRIGHT,
    )
    draw_diamond(d, mid, mid - rd - 5 * S, 3 * S, fill=EMERALD_ACCENT)
    smooth = em.resize((box // S, box // S), Image.Resampling.LANCZOS)
    im.alpha_composite(smooth, (cx - (box // (2 * S)), cy - (box // (2 * S))))


def build_hero_banner() -> None:
    w, h = 1600, 550
    im = make_manuscript_canvas(w, h)

    # Clean non-clipping calligraphic watermarks strictly in open upper wings
    wm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wdraw = ImageDraw.Draw(wm)
    water_col = (214, 176, 106, 20)
    wdraw.text((310, 152), "عَلَى قَدْرِ أَهْلِ العَزْمِ تَأْتِي العَزَائِمُ", font=F_AMIRI_WATER, fill=water_col, anchor="mm", direction="rtl")
    wdraw.text((1290, 152), "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", font=F_AMIRI_WATER, fill=water_col, anchor="mm", direction="rtl")
    im = Image.alpha_composite(im, wm)

    # Top corner pills (auto-fitted)
    draw_fitted_pill(im, 198, 64, "موسوعة شعرية مفتوحة المصدر", F_AR_SM, GOLD_BRIGHT, pad_x=22, h=38, rtl=True)
    draw_fitted_pill(im, 1384, 64, "SQLite · Parquet · JSONL · CSV", F_MONO_SM, EMERALD_ACCENT, pad_x=20, h=38)

    # Center Emblem
    draw_emblem(im, 800, 100, size=86)

    draw = ImageDraw.Draw(im)
    draw.text((800, 210), "ديوان العرب", font=F_RUQAA_HERO, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
    draw.text(
        (800, 284),
        "أكبر مكتبة شعر عربي مفتوحة المصدر — بصيغٍ قياسية للمطوّرين والباحثين والذكاء الاصطناعي",
        font=F_AMIRI_SUB,
        fill=CREAM_TEXT,
        anchor="mm",
        direction="rtl",
    )

    # Ornamental divider
    draw.line([(530, 328), (782, 328)], fill=GOLD_LINE, width=1)
    draw_diamond(draw, 800, 328, 5, fill=EMERALD_ACCENT)
    draw.line([(818, 328), (1070, 328)], fill=GOLD_LINE, width=1)

    # 4 Elevated Stat Cards (RTL order right-to-left)
    stats = [
        ("٥٬٦٣٣٬٦٩٠", "بيتاً شعرياً مشكولاً ومُفهرساً", EMERALD_ACCENT),
        ("٣٣٩٬٧٣٣", "قصيدةً ومقطوعةً فريدة", GOLD_MAIN),
        ("١٧٬٢٤٥", "شاعراً وشاعرة عبر العصور", GOLD_MAIN),
        ("١٣ عصراً", "٤٧ بحراً · ١٦ مختارة · ١٢٧ شعوراً", EMERALD_ACCENT),
    ]
    card_w, card_h = 338, 130
    gap = 26
    total_w = 4 * card_w + 3 * gap
    start_x = (w - total_w) // 2
    y0 = 362

    for idx, (big, sub, top_col) in enumerate(stats):
        col_pos = 3 - idx
        x0 = start_x + col_pos * (card_w + gap)
        paste_elevated_card(im, x0, y0, card_w, card_h, radius=18, accent=top_col)
        draw = ImageDraw.Draw(im)
        cx = x0 + card_w // 2
        draw.text((cx, y0 + 48), big, font=F_AR_STAT, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
        draw.text((cx, y0 + 95), sub, font=F_AR_SM, fill=MUTED_TEXT, anchor="mm", direction="rtl")

    im.save(ASSETS_DIR / "hero-banner.png", optimize=True)


def build_social_preview() -> None:
    """Generates a 1280x640 Open Graph / GitHub Social Preview banner."""
    w, h = 1280, 640
    im = make_manuscript_canvas(w, h)

    wm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wdraw = ImageDraw.Draw(wm)
    water_col = (214, 176, 106, 17)
    wdraw.text((1005, 165), "الشِّعْرُ دِيوَانُ العَرَبِ", font=F_AMIRI_WATER, fill=water_col, anchor="mm", direction="rtl")
    wdraw.text((275, 165), "وَخِزَانَةُ حِكْمَتِهَا وَأَدَبِهَا", font=F_AMIRI_WATER, fill=water_col, anchor="mm", direction="rtl")
    im = Image.alpha_composite(im, wm)

    draw_fitted_pill(im, 198, 66, "الإصدار الرسمي v2.0.0 · MIT", F_AR_SM, GOLD_BRIGHT, pad_x=20, h=38, rtl=True)
    draw_fitted_pill(im, 1060, 66, "SQLite · Parquet · JSONL · CSV", F_MONO_SM, EMERALD_ACCENT, pad_x=18, h=38)

    draw_emblem(im, 640, 118, size=90)

    draw = ImageDraw.Draw(im)
    draw.text((640, 236), "ديوان العرب", font=F_RUQAA_HERO, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
    draw.text(
        (640, 314),
        "أكبر مكتبة وموسوعة شعر عربي مفتوحة المصدر للمطوّرين والباحثين والذكاء الاصطناعي",
        font=F_AMIRI_SUB,
        fill=CREAM_TEXT,
        anchor="mm",
        direction="rtl",
    )
    draw.text(
        (640, 358),
        "Diwan Al-Arab — The Largest Open-Source Arabic Poetry Corpus",
        font=F_EN_H3,
        fill=MUTED_TEXT,
        anchor="mm",
    )

    draw.line([(390, 395), (622, 395)], fill=GOLD_LINE, width=1)
    draw_diamond(draw, 640, 395, 5, fill=EMERALD_ACCENT)
    draw.line([(658, 395), (890, 395)], fill=GOLD_LINE, width=1)

    stats = [
        ("٥٫٦٣ مليون", "بيت شعري مشكول", EMERALD_ACCENT),
        ("٣٣٩٬٧٣٣", "قصيدة فريدة", GOLD_MAIN),
        ("١٧٬٢٤٥", "شاعراً وشاعرة", GOLD_MAIN),
        ("٢١ ملفاً", "١٦ مختارة · ١٢٧ شعوراً", EMERALD_ACCENT),
    ]
    card_w, card_h = 268, 134
    gap = 22
    total_w = 4 * card_w + 3 * gap
    start_x = (w - total_w) // 2
    y0 = 432

    for idx, (big, sub, top_col) in enumerate(stats):
        col_pos = 3 - idx
        x0 = start_x + col_pos * (card_w + gap)
        paste_elevated_card(im, x0, y0, card_w, card_h, radius=18, accent=top_col)
        draw = ImageDraw.Draw(im)
        cx = x0 + card_w // 2
        draw.text((cx, y0 + 48), big, font=F_AR_STAT, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
        draw.text((cx, y0 + 96), sub, font=F_AR_SM, fill=MUTED_TEXT, anchor="mm", direction="rtl")

    im.save(ASSETS_DIR / "social-preview.png", optimize=True)


def build_schema_diagram() -> None:
    w, h = 1600, 680
    im = make_manuscript_canvas(w, h, lattice_alpha=12)

    # Soft dark backdrop behind header text so lattice never interferes with Arabic diacritics
    hdr_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(hdr_glow).ellipse([320, 14, 1280, 135], fill=(8, 16, 14, 210))
    hdr_glow = hdr_glow.filter(ImageFilter.GaussianBlur(18))
    im = Image.alpha_composite(im, hdr_glow)

    draw = ImageDraw.Draw(im)
    draw.text((800, 56), "البنية العلائقية لموسوعة «ديوان العرب»", font=F_AR_H1, fill=CREAM_TEXT, anchor="mm", direction="rtl")
    draw.text(
        (800, 100),
        "جداول مُطبَّعة مترابطة مع فهارس البحث الفوري FTS5 والمختارات الأدبية وأطلس المشاعر",
        font=F_AR_H3,
        fill=GOLD_MAIN,
        anchor="mm",
        direction="rtl",
    )

    def draw_table_box(
        x0: int,
        y0: int,
        w_box: int,
        title: str,
        badge: str,
        rows: list[tuple[str, str]],
        highlight: bool = False,
        accent=None,
    ) -> tuple[int, int, int, int]:
        row_h = 28
        h_box = 54 + len(rows) * row_h + 14
        x1, y1 = x0 + w_box, y0 + h_box
        outline_col = GOLD_BRIGHT if highlight else (214, 176, 106, 130)
        paste_elevated_card(
            im,
            x0,
            y0,
            w_box,
            h_box,
            radius=16,
            fill=(15, 29, 24, 250),
            outline=outline_col,
            outline_w=2 if highlight else 1,
            accent=accent,
        )
        # Header band (alpha-composited so card remains 100% opaque!)
        hdr_layer = Image.new("RGBA", (w_box - 4, 42), (0, 0, 0, 0))
        ImageDraw.Draw(hdr_layer).rounded_rectangle([0, 0, w_box - 5, 41], radius=13, fill=(28, 56, 47, 210))
        im.alpha_composite(hdr_layer, (x0 + 2, y0 + 2))

        d = ImageDraw.Draw(im)
        d.line([(x0 + 2, y0 + 44), (x1 - 2, y0 + 44)], fill=GOLD_LINE, width=1)
        d.text((x0 + 18, y0 + 23), title, font=F_EN_H3, fill=CREAM_TEXT, anchor="lm")
        d.text((x1 - 18, y0 + 23), badge, font=F_MONO_SM, fill=EMERALD_ACCENT if highlight else GOLD_MAIN, anchor="rm")
        for i, (col_name, col_type) in enumerate(rows):
            ry = y0 + 62 + i * row_h
            col_fill = GOLD_BRIGHT if col_name.startswith(("PK", "FK")) else CREAM_TEXT
            d.text((x0 + 18, ry), col_name, font=F_MONO_SM, fill=col_fill, anchor="lm")
            d.text((x1 - 18, ry), col_type, font=F_MONO_SM, fill=MUTED_TEXT, anchor="rm")
        return (x0, y0, x1, y1)

    # Left boxes (widened to 384px with clean concise column names — zero tight gaps!)
    b_poets = draw_table_box(
        48,
        148,
        384,
        "poets",
        "17,245 rows",
        [
            ("PK id", "INTEGER"),
            ("   slug", "TEXT UNIQUE"),
            ("FK era_id", "-> eras(id)"),
            ("   name / name_norm", "TEXT"),
            ("   nickname / dates", "TEXT"),
            ("   poem_count / verse_count", "INTEGER"),
            ("   bio (UTF-8 / arabic1b)", "TEXT / BLOB"),
        ],
        accent=(86, 180, 226, 255),
    )
    b_eras = draw_table_box(
        48,
        442,
        384,
        "eras & collections",
        "13 + 16 rows",
        [
            ("PK eras (id, slug, name)", "13 literary eras"),
            ("PK collections (id, slug)", "16 anthologies"),
            ("FK collection_poems", "695 poem links"),
            ("   poet_count / poem_count", "INTEGER"),
        ],
        accent=GOLD_MAIN,
    )

    # Center boxes (poems + FTS5)
    b_poems = draw_table_box(
        544,
        148,
        512,
        "poems",
        "339,733 poems · 5.63M verses",
        [
            ("PK id", "INTEGER"),
            ("FK poet_id", "-> poets(id)"),
            ("FK era_id / meter_id", "-> eras / meters"),
            ("FK theme_id / rhyme_id", "-> themes / rhymes"),
            ("   title / title_norm", "TEXT"),
            ("   verse_count", "INTEGER"),
            ("   has_diacritics / is_free_verse", "BOOLEAN (0/1)"),
            ("   body (UTF-8) / content_blocks", "TEXT / COMPACT"),
        ],
        highlight=True,
        accent=EMERALD_ACCENT,
    )
    b_fts = draw_table_box(
        544,
        488,
        512,
        "FTS5 Full-Text Indexes",
        "Sub-5ms Search",
        [
            ("poems_body_fts", "5.63M verses · normalized"),
            ("poems_title_fts / poets_fts", "339.7K titles · 17.2K poets"),
        ],
        accent=EMERALD_ACCENT,
    )

    # Right boxes (widened to 384px)
    b_tax = draw_table_box(
        1168,
        148,
        384,
        "Prosody & Themes",
        "4 tables",
        [
            ("meters", "47 Khalil meters"),
            ("rhymes", "32 rhyme letters"),
            ("themes", "10 poetic themes"),
            ("poem_types", "3 structural forms"),
        ],
        accent=(186, 138, 238, 255),
    )
    b_feat = draw_table_box(
        1168,
        344,
        384,
        "featured_verses",
        "172 rows",
        [
            ("PK id / FK poem_id", "-> poems(id)"),
            ("   sadr / ajuz", "TEXT (UTF-8)"),
            ("   category / tag", "Masterpieces"),
        ],
        accent=GOLD_MAIN,
    )
    b_feel = draw_table_box(
        1168,
        498,
        384,
        "feelings_atlas",
        "127 + 26.3K",
        [
            ("PK feelings (id, parent_id)", "3-level tree"),
            ("FK feeling_verses", "26,377 ranked"),
        ],
        accent=(232, 132, 164, 255),
    )

    # Anti-aliased 2x supersampled orthogonal/curved connectors
    S = 2
    conn_layer = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(conn_layer)

    def connect(pt1: tuple[int, int], pt2: tuple[int, int]) -> None:
        p1 = (pt1[0] * S, pt1[1] * S)
        p2 = (pt2[0] * S, pt2[1] * S)
        cd.line([p1, p2], fill=GOLD_MAIN, width=2 * S)
        for px, py in (p1, p2):
            cd.ellipse([px - 5 * S, py - 5 * S, px + 5 * S, py + 5 * S], fill=EMERALD_ACCENT, outline=GOLD_BRIGHT, width=S)

    connect((b_poets[2], 245), (b_poems[0], 235))
    connect((b_eras[2], 515), (b_poems[0], 355))
    connect((800, b_poems[3]), (800, b_fts[1]))
    connect((b_poems[2], 235), (b_tax[0], 225))
    connect((b_poems[2], 310), (b_feat[0], 405))
    connect((b_poems[2], 385), (b_feel[0], 555))

    im.alpha_composite(conn_layer.resize((w, h), Image.Resampling.LANCZOS))
    im.save(ASSETS_DIR / "schema-diagram.png", optimize=True)


def draw_vector_icon(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, color, scale: float = 1.0) -> None:
    """Draws crisp scaled vector format icons centered at (cx, cy)."""
    s = scale
    w_stroke = max(2, int(round(2.2 * s)))
    if kind == "db":
        rx, ry_top = int(12 * s), int(4.5 * s)
        top_y, bot_y = int(cy - 10 * s), int(cy + 10 * s)
        draw.ellipse([cx - rx, top_y - ry_top, cx + rx, top_y + ry_top], outline=color, width=w_stroke)
        draw.line([(cx - rx, top_y), (cx - rx, bot_y)], fill=color, width=w_stroke)
        draw.line([(cx + rx, top_y), (cx + rx, bot_y)], fill=color, width=w_stroke)
        draw.arc([cx - rx, cy - ry_top, cx + rx, cy + ry_top], 0, 180, fill=color, width=w_stroke)
        draw.arc([cx - rx, bot_y - ry_top, cx + rx, bot_y + ry_top], 0, 180, fill=color, width=w_stroke)
    elif kind == "mobile_db":
        rw, rh = int(10 * s), int(14 * s)
        draw.rounded_rectangle([cx - rw, cy - rh, cx + rw, cy + rh], radius=int(3.5 * s), outline=color, width=w_stroke)
        draw.line([(cx - int(4 * s), cy + int(10 * s)), (cx + int(4 * s), cy + int(10 * s))], fill=color, width=w_stroke)
        draw.ellipse([cx - int(5 * s), cy - int(6 * s), cx + int(5 * s), cy - int(1 * s)], outline=color, width=max(1, w_stroke - 1))
        draw.arc([cx - int(5 * s), cy - int(1 * s), cx + int(5 * s), cy + int(4 * s)], 0, 180, fill=color, width=max(1, w_stroke - 1))
    elif kind == "jsonl":
        for i, w_line in enumerate([17, 12, 15]):
            y = int(cy + (i - 1) * 8 * s)
            r_dot = max(2, int(2.3 * s))
            x_dot = int(cx - 11 * s)
            draw.ellipse([x_dot - r_dot, y - r_dot, x_dot + r_dot, y + r_dot], fill=color)
            draw.line([(int(cx - 5 * s), y), (int(cx - 5 * s + w_line * s), y)], fill=color, width=w_stroke)
    elif kind == "parquet":
        for i, dx in enumerate([-9, 0, 9]):
            x = int(cx + dx * s)
            top = int(cy - (12 - (i % 2) * 5) * s)
            bot = int(cy + 12 * s)
            bw = int(2.8 * s)
            draw.rounded_rectangle([x - bw, top, x + bw, bot], radius=max(1, int(1.5 * s)), outline=color, width=w_stroke)
    elif kind == "json":
        f_brace = font("JetBrainsMono.ttf", max(14, int(round(19 * s))))
        draw.text((cx, int(cy - 1 * s)), "{ }", font=f_brace, fill=color, anchor="mm")
    elif kind == "csv":
        rw, rh = int(12 * s), int(11 * s)
        draw.rounded_rectangle([cx - rw, cy - rh, cx + rw, cy + rh], radius=int(3 * s), outline=color, width=w_stroke)
        draw.line([(cx - rw, int(cy - 3.5 * s)), (cx + rw, int(cy - 3.5 * s))], fill=color, width=w_stroke)
        draw.line([(cx - rw, int(cy + 4 * s)), (cx + rw, int(cy + 4 * s))], fill=color, width=w_stroke)
        draw.line([(int(cx - 2 * s), cy - rh), (int(cx - 2 * s), cy + rh)], fill=color, width=w_stroke)
    elif kind == "feelings":
        # 4-point sparkle star + secondary micro-star
        r_big, r_in = int(12 * s), int(4 * s)
        pts = [
            (cx, cy - r_big),
            (cx + r_in, cy - r_in),
            (cx + r_big, cy),
            (cx + r_in, cy + r_in),
            (cx, cy + r_big),
            (cx - r_in, cy + r_in),
            (cx - r_big, cy),
            (cx - r_in, cy - r_in),
        ]
        draw.polygon(pts, outline=color, width=w_stroke)
        draw_diamond(draw, int(cx + 10 * s), int(cy - 10 * s), max(2, int(3 * s)), fill=color)
    elif kind == "text":
        rw, rh = int(11 * s), int(13 * s)
        draw.rounded_rectangle([cx - rw, cy - rh, cx + rw, cy + rh], radius=int(3 * s), outline=color, width=w_stroke)
        for dy in (-5.5, 0, 5.5):
            y = int(cy + dy * s)
            draw.line([(int(cx - 6 * s), y), (int(cx + 6 * s), y)], fill=color, width=w_stroke)


def build_formats_showcase() -> None:
    w, h = 1600, 720
    im = make_manuscript_canvas(w, h, lattice_alpha=12)

    hdr_glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(hdr_glow).ellipse([240, 12, 1360, 135], fill=(8, 16, 14, 215))
    hdr_glow = hdr_glow.filter(ImageFilter.GaussianBlur(18))
    im = Image.alpha_composite(im, hdr_glow)

    draw = ImageDraw.Draw(im)
    draw.text((800, 56), "منظومة البناء والتحويل الآلي متعدّد الصيغ", font=F_AR_H1, fill=CREAM_TEXT, anchor="mm", direction="rtl")
    draw.text(
        (800, 100),
        "تُفحَص النصوص وتُصدَّر آلياً عبر GitHub Actions إلى ٢١ ملفاً قياسياً مع بصمات SHA-256 وبيانات Croissant",
        font=F_AR_H3,
        fill=GOLD_MAIN,
        anchor="mm",
        direction="rtl",
    )

    stages = [
        ("١. المتن المحقَّق والمُبَحَّر", "تنقيح لغوي · تصنيف عروضي · ١٣ عصراً", 1110, GOLD_MAIN),
        ("٢. التحويل والفحص الآلي", "GitHub Actions · PyArrow · Zstd · FTS5", 590, EMERALD_ACCENT),
        ("٣. الإصدار المفتوح الموثَّق", "GitHub Releases · Croissant · SHA-256", 70, GOLD_MAIN),
    ]
    sw, sh, sy = 420, 104, 140
    for title, sub, sx, acc in stages:
        paste_elevated_card(im, sx, sy, sw, sh, radius=18, outline=GOLD_MAIN, accent=acc)
        d = ImageDraw.Draw(im)
        cx = sx + sw // 2
        d.text((cx, sy + 38), title, font=F_AR_H2, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
        d.text((cx, sy + 75), sub, font=F_AR_SM, fill=MUTED_TEXT, anchor="mm", direction="rtl")

    # Anti-aliased arrows & tree distribution bar
    S = 2
    tree = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    td = ImageDraw.Draw(tree)
    for ax1, ax2 in [(1110, 1014), (590, 494)]:
        ay = (sy + sh // 2) * S
        td.line([((ax1 - 6) * S, ay), ((ax2 + 14) * S, ay)], fill=EMERALD_ACCENT, width=3 * S)
        td.polygon([((ax2 + 4) * S, ay), ((ax2 + 18) * S, ay - 7 * S), ((ax2 + 18) * S, ay + 7 * S)], fill=EMERALD_ACCENT)

    td.line([(800 * S, (sy + sh) * S), (800 * S, 280 * S)], fill=GOLD_MAIN, width=2 * S)
    td.line([(300 * S, 280 * S), (1300 * S, 280 * S)], fill=GOLD_MAIN, width=2 * S)
    for bx in (300, 800, 1300):
        td.line([(bx * S, 280 * S), (bx * S, 308 * S)], fill=GOLD_MAIN, width=2 * S)
        td.ellipse([(bx - 5) * S, 275 * S, (bx + 5) * S, 285 * S], fill=EMERALD_ACCENT, outline=GOLD_BRIGHT, width=S)
    im.alpha_composite(tree.resize((w, h), Image.Resampling.LANCZOS))

    cards = [
        ("SQLite + FTS5", "191 / 135 MB", "نسخة UTF-8 قياسية مع بحث فوري ونسخة مضغوطة للهواتف", "التطبيقات · الخوادم · البحث المحلي", 1070, 308, (76, 182, 232, 255), "db"),
        ("JSONL المتدفّق", "167 MB · Zstd", "سطر مستقل لكل قصيدة أو بيت لقراءة فورية بلا ذاكرة", "Node.js · MongoDB · Elasticsearch", 570, 308, EMERALD_ACCENT, "jsonl"),
        ("Apache Parquet", "163 MB · Zstd", "تخزين عمودي مضغوط لتحليل ملايين الأبيات بسرعة فائقة", "DuckDB · Polars · Hugging Face", 70, 308, (186, 138, 238, 255), "parquet"),
        ("حزم JSON المهيكلة", "163 MB · 13 Eras", "ملفات مستقلة لكل عصر أدبي مع المختارات وأطلس المشاعر", "واجهات الويب · REST APIs · البحث", 1070, 504, GOLD_BRIGHT, "json"),
        ("CSV ومخطّطات SQL", "153 MB · DDL", "جداول قياسية مع مخطّطات وسكربتات استيراد لقواعد البيانات", "PostgreSQL · MySQL · التحليل الإحصائي", 570, 504, (234, 138, 102, 255), "csv"),
        ("المتن النصّي الصريح", "149 MB · LLM", "كامل الديوان العربي منسّقاً ونظيفاً لتدريب النماذج اللغوية", "Arabic LLMs · NLP · RAG Embeddings", 70, 504, (108, 212, 168, 255), "text"),
    ]
    cw, ch = 460, 174
    f_card_desc = font("IBMPlexSansArabic-Regular.ttf", 16)
    for title, pill, desc, footer, cx0, cy0, accent, icon_kind in cards:
        cx1, cy1 = cx0 + cw, cy0 + ch
        paste_elevated_card(im, cx0, cy0, cw, ch, radius=18, accent=accent)

        # Tinted icon squircle on top-right
        sq_s = 42
        sq_hi = Image.new("RGBA", (sq_s * S, sq_s * S), (0, 0, 0, 0))
        sqd = ImageDraw.Draw(sq_hi)
        sqd.rounded_rectangle(
            [S, S, sq_s * S - 1 - S, sq_s * S - 1 - S],
            radius=12 * S,
            fill=(accent[0], accent[1], accent[2], 36),
            outline=(accent[0], accent[1], accent[2], 160),
            width=S,
        )
        draw_vector_icon(sqd, icon_kind, sq_s, sq_s, accent, scale=1.55)
        im.alpha_composite(sq_hi.resize((sq_s, sq_s), Image.Resampling.LANCZOS), (cx1 - 20 - sq_s, cy0 + 18))

        # Tightly fitted pill on top-left
        pw_est = text_width(pill, F_MONO_SM) + 28
        draw_fitted_pill(
            im,
            cx0 + 20 + pw_est // 2,
            cy0 + 39,
            pill,
            F_MONO_SM,
            text_col=accent,
            bg_col=(accent[0], accent[1], accent[2], 24),
            border_col=(accent[0], accent[1], accent[2], 130),
            pad_x=14,
            h=30,
        )

        d = ImageDraw.Draw(im)
        d.text((cx1 - 74, cy0 + 39), title, font=F_AR_H2, fill=CREAM_TEXT, anchor="rm", direction="rtl")
        d.text((cx1 - 22, cy0 + 92), desc, font=f_card_desc, fill=MUTED_TEXT, anchor="rm", direction="rtl")
        d.line([(cx0 + 22, cy1 - 44), (cx1 - 22, cy1 - 44)], fill=GOLD_LINE, width=1)
        d.text(((cx0 + cx1) // 2, cy1 - 22), footer, font=F_AR_SM, fill=GOLD_MAIN, anchor="mm", direction="rtl")

    im.save(ASSETS_DIR / "formats-showcase.png", optimize=True)


def render_compact_format_card(
    out_path: Path,
    title: str,
    size_pill: str,
    subtitle: str,
    footer_label: str,
    icon_kind: str,
    accent: tuple[int, int, int, int],
    rtl: bool = True,
) -> None:
    """
    Renders a sleek, compact jewel-like format card.
    Display size in README: 160 x 82 px.
    Saved PNG resolution: 320 x 164 px (@2x Retina).
    Internal drawing resolution: 640 x 328 px (4x supersampled LANCZOS).
    """
    W, H = 640, 328
    OUT_W, OUT_H = 320, 164
    RADIUS = 38  # -> 19px @2x -> 9.5px..12px sleek rounded corners; let's use 44 -> 11px @1x
    RADIUS = 44

    # Fonts at 4x internal resolution
    f_title = font("IBMPlexSansArabic-Bold.ttf", 52) if rtl else font("Inter.ttf", 48)
    f_sub = font("IBMPlexSansArabic-Regular.ttf", 37) if rtl else font("Inter.ttf", 35)
    f_pill = font("JetBrainsMono.ttf", 34)
    f_foot = font("JetBrainsMono.ttf", 31)

    panel = Image.new("RGBA", (W, H), BG_CARD_DEEP)
    pdraw = ImageDraw.Draw(panel)

    # Subtle vertical surface gradient
    for y in range(H):
        t = y / H
        r = int(16 * (1 - t) + 9 * t)
        g = int(32 * (1 - t) + 18 * t)
        b = int(27 * (1 - t) + 15 * t)
        pdraw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    # Colored radial ambient glow near the icon corner
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gx = int(W * 0.82) if rtl else int(W * 0.18)
    gd.ellipse([gx - 260, -150, gx + 260, 230], fill=(accent[0], accent[1], accent[2], 48))
    glow = glow.filter(ImageFilter.GaussianBlur(65))
    panel = Image.alpha_composite(panel, glow)

    # Delicate corner Andalusian 8-point star watermark (opposite bottom corner)
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    wx = 92 if rtl else W - 92
    wy = H - 84
    wr = 64
    wcol = (accent[0], accent[1], accent[2], 16)
    wd.polygon([(wx - wr, wy - wr), (wx + wr, wy - wr), (wx + wr, wy + wr), (wx - wr, wy + wr)], outline=wcol, width=3)
    wrd = int(wr * math.sqrt(2))
    wd.polygon([(wx, wy - wrd), (wx + wrd, wy), (wx, wy + wrd), (wx - wrd, wy)], outline=wcol, width=3)
    panel = Image.alpha_composite(panel, wm)

    # Translucent dark footer strip at bottom (height 80px at 4x = 20px @1x)
    foot_h = 80
    foot_strip = Image.new("RGBA", (W, foot_h), (5, 11, 9, 165))
    panel.alpha_composite(foot_strip, (0, H - foot_h))

    # Draw all translucent glassmorphic accents on an alpha-composited overlay!
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.line([(28, H - foot_h), (W - 28, H - foot_h)], fill=(214, 176, 106, 85), width=2)

    # Top row: Tinted Dark-Glass Icon Squircle + Full-Width Bold Title (zero collision!)
    icon_box = 84
    icon_y = 30
    icon_x = (W - 34 - icon_box) if rtl else 34

    odraw.rounded_rectangle(
        [icon_x, icon_y, icon_x + icon_box, icon_y + icon_box],
        radius=24,
        fill=(accent[0], accent[1], accent[2], 38),
        outline=(accent[0], accent[1], accent[2], 180),
        width=3,
    )
    draw_vector_icon(odraw, icon_kind, icon_x + icon_box // 2, icon_y + icon_box // 2, accent, scale=2.4)

    # Bottom footer strip: filename on left + sleek [ 191 MB ↓ ] download pill on right!
    foot_cy = H - foot_h // 2
    pill_tw = text_width(size_pill, f_foot)
    dl_pill_w = pill_tw + 74
    dl_pill_h = 50
    dl_x1 = W - 30
    dl_x0 = dl_x1 - dl_pill_w
    dl_y0 = foot_cy - dl_pill_h // 2
    dl_y1 = dl_y0 + dl_pill_h

    odraw.rounded_rectangle(
        [dl_x0, dl_y0, dl_x1, dl_y1],
        radius=25,
        fill=(accent[0], accent[1], accent[2], 34),
        outline=(accent[0], accent[1], accent[2], 155),
        width=2,
    )
    odraw.text((dl_x0 + 22, foot_cy), size_pill, font=f_foot, fill=GOLD_BRIGHT, anchor="lm")
    # Crisp download arrow inside right side of pill
    ax = dl_x1 - 24
    odraw.line([(ax, foot_cy - 10), (ax, foot_cy + 4)], fill=accent, width=3)
    odraw.polygon([(ax, foot_cy + 9), (ax - 6, foot_cy + 1), (ax + 6, foot_cy + 1)], fill=accent)
    odraw.line([(ax - 7, foot_cy + 11), (ax + 7, foot_cy + 11)], fill=accent, width=2)

    # Composite translucent glass overlay onto opaque dark emerald panel
    panel = Image.alpha_composite(panel, overlay)
    pdraw = ImageDraw.Draw(panel)

    # Title aligned next to icon, and subtitle cleanly below
    if rtl:
        title_x = icon_x - 24
        pdraw.text((title_x, icon_y + icon_box // 2 - 2), title, font=f_title, fill=CREAM_TEXT, anchor="rm", direction="rtl")
        pdraw.text((W - 36, 176), subtitle, font=f_sub, fill=MUTED_TEXT, anchor="rm", direction="rtl")
    else:
        title_x = icon_x + icon_box + 24
        pdraw.text((title_x, icon_y + icon_box // 2), title, font=f_title, fill=CREAM_TEXT, anchor="lm")
        pdraw.text((36, 176), subtitle, font=f_sub, fill=MUTED_TEXT, anchor="lm")

    # Left footer filename cue
    pdraw.text((34, foot_cy), footer_label, font=f_foot, fill=GOLD_MAIN, anchor="lm")

    # Outer border + inner specular hairline + top accent bar (via overlay for true alpha!)
    frame_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(frame_ov)
    fdraw.rounded_rectangle([3, 3, W - 4, H - 4], radius=RADIUS, outline=(214, 176, 106, 165), width=4)
    fdraw.rounded_rectangle([8, 8, W - 9, H - 9], radius=RADIUS - 5, outline=(255, 255, 255, 22), width=2)
    bar_pad = 128
    fdraw.rounded_rectangle([bar_pad, 3, W - bar_pad, 10], radius=4, fill=accent)
    panel = Image.alpha_composite(panel, frame_ov)

    # Mask outer rounded corners cleanly & downsample 4x -> @2x Retina
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=RADIUS, fill=255)
    out_hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out_hi.paste(panel, (0, 0), mask)

    out = out_hi.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
    out.save(out_path, optimize=True)


def build_format_cards() -> None:
    (ASSETS_DIR / "cards" / "en").mkdir(parents=True, exist_ok=True)

    ar_specs = [
        ("fmt-sqlite.png", "SQLite القياسية", "191 MB", "نص UTF-8 صريح مع بحث فوري FTS5", "plain.db.xz", "db", (76, 182, 232, 255)),
        ("fmt-sqlite-compact.png", "SQLite المحمولة", "135 MB", "نسخة الهواتف المضغوطة بلا فقدان", "compact.db.xz", "mobile_db", (236, 194, 112, 255)),
        ("fmt-parquet.png", "Apache Parquet", "163 MB", "تخزين عمودي للتحليل والذكاء الاصطناعي", "poems.parquet", "parquet", (186, 138, 238, 255)),
        ("fmt-jsonl.png", "JSONL المتدفّق", "167 MB", "سطر لكل سجل للمعالجة المتدفّقة", "poems.jsonl.zst", "jsonl", EMERALD_ACCENT),
        ("fmt-json.png", "JSON بالعصور", "163 MB", "١٣ ملفاً مقسّماً حسب العصر الأدبي", "era-json.tar.zst", "json", (242, 176, 94, 255)),
        ("fmt-csv.png", "CSV و SQL", "153 MB", "جداول قياسية ومخطّطات قواعد البيانات", "poems.csv.zst", "csv", (234, 138, 102, 255)),
        ("fmt-feelings.png", "المشاعر والمختارات", "1.3 MB", "١٦ مختارة أدبية وأطلس ١٢٧ شعوراً", "collections.json", "feelings", (232, 132, 164, 255)),
        ("fmt-text.png", "المتن النصّي", "149 MB", "النص الكامل لتدريب النماذج اللغوية", "corpus.txt.zst", "text", (108, 212, 168, 255)),
    ]

    for fname, title, pill, sub, foot, icon_kind, accent in ar_specs:
        render_compact_format_card(ASSETS_DIR / "cards" / fname, title, pill, sub, foot, icon_kind, accent, rtl=True)

    en_specs = [
        ("fmt-sqlite.png", "SQLite UTF-8", "191 MB", "Plain UTF-8 Arabic + FTS5 search", "plain.db.xz", "db", (76, 182, 232, 255)),
        ("fmt-sqlite-compact.png", "SQLite Mobile", "135 MB", "Lossless 1-byte ultra-compact DB", "compact.db.xz", "mobile_db", (236, 194, 112, 255)),
        ("fmt-parquet.png", "Apache Parquet", "163 MB", "Columnar Zstd analytics & ML", "poems.parquet", "parquet", (186, 138, 238, 255)),
        ("fmt-jsonl.png", "JSONL Stream", "167 MB", "Constant-RAM streaming NDJSON", "poems.jsonl.zst", "jsonl", EMERALD_ACCENT),
        ("fmt-json.png", "JSON by Era", "163 MB", "13 literary era JSON partitions", "era-json.tar.zst", "json", (242, 176, 94, 255)),
        ("fmt-csv.png", "CSV & SQL DDL", "153 MB", "Tables + PostgreSQL & MySQL", "poems.csv.zst", "csv", (234, 138, 102, 255)),
        ("fmt-feelings.png", "Feelings & Picks", "1.3 MB", "16 anthologies + 127-mood atlas", "collections.json", "feelings", (232, 132, 164, 255)),
        ("fmt-text.png", "Plain Corpus", "149 MB", "Clean Arabic text for LLMs & RAG", "corpus.txt.zst", "text", (108, 212, 168, 255)),
    ]

    for fname, title, pill, sub, foot, icon_kind, accent in en_specs:
        render_compact_format_card(ASSETS_DIR / "cards" / "en" / fname, title, pill, sub, foot, icon_kind, accent, rtl=False)


def make_split_badge(
    out_path: Path,
    h_out: int,
    right_ar: str,
    left_val: str,
    left_is_ar: bool = False,
    accent_bg=(24, 78, 60, 255),
) -> tuple[int, int]:
    """
    Auto-measures both sides so text NEVER clips or collides with the center diamond.
    Renders at 2x supersampling and downsamples via LANCZOS to @2x Retina output height `h_out`.
    Returns the @1x CSS display (width, height) = (w_out // 2, h_out // 2).
    """
    S = 2
    H = h_out * S
    is_tall = h_out >= 52

    f_r = font("IBMPlexSansArabic-Bold.ttf", (19 if is_tall else 16) * S)
    if left_is_ar:
        f_l = font("IBMPlexSansArabic-Bold.ttf", (19 if is_tall else 16) * S)
    else:
        f_l = font("JetBrainsMono.ttf", (16 if is_tall else 14) * S)

    lw = text_width(left_val, f_l, rtl=left_is_ar)
    rw = text_width(right_ar, f_r, rtl=True)

    pad_outer_l = (24 if is_tall else 20) * S
    pad_mid = (18 if is_tall else 15) * S
    pad_outer_r = (32 if is_tall else 28) * S  # includes space for right diamond ornament

    split_x = pad_outer_l + lw + pad_mid
    W = split_x + pad_mid + rw + pad_outer_r
    # Ensure W is divisible by 4 so w_out = W // 2 is even (clean @1x integer width)
    if W % 4 != 0:
        W += 4 - (W % 4)

    panel = Image.new("RGBA", (W, H), (12, 24, 20, 255))
    pdraw = ImageDraw.Draw(panel)
    pdraw.rectangle([0, 0, split_x, H], fill=accent_bg)
    pdraw.line([(split_x, 0), (split_x, H)], fill=GOLD_MAIN, width=2 * S)
    draw_diamond(pdraw, split_x, H // 2, 5 * S, fill=GOLD_BRIGHT)

    radius = H // 2 - 2 * S
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=radius, fill=255)

    im_hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im_hi.paste(panel, (0, 0), mask)

    draw = ImageDraw.Draw(im_hi)
    draw.rounded_rectangle([S, S, W - 1 - S, H - 1 - S], radius=radius, outline=GOLD_MAIN, width=2 * S)

    diamond_rx = W - (16 if is_tall else 14) * S
    draw_diamond(draw, diamond_rx, H // 2, (4 if is_tall else 3) * S, fill=GOLD_MAIN)

    right_cx = split_x + pad_mid + rw // 2
    left_cx = pad_outer_l + lw // 2

    draw.text((right_cx, H // 2), right_ar, font=f_r, fill=CREAM_TEXT, anchor="mm", direction="rtl")
    if left_is_ar:
        draw.text((left_cx, H // 2), left_val, font=f_l, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
    else:
        draw.text((left_cx, H // 2), left_val, font=f_l, fill=GOLD_BRIGHT, anchor="mm")

    w_out = W // S
    out = im_hi.resize((w_out, h_out), Image.Resampling.LANCZOS)
    out.save(out_path, optimize=True)
    return (w_out // 2, h_out // 2)


def build_badges() -> dict[str, tuple[int, int]]:
    bdir = ASSETS_DIR / "badges"
    bdir.mkdir(parents=True, exist_ok=True)
    dims: dict[str, tuple[int, int]] = {}

    specs = [
        # Hero badges (@2x h=52 -> @1x height=26)
        ("hero-release.png", 52, "الإصدار الرسمي", "v2.0.0", False, (128, 92, 40, 255)),
        ("hero-formats.png", 52, "الصيغ القياسية", "SQLite · Parquet · JSONL", False, (24, 78, 60, 255)),
        ("hero-workflow.png", 52, "البناء والتحقّق", "GitHub Actions", False, (24, 78, 60, 255)),
        ("hero-license.png", 52, "رخصة مفتوحة", "MIT · Croissant", False, (128, 92, 40, 255)),
        # Stat badges (@2x h=44 -> @1x height=22)
        ("stat-verses.png", 44, "الأبيات", "٥٬٦٣٣٬٦٩٠", True, (24, 78, 60, 255)),
        ("stat-poems.png", 44, "القصائد", "٣٣٩٬٧٣٣", True, (24, 78, 60, 255)),
        ("stat-poets.png", 44, "الشعراء", "١٧٬٢٤٥", True, (24, 78, 60, 255)),
        ("stat-eras.png", 44, "العصور", "١٣ عصراً", True, (24, 78, 60, 255)),
        ("stat-meters.png", 44, "البحور", "٤٧ بحراً", True, (24, 78, 60, 255)),
        ("stat-feelings.png", 44, "المشاعر", "١٢٧ شعوراً", True, (24, 78, 60, 255)),
        ("stat-collections.png", 44, "المختارات", "١٦ مختارة", True, (24, 78, 60, 255)),
        # Download & Footer badges
        ("dl-all.png", 52, "جميع الملفات", "21 Assets", False, (24, 78, 60, 255)),
        ("dl-sqlite.png", 52, "قاعدة SQLite", ".db.xz · FTS5", False, (24, 78, 60, 255)),
        ("dl-parquet.png", 52, "ملفات Parquet", "PyArrow · Zstd", False, (24, 78, 60, 255)),
        ("dl-jsonl.png", 52, "ملفات JSONL", "Stream · Zstd", False, (24, 78, 60, 255)),
        ("footer-release.png", 44, "إصدار الديوان", "v2.0.0", False, (128, 92, 40, 255)),
        ("footer-license.png", 44, "الترخيص المفتوح", "MIT", False, (24, 78, 60, 255)),
        ("footer-dev.png", 44, "تطوير وإشراف", "hzifa33.com", False, (24, 78, 60, 255)),
    ]

    for fname, h_out, right_ar, left_val, left_is_ar, bg in specs:
        dims[fname] = make_split_badge(bdir / fname, h_out, right_ar, left_val, left_is_ar=left_is_ar, accent_bg=bg)

    return dims


if __name__ == "__main__":
    build_hero_banner()
    build_social_preview()
    build_schema_diagram()
    build_formats_showcase()
    build_format_cards()
    badge_dims = build_badges()
    print("All Diwan Al-Arab visual assets generated successfully!")
    for k, (bw, bh) in badge_dims.items():
        print(f"  {k}: width=\"{bw}\" height=\"{bh}\"")
