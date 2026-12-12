# Centrostephanus rodgersii (long-spined sea urchin): generator, round 1

    blender -b --python generators/centrostephanus_rodgersii.py -- OUTDIR --count N --seed S [--start K]

Writes `OUTDIR/centrostephanus_rodgersii_sSSSS_NNN.glb` and `.json` for NNN = K .. K+N-1 (K defaults to 1).
Individual NNN of seed S depends only on (S, NNN), so sets can be extended or built in parallel. Two runs of
seed 1 gave byte-identical glb and json files. 30 urchins build in about 7 s.

This folder holds seed 1, individuals 001-030 (89 MB; 1.5-5.4 MB per glb, almost all of it mesh).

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
| test height / diameter | 0.46-0.56 | carried over from round 1 (about half the diameter); not measured, hidden by the spines |
| primary spine base radius | (0.40 mm + 0.0086 TD) x 0.86-1.16, i.e. 0.8-1.5 mm | set by eye against the photos; thinner than the "4 mm at the base" quoted in round 1 |
| spine taper | radius at half length 0.78-0.92 of the base, 0.42 at 93 %, then a point | photos 01 and 08: even needles with a fine tip |
| fringe raggedness | full spines are 1 - s x beta(1.2, 3.2) of L, s = 0.18-0.44 | photos |
| primaries | two columns per interambulacrum (7 + 110 TD[m] sockets each, +-1), one or two pairs of shorter outer columns (the second from about 70-78 mm TD), two columns of thinner spines (0.68 radius, 0.68-0.95 length) per ambulacrum: 370-740 spines | bare-test photo and family anatomy, as in round 1; counts raised so the fringe is as dense as in photos 01 and 08 |
| middle-order spines | 300-620 x (TD/85)^1.5, length 0.36-0.84 L, radius 0.45-0.60 of a primary | photos: thin needles between the long ones |
| fur (short secondary spines) | 11,500-16,000 x (TD/85)^1.6, length 0.08-0.32 L, matte | photos: solid black core about half the canopy width |
| pose | direction between surface normal and body-centre ray (weight 0.35-0.65), upward lift -0.08 to 0.22, jitter 0.035-0.075, 0-25 bunches whose tips converge (strength 0.25-0.75, radius 11-22 deg) | photos 01, 06, 09 show bunched spines |
| asymmetry | test squashed up to 2.5 % per axis, spines up to 14 % longer on one side, 30 % of animals lean to one side (0.12-0.36) | photos 05, 07, 08 |
| broken spines | 1-18 % snapped to 35-78 % length with a blunt end (beta(1.3, 4): most animals few) | photos; round 1 |
| regrowing spines | 2-10 % short, thin and pointed; 18 % of animals have one sector of spines at 25-55 % length | round 1 |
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

Seed 1 drew 18 / 8 / 2 / 2. All four are 1-3 % reflectance, so the difference is a tint, not a new look.
Spine brightness varies 0.8-1.2 per animal and 0.74-1.34 per spine. Spine tips have no colour of their own
in this species: they are the shaft colour x 0.70-0.95 with a trace of red. Skin: deep red (56, 18, 17) to
almost black (25, 12, 16), uniform draw.

## The json next to each glb

`parameters`: every value sampled above. `built`: triangles, bbox size, canopy diameter, spine counts, and
`rest` for the tool that attaches cover items (glb coordinates, metres):
- `ground_z`, `test_centre`, `test_radius`, `test_top_z`
- `canopy`: `radius` and `top_z` of the long spine tips of the upper body (97th percentile)
- `core`: the same for the tips of the short fur spines, the solid black part. In photo 03 the debris sits
  down among the spines at about this level, not on the outer tips.

## What changed against the round-1 twins

- Fixed individuals became sampled ones; sizes and spine lengths follow measured animals.
- Denser, finer fringe: more primary columns, longer ambulacral spines, a new middle order of thin needles,
  slower taper. Round 1 had 270-500 primaries; now 370-740 plus 230-930 middle-order spines.
- Uniform dark core: 5,600-25,700 short spines (round 1: 2,600-5,200), now matte, so the centre no longer
  shows a pale sheen under light from above.
- Spines bunch into loose bundles with converging tips.
- No kelp. Atlas 512 px instead of 1024. One UV per vertex, so the files stay small for the spine count.
- Triangles 33,463-111,998 (median 66,000); the fur count is cut to keep every animal under 112,000.

## Checks

- Four build-render-compare rounds of 30 (seeds 11, 12, 13, then seed 1). Round 1 was a fuzzy ball with a
  hairy fringe: thicker primaries, shorter fur, fewer middle-order spines. Round 2 had too few, wedge-shaped
  needles: slower taper, more columns. Round 3: smaller core, less ragged fringe. Final: matte fur.
- All 30 glbs re-imported into an empty Blender scene: one mesh object each, one UV map, two materials, one
  512 px image, bounding box symmetric about the origin.
- Four animals through a green absorbing and scattering water volume at 1, 2 and 3 m (bottom two rows of
  `previews/centrostephanus_rodgersii_vs_real.png`).

## What still differs

- Through my simple water volume the animal comes out a lighter, flatter green than the near-black animals
  in the photos. The spine colours are already 1-3 % reflectance, so this is the veil of the check setup
  (camera 1-3 m away under strong scattered light), not something the asset can fix. Worth a look in Ægir.
- A few specks of red skin show between the fur in close 3/4 views of the red-skinned animals. No photo
  shows skin.
- Real fringes still look a little longer against the core in photos 01 and 09 than the typical generated
  one. Spine length follows the Tasmanian calliper data; NSW animals were not measured.
- Size comes from one Tasmanian site (an incipient barren). Barrens animals are reported to be smaller and
  to differ in spine length from those in kelp (Ling & Johnson 2009, abstract only read), and NSW sizes by
  habitat (MF23212) could not be opened. No juveniles below 52 mm.
- No iridescence, only flat tints. Not visible in any Urchinbot photo.
- Spines are straight and rigid, one pose per individual. Animals wedged in a crevice with spines pressed
  flat on one side (photos 04, 07) are scene placement.
- Fur spines are three-sided cones without relief, thorn rings are colour only, snapped spines have a flat
  cap. No tube feet, pedicellariae or anal sac.
- Base colours are from web flash photos and museum specimens (round 1), not measured.

## Sources

- Smith, Flukes & Keane 2024, data: https://doi.org/10.25959/7BHW-2D70
  (https://data.imas.utas.edu.au/attachments/bcccb39e-60c0-4664-83f3-f840c13ea212/FB_TD_SC.csv);
  paper: https://connectsci.au/mf/article-split/75/3/MF23189/61144/The-risky-nightlife-of-undersized-sea-urchins
- Ling & Johnson 2009, MEPS 374: https://int-res.com/abstracts/meps/v374/p113-125
- https://collections.museumsvictoria.com.au/species/14247
- https://australian.museum/learn/animals/sea-stars/spiny-sea-urchin/
- https://reeflifesurvey.com/species/centrostephanus-rodgersii/
- Round-1 notes: `glb-asset/urchin-twin-v1/centrostephanus_rodgersii/NOTES.md`
- Photos: Urchinbot, https://doi.org/10.5281/zenodo.16060266
