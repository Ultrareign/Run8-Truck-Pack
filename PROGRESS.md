# Progress

Last updated 2026-12-28.

## Assets

| Asset | LOD0 | LOD1 | LOD2 | LOD3 | FBX checks | Score |
|---|---:|---:|---:|---:|---|---:|
| Peterbilt 362 | 26,286 | 8,232 | 1,932 | 930 | Pass | 78 |
| 362 flat roof | 25,682 | 8,082 | 1,864 | 904 | Pass | not scored |
| 362 long wheelbase | 26,286 | 8,232 | 1,932 | 930 | Pass | not scored |
| 362 short, single axle | 20,482 | 6,478 | 1,556 | 808 | Pass | not scored |
| Wilson livestock, 53 ft | 44,064 | 5,480 | 972 | 488 | Pass | 76 |
| Wilson, spread axle | 44,064 | 5,480 | 972 | 488 | Pass | not scored |
| Merritt livestock, 53 ft | 43,020 | 5,276 | 1,048 | 580 | Pass | 75 |

Scores are the builder's own judgement from renders, not an independent review. The release bar is 90,
so **none of these is a release candidate yet.** Mostly they lose points on proportions that rest on
photo estimates, missing small details, and no in-game test.

## Phases

| Phase | State |
|---|---|
| 1 Research and compatibility | Done as far as public sources allow; no factory drawings found |
| 2 Core asset library | Done for the parts these assets need |
| 3 Peterbilt 362 | First version done, below the quality bar |
| 4 Livestock trailers | First versions done, below the quality bar |
| 5 Optimisation | LODs and FBX checks done; no scene performance test, no Run 8 test |
| 6 to 8 Other trucks, other trailers, packaging | Not started |

Phase 6 waits on the quality bar, as the brief requires.

## Known gaps

- Several detail levels sit below the target triangle range. They hold up in renders and cost less, so they were left.
- The 10, 25, 50 and 100 vehicle scenes have not been tested. By arithmetic, one full-detail rig is about
  70,000 triangles and 26 draw calls, so 100 would be about 7 million triangles and 2,600 draw calls.
- Silhouettes were compared with reference photos by eye. There is no automated comparison.
- No day cab, no baked ambient occlusion (`cab_ao.png` is drawn, and not connected to a material), no 4K sources.
- No company liveries or lettering. Trailers have no paint schemes, only weathering levels.
- Air lines stay parked behind the cab when a trailer is coupled.
- The short, single-axle variant uses the 110 in cab, which may not match a real configuration.
- The access steps are plain plates and the interior is basic.
