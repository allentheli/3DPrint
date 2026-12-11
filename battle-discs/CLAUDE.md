# Battle disc game: project brief

Saved from Allen's brief of 2026-12-11, word for word below the line, except the last section, which his
message cut off (see the note there). What has been built and decided since is in `PROGRESS.md`: read it
first. The rest of this repository is the Charm Maker and other models (`../CLAUDE.md`); this game lives
only in this folder.

---

## How to work with me
- I don't code. Write and run everything yourself, and explain results in plain language.
- Make implementation choices yourself. Ask me only about game-design decisions.
- Printer: Bambu Lab X2D, sliced in Bambu Studio. All printed parts are PLA. No TPU. A steel washer sealed inside a piece is allowed later for weight.
- Play surface: a wooden table. Players are adults and children aged 4 and 7, so no sharp points and no small loose parts.
- First, save this brief as CLAUDE.md in the project folder. Keep a PROGRESS.md log of what you built and decided, so a later session can pick up.

## The game
A two-player tabletop game based on 鬥片 / 拼拼 (尪仔仙), a Taiwanese children's game from the 1990s. Players take turns flicking a flat plastic piece with one finger. Landing on top of an opponent's piece captures it.

Flicks are part of the skill:
- Straight flick: the piece slides.
- Down-and-forward flick on the back edge, like a skateboard ollie: the piece hops.
- Hard downward flick: the piece can fly and may flip.
- Small flick when the target is close.

Draft rules: one finger, one motion. Stacking on top captures. A piece that ends up under another is out, whoever shot. A piece that leaves the table is out. A piece that lands upside down plays on.

## Design so far (all untested)
- Base piece: about 40 mm across. Originals were 2 to 4 mm thick and weighed 2 g or less. Both thin and thick ones existed, so thickness can vary by class.
- Five classes are drafted as small variations of the base piece: Flat (round pawn), Curl (teardrop, strong attack, weak defence), Pagoda (octagon, domed faces), Idol (larger commander with a raised figure), Ram (hexagon slab that slides and cannot hop). Classes differ modestly, so skill can beat class.
- A piece can be built from more than one printed part, for example a base with a design that fits on top. Keep the working rim in one part, so the edge stays crisp and no seam lands on it.
- Version 1 is pieces only: two teams with identical pieces in two colours, played on a bare table. Version 2 adds an arena with walls. Themed teams, such as mermaids against unicorns, come later.

## The open problem
The base piece is the least certain part. A down-and-forward flick tips the nose up only if the finger presses on a part of the piece that hangs past its resting footprint. Call that overhang the band. The working theory is that the band must be a few millimetres wide for a fingertip, and wide compared with the thickness, so a narrow 45° chamfer may only slide. A straight back edge, as on a hexagon, may also tip more steadily than a round one, because it rocks on a line and not on a point. All of this is untested, and the first print exists to test it. Solid PLA is also heavier than the originals.

## Roadmap
1. First print: fifteen plain test pieces (this job).
2. Lock the base piece from my flick-test results.
3. Five classes as plain shapes, two of each.
4. Final two-team set for version 1.
Later: the arena (version 2), then themes. Do only step 1 now.

## Job 1: fifteen test pieces
Write one parametric script (CadQuery or OpenSCAD, whichever you can run and verify) that builds every part from a single parameter table and exports one STL per printed part.

Geometry: the plate-side face is at Z = 0 and the upper face is at Z = T. Each face has an edge given as lift × width: a straight cut that starts on the face, at a distance of width in from the outline, and ends on the rim at a height of lift from that face. So 0.6 × 0.6 is a 45° chamfer, and 0.6 × 4.0 is a slope of about 8.5°. Square means no cut.

Outlines: P1 to P12 and P15 are discs 40.0 mm across. P13 and P14 are regular hexagons, 40.0 mm across the flats, with corners rounded to a 2 mm radius. On the hexagons the edge cut runs square to each side and follows the rounded corners.

| ID | T (mm) | Plate-side edge | Upper edge | Print | Tests |
|---|---|---|---|---|---|
| P1 | 1.6 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Thinnest |
| P2 | 2.0 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Reference |
| P3 | 2.4 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Thickness step |
| P4 | 3.0 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Thickness step |
| P5 | 3.0 | 0.6 × 0.6 | 0.6 × 0.6 | Light: 2 walls, 3 top and bottom layers, 10% infill | P4 with less weight |
| P6 | 3.0 | 0.6 × 0.6 | 0.6 × 5.0 | Solid | Thick, wide band |
| P7 | 2.0 | 0.6 × 1.0 | 0.6 × 1.0 | Solid | Edge of about 30° |
| P8 | 2.0 | 0.6 × 0.6 | 0.6 × 3.0 | Solid | Wide band, one face |
| P9 | 2.0 | 0.6 × 0.6 | 0.6 × 5.0 | Solid | Wider band, one face |
| P10 | 2.0 | 0.6 × 4.0 | 0.6 × 4.0 | Solid, with supports | Wide band, both faces |
| P11 | 2.0 | 0.6 × 0.6 | Square | Solid | One-sided chamfer |
| P12 | 2.0 | Square | Square | Solid | Control: should only slide |
| P13 | 2.0 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Hexagon version of P2 |
| P14 | 2.0 | 0.6 × 0.6 | 0.6 × 5.0 | Solid | Hexagon version of P9 |

P15 is a two-part piece that gets a wide band on both faces without supports:
- Base: a disc 40.0 mm across and 1.4 mm thick. Plate-side edge square, upper edge 0.6 × 4.0. Engrave a locating circle 32.4 mm across, 0.3 mm deep and 0.4 mm wide, on the plate-side face.
- Foot: a disc 32.0 mm across and 0.6 mm thick.
- I glue the foot to the centre of the base's plate-side face. Assembled, the piece is 2.0 mm thick with a 4 mm band lifted 0.6 mm on both faces.

Details:
- Round sharp corners by about 0.2 mm where the geometry allows.
- Engrave the ID 0.3 mm deep in the centre of both faces, about 8 mm tall, readable on each face. On P15, engrave the upper face of the base only.
- Add a 2 mm dot, 0.3 mm deep, beside the ID on the plate-side face only. Skip it on P15.
- Report each part's volume and its mass at 1.24 g/cm³. Solid discs should run from about 2.4 g (P1) to 4.6 g (P4).

Checks before you hand over:
1. Measure each mesh: size, thickness, and the lift and width of each edge. Show a table against this spec and flag anything off by more than 0.05 mm.
2. Confirm every part is watertight.
3. Render a cross-section image of each part and one sheet of top views, and look at them yourself. For the hexagons, cut one section through the middle of a side and one through a corner.

Deliverables:
- One STL per printed part, plate-side face down: P1.stl to P14.stl, P15_base.stl and P15_foot.stl.
- The script and its parameter table.
- A README with the print settings, click-by-click Bambu Studio steps, and the flick test. Include how to give P5 its light settings and P10 its supports when all parts share one plate, and how to glue P15. Check current Bambu Studio documentation for these steps instead of relying on memory.
- A one-page printable tally sheet for the flick test.

Print settings: PLA, 0.4 mm nozzle, 0.12 mm layers, 100% infill for solid parts. Elephant-foot compensation on, at about 0.15 mm. Supports for P10 only. P7's plate-side edge is a steep overhang: print it without supports. Print all parts flat on one plate, and have me note whether the plate is smooth or textured.

Flick test:
1. Quick screen: 5 straight flicks and 5 down-and-forward flicks per piece. Note whether it slides, rocks or hops, and roughly how far

> **Note (2026-12-11):** Allen's message ended mid-sentence here. Later the same day he dropped the written flick
> test and the tally sheet: "I will judge the pieces by feel." See `PROGRESS.md` for how he wants handovers.
