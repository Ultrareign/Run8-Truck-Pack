# Mack Super-Liner research

Modelled: the **Super-Liner II (RW600/RW700), as built for 1985 to 1993**, with paired rectangular headlamps in the
fenders and the full-width square grille. The first generation (1977 to 1984) had round headlamps, and the Australian
trucks of 2007 onward are a different design; neither was mixed in.

**No factory dimension was found.** Every size below is an estimate or comes from a secondary source.

## How the sizes were set

The main source is a drawing of a truck with a 60 in flat-top sleeper. Its printed scale cannot be right: it would make
the truck 84 in wide. It was rescaled so the bumper is 96 in (2.44 m) wide, and that scale was then tried against other sources:

| Cross-check | Rescaled drawing | Other source |
|---|---|---|
| Sleeper length | 61 in | 60 in, from the drawing's title |
| Cab roof height | 2.71 m | 2.67 to 2.69 m, a forum post quoting 105 to 106 in |
| Grille to back of cab | 2.90 m | 2.87 m, worked out from a photo of an Australian Bicentennial truck with a 230 in wheelbase |

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Overall width | 2.44 m (96 in) | Secondary | Forum post, 96 in without mirrors |
| Bumper to back of cab | 2.92 m (115 in) | **Estimate** | Rescaled drawing |
| Bumper to steer axle | 0.72 m | **Estimate** | Rescaled drawing |
| Cab roof height | 2.70 m | **Estimate** | Drawing and forum post |
| Flat sleeper roof | 2.77 m | **Estimate** | Rescaled drawing |
| High sleeper roof | 3.50 m | **Estimate** | A second drawing (RW 612, 1993), about 3.56 m there |
| Wheelbases | 240 in and 199 in | **Assumption** | Chosen for trailer clearance; a forum post gives 163 to 240 in for the RW603 |
| Stack height | 3.62 and 3.80 m | **Estimate** | Drawing and photos |

The second drawing disagrees about the cab: it puts the back of the cab about 3.1 m from the bumper. The first was
followed because the photo supports it.

`tests/proportionssl.py` compares the exported flat-top truck with the first drawing in bumper widths. The model was built from
that drawing, so agreement there is not independent proof.

## Read from photos

Bright grille frame with a deep plain header, close-set level bars, painted strip of hood each side of it, flat-topped
fenders with a turn signal on the crown, painted peak over the curved two-piece windshield, five bullet lamps, chrome
bumper with its lower corners cut up, round air cleaners with a rubber duct into the hood, stacks behind the cab.

## Not verified

- Factory sleeper types. The flat and raised boxes follow the two drawings; many trucks had aftermarket sleepers.
- The day cab's rear wall. The window there is assumed.
- Air cleaners on both sides. Photos show them singly on either side, and some trucks have none.
- The interior is the shared one, moved to fit. It is not a Mack dashboard.
- Frame, axles, tanks, stacks and fifth wheel are shared with the Peterbilt 359.
- Name plate, side badges and hood ornament are blank shapes. No logos are included and no owner's livery was copied.

## Sources

- https://www.the-blueprints.com/vectordrawings/show/27438/mack_superliner_60_flat/ (free preview, not bought or redistributed)
- https://www.the-blueprints.com/vectordrawings/show/12526/mack_rw_612/ (free preview, not bought or redistributed)
- https://en.wikipedia.org/wiki/Mack_Super-Liner (years, generations, Bicentennial wheelbase)
- https://www.bigmacktrucks.com/topic/3794-superliner-questions/ (width, roof height, wheelbases; search summary only, the
  site refused direct reading)
- Photos on https://commons.wikimedia.org/wiki/Category:Mack_Super-Liner , viewed and not copied: RW612 1988 in Prague, RW 613
  1989, RW 612 1991, 1992 RW dump truck, Innsbruck Econodyne, Bicentennial, Square Nose Mack
