# Battle discs, job 1: printing the test pieces

16 STL files make 15 pieces (P15 is a base plus a foot). Each file lies plate-side face down: that's the face with
the dot. Don't press **Auto orient**.

**Whole plate** (Process switch on **Global**)
1. **File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...** and pick all 16 files. If asked "Load these files as a
   single object with multiple parts?", click **No**. Press **A** to arrange.
2. Process preset: **0.12mm High Quality @BBL X2D**. Filament: PLA.
3. **Strength > Sparse infill density: 100%**. When it asks to switch to rectilinear, click **Yes**.
4. **Elephant foot compensation** (Quality > Precision, with **Advance** on) should already say 0.15 mm.
5. **Support > Enable support: off**.

**P5: light.** Click P5 and flip the switch from **Global** to **Objects**. Then set, on the **Strength** tab:
- **Wall loops** 2
- **Top shell layers** 3, and **Top shell thickness** 0 (without this, it quietly prints 5 top layers)
- **Bottom shell layers** 3, with **Bottom shell thickness** 0
- **Sparse infill density** 10%

**P10: supports.** Click P10 and switch to **Objects**. On the **Support** tab, turn **Enable support** on and set
**Type** to **normal(auto)**. After **Slice plate**, the preview should show a thin support ring under P10's edge. If it
doesn't, turn off **Remove small overhangs** for P10 and slice again.

**After printing:** peel the support off P10, and sand any sharp edge smooth.

**Gluing P15** (superglue gel, done by an adult)
1. Lightly sand the inside of the thin ring on the base's underside (the face without the ID), and the foot's upper
   face (the face that was up while printing).
2. Put a few small dots of gel on the foot's upper face, 2 mm in from the edge.
3. Set the foot inside the ring: the ring's inner edge is the foot's edge. Press it flat for a minute.
4. Leave it an hour before use.

Built by `make_test_pieces.py` from `test_pieces.csv`; files go to `output/battle-discs/job1/stl/`.
