# Freightliner FLB research

Modelled: the **FLB cabover with the set-back front axle**, as built in the 1990s, with the wide barred grille, turn
signals beside the headlamps, and the deep moulded bumper that wraps back to the wheels. The earlier FLA and FLT and
the later Argosy were not mixed in.

**No factory dimension was found.** Every size below is an estimate or comes from a secondary source.

## How the sizes were set

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Cab width | 2.38 m (94 in) | **Estimate** | Scaled from a New Zealand licence plate, taken as 360 mm wide, in a straight-on photo. The drawing's own scale gives 2.26 to 2.29 m |
| Bumper to back of cab, raised roof | 104 in | **Estimate** | Drawing: 1.075 cab widths, which is 101 in. A 104 in Freightliner cab is confirmed for the older FLT, and a fan chart lists it for the FLB |
| Bumper to back of cab, flat roof | 86 in | Secondary | Fan chart; a driver forum also describes an 86 in cab |
| Bumper to back of cab, day cab | 75 in | Secondary | Fan chart only |
| Bumper to steer axle | 1.30 m | **Estimate** | Drawing: 0.56 cab widths |
| Raised roof height | 3.86 m | **Estimate** | Drawing: 1.64 cab widths |
| Flat roof height | 3.00 m | **Estimate** | Judged from photos |
| Wheelbases | 176, 158, 146 in | **Assumption** | Chosen for trailer clearance |
| Stack height | 3.95 and 3.60 m | **Estimate** | Judged from photos |

`tests/proportionsflb.py` compares the exported raised-roof model with the drawing and the photo in cab widths. The model
was built from the same pictures, so agreement there is not independent proof. The 1010 mm printed on the drawing is the
tyre diameter, not an axle position.

## Read from photos

The one-piece-per-side windshield under a painted brow with five lamps; raised painted surround around the grille; oval
vent above it; slots between grille and bumper; step pocket ahead of the wheel; rubber arch lip; low kerb window in the
right door; three-section bumper with five slots. Black bumpers were seen on working trucks, painted ones on others.

## Not verified

- Production years. Sources disagree: a fan chart gives 1987 to 1997, while photo captions name 1998 and 1999 trucks.
- Which cab lengths, roofs and axle positions were sold together.
- The flat-roof back and the day cab as a whole. No clear photo of either was found.
- The skylight, bunk windows and vent doors follow the drawing; trucks varied.
- The interior is the shared one, narrowed to fit. It is not a Freightliner dashboard.
- Frame, axles, tanks, stacks, air cleaners and mirrors are shared with the Peterbilt 362.
- The grille emblem and side nameplate are blank shapes. No logos are included and no owner's livery was copied.

## Sources

- https://www.the-blueprints.com/vectordrawings/show/26854/freightliner_flb_platform/ (free preview, not bought or redistributed)
- https://www.deviantart.com/misterpsychopath3001/art/Freightliner-FLA-and-FLB-cabover-1051095497 (fan chart of cab lengths)
- https://www.truckinginfo.com/articles/great-american-trucks-the-freightliner-cabover-tractors (104 in cab on earlier models)
- https://www.thetruckersreport.com/truckingindustryforum/posts/6247616 and nearby posts (FLA and FLB differences, 86 in cab;
  search summary only)
- Photos on https://commons.wikimedia.org/wiki/Category:Freightliner_FLB and
  https://commons.wikimedia.org/wiki/Category:Freightliner_FLB_semi-trailer_tractors , viewed and not copied: Bekins Van Lines,
  Stuarts Transport, New Zealand Trucks 191, 214 and 223, Moviefleet
