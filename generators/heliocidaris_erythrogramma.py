"""Generator of bare purple urchins (Heliocidaris erythrogramma) as glb assets.

Run:  blender -b --python generators/heliocidaris_erythrogramma.py -- OUTDIR --count N --seed S

Writes OUTDIR/heliocidaris_erythrogramma_sSSSS_NNN.glb (NNN = 001..N) and, next to each, a .json with
every sampled parameter and the places a cover item could rest. Individual NNN of seed S is always the
same animal, whatever N is.

Everything is procedural: a superellipsoid test, spines in the 20 primary-tubercle columns of a regular
echinoid plus three smaller spine orders, and one generated 1024 px colour atlas. The animals are BARE:
no shells, algae or rubble (those are attached later by another tool). Colours are the animal's colours
in air (sRGB); the renderer adds the water. Units are metres, +Z up, oral side down, origin at the
bounding-box centre, one mesh object per glb.

Parameter ranges and their sources are in notes/heliocidaris_erythrogramma.md.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

SPECIES = "heliocidaris_erythrogramma"
ATLAS = 1024
TWO_PI = 2.0 * math.pi
DEG = math.pi / 180.0
MAX_TRIS = 120000

STRIP_W = 32
N_LONG = 24            # strips 0-23 colour the long spines (primaries, secondaries)
N_SHORT = 6            # strips 24-29 colour the short spines
N_STRIPS = N_LONG + N_SHORT
FRACTURE_UV = ((N_STRIPS * STRIP_W + 32.0) / ATLAS, 256.0 / ATLAS)

# ---------------------------------------------------------------------------------------------
# Colour morphs. Ranges are (lo, hi), "tri" ranges are (lo, mode, hi), D is (mean, sd, lo, hi) in metres.
# Each colour is a pair: an individual sits somewhere between the two ends. sRGB 0-255, in air.
#   lmax     longest spine / test diameter at a 46 mm test (spine length hardly grows with the test, see LEN_POW)
#   r0_mm    primary spine base radius at a 50 mm test
#   s1_len   length of the column secondaries / primaries
#   coat     mean length of the short coat (scattered secondaries, short spines) / longest spine
#   long_frac  share of the scattered secondaries that are long needles and thicken the fringe (default 0.03-0.10)
#   tip_r    tip radius / base radius               taper   1 = straight cone, 3+ = needle with a short point
#   n_ia     plates per interambulacral column at a 46 mm test (one primary spine per plate)
#   s1b, s2  scattered secondaries / short spines per cm2 of test
#   lay      degrees the spines are laid down the flank    laid   chance, range: animal with its spines laid flat
#   bunch    degrees the spines lean together in tufts     len_apex   spine length at the apex / longest
#   sides    faces round a primary, a column secondary
#   s1_dark  chance that the secondaries take the short spines' colours, so only the primaries are pale
#   small_pale  chance that the short spines are pale like the long ones
#   col_jit  degrees the spines stand off their plate column, so the 20 columns do not read as 20 rays from above
#   full     share of the primaries that reach full length; the others stop at 0.5-0.8 of it
#   amb_len  ambulacral primaries / interambulacral primaries     laid_r  spine thickness factor on laid animals
# ---------------------------------------------------------------------------------------------
BAY_D = (0.041, 0.008, 0.024, 0.062)       # Port Phillip Bay animals, measured against the transect tapes
COAST_D = (0.066, 0.009, 0.050, 0.090)     # open-coast animals
LEN_POW = 0.8                              # longest spine / test falls as (46 mm / test) ** LEN_POW
LMAX_CAP = 0.032                           # no spine longer than this (m); literature: spines to about 30 mm

MORPHS = {
    "purple_black": dict(   # the common bay animal: solid dark ball in a halo of separate fine purple-black needles
        weight=0.56, ecotype="bay", D=BAY_D, hd=(0.48, 0.60), lmax=(0.30, 0.38, 0.62), r0_mm=(0.21, 0.44),
        tip_r=(0.08, 0.16), taper=(4.0, 8.0), n_ia=(14, 18), s1_len=(0.30, 0.60), coat=(0.22, 0.38),
        long_frac=(0.0, 0.12), col_jit=(3.5, 6.5), amb_len=(0.65, 0.90), full=(0.25, 0.80),
        s1b=(14.0, 28.0), s2=(35.0, 55.0), sides=(4, 3), len_apex=(0.55, 0.90), bunch=(0.3, 3.0),
        jitter=(3.0, 7.0), lay=(0.0, 4.0), dust=(0.0, 0.07), pale_tip=(0.0, 0.30),
        collar=((34, 18, 38), (44, 20, 36)),
        base=((24, 12, 30), (34, 12, 26)), mid=((34, 16, 42), (52, 20, 40)), tip=((52, 30, 58), (74, 40, 60)),
        alt=(44, 16, 30), dermis=((26, 12, 22), (50, 15, 25)), amb=((24, 10, 22), (42, 13, 26)),
        pore=((18, 8, 16), (30, 10, 18)), boss=((40, 24, 38), (60, 32, 44))),
    "red_violet": dict(     # red-violet to crimson-brown needles
        weight=0.09, ecotype="bay", D=BAY_D, hd=(0.48, 0.60), lmax=(0.34, 0.46, 0.66), r0_mm=(0.21, 0.42),
        tip_r=(0.08, 0.16), taper=(4.0, 8.0), n_ia=(14, 17), s1_len=(0.30, 0.60), coat=(0.22, 0.38),
        long_frac=(0.0, 0.12), col_jit=(3.5, 6.5), amb_len=(0.65, 0.90), full=(0.30, 0.80),
        s1b=(14.0, 26.0), s2=(30.0, 50.0), sides=(4, 3), len_apex=(0.55, 0.90), bunch=(0.3, 3.0),
        jitter=(3.0, 7.0), lay=(0.0, 4.0), dust=(0.0, 0.07), pale_tip=(0.0, 0.25),
        collar=((70, 26, 46), (80, 30, 40)),
        base=((58, 16, 38), (70, 20, 30)), mid=((84, 26, 58), (104, 34, 46)), tip=((112, 54, 90), (132, 70, 80)),
        alt=(100, 30, 44), dermis=((62, 16, 26), (92, 24, 32)), amb=((52, 14, 28), (76, 20, 34)),
        pore=((36, 10, 20), (48, 12, 22)), boss=((88, 44, 60), (116, 62, 74))),
    "straw_red": dict(      # long stout straw to orange-straw spines, red towards the base, over a small dark red animal
        weight=0.11, ecotype="bay", D=(0.031, 0.005, 0.024, 0.046), hd=(0.48, 0.60), lmax=(0.44, 0.54, 0.68),
        r0_mm=(0.50, 0.72), tip_r=(0.08, 0.18), taper=(2.4, 4.5), n_ia=(9, 12), s1_len=(0.35, 0.70),
        coat=(0.10, 0.20), s1_dark=0.25, small_pale=0.20, col_jit=(3.0, 6.0), full=(0.70, 1.0),
        s1b=(3.0, 8.0), s2=(24.0, 38.0), sides=(5, 4), len_apex=(0.45, 0.85), bunch=(1.0, 5.0),
        jitter=(5.0, 10.0), lay=(0.0, 3.0), dust=(0.0, 0.03), pale_tip=(0.0, 0.0),
        collar=((96, 40, 46), (88, 40, 48)),
        base=((104, 40, 42), (84, 32, 44)), mid=((184, 142, 86), (150, 146, 88)), tip=((210, 186, 136), (192, 190, 128)),
        alt=(176, 120, 70), dermis=((60, 16, 22), (100, 28, 36)), amb=((54, 14, 24), (86, 24, 36)),
        pore=((40, 10, 18), (56, 16, 24)), boss=((90, 40, 44), (120, 64, 62)),
        small_base=((60, 18, 24), (80, 24, 30)), small_mid=((72, 24, 28), (112, 48, 42)),
        small_tip=((104, 50, 46), (150, 104, 76)), base_hold=(0.0, 0.35), mid_pos=(0.35, 0.65)),
    "olive_green": dict(    # long thin dark olive needles over a dark red animal
        weight=0.08, ecotype="bay", D=(0.045, 0.008, 0.030, 0.062), hd=(0.48, 0.60), lmax=(0.46, 0.58, 0.72),
        r0_mm=(0.20, 0.38),
        tip_r=(0.08, 0.16), taper=(4.0, 8.0), n_ia=(16, 20), s1_len=(0.60, 0.95), coat=(0.22, 0.38),
        long_frac=(0.15, 0.40), col_jit=(3.5, 6.5), amb_len=(0.70, 0.95), full=(0.70, 1.0),
        s1b=(14.0, 26.0), s2=(38.0, 56.0), sides=(4, 3), len_apex=(0.55, 0.90), bunch=(0.3, 3.0),
        jitter=(3.0, 7.0), lay=(0.0, 4.0), dust=(0.0, 0.05), pale_tip=(0.0, 0.0),
        collar=((50, 30, 40), (44, 28, 36)),
        base=((44, 26, 38), (36, 24, 34)), mid=((86, 100, 58), (64, 78, 48)), tip=((136, 150, 92), (100, 116, 72)),
        alt=(52, 32, 52), dermis=((44, 14, 20), (80, 20, 26)), amb=((38, 12, 20), (66, 18, 28)),
        pore=((28, 10, 16), (44, 12, 20)), boss=((60, 34, 40), (90, 48, 52)),
        small_base=((34, 22, 30), (30, 22, 28)), small_mid=((44, 44, 34), (36, 40, 30)),
        small_tip=((70, 80, 52), (56, 66, 44))),
    "mauve_stout": dict(    # open coast: mauve-brown spines; upright they are slender, laid flat stout and parted into rows
        weight=0.07, ecotype="open_coast", D=COAST_D, hd=(0.50, 0.62), lmax=(0.40, 0.50, 0.62),
        r0_mm=(0.45, 0.70), laid_r=1.4, tip_r=(0.10, 0.30), taper=(2.2, 4.0), n_ia=(12, 15), s1_len=(0.60, 0.95),
        coat=(0.15, 0.30), s1b=(2.0, 5.0), s2=(14.0, 24.0), sides=(5, 4), len_apex=(0.55, 0.85), bunch=(1.0, 5.0),
        jitter=(4.0, 8.0), lay=(0.0, 8.0), laid=(0.45, (50.0, 72.0)), dust=(0.0, 0.05), pale_tip=(0.0, 0.0),
        col_jit=(2.5, 4.5), full=(0.70, 1.0),
        collar=((104, 72, 84), (110, 84, 84)),
        base=((52, 32, 42), (64, 46, 46)), mid=((78, 50, 60), (98, 76, 72)), tip=((104, 76, 84), (122, 100, 94)),
        alt=(92, 68, 62), dermis=((150, 108, 118), (184, 142, 146)), amb=((128, 90, 106), (156, 118, 128)),
        pore=((90, 60, 76), (110, 76, 90)), boss=((150, 114, 122), (184, 150, 150))),
    "black_stout": dict(    # open coast: long, fairly stout black-purple spines standing in tufts, dark all over
        weight=0.045, ecotype="open_coast", D=(0.058, 0.009, 0.042, 0.080), hd=(0.50, 0.62),
        lmax=(0.50, 0.60, 0.74), r0_mm=(0.50, 0.80), tip_r=(0.08, 0.18), taper=(2.2, 4.0), n_ia=(14, 17),
        s1_len=(0.45, 0.80), coat=(0.14, 0.28), s1b=(6.0, 12.0), s2=(18.0, 30.0), sides=(5, 4),
        len_apex=(0.55, 0.90), bunch=(5.0, 12.0), full=(0.50, 0.90),
        jitter=(5.0, 9.0), lay=(0.0, 6.0), dust=(0.0, 0.025), pale_tip=(0.0, 0.0),
        collar=((30, 18, 34), (36, 18, 32)),
        base=((20, 12, 24), (26, 12, 22)), mid=((28, 16, 34), (38, 18, 34)), tip=((44, 28, 48), (56, 32, 50)),
        alt=(36, 16, 28), dermis=((28, 12, 24), (50, 16, 28)), amb=((24, 10, 22), (40, 14, 28)),
        pore=((18, 8, 16), (28, 10, 18)), boss=((44, 28, 44), (64, 38, 52))),
    "pale_lilac": dict(     # open coast: long slender pale grey-lilac spines with slightly paler tips, lilac test
        weight=0.045, ecotype="open_coast", D=COAST_D, hd=(0.50, 0.62), lmax=(0.42, 0.52, 0.64),
        r0_mm=(0.50, 0.80), tip_r=(0.08, 0.20), taper=(2.2, 4.0), n_ia=(14, 17), s1_len=(0.65, 1.0),
        coat=(0.20, 0.40), s1b=(3.0, 7.0), s2=(16.0, 26.0), sides=(5, 4), len_apex=(0.55, 0.85), bunch=(1.0, 5.0),
        jitter=(4.0, 8.0), lay=(0.0, 10.0), dust=(0.0, 0.04), pale_tip=(0.0, 0.0), col_jit=(2.5, 4.5), full=(0.70, 1.0),
        collar=((136, 112, 134), (134, 116, 132)),
        base=((112, 88, 114), (120, 100, 120)), mid=((160, 138, 160), (150, 136, 148)),
        tip=((188, 172, 190), (178, 166, 178)),
        alt=(156, 134, 144), dermis=((140, 108, 136), (164, 136, 154)), amb=((126, 96, 124), (148, 120, 142)),
        pore=((100, 72, 100), (116, 88, 112)), boss=((160, 134, 152), (178, 156, 170))),
}
PERISTOME = (38, 22, 28)
TEETH = (224, 218, 204)
SILT = (186, 178, 160)


# ---------------------------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------------------------
def srgb(c):
    return np.array(c, dtype=np.float64) / 255.0


def unit(v):
    return v / (np.linalg.norm(v) + 1e-12)


def lerp(a, b, k):
    return a + (b - a) * k


def vnoise(rng, h, w, cy, cx, tile_x=False):
    """Smooth value noise in 0..1 on an h x w grid with cy x cx cells."""
    g = rng.random((cy + 1, cx + 1))
    if tile_x:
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


def fbm(rng, h, w, cy, cx, octaves=4, tile_x=False):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += amp * vnoise(rng, h, w, cy * 2 ** o, cx * 2 ** o, tile_x)
        tot += amp
        amp *= 0.5
    return out / tot


def tnorm(rng, mean, sd, lo, hi):
    """Normal draw, redrawn until it falls inside lo..hi."""
    for _ in range(200):
        x = rng.normal(mean, sd)
        if lo <= x <= hi:
            return float(x)
    return float(min(max(mean, lo), hi))


# ---------------------------------------------------------------------------------------------
# sampling one individual
# ---------------------------------------------------------------------------------------------
def sample_params(seed, index, morph=None):
    rng = np.random.default_rng([int(seed), int(index), 11])
    names = list(MORPHS)
    w = np.array([MORPHS[n]["weight"] for n in names])
    # morph: a golden-ratio sequence with a start that depends on the seed, read against the cumulative weights.
    # Any run of individuals of one seed then holds the morphs close to their weights (independent draws gave
    # sets of 30 with 8 of a 9 % morph), and individual NNN is still the same animal whatever --count is.
    u = (float(np.random.default_rng([int(seed), 7]).random()) + int(index) * 0.6180339887498949) % 1.0
    drawn = names[min(int(np.searchsorted(np.cumsum(w / w.sum()), u, side="right")), len(names) - 1)]
    morph = morph or drawn
    M = MORPHS[morph]

    def U(key):
        return float(rng.uniform(*M[key]))

    P = dict(species=SPECIES, seed=int(seed), index=int(index), morph=morph, ecotype=M["ecotype"])
    D = tnorm(rng, *M["D"])
    P["D"] = D
    P["hd"] = U("hd")                                   # test height / diameter
    P["amb_frac"] = float(rng.uniform(0.33, 0.41))      # height of the widest point / test height
    P["n_up"] = float(rng.uniform(2.0, 2.5))            # superellipse power above the ambitus (higher = boxier)
    P["n_dn"] = float(rng.uniform(2.6, 3.2))
    P["ell"] = float(abs(rng.normal(0, 0.018)))         # elliptical outline
    P["shear"] = float(rng.normal(0, 0.015))            # apex off centre
    P["phi0"] = float(rng.uniform(0, TWO_PI))

    lmax = float(rng.triangular(*M["lmax"]) * (0.046 / D) ** LEN_POW)
    P["lmax"] = min(lmax, LMAX_CAP / D)                 # longest spine / test diameter
    size_k = math.sqrt(D / 0.050)
    P["r0"] = U("r0_mm") * 1e-3 * size_k
    # the short coat keeps its own thickness, so it still hides the test under fine primaries
    P["r_coat"] = max(0.45 * P["r0"], float(rng.uniform(0.17, 0.26)) * 1e-3 * size_k)
    P["tip_r"] = U("tip_r")
    P["taper"] = U("taper")
    P["len_apex"] = U("len_apex")                       # spine length at the apex / longest
    P["n_ia"] = int(round(rng.uniform(*M["n_ia"]) + (D - 0.046) * 110))
    P["n_amb"] = P["n_ia"] + int(rng.integers(3, 6))
    P["s1_len"] = U("s1_len")
    P["amb_len"] = float(rng.uniform(*M.get("amb_len", (0.90, 0.90))))  # ambulacral primaries / interambulacral
    P["full"] = float(rng.uniform(*M.get("full", (1.0, 1.0))))          # share of the primaries at full length
    P["coat"] = U("coat")                               # mean length of the short coat / longest spine
    P["long_frac"] = float(rng.uniform(*M.get("long_frac", (0.03, 0.10))))
    P["s1_dark"] = bool(rng.random() < M.get("s1_dark", 0.0))
    small_pale = bool(rng.random() < M.get("small_pale", 0.0))
    P["s1b_cm2"] = U("s1b")
    P["s2_cm2"] = U("s2")
    P["sides"] = [int(v) for v in M["sides"]]
    P["jitter"] = U("jitter")
    P["col_jit"] = float(rng.uniform(*M.get("col_jit", (2.0, 3.0))))   # spines stand off their plate column, degrees
    P["lay"] = U("lay")
    laid_p, laid_range = M.get("laid", (0.0, (0.0, 0.0)))
    u_laid, u_lay, u_rows, u_swirl = rng.random(4)
    P["laid"] = bool(u_laid < laid_p)                   # spines laid flat down the flank, parted into rows
    if P["laid"]:
        P["lay"] = float(lerp(laid_range[0], laid_range[1], u_lay))
        P["r0"] *= M.get("laid_r", 1.0)                 # the animal seen with laid spines carries stouter,
        P["lmax"] *= 0.80                               # shorter, blunter ones (photo 07)
        P["taper"] = max(P["taper"], 3.0)
        P["tip_r"] = max(P["tip_r"], 0.18)
        P["r_coat"] = max(P["r_coat"], 0.45 * P["r0"])
        P["s1b_cm2"] *= 0.6
    # bare bands of test between the spine rows, on laid animals only; an upright animal of a morph that
    # can lie flat gets a denser short coat instead, so its pale test does not show as flecks from above
    P["rows"] = float(lerp(0.45, 0.85, u_rows)) if P["laid"] else 0.0
    if "laid" in M and not P["laid"]:
        P["s2_cm2"] *= 1.5
    # sideways lean of laid spines, as a share of the lay: tidy rows on laid animals
    P["swirl"] = float(lerp(-0.15, 0.15, u_swirl)) if P["laid"] else 0.4
    P["sweep"] = float(abs(rng.normal(0, 3.0)))         # all spines swept one way, degrees
    P["sweep_phi"] = float(rng.uniform(0, TWO_PI))
    P["bunch"] = U("bunch")                             # spines leaning together in tufts, degrees
    P["len_asym"] = float(abs(rng.normal(0, 0.06)))     # longer spines on one side
    P["len_asym_phi"] = float(rng.uniform(0, TWO_PI))
    P["len_sd"] = float(rng.uniform(0.04, 0.10))        # spine to spine length scatter (log sd)
    P["broken"] = float(min(0.20, rng.exponential(0.045)))     # share of long spines snapped
    P["regrow"] = float(min(0.15, rng.exponential(0.03)))      # share of long spines short and regrowing
    P["patch"] = bool(rng.random() < 0.15)              # one damaged patch of snapped and regrowing spines
    P["patch_t"] = float(rng.uniform(0.3, 1.6))
    P["patch_phi"] = float(rng.uniform(0, TWO_PI))
    P["patch_rad"] = float(rng.uniform(0.25, 0.50))

    # colours: one position between the two ends for the spines, another for the test (they vary independently)
    ks, kt = float(rng.random()), float(rng.random())
    bright_s = math.exp(rng.normal(0, 0.12))
    bright_t = math.exp(rng.normal(0, 0.10))
    if P["laid"]:                                       # photo 07: dark spines lying on a pale test
        ks *= 0.4
        bright_s = min(bright_s, 1.0) * 0.85

    def col(key, k, bright):
        a, b = M[key]
        return [float(v) for v in np.clip(lerp(np.array(a, float), np.array(b, float), k) * bright, 0, 255).round(1)]

    S = dict(collar=col("collar", ks, bright_s), base=col("base", ks, bright_s), mid=col("mid", ks, bright_s),
             tip=col("tip", ks, bright_s), alt=[float(v) for v in M["alt"]],
             alt_amt=float(rng.uniform(0.2, 0.5)), var=float(rng.uniform(0.07, 0.13)), dust=U("dust"),
             base_hold=float(rng.uniform(*M.get("base_hold", (0.07, 0.07)))),
             mid_pos=float(rng.uniform(*M.get("mid_pos", (0.40, 0.55)))))
    pale = U("pale_tip")                                # dull pale tips, seen on some dark animals
    if pale > 0:
        S["tip"] = [float(v) for v in lerp(np.array(S["tip"]), np.array((104.0, 104.0, 84.0)), pale).round(1)]
    if "small_base" in M and not small_pale:
        S["small"] = dict(base=col("small_base", ks, bright_s), mid=col("small_mid", ks, bright_s),
                          tip=col("small_tip", ks, bright_s))
    P["spine"] = S
    if "laid" in M and not P["laid"]:
        bright_t *= 0.60                                # the upright animal of photo 08 is dark between its spines
    P["test"] = dict(dermis=col("dermis", kt, bright_t), amb=col("amb", kt, bright_t), pore=col("pore", kt, bright_t),
                     boss=col("boss", kt, bright_t), apical=col("amb", kt, bright_t * 0.95),
                     perist=[float(v) for v in PERISTOME])
    return P


# ---------------------------------------------------------------------------------------------
# test (body) surface
# ---------------------------------------------------------------------------------------------
def profile(t, P):
    """Meridian of the test: polar angle t from the apex (0) to the mouth (pi) -> (rho, z)."""
    t = np.asarray(t, dtype=np.float64)
    st = np.clip(np.sin(t), 0.0, 1.0)
    ct = np.cos(t)
    R = P["D"] / 2
    up = ct >= 0
    e_up, e_dn = 2 / P["n_up"], 2 / P["n_dn"]
    rho = np.where(up, R * st ** e_up, R * st ** e_dn)
    z = np.where(up, P["H_up"] * np.abs(ct) ** e_up, -P["H_dn"] * np.abs(ct) ** e_dn)
    k = np.clip((t - (math.pi - 0.45)) / 0.45, 0, 1)   # peristome sits in a shallow hollow
    z = z + P["dent"] * k * k * (3 - 2 * k)
    return rho, z


def surf(t, phi, P):
    rho, z = profile(t, P)
    rho = float(rho) * (1 + 0.008 * math.cos(5 * (phi - P["phi0"])))
    x = rho * math.cos(phi) * (1 + P["ell"]) + P["shear"] * float(z)
    y = rho * math.sin(phi) * (1 - P["ell"])
    return np.array([x, y, float(z)])


def surf_frame(t, phi, P):
    """Point, outward normal, down-meridian tangent and azimuth tangent on the test."""
    h = 1e-3
    t0 = min(max(t, 0.02), math.pi - 0.02)
    p = surf(t, phi, P)
    dt = surf(t0 + h, phi, P) - surf(t0 - h, phi, P)
    dp = surf(t0, phi + h, P) - surf(t0, phi - h, P)
    n = unit(np.cross(dt, dp))
    return p, n, unit(dt), unit(dp)


class Geo:
    """Accumulates vertices, faces, per-corner UVs and material indices."""

    def __init__(self):
        self.v, self.f, self.uv, self.m = [], [], [], []

    def vert(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def face(self, idx, uvs, mat):
        self.f.append(tuple(idx))
        self.uv.extend(uvs)
        self.m.append(mat)


MAT_TEST, MAT_SPINE = 0, 1
TEST_NT, TEST_NP = 36, 80


def test_uv(t, u):
    return (u, 0.5 + 1.0 / ATLAS + (0.5 - 2.0 / ATLAS) * (1.0 - t / math.pi))


def build_test(g, P):
    NT, NP = TEST_NT, TEST_NP
    ts = np.linspace(0.05, math.pi - 0.05, NT + 1)
    idx = [[g.vert(surf(t, TWO_PI * j / NP, P)) for j in range(NP)] for t in ts]
    for i in range(NT):
        for j in range(NP):
            j1 = (j + 1) % NP
            g.face((idx[i][j], idx[i + 1][j], idx[i + 1][j1], idx[i][j1]),
                   [test_uv(ts[i], j / NP), test_uv(ts[i + 1], j / NP),
                    test_uv(ts[i + 1], (j + 1) / NP), test_uv(ts[i], (j + 1) / NP)], MAT_TEST)
    top = g.vert(surf(0.0, 0.0, P))
    bot = g.vert(surf(math.pi, 0.0, P))
    for j in range(NP):
        j1 = (j + 1) % NP
        g.face((top, idx[0][j], idx[0][j1]),
               [test_uv(0.0, (j + 0.5) / NP), test_uv(ts[0], j / NP), test_uv(ts[0], (j + 1) / NP)], MAT_TEST)
        g.face((bot, idx[NT][j1], idx[NT][j]),
               [test_uv(math.pi, (j + 0.5) / NP), test_uv(ts[NT], (j + 1) / NP), test_uv(ts[NT], j / NP)],
               MAT_TEST)


# ---------------------------------------------------------------------------------------------
# spines
# ---------------------------------------------------------------------------------------------
# spine orders: P primaries, S1 secondaries in columns beside them, S1B scattered secondaries, S2 short spines
BODY = {"P": (0.50, 0.84), "S1": (0.70,), "S1B": (0.55,), "S2": (0.5,)}
BLUNT = 0.2            # tip radius / base radius above which a spine gets a blunt end


def sides_of(cls, P):
    """Faces round a spine: primaries and column secondaries per morph, the short coat always 3."""
    return P["sides"][0] if cls == "P" else P["sides"][1] if cls == "S1" else 3


def tris_of(cls, P):
    blunt = 1 if (P["tip_r"] > BLUNT and cls != "S2") else 0
    return sides_of(cls, P) * (2 * (len(BODY[cls]) + (1 if cls in ("P", "S1") else 0) + blunt) + 1)


def length_profile(t, P):
    """Spine length along the meridian, 1 at its longest just above the ambitus."""
    la = P["len_apex"]
    return float(np.interp(t, [0.0, 0.3, 0.7, 1.2, 1.75, 2.2, 2.6, math.pi],
                           [la, la + 0.35 * (0.92 - la), max(la, 0.92), 1.0, 0.97, 0.62, 0.36, 0.30]))


def row_gap(phi, P):
    """1 on the bare bands of test between an ambulacral and an interambulacral spine row, 0 on the rows."""
    sector = TWO_PI / 5
    a = abs(((phi - P["phi0"] + sector / 2) % sector) - sector / 2) / DEG      # 0 = ambulacrum, 36 = interambulacrum
    return max(0.0, 1.0 - abs(a - 16.0) / 6.5)


def plate_ts(n, t0, t1, offs=0.0):
    """n plate centres between t0 and t1; plates are largest at the ambitus, small near both poles."""
    tt = np.linspace(t0, t1, 400)
    w = 1.0 / (0.40 + 0.60 * np.sin(tt))
    cw = np.cumsum(w)
    cw = (cw - cw[0]) / (cw[-1] - cw[0])
    targets = (np.arange(n) + 0.5 + offs) / n
    return np.interp(targets, cw, tt)


def spine_sites(P, rng):
    """(t, phi, class, length factor, radius factor). 5 ambulacra and 5 interambulacra, two columns of
    primaries each (20 columns), secondaries beside them around the ambitus, then scattered secondaries
    and short spines everywhere."""
    sites = []
    t0, t1 = 0.15, math.pi - 0.50
    for k in range(5):
        phi_a = P["phi0"] + k * TWO_PI / 5
        phi_i = phi_a + TWO_PI / 10
        for side in (-1, 1):
            zig = 0.25 * side
            for t in plate_ts(P["n_amb"], t0, t1, zig):
                sites.append((t, phi_a + side * 6.5 * DEG, "P", P["amb_len"], 0.90))
            for t in plate_ts(P["n_ia"], t0, t1, zig):
                sites.append((t, phi_i + side * 10.5 * DEG, "P", 1.00, 1.00))
            for t in plate_ts(P["n_ia"], t0, t1, -zig):
                if math.sin(t) > 0.45:
                    sites.append((t, phi_i + side * 3.0 * DEG, "S1", 0.90 * P["s1_len"], 0.85))
                    if rng.random() >= P["rows"]:       # this column stands on the band that is bare on parted animals
                        sites.append((t, phi_i + side * 17.5 * DEG, "S1", 0.94 * P["s1_len"], 0.88))
            for t in plate_ts(P["n_amb"], t0, t1, -zig):
                if math.sin(t) > 0.60:
                    sites.append((t, phi_a + side * 1.6 * DEG, "S1", 0.75 * P["s1_len"], 0.75))
    sd = P["len_sd"]
    out = []
    for (t, phi, cls, lf, rf) in sites:
        u_full, u_short = rng.random(2)
        if cls == "P" and u_full >= P["full"]:          # the other primaries stop short, at the edge of the dark ball
            lf *= 0.50 + 0.30 * u_short
        out.append((t + rng.normal(0, 0.025), phi + rng.normal(0, (0.8 if P["laid"] else P["col_jit"]) * DEG), cls,
                    lf * math.exp(rng.normal(0, sd)), rf * math.exp(rng.normal(0, 0.06))))

    area_cm2 = math.pi * (P["D"] * 100) ** 2
    n_s1b = int(P["s1b_cm2"] * area_cm2)
    n_s2 = int(P["s2_cm2"] * area_cm2)
    fixed = TEST_NT * TEST_NP * 2 + sum(tris_of(s[2], P) for s in out) + n_s1b * tris_of("S1B", P)
    n_s2 = max(200, min(n_s2, int((MAX_TRIS - 4000 - fixed) / tris_of("S2", P))))
    coat = P["coat"]
    rc = P["r_coat"] / P["r0"]                          # coat spine radius as a factor of the primary radius
    n = 0
    while n < n_s1b:        # scattered secondaries: the upper layer of the short coat, a few of them long
        t = rng.uniform(0.10, math.pi - 0.55)
        phi = rng.uniform(0, TWO_PI)
        if rng.random() > math.sin(t) ** 1.2 or rng.random() < P["rows"] * row_gap(phi, P):
            continue
        if rng.random() < P["long_frac"]:
            out.append((t, phi, "S1B", rng.uniform(0.6, 1.0), rng.uniform(0.70, 0.90)))
        else:
            out.append((t, phi, "S1B", coat * rng.uniform(0.95, 1.35), rc * rng.uniform(1.1, 1.5)))
        n += 1
    n = 0
    while n < n_s2:         # short spines: a dense pile that hides the test from above
        t = rng.uniform(0.03, math.pi - 0.42)
        phi = rng.uniform(0, TWO_PI)
        if rng.random() > math.sin(t) ** 0.6 or rng.random() < P["rows"] * row_gap(phi, P):
            continue
        out.append((t, phi, "S2", coat * rng.uniform(0.45, 1.05), rc * rng.uniform(0.85, 1.15)))
        n += 1
    return out


def spine_uv(strip, a_frac, vn):
    return ((strip * STRIP_W + 3 + (STRIP_W - 6) * a_frac) / ATLAS, (2 + 508 * vn) / ATLAS)


def add_spine(g, B, d, L, r0, cls, n, strip, tip_r, taper_pow, broken_at, rot):
    """One spine with base at B along unit d: a flared base on the long ones, a shaft that narrows as
    1 - (1 - tip_r) * s ** taper_pow, and either a point, a blunt end or a flat fracture face."""
    a = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = unit(np.cross(a, d))
    v = np.cross(d, u)

    def rad(s):
        return 1.0 - (1.0 - tip_r) * max(0.0, (s - 0.06) / 0.94) ** taper_pow

    if cls in ("P", "S1"):
        rings = [(-0.0004 / L, 1.3 if cls == "P" else 1.25), (0.06, 1.0)]
    else:
        rings = [(-0.0003 / L, 1.0)]
    end = 1.0 if broken_at is None else broken_at
    for s in BODY[cls]:
        if s < end - 0.05:
            rings.append((s, rad(s)))
    blunt = broken_at is None and tip_r > BLUNT and cls != "S2"
    if broken_at is not None:
        rings.append((end, rad(end)))
    elif blunt:
        rings.append((0.965, rad(0.965)))

    cs = [(math.cos(rot + TWO_PI * k / n), math.sin(rot + TWO_PI * k / n)) for k in range(n)]
    ring_idx = []
    for (s, rm) in rings:
        c = B + d * (s * L)
        r = r0 * rm
        ring_idx.append([g.vert(c + r * (ck * u + sk * v)) for (ck, sk) in cs])
    for i in range(len(rings) - 1):
        v0, v1 = max(0.0, rings[i][0]), rings[i + 1][0]
        for k in range(n):
            k1 = (k + 1) % n
            g.face((ring_idx[i][k], ring_idx[i][k1], ring_idx[i + 1][k1], ring_idx[i + 1][k]),
                   [spine_uv(strip, k / n, v0), spine_uv(strip, (k + 1) / n, v0),
                    spine_uv(strip, (k + 1) / n, v1), spine_uv(strip, k / n, v1)], MAT_SPINE)
    last = ring_idx[-1]
    vl = rings[-1][0]
    if broken_at is None:
        tip = g.vert(B + d * L)
        for k in range(n):
            k1 = (k + 1) % n
            g.face((last[k], last[k1], tip),
                   [spine_uv(strip, k / n, vl), spine_uv(strip, (k + 1) / n, vl),
                    spine_uv(strip, (k + 0.5) / n, 1.0)], MAT_SPINE)
    else:  # snapped spine: flat fracture face
        cen = g.vert(B + d * (end * L + 0.15 * r0))
        for k in range(n):
            k1 = (k + 1) % n
            g.face((last[k], last[k1], cen), [FRACTURE_UV, FRACTURE_UV, FRACTURE_UV], MAT_SPINE)


# ---------------------------------------------------------------------------------------------
# textures
# ---------------------------------------------------------------------------------------------
def paint_strips(P, rng):
    """30 spine strips (32 x 512 px): v runs base -> tip, u runs round the spine. Last 64 px: fracture faces."""
    S = P["spine"]
    out = np.zeros((512, ATLAS, 3))
    vn = np.arange(512) / 511.0
    hold = S["base_hold"]               # how far up the shaft the dark base colour runs
    keys_v = [0.0, 0.035, 0.07, hold + 0.001, max(S["mid_pos"], hold + 0.1), 1.0]
    xs = np.arange(STRIP_W)
    for j in range(N_STRIPS):
        k_alt = S["alt_amt"] * rng.random() ** 1.5
        C = S["small"] if (j >= N_LONG and "small" in S) else S     # last strips: the short spines
        base = lerp(srgb(C["base"]), srgb(S["alt"]), k_alt * 0.6)
        mid = lerp(srgb(C["mid"]), srgb(S["alt"]), k_alt)
        tip = lerp(srgb(C["tip"]), srgb(S["alt"]), k_alt * 0.5)
        bright = math.exp(rng.normal(0, S["var"]))
        collar = lerp(srgb(S["collar"]), base, 0.5 if j >= N_LONG else 0.0)
        keys = [collar, collar, base * bright, base * bright, mid * bright, tip * bright]
        grad = np.stack([np.interp(vn, keys_v, [k[c] for k in keys]) for c in range(3)], axis=1)
        stria = 1.0 + 0.07 * np.sin(TWO_PI * xs / STRIP_W * 4 + rng.uniform(0, TWO_PI))
        strip = grad[:, None, :] * stria[None, :, None]
        strip *= (0.93 + 0.14 * vnoise(rng, 512, STRIP_W, 40, 2))[..., None]
        if S["dust"] > 0:  # silt and fine epiphytes caught on the shaft
            d = np.clip((vnoise(rng, 512, STRIP_W, 90, 6) - (1 - S["dust"] * 1.6)) * 5, 0, 1)
            d *= np.clip((vn - 0.08) * 6, 0, 1)[:, None]
            strip = lerp(strip, srgb(SILT), 0.40 * d[..., None])
        out[:, j * STRIP_W:(j + 1) * STRIP_W] = strip
    out[:, N_STRIPS * STRIP_W:] = lerp(srgb((226, 220, 208)), srgb(S["mid"]), 0.82)   # fracture faces
    return np.clip(out, 0, 1)


def paint_test(P, sites, rng):
    """Equirectangular colour map of the test skin: rows mouth -> apex, columns azimuth."""
    T_ = P["test"]
    H, W = 512, 1024
    t = math.pi * (1 - (np.arange(H) + 0.5) / H)
    phi = TWO_PI * (np.arange(W) + 0.5) / W
    TT, PH = t[:, None], phi[None, :]
    n1 = fbm(rng, H, W, 6, 12, 4, tile_x=True)
    n2 = fbm(rng, H, W, 48, 96, 2, tile_x=True)
    col = srgb(T_["dermis"])[None, None, :] * (0.84 + 0.32 * n1[..., None])

    sector = TWO_PI / 5
    a = ((PH - P["phi0"] + sector / 2) % sector) - sector / 2
    amb = np.clip((15 * DEG - np.abs(a)) / (2.5 * DEG), 0, 1) * np.ones_like(TT)
    col = lerp(col, srgb(T_["amb"]) * (0.9 + 0.2 * n1[..., None]), 0.65 * amb[..., None])
    pore = np.exp(-((np.abs(a) - 12.0 * DEG) / (1.7 * DEG)) ** 2) * (0.55 + 0.45 * np.sin(TT * 150) ** 2)
    col = lerp(col, srgb(T_["pore"]), 0.85 * pore[..., None])

    # paler boss (mamelon + muscle collar) under every primary and secondary spine
    rho, _ = profile(t, P)
    rho_h, z_h = profile(t + 1e-3, P)
    rho_l, z_l = profile(t - 1e-3, P)
    ds_dt = np.hypot(rho_h - rho_l, z_h - z_l) / 2e-3
    boss = srgb(T_["boss"])
    for (ts, ps, cls, lf, rf) in sites:
        if cls not in ("P", "S1"):
            continue
        rb = P["r0"] * rf * (2.7 if cls == "P" else 2.3)
        cy = (1 - ts / math.pi) * H - 0.5
        cx = (ps % TWO_PI) / TWO_PI * W - 0.5
        iy = int(np.clip(round(cy), 0, H - 1))
        ry = max(1.0, rb / (ds_dt[iy] * math.pi / H))
        rx = max(1.0, rb / (max(rho[iy], 1e-4) * TWO_PI / W))
        ys = np.arange(max(0, int(cy - ry - 2)), min(H, int(cy + ry + 3)))
        xs = np.arange(int(cx - rx - 2), int(cx + rx + 3))
        dd = np.sqrt(((ys[:, None] - cy) / ry) ** 2 + ((xs[None, :] - cx) / rx) ** 2)
        wgt = np.clip((1.15 - dd) * 3.0, 0, 1)[..., None] * 0.85
        sub = col[np.ix_(ys, xs % W)]
        col[np.ix_(ys, xs % W)] = lerp(sub, boss, wgt)

    col *= (0.92 + 0.16 * n2[..., None])
    # apical system: ring of genital/ocular plates around a darker periproct
    ap = np.clip((0.15 - TT) / 0.04, 0, 1) * np.ones_like(PH)
    col = lerp(col, srgb(T_["apical"]) * (0.85 + 0.3 * n2[..., None]), 0.8 * ap[..., None])
    peri = np.clip((0.07 - TT) / 0.03, 0, 1) * np.ones_like(PH)
    col = lerp(col, lerp(srgb(T_["perist"]), srgb(T_["pore"]), 0.5), 0.8 * peri[..., None])
    # peristome: dark membrane, five pale teeth at the centre
    pm = np.clip((TT - (math.pi - 0.42)) / 0.05, 0, 1) * np.ones_like(PH)
    col = lerp(col, srgb(T_["perist"]) * (0.8 + 0.4 * n1[..., None]), 0.9 * pm[..., None])
    teeth = np.clip((TT - (math.pi - 0.10)) / 0.03, 0, 1) * (np.cos(5 * (PH - P["phi0"])) > 0.3)
    col = lerp(col, srgb(TEETH), 0.9 * teeth[..., None])
    return np.clip(col, 0, 1)


def make_atlas(P, sites, rng):
    atlas = np.ones((ATLAS, ATLAS, 4), dtype=np.float32)
    atlas[512:, :, :3] = paint_test(P, sites, rng)
    atlas[:512, :, :3] = paint_strips(P, rng)
    return atlas


# ---------------------------------------------------------------------------------------------
# assembly
# ---------------------------------------------------------------------------------------------
def build_individual(P):
    """Mesh arrays, atlas and the derived facts (sizes, counts, rest places) for one sampled individual."""
    rng = np.random.default_rng([P["seed"], P["index"], 23])
    P = dict(P)
    H = P["hd"] * P["D"]
    P["H_dn"] = H * P["amb_frac"]
    P["H_up"] = H - P["H_dn"]
    P["dent"] = 0.035 * P["D"]
    P["Lmax"] = P["lmax"] * P["D"]
    z_ground = -P["H_dn"] - 0.045 * P["D"]          # the animal stands on its short oral spines

    g = Geo()
    build_test(g, P)

    # clumping field: a few smooth waves, so neighbouring spines lean the same way and tips bunch
    nw = 6
    wv = rng.normal(0, 1, (nw, 3))
    wv = wv / np.linalg.norm(wv, axis=1, keepdims=True) * rng.uniform(4.0, 9.0, (nw, 1))
    wa = rng.normal(0, math.tan(P["bunch"] * (0.15 if P["laid"] else 1.0) * DEG) / math.sqrt(nw / 2), (nw, 3))
    wp = rng.uniform(0, TWO_PI, nw)
    sweep = math.tan(P["sweep"] * DEG) * np.array([math.cos(P["sweep_phi"]), math.sin(P["sweep_phi"]), 0.0])
    patch_c = unit(surf(P["patch_t"], P["patch_phi"], P)) if P["patch"] else None

    sites = spine_sites(P, rng)
    counts = dict(P=0, S1=0, S1B=0, S2=0, broken=0, regrowing=0)
    tips = []
    for (t, phi, cls, lf, rf) in sites:
        B, n, et, ep = surf_frame(t, phi, P)
        q = unit(B)
        jit = math.tan(P["jitter"] * DEG) * (1.0 if cls != "S2" else 1.6) * (0.5 if P["laid"] else 1.0)
        d = n + et * rng.normal(0, jit) + ep * rng.normal(0, jit * (0.5 if P["laid"] else 1.0))
        d = d + (np.sin(wv @ q + wp)[:, None] * wa).sum(axis=0) + sweep
        if P["lay"] > 0:    # spines laid down the flank, as when the animal sits under a ledge
            down = math.sqrt(max(0.0, math.sin(t))) if P["laid"] else math.sin(t)
            d = d + (et * down + ep * P["swirl"]) * math.tan(P["lay"] * DEG)
        radial = unit(np.array([B[0], B[1], 0.0]))
        if t > 1.75:        # oral spines splay outward instead of pointing into the rock
            d = d + radial * 0.9 * min(1.0, (t - 1.75) / 0.6)
        d = unit(d)
        L = P["Lmax"] * lf * length_profile(t, P) * (1 + P["len_asym"] * math.cos(phi - P["len_asym_phi"]))
        r = P["r0"] * rf
        broken = None
        u1, u2, u3, rot, strip_u = rng.random(5)
        if cls != "S2" and t < 2.0:
            in_patch = patch_c is not None and math.acos(float(np.clip(q @ patch_c, -1, 1))) < P["patch_rad"]
            if u1 < (0.55 if in_patch else P["broken"]):
                broken = (0.15 + 0.30 * u2) if in_patch else (0.30 + 0.45 * u2)
                counts["broken"] += 1
            elif u1 > 1 - (0.30 if in_patch else P["regrow"]):   # regrowing: short, thin and sharp
                L *= 0.20 + 0.40 * u3
                r *= 0.70
                counts["regrowing"] += 1
        # rest on the substrate: no spine goes below the ground plane
        if (B + d * L)[2] < z_ground:
            for k in (0.3, 0.6, 0.85):
                d2 = unit(lerp(d, radial, k))
                if (B + d2 * L)[2] >= z_ground:
                    d = d2
                    break
            else:
                d = unit(lerp(d, radial, 0.85))
            if (B + d * L)[2] < z_ground and d[2] < 0:
                L = (z_ground - B[2]) / d[2]
        if L < 0.0012:
            continue
        short = cls == "S2" or (P["s1_dark"] and cls != "P")
        strip = N_LONG + int(strip_u * N_SHORT) if short else int(strip_u * N_LONG)
        add_spine(g, B - n * 0.0002, d, L, r, cls, sides_of(cls, P), strip, P["tip_r"], P["taper"], broken,
                  rot * TWO_PI)
        counts[cls] += 1
        if cls == "P" and broken is None:
            tips.append((t, B + d * L))

    atlas = make_atlas(P, sites, rng)
    V = np.array(g.v, dtype=np.float64)
    centre = (V.min(axis=0) + V.max(axis=0)) / 2.0
    V -= centre                                      # origin at the bounding-box centre
    dims = V.max(axis=0) - V.min(axis=0)

    # where a carried shell, alga or pebble would rest: on the primary spine tips, in the glb's own frame
    canopy = []
    for lo in range(0, 105, 15):
        sel = [p for (t, p) in tips if lo * DEG <= t < (lo + 15) * DEG]
        if sel:
            a = np.array(sel) - centre
            canopy.append(dict(polar_deg=[lo, lo + 15], tip_radius_m=round(float(np.median(np.hypot(a[:, 0], a[:, 1]))), 5),
                               tip_z_m=round(float(np.median(a[:, 2])), 5)))
    tris = sum(len(f) - 2 for f in g.f)
    info = dict(
        test_diameter_m=round(P["D"], 5), test_height_m=round(H, 5), longest_spine_m=round(P["Lmax"], 5),
        spine_base_radius_m=round(P["r0"], 6), overall_m=[round(float(x), 5) for x in dims],
        triangles=tris, spines=counts,
        rest=dict(
            note="glb frame: origin at the bounding-box centre, +Z up. Cover items sit on the spine tips "
                 "(canopy: median primary-spine tip per band of polar angle from the apex) above the test; "
                 "the animal stands on ground_z.",
            ground_z_m=round(float(V[:, 2].min()), 5), canopy_top_z_m=round(float(V[:, 2].max()), 5),
            test_ambitus_centre_m=[round(float(-c), 5) for c in centre],   # centre of the test at its widest
            test_apex_z_m=round(float(P["H_up"] - centre[2]), 5),
            test_ambitus_radius_m=round(P["D"] / 2, 5),
            canopy=canopy))
    return V, g, atlas, info


def make_material(name, img, roughness):
    mat = bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except Exception:
        pass
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def to_blender(name, V, g, atlas):
    img = bpy.data.images.new(name + "_atlas", ATLAS, ATLAS, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(atlas.ravel())
    img.pack()

    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in V], [], g.f)
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", np.array(g.uv, dtype=np.float32).ravel())
    me.polygons.foreach_set("material_index", np.array(g.m, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(g.f), dtype=bool))
    me.materials.append(make_material(name + "_test", img, 0.85))     # skin: matte
    me.materials.append(make_material(name + "_spines", img, 0.45))   # calcite: slight gloss
    me.update()
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    usage = "usage: blender -b --python gen_heliocidaris_erythrogramma.py -- OUTDIR --count N --seed S [--morph NAME]"
    outdir, count, seed, morph = None, 30, 1, None
    i = 0
    while i < len(argv):
        if argv[i] == "--count":
            count = int(argv[i + 1])
            i += 2
        elif argv[i] == "--seed":
            seed = int(argv[i + 1])
            i += 2
        elif argv[i] == "--morph":       # optional: every individual of one morph, e.g. for a check sheet
            morph = argv[i + 1]
            if morph not in MORPHS:
                raise SystemExit(f"--morph must be one of {', '.join(MORPHS)}")
            i += 2
        elif outdir is None:
            outdir = argv[i]
            i += 1
        else:
            raise SystemExit(usage)
    if outdir is None:
        raise SystemExit(usage)
    return os.path.abspath(outdir), count, seed, morph


def main():
    outdir, count, seed, morph = parse_args()
    os.makedirs(outdir, exist_ok=True)
    for index in range(1, count + 1):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        name = f"{SPECIES}_s{seed:04d}_{index:03d}"
        P = sample_params(seed, index, morph)
        V, g, atlas, info = build_individual(P)
        ob = to_blender(name, V, g, atlas)
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = os.path.join(outdir, name + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True)
        with open(os.path.join(outdir, name + ".json"), "w") as fh:
            json.dump(dict(name=name, file=name + ".glb", params=P, **info), fh, indent=1)
        dims = info["overall_m"]
        print(f"[{SPECIES}] {name}: {P['morph']}, {info['triangles']} triangles, test {P['D'] * 1000:.0f} mm, "
              f"overall {dims[0] * 1000:.0f} x {dims[1] * 1000:.0f} x {dims[2] * 1000:.0f} mm, "
              f"{os.path.getsize(path) / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    main()
