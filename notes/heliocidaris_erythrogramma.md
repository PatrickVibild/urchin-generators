# Heliocidaris erythrogramma (purple urchin): generator of bare individuals

`generators/heliocidaris_erythrogramma.py`, run as

    blender -b --python generators/heliocidaris_erythrogramma.py -- OUTDIR --count N --seed S [--morph NAME]

writes `OUTDIR/heliocidaris_erythrogramma_sSSSS_NNN.glb` (NNN = 001..N) and a `.json` beside each.
This folder holds seed 1, 30 individuals. Blender 5.2.2.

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
