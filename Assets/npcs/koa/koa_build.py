"""Koa (warrior), c. 1780-1810. Run inside Blender:
exec(open(r"G:\\Hawaiian101\\npcs\\koa\\koa_build.py").read())
"""
import sys, importlib, math, os
sys.path.insert(0, r"G:\Hawaiian101\tools\blender")
import numpy as np
from mathutils import Vector
import npclib as L
importlib.reload(L)
from npclib import W, SW, col

OUT = r"G:\Hawaiian101\npcs\koa"
os.makedirs(OUT, exist_ok=True)
NAME = "Koa"
SCALE = 0.94  # ~1.78 m, a little shorter than the ali'i

L.clean_scene()
L.REG = dict(head=(0, 0, 128, 64), spear=(128, 0, 64, 32), crest=(192, 0, 64, 32),
             torso=(0, 64, 128, 96), arm=(128, 64, 128, 32), hand=(128, 96, 64, 32),
             foot=(192, 96, 64, 32), leg=(128, 128, 128, 64), armL=(0, 160, 128, 32),
             legL=(0, 192, 128, 64), malo=(128, 192, 32, 64))

# ---------------- body: lean, V-shaped, no gut ----------------
# Young and lean: narrower skull, very high cheekbones, broad flatter nose, full lips,
# defined chin, alert arched brows.
FACE = L.face(head_w=.93, head_d=1.0, jaw=.92, chin=1.25, lips=1.12, nose_w=.879, nose_proj=.95,
              bridge=.75, cheek=1.9, socket=1.0, brow=1.0, eye_phi=29, eye_rows=3, eye_w=10,
              brow_rows=2, brow_style="arch", mouth_w=.95, mouth_curve=0.0, lip=(80, 46, 36), age=0.0,
              beard_gap=0.0, mustache="full")

P = L.default_body()
P["head"] = L.make_head(FACE)
P["torso"] = [
    (0.84, 0.0, .075, .065, .065, W(Hips=1), None),
    (0.93, 0.0, .185, .115, .125, W(Hips=1), {1: (0, .015, 0), 7: (0, .015, 0)}),
    (1.02, 0.0, .18, .115, .115, W(Hips=1), None),
    (1.10, 0.0, .165, .11, .105, W(Hips=.5, Spine=.5), None),
    (1.20, 0.0, .17, .115, .105, W(Spine=1), {3: (0, -.006, 0), 5: (0, -.006, 0)}),
    (1.31, 0.0, .205, .132, .115, W(Spine1=1), None),
    (1.42, 0.0, .235, .145, .12, lambda k: L._shw(k, .75, .25),
     {3: (0, -.014, 0), 5: (0, -.014, 0), 1: (0, .012, 0), 7: (0, .012, 0)}),
    (1.50, 0.0, .24, .115, .115, lambda k: L._shw(k, .5, .5), None),
    (1.555, 0.0, .155, .085, .088, W(Spine2=.6, Neck=.4), None),
    (1.585, 0.0, .075, .068, .072, W(Neck=1), None),
    (1.66, 0.005, .066, .06, .066, W(Neck=.5, Head=.5), None),
]
P["arm_reg"] = {1: "armL", -1: "arm"}   # left side gets its own UVs for one-sided tattoos
P["leg_reg"] = {1: "legL", -1: "leg"}

mb = L.MB()
L.body(mb, P)

# hair: "crest" (ridge front-to-back, sides short), "crop" (short all over), "topknot" (long hair tied up)
HAIR_STYLE = globals().get("HAIR_STYLE", "topknot")
PREVIEW_ONLY = globals().get("PREVIEW_ONLY", False)
if HAIR_STYLE == "crest":
    L.ridge(mb, [-52, -30, -8, 15, 38, 62, 86, 110], center=(0, 0, 1.76), ry=.1, rz=.135,
            height_fn=lambda al: .012 + .03 * max(0.0, math.cos(math.radians(al - 10))) ** .7,
            half_w=.022, reg="crest", w=W(Head=1))
elif HAIR_STYLE == "topknot":
    K = [(1.872, .052, .046), (1.90, .058, .052), (1.935, .046, .042)]  # z, rx, ry : knot on the crown
    rings = [L.vring(z, 0, .025, rx, ry, ry, 6) for (z, rx, ry) in K]
    cent = [Vector((0, .025, z)) for (z, *_r) in K]
    L.loft(mb, rings, cent, [W(Head=1)] * 3, lambda j, k, c: L.uvr("crest", k / 6, (1.95 - c.z) / .08),
           caps=[(0, (0, .025, 1.86), W(Head=1)), (2, (0, .025, 1.952), W(Head=1))])

# malo flaps
wb = W(Hips=.5, LeftUpLeg=.25, RightUpLeg=.25)
L.box(mb, -.08, .08, -.135, -.125, .77, 1.03, "malo", W(Hips=1), wb)
L.box(mb, -.075, .075, .145, .155, .82, 1.03, "malo", W(Hips=1), wb)

# ---------------- ihe (spear), held in the right fist ----------------
# Runs along the hand bone, point toward the shoulder: with the arm hanging in an idle/walk the
# spear stands upright beside him, point up, butt near the ground. (In T-pose it lies along the arm.)
sp = L.MB()
GX, GZ = -.775, 1.478
d = Vector((1, 0, 0))                      # right hand bone points -X; +X = toward the shoulder = up when hanging
S = [(-.70, .012, .012), (-.4, .016, .016), (0.0, .017, .017), (.6, .016, .016), (1.15, .015, .015),
     (1.22, .024, .01), (1.31, .019, .007)]   # s = distance from the grip along d, butt (-) to point (+)
rings = [L.pring(Vector((GX + s, 0, GZ)), d, r, 6, r2) for (s, r, r2) in S]
cent = [Vector((GX + s, 0, GZ)) for (s, *_r) in S]
L.loft(sp, rings, cent, [{}] * len(S), lambda j, k, c: L.uvr("spear", (c.x - GX + .715) / 2.115, k / 6),
       caps=[(0, (GX - .715, 0, GZ), {}), (len(S) - 1, (GX + 1.40, 0, GZ), {})])

# ================= paint =================
pt = L.Painter(seed=11)
SK = col((138, 88, 56))
HAIR = col((30, 22, 17))
INK = col((26, 30, 38))


def hair_mask(phi, z):
    hl = np.interp(np.abs(phi), [0, 50, 75, 100, 140, 180], [1.805, 1.80, 1.775, 1.79, 1.70, 1.665])
    return z > hl


L.paint_head(pt, SK, hair_mask, HAIR * 1.25, P, beard=.85, F=FACE)


def teeth(u_px, t, period=4):
    """Shark-tooth (niho mano) triangles: t in 0..1 across the band height."""
    return (u_px % period) < (t * period)


# torso: skin, tattoo on the left pec/shoulder, tan kapa malo
A, B, phi, z, sh = L.torso_fields(pt, P)
rgb = pt.skin(A.shape, SK) * sh[..., None]
left = (phi > 12) & (phi < 85)
px = A * 128
band1 = left & (z > 1.44) & (z < 1.47) & teeth(px, (1.47 - z) / .03)
line1 = left & (z > 1.405) & (z < 1.418)
band2 = (phi > 40) & (phi < 85) & (z > 1.15) & (z < 1.38) & (((B * 96) % 5) < 1.6)
ink = band1 | line1 | band2
rgb = np.where(ink[..., None], INK * sh[..., None], rgb)
kapa = col((182, 148, 104)) * (1 + pt.noise(A.shape + (1,), .04))
waist = (z > .99) & (z < 1.05)
chev = waist & ((((A * 64) + np.abs((z - 1.02) / .03) * 4) % 4) < 1.4)
kap = np.where(chev[..., None], col((92, 54, 30)), kapa)
rgb = np.where((z < 1.05)[..., None], kap * (sh / sh.max())[..., None], rgb)
pt.put("torso", rgb)

L.paint_limbs(pt, SK, P)

# left arm tattoos: tooth band + line on the upper arm, checker band on the forearm
reg = pt.get("armL")
A, B = pt.grid("armL")
m = ((A > .22) & (A < .30) & teeth(B * 32, (A - .22) / .08)) | ((A > .32) & (A < .34)) \
    | ((A > .72) & (A < .82) & ((((B * 32) // 3 + (A * 128) // 3) % 2) == 0)) | ((A > .84) & (A < .855))
reg[m] = reg[m] * .25 + INK * .75 * reg[m].mean(axis=-1, keepdims=True) / SK.mean()

# left leg tattoos: thigh tooth band, shin stripes, ankle band
reg = pt.get("legL")
A, B = pt.grid("legL"); phi = A * 360 - 180; z = 1.0 - B * .94
m = ((z > .80) & (z < .86) & teeth(A * 128, (.86 - z) / .06)) | ((z > .76) & (z < .772)) \
    | ((np.abs(phi) < 35) & (z > .2) & (z < .44) & (((B * 64) % 4) < 1.4)) | ((z > .12) & (z < .14))
reg[m] = reg[m] * .25 + INK * .75 * reg[m].mean(axis=-1, keepdims=True) / SK.mean()

# hair crest
A, B = pt.grid("crest")
pt.put("crest", HAIR * (1 + pt.rng.normal(0, .15, (1, A.shape[1], 1))) * np.where((B > .25) & (B < .5), 1.25, 1)[..., None])

# malo flap: tan kapa with brown chevrons and a fringe
A, B = pt.grid("malo")
rgb = col((182, 148, 104)) * (1 + pt.noise(A.shape + (1,), .04))
v =((np.abs((A * 32) % 8 - 4) + B * 64) % 8) < 2
rgb = np.where(((B > .15) & (B < .85) & v)[..., None], col((92, 54, 30)), rgb)
rgb = np.where(((B > .92) & (((A * 32) % 2) < 1))[..., None], rgb * .6, rgb)
pt.put("malo", rgb * (1 - .2 * B)[..., None])

# spear: dark kauila wood with grain, darker polished point
A, B = pt.grid("spear")
grain = 1 + .12 * np.sin(B * 40 + pt.rng.normal(0, .6, (A.shape[0], 1))) + pt.noise(A.shape, .05)
wood = col((96, 50, 28)) * grain[..., None]
wood = np.where((A > .9)[..., None], wood * .7, wood)
wood = np.where(((A > .31) & (A < .37))[..., None], col((70, 52, 34)) * grain[..., None], wood)  # olona grip wrap
pt.put("spear", wood * (.7 + .3 * (.5 - .5 * np.cos(2 * np.pi * B)))[..., None])

# ================= assemble =================
mat = L.make_material(NAME, pt, OUT)
body_ob = L.make_object(NAME, mb, mat, scale=SCALE)
spear_ob = L.make_object(NAME + "_Ihe", sp, mat, scale=SCALE, groups=False)
from mathutils import Matrix
grip = Vector((GX, 0, GZ)) * SCALE              # pivot at the fist, not the world origin
spear_ob.data.transform(Matrix.Translation(-grip))
spear_ob.location = grip
rig, missing = L.build_rig(NAME, [body_ob], scale=SCALE, leg_x=P["leg_x"],
                           attach=[(spear_ob, "mixamorig:RightHand")])
path, size = ("(preview only, not exported)", 0) if PREVIEW_ONLY else L.export(OUT, NAME)
L.review_viewport()
print("body tris", mb.tris(), "spear tris", sp.tris(), "missing groups", missing, "glb", path, size)
