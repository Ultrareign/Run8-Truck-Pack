# Run 8 Truck Pack

Original American semi-truck and trailer models, generated with Blender Python and exported as FBX.

**Status:** second version of the first milestone. Peterbilt 362 (sleeper and day cab), Wilson-style and
Merritt-style livestock trailers.
Not tested in Run 8; see [compatibility findings](research/run8-compatibility/findings.md).
Progress and known gaps are in [PROGRESS.md](PROGRESS.md).

## Where things are

| Folder | Contents |
|---|---|
| `exports/fbx` | Full-detail model of each vehicle |
| `exports/lods` | One FBX per detail level, LOD0 to LOD3 |
| `exports/combinations` | Truck and trailer together, straight and turned 32 degrees |
| `textures/materials` | All PNG textures. FBX files refer to them by relative path, so keep the folder layout |
| `blender/source` | Editable `.blend` files |
| `renders/catalog` | Contact sheets of every asset, livery and weathering level |
| `research` | Sources, and which dimensions are estimates |

## Changing paint or weathering

Swap the colour and roughness images on the material; the geometry does not change.

- Cab: `cab_<scheme>_<condition>.png` and `cab_<scheme>_<condition>_rough.png`
- Everything else: `atlas_<condition>.png`, `alu_<make>_<condition>.png`
- Conditions: `clean`, `light`, `working`, `grime`, `aged`

All conditions exist for `redwhite_sweep`. Other cab schemes exist as `clean` only.

## Rebuilding

Built with Blender 5.3.1. Run from the repository root:

```
blender -b --factory-startup -P blender/scripts/build.py -- textures export render
blender -b --factory-startup -P tests/validate.py -- trucks
blender -b --factory-startup -P tests/validate.py -- trailers
blender -b --factory-startup -P tests/validate.py -- combos
blender -b --factory-startup -P tests/proportions.py
blender -b --factory-startup -P tests/performance.py
blender -b --factory-startup -P tools/catalog.py
```

Add `only=pete362` (or `wilson53`, `merritt53`, `combos`, `paint`, `lods`) to `render`, or an asset name
or `combos` to `export`, to do part of it.
Truck options are the `wheelbase`, `tandem`, `roof` and `day` arguments of `truck362.build`.

## Conventions

- Metres, Y-up FBX. Blender source faces -Y.
- Origin on the ground directly below the fifth wheel or kingpin, so a truck and trailer placed at the
  same point are coupled.
- Each mesh has an `ao` vertex-colour layer. Multiply it into the base colour if the engine supports it.
- Side sheets are single-sided; render them double-sided.
- Wheels, rear door and landing gear are separate objects with their own pivots.

Manufacturer names describe what the models depict. No logos are included, and this is not affiliated
with or endorsed by any manufacturer or Run 8 Studios.
