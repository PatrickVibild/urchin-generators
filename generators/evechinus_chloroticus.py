"""Generator of bare New Zealand sea urchins Evechinus chloroticus (kina).

Run:  blender -b --python generators/evechinus_chloroticus.py -- OUTDIR --count N --seed S
Writes OUTDIR/evechinus_chloroticus_sSSSS_NNN.glb (NNN = 001..N) and, next to each, a .json with every
sampled parameter. Individual NNN of seed S is always the same animal, whatever --count is.

Everything is in metres and in true (in-air, white-light) colour: Aegir renders the water itself.
Each glb is one mesh: test (body) + primary, secondary and miliary spines. Nothing is held on top (cover
items are attached later by another tool; the json gives the spine-tip envelope they would rest on).
+Z is up, the mouth is down, the lowest spine tips lie in one plane, the origin is the bounding-box centre.

Where the ranges come from is written in notes/evechinus_chloroticus.md.
"""
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np

SPECIES = "evechinus_chloroticus"
TEST_W, TEST_H = 512, 256
SPINE_W, SPINE_H = 512, 256
# colour variants of a spine in the spine texture, by strip index
NSTRIP = 64
STRIP_AMB = (0, 16)        # long spines of the fringe (ambitus and below): dark foot, pale along most of the length
STRIP_ABO = (16, 32)       # long spines on the upper side: dark foot, olive shaft, whitish end (the pale dashes on the core)
STRIP_SEC = (32, 48)       # short secondaries: shaft colour, white end (the dots)
STRIP_MIL = (48, 56)       # miliaries: short fuzz
STRIP_NEW = (56, 64)       # regrowing spines: pale and thin
MAT_TEST, MAT_SPINE = 0, 1
MAX_TRIS = 120000

# ---------------------------------------------------------------------------------------------------
# Colour morphs, sRGB 0-1 as the animal looks in air. Weights follow the labelled animals in the ten
# Urchinbot photos (see NOTES.md). Each colour is drawn between the two given ends.
#   shaft   lower spine shaft     tip    the paler colour the outer part of a long spine has
#   white   end of the short secondaries
#   ramp    where along a fringe spine the paler colour can start (upper-side spines: see abo_v)
#   tip_p   share of long spines with a pale end       sec_p   share of secondaries with a white end
# ---------------------------------------------------------------------------------------------------
MORPHS = {
    "green": dict(w=0.44, shaft=((0.11, 0.16, 0.08), (0.22, 0.29, 0.14)), tip=((0.42, 0.49, 0.30), (0.68, 0.72, 0.52)),
                  white=((0.90, 0.91, 0.82), (0.97, 0.97, 0.92)), tip_p=(0.85, 1.0), sec_p=(0.85, 1.0),
                  ramp=(0.06, 0.30), test=(0.075, 0.068, 0.075)),
    "khaki": dict(w=0.28, shaft=((0.19, 0.21, 0.10), (0.35, 0.35, 0.18)), tip=((0.52, 0.52, 0.32), (0.80, 0.77, 0.56)),
                  white=((0.92, 0.91, 0.82), (0.97, 0.96, 0.90)), tip_p=(0.88, 1.0), sec_p=(0.85, 1.0),
                  ramp=(0.06, 0.28), test=(0.090, 0.078, 0.075)),
    "dark": dict(w=0.14, shaft=((0.06, 0.08, 0.06), (0.14, 0.17, 0.11)), tip=((0.30, 0.34, 0.25), (0.58, 0.60, 0.46)),
                 white=((0.80, 0.83, 0.76), (0.93, 0.94, 0.87)), tip_p=(0.25, 0.9), sec_p=(0.45, 0.95),
                 ramp=(0.30, 0.65), test=(0.060, 0.054, 0.060)),
    "brown": dict(w=0.14, shaft=((0.13, 0.085, 0.065), (0.26, 0.165, 0.105)), tip=((0.42, 0.32, 0.22), (0.68, 0.55, 0.39)),
                  white=((0.84, 0.81, 0.73), (0.95, 0.92, 0.85)), tip_p=(0.5, 0.95), sec_p=(0.6, 1.0),
                  ramp=(0.25, 0.60), test=(0.080, 0.060, 0.062)),
}


def tnormal(rng, mu, sd, lo, hi):
    while True:
        x = rng.normal(mu, sd)
        if lo <= x <= hi:
            return float(x)


def uni(rng, lo, hi):
    return float(rng.uniform(lo, hi))


def between(rng, pair, k=None):
    a, b = np.array(pair[0]), np.array(pair[1])
    k = rng.random() if k is None else k
    return a + (b - a) * k


def sample_params(rng):
    """One individual. Every value is json-serialisable; lengths in metres or as a fraction of D."""
    p = {}
    # --- size: animals sitting in the open at north-eastern NZ sites, read off Shears & Babcock 2004 fig. 4
    p["site"] = "offshore" if rng.random() < 0.55 else "coastal"
    p["D"] = tnormal(rng, 0.080, 0.011, 0.050, 0.118) if p["site"] == "offshore" else tnormal(rng, 0.064, 0.009, 0.042, 0.095)
    D = p["D"]
    hd = tnormal(rng, 0.54, 0.03, 0.47, 0.62)                  # test height / diameter (Goodwin 2020)
    up = uni(rng, 0.64, 0.70)
    p["hu"], p["hl"] = hd * up, hd * (1.0 - up)
    # --- spines: length and thickness vary between populations with wave exposure (Dix 1970); taken here as
    #     shorter and thicker when exposed (direction assumed). Small animals have relatively longer spines.
    e = float(np.clip(rng.normal(0.0, 1.0), -2.0, 2.0))
    p["exposure"] = e
    while True:
        lp = 0.325 - 0.022 * e + rng.normal(0.0, 0.040) - 0.7 * (D - 0.072)
        if 0.20 <= lp <= 0.43 and lp * D <= 0.033:        # site means reach 30.6 mm, longest spine 36.4 mm (Goodwin 2020)
            break
    p["Lp"] = float(lp)                                        # longest primaries / D
    p["thick"] = float(np.clip(0.0195 + 0.0014 * e + rng.normal(0.0, 0.0017), 0.0150, 0.0245))  # base diam / D (Goodwin 2020: 0.020)
    p["tip_ratio"] = uni(rng, 0.36, 0.52)                      # blunt end width / base width, long spines
    p["sec_blunt"] = uni(rng, 0.60, 0.85)                      # same for the short white-ended secondaries
    p["apex_len"] = uni(rng, 0.60, 0.85)                       # spine length at the apex / at the ambitus
    p["apex_pow"] = uni(rng, 1.6, 3.0)                         # how late on the way down the spines reach full length
    p["sec_len"] = (uni(rng, 0.40, 0.52), uni(rng, 0.70, 0.85))  # long secondaries / primary length
    p["long_share"] = (uni(rng, 0.15, 0.40), uni(rng, 0.40, 0.75))   # share of secondaries that are long: upper side, fringe
    p["short_len"] = (uni(rng, 0.38, 0.50), uni(rng, 0.70, 0.88))  # short white-ended secondaries / primary length
    p["density"] = uni(rng, 0.92, 1.22)
    p["n_ia"] = int(round((11.0 + 150.0 * D) * p["density"]))  # plates (primaries) per interambulacral column
    p["n_amb"] = int(round(1.25 * p["n_ia"]))                  # per ambulacral column
    p["sec_density"] = uni(rng, 1.10, 1.70)                    # secondaries per row / primaries per row
    p["mil_per_cm2"] = uni(rng, 16.0, 28.0)
    p["jitter"] = uni(rng, 2.5, 6.0)                          # degrees off the surface normal
    p["sec_jitter"] = uni(rng, 1.1, 1.7)                       # the short secondaries splay that many times more
    p["apex_splay"] = uni(rng, 0.5, 1.5)                       # extra splay of the spines around the apex
    p["row_scatter"] = uni(rng, 2.2, 3.4)                      # degrees of azimuth a spine sits off its meridional row
    p["abo_white"] = uni(rng, 0.65, 1.00)                      # how far the pale ends on the upper side go to white
    # --- posture: spines lean together in tufts, the whole coat sways a little, lengths lobe around the body
    p["bunches"] = [dict(az=uni(rng, 0, 360), pos=uni(rng, 0.1, 1.25), radius=uni(rng, 14, 30),
                         lean=uni(rng, 4, 14) * (1.0 if rng.random() < 0.7 else -0.6))
                    for _ in range(int(rng.integers(1, 7)))]
    # small tufts: neighbouring spines converge on a point, as wet fringes do in the photos
    nt = 0 if rng.random() < 0.30 else int(rng.integers(6, 30))
    p["tufts"] = [dict(az=uni(rng, 0, 360), pos=uni(rng, 0.55, 1.25), radius=uni(rng, 5, 11), lean=uni(rng, 5, 15))
                  for _ in range(nt)]
    p["sway"] = (uni(rng, 0, 6), uni(rng, 0, 360))             # degrees, azimuth
    p["lobes"] = [(uni(rng, 0, 0.05), uni(rng, 0, 360)) for _ in range(3)]
    # --- damage
    r = rng.random()
    p["broken"] = uni(rng, 0.0, 0.04) if r < 0.70 else uni(rng, 0.04, 0.10) if r < 0.95 else uni(rng, 0.10, 0.18)
    p["regrow"] = uni(rng, 0.0, 0.05) if rng.random() < 0.85 else uni(rng, 0.05, 0.12)
    p["worn"] = (uni(rng, 0, 360), uni(rng, 30, 70), uni(rng, 0.5, 0.8)) if rng.random() < 0.2 else None
    # --- asymmetry of the whole animal
    q = uni(rng, 0.94, 1.0)
    p["squash"] = (q, 1.0) if rng.random() < 0.5 else (1.0, q)
    p["shear"] = (float(np.clip(rng.normal(0, 0.015), -0.035, 0.035)), float(np.clip(rng.normal(0, 0.015), -0.035, 0.035)))
    p["yaw"] = uni(rng, 0, 360)
    # --- colour
    names = list(MORPHS)
    w = np.array([MORPHS[n]["w"] for n in names])
    p["morph"] = names[int(rng.choice(len(names), p=w / w.sum()))]
    m = MORPHS[p["morph"]]
    c = between(rng, m["shaft"]) * rng.uniform(0.92, 1.08) + rng.normal(0.0, 0.010, 3)
    p["shaft"] = (np.clip(c * 0.84, 0, 1).tolist(), np.clip(c * 1.16, 0, 1).tolist())
    p["tip"] = np.clip(between(rng, m["tip"]) + rng.normal(0.0, 0.012, 3), 0, 1).tolist()
    p["white"] = np.clip(between(rng, m["white"]), 0, 1).tolist()
    p["tip_p"], p["sec_p"] = uni(rng, *m["tip_p"]), uni(rng, *m["sec_p"])
    t0 = uni(rng, m["ramp"][0], m["ramp"][1] - 0.08)
    p["tip_v"] = (t0, t0 + uni(rng, 0.08, 0.16))               # where on a long spine the paler colour starts
    p["tip_ramp"] = uni(rng, 0.15, 0.35)                       # and over what share of the length it comes in
    a0 = uni(rng, 0.15, 0.40)
    p["abo_v"] = (a0, a0 + uni(rng, 0.08, 0.16))               # the same for the long spines on the upper side
    p["fringe_q"] = (uni(rng, 0.80, 0.98), uni(rng, 0.06, 0.16))   # radius / R where upper-side spines turn into fringe spines, and over what width
    p["end_white"] = uni(rng, 0.10, 0.50)                      # how far the last fifth of a long spine goes to white
    p["white_v"] = uni(rng, 0.32, 0.55)                        # where on a secondary the white end starts
    p["foot"] = (np.array([0.17, 0.09, 0.10]) * rng.uniform(0.8, 1.2)).tolist()   # purplish-brown spine base
    p["test"] = np.clip(np.array(m["test"]) * rng.uniform(0.85, 1.2) + rng.normal(0.0, 0.006, 3), 0.02, 1).tolist()
    p["spine_rough"] = uni(rng, 0.38, 0.55)
    return p


# ---------------------------------------------------------------------------------------------------
# Test profile: a superellipse above and below the ambitus, sampled by arc length from apex to mouth
# ---------------------------------------------------------------------------------------------------
class Profile:
    def __init__(self, D, hu, hl, nu=2.15, nl=2.9, n=6000):
        self.D, self.R = D, D / 2.0
        th = np.linspace(0.0, math.pi, n)
        s, c = np.sin(th), np.cos(th)
        up = c >= 0
        rho = np.where(up, self.R * s ** (2 / nu), self.R * s ** (2 / nl))
        z = np.where(up, hu * D * np.abs(c) ** (2 / nu), -hl * D * np.abs(c) ** (2 / nl))
        self.per_r = 0.17 * D                      # peristome (mouth membrane) radius
        low = (~up) & (rho < self.per_r)
        z = z + np.where(low, 0.035 * D * (1 - np.clip(rho / self.per_r, 0, 1) ** 2) ** 2, 0.0)
        ds = np.hypot(np.diff(rho), np.diff(z))
        self.S = np.concatenate([[0.0], np.cumsum(ds)])
        self.rho, self.z = rho, z
        self.total = float(self.S[-1])
        self.zmin = float(z.min())
        self.s_amb = float(self.S[int(np.argmax(rho))])
        self.s_apex = float(self.S[np.argmax(rho > 0.075 * D)])     # edge of the apical disc
        idx = np.where((~up) & (rho < self.per_r * 1.08))[0]
        self.s_per = float(self.S[idx[0]])                          # edge of the peristome
        self.area = np.cumsum(np.maximum(rho[:-1], 1e-6) * np.diff(self.S)) * 2 * math.pi

    def at(self, s):
        """rho, z and outward normal (nr, nz) at arc lengths s from the apex (arrays)."""
        s = np.clip(np.asarray(s, dtype=float), 0.0, self.total)
        e = self.total * 1e-3
        a, b = np.maximum(s - e, 0.0), np.minimum(s + e, self.total)
        tr = np.interp(b, self.S, self.rho) - np.interp(a, self.S, self.rho)
        tz = np.interp(b, self.S, self.z) - np.interp(a, self.S, self.z)
        ln = np.hypot(tr, tz)
        ln = np.where(ln == 0, 1.0, ln)
        return np.interp(s, self.S, self.rho), np.interp(s, self.S, self.z), -tz / ln, tr / ln

    def frame(self, s, phi):
        """points and outward normals at (s, phi), as (N, 3) arrays."""
        rho, z, nr, nz = self.at(s)
        cp, sp = np.cos(phi), np.sin(phi)
        return np.stack([rho * cp, rho * sp, z], 1), np.stack([nr * cp, nr * sp, nz], 1)


def test_mesh(P, nphi=48, ns=34):
    """Body of revolution; u = azimuth, v = 1 at the apex to 0 at the mouth (by arc length)."""
    s = P.total * np.arange(ns + 1) / ns
    rho, z, _, _ = P.at(s)
    rho[0] = rho[-1] = 0.0
    phi = 2 * math.pi * np.arange(nphi + 1) / nphi
    v = np.stack([np.outer(rho, np.cos(phi)), np.outer(rho, np.sin(phi)), np.repeat(z[:, None], nphi + 1, 1)], -1).reshape(-1, 3)
    uv = np.stack([np.tile(phi / (2 * math.pi), ns + 1), np.repeat(1.0 - np.arange(ns + 1) / ns, nphi + 1)], 1)
    w = nphi + 1
    tris = []
    for i in range(ns):
        for j in range(nphi):
            a, b, c, d = i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j
            if i > 0:
                tris.append((a, d, b))
            if i < ns - 1:
                tris.append((b, d, c))
    return v, uv, np.array(tris, dtype=np.int64)


# ---------------------------------------------------------------------------------------------------
# Spines
# ---------------------------------------------------------------------------------------------------
# kind: (sides, ring positions along the spine); the end vertex is added on top
KINDS = {
    0: (5, (0.0, 0.12, 0.96)),      # primary: 25 triangles
    1: (4, (0.0, 0.96)),            # long secondary: 12
    2: (3, (0.0, 0.92)),            # short secondary and regrowing spine: 9
    3: (3, (0.0,)),                 # miliary: 3
}


def spine_mesh(base, d, L, r0, strip, cut, roll, kind, tip_ratio):
    """Tapered blunt spines from `base` along unit vectors `d`. cut < 1 snaps a spine off there (flat end)."""
    sides, ring_t = KINDS[kind]
    N, K = len(L), len(ring_t)
    ref = np.where(np.abs(d[:, 2:3]) < 0.9, np.array([[0.0, 0.0, 1.0]]), np.array([[1.0, 0.0, 0.0]]))
    e1 = np.cross(d, ref)
    e1 /= np.linalg.norm(e1, axis=1)[:, None]
    e2 = np.cross(d, e1)
    intact = cut >= 1.0
    t_last = np.where(intact, ring_t[-1], cut) if ring_t[-1] > 0 else np.zeros(N)
    t_end = np.where(intact, 1.0, cut)
    nv = K * sides + 1
    v = np.empty((N, nv, 3))
    uv = np.empty((N, nv, 2))
    for k, tk in enumerate(ring_t):
        t = t_last * (tk / ring_t[-1]) if ring_t[-1] > 0 else np.zeros(N)
        rf = np.interp(t, [0.0, 0.12, 0.96, 1.0], [1.0, 0.72, tip_ratio, tip_ratio])
        for j in range(sides):
            a = roll + 2 * math.pi * j / sides
            v[:, k * sides + j] = base + d * (L * t)[:, None] + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * (r0 * rf)[:, None]
            uv[:, k * sides + j, 0] = (strip + 0.2 + 0.6 * j / sides) / NSTRIP
            uv[:, k * sides + j, 1] = 0.01 + 0.98 * t
    v[:, -1] = base + d * (L * t_end)[:, None]
    uv[:, -1, 0] = (strip + 0.5) / NSTRIP
    uv[:, -1, 1] = 0.01 + 0.98 * t_end
    f = []
    for k in range(K - 1):
        for j in range(sides):
            a, b = k * sides + j, k * sides + (j + 1) % sides
            f += [(a, b, b + sides), (a, b + sides, a + sides)]
    o = (K - 1) * sides
    for j in range(sides):
        f.append((o + j, o + (j + 1) % sides, K * sides))
    tris = (np.arange(N)[:, None, None] * nv + np.array(f)[None]).reshape(-1, 3)
    return v.reshape(-1, 3), uv.reshape(-1, 2), tris, v[:, -1].copy()


def length_factor(P, s, apex_len, apex_pow):
    """Spine length along the meridian: full at the ambitus, shorter at the apex, short under the body."""
    q = P.at(s)[0] / P.R
    return np.where(s <= P.s_amb, apex_len + (1.0 - apex_len) * q ** apex_pow, 0.30 + 0.70 * q ** 3.0)


def place_spines(P, prm, rng):
    """Where every spine sits: arrays of arc position, azimuth, kind and relative length / radius."""
    D = prm["D"]
    span = P.s_per - P.s_apex
    S, PHI, KIND, LREL, RREL = [], [], [], [], []

    def row(off_deg, n, stagger, phi_sd, kind_fn, s0=1.0, thin=False):
        for k in range(5):
            i = np.arange(n)
            s = P.s_apex * s0 + (i + stagger + rng.uniform(0.10, 0.60, n)) * span / n
            keep = s < P.s_per
            if thin:                                   # rows crowd together near the apex and the mouth
                keep &= rng.random(n) < np.minimum(1.0, P.at(s)[0] / (0.05 * D))
            s = s[keep]
            m = len(s)
            kind, lrel, rrel = kind_fn(m, s)
            S.append(s)
            PHI.append(np.radians(k * 72.0 + off_deg + rng.normal(0.0, phi_sd, m)))
            KIND.append(kind)
            LREL.append(lrel)
            RREL.append(rrel)

    def primary(m, s):
        return np.zeros(m, int), rng.uniform(0.86, 1.08, m), np.full(m, 1.0)

    def amb_primary(m, s):                                # ambulacral primaries are a little smaller
        return np.zeros(m, int), rng.uniform(0.74, 1.0, m), np.full(m, 0.9)

    lo, hi = prm["sec_len"]
    rs = prm["row_scatter"]

    slo, shi = prm["short_len"]

    def long_p(s):                                     # long secondaries crowd the ambitus: they fill the fringe
        q = P.at(s)[0] / P.R
        a = np.where(s > P.s_amb, 1.0, np.clip((q - 0.78) / 0.17, 0.0, 1.0))
        return prm["long_share"][0] + (prm["long_share"][1] - prm["long_share"][0]) * a

    def ia_secondary(m, s):                            # the rest are short and white-ended: the dots all over a kina
        long = rng.random(m) < long_p(s)
        return (np.where(long, 1, 2), np.where(long, rng.uniform(lo, hi, m), rng.uniform(slo, shi, m)),
                np.where(long, 0.55, 0.66))

    def amb_secondary(m, s):
        long = rng.random(m) < 0.4 * long_p(s)
        return (np.where(long, 1, 2), np.where(long, rng.uniform(lo, 0.5 * (lo + hi), m), rng.uniform(slo, shi, m)),
                np.where(long, 0.55, 0.64))

    # one 72 degree sector: ambulacrum centred on 0, interambulacrum centred on 36
    for i, off in enumerate((-6.5, 6.5)):
        row(off, prm["n_amb"], 0.5 * (i % 2), 0.85 * rs, amb_primary)
    for i, off in enumerate((24.0, 48.0)):
        row(off, prm["n_ia"], 0.5 * (i % 2), rs, primary)
    for i, off in enumerate((14.0, 18.5, 28.5, 33.0, 39.0, 43.5, 53.5, 58.0)):
        row(off, int(round(prm["n_ia"] * prm["sec_density"])), 0.5 * (i % 2), 1.25 * rs, ia_secondary, s0=0.8, thin=True)
    for i, off in enumerate((0.0, -11.0, 11.0)):
        row(off, int(round(prm["n_amb"] * prm["sec_density"])), 0.5 * (i % 2), 1.0 * rs, amb_secondary, s0=0.8, thin=True)
    # apical disc: small spines on the genital and anal plates, so the top is not bare
    n = int(rng.integers(45, 76))
    S.append(P.s_apex * 1.25 * np.sqrt(rng.uniform(0.004, 1.0, n)))
    PHI.append(rng.uniform(0, 2 * math.pi, n))
    KIND.append(np.full(n, 2))
    LREL.append(rng.uniform(0.50, 0.90, n))
    RREL.append(np.full(n, 0.70))
    # miliary spines: short fuzz everywhere, uniform over the surface
    area_cm2 = float(np.interp(P.s_per, P.S[1:], P.area)) * 1e4
    n = int(round(prm["mil_per_cm2"] * area_cm2))
    s = np.interp(rng.uniform(0, np.interp(P.s_per, P.S[1:], P.area), n), P.area, P.S[1:])
    S.append(s)
    PHI.append(rng.uniform(0, 2 * math.pi, n))
    KIND.append(np.full(n, 3))
    LREL.append(rng.uniform(0.14, 0.30, n))
    RREL.append(np.full(n, 0.50))
    return tuple(np.concatenate(a) for a in (S, PHI, KIND, LREL, RREL))


def build_spines(P, prm, rng):
    D = prm["D"]
    s, phi, kind, lrel, rrel = place_spines(P, prm, rng)
    n = len(s)
    pos, nrm = P.frame(s, phi)
    g = length_factor(P, s, prm["apex_len"], prm["apex_pow"])
    L = prm["Lp"] * D * g * lrel
    r0 = 0.5 * prm["thick"] * D * rrel * np.where(kind == 3, 1.0, g ** 0.35)
    for k, (amp, ph) in enumerate(prm["lobes"], 1):                # lengths lobe a little around the body
        L *= 1.0 + amp * np.cos(k * phi - math.radians(ph))
    cut = np.ones(n)
    big = kind < 3
    if prm["worn"] is not None:                                    # one flank worn short and partly snapped
        az, half, fac = prm["worn"]
        dphi = (np.degrees(phi) - az + 180.0) % 360.0 - 180.0
        w = np.clip(1.0 - np.abs(dphi) / half, 0.0, 1.0)
        L *= 1.0 - (1.0 - fac) * w
        snap = big & (rng.random(n) < 0.35 * w)
        cut[snap] = rng.uniform(0.3, 0.7, int(snap.sum()))
    snap = big & (cut == 1.0) & (rng.random(n) < prm["broken"])
    cut[snap] = rng.uniform(0.35, 0.8, int(snap.sum()))
    # regrowing spines: short, thin and pale, where a primary or long secondary was lost
    new = (kind < 2) & (cut == 1.0) & (rng.random(n) < prm["regrow"])
    L[new] *= rng.uniform(0.2, 0.55, int(new.sum()))
    r0[new] *= 0.6
    kind = np.where(new, 2, kind)
    # direction: the surface normal, a random wobble, tufts leaning together and a slight overall sway
    splay = 1.0 + prm["apex_splay"] * np.where(s < P.s_amb, (1.0 - P.at(s)[0] / P.R) ** 2, 0.0)
    wob = math.tan(math.radians(prm["jitter"])) * 0.6 * splay * np.where(kind == 3, 1.6, np.where(kind == 0, 1.0, np.where(kind == 1, 1.3, prm["sec_jitter"])))
    wob = np.maximum(wob, np.where(s < P.s_apex * 1.3, math.tan(math.radians(11.0)), 0.0))   # the small spines of the apical disc stand every way
    d = nrm + rng.normal(0.0, 1.0, (n, 3)) * wob[:, None]
    u = pos / np.linalg.norm(pos, axis=1)[:, None]
    for b in prm["bunches"]:
        pc, _ = P.frame(np.array([P.s_amb * b["pos"]]), np.array([math.radians(b["az"])]))
        uc = pc[0] / np.linalg.norm(pc[0])
        ang = np.degrees(np.arccos(np.clip(u @ uc, -1, 1)))
        w = np.exp(-(ang / b["radius"]) ** 2)
        t = uc[None, :] - (nrm @ uc)[:, None] * nrm
        t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
        d += t * (math.tan(math.radians(abs(b["lean"]))) * math.copysign(1.0, b["lean"]) * w)[:, None]
    for b in prm["tufts"]:                                        # spines around a point lean in over it
        pc, _ = P.frame(np.array([P.s_amb * b["pos"]]), np.array([math.radians(b["az"])]))
        uc = pc[0] / np.linalg.norm(pc[0])
        x = np.degrees(np.arccos(np.clip(u @ uc, -1, 1))) / b["radius"]
        w = np.where(big, x * np.exp(0.5 * (1.0 - x * x)), 0.0)
        t = uc[None, :] - (nrm @ uc)[:, None] * nrm
        t /= np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]
        d += t * (math.tan(math.radians(b["lean"])) * w)[:, None]
    sw, az = prm["sway"]
    d += np.array([math.cos(math.radians(az)), math.sin(math.radians(az)), 0.0]) * math.tan(math.radians(sw))
    d /= np.linalg.norm(d, axis=1)[:, None]
    # spines that would reach below the resting plane are turned so that their tips lie on it
    zf = P.zmin - 0.03 * D
    reach = L * cut
    low = pos[:, 2] + d[:, 2] * reach < zf
    dz = np.maximum((zf - pos[:, 2]) / reach, -1.0)
    h = d[:, :2].copy()
    hn = np.linalg.norm(h, axis=1)
    flat = hn < 1e-4
    h[flat] = pos[flat, :2]
    hn = np.maximum(np.linalg.norm(h, axis=1), 1e-9)
    h = h / hn[:, None] * np.sqrt(np.maximum(1.0 - dz * dz, 0.0))[:, None]
    d[low] = np.concatenate([h, dz[:, None]], 1)[low]
    # colour strip per spine
    q = P.at(s)[0] / P.R                                           # upper-side long spines show only a pale end;
    fq, fw = prm["fringe_q"]                                       # towards the ambitus they turn into fringe spines
    fringe = (s > P.s_amb) | (rng.random(n) < np.clip(0.5 + (q - fq) / (2.0 * fw), 0.0, 1.0))
    strip = np.where(kind <= 1, np.where(fringe, rng.integers(*STRIP_AMB, n), rng.integers(*STRIP_ABO, n)),
                     np.where(kind == 3, rng.integers(*STRIP_MIL, n), rng.integers(*STRIP_SEC, n)))
    strip = np.where(new, rng.integers(*STRIP_NEW, n), strip)
    roll = rng.uniform(0, 2 * math.pi, n)
    base = pos - nrm * (0.004 * D)
    parts, tips = [], []
    for k in KINDS:
        m = kind == k
        if not m.any():
            continue
        v, uv, tris, tip = spine_mesh(base[m], d[m], L[m], r0[m], strip[m], cut[m], roll[m], k, prm["tip_ratio"] if k < 2 else prm["sec_blunt"])
        parts.append((v, uv, tris))
        if k < 2:
            tips.append(tip[cut[m] == 1.0])
    prim = kind == 0
    counts = dict(primary=int(prim.sum()), long_secondary=int((kind == 1).sum()), short_secondary=int(((kind == 2) & ~new).sum()),
                  miliary=int((kind == 3).sum()), regrowing=int(new.sum()), snapped=int((cut < 1.0).sum()))
    return parts, np.concatenate(tips), (s[prim], phi[prim]), counts, zf


# ---------------------------------------------------------------------------------------------------
# Textures (generated here, packed into the glb)
# ---------------------------------------------------------------------------------------------------
def smooth_noise(rng, h, w, cell):
    """Value noise in 0-1, tiling in x."""
    gh, gw = max(h // cell, 2), max(w // cell, 2)
    g = rng.random((gh + 1, gw))
    g = np.concatenate([g, g[:, :1]], axis=1)
    y = np.linspace(0, gh, h, endpoint=False)
    x = np.linspace(0, gw, w, endpoint=False)
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[y0][:, x0], g[y0][:, x0 + 1]
    c, d = g[y0 + 1][:, x0], g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(rng, h, w, cell=32):
    out, amp, tot = np.zeros((h, w)), 1.0, 0.0
    while cell >= 4:
        out += amp * smooth_noise(rng, h, w, cell)
        tot += amp
        amp *= 0.5
        cell //= 2
    return out / tot


def test_texture(P, prm, rng, bases):
    """Equirect map of the test skin: purple-black, faint pore bands, a dull red ring at each primary."""
    H, W = TEST_H, TEST_W
    base = np.array(prm["test"])
    n1, n2 = fbm(rng, H, W, 32), fbm(rng, H, W, 8)
    img = base[None, None, :] * (0.75 + 0.5 * n1[..., None]) * (0.9 + 0.2 * n2[..., None])
    s = (1.0 - (np.arange(H) + 0.5) / H) * P.total
    phi = (np.arange(W) + 0.5) / W * 360.0
    band = np.zeros(W)
    for k in range(5):
        for off in (-11.5, 11.5):
            d = (phi - (k * 72.0 + off) + 180.0) % 360.0 - 180.0
            band += np.exp(-(d / 2.2) ** 2)
    on = ((s > P.s_apex) & (s < P.s_per)).astype(float)[:, None] * band[None, :] * 0.3
    img = img * (1 - on[..., None]) + np.array([0.20, 0.14, 0.13])[None, None, :] * on[..., None]
    ring = np.array([0.40, 0.17, 0.09])
    rho = P.at(bases[0])[0] / P.R
    for sb, phib, q in zip(bases[0], bases[1], rho):
        y = int((1.0 - sb / P.total) * H)
        x = int((phib % (2 * math.pi)) / (2 * math.pi) * W)
        rx = int(np.clip(1.6 / max(q, 0.2), 1, 6))
        if 1 <= y < H - 1:
            img[y - 1:y + 2, [(x + i) % W for i in range(-rx, rx + 1)]] = ring * rng.uniform(0.8, 1.1)
    ap = s < P.s_apex
    img[ap] = img[ap] * 0.75 + np.array([0.10, 0.08, 0.06]) * 0.25
    img[s < P.s_apex * 0.35] = np.array([0.20, 0.17, 0.13])                  # anal plates
    pm = s > P.s_per
    img[pm] = np.array([0.30, 0.15, 0.12])[None, :] * (0.8 + 0.4 * n2[pm][..., None])   # mouth membrane
    img[s > P.total - 0.022 * P.D] = np.array([0.88, 0.86, 0.80])            # teeth
    return np.clip(img, 0, 1)


def spine_texture(prm, rng):
    """NSTRIP vertical strips; v runs from the spine base (0) to the tip (1)."""
    H, W = SPINE_H, SPINE_W
    img = np.zeros((H, W, 3))
    v = (np.arange(H) + 0.5) / H
    c0, c1 = np.array(prm["shaft"][0]), np.array(prm["shaft"][1])
    foot, tip, white = np.array(prm["foot"]), np.array(prm["tip"]), np.array(prm["white"])
    sw = W // NSTRIP
    for k in range(NSTRIP):
        shaft = (c0 + (c1 - c0) * rng.random()) * rng.uniform(0.92, 1.08)
        b = np.clip(v / 0.35, 0, 1)[:, None]
        col = (0.45 * shaft + 0.55 * foot)[None, :] * (1 - b) + shaft[None, :] * b
        col = col * (1.0 + 0.06 * np.sin(v * rng.uniform(20, 40) + rng.uniform(0, 6)))[:, None]   # faint banding
        if k < STRIP_ABO[1]:
            lo, hi = STRIP_AMB if k < STRIP_AMB[1] else STRIP_ABO
            pale = (k - lo) < round(prm["tip_p"] * (hi - lo))
            end, v0, power = tip * rng.uniform(0.90, 1.06), rng.uniform(*(prm["tip_v"] if k < STRIP_AMB[1] else prm["abo_v"])), 1.0
            if k >= STRIP_AMB[1]:
                end = end + (white - end) * prm["abo_white"] * rng.uniform(0.7, 1.0)
            v1 = v0 + prm["tip_ramp"] * (1.0 if k < STRIP_AMB[1] else 0.6)
        elif STRIP_SEC[0] <= k < STRIP_SEC[1]:
            pale = (k - STRIP_SEC[0]) < round(prm["sec_p"] * (STRIP_SEC[1] - STRIP_SEC[0]))
            end, v0, power = white * rng.uniform(0.95, 1.03), prm["white_v"] + rng.uniform(-0.08, 0.08), 0.6
            v1 = 0.93
        elif STRIP_MIL[0] <= k < STRIP_MIL[1]:
            pale = (k - STRIP_MIL[0]) < round(prm["sec_p"] * (STRIP_MIL[1] - STRIP_MIL[0]))
            end, v0, power = white * rng.uniform(0.9, 1.0), rng.uniform(0.2, 0.45), 0.7
            v1 = 0.93
        else:                                                    # regrowing: pale all the way
            pale = True
            col = 0.5 * col + 0.5 * (0.6 * tip + 0.4 * shaft)[None, :]
            end, v0, power, v1 = white * rng.uniform(0.9, 1.0), rng.uniform(0.2, 0.4), 0.8, 0.93
        if pale:
            m = np.clip((v - v0) / max(v1 - v0, 0.05), 0, 1)[:, None]
            m = (m * m * (3 - 2 * m)) ** power
        else:                                                    # no pale end: only a little lighter
            m = np.clip((v - 0.5) / 0.5, 0, 1)[:, None] * 0.3
        col = col * (1 - m) + end[None, :] * m
        if pale and k < STRIP_ABO[1]:                           # the very end of a long spine is whiter still
            w = (np.clip((v - 0.78) / 0.2, 0, 1) * prm["end_white"] * rng.uniform(0.6, 1.0))[:, None]
            col = col * (1 - w) + white[None, :] * w
        img[:, k * sw:(k + 1) * sw] = col[:, None, :]
    return np.clip(img, 0, 1)


def to_image(name, arr):
    h, w, _ = arr.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = "sRGB"
    px = np.ones((h, w, 4), dtype=np.float32)
    px[..., :3] = arr          # row 0 is v = 0; byte sRGB images keep the encoded values we give them
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def material(name, image, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = 0.0
    m.use_backface_culling = False
    return m


# ---------------------------------------------------------------------------------------------------
def build(seed, idx, outdir):
    rng = np.random.default_rng([seed, idx])
    name = "%s_s%04d_%03d" % (SPECIES, seed, idx)
    prm = sample_params(rng)
    P = Profile(prm["D"], prm["hu"], prm["hl"])
    tv, tuv, ttris = test_mesh(P)
    parts, tips, bases, counts, zf = build_spines(P, prm, rng)

    vs, uvs, fs, mats, o = [tv], [tuv], [ttris], [np.zeros(len(ttris), int)], len(tv)
    for v, uv, tris in parts:
        vs.append(v)
        uvs.append(uv)
        fs.append(tris + o)
        mats.append(np.ones(len(tris), int))
        o += len(v)
    v, uv, tris, mat = np.concatenate(vs), np.concatenate(uvs), np.concatenate(fs), np.concatenate(mats)
    assert len(tris) <= MAX_TRIS, len(tris)

    def pose(a):                                         # yaw, squash and lean of the whole animal
        a = a.copy()
        c, s_ = math.cos(math.radians(prm["yaw"])), math.sin(math.radians(prm["yaw"]))
        x, y = a[:, 0] * c - a[:, 1] * s_, a[:, 0] * s_ + a[:, 1] * c
        a[:, 0] = x * prm["squash"][0] + (a[:, 2] - zf) * prm["shear"][0]
        a[:, 1] = y * prm["squash"][1] + (a[:, 2] - zf) * prm["shear"][1]
        return a

    v, tips, centre = pose(v), pose(tips), pose(np.zeros((1, 3)))[0]
    mid = (v.min(axis=0) + v.max(axis=0)) / 2.0          # origin = bounding-box centre
    v, tips, centre = v - mid, tips - mid, centre - mid

    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], tris.tolist())
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", uv[tris.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("material_index", mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(tris), dtype=bool))
    images = [to_image(name + "_test", test_texture(P, prm, rng, bases)), to_image(name + "_spines", spine_texture(prm, rng))]
    materials = [material(name + "_test", images[0], 0.85), material(name + "_spines", images[1], prm["spine_rough"])]
    for m in materials:
        me.materials.append(m)
    me.update()
    me.validate()

    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    path = os.path.join(outdir, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)

    # where cover items (shell, kelp, pebbles) would rest: the envelope of the long spine tips over the test
    rel = tips - centre
    dist = np.linalg.norm(rel, axis=1)
    polar = np.degrees(np.arccos(np.clip(rel[:, 2] / dist, -1, 1)))
    env = []
    for a in range(0, 100, 10):
        m = np.abs(polar - a) <= (12.0 if a == 0 else 6.0)
        if m.sum() >= 3:
            env.append((a, round(float(np.percentile(dist[m], 85)), 5)))
    size = v.max(axis=0) - v.min(axis=0)
    info = dict(
        name=name, species=SPECIES, seed=seed, index=idx,
        test_diameter_m=round(prm["D"], 5), test_height_m=round((prm["hu"] + prm["hl"]) * prm["D"], 5),
        longest_primary_m=round(prm["Lp"] * prm["D"], 5), primary_base_diameter_m=round(prm["thick"] * prm["D"], 6),
        size_m=[round(float(x), 5) for x in size], triangles=int(len(tris)), vertices=int(len(v)), spines=counts,
        cover_seat=dict(
            note="glb frame, metres. Items held on top rest on the long spine tips: tip_envelope lists "
                 "[angle from +Z in degrees, distance from test_centre]; 0 is straight above, 90 the ambitus.",
            test_centre=[round(float(x), 5) for x in centre], tip_envelope=env,
            top_tip_z=round(float(tips[:, 2].max()), 5), ambitus_tip_radius=round(float(np.percentile(np.hypot(rel[:, 0], rel[:, 1]), 97)), 5),
            rest_plane_z=round(float(v[:, 2].min()), 5)),
        params=prm)
    with open(os.path.join(outdir, name + ".json"), "w") as fh:
        json.dump(info, fh, indent=1)
    print("BUILT %s morph=%s D=%.3f Lp=%.2f tris=%d size_m=%.3f x %.3f x %.3f kB=%d" % (
        name, prm["morph"], prm["D"], prm["Lp"], len(tris), size[0], size[1], size[2], os.path.getsize(path) // 1024))
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    for m in materials:
        bpy.data.materials.remove(m)
    for im in images:
        bpy.data.images.remove(im)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="blender -b --python gen_%s.py --" % SPECIES)
    ap.add_argument("outdir")
    ap.add_argument("--count", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(argv)
    outdir = os.path.abspath(a.outdir)
    os.makedirs(outdir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for idx in range(1, a.count + 1):
        build(a.seed, idx, outdir)


if __name__ == "__main__":
    main()
