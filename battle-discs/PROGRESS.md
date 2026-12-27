# Battle discs: progress log

Newest last. The brief is `CLAUDE.md` in this folder; the roadmap there says what comes next.

## Where things stand (update this when it changes)

- **Job 1 (fifteen test pieces): printed 2026-12-12.** Allen: "They are all far too flat. Only the wide-band pieces
  (P6, P8, P9, P10, P14) lifted at all, and only a little. The narrow 45° edges did nothing." He then sent a design
  update (bases and tops, cats in costume; in `CLAUDE.md`, and it wins over the older sections) and job 2.
- **Job 2 (band and top test pieces): printed 2026-12-12 (both plates), plus the tighter plug tiles.** Plug fit
  locked at 11.88 mm across the flats (below). His verdict (word for word in `CLAUDE.md`): B1-B8 all work and stay as
  a variety; B9 same as B4; drop B12, B13 and pocketed bases (sturdy under tops); bases and tops print separately (no
  B14); tops all fine; pieces bump instead of going over, because the band stops 1.6 mm under the top.
- **Job 3: built 2026-12-12, not printed.** Allen's rules for bases and toppers (word for word in `CLAUDE.md`):
  four outlines with ports, one height, toppers are the cats. **No walls** (Allen, 2026-12-12: "Let's just do no
  wall"): every base has the 0.3 mm rim, so every base has the 2.6 mm lift and is 3.5 mm tall; bands differ by width
  (5, 8, 11) and outline. Job 3 = the four outline bases R7 (round, B7), H6 (hexagon, B6), S7 (star, B7), F8 (flower,
  B8), and C1b and C5b (C1 and C5 with the 11.88 plug) to try on them; E1-E8 dropped. Waiting on: do pieces go
  over each other now. The hexagon and star have pointed corners (Allen: "crisper/sharper edges").
- **Tops: two sets (Allen, 2026-12-12):** the cat army (his concept sheet) and a set inspired by Chinese chess, cats
  first. Cat tops: second sheet sent (his own drawings cut out of his concept sheet by `cat_tops.py`, weapons moved
  out), waiting on his OK before the printable tops.
  Next after that: the cat toppers (his concept sheet; not started). Ask him only about game design.
- **How Allen wants handovers (2026-12-11): "Keep this lean."** Build and check the parts yourself, then give him
  **one 3MF with everything on as few plates as fit** (his X2D bed is 256 x 256 mm; he asked: "put them all into the same
  file and fit onto 1 or 2 plates") and a short print note. Two plates in one file only work with his template (see
  2026-12-12 below); without it, one file per plate. No tally sheet, no flick-test write-up, no long README. Tell him only about checks
  that fail. He judges the pieces by feel.

## How to rebuild

```bash
pip install -r requirements.txt              # if manifold3d is missing (the repo's usual packages)
(cd tools/render3d && npm install)           # once per session, for the top-view pictures
python -I battle-discs/make_test_pieces.py   # job 1: STLs, checks, sections, top views -> output/battle-discs/job1/
python -I battle-discs/make_test_pieces.py --job 2 --template output/templates/taipei101-lamp-2-plates.3mf
                                             # job 2 (job2.py, job2_pieces.csv) -> output/battle-discs/job2/
python -I battle-discs/make_test_pieces.py --job 2 --set job3 --template output/templates/taipei101-lamp-2-plates.3mf
                                             # job 3 (job3_pieces.csv, outline_bases.py) -> output/battle-discs/job3/
python -m pytest -q tests/test_battle_discs.py   # about a minute
```

The run prints a flag for any check that fails (exit code 1), including a piece off the plate. `CHECKS.md`,
`sections/` and `top-views.png` are for your own look; don't hand them over. Hand over `battle-discs-job1.3mf` and
the short print note (`battle-discs/README.md`, in the reply). Job 2 the same: `battle-discs-job2.3mf` (two plates,
made with `--template`) and, since he asked for them, a zip of the STLs. The template is his X2D project
`taipei101-lamp-2-plates.3mf` (uploaded 2026-12-12, kept in `output/templates/`, not in git): a new session asks him
to upload it again. Without a template the run writes one file per plate (`-plate1.3mf`, `-plate2.3mf`), with no
settings on the pieces; that version's README is in git history.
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

## 2026-12-12: job 1 printed; job 2 built

Allen's job 1 results, his design update and the job 2 brief are in `CLAUDE.md`, word for word.

What was built: `job2.py` builds the 26 printed parts of job 2 from `job2_pieces.csv`, run through the job-1 script
(`make_test_pieces.py --job 2`; Allen: "Same script and rules as Job 1"), with job 1's methods (`loft`, rounded
profiles, IDs, measuring). It writes one STL per part lying the way it prints, measures each file back, writes
`battle-discs-job2.3mf` (plate 1: B1-B13, S1, TP1-TP4, no supports; plate 2: C1-C7 and B14, supports set on those eight
objects) and, for a look, sections and plate pictures. `README.md` is now the job 2 print note.

Results: all 26 parts single watertight solids; every checked number within 0.05 mm (most within 0.005): sizes,
thicknesses, rim lift and width both sides of two cuts, B9's arc (radius 18.68, leaves the face 8.0 in, lift 1.8),
pockets, the hole and plugs (flats, corners, chamfers), B12's ramp (starts at x = 10 on a straight line, lift 1.8 at
the tip), B13's saucer (flat to 17.5, 45 degrees, 2.5 at the rim, shell 1.4), the caps, C2's dome, C3's wall, the arms
(reach, width, 1.0 drop from 20.4, top level with the cap), IDs 0.3 deep where drawn. Planted errors of 0.06-0.07 mm
are caught (tests). Masses at 1.24 g/cm3: B1 3.86, B2 3.64, B3 4.58, B4 4.25, B5 3.96, B6 5.54, B7 5.07, B8 4.65,
B9 4.56, B10 3.57, B11 4.13, B12 4.94, B13 2.35, S1 3.75, TP1-TP4 0.81-0.83, C1 2.59, C2 4.40, C3 3.80, C4 2.70,
C5 2.79, C6 2.92, C7 3.00, B14 4.27 (every brief estimate within 0.1 g; B2, B5, B8 and B11 a touch under).
PrusaSlicer (each part alone): all slice; "long bridging" only over the plate-side IDs, as in job 1; about 64 g for
plate 1 and 38 g for plate 2 with supports; my guess 2.5 h and 1.7 h (Bambu Studio's number is the real one).

Decisions (mine, implementation only):
- **Which face is "top".** Bases are played band-down, so the face that prints on the plate (the flat one with the
  0.6 x 0.6 edge) is the top in play: the caps sit on it and the plug goes in from that side. A base's "plate-side"
  ID is therefore the one seen in play, mirrored in the file so it reads from above.
- **Hexagons.** Hole and plugs have their corners on +-x (like job 1's hexagons), so arms along +x (C4-C6) and +-x (C7)
  point at corners. The hole is chamfered both ends; the plug only at its free end (the brief), corners rounded 0.6.
  Each plug runs 0.5 mm into its tile or cap so the two are one solid.
- **Roundings.** 0.2 mm on every corner of the turned and lofted shapes (bands, rims, pocket edge and floor corner, tile
  edges, cap undersides, the arm drop's lower edge); 0.6 on the tops' top edges (caps, dome edge, wall, arms). Not
  rounded: hole and plug chamfer edges, engraving edges, and the arms' underside edges between the cap and 20.4 mm.
- **B9.** The arc is the circle tangent to the face 8.0 mm in and through the rim at a lift of 1.8: radius 18.68 mm.
- **B12.** Tail on +x. The edges, the ramp's included, are rounded 0.2 by shrinking the sharp shape 0.2 and rolling a
  0.2 ball over it (exact, since the shape is convex). ID and a 12 mm arrow pointing to -x on both faces, plus the dot.
- **B13.** "1.4 mm thick" is measured square to the surface, so the shell's top meets the vertical rim 4.48 mm up. Its
  45-degree tip is rounded 0.2 mm, which takes the height to 4.20 mm (any rounding of that corner costs height; told
  Allen in one line).
- **B14.** B4 turned over, ID and dot only on the flat face (up while printing): on the band face, which lies on the
  supports, the letters would fill with support.
- **S1's ID.** On the plate-side face 12.2 mm toward -y (between the hole and the rim, where it fits), dot beside it.
- **Tiles.** The digit is on the tile's plate-side face (the plug fills most of the other), mirrored like the IDs, no
  dot.
- **Tops.** ID on the cap's top; on C2 it follows the dome, 0.3 mm deep. C3's wall is centred on +y, its ends round in
  plan (radius 1.25), end centres at whole degrees, 119.6 degrees tip to tip. The arm's drop starts on a circle of
  20.4 mm round the centre (0.4 mm clear of the base's rim everywhere).
- **Supports.** normal(auto) on the plate-2 objects (an even, flat finish under the caps, which sit on the base); the
  plate's own setting stays off, because supports on plate 1 would grow inside the plate-side IDs.
- **Layout.** Plate 1: rows of four 10 mm apart, the tiles as a 2 x 2 block 6 mm apart. Plate 2: rows C7 C6 C5 / C4 C1
  C2 / C3 B14, 10 mm apart. Both centred on (128, 136); the 3MF was read back (26 watertight objects, volumes equal to
  the STLs, at least 6 mm apart, all on the bed).

Not tested: nothing printed; the Bambu Studio steps not clicked through (no Bambu Studio here); made without his X2D
template (same as job 1, which he printed).

## 2026-12-12: easy-release supports for job 2's plate 2

Allen: "I won't be sanding much, research to see how we can have the right setting to make the support to be easily
removed as possible. I can do PETG too".

- **Found in Bambu Studio's source** (bambulab/BambuStudio master): `resources/profiles/BBL/filament/
  support_recommended_params.json` has an X2D entry for PLA pieces with PETG as the support interface (Bambu's own
  "Support For PLA/PETG" ranks higher, PETG next). Its settings: Enable support, tree(auto), style tree_hybrid,
  threshold 35, branch diameter 3, Top Z distance 0, Top interface spacing 0, Interface pattern rectilinear
  interlaced, Independent support layer height off, interface speed 50 (thick bridges off as well, because of the zero
  gap). Picking a PETG filament for **Support/raft interface** makes Bambu Studio offer exactly these in a
  "Suggestion" box (`SupportComboAdvisor.cpp`). In **Objects** mode it applies to the selected objects only; done in
  **Global** it would also turn supports on for plate 1 (its recipe sets Enable support), where they would grow in the
  plate-side IDs. **Avoid interface filament for base** is on by default, so only the interface layers are PETG.
- **X2D:** two 0.4 nozzles, so PLA and PETG each get their own nozzle; the second filament adds a prime tower and a
  nozzle switch on the layers with PETG (the bottom 2 mm of plate 2 only: under the caps, the arms and B14's band).
- **What the file carries:** plate 2's eight objects keep normal(auto) supports and now have **Top Z distance 0.24**
  (two layers; the 0.12 preset's own is 0.12): a PLA-only fallback that lifts off more easily. The PETG recipe is not
  stored in the file, because a zero gap with PLA supports (if PETG were not picked, or the filament number pointed at
  another spool) would weld the supports on; Allen applies it in Bambu Studio with the Suggestion box (README step 5).
- **Ctrl+A** in Bambu Studio selects every object on every plate (`Selection::add_all`), so the note has him
  Ctrl-click the eight.
- A 3MF not saved by Bambu Studio (ours: no project settings, made without his template) opens with "not from Bambu
  Lab, load geometry data and color data only"; reading `Plater.cpp`, the object settings are kept in that case (the
  reset only runs on another branch). The note still tells him to tick **Enable support** if it is not ticked.

Not tested: no Bambu Studio here, so the steps and the Suggestion box are from the source, not clicked through;
nothing printed with PETG yet.

## 2026-12-12: one file per plate

Allen opened the job 2 file: "hey it only showed up as one plate in bambu". Bambu Studio's `Plater.cpp` applies a
3MF's plates only when it also loads the file's project settings, and a 3MF made without his template has none (it
opens as "not from Bambu Lab, load geometry data and color data only"). Job 1 had one plate, so it never showed.
Fix: without `--template`, `job2.py` writes `battle-discs-job2-plate1.3mf` and `-plate2.3mf`, each centred on the
bed, with no object settings; he opens each with File > Open Project. Plate 2's supports are now set for the whole
file (Global), which is safe since that file holds only supported pieces and keeps the Suggestion box simple; the
PLA-only fallback is one setting by hand (Top Z distance 0.24). With `--template`, one file with two plates as
before (that worked for the Taipei files). Read back: 18 and 8 objects, one plate each, every centre on the bed.

Infill (Allen asked "do we really need to do 100% fill? why"): PrusaSlicer, every job 2 piece at 100% and at Bambu's
0.12 X2D default (15% grid, 2 walls, 5 top and 5 bottom layers): 15% takes 20-45% of the mass off (thick bases the
most: B6 -45%, B1 -32%, B13 only -3%, caps about -23%) and the weight left sits more at the rim; 92 g and about 4 h in
all at 100% against 62 g and about 3 h 10 min (PrusaSlicer's times; Bambu Studio's run longer). Kept at 100%: his
brief says solid, his expected masses are solid ones, and uneven losses would mix weight into the band comparison.

## 2026-12-12: one file again, from his X2D project

Allen uploaded `taipei101-lamp-2-plates.3mf` (the Taipei lamp's two-plate project, saved by Bambu Studio 02.09.02.62:
X2D 0.4, preset 0.16mm High Quality, 15% gyroid, Enable support off, nine PLA filaments, prime tower 60 mm wide at
(138, 182)). With it as `--template`, `job2.py` writes one `battle-discs-job2.3mf` with both plates, as the Taipei
files did (those opened with their two plates). Since his preset is not the brief's, every piece carries the brief's
print settings (`PRINT_SETTINGS`: layer height 0.12, 100% infill, Rectilinear (`zig-zag`), elephant foot 0.15; all
per-object keys in Bambu Studio's PrintConfig.hpp, and his own tower used a per-object 0.12); plate 2's pieces add the
supports (normal(auto), Top Z distance 0.24) and the PETG steps are per object again (README step 3).
`tools/bambu_project.write_project` gained `metadata` (his file's Title and profile text are the Taipei lamp's:
replaced with job 2's) and `wipe_tower` (the prime tower's corner per plate). The tower goes to (185, 10), the empty
front right of plate 2, the only plate with two filaments; `write_3mf` checks it stays 5 mm clear of plate 2's pieces
(taking its depth as at most 60 mm). Read back: two plates (18 and 8), settings on all 26 pieces, supports only on
plate 2, job 2's title, tower spot (185, 10) on both plates, every centre on its plate. New test with a stand-in
template (his file stays out of git).

## 2026-12-12: his research and design brief, reviewed

Allen sent his big-picture document ("this is the bigger picture, review that please and discuss"), dated 2026-12-10:
saved as `research-brief.md`. What I raised (game design is his call; nothing built from it yet):
- **Out of date against the base-and-top design:** "plays the same either way up" (pieces are now one-sided, so a flip
  lands a cat on its top); "Art as a stat" still names the old five classes and the 3 mm relief budget; "classes are
  small changes" against 14 mm arms and a 5 mm wall; its print rules (round every edge 0.5 mm, bottom chamfer 0.3-0.4)
  against the job briefs' 0.2 mm rounding and 0.6 x 0.6 chamfer (a 0.5 mm round takes half of a 1 mm rim).
- **For job 2's flick test:** assembled pieces weigh about 6-10 g (bases 3.6-5.6 g, tops 2.6-4.4 g), 3-5 times an
  original, and only S1 takes tops: flick S1 bare, with C1 and with C2. Whether a rim-covering top (C2's sloped dome
  edge) still ollies. The tops all have the 11.7 mm plug, so if the tiles pick 11.6 or 11.8 the tops feel tight or
  loose; the next print uses the winner (the Taipei crush ribs are the fallback if none holds).
- **Risks:** long arms as levers (bend-test C6 before the full set; a broken arm is a small sharp piece); flips more
  likely with a top's higher centre of mass; the arena's 5.5 mm slit is below most cats with a top (S1 + C1 is 5.4 mm,
  C2 7.4, C3 8.4), so only plain cats could leave through slits.
- **Suggested for his open rules:** a leader cat per side (from Chinese chess: capture it to win); a cat on its back is
  righted where it lies as its owner's next move (free in the kids' duel); start with the six special cats and three
  cat-cats a side.
- **Offered:** the kids draw the cats on charm cards and the drawings become flush colour inlay on the tops (his table:
  flush inlay is pure decoration).

## 2026-12-12: plug fit from the tiles; cat concepts

Allen printed plate 1: "for the hex, the size 8 fits the best and even then it feels like it can still be a little
tighter". So TP1 (11.8 mm across the flats, in S1's 12.0 mm hole) is the best of the four, at the tight end of the
range: the right plug is probably 11.9 or tighter. Plate 2's tops (printing now) have the brief's 11.7 mm plug, one
step looser than TP1, so they will sit loose; for flicking, a wrap of tape on the plug tightens one. Next print:
tighter tiles (11.85 to 12.0) or tops with an 11.9 mm plug, whichever he picks.

He also sent his second concept pass for the cat tops (PDF, not kept in git): seven cats seen from above, the top of
each drawing is the front; one plum outline, a coat per cat, coral and mint rings mark the teams; each shape becomes
a low rounded mound 1 to 5 mm tall. Cat-cat (pawn), unicorn (horn forward: reach), princess (dress domes to the edge:
defence), wizard (sloped hat, staff as a lever), mermaid (tail fin behind: launcher), fairy (wings both sides: spin),
shield (wall across the front).

## 2026-12-12: tighter plug tiles

Allen ("I am ok with testing it again") said yes to a second tile plate before the tops get their final plug. TP5 to
TP8, the same 20 mm tiles with plugs of 11.85, 11.90, 11.95 and 12.00 mm across the flats (12.00 is S1's hole size,
the top of the bracket), engraved 85, 90, 95 and 12 on the flat underside (the plug's hundredths; 12 for the full
12.00). Table `plug_tiles_pieces.csv`; `job2.py --set plug-tiles` builds them (`SETS`: each set's table, plate rows,
plate names, file, folder and title; job 2 is the default set) to `output/battle-discs/plug-tiles/`, with his template:
`battle-discs-plug-tiles.3mf`, one plate, the brief's print settings on each tile. All checks pass (plug across the
flats and the corners, end chamfer, tile size and thickness); the engraved numbers read right side up seen from below.
New test. Next: the winning size goes on every top (and S1's hole stays 12.0).
- **Result (Allen, 2026-12-12): "its between 85 and 90".** Plug locked at **11.88 mm** across the flats (halfway,
  rounded) in S1's 12.0 mm hole: `PLUG_FIT` in `job2.py`, tested. Plate 2's tops (printed) have 11.7 mm plugs, so they
  sit loose; a wrap of tape holds one for flicking. New tops get 11.88.


## 2026-12-12: job 2 verdict; job 3 (new-edge bases) built

Allen's answers to the flick questions are in `CLAUDE.md` (word for word). The main finding: "the edges r not sharp
enough, the band doesnt go all the way up to the top? so a lot of times the piece just bump into each other instead of
going over". In play, job 2's edge had the 1.0 mm vertical rim and the 0.6 mm top chamfer above the band: an attacker's
lowest leading point sits at the band's top (lift), 1.0 mm under the target's chamfer, so the two rims meet
wall to wall unless the attacker's nose is up by more than that. Also: "the top is prob at the right height, ideally it
doesnt go taller than what we have now"; 11.88 confirmed (90 "slightly on the tight side", 85 fine).

What was built: `job3_pieces.csv`, built by `job2.py --set job3` (same builder, measuring and template): E1-E8 and
C1b on one plate. All checks pass (rims: top chamfer 0.6 x 0.6, band lift T - 0.9 and width as B1-B8, outline 40.0;
hole 12.0; C1b's plug 11.88). Read back: one plate, every piece 0.12 mm / 100% / elephant foot 0.15, supports only on
C1b, the prime tower spot (185, 10) 5+ mm clear of every piece (checked on any plate holding supported pieces now).
Masses: E1 3.20, E2 2.85, E3 3.83, E4 3.37, E5 2.97, E6 4.66, E7 4.06, E8 3.53, C1b 2.60 g.

Decisions (mine; told Allen the one design effect):
- **The edge.** Only the rim changes: 1.0 -> 0.3 mm, so the band reaches the outline 0.9 mm under the top (was 1.6).
  Thickness kept (his "not taller"; thinner bases would leave no room for the 2.5 mm plug and be less sturdy), band
  width kept, top chamfer kept (the target's 45-degree chamfer faces up, so an attacker's band slides up it instead of
  hitting a wall). 0.3 is the least rim on which both 0.2 mm roundings still fit (0.19-0.24 used), so the outline stays
  40.0 and the measured lift and width are exact. The bands are steeper as a result (12.8-33.4 degrees, job 2's were
  8.5-27.5): told him.
- **Names.** E for edge, numbers as B1-B8; the ID on the top face in play (under the top), as S1's.
- **Every base socketed** (every piece takes a top); no pockets, arcs, ramps or saucers (his answers 3-5).
- **C1b** checks the 11.88 plug on a real top (the tiles were tiles); engraved 88 like the tiles.
- **A design effect to watch, not asked:** with the tip at the top, a thicker base's edge sits higher (E1-E2 tips at
  1.9-2.2 mm, E6-E8 at 3.3-3.6), so a thin base meeting a thick one head-on tends to go under it. If he finds that
  unfair, every base gets one height (S1's 3.4 carried every top he tried).

Not tested: nothing of job 3 printed; no Bambu Studio here.

## 2026-12-12: bases and toppers; job 3 grows the four outline bases

Allen agreed to job 3 and added his rules for bases and toppers plus four outline bases ("I want u to assign them to
different shapes of outline below and also review the rest"; word for word in `CLAUDE.md`).

What was built: `outline_bases.py` draws the outlines and sweeps the base; `job2.py` builds them as kind `outline`
(`build_outline`, `measure_outline`) from rows in `job3_pieces.csv`. Job 3 is now one plate of 13: R4, H6, S7, F5,
E1-E8, C1b. All checks pass; read back from the 3MF (one plate, every piece 0.12 mm / 100% / elephant foot 0.15,
supports on C1b only). Masses: R4 3.89, H6 3.72, S7 2.96, F5 3.19 g (E1-E8 and C1b as before).

Assignment (mine, he asked me to):
- **Round R4: B4, 1.8 x 8, balanced.** The reference: every top so far was tried on it (S1).
- **Hexagon H6: B6, 2.6 x 5, flyer.** The steepest band; the hexagon keeps the most material of the cut shapes, and its
  sides (18.63 mm from the centre) still leave 3.6 mm of band.
- **Star S7: B7, 2.6 x 8.** A star (or flower) needs a band at least 7 mm wide at the ports to keep 3 mm in the valleys
  (16 mm); high lift, steepest between the points (2.6 over 4 mm).
- **Flower F5: B5, 1.8 x 11, glider.** The gentlest band (2.2 mm of footprint round the hole's corners, the closest
  to his 2 mm). Nothing needed shrinking.
- Not B1 or B2: at one height a 1.2 mm lift would get a 1.7 mm rim. The tallest picked lift is 2.6, so every outline
  base is 2.6 + 0.3 rim + 0.6 chamfer = 3.5 mm (about S1's 3.4: "not taller"); R4 and F5 get a 1.1 mm rim.

Geometry decisions (mine):
- **Ports and valleys.** Ports exactly 6.0 mm on the circle, centred on the hole's corners (+x and every 60 degrees).
  Valleys: the deepest point after the 2 mm rounding is at 16.0 (so the middle is exactly 32 mm). Hexagon: a straight
  side between port arcs (18.634 from the centre at its middle). Star: straight sides tangent to a 0.2 mm rounding at
  the port arc's end and to the 2 mm valley rounding. Flower: each petal is a circle (radius 4.74) inside the 40 mm
  one, touching it at the port arc's end (no corner) and touching the valley rounding.
- **Ruled band.** Each straight line runs out from the centre's direction: the footprint point and the outline point
  at the same angle. So on the star and flower the band is steeper between ports than at them (S7: 2.6 over 8 mm at
  a port, over 4 between), and which way the piece faces when flicked matters. The base is swept round the centre:
  each direction's cut is the deck, the 0.6 x 0.6 chamfer (square to the outline; the deck's edge is the outline moved
  in 0.6), the rim, the band and the footprint, corners rounded 0.2 in that cut (`outline_bases.base_solid`).
- **IDs** on the deck, below the hole, 8 mm tall where they fit (R4, H6), 7 mm on S7 and F5; no dot.
- **Checks:** size, thickness, nothing past 20.000 mm, the outline's nearest point, each port's arc and centre, each
  valley's distance and direction, band lift and footprint radius every 5 degrees, top chamfer and rim at ports and
  between, narrowest band, footprint round the hole's corners, the hole, engraving. Planted errors of 0.06-0.07 mm are
  caught (tests).

Review I gave him (his call; nothing changed for it):
- **The thick rim is the wall that bumped.** R4 and F5 have a 1.1 mm rim, about job 2's 1.0, so they will probably bump
  head-on unless flicked nose-high; H6 and S7 have the thin rim. Job 3 shows it side by side. If the thick ones bump,
  the way to keep one height and thin edges is one lift for all (2.6), the bases differing by width and outline.
- **E1-E8** are at three heights, which his one-height rule replaces; they still show the thin edge on every band.
- **Toppers fit every base:** the hexagon plug goes in six ways, each lining the topper's parts up with ports, and the
  shared height keeps the 1.0 mm drop right on every base; ports are as wide as the arms (6 mm).
- **Edge-running toppers on the star and flower** (a dome, a wall) reach out over the valleys with nothing under them
  from 16 to 20.4 mm; from above those bases look round, only the band differs.

Not tested: nothing of job 3 printed; no Bambu Studio here.


## 2026-12-12: the walls (thick rims): R7 and F8 added to job 3

Allen: "I am torn on what to do with the walls" (the 1.1 mm rim that one height gives R4 and F5, the low-lift bands).

What I told him (my recommendation, his call): no walls. At one height every base with the thin edge has the 2.6 mm
lift, so bands differ by width (5, 8, 11) and outline; the tilt a press on the band gives is set by the band's slope
(lift over width): 2.6 x 5 is 27.5 degrees, 2.6 x 11 is 13.3, about B4's 12.7. Only the gentlest glider (1.8 x 11,
9.3 degrees) has no thin-edged twin: wider than 11.165 the footprint no longer clears the hole by 2 mm. A wall gives
a base nothing head-on: at the same height a walled base bumps a walled one (job 2) and against a thin edge its wall
meets the other's band and slides under it (out); a thin-edged attacker can't go under a walled target, only bump or
go over. That is reasoning on the measured shapes (`walls-head-on.png`), not flicked.

What was built, so he can decide by feel on the same plate: R7 (round, B7: R4's outline and width, 2.6 lift, rim 0.3)
and F8 (flower, B8: F5's, likewise). Job 3 is now 15 pieces, still one plate, in rows of five with C1b alone in front
(a three-piece front row sat on the prime tower's corner). Masses: R7 3.46 g, F8 2.71 g; all checks pass.

Fixes on the way (mine):
- The outline check sliced at mid-rim; on F8 (a 0.3 mm rim under the gentlest band) the 0.2 mm roundings leave only
  0.06 mm straight and mid-rim fell in the band's rounding, so the port arcs read empty. It now slices halfway up the
  straight stretch.
- `measure_rim` sorted edge segments to the plate or upper side by height; F8's band reaches below mid-thickness
  between petals, so part of it was read as the top chamfer (0.9 for 0.6). It now sorts by slope: a plate-side cut
  rises towards the rim, an upper-side one falls. Every earlier piece measures the same.

Not tested: nothing of job 3 printed; no Bambu Studio here.

## 2026-12-12: no walls

Allen: "Let's just do no wall". Every base gets the 0.3 mm rim; at one height (3.5 mm) that fixes every base's lift at
2.6 mm, so the bands left are B6 (2.6 x 5), B7 (2.6 x 8) and B8 (2.6 x 11). R4 and F5 (1.1 mm rim) are gone from job 3;
the outline bases are R7 (round, B7), H6 (hexagon, B6), S7 (star, B7) and F8 (flower, B8). Job 3 is back to 13 pieces
on one plate (rows of four, C1b alone in front); E1-E8 stay (he can delete them in Bambu Studio). The test now holds
every outline base to the 0.3 mm rim.

Then E1-E8 dropped (my misreading: his "I think that would be best?" asked whether I think no wall is best, not
about my note that E1-E8 are at three heights). Left out all the same, told him so: with one height and no wall they
test lifts no base will have, and the outline bases carry the thin edge themselves; back if he asks. Job 3 is now R7,
H6, S7, F8 and C1b, one plate (bases in a row, C1b in front, clear of the prime tower).

My answer on no wall (yes): it is what he asked for after job 2 (go over, not bump); every edge at one height is fair
head-on; the band's slope, which sets the tilt, still runs 13-27.5 degrees by width; defence belongs to the toppers
(his rule: a wall or dome flush to the edge), the base is the engine. Costs: the gentlest glider (9 degrees) goes, and
a nose that is lower than the other's can now go under (out), so the nose-high flick matters more. Untested: job 3
shows whether the thin edges go over.

C5b added (Allen: "print a top like C5 before but with 11.88 too, add to the plate please"): C5 (cap 34, one arm to
28 mm, 6 mm wide, dropping 1.0 mm from 20.4 mm, pointing at a hole corner) with the 11.88 plug, engraved 88 like C1b,
on supports. 2.80 g; all checks pass. The two tops share the front row, clear of the prime tower.

## 2026-12-12: pointed hexagon and star

Allen: "I want the hexagon and star to have crisper/sharper edges". Read as the corners seen from above: the 6 mm port
arcs cut every corner off (the hexagon read as a 12-sided shape, the star's points as flat tops). Now H6 and S7 have no
port arc (`port 0` in the table; `outline_bases.outline(kind, port_arc)`): each corner is a point on the 40 mm circle at
a hole corner, rounded 0.2 mm in plan like every other corner. Not sharp to touch: 120 degrees on the hexagon, 104 on
the star. Round and flower keep their 6 mm ports. Toppers still fit every way (the hole's corners still point at the
corners); beside a point a topper's arm is no longer fully backed by the base, which changes nothing in play.

His band rule made one change: the pointed hexagon's sides come in to 17.35 mm (were 18.63), so B6's 30 mm footprint
would leave 2.35 mm of band there; the footprint shrinks to 28.7 mm (band 5.65 mm at the corners, 3.0 at the side
middles), as his rule says, and I told him. The star's valleys stay at 16 (S7's band 4.0 there). Masses: H6 3.27 g,
S7 2.71 g. Checks: each corner's tip on the circle at the port's direction, the top chamfer down the corner's middle
against the 0.6 mm chamfers of its sides (0.66 hexagon, 0.71 star). A picture of 6 mm, 3 mm and pointed corners is in
`output/battle-discs/job3/corner-options.png` (not sent; 3 mm ports are the middle way if he finds points too much).

## 2026-12-12: cat tops, first pass (top views)

Job 3 is printing. Allen: two sets of tops, the cat army "as it is" and one inspired by Chinese chess; cats first, and
"the weapons of those need to come out more". His concept sheet (one raster image, not in git) puts the weapons 3-8 mm
past the 40 mm circle (horn ~23 mm from the centre, staff's orb ~26, fin ~28, wings ~25).

`cat_tops.py` draws the seven tops from above at true scale (`python -I battle-discs/cat_tops.py <out.png>`), as
shapely shapes with a colour and a mound height each (for the 3D tops later): one cat body (head 18 x 16 mm, body 20 x
17, ears to 18.5 mm from the centre, tail on the right, all inside the 40 mm circle), seven costumes. Front is +y; the
plug's corners, so the ports, at 30, 90, 150, 210, 270 and 330 degrees (front, back, four diagonals).

Weapons, my proposal: every one reaches 34 mm from the centre (14 mm past the base, like C6, the longest arm he flicked
and called fine), tips rounded. Unicorn: horn out the front port (6 mm wide at the head to 3 mm, rounded tip). Wizard:
staff held by the right paw, between head and body as drawn, out through the front-right port (30 degrees; the staff is
oblique to the port by 15 degrees), orb 8 mm across at the end. Mermaid: the tail out the back port, fin 18 mm wide.
Fairy: four wings at the diagonal ports, the upper pair to 34, the lower to 31 (opposite pairs through the centre, for
spin; her old C7 wings at 8 mm past "dont really spin"). Shield: the wall flush with the edge from 30 to 150 degrees,
ends on ports (C3's wall, which he liked). Princess: the dress a dome to the edge all round, ending in the lip. Cat-cat:
nothing past the base, a bare ledge (the pawn). Sheet: `output/battle-discs/cat-tops/cat-tops-proposal.png`.

## 2026-12-12: cat tops, second sheet (his drawings, cut out)

Allen on the first sheet: the mermaid's fins faced the wrong way, "the cats dont look as cute as the original", the
"come" should be like the ones printed, the wizard's hat should come out and slope "so people can slide off", the
fairy need not spin (wings 12 and 8 mm past); then "can loose some of the pattern or detail ... we just need the cat
itself not the background".

`cat_tops.py` now cuts each cat out of his concept sheet instead of drawing it from shapes: `python -I
battle-discs/cat_tops.py <concept.pdf or concept-sheet.jpeg> output/battle-discs/cat-tops`. His ring is the 40 mm base
(its outer edge 243 px from the centre: 12.15 px per mm), so the cats keep his size. The cut follows his plum outline:
the ring's own stroke is dropped where card is outside it and ring band inside it, everything the outline encloses is
the cat, pockets of ring between parts are dropped, then thin bits past the outline (whiskers on the background) are
trimmed by a 0.55 mm opening, the one piece kept and its outline inked again. Each cat is saved as an RGBA picture
(`output/battle-discs/cat-tops/<cat>.png`, 900 px = 74 mm, centre in the middle), for the 3D tops.
The concept sheet is not in git; `output/battle-discs/cat-tops/concept-sheet.jpeg` is the picture taken out of his PDF.

Changed parts, drawn in his style (plum outline 0.74 mm, his colours):
- Unicorn: horn straight out the front to 34 mm, 6 mm wide at the head to 4 mm at the round tip. I read "the come" as
  the dome (the princess's dress: C2's profile, 1.2 mm at the edge to 4.0 at the centre, shown in a side view) and also
  made the horn as stout as the arms he printed, in case he meant the cone.
- Wizard: his hat's brim and foot stay; the cone above is redrawn straight out the front port, tip at 28 mm (8 mm
  past, my pick), with his star and moon. In 3D its top falls from 5.0 mm on the head to 2.0 at the tip (about 13
  degrees). The staff is turned 9 degrees about where his crosses the tail, so it leaves the base at the front-right
  port (30 degrees); it leans 51 degrees from that port's direction, so the orb (6.6 mm, far side at 34 mm) sits at 50
  degrees. 3.6 mm wide (his 1.4 mm would snap). Where his staff crossed the tail and the new one does not cover, the
  tail is filled in from around it.
- Mermaid: his fin (lobes facing outward, as he drew it) moved back 6.6 mm to reach 34 mm, on a stem 5 mm wide where
  it meets the fin, from his tail.
- Fairy: his wings are see-through on the sheet (the ring shows through), so they are drawn again as solid pale-blue
  wings with white veins: narrow at the body, a broad round end; the front pair out the front-diagonal ports to 32 mm
  (13 mm across the end), the back pair out the back-diagonal ports to 28 mm (9.5 mm).
- Cat-cat, princess, shield: as drawn (the shield's wall ends already sit on the front-diagonal ports).
Measured on the pictures: every part past the circle crosses it within 2.5 degrees of a port (the staff 1.5); reaches
34.0 (horn, orb, fin), 28.0 (hat), 32.0 and 28.0 (wings). Sheet: `output/battle-discs/cat-tops/cat-tops-proposal.png`.

Allen: "mermaid cat is missing one ear". Her left ear is orange, within a few shades of the coral ring band, so the
pocket test took it for ring (her pink star too). A pocket is now ring only when its pixels have the ring's colour
for their distance from the centre: the band's colour out in the band, the inner disc's colour or its shadow (a darker
tint, only below y = 4 mm, since the unicorn's mint mane is a darker mint too) further in, and never within 7 mm of
the centre. That also opened the bits of ring left between tail and body on the cat-cat, unicorn and shield cat.

Allen: "the shield cat's tail has an extra piece of back ground near the 5:00". There his tail runs along the ring with
only a hairline of band between the tail's outline and the ring's, so the ring's outline was kept and a sliver of band
stayed enclosed. The ring's outline is now dropped where card is outside it and either band or the cat's own outline
is just inside it (the shield's wall, a filled part, still keeps its outer outline).
Allen also pointed at the Charm Maker (this repository's drawing-to-print tool) for the 3D tops: its colour reading and
figurine rounding are the plan for them.

## Cat tops in 3D, two colours (2026-12-12)

`python -I battle-discs/cat_tops_3d.py output/battle-discs/cat-tops --template <his X2D project .3mf>` reads the cut-outs
that `cat_tops.py` writes (each `<cat>.png` and its `<cat>-parts.png`, which says what every pixel is: cat, arm, hat,
wall or dome) and writes `output/battle-discs/cat-tops-3d/`: one STL and GLB per top, `checks.json`, and
`battle-discs-cat-tops.3mf` (one plate, seven tops, supports on, J2's object settings). `--colours full` keeps his
colours (a palette per cat) instead of two; `--only <cat>` builds some.

His style call, read as: the princess is the dome (C2: 1.2 mm at the edge to 4.0 at the centre); every other cat is a
flat 2.0 mm cap with his plum outline raised 0.6 mm (to 2.6, the Charm Maker's outlined style, rounded 0.3); weapons
are smooth, flat at 2.6 with their colours flush: horn, staff and orb, mermaid stem and fin, wings, the wizard's hat
(its top falls 5.0 to 4.0 at the brim, 2.0 at its tip at 28 mm), the shield's wall (5.0 tall). Edges rounded 0.6.
Everything past 20.4 mm drops 1.0 mm on its underside; the dome and the wall reach out to 21.2 mm in that lip. The
plug is 11.88 mm (tested), rotated so its corners point at the ports.

Two colours ("just like black and while or which every 2 color I choose for each team"): each top is two parts, outline
(his plum) and fill (everything else), the colour 0.84 mm deep (7 layers, so a light fill hides a dark outline). The
3MF starts outline on black and fill on white; he picks the two filaments per team in Bambu Studio. Plum lines thinner
than 0.45 mm are thickened; a colour narrower than 0.4 mm or smaller than 0.25 mm2 takes its neighbour's (so the
cat-cat's green, the princess's blue and the shield cat's amber eye rings print dark).

Changes to the drawings for 3D (in `cat_tops.py`):
- Princess: "the princes rim can just be circle": the dots round her dress take the dress's pink; in 3D her rim is a
  plain outline ring 1.0 mm wide at the edge.
- Wizard hat: redrawn whole in his style (his brim as an ellipse, the cone standing in it out the front, his gold band
  along its foot, his moon and stars), since the redrawn cone met his old one in little hooks.
- Wizard staff ("needs to be more attached to the body"): now held in his right paw: from 5.5 mm below the paw, behind
  him above the paw, out the front-right port (staff at 44 degrees, orb at 35 degrees, far side at 34 mm). His paw is
  drawn over it, level with the staff. His tail (half of it was under his old staff) is the cat-cat's tail in his
  colours (grey, its cream tip kept).
- Tails ("it all look like bananna now"): plum stripes across the cat-cat's, wizard's, fairy's and shield cat's tails
  (0.6 mm wide every 2.4 mm, along the tail from the body); the unicorn keeps his rainbow ("maybe the unicorn should
  still have rainbow tail pattern") with plum lines between its three bands.
- Mermaid: scales, rows of plum half circles (4 mm across), from her gold band down the stem, in place of his waves.
- Unicorn horn: his spiral bands in plum.
- Shield: his wall drawn again as a clean arc, 15.0 to 19.95 mm, round ends on the front-diagonal ports, plain with five
  plum dots ("the shield top can just be blank or dots"); his plume between helmet and wall is gone (plain neck). A
  neck 7 mm wide joins helmet and wall (his wall hung from the helmet by the plume alone, about 1.5 mm). In 3D the wall
  goes out to the lip: the band between its dots and its outline stretches, so the dots stay round.

Checks, all passing: one solid each, top height (2.6; 4.0 princess; 5.0 wizard and shield), plug end, parts summing
to the whole, plug under the cap, everything past 20.4 dropped, nothing inside it below the cap but the plug, plate
spacing and the prime tower clear. Masses: cat-cat 2.0 g, unicorn 2.4, princess 4.8, wizard 3.2, mermaid 2.5, fairy
4.7, shield 3.5. Handed over: the 3MF and two picture sheets (from above, at an angle). Not printed.
`tools/render3d/render.mjs` takes a 9th argument, the exposure (0.4 suits two-colour tops; default 1.05).

Allen, after more play: "11.85 would be better, 11.88 is too tight somehow on the job 3 plate", and the topper should
"not be too thick (with the few exceptions that we made), it makes it harder to get on it". Job 3's C1b and C5b caps
were 2.0 mm above the base (C5b's arm the same, its underside 1.0 lower past 20.4 mm). So: `job2.PLUG_FIT` is 11.85
(job 3's CSV still names 11.88 for what was printed), and the flat cats are 1.4 mm with the 0.6 ridge on top, 2.0 mm in
all, their weapons flat at 2.0; the exceptions stay: princess dome 4.0, wizard hat 5.0 falling to 2.0, shield wall
5.0. Masses now: cat-cat 1.6 g, unicorn 1.9, princess 4.8, wizard 2.8, mermaid 2.0, fairy 3.7, shield 3.1. Plug
measured 11.85 across the flats on the STL. Handed over again; not printed.

Allen: "complete the circle on the princess, and the mermaid's half should be a complete line instead of dotted lines,
and the the wing some slight patter so its clear that those r wings". Princess: the ring round her, broken by his
stitches, is a circle fitted to his (centre (0, -0.74)) drawn whole behind the bow, his stitches in the dress's pink.
Mermaid: his thin line along the top of her gold band is a curve fitted to it, drawn whole from side to side, as wide
as his outline. Fairy: each wing has a plum line round the inside of its wide end (1.9 mm in, 1.6 on the back pair)
and a vein down the middle to it, in place of his white veins. All checks pass; handed over again.

Allen asked if the tops could go lower than 2 mm. My view: 1.6 is safe (a 1.0 mm cap and the 0.6 mm outline; weapons
past the base keep their 1 mm drop, so 2.6 mm deep there), below about 1.4 the thin parts flex and the two colours get
thin. He: "ok lets do 1.6, and I want the lines to be smoother, like the scales, cat tails, wizard, etc. the inner side
vertical part of the shield should be one solid color, there is some pattern on them".
- 1.6 mm: `SLAB` 1.0 + `RAISE` 0.6; the hat now falls to 1.6 at its tip; dome, hat and wall heights unchanged.
- Smoother: the colour, outline and part maps are traced 3 times finer (`FINE`) after a Gaussian vote 0.12 mm wide
  (`SMOOTH`): each fine pixel takes the label with the most weight around it, so pixel steps and his lines' small
  wobbles are gone and junctions get small fillets; lines of 0.45 mm and up keep their width.
- The working parts are 0.1 mm bigger than drawn (so they meet the cat exactly); that sliver stood up as part of a
  wall's or arm's side and took the colour of the cat beside it (the light marks on the shield wall's inner face). It
  takes the outline's colour now, so a side is one colour all the way up.
Masses: cat-cat 1.3 g, unicorn 1.5, princess 4.8, wizard 2.5, mermaid 1.7, fairy 3.1, shield 2.8. All checks pass.

Allen: "r we using the PETG support?" No: the file had PLA supports set on each top (Objects), with PETG as his own
pick in Bambu Studio (steps now in `README.md`). Then: "ok it doesnt have the support on, I'll try without PETG, what
setting should I use with just normal PLA support". The template's Global settings had supports off, so the Support
tab showed them off. The tops' supports are now also the file's Global settings (`bambu_project.write_project`'s new
`project_settings`, used by `cat_tops_3d.SUPPORTS`): Enable support on, normal(auto), On build plate only, threshold
30, Top Z distance 0.24 (two 0.12 layers), and the 0.12 mm / 100% / elephant foot 0.15 the tops carry. Read back from
the file. Not sliced here (no Bambu Studio).

Allen: "outline should be black, but the underside doesnt need to be". The outline part was the whole top under the
colours (the cap's underside, the sides below the top 0.84 mm, the plug), so most of each top was black. Now the
outline is only the top 0.84 mm (7 layers) under his outline; everything else goes to the fill (in `--colours full`, to
the biggest colour). The working parts' 0.1 mm sides go with the fill too, so the shield wall's inner face is still one
colour, now the fill. The number of colour changes per layer stays the same (two colours only in the top 0.84 mm).
Outline per top now 0.21-0.43 g. All checks pass; the 3MF reads back outline on filament 5, fill on 1, supports on.

Allen printed the cat tops (2026-12-13): "few of them few a little loose in the discs printed for job 3". The window is
narrow: job 3's 11.88 tops were too tight in the same bases, these 11.85 ones mostly fit and a few are a little loose,
so the copies vary by about that much. `job2.PLUG_FIT` is now 11.87, between the two; nothing else changed (the plate
layout is the same, so each top prints where it did). He reprints only the loose ones (the others deleted from the plate
in Bambu Studio). Measured 11.87 across the flats on the STLs; all checks pass. Not printed. If 11.87 is still loose
or tight, the next step is crush ribs (the Taipei stand's square socket: 0.20 mm gap, ribs biting 0.10 held well),
which forgive that print-to-print spread, but they are untested on this hexagon and with tops swapped often.

Allen wondered whether printing a top upright on supports makes the plug smaller, since the 11.85 tile (printed
tile-down, plug up) was fine. The numbers agree with that: the tile at 11.85 fit; upright tops at 11.88 (job 3's C1b,
C5b) were too tight and at 11.85 (the cat tops) a little loose on a few, so an upright plug seems to come out about
0.01-0.03 mm smaller than the same plug on a tile. 11.87 allows for it. The cause is not known (the tops must print
upright: their faces and domes cannot go on the plate). Calipers across two flats of a loose top's plug and of tile 85
would show it.

Allen measured (2026-12-13): tile 85's plug and the cat tops' plugs both read 11.3-11.5 mm across the flats with his
calipers (so printing upright does not make them smaller; the reading is low, likely the jaws on the plug's 0.3 mm
bevel, where it is 11.25-11.85). Pushed into a job 3 base from the band side, a top "fits good"; the right way, from
the deck, it is too loose. The hole is drawn the same all through (12.0 straight, a 0.3 mm bevel at each end), so the
printing makes the deck end wider: that end was on the plate (elephant foot compensation 0.15 widens a hole's first
layer, and the bottom of a hole can come out wider). A 2.5 mm plug from the deck only meets that wider bottom part.
Fix: the cat tops' plug is 3.2 mm long (`cat_tops_3d.PLUG_LENGTH`), so it runs on to where the band-end bevel starts
(0.3 mm short of the band face of job 3's 3.5 mm bases; 0.2 on S1's 3.4), into the part that grips; the size is back
to 11.85 (`job2.PLUG_FIT`), the size that fits well there. Nothing above the base changed; masses +0.1 g. All checks
pass; not printed. For new bases later: the hole's bottom layers could be drawn a little smaller instead.

Allen: "how long is the hexagon hole": the base's full 3.5 mm (job 3; S1 3.4): a 0.3 mm bevel at each end, 2.9 mm
straight at 12.0. Then "and give me the final bases": `job2.py --set bases` (`bases_pieces.csv`) builds job 3's four
outline bases exactly as printed (same masses and sizes; the hole unchanged, so the 3.2 mm plug meets the same grip in
every base), without C1b and C5b, one of each on one plate: `output/battle-discs/bases/battle-discs-bases.3mf`. All
checks pass. IDs still engraved on the deck (they name the band). He adds copies with Clone in Bambu Studio.

Allen: "was the test peg length in the prior plates longer than the topper plate before the mod?" No: every plug
before (tiles TP1-TP8, tops C1-C7, C1b and C5b, the cat tops) was 2.5 mm, measured on the files. Then he worried the
next topper plate would not fit, since the tile fit and the tops did not. So a plug test plate first
(`plug_test.py`, `output/battle-discs/plug-test/`): four 26 mm round tops, 1.6 mm thick, printed exactly as the cat tops
(upright, plug-down, `cat_tops_3d.SUPPORTS` per piece and as Global), engraved A-D: A 11.85 x 2.5 (the printed tops:
the control, should feel like the loose ones), B 11.85 x 3.2 (the new tops), C 11.88 x 3.2, D 11.82 x 3.2. About 1.5 g
each. He pushes them into the deck side of job 3 bases and names a letter; the tops get that plug. If A is not loose,
the coupon does not reproduce the problem (then suspect the tops' arms and weight levering them, not the plug).

Plug test result (Allen, 2026-12-13): "its C", 11.88 mm across the flats on a 3.2 mm plug, printed upright on supports
like the tops. `job2.PLUG_FIT` is 11.88 (tested), `cat_tops_3d.PLUG_LENGTH` 3.2. Cat tops rebuilt: plugs measured 11.88
on the STLs, all checks pass, supports on in the file. Not printed as tops yet.

Allen: "is there room to put more bases on there? so it can print overnight" ("we dont need to fit 30", "just whats
realistic is ok": 30 was only my upper limit to find the room). `cat_tops_3d.py --bases N` adds the final bases
(round, hexagon, star, flower in turn, built from `bases_pieces.csv`) in the room the tops leave: a pixel grid finds
every free spot at once, each pick checked exactly; 5 mm from the tops, each other, the bed's edge and the prime
tower. Up to 15 fit; the file has 12 (three of each): `battle-discs-cat-tops-and-12-bases.3mf`. The bases print in the
fill's filament (filament 1), with their own settings and supports off (read back from the file); the tops keep theirs.
Print time not known here (Bambu Studio shows it); if it is too long for a night, delete some bases.

Allen (2026-12-13): he glued each top to its base, "since even with the changes it still prints loose" (plug C
included), so a piece is now one glued part; no more plug work. He wants a game name in English and Chinese (working
name "Rune Clash: Battle Disc Game", Chinese "xx之鬥：現代鬥片") and a storage box with two compartments for the 14
pieces (two identical teams of 7). He found a customizable slide-lid box on MakerWorld (model 1613400; I cannot open
MakerWorld) and makes the box himself from the size I give; then I design the lid's top and a partition.

The size: each piece's footprint is its top's shadow plus the 40 mm base circle (any of the four bases fits inside it),
grown 1 mm; laid flat, one layer, 3 mm more between pieces and turned in 30-degree steps, seven fit in 105 x 185 mm
(also 100 x 190, 115 x 175, 120 x 170). Two such halves and 3 mm for the partition: inside 215 x 185 mm (rounded up from
213), and 10 mm from the floor to the lid's underside (the tallest pieces, wizard and shield, are 3.5 + 5.0 = 8.5 mm).
A lid at least 2 mm thick takes the name inlaid 0.6 mm in a second colour. The packing was a scratchpad script (the
footprints from `output/battle-discs/cat-tops-3d/*.stl`); the layout picture was sent with the reply.

Allen sent a photo of the finished set (2026-12-13, not in git): all 14 pieces, tops glued on their bases, printed
black outline on white and coloured in by hand with markers, one team in pinks and reds, the other in blues and
greens. Cat-cats, shields and princesses on round bases, unicorns on hexagons, fairies on flowers, wizards on stars and
hexagons, mermaids on round. Every piece sits inside the footprint used for the box size (top's shadow plus the 40 mm
circle), so 215 x 185 x 10 mm inside still holds.

Allen (2026-12-13): "its ok if the pieces are laying on top of each otehr". So each team is stored in two layers:
the four big pieces (fairy, princess, mermaid, wizard) flat on the floor, the three small ones (unicorn, shield,
cat-cat) on top of them. Same footprints and packing as above: the bottom layer fits in 105 x 120 mm (also 90 x 135,
100 x 125). New size: inside 215 x 120 mm (two 105 mm halves and 3 mm for the partition, rounded up), 20 mm from the
floor to the lid's underside (two layers of 8.5 mm and 3 mm to spare). Lid still at least 2 mm thick for the inlaid
name. The layout picture (both layers, both teams) was sent with the reply; scratchpad script, not in git.

Allen (2026-12-13): "they can be stacked even more, kind of just thrown in there", then the name: "lets go with Flick
Clash 彈指之鬥" (with 現代鬥片 under it on the lid, from his "xx之鬥：現代鬥片"). He made the box himself and sent the file
(MakerWorld customizer, model 1613400; not in git): 120 x 105 x 30 mm outside, 4 mm walls, a 2 mm floor, a dovetail slide
lid (a 3.5 mm tongue in the box's top track, a 1 mm plate, a 2 mm rim round a recess another box stacks in) and the
customizer's own 2 mm divider across the middle, so the partition is his already. Each side: 55 x 97 mm, 24 mm from the
floor to the lid's tongue.

Does a team fit one side ("would it fit?")? Checked with each glued piece as a height map (round base, 3.5 mm, his top
on it; the underside counted flat, so it errs tall): laid in, the best of 12 greedy layouts stands 23.1 mm, under the
24 mm: it fits, tightly, in two piles. Tossed in it does not close (a random drop that lets nothing slide piles 44 mm;
that model is far too pessimistic, but even the neat piles leave 1 mm). For tossing, a taller box (40 mm outside is my
guess, untested); the lid fits any height of his box as long as it stays 120 x 105. A drop simulation (MuJoCo) was
started and stopped by Allen; the packing scripts were scratchpad only.

The lid (`box_lid.py <his box .3mf> --template <his X2D project>`, to `output/battle-discs/box/`): his box, divider and
lid untouched, the art inlaid flush 0.6 mm in the recess floor (the lid prints tongue down, so the art is its top three
0.2 mm layers): FLICK CLASH (Inter Bold), 彈指之鬥 and 現代鬥片 (Noto Sans CJK TC Bold), and two cat-cats facing each
other along the bottom (the cat-cat top's own outline, 1.3 times its size, 34 x 42 mm; strokes under 0.45 mm widened,
as on the tops: none left). One plate: the box with its divider (filament 1), the lid (1) with the art (5), his object
settings kept (supports on: the lid's plate overhangs its tongue by 4 mm; no brim; zig-zag infill) plus 0.2 mm layers
and Arachne. Checks: every part a good solid, lid one piece, lid plus art equals his lid, art inside the recess, clear
of the prime tower. Lid 66 g, art 1.2 g, box 91 g at full density (the slicer's numbers will be lower). Pictures:
`lid.png` (top view), `mockup-open.png` (the lid slid half out). Not sliced here.

Note for later sessions: this container has manifold3d 4.0, which dropped `m3d.FillRule` (now `CrossSection.even_odd`
and friends); `taipei101_gift_box.text_cs` and several lamp and landmark tools still use `FillRule`, so they fail here.
`box_lid.py` has its own copy of `text_cs` that works with both.
2026-12-27: the project now holds `manifold3d` below 4 (`requirements.txt`), so the two `even_odd` calls here also work
on version 3. On version 3 every test passes except two old test sets that do not rebuild cleanly (job 2: the ramp piece's
measuring stops; job 3: C5b comes out in slivers); both are printed already, and both build on 4.0.

## 2026-12-14: the MakerWorld file and the game manual

Allen: publish it on MakerWorld, four plates in one file, the bases matched to the tops from his photo and glued, the
rule "two identical team facing each other and whoever runs out of pieces first looses", and a write-up with the
tradition; then a game manual that says "battle disc game" and that the colour is put on after printing with acrylic
markers, any way you like.

Which base under which cat, from his photo of the two finished teams (both teams the same): cat-cat, shield, princess
and mermaid on round (R7), unicorn on hexagon (H6), wizard on star (S7), fairy on flower (F8). So a team is four round
bases and one of each other shape: those are the "extra round ones so the numbers match" (seven bases for seven tops).
Glued, as he does now (super glue in the hole from the deck side, the side with the ID).

`makerworld_set.py <his box .3mf> --template <his X2D project>` writes `output/battle-discs/makerworld/flick-clash.3mf`,
one file, four plates (his "4 plates", with "the box on the 3rd plate": the lid became the 4th, because the box and
its two-colour lid print best apart): 1 one team's seven cat tops exactly as handed over (two colours, supports), 2 one
team's seven bases (each object named after its cat, one colour, no supports), 3 the box with its divider (one
colour, no supports), 4 the lid with its art (two colours, supports under its edge). Plates 1 and 2 print once per
team. Built as two two-plate projects merged into Bambu Studio's 2 x 2 plate grid (`bambu_project.merge_projects`;
`write_project` puts plates in one row, fine for two). Checks: objects per plate 7, 7, 1, 1, every object inside its
own plate and clear of the prime tower, tops supported and the bases and box not, read back from the written file.
The lid had BATTLE DISC GAME added for a moment, then Allen: "don't change the lid, since I already am printing it so it
needs to match": it is back to the lid handed over on 2026-12-13 (FLICK CLASH, 彈指之鬥, 現代鬥片, two cat-cats),
checked against that commit's script: lid and art differ by 0.0 mm3. The name "Battle Disc Game" is on the page and in
the manual instead. `cat_tops_3d.tops_objects` is the tops plate's objects, shared by both scripts. Pictures for the
page: `teams.png` (two teams facing each other, a render in coral and mint as one example), `which-base.png` (each cat
over its base), `box.png` (the lid half open).

The page text is `docs/makerworld/flick-clash.txt` (title, category, tags, description with the history from his
research brief only, the cats, how to play, what is in the file, print settings, putting the pieces together, the
profile, a bill of materials, credits, pictures). `python -I tools/makerworld_pack.py --model flick-clash` fills the
file's title and profile and copies everything to `output/makerworld-flick-clash/`. Not uploaded (I cannot reach
MakerWorld). For Allen: check that the box model's licence (MakerWorld 1613400) allows a remix and link it as one;
his own photo makes the best cover; print times come from Bambu Studio.

The manual (`manual.py`, run after `makerworld_set.py`, whose teams.png and box.png it uses): four Letter pages, the
print area 196 x 262 mm so A4 at actual size works too. 1 the cover (name in both languages, BATTLE DISC GAME · 現代鬥片,
the teams render, what is in the box, the game in one breath, the story of 鬥片 and 拼拼), 2 the seven cats (top views of
the real pieces with their base shape and one line each) and setting up (a top view of two teams on a table), 3 how
to play (the four flicks and the four capture and out rules as side views cut through the real cat-cat on its round
base: a cat that rests on another sits where the shapes really meet; the band tips 18 degrees), winning, small hands,
4 making a set (print, colour with acrylic markers "any way you like" with four examples, glue with the base chart
and a cut-away, store with the box picture). Drawings are SVG, HTML made into a PDF by the preinstalled Chromium;
pymupdf writes page PNGs to look at. All four pages checked by eye.

Allen on the manual: "each get seven, but only one piece from each team play first while the others r on standby off
the field", "more than 2 people can play at a time, each controlling their own piece", house rules encouraged, and a
more nostalgic section. The rules now (manual and MakerWorld text): one cat each on the table, six on standby beside
it; when your cat is captured or out you choose your next one from standby and put it on your own end, ready for your
next turn (my picks: the owner chooses, own end; the captured cat leaves the game, the winner stays where it is, as in
his brief's core rules); whoever runs out of cats first loses. More players (my reading of "each controlling their
own piece"): everyone for themselves, the 14 cats shared out (3 players 4 each, 4 players 3 each, up to 7 players 2
each, up to 14 with one each), one cat each on the table, turns round the table, the last player with a cat wins.
House rules, ideas mostly from his research brief: burrow (by agreement), all in (two or all seven on the table: the
old rule), secret lineup, tag team, best of three, for keeps 賭真的 printer edition (his brief), small hands and the
grown-up handicap (his brief); lines to write their own. "Remember 鬥片?": a nostalgic page, every detail from his
brief (recess on hallway floors, the finishes, glow-in-the-dark most prized, big painted ones for trading, the
tuning, which finger, each school's rules, the burrow question, the ban, Game Boy and mini 4WD), closing with
把童年的遊戲，傳給下一代。 The manual is six pages now (cover, cats and setting up, how to play, more players and house
rules, making a set, remember 鬥片 and a little history); every page looked at.

Allen: "love the remember passage, do it in traditional chinese too / and with all those in mind update the
description too". The passage is now also in Traditional Chinese (還記得鬥片嗎？, my translation, Taiwanese wording:
立可白, 電玩, 四驅車, 3D 列印機, 布袋戲), on the MakerWorld page under the English and on the manual's last page; the
manual reads both, and the little history, from `docs/makerworld/flick-clash.txt`, so they cannot drift apart. The
little history moved to the manual's cover. The page's opening now also says that three or more can play, that every
table can make up house rules, and that a six-page manual has the rules in pictures and the story in both languages.

Allen: "say something that the bases are carefully designed to get the lift etc" and "啪 is better" (for the click in
the Chinese passage). The page text has a new section, THE BASES: BUILT TO LIFT (the band, why it runs almost to the
top, the three rounds of test prints with their real results, each shape's band from `bases_pieces.csv`: round and
star 2.6 x 8, hexagon 2.6 x 5, flower 2.6 x 11, one 3.5 mm height, one hole, the plug test). The manual has a short
version beside the box picture on page 5, with the round base cut through (its band and lift measured off the real
base, drawn in), and page 2 points to it.
Then trimmed (I said the test-round numbers made the page heavy; Allen: "ok yeah do that"): the page keeps the band
paragraph, one line on the three rounds of test prints and the three shape bullets; the manual's box says round and
star in the middle, hexagon steepest, flower gentlest, without millimetres (the cut-away keeps its two labels).

The fingernail faces up in the push, down-and-forward and small-touch drawings (Allen: "the lighter part of the
finger (the finger nail) should be facing up").

## 2026-12-14: the team photo as it came off the printer

Allen sent a photo of one finished, hand-coloured team on his wooden table and asked for it "as if they just came out
of the printer". `as_printed_photo.py <photo> <out.jpg>` does it with plain image processing (no AI, nothing drawn):
the tops are found by their black outlines (gaps up to about 16 px closed, then filled); inside them every pixel that
is not black line becomes white plastic, taken from the photo's own untinted white nearby (a smooth fill, seamless
across scales) plus a little of the photo's fine grain, so print lines still show; where marker meets a black line the
soft edge is rebuilt black-to-white. Marker that spilled past a broken outline (the wizard's hat has none on its upper
left) is found by colour: a colour the table never has (the table's hue is 72-96 degrees, measured), joined to a top.
The table, its paint specks, the bases and the black lines are untouched pixels. Faint traces left: the old red dots
on the wizard's belly show as very faint rings, and the fairy's body outline is broken where purple marker covered it.
Output (not in git): `output/battle-discs/makerworld/teams-as-printed.jpg` and `printed-then-coloured.png` (the two
side by side). The MakerWorld pack copies both when present; the page text says the left half is an edited photo and
suggests swapping in a real photo of an uncoloured set. Test: `test_as_printed_photo_takes_out_marker_...`.

Allen also asked whether to share the box at all, worried about its licence (it was made with MakerWorld's customizer
from model 1613400, so it is a derivative of that model; I cannot open MakerWorld to see the licence).

Allen: "u need to compare it to the print files, some of them are off". Right: acrylic markers are opaque, so the kids'
paint covered printed lines (the wizard's hat outline, the shield's arc dots and helmet line, some of the unicorn's tail
lines) and added black of its own (the wizard's eyes filled in), and the photo-only edit kept what it saw. Now
`as_printed_photo.py` also matches every top in the photo to its print file (`top_views`: the top seen from above as
`cat_tops_3d.build` makes it, black outline and white) and takes the black and white from the file: a coarse search
(turn, size, place) on the photo at half size, then a close fit (ECC: affine, then a homography for the camera's
angle) on the black lines; the print files are tried in order until one fits for sure (0.9), the closest wins. The
hat and the shield's wall stand up to 5 mm, so they show shifted in a photo taken at an angle: they are matched again
on their own (the shield's wall was; the wizard's hat has no printed line left to match, so it stays with the rest,
up to about 2 mm off). Where the photo already agrees with the file, its own pixels are kept (highlights, grain);
elsewhere black or white plastic is made from the photo's own nearby black and white. Fits on his photo: cat-cat 0.96,
mermaid 0.95, fairy 0.94, princess 0.93, unicorn 0.88, shield 0.83, wizard 0.82 (1 is a perfect match). About 2.5
minutes. `--photo-only` skips the print files. A made-up piece with painted-over lines tests it (no private files).

Allen, on sharing the box: "ok design it so it looks similar enough that I dont need to print another box". His box
came from a MakerWorld customizer (model 1613400), a remix of someone else's model, so `own_box.py` draws our own from
scratch to the same outside size and look: 120 x 105 x 30 mm, 4 mm walls, 2 mm floor, rounded upright corners (3 mm),
a 2.5 mm chamfer round the bottom, a 2 mm divider, the open end's wall stopping under the track; the lid 6.5 mm tall
(tongue 3.5, plate 1, rim 2 mm tall and 2.9 wide round the recess), the recess floor the size of his, so the lid art
(`box_lid.art`) is the same. The track is my own dovetail: the tongue reaches 1.6 mm under the walls at its foot,
straight for its top 1 mm, 0.3 mm play each side and 0.2 below (a usual slide-lid number, not tested on this box);
the track's undercut leans 33 degrees from upright, so the box prints with no supports. Checks: each part one solid,
the lid in place overlaps nothing, slides out of the open end, cannot lift out; no overhang on the box needs supports.
Box 92 g, lid 67 g, art 1.2 g at full density. `makerworld_set.py` now uses it for plates 3 and 4 (`--box <his file>`
puts his back, for his own use); the page text no longer credits the customizer, and box.png and the manual show the
new box.

Allen sent a 2.9 s iPhone video of play (the princess cat flicked onto the fairy cat, which is then taken) and asked
for a GIF to upload. The video is HDR (HLG, BT.2020); converting it to normal colours (zscale and tonemap, three ways
tried) came out darker and more orange than the plain decode, so the GIF uses the plain decode, which looks like the
iPhone shows it. `output/battle-discs/makerworld/flick-clash-play.gif`: 720 px wide, 12 frames a second, the whole clip
looping, 5.1 MB (ffmpeg palettegen and paletteuse, Bayer dither); a smaller one (540 px, 3.8 MB) beside it in case
the upload has a lower limit. The MakerWorld pack copies the GIF when present; the page text lists it.

Allen: "the box and lid would fit ok?" Measured our box and lid against his customizer box in sections. His: the
tongue has 0.2 mm play each side (0.3 sideways on its 45-degree slope), none under it (it rests on the groove floor as
the plate rests on the top), and the closed end is a plain wall 0.2 mm from the tongue (no track). Ours had 0.3 mm a
side, so `own_box.CLEAR` is now his 0.2 mm: the same play as the box he printed, so his print is the test of our
fit too. Ours keeps 0.2 mm under the tongue, a steeper track (33 degrees from upright, his 45) and a track along the
closed end. Checks: lid and box overlap nothing, it slides out, cannot lift; no supports in the box. The two designs do
not mix: his lid in our box overlapped 11.6 mm3, ours in his 224 mm3 (the tracks differ). MakerWorld file rebuilt.

Allen (2026-12-16): "I want to do the box without support". The box already printed with none; the lid did not: printed
tongue down, its plate overhangs the tongue 4 mm all round (his customizer lid the same), and its raised rim round the
recess rules out printing it the other way up (the recess floor would be a 100 mm bridge). So our lid now has a flat
top, as tall as before (a 3 mm plate over the box, 6.5 mm in all), and prints face down: the art on the plate (0.6 mm
inlay, as the lessons say for face-down lids), the dovetail tongue on top leaning out 33 degrees from upright, nothing
needing supports (`own_box.overhang`, checked on the box and the face-down lid). A V-groove (0.6 mm deep, 45-degree
sides) where his rim's inner edge is keeps the framed look in the pictures; the art is unchanged (same frame, same
size). The underside is hollowed 3 mm deep, 10 mm in from the edge (the tongue's dovetail untouched), so the lid is 64 g
(was 67). Plate 4 is set to no supports; the page text says face down, no supports. `--box <his file>` still puts his
lid tongue down on supports. MakerWorld file, box.png, the manual and the upload folder rebuilt.
