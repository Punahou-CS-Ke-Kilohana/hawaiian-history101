import bpy, math, os
import numpy as np
from mathutils import Vector

OUT = r"G:\Hawaiian101\npcs\alii"
os.makedirs(OUT, exist_ok=True)

# ---------------- clean scene ----------------
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images,
             bpy.data.armatures, bpy.data.cameras, bpy.data.lights):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)

# ---------------- texture atlas layout (image space, y down) ----------------
TEX = 256
REG = dict(head=(0, 0, 128, 64), helmet=(128, 0, 64, 64), crest=(192, 0, 64, 32),
           torso=(0, 64, 128, 96), arm=(128, 64, 128, 32), hand=(128, 96, 64, 32),
           foot=(192, 96, 64, 32), leg=(128, 128, 128, 64), cloak=(0, 160, 128, 96),
           cloakin=(128, 192, 64, 64), malo=(192, 192, 32, 64))


def uvr(reg, a, b):
    x0, y0, w, h = REG[reg]
    a = min(max(a, 0.0), 1.0); b = min(max(b, 0.0), 1.0)
    return ((x0 + a * w) / TEX, 1.0 - (y0 + b * h) / TEX)


def front_a(phi):  # deg -> a ; front +-90 gets 80% of the width
    if phi <= -90: return 0.1 * (phi + 180) / 90
    if phi <= 90: return 0.5 + 0.4 * phi / 90
    return 0.9 + 0.1 * (phi - 90) / 90


def front_phi(a):
    a = np.asarray(a)
    return np.where(a < 0.1, a / 0.1 * 90 - 180,
                    np.where(a <= 0.9, (a - 0.5) / 0.4 * 90, (a - 0.9) / 0.1 * 90 + 90))


# ---------------- mesh builder ----------------
class MB:
    def __init__(s):
        s.V, s.W, s.F, s.FUV = [], [], [], []

    def v(s, p, w):
        s.V.append(Vector(p)); s.W.append(dict(w)); return len(s.V) - 1

    def f(s, idx, uvs, ref, outward=True):
        pts = [s.V[i] for i in idx]
        n = Vector((0, 0, 0))
        for i in range(len(pts)):
            a = pts[i]; b = pts[(i + 1) % len(pts)]
            n.x += (a.y - b.y) * (a.z + b.z)
            n.y += (a.z - b.z) * (a.x + b.x)
            n.z += (a.x - b.x) * (a.y + b.y)
        c = sum(pts, Vector()) / len(pts)
        if (n.dot(c - ref) < 0) == outward:
            idx = idx[::-1]; uvs = uvs[::-1]
        s.F.append(tuple(idx)); s.FUV.append(list(uvs))


mb = MB()


def W(**kw):
    return {"mixamorig:" + k: v for k, v in kw.items()}


def SW(s, **kw):
    side = "Left" if s > 0 else "Right"
    return {"mixamorig:" + (side + k if k[0].isupper() and k not in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head") else k): v
            for k, v in kw.items()}


def wfor(weights, j, k):
    w = weights[j]
    return w(k) if callable(w) else w


def loft(rings, centers, weights, uvf, closed=True, caps=(), outward=True):
    n = len(rings[0])
    idx = [[mb.v(p, wfor(weights, j, k)) for k, p in enumerate(r)] for j, r in enumerate(rings)]
    segs = n if closed else n - 1
    for j in range(len(rings) - 1):
        ref = (centers[j] + centers[j + 1]) * 0.5
        for k in range(segs):
            k1 = (k + 1) % n if closed else k + 1
            mb.f([idx[j][k], idx[j][k1], idx[j + 1][k1], idx[j + 1][k]],
                 [uvf(j, k, centers[j]), uvf(j, k + 1, centers[j]),
                  uvf(j + 1, k + 1, centers[j + 1]), uvf(j + 1, k, centers[j + 1])],
                 ref, outward)
    for (j0, tip, w) in caps:
        jn = 1 if j0 == 0 else len(rings) - 2
        t = mb.v(tip, w)
        for k in range(n):
            mb.f([idx[j0][k], idx[j0][(k + 1) % n], t],
                 [uvf(j0, k, centers[j0]), uvf(j0, k + 1, centers[j0]), uvf(j0, k + 0.5, Vector(tip))],
                 centers[jn], True)


def sqz(v, e):  # superellipse warp: e < 1 pushes points toward box corners
    return math.copysign(abs(v) ** e, v)


def vring(z, cx, cy, rx, ryf, ryb, n, push=None, sq=2.0):
    pts = []
    e = 2.0 / sq
    for k in range(n):
        phi = -math.pi + 2 * math.pi * k / n
        s_, c_ = math.sin(phi), math.cos(phi)
        ry = ryf if c_ > 0 else ryb
        p = Vector((cx + rx * sqz(s_, e), cy - ry * sqz(c_, e), z))
        if push and k in push:
            p = p + Vector(push[k])
        pts.append(p)
    return pts


def vuv(reg, z0, z1, n, front=True):
    def f(j, k, c):
        phi = -180 + 360 * k / n
        a = front_a(phi) if front else k / n
        return uvr(reg, a, (z1 - c.z) / (z1 - z0))
    return f


# ---------------- TORSO (pelvis -> neck) ----------------
N = 8
T = [  # z, cy, rx, ryf, ryb, weights, push (anatomy bulges; k: 1/7 back corners, 3/5 front corners, 4 front)
    (0.84, 0.0, .08, .07, .07, W(Hips=1), None),
    (0.93, 0.0, .20, .125, .135, W(Hips=1), {1: (0, .015, 0), 7: (0, .015, 0)}),
    (1.02, 0.0, .20, .13, .13, W(Hips=1), None),
    (1.10, 0.0, .19, .14, .12, W(Hips=.5, Spine=.5), {4: (0, -.01, 0)}),
    (1.20, 0.0, .195, .15, .12, W(Spine=1), {4: (0, -.02, 0)}),
    (1.31, 0.0, .215, .145, .12, W(Spine1=1), None),
    (1.42, 0.0, .24, .15, .125,
     lambda k: W(Spine2=.75, LeftShoulder=.25) if k == 6 else (W(Spine2=.75, RightShoulder=.25) if k == 2 else W(Spine2=1)),
     {3: (0, -.012, 0), 5: (0, -.012, 0), 1: (0, .01, 0), 7: (0, .01, 0)}),
    (1.50, 0.0, .245, .12, .12,
     lambda k: W(Spine2=.5, LeftShoulder=.5) if k == 6 else (W(Spine2=.5, RightShoulder=.5) if k == 2 else W(Spine2=1)), None),
    (1.555, 0.0, .16, .088, .09, W(Spine2=.6, Neck=.4), None),
    (1.585, 0.0, .078, .07, .075, W(Neck=1), None),
    (1.66, 0.005, .068, .062, .068, W(Neck=.5, Head=.5), None),
]
rings = [vring(z, 0, cy, rx, f, b, N, p, sq=3.0) for (z, cy, rx, f, b, w, p) in T]
cent = [Vector((0, cy, z)) for (z, cy, *_r) in T]
loft(rings, cent, [t[5] for t in T], vuv("torso", 0.82, 1.70, N),
     caps=[(0, (0, 0, 0.82), W(Hips=1))])

# ---------------- HEAD ----------------
H = [  # z, cy, rx, ryf, ryb, push
    (1.625, .005, .062, .055, .062, None),
    (1.655, -.008, .078, .078, .07, {4: (0, -.008, 0)}),                                  # square jaw, chin
    (1.69, -.006, .088, .09, .084, {3: (-.005, -.004, 0), 5: (.005, -.004, 0)}),           # wide jaw corners
    (1.73, -.005, .09, .094, .088, {4: (0, -.032, -.006), 3: (-.005, 0, 0), 5: (.005, 0, 0)}),  # big nose, cheekbones
    (1.77, -.005, .09, .09, .094, {4: (0, -.012, 0), 3: (0, .004, 0), 5: (0, .004, 0)}),   # deep eye sockets
    (1.797, -.005, .089, .094, .095, {4: (0, -.012, 0), 3: (0, -.012, 0), 5: (0, -.012, 0)}),  # heavy brow ridge
    (1.855, 0.0, .072, .072, .082, None),
]
rings = [vring(z, 0, cy, rx, f, b, N, p, sq=2.6) for (z, cy, rx, f, b, p) in H]
cent = [Vector((0, cy, z)) for (z, cy, *_r) in H]
loft(rings, cent, [W(Head=1)] * len(H), vuv("head", 1.615, 1.90, N),
     caps=[(len(H) - 1, (0, .005, 1.893), W(Head=1))])

# ---------------- MAHIOLE (feather helmet) ----------------
HM = [(1.80, -.005, .102, .108, .106), (1.85, -.002, .092, .094, .1), (1.895, 0.0, .064, .062, .07)]
rings = [vring(z, 0, cy, rx, f, b, N, sq=2.4) for (z, cy, rx, f, b) in HM]
cent = [Vector((0, cy, z)) for (z, cy, *_r) in HM]
loft(rings, cent, [W(Head=1)] * 3, vuv("helmet", 1.80, 1.925, N, front=False),
     caps=[(2, (0, .002, 1.918), W(Head=1))])

# crest ridge, front to back
rings, cent = [], []
alphas = [-58, -36, -14, 8, 30, 54, 78]
for al in alphas:
    a = math.radians(al)
    base = Vector((0, .1 * math.sin(a) * .97, 1.80 + .118 * math.cos(a) * .97))
    nrm = Vector((0, math.sin(a) / .1, math.cos(a) / .118)).normalized()
    h = .03 + .018 * math.cos(a)
    w = .017
    top = base + nrm * h
    rings.append([base + Vector((-w, 0, 0)), top + Vector((-w, 0, 0)), top + Vector((w, 0, 0)), base + Vector((w, 0, 0))])
    cent.append(base + nrm * (h * .5))
ncr = len(alphas)
crest_uv = lambda j, k, c: uvr("crest", j / (ncr - 1), k / 4)
tan0 = (cent[0] - cent[1]).normalized() * .004
tan1 = (cent[-1] - cent[-2]).normalized() * .004
loft(rings, cent, [W(Head=1)] * ncr, crest_uv,
     caps=[(0, tuple(cent[0] + tan0), W(Head=1)), (ncr - 1, tuple(cent[-1] + tan1), W(Head=1))])

# ---------------- ARMS + HANDS ----------------
def xring(x, cy, cz, ry, rz, n, e=0.83):
    return [Vector((x, cy + ry * sqz(math.sin(2 * math.pi * k / n), e), cz - rz * sqz(math.cos(2 * math.pi * k / n), e)))
            for k in range(n)]


def pring(c, d, r, n):
    d = d.normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); v = d.cross(u)
    return [c + u * (r * math.cos(2 * math.pi * k / n)) + v * (r * math.sin(2 * math.pi * k / n)) for k in range(n)]


A = [  # |x|, cz, ry, rz, weights(kw)
    (0.10, 1.475, .075, .08, dict(Shoulder=1)),
    (0.17, 1.48, .09, .094, dict(Shoulder=.5, Arm=.5)),
    (0.25, 1.485, .085, .09, dict(Arm=1)),
    (0.35, 1.488, .072, .076, dict(Arm=1)),
    (0.46, 1.49, .06, .06, dict(Arm=.5, ForeArm=.5)),
    (0.57, 1.49, .064, .066, dict(ForeArm=1)),
    (0.71, 1.49, .045, .046, dict(ForeArm=.6, Hand=.4)),
]
HN = [(0.69, 1.49, .04, .031), (0.74, 1.488, .055, .033), (0.80, 1.486, .056, .026), (0.865, 1.484, .048, .02)]
for s in (1, -1):
    rings = [xring(s * x, 0, cz, ry, rz, 6) for (x, cz, ry, rz, w) in A]
    cent = [Vector((s * x, 0, cz)) for (x, cz, *_r) in A]
    loft(rings, cent, [SW(s, **w) for (*_r, w) in A],
         lambda j, k, c: uvr("arm", (abs(c.x) - .10) / .61, k / 6))
    rings = [xring(s * x, 0, cz, ry, rz, 6) for (x, cz, ry, rz) in HN]
    cent = [Vector((s * x, 0, cz)) for (x, cz, *_r) in HN]
    hand_uv = lambda j, k, c: uvr("hand", (abs(c.x) - .69) / .21, k / 6)
    loft(rings, cent, [SW(s, Hand=1)] * 4, hand_uv,
         caps=[(3, (s * .895, 0, 1.483), SW(s, Hand=1))])
    # thumb (points forward, -Y)
    c0, c1 = Vector((s * .72, -.03, 1.485)), Vector((s * .775, -.072, 1.478))
    d = c1 - c0
    rings = [pring(c0, d, .018, 4), pring(c1, d, .015, 4)]
    loft(rings, [c0, c1], [SW(s, Hand=1)] * 2, hand_uv,
         caps=[(1, tuple(c1 + d.normalized() * .02), SW(s, Hand=1))])

# ---------------- LEGS + FEET ----------------
L = [  # z, cy, rx, ryf, ryb, weights(kw)
    (1.00, 0.0, .088, .09, .09, dict(UpLeg=1)),
    (0.88, 0.0, .115, .118, .124, dict(UpLeg=1)),
    (0.72, -0.005, .098, .098, .105, dict(UpLeg=1)),
    (0.54, -0.01, .072, .08, .074, dict(UpLeg=.5, Leg=.5)),
    (0.42, 0.0, .075, .068, .095, dict(Leg=1)),
    (0.24, 0.0, .058, .06, .066, dict(Leg=1)),
    (0.11, 0.0, .047, .05, .052, dict(Leg=.5, Foot=.5)),
    (0.06, -0.005, .05, .057, .052, dict(Foot=1)),
]
FT = [  # y, cz, rx, rz, weights(kw)
    (0.06, .045, .04, .05, dict(Foot=1)),
    (0.0, .055, .054, .062, dict(Foot=1)),
    (-0.075, .04, .06, .045, dict(Foot=1)),
    (-0.13, .025, .065, .03, dict(Foot=.4, ToeBase=.6)),
    (-0.19, .02, .061, .022, dict(ToeBase=1)),
]
for s in (1, -1):
    cx = s * 0.11
    rings = [vring(z, cx, cy, rx, f, b, 6, sq=2.4) for (z, cy, rx, f, b, w) in L]
    cent = [Vector((cx, cy, z)) for (z, cy, *_r) in L]
    loft(rings, cent, [SW(s, **w) for (*_r, w) in L], vuv("leg", 0.06, 1.0, 6, front=False))
    rings, cent = [], []
    for (y, cz, rx, rz, w) in FT:
        rings.append([Vector((cx + rx * math.sin(math.pi / 6 + 2 * math.pi * k / 6), y,
                              cz - rz * math.cos(math.pi / 6 + 2 * math.pi * k / 6))) for k in range(6)])
        cent.append(Vector((cx, y, cz)))
    loft(rings, cent, [SW(s, **w) for (*_r, w) in FT],
         lambda j, k, c: uvr("foot", (.08 - c.y) / .295, k / 6),
         caps=[(0, (cx, .08, .04), SW(s, Foot=1)), (4, (cx, -.215, .016), SW(s, ToeBase=1))])

# ---------------- AHU ULA (feather cloak), two shells ----------------
CL = [  # z, rx, ryf, ryb, row weights
    (1.61, .125, .095, .105, W(Spine2=.5, Neck=.5)),
    (1.585, .28, .16, .155, None),
    (1.40, .295, .195, .175, W(Spine2=.7, Spine1=.3)),
    (1.10, .32, .215, .21, W(Spine=.5, Hips=.5)),
    (0.72, .35, .24, .27, W(Hips=1)),
]
PLEAT = [0, 0, .25, .6, 1.0]  # how deep the zig-zag folds are per row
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
    loft(rings, cent, wts, lambda j, k, c, reg=reg: uvr(reg, k / COLS, (1.61 - c.z) / .89),
         closed=False, outward=not inner)

# ---------------- MALO flaps (front & back) ----------------
def box(x0, x1, y0, y1, z0, z1):
    ids = {}
    for xi, x in enumerate((x0, x1)):
        for yi, y in enumerate((y0, y1)):
            for zi, z in enumerate((z0, z1)):
                w = W(Hips=1) if zi else W(Hips=.5, LeftUpLeg=.25, RightUpLeg=.25)
                ids[(xi, yi, zi)] = mb.v((x, y, z), w)
    ctr = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    quads = [[(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)],
             [(0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)], [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
             [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]]
    for q in quads:
        uvs = [uvr("malo", (mb.V[ids[t]].x - x0) / (x1 - x0), (z1 - mb.V[ids[t]].z) / (z1 - z0)) for t in q]
        mb.f([ids[t] for t in q], uvs, ctr, True)


box(-.085, .085, -.15, -.14, .76, 1.03)
box(-.08, .08, .158, .168, .80, 1.03)

# ================= TEXTURE PAINTING =================
img = np.zeros((TEX, TEX, 3), np.float32)
rng = np.random.default_rng(7)


def col(c): return np.array(c, np.float32) / 255.0


def grid(reg):
    x0, y0, w, h = REG[reg]
    return np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)


def put(reg, rgb):
    x0, y0, w, h = REG[reg]
    img[y0:y0 + h, x0:x0 + w] = np.clip(rgb, 0, 1)


def mix(base, c, m):
    m = np.asarray(m, np.float32)[..., None]
    return base * (1 - m) + c * m


def rect(reg, x, y, w, h, c):
    x0, y0, *_ = REG[reg]
    x, y = int(round(x)), int(round(y))
    img[y0 + y:y0 + y + h, x0 + x:x0 + x + w] = col(c)


def rmul(reg, x, y, w, h, m):
    x0, y0, *_ = REG[reg]
    x, y = int(round(x)), int(round(y))
    img[y0 + y:y0 + y + h, x0 + x:x0 + x + w] *= m


SKIN = col((150, 98, 64))
YEL = col((240, 188, 34))
RED = col((182, 26, 21))


def skin(shape):
    return np.ones(shape + (3,), np.float32) * SKIN + rng.normal(0, .012, shape + (1,))


def cyl_shade(phi, light=15):
    return .62 + .38 * (.5 + .5 * np.cos(np.radians(phi - light)))


# --- head ---
Ah, Bh = grid("head"); phi = front_phi(Ah); z = 1.90 - Bh * .285
rgb = skin(Ah.shape) * (cyl_shade(phi) * (.9 + .1 * np.clip((z - 1.62) / .27, 0, 1)))[..., None]
rgb = np.where(((z < 1.665) & (np.abs(phi) < 120))[..., None], rgb * .78, rgb)
hair = ((np.abs(phi) > 100) & (z > 1.70)) | ((np.abs(phi) > 128) & (z > 1.632)) | (z > 1.815)
hcol = col((30, 22, 17)) * (1 + rng.normal(0, .12, (1, Ah.shape[1], 1)))
rgb = np.where(hair[..., None], hcol + rng.normal(0, .02, Ah.shape + (1,)), rgb)
put("head", rgb)
X = lambda p: front_a(p) * 128
Y = lambda zz: (1.90 - zz) / .285 * 64
for sg in (-1, 1):  # ears over the hair
    ex = X(sg * 86)
    rmul("head", ex - 2, Y(1.785), 5, 10, 1.0)
    x0, y0, *_ = REG["head"]
    xx, yy = int(round(ex - 2)), int(round(Y(1.785)))
    img[yy:yy + 10, xx:xx + 5] = SKIN * .8
    rmul("head", ex - 1, Y(1.775), 2, 6, .75)
for sg in (-1, 1):  # eyes + brows
    ex, ey = X(sg * 22), Y(1.772)
    rmul("head", ex - 6, ey - 3, 12, 7, .82)                 # socket shadow
    rect("head", ex - 4, ey, 8, 3, (205, 192, 170))          # eye white
    rect("head", ex - 1 - (sg < 0), ey, 3, 3, (30, 17, 11))  # iris
    rect("head", ex - 5, ey - 1, 10, 1, (45, 26, 18))        # upper lid
    rmul("head", ex - 4, ey + 3, 8, 1, .8)                   # lower lid
    for i in range(11):                                       # thick brow, stern (inner end lower)
        inner = (sg * (i - 5)) < -2
        rect("head", ex - 5 + i, ey - 5 + (1 if inner else 0), 1, 3, (26, 17, 12))
    rmul("head", ex - 5, ey - 2, 10, 1, .75)                 # brow-ridge shadow
nx = 64
rmul("head", nx - 2, Y(1.785), 5, 10, 1.12)                  # nose bridge highlight
rmul("head", nx - 7, Y(1.762), 3, 8, .8)                     # nose sides
rmul("head", nx + 5, Y(1.762), 3, 8, .8)
rmul("head", nx - 6, Y(1.724), 13, 2, .55)                   # wide nostrils
rmul("head", nx - 7, Y(1.732), 2, 2, .7)
rmul("head", nx + 6, Y(1.732), 2, 2, .7)
for i in range(6):                                            # nasolabial folds
    rmul("head", nx - 9 - i // 2, Y(1.722) + 1 + i, 1, 1, .72)
    rmul("head", nx + 9 + i // 2, Y(1.722) + 1 + i, 1, 1, .72)
my = Y(1.698)
rect("head", nx - 9, my - 1, 18, 1, (100, 52, 40))
rect("head", nx - 9, my, 18, 1, (48, 22, 17))
rect("head", nx - 7, my + 1, 14, 2, (128, 72, 52))
rmul("head", nx - 6, my + 3, 12, 1, .78)
rmul("head", nx - 22, Y(1.75), 7, 9, .86)                    # under cheekbones
rmul("head", nx + 15, Y(1.75), 7, 9, .86)
rmul("head", nx - 8, Y(1.668), 16, 2, .85)                   # chin underside
rmul("head", nx, Y(1.682), 1, 3, .85)                        # chin cleft

# --- helmet ---
Ah, Bh = grid("helmet"); phi = (Ah - .5) * 360
feath = 1 + rng.normal(0, .06, Ah.shape) - .07 * ((np.floor(Bh * 64) % 3) == 0)
rgb = YEL * ((.85 + .15 * (1 - Bh)) * (.82 + .18 * np.cos(np.radians(phi))) * feath)[..., None]
redm = (Bh > .8) | ((np.abs(np.abs(phi) - 90) < 22) & (Bh > .3))
rgb = np.where(redm[..., None], RED * ((.82 + .18 * np.cos(np.radians(phi))) * feath)[..., None], rgb)
put("helmet", rgb)

# --- crest ---
Ac, Bc = grid("crest")
feath = 1 + rng.normal(0, .06, Ac.shape)
ym = ~((Bc < .04) | ((Bc > .71) & (Bc < .75)) | ((Bc > .33) & (Bc < .42)))
rgb = np.where(ym[..., None], YEL * feath[..., None], RED * (feath * .9)[..., None])
put("crest", rgb)

# --- torso ---
At, Bt = grid("torso"); phi = front_phi(At); z = 1.70 - Bt * .88
sh = cyl_shade(phi) * (.9 + .1 * np.clip((z - 1.0) / .6, 0, 1))
ap = np.abs(phi)
sh = sh * np.where((z > 1.345) & (z < 1.36) & (ap > 8) & (ap < 55), .78, 1)
sh = sh * np.where((ap < 3) & (z > 1.16) & (z < 1.45), .9, 1)
sh = sh * np.where((ap < 4) & (np.abs(z - 1.15) < .008), .55, 1)
sh = sh * np.where((z > 1.51) & (z < 1.522) & (ap > 8) & (ap < 60), .86, 1)
sh = sh * np.where((ap > 176) & (z > 1.12) & (z < 1.5), .88, 1)
sh = sh * np.where((z > 1.595) & (z < 1.70), .8, 1)
sh = sh * np.where((ap > 75) & (ap < 105) & (z > 1.38) & (z < 1.48), .8, 1)
rgb = skin(At.shape) * sh[..., None]
# malo (kapa loincloth) wrapped around the hips
kapa = col((140, 58, 34)) * (1 + rng.normal(0, .04, At.shape + (1,)))
band = (z > .99) & (z < 1.05)
tri = ((At * 64) % 4) < ((z - .99) / .06 * 4)
kap = np.where((band & tri)[..., None], col((22, 16, 12)), kapa)
rgb = np.where((z < 1.05)[..., None], kap * sh[..., None] / sh.max(), rgb)
put("torso", rgb)
# lei niho palaoa: braided hair cord + ivory hook pendant
x0, y0, w, h = REG["torso"]
TY = lambda zz: (1.70 - zz) / .88 * 96
for sg in (-1, 1):
    for i in range(40):
        t = i / 39
        ph = sg * (42 - 36 * t); zz = 1.555 - .155 * t
        px, py = front_a(ph) * 128, TY(zz)
        c = (22, 16, 12) if i % 2 else (48, 34, 24)
        img[y0 + int(py), x0 + int(px) - 1:x0 + int(px) + 1] = col(c)
ty = int(TY(1.40))
ivory, ivs = (232, 222, 196), (190, 176, 146)
rect("torso", 59, ty, 10, 3, ivory)
rect("torso", 59, ty + 2, 3, 1, ivs)
for r in range(8):
    wd = 5 - r // 3
    rect("torso", 64 - wd // 2 - 1, ty + 3 + r, wd, 1, ivory)
    rect("torso", 64 + wd - wd // 2 - 2, ty + 3 + r, 1, 1, ivs)
rmul("torso", 61, ty + 11, 6, 1, .7)

# --- arms ---
Aa, Ba = grid("arm")
sh = .62 + .38 * (.5 - .5 * np.cos(2 * np.pi * Ba))
sh = sh * np.where((np.abs(Aa - .59) < .015) & (np.abs(Ba - .75) < .1), .8, 1)
sh = sh * np.where(Aa > .97, .88, 1)
put("arm", skin(Aa.shape) * sh[..., None])

# --- hands ---
Ah2, Bh2 = grid("hand")
sh = .62 + .38 * (.5 - .5 * np.cos(2 * np.pi * Bh2))
fing = (Ah2 > .55) & ((np.abs(Bh2 - .42) < .015) | (np.abs(Bh2 - .5) < .015) | (np.abs(Bh2 - .58) < .015))
sh = sh * np.where(fing, .7, 1) * np.where((Ah2 > .5) & (Ah2 < .55) & (np.abs(Bh2 - .5) < .12), .9, 1)
rgb = skin(Ah2.shape) * sh[..., None]
palm = (Bh2 < .18) | (Bh2 > .82)
rgb = np.where(palm[..., None], rgb * 1.12, rgb)
put("hand", rgb)

# --- legs ---
Al, Bl = grid("leg"); phi = Al * 360 - 180; z = 1.0 - Bl * .94
sh = cyl_shade(phi)
ap = np.abs(phi)
sh = sh * np.where((z > .52) & (z < .57) & (ap < 40), 1.08, 1)
sh = sh * np.where((z > .503) & (z < .515) & (ap < 40), .8, 1)
sh = sh * np.where((ap < 12) & (z > .15) & (z < .48), 1.05, 1)
sh = sh * np.where(z > .95, .75, 1)
put("leg", skin(Al.shape) * sh[..., None])

# --- feet ---
Af, Bf = grid("foot")
sh = .62 + .38 * (.5 - .5 * np.cos(2 * np.pi * Bf))
toes = (Af > .78) & (Bf > .33) & (Bf < .6) & (((Bf * 32) % 3.2) < 1)
sh = sh * np.where(toes, .7, 1)
rgb = skin(Af.shape) * sh[..., None]
rgb = np.where((Bf > .84)[..., None], col((88, 58, 40)) * np.ones_like(rgb), rgb)
put("foot", rgb)

# --- cloak outer: red feathers, yellow borders, crescent + triangles ---
Ak, Bk = grid("cloak")
feath = 1 + rng.normal(0, .06, Ak.shape) - .12 * (((Bk * 96) % 3) < 1)
px, py = Ak * 128, Bk * 96
yel = (Bk < .07) | (Ak < .045) | (Ak > .955) | (Bk > .95)
cres = (((px - 64) ** 2 + (py - 44) ** 2) < 18 ** 2) & (((px - 64) ** 2 + (py - 33) ** 2) > 18 ** 2)
tris = np.zeros_like(yel)
for cxp in (.24 * 128, .76 * 128):
    tris |= (py > 18) & (py < 50) & (np.abs(px - cxp) < (50 - py) / 32 * 8)
yel = yel | cres | tris
shade = (.95 - .18 * Bk) * feath
rgb = np.where(yel[..., None], YEL * shade[..., None], RED * shade[..., None])
put("cloak", rgb)

# --- cloak inner: olona netting ---
Ai, Bi = grid("cloakin")
net = (((Ai * 64) % 4) < 1) | (((Bi * 64) % 4) < 1)
rgb = col((118, 90, 60)) * (1 + rng.normal(0, .05, Ai.shape + (1,)))
rgb = np.where(net[..., None], col((72, 54, 36)), rgb)
put("cloakin", rgb)

# --- malo flap ---
Am, Bm = grid("malo")
rgb = col((140, 58, 34)) * (1 + rng.normal(0, .04, Am.shape + (1,)))
blk = col((22, 16, 12))
tri = (Bm < .15) & (((Am * 32) % 8) < (Bm / .15 * 8))
stripe = ((Bm > .45) & (Bm < .5)) | ((Bm > .7) & (Bm < .74))
fringe = (Bm > .92) & (((Am * 32) % 2) < 1)
rgb = np.where((tri | stripe)[..., None], blk, rgb)
rgb = np.where(fringe[..., None], rgb * .6, rgb)
put("malo", rgb * (1 - .2 * Bm)[..., None])

# ---------------- image + material ----------------
im = bpy.data.images.new("alii_tex", TEX, TEX, alpha=False)
rgba = np.concatenate([img[::-1], np.ones((TEX, TEX, 1), np.float32)], axis=2)
im.pixels.foreach_set(rgba.ravel())
im.filepath_raw = os.path.join(OUT, "alii_tex.png")
im.file_format = "PNG"
im.save()

mat = bpy.data.materials.new("Alii_Mat")
try:
    mat.use_nodes = True
except Exception:
    pass
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.interpolation = "Closest"
tx.location = (-400, 200)
nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 1.0
for nm in ("Specular IOR Level", "Specular"):
    if nm in bsdf.inputs:
        bsdf.inputs[nm].default_value = 0.0
mat.use_backface_culling = True

# ---------------- mesh object ----------------
me = bpy.data.meshes.new("Alii")
me.from_pydata([tuple(v) for v in mb.V], [], mb.F)
me.update()
uvl = me.uv_layers.new(name="UVMap")
for pi, poly in enumerate(me.polygons):
    for li, loop_index in enumerate(poly.loop_indices):
        uvl.data[loop_index].uv = mb.FUV[pi][li]
    poly.use_smooth = False  # flat, faceted PS1 look
me.materials.append(mat)
ob = bpy.data.objects.new("Alii", me)
bpy.context.scene.collection.objects.link(ob)
groups = {}
for vi, w in enumerate(mb.W):
    for g, val in w.items():
        if g not in groups:
            groups[g] = ob.vertex_groups.new(name=g)
        groups[g].add([vi], val, "REPLACE")

# ---------------- viewport ----------------
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.shading.type = "SOLID"
        sp.shading.color_type = "TEXTURE"
        sp.shading.light = "STUDIO"
        sp.shading.show_specular_highlight = False
        sp.shading.show_backface_culling = True
        r3 = sp.region_3d
        r3.view_perspective = "PERSP"
        r3.view_location = Vector((0, 0, 1.0))
        r3.view_distance = 3.4
        from mathutils import Euler
        r3.view_rotation = Euler((math.radians(80), 0, math.radians(25)), "XYZ").to_quaternion()

tris = sum(len(f) - 2 for f in mb.F)
print("verts", len(mb.V), "faces", len(mb.F), "tris", tris, "groups", len(groups))
