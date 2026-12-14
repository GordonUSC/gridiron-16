# GRIDIRON 16

Madden NFL '96-style Sega Genesis sprites for **102 teams across two sports**: all 32 NFL clubs (2026 uniforms), the 8 Ivy League programs, all 18 Big Ten schools, all 30 MLS clubs of the 2026 season, and all 14 franchises the World League of American Football ever fielded (1991-1997).

**Live:** https://gordonusc.github.io/gridiron-16/

Use ← and → to change team. Press **R** to reroll the roster. Move the pointer over the stage to tilt it. Any team is linkable by league and abbreviation: `#MLS-SEA`, `#WLAF-ORL`, `#NFL-PIT`.

---

## What this actually is

Every sprite is drawn inside the real constraints of the Sega Genesis VDP, not a filter that makes things look retro:

| Constraint | Value |
|---|---|
| Colours on screen | 61–64, from a master palette of 512 |
| Per sprite | one 16-colour palette line, index 0 transparent → **15 usable** |
| Palette spend | 1 outline + 3 head + 3 shirt + 3 legs + 2 skin + 1 boot + 1 trim + 1 number |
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

## The other body

A footballer and a footballer are not the same shape, so MLS gets a second silhouette rather than a recoloured first one. The gridiron sprite is 20px across the shoulders because those are pads, and its head is oversized because that is a helmet. The soccer sprite is 16px across, bare-headed, with short sleeves, bare forearms, shorts and socks that stop at the knee. Same cell, same tile budget, same single palette line.

The three kit ramps just mean different things: **shirt / shorts / socks** instead of **jersey / pants / trim**, and the helmet's three entries go to hair — which costs nothing, because under a helmet you never see hair and bare-headed you never see a helmet.

The pitch is mown in **vertical** stripes, because that is how a pitch is cut for a camera; the gridiron is banded across for the yard lines.

No goalkeeper. The laws require the keeper to clash with both teams and both sets of officials, so a keeper in the team kit is the one player this page could not honestly draw.

## Numbers

Random, but drawn from the traditional range **for the position**. On the gridiron a 74 is a tackle, not a receiver. In the soccer kit the grammar is older and tighter: the back four are 2-3-4-5, the 6 sits, the 8 runs, the 10 is the playmaker and the 9 scores.

The number colour follows the order a kit designer works (kit colour → trim → white → black), which produces Steelers gold on black, Michigan maize on navy, USC gold on cardinal, Columbus black on gold and Nashville navy on electric gold with no team hardcoded. Candidates are the kit's own mid tones and never the light tones the ramp derived from them — the light tone of a black short is grey, and no club has ever put grey numbers on a shirt to mean black.

Skin tone varies across five legal ramps, hair across six. On a 15-colour budget those are choices, not constraints.

## The WLAF problem

Thirty-two NFL clubs publish their hex. A league that folded in 1997 publishes nothing, so the fourteen WLAF kits were **reconstructed rather than looked up**, three ways at once:

- helmet shells read off [Gridiron Helmets](https://www.gridironhelmets.com/wlaf-1991-1992.html)' photography of the actual 1991–92 shells
- accent colours sampled pixel-by-pixel out of the logo artwork on [SportsLogos.net](https://www.sportslogos.net/teams/list_by_league/100/WLAF/WLAF/logos/)
- both cross-checked against the colour names in each club's Wikipedia infobox

The reference plate on the page shows the working, and each card's badge says which source carried the helmet — because that is the call most likely to be wrong.

Two corrections the photography forced, both of which a colour list alone would have got wrong:

- The **Orlando Thunder** wore a **white** helmet with a light-blue and gold bolt. The famous fluorescent green was the jersey only — it does not appear in the logo at all.
- The **Montreal Machine** shell was **maroon** with a silver flash, not silver.

A logo palette is not a kit.

## The 3D

Four techniques, each tied to something the page is already about rather than bolted on:

1. **The plane stack is real.** A Mega Drive builds a frame by compositing three things the hardware keeps genuinely separate — scroll Plane B behind, the sprite layer, Plane A in front. So the field and the player are two canvases, not one, stacked on separate Z planes inside a `preserve-3d` perspective scene. Tilt the stage and they slide against each other the way parallax planes actually did. Plane B is scaled by exactly the amount the perspective divide shrinks it, so at rest it lines up pixel-for-pixel and the separation only appears once you move.
2. **One pointer signal drives three things** — the tilt, the specular sweep on the CRT glass, and how far the planes separate. Coupling them is what stops it reading as a div that rotates. Tilt is capped at 7°; past about 8° the pixels smear.
3. **The reference cards flip on Y.** Two states of the same fact — what the source says and what the console can name — are a front and a back, not two boxes side by side. You should have to turn the page to check a translation.
4. **Scroll-driven entrance** via a native `animation-timeline: view()`, so the cards rise out of depth off the compositor with no scroll listener and no JavaScript. Behind `@supports`; where it has not shipped the cards are simply already in place.

All four are off under `prefers-reduced-motion`.

## Sources

- [Mega Cat Studios VDP Graphics Guide](https://megacatstudios.com/blogs/retro-development/sega-genesis-mega-drive-vdp-graphics-guide-v1-2a-03-14-17)
- [Raster Scroll: Overview of the VDP](https://rasterscroll.com/mdgraphics/vdp-overview/)
- [Accurate mapping of MD 9-bit to 24-bit colour codes](https://gendev.spritesmind.net/forum/viewtopic.php?t=1389)
- [Sega-16: Madden NFL '96 review](https://www.sega-16.com/2011/06/madden-nfl-96/)
- Colours: [Team Color Codes](https://teamcolorcodes.com/nfl-team-color-codes/), [TruColor — Ivy](https://www.trucolor.net/portfolio/ivy-league-official-colors-and-nicknames-1954-1955-through-present/), [TruColor — MLS](https://www.trucolor.net/portfolio/major-league-soccer-official-colors-1996-through-present/)
- 2026 uniforms: [Yahoo Sports tracker](https://sports.yahoo.com/articles/nfl-uniforms-2026-tracking-jersey-162244612.html), [NFL.com on the Titans rebrand](https://www.nfl.com/news/new-age-titans-unveil-new-look-logo-uniforms-and-helmets)
- MLS roster: [2026 MLS season](https://en.wikipedia.org/wiki/2026_Major_League_Soccer_season) — 30 clubs, the first season in over twenty years with no expansion side, after the league paused at 30 until the World Cup
- WLAF: [Gridiron Helmets 1991–92](https://www.gridironhelmets.com/wlaf-1991-1992.html), [SportsLogos.net WLAF](https://www.sportslogos.net/teams/list_by_league/100/WLAF/WLAF/logos/), [World League of American Football](https://en.wikipedia.org/wiki/World_League_of_American_Football)

## `tools/`

Python that generated the earlier passes and the verification sheets:

- `madden_assets.py` — hand-authored 16×24 sprite set, 3 views, 4-frame run cycles
- `madden_field.py` — field tileset plus a full 320×224 screen composite with the real per-scanline sprite budget check
- `gen_sprites.py` — the parametric render-and-downsample pass (pose a skeleton, light it, crush it), which is how EA actually worked before the hand-cleanup
- `allteams.py` — mirrors the page's colour logic in Python to verify every emitted colour is one of the legal 512

## Known limits

The sprites are flat cel-shaded. Madden '96 was **pre-rendered** — 3D models baked down to 2D frames. This is a '93 silhouette wearing a '96 colour pipeline. No helmet decals, no crests, and back view only. The football sprite now carries the small '96 details (sleeve stripes, taped wrists, pants stripes, sock bands, neck roll), but it is still not pre-rendered 3D.

## Photoreal

`img/` holds six generated studio-photo jerseys (Higgsfield, gpt_image_2_5; full-size originals in `tools/photoreal-originals/`). They are illustrations, not specs. The Orlando Thunder render mirrors one numeral.

Every kit here is the **home** kit, drawn as a single palette line. Real clubs carry three or four; the WLAF's away sets in particular are not represented.

The WLAF colours are a **reconstruction, not a specification** — see above. The three clubs that only ever played in the 1995–97 European league (Amsterdam, Rhein, Scottish) had no 1991–92 shell to photograph, so their helmets came from logo art and their badge says so. Where the sources disagreed, the photograph won.

## Matchup lab

Open **Matchup lab** beside Team select or use the USC vs UCLA shortcut. Choose two teams from the full catalog, then try grayscale, pull back, or test a hypothetical white shirt for team B. The ratio is the relative luminance contrast between the two displayed midtones, a design prompt rather than a pass/fail score. The five-read challenge normalizes number, skin and hair so those details cannot give away the answer. There is no clock.

Single-team links such as `#B1G-USC` still work. Pairs use `#B1G-USC~IVY-HAR` with optional flags in the last segment, such as `~GFW` for grayscale, far view and white shirt. The lab reuses the catalog palette and sprite renderer. A test shirt never mutates the catalog.

To review, load the two reds preset, toggle B's test shirt, and compare the displayed ratio before and after. Finish five reads and return to the same matchup. Reload the copied link, then return to Team select and verify the arrow keys. On a 390px viewport, check that the swatch pairs wrap without sideways scrolling.
