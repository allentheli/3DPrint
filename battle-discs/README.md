# Battle discs, job 2: printing the band and top test pieces

Two files, one per plate, every part lying the way it prints. Don't press **Auto orient**.
- `battle-discs-job2-plate1.3mf`, no supports: B1 to B13, S1 and the four fit tiles TP1 to TP4 (bases band-up, tiles
  plug-up).
- `battle-discs-job2-plate2.3mf`, supports: the tops C1 to C7 (plug down) and B14 (band down).

**Both files:** Bambu Studio, **File > Open Project**, pick the file (if it says the 3mf is not from Bambu Lab, that's
fine). Process preset **0.12mm High Quality @BBL X2D**, PLA as filament 1, **Sparse infill density 100%** (when it
asks to switch to rectilinear, click **Yes**), **Elephant foot compensation** 0.15 mm.

**Plate 1:** leave **Enable support** off. **Slice plate**, check there is no support anywhere, **Print plate**.

**Plate 2**, supports with PETG where they touch the piece (Bambu's own recipe for PLA on the X2D: PETG doesn't stick
to PLA, so the supports peel off clean and leave a smooth face):
1. Put a spool of PETG in any free AMS slot and make sure it is in the **Filament** list (the AMS sync button, or
   **+** and pick it).
2. In the **Support** tab, tick **Enable support**.
3. Set **Support/raft interface** to the PETG. Leave **Support/raft base** on **Default**, so only the few layers
   that touch the piece are PETG.
4. A box titled **Suggestion** says "When using PETG to support PLA, We recommend the following settings ... Do you
   want to apply these settings?" Click **Yes**. If no box appears, set these by hand: **Type** tree(auto), **Top Z
   distance** 0, **Top interface spacing** 0, **Interface pattern** Rectilinear Interlaced, **Independent support
   layer height** off.
5. **Slice plate**. The preview should show a PETG layer (in its colour) right under each cap, each arm and B14's
   band, and nothing inside any lettering. If the prime tower sits on a piece, drag it to an empty spot and slice
   again. Then **Print plate**.

**After printing:** pull the supports off plate 2's pieces; the PETG layer should peel off the face in one sheet.

**Without PETG:** skip steps 1, 3 and 4, and set **Top Z distance** to 0.24 mm (two layers instead of one): easier to
lift off, a little rougher underneath.

Built by `make_test_pieces.py --job 2` (code in `job2.py`, table in `job2_pieces.csv`); files go to
`output/battle-discs/job2/`. Job 1's note is in this file's git history.
