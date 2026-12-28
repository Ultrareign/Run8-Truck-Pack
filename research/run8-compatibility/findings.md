# Run 8 compatibility findings

**These models have not been tested in Run 8, and no working way to import them was found.**
Run 8 was not found on the build machine.

## What was found

| Question | Finding | Source quality |
|---|---|---|
| Official custom model support | None found. A forum post says Run 8 does not support modding | Unofficial |
| Model format | `.rn8`, a binary format. FBX is not read directly | Community reverse engineering |
| Texture format | `.tx8`, an obfuscated DDS | Community reverse engineering |
| Tool that writes `.rn8` | None found; listed as "not done" by the project below | Community |
| Truck selection | Rail truck and wheel types are chosen by file name inside the game | Community |
| Scenery | Terrain tiles reference props by model name, position and rotation | Community |
| Units, axes, winding, limits, LODs | Not documented | Unknown |

The same source quotes Run 8's licence as forbidding users from retexturing models. That was not checked
against the licence itself. **Ask Run 8 Studios before converting or distributing anything for the game.**

## What this means for the pack

- FBX files use metres, Y-up, with the origin on the ground below the coupling point.
- If a conversion route appears, units, axes and winding will need checking against a real `.rn8` file.
- Trailer side panels are single sheets and need double-sided rendering. If the engine culls back
  faces, the far wall will vanish when seen through the openings, and inner faces must be added.

## Sources

- https://github.com/Puyodead1/Run8-V3-reverse-engineering (self-described as possibly not 100% correct)
- https://gist.github.com/Puyodead1/ffc7fcf943d248c35be1fbcb2477355b
- https://www.thedepotserver.com/forums/threads/run-8-needs-modification.16813/
