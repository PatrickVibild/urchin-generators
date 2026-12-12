# Urchin generators

Procedural Blender generators for three temperate sea urchin species. Each script builds any number of
plausible, bare individuals as GLB files, at real-world scale and in true (in-air) colours. They are made as
detector training targets for underwater renderers such as Ægir, where the water's absorption and scattering are
simulated separately, so no underwater tint is baked into the models.

![30 random individuals per species](previews/all_species.jpg)

| Species | Common name | Region | Generator |
|---|---|---|---|
| *Evechinus chloroticus* | kina | New Zealand | `generators/evechinus_chloroticus.py` |
| *Centrostephanus rodgersii* | long-spined urchin | SE Australia, NZ north-east | `generators/centrostephanus_rodgersii.py` |
| *Heliocidaris erythrogramma* | purple urchin | S and SE Australia | `generators/heliocidaris_erythrogramma.py` |

## Usage

Needs Blender 5.x (tested with 5.2); nothing else (numpy ships with Blender).

```
blender -b --python generators/evechinus_chloroticus.py -- OUTDIR --count 100 --seed 1
```

Writes `OUTDIR/<species>_sSSSS_NNN.glb` plus a `.json` next to each with the sampled parameters (size, spine
lengths, colour morph, ...). Output is deterministic per seed, so use different seeds for more individuals.
To run all three species: `python generate_all.py OUTDIR --count 30 --seed 1` (any OS; finds Blender on PATH, or
pass `--blender`), or `./generate_all.sh OUTDIR COUNT SEED` on Linux/macOS.

On Windows, call Blender by its full path if it is not on PATH:

```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python generators\evechinus_chloroticus.py -- out --count 10 --seed 1
python generate_all.py out --blender "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

Each GLB is one mesh (test + spines), origin at the bounding-box centre, +Z up with the oral side down, Principled
BSDF materials with packed textures up to 1024 px, about 25k-120k triangles. No cover items (shells, algae): those
are separate assets.

## How the ranges were set

Every parameter is sampled from the range real animals show, from the literature and from in-situ reference photos
of the Urchinbot dataset. The sources, morph weights and known differences are in `notes/<species>.md`. Previews:
`previews/<species>_sheet.jpg` (30 individuals, top and 3/4 view, white light) and
`previews/<species>_vs_real.jpg` (renders next to crops of real urchins).

Known gaps: no tube feet, rigid straight spines, no juveniles below about 5 cm; see the notes per species.

## Credits

- Generators written by Claude Fable 5.2 (Anthropic) from a brief by Patrick Vibild, December 2026.
- Reference photos in the `_vs_real` previews: Urchinbot dataset, doi
  [10.5281/zenodo.16060266](https://doi.org/10.5281/zenodo.16060266), CC BY 4.0 (crops, resized).
