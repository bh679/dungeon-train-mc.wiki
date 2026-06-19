#!/usr/bin/env python3
"""
Render schematic mock-ups of the paginated NarrativeDeathScreen, one PNG per page,
for the Death-Screen wiki page. NOT in-game screenshots — these mirror the draw
logic (palette, geometry, on-screen text) of
  src/main/java/games/brennan/dungeontrain/client/NarrativeDeathScreen.java
so the wiki stays faithful without having to die six times on camera through the
slow cross-fades. Example stat values + narration are illustrative.

Output: wiki/images/death-screen/*.png (embedded by the wiki).
Re-run after a layout change:  python3 tools/render-death-screens.py
Requires: Pillow  (pip install Pillow) + any TrueType font (see FONT_REG).
"""

import os
from PIL import Image, ImageDraw, ImageFont

# ---- Canvas (logical GUI space; the real screen is wider, content is fixed-width) ----
W, H = 600, 340
SCALE = 2.5                      # raster multiplier → 1500×850 PNGs
ASCENT = 7                      # convert MC top-left text y → SVG baseline y
OUT = os.path.join(os.path.dirname(__file__), "..", "images", "death-screen")

# ---- Palette (ARGB, copied verbatim from NarrativeDeathScreen) ----
OVERLAY        = 0xF2090A0D
TILE_BG        = 0x14FFFFFF
TILE_BORDER    = 0x33D6C496
VALUE          = 0xFFE6D6B0
LABEL          = 0xFF9A8F74
QUESTION       = 0xFFE0B56A
NARR           = 0xFFC7BDA7
KICKER         = 0xFF8A7C60
SUBLINE        = 0xFF948A70
RED            = 0xFFFF5555
RAIL           = 0xFF43454E
INF            = 0xFF5A5C66
SLOT_BG        = 0xFF211E1A
SLOT_LIGHT     = 0xFF3A352D
SLOT_DARK      = 0xFF100E0B
CHIP_RB_BORDER = 0xFF34503A
CHIP_RB_TEXT   = 0xFF7FAE84
CHIP_LV_BORDER = 0xFF2A2D33
CHIP_LV_TEXT   = 0xFF8A909A
BTN_BG         = 0xFF585B5E
BTN_LIGHT      = 0xFF76797D
BTN_DARK       = 0xFF1E1F21
BTN_TEXT       = 0xFFEAEAEA
BTN_PRI_BG     = 0xFF3C6B41
BTN_PRI_LIGHT  = 0xFF5C9162
SCORE_BG       = 0xFF1A1813
SCORE_BORDER   = 0xFF4A443C
SCORE_TEXT     = 0xFFCDBB95
BRAND          = 0xFF7A828C
CHIP_FILL      = 0x66000000
BACK_ARROW     = 0xFF8A909A
CAR_BODY       = 0xFF33353E
CAR_WINDOW     = 0xFF14151A
# proposed-feature accent (advancement gold/purple chrome)
ACCENT_HINT    = 0xFFB07CC6

def _first(paths, default=None):
    for p in paths:
        if os.path.exists(p):
            return p
    return default

FONT_REG = _first([
    "/opt/anaconda3/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Geneva.ttf",
])
FONT_BOLD = _first([
    "/opt/anaconda3/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
], FONT_REG)

# Page background = OVERLAY composited over black (the no-photo fallback look).
def _over(argb, base):
    a = ((argb >> 24) & 0xFF) / 255.0
    r = (argb >> 16) & 0xFF; g = (argb >> 8) & 0xFF; b = argb & 0xFF
    br, bg_, bb = base
    return (round(r*a + br*(1-a)), round(g*a + bg_*(1-a)), round(b*a + bb*(1-a)))

BG_RGB = _over(OVERLAY, (0, 0, 0))

def hexc(argb, base=BG_RGB):
    """ARGB → #rrggbb, alpha composited over the page background."""
    r, g, b = _over(argb, base)
    return f"#{r:02x}{g:02x}{b:02x}"

def alpha_of(argb):
    return ((argb >> 24) & 0xFF) / 255.0

# ---- Raster primitives (Pillow backend) ----
S = SCALE   # render multiplier (logical px → image px)
_ANCHOR = {"start": "la", "middle": "ma", "end": "ra"}   # PIL: horizontal + ascender-top

def _rgb(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))

def _blend(fg, bg, a):
    return tuple(round(fg[i] * a + bg[i] * (1 - a)) for i in range(3))

class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (round(W * S), round(H * S)), _rgb(hexc(OVERLAY, (0, 0, 0))))
        self.d = ImageDraw.Draw(self.img)
        self._f = {}
    def _font(self, size, weight):
        key = (size, weight)
        if key not in self._f:
            self._f[key] = ImageFont.truetype(FONT_BOLD if weight == "bold" else FONT_REG, round(size * S))
        return self._f[key]
    def rect(self, x, y, w, h, fill, opacity=1.0):
        col = _rgb(fill)
        if opacity < 1.0:
            col = _blend(col, BG_RGB, opacity)
        x0, y0 = round(x * S), round(y * S)
        x1, y1 = max(round((x + w) * S) - 1, x0), max(round((y + h) * S) - 1, y0)
        self.d.rectangle([x0, y0, x1, y1], fill=col)
    def border(self, x, y, w, h, color, t=1.0):
        self.rect(x, y, w, t, color); self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color); self.rect(x + w - t, y, t, h, color)
    def text(self, x, y_top, s, color, anchor="start", size=9, weight="normal", opacity=1.0, italic=False):
        col = _rgb(color)
        if opacity < 1.0:
            col = _blend(col, BG_RGB, opacity)
        self.d.text((round(x * S), round(y_top * S)), s, fill=col,
                    font=self._font(size, weight), anchor=_ANCHOR[anchor])
    def save(self, path):
        self.img.save(path)

# ---- Shared geometry (mirrors the Java constants) ----
CONTENT_W = min(360, W - 40)
CX = W // 2
LEFT = CX - CONTENT_W // 2
ROW_Y = H - 28
LH = 11   # font lineHeight(9) + 2

def kicker(c, y, label):
    c.text(CX, y, label, hexc(KICKER), "middle")
    return y + 14

def train(c, y, advance, total_pages):
    """The train fading into the dark — solid carriages grow with the page index."""
    rail_y = y + 30
    c.rect(LEFT + 2, rail_y, CONTENT_W - 4, 2, hexc(RAIL))
    car_w, car_h, gap = 22, 14, 4
    spacing = car_w + gap
    start_x = LEFT + 6
    right_edge = LEFT + CONTENT_W - 14
    slots = max(1, (right_edge - start_x) // spacing)
    last = advance >= total_pages - 1
    full = slots
    solid = (round(1 + (full - 1) * advance / (total_pages - 1)) if total_pages > 1 else full)
    solid = max(1, min(solid, full))
    for i in range(solid):
        cxp = start_x + i * spacing
        if cxp + car_w > right_edge:
            break
        c.rect(cxp, rail_y - car_h, car_w, car_h, hexc(CAR_BODY))
        c.rect(cxp, rail_y - car_h, car_w, 2, hexc(RED))
        c.rect(cxp + 4, rail_y - car_h + 4, 5, 5, hexc(CAR_WINDOW))
        c.rect(cxp + 13, rail_y - car_h + 4, 5, 5, hexc(CAR_WINDOW))
    if not last:
        tail = [(CAR_BODY, 0.50), (0xFF2B2C33, 0.30), (0xFF24252B, 0.15)]
        fade_x = start_x + solid * spacing
        for j, (col, op) in enumerate(tail):
            cxp = fade_x + j * spacing
            fw = min(cxp + car_w, right_edge)
            if fw <= cxp:
                break
            fh = max(5, car_h - 2 - j * 3)
            c.rect(cxp, rail_y - fh, fw - cxp, fh, hexc(col), op)
    c.text(LEFT + CONTENT_W - 12, rail_y - 8, "∞", hexc(INF))  # ∞
    return y + 46

def lines(c, y, rows, color, size=9, gap_before=0, italic=False):
    y += gap_before
    for row in rows:
        c.text(CX, y, row, color, "middle", size=size, italic=italic)
        y += LH
    return y

def question(c, y, rows):
    return lines(c, y, rows, hexc(QUESTION), gap_before=2) + 2 if rows else y

def narration(c, y, rows):
    return lines(c, y, rows, hexc(NARR), gap_before=4) if rows else y

def cell(c, center_x, y, value, label, cw=96):
    ch = 26
    x = center_x - cw // 2
    c.rect(x, y, cw, ch, hexc(TILE_BG))
    c.border(x, y, cw, ch, hexc(TILE_BORDER))
    c.text(center_x, y + 4, value, hexc(VALUE), "middle")
    c.text(center_x, y + 4 + 9 + 1, label, hexc(LABEL), "middle")

def bevel(c, x, y, w, h, label, bg, light, dark, txt):
    c.rect(x, y, w, h, hexc(bg))
    c.rect(x, y, w, 2, hexc(light)); c.rect(x, y, 2, h, hexc(light))
    c.rect(x, y + h - 2, w, 2, hexc(dark)); c.rect(x + w - 2, y, 2, h, hexc(dark))
    c.text(x + w // 2, y + (h - 9) // 2 + 1, label, hexc(txt), "middle")

def chip(c, x, y, label, border, txt):
    w, h = len(label) * 5 + 16, 14
    c.rect(x, y, w, h, hexc(CHIP_FILL))
    c.border(x, y, w, h, hexc(border))
    c.text(x + 8, y + (h - 9) // 2 + 1, label, hexc(txt))
    return w

def top_bar(c):
    c.text(12, 10, "dungeon train", hexc(BRAND))
    leave = "leave the line"
    reboard = "reboard"
    leave_w = len(leave) * 5 + 16
    reboard_w = len(reboard) * 5 + 16
    leave_x = W - 10 - leave_w
    reboard_x = leave_x - 6 - reboard_w
    chip(c, leave_x, 8, leave, CHIP_LV_BORDER, CHIP_LV_TEXT)
    chip(c, reboard_x, 8, reboard, CHIP_RB_BORDER, CHIP_RB_TEXT)

def footer(c, show_continue=True, show_back=True, platform=False):
    if show_continue:
        bevel(c, W // 2 - 60, ROW_Y, 120, 18, "Continue", BTN_BG, BTN_LIGHT, BTN_DARK, BTN_TEXT)
    if show_back:
        ax = W // 2 - (110 if platform else 60) - 22
        c.text(ax, ROW_Y + 5, "←", hexc(BACK_ARROW))  # ←

def loadout(c, y, weapon_label, slots_filled):
    SLOT, gap = 18, 6
    n = 5
    row_w = n * SLOT + (n - 1) * gap
    sx = LEFT + (CONTENT_W - row_w) // 2
    icons = ["sword", "helm", "chest", "legs", "boots"]
    for i in range(n):
        x = sx + i * (SLOT + gap)
        c.rect(x, y, SLOT, SLOT, hexc(SLOT_BG))
        c.rect(x, y, SLOT, 1, hexc(SLOT_DARK)); c.rect(x, y, 1, SLOT, hexc(SLOT_DARK))
        c.rect(x, y + SLOT - 1, SLOT, 1, hexc(SLOT_LIGHT)); c.rect(x + SLOT - 1, y, 1, SLOT, hexc(SLOT_LIGHT))
        if slots_filled[i]:
            # abstract item glyph (real screen renders the actual ItemStack)
            c.rect(x + 4, y + 4, SLOT - 8, SLOT - 8, hexc(0xFF6E6457))
            c.border(x + 4, y + 4, SLOT - 8, SLOT - 8, hexc(0xFF9a8f74))

# ---------------------------------------------------------------- pages

TOTAL = 6  # fall, deeds, gear, lives, 1×survey, platform

def page_fall():
    c = Canvas(); top_bar(c)
    y = 40
    c.text(CX, y, "You fell from a high place", hexc(KICKER), "middle"); y += 14 + 3
    y = train(c, y, 0, TOTAL)
    y = question(c, y, ["Was the height worth the view?"])
    y = narration(c, y, ["The rails ran out beneath you, and for a moment",
                         "the dark was very wide."])
    y += 10
    third = CONTENT_W // 3
    cell(c, LEFT + third // 2, y, "37", "carriage")
    cell(c, LEFT + third + third // 2, y, "4,120 m", "distance")
    cell(c, LEFT + 2 * third + third // 2, y, "18:42", "time aboard")
    footer(c, show_back=False)
    return c

def page_deeds():
    c = Canvas(); top_bar(c)
    y = kicker(c, 40, "the deeds")
    y = train(c, y, 1, TOTAL)
    y = question(c, y, ["Who did you become out there?"])
    y = narration(c, y, ["Twelve passengers crossed your path. Three you", "called friend."])
    y += 10
    reserve = 72
    grid_left = LEFT + reserve          # friend → portrait on the left
    grid_w = CONTENT_W - reserve
    third = grid_w // 3
    cw = min(96, third - 8)
    cell(c, grid_left + third // 2, y, "84", "mobs felled", cw)
    cell(c, grid_left + third + third // 2, y, "12", "passengers met", cw)
    cell(c, grid_left + 2 * third + third // 2, y, "2", "slain", cw)
    y2 = y + 30
    cell(c, grid_left + third // 2, y2, "3", "befriended", cw)
    cell(c, grid_left + third + third // 2, y2, "1,240", "damage dealt", cw)
    cell(c, grid_left + 2 * third + third // 2, y2, "410", "damage taken", cw)
    # befriended-PlayerMob portrait (abstract; real screen renders the entity)
    px = LEFT
    feet = y2 + 26
    head = y - 2
    c.rect(px + 22, head, 20, 20, hexc(0xFF514a40))           # head
    c.rect(px + 16, head + 22, 32, feet - head - 22, hexc(0xFF3b362e))  # body
    c.border(px + 16, head, 32, feet - head, hexc(CHIP_LV_BORDER))
    c.text(px + 32, feet + 2, "Wba", hexc(VALUE), "middle")
    footer(c)
    return c

def page_gear():
    c = Canvas(); top_bar(c)
    y = kicker(c, 40, "the cargo")
    y = train(c, y, 2, TOTAL)
    y = question(c, y, ["What did you carry into the dark?"])
    y = narration(c, y, ["An iron edge, some borrowed plate, and pockets", "full of other people's stories."])
    y += 8
    loadout(c, y, "weapon", [True, True, True, True, True])
    y += 18 + 10
    cell(c, CX - 52, y, "14", "loot containers")
    cell(c, CX + 52, y, "6", "books read")
    footer(c)
    return c

def page_lives():
    c = Canvas(); top_bar(c)
    y = kicker(c, 40, "all your lives")
    y = train(c, y, 3, TOTAL)
    y = question(c, y, ["The line remembers every ride."])
    y = lines(c, y, ["23 deaths, and still you reboard."], hexc(SUBLINE)) + 2
    y = narration(c, y, ["Across every world, the train has carried you", "a long way from where you started."])
    y += 10
    third = CONTENT_W // 3
    cell(c, LEFT + third // 2, y, "6h 12m", "total aboard")
    cell(c, LEFT + third + third // 2, y, "1,204", "carriages")
    cell(c, LEFT + 2 * third + third // 2, y, "412,000 m", "distance")
    y2 = y + 30
    cell(c, LEFT + third // 2, y2, "23", "deaths")
    cell(c, LEFT + third + third // 2, y2, "41", "friends made")
    cell(c, LEFT + 2 * third + third // 2, y2, "88", "books read")
    footer(c)
    return c

def page_survey():
    c = Canvas(); top_bar(c)
    y = kicker(c, 40, "the creator's ledger")
    y = train(c, y, 4, TOTAL)
    y = narration(c, y, ["Before the train carries you back into the dark, the",
                         "line's creator keeps a ledger — not of carriages,",
                         "but of the travellers who ride."])
    y += 6
    y = question(c, y, ["How likely are you to recommend this game?"])
    y += 4
    n, tile, gap = 11, 22, 4
    row_w = n * tile + (n - 1) * gap
    sx = CX - row_w // 2
    for i in range(n):
        tx = sx + i * (tile + gap)
        sel = (i == 9)
        c.rect(tx, y, tile, tile, hexc(BTN_PRI_BG if sel else SCORE_BG))
        c.border(tx, y, tile, tile, hexc(BTN_PRI_LIGHT if sel else SCORE_BORDER))
        c.text(tx + tile // 2, y + (tile - 9) // 2 + 1, str(i),
               "#ffffff" if sel else hexc(SCORE_TEXT), "middle")
    y += tile + 8
    box_w = 256
    c.rect(CX - box_w // 2, y, box_w, 16, hexc(0xFF000000), 0.45)
    c.border(CX - box_w // 2, y, box_w, 16, hexc(0xFF5a5c66))
    c.text(CX - box_w // 2 + 4, y + 4, "explain your answer above", hexc(0xFF6a6a6a), italic=True)
    footer(c)
    return c

def page_platform():
    c = Canvas(); top_bar(c)
    y = kicker(c, 40, "the platform")
    y = train(c, y, 5, TOTAL)
    y = question(c, y, ["Will you board again?"])
    y = narration(c, y, ["The platform is empty but for the hum of the rails,", "and a door already open."])
    y += 6
    y = lines(c, y, ["— here lies a passenger who rode 412 km —"], hexc(SUBLINE), italic=True)
    y += 14
    bevel(c, CX - 90, y, 180, 22, "Board anew", BTN_PRI_BG, BTN_PRI_LIGHT, BTN_DARK, 0xFFFFFFFF)
    y += 22 + 8
    bevel(c, CX - 58, y, 116, 15, "Leave the line", BTN_BG, BTN_LIGHT, BTN_DARK, BTN_TEXT)
    footer(c, show_continue=False, platform=True)
    return c

# ---------------------------------------------------------------- proposed feature

def page_accolades():
    """PROPOSED: a new 'the accolades' page (this-life advancements + View all button)."""
    c = Canvas(); top_bar(c)
    y = 40
    c.text(CX, 24, "PROPOSED — new page", hexc(ACCENT_HINT), "middle", size=8, weight="bold")
    c.text(CX, y, "the accolades", hexc(KICKER), "middle"); y += 14
    y = train(c, y, 4, 7)
    y = question(c, y, ["What did you earn this life?"])
    y = narration(c, y, ["Four milestones fell to you on this run alone —",
                         "framed by tier, the same as the L-screen."])
    y += 12
    # a tidy list of advancements earned this run: tier-framed icon + full name.
    items = [("Far Afield", "task"), ("The Denamed", "task"),
             ("Reboarder", "goal"), ("Murderous Intent", "goal")]
    icon, row_h, list_w = 18, 22, 230
    lx = CX - list_w // 2
    for i, (name, tier) in enumerate(items):
        ry = y + i * row_h
        frame = {"task": 0xFF4A443C, "goal": 0xFFB6892E, "challenge": 0xFF8A4FB0}[tier]
        c.rect(lx, ry, icon, icon, hexc(SLOT_BG))
        c.border(lx, ry, icon, icon, hexc(frame), 1.5)
        c.rect(lx + 4, ry + 4, icon - 8, icon - 8, hexc(0xFF6E6457))   # abstract icon
        c.text(lx + icon + 10, ry + (icon - 9) // 2, name, hexc(VALUE), "start")
        c.text(lx + list_w, ry + (icon - 9) // 2, tier, hexc(LABEL), "end", size=8)
    y += len(items) * row_h + 12
    # the NEW button — opens the vanilla advancements screen (the 'L' screen)
    bevel(c, CX - 92, y, 184, 18, "View all advancements", BTN_BG, BTN_LIGHT, BTN_DARK, BTN_TEXT)
    footer(c)
    return c

# ---------------------------------------------------------------- flow overview

def flow_overview():
    c = Canvas()
    steps = ["the fall", "the deeds", "the cargo", "all your lives",
             "the creator's\nledger", "the platform"]
    c.text(CX, 78, "page flow", hexc(BRAND), "middle", size=11)
    bw, bh, gap = 78, 40, 10
    total_w = len(steps) * bw + (len(steps) - 1) * gap
    sx = CX - total_w // 2
    y = 168
    for i, s in enumerate(steps):
        x = sx + i * (bw + gap)
        last = (i == len(steps) - 1)
        bg = BTN_PRI_BG if last else SLOT_BG
        c.rect(x, y, bw, bh, hexc(bg))
        c.border(x, y, bw, bh, hexc(TILE_BORDER))
        for li, ln in enumerate(s.split("\n")):
            c.text(x + bw // 2, y + bh // 2 - 6 + li * 11, ln, hexc(VALUE), "middle")
        if not last:
            ax = x + bw + gap // 2
            c.text(ax, y + bh // 2 - 5, "›", hexc(KICKER), "middle", size=14)
    # proposed insertion marker between 'all your lives' and 'the creator's ledger'
    ins_x = sx + 4 * (bw + gap) - gap // 2
    c.rect(ins_x - 40, y + bh + 18, 80, 26, hexc(0xFF241b2b))
    c.border(ins_x - 40, y + bh + 18, 80, 26, hexc(ACCENT_HINT))
    c.text(ins_x, y + bh + 18 + 6, "the accolades", hexc(ACCENT_HINT), "middle", size=8, weight="bold")
    c.text(ins_x, y + bh + 18 + 16, "(proposed)", hexc(ACCENT_HINT), "middle", size=7)
    c.text(ins_x, y + bh + 6, "↓", hexc(ACCENT_HINT), "middle", size=12)
    return c

# ---------------------------------------------------------------- main

PAGES = {
    "page-1-fall": page_fall,
    "page-2-deeds": page_deeds,
    "page-3-cargo": page_gear,
    "page-4-lives": page_lives,
    "page-5-ledger": page_survey,
    "page-6-platform": page_platform,
    "proposed-accolades": page_accolades,
    "flow-overview": flow_overview,
}

def main():
    os.makedirs(OUT, exist_ok=True)
    if FONT_REG is None:
        raise SystemExit("No usable TrueType font found — edit FONT_REG candidates.")
    for name, fn in PAGES.items():
        png_path = os.path.join(OUT, name + ".png")
        fn().save(png_path)
        print("wrote", os.path.relpath(png_path))

if __name__ == "__main__":
    main()
