# Run 8 Truck Pack

Original American semi-truck and trailer models, generated with Blender Python and exported as FBX.

**Status:** third version of the first milestone. Peterbilt 362 (sleeper and day cab), Wilson-style and
Merritt-style livestock trailers. First versions of the Peterbilt 359
and 379 and the Kenworth W900 (two hood lengths and a day cab each), and of the Kenworth K100
cabover (Aerodyne, flat roof and day cab) and Freightliner FLB cabover (raised roof, flat roof and day cab),
of the Mack Super-Liner (flat-top sleeper, raised-roof sleeper and day cab), of the International CO9670
cabover (110 in sleeper, 86 in sleeper with roof deflector, and day cab), of the Peterbilt 389
(72 in high-roof sleeper, 58 in low-roof sleeper and day cab), of the Peterbilt 579
(72 in and 80 in high-roof sleepers and day cab), and of the Kenworth T680
(76 in high-roof and mid-roof sleepers and day cab).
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

- 362 cab: `cab_<scheme>_<condition>.png` and `cab_<scheme>_<condition>_rough.png`
- 359 cab: `cab359_<scheme>_<condition>.png` and `cab359_<scheme>_<condition>_rough.png`
- 379 cab: `cab379_<scheme>_<condition>.png` and `cab379_<scheme>_<condition>_rough.png`
- W900 cab: `cabw900_<scheme>_<condition>.png` and `cabw900_<scheme>_<condition>_rough.png`
- K100 cab: `cabk100_<scheme>_<condition>.png` and `cabk100_<scheme>_<condition>_rough.png`
- FLB cab: `cabflb_<scheme>_<condition>.png` and `cabflb_<scheme>_<condition>_rough.png`
- Super-Liner cab: `cabsl_<scheme>_<condition>.png` and `cabsl_<scheme>_<condition>_rough.png`
- 9670 cab: `cab9670_<scheme>_<condition>.png` and `cab9670_<scheme>_<condition>_rough.png`
- 389 cab: `cab389_<scheme>_<condition>.png` and `cab389_<scheme>_<condition>_rough.png`
- 579 cab: `cab579_<scheme>_<condition>.png` and `cab579_<scheme>_<condition>_rough.png`
- T680 cab: `cabt680_<scheme>_<condition>.png` and `cabt680_<scheme>_<condition>_rough.png`
- Trailer nose: `nose_<make>_<paint>_<condition>.png`, plus matching `_rough` and `nose_<make>_<paint>_metal.png`
- Trailer trim: `atlas_trim_<paint>_clean.png`, plus `_rough` and `atlas_trim_<paint>_metal.png`
- Trailer paints: `bare`, `white`, `red`, `blue`, `co_windrow`, `co_kestrel`, `co_ochre` (`bare` trim is the plain atlas)
- Everything else: `atlas_<condition>.png`, `alu_<make>_<condition>.png`
- Conditions: `clean`, `light`, `working`, `grime`, `aged`

All conditions exist for `redwhite_sweep` and for bare trailers. Company cabs exist as `clean` and `working`;
other cab schemes and painted trailers exist as `clean` only.

## Rebuilding

Built with Blender 5.3.1. Run from the repository root:

```
blender -b --factory-startup -P blender/scripts/build.py -- textures export render
blender -b --factory-startup -P tests/validate.py -- trucks
blender -b --factory-startup -P tests/validate.py -- trailers
blender -b --factory-startup -P tests/validate.py -- combos
blender -b --factory-startup -P tests/proportions.py
blender -b --factory-startup -P tests/proportions359.py
blender -b --factory-startup -P tests/proportions379.py
blender -b --factory-startup -P tests/proportionsw900.py
blender -b --factory-startup -P tests/proportionsk100.py
blender -b --factory-startup -P tests/proportionsflb.py
blender -b --factory-startup -P tests/proportionssl.py
blender -b --factory-startup -P tests/proportions9670.py
blender -b --factory-startup -P tests/proportions389.py
blender -b --factory-startup -P tests/proportions579.py
blender -b --factory-startup -P tests/proportionst680.py
blender -b --factory-startup -P tests/performance.py
blender -b --factory-startup -P tools/catalog.py
```

Add `only=pete362` (or `wilson53`, `merritt53`, `combos`, `rigs`, `paint`, `paint359`, `paint379`, `paintw900`, `paintk100`, `paintflb`, `paintsl`, `paint9670`, `paint389`, `paint579`, `paintt680`, `trailerpaint`, `lods`) to `render`, or an asset name
or `combos` to `export`, to do part of it. `combos_<truck>` and `lods_<truck>` limit those two to one truck.
Truck options are the `wheelbase`, `tandem`, `roof` and `day` arguments of `truck362.build`,
and the entries in `STYLES` in `truck359.py`, `truck379.py`, `truckw900.py`, `truckk100.py`, `truckflb.py`, `trucksl.py`, `truck9670.py`, `truck389.py`, `truck579.py` and `truckt680.py`. `textures only=cab`, `cab359`, `cab379`, `cabw900`, `cabk100`, `cabflb`, `cabsl`, `cab9670`, `cab389`, `cab579` or `cabt680`
rebuilds just that truck's paint. The `trucks` and `combos` checks can be split: see the top of `tests/validate.py`.

## Conventions

- Metres, Y-up FBX. Blender source faces -Y.
- Origin on the ground directly below the fifth wheel or kingpin, so a truck and trailer placed at the
  same point are coupled.
- Each mesh has an `ao` vertex-colour layer. Multiply it into the base colour if the engine supports it.
- Side sheets are single-sided; render them double-sided.
- Wheels, rear door and landing gear are separate objects with their own pivots.

Manufacturer names describe what the models depict. No logos are included, and this is not affiliated
with or endorsed by any manufacturer or Run 8 Studios.
