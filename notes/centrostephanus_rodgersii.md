# Centrostephanus rodgersii (long-spined sea urchin): generator, rounds 1 to 3

    blender -b --python generators/centrostephanus_rodgersii.py -- OUTDIR --count N --seed S [--start K]

Writes `OUTDIR/centrostephanus_rodgersii_sSSSS_NNN.glb` and `.json` for NNN = K .. K+N-1 (K defaults to 1).
Individual NNN of seed S depends only on (S, NNN), so sets can be extended or built in parallel. Two runs of
seed 1 gave byte-identical glb and json files. 30 urchins build in about 8 s.

This folder holds seed 1, individuals 001-030, built with the round-3 generator (89 MB; 1.7-5.1 MB per glb,
almost all of it mesh; 37,179-111,999 triangles, median 66,200). The tables below describe the round-3
generator; what rounds 2 and 3 changed is further down.

Each glb: one mesh object, metres, +Z up, mouth down, origin at the bounding-box centre, lowest spine tips on
z = -height/2, true in-air colours, Principled BSDF only, one packed 512 px atlas (top half test, bottom half
spine strips), one UV map, two material slots that differ only in roughness (0.85 for the test and the short
fur spines, 0.45-0.60 for the long spines). Bare animal: no kelp, shells or other cover.

## The size question, resolved

The round-1 twins (canopy 17-27 cm) were suspected of being too large, because the tape in photos 04 and 08
suggested 12-15 cm. They were about right.

- Measured animals: Smith, Flukes & Keane 2024 measured test diameter (TD) and test-plus-spine diameter of 211
  animals from Fortescue Bay, Tasmania with callipers (data: doi 10.25959/7BHW-2D70, file `FB_TD_SC.csv`;
  paper: Marine and Freshwater Research 75, MF23189). I downloaded the file and refitted it:
  - TD 24-139 mm, median 79 mm; canopy 71-275 mm, median 205 mm.
  - Canopy = -287.9 + 112.6 ln(TD) mm, residual sd 17 mm (the paper's own fit, R2 0.87).
  - For TD >= 60 mm (175 animals): centre-to-tip radius = TD/2 + L with L = 41.4 mm + 0.247 TD, residual sd
    8.8 mm. So L is 56 mm at TD 60 (0.94 TD) and 66 mm at TD 100-120 (0.55-0.65 TD): bigger animals have
    relatively shorter spines.
- Photos: where the tape lies at the animal's own distance the canopy is about 21 cm (photo 06, tape across
  the spines, 10 cm between labels = 263 px, canopy 545 px) and 18-21 cm (photo 07, tape beside the animals).
  In photos 04 and 08 the tape lies on top of the boulder and the animal sits lower in the gap, so the
  earlier 12-15 cm reading was too small.
- The generator draws L from the regression. Over the 30 urchins of seed 1 the built canopy minus the
  regression is -6 mm on average, sd 18 mm (data: sd 17 mm).

## Parameter ranges

| parameter | range | source |
|---|---|---|
| test diameter | normal, mean 85 mm, sd 16 mm, clipped to 52-132 mm | Fortescue Bay adults (TD >= 60: mean 87, sd 16). Emergent animals only: below about 50-70 mm they hide in crevices (Smith et al. 2024) |
| longest spine L | 41.4 mm + 0.247 TD + normal(0, 8.8 mm), capped at 92 mm | calliper regression above |
| test height / diameter | 0.461 - 0.000515 TD[mm] + normal(0, 0.037), clipped to 0.32-0.51 (seed 1: 0.32-0.48, mean 0.42) | callipers, 420 animals of 74-118 mm TD from St Helens, Tasmania (Ling, IMAS data, see round 3): mean 0.412, sd 0.038, 1st-99th percentile 0.32-0.51 |
| primary spine base radius | (0.32 mm + 0.0060 TD) x 0.85-1.15, i.e. 0.5-1.3 mm (seed 1: 0.59-1.07 mm) | shaft width measured in photos 01 and 08: 1.2-1.5 mm at half length, blur included. Thinner than the "4 mm at the base" quoted in round 1 |
| spine taper | radius at half length 0.80-0.94 of the base, 0.48-0.62 at 90 %, then a point | photos 01 and 08: even needles with a fine tip |
| fringe raggedness | full spines are 1 - s x beta(4.4 m, 4.4 (1 - m)) of L, with s = 0.10-0.45 and m = 0.15-0.50 (m 0.15: nearly all spines near full length; m 0.5: as many short as long) | photo 06 has an even brush, photos 01, 02 and 08 single needles standing out |
| primaries | two columns per interambulacrum ((9 + 135 TD[m]) x 0.78-1.0 sockets each, +-1), one to three pairs of shorter outer columns (the second from 62-78 mm TD, the third from 95-108 mm), two columns of thinner spines (0.74 radius, 0.72-1.0 length) per ambulacrum: 420-920 spines in seed 1 | bare-test photo and family anatomy, as in round 1; counts set so the ring coverage matches the photos with the thinner spines (see round 2) |
| middle-order spines | 200-760 x (TD/85)^1.5, length 0.36-0.84 L, radius 0.52-0.68 of a primary, same needle taper | photos: thin needles between the long ones; few in photo 01, many in photo 08 |
| fur (short secondary spines) | 11,500-16,000 x (TD/85)^1.6, length 0.08-0.32 L, radius 0.62-0.85 of a primary, matte | photos: solid black core about half the canopy width |
| pose | direction between surface normal and body-centre ray (weight 0.35-0.65), jitter 0.025-0.065. Upward lift -0.08 to 0.22 for 75 % of animals, 0.22-0.45 (upper spines raised) for 25 % | photos 04 and 09: animals with the upper spines raised towards the camera |
| bunching | 70 % of animals: 0-25 loose bunches (strength 0.25-0.75, radius 11-22 deg, from tips that meet to nearly parallel spines). 30 %: tufted, 28-60 bunches (strength 0.60-0.95, radius 9-15 deg) so nearly every spine leans into a pointed tuft | loose: photos 06 and 08; tufted: photos 01 and 09 |
| asymmetry | test squashed up to 2.5 % per axis, spines up to 14 % longer on one side, 30 % of animals lean to one side (0.12-0.36) | photos 05, 07, 08 |
| broken spines | 1-18 % snapped to 35-78 % length with a blunt end (beta(1.3, 4): most animals few) | photos; round 1 |
| regrowing spines | 2-10 % short, thin and pointed | round 1 |
| dented flank | 10 % of animals: one flank (half width 17-34 deg) with spines down to 45-75 % length at its centre, fading out towards the crown | uneven outlines in photos 05, 07, 08; round 3 made it rarer and shallower |
| spine roughness | 0.45-0.60 | brief (calcite, slightly glossy) |

Spines below the body are swung up until their tips rest on the ground plane, so the animal sits flat.

## Colour morphs and weights

Every animal in the ten photos reads as black; photo 01 (flash) shows a faint purple, photo 08 a blue-black.
The sources describe dark purple to black spines with a green or turquoise sheen in strong light and a red
sheen down the shaft (Museums Victoria, Reef Life Survey), and a deep red to black skin (Australian Museum).
A morph here is which spine tint dominates; each spine draws its own tint from the animal's mix.

| morph | weight | spine mix |
|---|---|---|
| purple_black | 0.58 | 72-92 % purple-black (26, 18, 30) |
| black | 0.24 | 65-90 % neutral blue-black (17, 16, 20) |
| maroon_cast | 0.11 | 25-45 % dark maroon (41, 19, 24), rest purple-black |
| teal_cast | 0.07 | 18-35 % teal-black (15, 25, 29), rest purple-black |

Seed 1 drew 20 / 8 / 2 / 0. All four are 1-3 % reflectance, so the difference is a tint, not a new look.
The tint is on the long and middle spines; of the short fur spines only 30 % of the maroon and teal share
keep it, because the core reads as black in every photo. Spine brightness varies 0.8-1.2 per animal and
0.74-1.34 per spine. Spine tips have no colour of their own in this species: they are the shaft colour x
0.70-0.95 with a trace of red. Skin: dark red (44, 16, 17) to almost black (22, 12, 15), uniform draw.

## The json next to each glb

`parameters`: every value sampled above. `built`: triangles, bbox size, canopy diameter, spine counts, and
`rest` for the tool that attaches cover items (glb coordinates, metres):
- `ground_z`, `test_centre`, `test_radius`, `test_top_z`
- `canopy`: `radius` and `top_z` of the long spine tips of the upper body (97th percentile)
- `core`: the same for the tips of the short fur spines, the solid black part. In photo 03 the debris sits
  down among the spines at about this level, not on the outer tips.

## What generator round 1 changed against the five fixed twins

- Fixed individuals became sampled ones; sizes and spine lengths follow measured animals.
- Denser, finer fringe: more primary columns, longer ambulacral spines, a new middle order of thin needles,
  slower taper. The twins had 270-500 primaries; generator round 1 had 370-740 plus 230-930 middle-order
  spines.
- Uniform dark core: 5,600-25,700 short spines (twins: 2,600-5,200), now matte, so the centre no longer
  shows a pale sheen under light from above.
- Spines bunch into loose bundles with converging tips.
- No kelp. Atlas 512 px instead of 1024. One UV per vertex, so the files stay small for the spine count.
- Triangles 33,463-111,998 (median 66,000); the fur count is cut to keep every animal under 112,000.

## Checks in generator round 1

- Four build-render-compare rounds of 30 (seeds 11, 12, 13, then seed 1). Round 1 was a fuzzy ball with a
  hairy fringe: thicker primaries, shorter fur, fewer middle-order spines. Round 2 had too few, wedge-shaped
  needles: slower taper, more columns. Round 3: smaller core, less ragged fringe. Final: matte fur.
- All 30 glbs re-imported into an empty Blender scene: one mesh object each, one UV map, two materials, one
  512 px image, bounding box symmetric about the origin.
- Four animals through a green absorbing and scattering water volume at 1, 2 and 3 m (bottom two rows of
  `previews/centrostephanus_rodgersii_vs_real.png`).

## Round 2

Method: 30 urchins of seed 2, rendered top and 3/4, compared with native-resolution crops of photos 01, 02,
04-09 at the same canopy pixel size. Besides looking, I measured ring coverage in the top views: the share of
each ring around the animal's centre that is dark, with the radius as a fraction of the canopy radius
(renders scaled to a 170 px canopy radius and blurred 0.8 px, like photos 01 and 08).

| | solid core / canopy | dark share at 60-70 % | 70-80 % | 80-90 % | 90-100 % of the radius |
|---|---|---|---|---|---|
| photo 01 | 0.60 | 0.74 | 0.45 | 0.20 | 0.07 |
| photo 08 | 0.49 | 0.52 | 0.31 | 0.15 | 0.08 |
| photo 09, right animal | 0.63 | 0.81 | 0.61 | 0.35 | 0.16 |
| photo 02, top animal | 0.59 | 0.62 | 0.29 | 0.11 | 0.07 |
| round-1 generator, seed 2, mean | 0.61 | 0.73 | 0.49 | 0.27 | 0.10 |
| round-2 generator, seed 1, mean | 0.61 | 0.72 | 0.50 | 0.30 | 0.11 |
| round-2 generator, seed 1, range | 0.54-0.69 | 0.42-0.94 | 0.31-0.68 | 0.19-0.48 | 0.08-0.16 |
| round-3 generator, seed 1, mean | 0.62 | 0.72 | 0.49 | 0.28 | 0.10 |
| round-3 generator, seed 1, range | 0.53-0.71 | 0.43-0.96 | 0.29-0.77 | 0.17-0.44 | 0.07-0.14 |

So the core size and the amount of fringe were already right after round 1. What differed was how the
fringe is built: at 3 px/mm the round-1 spines were broad tapering blades, the real ones thin even needles.

What changed (four build-render-compare passes on seed 2, then seed 1 rebuilt):

1. Thinner primaries: base radius (0.32 mm + 0.0060 TD) instead of (0.40 mm + 0.0086 TD), about 25 % thinner
   at 85 mm TD, and a slower taper (still half the base radius at 90 % of the length). More of them, so the
   coverage stays the same: 9 + 135 TD sockets per column instead of 7 + 110 TD, a third pair of outer
   columns in animals above 90-100 mm, every animal has at least one outer pair, ambulacral spines 0.72-1.0
   of full length instead of 0.68-0.95. Seed 1 now has 460-1,020 primaries (round 1: 370-740).
2. Middle-order spines are needles too (they were plain cones), and their count ranges wider (200-760 at
   85 mm TD instead of 300-620), because photo 01 has few and photo 08 many.
3. Bunching covers both kinds seen: loose bunches now range from tips that meet to nearly parallel spines,
   and 30 % of animals are tufted like photos 01 and 09.
4. 25 % of animals hold the upper spines raised.
5. Smoother fringes are possible (spread from 0.10 instead of 0.18, jitter 0.025-0.065 instead of
   0.035-0.075), as in photo 08.
6. Black core: the short fur spines are mostly purple-black whatever the morph, and the skin is darker, so
   the red-brown core of the round-1 maroon animals and the red specks between the fur are gone.
7. Triangles: primaries have 5 sides (ambulacral 4), middle-order spines 3 sides and 3 rings.

Checks: seed 2 built twice and seed 1 rebuilt to a temp folder, all files byte-identical; `--start` gives
the same file as the full run; all 30 seed-1 glbs re-imported into an empty scene (one mesh object, one UV
map, two materials, one 512 px image, bounding box symmetric about the origin); four animals through the
green water volume at 1, 2 and 3 m (bottom two rows of the vs_real sheet).

## Round 3

Method: 30 urchins of seed 3 with the round-2 generator, then five build-render-compare passes on seed 3,
then seed 1 rebuilt. Besides the ring coverage of round 2 I counted the dark runs on rings at 70, 80 and
90 % of the canopy radius (how many spines cross and how wide they are), and rendered animals on a plane of
30 % albedo under soft light to compare brightness and dome height with the photos.

What changed:

1. Test height is measured now, and the test is flatter. Ling's calliper data from St Helens (420 animals
   with test diameter and test height, 74-118 mm TD) give height / diameter 0.412 on average, sd 0.038,
   falling slightly with size: 0.461 - 0.000515 TD[mm], residual sd 0.037. Rounds 1 and 2 used 0.46-0.56,
   which was a guess. Seed 1 tests are now 24-58 mm high; the animal with spines is 77-129 mm high.
2. No more notch through the crown. Round 1 gave 18 % of animals a sector of spines at 25-55 % length that
   ran over the apex, so the outline was heart-shaped from above and had a V at the top in 3/4 views (on
   the round-2 sheet: 002, 018, 025). No photo shows that. It is now a dent on one flank: 10 % of animals,
   spines down to 45-75 % length, fading out towards the crown (seed 1: 003, 014).
3. Fringe make-up varies more: the share of spines near full length is sampled (m = 0.15-0.50, it was fixed
   at 0.27) and the spread goes to 0.45. Primary sockets per column are x 0.78-1.0 and the third pair of
   outer columns starts later, so seed 1 has 420-920 primaries (round 2: 460-1,020).

Seed 1 of round 3: tufted 001, 007, 011, 019, 024, 025; upper spines raised 005, 009, 010, 028; leaning 15
of 30 (expected 9).

What I tested and did not change:

- Brightness. On a 30 % albedo plane the core of one animal is 2 % as bright as the plane seen from above
  and 4 % in the 3/4 view. In five photos the core is 4-13 % as bright as the rock next to it, veil
  included. So the generated animal is not too bright; the grey sheen on the contact sheet comes from its
  hard sun.
- Dome height. The animal with spines is 0.48 as high as wide on average in seed 1 (0.53 with the round-2
  test height), about a hemisphere; the side-on animals in photos 04 and 07 are half discs too.
- Fringe density. Spines crossing the rings (canopy radius scaled to 170 px):

  | | 70 % of the radius | 80 % | 90 % |
  |---|---|---|---|
  | photo 01 | 53 runs, 64 % dark | 67, 34 % | 56, 14 % |
  | photo 08 | 64, 40 % | 62, 25 % | 28, 9 % |
  | photo 09, right animal | 34, 70 % | 58, 46 % | 60, 23 % |
  | photo 02, top animal | 44, 42 % | 32, 16 % | 21, 7 % |
  | round 3, seed 1, mean | 54, 59 % | 65, 39 % | 56, 18 % |
  | round 3, seed 1, range | 31-70, 35-86 % | 48-82, 22-65 % | 37-75, 12-27 % |

  The generator sits on photos 01 and 09 and does not reach the thin outer fringe of photos 02 and 08.
  Three changes aimed at that did not move the measured profile and are not in the generator: a short
  fringe with a few long needles (it made the measured core bigger, because the canopy radius is then
  read at the short fringe), shorter and fewer middle-order spines, and shorter spines below the ambitus.
  Fewer primaries (item 3 above) did not move it either and is kept for the variety only. Across the 30
  animals of one seed-3 pass the profile follows spine length relative to the test (correlation -0.70
  with the dark share at 80-90 %) and test diameter (+0.67). Photo 02 is motion-blurred, which removes thin tips, so I did not chase it further.
- Animals pressed against a rock face (photos 04, 07, 08). I built a variant whose spines fold along one or
  two faces and took it out again: without the rock the folded spines show as a flat cross-hatched panel,
  and a rigid urchin placed into a crevice in the scene gives the same fan, because the rock hides the
  rest.
- Sizes outside Tasmania. The NSW survey (MF23212) states only that animals are smaller in barrens than in
  the nearshore mosaic and gives no diameters in the text I could read; the New Zealand morphometrics
  paper (Pecorino et al. 2012) is behind a paywall, its abstract says morphometrics do not differ from
  Tasmania. The size ranges stay as in round 1.

Checks: seed 1 built twice, all 60 files byte-identical; `--start 17 --count 2` gives the same files as the
full run; all 30 glbs re-imported into an empty scene (one mesh object, one UV map, two materials, one
512 px image, bounding box symmetric about the origin); four animals through the green water volume at 1,
2 and 3 m (bottom two rows of the vs_real sheet).

## What still differs

- The thin outer fringe of photos 02 and 08 (7-9 % dark at 90 % of the radius; generator 12-27 %), see
  round 3.
- Spine thickness is read off photos at 1.6 px/mm, so it carries the blur of the photos. No calliper data
  for spine width was found; the "4 mm at the base, 1 mm at the tip" quoted in the twin notes is about
  twice the 1.2-2.9 mm base diameter used here (1.9 mm at 85 mm TD).
- The built canopy is 6 mm (3 %) below the calliper regression on average, within its 17 mm scatter.
- The shares of tufted (30 %), raised (25 %) and dented (10 %) animals come from ten photos.
- Through my simple water volume the animal comes out a lighter, flatter green than the near-black animals
  in the photos. The spine colours are already 1-3 % reflectance, so this is the veil of the check setup
  (camera 1-3 m away under strong scattered light), not something the asset can fix. Worth a look in Ægir.
- Size and test height come from Tasmanian sites (Fortescue Bay, St Helens). Barrens animals are reported
  to be smaller and to differ in spine length from those in kelp (Ling & Johnson 2009, abstract only
  read); no NSW or New Zealand diameters were found. No juveniles below 52 mm.
- No iridescence, only flat tints. Not visible in any Urchinbot photo.
- Spines are straight and rigid, one pose per individual. Animals wedged in a crevice with spines pressed
  flat on one side (photos 04, 07) are scene placement.
- Fur spines are three-sided cones without relief, thorn rings are colour only, snapped spines have a flat
  cap. No tube feet, pedicellariae or anal sac.
- Base colours are from web flash photos and museum specimens (twin round), not measured.

## Sources

- Smith, Flukes & Keane 2024, data: https://doi.org/10.25959/7BHW-2D70
  (https://data.imas.utas.edu.au/attachments/bcccb39e-60c0-4664-83f3-f840c13ea212/FB_TD_SC.csv);
  paper: https://connectsci.au/mf/article-split/75/3/MF23189/61144/The-risky-nightlife-of-undersized-sea-urchins
- Ling & Johnson 2009, MEPS 374: https://int-res.com/abstracts/meps/v374/p113-125
- Ling, biometrics of kelp-bed and barrens animals, eastern Tasmania (IMAS, CC BY-SA 2.5 AU):
  https://metadata.imas.utas.edu.au/geonetwork/srv/api/records/bd5f4650-7318-11dd-babd-00188b4c0af8
  (https://data.imas.utas.edu.au/attachments/bd5f4650-7318-11dd-babd-00188b4c0af8/Centrostephanus_biometrics_kelp_vs_barrens_urch.xls)
- NSW survey, sizes by habitat stated without numbers: https://connectsci.au/mf/article-split/75/16/MF23212/61152/Abundance-size-and-biomass-of-long-spined-sea
- Pecorino, Lamare & Barker 2012, abstract only: https://connectsci.au/mf/article/63/7/624/59391/Growth-morphometrics-and-size-structure-of-the
- https://collections.museumsvictoria.com.au/species/14247
- https://australian.museum/learn/animals/sea-stars/spiny-sea-urchin/
- https://reeflifesurvey.com/species/centrostephanus-rodgersii/
- Twin notes: first-round notes, not included in this repo
- Photos: Urchinbot, https://doi.org/10.5281/zenodo.16060266
