#!/usr/bin/env python3
"""
Generates the complete standalone visual design suite for Diwan Al-Arab (ديوان العرب).
Royal Andalusian Deep-Emerald & Warm Gold Editorial Manuscript Aesthetic.
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
FONTS_AR = ASSETS_DIR / "fonts"
FONTS_EN = ASSETS_DIR / "fonts"

# Palette — Royal Andalusian Deep-Emerald & Antique Gold
BG_DARK = (9, 17, 15, 255)
BG_INNER = (13, 25, 21, 255)
BG_CARD = (19, 35, 30, 242)
BG_CARD_ALT = (16, 30, 26, 245)
BG_PILL = (25, 46, 39, 255)

GOLD_BRIGHT = (245, 223, 172, 255)
GOLD_MAIN = (212, 175, 106, 255)
GOLD_MUTED = (154, 118, 56, 255)
GOLD_LINE = (154, 118, 56, 115)

EMERALD_ACCENT = (62, 189, 147, 255)
EMERALD_SOFT = (42, 128, 99, 180)
CREAM_TEXT = (246, 241, 230, 255)
MUTED_TEXT = (176, 190, 182, 255)
DIM_TEXT = (124, 142, 134, 255)


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


F_RUQAA_HERO = font(FONTS_AR / "ArefRuqaa-Bold.ttf", 78)
F_AMIRI_WATER = font(FONTS_AR / "Amiri-Regular.ttf", 52)
F_AMIRI_SUB = font(FONTS_AR / "Amiri-Bold.ttf", 30)
F_AR_H1 = font(FONTS_AR / "IBMPlexSansArabic-Bold.ttf", 38)
F_AR_H2 = font(FONTS_AR / "IBMPlexSansArabic-Bold.ttf", 26)
F_AR_H3 = font(FONTS_AR / "IBMPlexSansArabic-SemiBold.ttf", 21)
F_AR_BODY = font(FONTS_AR / "IBMPlexSansArabic-Regular.ttf", 18)
F_AR_SM = font(FONTS_AR / "IBMPlexSansArabic-Medium.ttf", 16)
F_AR_STAT = font(FONTS_AR / "IBMPlexSansArabic-Bold.ttf", 36)
F_AR_BADGE = font(FONTS_AR / "IBMPlexSansArabic-Bold.ttf", 19)
F_AR_BADGE_SM = font(FONTS_AR / "IBMPlexSansArabic-Bold.ttf", 16)

F_EN_H2 = font(FONTS_EN / "Inter.ttf", 25)
F_EN_H3 = font(FONTS_EN / "Inter.ttf", 20)
F_EN_BODY = font(FONTS_EN / "Inter.ttf", 17)
F_EN_SM = font(FONTS_EN / "Inter.ttf", 15)
F_MONO = font(FONTS_EN / "JetBrainsMono.ttf", 15)
F_MONO_SM = font(FONTS_EN / "JetBrainsMono.ttf", 13)
F_MONO_BADGE = font(FONTS_EN / "JetBrainsMono.ttf", 17)


def make_manuscript_canvas(w: int, h: int, radius: int = 28) -> Image.Image:
    """Creates a framed dark-emerald manuscript canvas with subtle geometric lattice & radial glow."""
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    panel = Image.new("RGBA", (w, h), BG_DARK)
    pdraw = ImageDraw.Draw(panel)

    # Subtle diagonal Andalusian geometric lattice
    step = 64
    lattice_col = (28, 52, 44, 24)
    for x in range(-h, w + h, step):
        pdraw.line([(x, 0), (x + h, h)], fill=lattice_col, width=1)
        pdraw.line([(x, h), (x + h, 0)], fill=lattice_col, width=1)

    # Soft radial emerald-gold center glow
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    cx, cy = w // 2, int(h * 0.38)
    rx, ry = int(w * 0.42), int(h * 0.45)
    gdraw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(34, 82, 65, 85))
    glow = glow.filter(ImageFilter.GaussianBlur(75))
    panel = Image.alpha_composite(panel, glow)

    # Mask rounded outer corners
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    base.paste(panel, (0, 0), mask)

    draw = ImageDraw.Draw(base)
    # Double editorial manuscript border
    draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=radius, outline=GOLD_MUTED, width=2)
    draw.rounded_rectangle([14, 14, w - 15, h - 15], radius=radius - 8, outline=(212, 175, 106, 105), width=1)

    # 4 corner diamonds
    for dx, dy in [(28, 28), (w - 29, 28), (28, h - 29), (w - 29, h - 29)]:
        draw_diamond(draw, dx, dy, 6, fill=GOLD_MAIN)
    return base


def draw_diamond(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, fill=GOLD_MAIN, outline=None) -> None:
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    draw.polygon(pts, fill=fill, outline=outline)


def draw_emblem(im: Image.Image, cx: int, cy: int, size: int = 86) -> None:
    """Draws the 8-point Rub el Hizb + Open Diwan Codex emblem."""
    draw = ImageDraw.Draw(im)
    half = size // 2
    draw.rounded_rectangle(
        [cx - half, cy - half, cx + half, cy + half],
        radius=22,
        fill=(14, 29, 24, 255),
        outline=GOLD_MAIN,
        width=2,
    )
    r = int(size * 0.30)
    # Square 1
    sq1 = [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]
    draw.polygon(sq1, outline=GOLD_MAIN, width=2)
    # Square 2 rotated 45 deg
    rd = int(r * math.sqrt(2))
    sq2 = [(cx, cy - rd), (cx + rd, cy), (cx, cy + rd), (cx - rd, cy)]
    draw.polygon(sq2, outline=GOLD_BRIGHT, width=2)

    # Open book silhouette inside star
    bw, bh = int(size * 0.17), int(size * 0.18)
    draw.polygon(
        [(cx - 1, cy - bh // 2), (cx - bw, cy - bh // 2 - 2), (cx - bw, cy + bh // 2), (cx - 1, cy + bh // 2 + 2)],
        fill=CREAM_TEXT,
    )
    draw.polygon(
        [(cx + 1, cy - bh // 2), (cx + bw, cy - bh // 2 - 2), (cx + bw, cy + bh // 2), (cx + 1, cy + bh // 2 + 2)],
        fill=GOLD_BRIGHT,
    )
    draw_diamond(draw, cx, cy - rd - 5, 3, fill=EMERALD_ACCENT)


def build_hero_banner() -> None:
    w, h = 1600, 560
    im = make_manuscript_canvas(w, h)

    # Watermark classical Arabic verses
    wm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wdraw = ImageDraw.Draw(wm)
    water_col = (212, 175, 106, 20)
    wdraw.text((280, 145), "عَلَى قَدْرِ أَهْلِ العَزْمِ تَأْتِي العَزَائِمُ", font=F_AMIRI_WATER, fill=water_col, anchor="mm", direction="rtl")
    wdraw.text((1320, 145), "قِفَا نَبْكِ مِنْ ذِكْرَى حَبِيبٍ وَمَنْزِلِ", font=F_AMIRI_WATER, fill=water_col, anchor="mm", direction="rtl")
    wdraw.text((800, 290), "الشِّعْرُ دِيوَانُ العَرَبِ وَخِزَانَةُ حِكْمَتِهَا", font=F_AMIRI_WATER, fill=(62, 189, 147, 18), anchor="mm", direction="rtl")
    im = Image.alpha_composite(im, wm)
    draw = ImageDraw.Draw(im)

    # Top corner pills
    draw.rounded_rectangle([54, 46, 336, 86], radius=20, fill=BG_PILL, outline=GOLD_MUTED, width=1)
    draw.text((195, 66), "موسوعة شعرية مفتوحة المصدر", font=F_AR_SM, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")

    draw.rounded_rectangle([1210, 46, 1546, 86], radius=20, fill=BG_PILL, outline=GOLD_MUTED, width=1)
    draw.text((1378, 66), "SQLite · Parquet · JSONL · CSV", font=F_MONO_SM, fill=EMERALD_ACCENT, anchor="mm")

    # Center Emblem
    draw_emblem(im, 800, 102, size=88)

    # Main Title & Subtitle
    draw.text((800, 212), "ديوان العرب", font=F_RUQAA_HERO, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
    draw.text(
        (800, 286),
        "أكبر مكتبة شعر عربي مفتوحة المصدر — بصيغٍ قياسية للمطوّرين والباحثين والذكاء الاصطناعي",
        font=F_AMIRI_SUB,
        fill=CREAM_TEXT,
        anchor="mm",
        direction="rtl",
    )

    # Ornamental divider
    draw.line([(540, 334), (782, 334)], fill=GOLD_LINE, width=1)
    draw_diamond(draw, 800, 334, 5, fill=EMERALD_ACCENT)
    draw.line([(818, 334), (1060, 334)], fill=GOLD_LINE, width=1)

    # 4 Stat Cards (RTL order right-to-left)
    stats = [
        ("٥٬٦٣٣٬٦٩٠", "بيتاً شعرياً مشكولاً ومُفهرساً", EMERALD_ACCENT),
        ("٣٣٩٬٧٣٣", "قصيدةً ومقطوعةً فريدة", GOLD_BRIGHT),
        ("١٧٬٢٤٥", "شاعراً وشاعرة عبر العصور", GOLD_BRIGHT),
        ("١٣ عصراً", "٤٧ بحراً · ١٦ مختارة · ١٢٧ شعوراً", EMERALD_ACCENT),
    ]
    card_w, card_h = 336, 132
    gap = 28
    total_w = 4 * card_w + 3 * gap
    start_x = (w - total_w) // 2
    y0 = 368

    for idx, (big, sub, top_col) in enumerate(stats):
        # Place idx 0 on rightmost for RTL reading
        col_pos = 3 - idx
        x0 = start_x + col_pos * (card_w + gap)
        x1 = x0 + card_w
        y1 = y0 + card_h
        draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=BG_CARD, outline=(212, 175, 106, 110), width=1)
        # Top highlight bar
        draw.line([(x0 + 54, y0 + 1), (x1 - 54, y0 + 1)], fill=top_col, width=3)
        cx = (x0 + x1) // 2
        draw.text((cx, y0 + 48), big, font=F_AR_STAT, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
        draw.text((cx, y0 + 96), sub, font=F_AR_SM, fill=MUTED_TEXT, anchor="mm", direction="rtl")

    im.save(ASSETS_DIR / "hero-banner.png", optimize=True)


def build_social_preview() -> None:
    """Generates a 1280x640 Open Graph / GitHub Social Preview banner."""
    w, h = 1280, 640
    im = make_manuscript_canvas(w, h)

    wm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wdraw = ImageDraw.Draw(wm)
    water_col = (212, 175, 106, 18)
    wdraw.text((640, 155), "الشِّعْرُ دِيوَانُ العَرَبِ وَخِزَانَةُ حِكْمَتِهَا", font=F_AMIRI_WATER, fill=water_col, anchor="mm", direction="rtl")
    wdraw.text((640, 325), "عَلَى قَدْرِ أَهْلِ العَزْمِ تَأْتِي العَزَائِمُ", font=F_AMIRI_WATER, fill=(62, 189, 147, 16), anchor="mm", direction="rtl")
    im = Image.alpha_composite(im, wm)
    draw = ImageDraw.Draw(im)

    draw.rounded_rectangle([54, 48, 336, 88], radius=20, fill=BG_PILL, outline=GOLD_MUTED, width=1)
    draw.text((195, 68), "الإصدار الرسمي v2.0.0 · MIT", font=F_AR_SM, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")

    draw.rounded_rectangle([900, 48, 1226, 88], radius=20, fill=BG_PILL, outline=GOLD_MUTED, width=1)
    draw.text((1063, 68), "SQLite · Parquet · JSONL · CSV", font=F_MONO_SM, fill=EMERALD_ACCENT, anchor="mm")

    draw_emblem(im, 640, 120, size=94)

    draw.text((640, 238), "ديوان العرب", font=F_RUQAA_HERO, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
    draw.text(
        (640, 316),
        "أكبر مكتبة وموسوعة شعر عربي مفتوحة المصدر للمطوّرين والباحثين والذكاء الاصطناعي",
        font=F_AMIRI_SUB,
        fill=CREAM_TEXT,
        anchor="mm",
        direction="rtl",
    )
    draw.text(
        (640, 360),
        "Diwan Al-Arab — The Largest Open-Source Arabic Poetry Corpus",
        font=F_EN_H3,
        fill=MUTED_TEXT,
        anchor="mm",
    )

    draw.line([(400, 396), (622, 396)], fill=GOLD_LINE, width=1)
    draw_diamond(draw, 640, 396, 5, fill=EMERALD_ACCENT)
    draw.line([(658, 396), (880, 396)], fill=GOLD_LINE, width=1)

    stats = [
        ("٥٫٦٣ مليون", "بيت شعري مشكول", EMERALD_ACCENT),
        ("٣٣٩٬٧٣٣", "قصيدة فريدة", GOLD_BRIGHT),
        ("١٧٬٢٤٥", "شاعراً وشاعرة", GOLD_BRIGHT),
        ("٢١ ملفاً", "١٦ مختارة · ١٢٧ شعوراً", EMERALD_ACCENT),
    ]
    card_w, card_h = 266, 134
    gap = 24
    total_w = 4 * card_w + 3 * gap
    start_x = (w - total_w) // 2
    y0 = 432

    for idx, (big, sub, top_col) in enumerate(stats):
        col_pos = 3 - idx
        x0 = start_x + col_pos * (card_w + gap)
        x1 = x0 + card_w
        y1 = y0 + card_h
        draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=BG_CARD, outline=(212, 175, 106, 115), width=1)
        draw.line([(x0 + 44, y0 + 1), (x1 - 44, y0 + 1)], fill=top_col, width=3)
        cx = (x0 + x1) // 2
        draw.text((cx, y0 + 48), big, font=F_AR_STAT, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
        draw.text((cx, y0 + 96), sub, font=F_AR_SM, fill=MUTED_TEXT, anchor="mm", direction="rtl")

    im.save(ASSETS_DIR / "social-preview.png", optimize=True)


def build_schema_diagram() -> None:
    w, h = 1600, 680
    im = make_manuscript_canvas(w, h)
    draw = ImageDraw.Draw(im)

    draw.text((800, 58), "البنية العلائقية لموسوعة «ديوان العرب»", font=F_AR_H1, fill=CREAM_TEXT, anchor="mm", direction="rtl")
    draw.text(
        (800, 102),
        "جداول مُطبَّعة مترابطة مع فهارس البحث الفوري FTS5 والمختارات الأدبية وأطلس المشاعر",
        font=F_AR_H3,
        fill=GOLD_MAIN,
        anchor="mm",
        direction="rtl",
    )

    def draw_table_box(x0: int, y0: int, w_box: int, title: str, badge: str, rows: list[tuple[str, str]], highlight: bool = False) -> tuple[int, int, int, int]:
        row_h = 28
        h_box = 54 + len(rows) * row_h + 14
        x1, y1 = x0 + w_box, y0 + h_box
        outline_col = GOLD_BRIGHT if highlight else (212, 175, 106, 120)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=BG_CARD, outline=outline_col, width=2 if highlight else 1)
        draw.rounded_rectangle([x0 + 1, y0 + 1, x1 - 1, y0 + 44], radius=15, fill=(24, 46, 39, 255))
        draw.line([(x0, y0 + 44), (x1, y0 + 44)], fill=GOLD_LINE, width=1)
        draw.text((x0 + 18, y0 + 23), title, font=F_EN_H3, fill=CREAM_TEXT, anchor="lm")
        draw.text((x1 - 18, y0 + 23), badge, font=F_MONO_SM, fill=EMERALD_ACCENT if highlight else GOLD_MAIN, anchor="rm")
        for i, (col_name, col_type) in enumerate(rows):
            ry = y0 + 62 + i * row_h
            col_fill = GOLD_BRIGHT if col_name.startswith(("PK", "FK")) else CREAM_TEXT
            draw.text((x0 + 18, ry), col_name, font=F_MONO_SM, fill=col_fill, anchor="lm")
            draw.text((x1 - 18, ry), col_type, font=F_MONO_SM, fill=MUTED_TEXT, anchor="rm")
        return (x0, y0, x1, y1)

    # Left boxes
    b_poets = draw_table_box(
        56, 148, 355, "poets", "17,245 rows",
        [
            ("PK id", "INTEGER"),
            ("   slug", "TEXT UNIQUE"),
            ("FK era_id", "-> eras(id)"),
            ("   name / name_norm", "TEXT"),
            ("   nickname / dates", "TEXT"),
            ("   poem_count / verse_count", "INTEGER"),
            ("   bio (UTF-8 / arabic1b)", "TEXT / BLOB"),
        ],
    )
    b_eras = draw_table_box(
        56, 442, 355, "eras & collections", "13 + 16 rows",
        [
            ("PK eras.id / slug / name", "13 literary eras"),
            ("PK collections.id / slug", "16 anthologies"),
            ("FK collection_poems", "695 curated links"),
            ("   poet_count / poem_count", "INTEGER"),
        ],
    )

    # Center box (poems + FTS5)
    b_poems = draw_table_box(
        545, 148, 510, "poems", "339,733 poems · 5.63M verses",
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
    )
    b_fts = draw_table_box(
        545, 488, 510, "FTS5 Full-Text Indexes", "Sub-5ms Search",
        [
            ("poems_body_fts", "5.63M verses · normalized"),
            ("poems_title_fts / poets_fts", "339.7K titles · 17.2K poets"),
        ],
    )

    # Right boxes
    b_tax = draw_table_box(
        1188, 148, 356, "Prosody & Themes", "4 tables",
        [
            ("meters", "47 rows"),
            ("rhymes", "32 rows"),
            ("themes", "10 rows"),
            ("poem_types", "3 rows"),
        ],
    )
    b_feat = draw_table_box(
        1188, 344, 356, "featured_verses", "172 rows",
        [
            ("PK id / FK poem_id", "-> poems(id)"),
            ("   sadr / ajuz", "TEXT (UTF-8)"),
            ("   category / tag", "Masterpieces"),
        ],
    )
    b_feel = draw_table_box(
        1188, 498, 356, "feelings_atlas", "127 + 26.3K",
        [
            ("PK feelings.id", "3-level tree"),
            ("FK feeling_verses", "26,377 ranked"),
        ],
    )

    # Connector lines with gold terminal dots
    def connect(pt1: tuple[int, int], pt2: tuple[int, int]) -> None:
        draw.line([pt1, pt2], fill=GOLD_MAIN, width=2)
        for px, py in (pt1, pt2):
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=EMERALD_ACCENT, outline=GOLD_BRIGHT)

    connect((b_poets[2], 245), (b_poems[0], 235))
    connect((b_eras[2], 515), (b_poems[0], 355))
    connect((800, b_poems[3]), (800, b_fts[1]))
    connect((b_poems[2], 235), (b_tax[0], 225))
    connect((b_poems[2], 310), (b_feat[0], 405))
    connect((b_poems[2], 385), (b_feel[0], 555))

    im.save(ASSETS_DIR / "schema-diagram.png", optimize=True)


def build_formats_showcase() -> None:
    w, h = 1600, 740
    im = make_manuscript_canvas(w, h)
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

    # Top 3 pipeline stages (RTL: right -> center -> left)
    stages = [
        ("١. المتن المحقَّق والمُبَحَّر", "تنقيح لغوي · تصنيف عروضي · ١٣ عصراً", 1110),
        ("٢. التحويل والفحص الآلي", "GitHub Actions · PyArrow · Zstd · FTS5", 590),
        ("٣. الإصدار المفتوح الموثَّق", "GitHub Releases · Croissant · SHA-256", 70),
    ]
    sw, sh, sy = 420, 106, 142
    for title, sub, sx in stages:
        draw.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=18, fill=BG_CARD, outline=GOLD_MAIN, width=1)
        cx = sx + sw // 2
        draw.text((cx, sy + 38), title, font=F_AR_H2, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
        draw.text((cx, sy + 76), sub, font=F_AR_SM, fill=MUTED_TEXT, anchor="mm", direction="rtl")

    # Arrows right -> middle -> left
    for ax1, ax2 in [(1110, 1014), (590, 494)]:
        ay = sy + sh // 2
        draw.line([(ax1 - 6, ay), (ax2 + 12, ay)], fill=EMERALD_ACCENT, width=3)
        draw.polygon([(ax2 + 4, ay), (ax2 + 16, ay - 7), (ax2 + 16, ay + 7)], fill=EMERALD_ACCENT)

    # Tree distribution bar
    draw.line([(800, sy + sh), (800, 286)], fill=GOLD_MAIN, width=2)
    draw.line([(280, 286), (1320, 286)], fill=GOLD_MAIN, width=2)
    for bx in (280, 800, 1320):
        draw.line([(bx, 286), (bx, 314)], fill=GOLD_MAIN, width=2)
        draw.ellipse([bx - 4, 282, bx + 4, 290], fill=EMERALD_ACCENT)

    # 6 format cards (2 rows x 3 cols)
    cards = [
        ("SQLite + FTS5", ".db.xz", "نسخة UTF-8 قياسية مع بحث فوري ونسخة مضغوطة للهواتف", "التطبيقات · الخوادم · البحث المحلي", 1070, 314, (86, 172, 214, 255)),
        ("JSONL المتدفّق", ".jsonl.zst", "سطر مستقل لكل قصيدة أو بيت لقراءة فورية بلا ذاكرة", "Node.js · MongoDB · Elasticsearch", 570, 314, EMERALD_ACCENT),
        ("Apache Parquet", ".parquet", "تخزين عمودي مضغوط لتحليل ملايين الأبيات بسرعة فائقة", "DuckDB · Polars · Hugging Face", 70, 314, (186, 138, 232, 255)),
        ("حزم JSON المهيكلة", "13 Era JSONs", "ملفات مستقلة لكل عصر أدبي مع المختارات وأطلس المشاعر", "واجهات الويب · REST APIs · البحث", 1070, 518, GOLD_BRIGHT),
        ("CSV ومخطّطات SQL", ".csv.zst · DDL", "جداول قياسية مع مخطّطات وسكربتات استيراد لقواعد البيانات", "PostgreSQL · MySQL · التحليل الإحصائي", 570, 518, (230, 152, 98, 255)),
        ("المتن النصّي الصريح", ".txt.zst", "كامل الديوان العربي منسّقاً ونظيفاً لتدريب النماذج اللغوية", "Arabic LLMs · NLP · RAG Embeddings", 70, 518, (116, 204, 156, 255)),
    ]
    cw, ch = 460, 180
    f_card_desc = font(FONTS_AR / "IBMPlexSansArabic-Regular.ttf", 16)
    for title, pill, desc, footer, cx0, cy0, accent in cards:
        cx1, cy1 = cx0 + cw, cy0 + ch
        draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=18, fill=BG_CARD, outline=(212, 175, 106, 115), width=1)
        draw.line([(cx0 + 44, cy0 + 1), (cx1 - 44, cy0 + 1)], fill=accent, width=3)
        # Pill on left, title on right
        draw.rounded_rectangle([cx0 + 20, cy0 + 20, cx0 + 154, cy0 + 50], radius=15, fill=BG_PILL, outline=GOLD_MUTED, width=1)
        draw.text((cx0 + 87, cy0 + 35), pill, font=F_MONO_SM, fill=GOLD_BRIGHT, anchor="mm")
        draw.text((cx1 - 24, cy0 + 35), title, font=F_AR_H2, fill=CREAM_TEXT, anchor="rm", direction="rtl")
        draw.text((cx1 - 24, cy0 + 92), desc, font=f_card_desc, fill=MUTED_TEXT, anchor="rm", direction="rtl")
        draw.line([(cx0 + 22, cy1 - 46), (cx1 - 22, cy1 - 46)], fill=GOLD_LINE, width=1)
        draw.text(((cx0 + cx1) // 2, cy1 - 23), footer, font=F_AR_SM, fill=GOLD_MAIN, anchor="mm", direction="rtl")

    im.save(ASSETS_DIR / "formats-showcase.png", optimize=True)


def draw_card_icon(draw: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, color) -> None:
    if kind == "db":
        draw.ellipse([cx - 13, cy - 15, cx + 13, cy - 7], outline=color, width=2)
        draw.line([(cx - 13, cy - 11), (cx - 13, cy + 10)], fill=color, width=2)
        draw.line([(cx + 13, cy - 11), (cx + 13, cy + 10)], fill=color, width=2)
        draw.arc([cx - 13, cy - 4, cx + 13, cy + 4], 0, 180, fill=color, width=2)
        draw.arc([cx - 13, cy + 6, cx + 13, cy + 14], 0, 180, fill=color, width=2)
    elif kind == "jsonl":
        for i, w_line in enumerate([22, 16, 20]):
            y = cy - 9 + i * 9
            draw.ellipse([cx - 13, y - 2, cx - 9, y + 2], fill=color)
            draw.line([(cx - 4, y), (cx - 4 + w_line, y)], fill=color, width=2)
    elif kind == "parquet":
        for i, dx in enumerate([-10, 0, 10]):
            top = cy - 12 + (i % 2) * 5
            draw.rounded_rectangle([cx + dx - 3, top, cx + dx + 3, cy + 13], radius=2, outline=color, width=2)
    elif kind == "json":
        draw.text((cx, cy - 1), "{ }", font=F_EN_H3, fill=color, anchor="mm")
    elif kind == "csv":
        draw.rounded_rectangle([cx - 13, cy - 12, cx + 13, cy + 12], radius=3, outline=color, width=2)
        draw.line([(cx - 13, cy - 4), (cx + 13, cy - 4)], fill=color, width=2)
        draw.line([(cx - 13, cy + 4), (cx + 13, cy + 4)], fill=color, width=2)
        draw.line([(cx - 2, cy - 12), (cx - 2, cy + 12)], fill=color, width=2)
    elif kind == "text":
        draw.rounded_rectangle([cx - 12, cy - 14, cx + 12, cy + 14], radius=3, outline=color, width=2)
        for dy in (-6, 0, 6):
            draw.line([(cx - 7, cy + dy), (cx + 7, cy + dy)], fill=color, width=2)


def build_format_cards() -> None:
    (ASSETS_DIR / "cards" / "en").mkdir(parents=True, exist_ok=True)
    w, h = 520, 248

    ar_specs = [
        ("fmt-sqlite.png", "SQLite القياسية", "191 MB · FTS5", "نص عربي صريح مع فهارس بحث فوري", "والمختارات وأطلس المشاعر للتطبيقات", "diwan-al-arab-plain.db.xz", "db", (86, 172, 214, 255)),
        ("fmt-jsonl.png", "JSONL المتدفّق", "167 MB · Zstd", "سطر مستقل لكل قصيدة أو بيت أو شعور", "للمعالجة المتدفّقة دون استهلاك الذاكرة", "poems.jsonl.zst", "jsonl", EMERALD_ACCENT),
        ("fmt-parquet.png", "Apache Parquet", "163 MB · Zstd", "تخزين عمودي مضغوط للاستعلام السريع", "وتحليل ملايين الأبيات وتدريب النماذج", "poems.parquet", "parquet", (186, 138, 232, 255)),
        ("fmt-json.png", "JSON بالعصور", "163 MB · 13 Eras", "١٣ ملفاً مستقلاً حسب العصر الأدبي", "مع المختارات الأدبية وجداول التصنيف", "poems-by-era-json.tar.zst", "json", GOLD_BRIGHT),
        ("fmt-csv.png", "CSV و SQL", "153 MB · DDL", "جداول قياسية مع مخطّطات وسكربتات", "استيراد فوري لـ PostgreSQL و MySQL", "poems.csv.zst", "csv", (230, 152, 98, 255)),
        ("fmt-text.png", "المتن النصّي", "149 MB · LLM", "النص الكامل للديوان منسّقاً ونظيفاً", "لتدريب النماذج اللغوية ومعالجة العربية", "corpus-plain-text.txt.zst", "text", (116, 204, 156, 255)),
    ]

    for fname, title, badge, l1, l2, asset_file, icon_kind, accent in ar_specs:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        card = Image.new("RGBA", (w, h), BG_DARK)
        cdraw = ImageDraw.Draw(card)
        cdraw.rounded_rectangle([1, 1, w - 2, h - 2], radius=24, fill=BG_CARD_ALT, outline=(212, 175, 106, 135), width=2)
        cdraw.line([(36, 2), (w - 36, 2)], fill=accent, width=4)

        # Badge pill top-left
        cdraw.rounded_rectangle([24, 28, 166, 68], radius=20, fill=BG_PILL, outline=GOLD_MUTED, width=1)
        cdraw.text((95, 48), badge, font=F_MONO_SM, fill=GOLD_BRIGHT, anchor="mm")

        # Icon box top-right + Title
        cdraw.rounded_rectangle([w - 74, 24, w - 24, 74], radius=14, fill=BG_PILL, outline=GOLD_MUTED, width=1)
        draw_card_icon(cdraw, icon_kind, w - 49, 49, GOLD_BRIGHT)
        cdraw.text((w - 90, 49), title, font=F_AR_H2, fill=CREAM_TEXT, anchor="rm", direction="rtl")

        # Description lines
        cdraw.text((w - 26, 112), l1, font=F_AR_BODY, fill=MUTED_TEXT, anchor="rm", direction="rtl")
        cdraw.text((w - 26, 146), l2, font=F_AR_BODY, fill=MUTED_TEXT, anchor="rm", direction="rtl")

        # Footer divider + filename + download arrow
        cdraw.line([(24, 192), (w - 24, 192)], fill=GOLD_LINE, width=1)
        cdraw.text((26, 219), asset_file, font=F_MONO, fill=GOLD_MAIN, anchor="lm")
        ax, ay = w - 36, 219
        cdraw.line([(ax, ay - 9), (ax, ay + 5)], fill=EMERALD_ACCENT, width=2)
        cdraw.polygon([(ax, ay + 8), (ax - 5, ay + 1), (ax + 5, ay + 1)], fill=EMERALD_ACCENT)
        cdraw.line([(ax - 8, ay + 11), (ax + 8, ay + 11)], fill=EMERALD_ACCENT, width=2)

        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=24, fill=255)
        im.paste(card, (0, 0), mask)
        im.save(ASSETS_DIR / "cards" / fname, optimize=True)

    en_specs = [
        ("fmt-sqlite.png", "SQLite (UTF-8)", "191 MB · FTS5", "Plain UTF-8 Arabic text with full-text", "FTS5 search, anthologies & feelings", "diwan-al-arab-plain.db.xz", "db", (86, 172, 214, 255)),
        ("fmt-jsonl.png", "Streaming JSONL", "167 MB · Zstd", "One JSON record per poem, verse, or", "feeling for constant-RAM streaming", "poems.jsonl.zst", "jsonl", EMERALD_ACCENT),
        ("fmt-parquet.png", "Apache Parquet", "163 MB · Zstd", "High-speed Zstd columnar storage for", "DuckDB analytics & Hugging Face ML", "poems.parquet", "parquet", (186, 138, 232, 255)),
        ("fmt-json.png", "JSON by Era", "163 MB · 13 Eras", "Partitioned JSON arrays across 13", "literary eras + 16 curated anthologies", "poems-by-era-json.tar.zst", "json", GOLD_BRIGHT),
        ("fmt-csv.png", "CSV & SQL DDL", "153 MB · DDL", "Standard CSV tables paired with ready", "PostgreSQL & MySQL schemas & loaders", "poems.csv.zst", "csv", (230, 152, 98, 255)),
        ("fmt-text.png", "Plain Text Corpus", "149 MB · LLM", "Clean formatted Arabic poetry corpus", "for LLM pretraining, NLP & RAG", "corpus-plain-text.txt.zst", "text", (116, 204, 156, 255)),
    ]

    for fname, title, badge, l1, l2, asset_file, icon_kind, accent in en_specs:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        card = Image.new("RGBA", (w, h), BG_DARK)
        cdraw = ImageDraw.Draw(card)
        cdraw.rounded_rectangle([1, 1, w - 2, h - 2], radius=24, fill=BG_CARD_ALT, outline=(212, 175, 106, 135), width=2)
        cdraw.line([(36, 2), (w - 36, 2)], fill=accent, width=4)

        # Icon box top-left + Title
        cdraw.rounded_rectangle([24, 24, 74, 74], radius=14, fill=BG_PILL, outline=GOLD_MUTED, width=1)
        draw_card_icon(cdraw, icon_kind, 49, 49, GOLD_BRIGHT)
        cdraw.text((90, 49), title, font=F_EN_H2, fill=CREAM_TEXT, anchor="lm")

        # Badge pill top-right
        cdraw.rounded_rectangle([w - 166, 28, w - 24, 68], radius=20, fill=BG_PILL, outline=GOLD_MUTED, width=1)
        cdraw.text((w - 95, 48), badge, font=F_MONO_SM, fill=GOLD_BRIGHT, anchor="mm")

        # Description lines
        cdraw.text((26, 112), l1, font=F_EN_BODY, fill=MUTED_TEXT, anchor="lm")
        cdraw.text((26, 144), l2, font=F_EN_BODY, fill=MUTED_TEXT, anchor="lm")

        # Footer
        cdraw.line([(24, 192), (w - 24, 192)], fill=GOLD_LINE, width=1)
        cdraw.text((26, 219), asset_file, font=F_MONO, fill=GOLD_MAIN, anchor="lm")
        ax, ay = w - 36, 219
        cdraw.line([(ax, ay - 9), (ax, ay + 5)], fill=EMERALD_ACCENT, width=2)
        cdraw.polygon([(ax, ay + 8), (ax - 5, ay + 1), (ax + 5, ay + 1)], fill=EMERALD_ACCENT)
        cdraw.line([(ax - 8, ay + 11), (ax + 8, ay + 11)], fill=EMERALD_ACCENT, width=2)

        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=24, fill=255)
        im.paste(card, (0, 0), mask)
        im.save(ASSETS_DIR / "cards" / "en" / fname, optimize=True)


def make_split_badge(
    out_path: Path,
    w: int,
    h: int,
    right_ar: str,
    left_val: str,
    left_is_ar: bool = False,
    accent_bg=(28, 86, 67, 255),
) -> None:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    panel = Image.new("RGBA", (w, h), (14, 27, 23, 255))
    pdraw = ImageDraw.Draw(panel)

    split_x = int(w * 0.40)
    pdraw.rectangle([0, 0, split_x, h], fill=accent_bg)
    pdraw.line([(split_x, 0), (split_x, h)], fill=GOLD_MAIN, width=2)
    draw_diamond(pdraw, split_x, h // 2, 5, fill=GOLD_BRIGHT)

    radius = h // 2 - 2
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    im.paste(panel, (0, 0), mask)

    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=radius, outline=GOLD_MAIN, width=2)

    is_tall = h >= 52
    f_r = F_AR_BADGE if is_tall else F_AR_BADGE_SM
    f_l = (F_AR_BADGE if is_tall else F_AR_BADGE_SM) if left_is_ar else (F_MONO_BADGE if is_tall else F_MONO_SM)

    # Small diamond on right edge
    draw_diamond(draw, w - 18, h // 2, 4, fill=GOLD_MAIN)
    draw.text(((split_x + w - 24) // 2, h // 2), right_ar, font=f_r, fill=CREAM_TEXT, anchor="mm", direction="rtl")
    if left_is_ar:
        draw.text((split_x // 2, h // 2), left_val, font=f_l, fill=GOLD_BRIGHT, anchor="mm", direction="rtl")
    else:
        draw.text((split_x // 2, h // 2), left_val, font=f_l, fill=GOLD_BRIGHT, anchor="mm")

    im.save(out_path, optimize=True)


def build_badges() -> None:
    bdir = ASSETS_DIR / "badges"
    bdir.mkdir(parents=True, exist_ok=True)

    # Hero badges (h=56)
    make_split_badge(bdir / "hero-release.png", 325, 56, "الإصدار الرسمي", "v2.0.0", accent_bg=(134, 98, 44, 255))
    make_split_badge(bdir / "hero-formats.png", 497, 56, "الصيغ القياسية", "SQLite · Parquet · JSONL", accent_bg=(26, 84, 65, 255))
    make_split_badge(bdir / "hero-workflow.png", 343, 56, "البناء والتحقّق", "GitHub Actions", accent_bg=(26, 84, 65, 255))
    make_split_badge(bdir / "hero-license.png", 336, 56, "رخصة مفتوحة", "MIT · Croissant", accent_bg=(134, 98, 44, 255))

    # Stat badges (h=44)
    make_split_badge(bdir / "stat-verses.png", 281, 44, "الأبيات", "٥٬٦٣٣٬٦٩٠", left_is_ar=True)
    make_split_badge(bdir / "stat-poems.png", 265, 44, "القصائد", "٣٣٩٬٧٣٣", left_is_ar=True)
    make_split_badge(bdir / "stat-poets.png", 273, 44, "الشعراء", "١٧٬٢٤٥", left_is_ar=True)
    make_split_badge(bdir / "stat-eras.png", 245, 44, "العصور", "١٣ عصراً", left_is_ar=True)
    make_split_badge(bdir / "stat-meters.png", 255, 44, "البحور", "٤٧ بحراً", left_is_ar=True)
    make_split_badge(bdir / "stat-feelings.png", 271, 44, "المشاعر", "١٢٧ شعوراً", left_is_ar=True)
    make_split_badge(bdir / "stat-collections.png", 275, 44, "المختارات", "١٦ مختارة", left_is_ar=True)

    # Download & Footer badges
    make_split_badge(bdir / "dl-all.png", 298, 56, "جميع الملفات", "21 Assets")
    make_split_badge(bdir / "dl-sqlite.png", 339, 56, "قاعدة SQLite", ".db.xz · FTS5")
    make_split_badge(bdir / "dl-parquet.png", 355, 56, "ملفات Parquet", "PyArrow · Zstd")
    make_split_badge(bdir / "dl-jsonl.png", 340, 56, "ملفات JSONL", "Stream · Zstd")

    make_split_badge(bdir / "footer-release.png", 265, 44, "إصدار الديوان", "v2.0.0", accent_bg=(134, 98, 44, 255))
    make_split_badge(bdir / "footer-license.png", 255, 44, "الترخيص المفتوح", "MIT", accent_bg=(26, 84, 65, 255))
    make_split_badge(bdir / "footer-dev.png", 290, 44, "تطوير وإشراف", "hzifa33.com", accent_bg=(26, 84, 65, 255))


if __name__ == "__main__":
    build_hero_banner()
    build_social_preview()
    build_schema_diagram()
    build_formats_showcase()
    build_format_cards()
    build_badges()
    print("All Diwan Al-Arab visual assets generated successfully!")
