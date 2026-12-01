"""British sailor, late 1700s (Cook / Vancouver voyages, 1778-1794): short navy round jacket with
brass buttons, red waistcoat, white shirt, black neckerchief, wide white canvas slops, black buckled
shoes, tarred round hat, hair in a queue. Run inside Blender:
exec(open(r"G:\\Hawaiian101\\npcs\\british_sailor\\sailor_build.py").read())
"""
import sys, importlib, math, os
sys.path.insert(0, r"G:\Hawaiian101\tools\blender")
import numpy as np
from mathutils import Vector
import npclib as L
importlib.reload(L)
from npclib import W, SW, col

OUT = r"G:\Hawaiian101\npcs\british_sailor"
os.makedirs(OUT, exist_ok=True)
NAME = "British_Sailor"
SCALE = 0.90  # ~1.70 m, typical for the period
PREVIEW_ONLY = globals().get("PREVIEW_ONLY", False)

L.clean_scene()
L.REG = dict(head=(0, 0, 128, 64), hat=(128, 0, 64, 32), queue=(192, 0, 32, 32), knot=(224, 0, 32, 32),
             torso=(0, 64, 128, 96), arm=(128, 64, 128, 32), hand=(128, 96, 64, 32),
             foot=(192, 96, 64, 32), leg=(128, 128, 128, 64),
             jacket=(0, 160, 128, 64), jacket_in=(128, 192, 64, 64), brim=(0, 224, 128, 32))

# European face, his own: narrow head, narrow high-bridged nose, thin lips, firm chin,
# blue-grey eyes, weathered, unshaven.
FACE = L.face(head_w=.92, head_d=1.02, jaw=1.0, chin=1.2, lips=.7, nose_w=.62, nose_proj=1.3,
              bridge=1.6, cheek=.7, socket=1.1, brow=1.1, face_len=1.05,
              eye_phi=29, eye_rows=3, eye_w=9, brow_rows=2, brow_style="flat", brow_col=(92, 62, 38),
              mouth_w=.8, mouth_curve=-.1, lip=(168, 108, 94), age=.3, folds=.8, iris=(70, 92, 112))

P = L.default_body()
P["head"] = L.make_head(FACE)
P["torso"] = [  # wiry
    (0.84, 0.0, .075, .065, .065, W(Hips=1), None),
    (0.93, 0.0, .185, .115, .125, W(Hips=1), {1: (0, .01, 0), 7: (0, .01, 0)}),
    (1.02, 0.0, .18, .115, .115, W(Hips=1), None),
    (1.10, 0.0, .165, .11, .105, W(Hips=.5, Spine=.5), None),
    (1.20, 0.0, .168, .112, .105, W(Spine=1), None),
    (1.31, 0.0, .195, .125, .11, W(Spine1=1), None),
    (1.42, 0.0, .215, .13, .115, lambda k: L._shw(k, .75, .25),
     {3: (0, -.006, 0), 5: (0, -.006, 0), 1: (0, .008, 0), 7: (0, .008, 0)}),
    (1.50, 0.0, .225, .11, .11, lambda k: L._shw(k, .5, .5), None),
    (1.555, 0.0, .148, .082, .085, W(Spine2=.6, Neck=.4), None),
    (1.585, 0.0, .07, .064, .068, W(Neck=1), None),
    (1.66, 0.005, .062, .058, .062, W(Neck=.5, Head=.5), None),
]
P["arms"] = [(x, cz, ry * 1.05, rz * 1.05, w) for (x, cz, ry, rz, w) in P["arms"]]   # wool sleeves
P["legs"] = [  # wide canvas slops, flaring below the knee
    (1.00, 0.0, .08, .082, .082, dict(UpLeg=1)),
    (0.88, 0.0, .1, .1, .105, dict(UpLeg=1)),
    (0.72, -0.005, .092, .092, .095, dict(UpLeg=1)),
    (0.54, -0.01, .08, .085, .082, dict(UpLeg=.5, Leg=.5)),
    (0.42, 0.0, .085, .085, .088, dict(Leg=1)),
    (0.24, 0.0, .09, .09, .092, dict(Leg=1)),
    (0.11, 0.0, .092, .092, .092, dict(Leg=.7, Foot=.3)),
    (0.06, -0.005, .05, .057, .052, dict(Foot=1)),
]
P["feet"] = [(y, cz, rx * 1.05, rz * 1.08, w) for (y, cz, rx, rz, w) in P["feet"]]  # shoes

mb = L.MB()
L.body(mb, P)

# ---------------- short round jacket, open at the front ----------------
L.cape(mb, [
    (1.585, .088, .078, .082, W(Spine2=.4, Neck=.6), 28),   # stand collar
    (1.56, .24, .14, .135, lambda ph: L.shoulder_w(ph, W(Spine2=1)), 26),
    (1.42, .245, .175, .15, W(Spine2=.8, Spine1=.2), 24),
    (1.25, .225, .162, .14, W(Spine1=.5, Spine=.5), 22),
    (1.00, .215, .155, .15, W(Hips=.7, Spine=.3), 22),
], "jacket", "jacket_in", cols=12, pleat=[0, 0, 0, .15, .3])
L.box(mb, -.018, .018, -.098, -.078, 1.535, 1.565, "knot", W(Spine2=.5, Neck=.5), W(Spine2=.5, Neck=.5))  # neckerchief knot

# ---------------- tarred round hat ----------------
HC, HB = (1.83, .093, .104, .100), (1.915, .084, .094, .09)  # z, rx, ryf, ryb : low, slightly tapered crown
rings = [L.vring(z, 0, .004, rx, f, b, 10, sq=2.2) for (z, rx, f, b) in (HC, HB)]
cent = [Vector((0, .004, HC[0])), Vector((0, .004, HB[0]))]
L.loft(mb, rings, cent, [W(Head=1)] * 2, lambda j, k, c: L.uvr("hat", k / 10, (1.92 - c.z) / .095),
       caps=[(1, (0, .004, 1.922), W(Head=1))])
for top in (True, False):  # brim: flat ring, two faces so it reads from above and below
    dz = .0 if top else -.006
    inner = L.vring(HC[0] + .004 + dz, 0, .004, HC[1] * .98, HC[2] * .98, HC[3] * .98, 10, sq=2.2)
    outer = L.vring(HC[0] - .006 + dz, 0, .004, .165, .17, .165, 10, sq=2.0)
    ref = Vector((0, .004, HC[0] + (-1 if top else 1)))
    L.loft(mb, [inner, outer], [ref, ref], [W(Head=1)] * 2, lambda j, k, c: L.uvr("brim", k / 10, j * .9 + .05))

# ---------------- queue (tarred pigtail) ----------------
q0, q1 = Vector((0, .088, 1.735)), Vector((0, .112, 1.60))
d = q1 - q0
L.loft(mb, [L.pring(q0, d, .02, 5), L.pring(q1, d, .016, 5)], [q0, q1], [W(Head=1), W(Head=.6, Neck=.4)],
       lambda j, k, c: L.uvr("queue", k / 5, j), caps=[(1, tuple(q1 + d.normalized() * .006), W(Head=.6, Neck=.4))])

# ================= paint =================
pt = L.Painter(seed=53)
SK = col((200, 146, 112))       # fair skin, sunburnt
HAIR = col((92, 64, 40))
NAVY = col((30, 40, 72))
RED = col((150, 32, 28))
CANVAS = col((222, 216, 198))
BRASS = col((196, 160, 64))
BLACK = col((22, 22, 26))


def hair_mask(phi, z):  # hair shows below the hat at the sides and back, with sideburns
    hl = np.interp(np.abs(phi), [0, 40, 66, 74, 95, 140, 180], [1.83, 1.83, 1.80, 1.735, 1.76, 1.70, 1.69])
    return z > hl


L.paint_head(pt, SK, hair_mask, HAIR, P, beard=.3, F=FACE, beard_col=HAIR * .8)

# torso: red waistcoat with brass buttons, white shirt and black neckerchief at the neck, canvas below
A, B, phi, z, sh = L.torso_fields(pt, P)
ap = np.abs(phi)
rgb = RED * (1 + pt.noise(A.shape + (1,), .04)) * sh[..., None]
shirt = (z > 1.49) & (ap < 40)
rgb = np.where(shirt[..., None], CANVAS * sh[..., None], rgb)
neck = (z > 1.535) & (z < 1.585)
rgb = np.where(neck[..., None], BLACK * (1 + pt.noise(A.shape + (1,), .1)), rgb)
rgb = np.where((z > 1.585)[..., None], pt.skin(A.shape, SK) * sh[..., None], rgb)
btn = (ap < 2.2) & (z > 1.08) & (z < 1.48) & ((((z - 1.08) * 1000) % 32) < 8)
rgb = np.where(btn[..., None], BRASS, rgb)
rgb = np.where((z < 1.06)[..., None], CANVAS * (sh / sh.max())[..., None], rgb)
rgb = np.where(((z > 1.03) & (z < 1.06))[..., None], col((90, 60, 36)), rgb)          # belt
pt.put("torso", rgb)

L.paint_limbs(pt, SK, P)   # skin hands; arms/legs/feet repainted below
# sleeves: navy wool, turned-back cuffs, white shirt cuff at the wrist
A, B = pt.grid("arm")
shd = .62 + .38 * (.5 - .5 * np.cos(2 * np.pi * B))
rgb = NAVY * (1 + pt.noise(A.shape + (1,), .05)) * shd[..., None]
rgb = np.where(((A > .86) & (A < .95))[..., None], NAVY * 1.35 * shd[..., None], rgb)
rgb = np.where((A > .95)[..., None], CANVAS * shd[..., None], rgb)
rgb = np.where(((np.abs(A - .59) < .01) & (np.abs(B - .75) < .12))[..., None], rgb * .7, rgb)
pt.put("arm", rgb)
# slops: white canvas, creases, grime toward the hem
A, B = pt.grid("leg"); phi = A * 360 - 180; zl = 1.0 - B * .94
shd = L.cyl_shade(phi)
crease = (((A * 128) % 16) < 1.2) & (zl < .5)
rgb = CANVAS * (1 + pt.noise(A.shape + (1,), .04)) * shd[..., None]
rgb = np.where(crease[..., None], rgb * .82, rgb)
rgb = rgb * (1 - .25 * np.clip((.35 - zl) / .3, 0, 1))[..., None]
rgb = np.where((zl < .1)[..., None], col((210, 205, 192)) * shd[..., None], rgb)          # stockings
pt.put("leg", rgb)
# shoes: black leather, brass buckle on the instep
A, B = pt.grid("foot")
shd = .62 + .38 * (.5 - .5 * np.cos(2 * np.pi * B))
rgb = BLACK * 1.4 * shd[..., None] * np.ones(A.shape + (3,))
rgb = np.where(((A > .36) & (A < .5) & (B > .4) & (B < .6))[..., None], BRASS, rgb)
rgb = np.where((B > .84)[..., None], col((40, 30, 24)) * np.ones_like(rgb), rgb)
pt.put("foot", rgb)

# jacket: navy wool, brass buttons on both front edges, pocket flaps, darker collar and hem
A, B = pt.grid("jacket")
rgb = NAVY * (1 + pt.noise(A.shape + (1,), .05)) * (.98 - .15 * B)[..., None]
btn = ((A < .05) | (A > .95)) & (B > .2) & (B < .8) & (((B * 64) % 7) < 2) & ((np.abs(A - .025) < .012) | (np.abs(A - .975) < .012))
flap = (B > .76) & (B < .82) & ((np.abs(A - .18) < .06) | (np.abs(A - .82) < .06))
rgb = np.where(flap[..., None], NAVY * .7, rgb)
rgb = np.where(((B < .06) | (B > .95))[..., None], NAVY * .75, rgb)
rgb = np.where(btn[..., None], BRASS, rgb)
pt.put("jacket", rgb)
A, B = pt.grid("jacket_in")
pt.put("jacket_in", col((176, 166, 140)) * (1 + pt.noise(A.shape + (1,), .04)))

# hat and brim: tarred black, a dark ribbon round the crown
A, B = pt.grid("hat")
rgb = BLACK * (1 + pt.noise(A.shape + (1,), .08)) * (1.25 - .3 * B)[..., None]
rgb = np.where((B > .78)[..., None], col((40, 40, 52)), rgb)
pt.put("hat", rgb)
A, B = pt.grid("brim")
pt.put("brim", BLACK * (1 + pt.noise(A.shape + (1,), .08)) * 1.1)
A, B = pt.grid("queue")
rgb = HAIR * .8 * (1 + pt.rng.normal(0, .12, (1, A.shape[1], 1))) * np.ones(A.shape + (1,))
rgb = np.where(((B > .12) & (B < .3))[..., None], BLACK, rgb)                          # ribbon where it's tied
pt.put("queue", rgb)
A, B = pt.grid("knot")
pt.put("knot", BLACK * 1.3 * (1 + .15 * np.sin(A * 40))[..., None])

# ================= assemble =================
mat = L.make_material(NAME, pt, OUT)
ob = L.make_object(NAME, mb, mat, scale=SCALE)
rig, missing = L.build_rig(NAME, [ob], scale=SCALE, leg_x=P["leg_x"])
path, size = ("(preview only)", 0) if PREVIEW_ONLY else L.export(OUT, NAME)
L.review_viewport()
print("tris", mb.tris(), "missing groups", missing, "glb", path, size)
