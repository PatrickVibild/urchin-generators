"""Generator of bare long-spined sea urchins, Centrostephanus rodgersii.

Run:  blender -b --python generators/centrostephanus_rodgersii.py -- OUTDIR --count N --seed S [--start K]

Writes OUTDIR/centrostephanus_rodgersii_sSSSS_NNN.glb (NNN = K .. K+N-1, K defaults to 1) and next to each
a .json with every sampled parameter, the measured size and where cover items could rest. Individual NNN of
seed S depends only on (S, NNN), so a set can be extended or built in parallel and stays the same.

Each glb is one mesh object in metres, +Z up, mouth down, origin at the bounding-box centre, true in-air
colours, one packed 512 px atlas (top half test, bottom half spine strips), Principled BSDF only, two
material slots that differ only in roughness (matte: test and short fur spines; glossier: long spines).
The animal is bare: no kelp, shells or other cover.

Sizes follow calliper data of 211 animals from Fortescue Bay, Tasmania (Smith, Flukes & Keane 2024,
doi 10.25959/7BHW-2D70): for test diameter TD >= 60 mm the centre-to-spine-tip radius is
TD/2 + L with L = 41.4 mm + 0.247 TD, residual sd 8.8 mm. Test height follows 420 animals from St Helens,
Tasmania (Ling & Johnson 2009 biometrics, IMAS record bd5f4650-7318-11dd-babd-00188b4c0af8):
height / diameter = 0.461 - 0.000515 TD[mm], residual sd 0.037.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

SPECIES = "centrostephanus_rodgersii"
TEX = 512
MAX_TRIS = 112_000
SPINE_V = (0.012, 0.46)

# Spine colour classes: sRGB 0-255 of the wet animal in air, and the atlas u range each class owns.
SPINE_CLASSES = {
    "purple": ((26, 18, 30), (0.00, 0.40)),
    "black": ((17, 16, 20), (0.40, 0.65)),
    "maroon": ((41, 19, 24), (0.65, 0.85)),
    "teal": ((15, 25, 29), (0.85, 1.00)),
}
# Colour morphs = which spine classes dominate. Weights follow the Urchinbot photos, where every animal
# reads as black: mostly purple-black, some neutral blue-black, few with a maroon or teal cast.
MORPHS = {
    "purple_black": (0.58, dict(purple=(0.72, 0.92), black=(0.04, 0.20), maroon=(0.00, 0.10), teal=(0.00, 0.06))),
    "black": (0.24, dict(purple=(0.10, 0.30), black=(0.65, 0.90), maroon=(0.00, 0.05), teal=(0.00, 0.08))),
    "maroon_cast": (0.11, dict(purple=(0.45, 0.65), black=(0.02, 0.10), maroon=(0.25, 0.45), teal=(0.00, 0.04))),
    "teal_cast": (0.07, dict(purple=(0.45, 0.65), black=(0.05, 0.20), maroon=(0.00, 0.06), teal=(0.18, 0.35))),
}

LEN_THETA = np.radians([0, 30, 60, 95, 115, 135, 155, 172])
LEN_F = np.array([0.90, 0.97, 1.00, 1.00, 0.70, 0.38, 0.20, 0.13])


# ----------------------------------------------------------------------------- sampling
def sample_params(seed, idx):
    """Every parameter of one individual, drawn from the ranges real animals show (see NOTES.md)."""
    rng = np.random.default_rng([int(seed), int(idx)])
    u = rng.uniform
    p = dict(species=SPECIES, seed=int(seed), index=int(idx))
    td = float(np.clip(rng.normal(0.085, 0.016), 0.052, 0.132))  # emergent animals only
    p["test_diameter"] = td
    # calliper data, St Helens: height / diameter 0.41 on average, sd 0.037, a little flatter in big animals
    p["height_ratio"] = float(np.clip(0.4608 - 0.515 * td + rng.normal(0, 0.037), 0.32, 0.51))
    # longest spines, from the calliper regression; small animals follow the juvenile end of the same data
    spine = 0.04135 + 0.247 * td + rng.normal(0, 0.0088)
    p["spine_length"] = float(np.clip(spine, 0.55 * (0.04135 + 0.247 * td), 0.092))
    # needles: in photos 01 and 08 a shaft is 1.2-1.5 mm wide at half length (blur included)
    p["spine_base_radius"] = (0.00032 + 0.0060 * td) * u(0.85, 1.15)
    p["spine_taper_mid"] = u(0.80, 0.94)  # radius at half length / base radius
    p["spine_taper_end"] = u(0.48, 0.62)  # radius at 90 % of the length; then a point
    p["length_spread"] = u(0.10, 0.45)  # how ragged the fringe is: shortest full spine = 1 - spread
    # where in that range most spines sit: 0.15 = nearly all near full length, an even brush (photo 06);
    # 0.5 = as many short as long, single needles stand out of the fringe (photos 02 and 08)
    p["length_mean"] = u(0.15, 0.50)
    n_inter = int(round((9.0 + 135 * td) * u(0.78, 1.0) + rng.normal(0, 0.9)))
    p["n_inter"] = n_inter
    p["n_amb"] = int(round(n_inter * u(1.20, 1.38)))
    p["outer_cols"] = (1 + int(td > 0.078 or (td > 0.062 and rng.random() < 0.5))
                       + int(td > 0.108 or (td > 0.095 and rng.random() < 0.35)))
    p["amb_length"] = (u(0.72, 0.82), u(0.94, 1.0))  # ambulacral primaries, of an interambulacral one
    area = (td / 0.085) ** 2
    p["n_mid"] = int(round(u(200, 760) * area ** 0.75))
    p["mid_length"] = (u(0.36, 0.46), u(0.66, 0.84))  # of the longest spine
    p["mid_radius"] = u(0.52, 0.68)  # of the primary base radius
    p["n_fur"] = int(round(u(11500, 16000) * area ** 0.8))
    p["fur_length"] = (u(0.08, 0.13), u(0.21, 0.32))
    p["fur_radius"] = u(0.62, 0.85)
    # pose: spines are movable, the animal holds them more erect or flatter, in loose bunches
    p["normal_weight"] = u(0.35, 0.65)
    # a quarter of the animals hold the upper spines raised, as when a diver comes close (photos 04, 09)
    p["lift"] = u(0.22, 0.45) if rng.random() < 0.25 else u(-0.08, 0.22)
    p["jitter"] = u(0.025, 0.065)
    p["tuft"] = u(0.03, 0.09)
    if rng.random() < 0.30:  # tufted: nearly every spine leans into a pointed bunch (photos 01 and 09)
        p["n_bundles"] = int(rng.integers(28, 61))
        p["bundle_strength"] = u(0.60, 0.95)
        p["bundle_radius"] = math.radians(u(9, 15))
        p["bundle_focus"] = (1.0, u(1.1, 1.6))  # focus distance in spine lengths: 1 = tips meet
    else:  # a few loose bunches, from tips that meet to nearly parallel spines (photos 06 and 08)
        p["n_bundles"] = int(rng.integers(0, 26))
        p["bundle_strength"] = u(0.25, 0.75)
        p["bundle_radius"] = math.radians(u(11, 22))
        p["bundle_focus"] = (1.0, u(1.4, 3.2))
    p["lean"] = (u(0.12, 0.36), u(0, 2 * math.pi)) if rng.random() < 0.30 else None
    p["lopsided"] = (u(0.0, 0.14), u(0, 2 * math.pi))  # spines longer on one side
    # wear
    wear = rng.beta(1.3, 4.0)
    p["broken"] = 0.01 + 0.17 * wear
    p["regrowing"] = u(0.02, 0.10)
    # one flank with shorter spines (azimuth, half width, length left at its centre): a dent in the outline
    p["damage"] = (u(0, 2 * math.pi), u(0.30, 0.60), u(0.45, 0.75)) if rng.random() < 0.10 else None
    # colour
    names = list(MORPHS)
    w = np.array([MORPHS[n][0] for n in names])
    morph = names[int(rng.choice(len(names), p=w / w.sum()))]
    p["morph"] = morph
    mix = {k: u(*r) for k, r in MORPHS[morph][1].items()}
    tot = sum(mix.values())
    p["spine_mix"] = {k: v / tot for k, v in mix.items()}
    p["spine_gain"] = u(0.80, 1.20)
    p["tip_gain"] = u(0.70, 0.95)  # tips are the same colour as the shaft, a little darker and cleaner
    p["tip_red"] = u(0.0, 0.012)  # thin tips can look faintly red-brown
    p["spine_roughness"] = u(0.45, 0.60)
    t = rng.random()  # skin from deep red to almost black
    p["test_rgb"] = tuple(float(a + (b - a) * t) for a, b in zip((44, 16, 17), (22, 12, 15)))
    p["test_dark"] = tuple(float(a + (b - a) * t) for a, b in zip((22, 11, 14), (12, 9, 13)))
    p["test_squash"] = (1 + u(-0.025, 0.025), 1 + u(-0.025, 0.025))
    p["phi0"] = u(0, 2 * math.pi)
    p["build_seed"] = int(rng.integers(0, 2 ** 31 - 1))
    return p


# ----------------------------------------------------------------------------- helpers
def vnoise(rng, h, w, cy, cx):
    """Smooth value noise in [0,1], wrapping in x."""
    g = rng.random((cy + 1, cx + 1))
    g[:, -1] = g[:, 0]
    ys = np.linspace(0, cy, h, endpoint=False)
    xs = np.linspace(0, cx, w, endpoint=False)
    y0 = ys.astype(int)
    x0 = xs.astype(int)
    fy = ys - y0
    fx = xs - x0
    fy = (fy * fy * (3 - 2 * fy))[:, None]
    fx = (fx * fx * (3 - 2 * fx))[None, :]
    a = g[y0][:, x0]
    b = g[y0][:, x0 + 1]
    c = g[y0 + 1][:, x0]
    d = g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(rng, h, w, cy, cx, octaves=4):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += amp * vnoise(rng, h, w, cy * 2 ** o, cx * 2 ** o)
        tot += amp
        amp *= 0.5
    return out / tot


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Test:
    """Flattened test: theta 0 = apex (anus), pi = mouth; phi = azimuth. Works on arrays."""

    def __init__(self, p):
        self.R = p["test_diameter"] / 2
        self.H = p["test_diameter"] * p["height_ratio"]
        self.sx, self.sy = p["test_squash"]
        self.phi0 = p["phi0"]

    def point(self, th, ph):
        th = np.asarray(th, dtype=float)
        ph = np.asarray(ph, dtype=float)
        s, c = np.sin(th), np.cos(th)
        rho = self.R * np.maximum(s, 0.0) ** 0.72 * (1 + 0.012 * np.cos(5 * (ph - self.phi0)))
        z = np.where(c > 0, 0.56, 0.44) * self.H * c
        deg = np.degrees(th)
        z = z + np.where(deg > 158, self.H * 0.10 * (np.maximum(deg - 158, 0) / 22) ** 1.5, 0.0)  # peristome
        return np.stack([rho * np.cos(ph) * self.sx, rho * np.sin(ph) * self.sy, z], axis=-1)

    def normal(self, th, ph):
        e = 1e-3
        th = np.clip(th, 2 * e, math.pi - 2 * e)
        dt = self.point(th + e, ph) - self.point(th - e, ph)
        dp = self.point(th, ph + e) - self.point(th, ph - e)
        return unit(np.cross(dt, dp))


class Builder:
    """Triangle soup with one UV per vertex."""

    def __init__(self):
        self.v, self.uv, self.f, self.m = [], [], [], []
        self.n = 0

    def add(self, verts, uvs, tris, mat):
        self.v.append(verts)
        self.uv.append(uvs)
        self.f.append(tris + self.n)
        self.m.append(np.full(len(tris), mat, dtype=np.int32))
        self.n += len(verts)

    def arrays(self):
        return np.concatenate(self.v), np.concatenate(self.uv), np.concatenate(self.f), np.concatenate(self.m)


def build_test(b, test, n_th=28, n_ph=56):
    ths = np.linspace(0, math.pi, n_th + 1)
    phs = np.linspace(0, 2 * math.pi, n_ph + 1)
    TH, PH = np.meshgrid(ths, phs, indexing="ij")
    verts = test.point(TH, PH).reshape(-1, 3)
    uvs = np.stack([PH / (2 * math.pi), 0.5 + 0.5 * (1 - TH / math.pi)], axis=-1).reshape(-1, 2)
    i, j = np.meshgrid(np.arange(n_th), np.arange(n_ph), indexing="ij")
    a = (i * (n_ph + 1) + j).ravel()
    bb = ((i + 1) * (n_ph + 1) + j).ravel()
    c = ((i + 1) * (n_ph + 1) + j + 1).ravel()
    d = (i * (n_ph + 1) + j + 1).ravel()
    top = (i == 0).ravel()
    bot = (i == n_th - 1).ravel()
    t1 = np.stack([a, bb, c], axis=1)[~bot]  # the pole rows are single points: one triangle per column
    t2 = np.stack([a, c, d], axis=1)[~top]
    b.add(verts, uvs, np.concatenate([t1, t2]), 0)


def add_spines(b, P, D, L, R0, U, sides, prof, tip, mat=1):
    """Straight tapering spines. P base points, D unit directions, L lengths, R0 base radii, U atlas column.
    prof: rings as (t, radius factor), each either a scalar or an array per spine; tip: t of the end point."""
    n = len(P)
    if n == 0:
        return
    ref = np.where((np.abs(D[:, 2]) < 0.9)[:, None], np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]))
    A = unit(np.cross(D, ref))
    C = np.cross(D, A)
    ang = 2 * math.pi * np.arange(sides) / sides
    ring_dir = A[:, None, :] * np.cos(ang)[None, :, None] + C[:, None, :] * np.sin(ang)[None, :, None]
    nr = len(prof)
    per = nr * sides + 1
    verts = np.empty((n, per, 3))
    uvs = np.empty((n, per, 2))
    v0, v1 = SPINE_V
    uvs[:, :, 0] = U[:, None]
    for ri, (t, rr) in enumerate(prof):
        t = np.broadcast_to(np.asarray(t, dtype=float), (n,))
        rr = np.broadcast_to(np.asarray(rr, dtype=float), (n,))
        centre = P + D * (t * L)[:, None]
        verts[:, ri * sides:(ri + 1) * sides, :] = centre[:, None, :] + ring_dir * (R0 * rr)[:, None, None]
        uvs[:, ri * sides:(ri + 1) * sides, 1] = (v0 + (v1 - v0) * t)[:, None]
    tip = np.broadcast_to(np.asarray(tip, dtype=float), (n,))
    verts[:, -1, :] = P + D * (tip * L)[:, None]
    uvs[:, -1, 1] = v0 + (v1 - v0) * tip
    tris = []
    k = np.arange(sides)
    k2 = (k + 1) % sides
    for ri in range(nr - 1):
        tris.append(np.stack([ri * sides + k, ri * sides + k2, (ri + 1) * sides + k2], axis=1))
        tris.append(np.stack([ri * sides + k, (ri + 1) * sides + k2, (ri + 1) * sides + k], axis=1))
    top = (nr - 1) * sides
    tris.append(np.stack([top + k, top + k2, np.full(sides, per - 1)], axis=1))
    tris = np.concatenate(tris)
    all_tris = (tris[None, :, :] + (np.arange(n) * per)[:, None, None]).reshape(-1, 3)
    b.add(verts.reshape(-1, 3), uvs.reshape(-1, 2), all_tris, mat)


# ----------------------------------------------------------------------------- layout and pose
def layout_primaries(p, test, rng):
    """Primary spine sockets as (theta, phi, kind): kind 0 = interambulacral, 1 = ambulacral.
    Two staggered columns per interambulacrum, one to three more pairs of shorter outer columns in bigger
    animals, and two columns of thinner spines per ambulacrum."""
    th, ph, kind = [], [], []
    for k in range(5):
        pc = test.phi0 + 2 * math.pi * k / 5
        for side in (-1, 1):
            n = p["n_inter"]
            i = np.arange(n)
            th.append(np.radians(9 + 157 * (i + (0.5 if side > 0 else 0.0)) / n))
            ph.append(np.full(n, pc + side * math.radians(7.0)))
            kind.append(np.zeros(n, dtype=int))
            for oc in range(p["outer_cols"]):
                m = ((2 * n) // 3, n // 2, n // 3)[oc]
                i = np.arange(m)
                lo, span = ((30, 112), (48, 80), (60, 58))[oc]
                th.append(np.radians(lo + span * (i + (0.5 if (side < 0) == (oc != 1) else 0.0)) / m))
                ph.append(np.full(m, pc + side * math.radians((15.5, 23.0, 11.0)[oc])))
                kind.append(np.zeros(m, dtype=int))
        pa = pc + math.pi / 5
        for side in (-1, 1):
            n = p["n_amb"]
            i = np.arange(n)
            th.append(np.radians(8 + 157 * (i + (0.5 if side > 0 else 0.0)) / n))
            ph.append(np.full(n, pa + side * math.radians(5.5)))
            kind.append(np.ones(n, dtype=int))
    th = np.concatenate(th)
    ph = np.concatenate(ph)
    kind = np.concatenate(kind)
    return th + rng.normal(0, 0.014, len(th)), ph + rng.normal(0, 0.014, len(ph)), kind


class Pose:
    """Direction of every spine: between the surface normal and the ray from the body centre, with a smooth
    wandering field, bunches whose tips converge, a lean to one side and per-spine jitter."""

    def __init__(self, p, test, rng, l_max):
        self.p = p
        self.rng = rng
        self.centre = np.array([0.0, 0.0, -0.10 * test.H])
        self.terms = [(rng.normal(0, 1, 3) * 3.2, rng.uniform(0, 6.28), unit(rng.normal(0, 1, 3))) for _ in range(7)]
        nb = p["n_bundles"]
        z = rng.uniform(-0.25, 1.0, nb)
        a = rng.uniform(0, 2 * math.pi, nb)
        s = np.sqrt(1 - z * z)
        self.bdir = np.stack([s * np.cos(a), s * np.sin(a), z], axis=1) if nb else np.zeros((0, 3))
        self.bfocus = self.centre + self.bdir * (test.R + l_max * rng.uniform(*p["bundle_focus"], nb))[:, None]
        self.bstr = p["bundle_strength"] * rng.uniform(0.5, 1.0, nb)
        lean = p["lean"]
        self.lean = lean[0] * np.array([math.cos(lean[1]), math.sin(lean[1]), 0.15]) if lean else None

    def __call__(self, P, N, jitter):
        p = self.p
        radial = unit(P - self.centre)
        d = unit(p["normal_weight"] * N + (1 - p["normal_weight"]) * radial)
        for w, psi, axis in self.terms:
            d = d + axis[None, :] * (p["tuft"] / 2.2) * np.sin(radial @ w + psi)[:, None]
        d[:, 2] += p["lift"] * np.clip(radial[:, 2] + 0.5, 0, 1)
        d = unit(d)
        if len(self.bdir):
            cosang = radial @ self.bdir.T
            near = np.argmax(cosang, axis=1)
            ang = np.arccos(np.clip(cosang[np.arange(len(P)), near], -1, 1))
            wgt = np.clip(1 - ang / p["bundle_radius"], 0, 1)
            wgt = wgt * wgt * (3 - 2 * wgt) * self.bstr[near]
            target = unit(self.bfocus[near] - P)
            d = unit(d + (target - d) * wgt[:, None])
        d = d + self.rng.normal(0, 1, d.shape) * np.asarray(jitter).reshape(-1, 1)
        if self.lean is not None:
            d = d + self.lean
        return unit(d)


def clamp_to_ground(P, D, L, z_ground, rng):
    """Spines cannot go through the rock: swing them up until the tip rests on it."""
    dz_min = (z_ground - P[:, 2]) / L + rng.uniform(0.0, 0.05, len(P))
    fix = (D[:, 2] < dz_min) & (dz_min > -1)
    dz = np.minimum(dz_min, 0.95)
    h = D[:, :2]
    hn = np.linalg.norm(h, axis=1, keepdims=True)
    alt = unit(P[:, :2] + 1e-9)
    h = np.where(hn > 1e-6, h / np.maximum(hn, 1e-12), alt)
    s = np.sqrt(np.clip(1 - dz * dz, 0, 1))
    out = np.concatenate([h * s[:, None], dz[:, None]], axis=1)
    return np.where(fix[:, None], out, D)


def pick_u(p, rng, n, cast=1.0):
    """Atlas column per spine. cast < 1 moves that share of the maroon and teal spines to purple-black: the
    short spines of the core read as black in every photo, the tints are a sheen on the long shafts."""
    names = list(SPINE_CLASSES)
    probs = np.array([p["spine_mix"][k] for k in names])
    moved = (1 - cast) * (probs[names.index("maroon")] + probs[names.index("teal")])
    probs[names.index("maroon")] *= cast
    probs[names.index("teal")] *= cast
    probs[names.index("purple")] += moved
    cls = rng.choice(len(names), size=n, p=probs / probs.sum())
    lo = np.array([SPINE_CLASSES[k][1][0] for k in names])[cls]
    hi = np.array([SPINE_CLASSES[k][1][1] for k in names])[cls]
    return rng.uniform(lo + 0.008, hi - 0.008)


# ----------------------------------------------------------------------------- texture
def make_atlas(p, test, sockets, rng):
    H = W = TEX
    img = np.zeros((H, W, 3))
    half = H // 2
    # --- test (rows half..H-1): skin deep red to purple-black, redder ambulacra, mauve tubercle bosses
    th = (math.pi * (1 - (np.arange(half) + 0.5) / half))[:, None]
    ph = (2 * math.pi * (np.arange(W) + 0.5) / W)[None, :]
    base = np.array(p["test_rgb"]) / 255.0
    dark = np.array(p["test_dark"]) / 255.0
    m = fbm(rng, half, W, 6, 12, 4)
    m = np.clip((m - 0.35) / 0.35, 0, 1)[..., None]
    tex = dark * (1 - m) + base * m
    dphi = (ph - (test.phi0 + math.pi / 5)) % (2 * math.pi / 5)
    dphi = np.minimum(dphi, 2 * math.pi / 5 - dphi)  # angular distance to the nearest ambulacrum centre
    amb = np.clip(1 - dphi / math.radians(11), 0, 1)[..., None] * np.ones((half, 1, 1))
    amb_col = np.clip(base * np.array([1.35, 1.25, 1.1]) + 0.02, 0, 1)
    tex = tex * (1 - 0.6 * amb) + amb_col * 0.6 * amb
    tex *= (0.88 + 0.24 * vnoise(rng, half, W, 64, 128))[..., None]
    boss = np.array([70, 52, 62]) / 255.0
    yy = (np.arange(half) + 0.5)[:, None]
    xx = (np.arange(W) + 0.5)[None, :]
    for s_th, s_ph, kind in zip(*sockets):
        r_ang = 0.050 if kind == 0 else 0.032
        cy = (1 - s_th / math.pi) * half
        cx = ((s_ph % (2 * math.pi)) / (2 * math.pi)) * W
        ry = r_ang / math.pi * half
        rx = r_ang / (2 * math.pi) * W / max(math.sin(s_th), 0.15)
        y0, y1 = int(max(cy - ry - 1, 0)), int(min(cy + ry + 2, half))
        for shift in (-W, 0, W):  # wrap across the seam
            x0, x1 = int(max(cx + shift - rx - 1, 0)), int(min(cx + shift + rx + 2, W))
            if x1 <= x0 or y1 <= y0:
                continue
            dd = ((yy[y0:y1] - cy) / ry) ** 2 + ((xx[:, x0:x1] - cx - shift) / rx) ** 2
            wgt = (np.clip(1 - dd, 0, 1) * 0.40)[..., None]
            tex[y0:y1, x0:x1] = tex[y0:y1, x0:x1] * (1 - wgt) + boss * wgt
    deg = np.degrees(th)
    peri = np.clip((deg - 158) / 6, 0, 1)[..., None] * np.ones((1, W, 1))  # peristome membrane
    tex = tex * (1 - peri) + (np.array([62, 30, 30]) / 255.0) * peri
    teeth = np.clip((deg - 176.5) / 1.5, 0, 1)[..., None] * np.ones((1, W, 1))  # tips of the five teeth
    tex = tex * (1 - teeth) + (np.array([215, 205, 190]) / 255.0) * teeth
    apex = np.clip((7 - deg) / 4, 0, 1)[..., None] * np.ones((1, W, 1))  # periproct
    tex = tex * (1 - apex) + dark * 0.7 * apex
    img[half:, :, :] = tex
    # --- spines (rows 0..half-1): one column per spine, v from socket to tip
    v = (np.arange(half) + 0.5) / H
    tt = np.clip((v - SPINE_V[0]) / (SPINE_V[1] - SPINE_V[0]), 0, 1)[:, None]
    cols = np.zeros((half, W, 3))
    uu = (np.arange(W) + 0.5) / W
    for name, (rgb, (lo, hi)) in SPINE_CLASSES.items():
        cols[:, (uu >= lo) & (uu < hi), :] = np.array(rgb) / 255.0
    cols *= p["spine_gain"]
    cols *= (0.74 + 0.60 * vnoise(rng, 1, W, 1, 128))[..., None]  # each spine a little lighter or darker
    cols += (vnoise(rng, 1, W, 1, 64)[..., None] - 0.5) * np.array([0.018, -0.004, 0.012])
    cols *= (0.92 + 0.16 * (0.5 + 0.5 * np.sin(tt * 2 * math.pi * 60)))[..., None]  # rings of fine thorns
    tipw = np.clip((tt - 0.35) / 0.65, 0, 1)[..., None]
    cols = cols * (1 - tipw * (1 - p["tip_gain"])) + tipw * np.array([p["tip_red"], 0.0, 0.0])
    collar = np.clip(1 - tt / 0.05, 0, 1)[..., None]  # paler muscle collar at the socket, hidden in the fur
    cols = cols * (1 - 0.5 * collar) + (np.array([70, 52, 56]) / 255.0) * 0.5 * collar
    cols *= (0.94 + 0.12 * vnoise(rng, half, W, 32, 64))[..., None]
    img[:half, :, :] = cols
    return np.clip(img, 0, 1)


def atlas_image(name, arr):
    h, w, _ = arr.shape
    im = bpy.data.images.new(name, width=w, height=h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = arr
    im.pixels.foreach_set(rgba.ravel())
    im.pack()
    return im


def make_material(name, image, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


# ----------------------------------------------------------------------------- one individual
def build_geometry(p):
    rng = np.random.default_rng(p["build_seed"])
    test = Test(p)
    td = p["test_diameter"]
    l_max = p["spine_length"] * 1.04  # the longest few spines reach the sampled length after the spread
    r0 = p["spine_base_radius"]
    z_ground = float(test.point(math.radians(158), 0.0)[2]) - 0.065 * td  # stands on its short oral spines
    pose = Pose(p, test, rng, l_max)
    b = Builder()
    build_test(b, test)

    def length_factor(th, ph):
        f = np.interp(th, LEN_THETA, LEN_F)
        f = f * (1 + p["lopsided"][0] * np.cos(ph - p["lopsided"][1]))
        if p["damage"]:
            az, half_w, depth = p["damage"]
            dphi = np.abs((ph - az + math.pi) % (2 * math.pi) - math.pi)
            # full effect from 50 degrees below the apex down to the ambitus, none on the crown: the sector
            # must not cut a notch through the top of the dome
            flank = np.clip((np.degrees(th) - 20) / 30, 0, 1) * (th < math.radians(120))
            cut = depth + (1 - depth) * np.minimum(dphi / half_w, 1.0) ** 2
            f = f * (1 - flank * (1 - cut))
        return f

    # --- primaries
    th, ph, kind = layout_primaries(p, test, rng)
    sockets = (th, ph, kind)
    n = len(th)
    P = test.point(th, ph)
    N = test.normal(th, ph)
    k = 4.4 * p["length_mean"]
    L = l_max * length_factor(th, ph) * (1 - p["length_spread"] * rng.beta(k, 4.4 - k, n))
    R = r0 * rng.uniform(0.9, 1.1, n)
    amb = kind == 1
    L = np.where(amb, L * rng.uniform(p["amb_length"][0], p["amb_length"][1], n), L)
    R = np.where(amb, R * 0.74, R)
    R = R * (0.55 + 0.45 * np.minimum(L / (0.6 * l_max), 1.0))  # short oral spines are thinner
    roll = rng.random(n)
    broken = (roll < p["broken"]) & (th < math.radians(125))
    regrow = ~broken & (roll < p["broken"] + p["regrowing"])
    L = np.where(broken, L * rng.uniform(0.35, 0.78, n), L)
    L = np.where(regrow, L * rng.uniform(0.25, 0.55, n), L)
    R = np.where(regrow, R * 0.7, R)
    D = pose(P, N, p["jitter"])
    D = clamp_to_ground(P, D, L, z_ground, rng)
    U = pick_u(p, rng, n)
    mid_r = np.where(broken, 0.84, p["spine_taper_mid"])
    end_t = np.where(broken, 0.999, 0.90)
    end_r = np.where(broken, 0.74, p["spine_taper_end"])
    base = P - N * 0.001
    for sel, sides in ((~amb, 5), (amb, 4)):
        add_spines(b, base[sel], D[sel], L[sel] + 0.001, R[sel], U[sel], sides,
                   [(0.0, 1.15), (0.5, mid_r[sel]), (end_t[sel], end_r[sel])], 1.0)
    prim_tips = P + D * L[:, None]
    prim_upper = th < math.radians(100)
    # --- middle order: thin needles between the primaries that fill the fringe
    n = p["n_mid"]
    th = np.arccos(rng.uniform(-0.55, 0.97, n))
    ph = rng.uniform(0, 2 * math.pi, n)
    P = test.point(th, ph)
    N = test.normal(th, ph)
    L = l_max * length_factor(th, ph) * rng.uniform(p["mid_length"][0], p["mid_length"][1], n)
    D = pose(P, N, p["jitter"] * 1.1)
    D = clamp_to_ground(P, D, L, z_ground, rng)
    add_spines(b, P - N * 0.0008, D, L, r0 * p["mid_radius"] * rng.uniform(0.85, 1.15, n), pick_u(p, rng, n), 3,
               [(0.0, 1.0), (0.55, 0.82), (0.9, 0.5)], 1.0)
    # --- fur of short secondary spines: the solid black core of the animal
    budget = MAX_TRIS - sum(len(f) for f in b.f)
    n = int(min(p["n_fur"], budget // 3))
    n_crown = n // 12  # extra fur on the crown, where a camera above looks straight down the spines
    th = np.concatenate([np.radians(rng.uniform(1.5, 22, n_crown)), np.arccos(rng.uniform(-0.80, 0.985, n - n_crown))])
    ph = rng.uniform(0, 2 * math.pi, n)
    P = test.point(th, ph)
    N = test.normal(th, ph)
    L = l_max * length_factor(th, ph) * rng.uniform(p["fur_length"][0], p["fur_length"][1], n)
    crown = np.maximum(0.0, 1.0 - th / math.radians(45))  # apical fur leans every way and closes the crown
    D = pose(P, N, p["jitter"] * 2.2 + 0.38 * crown)
    D = clamp_to_ground(P, D, L, z_ground, rng)
    add_spines(b, P - N * 0.0008, D, L, r0 * p["fur_radius"] * rng.uniform(0.85, 1.15, n), pick_u(p, rng, n, 0.3), 3,
               [(0.0, 1.0)], 1.0, mat=0)  # matte like the skin: thorny little spines, no sheen in the core
    fur_tips = (P + D * L[:, None])[th < math.radians(100)]

    verts, uvs, tris, mats = b.arrays()
    lo, hi = verts.min(axis=0), verts.max(axis=0)
    centre = (lo + hi) / 2
    verts = verts - centre  # origin at the bounding-box centre; lowest spine tips sit on z = -height/2
    size = hi - lo
    tc = -centre  # test centre (equator plane, on the axis) in glb coordinates

    def envelope(tips):
        rad = np.linalg.norm(tips[:, :2], axis=1)  # the test axis is the z axis before centring
        return dict(radius=float(np.percentile(rad, 97)), top_z=float(np.percentile(tips[:, 2] - centre[2], 97)))

    info = dict(
        triangles=int(len(tris)),
        size=[float(x) for x in size],
        canopy_diameter=float((size[0] + size[1]) / 2),
        primaries=int(len(prim_tips)), mid_spines=int(p["n_mid"]), fur_spines=n,
        rest=dict(
            comment="glb coordinates, metres, origin at the bbox centre. Cover items (drift kelp, shells) rest "
                    "on or among the spine tips: 'canopy' is the envelope of the long spine tips of the upper "
                    "body, 'core' the envelope of the short fur spines (the solid black part). Each envelope "
                    "is a dome around the vertical axis through test_centre.",
            ground_z=float(-size[2] / 2),
            test_centre=[float(x) for x in tc],
            test_radius=float(test.R), test_top_z=float(tc[2] + 0.56 * test.H),
            canopy=envelope(prim_tips[prim_upper]),
            core=envelope(fur_tips),
        ),
    )
    return verts, uvs, tris, mats, test, sockets, info


def build_individual(p, name):
    verts, uvs, tris, mats, test, sockets, info = build_geometry(p)
    rng = np.random.default_rng(p["build_seed"] + 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], tris.tolist())
    uv_layer = me.uv_layers.new(name="UVMap")
    uv_layer.data.foreach_set("uv", uvs[tris.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("material_index", mats)
    me.polygons.foreach_set("use_smooth", np.ones(len(tris), dtype=bool))
    image = atlas_image(name + "_atlas", make_atlas(p, test, sockets, rng))
    me.materials.append(make_material(name + "_test", image, 0.85))
    me.materials.append(make_material(name + "_spines", image, p["spine_roughness"]))
    me.update()
    me.validate()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj, info


def jsonable(x):
    if isinstance(x, dict):
        return {k: jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), 6)
    if isinstance(x, np.integer):
        return int(x)
    return x


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    outdir, count, seed, start = None, 1, 0, 1
    i = 0
    while i < len(argv):
        if argv[i] == "--count":
            count = int(argv[i + 1]); i += 2
        elif argv[i] == "--seed":
            seed = int(argv[i + 1]); i += 2
        elif argv[i] == "--start":
            start = int(argv[i + 1]); i += 2
        else:
            outdir = argv[i]; i += 1
    outdir = os.path.abspath(outdir or os.getcwd())
    os.makedirs(outdir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for idx in range(start, start + count):
        name = f"{SPECIES}_s{seed:04d}_{idx:03d}"
        p = sample_params(seed, idx)
        obj, info = build_individual(p, name)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        path = os.path.join(outdir, name + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
        with open(os.path.join(outdir, name + ".json"), "w") as fh:
            json.dump(jsonable(dict(name=name, parameters=p, built=info)), fh, indent=1, sort_keys=True)
            fh.write("\n")
        print(f"WROTE {path} tris={info['triangles']} test={p['test_diameter'] * 1000:.0f}mm "
              f"spine={p['spine_length'] * 1000:.0f}mm canopy={info['canopy_diameter'] * 1000:.0f}mm "
              f"morph={p['morph']}")
        me = obj.data
        bpy.data.objects.remove(obj)
        for mat in list(me.materials):
            bpy.data.materials.remove(mat)
        bpy.data.meshes.remove(me)
        for im in list(bpy.data.images):
            bpy.data.images.remove(im)


if __name__ == "__main__":
    main()
