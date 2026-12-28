# Progress

Last updated 2026-12-28.

## Assets

| Asset | LOD0 | LOD1 | LOD2 | LOD3 | FBX checks | Score |
|---|---:|---:|---:|---:|---|---:|
| Peterbilt 362 | 31,120 | 8,828 | 2,174 | 942 | Pass | 86 |
| 362 flat roof | 30,516 | 8,678 | 2,106 | 916 | Pass | not scored |
| 362 long wheelbase | 31,120 | 8,828 | 2,174 | 942 | Pass | not scored |
| 362 day cab | 28,638 | 8,146 | 2,050 | 940 | Pass | not scored |
| 362 day cab, single axle | 23,406 | 6,566 | 1,742 | 844 | Pass | not scored |
| Wilson livestock, 53 ft | 44,164 | 5,664 | 1,012 | 528 | Pass | 82 |
| Wilson, spread axle | 44,164 | 5,664 | 1,012 | 528 | Pass | not scored |
| Merritt livestock, 53 ft, spread axle | 44,964 | 5,288 | 1,064 | 596 | Pass | 84 |
| Merritt, closed tandem | 44,964 | 5,288 | 1,064 | 596 | Pass | not scored |

Scores are the builder's own judgement from renders, not an independent review. The release bar is 90,
so **none of these is a release candidate yet.** First-version scores were 78, 76 and 75.

## What changed in the second version

- The 362 cab was rebuilt. The first version had the steer axle about 0.66 m too far back, the roof about
  0.29 m too high, and a cab 118 in long instead of 110 in.
- Added a day cab, visor, luggage doors, battery box, air cleaners and a fuller interior.
- Both trailers were reworked from photos of real units: deck lengths, opening layout, drop gussets,
  landing legs, Wilson rear doors and ladders.
- Air lines connect when a trailer is coupled. Ambient occlusion is stored as vertex colours named `ao`.
- Three invented company liveries. The names were not checked against real businesses.

## Convoy test

One lane, detail level chosen by distance (40, 120 and 300 m).

| Vehicles | Triangles | If all were LOD0 | Draw calls, unbatched |
|---:|---:|---:|---:|
| 10 | 148,586 | 756,840 | 265 |
| 25 | 172,828 | 1,891,700 | 543 |
| 50 | 210,462 | 3,784,200 | 993 |
| 100 | 285,662 | 7,568,400 | 1,893 |

Textures for one livery and condition: about 252 MB uncompressed. Blender's frame time was the same
for every row, so it says nothing useful about speed. Draw calls are the cost to watch in a game.

## Phases

| Phase | State |
|---|---|
| 1 Research and compatibility | Done as far as public sources allow; no factory drawings found |
| 2 Core asset library | Done for the parts these assets need |
| 3 Peterbilt 362 | Second version done, below the quality bar |
| 4 Livestock trailers | Second versions done, below the quality bar |
| 5 Optimisation | LODs, FBX checks and convoy counts done; no Run 8 test |
| 6 to 8 Other trucks, other trailers, packaging | Not started |

Phase 6 waits on the quality bar, as the brief requires.

## What still keeps them under 90

- No in-game test, and no factory measurement for any vehicle.
- Several detail levels sit below the target triangle range, mainly LOD1 and LOD2.
- Truck proportions are tested against two drawings. Trailer proportions were compared with photos by eye.
- Trailers have weathering but no paint schemes or lettering.
- The Wilson nose follows a scale model. The real unit photographed carries a large box there instead.
- Company liveries and all schemes other than `redwhite_sweep` exist as `clean` only.
