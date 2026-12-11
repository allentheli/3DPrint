# Battle discs: progress log

Newest last. The brief is `CLAUDE.md` in this folder; the roadmap there says what comes next.

## Where things stand (update this when it changes)

- **Job 1 (fifteen test pieces): built and checked, handed over 2026-12-11, not printed yet.**
- Waiting on Allen: the print and his verdict by feel.
- Next (roadmap step 2): lock the base piece from what he reports. Ask him only about game design.
- **How Allen wants handovers (2026-12-11): "Keep this lean."** Build and check the parts yourself, then give him
  **one 3MF with everything on as few plates as fit** (his X2D bed is 256 x 256 mm; he asked: "put them all into the same
  file and fit onto 1 or 2 plates") and a short print note. No tally sheet, no flick-test write-up, no long README. Tell him only about checks
  that fail. He judges the pieces by feel.

## How to rebuild

```bash
pip install -r requirements.txt              # if manifold3d is missing (the repo's usual packages)
(cd tools/render3d && npm install)           # once per session, for the top-view pictures
python -I battle-discs/make_test_pieces.py   # STLs, checks, sections, top views -> output/battle-discs/job1/
python -m pytest -q tests/test_battle_discs.py
```

The run prints a flag for any check that fails (exit code 1), including a piece off the plate. `CHECKS.md`,
`sections/` and `top-views.png` are for your own look; don't hand them over. Hand over `battle-discs-job1.3mf` and
the short print note (`battle-discs/README.md`, in the reply). With his X2D project uploaded again (the Taipei stand
one, `taipei101-2-plinth_1.3mf`), add `--template <it>` so the file opens with his printer, filaments and settings.
Outputs are not in git (`.gitignore`: STL, PDF, PNG).

## 2026-12-11: job 1 built

What was built: `make_test_pieces.py` builds every part from `test_pieces.csv` (one row per printed part), writes
one STL per part plate-side face down, reads each STL back and measures it, draws a cross-section per part and the
top-view sheet. `README.md` is the short print note (P5 light, P10 supports, gluing P15). Tests:
`tests/test_battle_discs.py`. (A tally sheet and a flick-test write-up were made first, then dropped at Allen's
request the same day.)

Results: all 16 parts are single watertight solids; every size, thickness, lift and width matches the table within
0.001 mm (tolerance 0.05); IDs 8.00 mm tall, engravings 0.30 mm deep. Masses at 1.24 g/cm3: P1 2.40 g, P4 4.58 g
(the brief expected about 2.4 and 4.6), P15 base + foot 2.56 g. The checker catches planted errors of 0.06 mm.

Decisions (mine, implementation only):
- **Folder.** The repository's root `CLAUDE.md` is the Charm Maker's runbook, so the brief became
  `battle-discs/CLAUDE.md` and the game lives in `battle-discs/`; the root `CLAUDE.md` points here.
- **Tool.** Python with manifold3d and trimesh (the repository's own 3D stack, already installed and tested here)
  instead of CadQuery or OpenSCAD (the brief: "whichever you can run and verify"; CadQuery was not installed). The
  parameter table is a CSV so it opens in a spreadsheet.
- **Geometry.** Every outline is convex, so the cross-section at height z is the outline moved in by d(z); the edge
  profile d(z) is the table's lift x width drawing with every corner rounded. Rings of the moved-in outline are
  stacked and joined, which gives the exact solid; on the hexagon the cut runs square to each side and follows the
  rounded corners (a cone there; past the 2 mm corner radius the corner turns sharp, so P14's 5 mm band reaches
  5.46 mm in along a corner line).
- **Rounding.** 0.2 mm on every corner of the edge profile, the plate-side edges included (also square edges: P11,
  P12, P15). Engraving edges are not rounded.
- **Hexagon orientation.** Flats along x (corners point along x): the "middle of a side" section is along y, the
  corner section along x.
- **IDs.** Liberation Sans Bold (DejaVu Sans Bold if missing), the P and digits exactly 8.0 mm tall, centred by
  their outline. Plate-side ID mirrored, so it reads correctly with the piece turned over left to right. Dot 2 mm,
  1.5 mm after the ID's end, level with its middle (on the plate side only, none on P15).
- **P15.** Locating ring: centre line 32.4 mm, 0.4 wide, so it runs from 32.0 to 32.8 mm across and its inner edge is
  the foot's edge. The foot's both edges are rounded 0.2 mm. Glue the foot's upper face to the base, so its
  plate-side face touches the table like the other pieces' plate-side faces.
- **Bambu Studio facts** (checked in Bambu Studio's source and X2D profiles on GitHub, master 02.09; the Bambu wiki is
  blocked from the cloud session): the X2D's 0.12 mm preset is "0.12mm High Quality @BBL X2D" (Gyroid infill, so
  100% density pops up "Switch to rectilinear pattern?"); per-object settings via the Global/Objects switch or
  right-click > Edit Process Settings ("Edit in Parameter Table" refuses multi-extruder printers like the X2D);
  the preset's Top shell thickness 0.6 mm would turn P5's 3 top layers into 5, so it is set to 0; support Threshold
  angle is 20 degrees in the 0.12 presets (P10's 8.5-degree band gets support, P7's 31-degree edge does not); I chose
  normal(auto) supports for P10 (only 0.6 mm of height); Bambu Studio shows no grams per object.
- **Estimates** (PrusaSlicer 2.7 here, Bambu-like speeds, each piece alone): P5 light 2.19 g (P4 solid 4.59 g), P10
  with supports 3.13 g, all pieces about 48 g and 2 hours (my guess; Bambu Studio's time is the real one). PrusaSlicer
  warns "loose extrusions" on P10 without supports (gone with supports) and "long bridging" on P3, P8, P13 (the
  plate-side ID is bridged over; at most 8 mm).

Not tested: nothing is printed; the Bambu Studio steps were not clicked through (no Bambu Studio here).

## 2026-12-11: one 3MF on one plate

Allen: "Give me 3mf files ... put them all into the same file and fit onto 1 or 2 plates." `make_test_pieces.py`
now also writes `battle-discs-job1.3mf` with `tools/bambu_project.py`: all 16 parts on one plate in a 4 x 4 grid
(52 x 50 mm pitch, at least 6.4 mm apart, the front 40 mm of the bed clear), each its own object named after its row.
P5's light settings and P10's supports are stored on those objects (`OBJECT_SETTINGS`; keys and the support type
value checked in Bambu Studio's PrintConfig.cpp). Read back: 16 watertight objects, each identical in volume to its
STL. Made without his template (not uploaded in this session); Bambu Studio's source suggests a non-Bambu 3MF opened
with File > Open Project keeps per-object settings, but that is not confirmed, so the note says how to check for the
settings icon and set them by hand if missing.
