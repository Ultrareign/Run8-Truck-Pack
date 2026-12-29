# Kenworth K100 research

Modelled: the **K100E**, the 1984-on version of the K100 cabover, with paired rectangular lamps, a two-piece
windshield with curved corner glass, and the painted roof brow. Earlier trucks with round lamps were used only for
shapes both versions share. The later Australian K-series was not mixed in.

**No factory dimension was found.** Every size below is an estimate.

## How the sizes were set

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Cab width | 2.34 m (92 in) | **Estimate** | 2.35 m scaled from a 12 in licence plate in a straight-on photo; 2.29 m by the 1986 drawing's own scale |
| Bumper to back of cab, flat roof | 90 in | **Estimate** | Drawing: 1.00 cab widths. 90 in is also in a hobbyist's list of K100 sizes |
| Bumper to back of cab, day cab | 50 in | **Estimate** | Day cab drawing: 0.53 cab widths, about 49 in. 50 in is in the same list |
| Bumper to back of cab, Aerodyne | 110 in | **Assumption** | In the same list, but not tied there to the Aerodyne |
| Bumper to steer axle | 0.70 m | Secondary | 711 mm printed on the drawing |
| Flat roof height | 2.89 m | **Estimate** | Drawing |
| Aerodyne height | 3.44 m | **Estimate** | Scaled by eye from two photos of one truck |
| Wheelbases | 204, 184, 152 in | **Assumption** | Chosen for trailer clearance. Sale listings show 202 in (1986) and 180 in (1983) |
| Stack height | 3.80 and 3.45 m | **Estimate** | Photos and drawing; varies by order |

`tests/proportionsk100.py` compares the exported models with the drawings in cab widths. The model was built from the
same pictures, so agreement there is not independent proof. The two drawings use different scales, and the drawn
tyres and axle spacing are too small for that cab, so only proportions were taken from them.

## Read from photos

The V-shaped Aerodyne prow with two swept windows and its slanted shoulders; grille arch with round holes above the
screen; bullet roof lamps on the flat roof and flush lamps on the Aerodyne; full-height grab rails; shield-shaped
latches; bunk vent doors; louvre on the right of the face; rail over the door that carries the mirror.

## Not verified

- Which cab lengths were sold with the Aerodyne roof in which years.
- The rear of the Aerodyne roof. No clear rear view was found, so it is modelled flat.
- The interior is the shared one, narrowed to fit. It is not a Kenworth dashboard.
- Frame, axles, tanks, battery box and bumper details are shared with the Peterbilt 362.
- The grille crest and side nameplate are blank shapes. No logos are included and no owner's livery was copied.

## Sources

- https://www.the-blueprints.com/vectordrawings/show/22045/kenworth_k-100_cabover and
  https://www.the-blueprints.com/vectordrawings/show/16737/kenworth_k_100_day_cab (free previews, not bought or redistributed)
- https://www.modelcarsmag.com/forums/topic/156578-kenworth-k100/ (hobbyist list of cab lengths: 50, 63, 73, 86, 90, 108, 110,
  112 in. The page refused to open, so this comes from a search result's summary of it)
- https://shorelinetruckparts.com/history-of-the-kenworth-k100 (Aerodyne introduced in 1976; search summary only)
- https://www.wikipedia.com/wiki/Kenworth (became the K100E in 1984; search summary only)
- Photos on https://commons.wikimedia.org/wiki/Category:Kenworth_K100 and
  https://commons.wikimedia.org/wiki/Category:Kenworth_K100E , viewed and not copied: K100boxtruck (two views, Aerodyne),
  Kenworth Cabover Semi Truck & Trailer, Kenworth K-100 1991, BotCon 2010, Kenworth K100 MD1 and MD2, Moses Lake
