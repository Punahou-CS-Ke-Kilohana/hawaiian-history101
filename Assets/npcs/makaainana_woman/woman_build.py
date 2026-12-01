"""Maka'ainana woman, c. 1780-1810: kapa pa'u (layered wrap skirt), kapa kihei over the shoulders
tied at the left shoulder, long hair, lei po'o of fern and 'ilima. Run inside Blender:
exec(open(r"G:\\Hawaiian101\\npcs\\makaainana_woman\\woman_build.py").read())
"""
import sys, importlib, math, os
sys.path.insert(0, r"G:\Hawaiian101\tools\blender")
import numpy as np
from mathutils import Vector
import npclib as L
importlib.reload(L)
from npclib import W, col

OUT = r"G:\Hawaiian101\npcs\makaainana_woman"
os.makedirs(OUT, exist_ok=True)
NAME = "Makaainana_Woman"
SCALE = 0.88  # ~1.66 m
PREVIEW_ONLY = globals().get("PREVIEW_ONLY", False)

L.clean_scene()
L.REG = dict(head=(0, 0, 128, 64), lei=(128, 0, 64, 32), kihei_in=(192, 0, 64, 32),
             hair_in=(128, 32, 64, 32), knot=(192, 32, 32, 32),
             torso=(0, 64, 128, 96), arm=(128, 64, 128, 32), hand=(128, 96, 64, 32),
             foot=(192, 96, 64, 32), leg=(128, 128, 128, 64),
             pau=(0, 160, 128, 64), hairback=(128, 192, 64, 64), kihei=(0, 224, 128, 32))

# Her own face: smaller rounded jaw, soft brow, smaller nose with a low bridge, full lips,
# rounded cheeks, larger eyes, thin arched brows.
FACE = L.face(head_w=.94, head_d=.95, jaw=.82, chin=.9, lips=1.2, nose_w=.809, nose_proj=.8,
              bridge=.7, cheek=1.2, socket=.7, brow=.45, forehead=.005, face_len=.93,
              eye_phi=29, eye_rows=3, eye_w=10, brow_rows=2, brow_style="arch", brow_z=.002,
              mouth_w=.84, mouth_curve=.1, lip=(128, 76, 62), age=0.0, folds=.35)

P = L.default_body()
P["head"] = L.make_head(FACE)
P["leg_x"] = .10
P["torso"] = [  # narrow shoulders and waist, wider hips
    (0.84, 0.0, .075, .065, .065, W(Hips=1), None),
    (0.93, 0.0, .21, .125, .14, W(Hips=1), {1: (0, .02, 0), 7: (0, .02, 0)}),
    (1.02, 0.0, .195, .12, .125, W(Hips=1), None),
    (1.10, 0.0, .16, .105, .10, W(Hips=.5, Spine=.5), None),
    (1.20, 0.0, .155, .10, .10, W(Spine=1), None),
    (1.27, 0.0, .165, .11, .10, W(Spine1=1), None),
    (1.34, 0.0, .18, .12, .10, W(Spine1=.5, Spine2=.5), {3: (0, -.03, 0), 5: (0, -.03, 0), 4: (0, -.012, 0)}),
    (1.42, 0.0, .19, .115, .105, lambda k: L._shw(k, .75, .25), {3: (0, -.015, 0), 5: (0, -.015, 0)}),
    (1.50, 0.0, .20, .10, .10, lambda k: L._shw(k, .5, .5), None),
    (1.55, 0.0, .13, .07, .075, W(Spine2=.6, Neck=.4), None),
    (1.585, 0.0, .062, .056, .06, W(Neck=1), None),
    (1.66, 0.005, .056, .052, .056, W(Neck=.5, Head=.5), None),
]
P["arms"] = [(x, cz, ry * .78, rz * .78, w) for (x, cz, ry, rz, w) in P["arms"]]
P["hands"] = [(x, cz, ry * .85, rz * .85) for (x, cz, ry, rz) in P["hands"]]
P["legs"] = [(z, cy, rx * (.95 if z > .7 else .8), f * (.95 if z > .7 else .8), b * (.95 if z > .7 else .8), w)
             for (z, cy, rx, f, b, w) in P["legs"]]
P["feet"] = [(y * .9, cz, rx * .85, rz * .9, w) for (y, cz, rx, rz, w) in P["feet"]]

mb = L.MB()
L.body(mb, P)

# ---------------- pa'u: layered kapa skirt, waist to knee, pleated ----------------
PH12 = [-180 + 30 * i for i in range(12)]


def pau_w(row):
    def w(k):
        ph = PH12[k]
        if row == 0:
            return W(Hips=1)
        side = 0 if (abs(ph) <= 15 or abs(ph) >= 165) else (1 if ph > 0 else -1)
        legw = {1: .2, 2: .65, 3: .85}[row]       # lower skirt follows the thighs more
        if side == 0:
            return W(Hips=1 - legw, LeftUpLeg=legw / 2, RightUpLeg=legw / 2)
        return L._mixw(W(Hips=1), W(**{("Left" if side > 0 else "Right") + "UpLeg": legw}))
    return w


PAU = [(1.07, .185, .135, .13), (0.95, .235, .16, .17), (0.75, .262, .182, .192), (0.56, .282, .198, .205)]
rings, cent = [], []
for j, (z, rx, f, b) in enumerate(PAU):
    r = L.vring_phis(z, 0, 0, rx, f, b, PH12, sq=2.2)
    if j:
        r = [p if k % 2 == 0 else Vector((p.x * .93, p.y * .93, p.z)) for k, p in enumerate(r)]  # folds
    rings.append(r); cent.append(Vector((0, 0, z)))
L.loft(mb, rings, cent, [pau_w(j) for j in range(len(PAU))],
       lambda j, k, c: L.uvr("pau", k / 12, (1.07 - c.z) / .51))

# ---------------- kihei over the shoulders, tied at the left shoulder ----------------
L.cape(mb, [
    (1.58, .085, .07, .075, W(Spine2=.4, Neck=.6), -10),
    (1.565, .21, .13, .12, lambda ph: L.shoulder_w(ph, W(Spine2=1)), -10),
    (1.42, .235, .18, .145, W(Spine2=.8, Spine1=.2), -10),
    (1.30, .235, .2, .15, W(Spine1=.6, Spine=.4), -8),
    (1.20, .225, .2, .15, W(Spine=.7, Hips=.3), -6),
], "kihei", "kihei_in", cols=12, pleat=[0, 0, .2, .5, .8], hem_drop=.06, spiral=.05)  # edges overlap
L.box(mb, .118, .142, -.03, -.006, 1.566, 1.59, "knot", W(Spine2=.6, LeftShoulder=.4), W(Spine2=.6, LeftShoulder=.4))

# ---------------- long hair down the back (two shells) ----------------
HB = [  # z, cy, rx, ry, weights, open (front half-gap, deg)
    (1.865, 0.0, .085, .09, W(Head=1), 60),
    (1.76, 0.0, .1, .105, W(Head=1), 70),
    (1.66, .012, .096, .1, W(Head=.7, Neck=.3), 85),
    (1.56, .04, .13, .1, W(Neck=.4, Spine2=.6), 115),
    (1.45, .07, .12, .1, W(Spine2=1), 128),
]
COLS = 8
for inner in (False, True):
    off = -.008 if inner else 0.0
    rings, cent, wts = [], [], []
    for (z, cy, rx, ry, w, op) in HB:
        r = []
        for c in range(COLS + 1):
            ph = math.radians(op + (360 - 2 * op) * c / COLS)
            r.append(Vector(((rx + off) * math.sin(ph), cy - (ry + off) * math.cos(ph), z)))
        rings.append(r); cent.append(Vector((0, cy, z))); wts.append(w)
    reg = "hair_in" if inner else "hairback"
    L.loft(mb, rings, cent, wts, lambda j, k, c, reg=reg: L.uvr(reg, k / COLS, (1.865 - c.z) / .415),
           closed=False, outward=not inner)

# ---------------- lei po'o (head wreath) ----------------
LEI = [(1.83, .09, .088, .097), (1.843, .1, .098, .108), (1.856, .088, .086, .096)]
rings = [L.vring_phis(z, 0, -.002, rx, f, b, PH12, sq=2.2) for (z, rx, f, b) in LEI]
cent = [Vector((0, -.002, z)) for (z, *_r) in LEI]
L.loft(mb, rings, cent, [W(Head=1)] * 3, lambda j, k, c: L.uvr("lei", k / 12, j / 2))

# ================= paint =================
pt = L.Painter(seed=31)
SK = col((146, 96, 66))
HAIR = col((24, 18, 14))
PAU_C = col((150, 72, 44))       # kapa dyed red-brown
KIHEI = col((214, 196, 160))     # cream kapa
INK = col((28, 20, 16))


def hair_mask(phi, z):  # natural hairline, hair falling over the ears
    hl = np.interp(np.abs(phi), [0, 40, 75, 100, 140, 180], [1.822, 1.812, 1.775, 1.70, 1.66, 1.64])
    return z > hl


L.paint_head(pt, SK, hair_mask, HAIR, P, beard=0.0, F=FACE)
# hair covers the ears: repaint the hair band over where the ears were drawn
A, B = pt.grid("head"); phi = L.front_phi(A); z = 1.90 - B * .285
hm = hair_mask(phi, z) & (np.abs(phi) > 70)
reg = pt.get("head")
reg[hm] = (HAIR * (1 + pt.rng.normal(0, .12, (1, A.shape[1], 1))) * np.ones(A.shape + (1,)))[hm]

A, B, phi, z, sh = L.torso_fields(pt, P)
pt.put("torso", pt.skin(A.shape, SK) * sh[..., None])
L.paint_limbs(pt, SK, P)


def stamp_band(A, B, b0, b1, period=8):
    """'Ohe kapala-style stamped band of black triangles between B=b0..b1."""
    t = (B - b0) / (b1 - b0)
    return (B >= b0) & (B < b1) & (((A * 128) % period) < (t * period))


# pa'u: red-brown with black stamped bands and fine stripes
A, B = pt.grid("pau")
rgb = PAU_C * (1 + pt.noise(A.shape + (1,), .05))
m = stamp_band(A, B, .08, .2) | stamp_band(A, B, .62, .74) | ((B > .4) & (B < .43)) | ((B > .47) & (B < .5)) \
    | (B < .04) | ((B > .93) & (B < .96))
rgb = np.where(m[..., None], INK, rgb)
pt.put("pau", rgb * (1 - .25 * B)[..., None] * (.9 + .1 * np.cos(np.radians(A * 360 - 180)))[..., None])

# kihei: cream kapa with stamped diamond rows and a dark border
A, B = pt.grid("kihei")
rgb = KIHEI * (1 + pt.noise(A.shape + (1,), .04))
dia = (np.abs(((A * 128) % 12) - 6) + np.abs(((B * 32) % 12) - 6)) < 2.2
m = (B > .9) | (B < .06) | (A < .02) | (A > .98) | (dia & (B > .25) & (B < .8))
rgb = np.where(m[..., None], col((96, 44, 30)), rgb)
pt.put("kihei", rgb * (.95 - .12 * B)[..., None])
A, B = pt.grid("kihei_in")
pt.put("kihei_in", KIHEI * .72 * (1 + pt.noise(A.shape + (1,), .04)))
A, B = pt.grid("knot")
pt.put("knot", KIHEI * .85 * (1 + .12 * np.sin(A * 40))[..., None])

# hair down the back: long strands, lighter sheen near the crown
A, B = pt.grid("hairback")
strands = 1 + pt.rng.normal(0, .14, (1, A.shape[1])) + .08 * np.sin(A * 90)
rgb = HAIR * (strands * (1.25 - .35 * B))[..., None]
pt.put("hairback", rgb)
A, B = pt.grid("hair_in")
pt.put("hair_in", HAIR * .7 * np.ones(A.shape + (1,)))

# lei po'o: palapalai fern with yellow 'ilima blossoms
A, B = pt.grid("lei")
rgb = col((58, 98, 40)) * (1 + pt.noise(A.shape + (1,), .18))
fl = (((A * 64) % 6) < 3) & (np.abs(B - .5) < .3) & (((A * 64 + B * 8) % 12) < 6)
rgb = np.where(fl[..., None], col((236, 170, 40)) * (1 + pt.noise(A.shape + (1,), .1)), rgb)
pt.put("lei", rgb)

# ================= assemble =================
mat = L.make_material(NAME, pt, OUT)
ob = L.make_object(NAME, mb, mat, scale=SCALE)
rig, missing = L.build_rig(NAME, [ob], scale=SCALE, leg_x=P["leg_x"])
path, size = ("(preview only)", 0) if PREVIEW_ONLY else L.export(OUT, NAME)
L.review_viewport()
print("tris", mb.tris(), "missing groups", missing, "glb", path, size)
