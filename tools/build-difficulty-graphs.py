#!/usr/bin/env python3
"""
Build the difficulty / level-progression graphs for the Dungeon Train wiki.

Re-implements the procedural difficulty curves from the mod so the figures stay
regenerable if the curves are retuned. Source of truth (mirror these if you change them):

  src/main/java/games/brennan/dungeontrain/difficulty/ProceduralTiers.java
    - MaterialCurve.weight(level)  : trapezoidal material weight (armour + weapons)
    - armorSet / weaponSet         : equip-chance ramps  min(1, L/12.5) / min(1, L/10)
    - enchantAt                    : enchant chance      min(1, L/37.5)
    - EFFECTS                      : potion-buff ladder (entry level per effect)
    - dominantWeaponStage(level)   : drives the villager trade cap
  src/main/java/games/brennan/dungeontrain/difficulty/DifficultyProgression.java
    - effectiveTier  : level = max(0, floor(|carriages| / carriagesPerTier) - progressionLevelDelay)
                       with defaults carriagesPerTier=20, progressionLevelDelay=1
    - onboardingStage: no-hostiles [0,5), slimes [5,10), normal [10, +)    (default lengths 5 + 5)

Emits PNGs to  images/difficulty/  (PNG so they render over raw.githubusercontent on the wiki):
  progression-overview.png      gear-materials.png
  buff-ladder.png               early-game-levels-0-3.png

Re-runnable:  python3 tools/build-difficulty-graphs.py
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

TOOLS_DIR = Path(__file__).resolve().parent
WIKI_REPO = TOOLS_DIR.parent
OUT_DIR = WIKI_REPO / "images" / "difficulty"

# Default config (DungeonTrainConfig): 20 carriages per tier, one-level delay.
CARRIAGES_PER_TIER = 20
PROGRESSION_LEVEL_DELAY = 1
# Onboarding stage lengths, mirroring DungeonTrainConfig's shipped defaults
# (firstLevelNoHostilesCarriages / firstLevelEasyMobsCarriages). Shortened from
# 10 + 15 to 5 + 5 in v0.738.0.
NO_HOSTILES_CARRIAGES = 5
EASY_MOBS_CARRIAGES = 5
TOP = 10_000  # stand-in for ProceduralTiers.TOP (Integer.MAX_VALUE)

# ---- colours (match the in-chat widgets) -------------------------------------
C = {
    "leather": "#D85A30", "chain": "#888780", "iron": "#378ADD",
    "diamond": "#1D9E75", "netherite": "#7F77DD", "wood": "#639922",
    "stone": "#888780", "gold": "#EF9F27",
    "armor": "#378ADD", "weapon": "#BA7517", "enchant": "#7F77DD",
    "no_host": "#9FE1CB", "slimes": "#FAC775", "normal": "#D3D1C7",
    "pre50": "#1D9E75", "post50": "#7F77DD", "villager": "#BA7517",
    "grid": "#DDDDDD", "ink": "#2C2C2A", "mute": "#5F5E5A",
}

# ---- material curves (rampStart, fullStart, fullEnd, rampEnd) -----------------
ARMOR = [
    ("Leather",   C["leather"],   1,  3,  8,  15),
    ("Chainmail", C["chain"],     5, 10, 18,  28),
    ("Iron",      C["iron"],     13, 20, 30,  40),
    ("Diamond",   C["diamond"],  25, 35, 45, TOP),
    ("Netherite", C["netherite"],38, 50, TOP, TOP),
]
WEAPON = [
    ("Wood",      C["wood"],      1,  3,  5,  10),
    ("Stone",     C["stone"],     5, 10, 15,  23),
    ("Iron",      C["iron"],     13, 20, 28,  38),
    ("Diamond",   C["diamond"],  25, 35, 43, TOP),
    ("Netherite", C["netherite"],38, 50, TOP, TOP),
]
# EffectCurve: (name, startLevel, chanceRampLevels, maxChance)
EFFECTS = [
    ("Speed",           15, 15, 0.80), ("Strength",        25, 20, 0.90),
    ("Resistance",      35, 25, 0.80), ("Fire resistance", 40, 20, 0.70),
    ("Regeneration",    50, 25, 0.70), ("Jump boost",      60, 25, 0.60),
    ("Haste",           70, 25, 0.60), ("Absorption",      80, 25, 0.70),
    ("Slow falling",    90, 25, 0.50),
]


def mat_weight(L, rs, fs, fe, re):
    if L < rs:
        return 0.0
    if L < fs:
        span = fs - rs
        return 100.0 if span <= 0 else 5 + 95 * (L - rs) / span
    if L <= fe:
        return 100.0
    if re >= TOP:
        return 100.0
    if L < re:
        span = re - fe
        return 0.0 if span <= 0 else max(1.0, 100 - 100 * (L - fe) / span)
    return 0.0


def dominant_weapon_stage(L):
    if L <= 0:
        return 0
    weights = [mat_weight(L, *m[2:]) for m in WEAPON]
    best, rank = weights[0], 1
    for i in range(1, len(weights)):
        if weights[i] > best:
            best, rank = weights[i], i + 1
    return rank


def villager_cap(L):
    return min(5, dominant_weapon_stage(L) + 1)


def carriages_for_level(L):
    """First carriage of difficulty level L under the default config.

    effectiveTier = floor(carriages / 20) - delay, so level L (>=1) begins at
    carriage 20*(L + delay). Level 0 spans carriages [0, 20*(1+delay)).
    """
    return CARRIAGES_PER_TIER * (L + PROGRESSION_LEVEL_DELAY)


def _style():
    plt.rcParams.update({
        "font.size": 11, "axes.titlesize": 12.5, "axes.titlelocation": "left",
        "axes.edgecolor": "#CCCCCC", "axes.linewidth": 0.8,
        "axes.facecolor": "white", "figure.facecolor": "white",
        "axes.grid": False, "savefig.facecolor": "white",
    })


def _linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def _carriage_axis(ax, lvl_max):
    sec = ax.secondary_xaxis(
        -0.32 if ax.get_subplotspec().is_last_row() else 1.0,
        functions=(lambda L: CARRIAGES_PER_TIER * (L + PROGRESSION_LEVEL_DELAY),
                   lambda c: c / CARRIAGES_PER_TIER - PROGRESSION_LEVEL_DELAY))
    sec.set_xlabel("carriages travelled", fontsize=10, color=C["mute"])
    sec.tick_params(labelsize=9, colors=C["mute"])


def draw_bands(ax, mats, xmax, title):
    xs = _linspace(0, xmax, 420)
    for name, color, *p in mats:
        ys = [mat_weight(x, *p) for x in xs]
        ax.fill_between(xs, 0, ys, color=color, alpha=0.15, linewidth=0)
        ax.plot(xs, ys, color=color, lw=2, label=name)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 106)
    ax.set_ylabel("pool weight")
    ax.set_title(title)
    ax.axvline(50, color=C["mute"], lw=1, ls=(0, (3, 3)))
    ax.legend(loc="upper left", fontsize=9, ncol=3, frameon=False,
              bbox_to_anchor=(0.0, 1.0), handlelength=1.4, columnspacing=1.1)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def draw_ribbon(ax, xmax, rich=False):
    """Onboarding bands + difficulty-level bands across a carriage axis."""
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    # onboarding row (top)
    slimes_start = NO_HOSTILES_CARRIAGES
    normal_start = slimes_start + EASY_MOBS_CARRIAGES
    narrow = []
    for x0, x1, col, txt in [(0, slimes_start, C["no_host"], "no hostiles"),
                             (slimes_start, normal_start, C["slimes"], "slimes"),
                             (normal_start, xmax, C["normal"], "authored mobs")]:
        ax.add_patch(Rectangle((x0, 0.56), x1 - x0, 0.40, facecolor=col, edgecolor="white"))
        if x1 - x0 > xmax * 0.06:
            ax.text((x0 + x1) / 2, 0.76, txt, ha="center", va="center", fontsize=9, color=C["ink"])
        else:
            # Too narrow to letter inside — the onboarding stages are only a few carriages
            # each against a 100+ carriage axis. Call them out above the ribbon with leaders
            # rather than dropping the labels, which would leave the bands unexplained.
            # Stagger height and side so consecutive narrow bands don't overprint.
            narrow.append(((x0 + x1) / 2, txt))
    for i, (mid, txt) in enumerate(narrow):
        high = i % 2 == 0
        ax.annotate(txt, xy=(mid, 0.96),
                    xytext=(mid - xmax * 0.02 if high else mid + xmax * 0.02,
                            1.34 if high else 1.10),
                    ha="right" if high else "left", va="bottom",
                    fontsize=8, color=C["mute"],
                    arrowprops=dict(arrowstyle="-", color=C["mute"], lw=0.6,
                                    shrinkA=0, shrinkB=1))
    # difficulty-level row (bottom)
    bounds = list(range(0, xmax + 1, CARRIAGES_PER_TIER))
    # level 0 spans the first two raw bands (the one-level delay), then one level per band
    cells = [(0, 2 * CARRIAGES_PER_TIER, 0)]
    n = 1
    x = 2 * CARRIAGES_PER_TIER
    while x < xmax:
        cells.append((x, min(x + CARRIAGES_PER_TIER, xmax), n))
        x += CARRIAGES_PER_TIER
        n += 1
    for i, (x0, x1, lvl) in enumerate(cells):
        ax.add_patch(Rectangle((x0, 0.06), x1 - x0, 0.40,
                               facecolor="#F1EFE8" if i % 2 else "#FAEEDA",
                               edgecolor="#CFCDC4"))
        ax.text((x0 + x1) / 2, 0.26, f"L{lvl}", ha="center", va="center",
                fontsize=10, color=C["ink"])
    gear_on = carriages_for_level(1)  # first carriage gear can roll (level 1)
    ax.axvline(gear_on, color="#3B6D11", lw=1.5, ls=(0, (4, 3)))
    ax.annotate("gear switches on", (gear_on, 0.5), (gear_on + xmax * 0.01, 0.5),
                fontsize=9, color="#3B6D11", va="center")
    ax.set_xlabel("carriages travelled")
    # Extra pad: the narrow onboarding stages hang their labels above the ribbon.
    ax.set_title("The run — onboarding & difficulty-level bands", pad=26)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)


def draw_rates(ax, xmax, annotate=True):
    xs = _linspace(0, xmax, 300)
    series = [("armour, per slot", C["armor"], 12.5, 12.5),
              ("weapon", C["weapon"], 10.0, 10.0),
              ("enchanted", C["enchant"], 37.5, 37.5)]
    for name, col, div, reach in series:
        ys = [min(1.0, x / div) * 100 for x in xs]
        ax.plot(xs, ys, color=col, lw=2.3, label=name)
        if annotate and reach <= xmax:
            ax.plot([reach], [100], "o", color=col, ms=5)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 108)
    ax.set_ylabel("chance")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_title("Equip rates — how often a mob is geared")
    ax.legend(loc="lower right", fontsize=9, frameon=False, handlelength=1.4)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def draw_villager(ax, xmax):
    xs = list(range(0, xmax + 1))
    ys = [villager_cap(L) for L in xs]
    ax.step(xs, ys, where="post", color=C["villager"], lw=2.3)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0.5, 5.5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["Novice", "Apprentice", "Journeyman", "Expert", "Master"], fontsize=9)
    ax.set_title("Villager trade-level cap")
    ax.set_xlabel("difficulty level")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


# ---- figures -----------------------------------------------------------------
def fig_overview():
    _style()
    fig = plt.figure(figsize=(10, 13))
    gs = fig.add_gridspec(5, 1, height_ratios=[0.85, 1, 1, 1, 0.95], hspace=0.62)
    draw_ribbon(fig.add_subplot(gs[0]), 160)
    draw_bands(fig.add_subplot(gs[1]), ARMOR, 52, "Mob armour material by difficulty level")
    draw_bands(fig.add_subplot(gs[2]), WEAPON, 52, "Mob weapon material by difficulty level")
    draw_rates(fig.add_subplot(gs[3]), 52)
    axv = fig.add_subplot(gs[4])
    draw_villager(axv, 52)
    _carriage_axis(axv, 52)
    fig.suptitle("Dungeon Train — difficulty progression (default config: 20 carriages/level, 1-level delay)",
                 x=0.06, ha="left", fontsize=14, weight="medium")
    _save(fig, "progression-overview.png")


def fig_gear_materials():
    _style()
    fig = plt.figure(figsize=(10, 6.2))
    gs = fig.add_gridspec(2, 1, hspace=0.5)
    draw_bands(fig.add_subplot(gs[0]), ARMOR, 52, "Armour material")
    axw = fig.add_subplot(gs[1])
    draw_bands(axw, WEAPON, 52, "Weapon material")
    axw.set_xlabel("difficulty level")
    _carriage_axis(axw, 52)
    _save(fig, "gear-materials.png")


def fig_buff_ladder():
    _style()
    fig, ax = plt.subplots(figsize=(10, 5.4))
    xmax = 95
    for i, (name, start, ramp, maxc) in enumerate(EFFECTS):
        y = len(EFFECTS) - 1 - i
        col = C["pre50"] if start <= 50 else C["post50"]
        ax.barh(y, min(ramp, xmax - start), left=start, height=0.55, color=col, alpha=0.28)
        ax.barh(y, xmax - (start + ramp), left=start + ramp, height=0.55, color=col, alpha=0.6)
        ax.plot([start], [y], "o", color=col, ms=5)
        ax.text(xmax - 0.5, y, f"{int(maxc*100)}%", va="center", ha="right", fontsize=9, color=col)
    ax.set_yticks(range(len(EFFECTS)))
    ax.set_yticklabels([f"{n}  · lvl {s}" for n, s, *_ in reversed(EFFECTS)], fontsize=9.5)
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.7, len(EFFECTS) - 0.3)
    ax.axvline(50, color=C["mute"], lw=1, ls=(0, (3, 3)))
    ax.text(50, len(EFFECTS) - 0.45, "gear maxed", fontsize=9, color=C["mute"], ha="center")
    ax.set_xlabel("difficulty level")
    ax.set_title("Potion-buff ladder — the post-gear endgame (infinite-duration mob buffs)")
    _carriage_axis(ax, xmax)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    _save(fig, "buff-ladder.png")


def fig_early_game():
    _style()
    fig = plt.figure(figsize=(10, 9))
    gs = fig.add_gridspec(3, 1, height_ratios=[0.85, 1.1, 1.0], hspace=0.5)
    draw_ribbon(fig.add_subplot(gs[0]), 100)
    levels = [0, 1, 2, 3]
    ranges = ["0–39c", "40–59c", "60–79c", "80–99c"]

    # equip rates as grouped bars
    ax = fig.add_subplot(gs[1])
    width = 0.26
    bars = [("armour", C["armor"], lambda L: min(1, L / 12.5)),
            ("weapon", C["weapon"], lambda L: min(1, L / 10)),
            ("enchant", C["enchant"], lambda L: min(1, L / 37.5))]
    for j, (name, col, fn) in enumerate(bars):
        vals = [fn(L) * 100 if L >= 1 else 0 for L in levels]
        xpos = [k + (j - 1) * width for k in range(len(levels))]
        ax.bar(xpos, vals, width=width, color=col, label=name)
        for xp, v in zip(xpos, vals):
            if v > 0:
                ax.text(xp, v + 0.6, f"{v:.0f}%", ha="center", va="bottom", fontsize=8.5, color=C["ink"])
    ax.text(0, 14, "vanilla\n(no gear)", ha="center", va="center", fontsize=9, color=C["mute"])
    ax.set_xticks(range(len(levels)))
    ax.set_xticklabels([f"Level {L}\n{r}" for L, r in zip(levels, ranges)], fontsize=9.5)
    ax.set_ylim(0, 34)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_title("Equip rates by level (0–3)")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    # leather/wood material weight as grouped bars
    ax2 = fig.add_subplot(gs[2])
    mats = [("leather", C["leather"], (1, 3, 8, 15)), ("wood", C["wood"], (1, 3, 5, 10))]
    for j, (name, col, p) in enumerate(mats):
        vals = [mat_weight(L, *p) if L >= 1 else 0 for L in levels]
        xpos = [k + (j - 0.5) * 0.34 for k in range(len(levels))]
        ax2.bar(xpos, vals, width=0.34, color=col, label=name)
        for xp, v in zip(xpos, vals):
            if v > 0:
                ax2.text(xp, v + 1.5, f"{v:.0f}", ha="center", va="bottom", fontsize=8.5, color=C["ink"])
    ax2.text(0, 50, "no gear", ha="center", va="center", fontsize=9, color=C["mute"])
    ax2.set_xticks(range(len(levels)))
    ax2.set_xticklabels([f"Level {L}\n{r}" for L, r in zip(levels, ranges)], fontsize=9.5)
    ax2.set_ylim(0, 112)
    ax2.set_ylabel("pool weight")
    ax2.set_title("Gear material (leather armour / wood weapon) — golden a flat rare sprinkle")
    ax2.legend(loc="upper left", fontsize=9, frameon=False)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)

    fig.suptitle("Dungeon Train — early game, difficulty levels 0–3 (first ~100 carriages)",
                 x=0.06, ha="left", fontsize=14, weight="medium")
    _save(fig, "early-game-levels-0-3.png")


def _save(fig, name):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {path.relative_to(WIKI_REPO)}")


def main():
    fig_overview()
    fig_gear_materials()
    fig_buff_ladder()
    fig_early_game()
    print("done.")


if __name__ == "__main__":
    main()
