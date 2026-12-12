# Battle discs, job 3: outline bases and new-edge bases

`battle-discs-job3.3mf`: one plate, made from your X2D project. Every piece already carries 0.12 mm layers, 100%
infill and elephant foot 0.15 mm, and C1b alone has supports. **File > Open Project**, **Slice plate**, **Print plate**.
- R4, H6, S7, F5: the four outline bases (round, hexagon, star, flower), each with the tested band its number says, all
  3.5 mm tall. Printed band-up; the ID is on the deck.
- E1 to E8: B1 to B8 with the new edge (the band runs up to the small top chamfer), all with the hex hole.
- R7, F8: R4 and F5 with no wall (the band runs up to the top), to flick against R4 and F5: wall or no wall.
- C1b: C1 with the 11.88 mm plug, engraved 88. Prints plug-down on supports.

(Built with `--set job3`, to `output/battle-discs/job3/`; table `job3_pieces.csv`, outlines in `outline_bases.py`.)

# Job 2: printing the band and top test pieces (printed 2026-12-12)

`battle-discs-job2.3mf`: one file with two plates, made from your X2D project (the Taipei lamp file). Every piece
already carries 0.12 mm layers, 100% infill (rectilinear) and elephant foot 0.15 mm, so there is no preset to change.
Don't press **Auto orient**.
- Plate 1, no supports: B1 to B13, S1 and the four fit tiles TP1 to TP4 (bases band-up, tiles plug-up).
- Plate 2, supports: the tops C1 to C7 (plug down) and B14 (band down).

1. Bambu Studio: **File > Open Project**, pick `battle-discs-job2.3mf`. All pieces are on filament 1; set it to the PLA
   you want.
2. Plate 1: **Slice plate**, check there is no support anywhere, **Print plate**.
3. Plate 2, supports with PETG where they touch the piece (Bambu's own recipe for PLA on the X2D: PETG doesn't stick to
   PLA, so the supports peel off clean and leave a smooth face):
   1. Put a spool of PETG in any free AMS slot and add it to the **Filament** list with **+**.
   2. In the object list, hold **Ctrl** (Mac: **Command**) and click C1 to C7 and B14, so all eight are highlighted
      (not Ctrl+A: that also picks plate 1).
   3. Above the settings, flip the switch from **Global** to **Objects**, then open the **Support** tab.
      **Enable support** is already ticked.
   4. Set **Support/raft interface** to the PETG. Leave **Support/raft base** on **Default**, so only the few layers
      that touch the piece are PETG.
   5. A box titled **Suggestion** says "When using PETG to support PLA, We recommend the following settings ... Do
      you want to apply these settings?" Click **Yes**. If no box appears, set these by hand: **Type** tree(auto),
      **Top Z distance** 0, **Top interface spacing** 0, **Interface pattern** Rectilinear Interlaced,
      **Independent support layer height** off.
4. Plate 2: **Slice plate**. The preview should show a PETG layer (in its colour) right under each cap, each arm and
   B14's band, nothing inside any lettering, and the prime tower in the empty front right corner. **Print plate**.

**After printing:** pull the supports off plate 2's pieces; the PETG layer should peel off the face in one sheet.

**Without PETG:** skip step 3. Plate 2's pieces already have a wider gap above their supports (**Top Z distance**
0.24 mm, two layers instead of one): easier to lift off, a little rougher underneath.

## Tighter plug tiles

`battle-discs-plug-tiles.3mf`: four fit tiles, one plate, settings already on each tile (0.12 mm, 100% infill,
elephant foot 0.15). **File > Open Project**, **Slice plate**, **Print plate**. Each tile's number is its plug size:
85 = 11.85 mm, 90 = 11.90, 95 = 11.95, 12 = 12.00 (the hole's own size), cut into the tile's flat underside. Press
each into the S1 you already have. (Built with `--set plug-tiles`, to `output/battle-discs/plug-tiles/`.)

Built by `make_test_pieces.py --job 2 --template <his X2D project>` (code in `job2.py`, table in `job2_pieces.csv`);
files go to `output/battle-discs/job2/`. Without a template it writes one file per plate instead, because Bambu Studio
opened a two-plate file without his settings as one plate (that version's note is in git history, like job 1's).
