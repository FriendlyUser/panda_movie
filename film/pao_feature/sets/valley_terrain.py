"""The Earth valley floor: how high it is anywhere, its mesh, its water, where things stand.

    height(x, y)    how high the ground is (numbers or arrays)
    ground(x, y)    how high the mesh itself is there, so feet are on it
    mesh()          corners, triangles, colours for stage.shape
    water()         the stream ribbon: corners, triangles for stage.shape
    clumps()        where the living bamboo stands: (at, size, turn, kind) for _lay
    logs(), rocks() where the fallen dead trunks and the lip rocks lie

One continuous landscape (NEON tour ruling): a shallow depressed bowl in ochre
dust, rising softly to a broken rim, a drying stream carved through it. Colours grade
from living green in the bowl to dust at the rim, wet mud in the stream bed. Numbers
only (numpy, no Blender), seeded, so a place found once is the same every time.
"""
import math

import numpy as np

STEP = 0.33
EDGE = 40.0
BOWL = (-3.0, 3.0)

STREAM_BENDS = [(11.0, -15.0), (7.0, -9.0), (4.5, -3.0), (1.5, 1.0), (-1.0, 5.0), (-4.5, 8.0), (-8.0, 12.0), (-13.0, 17.0)]
BED = 0.06
BANKS = 1.15
DEEP = 0.24

GROVE = (-3.5, 1.0)
WORKSHOP = (7.0, 7.5)
RIDGE_CAM = (10.0, -16.0)


def _smooth(a, b, v):
    t = np.clip((np.asarray(v, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


_TABLE = np.random.default_rng(1901).random((256, 256))


def noise(x, y, seed=0):
    x, y = np.asarray(x, float) + 37.3 * seed, np.asarray(y, float) - 19.1 * seed
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _TABLE[ix & 255, iy & 255], _TABLE[(ix + 1) & 255, iy & 255]
    c, d = _TABLE[ix & 255, (iy + 1) & 255], _TABLE[(ix + 1) & 255, (iy + 1) & 255]
    return (a + (b - a) * sx) * (1 - sy) + (c + (d - c) * sx) * sy


def rough(x, y, seed=0, layers=3):
    out, weight, total = 0.0, 1.0, 0.0
    for k in range(layers):
        out = out + weight * noise(x * 2.0 ** k, y * 2.0 ** k, seed + 7 * k)
        total += weight
        weight *= 0.5
    return out / total - 0.5


def _curve(points, n):
    pts = np.asarray(points, float)
    pts = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    out = []
    for k in range(n):
        u = k / (n - 1) * (len(points) - 1)
        i = min(int(u), len(points) - 2)
        f = u - i
        p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        out.append(0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    return np.array(out)


STREAM = _curve(STREAM_BENDS, 240)


def _to_stream(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    fx, fy = x.reshape(-1), y.reshape(-1)
    best = np.full(fx.shape, np.inf)
    for i in range(0, len(fx), 20000):
        dx = fx[i:i + 20000, None] - STREAM[None, :, 0]
        dy = fy[i:i + 20000, None] - STREAM[None, :, 1]
        best[i:i + 20000] = np.sqrt((dx * dx + dy * dy).min(axis=1))
    return best.reshape(x.shape)


def parts(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot(x - BOWL[0], y - BOWL[1])
    z = (0.22 * rough(x / 9.0, y / 9.0, 3) + 0.05 * rough(x / 2.0, y / 2.0, 4)
         - 0.35 * _smooth(14.0, 4.0, r)
         + 6.5 * _smooth(19.0, 37.0, r) * (1.0 + 0.5 * rough(x / 13.0, y / 13.0, 21))
         + 2.0 * rough(x / 8.0, y / 8.0, 22) * _smooth(15.0, 30.0, r))
    d = _to_stream(x, y)
    bed = z - DEEP + 0.05 * rough(x / 1.5, y / 1.5, 9)
    stream = _smooth(BED + BANKS, BED, d)
    z = z * (1 - stream) + np.minimum(z, bed) * stream
    bank = _smooth(BED + BANKS + 0.8, BED + BANKS, d) * (1 - stream)
    return dict(z=z, stream=stream * (d < BED + BANKS), bank=bank, r=r)


def height(x, y):
    z = parts(x, y)["z"]
    return float(z) if np.ndim(z) == 0 else z


def _grid():
    n = int(round(2 * EDGE / STEP)) + 1
    return -EDGE + STEP * np.arange(n), n


def ground(x, y):
    axis, n = _grid()
    i = min(n - 2, max(0, int(math.floor((x + EDGE) / STEP))))
    j = min(n - 2, max(0, int(math.floor((y + EDGE) / STEP))))
    fx, fy = (x - axis[i]) / STEP, (y - axis[j]) / STEP
    xs = np.array([axis[i], axis[i + 1], axis[i + 1], axis[i]])
    ys = np.array([axis[j], axis[j], axis[j + 1], axis[j + 1]])
    z00, z10, z11, z01 = height(xs, ys)
    if fx >= fy:
        return float(z00 + fx * (z10 - z00) + fy * (z11 - z10))
    return float(z00 + fy * (z01 - z00) + fx * (z11 - z01))


def _linear(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _hue(text):
    return np.array([int(text.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def mesh():
    """The valley floor as corners, triangles and colours: rich green in the bowl
    (with dry patches coming), grading to ochre dust at the rim, wet mud in the stream."""
    axis, n = _grid()
    gx, gy = np.meshgrid(axis, axis, indexing="xy")
    p = parts(gx, gy)
    corners = np.stack([gx, gy, p["z"]], axis=-1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="xy")
    a = (j * n + i).reshape(-1)
    b, c, d = a + 1, a + n + 1, a + n
    triangles = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    r_all = np.hypot(corners[:, 0], corners[:, 1])
    keep = (r_all[triangles] < EDGE).all(axis=1)
    triangles = triangles[keep]
    used = np.unique(triangles)
    renumber = np.full(len(corners), -1)
    renumber[used] = np.arange(len(used))
    corners, triangles = corners[used], renumber[triangles]
    x, y = corners[:, 0], corners[:, 1]
    flat = {k: v.reshape(-1)[used] for k, v in p.items()}
    dust = _hue("#8a6f47")[None, :] * (0.90 + 0.20 * rough(x / 5.0, y / 5.0, 11)[:, None])
    green = _hue("#57a84b")[None, :] * (0.92 + 0.18 * rough(x / 3.0, y / 3.0, 12)[:, None])
    gmask = np.clip(_smooth(17.0, 7.0, flat["r"]) * (0.55 + 0.65 * noise(x / 3.0, y / 3.0, 12)), 0, 1)
    shade = dust + (green - dust) * gmask[:, None]
    dry = _smooth(0.15, 0.4, rough(x / 4.0, y / 4.0, 13)) * gmask * 0.5 * _smooth(6.0, 11.0, flat["r"])
    shade = shade + (_hue("#97794e")[None, :] - shade) * dry[:, None]
    shade = shade + (_hue("#6b5638")[None, :] - shade) * (flat["bank"] * 0.6)[:, None]
    shade = shade + (_hue("#5d4c33")[None, :] - shade) * (flat["stream"] * 0.9)[:, None]
    return corners.astype(np.float32), triangles.astype(np.int32), _linear(np.clip(shade, 0, 1)).astype(np.float32)


def water():
    """The stream ribbon: a thin strip along the channel, 6 cm over its bed."""
    pts = STREAM[::4]
    tang = np.gradient(pts, axis=0)
    tang = tang / np.linalg.norm(tang, axis=1, keepdims=True)
    norm = np.stack([-tang[:, 1], tang[:, 0]], axis=1)
    half = 0.60
    left = pts - half * norm
    right = pts + half * norm
    level = np.array([max(height(px, py), ground(px, py)) for px, py in pts]) + 0.055
    zl = zr = level
    corners = np.stack([np.stack([left[:, 0], left[:, 1], zl], 1), np.stack([right[:, 0], right[:, 1], zr], 1)], axis=1).reshape(-1, 3)
    n = len(pts)
    idx = np.arange(n)
    a, b, c, d = 2 * idx, 2 * idx + 1, 2 * idx + 3, 2 * idx + 2
    triangles = np.concatenate([np.stack([a[:-1], c[:-1], b[:-1]], 1), np.stack([a[:-1], d[:-1], c[:-1]], 1)])
    return corners.astype(np.float32), triangles.astype(np.int32)


def _seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    t = np.clip((wx * vx + wy * vy) / (vx * vx + vy * vy), 0, 1)
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def clumps():
    """Where the living bamboo stands: a ring grove round the clearing, the stream
    banks, the workshop nook, far scatter. (at, size, turn, kind) for _lay."""
    rng = np.random.default_rng(1901)
    places = []

    def put(x, y):
        if _seg_dist(x, y, RIDGE_CAM[0], RIDGE_CAM[1], BOWL[0], BOWL[1]) < 2.4:
            return
        if math.hypot(x - RIDGE_CAM[0], y - RIDGE_CAM[1]) < 7.0:
            return
        places.append(((float(x), float(y), ground(x, y) - 0.14),
                       (float(rng.uniform(0.9, 1.25)), float(rng.uniform(0.9, 1.25)), float(rng.uniform(0.85, 1.2))),
                       (float(rng.uniform(-4, 4)), float(rng.uniform(-4, 4)), float(rng.uniform(0, 360))), 0))

    for i in range(34):
        ang = i / 34 * 2 * math.pi + rng.uniform(-0.12, 0.12)
        rad = 3.9 + (i % 3) * 0.9 + rng.uniform(0, 2.4)
        x, y = GROVE[0] + rad * math.cos(ang), GROVE[1] + rad * math.sin(ang)
        # The grove clearing's south-west lane stays open: the S002-S008 cameras look
        # from -y at the clearing, and a clump there fences the subject off.
        if x < GROVE[0] + 1.2 and y < GROVE[1] - 2.6:
            continue
        put(x, y)
    for k in range(40, 240, 16):
        p = STREAM[k]
        q = STREAM[min(k + 2, 239)] - STREAM[max(k - 2, 0)]
        q = q / np.linalg.norm(q)
        side = 1 if (k // 16) % 2 == 0 else -1
        put(float(p[0] - side * q[1] * rng.uniform(1.5, 2.2)), float(p[1] + side * q[0] * rng.uniform(1.5, 2.2)))
    for i in range(6):
        ang = i / 6 * 2 * math.pi + rng.uniform(-0.2, 0.2)
        put(WORKSHOP[0] + 1.8 * math.cos(ang), WORKSHOP[1] + 1.8 * math.sin(ang))
    tries = 0
    while len(places) < 74 and tries < 400:
        tries += 1
        ang, rad = rng.uniform(0, 2 * math.pi), rng.uniform(13, 24)
        x, y = BOWL[0] + rad * math.cos(ang), BOWL[1] + rad * math.sin(ang)
        if _to_stream(np.array([x]), np.array([y]))[0] < 2.0:
            continue
        put(float(x), float(y))
    return places


def logs():
    """Where the fallen dead trunks lie: along the far slope contour, pitched to the
    ground at both ends so neither end cantilevers into air."""
    rng = np.random.default_rng(77)
    out = []
    for angd, rad in ((-45, 19), (-20, 18), (22, 20), (38, 22), (55, 19), (70, 23), (85, 20)):
        a = math.radians(angd)
        x, y = BOWL[0] + rad * math.sin(a), BOWL[1] + rad * math.cos(a)
        yaw = -angd + rng.uniform(-18, 18)              # roughly along the contour
        size = float(rng.uniform(1.1, 1.4))
        half = 1.7 * size
        dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        z0 = ground(x - dx * half, y - dy * half)
        z1 = ground(x + dx * half, y + dy * half)
        pitch = math.degrees(math.atan2(z1 - z0, 2 * half))
        out.append(((float(x), float(y), float(0.5 * (z0 + z1) - 0.12)),
                    (size, 1.0, 1.0), (0.0, float(-pitch), float(yaw)), 0))
    return out


def rocks():
    """Where the lip rocks stand: a cracked outcrop at the near-left of the ridge view."""
    rng = np.random.default_rng(9)
    spots = [(5.5, -14.5), (7.7, -16.0), (5.0, -13.3), (7.0, -13.7), (8.7, -14.7), (6.3, -16.7)]
    out = []
    for n, (x, y) in enumerate(spots):
        out.append(((x, y, ground(x, y) - 0.12),
                    (float(rng.uniform(1.8, 3.0)), float(rng.uniform(1.5, 2.4)), float(rng.uniform(0.7, 1.3))),
                    (float(rng.uniform(-8, 8)), float(rng.uniform(-8, 8)), float(rng.uniform(0, 360))), n % 3))
    return out
