# Heliocidaris erythrogramma (purple urchin): generator of bare individuals

`generators/heliocidaris_erythrogramma.py`, run as

    blender -b --python generators/heliocidaris_erythrogramma.py -- OUTDIR --count N --seed S [--morph NAME]

writes `OUTDIR/heliocidaris_erythrogramma_sSSSS_NNN.glb` (NNN = 001..N) and a `.json` beside each.
This folder holds seed 1, 30 individuals. Blender 5.2.2.

**Rounds 2 and 3 changed the spines, the sizes, the morph draw and most ranges.** Everything down to the
heading "Round 2" describes round 1, and the Round 2 section describes round 2. Where they differ, the
Round 3 section at the end is what the generator does now, and the glbs in this folder are the round 3 ones.

- Deterministic: a second run of seed 1 gave 60 byte-identical files. Individual NNN of a seed is the
  same animal whatever `--count` is.
- Bare animals only: no shells, algae or rubble. One mesh object, two materials (skin roughness 0.85,
  spines 0.45, Principled, no metal, no emission), one generated 1024 px atlas, UVs on every part.
- Metres, +Z up, mouth down, origin at the bounding-box centre, lowest spine tips on one plane.
- `--morph NAME` is an extra I added: it forces every individual to one morph, for check sheets.
- Seed 1: 28,407 to 112,869 triangles (mean 59,043), 1.8 to 5.6 MB per glb, 93 MB in total.
  The short-spine count is cut back per individual so that no glb passes 120,000 triangles.

## What the json holds

`params` is every sampled value (below). Next to it: test diameter and height, longest spine, spine base
radius, overall size, triangle count, spine counts per order with the number snapped and regrowing, and
`rest`, the places a cover item can sit, all in the glb's own frame:

- `ground_z_m` and `canopy_top_z_m`: lowest and highest point.
- `test_ambitus_centre_m`, `test_apex_z_m`, `test_ambitus_radius_m`: where the test is under the spines.
- `canopy`: median primary-spine tip radius and height for each 15 degree band of polar angle from the
  apex (0 to 105 degrees). A shell held on the back rests on the first three or four bands.

## The size question

Round one built tests of 46 to 82 mm (92 to 149 mm over the spines) from the literature maximum. The
photos say the Port Phillip Bay animals are smaller, so the generator now follows the photos.

Evidence. Five of the ten photos (01 to 05, all Port Phillip Bay) have a transect tape lying on the
bottom. I read the centimetre marks: 35.5, 34.5, 38.0, 41.6 and 36.6 px per cm. Fourteen animals that
are whole and bare enough to measure span 55 to 101 mm from spine tip to spine tip, mean 73 mm. These
are diameters taken by eye, good to about 10 %. The test is hidden under the spines in every photo, so
test diameter is inferred, not measured: with the longest spine at 0.3 to 0.5 of the test, 55 to 101 mm
overall means a test of roughly 30 to 60 mm.

The literature gives only the upper end: test generally under 90 mm, Tasmanian animals to 125 mm
([fish.gov.au 2023](https://fish.gov.au/Archived-Reports/2023/Shortspined%20Sea%20Urchin%20(2023).pdf)),
test to 90 mm and spines to 30 mm
([SURG](https://www.surg.org.au/species/heliocidaris-erythrogramma-valenciennes-1846/)), 9 cm
([Reef Life Survey](https://reeflifesurvey.com/species/heliocidaris-erythrogramma/)), 11 cm
([Australian Museum](https://australian.museum/learn/animals/sea-stars/purple-sea-urchin/)), 14 cm
([NSW DPI](https://www.dpi.nsw.gov.au/fishing/fish-species/species-list/purple-sea-urchin)); first
spawning at 4 to 5 cm ([MF9770509](https://www.publish.csiro.au/MF/MF9770509)). I searched for a
size-frequency table for Port Phillip Bay and did not find one, so the bay sizes rest on the tapes alone.

Result: two size classes.

| Class | Photos | Test diameter | Seed 1 test | Seed 1 overall |
|---|---|---|---|---|
| bay | 01 to 05, 10 | normal, mean 44 mm, sd 7, cut to 30 to 62 (straw morph mean 42, to 58) | 32 to 62 mm | 62 to 103 mm, mean 85 |
| open coast | 06 to 09 | normal, mean 66 mm, sd 9, cut to 50 to 90 | 63 to 81 mm | 99 to 132 mm, mean 114 |

The open-coast photos have no usable scale. Photo 09 has a tape in the frame but at another distance;
it suggests about 13 cm over the spines. Their size is the literature range, not a measurement.

## Parameter ranges

Shape and damage, all morphs:

| Parameter | Range | Source |
|---|---|---|
| Test height / diameter | 0.48 to 0.60 (open coast 0.50 to 0.62) | my estimate for a low-domed regular urchin; no published ratio found |
| Widest point | 0.33 to 0.41 of the test height above the base | my estimate |
| Outline | ellipse 0 to about 4 %, apex off centre, 0.8 % pentagonal | photos |
| Longest spine / test | see morph table, times (46 mm / test)^0.5, so small animals carry relatively longer spines | photos; spines to 30 mm (SURG) |
| Spine length at the apex | 0.50 to 0.75 of the longest | photos |
| Spine to spine length scatter | log sd 0.06 to 0.13 | photos |
| One side longer | 0 to about 12 % | photos |
| Spine direction scatter | 6 to 12 degrees | photos |
| Bunching | spines lean together in clumps by 2 to 9 degrees | photos |
| Sweep | whole canopy swept one way, 0 to about 6 degrees | photos |
| Snapped spines | exponential, mean 4.5 %, at most 20 % of long spines | photos 03, 04 |
| Regrowing spines | exponential, mean 3 %, at most 15 %; short, thin, sharp | my estimate |
| Damaged patch | 15 % of animals: one patch, 55 % snapped and 30 % regrowing inside it | my estimate |

Spine orders (the regular-urchin plan: 5 ambulacra and 5 interambulacra, two primary columns each):

| Order | Where | Length / longest | Sides |
|---|---|---|---|
| Primaries | 20 columns, one per plate | 0.9 to 1.0 | 5 |
| Column secondaries | 30 columns beside them round the widest part | 0.58 to 0.84, times `s1_len` | 4 |
| Scattered secondaries | everywhere above the mouth, densest at the widest part | 0.35 to 0.80 | 3 |
| Short spines | everywhere, densest at the widest part | 0.16 to 0.44 | 3 |

Plate counts (10 to 18 per interambulacral column at a 46 mm test, more on larger tests) are still my
estimate, as in round one: I found no technical description of this species.

Per morph. Spine diameter is at the base, for a 50 mm test, and grows with the square root of test size.

| Morph | Class | Longest spine / test (lo, mode, hi) | Spine diameter | Tip / base | Taper | Scattered secondaries per cm2 | Short spines per cm2 | Laid down the flank |
|---|---|---|---|---|---|---|---|---|
| purple_black | bay | 0.28, 0.36, 0.56 | 0.64 to 1.10 mm | 0.10 to 0.20 | 1.2 to 2.0 | 14 to 28 | 35 to 55 | 0 to 4 degrees |
| red_violet | bay | 0.30, 0.40, 0.56 | 0.72 to 1.20 mm | 0.10 to 0.20 | 1.2 to 2.0 | 12 to 24 | 30 to 50 | 0 to 4 |
| straw_red | bay | 0.36, 0.46, 0.60 | 1.20 to 1.90 mm | 0.12 to 0.28 | 1.4 to 2.4 | 1 to 3 | 22 to 36 | 0 to 3 |
| olive_green | bay | 0.34, 0.44, 0.58 | 0.68 to 1.16 mm | 0.10 to 0.18 | 1.2 to 1.9 | 10 to 20 | 30 to 48 | 0 to 4 |
| mauve_stout | open coast | 0.28, 0.36, 0.46 | 1.60 to 2.60 mm | 0.14 to 0.45 | 1.6 to 3.0 | 2 to 5 | 12 to 22 | 0 to 22 |
| black_stout | open coast | 0.38, 0.46, 0.56 | 1.40 to 2.10 mm | 0.12 to 0.24 | 1.3 to 2.2 | 5 to 10 | 18 to 30 | 0 to 6 |
| pale_lilac | open coast | 0.28, 0.36, 0.46 | 1.80 to 2.70 mm | 0.22 to 0.45 | 1.8 to 3.0 | 2 to 5 | 12 to 22 | 0 to 18 |

Taper 1 is a straight cone, 3 a cylinder with a short tip. A tip above 0.2 of the base gets a blunt end.
Spine thickness is tuned against the photos, not taken from a source. A thin-spined and a thick-spined
form are described for Western Australia (Binks et al. 2011, Invertebrate Biology,
doi 10.1111/j.1744-7410.2011.00228.x); I saw only the citation, not the paper, so it supports the idea
of two forms and nothing more.

## Colour morphs and weights

Colours are in air. Each morph has two end colours for the spines and two for the test; an individual
takes one position between the spine ends and an independent one between the test ends (spine and test
colour vary independently:
[Growns & Ritz 1994](https://publish.csiro.au/mf/MF9940233)), then a brightness factor (log sd 0.12 for
spines, 0.10 for the test). Red skin is commoner in sheltered bays, white on exposed coast
([MF08156](https://www.publish.csiro.au/mf/mf08156)), so the bay morphs have dark red to purple skin and
the two pale-skinned morphs are open coast.

My tally of the 40 labelled animals, by eye: about 24 dark purple-black, 3 red-violet, 4 straw on red,
3 olive-green on red, 3 mauve-brown, 1 black open-coast, 1 pale lilac, 1 I could not place (photo 05,
a pale blurred shape). The weights are flattened a little towards the rare morphs so that a set of 30
usually holds each of them.

| Morph | Weight | Photos | Spines (mid shaft, sRGB) | Tips | Test |
|---|---|---|---|---|---|
| purple_black | 0.50 | 01, 03, 04, part of 02 | violet-black (34, 16, 42) to maroon-purple (52, 20, 40) | same hue, some dull and pale | purple-black to dark red |
| red_violet | 0.10 | 02 | red-violet (84, 26, 58) to crimson-brown (104, 34, 46) | paler rose | dark red |
| straw_red | 0.12 | 02, 05, 10 | straw (170, 150, 100) to olive-straw (140, 140, 84), dark red lower 12 to 40 % | pale straw | dark red, short spines dark red |
| olive_green | 0.08 | 05 | dark olive (64, 80, 46) to (48, 60, 40) | lighter olive | dark red |
| mauve_stout | 0.10 | 07, 08 | mauve-brown (90, 58, 72) to (72, 42, 58) | a little paler | pale lilac-pink |
| black_stout | 0.05 | 09 | black-purple (28, 16, 34) to (38, 18, 34) | same | dark |
| pale_lilac | 0.05 | 06 | pale lilac (174, 136, 166) to (164, 138, 158) | near white | pale lilac |

Seed 1 drew 12 purple_black, 6 straw_red, 5 red_violet, 4 mauve_stout, and 1 each of black_stout,
olive_green and pale_lilac.

## What changed from the five fixed individuals

- Covers are gone (shells, with their geometry, textures and material). The json records where they rest.
- Size follows the tapes: bay tests average 44 mm, not 46 to 82.
- Finer, denser fringe: thin-morph spines are 0.6 to 1.1 mm at the base, down from 1.4 to 1.8, with a
  smaller base flare, and there is a new order of 900 to 3,000 scattered secondaries. Short spines went
  from about 16 to 35 to 55 per cm2. Sides per spine dropped (8/6/4 to 5/4/3/3) to pay for it.
- Uniform dark core: dark morphs have a dark test, dark bosses and dark spine collars, and fracture faces
  are less pale, so the pale specks of round one are gone.
- Straw morph: only the primaries are pale; secondaries are short and dark red, so the long spines stand
  out of a dark red core as in photos 02 and 10.
- Open-coast spines are more cylindrical with blunt ends; the mauve animals no longer carry white silt.
- New: pale_lilac (photo 06, which round one missed) and black_stout (photo 09).
- New variation: bunching, sweep, one side longer, regrowing spines, a damaged patch, test profile.

## Checks

Three rounds of 30 with fresh seeds (101, 102, 103), each as a contact sheet and a sheet beside real
crops at the real crop's pixel count, then five each of straw_red, mauve_stout and pale_lilac (seed 104).

1. Seed 101: spines read as thick cones in a star, red test showing through. Fixed with thinner spines,
   the scattered secondaries, denser short spines, darker tests and collars, smaller bay sizes.
2. Seed 102: white specks on the mauve animals, straw spines too thin and too many. Fixed the colours,
   made straw spines stouter.
3. Seed 103: straw animals read as pale clubs. Made only the primaries pale and toned the mauve down.

All 30 seed-1 glbs re-import as one mesh object, two materials, one UV layer, one 1024 px image.
Water check (my own absorbing and scattering green volume, not Ægir), five animals straight down at 1, 2
and 3 m and oblique at 1 m: the purple and olive morphs go near-black on a green bottom as in the photos,
red-violet goes brown, straw goes yellow-green. Previews:
`../previews/heliocidaris_erythrogramma_sheet.png` and `..._vs_real.png`.

## What still differs

- Bay animals come out about 15 % larger over the spines than I measured (seed 1 mean 85 mm against
  73 mm, range 62 to 103 against 55 to 101). The test sizes are in range; the longest spines are a
  little too long on average.
- Spine thickness is tuned by eye. In the photos a thin spine is about one pixel wide, so the true
  diameter could be off by half either way.
- Some mauve and pale animals show pale flecks near the apex where the damaged patch bares the pale
  test (seed 1 number 023). The real ones show pale test in bands between spine rows, not as flecks.
- Mauve animals in photo 07 have spines lying flatter and more swept than the generator's 22 degrees.
- pale_lilac rests on one photo that shows a fifth of one animal; its shape is borrowed from mauve_stout.
- Open-coast sizes are from the literature, not measured.
- Straw and olive hues are de-tinted from green-cast photos and less certain than the purple.
- No tube feet, no normal map, no relief on the test, as in round one.
- White morphs from the literature are not in the ten photos and are left out.
- The --morph flag and the json layout are my own choices; the other two species' generators may differ.

## Round 2

Seed 1 in this folder is regenerated: 30 glbs, 28,110 to 104,725 triangles (mean 53,541), 1.8 to 5.7 MB
each, 88 MB in total. It drew 12 purple_black, 6 straw_red, 5 red_violet, 4 mauve_stout and 1 each of
black_stout, olive_green and pale_lilac (the morph draw is unchanged, the animals are new). A second run
gave 60 byte-identical files, and `--count 3` gives the same first three. All 30 re-import as one mesh
object with two materials, one UV layer and one 1024 px image.

### The biggest mismatch: a jagged ball where the real animal is a dark core in a halo of needles

I measured it. For each animal I took the mean darkness in rings round its centre (0 = the bottom,
1 = the darkest part of the animal) and read off the radius where it falls to 0.70, 0.50, 0.30 and 0.15.
The same code ran on the real photos (tape scale) and on my renders in green water at 1 m.

| | r70 / r15 | r50 / r15 | r30 / r15 | Diameter at 0.15 |
|---|---|---|---|---|
| Real, five clean bay animals (photos 01, 03) | 0.53 to 0.75, mean 0.63 | 0.71 | 0.83 | 54 to 100 mm, mean 73 |
| Round 1 generator, seed 2, dark morphs | 0.83 | 0.88 | 0.94 | mean 65 mm |
| Round 2 generator, seed 1, dark morphs | 0.74 | 0.82 | 0.91 | mean 71 mm |

So in round 1 the solid core took 83 % of the visible radius and the fringe was a thin, ragged rim of
cone-shaped spines of every length. Real animals have a smaller solid core and a long, even halo of
needles. Round 2 seeds 2 and 5 gave 0.76 and 0.75. The real figure is flattered a little by the animal's
shadow and by haze, which widen r15, so I did not push the generator all the way to 0.63.

What I changed to get there:

- Spines are needles: they hold their width and narrow to a point over the last third (taper 2.4 to 4.2
  on the thin morphs, was 1.2 to 2.0, a near-straight cone).
- Thin-morph primaries are finer: 0.40 to 1.00 mm at the base for a 50 mm test (was 0.64 to 1.10).
  Seed 1 has 0.36 to 0.91 mm. At the photos' 0.26 mm per pixel the real needles are 1.5 to 3 pixels wide.
- Two layers instead of a spread of lengths. The short coat (scattered secondaries and short spines) is
  0.12 to 0.28 of the longest spine and keeps its own thickness, so it still hides the test. The fringe
  is the primaries, the column secondaries (0.45 to 1.0 of the primaries, per animal) and a share of
  5 to 35 % of the scattered secondaries that are long. One animal has a sparse fringe, the next a comb.
- Spines stand straighter: direction scatter 3 to 7 degrees (was 6 to 12), tufts 0.5 to 5 degrees
  (was 2 to 9), spine-to-spine length scatter log sd 0.04 to 0.10 (was 0.06 to 0.13).
- Primaries have 4 sides and column secondaries 3 on the thin morphs (were 5 and 4).

### The size question, again

Round 1 said the bay animals came out 15 % too large. That compared the generated bounding box with
real diameters taken by eye, and the box is set by a few outlying spines. On the darkness measure above
the round 1 animals were too small (65 mm against 73 mm) and round 2 is at 71 mm. On the five real
animals the by-eye diameters of round 1 (mean 71 mm) and the darkness diameters (mean 73 mm) agree.

The visible fringe on the five real animals is 9 to 17 mm long and does not grow with the core (core
radius 14 to 33 mm). So spine length is close to constant across sizes, and the generator now scales
longest spine / test as (46 mm / test) to the power 0.8 (was 0.5), capped at 32 mm (spines to 30 mm,
SURG). Seed 1: bay tests 27 to 61 mm, longest spine 15 to 28 mm, 63 to 107 mm over the spines (mean 86,
bounding box). Open coast: tests 63 to 81 mm, longest spine 18 to 30 mm, 102 to 131 mm over the spines.
The test is still hidden in every photo, so test diameter stays inferred: I assume the solid core is the
test plus about a fifth, which is what the generator's own renders give.

### Current ranges (replace the round 1 tables where they differ)

Bay test diameter: normal, mean 41 mm, sd 8, cut to 24 to 62 (was 44, 7, 30 to 62). Straw 36, 6, 24 to
52. Olive 45, 8, 30 to 62. Open coast 66, 9, 50 to 90 as before; black_stout 58, 9, 42 to 80.

| Morph | Longest spine / test at 46 mm (lo, mode, hi) | Primary diameter at a 50 mm test | Taper | Tip / base | Coat / longest | Column secondaries / primaries | Scattered per cm2 | Short per cm2 | Tufts | Apex / longest |
|---|---|---|---|---|---|---|---|---|---|---|
| purple_black | 0.34, 0.48, 0.66 | 0.40 to 1.00 mm | 2.4 to 4.2 | 0.08 to 0.16 | 0.12 to 0.28 | 0.45 to 1.0 | 14 to 28 | 35 to 55 | 0.5 to 5 deg | 0.55 to 0.90 |
| red_violet | 0.34, 0.48, 0.64 | 0.44 to 0.88 mm | 2.4 to 4.2 | 0.08 to 0.16 | 0.12 to 0.28 | 0.45 to 1.0 | 14 to 26 | 30 to 50 | 0.5 to 5 | 0.55 to 0.90 |
| straw_red | 0.36, 0.46, 0.60 | 0.84 to 1.40 mm | 1.7 to 3.0 | 0.08 to 0.18 | 0.16 to 0.30 | 0.50 to 0.90 | 3 to 8 | 24 to 38 | 1 to 6 | 0.25 to 0.60 |
| olive_green | 0.38, 0.48, 0.64 | 0.40 to 0.80 mm | 2.4 to 4.0 | 0.08 to 0.16 | 0.16 to 0.30 | 0.60 to 1.0 | 14 to 26 | 38 to 56 | 0.5 to 4 | 0.55 to 0.90 |
| mauve_stout | 0.36, 0.44, 0.56 | 0.90 to 1.70 mm | 1.8 to 3.2 | 0.10 to 0.30 | 0.15 to 0.35 | 0.70 to 1.0 | 3 to 7 | 14 to 24 (upright: times 1.5) | 1 to 6 | 0.55 to 0.85 |
| black_stout | 0.50, 0.60, 0.74 | 1.10 to 1.70 mm | 1.5 to 2.6 | 0.08 to 0.18 | 0.14 to 0.28 | 0.50 to 0.90 | 6 to 12 | 18 to 30 | 5 to 12 | 0.55 to 0.90 |
| pale_lilac | 0.38, 0.46, 0.58 | 1.10 to 1.80 mm | 1.5 to 2.6 | 0.08 to 0.20 | 0.20 to 0.40 | 0.70 to 1.0 | 3 to 7 | 10 to 18 | 1 to 6 | 0.55 to 0.85 |

Morph weights are unchanged. All of these are tuned against the photos; none is from a published table.

### Per morph

- purple_black: the test is darker (dark purple to dark maroon, no red end), because a red test showed
  through the finer spines as an orange-brown core in water. Silt setting 0 to 0.07 (was 0 to 0.04):
  the real cores carry fine pale specks.
- straw_red: more pale spines (12 to 15 plates per column, was 10 to 13) and thinner ones (0.84 to
  1.40 mm, was 1.2 to 1.9). The column secondaries are pale in 65 % of animals and dark red in 35 %
  (were always dark), and in 30 % the short spines are pale too, as in photo 05. The dark red base runs
  0 to 40 % up the spine (was 12 to 40). Apex spines are short pegs (0.25 to 0.60 of the longest), as in
  photo 10. Smaller: the two measurable ones are 62 and 72 mm over the spines and round 1 made 65 to 99.
- olive_green: darker test, denser coat. Round 2 first showed the test as a red disc from above.
- mauve_stout: new `laid` state for 45 % of animals (photo 07): spines laid 40 to 62 degrees down the
  flank, straight along the meridians, with bare pale bands of test between an ambulacral and an
  interambulacral row (`rows` 0.6 to 1.0). The others stand upright (photo 08) with no bare bands and a
  denser coat. Spines are thinner (0.90 to 1.70 mm, was 1.6 to 2.6), longer and browner.
- black_stout: long spines in tufts of 5 to 12 degrees, as in photo 09; test mean 58 mm so that its 24 to
  32 mm spines are a larger share of it.
- pale_lilac: pointed, thinner spines (1.10 to 1.80 mm, tip 0.08 to 0.20 of the base; were blunt
  cylinders of 1.8 to 2.7 mm) and a thinner coat.
- Fracture faces are closer to the spine colour (they read as white specks before).

New in the json `params`: `coat`, `r_coat`, `long_frac`, `sides`, `laid`, `rows`, `swirl`. The `rest`
block is as before.

### Checks in round 2

1. Seed 2 with the round 1 generator: the measurement above and a sheet beside the real crops.
2. Sets of 3 to 6 per morph (seeds 11, 21, 31) after each change, beside native-resolution real crops.
3. Seed 2 with the new generator: red test showing on olive animals, straw animals too large, mauve
   rows messy. Fixed.
4. Seed 5: mauve spines too dark and purple, fringe a little short. Fixed.
5. Seed 1, final: the previews in `../previews/`.

`heliocidaris_erythrogramma_vs_real.png` now puts the real crop and the render on one scale wherever the
photo has a tape: same millimetres across the frame and the photo's own pixel count. Round 1 scaled each
render to fill the frame. Photos 06 to 10 have no usable scale and still fill the frame.

Water check (my own green absorbing and scattering volume, not Ægir): six seed 1 animals straight down
at 1, 2 and 3 m and oblique at 1 m. Purple, red-violet and black go near-black with a slightly paler
fringe, as in photos 01, 03 and 04. Straw turns yellow-green and the laid mauve animal keeps its pale
bands at 3 m. My water is greener than photos 01 to 04, so the dark animals look olive where the real
ones look neutral black.

### What still differs after round 2

- The solid core is still a larger share of the animal than in the photos (0.74 against 0.63), and
  spines at the core edge overlap into dark wedges where the real ones stay separate lines.
- Under the same light my dark cores render lighter than the real ones (roughly 1.5 times in the water
  check, by eye). I did not darken the spine colours for it, because the water in my check is not Ægir's.
- Laid mauve animals show the bands of photo 07, but with thinner, more numerous spines and more pale
  test than the real one. Upright mauve and pale_lilac animals still show a few pale flecks of test near
  the apex from straight above (fewer than in round 1).
- Straw spines in photo 02 are more orange than mine. The hue is read through yellow water.
- black_stout and pale_lilac still rest on one photo each, and open-coast sizes on the literature.
- Spine thickness is tuned at the photos' resolution, where a needle is 1.5 to 3 pixels wide. It could
  be off by a third either way.
- No tube feet, no normal map, no relief on the test; white morphs are still left out.

## Round 3

Seed 1 in this folder is regenerated: 30 glbs, 21,427 to 93,869 triangles (mean 51,631), 1.5 to 5.1 MB
each, 84 MB in total. It holds 16 purple_black, 3 red_violet, 3 straw_red, 3 olive_green, 2 mauve_stout
(both upright), 2 pale_lilac and 1 black_stout. A second run gave 60 byte-identical files, and `--count 3`
gives the same first three. All 30 re-import as one mesh object with two materials, one UV layer and one
1024 px image, origin at the bounding-box centre.

### The biggest mismatch: a jagged star where the real animal is a round ball with separate needles

I generated seed 3 with the round 2 generator and put its dark animals beside the real ones at one scale
(3.7 px per mm, 110 mm frames, renders in green water, blurred to the photos' softness). The real animals
are a round, solid dark ball with a fringe of separate, straight, evenly spread needles. The round 2
animals had about 25 dark wedges round the outline. Three causes, all fixed for the three thin-spined bay
morphs (purple_black, red_violet, olive_green):

- The 50 plate columns showed from above as rays, because every spine of a column sits at one azimuth.
  Spines now stand 3.5 to 6.5 degrees off their column (`col_jit`, was a fixed 2.5), and tufts are weaker
  (0.3 to 3 degrees, was 0.5 to 5).
- Secondaries of every length between 0.45 and 1.0 of the primaries filled the fringe. The column
  secondaries are now 0.30 to 0.60 of the primaries, the short coat is longer and more even (0.22 to 0.38
  of the longest spine), and at most 12 % of the scattered secondaries are long. That gives the ball a
  firm round edge.
- Only a share of the primaries reaches full length (`full`, 25 to 80 % per animal); the others stop at
  0.5 to 0.8 of it. Ambulacral primaries are 0.65 to 0.90 of the interambulacral ones (`amb_len`, was
  0.90). The needles beyond the ball are then few enough to stand apart.
- The needles hold their width longer (taper 4 to 8, was 2.4 to 4.2). The part that shows beyond the ball
  is the outer half of the spine, and in round 2 that was the tapering half, so each needle read as a
  thin triangle.

Measured on the photos and on renders with one script: darkness in rings round the centre, taking the
30th percentile over the angle at each radius, so a shadow on one side or a few stray spines do not
count. This is not the round 2 measure (that one took the mean over the angle), so the figures below do
not compare with the round 2 table.

| | r70 / r15 | Ball edge, r50 to r15 | Needles crossed at mid-fringe | Their contrast |
|---|---|---|---|---|
| Real, five animals (photos 01, 02, 03) | 0.70 (0.55 to 0.81) | 5.4 mm | 18 (11 to 30) | 0.31 |
| Round 2 generator, seed 3, 17 purple_black | 0.76 | 5.6 mm | 38 (26 to 45) | 0.15 |
| Round 3 generator, seed 1, 16 purple_black | 0.83 | 3.8 mm | 32 (20 to 40) | 0.18 |

Needle count and contrast moved towards the real animals, but only part of the way. The share of the
radius taken by the solid ball moved away from them (0.83 against 0.70; round 2 was 0.76): the ball edge
is now sharper than the real one. By eye at one scale the round 3 animals are the closer match, because
the wedges are gone, but the numbers do not all agree with that. One further try (fewer plates, stouter
needles) changed none of the figures and is not in the generator.

### The size question, round 3

For the dark bay animals I lowered the longest spine / test from a mode of 0.48 to 0.38 (at a 46 mm
test). Round 2 had raised it on the strength of its darkness measure, which a shadow widens. On the
three clean, top-down animals (photos 01 and 03) the ball is 0.72 to 0.77 of the tip-to-tip diameter (r50
against the diameters taken by eye in round 1), and
with the test taken as the ball less a 5 to 7 mm brush that gives spines of 0.33 to 0.42 of the test.
The species' fishery name is the short-spined sea urchin
([fish.gov.au 2023](https://fish.gov.au/Archived-Reports/2023/Shortspined%20Sea%20Urchin%20(2023).pdf)).
The test is still hidden in every photo, so this stays an inference.

Seed 1 against the tape measurements of round 1:

| Group | Seed 1 test | Seed 1 longest spine | Seed 1 overall (bounding box) | Measured overall |
|---|---|---|---|---|
| purple_black and red_violet (19) | 26 to 61 mm, mean 40 | 14 to 27 mm | 55 to 95 mm, mean 78 | 55 to 101 mm, mean 73 (14 animals) |
| straw_red (3) | 26 to 41 mm | 23 to 24 mm | 71 to 84 mm | 62, 72, 82 mm |
| olive_green (3) | 45 to 52 mm | 24 to 26 mm | 94 to 99 mm | 63, 68, 98 mm |
| open coast (5) | 43 to 71 mm | 24 to 31 mm | 96 to 133 mm | no scale |

### Morph weights and the draw

Independent draws gave uneven sets: seed 1 came out with 8 red_violet in 30 against 3 in 40 photos. The
morph is now read from a golden-ratio sequence with a start that depends on the seed, against the
cumulative weights. Any run of individuals of one seed holds the morphs close to their weights (seeds 1
to 5: 16 or 17 purple_black, 3 red_violet, 3 or 4 straw_red, 2 or 3 olive_green, 1 or 2 mauve_stout,
1 or 2 black_stout, 0 to 2 pale_lilac), and individual NNN is still the same animal whatever
`--count` is. With that, the weights no longer need flattening and sit closer to the photos:

| Morph | Weight (was) | Share in the 40 labelled animals |
|---|---|---|
| purple_black | 0.56 (0.50) | 0.60 |
| red_violet | 0.09 (0.10) | 0.075 |
| straw_red | 0.11 (0.12) | 0.10 |
| olive_green | 0.08 (0.08) | 0.075 |
| mauve_stout | 0.07 (0.10) | 0.05 |
| black_stout | 0.045 (0.05) | 0.025 |
| pale_lilac | 0.045 (0.05) | 0.025 |

The round 1 tally counted 3 mauve-brown animals. Photos 07 and 08 hold one labelled animal each, so it
is 2. I did not redo the rest of the tally.

### Current ranges (replace the round 2 table)

| Morph | Test diameter (mean, sd, range) | Longest spine / test at 46 mm (lo, mode, hi) | Primary diameter at a 50 mm test | Taper | Coat / longest | Column secondaries / primaries | Full-length primaries | Plates per column |
|---|---|---|---|---|---|---|---|---|
| purple_black | 41, 8, 24 to 62 mm | 0.30, 0.38, 0.62 | 0.42 to 0.88 mm | 4 to 8 | 0.22 to 0.38 | 0.30 to 0.60 | 25 to 80 % | 14 to 18 |
| red_violet | 41, 8, 24 to 62 | 0.34, 0.46, 0.66 | 0.42 to 0.84 mm | 4 to 8 | 0.22 to 0.38 | 0.30 to 0.60 | 30 to 80 % | 14 to 17 |
| straw_red | 31, 5, 24 to 46 | 0.44, 0.54, 0.68 | 1.00 to 1.44 mm | 2.4 to 4.5 | 0.10 to 0.20 | 0.35 to 0.70 | 70 to 100 % | 9 to 12 |
| olive_green | 45, 8, 30 to 62 | 0.46, 0.58, 0.72 | 0.40 to 0.76 mm | 4 to 8 | 0.22 to 0.38 | 0.60 to 0.95 | 70 to 100 % | 16 to 20 |
| mauve_stout | 66, 9, 50 to 90 | 0.40, 0.50, 0.62 (laid: times 0.8) | 0.90 to 1.40 mm (laid: times 1.4) | 2.2 to 4 | 0.15 to 0.30 | 0.60 to 0.95 | 70 to 100 % | 12 to 15 |
| black_stout | 58, 9, 42 to 80 | 0.50, 0.60, 0.74 | 1.00 to 1.60 mm | 2.2 to 4 | 0.14 to 0.28 | 0.45 to 0.80 | 50 to 90 % | 14 to 17 |
| pale_lilac | 66, 9, 50 to 90 | 0.42, 0.52, 0.64 | 1.00 to 1.60 mm | 2.2 to 4 | 0.20 to 0.40 | 0.65 to 1.0 | 70 to 100 % | 14 to 17 |

Spine diameter still grows with the square root of test size, and the spine length rule (power 0.8, cap
32 mm) is unchanged. Seed 1 primaries are 0.38 to 0.91 mm at the base on the dark bay animals, 0.94 to
1.08 mm on straw, 0.47 to 0.75 mm on olive and 1.30 to 1.82 mm on the open coast. All of this is tuned
against the photos; none is from a published table.

### Per morph

- straw_red: at one scale the real animals have long, stout, separate pale spines on a small dark body
  and round 2 made a red ball with short thin ones. Now: smaller test (mean 31 mm, was 36), longer spines
  (mode 0.54 of the test, was 0.46; 23 to 24 mm in seed 1), stouter (1.0 to 1.44 mm, was 0.84 to 1.40) and
  holding their width (taper 2.4 to 4.5, was 1.7 to 3.0), fewer plates (9 to 12, was 12 to 15), a shorter
  and darker red coat, longer spines over the top (0.45 to 0.85 of the longest, was 0.25 to 0.60). Dark
  secondaries in 25 % of animals (was 35), pale short spines in 20 % (was 30).
- olive_green: photo 05 shows long, dense, fine needles that are lighter than the body. Longer spines
  (mode 0.58, was 0.48), nearly all primaries at full length, long column secondaries, more plates, and
  lighter olive spines (mid shaft (86, 100, 58) to (64, 78, 48), was (64, 80, 46) to (48, 60, 40)).
- red_violet: built like purple_black, with longer spines (mode 0.46), as in photo 02.
- mauve_stout: colours sampled from photos 07 and 08: spines browner and darker (mid shaft (78, 50, 60)
  to (98, 76, 72)), test pinker. Upright animals (photo 08) have slender needles (0.90 to 1.40 mm), longer
  (mode 0.50), fewer plates, and a test darkened to 0.6, because that animal is dark between its spines;
  this also removes most of the pale flecks seen from above. Laid animals (photo 07, still 45 %) lie
  flatter (50 to 72 degrees, was 40 to 62), with spines 1.4 times stouter, 0.8 times as long and blunter,
  fewer scattered secondaries, narrower bare bands (`rows` 0.45 to 0.85, was 0.6 to 1.0), and spines from
  the dark end of the colour range, so they stand out against the pale test as in the photo.
- pale_lilac: greyer and less pink (mid shaft (160, 138, 160) to (150, 136, 148), was (174, 136, 166) to
  (164, 138, 158)), tips only a little paler, a darker lilac test and a denser coat, so fewer flecks.
- black_stout: needles hold their width longer; half to nine tenths of the primaries at full length.

New in the json `params`: `col_jit`, `amb_len`, `full`. The `rest` block is as before.

### Checks in round 3

1. Seed 3 with the round 2 generator: contact sheet, sheet beside the real crops, the one-scale strip
   and the measurement above. Found the wedges, and that straw, olive and the open-coast morphs were each
   off in their own way.
2. Sets of 3 to 12 per morph (seeds 31 to 38) after each change, each beside the real crops of that morph
   at one scale: four passes on purple_black, two each on straw_red, olive_green and mauve_stout, one on
   the rest.
3. Seed 3 again with the new generator: laid mauve animals still stood up like a ball, lilac tips too
   white. Fixed.
4. Seed 4: upright mauve animals showed a pale test from above, and the open-coast morphs came up twice as
   often as in the photos. Fixed (darker test, weights, the new morph draw).
5. Seed 1, final: the previews in `../previews/`.

Water check (my own green absorbing and scattering volume, not Ægir, thinner than in round 2 because
that one hid the animals in haze): eight seed 1 animals straight down at 1, 2 and 3 m and oblique at 1 m.
purple_black, red_violet and black_stout are near-black balls with a faint fringe at all three
distances, straw keeps yellow-green spines over a dark body, olive is dark green with lighter needles,
mauve goes grey-brown and pale_lilac pale blue-grey.

### What still differs after round 3

- The measurement above: the generated ball has a sharper edge and takes more of the radius than the real
  one (0.83 against 0.70), and a circle through the middle of the fringe still crosses more needles (32
  against 18) at lower contrast (0.18 against 0.31). I do not know whether the real needles are stouter
  near the ball or the photos are sharpened.
- Dark cores rendered lighter than the real ones in round 2. I did not measure that again.
- olive_green comes out large: 94 to 99 mm over the spines in seed 1, where two of the three real ones
  measured 63 and 68 mm. Its green is read through very green water.
- straw_red: the red coat is more saturated under white light than anything the photos show (photo 10 is
  the only one lit by a strobe), and the spines of photo 02 are still more orange than mine.
- mauve_stout: the laid state and the dark test of upright animals rest on one photo each. Seed 1 holds
  no laid animal, so the photo 07 row of the comparison sheet shows an upright one; seed 4 number 016 is
  laid. Its spines still stand out further, are thinner and more pointed than those of photo 07.
  black_stout and pale_lilac still rest on one photo each, and
  pale_lilac on a fifth of one animal.
- Open-coast sizes are from the literature. Test diameter is inferred in every morph.
- No tube feet, no normal map, no relief on the test; white morphs are still left out.

