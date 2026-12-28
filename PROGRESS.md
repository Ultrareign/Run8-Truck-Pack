# Progress

Last updated 2026-12-28.

## Assets

| Asset | LOD0 | LOD1 | LOD2 | LOD3 | FBX checks | Score |
|---|---:|---:|---:|---:|---|---:|
| Peterbilt 362 | 31,120 | 13,484 | 5,638 | 942 | Pass | 87 |
| 362 flat roof | 30,516 | 13,158 | 5,510 | 916 | Pass | not scored |
| 362 long wheelbase | 31,120 | 13,484 | 5,638 | 942 | Pass | not scored |
| 362 day cab | 28,638 | 12,150 | 5,422 | 940 | Pass | not scored |
| 362 day cab, single axle | 23,406 | 9,562 | 3,890 | 844 | Pass | not scored |
| Wilson livestock, 53 ft | 44,174 | 11,514 | 4,562 | 598 | Pass | 86 |
| Wilson, spread axle | 44,174 | 11,514 | 4,562 | 598 | Pass | not scored |
| Merritt livestock, 53 ft, spread axle | 44,962 | 10,502 | 4,474 | 610 | Pass | 86 |
| Merritt, closed tandem | 44,962 | 10,502 | 4,474 | 610 | Pass | not scored |

Scores are the builder's own judgement from renders, not an independent review. The release bar is 90,
so **none of these is a release candidate yet.** Earlier scores (362, Wilson, Merritt) were 78, 76, 75
and then 86, 82, 84.

## What changed in the third version

- The Wilson nose was rebuilt from a straight-on photo of a real Silverstar: storage box, seam bands, skirt
  and off-centre air connections. The scale-model spare tyre and plate are gone.
- Trailers have seven paint choices: bare, three plain colours and the three company liveries.
- LOD1 and LOD2 were enriched. LOD1 trailers now have real large openings.
- The turning-clearance check measures the exported models. It used typed-in sizes before.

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
| 10 | 223,998 | 756,880 | 275 |
| 25 | 255,842 | 1,891,806 | 568 |
| 50 | 294,498 | 3,784,400 | 1,043 |
| 100 | 371,798 | 7,568,800 | 1,993 |

Textures for one livery and condition: about 341 MB uncompressed. Blender's frame time was nearly the same
for every row, so it says nothing useful about speed. Draw calls are the cost to watch in a game.

## Phases

| Phase | State |
|---|---|
| 1 Research and compatibility | Done as far as public sources allow; no factory drawings found |
| 2 Core asset library | Done for the parts these assets need |
| 3 Peterbilt 362 | Third version done, below the quality bar |
| 4 Livestock trailers | Third versions done, below the quality bar |
| 5 Optimisation | LODs, FBX checks and convoy counts done; no Run 8 test |
| 6 to 8 Other trucks, other trailers, packaging | Not started |

Phase 6 waits on the quality bar, as the brief requires.

## What still keeps them under 90

- No in-game test, and no factory measurement for any vehicle.
- The day cabs still sit below some target triangle ranges: both at LOD0, and the single-axle one at LOD1 and LOD2.
- LOD3 is plain, most visibly in the truck's wheels.
- Truck proportions are tested against two drawings. Trailer proportions were compared with photos by eye.
- Painted trailers exist as `clean` only; bare trailers have all five conditions.
- Truck company liveries exist as `clean` and `working`; other schemes except `redwhite_sweep` as `clean` only.
- The Merritt rear and side doors are assumed; no usable rear photo was found.
