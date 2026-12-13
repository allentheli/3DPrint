# Knit gift set for Emma (phone stand, tray, skein pen holder)

Cloth-simulated look pass (2026-12-13). The full story is in `docs/projects.md` ("Knit gift set").
Nothing here is print-ready yet: hollowing, the lithophane slot, the LED puck housing and the 3MF come after
Allen approves the look.

## Setup (once per session, about 2 minutes)

Blender as a Python module needs Python 3.13:

```bash
python3.13 -m venv /tmp/bl && /tmp/bl/bin/pip install bpy==5.3.1 trimesh shapely rtree networkx matplotlib pillow scipy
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

Tray (small bag inflated, then the dish pressed in with the underside held on the table) and the skein:

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/tray_sim.py tag=b P=14
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/tray_press.py src=tray_b.npz out=trayP_q1.npz pinbot=1 k=0
```

```bash
/tmp/bl/bin/python -I /home/user/3DPrint/tools/knit_gift/render_org.py views=set,tray,skein size=1000 samples=96
```

## What I learned (so the next session does not repeat it)

- `rest_shape_key` is ignored by this bpy build: rest lengths always come from the starting mesh, so bags are
  inflated from a nearly flat start (low compression stiffness 1.5 lets the seams bunch).
- Negative shrink makes extra fabric, but Blender clamps `shrink_max` to at least `shrink_min`: set
  `shrink_min = -extra`, `shrink_max = 0` and give the vertex group weight 1 where nothing changes, 0 for full extra.
- Pressing a plate in with a collider is slow (hours) and crumples; pinning the patch and animating it onto the
  plate with a shape key takes a minute.
- A gas-filled bag pressed in the middle turns into a donut; holding the underside on the table (stuffing, not gas)
  gives the cushion-tray look.
- Clearance: the photo must sit parallel to the phone; tilting it too far back makes its bottom edge the tight spot.
