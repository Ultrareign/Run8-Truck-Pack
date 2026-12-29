# International CO9670 research

Modelled: the **CO9670 XL cabover, built from 1981 until it became the 9600 in 1989**. It has a trapezoid upper grille with a
plate above it, a separate lower panel with one rectangular lamp at each end, and a set-forward front axle. The later 9600
badging and the set-back-axle 9700 and 9800 were not mixed in.

**One factory figure was found:** a press photo caption gives a 110 in bumper-to-back-of-cab version. Everything else below
is an estimate or comes from a secondary source.

## How the sizes were set

The main source is a drawing of a 9600 with a 60 in sleeper. The 9600 is the same cab under its later name. The drawing's
printed scale makes the truck about 87 in wide, so it was rescaled so that the front of the bumper to the back of the cab is
110 in. That scale was then tried against other sources:

| Cross-check | Rescaled drawing | Other source |
|---|---|---|
| Cab width | 2.37 m | 2.40 m, from a 12 in licence plate in a near straight-on photo |
| Tyre diameter | 1.08 m | 1.05 to 1.10 m, usual sizes for these trucks |
| Roof height | 2.93 m | 2.9 m, from a side photo scaled by its tyres |

That the drawing shows the 110 in cab is an assumption. The two checks above support it.

| Item | Value | Confidence | Basis |
|---|---|---|---|
| Bumper to back of cab, double bunk | 2.79 m (110 in) | Factory caption | Press photo TF-43891 |
| Bumper to back of cab, single bunk | 2.18 m (86 in) | Secondary | Web search summary; the page was not identified. A side photo scales to about 88 in |
| Bumper to back of cab, day cab | 1.73 m (68 in) | **Weak** | The same search summary only |
| Cab width | 2.38 m | **Estimate** | Drawing and licence plate |
| Roof height | 2.93 m | **Estimate** | Drawing and side photo |
| Bumper to steer axle | 0.74 m | **Estimate** | Drawing |
| Wheelbases | 204, 196 and 166 in | **Assumption** | Chosen for trailer clearance |
| Side extender length | 0.40 m | **Estimate** | Side photo |
| Deflector height and shape | 0.73 m above the roof | **Estimate** | One press photo |
| Stack heights | 3.80 and 3.55 m | **Assumption** | By eye from photos |

`tests/proportions9670.py` compares the exported 110 in truck with the drawing and one photo in cab widths. The model was
built from those pictures, so agreement there is not independent proof. The drawing and the photo differ by about 10% on the
width of the lamp panel, and the model sits between them.

## Read from photos

Louvred intake on the right of the face, wash handle and wiper covers under the glass, thin roof lip, five bullet lamps,
sloped-sided wheel opening with a step hung in it, step pocket behind the wheel, full-height rail behind the door and a
shorter one on the sleeper, narrow bunk window, bright quarter fenders, kerb window in the right door.

## Not verified

- The day cab. No photo of a 9670 day cab was seen; its rear wall and window are assumed.
- The interior is the shared one, moved to fit. It is not an International dashboard.
- Frame, axles, tanks, stacks, mirrors and fifth wheel are shared with the Peterbilt 362.
- The two air cleaners behind the sleeper are shared parts, not taken from a 9670.
- Name plates and emblems are blank. No logos are included and no owner's livery was copied.

## Sources

- https://oldinternationaltrucks.com/photo-archives/coes-cab-engines/ (press photos and the 110 in caption; viewed, not copied)
- https://www.the-blueprints.com/vectordrawings/show/22657/international_9600_60-inches_flat/ (free preview, not bought or redistributed)
- https://en.wikipedia.org/wiki/International_9000_(COE) (years, generations, the 9600 name)
- Photos on Wikimedia Commons, viewed and not copied: "International 9670 cab-over tractor MD1" (side view), "1984
  International CO9670 Cabover", "1985 International Cabover" (three views), "1985 International Eagle Cabover"
