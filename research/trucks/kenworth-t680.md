# Kenworth T680 research

Modelled: the **T680 "Next Gen" with the standard hood (124.6 in cab), the body Kenworth launched in February 2021**. The first T680
dates from 2012 and has a wider grille with a cross bar, other lamps and another bumper. The two were not mixed. The body builder
manual used here is dated January 2022 and all its T680 drawings show the newer front, matched against Kenworth's 2021 brochure.
The same manual also covers a shorter "MX optimized" hood (118.6 in), which was not modelled.

## Dimensions printed by Kenworth

Source: Heavy Duty Body Builder Manual, 01/2022, section 3, PDF pages 31 (day cab), 46 (76 in high roof) and 48 (76 in mid roof).
Heights are measured from the bottom of the frame rail.

| Item | Printed | Model |
|---|---:|---:|
| Front of bumper to back of cab | 124.6 in | 124.9 in |
| Front of bumper to steer axle | 50.5 in | 50.8 in |
| Steer axle to back of cab | 74.1 in | 74.1 in |
| Steer axle to end of side fairing, day cab | 90.6 in | 90.8 in |
| Steer axle to end of side fairing, sleepers | 159.0 in | 159.0 in |
| Width over the mirrors | 119.7 in | 119.9 in |
| Cab width at the rear | 82.7 in | 82.1 in |
| Cab roof above frame | 83.8 in | 83.7 in |
| Front of bumper to back of the 76 in sleeper | 190.1 in | 190.4 in |
| Front of bumper to end of the side extenders | 208.5 in | 208.7 in |
| High roof above frame; top of its trailing edge | 125.9 in; 127.5 in | 125.7 in; 127.9 in |
| Mid roof above frame | 104 in | 104.0 in |
| Sleeper width; width over the extenders | 94.7 in; 99.0 in | 95.0 in; 98.3 in |
| Day cab rear windows, 11.3 / 35.1 / 11.3 in wide, 18.3 in high, sill 53.6 in | as printed | built to these |
| Sleeper rear window, 35 x 18.1 in, sill 51 in | as printed | built to these |

The "76 in" sleeper adds 65.5 in behind the back of the cab in these drawings; 76 in is Kenworth's own name for it.
`tests/proportionst680.py` checks the rows above except the windows.

## Estimates and assumptions

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Frame underside above ground | 0.754 m (29.7 in) | **Estimate** | The pack's shared frame |
| Hood, fender, grille, bumper, lamp, vent, door and window positions | see code | **Estimate** | Scaled from pages 36, 46 and 48 |
| Roof curves | see code | **Estimate** | Scaled from pages 46 and 48; only the heights are printed |
| Bumper curve seen from above | see code | **Estimate** | No top view exists; carried over from the 579 and adjusted by eye |
| Wheelbases | 248 in sleepers, 200 in day cab | **Assumption** | Not printed. The sleeper drawings scale to about 223 in, but that left 4 cm between extenders and trailer |
| Day cab stack height | 3.70 m | **Assumption** | No height given |

## Read from the brochure photos

Two-panel mesh grille with a bright frame and centre bar, lamps with a light blade and two projectors, amber turn signal along the
trailing edge of the fender, mesh vent under a bright blade by the windshield, mirrors on two arms, one-piece roof, dark extenders,
side fairings with two recessed steps and a rubber lower edge.

## Not verified

- The interior is carried over from the 359. The real T680 dashboard is quite different.
- Frame, axles, wheels, tanks and fifth wheel are shared with the 359. Wheel covers and drive-axle fairings are left out.
- The cab skin follows the 579, which uses the same 2.1 m PACCAR cab, with its own window line, corners and width.
- The day cab has no roof fairing. The manual draws it dashed, as an option.
- The sleepers have no visible exhaust. Its real position was not checked.
- Badges are blank. No logos are included and no owner's livery was copied.

## Sources

- https://www.kenworth.com/media/vfklt30z/hd-bbm-2022.pdf (viewed online, not redistributed)
- https://fr.kenworth.com/media/pcuhr44z/t680-ng-06-04-2021.pdf (2021 brochure, viewed and not copied)
- https://www.kenworth.com/trucks/t680/ (current body)
- https://www.ccjdigital.com (article 15042893, 2021 launch; search summary only)
- "2022 Kenworth T680 in White, Front Right, 10-05-2022" on Wikimedia Commons, used only to tell the two bodies apart
