# Kenworth W900 research

Built 1961-2026. Modelled: the W900L and W900B as drawn in Kenworth's 2012 body builder manual, which covers
2010-emissions engines. That means the long and short hoods, two-piece windshield with a thin centre strip,
drop-front door glass, paired rectangular lamps and the sleeper that opens into the cab.
The older W900A cab, the sloped-hood W900S and later LED lamps were not mixed in.

## Dimensions printed on Kenworth's drawings

Source: Kenworth Heavy Duty Body Builder Manual, 2012, pages 3-11, 3-12, 3-15 to 3-17. Confidence: **factory**.

| Item | W900L | W900B | Model |
|---|---:|---:|---|
| Bumper to back of cab | 130.1 in | 125 in (35 + 90); 121.5 in from the grille shell | matches |
| Bumper to steer axle | 30.0 in | 35 in | matches |
| Steer axle to back of cab | 100.1 in | 90 in | matches |
| Roof above bottom of frame rail | 82.0 in | 82 in | 82.3 in |
| Cab width | 72.2 in | 72.2 in | 71.8 in |
| Width over mirrors | 113.0 in | 113.0 in | 112.8 in |
| Bumper width | 95.0 in | 95.0 in | 94.9 in |
| Width over drive tyres | 98.5 in | 98.5 in | 99.0 in |
| Sleeper width (38 in sleeper, on a T800) | 90.4 in | 90.4 in | 90.4 in |

`tests/proportionsw900.py` checks these on the exported files.

## Read off the same drawings, not printed

Scaled from the drawing with its own dimensions, so good to a few centimetres. Confidence: **estimate from a
factory drawing**. Grille shell 1.07 m wide and 0.82 to 1.99 m high; windshield 1.58 m wide, 2.12 to 2.70 m high;
door 0.36 to 1.21 m ahead of the back of the cab; lamp centres 0.82 m out and 1.05 m up; fender crown 1.28 m;
bumper 0.29 to 0.75 m; air cleaner 0.34 m across.

## Not from the factory

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Sleeper length beyond the cab | 62 in (72 in sleeper), 52 in (62 in sleeper) | **Inference** | The manual says a 38 in sleeper adds 28 in; the same 10 in overlap was assumed for the others |
| High roof | 3.35 m (132 in) | Secondary | Wikipedia's overall height |
| Flat roof | 2.98 m | **Estimate** | Side-on photo scaled from the tyres |
| Stack top | 3.87 m | **Estimate** | Photos; varies by order |
| Wheelbases | 250, 228 and 218 in | **Assumption** | Chosen for trailer clearance; the manual lists wheelbase as optional |

## Not verified

- That a 62 in flat-roof sleeper was sold on the W900B. The combination is plausible, not confirmed.
- The interior is the shared one, shifted to fit. It is not a Kenworth dashboard.
- Chassis, tanks and rear suspension are shared with the 359. The step box was lengthened to match the drawing.
- The hood nameplate and radiator crest are blank shapes. No logos are included and no owner's livery was copied.

## Sources

- https://www.kenworth.com/media/u5zf3s4d/hd-t800-w900-c500-body-builder-manual.pdf (viewed, not redistributed)
- https://www.kenworth.com/trucks/w900l/ (130 in bumper to back of cab)
- https://www.kenworth.com/w900legacy/history
- https://en.wikipedia.org/wiki/Kenworth_W900 (generations and dates)
- https://www.the-blueprints.com/vectordrawings/show/28408/kenworth_900l and /show/22658/kenworth_w900b (free previews, cross-check only)
- Photos on https://commons.wikimedia.org/wiki/Category:Kenworth_W900_semi-trailer_tractors , viewed and not copied: Tweed Transport
  W900L (three views), 1997 W900, 2002 W900L, 2020 W900L Aerodyne, 2022 W900L Studio Sleeper, Haycock Petroleum tanker
