# Knit gift set for Emma (phone stand, tray, skein pen holder)

Cloth-simulated look pass (2026-12-13). The full story is in `docs/projects.md` ("Knit gift set").
Nothing here is print-ready yet: hollowing, the lithophane slot, the LED puck housing and the 3MF come after
Allen approves the look.

## Setup (once per session, about 2 minutes)

Blender as a Python module needs Python 3.13:

```bash
python3.13 -m venv /tmp/bl && /tmp/bl/bin/pip install bpy==5.3.1 trimesh shapely rtree networkx matplotlib pillow scipy scikit-image manifold3d mapbox_earcut pyfqmr
```

Run everything from the work folder (sim results, renders and the knit tile land there; never commit it):

```bash
export KNIT_WORK=$PWD/output/knit-gift/work && mkdir -p $KNIT_WORK && cd $KNIT_WORK
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/knit_tile.py
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/knit_tile.py bold
```

## The current shapes

Phone stand (one long knit bag stitched across: the front chamber is the roll, the back chamber leans on a hidden
support; about 6 min), then the photo plate pressed in (about 3 min), then the iPhone check:

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/lounge_sim.py tag=U1 P=16 lean=68 wall_gap=46 bend_len=55 FD=0.006 BL=215
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/presses.py lounge_U1.npz press_U1h s_c=116 depth=29 tilt=4.5 travel=0
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/press_pin.py src=lounge_U1.npz out=lounge_U1h.npz press=press_U1h.json k=300 gus=0.35 gus_w=40
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/phonecheck.py lounge_U1h.npz press_U1h.json
```

Expected: phone angle 58.8 deg, gap to photo 6.7 mm, phone above contact 21.5 mm (rules: gap at least 6, at
least 15 above). `gapends.py U1h` splits the gap into the photo's bottom, middle and top.

Renders (Cycles, about 2 min a view):

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/make_phone.py lounge_U1h_phone.json phone_U1h.ply
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/render_stand.py src=lounge_U1h.npz out=U1h views=photo,phone,profile size=1000 samples=96 glow=2.0 cut=2 phone=phone_U1h.ply
```

Tray, current look (2026-12-13, "like a fluffy pillow, just hollow out the tray area, edges smooth"): a big pillow
inflated by cloth sim, then the phone-sized hollow carved into its top (floor 160 x 84 mm, so an iPhone in a case and
pens lie flat; walls 72 degrees; a puffy ring around the opening; the rim blended with a smooth minimum). About
244 x 180 x 64 mm. An earlier small tray (`tray_press.py src=tray_b.npz out=trayP_q1.npz pinbot=1 k=0`) is superseded.

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/tray_sim.py tag=Y1 TW=259 TL=188 P=12 res=3.5
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/tray_carve.py src=tray_Y1.npz out=trayC7.npz zs=0.72 FW=160 FL=84 FR=20 wall_deg=72 depth=22 puff=13 puff_w=13 puff_off=12 k=10
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/render_org.py tray=trayC7.npz scale=1.0 show=tray views=tray out=tray_fluffy
```

Add `phone_in=1` for the phone lying in it. The skein alone, no pens (open centre-pull hole 38 mm across, floor 80 mm
down): `render_org.py show=skein pens=0 views=skein,skeintop out=skein_nopens`.

## The stand's print model (2026-12-13)

The approved shape (`lounge_U1h.npz`) leans on a hidden wall in the sim, so alone it tips over backward. Allen:
"we can just add a stand of sort on the back": a small knit bolster (a scaled copy of the stand's own roll, 184 x 79 x
53 mm) tucked under the back cushion, pressing 4 mm in (2.5 at first; deeper makes a bigger joint). Settling the back cushion onto the table instead
(`floor_press.py`, runs F1-F19) flattened the top into a thin wedge ("the top of the pillow should be thicker"): dropped.

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/make_bolster.py src=lounge_U1h.npz sx=0.85 s=0.8 press=4 out=B2
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/stability.py lounge_U1hB2.npz
```

Run `phonecheck.py lounge_U1hB2.npz press_U1h.json` first (the tap number needs it). Expected: margin 44 mm, a 5.4 N
tap on the screen to tip (the approved shape alone: -46 mm, it tips); the phone check gives U1h's 58.8 deg / 6.7 / 21.5.

The solid (about 4.5 min, 81 M voxels at 0.5 mm): the three cushions (roll, back, bolster) as distance fields joined
with a smooth minimum, then cut: the photo recess from the front (lithophane front 0.3 mm below the fabric, on a 3 mm
ledge, small bumps hold it), the light chamber behind it (3 mm skin), and the puck pocket behind the chamber, reached
by a teardrop tunnel from the back and closed by a knit plug (4 crush ribs). The puck pocket copies the Taipei and
Cranbrook lamps' tested one (59.8 mm round, 8.5 deep: the puck plus 0.4 all round, 0.6 deeper) and their cable slot
(6 x 5 mm, along the tunnel's bottom, out the back under the plug); there the table holds the puck in, here the plug
does, and the plug's grip (0.2 gap, ribs biting 0.1, as the Taipei tower socket) is the untested part. The puck
sits 19 mm above the photo's middle, tilted 24 degrees (`puck_search.py` found it: lower or untilted, the tunnel
runs into the bolster; 9 mm clear), so its axis meets the photo's middle; the plug is a wedge about 12-38 mm thick.
The chamber's lower part is kept shallow (`ch_lim_n0`): following the tilted wall it left only a 3 mm skin low on
the back cushion (Allen: "make sure the stand is sturdy enough especially at the bottom"). Its ceiling slopes down to
the back at 45 degrees (`ceil45=1`; it was 16 cm2 at 57 degrees past vertical, which sags in lamp shells), through the
chamber's top front edge, so no light toward the photo is cut (`ceiling_check.py stand7`: 0.8 cm2 left past 45).

The back above the plug is ironed first (Allen, 2026-12-13: the fabric there "is kind of bunched up ... make it flush
with the mid back finger hole area but keeping the knitted fabric"). The sim left an accordion fold along the top edge
of the flat area behind the photo: between 45 and 68 mm up the photo, each column of the back sheet holds 15-20 mm
more fabric than the straight distance and stands 5-7 mm proud. `iron.py` lays each column's rows evenly along a smooth
surface filled in from the cloth below and above (thin-plate spline), and writes knit coordinates `uvk` with the
fold's extra fabric taken out (stitches 96-104% of their height; the rows above shift down, smoothed across the
columns), which `stand_solid.py` uses for the knit when present (seams still fade by `uv`).

```bash
KNIT_WORK=output/knit-gift/work /tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/iron.py u_full=108 out=lounge_U1h_iron2.npz
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/stand_solid.py src=lounge_U1h_iron2.npz extra=bolster_B2.npz out=stand8 puck_tilt=0.45 puck_lt=19 puck_back=-43 ch_lim_n0=-46.5 ceil45=1
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/stand_checks.py stand8 lounge_U1h_iron2.npz
```

Expected (stand8, about 3 min): body and plug each one watertight piece (2.108 L, 216 x 221 x 171 mm; plug 63 cm3); phone on the
printed surface 58.8 deg, 6.8 mm from the photo, 26.2 above contact; 108 cm2 steeper than 60 degrees (most of it the
roll's and bolster's undersides by the table: tree supports, build plate only); base 85.5 cm2. (stand7, before the
ironing: 2.110 L, plug 65 cm3, 117 cm2.)

Flat bottom (Allen, 2026-12-13: "the bottom can be completely flat actually since we wont see that anyway and could be
more stable?"): stand10 is stand8 plus `flat_mid=25`. Underneath, the hollow between the front roll's and the
bolster's contact strips (a 40 mm closing of the strips, where the cloth is at most 25 mm up, kept 12 mm in from the
strips' ends and rounded 4 mm so no corner shows) is filled straight down to the table (`flat_fill`, smooth-min `flat_k`
2 mm into the body only; plain faces, the knit lives on the cloth). From the side and from behind it looks as before.
The front roll keeps its round bottom (filling it shows a plain band at the front) and so does the bolster's back curl:
the stand tips backward, over the bolster's rear edge, and the middle does not move that edge, so the tap to tip it
stays 5.1 N (stand alone, shell and 10% infill, 200 g phone; computed from the footprint). `flat_back=15` also fills
the back curl up to 15 mm (stand9): 7.6 N (8.0 at 20 mm), but a plain band shows low on the back from behind; offered,
not chosen.

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/stand_solid.py src=lounge_U1h_iron2.npz extra=bolster_B2.npz out=stand10 puck_tilt=0.45 puck_lt=19 puck_back=-43 ch_lim_n0=-46.5 ceil45=1 flat_mid=25
```

Expected (stand10): 2.183 L, one piece; phone unchanged (58.8 deg / 6.8 / 26.2); flat on the table 182 cm2 (was 85.5;
184 by a section at 0.1 mm); 57 cm2 steeper than 60 degrees (was 108; 51 below 20 mm). PrusaSlicer with his 0.16 High
Quality speeds plus infill combination: 28.5 h, 557 g, 77 interface layers (stand8: 31.2 h, 575 g).

Lithophanes (`litho.py`: curved like the plate, 152 x 102 mm, 0.8-3.0 mm, `crop=x0,y0,x1,y1` in photo pixels, the
height fitted to 146 x 96; `clahe=0.45` lifts faces in shade). Allen's photos stay in `output/knit-gift/photo/`
(private, never in git): `family3.jpg` (aerial tram, in the stand), `family.jpg` (rose garden) and `family2.jpg`
(kitchen) as spares Emma can swap in.

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/litho.py photo=output/knit-gift/photo/family3.jpg crop=240,715,1460,1517 clahe=0.45 out=litho_fam3
```

Rose garden: `crop=400,766,1080,1213`; kitchen: `crop=415,495,1055,916`. Mock-up of the printed parts:
`mock_stand.py tag=stand8 litho=litho_fam3 views=photo,profile,back,explode phone=phone_F14.ply color=150,152,154`
(gray, Allen's yarn color). Sturdiness (thin spots under 4 mm, solid area per printed layer):
`sturdy.py tag=stand6 src=lounge_U1h.npz extra=bolster_B2.npz puck_tilt=0.45 puck_lt=19 puck_back=-43 ch_lim_n0=-46.5`;
what is left thin is small: the 2 mm ring around the light hole, a lip under the photo's bottom edge, the tunnel
mouth's edges, the bolster's pinched ends.

Print files (`print_files.py`, his X2D project as `template`; Bambu Studio File > Open Project). The fit test is cut
straight out of the stand and the photo, so it tests the very geometry of the long print: a 24 mm ring of the puck
tunnel (light-hole wall, puck pocket, crush ribs, cable slot; turned 9 degrees so its 48 mm foot is flat, 45-degree
sides), the plug's first 10 mm with a smaller finger pocket, the photo seat's bottom-left corner (ledge, the bump on
the bottom wall at x -45 and on the side wall at 28 mm below the middle), all gray at the stand's settings; and the
tram photo's matching corner in white at the photo's settings. The real plug gets a finger pocket (24 x 12 mm mouth
at the middle of its back, an undercut climbing at 45 degrees to 23 mm, floor 14 mm from the puck) so Emma can pull
it out to swap photos.

```bash
KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/print_files.py tag=stand10 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
```

Writes `knit-stand-fit-test.3mf` (plate 1 gray: tunnel ring, test plug, seat corner; plate 2 white: photo corner) and
`knit-stand.3mf` (plate 1 the stand, tree supports on the build plate only, 8 mm brim, and a support blocker
`no-supports-inside` filling the tunnel, light hole and light box 0.6 mm inside their walls: PrusaSlicer's organic
supports climbed in through the back opening for the light hole's 2 mm top; plate 2 the plug: it does not
fit beside the stand; plate 3 the tram photo; plate 4 the two spares), the STLs and `pieces.json`. Filament 1 is the
stand's gray, filament 2 white (his project's list has no gray: he picks the slot when sending). The stand stays
clear of the bed's left 20.5 mm: his X2D has two nozzles and the second cannot reach x < 20.5 (the template's
`extruder_printable_area`), so the PETG support interface on it reaches everything under the stand. Prime tower:
Allen's Bambu Studio warned "Prime Tower is too close to others, and collisions may be caused" wherever he dragged it.
Bambu checks the tower against each part's 2D convex hull (`Print.cpp`), and the stand's hull nearly fills the plate.
His tower has rib walls. Before slicing, Bambu checks a square of max(depth limit by height, sqrt(purge / layer x
infill gap)) + rib width / sqrt(2) = 29.5 + 5.7 = 35.1 mm for the 171 mm stand (`Print::wipe_tower_data`). After
slicing it checks the real outline (`WipeTowerData::construct_mesh`): the square (about 30 mm: 60 mm3
`filament_prime_volume_nc` per nozzle switch, two per PETG layer), the rib ends (`rib_section`, filleted), and the
auto brim (8 mm above 100 mm tall, offset with miter joins), about 50-53 mm in all, its rib outline's corner at
`wipe_tower_x/y`. `prime_tower_width` does not change a rib-wall tower: side = sqrt(depth x width) with depth
~ 1/width, so his 60 stays. `tower_place` turns the stand (quarter turns first, then each degree within 10 of them),
pushes it into each corner and measures the biggest square clear of the hull (+0.5), the stand's brim and x < 20.5.
No quarter turn has room for 36 + 2 x 8 + 1 mm (0 and 180: 45.5; 90 and 270: 49.5), so the stand is turned 83 degrees,
at x 29.6-255, y 36.4-255. The tower (corner 29.8, 9.2) sits in the front-left corner in a 54.5 mm free square.
Checked with Bambu's rules ported to shapely: the pre-slice square (29.5-38.5 mm) clears the hull by 8-19 mm, the
after-slice outline (tower 28-33 mm) by 4-8 mm, both brims 40 mm apart, all on the bed and at x >= 21.8. Not seen in
Bambu Studio here. `stand-plate-1-tower.png` is plate 1 from above.

Photos (Allen, 2026-12-13: "how should the photo be printed, it seems very dangerous printing it straight up like
that?"): they stay upright (the usual way for lithophanes and the only one for a curved one without supports on the
picture; thickness comes from the nozzle's XY position, not 0.12 mm layer steps), 102 mm tall on 4.1 cm2 of contact,
33 g, tips past 5.6 degrees of lean. PrusaSlicer's stability check flags "Low bed adhesion" with brims of 0 and 8 mm,
not with 15 or 20, so the full photos get 15 mm (`PHOTO_TALL`; +2.5 min, +0.6 g); the 35 mm fit-test corner keeps 8.

PETG interface set in the file (Allen, 2026-12-13: "can u set up the PETG interphase from ur end?"; `interface=none`
leaves supports all gray): `bambu_filament.py` puts Bambu's own "Bambu PETG Basic @BBL X2D 0.4 nozzle" preset into
filament 9 (his Silk+ slot, already on nozzle 2 in his file), fetched once from Bambu Studio's public profiles on GitHub
into `output/knit-gift/template/bambu-profiles/` (outside git) and merged along its `inherits` chain; rebuilding his PLA
Basic that way matches 130 of the 135 per-filament values in his file (the rest are labels and a number format). Its
plate temperatures are copied from the gray (55, not PETG's 70: his printer heats the plate for the hottest filament on
it, `bed_temperature_formula: by_highest_temp`, and the interface never touches the plate). Plate 1's filament grouping
is Manual, gray on nozzle 1 and PETG on nozzle 2 (`write_project(plate_settings=...)`); the stand object gets Support/raft
interface 9, Top Z distance 0, 3 top interface layers, spacing 0. Not opened in Bambu Studio here.

Print time (Allen, 2026-12-13: Bambu Studio said 28-30 h for the stand; "is there way to reduce it without
compromizing quality?", then "speed is not of the upmost important, ... would it effect the quality or strength?").
PrusaSlicer with his 0.16 High Quality speeds and accelerations (outer 60, inner 150, infill 180, accel 4000, outer
2000) on stand8: 37.3 h, 603 g. A move-by-move estimate (a scratch script, not kept) put the moves at full speed at
about a third of that: the walls are 2.9 million moves averaging 0.6 mm (the knit) and gyroid's curves 0.8 mm, so
acceleration, not top speed, sets the time. Sliced variants: infill every second layer 31.2 h / 575 g; plus Bambu's
Standard inner and infill speeds 31.0 h (speeds alone: 0.2 h); plus 2 walls 28.9 h; with adaptive cubic for gyroid
27.4 h / 512 g (HQ speeds) or 27.2 h (Standard); plus 5 top layers 26.4 h / 500 g. The stand object carries only
infill combination (`inside=combine`, the default; about 24-25 h expected in Bambu Studio); `inside=fast` sets all of
the above but the 2 walls, as six-variant lists like Bambu's 0.20 Standard X2D (Bambu Studio reads an object's
per-variant list by nozzle, `update_static_print_config_from_dynamic`); `inside=hq` none. Accelerations are
project-wide (not per object), so they stay.
`fit_pictures.py <work dir>/ output/knit-gift/print/` writes the fit-test pictures' GLBs; `check_3mf.py <file>`
lists plates, pieces on the bed and their settings; `piece_check.py <stl>...` lists downward faces by angle.

PrusaSlicer estimates (Bambu-like speeds, my guesses; Bambu Studio gives the real time), 3 walls, 10% gyroid unless
said: stand body 34.5 h / 569 g at 0.16 mm, 30.3 h / 594 g at 0.20 mm, 28.2 h / 545 g at 0.20 mm with 2 walls, 37.2 h /
709 g at 0.20 mm with 15% infill (not worth it: the loads are tiny); each lithophane 4.2 h / 34 g (0.12 mm, 100%
infill, standing, 8 mm brim). Yarn color (Allen, 2026-12-13): gray; the lithophanes print in white.

## The tray's and the pen holder's print models (2026-12-13)

Allen: "ok lets work on the pen and tray next". Both print in the set's gray with no supports, in one file
(`knit-tray-and-pen-holder.3mf`: plate 1 the tray, plate 2 the pen holder, both filament 1 on nozzle 1). Since
2026-12-20 two files, one plate each (Allen will publish on MakerWorld): `knit-tray.3mf` and `skein-pen-holder.3mf`,
each with its own title and print profile (`org_print_files.py`; `combined=1` for the old file). The pen holder's page:
`docs/makerworld/skein-pen-holder.txt`, `python -I tools/makerworld_pack.py --model skein`. The tray is for personal
printing only: its shape was measured from HpInvent's Nuvia tray (Standard Digital File License).
`solidlib.py` holds the voxel, distance, marching-cubes and knit pieces both use (the stand keeps its own copies).

Tray (`tray_solid.py`, tray2): trayC7 is midpoint-subdivided (shape unchanged, fabric coordinates carried), voxelised at
0.5 mm (ray parity + point-to-plane), blurred by one voxel (point-to-plane leaves faint steps at the bag seam; the knit
comes after, so it stays sharp), then made printable from the top down: each layer may reach at most 45 degrees past
the one below (the layer above, eroded by 0.5 mm in 2D, must be inside it; the material this adds, 120 cm3, sits under
the pillow's lower curve and is plain, no knit). Flat base 1 mm up, marching cubes, knit along the normals in fabric
coordinates with fades at the bag seam, on added material and at the base. Marching cubes leaves near-zero slivers the
knit can fold over (dark specks in renders): `settle` moves the corners of folds and their neighbours to their
neighbours' mean, a few passes (5094 faces, 0 left). Result: 242 x 176 x 63 mm, 1.19 L, one closed piece, 188 cm2 on
the plate, 4.2 cm2 past 60 degrees in specks under 2 mm2 (knit bumps); the phone (150.5 x 76 in a case) lies on the floor
with about 3 mm spare all round. PrusaSlicer 0.20 mm, 3 walls, 10% gyroid, infill combination, 8 mm brim: 13 h 37 min,
287 g.

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/tray_solid.py src=trayC7.npz out=tray2
```

Pen holder (`skein_solid.py`, skein1): skein2's surface is already fine yarn geometry (0.25 mm grid), so it is closed as
a mesh, not voxelised: the wrap-around seam welded, the bottom pole's tiny ring closed with a fan, the six loose plies
fused on with manifold3d, the bottom cut flat 4 mm above the lowest point (foot 48 mm across; the ball's underside
starts at about 41 degrees from vertical), and the 170 tiny air pockets the plies trap against the ball (0.26 mm3 in all)
filled by keeping the outer shell. 86 x 83 x 99 mm, 305 cm3, hole 38 mm across and 80 mm deep (floor 14 mm up), tips
past 28 degrees empty. Steepest spots: 1-2 mm ledges at the foot and the loose strands' undersides, a few mm2 each.
PrusaSlicer: 0.12 mm 8 h 54 min / 98 g (chosen: the plies are 0.3 mm deep), 0.20 mm 5 h 42 min / 97 g.

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/skein_solid.py out=skein1
```

```bash
KNIT_WORK=<work dir>/ KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/org_print_files.py tray=tray2 skein=skein1 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
```

Renders of the printed meshes: `mock_piece.py tag=tray2 views=three,low,under phone=1 color=150,152,154` and
`mock_piece.py tag=skein1 views=three,low,under pens=1 color=150,152,154` (close-ups: `eye=x,y,z at=x,y,z lens=60`).

## Flat-rim tray and yarn inside the pen holder (2026-12-14)

Allen: "The edges or rim of the tray should be flush and flat like an actual tray. For the pen holder I want it to look
like yarn from each angle". Both replace the 2026-12-13 models in `knit-tray-and-pen-holder.3mf` (same plates, settings
and nozzle).

Tray (`tray_flat.py`, trayF1): the cloth-sim pillow pinches in at the middle of each side (an 18-21 mm border there,
rising and dipping), so flattening it would not make a tray. trayF1 is built from a cross-section instead, like a padded
fabric tray: a rounded-rectangle outline (straight sides, 40 mm corners), upright sides with seam piping at mid-height,
a rounded shoulder into a flat rim that is level all round (every side's knit sits at 49.2-49.7 mm: the 0.55 mm is the
knit itself), a soft inner edge into the same hollow (floor 160 x 84, walls 72 degrees). Below the piping it curves in
toward the table and gets tray_solid's 45-degree printable fill. The knit is laid unrolled in the fabric's own
coordinates (the top fabric runs from the piping over the shoulder, across the rim and down the walls; the floor and
the part below the piping are their own panels), so stitches keep their size over the curves. `settle` and
`printable_fill` now live in `solidlib.py` (tray_solid imports them; tray2 rebuilds identically). Result: 248 x 172 x
50 mm, 1.57 L, one closed piece, 351 cm2 on the plate, 3.8 cm2 past 60 degrees (knit specks); the phone in its case lies
on the floor with at least 3.0 mm all round (tray2: 2.0). PrusaSlicer (same settings as tray2): 13 h 45 min,
332 g.

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/tray_flat.py out=trayF1
```

Allen, after seeing trayF1 (2026-12-14): "For the tray I just want the actual tray area and rim of the area going into
the tray to be flat, the outline before that looks like a pillow that should stay". So the tray in the print file is the
pillow again (`tray_solid.py ledge=1`, trayL1): tray2's outline, puffy sides and bag seam, but around the opening its top
is one level flat ledge (rim_z 59 before the 1 mm base cut: where the pillow rose higher, up to 64, it is cut flat;
where it dipped, down to 52 at one spot, it is filled out to 19 mm from the floor's outline), with tray walls at 75
degrees (5 mm foot, 3 mm rounded lip) down to the flat floor. The ledge, walls and floor carry the knit as one flat
panel unrolled down the walls (stitches stretched like the pillow's, 4% and 9%), sewn to the pillow by a plain seam 2 mm
below the top. Result: the flat ledge is level all round (58.0-58.8 mm with the knit) and at least 7.5 mm wide (12 to
19.5-25 mm out from the floor's outline, widest at the corners); 242 x 176 x 59 mm, 1.20 L, one closed piece, 188 cm2 on
the plate, 4.3 cm2 past 60 degrees (knit specks, as tray2); the phone has at least 3.2 mm all round. PrusaSlicer (as tray2): 12 h 49 min, 284 g. trayF1
stays as an option (`tray_flat.py`).

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/tray_solid.py src=trayC7.npz out=trayL1 ledge=1
```

Allen, after trayL1 (2026-12-14): "on the lower walls/the bottom sides of the tray has no knitted texture?". Two places:
(1) the printable fill under the pillow's lower curve (2-26 mm up) is off the cloth, so the knit faded out there; (2) the
sim pulled the top panel taut up the sides, so its stitches were 2 times too tall above 40 mm and about 10 times in the
strip just above the bag seam (30-40 mm): vertical streaks (`uv_jacobians`' small singular value points straight up
there; across, the cloth is fine). `knit_fill=0.6 fill_blur=1.5` (trayL6): the fill takes the bottom panel's own
fabric coordinates carried out from the nearest cloth (they run on evenly, about 1.4 pattern mm per mm of height on
the 45-degree slope; stretch 1.26/0.89 median), at 60% depth where it faces down (ramped over normal z -0.1 to -0.4);
above the seam each point keeps its cloth's across-coordinate and takes as its distance from the panel's edge its
distance from that side's seam (cloth points on the pattern's edge, front v=0, back v=TL, ends u=+-TW/2) times
`kv=1.05`. Front/back and the ends meet on the corners' 45-degree lines (|x|-|y| = 32.6 mm, the same line at 40 and
56 mm up), where a plain line `corner_w=0.6` (+2 mm fade) runs up each corner like a sewn corner seam. The seam fade
uses the distance to the cloth's own seam points (the old one, from marching-cubes vertices near the cloth, missed the
seam at x=-40 on the front, which left a streaky patch there in a first try). `fill_blur` smooths the fill's 0.5 mm
layer steps before marching cubes. Tried first and dropped: carrying the top panel's knit down the whole side from
where its good cloth ends (trayL4/L5: the stitches broke where the nearest start point jumped). Result: one closed
piece, 1.21 L, 13.1 cm2 past 60 degrees, all specks (largest 4.0 mm2, under the pillow's corner ears; 25 over 2 mm2),
flat ledge unchanged; PrusaSlicer 13 h 38 min, 286 g (trayL1: 12 h 49 min).

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/tray_solid.py src=trayC7.npz out=trayL6 ledge=1 knit_fill=0.6 fill_blur=1.5
```

Pen holder (`skein_solid.py yarn=1`, skein3y; `skein2.build(inner_yarn=True)`, off by default so render_org keeps the
approved look): the hole was a plain tube and the lip a smooth ring. Now (1) the outside bands run to the opening's
edge (the lip smoothing is 0.03 rad wide, was 0.09); (2) the hole's wall is wound yarn: plied strands at about 20
degrees, in zones 8-13 mm tall with wavy edges whose slant alternates (a wound cake's inside), each zone a little proud
of the one below, joined over 2.5 mm; every pattern repeats exactly once round the hole, so there is no seam; (3) the
floor is one strand coiled from the middle; (4) a strand of plied yarn coils twice round the opening, lying from 1.4 mm
inside the edge (on the lip) to 3.4 mm out along the top (ends tapered); a first try 0.6-4.6 mm out (skein2y) left a
narrow smooth collar showing from straight above. Nothing inside the hole is past 60 degrees (the strands' undersides are at most about
50, the wall prints upright); the coil adds 1.4 cm2 past 60 in specks under 2 mm2 where its round underside meets
the skein. 86 x 83 x 101 mm, 319 cm3, one closed piece (227 tiny trapped pockets filled), hole 38 mm across (the yarn
takes up to 2 mm of it). PrusaSlicer 0.12 mm: 10 h 36 min / 103 g (0.20 mm: 6 h 52 min).

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/skein_solid.py out=skein3y yarn=1
```

The print file: `org_print_files.py tray=trayL6 skein=skein3y template=...`. Pictures: a cutaway of the pen holder
(cut the mesh in half with manifold3d `trim_by_plane`, save as its own tag with the meta copied) shows the inside.

## Nuvia-look tray with the bold knit (2026-12-19)

Allen sent five downloads as inspiration (Nuvia tray, knitted Benchy, octopus, capybara, paper-bag pen holder) and
picked "Nuvia look bold knit". Measured from them (never their meshes, which keep their licences and stay out of git):
the Nuvia is 150 x 98.5 x 25 mm, its outer wall bulges 1.7 mm above the middle and rounds into a narrow crest, the inside
is one long rounded shoulder down to an almost upright lower wall, corners 16 mm round outside and 4 mm at the floor;
the octopus's stitches are 5.5 x 3.9 mm, about 2 mm deep, grains with narrow grooves (printed at 0.12 mm, Arachne).

Knit (`knit_tile.py bold` writes `knit_tile_bold.png`; `solidlib.knit_tile('knit_tile_bold.png')` and
`sample_tile(..., BOLD_SW, BOLD_SH)`): 5.4 x 3.9 mm stitches, legs at 32 degrees with flat-ish tops (exponent 0.45 at
the top end, 0.9 at the bottom end, blended smoothly: a hard switch left lines), a 75% groove between the stitch columns
(without it the neighbouring legs merged into zigzag rows in renders), each stitch's small random fullness applied per
leg (per cell left steps at the cell edges). 1.35 mm deep (p2-p98) at amp 1.4; on an upright wall nothing faces down
past 60 degrees. The classic tile is unchanged (bit for bit).

Tray (`tray_nuvia.py`, trayN3): one cross-section in (D = distance in from the base outline, height), a 0.04 mm grid:
outer wall `bulge` 2 mm (PCHIP through the Nuvia's measured curve), inner wall a lean (`lean` 0.3) plus a quarter-ellipse
shoulder from `t0` 0.55 of the height up to the crest, crest rounded by an opening (`crest_r` 2.5, upper half only, so
the base edge stays square), floor fillet by a closing (`fillet` 3). Swept round a rounded rectangle (A 102, B 65,
Rc 26: the floor's corners come out 4 mm), an exact distance field, so voxels at 0.25 mm are cheap (75 M, 1 minute).
Folds: a table over (around, down the cloth): 3 ridges at each corner (fanning in toward the floor), broad ridges 14-26
mm apart along the sides, `fold_amp` 3.2, from 2-7 mm below the crest to 45-82% of the way down, offsetting the field.
Knit coordinates: around = each level's own outline as 0..1 times 112 stitches (a whole number of tiles, no seam;
stitches 5.5 mm outside, 4.3 at the floor), up = cloth length along the cross-section from the base; the floor is its
own panel (x, y) with a plain seam ring (`seam` 1.2 mm + 1.5 fade); the bottom plain. `solidlib.coarse_base` then
refills the flat base with a few large triangles (827 k tiny ones out; 2.2 M faces in all). Result: one closed piece,
211 x 137 x 35 mm, 0.44 L, 259 cm2 on the plate, 0.49 cm2 past 60 degrees in specks (largest 0.6 mm2), floor 160 x 86,
phone with 5.3 mm spare to the knit tops. PrusaSlicer (trayA.ini): 11 h 19 min, 182 g.

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/knit_tile.py bold
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/tray_nuvia.py              # trayN4 (simplified); simplify=0 out=trayN3 for the original
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/tray_nuvia.py section_only=1   # a picture of the cross-section
```

The print file: `org_print_files.py tray=trayN4 skein=skein3y template=...` (the tray now with Arachne walls,
`tray_layer` 0.2; 0.12 is about 1.6 times longer).

Pen holder steadiness (Allen, 2026-12-20: "should the pen holder bottom be heavier so it wont tip?"): at 10% infill it
weighs about 113 g (PrusaSlicer: 103 g) on a foot about 50 mm across (hull edge 25 mm from the middle), centre of mass
51 mm up. Layer by layer (walls 1.3 mm and skins solid, the rest at the infill), five 8 g pens leaning one way (their
middles 11 mm off centre, 77 mm up) let it tip past 21 degrees, or with a push of about 35 g at the rim. A solid
bottom does the most for the plastic: 30 mm solid gives about 190 g, centre of mass 36 mm up, 28 degrees and about 57
g of push (40 mm: 66 g of push for 35 g more plastic; all 25%: only 48 g; all solid: 111 g for 280 g more). So
`org_print_files.py` adds a modifier box over the bottom `solid_bottom=30` mm with `sparse_infill_density` 100% and
`sparse_infill_pattern` zig-zag (Bambu's rectilinear; gyroid is refused at 100% by PrusaSlicer and maybe Bambu).
`bambu_project` parts take a fifth item, the part's own settings. Cost in PrusaSlicer (the bottom 30 mm sliced at 10%
and 100%): 1 h 11 min and 73 g more. `solid_bottom=0` writes the old light one. The numbers come from
`steady_check.py tag=skein3y solid=0,30` (any list of solid heights).

Fewer triangles (Allen, 2026-12-19: "with that many triangles it will have a hard time slicing ... simplify without
loosing detail"): `solidlib.simplify(V, F, eps)` is pyfqmr's lossless mode, which merges triangles only while the
quadric error stays under `eps`, then drops the few faces it doubles back on themselves (30 in 3 million) so the solid
stays closed. `tray_nuvia.py simplify=0.004` (the default; trayN4): 2.21 M faces to 1.10 M, the surface moved by 0.002
mm for half the points, 0.024 at the 99.9th percentile, 0.041 at most (120 k points sampled both ways), same volume,
size, base, phone gap 5.34 mm; 0.54 cm2 past 60 degrees (was 0.49). The 3MF went from 52.6 to 40.2 MB. eps 0.015
went to 1.5 M faces on the stand but left it not closed; 0.001 keeps 56% of the faces.

## The stand with the bold knit (2026-12-19)

Allen: "lets update the stand too" (the pen holder keeps its knit). The stand is built as stand10 with the bold tile,
refined, settled, simplified, and with each stitch's underside filled where the surface faces down:

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/stand_solid.py src=lounge_U1h_iron2.npz extra=bolster_B2.npz out=stand13 puck_tilt=0.45 puck_lt=19 puck_back=-43 ch_lim_n0=-46.5 ceil45=1 flat_mid=25 tile=knit_tile_bold.png sw=5.4 sh=3.9 amp=1.4 refine=1 settle=1 simplify=0.004 underfill=57
```

- `refine=1`: `solidlib.refine` splits every face the knit touches 1-to-4 (red-green, so the mesh stays closed and the
  shape is unchanged): 1.78 M faces to 5.48 M, about a 0.25 mm mesh, so the 1.35 mm stitches are not blocky.
- `settle=1`: the folds the deeper knit makes at marching cubes' slivers smoothed (125 k faces, 840 left, as on the tray).
- `simplify=0.004`: 5.48 M faces to 2.1 M (the stand Allen already sliced, stand10, has 1.78 M); the surface moved by
  0.002 mm for half the points, 0.038 at most; the plug 216 k to 65 k, at most 0.044.
- `underfill=57` (`solidlib.underfill`): the back leans out about 35 degrees, and with the deep knit the underside of
  every stitch tipped past 60 degrees, so the slicer grew supports to the whole back (stand12, no fill: 22 cm2 past 60
  degrees above 20 mm against stand10's 6; PrusaSlicer 34.9 h against 28.5, support from 30 mm up twice as much). Going
  straight up the surface from each point (the uv Jacobian times the uphill direction gives the step in the tile), the
  knit may rise by at most tan(57 - the surface's own angle) per mm, so each stitch's underside is filled at a printable
  slope below the bump; the tops and the column grooves keep their depth, upright and upward-facing surfaces are
  unchanged, and an underside already past the limit (supported anyway) goes plain. Result: 4.1 cm2 above 20 mm, 48
  spots over 4 mm2 (stand10: 181), 48.5 cm2 in all (stand10: 57.3). In close-up renders it looks the same as without.

Checks (stand13): body and plug each one closed piece, 2.224 L and 64.3 cm3; phone 58.8 degrees, 7.1 mm from the photo,
held 22.5 mm above its highest touch (26.2 on stand10: the deeper knit lifts that touch point 3.6 mm); 182 cm2 on the
table. The fit test is unchanged (its surfaces are plain, and simplifying moves flat faces by nothing), so the
handed-over `knit-stand-fit-test.3mf` still tests this stand: write only the stand file with `stage=stand`:

```bash
KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/print_files.py tag=stand13 stage=stand template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
```

Close-up views for the knit: `mock_stand.py ... views=backnear,frontnear`.

Room for the light's cord (Allen, 2026-12-20: "is there enough space for the puck light's wire to come out?"): the
cord leaves the light's back at the edge through a notch, sideways (it lies flush with the back, as on the Taipei
stand's table), and here has to turn to go out the back under the plug. stand13's slot (6 mm wide, 4.4 mm under the
light's rim, 4.2 under the plug) let it out but left a right-angle fold: the gentlest path a 3 mm cord can take bends
2.8 mm round (`cable_check.py tag=stand13`: a tube down out of the notch, an arc, then straight, clear of the side
cut through the slot; `out=<png>` draws it). The plug's corner is not what limits it (a bevel on the plug changed nothing); the slot's floor is.
`cable_ramp=6` slopes the floor down at 45 degrees from the slot's inner end (4 mm into the light's pocket) to 6 mm
deeper, until 8 mm behind the light: a 3 mm cord bends 9 mm round, a 4 mm one 8.5; 6 mm free all the way out
(4.5 mm does not fit either way: the slot reaches 4 mm into the light's pocket, as on the Taipei stand).
stand14 = stand13 plus `cable_ramp=6`; the rest is the same to 0.04 mm (simplify noise; the phone check reads 59.0
degrees, 7.0 mm, 27.4 above the touch: that number swings a few mm with 0.04 mm on the knit); 0.2 cm3 removed; no
new spots past 45 degrees. The fit test's ring changes with it (the ramp cuts through its foot: 614 mm2 on the plate,
was 631), so the fit test file is rewritten too:

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/stand_solid.py src=lounge_U1h_iron2.npz extra=bolster_B2.npz out=stand14 puck_tilt=0.45 puck_lt=19 puck_back=-43 ch_lim_n0=-46.5 ceil45=1 flat_mid=25 tile=knit_tile_bold.png sw=5.4 sh=3.9 amp=1.4 refine=1 settle=1 simplify=0.004 underfill=57 cable_ramp=6
KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/print_files.py tag=stand14 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
```

Smaller stand (Allen, 2026-12-20: "the stand is kind of big, anyway we can make it a little smaller?"): 85%, stand16.
`scale_stand.py s=0.85 tag=s85` writes scaled copies of the cloth, the bolster and the pressed plate (about the table's
centre, so the shape is exact) with the knit coordinates scaled too (same 5.4 x 3.9 mm stitches, fewer of them), and
prints the stand_solid and litho settings that go with them: the pillow's and the photo's sizes scale (photo 129.2 x
86.7 mm, plate curve 212.5, the grip bumps at 23.8 / 38.25), the light's pocket, tunnel, ribs, plug, light hole, cord
slot, the photo's 0.3 mm gap, 3 mm ledge, skin and walls and the lithophane's thickness do not. `stand_solid.py` takes
the plate curve from the press file (`RC`) and the bolster's knit coordinates (`uvk`) now. Why 85%: the phone (it does
not shrink) still leans at 59 degrees; the gap to the photo is 6.7 mm at full size in the sim, 6.0 at 90%, 5.7 at 85%,
5.4 at 80% (6.1 on the printed stand16; Allen's rule: at least 6). The tap that tips it backward with the phone
(`stability.py` on a scaled `lounge_U1hB2`): 5.4 N, 4.0 at 90%, 3.3 at 85%, 2.8 at 80%. At 85% the tunnel clears the
bolster by 4.7 mm (was 10.8), and the bolster's top sits right behind the cord slot: with the ramp stopping 8 mm
behind the light (stand15) a 3 mm cord bends only 3.8 mm round, so `cable_ramp_len=60` runs the lower floor on out as
a 6 mm groove over the bolster's top (stand16: 8.8 mm round, as stand14's 9.0). stand16: 1.362 L, 183.5 x 188.0 x
146.2 mm, phone 59.0 deg / 6.1 mm / 46.2 above the touch, 34 cm2 past 60 degrees (stand14: 48), base 132 cm2, the same
thin spots as stand14 (`sturdy.py`: the 2 mm light-hole ring), PrusaSlicer (hqF.ini) 21 h 17 min / 378 g (stand13:
30 h 34 min / 568 g). The plug fits beside it on plate 1 and the stand is not turned (prime tower front right, 76 mm
free). Full-size files: `output/knit-gift/print/full-size/`.

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/scale_stand.py s=0.85 tag=s85
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/stand_solid.py src=lounge_U1h_iron2_s85.npz extra=bolster_B2_s85.npz press=press_U1h_s85.json k=6.8 zcut=2.55 rec_r=8.5 win_r=7.65 ch_r=5.95 ch_back=-38.25 puck_lt=16.15 puck_back=-36.55 ch_lim_t0=-8.5 ch_lim_n0=-39.525 ch_lim_t1=-38.25 ch_lim_n1=-34.0 flat_mid=21.25 flat_r=34.0 flat_inset=10.2 flat_round=3.4 bump_t=23.8 bump_x=38.25 rec_w=129.8 rec_h=87.3 win_w=123.2 win_h=80.7 ch_w=123.8 ch_h=81.3 out=stand16 puck_tilt=0.45 ceil45=1 tile=knit_tile_bold.png sw=5.4 sh=3.9 amp=1.4 refine=1 settle=1 simplify=0.004 underfill=57 cable_ramp=6 cable_ramp_len=60
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/litho.py photo=output/knit-gift/photo/family3.jpg crop=240,715,1460,1517 clahe=0.45 w=129.2 h=86.7 r=8.2 iw=123.2 ih=80.7 RC=212.5 press=press_U1h_s85.json out=litho_fam3_s85
KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/print_files.py tag=stand16 photos=litho_fam3_s85,litho_fam1_s85,litho_fam2_s85 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
```

(the spares the same way: `family.jpg crop=400,766,1080,1213 out=litho_fam1_s85`, `family2.jpg crop=415,495,1055,916
out=litho_fam2_s85`). The print files now carry their own title and print profile (`META` in `print_files.py`).

Knit swatch (Allen: "do a little swatch for the current knitted pattern, and print at an angle that we would be
printing"): `print_files.py tag=stand13 stage=swatch template=... out=output/knit-gift/print` writes `knit-swatch.3mf`:
a block cut straight out of the stand beside the light, where the back is solid (x -100..-77, z 70..110: `sw_x`,
`sw_z`), standing at the stand's own tilt, turned as the stand is (84 degrees) and with the stand's plate-1 settings
(supports, PETG interface, brim). 23 x 83 x 40 mm, one piece, 42.5 cm3; the outside of the back leans over (the
filled stitch undersides: 14 mm2 past 60 degrees in specks of at most 0.6 mm2), the front has the bunched rolls.
PrusaSlicer (hqF.ini): 50 min, 16 g, one small support tree under the low part of the leaning side.

## Faster stand and smooth pen holder hole (2026-12-20)

Allen: "it still takes a long time, anyway we can shorten it?" (the 85% stand, about 16-18 h). PrusaSlicer on stand16
(`hqF.ini`, 0.2 mm, his High Quality speeds and accelerations): 21.3 h / 378 g as it was; 2 walls 19.3; 5 top and 3
bottom layers 19.8; adaptive cubic 18.9; inner walls, infill and solid infill at 10000 acceleration 18.4; the first
three together 15.2 h / 284 g (13.6 with the acceleration too). 0.24 mm layers alone: 22.7 h (longer: the knit is
tiny moves, and 6 top layers grow thicker). Bambu Studio keeps accelerations in `PrintConfig` (the whole project, not
per object), so they would change the photos on plates 2 and 3 too: not used. `print_files.py inside=quick` (the
default) sets the other three on the stand object only; the plug keeps 3 walls (its grip). Tap to tip with the lighter
stand: about 2.8-3 N (`stability.py lounge_U1hB2_s85.npz zcut=2.55 walls=0.85 infill=0.07..0.10`).

```bash
KNIT_WORK=<work dir>/ KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/print_files.py tag=stand16 photos=litho_fam3_s85,litho_fam1_s85,litho_fam2_s85 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
```

Pen holder (Allen: "the inside can be smooth, it doesnt need the pattern in the inside, I want it to print faster
too"): `skein_solid.py yarn=1 hole=0` (skein4; `skein2.build(inner_yarn=True, hole_yarn=False)`, `inner_rows(smooth=True)`)
keeps the same rows at the lip and edge, so the two-turn coil sits exactly as before, with a plain wall (1 mm rows) and a
flat floor. 307 cm3, 86 x 83 x 101 mm, hole 38 mm across and 80 mm deep, 10.0 cm2 past 60 degrees in specks (as
skein3y). `org_print_files.py` now defaults to skein4 at 0.16 mm with the stand's quick inside. PrusaSlicer (with top
shells at least 1 mm, as Bambu's): skein3y 0.12 mm 3 walls 10.9 h, skein4 9.7 h, skein4 quick 6.4 h, at 0.16 quick
4.9 h, at 0.20 quick 3.9 h; the 30 mm solid bottom adds 2.0 / 1.5 / 1.4 h at 0.12 / 0.16 / 0.20 (100% sliced against
quick for the bottom 30 mm). Steadiness (`steady_check.py tag=skein4 wall=0.85`): 172 g, tips past 28.5 degrees or 51
g at the rim with five pens leaning (skein3y at 3 walls: 193 g, 28.1, 57).

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/skein_solid.py out=skein4 yarn=1 hole=0
KNIT_WORK=<work dir>/ KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/org_print_files.py tray=trayN4 skein=skein4 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/mock_piece.py tag=skein4 views=three,low pens=1 color=150,152,154 out=skein4_pens
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/mock_piece.py tag=skein4 views=top color=150,152,154 eye=-28,-88,290 at=0,0,58 out=skein4_above4
python -I tools/makerworld_pack.py --model skein
```

The MakerWorld pictures: `skein4_pens_three` is `pen-holder-with-pens.png`, `skein4_pens_low` `pen-holder-side.png`,
`skein4_above4_top` `pen-holder-from-above.png` (in `output/knit-gift/renders/`).

Correction (2026-12-21): the "quick" pen holder times above were sliced at 10000 acceleration, not the file's 4000 /
2000. With the file's settings skein4 at 0.16 quick is 5.7 h plus 1.1 h for the solid bottom.

## Gentler moves for the photos and the pen holder (2026-12-21)

Allen's X2D warned "Multiple motion step loss detected" (HMS 0300-800C) on the knit tray and stand, never on his
smooth prints with the same settings. `bambu_project.gentle_moves(cfg)` lowers a project's accelerations (2500
printing, 1500 outer wall and top surface, 5000 travel; never raises one, so the Bowden variants at 1000 stay), turns on
Avoid crossing walls and lifts the nozzle 0.8 mm on travels (`lift=None` keeps 0.4). Bambu's finest X2D profiles
(0.08-0.16 mm High Quality) all use 4000 / 2000 / 10000. These settings are project-wide in Bambu Studio
(`PrintConfig`: accelerations and `reduce_crossing_wall`; the printer's `z_hop`, which a filament can override), so:
`print_files.py` writes the photos to `knit-photos.3mf` (plate 1 tram, plate 2 spares; `photo_file=0` puts them back
on the stand's plates 2 and 3) with gentle moves but the 0.4 mm lift, and `knit-stand.3mf` is the stand and plug with
its settings unchanged; `org_print_files.py gentle=1` (default) gives the pen holder's file the moves, not the tray's.
PrusaSlicer (`$S/slice/gentle*.sh`, his 0.16 High Quality speeds): tram photo 4 h 26 min, gentle 4 h 59 (travel changes
alone 5 h 13 with the 0.8 lift; the lift alone cost 26 min over its 30,000 travels); pen holder 5 h 43 min, travel
changes 6 h 08, gentle 6 h 35, 2000/1000 6 h 56; with the solid bottom 6 h 50 -> 7 h 53 at 0.16, 6 h 22 at 0.20,
10 h 21 at 0.12 (gentle). Sharp turns (over 45 degrees) per metre of extrusion: photo 224, tray 190, skein 266, plug 100.

```bash
KNIT_WORK=<work dir>/ KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/print_files.py tag=stand16 photos=litho_fam3_s85,litho_fam1_s85,litho_fam2_s85 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print stage=stand
KNIT_WORK=<work dir>/ KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/org_print_files.py tray=trayN4 skein=skein4 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print
python -I tools/makerworld_pack.py --model skein
```

## A sharper photo (2026-12-23)

Allen: the printed tram photo "looks blurry, like it seems out of focus". Light spreads sideways in white PLA over
about the local thickness, so detail under 1-2 mm washes out, and the photos had 2 walls: everything thicker than about
1.7 mm was zig-zag infill whose seams scatter light. `litho.py sharpen=1.0 sharp_r=0.8` (unsharp mask in `picture()`,
radius in mm on the print; default 0, so old commands build the same mesh, checked; `frame_t` keeps the frame's thickness when the range changes) and `PHOTO` `wall_loops` 5 in
`print_files.py` (PrusaSlicer: 4 Arachne walls leave no infill). `litho.py part=x0,y0,x1,y1 notches=N` builds a piece of
the picture (mm from its top-left, toned and sharpened as in the whole one) with N marks in the top edge;
`print_files.py stage=photo_test test_strips=litho_test1,litho_test2` puts them on `photo-sharpness-test.3mf`.
Every run writes `<out>_glow.png`: the lit print simulated with light spreading `glow` (0.2) x the local thickness,
a guess. PrusaSlicer: tram sharpened 1.0 5 h 13 min, 1.3 5 h 22 (4 h 40 unsharpened, all 5 walls), test plate 1 h 34.

```bash
L="photo=output/knit-gift/photo/family3.jpg crop=240,715,1460,1517 clahe=0.45 w=129.2 h=86.7 r=8.2 iw=123.2 ih=80.7 RC=212.5 press=press_U1h_s85.json"
T="t_min=0.6 t_max=2.4 frame_t=3.0 sharpen=1.3 sharp_r=0.8"
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/litho.py $L $T out=litho_fam3_s85_thin
KNIT_WORK=<work dir>/ KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/print_files.py tag=stand16 photos=litho_fam3_s85_thin,litho_fam1_s85_thin,litho_fam2_s85_thin template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print stage=stand
```

(the spares: `family.jpg crop=400,766,1080,1213 out=litho_fam1_s85_thin`, `family2.jpg crop=415,495,1055,916
out=litho_fam2_s85_thin`, both with `$T` and the same `$L` sizes.) Allen had no time for the test plate ("use your best
guess"): sharpen 1.3 (crisper than 1.0 in the simulation, without the bright rims of 1.6). Thinning was first dropped
("dont do it if we dont think we need to"), then, when the simulation of 0.8-3.0 still looked blurry to him ("anyway to
make it even better?"), used: 0.6-2.4 mm with the frame kept at 3 mm (`frame_t`), less sideways spread and about 40% more
light through, darks a little less dark. PrusaSlicer: tram 4 h 49 min (5 h 22 at 0.8-3.0). The faces are about 18 mm
and the people fill the width, so a tighter crop would cut someone off. The test plate, if ever wanted:

```bash
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/litho.py $L part=38.9,21.7,72.3,50.5 w=39.4 h=34.8 r=3 notches=1 sharpen=1.0 sharp_r=0.8 out=litho_test1
KNIT_WORK=<work dir>/ /tmp/bl/bin/python -I tools/knit_gift/litho.py $L part=38.9,21.7,72.3,50.5 w=39.4 h=34.8 r=3 notches=2 sharpen=1.6 sharp_r=0.7 out=litho_test2
KNIT_WORK=<work dir>/ KNIT_TOOLS=/home/user/3DPrint/tools /tmp/bl/bin/python -I tools/knit_gift/print_files.py tag=stand16 template=output/knit-gift/template/taipei101-lamp-2-plates.3mf out=output/knit-gift/print stage=photo_test
```

## What I learned (so the next session does not repeat it)

- PrusaSlicer variants for a Bambu file: start from the file's own accelerations. The pen holder's "quick" times were
  sliced with the stand's rejected 10000-acceleration idea still in the variant, and ran about 15% low.
- Bambu Studio: accelerations, Avoid crossing walls and the nozzle lift are project-wide; speeds, walls, shells and
  infill are per object. A setting for some pieces only means a file of their own (the photos, 2026-12-21).
- Lithophanes: give them enough walls that no infill is left (5 at 3 mm), sharpen the photo before mapping it to
  thickness, and keep the picture thin (0.6-2.4 mm); light spreads about as far sideways as the plastic is thick (the
  tram photo printed blurry, 2026-12-23). Small faces in a group photo stay soft whatever you do: crop to the faces if
  the photo allows.

- A deep knit on a surface that leans out (the stand's back, 35 degrees) makes thousands of tiny overhangs past 60
  degrees: every stitch's underside. The slicer grows supports to all of them. Fill the undersides
  (`solidlib.underfill`), not the whole knit: it looks the same.
- A cable slot that worked where the cord runs straight out (the Taipei stand, light face up on the table) can still
  fold the cord where it has to turn (the knit stand's plug behind the light). Check the bend, not only the gap.
- Millions of triangles: `solidlib.simplify(eps=0.004)` halves or better with the surface moving under 0.05 mm. Check
  the result is closed: pyfqmr can double a face back on itself, and larger eps (0.015) left holes.

- `rest_shape_key` is ignored by this bpy build: rest lengths always come from the starting mesh, so bags are
  inflated from a nearly flat start (low compression stiffness 1.5 lets the seams bunch).
- Negative shrink makes extra fabric, but Blender clamps `shrink_max` to at least `shrink_min`: set
  `shrink_min = -extra`, `shrink_max = 0` and give the vertex group weight 1 where nothing changes, 0 for full extra.
- Pressing a plate in with a collider is slow (hours) and crumples; pinning the patch and animating it onto the
  plate with a shape key takes a minute.
- A gas-filled bag pressed in the middle turns into a donut; holding the underside on the table (stuffing, not gas)
  gives the cushion-tray look.
- Pressing a dish into a pillow by sim either balloons it into a basket (gas) or makes it tall (stuffing); for
  "fluffy with a smooth hollow" carving the inflated pillow geometrically works better. Hold the seam vertices fixed
  while smoothing, or the footprint grows about 16 mm.
- Clearance: the photo must sit parallel to the phone; tilting it too far back makes its bottom edge the tight spot.
- A cloth start mesh keeps its wrinkles as its rest shape: shrinking the bunched band pulls it smooth but also pulls
  the cushion tight (the top went flat). Supporting the approved shape (the bolster) beat re-simulating it.
- Ironing a sim fold flat: pushing each vertex onto a smooth surface along the normal left folded-over triangles and
  squashed the stitches to 66% (the accordion holds twice the fabric). Laying each pattern column's rows evenly by
  their pattern coordinate (never folds) and taking the extra out of separate knit coordinates keeps the stitches
  at full size and the rows level.
- Check that the puck's tunnel (and its extension backward) clears every other part, and make sideways holes
  teardrops: a round 60 mm tunnel ceiling cannot be supported from the build plate.
- Making a voxel solid printable without supports: erode each layer's 2D shape by pitch x tan(angle) and require the
  layer below to hold it, top down; a 3D distance field cannot do this (its value under a flat underside is the
  distance to that face, not the depth inside the layer).
- Marching cubes slivers fold under a knit displacement; the faces' own normals are no test (degenerate ones read as
  zero), test against the neighbours and smooth the fold's corners by position, not by knit height.
- A deep knit needs a fine mesh: 1.35 mm stitches on a 0.5 mm marching-cubes mesh look blocky; build the field at
  0.25 mm (a swept cross-section makes that cheap) and refill the flat base with big triangles afterwards.
- Knit legs drawn as overlapping bumps (max of ellipses) merge with their neighbours into zigzag rows when they are
  deep; a groove between the stitch columns brings back the columns of V's.
