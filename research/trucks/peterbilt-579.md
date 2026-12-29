# Peterbilt 579 research

Modelled: the **579 with the 124 in cab in the body style Peterbilt launched in February 2021**. The first 579 dates from
2012. The two differ in hood, grille surround, lamps, bumper and mirrors, and were not mixed. The body builder manual used here
is dated 2021 and its drawing shows the newer body, judged by its long hood vent and wide lower lamps.

## Dimensions printed by Peterbilt

Source: 2021 Heavy Duty Body Builder Manual, figure 3-17 (579-124 SBFA) and table 3-2 (sleepers). The manual marks its overall
dimensions "for reference only". Heights are measured from the bottom of the frame rail.

| Item | Printed | Model |
|---|---:|---:|
| Front of bumper to back of cab | 124.0 in | 124.4 in |
| Steer axle to back of cab | 74.1 in | 74.1 in |
| Front of bumper to steer axle | 48.6 in | **50.3 in**, see below |
| Width over the fenders | 94.0 in | 94.6 in |
| Width over the mirrors | 120.6 in | 120.6 in |
| Cab roof above frame | 80.8 in | 80.7 in |
| Cab to sleeper gap | 1.8 in | included in the next two rows |
| 72 in high-roof sleeper: length, roof above frame | 63.0 in, 101.8 in | back of sleeper within 0.4 in, 101.8 in |
| 80 in high-roof sleeper: length, roof above frame | 70.0 in, 106.3 in | back of sleeper within 0.4 in, 106.3 in |
| Sleeper width | 94.5 in | 94.5 in |

The manual's figures do not add up: 48.6 + 74.1 is 122.7 in, not 124. The model keeps the 124 in length and the 74.1 in from axle
to cab, so its front overhang is 1.7 in longer than the printed 48.6. `tests/proportions579.py` checks that row against 124 - 74.1.

## Estimates and assumptions

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Frame underside above ground | 0.754 m (29.7 in) | **Estimate** | The pack's shared frame |
| Hood, fender, grille, bumper, lamp and window positions | see code | **Estimate** | Scaled from figure 3-17 |
| Sleeper and roof fairing shape | see code | **Estimate** | Read from photos; only length, width and roof height are printed |
| Wheelbases | 240, 248 and 190 in | **Assumption** | Chosen for trailer clearance |
| Day cab stack height | 3.70 m | **Assumption** | The drawing shows one stack on the right, without a height |

## Read from photos

Lamp units with a light bar along the top, slim lower lamps, dark centre intake, black air dam, mirrors on one dark arm, black
hood vent with a bright edge, side skirts with recessed steps, side extenders with rubber edges.

## Not verified

- The interior is carried over from the 359. The real 579 dashboard is quite different.
- Frame, axles, tanks and fifth wheel are shared with the 359. The rear of the skirts is simpler than the real one.
- The sleepers have no visible exhaust. Its real position was not checked.
- The luggage doors, vents and windows on the sleepers are approximate.
- The day cab has no roof fairing, as in the manual's drawing. Many real day cabs carry one.
- The red ovals are blank. No logos or hood ornament are included, and no owner's livery was copied.

## Sources

- https://www.peterbilt.com/static-assets/documents/resources/2021_hd_body_builder_manual_v4.pdf (viewed online, not redistributed)
- https://www.peterbilt.com/trucks/on-highway/579 (photos of the current body, viewed and not copied)
- https://www.freightwaves.com/news/peterbilt-reveals-major-redesign-of-flagship-class-8-model-579 and
  https://www.ccjdigital.com/trucks/article/15042839/peterbilt-debuts-new-refreshed-579 (2021 redesign; search summaries only)
- https://en.wikipedia.org/wiki/Peterbilt (2012 introduction)
- https://www.the-blueprints.com/vectordrawings/show/22946/peterbilt_579_sleeper/ (free preview, not used for sizes)
- Photos of the earlier body on Wikimedia Commons, used only to tell the two apart: "Peterbilt (9451414052)" and "Bakersfield,
  (CA) Truck Peterbilt at Flying J Travel Plaza (en2016) (12)"
