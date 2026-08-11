#!/usr/bin/env python3
"""
Hand-authored Genesis assets, Madden-96 style.

Sprite cell is 16x24 = 2x3 tiles. That size is not arbitrary: with 22
players on the field and a hard limit of 20 sprites / 320 sprite-pixels
per scanline, 32px-wide players cannot co-exist in a goal-line stack.
16 wide is what the hardware actually affords you.

Upper body and legs are authored as separate blocks, which is also how
they were streamed: DPLC uploads only the tiles that changed per frame.
"""
import os
import numpy as np
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
RAMP = [0, 52, 87, 116, 144, 172, 206, 255]
snap = lambda c: tuple(min(RAMP, key=lambda v: abs(v - x)) for x in c)

# --------------------------------------------------------- palette line 0
PAL = [
    (255, 0, 255),   # 0  .  transparent key
    (0, 0, 0),       # 1  X  black
    (0, 52, 87),     # 2  K  navy dark
    (0, 87, 144),    # 3  N  navy mid
    (52, 144, 206),  # 4  L  navy light
    (116, 116, 144), # 5  P  kit shadow
    (172, 172, 206), # 6  Q  kit mid
    (255, 255, 255), # 7  W  kit light
    (87, 52, 52),    # 8  s  skin dark
    (144, 87, 52),   # 9  S  skin mid
    (206, 144, 116), # 10 T  skin light
    (116, 0, 0),     # 11 r  red dark
    (206, 52, 52),   # 12 R  red bright
    (52, 52, 52),    # 13 b  shoe dark
    (87, 87, 87),    # 14 B  shoe mid
    (206, 172, 52),  # 15 G  gold facemask
]
PAL = [snap(c) for c in PAL]
CH = {'.': 0, 'X': 1, 'K': 2, 'N': 3, 'L': 4, 'P': 5, 'Q': 6, 'W': 7,
      's': 8, 'S': 9, 'T': 10, 'r': 11, 'R': 12, 'b': 13, 'B': 14, 'G': 15}
MIRROR = {}   # palette indices are symmetric, so a flip is a plain flip

W = 16


def grid(rows):
    for i, r in enumerate(rows):
        assert len(r) == W, f'row {i} is {len(r)} wide, expected {W}: {r!r}'
    return np.array([[CH[c] for c in r] for r in rows], dtype=np.uint8)


# A true black silhouette (X) is what makes a 16-bit sprite read against a
# busy background. K is reserved for interior shading only.

# ============================================================ BACK VIEW
# The default Madden camera: offense running away from you.
BACK_BODY = grid([
    '.....XXRRXX.....',   # 0  helmet crown, centre stripe
    '....XLLRRNNX....',   # 1
    '....XLNRRNNX....',   # 2
    '....XLNRRNNX....',   # 3
    '....XKNRRNKX....',   # 4
    '....XXKrrKXX....',   # 5  helmet base sits straight on the pads
    '...XLNNNNNNX....',   # 6  pad roll
    '..XLLNNNNNNNNX..',   # 7  shoulder pads, widest point
    '..XLNNNNNNNNNX..',   # 8
    '..XLNNNNNNNNKX..',   # 9
    '..XNXNQNQNNXNX..',   # 10 taper begins; arms break away, two-digit number
    '..XNXNQNQNNXNX..',   # 11
    '..XSXNNNNNNXSX..',   # 12
    '..XSXNNNNNNXSX..',   # 13 hands
    '...XXNNNNNNXX...',   # 14
    '....XNNNNNNX....',   # 15 waist
])

# Leg blocks, 8 rows. Poses 3 and 4 are these mirrored, so a symmetric gait
# costs no extra tiles: the VDP flips a sprite in hardware for free.
BACK_LEG_A = grid([        # left knee driving up, right foot planted
    '....XWQQQQPX....',
    '....XWQXXWQX....',
    '....XWQXXWQX....',
    '....XWQXXWQX....',
    '....XbBXXWQX....',
    '........XWQX....',
    '........XWQX....',
    '........XbBX....',
])
BACK_LEG_B = grid([        # passing position, legs gathered under the hips
    '....XWQQQQPX....',
    '....XWQXXWQX....',
    '....XWQXXWQX....',
    '....XWQXXWQX....',
    '....XWQXXWQX....',
    '....XbBXXWQX....',
    '........XWQX....',
    '........XbBX....',
])

# ============================================================ FRONT VIEW
FRONT_BODY = grid([
    '.....XXRRXX.....',
    '....XLLRRNNX....',
    '....XLNRRNNX....',
    '....XKsSSsNX....',   # 3  face opening
    '....XXGGGGXX....',   # 4  facemask
    '....XXKGGKXX....',   # 5
    '...XLNNNNNNX....',
    '..XLLNNNNNNNNX..',
    '..XLNNNNNNNNNX..',
    '..XLNNNNNNNNKX..',
    '..XNXNQNQNNXNX..',
    '..XNXNQNQNNXNX..',
    '..XSXNNNNNNXSX..',
    '..XSXNNNNNNXSX..',
    '...XXNNNNNNXX...',
    '....XNNNNNNX....',
])
FRONT_LEG_A = grid([       # bare calves face the camera
    '....XWQQQQPX....',
    '....XWQXXWQX....',
    '....XWQXXWQX....',
    '....XsSXXWQX....',
    '....XbBXXWQX....',
    '........XsSX....',
    '........XsSX....',
    '........XbBX....',
])
FRONT_LEG_B = grid([
    '....XWQQQQPX....',
    '....XWQXXWQX....',
    '....XWQXXWQX....',
    '....XsSXXWQX....',
    '....XsSXXsSX....',
    '....XbBXXsSX....',
    '........XsSX....',
    '........XbBX....',
])

# ============================================================ SIDE VIEW
# Facing right. Torso leans into the run, facemask breaks the silhouette.
SIDE_BODY = grid([
    '.....XXRXX......',   # 0
    '....XLLRNNX.....',   # 1
    '....XLNRNNX.....',   # 2
    '....XLNNNNX.....',   # 3
    '....XKNNNNGX....',   # 4  facemask juts forward
    '....XKNNNKGX....',   # 5
    '....XXKKKXX.....',   # 6
    '...XLNNNNNNX....',   # 7
    '..XLLNNNNNNX....',   # 8  pads read as a wedge from the side
    '..XLNNNNNNNX....',   # 9
    '..XLNNNNNNKX....',   # 10
    '..XNNNNNNNXSX...',   # 11 lead arm forward
    '..XNNNNNNXSX....',   # 12
    '.XSXNNNNNX......',   # 13 trailing arm behind
    '.XsXNNNNX.......',   # 14
    '...XNNNNX.......',   # 15
])
SIDE_LEG_A = grid([        # full stride
    '...XWQQQQPX.....',
    '...XsSXXsSX.....',
    '..XsSX..XsSX....',
    '.XsSX....XsSX...',
    '.XsSX.....XsSX..',
    'XbBX......XsSX..',
    '..........XsSX..',
    '..........XbBX..',
])
SIDE_LEG_B = grid([        # gather, legs crossing under the body
    '...XWQQQQPX.....',
    '...XsSXsSX......',
    '...XsSXsSX......',
    '...XsSXXsSX.....',
    '...XsSX.XsSX....',
    '...XbBX.XsSX....',
    '........XsSX....',
    '........XbBX....',
])


def compose(body, leg, bob=0):
    """Stack the 16x16 upper body over the 16x8 leg block, with a run bob."""
    cell = np.zeros((24, W), dtype=np.uint8)
    cell[bob:16 + bob] = body
    legs = leg.copy()
    m = legs > 0
    cell[16:24][m] = legs[m]
    return cell


def cycle(body, la, lb):
    """4-frame run cycle. Frames 3 and 4 are 1 and 2 flipped, which is how
    a symmetric gait was got for free without spending ROM on new tiles."""
    return [
        compose(body, la, bob=0),
        compose(body, lb, bob=1),
        compose(body, la[:, ::-1], bob=0),
        compose(body, lb[:, ::-1], bob=1),
    ]


def save(idx, path, scale=1, pal=None, bg=0):
    """Write a true indexed PNG. rescomp reads this directly, index 0 = clear."""
    a = np.kron(idx, np.ones((scale, scale), dtype=np.uint8)) if scale > 1 else idx
    a = np.ascontiguousarray(a, dtype=np.uint8)
    p = Image.new('P', (a.shape[1], a.shape[0]))
    flat = []
    for c in (pal or PAL):
        flat += list(c)
    flat += [0, 0, 0] * (256 - len(pal or PAL))
    p.putpalette(flat)
    p.frombytes(a.tobytes())
    p.save(path)
    return p


def sheet(frames, cols, path, scale=1, gap=0, bg=0):
    n = len(frames)
    rows = (n + cols - 1) // cols
    h, w = frames[0].shape
    out = np.full((rows * (h + gap) - gap, cols * (w + gap) - gap), bg, dtype=np.uint8)
    for i, f in enumerate(frames):
        r, c = divmod(i, cols)
        out[r * (h + gap):r * (h + gap) + h, c * (w + gap):c * (w + gap) + w] = f
    return save(out, path, scale=scale)


if __name__ == '__main__':
    sets = {
        'back':  cycle(BACK_BODY,  BACK_LEG_A,  BACK_LEG_B),
        'front': cycle(FRONT_BODY, FRONT_LEG_A, FRONT_LEG_B),
        'side':  cycle(SIDE_BODY,  SIDE_LEG_A,  SIDE_LEG_B),
    }
    allf = []
    for name, fr in sets.items():
        sheet(fr, 4, f'{OUT}/md_{name}.png', scale=1)
        allf += fr
    sheet(allf, 4, f'{OUT}/md_all_1x.png', scale=1)
    sheet(allf, 4, f'{OUT}/md_all_10x.png', scale=10, gap=1)
    print('ok')
