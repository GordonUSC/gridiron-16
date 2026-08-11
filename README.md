# GRIDIRON 16

Madden NFL '96-style Sega Genesis sprites for **58 teams**: all 32 NFL clubs (2026 uniforms), the 8 Ivy League programs, and all 18 Big Ten schools.

**Live:** https://gordonusc.github.io/gridiron-16/

Use ← and → to change team. Press **R** to reroll the roster.

---

## What this actually is

Every sprite is drawn inside the real constraints of the Sega Genesis VDP, not a filter that makes things look retro:

| Constraint | Value |
|---|---|
| Colours on screen | 61–64, from a master palette of 512 |
| Per sprite | one 16-colour palette line, index 0 transparent → **15 usable** |
| Colour depth | 9-bit, 3 bits per channel |
| Sprite cell | 24×32 px = 3×4 tiles (a legal Genesis sprite size) |
| Tile | 8×8 px, 4bpp |
| Hardware ramp | `0 · 52 · 87 · 116 · 144 · 172 · 206 · 255` |

Both teams in a matchup would share **one tile set** and differ only by palette line. That is how 16-bit sports games shipped a whole league without a sprite set per club.

## The interesting problem

Snapping each RGB channel to its nearest legal step is what the maths says, and it is visually wrong. It drains hue out of dark kits — Packers green `#203731` lands on **flat grey**, and so do Browns brown and Michigan State green.

So the matcher here searches the full 512-colour gamut and weights hue and saturation against raw brightness, then lifts kits darker than the console's darkest non-black step (52). That is the judgement a 1995 artist made by eye, written down.

Two rules fall out of it:

- **Black kits** (Steelers, Raiders, Bengals) render as very dark grey with a black outline. A true-black jersey dissolves into its own outline.
- **White kits** (Cowboys) shade *downward* into grey, because white has no room to go lighter.

## Jersey numbers

Random 1–99, but drawn from the traditional NFL range **for the position** — a 74 is a tackle, not a receiver. The number colour follows the order a kit designer works (pants → trim → white → black), which produces Steelers gold on black, Michigan maize on navy and USC gold on cardinal with no team hardcoded.

Skin tone varies across five legal ramps. On a 15-colour budget that is a choice, not a constraint.

## Sources

- [Mega Cat Studios VDP Graphics Guide](https://megacatstudios.com/blogs/retro-development/sega-genesis-mega-drive-vdp-graphics-guide-v1-2a-03-14-17)
- [Raster Scroll: Overview of the VDP](https://rasterscroll.com/mdgraphics/vdp-overview/)
- [Accurate mapping of MD 9-bit to 24-bit colour codes](https://gendev.spritesmind.net/forum/viewtopic.php?t=1389)
- [Sega-16: Madden NFL '96 review](https://www.sega-16.com/2011/06/madden-nfl-96/)
- Colours: [Team Color Codes](https://teamcolorcodes.com/nfl-team-color-codes/), [TruColor](https://www.trucolor.net/portfolio/ivy-league-official-colors-and-nicknames-1954-1955-through-present/)
- 2026 uniforms: [Yahoo Sports tracker](https://sports.yahoo.com/articles/nfl-uniforms-2026-tracking-jersey-162244612.html), [NFL.com on the Titans rebrand](https://www.nfl.com/news/new-age-titans-unveil-new-look-logo-uniforms-and-helmets)

## `tools/`

Python that generated the earlier passes and the verification sheets:

- `madden_assets.py` — hand-authored 16×24 sprite set, 3 views, 4-frame run cycles
- `madden_field.py` — field tileset plus a full 320×224 screen composite with the real per-scanline sprite budget check
- `gen_sprites.py` — the parametric render-and-downsample pass (pose a skeleton, light it, crush it), which is how EA actually worked before the hand-cleanup
- `allteams.py` — mirrors the page's colour logic in Python to verify every emitted colour is one of the legal 512

## Known limits

The sprite is flat cel-shaded. Madden '96 was **pre-rendered** — 3D models baked down to 2D frames. This is a '93 silhouette wearing a '96 colour pipeline. No helmet decals, and back view only.
