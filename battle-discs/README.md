# Flick Clash 彈指之鬥: the MakerWorld file and the game manual

`flick-clash.3mf` (`python battle-discs/makerworld_set.py --template <his X2D project>`, then
`python -I tools/makerworld_pack.py --model flick-clash` for the upload folder `output/makerworld-flick-clash/`): one
file, four plates. 1 one team's cat tops (two colours, supports), 2 that team's seven bases (four round, hexagon, star,
flower, each named after its cat), 3 the box, 4 its lid (two colours). The box and lid are our own (`own_box.py`), the
same size and look as Allen's printed box, which came from a MakerWorld customizer and is not ours to share; only the
cat tops need supports (the lid prints face down). Print plates 1 and 2 once per team. Every
setting is on the plates and objects: **File > Open Project**, pick the plate, **Slice plate**, **Print plate**.
The page text is `docs/makerworld/flick-clash.txt`.

`flick-clash-manual.pdf` (`python battle-discs/manual.py`, after the file above): the game manual, six Letter pages
(A4 at actual size works too).

`teams-as-printed.jpg` and `printed-then-coloured.png` (`python battle-discs/as_printed_photo.py <his photo>
output/battle-discs/makerworld/teams-as-printed.jpg`): his photo of a coloured team with the paint taken out, each top's
black and white taken from its print file, for the MakerWorld page (an edited photo: say so in its caption).

# Flick Clash 彈指之鬥: the storage box

`flick-clash-box.3mf` (`python battle-discs/box_lid.py <his box .3mf> --template <his X2D project>`): his slide-lid box
(divider included) and its lid with FLICK CLASH, 彈指之鬥, 現代鬥片 and two cat-cats inlaid flush in a second colour,
on one plate. **File > Open Project**. The box and lid start on filament 1, the art on filament 5: pick the colours in
the object list (the lid's **art** part). Settings are on the objects (his: supports on, no brim; plus 0.2 mm layers
and Arachne). **Slice plate**, **Print plate**. Each side holds a team laid in two piles (not tossed in).

# Battle discs: plug test

`battle-discs-plug-test.3mf` (`python battle-discs/plug_test.py --template <his X2D project>`): four small round tops,
printed exactly like the cat tops (upright, plug-down, the same supports and settings), letter on top:
A 11.85 x 2.5 mm (the plug of the tops he printed), B 11.85 x 3.2 (the new tops), C 11.88 x 3.2, D 11.82 x 3.2. Push
each into the deck side of a job 3 base (the way the tops go in), in two or three bases; the best letter goes on the tops.
Result (2026-12-13): C.

# Battle discs: the bases

`battle-discs-bases.3mf` (`python battle-discs/job2.py --set bases --template <his X2D project>`): the four final
bases, round (R7), hexagon (H6), star (S7) and flower (F8), exactly job 3's (holes included, so every cat top fits every
base). Settings on each base: 0.12 mm layers, 100% infill, elephant foot 0.15; no supports; they print band-up.
**File > Open Project**, **Slice plate**, **Print plate**. For more copies: right-click a base, **Clone**, type how many.

# Battle discs: cat tops

`battle-discs-cat-tops.3mf`: one plate, the seven cat tops, made from your X2D project. Each top has two parts, outline
and fill (they start on black and white: pick your team's two). The outline is only on the top face; the underside,
the sides below the top and the plug are the fill colour. Every top already carries 0.12 mm layers, 100% infill,
elephant foot 0.15 and PLA supports, also as the file's Global settings: **Enable support** on, **Type** normal(auto),
**On build plate only** on, **Threshold angle** 30, **Top Z distance** 0.24 mm (two layers: the gap that lets PLA
supports lift off). They print plug-down. The plug is 11.88 mm and 3.2 mm long (longer than job 3's, so it reaches the tighter band end of
the hole): C on the plug test, which held best.
`battle-discs-cat-tops-and-12-bases.3mf` (`--bases 12`): the same seven tops plus 12 final bases (three of each) in the
room they leave, for an overnight print; the bases in the fill's filament with supports off (up to 15 fit). **File > Open Project**, **Slice plate**, **Print plate**.

PETG where the supports touch (peels off clean, smoother underside), not stored in the file (a zero gap with PLA
supports would weld them on): put PETG in a free AMS slot and add it to the **Filament** list with **+**; in the
**Support** tab (Global is fine: every piece on this plate has supports) set **Support/raft interface** to the PETG,
leave **Support/raft base** on **Default**, and click **Yes** in the **Suggestion** box (by hand if no box: **Type**
tree(auto), **Top Z distance** 0, **Top interface spacing** 0, **Interface pattern** Rectilinear Interlaced,
**Independent support layer height** off).

(Built with `cat_tops.py` then `cat_tops_3d.py --template <his X2D project>`, to `output/battle-discs/cat-tops-3d/`.)

# Battle discs, job 3: outline bases

`battle-discs-job3.3mf`: one plate, made from your X2D project. Every piece already carries 0.12 mm layers, 100%
infill and elephant foot 0.15 mm, and only the two tops have supports. **File > Open Project**, **Slice plate**, **Print plate**.
- R7, H6, S7, F8: the four outline bases (round, hexagon, star, flower), each with the tested band its number says, all
  3.5 mm tall, no wall (the band runs up to the top on every one); the hexagon and star have pointed corners. Printed
  band-up; the ID is on the deck.
- C1b and C5b: C1 and C5 (one arm, 8 mm past the base) with the 11.88 mm plug, engraved 88. Print plug-down on
  supports.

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
