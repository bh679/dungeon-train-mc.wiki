#!/usr/bin/env python3
"""
Build the Minecraft-Wiki-style Advancements gallery for the Dungeon Train wiki.

Reads the mod's advancement JSONs + lang file + the local vanilla `client-extra.jar`,
then emits:
  - images/advancements/<item>__<frame>.png  : item icon composited into its vanilla frame
  - images/advancements/tree-dungeon-train.svg, tree-editor.svg : self-contained tree diagrams
  - Feature-Advancements.md  : rebuilt gallery (tree + detail table per tab), preserving the
                               hand-curated mechanics sections from "## Cross-world persistence" on.

Re-runnable: just run it again when advancements change.

  python3 tools/build-advancements.py [--mod-repo PATH] [--no-net]

Sources, in order, per icon: local cache -> minecraftitemids.com (rendered, blocks isometric)
-> minecraft.wiki Invicon -> flat texture from client-extra.jar. Fails loudly if an icon can't
be sourced (no silent broken images).
"""
import argparse, base64, glob, io, json, os, re, sys, time, urllib.request, zipfile
from pathlib import Path
from PIL import Image

# ---- paths -------------------------------------------------------------------
TOOLS_DIR = Path(__file__).resolve().parent
WIKI_REPO = TOOLS_DIR.parent
DEFAULT_MOD_REPO = WIKI_REPO.parent            # …/DungeonTrainCraft (main checkout)
CACHE_DIR = Path("/tmp/dt-adv-icons")
IMG_DIR = WIKI_REPO / "images" / "advancements"
PAGE = WIKI_REPO / "Feature-Advancements.md"
# Keep this heading + everything after it verbatim (curated changelog notes + mechanics
# sections). The gallery replaces only the intro + the old text-table tabs above this point.
PRESERVE_FROM = "## The Long Way Back"
# Canonical raw-serve path for committed wiki assets. PNG is served as image/png and renders
# in both markdown and <img>; SVG over raw.githubusercontent is text/plain (won't render as an
# image), so the page references PNG trees while the .svg is kept as scalable source.
WIKI_IMG_URL = "https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements"

ap = argparse.ArgumentParser()
ap.add_argument("--mod-repo", default=os.environ.get("DT_MOD_REPO", str(DEFAULT_MOD_REPO)))
ap.add_argument("--no-net", action="store_true", help="cache/jar only, no downloads")
args = ap.parse_args()
MOD_REPO = Path(args.mod_repo)
ADV_DIR = MOD_REPO / "src/main/resources/data/dungeontrain/advancement"
LANG_FILE = MOD_REPO / "src/main/resources/assets/dungeontrain/lang/en_us.json"

def find_client_jar():
    pats = sorted(glob.glob(str(Path.home() / ".gradle/caches/fabric-loom/**/neoforge/**/client-extra.jar"),
                            recursive=True))
    pref = [p for p in pats if "1.21.1" in p] or pats
    if not pref:
        sys.exit("client-extra.jar not found in ~/.gradle/caches/fabric-loom")
    return pref[-1]
CLIENT_JAR = find_client_jar()

# ---- load advancement data ---------------------------------------------------
LANG = json.loads(LANG_FILE.read_text())

def resolve_text(v):
    if isinstance(v, str): return v
    if isinstance(v, dict):
        if "translate" in v: return LANG.get(v["translate"], v["translate"])
        if "text" in v: return v["text"]
    return ""

advs = {}   # id -> dict(tab, name, title, desc, icon_item, frame, parent)
for f in sorted(ADV_DIR.glob("**/*.json")):
    d = json.loads(f.read_text())
    rel = f.relative_to(ADV_DIR).with_suffix("").as_posix()   # e.g. dungeon_train/root
    tab, name = rel.split("/", 1)
    disp = d.get("display", {})
    icon = disp.get("icon", {})
    item = (icon.get("id") or icon.get("item") or "").replace("minecraft:", "")
    advs["dungeontrain:" + rel] = dict(
        id="dungeontrain:" + rel, tab=tab, name=name,
        title=resolve_text(disp.get("title", name)),
        desc=resolve_text(disp.get("description", "")),
        icon=item, frame=disp.get("frame", "task"),
        parent=d.get("parent"),
    )

assert len(advs) > 0, "no advancement JSONs found"   # count grows over time — don't pin it

# children map per tab
children = {aid: [] for aid in advs}
roots = {}
for aid, a in advs.items():
    if a["parent"] and a["parent"] in advs:
        children[a["parent"]].append(aid)
    else:
        roots[a["tab"]] = aid
for aid in children:
    children[aid].sort(key=lambda c: advs[c]["title"].lower())
assert {"dungeon_train", "editor"} <= set(roots), f"missing tab root(s): found {sorted(roots)}"

# ---- icon sourcing -----------------------------------------------------------
CACHE_DIR.mkdir(parents=True, exist_ok=True)
IMG_DIR.mkdir(parents=True, exist_ok=True)
_jar = zipfile.ZipFile(CLIENT_JAR)

def _is_png(b): return b[:8] == b"\x89PNG\r\n\x1a\n"

def _http(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (DT-wiki-icon-fetch)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def _from_jar(slug):
    # flat fallback: exact item, then block face, then block top face
    # (path/slab/etc. blocks have no flat `<slug>.png` — only `<slug>_top.png`)
    names = [f"assets/minecraft/textures/item/{slug}.png",
             f"assets/minecraft/textures/block/{slug}.png",
             f"assets/minecraft/textures/block/{slug}_top.png"]
    for n in names:
        if n in _jar.namelist():
            return _jar.read(n)
    frames = sorted(x for x in _jar.namelist()
                    if re.match(rf"assets/minecraft/textures/item/{slug}_\d+\.png$", x))
    if frames:
        return _jar.read(frames[len(frames)//2])
    return None

def base_sprite(slug):
    """Return RGBA PIL image of the bare item icon (cached)."""
    cache = CACHE_DIR / f"{slug}.png"
    if cache.exists():
        return Image.open(cache).convert("RGBA"), "cache"
    sources = []
    if not args.no_net:
        title = "_".join(w.capitalize() for w in slug.split("_"))
        sources = [("cdn", f"https://static.minecraftitemids.com/32/{slug}.png"),
                   ("wiki", f"https://minecraft.wiki/w/Special:FilePath/Invicon_{title}.png")]
    for label, url in sources:
        for attempt in range(2):
            try:
                b = _http(url)
                if _is_png(b):
                    cache.write_bytes(b)
                    return Image.open(io.BytesIO(b)).convert("RGBA"), label
            except Exception:
                time.sleep(0.4)
        time.sleep(0.2)
    b = _from_jar(slug)
    if b and _is_png(b):
        cache.write_bytes(b)
        return Image.open(io.BytesIO(b)).convert("RGBA"), "jar"
    raise SystemExit(f"!! could not source icon for '{slug}' from any source")

# ---- frame sprites + compositing --------------------------------------------
TARGET = 64          # output framed icon size (px)
ITEM_RATIO = 0.62    # item size relative to frame (vanilla 16/26 ≈ 0.62)
FRAMES = {}
for fr in ("task", "goal", "challenge"):
    fb = _jar.read(f"assets/minecraft/textures/gui/sprites/advancements/{fr}_frame_obtained.png")
    FRAMES[fr] = Image.open(io.BytesIO(fb)).convert("RGBA")

def framed_png_path(item, frame):
    return IMG_DIR / f"{item}__{frame}.png"

def build_framed(item, frame, sources_log):
    out = framed_png_path(item, frame)
    sprite, src = base_sprite(item)
    sources_log[item] = src
    frame_img = FRAMES[frame].resize((TARGET, TARGET), Image.NEAREST)
    isz = round(TARGET * ITEM_RATIO)
    sprite = sprite.resize((isz, isz), Image.NEAREST if sprite.width <= 32 else Image.LANCZOS)
    canvas = Image.new("RGBA", (TARGET, TARGET), (0, 0, 0, 0))
    off = (TARGET - isz) // 2
    # Vanilla obtained frames are filled gold plates (not hollow borders), and vanilla
    # renders the item ON TOP of the plate — so composite frame first, then the item.
    canvas.alpha_composite(frame_img)            # gold frame plate
    canvas.alpha_composite(sprite, (off, off))   # item on top, centered
    canvas.save(out)
    return out

# build every (item, frame) used
sources_log = {}
pairs = sorted({(a["icon"], a["frame"]) for a in advs.values()})
for item, frame in pairs:
    build_framed(item, frame, sources_log)
print(f"framed icons: {len(pairs)} unique (item,frame) pairs -> {IMG_DIR}")

def b64_framed(item, frame):
    return base64.b64encode(framed_png_path(item, frame).read_bytes()).decode()

# ---- SVG tree ----------------------------------------------------------------
ICON = 44; CARD_W = 232; CARD_H = 60; COL_W = 300; ROW_H = 84
MARGIN = 24; HEADER = 56; PAD = 8
TINT = {"task": "#EDEDED", "goal": "#FCE34D", "challenge": "#E7A6FF"}
STROKE = {"task": "#13110f", "goal": "#9d822a", "challenge": "#7d4a96"}

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def layout(root):
    pos = {}; leaf = [0]
    def walk(nid, depth):
        ks = children[nid]
        if not ks:
            y = leaf[0]; leaf[0] += 1
        else:
            ys = [walk(k, depth + 1) for k in ks]
            y = (ys[0] + ys[-1]) / 2
        pos[nid] = (depth, y); return y
    walk(root, 0)
    return pos, leaf[0]

def build_svg(tab, heading):
    root = roots[tab]
    pos, n_leaves = layout(root)
    max_depth = max(d for d, _ in pos.values())
    W = MARGIN + max_depth * COL_W + CARD_W + MARGIN
    H = HEADER + MARGIN + n_leaves * ROW_H + MARGIN
    def cx(d): return MARGIN + d * COL_W
    def cy(y): return HEADER + MARGIN + y * ROW_H + (ROW_H - CARD_H) / 2 + CARD_H / 2
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
         f'font-family="Verdana,DejaVu Sans,sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#211e1b"/>',
         f'<rect x="3" y="3" width="{W-6}" height="{H-6}" fill="none" stroke="#000" rx="6"/>',
         f'<text x="{MARGIN}" y="38" fill="#fff" font-size="26" font-weight="bold">{esc(heading)}</text>']
    # connectors (under cards)
    for aid, (d, y) in pos.items():
        for k in children[aid]:
            d2, y2 = pos[k]
            x1 = cx(d) + CARD_W; yy1 = cy(y); x2 = cx(d2); yy2 = cy(y2)
            mx = (x1 + x2) / 2
            s.append(f'<path d="M{x1} {yy1} H{mx} V{yy2} H{x2}" fill="none" stroke="#6f6862" '
                     f'stroke-width="2"/>')
    # cards
    for aid, (d, y) in pos.items():
        a = advs[aid]; x = cx(d); yc = cy(y); yt = yc - CARD_H / 2
        s.append(f'<rect x="{x}" y="{yt:.1f}" width="{CARD_W}" height="{CARD_H}" rx="6" '
                 f'fill="#34302c" stroke="{STROKE[a["frame"]]}" stroke-width="2"/>')
        b = b64_framed(a["icon"], a["frame"])
        s.append(f'<image x="{x+PAD-4}" y="{yt+(CARD_H-ICON)/2:.1f}" width="{ICON}" height="{ICON}" '
                 f'href="data:image/png;base64,{b}"/>')
        title = a["title"]
        if len(title) > 27: title = title[:26] + "…"
        tx = x + PAD + ICON + 2
        s.append(f'<text x="{tx}" y="{yc+4:.1f}" fill="{TINT[a["frame"]]}" font-size="12" '
                 f'font-weight="bold">{esc(title)}</text>')
    s.append("</svg>")
    return "\n".join(s)

def render_png(svg_path, scale):
    """Rasterise an SVG to a tightly-cropped PNG (qlmanage pads to a square; crop it back).
    PNG is what the wiki page references — see WIKI_IMG_URL note."""
    import subprocess, tempfile, shutil
    png_path = svg_path.with_suffix(".png")
    tmpd = tempfile.mkdtemp()
    try:
        subprocess.run(["qlmanage", "-t", "-s", str(scale), "-o", tmpd, str(svg_path)],
                       check=True, capture_output=True)
        from PIL import ImageChops
        rendered = Path(tmpd) / (svg_path.name + ".png")
        im = Image.open(rendered).convert("RGB")
        # qlmanage pads to a square on an OPAQUE white bg; crop to the (dark) content rect by
        # diffing against the corner colour.
        bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
        bbox = ImageChops.difference(im, bg).getbbox()
        im.crop(bbox).save(png_path)
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)
    return png_path

for tab, heading, scale in [("dungeon_train", "Dungeon Train", 3000), ("editor", "Editor", 1800)]:
    svg = IMG_DIR / f"tree-{tab.replace('_','-')}.svg"
    svg.write_text(build_svg(tab, heading))
    png = render_png(svg, scale)
    print(f"tree: {svg.name} -> {png.name} {Image.open(png).size}")

# ---- markdown ----------------------------------------------------------------
def tbl(s): return s.replace("|", "\\|")

def hint_for(a):
    """Hint shown in the wiki's Hint column, mirroring the in-game tooltip for an
    unearned advancement: the `advancements.dungeontrain.<tab>.<name>.hint` lang
    string, or `???` when none is written. Roots and the editor tab have no
    hidden-description hint (their descriptions show in-game) → em dash."""
    if a["name"] == "root" or a["tab"] == "editor":
        return "—"
    return LANG.get(f"advancements.dungeontrain.{a['tab']}.{a['name']}.hint", "???")

def table(tab):
    root = roots[tab]
    order = []
    def walk(nid):
        order.append(nid)
        for k in children[nid]: walk(k)
    walk(root)
    rows = ["| Icon | Advancement | Description | Hint | Type | Unlocks from |",
            "|:---:|---|---|---|:---:|---|"]
    for aid in order:
        a = advs[aid]
        url = f"{WIKI_IMG_URL}/{a['icon']}__{a['frame']}.png"
        ic = f'<img src="{url}" width="36" height="36" alt="{esc(a["title"])}">'
        parent = advs[a["parent"]]["title"] if a["parent"] in advs else "— *(root)*"
        rows.append(f"| {ic} | **{tbl(a['title'])}** | {tbl(a['desc'])} | {tbl(hint_for(a))} | "
                    f"{a['frame'].capitalize()} | {tbl(parent)} |")
    return "\n".join(rows)

def mod_version():
    gp = MOD_REPO / "gradle.properties"
    if gp.exists():
        m = re.search(r"^mod_version=(.+)$", gp.read_text(), re.M)
        if m: return m.group(1).strip()
    return None

ver = mod_version()
ver_note = f" — **{len(advs)} advancements** as of v{ver}." if ver else f" — **{len(advs)} advancements**."

n_dt = sum(1 for a in advs.values() if a["tab"] == "dungeon_train")
n_ed = sum(1 for a in advs.values() if a["tab"] == "editor")

head = f"""# Advancements

**Since:** [v0.236.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.236.0) ([PR #292](https://github.com/bh679/dungeon-train-mc/pull/292)){ver_note}

Dungeon Train ships **two custom advancement tabs**, shown on the vanilla advancement screen
(press **`L`** in any Dungeon Train world):

- **Dungeon Train** ({n_dt}) — player-facing milestones: riding, exploring, chest-hunting,
  reading the train's books, and befriending (or murdering) your fellow passengers.
- **Editor** ({n_ed}) — content-authoring milestones that walk you through the build pipeline.

Both tabs **persist across worlds** by player UUID — earning an advancement in one world unlocks
it on every later world. **Since [v0.310.0](https://github.com/bh679/dungeon-train-mc/pull/413)
this extends to _every_ advancement** — vanilla Minecraft and other mods included, not just the
two Dungeon Train tabs (see [Cross-world persistence](#cross-world-persistence) below). Icons
below are framed by tier: ⬛ **Task** (plain), 🟡 **Goal** (rounded), 🟣 **Challenge** (spiked).
The **Hint** column mirrors the in-game tooltip shown for an advancement you haven't earned yet
(`???` where no hint is written).

## Dungeon Train tab

![Dungeon Train advancement tree]({WIKI_IMG_URL}/tree-dungeon-train.png)

{table("dungeon_train")}

## Editor tab

![Editor advancement tree]({WIKI_IMG_URL}/tree-editor.png)

{table("editor")}

"""

# preserve hand-curated mechanics tail
old = PAGE.read_text() if PAGE.exists() else ""
idx = old.find(PRESERVE_FROM)
tail = old[idx:] if idx != -1 else ""
PAGE.write_text(head + tail)
print(f"page: {PAGE}  ({len(head.splitlines())} new head lines + {len(tail.splitlines())} preserved)")

# ---- summary -----------------------------------------------------------------
from collections import Counter
print("\nicon sources:", dict(Counter(sources_log.values())))
print(f"OK: {len(advs)} advancements, {n_dt} Dungeon Train + {n_ed} Editor")
