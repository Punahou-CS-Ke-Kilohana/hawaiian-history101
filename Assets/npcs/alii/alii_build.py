"""Ali'i (high chief), c. 1780-1810: 'ahu 'ula feather cloak, mahiole helmet, lei niho palaoa, red malo.
Run inside Blender:  exec(open(r"G:\\Hawaiian101\\npcs\\alii\\alii_build.py").read())
"""
import sys, importlib, math, os
sys.path.insert(0, r"G:\Hawaiian101\tools\blender")
import numpy as np
from mathutils import Vector
import npclib as L
importlib.reload(L)
from npclib import W, col

OUT = r"G:\Hawaiian101\npcs\alii"
os.makedirs(OUT, exist_ok=True)
NAME = "Alii"
SCALE = 1.0

L.clean_scene()
L.REG = dict(head=(0, 0, 128, 64), helmet=(128, 0, 64, 64), crest=(192, 0, 64, 32),
             torso=(0, 64, 128, 96), arm=(128, 64, 128, 32), hand=(128, 96, 64, 32),
             foot=(192, 96, 64, 32), leg=(128, 128, 128, 64), cloak=(0, 160, 128, 96),
             cloakin=(128, 192, 64, 64), malo=(192, 192, 32, 64))

# Mature, commanding: long heavy-jawed face, high-bridged prominent nose, deep brow ridge,
# deep-set eyes under thick stern brows, firm mouth.
FACE = L.face(head_w=1.0, head_d=1.05, jaw=1.18, chin=1.45, lips=.8, nose_w=.857, nose_proj=1.25,
              bridge=1.5, cheek=.8, socket=1.3, brow=1.5, forehead=-.005, face_len=1.1,
              eye_phi=31, eye_rows=2, eye_w=9, brow_rows=3, brow_style="stern", mouth_w=.9,
              mouth_curve=-.8, lip=(94, 52, 40), age=.3)

P = L.default_body()          # the default tables are the ali'i's heavy build
P["head"] = L.make_head(FACE)
mb = L.MB()
L.body(mb, P)

# ---------------- mahiole (feather helmet) + crest ----------------
HM = [(1.80, -.005, .104, .116, .108), (1.85, -.002, .092, .094, .1), (1.895, 0.0, .064, .062, .07)]
rings = [L.vring(z, 0, cy, rx, f, b, 8, sq=2.4) for (z, cy, rx, f, b) in HM]
cent = [Vector((0, cy, z)) for (z, cy, *_r) in HM]
L.loft(mb, rings, cent, [W(Head=1)] * 3, L.vuv("helmet", 1.80, 1.925, 8, front=False),
       caps=[(2, (0, .002, 1.918), W(Head=1))])
L.ridge(mb, [-58, -36, -14, 8, 30, 54, 78], center=(0, 0, 1.80), ry=.1, rz=.118,
        height_fn=lambda al: .03 + .018 * math.cos(math.radians(al)), half_w=.017, reg="crest", w=W(Head=1))

# ---------------- 'ahu 'ula (feather cloak), two shells with pleats ----------------
CL = [  # z, rx, ryf, ryb, row weights (None = shoulder-aware)
    (1.61, .125, .095, .105, W(Spine2=.5, Neck=.5)),
    (1.585, .28, .16, .155, None),
    (1.40, .295, .195, .175, W(Spine2=.7, Spine1=.3)),
    (1.10, .32, .215, .21, W(Spine=.5, Hips=.5)),
    (0.72, .35, .24, .27, W(Hips=1)),
]
PLEAT = [0, 0, .25, .6, 1.0]
COLS = 10
PH = [35 + 290 * c / COLS for c in range(COLS + 1)]


def row1w(c):
    if abs(PH[c] - 90) < 30: return W(Spine2=.6, LeftShoulder=.4)
    if abs(PH[c] - 270) < 30: return W(Spine2=.6, RightShoulder=.4)
    return W(Spine2=1)


for inner in (False, True):
    off = -.009 if inner else 0.0
    rings, cent, wts = [], [], []
    for j, (z, rx, f, b, w) in enumerate(CL):
        r = []
        for ci, ph in enumerate(PH):
            p = math.radians(ph)
            fold = 1 - (.12 * PLEAT[j] if ci % 2 else 0)
            ry = ((f if math.cos(p) > 0 else b) + off) * fold
            r.append(Vector(((rx + off) * fold * math.sin(p), -ry * math.cos(p), z)))
        rings.append(r); cent.append(Vector((0, 0, z)))
        wts.append(row1w if w is None else w)
    reg = "cloakin" if inner else "cloak"
    L.loft(mb, rings, cent, wts, lambda j, k, c, reg=reg: L.uvr(reg, k / COLS, (1.61 - c.z) / .89),
           closed=False, outward=not inner)

# malo flaps
wb = W(Hips=.5, LeftUpLeg=.25, RightUpLeg=.25)
L.box(mb, -.085, .085, -.15, -.14, .76, 1.03, "malo", W(Hips=1), wb)
L.box(mb, -.08, .08, .158, .168, .80, 1.03, "malo", W(Hips=1), wb)

# ================= paint =================
pt = L.Painter(seed=7)
SK = col((150, 98, 64))
YEL = col((240, 188, 34))
RED = col((182, 26, 21))
HAIR = col((30, 22, 17))


def hair_mask(phi, z):  # hair under the helmet, visible at the back and sides
    ap = np.abs(phi)
    return ((ap > 100) & (z > 1.70)) | ((ap > 128) & (z > 1.632)) | (z > 1.815)


L.paint_head(pt, SK, hair_mask, HAIR, P, beard=0.0, F=FACE)

# helmet
A, B = pt.grid("helmet"); phi = (A - .5) * 360
feath = 1 + pt.noise(A.shape, .06) - .07 * ((np.floor(B * 64) % 3) == 0)
lit = (.82 + .18 * np.cos(np.radians(phi)))
rgb = YEL * ((.85 + .15 * (1 - B)) * lit * feath)[..., None]
redm = (B > .8) | ((np.abs(np.abs(phi) - 90) < 22) & (B > .3))
rgb = np.where(redm[..., None], RED * (lit * feath)[..., None], rgb)
pt.put("helmet", rgb)

# crest
A, B = pt.grid("crest")
feath = 1 + pt.noise(A.shape, .06)
ym = ~((B < .04) | ((B > .71) & (B < .75)) | ((B > .33) & (B < .42)))
pt.put("crest", np.where(ym[..., None], YEL * feath[..., None], RED * (feath * .9)[..., None]))

# torso: skin, red kapa malo with black triangle band, lei niho palaoa
A, B, phi, z, sh = L.torso_fields(pt, P)
rgb = pt.skin(A.shape, SK) * sh[..., None]
kapa = col((140, 58, 34)) * (1 + pt.noise(A.shape + (1,), .04))
band = (z > .99) & (z < 1.05)
tri = ((A * 64) % 4) < ((z - .99) / .06 * 4)
kap = np.where((band & tri)[..., None], col((22, 16, 12)), kapa)
rgb = np.where((z < 1.05)[..., None], kap * (sh / sh.max())[..., None], rgb)
pt.put("torso", rgb)
x0, y0, w, h = L.REG["torso"]
TY = lambda zz: (1.70 - zz) / .88 * 96
for sg in (-1, 1):
    for i in range(40):
        t = i / 39
        ph = sg * (42 - 36 * t); zz = 1.555 - .155 * t
        px, py = L.front_a(ph) * 128, TY(zz)
        pt.img[y0 + int(py), x0 + int(px) - 1:x0 + int(px) + 1] = col((22, 16, 12) if i % 2 else (48, 34, 24))
ty = int(TY(1.40))
ivory, ivs = (232, 222, 196), (190, 176, 146)
pt.rect("torso", 59, ty, 10, 3, ivory)
pt.rect("torso", 59, ty + 2, 3, 1, ivs)
for r in range(8):
    wd = 5 - r // 3
    pt.rect("torso", 64 - wd // 2 - 1, ty + 3 + r, wd, 1, ivory)
    pt.rect("torso", 64 + wd - wd // 2 - 2, ty + 3 + r, 1, 1, ivs)
pt.rmul("torso", 61, ty + 11, 6, 1, .7)

L.paint_limbs(pt, SK, P)

# cloak outer: red feathers, yellow borders, crescent + triangles
A, B = pt.grid("cloak")
feath = 1 + pt.noise(A.shape, .06) - .12 * (((B * 96) % 3) < 1)
px, py = A * 128, B * 96
yel = (B < .07) | (A < .045) | (A > .955) | (B > .95)
cres = (((px - 64) ** 2 + (py - 44) ** 2) < 18 ** 2) & (((px - 64) ** 2 + (py - 33) ** 2) > 18 ** 2)
tris = np.zeros_like(yel)
for cxp in (.24 * 128, .76 * 128):
    tris |= (py > 18) & (py < 50) & (np.abs(px - cxp) < (50 - py) / 32 * 8)
shade = (.95 - .18 * B) * feath
pt.put("cloak", np.where((yel | cres | tris)[..., None], YEL * shade[..., None], RED * shade[..., None]))

# cloak inner: olona netting
A, B = pt.grid("cloakin")
net = (((A * 64) % 4) < 1) | (((B * 64) % 4) < 1)
rgb = col((118, 90, 60)) * (1 + pt.noise(A.shape + (1,), .05))
pt.put("cloakin", np.where(net[..., None], col((72, 54, 36)), rgb))

# malo flap
A, B = pt.grid("malo")
rgb = col((140, 58, 34)) * (1 + pt.noise(A.shape + (1,), .04))
tri = (B < .15) & (((A * 32) % 8) < (B / .15 * 8))
stripe = ((B > .45) & (B < .5)) | ((B > .7) & (B < .74))
rgb = np.where((tri | stripe)[..., None], col((22, 16, 12)), rgb)
rgb = np.where(((B > .92) & (((A * 32) % 2) < 1))[..., None], rgb * .6, rgb)
pt.put("malo", rgb * (1 - .2 * B)[..., None])

# ================= assemble =================
mat = L.make_material(NAME, pt, OUT)
ob = L.make_object(NAME, mb, mat, scale=SCALE)
rig, missing = L.build_rig(NAME, [ob], scale=SCALE, leg_x=P["leg_x"])
path, size = L.export(OUT, NAME)
L.review_viewport()
print("tris", mb.tris(), "missing groups", missing, "glb", path, size)
