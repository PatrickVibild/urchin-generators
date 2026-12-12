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

Seed 1, 30 animals (as regenerated in round 3): 34,125 to 62,491 triangles (mean 46,087), 1.2 to 2.2 MB
each, test 55 to 103 mm, whole animal 90 to 155 mm wide and 42 to 77 mm high. All 30 re-import as one
mesh with two materials, one UV layer and the origin at the bounding-box centre.

The tables below describe the generator as it is after round 3; what rounds 2 and 3 changed is listed at
the end.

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
| longest primaries / diameter | 0.325 - 0.022 x exposure - 0.7 x (D - 0.072 m) + normal 0.040, cut to 0.20-0.43 and to 33 mm | Goodwin 2020: mean 21.9 mm (0.28), site means 17.0 to 30.6 mm, longest single spine 36.4 mm; centred above 0.28 because the pale fringe in the photos is about 0.28 of the dark core and the core is wider than the test |
| primary base diameter / diameter | 0.0195 + 0.0014 x exposure + normal 0.0017, cut to 0.015-0.0245 | Goodwin 2020: 1.58 mm at 78 mm (0.020) |
| blunt end / base width | 0.36-0.52 (long spines), 0.60-0.85 (short secondaries); the shaft is 0.72 of the base width at 12 % of the length | Goodwin 2020: 0.72 mm against 1.58 mm (0.46); the secondaries' value and the shaft step are fitted to the photos |
| exposure | normal 0 +/- 1: shorter, thicker spines when positive | spine length and thickness vary between populations with wave exposure ([Dix 1970](https://doi.org/10.1080/00288330.1970.9515331), abstract only); the direction is my assumption |
| primaries | 20 meridional rows (2 per ambulacrum, 2 per interambulacrum), (11 + 150 x D) x 0.92-1.22 per interambulacral row, 1.25 times that per ambulacral row; 402-658 in seed 1. Each spine sits 2.2-3.4 degrees of azimuth off its row | row layout from the cleaned test on [WoRMS](https://marinespecies.org/photogallery.php?pic=145720); the count per row is fitted to the photos, no published count found |
| secondaries | 8 rows per interambulacrum, 3 per ambulacrum, 1.1-1.7 times as many per row as primaries. Long ones (0.40-0.85 of a primary, 0.55 of its thickness): 15-40 % on the upper side, rising to 40-75 % from 0.78 of the radius down to the ambitus and below it. The rest are short (0.38-0.88 of the primary beside them, about 0.65 of its thickness) with white ends. 45-75 small spines on the apical disc | fitted to the photos: pale dashes all over the core, and a fringe of separate spines (about 70-90 reach the outline of a real animal, my count on the Tuhua crops) |
| miliary spines | 16-28 per cm2, 0.14-0.30 of a primary | fitted |
| spine length over the body | apex 0.60-0.85 of the ambitus length, rising as (radius / R) to the power 1.6-3.0; short under the body | photos: radial pale dashes over the whole core, no bare or dark patch at the top from any angle |
| direction scatter | 2.5-6 degrees off the surface normal (short secondaries 1.1-1.7 times that, everything 1.5 to 2.5 times that at the apex, the apical disc spines at least 11 degrees), 1-6 broad tufts leaning 4-14 degrees together or apart, 6-29 small tufts of 5-11 degrees radius in 70 % of animals whose spines lean 5-15 degrees in over a point, overall sway 0-6 degrees | photos (fringe spines meet in points) |
| asymmetry | one horizontal axis 0.94-1.0, lean up to 3.5 % of height, three length lobes of 0-5 % around the body, random yaw | round 1 |
| snapped spines | 0-4 % (70 % of animals), 4-10 % (25 %), 10-18 % (5 %) | round 1, widened |
| regrowing spines | 0-5 % (85 % of animals), 5-12 % (15 %): short, thin, pale | not visible at photo resolution; assumed |
| worn flank | 20 % of animals: 30-70 degrees half width, spines 20-50 % shorter, a third snapped | round 1 animal 05 |

## Colour morphs and weights

Weights are the labelled animals per photo, leaving out the turbid Noises photo (46 animals, colour not
readable): Tuhua 45 dark green, Mokohinau 44 (photo 03 khaki, photo 06 between green and khaki), Nordic
2022 13 near black, Nordic 2021 14 dark brown.

| morph | weight | lower shaft | pale part of a fringe spine | short secondary ends | seen in |
|---|---|---|---|---|---|
| green | 0.44 | blackish to dark olive green | olive green to pale grey-green from 6-30 % of the length | white | Tuhua (01, 10), Mokohinau (06) |
| khaki | 0.28 | dark olive to olive khaki | olive khaki to straw from 6-28 % | white | Mokohinau (03, 06) |
| dark | 0.14 | near black | dull olive from 30-65 %, on 25-90 % of spines | off-white, on 45-95 % | Nordic 2022 (04, 07) |
| brown | 0.14 | dark brown | tan from 25-60 %, on 50-95 % of spines | cream, on 60-100 % | Nordic 2021 (05, 08, 09) |

Within a morph every colour is drawn between two ends and jittered, so no two animals share a texture.
Long spines on the upper side carry the pale colour from 15-40 % of their length, and their end goes
65-100 % of the way to white; from 0.80-0.98 of the radius outwards (a soft band 0.06-0.16 wide) they
change to fringe spines, which keep the morph's pale colour and whose last fifth goes only 10-50 % of the
way to white. The test is purple-black with a dull red ring at each primary and a red-brown mouth
membrane. Seed 1 drew 13 green, 7 khaki, 7 dark and 3 brown.

## What changed from round 1 (the five fixed animals) in the first generator pass

The spine and triangle numbers in this list are those of the first generator pass; round 2 changed them.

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

## Checks made in the first generator pass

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

## Round 2

Thirty animals of seed 2 were compared with the real crops at the same animal size in pixels, then at 4x,
in six generate-render-compare passes. Before the changes the generated animals read as evenly streaked,
grassy balls; the real ones are a dark core covered in small pale dots with a separate pale fringe.

Changed:
- Dark core. Lower shafts are darker in every morph (green 0.11-0.22 / 0.16-0.29 / 0.08-0.14 sRGB instead
  of 0.20-0.33 / 0.27-0.39 / 0.13-0.19). Long spines on the upper side are pale only at the end, fringe
  spines along most of their length (two groups of strips in the spine texture, chosen by where the spine
  sits). This split is fitted to the photos; no source says upper and ambital spines differ in colour.
- Dots instead of streaks. Upper spines are shorter (apex 0.38-0.58 instead of 0.50-0.70 of the ambitus
  length, and full length is reached only near the ambitus). The short white-ended secondaries are longer
  (0.38-0.88 instead of 0.18-0.52 of a primary) so their ends reach the top of the coat, there are 1.25-1.9
  times as many per row, they are white only over the last 28-50 %, and they splay more. Short
  secondaries per animal went from 680-1,150 to 790-2,370.
- No dark hole at the top: the secondary rows are no longer thinned inside half the radius (now inside
  0.22 of it), and spines near the apex splay 2 to 3.5 times more, so the ones pointing at the camera
  still show a side.
- Fringe. Long secondaries are concentrated at the ambitus (50-90 % of secondaries there, 8-35 % above),
  primaries are back at the measured thickness (0.0195 x diameter, was 0.018), and the spine length has a
  wider spread (0.20-0.43 of the diameter, sd 0.040, was 0.21-0.41, sd 0.028).
- Wider ranges the photos show: small tufts where fringe spines meet in points (70 % of animals); dark
  animals with few pale ends (down to 25 % of long spines and 45 % of secondaries, was 50 % and 70 %);
  khaki from olive straw to pale straw; green pale ends greyer and lighter (up to 0.80 / 0.84 / 0.74).
- The spine texture has 64 strips instead of 32, still 512 x 256.
- Triangles went from 29-49k to 36-65k, still under the 120k limit.

Checks:
- Determinism: seed 1 animal 002 is byte-identical (glb and json) from a `--count 3` and a `--count 2` run
  and in this folder.
- All 30 glbs of seed 1 re-imported: one mesh, two materials, one UV layer, origin at the bounding-box
  centre, 512 x 256 textures, no emission.
- Seed 2 through the green water volume at 1, 2 and 3 m: dark core, pale dots and fringe stay readable at
  all three, close to the Tuhua and Nordic 2022 photos.
- Both previews were re-rendered from seed 1. In `evechinus_chloroticus_vs_real.png` each generated animal
  now fills 84 % of its tile, as the real ones do (round 1 showed them at a fixed 0.15 m frame, so they
  looked smaller than the real crops). The contact sheet keeps one scale for all (0.20 m per tile).

## Round 3

Thirty animals of seed 3 were compared with the real crops at the same animal size in pixels and at 4x,
in seven generate-render-compare passes (four with all 30 animals, three with 8 to 10). Before the
changes the generated animals read as woolly balls with a blobby white stipple: the spines pointed every
way. In the real crops every pale mark is a radial line. The upper side is dark with short bright dashes
that all point away from the apex, and the fringe is made of separate, fine, olive or straw spines with
dark gaps between them.

Changed:
- Order. Spines stand much closer to the surface normal (2.5-6 degrees instead of 4-9; short secondaries
  1.1-1.7 times that instead of 1.6-2.6; 1.5-2.5 times at the apex instead of 2-3.5). The marks on the
  core are now radial dashes instead of dots pointing every way.
- Fringe. Long secondaries are shorter (0.40-0.85 of a primary, was 0.50-0.95) and fewer at the ambitus
  (40-75 % of secondaries, was 50-90 %), so the primaries stand out one by one past a shorter coat, as
  in the photos, instead of forming a closed brush. A render at 0.1 mm per pixel showed the old fringe
  spines nearly touching, which is why they merged into thick blades at photo resolution.
- Thinner marks. Short secondaries are 0.65 instead of 0.80 of a primary's thickness and more tapered
  (blunt end 0.60-0.85 of the base, was 0.80-1.00); the shaft above the spine base is 0.72 instead of
  0.80 of the base width. The base diameter is still the measured 0.0195 x diameter.
- Brightness. In the photos the dashes on the core are the brightest part and the fringe is duller olive
  or straw; round 2 had it the other way round. Upper-side spine ends now go 65-100 % of the way to white
  (was 45-90 %) and are pale from 15-40 % of their length (was 50-70 %); fringe spines of the green and
  khaki morphs are more olive and darker (green 0.42-0.68 / 0.49-0.72 / 0.30-0.52 sRGB, was 0.55-0.80 /
  0.62-0.84 / 0.48-0.74) and their ends go 10-50 % to white (was 30-80 %). Spines change from the
  upper-side colouring to the fringe colouring only at 0.80-0.98 of the radius (was 0.62-0.86).
- Top of the animal. In a 3/4 view the far upper slope looked bald, because spines seen from behind
  showed only their dark shafts. Upper spines are longer (apex 0.60-0.85 of the ambitus length, was
  0.38-0.58), the secondary rows are thinned only inside 0.10 of the radius (was 0.22), and the apical
  disc carries 45-75 small spines (was 20-37) that stand at least 11 degrees off the normal.
- Rows. How far a spine sits off its meridional row is now sampled per animal (2.2-3.4 degrees for
  primaries) instead of fixed at 3.0.
- Triangles went from 36-65k to 34-62k.

Checks:
- Determinism: seed 1 animal 002 from a `--count 2` run is byte-identical (glb and json) to the one in
  this folder.
- All 30 glbs of seed 1 re-imported: one object, one mesh, two materials, one UV layer, origin at the
  bounding-box centre, 512 x 256 textures, no emission.
- Five animals of seed 3 (green, khaki, brown, two dark) through the green water volume at 1, 2 and 3 m,
  top view, and at 2 m in 3/4 view: dark body, pale radial dashes and separate fringe spines stay
  readable at 1 and 2 m; at 3 m only the blob and the fringe remain.
- Both previews were re-rendered from seed 1 with the same layout as in round 2.

## What still differs

- The generated dashes on the core are still a little thicker and closer together than the real ones, so
  the core of green and khaki animals reads slightly lighter than in the Tuhua and Mokohinau photos.
- The longest real fringes (some Tuhua animals, nearly half the core radius) are at the top of the
  generated range.
- Through my water volume the fringe stays the brightest part of the animal and the dashes on the core
  lose contrast first; in the Tuhua photos the dashes are the brightest part. Whether that is the animal
  or my volume (it scatters more than the water in those photos) is not known.
- That upper-side spines end whitish while fringe spines stay olive or straw is fitted to the photos; no
  source says so. The lengths and shares of the long secondaries are fitted the same way, and no
  measurement of secondary spines was found.
- Brown and dark animals show more and brighter dots in clear water than the Nordic 2021 animals do in
  their turbid photos; how much of that is the water is not known.
- Through my simple water volume the animals come out greener and less blue than the Tuhua photos. That is
  the volume's colour, not checked in Ægir.
- Colours are still calibrated by eye from the reference photos and the handful of web photos of round 1.
- Spines are straight smooth cones with 3 to 5 sides; real ones are faintly ribbed. No tube feet or
  pedicellariae. Lower spines lie on a flat plane, not on uneven rock; under the body some cross each
  other.
- Spine counts per row, the shares of long and short secondaries, miliary density, the regrowing share
  and the tufts are fitted to the photos or assumed; no published counts were found. The direction of the
  wave-exposure effect is assumed.
- Goodwin 2020 and Dix 1970 were not re-read (Dix is paywalled, only the abstract was seen); their numbers
  come from the notes of the five fixed animals and the abstract.
- Seed 1 drew 13 green, 7 khaki, 7 dark and 3 brown against weights of 0.44, 0.28, 0.14 and 0.14, and 5
  animals with a worn flank against a chance of 0.2. Nothing was re-drawn. The seed-1 animals are not the
  round-2 ones: a new sampled parameter shifted the random draws.
- Animals under 42 mm (they live in crevices) and southern animals over 118 mm are not generated.
