# Knit gift set for Emma (phone stand, tray, skein pen holder)

Cloth-simulated look pass (2026-12-13). The full story is in `docs/projects.md` ("Knit gift set").
Nothing here is print-ready yet: hollowing, the lithophane slot, the LED puck housing and the 3MF come after
Allen approves the look.

## Setup (once per session, about 2 minutes)

Blender as a Python module needs Python 3.13:

```bash
python3.13 -m venv /tmp/bl && /tmp/bl/bin/pip install bpy==5.3.1 trimesh shapely rtree networkx matplotlib pillow scipy scikit-image manifold3d
```

Run everything from the work folder (sim results, renders and the knit tile land there; never commit it):

```bash
export KNIT_WORK=$PWD/output/knit-gift/work && mkdir -p $KNIT_WORK && cd $KNIT_WORK
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/knit_tile.py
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

## What I learned (so the next session does not repeat it)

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
