# Battle discs, job 1: printing the test pieces

`battle-discs-job1.3mf`: all 16 parts (15 pieces; P15 is a base plus a foot) on one plate, lying the way they print
(the face with the dot down). Don't press **Auto orient**.

1. Bambu Studio: **File > Open Project**, pick `battle-discs-job1.3mf`.
2. Process preset **0.12mm High Quality @BBL X2D**, PLA in filament 1.
3. **Sparse infill density 100%**. When it asks to switch to rectilinear, click **Yes**. **Elephant foot
   compensation** should already say 0.15 mm. **Enable support** off.
4. P5 (light) and P10 (supports) carry their own settings in the file. In the object list, both should have a small
   settings icon beside them. If one doesn't, click it, flip the Process switch from **Global** to **Objects**, and set:
   - P5: **Wall loops** 2, **Top shell layers** 3, **Top shell thickness** 0, **Bottom shell layers** 3, **Bottom
     shell thickness** 0, **Sparse infill density** 10%
   - P10: **Enable support** on, **Type** normal(auto)
5. **Slice plate**. The preview should show a thin support ring under P10's edge and none anywhere else. If P10 has
   none, turn off **Remove small overhangs** for P10 and slice again. Then **Print plate**.

**After printing:** peel the support off P10, and sand any sharp edge smooth.

**Gluing P15** (superglue gel, done by an adult)
1. Lightly sand the inside of the thin ring on the base's underside (the face without the ID), and the foot's upper
   face (the face that was up while printing).
2. Put a few small dots of gel on the foot's upper face, 2 mm in from the edge.
3. Set the foot inside the ring: the ring's inner edge is the foot's edge. Press it flat for a minute.
4. Leave it an hour before use.

Built by `make_test_pieces.py` from `test_pieces.csv` (`--template <his X2D project .3mf>` makes the file open with
his printer, filaments and settings); files go to `output/battle-discs/job1/`.
