#!/usr/bin/env python3
"""
Genesis-legal sprite generator, Madden-96 style.

Pipeline mirrors the real EA pipeline:
  1. pose a joint skeleton
  2. "render" it with real lighting at 4x supersample
  3. downsample hard to the target cell
  4. quantize to a 15-colour Genesis palette line

Every output colour is snapped to the measured VDP intensity ramp
{0,52,87,116,144,172,206,255} so it is byte-exact on hardware.
"""
import math, os
import numpy as np
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
S = 4                      # supersample factor
CELL = 32                  # sprite cell = max Genesis sprite (4x4 tiles)

RAMP = [0, 52, 87, 116, 144, 172, 206, 255]
def snap(c):
    return tuple(min(RAMP, key=lambda v: abs(v - x)) for x in c)

# ---------------------------------------------------------------- palette
# index 0 is transparent. 15 usable colours, exactly one VDP palette line.
PAL_PLAYER = [
    (255, 0, 255),      # 0  transparent key
    (0, 0, 0),          # 1  outline
    (0, 52, 87),        # 2  navy dark
    (0, 87, 144),       # 3  navy mid
    (52, 144, 206),     # 4  navy light
    (116, 116, 144),    # 5  white kit dark
    (172, 172, 206),    # 6  white kit mid
    (255, 255, 255),    # 7  white kit light
    (87, 52, 52),       # 8  skin dark
    (144, 87, 52),      # 9  skin mid
    (206, 144, 116),    # 10 skin light
    (116, 0, 0),        # 11 red dark
    (206, 52, 52),      # 12 red bright
    (52, 52, 52),       # 13 shoe dark
    (87, 87, 87),       # 14 shoe mid
    (206, 172, 52),     # 15 gold facemask
]
PAL_PLAYER = [snap(c) for c in PAL_PLAYER]

# material -> (dark, mid, light) palette indices
MAT = {
    'helmet': (2, 3, 4),
    'jersey': (2, 3, 4),
    'pants':  (5, 6, 7),
    'skin':   (8, 9, 10),
    'stripe': (11, 12, 12),
    'shoe':   (13, 14, 6),
    'mask':   (15, 15, 7),
    'number': (6, 7, 7),
}

LX, LY, LZ = -0.55, -0.60, 0.58          # light, upper-left, toward viewer
_n = math.sqrt(LX*LX + LY*LY + LZ*LZ)
LX, LY, LZ = LX/_n, LY/_n, LZ/_n


class Canvas:
    """Supersampled render target holding material id, shade and depth."""
    def __init__(self, w, h):
        self.w, self.h = w*S, h*S
        self.mat = np.zeros((self.h, self.w), dtype=np.int16)   # 0 = empty
        self.shade = np.zeros((self.h, self.w), dtype=np.float32)
        self.z = np.full((self.h, self.w), -1e9, dtype=np.float32)
        self.mats = {}
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.px = (xx + 0.5) / S
        self.py = (yy + 0.5) / S

    def _mid(self, name):
        if name not in self.mats:
            self.mats[name] = len(self.mats) + 1
        return self.mats[name]

    def capsule(self, name, p0, p1, r0, r1, z):
        """Lit round capsule. Normal is cylindrical, so it reads as a limb."""
        x0, y0 = p0; x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L2 = dx*dx + dy*dy
        if L2 < 1e-9:
            L2 = 1e-9
        t = ((self.px - x0)*dx + (self.py - y0)*dy) / L2
        t = np.clip(t, 0.0, 1.0)
        cx, cy = x0 + t*dx, y0 + t*dy
        ox, oy = self.px - cx, self.py - cy
        d = np.sqrt(ox*ox + oy*oy)
        r = r0 + (r1 - r0)*t
        inside = d <= r

        L = math.sqrt(L2)
        ax, ay = dx/L, dy/L
        pxn, pyn = -ay, ax                      # axis perpendicular
        u = np.clip((ox*pxn + oy*pyn) / np.maximum(r, 1e-6), -1, 1)
        nz = np.sqrt(np.maximum(0.0, 1.0 - u*u))
        ndl = (pxn*LX + pyn*LY)*u + nz*LZ

        zz = z + nz*0.35
        w = inside & (zz > self.z)
        self.mat[w] = self._mid(name)
        self.shade[w] = ndl[w]
        self.z[w] = zz[w]

    def sphere(self, name, c, r, z, squash=1.0):
        cx, cy = c
        ox = (self.px - cx)
        oy = (self.py - cy) / squash
        d = np.sqrt(ox*ox + oy*oy)
        inside = d <= r
        nx, ny = ox/r, oy/r
        nz = np.sqrt(np.maximum(0.0, 1.0 - np.clip(nx*nx + ny*ny, 0, 1)))
        ndl = nx*LX + ny*LY + nz*LZ
        zz = z + nz*0.5
        w = inside & (zz > self.z)
        self.mat[w] = self._mid(name)
        self.shade[w] = ndl[w]
        self.z[w] = zz[w]

    def resolve(self, mat_names, coverage=0.40, outline=True):
        """Downsample SxS -> 1 and quantize shade to the 3-tone material ramp."""
        h, w = self.h//S, self.w//S
        out = np.zeros((h, w), dtype=np.uint8)
        m = self.mat.reshape(h, S, w, S).transpose(0, 2, 1, 3).reshape(h, w, S*S)
        s = self.shade.reshape(h, S, w, S).transpose(0, 2, 1, 3).reshape(h, w, S*S)
        inv = {v: k for k, v in self.mats.items()}
        for y in range(h):
            for x in range(w):
                cellm, cells = m[y, x], s[y, x]
                nz = cellm > 0
                if nz.sum() < coverage*S*S:
                    continue
                ids, cnt = np.unique(cellm[nz], return_counts=True)
                top = ids[np.argmax(cnt)]
                sel = cellm == top
                sh = float(cells[sel].mean())
                dark, mid, lite = MAT[inv[top]]
                out[y, x] = dark if sh < 0.34 else (mid if sh < 0.74 else lite)
        if outline:
            out = add_outline(out)
        return out


def add_outline(idx, dark_map=None):
    """Darken silhouette edge pixels to the material's dark tone. Keeps size."""
    h, w = idx.shape
    o = idx.copy()
    darkest = {}
    for name, (d, m, l) in MAT.items():
        darkest[m] = d
        darkest[l] = d
        darkest[d] = d
    for y in range(h):
        for x in range(w):
            if idx[y, x] == 0:
                continue
            edge = False
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = y+dy, x+dx
                if ny < 0 or nx < 0 or ny >= h or nx >= w or idx[ny, nx] == 0:
                    edge = True
                    break
            if edge:
                o[y, x] = darkest.get(int(idx[y, x]), int(idx[y, x]))
    return o


# ---------------------------------------------------------------- the rig
# Proportions, in the 32px cell. Roughly 3.5 heads tall, which is the
# 16-bit sports-sprite convention: readable helmet, exaggerated pads, long legs.
HEAD_Y   = 5.3     # helmet centre
HEAD_R   = 4.9
SHLD_Y   = 12.2    # shoulder line
WAIST_Y  = 19.0
HIP_Y    = 19.8
FOOT_Y   = 30.5
SHLD_HW  = 6.5     # shoulder half-width (pads)
WAIST_HW = 3.9


def _legs(c, cx, hipy, sw, calf_mat, splay):
    for side, ph in ((-1, sw), (1, -sw)):
        lift = max(0.0, ph)
        hx = cx + side*2.6
        kx = hx + side*splay*(1.0 + 0.35*lift)
        ky = hipy + 5.4 - 2.3*lift
        fx = kx + side*0.5
        fy = FOOT_Y - 3.6*lift
        z = 0.25 - 0.45*ph if calf_mat == 'pants' else 0.25 + 0.45*ph
        c.capsule('pants', (hx, hipy), (kx, ky), 2.5, 1.85, z)          # thigh
        c.capsule(calf_mat, (kx, ky), (fx, fy - 1.7), 1.75, 1.3, z)     # calf
        c.capsule('shoe', (fx, fy - 1.9), (fx + side*0.4, fy - 0.3), 1.35, 1.15, z + .05)
        c.capsule('shoe', (fx - side*0.2, fy - 0.4), (fx + side*0.9, fy), 1.1, 0.95, z + .06)


def _torso(c, cx, shy, hipy, num_y, numbers=True):
    # One fused mass. Wide dome at the pads tapering to the waist: the
    # pad wedge IS the football silhouette, so it must not read as spikes.
    c.capsule('jersey', (cx - 4.4, shy + 0.2), (cx + 4.4, shy + 0.2), 3.9, 3.9, 0.50)
    c.capsule('jersey', (cx, shy + 1.0), (cx, hipy), 5.0, WAIST_HW, 0.55)
    if numbers:
        c.capsule('number', (cx - 1.6, num_y), (cx - 1.6, num_y + 1.6), 0.6, 0.6, 0.72)
        c.capsule('number', (cx + 1.6, num_y), (cx + 1.6, num_y + 1.6), 0.6, 0.6, 0.72)


def _arms(c, cx, shy, sw, front):
    # Arms hug the body. They attach inside the pad line so no gap opens up.
    for side, ph in ((-1, -sw), (1, sw)):
        sx = cx + side*(SHLD_HW - 1.9)
        ex = sx + side*(1.9 + 0.6*ph)
        ey = shy + 4.6 - 1.4*ph
        hx2 = ex + side*(0.5 + 0.4*ph)
        hy2 = ey + 4.0 - 2.6*ph
        z = (1.5 if ph > 0 else 0.30) if front else (1.0 if ph > 0 else 0.30)
        c.capsule('jersey', (sx, shy + 1.4), (ex, ey), 2.2, 1.55, z)
        c.capsule('skin',   (ex, ey), (hx2, hy2), 1.45, 1.15, z)
        c.sphere('skin', (hx2, hy2 + 0.4), 1.3, z + 0.1)


def player_back(t):
    """Back view, running away from camera. The default Madden view."""
    c = Canvas(CELL, CELL)
    sw = math.sin(2*math.pi*t)
    bob = abs(math.sin(2*math.pi*t)) * 0.8
    shy, hipy = SHLD_Y - bob, HIP_Y - bob

    _legs(c, 16.0, hipy, sw, 'pants', splay=1.0)
    _torso(c, 16.0, shy, hipy, shy + 2.6)
    _arms(c, 16.0, shy, sw, front=False)

    hy = HEAD_Y - bob
    c.sphere('helmet', (16.0, hy), HEAD_R, 1.6, squash=0.95)
    c.capsule('stripe', (16.0, hy - 4.2), (16.0, hy + 3.4), 0.7, 0.7, 2.2)  # centre stripe
    return c


def player_front(t):
    """Front view, running toward camera. Facemask and bare calves visible."""
    c = Canvas(CELL, CELL)
    sw = math.sin(2*math.pi*t)
    bob = abs(math.sin(2*math.pi*t)) * 0.8
    shy, hipy = SHLD_Y - bob, HIP_Y - bob

    _legs(c, 16.0, hipy, sw, 'skin', splay=1.15)
    _torso(c, 16.0, shy, hipy, shy + 2.4)
    _arms(c, 16.0, shy, sw, front=True)

    hy = HEAD_Y - bob
    c.sphere('helmet', (16.0, hy), HEAD_R, 1.6, squash=0.95)
    c.capsule('stripe', (16.0, hy - 4.2), (16.0, hy - 0.2), 0.7, 0.7, 2.2)
    c.capsule('mask', (16.0 - 2.9, hy + 2.6), (16.0 + 2.9, hy + 2.6), 0.75, 0.75, 2.4)
    c.capsule('mask', (16.0, hy + 1.2), (16.0, hy + 3.3), 0.65, 0.65, 2.5)
    return c


def player_side(t):
    """Side view, running right. Torso leans into the run."""
    c = Canvas(CELL, CELL)
    sw = math.sin(2*math.pi*t)
    bob = abs(math.sin(2*math.pi*t)) * 0.8
    shy, hipy = SHLD_Y - bob, HIP_Y - bob
    cx = 14.6

    for lead, ph in ((-1, -sw), (1, sw)):
        hx = cx + 0.6
        kx = hx + 3.6*ph
        ky = hipy + 5.2 - 1.4*max(0, ph)
        fx = kx + 2.8*ph + 0.8
        fy = FOOT_Y - 3.0*max(0, ph)
        z = 1.0 if lead > 0 else 0.10
        c.capsule('pants', (hx, hipy), (kx, ky), 2.5, 1.85, z)
        c.capsule('skin',  (kx, ky), (fx, fy - 1.6), 1.75, 1.3, z)
        c.capsule('shoe',  (fx - 0.7, fy - 0.6), (fx + 1.6, fy - 0.1), 1.15, 1.0, z + .05)

    c.capsule('jersey', (cx + 1.6, shy + 0.4), (cx - 0.6, hipy), 4.4, WAIST_HW, 0.55)
    c.capsule('jersey', (cx + 0.4, shy - 0.4), (cx + 2.6, shy), 3.1, 2.8, 0.50)

    for lead, ph in ((-1, sw), (1, -sw)):
        sx = cx + 1.9
        ex = sx + 3.4*ph
        ey = shy + 4.2 - 1.1*ph
        hx2 = ex + 2.6*ph
        hy2 = ey + 3.2 - 2.4*ph
        z = 1.4 if lead > 0 else 0.25
        c.capsule('jersey', (sx, shy + 0.8), (ex, ey), 2.2, 1.6, z)
        c.capsule('skin',   (ex, ey), (hx2, hy2), 1.5, 1.2, z)
        c.sphere('skin', (hx2, hy2 + 0.4), 1.3, z + 0.1)

    hy = HEAD_Y - bob
    c.sphere('helmet', (cx + 2.2, hy), HEAD_R - 0.1, 1.6, squash=0.96)
    c.capsule('mask', (cx + 5.2, hy + 1.2), (cx + 6.2, hy + 2.5), 0.75, 0.75, 2.4)
    c.capsule('stripe', (cx + 1.6, hy - 4.2), (cx + 0.4, hy + 0.6), 0.75, 0.75, 2.2)
    return c


# ---------------------------------------------------------------- output
def save_indexed(idx, path, pal):
    im = Image.fromarray(idx, mode='P')
    flat = []
    for c in pal:
        flat += list(c)
    flat += [0, 0, 0]*(256 - len(pal))
    im.putpalette(flat)
    im.save(path)
    return im


def sheet(frames, cols, path, pal, scale=1, bg=0):
    n = len(frames)
    rows = (n + cols - 1)//cols
    h, w = frames[0].shape
    out = np.full((rows*h, cols*w), bg, dtype=np.uint8)
    for i, f in enumerate(frames):
        r, cc = divmod(i, cols)
        out[r*h:(r+1)*h, cc*w:(cc+1)*w] = f
    if scale > 1:
        out = np.kron(out, np.ones((scale, scale), dtype=np.uint8))
    return save_indexed(out, path, pal)


if __name__ == '__main__':
    NF = 8
    views = {'back': player_back, 'front': player_front, 'side': player_side}
    allframes = []
    for name, fn in views.items():
        fr = [fn(i/NF).resolve(MAT) for i in range(NF)]
        sheet(fr, NF, f'{OUT}/player_{name}.png', PAL_PLAYER, scale=1)
        allframes += fr
    sheet(allframes, NF, f'{OUT}/player_all_1x.png', PAL_PLAYER, scale=1)
    sheet(allframes, NF, f'{OUT}/player_all_6x.png', PAL_PLAYER, scale=6)
    print('wrote sheets to', OUT)
