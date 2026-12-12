# Battle discs, job 2: printing the band and top test pieces

`battle-discs-job2.3mf`: two plates, every part lying the way it prints. Don't press **Auto orient**.
- Plate 1, no supports: B1 to B13, S1 and the four fit tiles TP1 to TP4 (bases band-up, tiles plug-up).
- Plate 2, supports: the tops C1 to C7 (plug down) and B14 (band down).

1. Put a spool of PETG in any free AMS slot.
2. Bambu Studio: **File > Open Project**, pick `battle-discs-job2.3mf`.
3. Process preset **0.12mm High Quality @BBL X2D**. In the **Filament** list, filament 1 is your PLA; make sure the
   PETG is in the list too (the AMS sync button, or **+** and pick it).
4. **Sparse infill density 100%**. When it asks to switch to rectilinear, click **Yes**. **Elephant foot
   compensation** should already say 0.15 mm. Leave **Enable support** off here: plate 1 must have none.
5. Plate 2's supports, with PETG where they touch the piece (Bambu's own recipe for PLA on the X2D: PETG doesn't
   stick to PLA, so the supports peel off clean and leave a smooth face):
   1. In the object list, hold **Ctrl** (Mac: **Command**) and click C1 to C7 and B14, so all eight are highlighted.
      (Not Ctrl+A: that also picks plate 1.)
   2. Above the settings, flip the switch from **Global** to **Objects**, then open the **Support** tab.
   3. **Enable support** should already be ticked; tick it if not.
   4. Set **Support/raft interface** to the PETG. Leave **Support/raft base** on **Default**, so only the few layers
      that touch the piece are PETG.
   5. A box titled **Suggestion** says "When using PETG to support PLA, We recommend the following settings ... Do
      you want to apply these settings?" Click **Yes**. If no box appears, set these by hand: **Type** tree(auto),
      **Top Z distance** 0, **Top interface spacing** 0, **Interface pattern** Rectilinear Interlaced,
      **Independent support layer height** off.
6. Plate 2: **Slice plate**. The preview should show a PETG layer (in its colour) right under each cap, each arm and
   B14's band, and nothing inside any lettering. If the prime tower sits on a piece, drag it to an empty spot and
   slice again. Then **Print plate**.
7. Plate 1: **Slice plate**, check there is no support anywhere, **Print plate**.

**After printing:** pull the supports off plate 2's pieces; the PETG layer should peel off the face in one sheet.

**Without PETG:** skip steps 1, 5.4 and 5.5. Plate 2's pieces already carry a PLA-only setting with a wider gap above
the supports (**Top Z distance** 0.24 mm, two layers instead of one): easier to lift off, a little rougher underneath.

Built by `make_test_pieces.py --job 2` (code in `job2.py`, table in `job2_pieces.csv`); files go to
`output/battle-discs/job2/`. Job 1's note is in this file's git history.
