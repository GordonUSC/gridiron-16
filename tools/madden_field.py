#!/usr/bin/env python3
"""
Field tileset + a full 320x224 screen composite, built the way the VDP
would actually assemble it:

  palette line 0 -> home team sprites
  palette line 1 -> away team sprites (SAME tiles, different palette line,
                    which is how 16-bit sports games got two teams for the
                    cost of one sprite set)
  palette line 2 -> field plane
  palette line 3 -> scoreboard / HUD

The composite also runs the real hardware budget check: sprites per
scanline and sprite-pixels per scanline, against the 20 / 320 limits.
"""
import os
import numpy as np
from PIL import Image
import madden_assets as M

OUT = os.path.dirname(os.path.abspath(__file__))
snap = M.snap

# ------------------------------------------------- palette line 1: away team
PAL_AWAY = [
    (255, 0, 255),
    (0, 0, 0),
    (116, 0, 0),      # K  crimson dark
    (172, 0, 0),      # N  crimson mid
    (255, 87, 87),    # L  crimson light
    (144, 144, 116),  # P  gold kit shadow
    (206, 206, 172),  # Q  gold kit mid
    (255, 255, 206),  # W  gold kit light
    (87, 52, 52),
    (144, 87, 52),
    (206, 144, 116),
    (206, 172, 52),   # r  gold trim dark  (helmet stripe)
    (255, 255, 87),   # R  gold trim bright
    (52, 52, 52),
    (87, 87, 87),
    (255, 255, 255),  # G  white facemask
]
PAL_AWAY = [snap(c) for c in PAL_AWAY]

# ------------------------------------------------- palette line 2: the field
PAL_FIELD = [
    (0, 87, 52),      # 0  base grass (plane index 0 is a real colour here)
    (0, 52, 52),      # 1  deepest shadow
    (0, 87, 52),      # 2  mow stripe A dark
    (0, 116, 52),     # 3  mow stripe A mid
    (52, 144, 87),    # 4  mow stripe A light
    (0, 52, 52),      # 5  mow stripe B dark
    (0, 87, 52),      # 6  mow stripe B mid
    (0, 116, 52),     # 7  mow stripe B light
    (255, 255, 255),  # 8  yard line
    (206, 206, 206),  # 9  line shading
    (116, 0, 0),      # 10 end zone dark
    (172, 0, 0),      # 11 end zone
    (116, 87, 52),    # 12 worn turf
    (144, 116, 87),   # 13 worn turf light
    (0, 52, 87),      # 14 logo navy
    (206, 172, 52),   # 15 logo gold
]
PAL_FIELD = [snap(c) for c in PAL_FIELD]

# ------------------------------------------------- palette line 3: scoreboard
PAL_HUD = [
    (0, 0, 0), (0, 0, 0), (0, 52, 87), (0, 87, 144), (52, 144, 206),
    (52, 52, 52), (116, 116, 116), (172, 172, 172), (255, 255, 255),
    (206, 172, 52), (255, 255, 87), (116, 0, 0), (206, 52, 52),
    (0, 87, 52), (0, 144, 52), (255, 255, 255),
]
PAL_HUD = [snap(c) for c in PAL_HUD]


# ================================================================ field tiles
def grass_tile(band, seed):
    """8x8 turf tile. The 2-tone checker is a period-correct dither: on a
    composite CRT it blends into a green that is not in the 61-colour budget."""
    d, m, l = (2, 3, 4) if band == 'A' else (5, 6, 7)
    t = np.full((8, 8), m, dtype=np.uint8)
    rng = np.random.RandomState(seed)
    for y in range(8):
        for x in range(8):
            if (x + y) % 2 == 0 and rng.rand() < 0.30:
                t[y, x] = l
            elif rng.rand() < 0.08:
                t[y, x] = d
    return t


def line_tile(band):
    t = grass_tile(band, 7)
    t[3:5, :] = 8
    t[5, :] = 9
    return t


def hash_tile(band):
    t = grass_tile(band, 11)
    t[2:6, 3:5] = 8
    return t


def build_field(w=320, h=200):
    """Yard lines every 26px, mow stripes every 26px, hashes at the numbers."""
    f = np.zeros((h, w), dtype=np.uint8)
    tiles = {('g', 'A'): grass_tile('A', 1), ('g', 'B'): grass_tile('B', 2)}
    for ty in range(0, h, 8):
        band = 'A' if (ty // 26) % 2 == 0 else 'B'
        for tx in range(0, w, 8):
            f[ty:ty+8, tx:tx+8] = tiles[('g', band)][:h-ty, :w-tx]
    # end zone across the top of the drive
    f[0:22, :] = 10
    f[2:20, :] = 11
    # yard lines every 26px = 5 yards
    for y in range(36, h, 26):
        f[y, :] = 8
        f[y+1, :] = 9
    # yard numbers at both numbers positions, every 10 yards
    for i, y in enumerate(range(36, h, 52)):
        lbl = ['40', '30', '20', '10'][i % 4]
        for nx in (44, 262):
            text(f, lbl, nx, y + 8, 8)
    # hash marks
    for y in range(36, h, 26):
        for hx in (110, 206):
            f[y-5:y-1, hx:hx+2] = 8
    # sidelines
    f[:, 0:4] = 8
    f[:, w-4:w] = 8
    return f


# ================================================================ tiny 3x5 font
FONT = {
    '0': ['111', '101', '101', '101', '111'], '1': ['010', '110', '010', '010', '111'],
    '2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '111', '001', '111'],
    '4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'],
    '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '001', '001', '001'],
    '8': ['111', '101', '111', '101', '111'], '9': ['111', '101', '111', '001', '111'],
    'S': ['111', '100', '111', '001', '111'], 'T': ['111', '010', '010', '010', '010'],
    'N': ['110', '111', '101', '101', '101'], 'D': ['110', '101', '101', '101', '110'],
    'R': ['110', '101', '110', '101', '101'], 'A': ['111', '101', '111', '101', '101'],
    'H': ['101', '101', '111', '101', '101'], 'O': ['111', '101', '101', '101', '111'],
    'M': ['101', '111', '101', '101', '101'], 'E': ['111', '100', '110', '100', '111'],
    'W': ['101', '101', '111', '111', '101'], 'Y': ['101', '101', '010', '010', '010'],
    'Q': ['111', '101', '101', '111', '011'], 'K': ['101', '101', '110', '101', '101'],
    'L': ['100', '100', '100', '100', '111'], 'C': ['111', '100', '100', '100', '111'],
    'I': ['111', '010', '010', '010', '111'], 'G': ['111', '100', '101', '101', '111'],
    'P': ['111', '101', '111', '100', '100'], 'U': ['101', '101', '101', '101', '111'],
    'B': ['110', '101', '110', '101', '110'], 'F': ['111', '100', '110', '100', '100'],
    ':': ['000', '010', '000', '010', '000'], '-': ['000', '000', '111', '000', '000'],
    ' ': ['000', '000', '000', '000', '000'], '.': ['000', '000', '000', '000', '010'],
}


def text(buf, s, x, y, col):
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for r in range(5):
            for c in range(3):
                if g[r][c] == '1' and 0 <= y+r < buf.shape[0] and 0 <= x+c < buf.shape[1]:
                    buf[y+r, x+c] = col
        x += 4
    return x


def build_hud(w=320, h=24):
    b = np.full((h, w), 1, dtype=np.uint8)
    b[0, :] = 2
    b[h-1, :] = 5
    b[1:h-1, 0] = 2
    b[1:h-1, w-1] = 2
    # home block
    b[4:20, 8:96] = 2
    text(b, 'HOME', 14, 7, 8)
    text(b, '17', 60, 7, 10)
    # away block
    b[4:20, 224:312] = 11
    text(b, 'AWAY', 232, 7, 8)
    text(b, '14', 284, 7, 10)
    # centre: clock + down
    text(b, '2ND  8:42', 118, 4, 8)
    text(b, '1ST - 10', 124, 13, 9)
    return b


# ============================================================== composite
def to_rgb(idx, pal, transparent=None):
    lut = np.array(pal, dtype=np.uint8)
    return lut[idx]


def blit(dst_rgb, idx, pal, x, y, key=0):
    h, w = idx.shape
    H, Wd = dst_rgb.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(Wd, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1:
        return
    sub = idx[y0-y:y1-y, x0-x:x1-x]
    m = sub != key
    lut = np.array(pal, dtype=np.uint8)
    dst_rgb[y0:y1, x0:x1][m] = lut[sub][m]


# 11 on offense, 11 on defense. (x, y, view, frame)
OFFENSE = [(120, 150), (138, 150), (156, 150), (174, 150), (192, 150),   # OL
           (212, 150),                                                   # TE
           (156, 166), (156, 186),                                       # QB, RB
           (34, 150), (274, 150), (250, 156)]                            # WRs, slot
DEFENSE = [(129, 120), (147, 120), (165, 120), (183, 120),               # DL
           (138, 96), (165, 96), (192, 96),                              # LB
           (40, 78), (272, 78), (96, 62), (220, 62)]                     # DBs


def scanline_budget(placements):
    """The check that decides whether this design runs at all."""
    per = np.zeros(224, dtype=int)
    px = np.zeros(224, dtype=int)
    for (x, y, h, w) in placements:
        per[y:y+h] += 1
        px[y:y+h] += w
    return per, px


if __name__ == '__main__':
    home = M.cycle(M.BACK_BODY, M.BACK_LEG_A, M.BACK_LEG_B)
    away = M.cycle(M.FRONT_BODY, M.FRONT_LEG_A, M.FRONT_LEG_B)
    sideh = M.cycle(M.SIDE_BODY, M.SIDE_LEG_A, M.SIDE_LEG_B)

    field = build_field(320, 200)
    hud = build_hud(320, 24)

    screen = np.zeros((224, 320, 3), dtype=np.uint8)
    screen[24:224] = to_rgb(field, PAL_FIELD)
    screen[0:24] = to_rgb(hud, PAL_HUD)

    placements = []
    for i, (x, y) in enumerate(OFFENSE):
        f = home[i % 4]
        blit(screen, f, M.PAL, x, y)
        placements.append((x, y, 24, 16))
    for i, (x, y) in enumerate(DEFENSE):
        f = away[(i + 2) % 4]
        blit(screen, f, PAL_AWAY, x, y)
        placements.append((x, y, 24, 16))

    # the ball, a 4x3 sprite in the QB's hands
    ball = np.array([[0, 15, 15, 0], [15, 15, 15, 15], [0, 15, 15, 0]], dtype=np.uint8)
    blit(screen, ball, PAL_FIELD, 162, 176)

    Image.fromarray(screen).save(f'{OUT}/screen_1x.png')
    Image.fromarray(screen).resize((320*3, 224*3), Image.NEAREST).save(f'{OUT}/screen_3x.png')

    per, px = scanline_budget(placements)
    print(f'sprites            : {len(placements)}  (limit 80)')
    print(f'peak per scanline  : {per.max()}  (limit 20)')
    print(f'peak px per scanline: {px.max()}  (limit 320)')
    print(f'tightest scanline  : y={int(per.argmax())}')

    # palette strip figure
    strip = np.zeros((4*12, 16*12), dtype=np.uint8)
    Image.fromarray(np.vstack([
        np.repeat(np.repeat(np.array([p], dtype=np.uint8), 12, 0), 24, 1)
        for p in [np.array(M.PAL), np.array(PAL_AWAY), np.array(PAL_FIELD), np.array(PAL_HUD)]
    ])).save(f'{OUT}/palettes.png')
    print('wrote screen + palettes')
