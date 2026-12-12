# Battle discs, job 2: printing the band and top test pieces

`battle-discs-job2.3mf`: two plates, every part lying the way it prints. Don't press **Auto orient**.
- Plate 1, no supports: B1 to B13, S1 and the four fit tiles TP1 to TP4 (bases band-up, tiles plug-up).
- Plate 2, supports: the tops C1 to C7 (plug down) and B14 (band down).

1. Bambu Studio: **File > Open Project**, pick `battle-discs-job2.3mf`.
2. Process preset **0.12mm High Quality @BBL X2D**, PLA in filament 1.
3. **Sparse infill density 100%**. When it asks to switch to rectilinear, click **Yes**. **Elephant foot
   compensation** should already say 0.15 mm. Leave **Enable support** off: plate 1 must have none.
4. Supports for plate 2 are stored on its eight objects. In the object list, C1 to C7 and B14 should each have a small
   settings icon beside them. If one doesn't, click it, flip the Process switch from **Global** to **Objects**, open
   the **Support** tab, tick **Enable support** and set **Type** to **normal(auto)**.
5. Plate 2: **Slice plate**. The preview should show support under each cap and arm and under B14's band, nothing
   inside any lettering. Then **Print plate**.
6. Plate 1: **Slice plate**, check there is no support anywhere, **Print plate**.

**After printing:** peel the supports off the tops and B14, and sand any sharp edge smooth.

Built by `make_test_pieces.py --job 2` (code in `job2.py`, table in `job2_pieces.csv`); files go to
`output/battle-discs/job2/`. Job 1's note is in this file's git history.
