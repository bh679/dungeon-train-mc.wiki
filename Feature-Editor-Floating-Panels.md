# Editor floating panels + template-type menus + on-top teleport

**Since:** [v0.115.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.115.0) — [PR #156](https://github.com/bh679/dungeon-train-mc/pull/156)

Three new in-world UI families that float above editor templates plus a
landing-on-top default teleport so authors can scan and edit templates
without first stepping inside the cage. Applies uniformly to every editor
category — carriages, contents, parts (FLOOR / WALLS / ROOF / DOORS),
tracks, pillar sections, stairs adjuncts, tunnels.

## Per-plot label panel

A small billboarded panel hovers above each stamped template's cage. Always
visible: the template name and pick weight (`×N`). Visible only when the
player is standing in (or on top of) that specific plot:

- `[ - ]   ×N   [ + ]` — weight arrows; click to bump up or down.
- `[ Save ]` `[ R ]` `[ C ]` — Save / Reset / Clear, proportional widths
  (70% / 15% / 15%). Same dispatch the keyboard menu uses; targets the
  panel's specific plot regardless of where the player is standing.
- `[  Contents  ]` — carriage panels only; opens the per-carriage Contents
  allow-list drilldown.
- `[  Enter  ]` — teleports the player **inside** the cage (under the
  default on-top landing). Visible only when already inPlot.

A bright green frame draws around the panel for the player's current plot
— the same visual cue used in the row's start menu's active-row tint.

Click the panel's **name** anywhere (in or out of plot) to teleport to
that template.

## Template-type menu

> **Superseded in [v0.135.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.135.0)
> by the [Template navigation menu](Feature-Template-Navigation-Menu).** The
> per-row panel was replaced with a wider nav panel that adds a category bar,
> a tab strip across every type in the active category, and inline sub-variant
> cells next to every variant that has children. The section below describes
> the original v0.115.0 behaviour for archival reference.

A second panel floats at the start of every variant row in the active
category — one menu per row. Header shows the type name (e.g. `Carriages`,
`Floor`, `Pillar Bottom`, `Tunnel Section`); below it, every variant in
the row appears as a row with a name cell and a weight cell. Cells are
independently clickable:

- **Header click** — teleport to the first variant in this row. Useful
  as a "jump to start of this row" shortcut.
- **Variant name click** — teleport to that variant's plot.
- **Weight cell click** — `+1` (shift-click `-1`). Same per-category
  weight slash command the per-plot panel's `± `arrows dispatch.
- **Active row** — soft green tint highlights the variant the player is
  currently standing in. Same green family as the in-plot panel border.

When the player is inside a plot, a **companion duplicate** of that
template's type menu floats next to the per-plot panel. The two share the
per-plot panel's billboard frame (same world anchor, same cylindrical
basis) and the companion is translated `+X` in panel-local space — they
read as one extended UI rather than two independent floaters.

## On-top default teleport

Every editor `enter()` method now defaults to landing the player on top
of the cage (`Y = origin.y + footprint.y + 1`) instead of inside it
(`Y = origin.y + 1`). Applies to:

- `/dt editor enter <variant>` — carriages
- `/dt editor contents enter <id>` — contents
- `/dt editor part enter <kind> <name>` — parts
- `/dt editor track enter` — track tile
- `/dt editor pillar enter <bare-name>` — pillar sections + adjuncts
- `/dt editor enter tunnel_<variant>` — tunnels

…plus every label-panel name click, every type-menu name click, and every
type-menu header click — they all dispatch the same enter slash commands.

`plotContaining` upper Y bound was bumped by `+2` in every editor's
containment check so a player on top of the cage still counts as inPlot:
the green border, action row, and Enter button stay visible.

The per-plot panel's new `[Enter]` button reverses this — it dispatches a
new `EditorPlotActionPacket.Action.ENTER_INSIDE` that calls
`enter(player, model, false)` to drop the player to the floor.

## Worldspace scaling

Both panel families consume `ClientDisplayConfig.getWorldspaceScale()`
(the same value the X menu, parts panel, and block-variant menu use), so
the Options menu's worldspace slider scales them in real time. Their
raycasts divide the camera-ray hit by the same scale so cell rectangles
stay aligned with the visible cells regardless of the player's chosen
size.

## Networking

Three new packets:

- `EditorPlotLabelsPacket` — server → client snapshot of the per-plot
  label state for the active editor category. Per-player, dedup'd.
- `EditorPlotActionPacket` — client → server SAVE / RESET / CLEAR /
  ENTER_INSIDE actions, keyed by `(category, modelId, modelName)` so the
  server targets the correct plot without needing the player to be there.
- `EditorTypeMenusPacket` — server → client snapshot of the type menus
  with an `isCompanion` flag for the in-plot duplicate.

All three live on `PROTOCOL_VERSION = "19"`. A new
`EditorStampedCategoryState` global tracks which category is currently
stamped so the panels persist as long as the structures themselves are
present — leaving the cage doesn't clear the panels.
