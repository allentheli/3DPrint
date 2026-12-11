# Battle discs, job 1: the flick-test pieces

Sixteen printed parts make fifteen test pieces (P15 is a base and a foot that you glue together). Every piece is
40 mm across; they differ in thickness, in the edge on each face, and in outline (P13 and P14 are hexagons).
The whole point of the print is the flick test at the bottom of this page.

## The files

The script writes them to `output/battle-discs/job1/` (kept out of git, like all print files) and they are handed over
as one zip.

| File | What it is |
|---|---|
| `stl/P1.stl` ... `stl/P14.stl`, `stl/P15_base.stl`, `stl/P15_foot.stl` | One file per printed part, lying the way it prints (plate-side face down). |
| `flick-test-tally.pdf` | The one-page tally sheet. Print it at **Actual size**. |
| `top-views.png` | Every piece from above: upper faces, then plate-side faces. Orange is a sloped band, blue is engraved. |
| `sections.pdf` | A cut through the middle of each piece, full size and zoomed on the rims (hexagons: through a side and through a corner). |
| `CHECKS.md` | The measurements of every file against the table. |

The script that makes them is `battle-discs/make_test_pieces.py`, and the table it reads is
`battle-discs/test_pieces.csv` (one row per printed part; it opens in Numbers or Excel). To change a piece, change
its row and ask me to run it again.

## The pieces

Which face is which: the **plate-side face** has the ID **and a small dot** beside it. The **upper face** has the ID
only. Both IDs read the right way round when you look at that face.

| ID | Thick | Plate-side edge | Upper edge | Print | Tests | Weight |
|---|---|---|---|---|---|---|
| P1 | 1.6 | 0.6 × 0.6 | 0.6 × 0.6 | solid | thinnest | 2.4 g |
| P2 | 2.0 | 0.6 × 0.6 | 0.6 × 0.6 | solid | reference | 3.0 g |
| P3 | 2.4 | 0.6 × 0.6 | 0.6 × 0.6 | solid | thickness step | 3.6 g |
| P4 | 3.0 | 0.6 × 0.6 | 0.6 × 0.6 | solid | thickness step | 4.6 g |
| P5 | 3.0 | 0.6 × 0.6 | 0.6 × 0.6 | **light** | P4 with less weight | about 2.2 g (slicer estimate) |
| P6 | 3.0 | 0.6 × 0.6 | 0.6 × 5.0 | solid | thick, wide band | 4.4 g |
| P7 | 2.0 | 0.6 × 1.0 | 0.6 × 1.0 | solid, no supports | edge of about 30° | 3.0 g |
| P8 | 2.0 | 0.6 × 0.6 | 0.6 × 3.0 | solid | wide band, one face | 2.9 g |
| P9 | 2.0 | 0.6 × 0.6 | 0.6 × 5.0 | solid | wider band, one face | 2.8 g |
| P10 | 2.0 | 0.6 × 4.0 | 0.6 × 4.0 | solid, **supports** | wide band, both faces | 2.7 g |
| P11 | 2.0 | 0.6 × 0.6 | square | solid | one-sided chamfer | 3.0 g |
| P12 | 2.0 | square | square | solid | control: should only slide | 3.1 g |
| P13 | 2.0 | 0.6 × 0.6 | 0.6 × 0.6 | solid | hexagon version of P2 | 3.3 g |
| P14 | 2.0 | 0.6 × 0.6 | 0.6 × 5.0 | solid | hexagon version of P9 | 3.1 g |
| P15 | 1.4 + 0.6 | step (the foot) | 0.6 × 4.0 | solid, glued | wide band both faces, no supports | 2.6 g (base 2.0 + foot 0.6) |

Weights are the file's volume × 1.24 g/cm³ (PLA). A slicer adds a few percent at 100% infill (PrusaSlicer here:
P1 2.5 g, P4 4.6 g), so your scale may read a little higher.

Details on every piece: all sharp edges are rounded by 0.2 mm. The ID is 8 mm tall and 0.3 mm deep, in the
middle of each face. The dot is 2 mm across and 0.3 mm deep. P15's base has the ID on its upper face only, no dot, and
a thin ring (0.4 mm wide, 0.3 mm deep) on its plate-side face: the foot sits just inside it.

## Print settings

PLA, 0.4 mm nozzle, 0.12 mm layers, 100% infill, elephant foot compensation 0.15 mm, all on one plate.
Two exceptions:
- **P5:** 2 walls, 3 top and 3 bottom layers, 10% infill.
- **P10:** supports, on P10 only. P7 gets no supports.

Rough time: about 2 hours (PrusaSlicer here, about 48 g of PLA in all). Bambu Studio's time is the real one, and
its 0.12 mm preset may well be slower.

## Bambu Studio, click by click

I checked these names against Bambu Studio's own program files and its X2D settings (late 2026). The Bambu wiki
itself was blocked from my computer, and your version may name a button slightly differently. If something doesn't
match, tell me what you see.

**Set up the plate**

1. Open Bambu Studio. In the left sidebar, check that the printer is your **Bambu Lab X2D** with the 0.4 mm nozzle.
2. Just under the printer is the **plate type** (a picture of a plate and a name, e.g. **Textured PEI Plate**). Make it
   match the plate you put in the printer. **Write that plate on the tally sheet** (smooth or textured): the face that
   prints on the plate copies its surface, and that face slides on the table.
3. In the **Process** box on the left, open the preset list and choose **0.12mm High Quality @BBL X2D**.
4. Filament: all pieces print with filament 1, so put the PLA you want in filament 1.

**Bring the pieces in**

5. **File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...** (or Ctrl+I; Cmd+I on a Mac). Select all 16 STL files at
   once and click **Open**.
6. If a box asks **"Load these files as a single object with multiple parts?"**, click **No**. Each piece must stay
   its own object.
7. Press **A** on the keyboard (Arrange all objects). They all fit on one plate.
8. Don't press **Auto orient**: the pieces already lie the right way up (dot face down).

**Settings for the whole plate**

9. At the top of the Process box, make sure the switch says **Global**.
10. **Strength** tab > **Sparse infill density**: type **100%**. A box says **"Gyroid infill pattern doesn't support
    100% density. Switch to rectilinear pattern?"**: click **Yes**.
11. Turn on the **Advance** switch at the top of the Process box. Then **Quality** tab > **Precision** >
    **Elephant foot compensation**: it should already say **0.15 mm**. If not, type 0.15.
12. **Support** tab: **Enable support** must be **off** (so P7 prints without supports).

**P5: light**

13. Click **P5** on the plate (or in the object list).
14. Flip the switch at the top of the Process box from **Global** to **Objects**. (Or right-click P5 >
    **Edit Process Settings**.)
15. **Strength** tab:
    - **Wall loops**: **2**
    - **Top shell layers**: **3**, and **Top shell thickness**: **0**. The second one matters: this preset has a top
      shell thickness of 0.6 mm, which would quietly turn 3 layers into 5.
    - **Bottom shell layers**: **3**. **Bottom shell thickness** should already be **0**; if not, set it to 0.
    - **Sparse infill density**: **10%**.
16. A small icon now shows beside P5 in the object list: that means P5 has its own settings.

**P10: supports**

17. Click **P10**, and make sure the switch says **Objects**.
18. **Support** tab: turn **Enable support** on. Set **Type** to **normal(auto)**. (The preset's tree supports need
    room to branch, and P10's edge is only 0.6 mm above the plate.) Leave **Threshold angle** as it is (20°): P10's band
    slopes at 8.5°, so it gets supports.
19. Flip the switch back to **Global** before you change anything else.

**Slice, check, print**

20. Click **Slice plate** (top right).
21. In the preview, check three things:
    - **P10** has a thin ring of support under its edge. If it has none, go back to P10's **Support** settings, find
      **Remove small overhangs**, turn it off, and slice again.
    - **P5** is hollow inside. Drag the slider on the right down to the middle of P5's height: you should see sparse
      lines, not solid fill.
    - **No other piece** has supports.
22. Click **Print plate**, then **Send**.

The preview's **Color Scheme** list, on **Filament**, shows the grams for the whole plate. Bambu Studio has no weight per
piece, so weigh P5 on a kitchen scale if you have one.

## After printing

1. P10: peel the support ring off the edge with a fingernail or flat pliers. Then sand that edge smooth.
2. Run a fingernail round every edge. Sand off any sharp bit or lip from the first layer with fine sandpaper (220 to
   400). The kids will flick these.
3. Don't sand the faces or the bands: their finish is part of the test.

## Gluing P15

Use superglue gel for plastics (the gel gives you a few seconds to place the foot). An adult does this, with the
window open, away from the kids.

1. Look at the base's plate-side face: the engraved thin ring is where the foot goes. Its inner edge is exactly the
   foot's edge.
2. Lightly sand the inside of the ring and one face of the foot (220 grit). Wipe off the dust.
3. Lay the base on baking paper, ID face down, ring face up.
4. Glue the foot's upper face (the face that was up while printing) to the base. That leaves the foot's plate-side
   face out, so it touches the table like the plate-side faces of the other pieces. Put a few small dots of gel on
   that face, at least 2 mm in from the edge.
5. Set the foot inside the ring, centred. Press it flat with something flat (a book) for one minute.
6. Leave it 1 hour before flicking (24 hours for full strength). If a little glue squeezes out, the ring catches it.
   Scrape off anything that shows.

## The flick test

You need: a wooden table, a tape measure or ruler (cm), the tally sheet, a pencil, and a kitchen scale (optional).

How to fill in a row:
- **Face on table.** "Dot down" means the dot face is on the table, as the piece printed. Pieces with the same edge on
  both faces get one row. Pieces with different faces (P6, P8, P9, P11, P14) get two rows: dot down, then dot up.
  That second row is the real test of the band idea. With the wide band face down, the band hangs past the part
  that touches the table, and the finger presses on it. P15 has two rows too: foot down and ID down.
- **Hexagons:** a flat side toward you, so the back edge is straight. Note in **Notes** if a corner toward you
  behaves differently.
- **Each box:** S slides, R rocks (the nose lifts but the back stays down), H hops (it leaves the table), F flips
  over, - missed.
- **How far:** roughly, in cm, for a typical one of the five.

**Step 1: quick screen** (your step). Per row: 5 straight flicks, then 5 down-and-forward flicks on the back edge.
Write a letter in each box and a rough distance.

Your message stopped in the middle of step 1. Below is my suggestion for the next steps. Send me yours if you had
something else in mind.

**Step 2: shortlist.** Take the 3 rows with the most H. For each: 20 down-and-forward flicks (count the hops), then 10
tries to land on P2 lying flat about 15 cm away (count the landings on top).

**Step 3: kids.** Let the 7-year-old and the 4-year-old try the shortlist. Note which ones their fingers can make hop.

**Send me:** a photo of the tally sheet, which plate you used, and anything that surprised you. I'll use that to lock
the base piece (roadmap step 2).

## How the files were checked

The script reads each STL file back after writing it and measures it:
- the size and thickness;
- the lift and width of each edge, on a cut through the middle (both rims; hexagons through a side and through a
  corner);
- the engraving depth and the ID's height;
- that the part is one closed, watertight solid.

Every part matches the table to within 0.001 mm (limit: 0.05 mm). I also built parts with planted mistakes of
0.06 to 0.07 mm, and the check caught each one. Through a hexagon corner, P14's 5 mm band measures 5.46 mm. That is
expected: the cut runs square to each side, so it reaches further in at a corner.

The PrusaSlicer run warned on three pieces. P10 without supports gets "loose extrusions" under its band, and the
warning goes away with supports, as you planned. P3, P8 and P13 got a mild "long bridging" note: under each piece, the
printer spans the plate-side ID (at most 8 mm across), which PLA handles well. At worst the bottom of those letters
looks a little stringy.
