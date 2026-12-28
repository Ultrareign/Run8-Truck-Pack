# Peterbilt 362 research

No factory brochure or specification sheet was found. **Nothing below is a verified factory measurement.**

## Dimensions used

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Production | 1981 to 2005 | Secondary | Wikipedia model list |
| Cab length (BBC) | 110 in | Secondary | Range of 54 to 110 in quoted; the longest is modelled |
| Cab width | 96 in | Secondary | Two non-factory sources agree |
| Wheelbase, short | 176 in | Listing | 1988 truck, 48 in flat-top sleeper |
| Wheelbase, standard | 204 in | Listing | 1999 truck, 48 in flat-top sleeper |
| Wheelbase, long | 220 in | Listing | 1987 truck, 36 in sleeper |
| Coupling height | 49 in | Secondary | Fifth-wheel height quoted for a Wilson trailer |
| Bumper to steer axle | 0.70 m | **Estimate** | Two third-party drawings, in tyre diameters |
| Cab roof height | 2.93 m | **Estimate** | Two third-party drawings, in tyre diameters |
| Raised roof height | about 3.65 m | **Estimate** | Scaled from photo |
| Windshield, grille, headlight and bumper sizes | see `truck362.py` | **Estimate** | Drawings, checked by eye on photos |
| Day cab length (BBC) | 54 in | Secondary | Shortest of the quoted range |
| Tyre diameter and width | 1.05 m, 0.275 m | **Estimate** | Typical 11R22.5 |
| Tandem spacing | 1.32 m | **Estimate** | Typical 52 in tandem |

Scaling used tyre diameter as the ruler, so expect errors of several percent.

**Correction:** the first version used 1.36 m and 3.22 m for the first two estimates, from one angled photo.
Both were wrong. `tests/proportions.py` now checks the exported model against the drawings.

**Limits of the drawings:** they are not factory drawings. Read against its own scale bar, the 110 in cab
drawing gives a cab about 2.1 to 2.2 m wide, and undersized tyres and tandem spacing. Only ratios were used,
and the 96 in width was kept. The two drawings differ from each other by up to 7 %.

The listing figures were read from search-result summaries, not from the listing pages themselves.

## Features taken from photographs

- Split flat windshield with separate curved corner panes
- Tall two-panel grille with a chrome surround and centre divider
- Oval badge above the grille (modelled without logo artwork)
- Paired rectangular headlights low on the face
- Deep chrome bumper with tow and air openings
- Assist handles under the windshield, five roof lamps
- Steer axle under the door, round tank directly behind it

## Not established

- Day cab wheelbases. A 1988 day cab was listed at auction, but no dimensions were seen; the model uses 176 in.
- Whether a single-axle day cab was a catalogue configuration.

## Sources

- https://www.the-blueprints.com/vectordrawings/show/26965/peterbilt_362_110-inch_cab/ (free preview only)
- https://www.the-blueprints.com/vectordrawings/show/24257/peterbilt_362/ (free preview only)
- https://commons.wikimedia.org/wiki/File:Peterbilt_362.jpg (1980s truck, front three-quarter)
- https://www.overdriveonline.com/pride-polish/article/14893103/workingcabover-work-in-progress-owneroperator-james-ryans-1989-peterbilt-362 (main visual reference, 1989 truck with raised roof)
- https://barnfinds.com/cabover-icon-1986-peterbilt-model-362 (1986 truck, front)
- https://en.wikipedia.org/wiki/List_of_Peterbilt_vehicles
- https://www.rbauction.com/pdp/1988-peterbilt-362-6x4-t-a-cabover-w--sleeper/14670254
- https://eu.ironplanet.com/for-sale/Trucks-Cabover-Tractor-1999-Peterbilt-362-6x4-T/A-Cabover-w/-Sleeper-Saskatchewan/13861152
- https://showroom.auction123.com/vehicle_selling_solutions/inventory/11537/1987/Peterbilt/362/ID_1236681123.html

Photographs are linked rather than copied because they are copyrighted.
