"""Kahuna (priest / expert), c. 1780-1810: an elder in a long white kapa wrap worn over the left
shoulder, lei of ti leaves, long white hair and beard. Run inside Blender:
exec(open(r"G:\\Hawaiian101\\npcs\\kahuna\\kahuna_build.py").read())
"""
import sys, importlib, math, os
sys.path.insert(0, r"G:\Hawaiian101\tools\blender")
import numpy as np
from mathutils import Vector
import npclib as L
importlib.reload(L)
from npclib import W, col

OUT = r"G:\Hawaiian101\npcs\kahuna"
os.makedirs(OUT, exist_ok=True)
NAME = "Kahuna"
SCALE = 0.93  # ~1.76 m
PREVIEW_ONLY = globals().get("PREVIEW_ONLY", False)

L.clean_scene()
L.REG = dict(head=(0, 0, 128, 64), beard=(128, 0, 64, 32), lei=(192, 0, 64, 32),
             hair_in=(128, 32, 64, 32), knot=(192, 32, 64, 32),
             torso=(0, 64, 128, 96), arm=(128, 64, 128, 32), hand=(128, 96, 64, 32),
             foot=(192, 96, 64, 32), leg=(128, 128, 128, 64),
             wrap=(0, 160, 128, 64), wrap_in=(128, 192, 64, 64), hairback=(0, 224, 128, 32))

# Gaunt elder: narrow long face, deep sockets, prominent cheekbones, high-bridged hooked nose,
# thin downturned lips, deep lines, white brows.
FACE = L.face(head_w=.95, head_d=1.04, jaw=.9, chin=1.1, lips=.7, nose_w=.832, nose_proj=1.35,
              nose_droop=-.006, bridge=1.6, cheek=1.5, socket=1.5, brow=1.2, face_len=1.08,
              eye_phi=30, eye_rows=2, eye_w=8, brow_rows=3, brow_style="flat", brow_col=(196, 192, 184),
              mouth_w=.85, mouth_curve=-.5, lip=(128, 88, 70), age=1.0, grey=.2, folds=1.2, beard_gap=0.0, mustache="full")

P = L.default_body()
P["head"] = L.make_head(FACE)
P["torso"] = [  # thin, elderly
    (0.84, 0.0, .075, .065, .065, W(Hips=1), None),
    (0.93, 0.0, .185, .115, .125, W(Hips=1), {1: (0, .01, 0), 7: (0, .01, 0)}),
    (1.02, 0.0, .18, .115, .115, W(Hips=1), None),
    (1.10, 0.0, .16, .105, .10, W(Hips=.5, Spine=.5), None),
    (1.20, 0.0, .16, .105, .10, W(Spine=1), None),
    (1.31, 0.0, .18, .115, .105, W(Spine1=1), None),
    (1.42, 0.0, .205, .12, .11, lambda k: L._shw(k, .75, .25), None),
    (1.50, 0.0, .215, .105, .105, lambda k: L._shw(k, .5, .5), None),
    (1.555, 0.0, .145, .08, .085, W(Spine2=.6, Neck=.4), None),
    (1.585, 0.0, .066, .06, .064, W(Neck=1), None),
    (1.66, 0.005, .06, .056, .06, W(Neck=.5, Head=.5), None),
]
P["arms"] = [(x, cz, ry * .85, rz * .85, w) for (x, cz, ry, rz, w) in P["arms"]]
P["hands"] = [(x, cz, ry * .92, rz * .92) for (x, cz, ry, rz) in P["hands"]]
P["legs"] = [(z, cy, rx * .88, f * .88, b * .88, w) for (z, cy, rx, f, b, w) in P["legs"]]

mb = L.MB()
L.body(mb, P)

# ---------------- long white wrap, over the left shoulder, under the right arm, to the knees ----------------
ENV = [  # z, rx, ryf, ryb : cloth envelope around the body
    (1.60, .16, .10, .10), (1.50, .25, .15, .14), (1.35, .25, .17, .15), (1.10, .23, .17, .16),
    (0.95, .25, .18, .18), (0.72, .28, .20, .21)]


def env(z):
    zs = [e[0] for e in ENV][::-1]
    return [np.interp(z, zs, [e[i] for e in ENV][::-1]) for i in (1, 2, 3)]


def wrap_w(ph, z):
    ph = (ph + 180) % 360 - 180
    if z >= 1.45:
        w = W(Spine2=1)
        if 55 < ph < 125 and z > 1.5:
            w = L._mixw(w, W(LeftShoulder=.35))
        return w
    if z >= 1.30: return W(Spine1=.5, Spine2=.5)
    if z >= 1.15: return W(Spine=.5, Spine1=.5)
    if z >= 1.0: return W(Hips=.5, Spine=.5)
    if z >= .9: return W(Hips=1)
    legw = min(1.0, (.9 - z) / .18) * .85
    if abs(ph) <= 20 or abs(ph) >= 160:
        return W(Hips=1 - legw, LeftUpLeg=legw / 2, RightUpLeg=legw / 2)
    return L._mixw(W(Hips=1), W(**{("Left" if ph > 0 else "Right") + "UpLeg": legw}))


COLS, FR = 14, [0, .15, .4, .65, .85, 1.0]
for inner in (False, True):
    off = -.009 if inner else 0.0
    rings, cent, wts = [], [], []
    for j, fr in enumerate(FR):
        r, wr = [], []
        for c in range(COLS + 1):
            t = c / COLS
            ph = 20 + 380 * t                                   # wraps once round plus an overlap at front-left
            p = math.radians(ph)
            zt = 1.46 + .11 * math.sin(p)                       # diagonal top edge: high on the left shoulder
            z = zt + (.72 - zt) * fr
            rx, ryf, ryb = env(z)
            g = (1 + .06 * t) * (1 - (.05 * fr if c % 2 else 0))   # spiral overlap + soft folds lower down
            ry = ryf if math.cos(p) > 0 else ryb
            r.append(Vector(((rx + off) * g * math.sin(p), -(ry + off) * g * math.cos(p), z)))
            wr.append(wrap_w(ph, z))
        rings.append(r); cent.append(Vector((0, 0, sum(v.z for v in r) / len(r))))
        wts.append(lambda k, wr=wr: wr[k])
    reg = "wrap_in" if inner else "wrap"
    L.loft(mb, rings, cent, wts,
           lambda j, k, c, reg=reg, rings=rings: L.uvr(reg, min(k, COLS) / COLS, (1.6 - rings[j][min(int(k), COLS)].z) / .88),
           closed=False, outward=not inner)
L.box(mb, .05, .095, -.165, -.135, 1.47, 1.52, "knot", W(Spine2=1), W(Spine2=1))

# ---------------- long white beard hanging from the chin ----------------
BR = [(1.67, -.07, .05, .036), (1.61, -.088, .042, .03), (1.55, -.094, .028, .022)]
rings = [L.vring(z, 0, cy, rx, ry, ry, 8, sq=2.2) for (z, cy, rx, ry) in BR]
cent = [Vector((0, cy, z)) for (z, cy, *_r) in BR]
L.loft(mb, rings, cent, [W(Head=1), W(Head=.8, Neck=.2), W(Head=.6, Neck=.4)],
       lambda j, k, c: L.uvr("beard", k / 8, (1.67 - c.z) / .17),
       caps=[(2, (0, -.09, 1.50), W(Head=.6, Neck=.4))])

# ---------------- long white hair to the shoulders (two shells) ----------------
HB = [  # z, cy, rx, ry, weights, front half-gap (deg)
    (1.865, 0.0, .084, .095, W(Head=1), 62),
    (1.76, 0.0, .098, .108, W(Head=1), 72),
    (1.66, .015, .094, .1, W(Head=.7, Neck=.3), 90),
    (1.55, .045, .115, .1, W(Neck=.4, Spine2=.6), 118),
]
HC = 8
for inner in (False, True):
    off = -.008 if inner else 0.0
    rings, cent = [], []
    for (z, cy, rx, ry, w, op) in HB:
        rings.append([Vector(((rx + off) * math.sin(math.radians(op + (360 - 2 * op) * c / HC)),
                              cy - (ry + off) * math.cos(math.radians(op + (360 - 2 * op) * c / HC)), z))
                      for c in range(HC + 1)])
        cent.append(Vector((0, cy, z)))
    reg = "hair_in" if inner else "hairback"
    L.loft(mb, rings, cent, [h[4] for h in HB], lambda j, k, c, reg=reg: L.uvr(reg, k / HC, (1.865 - c.z) / .315),
           closed=False, outward=not inner)

# ---------------- lei la'i (ti-leaf lei) around the neck, lower at the front ----------------
PH12 = [-180 + 30 * i for i in range(12)]
LEI = [(1.578, .102, .08, .086), (1.56, .15, .108, .1), (1.538, .168, .13, .112)]
rings, cent = [], []
for (z, rx, f, b) in LEI:
    r = L.vring_phis(z, 0, 0, rx, f, b, PH12, sq=2.4)
    r = [Vector((p.x, p.y, p.z - .045 * max(0.0, -p.y / max(f, 1e-6)))) for p in r]
    rings.append(r); cent.append(Vector((0, 0, z)))
L.loft(mb, rings, cent, [W(Spine2=.5, Neck=.5)] * 3, lambda j, k, c: L.uvr("lei", k / 12, j / 2))

# ================= paint =================
pt = L.Painter(seed=41)
SK = col((136, 90, 60))
WHITE_HAIR = col((206, 202, 194))
KAPA_W = col((232, 226, 210))   # white kapa


def hair_mask(phi, z):  # receding at the front, long at the back and over the ears
    hl = np.interp(np.abs(phi), [0, 30, 55, 80, 100, 140, 180], [1.848, 1.85, 1.83, 1.77, 1.70, 1.66, 1.64])
    return z > hl


L.paint_head(pt, SK, hair_mask, WHITE_HAIR, P, beard=1.0, F=FACE, beard_col=WHITE_HAIR)

A, B, phi, z, sh = L.torso_fields(pt, P)
rgb = pt.skin(A.shape, SK) * sh[..., None]
sh2 = sh * np.where((np.abs(phi) < 60) & (((z - 1.2) * 400) % 6 < 1) & (z > 1.25) & (z < 1.45), .9, 1)  # ribs
rgb = pt.skin(A.shape, SK) * sh2[..., None]
rgb = np.where((z < 1.05)[..., None], KAPA_W * (sh / sh.max())[..., None], rgb)     # white malo
pt.put("torso", rgb)
L.paint_limbs(pt, SK, P)

# wrap: white kapa, faint watermark-like texture, a thin dark border at the edges
A, B = pt.grid("wrap")
rgb = KAPA_W * (1 + pt.noise(A.shape + (1,), .035) + .04 * np.sin(B * 120)[..., None])
edge = (A < .015) | (A > .985) | (B < .03) | (B > .96)
rgb = np.where(edge[..., None], col((120, 108, 90)), rgb)
pt.put("wrap", rgb * (.97 - .18 * B)[..., None])
A, B = pt.grid("wrap_in")
pt.put("wrap_in", KAPA_W * .75 * (1 + pt.noise(A.shape + (1,), .03)))
A, B = pt.grid("knot")
pt.put("knot", KAPA_W * .85 * (1 + .1 * np.sin(A * 40))[..., None])

# beard + hair: white strands with grey streaks
for reg, dark in (("beard", .0), ("hairback", .0), ("hair_in", .35)):
    A, B = pt.grid(reg)
    strands = 1 + pt.rng.normal(0, .08, (1, A.shape[1])) + .05 * np.sin(A * 80)
    rgb = WHITE_HAIR * (strands * (1.02 - .2 * B) * (1 - dark))[..., None]
    g = (pt.rng.random((1, A.shape[1])) < .25)
    rgb = np.where(g[..., None], col((150, 146, 140)) * np.ones_like(rgb), rgb)
    pt.put(reg, rgb)

# ti leaves: long glossy green leaves with a pale midrib
A, B = pt.grid("lei")
leaf = (A * 64) % 5
rgb = col((52, 112, 46)) * (1 + .15 * np.cos(leaf / 5 * 2 * np.pi))[..., None] * (1 + pt.noise(A.shape + (1,), .05))
rgb = np.where((np.abs(leaf - 2.5) < .5)[..., None], col((150, 180, 110)), rgb)
pt.put("lei", rgb)

# ================= assemble =================
mat = L.make_material(NAME, pt, OUT)
ob = L.make_object(NAME, mb, mat, scale=SCALE)
rig, missing = L.build_rig(NAME, [ob], scale=SCALE, leg_x=P["leg_x"])
path, size = ("(preview only)", 0) if PREVIEW_ONLY else L.export(OUT, NAME)
L.review_viewport()
print("tris", mb.tris(), "missing groups", missing, "glb", path, size)
