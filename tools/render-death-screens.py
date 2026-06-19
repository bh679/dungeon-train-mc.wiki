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
    def rich(self, cx, y, s, base_argb, max_w, size=9):
        """Centred, word-wrapped text where number-spans (between the U+0001/U+0002
        sentinels, as the screen marks them) are drawn white over the base colour.
        Mirrors NarrativeDeathScreen.styled() + drawCentered(). Returns the y below."""
        font = self._font(size, "normal")
        base = _rgb(hexc(base_argb))
        white = (255, 255, 255)
        space_w = font.getlength(" ")
        max_w_img = max_w * S

        def word_w(word):
            return sum(font.getlength(t) for t, _ in word)

        def draw_line(words_line, yy):
            total = sum(word_w(w) for w in words_line) + space_w * max(0, len(words_line) - 1)
            x = cx * S - total / 2.0
            for wi, word in enumerate(words_line):
                if wi > 0:
                    x += space_w
                for t, wh in word:
                    self.d.text((round(x), round(yy * S)), t, font=font,
                                fill=(white if wh else base), anchor="la")
                    x += font.getlength(t)

        for hard in s.split("\n"):
            words = _to_words(hard)
            cur, cur_w = [], 0.0
            for word in words:
                ww = word_w(word)
                add = ww + (space_w if cur else 0)
                if cur and cur_w + add > max_w_img:
                    draw_line(cur, y); y += LH
                    cur, cur_w = [word], ww
                else:
                    cur.append(word); cur_w += add
            if cur:
                draw_line(cur, y); y += LH
            elif not words:
                y += LH
        return y
    def save(self, path):
        self.img.save(path)


# ---- Real death-screen text: example context + placeholder substitution ----
# Mirrors DeathLoreStore.sub()/words(): {x} → English words wrapped in white
# sentinels, {distance} → grouped numerals. Values chosen so the narration words
# match the numeric stat cells (carriage 37, deaths 10 → clean "tenth", etc.).
CTX = dict(carriage=37, friends=3, books=6, mobs=84, met=12, slain=2,
           hearts=205, distance=4120.0, deaths=10, advancements=4)  # advancements = proposed
SENT_A, SENT_B = "\x01", "\x02"
_ONES = ["zero","one","two","three","four","five","six","seven","eight","nine","ten",
         "eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen",
         "eighteen","nineteen"]
_TENS = ["","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"]

def _words(n):
    if n < 0: return str(n)
    if n < 20: return _ONES[n]
    if n < 100:
        t, r = divmod(n, 10)
        return _TENS[t] if r == 0 else f"{_TENS[t]}-{_ONES[r]}"
    if n < 1000:
        h, r = divmod(n, 100)
        return f"{_ONES[h]} hundred" if r == 0 else f"{_ONES[h]} hundred and {_words(r)}"
    if n < 1_000_000:
        k, r = divmod(n, 1000)
        return f"{_words(k)} thousand" if r == 0 else f"{_words(k)} thousand {_words(r)}"
    m, r = divmod(n, 1_000_000)
    return f"{_words(m)} million" if r == 0 else f"{_words(m)} million {_words(r)}"

def _numw(v):
    return SENT_A + _words(int(v)) + SENT_B

def sub(t):
    if not t or "{" not in t:
        return t or ""
    out = t
    for key in ("carriage", "friends", "books", "mobs", "met", "slain", "hearts", "deaths", "advancements"):
        out = out.replace("{" + key + "}", _numw(CTX[key]))
    out = out.replace("{distance}", SENT_A + f"{CTX['distance']:,.0f}" + SENT_B)
    return out

def _seg_split(s):
    """str with U+0001/U+0002 sentinels → list of (text, is_white)."""
    segs, white, buf = [], False, ""
    for ch in s:
        if ch == SENT_A:
            if buf: segs.append((buf, white)); buf = ""
            white = True
        elif ch == SENT_B:
            if buf: segs.append((buf, white)); buf = ""
            white = False
        else:
            buf += ch
    if buf: segs.append((buf, white))
    return segs

def _to_words(s):
    """Tokenise into words (split on spaces) keeping per-segment white flags, so a
    word straddling a sentinel (e.g. 'tenth' = ten|th) keeps mixed colours."""
    words, cur = [], []
    for text, white in _seg_split(s):
        for k, part in enumerate(text.split(" ")):
            if k > 0 and cur:
                words.append(cur); cur = []
            if part:
                cur.append((part, white))
    if cur:
        words.append(cur)
    return words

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

# All page text below is the REAL death_lore / lang content (raw templates), wrapped
# and number-coloured exactly like the screen via Canvas.rich().
def question(c, y, raw):
    return c.rich(CX, y + 2, sub(raw), QUESTION, CONTENT_W - 8) + 2 if raw else y

def narration(c, y, raw):
    return c.rich(CX, y + 4, sub(raw), NARR, CONTENT_W - 8) if raw else y

def subline(c, y, raw):
    return c.rich(CX, y, sub(raw), SUBLINE, CONTENT_W - 8) if raw else y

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
    # Title is the second-person cause of death when the server sent one (#444),
    # else the static "the fall" kicker.
    c.text(CX, y, "You fell from a high place", hexc(KICKER), "middle"); y += 14 + 3
    y = train(c, y, 0, TOTAL)
    y = question(c, y, "What is the Dungeon Train?")
    y = narration(c, y, "Carriage {carriage}. That is where the dark reached you. Do you know it now? "
                        "The Dungeon Train does not stop — it only goes on, deeper, forever.")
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
    y = question(c, y, "Why are you here?")
    y = narration(c, y, "You felled {mobs} things in the dark, and bled for it with {hearts} hearts.\n"
                        "Of the {met} souls you met, {slain} you ended — and {friends} you called friend.")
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
    y = question(c, y, "What are you meant to do?")
    y = narration(c, y, "Iron and edge, gathered from the dark and carried this far. "
                        "None of it was enough — perhaps that was never the point.")
    y += 8

    # Row 1: 5 worn-gear slots + chest + book cargo icons (counts in item-stack style).
    SLOT, gap, cargo_gap = 18, 6, 12
    equip_w = 5 * SLOT + 4 * gap
    row_w = equip_w + cargo_gap + (2 * SLOT + gap)
    sx = CX - row_w // 2

    def slot(x):
        c.rect(x, y, SLOT, SLOT, hexc(SLOT_BG))
        c.rect(x, y, SLOT, 1, hexc(SLOT_DARK)); c.rect(x, y, 1, SLOT, hexc(SLOT_DARK))
        c.rect(x, y + SLOT - 1, SLOT, 1, hexc(SLOT_LIGHT)); c.rect(x + SLOT - 1, y, 1, SLOT, hexc(SLOT_LIGHT))

    for i in range(5):
        x = sx + i * (SLOT + gap)
        slot(x)
        c.rect(x + 4, y + 4, SLOT - 8, SLOT - 8, hexc(0xFF6E6457))
        c.border(x + 4, y + 4, SLOT - 8, SLOT - 8, hexc(0xFF9A8F74))
    chest_x = sx + equip_w + cargo_gap
    book_x = chest_x + SLOT + gap
    slot(chest_x)  # chest glyph
    c.rect(chest_x + 3, y + 7, 12, 8, hexc(0xFF6E5A37)); c.rect(chest_x + 3, y + 5, 12, 3, hexc(0xFF7D6A42)); c.rect(chest_x + 8, y + 8, 2, 3, hexc(0xFF2A2117))
    c.text(chest_x + SLOT - 1, y + SLOT - 9, "14", "#ffffff", "end", size=8)
    slot(book_x)   # purple book glyph
    c.rect(book_x + 4, y + 3, 11, 13, hexc(0xFF6A3FA0)); c.rect(book_x + 4, y + 3, 2, 13, hexc(0xFF46286F))
    c.rect(book_x + 7, y + 6, 7, 1, hexc(0xFFD8C9EF)); c.rect(book_x + 7, y + 9, 7, 1, hexc(0xFFCDBBE9)); c.rect(book_x + 7, y + 12, 7, 1, hexc(0xFFCDBBE9))
    c.text(book_x + SLOT - 1, y + SLOT - 9, "6", "#ffffff", "end", size=8)
    y += SLOT + 12

    # Row 2: advancements earned this life — framed boxes on the DT tab background panel + border,
    # plus a "see all" button outside the panel.
    box, adv_gap, pad = 26, 4, 7
    pitch = box + adv_gap
    nvis = 6
    vp_w = nvis * pitch - adv_gap
    btn_gap, btn = 10, 26
    panel_w, panel_h = vp_w + 2 * pad, box + 2 * 6
    px = CX - (panel_w + btn_gap + btn) // 2
    c.rect(px, y, panel_w, panel_h, hexc(0xFF15110B))               # bg panel (DT tab texture in-game)
    c.border(px, y, panel_w, panel_h, hexc(0xFF120D08))             # 2px frame
    c.border(px + 1, y + 1, panel_w - 2, panel_h - 2, hexc(0xFF8A7355))
    frame = {"task": 0xFF4A443C, "goal": 0xFFB6892E, "challenge": 0xFF8A4FB0}
    for i, t in enumerate(["task", "goal", "task", "challenge", "task", "goal"]):
        bxp = px + pad + i * pitch
        c.rect(bxp, y + 6, box, box, hexc(SLOT_BG))
        c.border(bxp, y + 6, box, box, hexc(frame[t]))
        c.rect(bxp + 5, y + 11, box - 10, box - 10, hexc(0xFF6E6457))
    bx = px + panel_w + btn_gap
    by = y + (panel_h - btn) // 2
    bevel(c, bx, by, btn, btn, "", BTN_BG, BTN_LIGHT, BTN_DARK, BTN_TEXT)  # "see all" icon button
    c.rect(bx + 7, by + 8, 4, 4, hexc(0xFFD6C79A)); c.rect(bx + 13, by + 8, 4, 4, hexc(0xFFD6C79A))
    c.rect(bx + 7, by + 14, 4, 4, hexc(0xFFD6C79A)); c.rect(bx + 13, by + 14, 4, 4, hexc(0xFFD6C79A))
    footer(c)
    return c

def page_lives():
    c = Canvas(); top_bar(c)
    y = kicker(c, 40, "all your lives")
    y = train(c, y, 3, TOTAL)
    y = question(c, y, "These are all good questions")
    # (the first-death variant adds a subline "your first fall on the line."; this
    # example has 10 deaths, which rolls the no-subline min_deaths>=2 variant)
    y = narration(c, y, "These are not the marks of a single life. Across all {deaths} — every dark you "
                        "have boarded, every time the line took you and still you returned — this is the "
                        "whole of your journey.")
    y += 10
    third = CONTENT_W // 3
    cell(c, LEFT + third // 2, y, "6h 12m", "total aboard")
    cell(c, LEFT + third + third // 2, y, "1,204", "carriages")
    cell(c, LEFT + 2 * third + third // 2, y, "412,000 m", "distance")
    y2 = y + 30
    cell(c, LEFT + third // 2, y2, "10", "deaths")
    cell(c, LEFT + third + third // 2, y2, "41", "friends made")
    cell(c, LEFT + 2 * third + third // 2, y2, "88", "books read")
    footer(c)
    return c

def page_survey():
    c = Canvas(); top_bar(c)
    y = kicker(c, 40, "the creator's ledger")
    y = train(c, y, 4, TOTAL)
    y = narration(c, y, "Before the train carries you back into the dark, the line's creator keeps a "
                        "ledger — not of carriages, but of the travellers who ride.")
    y += 6
    # The first ledger page is Discord Presence's built-in NPS question (0–10 scale).
    y = question(c, y, "How likely are you to recommend this game to a friend? "
                       "(0 = not at all, 10 = extremely)")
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
    y = question(c, y, "Will you board again, or step off into the quiet?")
    y = narration(c, y, "The platform is empty. The whistle sounds far down the line. "
                        "It runs without end — and so, it seems, do you.")
    y += 6
    y = subline(c, y, "the {deaths}th to fall. perhaps not the last.")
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
    c.text(CX, 24, "PROPOSED — draft copy, in the death_lore voice", hexc(ACCENT_HINT), "middle", size=8, weight="bold")
    c.text(CX, y, "the accolades", hexc(KICKER), "middle"); y += 14
    y = train(c, y, 4, 7)
    y = question(c, y, "And what did you take from the dark?")
    y = narration(c, y, "{advancements} marks earned this life — small defiances, each one, "
                        "against a line that does not stop.")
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
    return c

# ---------------------------------------------------------------- main

PAGES = {
    "page-1-fall": page_fall,
    "page-2-deeds": page_deeds,
    "page-3-cargo": page_gear,
    "page-4-lives": page_lives,
    "page-5-ledger": page_survey,
    "page-6-platform": page_platform,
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
