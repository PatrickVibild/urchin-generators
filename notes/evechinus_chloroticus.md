# Evechinus chloroticus (kina): generator of bare urchins

Built by `generators/evechinus_chloroticus.py`:

    blender -b --python generators/evechinus_chloroticus.py -- OUTDIR --count N --seed S

It writes `OUTDIR/evechinus_chloroticus_sSSSS_NNN.glb` (NNN from 001) and a `.json` of the same name with
every sampled parameter. Individual NNN of seed S is the same animal whatever `--count` is (checked: two
runs give byte-identical glb and json). This folder holds the 30 animals of seed 1.

Each glb is one mesh object in metres, +Z up, mouth down, lowest spine tips in one plane, origin at the
bounding-box centre. Two Principled BSDF materials with one packed 512 x 256 base-colour texture each:
test (roughness 0.85) and spines (roughness 0.38-0.55). No emission, no baked light. Colours are the in-air
colours; the water tint is left to Ægir. Nothing is held on top: cover items are attached by another tool.

Seed 1, 30 animals: 28,661 to 49,194 triangles (mean 37,952), 1.0 to 1.8 MB each, test 55 to 103 mm,
whole animal 92 to 151 mm wide and 41 to 73 mm high. All 30 re-import as one mesh with two materials,
one UV layer and the origin at the bounding-box centre.

## Where a cover item would rest (json `cover_seat`)

All in the glb frame, metres.
- `test_centre`: centre of the test (the body) at ambitus height.
- `tip_envelope`: list of [angle from +Z in degrees, distance from `test_centre`] for 0, 10 ... 90 degrees:
  the 85th percentile of the long spine tips in that direction. An item held on top sits on this surface.
- `top_tip_z`: highest long spine tip. `ambitus_tip_radius`: horizontal reach of the fringe.
  `rest_plane_z`: the plane the animal stands on.

## The size question

Round 1 used 62 to 125 mm from the fishery range for the whole country. All ten Urchinbot photos are from
north-eastern New Zealand (Tuhua, Mokohinau Islands, Noises, "Nordic"), where kina are smaller than in
the south, so the generator now follows the size-frequency histograms for that region:

- [Shears & Babcock 2004, DOC Science Internal Series 192, fig. 4 (p. 18)](https://dxcprod.doc.govt.nz/globalassets/documents/science-and-technical/dsis192.pdf),
  5 mm classes, animals sitting in the open (open bars), my reading of the figure:
  Leigh and Tawharanui non-reserve about 40 to 85 mm with the mode at 60 to 70 mm; Hahei mode 71 to 75 mm;
  Mokohinau / Poor Knights about 55 to 115 mm, mode 81 to 85 mm; Tuhua about 55 to 110 mm, mode 76 to 85 mm.
  Animals under about 40 mm are in crevices (shaded bars) and the report calls under 40 mm juvenile.
- The same threshold elsewhere: kina move into the open at about 4 cm
  ([Wikipedia](https://en.wikipedia.org/wiki/Evechinus_chloroticus)).
- For comparison, the southern and central populations in the same report average 120 to 127 mm (Gisborne,
  Kapiti), and the fishery works on 60 to 110 mm animals, 100 mm taking 8 to 9 years
  ([MPI plenary, SUR](https://fs.fish.govt.nz/Doc/5651/SUR_06.pdf.ashx)).

Used: 55 % "offshore" animals (Tuhua, Mokohinau), test diameter normal 80 +/- 11 mm cut to 50-118 mm, and
45 % "coastal" animals (Noises, Nordic), normal 64 +/- 9 mm cut to 42-95 mm. The 55/45 split is the share of
labelled animals in the photos from each kind of site. Round 1's 125 mm animal is outside what these sites
show; its 106 mm one is in the upper tail.

The photos themselves give no absolute scale (no object of known size lies beside an animal), so they were
used for proportions only.

## Parameter ranges and sources

| parameter | sampled | source |
|---|---|---|
| test diameter | see above | Shears & Babcock 2004 fig. 4 |
| test height / diameter | normal 0.54 +/- 0.03, cut to 0.47-0.62; 64-70 % of it above the ambitus | 42.3 mm against 78.4 mm, [Goodwin 2020](https://hdl.handle.net/10523/10521) (taken from the round-1 notes, not re-read) |
| longest primaries / diameter | 0.315 - 0.022 x exposure - 0.7 x (D - 0.072 m) + normal 0.028, cut to 0.21-0.41 and to 31 mm | Goodwin 2020: mean 21.9 mm (0.28), site means 17.0 to 30.6 mm, longest single spine 36.4 mm; raised to 0.315 because the fringe in the photos is at least 0.28 of the dark core |
| primary base diameter / diameter | 0.0180 + 0.0014 x exposure + normal 0.0015, cut to 0.014-0.023 | Goodwin 2020: 1.58 mm at 78 mm (0.020); set 10 % thinner because the real spines look finer at detector scale |
| blunt end / base width | 0.36-0.52 (long spines), 0.65-0.88 (short secondaries) | Goodwin 2020: 0.72 mm against 1.58 mm (0.46) |
| exposure | normal 0 +/- 1: shorter, thicker spines when positive | spine length and thickness vary between populations with wave exposure ([Dix 1970](https://doi.org/10.1080/00288330.1970.9515331), abstract only); the direction is my assumption |
| primaries | 20 meridional rows (2 per ambulacrum, 2 per interambulacrum), (11 + 150 x D) x 0.92-1.22 per interambulacral row, 1.25 times that per ambulacral row; 428-646 in seed 1 | row layout from the cleaned test on [WoRMS](https://marinespecies.org/photogallery.php?pic=145720); the count per row is fitted to the photos, no published count found |
| secondaries | 8 rows per interambulacrum, 3 per ambulacrum; 30-55 % of the interambulacral ones are long (0.50-0.95 of a primary), the rest short (0.18-0.52) with white ends | fitted to the photos: about 25 pale marks across the animal |
| miliary spines | 16-28 per cm2, 0.14-0.30 of a primary | fitted |
| spine length over the body | apex 0.50-0.70 of the ambitus length; short under the body | photos (dots on top, long fringe) |
| direction scatter | 4-9 degrees off the surface normal, 1-6 tufts leaning 4-14 degrees together or apart, overall sway 0-6 degrees | photos |
| asymmetry | one horizontal axis 0.94-1.0, lean up to 3.5 % of height, three length lobes of 0-5 % around the body, random yaw | round 1 |
| snapped spines | 0-4 % (70 % of animals), 4-10 % (25 %), 10-18 % (5 %) | round 1, widened |
| regrowing spines | 0-5 % (85 % of animals), 5-12 % (15 %): short, thin, pale | not visible at photo resolution; assumed |
| worn flank | 20 % of animals: 30-70 degrees half width, spines 20-50 % shorter, a third snapped | round 1 animal 05 |

## Colour morphs and weights

Weights are the labelled animals per photo, leaving out the turbid Noises photo (46 animals, colour not
readable): Tuhua 45 dark green, Mokohinau 44 (photo 03 khaki, photo 06 between green and khaki), Nordic
2022 13 near black, Nordic 2021 14 dark brown.

| morph | weight | lower shaft | rest of a long spine | short secondary ends | seen in |
|---|---|---|---|---|---|
| green | 0.44 | dark olive green | pale grey-green from 10-34 % of the length | white | Tuhua (01, 10), Mokohinau (06) |
| khaki | 0.28 | olive khaki | pale straw from 8-30 % | white | Mokohinau (03) |
| dark | 0.14 | blackish green | dull olive from 30-65 %, on 50-90 % of spines | off-white, on 70-95 % | Nordic 2022 (04, 07) |
| brown | 0.14 | dark red-brown | tan from 28-62 %, on 60-95 % of spines | cream | Nordic 2021 (05, 08, 09) |

Within a morph every colour is drawn between two ends and jittered, so no two animals share a texture.
The last fifth of a long spine goes 30-80 % of the way to white. The test is purple-black with a dull red
ring at each primary and a red-brown mouth membrane, as in round 1. Seed 1 drew 11 green, 11 khaki, 4 dark
and 4 brown.

## What changed from round 1

- A generator instead of five fixed animals: every parameter is sampled, the json records it.
- Bare animals only: no shell, kelp, alga or pebbles; `cover_seat` in the json says where they would go.
- Sizes follow north-eastern populations (42-118 mm) instead of 62-125 mm.
- The spine coat was rebuilt against 4x zooms of the real animals. Round 1 had about 300-420 primaries and
  half of 700-1,000 secondaries nearly as long, all dark with pale ends. Now there are 430-650 primaries plus
  300-680 long secondaries that are thin (primaries about 1.4 mm at the base), pale along most of their length
  and scattered 2.4-3.2 degrees off their rows so they no longer stack into 20 thick rays; this gives the finer,
  denser fringe. Under them 680-1,150 short blunt white-ended secondaries and 1,300-5,400 miliaries on a dark
  test give the dark core stippled with white.
- Spines also cover the apical disc, so the top has no bare spot.
- Spines are 3- to 5-sided (3 to 25 triangles each) instead of 3- to 6-sided, textures are 512 x 256 instead
  of 1024 x 512 for the test; triangles went from 37-56k to 29-49k with about twice as many spines.

## Checks made

- Eight generate-render-compare rounds on seeds 11 to 16 (30 animals for seeds 11, 15 and 16, 12 to 16 for
  the others), each compared with the real crops at the same pixel size (about 1 mm per pixel), four of
  them also with 4x zooms. Fixed in turn: bare apex, secondaries too long (uniform grassy ball),
  spines stacking along the rows, spines too thick and too dark, pale colour too yellow, white stipple
  missing, spines over 31 mm.
- Six animals through a green absorbing and scattering volume at 1, 2 and 3 m: dark blue-green body, paler
  fringe and pale dots stay readable at all three distances, like the Tuhua and Nordic photos.
- `previews/evechinus_chloroticus_sheet.png`: all 30, top and 3/4, same scale (0.20 m across each tile).
- `previews/evechinus_chloroticus_vs_real.png`: 18 real animals, 18 generated in white light at the same
  pixel size, 6 generated through 2 m of water.

## What still differs

- The white stipple is weaker than in the real photos, where the core carries crisp white dashes; in the
  renders the dots are there but smaller and lower in contrast, most of all on the khaki animals.
- The pale part of the real spines looks nearly white in the Tuhua photos. The model's is pale olive or
  straw; how much of the difference is the water and the camera is not known. Colours are still calibrated
  by eye from a handful of web photos, as in round 1.
- Khaki animals through water come out brighter than any animal in the deeper photos; they match only the
  sunlit Mokohinau photo.
- Spines are straight smooth cones with 3 to 5 sides; real ones are faintly ribbed. No tube feet or
  pedicellariae. Lower spines lie on a flat plane, not on uneven rock.
- Spine counts per row, the share of long secondaries, miliary density and the regrowing share are fitted to
  the photos or assumed; no published counts were found. The direction of the wave-exposure effect is
  assumed.
- Goodwin 2020 and Dix 1970 were not re-read this round (Dix is paywalled, only the abstract was seen);
  their numbers come from the round-1 notes and the abstract.
- Seed 1 drew fewer green and more khaki animals than the weights (11 and 11 of 30 against 0.44 and 0.28).
  That is sampling noise in 30 draws; nothing was re-drawn to fix it.
- Animals under 42 mm (they live in crevices) and southern animals over 118 mm are not generated.
