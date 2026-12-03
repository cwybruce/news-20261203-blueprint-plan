#!/usr/bin/env python3
"""Draw entry.png for make.fun news-image-20261203.

Concept: "blueprint-plan" -- an architectural blueprint of "The World
Today". The page is a floor plan whose six rooms are world regions; each
room is annotated with its stories as dimension labels and callouts.
A blueprint-style title block sits at bottom right.

All 36 stories are dated 3 December 2026 (verified against the news list
compiled 2026-12-03 from Reuters + aggregators, plus two extra Latin
America items verified by web search the same day).

Rendered locally with PIL only. Deterministic: same input -> same bytes
(PNG written with fixed settings; no timestamps in the image data).
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BLUE = (22, 70, 127)          # blueprint paper
BLUE_GRID = (29, 82, 144)     # faint minor grid
BLUE_GRID_MAJOR = (36, 94, 158)  # major grid
WHITE = (255, 255, 255)
WHITE_DIM = (205, 222, 240)   # secondary white-blue
WHITE_FAINT = (150, 180, 210)  # tertiary lines
INK_SOFT = (235, 242, 250)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_TITLE = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_MONO = os.path.join(FONT_DIR, "DejaVuSansMono.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- stories
# (number, headline) -- every headline is a 3 Dec 2026 story, shortened
# to fit two lines at 13px in a 268px column. Numbers are global 01..36.
ROOMS = [
    ("ROOM 01", "NORTH AMERICA", True, [
        (1, "Warren Buffett dies aged 96; Obama and Clinton lead tributes"),
        (2, "US Senate votes unanimously to publish more Epstein files"),
        (3, "Judge approves Epstein estate's $35m settlement for victims"),
        (4, "Supreme Court divided over assault-style rifle bans"),
        (5, "Trump gives 'full and complete' pardon to boxer Joe Louis"),
        (6, "Tesla scraps AI4.5 chip over memory-bandwidth issues"),
    ]),
    ("ROOM 02", "EUROPE", False, [
        (7, "UK electric-car sales hit record 34.3% share in November"),
        (8, "Germany plans \u20ac6.7bn space-defence package"),
        (9, "Nobel Peace Prize body chief will not get a new term"),
        (10, "French investigators inspect Sarkozy's office in World Cup inquiry"),
        (11, "Swiss court sentences ex-Belarus officer for enforced disappearance"),
        (12, "Dutch PM calls proposed US chip-export limits 'very unwise'"),
    ]),
    ("ROOM 03", "MIDDLE EAST", False, [
        (13, "Brent $95.53 as two tankers ablaze after Hormuz sea-mine strike"),
        (14, "Loud boom in Riyadh; coalition says it downed Houthi drones"),
        (15, "UAE withdraws from the Sudan Quad mediation group"),
        (16, "Israeli troops demolish six settler outposts in the West Bank"),
        (17, "Israel says first Arrow 4 interceptor test flight succeeded"),
        (18, "Trump clears Syria to receive US military assistance"),
    ]),
    ("ROOM 04", "ASIA-PACIFIC", False, [
        (19, "South Korea court upholds 5-year term for ex-first lady Kim Keon Hee"),
        (20, "Kim Jong Un meets Xi in Beijing, pledges closer ties"),
        (21, "Japan services PMI slows to 6-month low of 50.9"),
        (22, "Asian shares extend gains to a sixth day"),
        (23, "Thai court upholds Thaksin's royal-defamation acquittal"),
        (24, "DayOne cuts ties with MegaSpeed after US chip curbs"),
    ]),
    ("ROOM 05", "AFRICA", False, [
        (25, "Migrant boat capsizes off Mauritania; at least 224 feared dead"),
        (26, "Gunmen kill more than 40 in Nigeria village raids"),
        (27, "South Africa probes funeral-parlour fraud; 122 bodies found"),
        (28, "Senegal's Faye threatens to dissolve parliament in budget row"),
        (29, "An-26 plane crashes in eastern Libya"),
        (30, "Senegal asks TikTok to remove migrant-boat content"),
    ]),
    ("ROOM 06", "LATIN AMERICA", False, [
        (31, "Brazil GDP shrank 0.4% in Q3, first fall since 2021"),
        (32, "Mercosur summit opens in Montevideo; chair passes to Argentina"),
        (33, "Haiti reopens main hospital after gunfire halted earlier tries"),
        (34, "Chile judge frees French athletes held over geoglyph pose"),
        (35, "Mexico lawmakers camp inside electoral body; protests planned"),
        (36, "Floods swamp southern California and northern Mexico"),
    ]),
]

TOTAL_STORIES = sum(len(r[3]) for r in ROOMS)
assert TOTAL_STORIES == 36, TOTAL_STORIES


# ---------------------------------------------------------------- helpers
def wrap_text(draw, text, fnt, max_width):
    """Greedy word wrap measured in pixels; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill=WHITE):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def draw_arrow(draw, x1, y1, x2, y2, fill=WHITE, width=1):
    """Line with small arrowheads at both ends (dimension-line style)."""
    draw.line([(x1, y1), (x2, y2)], fill=fill, width=width)
    for (x, y, dx) in ((x1, y1, 1), (x2, y2, -1)):
        draw.line([(x, y), (x + dx * 6, y - 3)], fill=fill, width=width)
        draw.line([(x, y), (x + dx * 6, y + 3)], fill=fill, width=width)


# ---------------------------------------------------------------- canvas
def build():
    img = Image.new("RGB", (W, H), BLUE)
    d = ImageDraw.Draw(img)

    # faint blueprint grid
    for x in range(0, W + 1, 32):
        col = BLUE_GRID_MAJOR if x % 128 == 0 else BLUE_GRID
        d.line([(x, 0), (x, H)], fill=col, width=1)
    for y in range(0, H + 1, 32):
        col = BLUE_GRID_MAJOR if y % 128 == 0 else BLUE_GRID
        d.line([(0, y), (W, y)], fill=col, width=1)

    # double outer frame
    d.rectangle([14, 14, 1009, 1009], outline=WHITE, width=3)
    d.rectangle([22, 22, 1001, 1001], outline=WHITE_FAINT, width=1)

    # registration crosses at the four corners, just inside the frame
    for (cx, cy) in ((14, 14), (1009, 14), (14, 1009), (1009, 1009)):
        d.line([(cx - 8, cy), (cx + 8, cy)], fill=WHITE, width=1)
        d.line([(cx, cy - 8), (cx, cy + 8)], fill=WHITE, width=1)

    # ---------------------------------------------------------- header
    f_kicker = font(F_MONO, 13)
    f_title = font(F_TITLE, 46)
    f_date = font(F_BOLD, 30)
    f_sub = font(F_MONO, 13)

    d.text((34, 34), "MAKE.FUN  ·  NEWS-IMAGE-20261203  ·  SHEET 01 / 01",
           font=f_kicker, fill=WHITE_DIM)
    d.text((32, 56), "THE WORLD TODAY", font=f_title, fill=WHITE)
    d.text((688, 36), "3 DECEMBER 2026", font=f_date, fill=WHITE)
    d.text((688, 74), "THURSDAY  ·  ONE DAY'S NEWS",
           font=f_kicker, fill=WHITE_DIM)
    d.text((34, 106),
           "AN ARCHITECTURAL BLUEPRINT OF ONE DAY'S NEWS  —  36 STORIES  ·  6 REGIONS  ·  ALL DATED 3 DEC 2026",
           font=f_sub, fill=WHITE_DIM)
    d.line([(24, 126), (1000, 126)], fill=WHITE, width=2)
    d.line([(24, 130), (1000, 130)], fill=WHITE_FAINT, width=1)

    # ---------------------------------------------------------- floor plan
    col_x = [24, 352, 680]
    row_y = [138, 512]
    room_w, room_h = 320, 364
    f_room = font(F_BOLD, 16)
    f_room_no = font(F_MONO, 12)
    f_count = font(F_MONO, 12)
    f_story = font(F_REG, 13)
    f_num = font(F_MONO, 11)
    f_dim = font(F_MONO, 11)

    for idx, (room_no, region, is_lead, stories) in enumerate(ROOMS):
        x0 = col_x[idx % 3]
        y0 = row_y[idx // 3]
        x1 = x0 + room_w
        y1 = y0 + room_h

        # walls (thick white outline)
        d.rectangle([x0, y0, x1, y1], outline=WHITE, width=2)
        # inner hairline
        d.rectangle([x0 + 5, y0 + 5, x1 - 5, y1 - 5],
                    outline=WHITE_FAINT, width=1)

        # room label: number tag + name, sitting on the top wall
        tag = room_no + "  ·  " + region
        d.rectangle([x0 + 10, y0 - 1, x0 + 10 + d.textlength(tag, font=f_room) + 16,
                     y0 + 24], fill=BLUE, outline=WHITE, width=1)
        d.text((x0 + 18, y0 + 3), tag, font=f_room, fill=WHITE)

        # lead-room marker
        if is_lead:
            d.text((x0 + 12, y0 + 28), "\u2605  LEAD STORY OF THE DAY",
                   font=f_num, fill=WHITE_DIM)

        # stories
        sy = y0 + 30 + (16 if is_lead else 0)
        text_x = x0 + 44
        max_w = x1 - 14 - text_x
        for num, headline in stories:
            lines = wrap_text(d, headline, f_story, max_w)
            if len(lines) > 2:  # keep every story to two lines max
                lines = lines[:2]
                while (d.textlength(lines[1] + " \u2026", font=f_story) > max_w
                       and len(lines[1]) > 4):
                    lines[1] = lines[1].rsplit(" ", 1)[0]
                lines[1] = lines[1] + " \u2026"
            # number tag box
            tag_txt = "%02d" % num
            d.rectangle([x0 + 12, sy + 1, x0 + 34, sy + 16],
                        outline=WHITE, width=1)
            d.text((x0 + 14, sy + 2), tag_txt, font=f_num, fill=WHITE)
            # leader dot + headline
            d.ellipse([x0 + 37, sy + 6, x0 + 40, sy + 9], fill=WHITE_DIM)
            for li, line in enumerate(lines):
                d.text((text_x, sy + li * 17), line, font=f_story, fill=INK_SOFT)
            sy += len(lines) * 17 + 12

        # bottom dimension line inside the room
        dim_y = y1 - 24
        d.line([(x0 + 12, dim_y), (x1 - 12, dim_y)], fill=WHITE_FAINT, width=1)
        for dx in (x0 + 12, x1 - 12):
            d.line([(dx, dim_y - 4), (dx, dim_y + 4)], fill=WHITE_FAINT, width=1)
        dim_txt = "%d EVENTS  ·  03 DEC 2026" % len(stories)
        draw_centered(d, (x0 + x1) / 2, dim_y + 6, dim_txt, f_dim,
                      fill=WHITE_DIM)

        # door opening: gap in the bottom wall
        door_cx = (x0 + x1) / 2
        d.line([(door_cx - 22, y1), (door_cx + 22, y1)], fill=BLUE, width=4)

    # ---------------------------------------------------------- bottom band
    d.line([(24, 892), (1000, 892)], fill=WHITE, width=2)
    d.line([(24, 896), (1000, 896)], fill=WHITE_FAINT, width=1)

    # compass rose (left)
    cx, cy, r = 78, 950, 28
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=1)
    d.line([(cx, cy - r), (cx, cy + r)], fill=WHITE_FAINT, width=1)
    d.line([(cx - r, cy), (cx + r, cy)], fill=WHITE_FAINT, width=1)
    d.polygon([(cx, cy - r - 6), (cx - 6, cy + 4), (cx + 6, cy + 4)],
              fill=WHITE)
    d.text((cx - 5, cy - r - 22), "N", font=font(F_BOLD, 14), fill=WHITE)
    d.text((cx + r + 10, cy - 8), "NORTH", font=font(F_MONO, 11),
           fill=WHITE_DIM)

    # scale bar
    sb_x, sb_y = 160, 950
    seg = 30
    for i in range(4):
        x_a = sb_x + i * seg
        fill = WHITE if i % 2 == 0 else BLUE
        d.rectangle([x_a, sb_y, x_a + seg, sb_y + 8], fill=fill,
                    outline=WHITE, width=1)
    d.text((sb_x, sb_y + 12), "0", font=f_num, fill=WHITE_DIM)
    d.text((sb_x + 2 * seg - 3, sb_y + 12), "50", font=f_num, fill=WHITE_DIM)
    d.text((sb_x + 4 * seg - 6, sb_y + 12), "100 KM", font=f_num,
           fill=WHITE_DIM)
    d.text((sb_x, sb_y - 18), "SCALE  1 : 1", font=f_num, fill=WHITE_DIM)

    # legend
    lx = 330
    d.text((lx, 912), "LEGEND", font=font(F_BOLD, 12), fill=WHITE)
    d.rectangle([lx, 934, lx + 14, 934 + 12], outline=WHITE, width=1)
    d.text((lx + 2, 935), "01", font=font(F_MONO, 9), fill=WHITE)
    d.text((lx + 20, 933), "NUMBERED STORY  ·  01-36", font=f_num,
           fill=WHITE_DIM)
    d.text((lx, 956), "\u2605", font=font(F_BOLD, 13), fill=WHITE)
    d.text((lx + 20, 956), "LEAD STORY OF THE DAY", font=f_num,
           fill=WHITE_DIM)
    d.line([(lx, 982), (lx + 14, 982)], fill=WHITE, width=2)
    d.text((lx + 20, 976), "WALL  ·  REGION BOUNDARY", font=f_num,
           fill=WHITE_DIM)

    # ------------------------------------------- title block (bottom right)
    tb_x0, tb_y0, tb_x1, tb_y1 = 540, 908, 1000, 996
    rows = [
        ("PROJECT", "THE WORLD \u2014 3 DECEMBER 2026"),
        ("DRAWN", "AI AGENT  ·  SCALE 1:1"),
        ("CHECKED", "\u2014"),
        ("DATE", "03 DEC 2026  ·  SHEET 01 / 01"),
    ]
    row_h = (tb_y1 - tb_y0) // len(rows)
    d.rectangle([tb_x0, tb_y0, tb_x1, tb_y1], outline=WHITE, width=2)
    f_tb_label = font(F_MONO, 11)
    f_tb_val = font(F_BOLD, 14)
    for i, (label, value) in enumerate(rows):
        ry0 = tb_y0 + i * row_h
        ry1 = ry0 + row_h
        if i > 0:
            d.line([(tb_x0, ry0), (tb_x1, ry0)], fill=WHITE, width=1)
        d.line([(tb_x0 + 92, ry0), (tb_x0 + 92, ry1)], fill=WHITE, width=1)
        d.text((tb_x0 + 8, ry0 + (row_h - 12) // 2), label,
               font=f_tb_label, fill=WHITE_DIM)
        d.text((tb_x0 + 102, ry0 + (row_h - 14) // 2), value,
               font=f_tb_val, fill=WHITE)

    # "36 STORIES" tally stamp, rotated? keep horizontal, small, above band
    return img


def main():
    img = build()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    print("wrote %s  %dx%d  %d bytes" % (out, W, H, size))
    assert img.size == (1024, 1024)
    assert size <= 1048576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
