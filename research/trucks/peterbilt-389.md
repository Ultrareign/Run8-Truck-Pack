# Peterbilt 389 research

Modelled: the **389-131**, the long-hood set-forward-axle truck, as shown in Peterbilt's 2021 body builder manual. The 389
replaced the 379 for 2007 and Peterbilt marked its end in 2023. The shorter 389-123 and the 589 that followed were not mixed in.

The main sizes come from the maker's own drawings of this model, not from third-party drawings.

## Dimensions printed by Peterbilt

Source: 2021 Heavy Duty Body Builder Manual, figures 3-5 and 3-19 and table 3-2. The manual marks its overall dimensions
"for reference only". Heights are measured from the bottom of the frame rail.

| Item | Printed | Model |
|---|---:|---:|
| Front of bumper to back of cab | 131.6 in | 131.9 in |
| Front of bumper to steer axle | 31.0 in | 31.3 in |
| Width over the fenders | 94.8 in | 95.6 in |
| Width over the mirrors | 116.7 in | 116.7 in |
| Cab roof above frame | 79.4 in | 79.4 in |
| Cab to sleeper gap | 2.3 in | included in the next two rows |
| 72 in high-roof sleeper: length, roof above frame | 63.0 in, 99.4 in | back of sleeper within 0.3 in, 99.4 in |
| 58 in low-roof sleeper: length, roof above frame | 48.0 in, 83.5 in | back of sleeper within 0.3 in, 83.5 in |
| Sleeper width | 94.5 in | 94.5 in |

Peterbilt's "72 in" and "58 in" names are longer than the sleeper bodies, which are 63 and 48 in.
The model's lengths run 0.3 in over because tow openings and the plate stand slightly proud of the bumper.
`tests/proportions389.py` checks these on the exported files.

## Estimates and assumptions

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Frame underside above ground | 0.754 m (29.7 in) | **Estimate** | The pack's shared frame. The manual's axle tables plus a usual tyre radius give about 29 to 31 in |
| Hood, grille shell, bumper, lamp and air cleaner positions | see code | **Estimate** | Scaled from figure 3-5 |
| Windshield glass height | 19 in | **Estimate** | Figure 3-20 prints 20 in; the shared cab gives 19 |
| Wheelbases | 256, 240 and 222 in | **Assumption** | Chosen for trailer clearance |
| Stack height | 3.96 m | **Assumption** | Same as the pack's 379 |

## Read from photos

Swept oval lamp pods with two round lamps and an amber outer end, flat bumper with creased and upswept ends, bright strip
between fender and bumper, screened air cleaners, tall mirrors on bent tube frames, dark bracket panel behind the front wheel.

## Not verified

- The sleeper's door, vents and window follow the 379 model. The manual's drawing shows a similar door and upper vent.
- The interior is carried over from the 359. The real 389 dashboard is different.
- Frame, axles, tanks, step boxes and fifth wheel are shared with the 359. Exhaust after-treatment boxes are not modelled.
- Roof lamps are the older round bullet type; later trucks often have flatter ones.
- The grille mesh is a plain grid, not the maker's punched pattern.
- The red ovals are blank. No logos or hood ornament are included, and no owner's livery was copied.

## Sources

- https://www.peterbilt.com/static-assets/documents/resources/2021_hd_body_builder_manual_v4.pdf (viewed online, not redistributed)
- https://www.peterbilt.com/static-assets/documents/resources/model_389_sales_sheet.pdf (sleeper names, front view photo)
- https://www.peterbilt.com/trucks/models/389 and https://www.overdriveonline.com/change-meets-tradition/ (dates, 131 in; search summaries only)
- https://www.the-blueprints.com/vectordrawings/show/18057/peterbilt_389-131/ (free preview, not used for sizes)
- Photos on Wikimedia Commons, viewed and not copied: "2016 Peterbilt 389 in Yellow, Front Left", "Red 2012 Peterbilt 389 on W
  Lone Mountain Rd", "Peterbilt 389 on the road"
