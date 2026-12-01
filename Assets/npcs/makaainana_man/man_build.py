"""Maka'ainana man: an older farmer/fisherman, c. 1780-1810. Plain kapa malo and a kapa kihei
(shoulder wrap) knotted at the chest. Run inside Blender:
exec(open(r"G:\\Hawaiian101\\npcs\\makaainana_man\\man_build.py").read())
"""
import sys, importlib, os
sys.path.insert(0, r"G:\Hawaiian101\tools\blender")
import numpy as np
from mathutils import Vector
import npclib as L
importlib.reload(L)
from npclib import W, col

OUT = r"G:\Hawaiian101\npcs\makaainana_man"
os.makedirs(OUT, exist_ok=True)
NAME = "Makaainana_Man"
SCALE = 0.92  # ~1.74 m
PREVIEW_ONLY = globals().get("PREVIEW_ONLY", False)

L.clean_scene()
L.REG = dict(head=(0, 0, 128, 64), knot=(128, 0, 64, 32),
             torso=(0, 64, 128, 96), arm=(128, 64, 128, 32), hand=(128, 96, 64, 32),
             foot=(192, 96, 64, 32), leg=(128, 128, 128, 64), kihei=(0, 160, 128, 64),
             kihei_in=(0, 224, 128, 32), malo=(128, 192, 32, 64))

# Older face: round and wide, broad low nose that droops a little, soft cheekbones,
# shallow sockets, heavy-lidded narrow eyes, thin worried brows, lined skin.
FACE = L.face(head_w=1.1, head_d=.97, jaw=.9, chin=.5, lips=.75, nose_w=.915, nose_proj=.78,
              nose_droop=-.004, bridge=.6, cheek=.4, socket=.7, brow=.8, forehead=.004, face_len=.9,
              eye_phi=30, eye_rows=2, eye_w=8, brow_rows=2, brow_style="raised", brow_z=-.002,
              mouth_w=.85, mouth_curve=-.4, lip=(100, 64, 52), age=.85, grey=.35)

P = L.default_body()
P["head"] = L.make_head(FACE)
P["torso"] = [  # sturdy, a little soft in the middle
    (0.84, 0.0, .078, .068, .068, W(Hips=1), None),
    (0.93, 0.0, .19, .12, .13, W(Hips=1), {1: (0, .012, 0), 7: (0, .012, 0)}),
    (1.02, 0.0, .19, .125, .125, W(Hips=1), None),
    (1.10, 0.0, .18, .13, .115, W(Hips=.5, Spine=.5), {4: (0, -.008, 0)}),
    (1.20, 0.0, .185, .138, .115, W(Spine=1), {4: (0, -.014, 0)}),
    (1.31, 0.0, .20, .132, .115, W(Spine1=1), None),
    (1.42, 0.0, .222, .138, .118, lambda k: L._shw(k, .75, .25),
     {3: (0, -.008, 0), 5: (0, -.008, 0), 1: (0, .008, 0), 7: (0, .008, 0)}),
    (1.50, 0.0, .228, .112, .112, lambda k: L._shw(k, .5, .5), None),
    (1.555, 0.0, .15, .082, .086, W(Spine2=.6, Neck=.4), None),
    (1.585, 0.0, .074, .066, .07, W(Neck=1), None),
    (1.66, 0.005, .065, .06, .065, W(Neck=.5, Head=.5), None),
]
P["arms"] = [(x, cz, ry * (.93 if i <= 3 else 1.0), rz * (.93 if i <= 3 else 1.0), w)
             for i, (x, cz, ry, rz, w) in enumerate(P["arms"])]       # work-thick forearms
P["legs"] = [(z, cy, rx * .97, f * .97, b * .97, w) for (z, cy, rx, f, b, w) in P["legs"]]

mb = L.MB()
L.body(mb, P)

# kihei: short kapa wrap over both shoulders, knotted at the chest
L.cape(mb, [
    (1.605, .118, .088, .098, W(Spine2=.5, Neck=.5), 6),
    (1.58, .26, .15, .145, lambda ph: L.shoulder_w(ph, W(Spine2=1)), 5),     # edges meet at the knot
    (1.44, .27, .178, .165, W(Spine2=.8, Spine1=.2), 20),
    (1.27, .275, .188, .175, W(Spine1=.5, Spine=.5), 34),
], "kihei", "kihei_in", cols=10, pleat=[0, 0, .5, 1.0], hem_drop=.1)
L.box(mb, -.022, .022, -.168, -.138, 1.548, 1.592, "knot", W(Spine2=1), W(Spine2=1))

# malo flaps
wb = W(Hips=.5, LeftUpLeg=.25, RightUpLeg=.25)
L.box(mb, -.08, .08, -.14, -.13, .78, 1.03, "malo", W(Hips=1), wb)
L.box(mb, -.075, .075, .148, .158, .82, 1.03, "malo", W(Hips=1), wb)

# ================= paint =================
pt = L.Painter(seed=23)
SK = col((126, 80, 52))          # weathered by sun and work
HAIR = col((40, 34, 30))
KAPA = col((205, 192, 166))      # undyed kapa
KIHEI = col((176, 128, 84))      # tan kapa dyed with bark


def hair_mask(phi, z):  # short hair, receding at the temples
    hl = np.interp(np.abs(phi), [0, 25, 45, 75, 100, 140, 180], [1.832, 1.838, 1.822, 1.785, 1.79, 1.70, 1.665])
    return z > hl


L.paint_head(pt, SK, hair_mask, HAIR, P, beard=.3, F=FACE)

A, B, phi, z, sh = L.torso_fields(pt, P)
rgb = pt.skin(A.shape, SK) * sh[..., None]
kapa = KAPA * (1 + pt.noise(A.shape + (1,), .05)) * (1 - .12 * (pt.rng.random(A.shape) < .04))[..., None]  # worn, stained
waist = (z > 1.0) & (z < 1.05)
kap = np.where(waist[..., None], kapa * .82, kapa)
rgb = np.where((z < 1.05)[..., None], kap * (sh / sh.max())[..., None], rgb)
pt.put("torso", rgb)

L.paint_limbs(pt, SK, P)

# kihei: tan kapa with a thin dark border and a simple stamped line pattern
A, B = pt.grid("kihei")
base = KIHEI * (1 + pt.noise(A.shape + (1,), .05))
border = (A < .03) | (A > .97) | (B > .93) | (B < .05)
stamp = (B > .55) & (B < .85) & ((((A * 128) + (B * 64)) % 10) < 1.3)
rgb = np.where(border[..., None], col((70, 42, 26)), base)
rgb = np.where(stamp[..., None], col((110, 70, 42)), rgb)
pt.put("kihei", rgb * (.95 - .15 * B)[..., None])
A, B = pt.grid("kihei_in")
pt.put("kihei_in", KIHEI * .72 * (1 + pt.noise(A.shape + (1,), .05)))
A, B = pt.grid("knot")
pt.put("knot", KIHEI * .8 * (1 + .15 * np.sin(A * 40))[..., None])

A, B = pt.grid("malo")
rgb = KAPA * (1 + pt.noise(A.shape + (1,), .05))
rgb = np.where(((B > .92) & (((A * 32) % 2) < 1))[..., None], rgb * .7, rgb)
pt.put("malo", rgb * (1 - .25 * B)[..., None])

# ================= assemble =================
mat = L.make_material(NAME, pt, OUT)
ob = L.make_object(NAME, mb, mat, scale=SCALE)
rig, missing = L.build_rig(NAME, [ob], scale=SCALE, leg_x=P["leg_x"])
path, size = ("(preview only)", 0) if PREVIEW_ONLY else L.export(OUT, NAME)
L.review_viewport()
print("tris", mb.tris(), "missing groups", missing, "glb", path, size)
