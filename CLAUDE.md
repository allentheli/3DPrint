# Charm Maker: runbook for Claude Code sessions

Read `docs/charm-maker-spec.md` once if you have not. Allen owns this project and does
not write code: do the work, run it, and explain in plain words with numbered steps and
exact button names. Ask at most one question at a time, only when the answer changes what
you build. Never say something works unless you ran it. Say what you could not test.

## Hard rules (short form)

- Stay faithful to the drawing. No redrawing, no AI image generation.
- Flat pieces by default (face-down, colors flush, built mirrored); puffy and outlined
  styles on request (face-up); figurines on request (rounded 3D front, flat back by default).
  One solid part per design.
- Every output ships with a preview and a list of fixes.
- Drawings stay private: no network calls while processing, never commit photos or outputs
  (`.gitignore` covers `photos/`, `input/`, `output/`, images, 3MF and STL), never print.
- Fit-critical numbers come from `config.yaml` `fit:` and are set only from test prints.
  Each has a `tested` flag. Warn Allen before using an untested value for real pieces.

## Where things stand (update this when it changes)

Every product builds; nothing is printed and measured yet. Waiting on Allen:

- **Fit test** (`output/fit-test`, printed 2026-11-10). Recorded on 2026-11-11: clip pocket
  piece 1 = 11.2 mm, keyring hole piece 4 = 4.5 mm, switch hole piece 10 = 13.9 mm, keycap
  socket piece 13 = 0.10 mm (all four the tightest candidate, so if any feels loose in real
  pieces, add tighter candidates), necklace loop piece 17 = 3.5 mm. 2026-11-14: earring
  jump-ring hole piece 9 = 1.8 mm (Allen printed the earring test plate). Every fit group is
  now tested except the creatures' flexi joint gap (pieces 19-22).
- **Printed and good (2026-11-11):** the cup-style clicker (printed with the full-height ring
  post; the short 45-degree tab is newer and not printed yet) and Alison's pendant with the
  rejoined yellow straw. The kids love the figurine shape ("super puffy"); keep all shapes.
  **2026-11-13:** the shark duck flexi (Bambu's joint, 3 strips): "it works well"; a fridge
  magnet (glued magnet): works; filling a line drawing's areas with Bambu Studio's fill tool:
  works as long as the areas are enclosed.
  **2026-11-14:** the thumbs-up earrings (face-down, 10 x 17 mm, gaps 0.6-1.5 mm): Bambu Studio's
  default **Classic** wall generator left holes in the narrow gaps on the face; **Arachne** fixed most of
  them (his bee charm too). A print with **Elephant foot compensation** 0 and a 0.42 mm **Initial layer**
  line together came out worse (seams between every first-layer line, even in the wide border: likely the
  thinner line), so keep both at the defaults. The print notes say this. The same earring 1.25 times bigger
  (gaps 1.0-1.9 mm) was not better: wider gaps just get two lines with a dark seam between them, and the
  wide border shows seams too, so the first-layer lines are not fusing; it is not the drawing's size.
  Allen (2026-11-14): keep flat pieces face-down with Arachne, "prob doesnt need to be perfect, its just for a
  kid party". A face-up test plate exists (`output/earring-faceup-test`, one thumbs-up flipped); a flat
  face-up option is parked unless he asks after the party.
- **Poop containers: parked (Allen, 2026-11-13).** His printed duck, filled, showed too little
  poop through the 4 mm diamonds; the windows were made much bigger (see Poop containers), then
  he found one on MakerWorld that can work and parked ours for the future. Don't work on them
  unless he asks; the duck-head turn fix and the bigger windows are not printed.
- **Prints to try (as of 2026-11-14):** a figurine clicker (separate glued post, new) and the short
  sloped ring tab.
- **Flexi, two separate things (Allen, 2026-11-13; spec section 5):**
  - **Flexi (built 2026-11-13; the shark duck printed and works well):** a product of its own with its own card, like the
    keychain (Allen: not a tick box). The kid's drawing becomes a flat toy 80 mm long (drawn
    at the usual card scale, made 1.5 times bigger; a smaller drawing is made bigger to 80 mm BEFORE the print fixes, so a tiny face keeps its shape; colors
    are still read at the card's own scale), 7 mm thick, cut into strips at least 9 mm
    tall, printed flat and already linked. The joint is Bambu MakerLab's Flexi joint, copied size
    for size from Lawk3t's Pusheen Cat Flexi Toy (CC0) that Allen uploaded ("lets do the joint
    like this"): strips 1.5 mm apart, a 5.4 mm tab from the strip above in a 7.0 mm notch of the
    strip below, a 2.8 mm pin across the notch through a round tunnel in the tab, 0.47 mm all
    around. It holds in every direction and slides 0.8 mm along the pin. Proven, so no fit test
    (Allen: don't test or reinvent joints). Cuts keep the face whole: never through a kept dot, a
    small round mark or a small closed mark (ring eyes, teeth); cut heights are chosen together,
    with fewer strips if that is what it takes (only feature crossings count toward that, not plain ink, so
    colored-in drawings keep their strips), and a cut that would leave a loose bit is refused. If a cut
    still lands on a face, rerun that card with `--keep-whole flexi-01=0-40` (no cuts in the top 40%). Also
    check arms and wings in the preview: a cut across the tip of an arm leaves the tip on the next strip
    (Areen's bunny, printed 2026-11-15: "the tip of it was free flowing and the left over part is sharp");
    move the cut past the arms with `--keep-whole` (her bunny: `30-68`, 2 strips, arms whole). Allen
    preferred 3 strips with the arm moved down: on a copy of the card image the arm was shifted 150 px
    (about 4.5 mm on the flexi) and its two lines rejoined to the body line; only with his say-so. Moving
    the clipped tip to the other strip was tried and dropped (the tip above the cut is a ~1.3 mm sliver). Any card can be made a flexi with
    `--as key-02=flexi`; the shark duck (keychain-3, key-02) gives 3 strips, 4 joints, 49 x 65 mm
    (the joint is too big to fit between its eyes and teeth, so the head is one strip, like the
    Pusheen's). The flexi card is in the normal card set (`cards`; alone: `cards --products
    flexi`): the biggest drawing box, no shape boxes, and a real render of a sample flexi cat with
    "Your drawing becomes a wiggly flexi! Draw it big and tall." Ready for kids (2026-11-13).
  - **Flexi creatures (no drawing):** kids design their own creature by picking a head, body,
    legs, tail and colors; faces come with the heads (a few ready-made expressions). Round on
    both sides, flat belly, the common ring joint (a ring around an upright pin, like his shark
    and MontoyaMaker's kitten; gaps 0.39-0.65 mm). Allen's rules: legs big, each pair wholly on
    one piece; bumping while bending is fine, but pieces must not touch as printed; supports
    are fine where needed ("On build plate only", so they stay out of the joints). Built:
    `creature` (heads cat, bear, bunny, fish; bodies short, regular, long; paws or none; tails
    cat, fin, none; checks) and `creature-library` (code in `creature.py`). Parts may be borrowed from free downloads Allen
    picks (cut at a solid spot, given our joint end; never in git; Creative Commons preferred,
    MakerWorld's Standard license is personal printing only). I cannot reach MakerWorld,
    Printables, Thingiverse or Etsy. Painting a drawn face (`creature --face`) works but is not
    used by the card. The first cat is on Allen's printer; the ring-joint test plate
    (`fit-test --only flexi_joint_gap`, pieces 19-22) waits on his number. Next: ready-made
    faces and the creature card.
- **Laminated reusable cards (2026-11-13):** Allen will try one laminated card with dry-erase
  markers (draw, scan, wipe, draw, scan) to check glare and ghost marks. After his scans: card
  wording, a glare check, and duplicate names past `-z` (`--no-pencil` exists now, for ghost marks).
- **Open question for Allen:** his switch's length from the plate ledge to the pin tips (to
  trim the clicker by about 1.5 mm).
- **Party: 2026-11-14 or 15, 5:30-8 pm** (Allen, 2026-11-13: "get what we have ready"; creatures keep
  developing after). Plan: printer tour, then cards (keychain for dad, necklace for mom, then 1-3 for
  themselves), dinner while printing, done before they go home. Scan and upload the gift cards
  first so printing starts early; reply fast with plates, maps and notes. Party cards: `cards --count 1 --products hair_clip keychain pendant magnet_figure clicker
  flexi earrings --out output/party-cards`. Rehearsal on every real scan so far: 23 pieces, 4
  plates, about a minute, no problems. Number of kids not set. AMS slots are left empty on purpose: Allen
  changes spools at will and assigns colors in Bambu Studio.
- **Other models (not from cards):** one line each here; the full story of each (Allen's words, sizes, fixes, what
  printed) is in `docs/projects.md`. Read a model's entry there before changing it, and add to it when it changes.
  Each tool writes `output/<name>/`. Print files for Allen's Bambu Lab X2D need `--template <his X2D project .3mf>`
  (his Taipei stand upload, `taipei101-2-plinth_1.3mf`, or the Taipei lamp project `taipei101-lamp-2-plates.3mf`, sent
  2026-12-12, which carries the lamp's title: pass `metadata=` for a new model's own; a new session asks him to upload
  one again) and are written by `tools/bambu_project.py` (2 plates in one file, settings set on the objects; he opens
  them with File > Open Project).
  - Treasure chest (`tools/treasure_chest.py`, his daughter's design): Allen started printing it 2026-11-21.
  - Second treasure box (`tools/treasure_box.py`): box printed fine; the lid came loose overnight, now a 45-degree foot
    and a brim; not reprinted.
  - Star tree topper with names (`tools/star_topper.py`): not printed.
  - Thanksgiving 2026: turkey crowns (`turkey_crown.py`, `turkey_crown_3d.py`, and `turkey_trophy_crown.py` from his
    MakerWorld downloads, the one he picked), turkey scepter (`turkey_scepter.py`, from a download), coloring guide
    for the printed crown and scepter, trophies (`golden_drumstick.py`, `thanksgiving_trophies.py`: mock-ups only),
    cup award plates (`cup_awards.py`, from a download) and medals (`medals.py`; his picks in `output/medals-picked/`).
  - Astoria Column (`tools/astoria_column.py`): printed 2026-11-30, shape good, mural too fine to read; a paper wrap
    (PDF) and a deeper `--style landmarks` test piece wait on him.
  - Astoria-Megler Bridge (`tools/astoria_bridge.py`): mock-up only.
  - Mount Hood night light (`tools/mount_hood_light.py`): print files; not printed.
  - Taipei 101 lamp (`tools/taipei101_lamp.py`; his colors file `tools/taipei101_allen_file.py`): printed, works; the
    socket and the flush 6 mm gold letters worked (2026-12-05). Gift box (`tools/taipei101_gift_box.py`): printed (the
    tray warped once: brim and wider border fixed it). Instruction card (`tools/taipei101_instructions.py`). MakerWorld
    pack (`tools/makerworld_pack.py`, text in `docs/makerworld/`): not uploaded yet.
  - Cranbrook tower lamp (`tools/cranbrook_tower_lamp.py`), gifts for Allen's classmates: white PLA print file; no
    names on the stands (Allen dropped them 2026-12-08: every lamp is the plain file); not printed.
  - Cranbrook keepsake box (`tools/cranbrook_gift_box.py`, emblems traced in `tools/cranbrook_emblems.py`): Allen
    picked `--lid archer --archer solid` in gold (2026-12-08); that file is handed over; not printed.
  - Cathedral of Learning lamp (`tools/cathedral_of_learning_lamp.py`): tower printing from 2026-12-06 (about 22 h);
    the base plate's first try failed at the porch, now with a brim, not reprinted; MakerWorld text ready
    (`docs/makerworld/`), to publish after his print.
  - Trimmer tip drying stand (`tools/trimmer_stand.py`): not printed.
  - Paint palette for a friend (`tools/paint_palette.py`, twist-lock lid): not printed.
  - Pop lids (`tools/pop_lid.py`): cup-lid fidget toys whose buttons click down and stay (the click of the bubble
    toy he uploaded); five designs shown to him 2026-12-08 (soda, smiley, ladybug, cookie, clock) and a two-button
    test piece handed over; waiting on his pick and on how the test piece clicks. Not printed. 2026-12-09: `soda-cup`,
    the soda lid that snaps onto a real cup (`--cup <mm across the top> --cup-rim <mm rolled edge>`), shown for a 90 mm
    cup with a fit ring; waiting on his cup's two measurements (90 and 3 mm are my guess, not his cup).
  - Battle disc game (`battle-discs/`, a flicking game; its own `CLAUDE.md` brief and `PROGRESS.md` log, read those
    first): job 1 printed 2026-12-12 (all far too flat; his design update is in the brief); job 2, band and top test
    pieces (`make_test_pieces.py --job 2 --template ...`, code in `job2.py`), one 3MF with two plates plus the STLs,
    printed 2026-12-12; plug 11.88 mm from the tiles, 11.85 after play (11.88 too tight), cat tops' plug 11.88 x 3.2 mm (tested: the plug test plate `plug_test.py`, printed upright like the tops, his pick C; a 3.2 mm plug reaches the hole's tighter band end); final bases (`--set bases`): job 3's four; Allen glued tops to bases (still loose, 2026-12-13); named Flick Clash 彈指之鬥 (2026-12-13); storage box: his own MakerWorld slide-lid box (120 x 105 x 30 mm outside, divider built in; his file not in git) with my lid art (`box_lid.py`: the name and two cat-cats inlaid flush), not printed; a team fits one side only laid in (23 of 24 mm), not tossed; pieces bumped instead of going over; MakerWorld set (2026-12-14): `makerworld_set.py` (one file, 4 plates: a team's tops, its 7 bases, box, lid; plates 1-2 once per team; text `docs/makerworld/flick-clash.txt`, pack `makerworld_pack.py --model flick-clash`) and a 6-page game manual (`manual.py`: one cat each on the table, the rest on standby; more players; house rules; a nostalgic page) and an as-printed version of his coloured-team photo (`as_printed_photo.py`: each top matched to its print file), not uploaded; the MakerWorld box is our own (`own_box.py`, his box's size and look, his lid's 0.2 mm play; his customizer box may not be shareable; no supports: the lid is flat-topped and prints face down), not printed. Job 3 (`--set job3`): his four
    outline bases (round, hexagon, star, flower; `outline_bases.py`), one height, no walls (every base the 0.3 mm
    rim, so the 2.6 mm lift: R7, H6, S7, F8; hexagon and star pointed), and C1 and C5 with the 11.88 plug; printing 2026-12-12. Tops: two sets (the cat army, one inspired by
    Chinese chess); cat tops cut out of his own concept art (`cat_tops.py`, the PDF not in git), weapons moved out; printable tops in two colours (`cat_tops_3d.py`, one 3MF plate, after his notes: staff in the
    paw, striped tails, scales, horn lines, plain wall with dots; 1.6 mm tall, his ask, smoothed lines) handed over 2026-12-12, not printed. Allen wants lean handovers: the files and a short
    note, only failing checks mentioned.
  - Lucky goat (`tools/lucky_goat.py`, from a download): the back's 福 now reads the right way; two halves that print flat
    with no supports and are glued, plus the one-piece file; not printed.
  - Penguin keychains for a friend (`tools/business_penguin.py`, from photos of the friend's plushes; `--who business`, gray with a
    tie, or `pink`, with a scarf and a snowflake): both printed well (2026-12-25; the first try, By object with no
    prime tower, had a bad tie). His own file with his colors: `tools/penguins_allen_file.py <his file>`. Almost surely
    Koupen-chan, a licensed character: gifts only; for MakerWorld, our own penguin design (offered 2026-12-25, he said never mind).
  - Two trophies with name plaques (`tools/trophy_print_files.py <his .3mf>`; designed in another chat): settings only, two
    files (trophies, plaques), handed over 2026-12-31; Bambu Studio then asked for supports (the heart's tip started in
    the air), so a small slope went under the tips; `--name <name> --font <Poppins 700>`
    puts a name on top of both plaques (his ask, handed over 2026-12-31); `--awards "A|B|C" ...` makes more small trophies
    with their plaques as bullet lists (four of them, one plate of trophies, one of all six plaques); not printed.
- **Shared numbers for lamps (measured or printed):** Allen's LED puck light (LED Lamp Kit 001, 3DZWMAN, RGB) is 59.0 mm
  across, 7.9 mm thick, cable out of the back at the edge; a pocket 0.4 mm bigger all round and 0.6 mm deeper fits it
  (tested on the Taipei stand). His LED tea lights: 35.7 mm across, 33.3 mm tall to the flame tip. His remote: 84.4 x
  51.3 x 6.4 mm. A square socket with a 0.20 mm gap and crush ribs biting 0.10 mm held the Taipei tower well (tested
  2026-12-05); other socket shapes with the same numbers are untested.
- **Lessons from the printed models (apply to new ones):**
  - Check every piece before handing it over: one closed solid, no islands, no thin starts
    (`taipei101_gift_box.thin_starts`: a slope that starts as a knife edge on the plate is left out by the slicer, so
    the layer above starts in the air), nothing past about 60 degrees without support. Raised emblems on a wall too: a
    1.4 mm heart tip starting in the air made Bambu Studio ask for supports on a 146 mm trophy. Its rule (`PrintObject.cpp`
    `is_support_necessary`): any spot with nothing under it, or a reach over 6 mm. Run that before handing over.
  - Big flat pieces and tall thin ones get an 8 mm outer brim set on the object (the Taipei tray warped; the treasure
    box lid came loose; the Cathedral base's first layer was thin strips).
  - Words and pictures in a second color: build them in, inlaid flush (letters 6 mm deep on stands, 0.6 mm in lids
    printed face down); raised letters on a piece printed upside down start in the air and tear off. Arachne walls
    for anything thin.
  - Small colored pieces on a round body: a plug 2.5 mm deep that is wider inside than on the surface (`root` in
    `business_penguin.py`), with as many walls as the plug is deep. In a file Allen sends back, check every part's spool:
    PETG does not stick to PLA.
  - Many colors need the prime tower, and Bambu Studio leaves it out (box still ticked) when **Print sequence** is **By
    object** (Allen's penguins, 2026-12-24). For fewer color changes, tell him a plate per piece, By layer, never By object.
  - Hollow lamp shells: ceilings at 45 degrees, 8 walls so no infill shows in the ledges, windows to a 0.45 mm skin in
    white PLA, the floor open in the middle.
  - Two plates in one 3MF need his template: without its project settings Bambu Studio opened everything on one
    plate (battle discs job 2, 2026-12-12). No template: one file per plate.
  - Without a template, settings on the pieces survive **File > Open Project** but not an import as geometry only (read in
    Bambu Studio's `Plater.cpp`, 2026-12-31). Tell him which preset to pick at the top.
  - X2D speed: the **Main** nozzle prints 200 mm/s outer walls, the **Auxiliary** one 50 mm/s with a tenth of the
    acceleration (Bambu's 0.20 Standard preset). A trophy cup: 2 h 50 min on Main, 5 h 10 min on Auxiliary. For few color
    changes, have him put every color on Main (**Custom Mode** in the filament grouping), since the filament-saving mode may split them.
  - 100% infill is rarely worth it: 4 walls already fill a wall up to about 3 mm thick; put the time into thinner layers.
  - My print-time guesses run low (Cathedral tower: I guessed 8-10 h, Bambu Studio said 22 h). Slice with PrusaSlicer
    here (`apt install prusa-slicer`, Bambu-like speeds) or say "my guess" and let Bambu Studio give the real number.
  - Downloaded models keep their license (MakerWorld's Standard license is personal printing only), never in git.
    School logos are fine for gifts, not for MakerWorld.
- **Mock-up pictures:** `node tools/render3d/render.mjs <mockup.glb> <out.png> [az] [el] [w] [h] [focus]` renders a
  GLB the tools write (run `npm install` in `tools/render3d` once per session); `python tools/picture_sheet.py out.png
  "Title" a.png "Caption" b.png "Caption"` puts pictures side by side with captions. Line drawings for instruction
  sheets: `tools/line_drawing.py` (with `tools/lineart/`, also `npm install` once).
- Uploaded scans and downloaded models are not in git (private). A new session that needs
  them asks Allen to upload again (the duck model: `screw-top ... --cut 50`).

## Setup in a fresh session

The cloud environment's setup script may already have installed the packages; if
`python -c "import manifold3d, cv2, pymupdf"` works, skip the install (a clean one takes
about 4 minutes).

```bash
pip install -r requirements.txt
```

Run `python -m pytest -q` (about 2.5 minutes; about 14 in a slow container) only after changing code, never before
processing an upload. For mock-up pictures and line drawings, once per session:

```bash
(cd tools/render3d && npm install) && (cd tools/lineart && npm install)
```

## Speed: Allen waits on every upload

The tool itself takes about 4 seconds per run plus 2.5 seconds per card (30 cards: about
a minute and a half). Allen's wait is everything else, so on an upload:

1. Run it, show the contact sheet, hand over the plates and print notes. That is the reply.
2. If you spot a bug, say so in one line and fix it after the handover, unless it makes a
   piece wrong to print (then hold that card only and hand over the rest).
3. Ask him to scan all cards into one Notes PDF (one page per card) and upload once.

## When Allen uploads photos or images

Put the uploads in a folder (not in git), then read the kids' names first (a few seconds):

```bash
python -m charm_maker names <folder or files> --out output/<batch-name>
```

Look at `output/<batch-name>/names.png` (each card's handwritten name line) and run with
the names you read, so every piece is named after its kid (`keychain-jack`, `clip-mia`;
a second one is `keychain-jack-2`; a blank or unreadable name keeps the card number):

```bash
python -m charm_maker run <folder or files> --out output/<batch-name> --names key-01=Jack clip-02=Mia
```

1. Run the pipeline on all of them. Do not ask which product if the cards say it.
   For a drawing without card markers, pass `--product <key>` (keys are in `config.yaml`).
2. Show the contact sheet. In plain words, list the fixes and anything you were unsure of,
   including any name you could not read (the contact sheet shows the handwriting beside it).
3. Ask only if a card is unreadable. Do not ask about colors: every distinct ink color is
   its own named part in the 3MF (never merged, up to `max_ink_colors` 8), and Allen assigns
   spools in Bambu Studio. If loaded slots are in config, parts start on the nearest loaded
   spool as a head start. One exception (Allen, 2026-11-11): when a drawing has more colors
   than the AMS has slots (the `check:` line "more than the 4 AMS slots"), hand the rest over
   and ask him which colors should share a spool for that piece.
4. Hand over the plate files (as downloads in a cloud session) and say, for each plate,
   which filament goes in which AMS slot, the layer height and the plate type.
5. Remind him of finishing steps only when they apply: glue (clip pads, stud posts, magnets
   on the flat back of figures, the separate post into a shaped clicker keycap), split rings
   (keychains), a 4 mm jump ring then the hook (earrings), the chain straight through the loop
   (pendants), switch insertion (clickers).

When Allen says he swapped a spool ("pink is in slot 3 now"): run
`python -m charm_maker load 3 "Pink PLA"` (add `--color "#RRGGBB"` for a spool not in
`filaments:`; `load 3 empty` for an empty slot) and commit `config.yaml`, because cloud
sessions start fresh and the slots only survive in git.

Products that build today, for anyone: hair clip, keychain, necklace pendant, magnet
figure (a fridge magnet: flat back, glued magnet; Allen, 2026-11-13: no stand, so the card has no
"stand here" line; only the stand was ever printed, in the fit test), clicker keychain, flexi (the drawing in wiggly strips), and earrings for adults (one drawing makes a
mirror-image pair, a small top tab with a front-to-back hole for Allen's 4 mm jump rings, or `style: stud` for a flat back). A drawing without card markers needs
`--product`.

Clicker (Allen's switch: MX-style blue clicky, photo 2026-11-10): clickers are always flat (Allen,
2026-11-15: "The clicker should all be flat"; `products.clicker.always_style: flat`: the clicker card has no shape boxes, a shape ticked on
an older clicker card is not read, a command-line `--style` for that card still wins). Each clicker card gives two
pieces. The keycap `click-NN` is the drawing as a flat charm with a 5.5 mm post and cross socket
on the back, filled out behind to at least the switch's 15.6 mm square, printed face-down with
the charms. A shaped keycap (puffy, raised lines, figurine: only with `--style` for that card)
prints face-up, so its post is a third piece `click-NN-post` (prints standing, socket up) that
Allen glues into a round dent in the keycap's back. The case `click-NN-case` is a cup (Allen, after the first print on
2026-11-11: the switch showed and the keycap floated over a gap): the switch snaps into a plate
at the bottom of an opening shaped like the keycap, the keycap sits in that opening (0.6 mm
clearance, face 1.5 mm above the rim) and presses down into it, so nothing of the switch shows.
Below the plate a hollow for the switch body and pins and a floor with a push-out hole; a short
ring tab (about 9.5 mm tall, Allen: not the whole height) halfway up the side, its hole running
left to right (the ring hangs beside the case, so it sits flat on a table). About 25 mm tall plus
the keycap (the switch needs that height); printed upright on the same plate as the charms (Allen,
2026-11-14; at their 0.12 mm, slower than the 0.2 mm it gets on its own plate with `--separate-plates`) in one
filament, no supports: the tab's underside slopes back to the wall at 45 degrees (Allen: with
tree supports on, Bambu Studio also filled the hollow inside the case; `ring_tab_supports: true`
gives the tab a flat underside on supports instead). The clicker card has a "cover the square" guide (16 mm keycap) in a 40 mm drawing box
(Allen: a minimum, but a large maximum); a smaller drawing is scaled up to 16 mm across (never
past 40 mm), with a note (Allen, 2026-11-12: kids don't think in sizes, hair clips shrink
anyway). "Keep its size, more border" is `products.clicker.small_drawing: border` (a config copy). Clicker cards printed before 2026-11-10's 40 mm box must be reprinted
(their drawing box is smaller). The keycap post sits at the drawing's
balance point, or as near it as fits. Both use
the fit-test values (`switch_cutout`, `stem_socket_clearance`, `keyring_hole_diameter`). The
case preview shows the clicker assembled. `glue_on_fallback: true` under `products.clicker`
makes a plain charm to glue onto a store-bought blank keycap instead.

Coloring is optional (Allen, 2026-11-13): the cards say "Draw big and bold", "Close the lines",
"Color it in, or we will" (`cards.kids_color: optional`; `yes` brings back "Use the colors in the
printer ... Color it in", `no` says "Use a black marker"). A colored drawing works as always (every
color its own part). A line drawing comes out as its lines plus white areas, and Allen fills the
areas in Bambu Studio with the color-painting fill tool (no separate parts needed: the lines keep
the fill in). Flat pieces print face-down, so he paints them from the bottom view. Tried
2026-11-13: it works as long as the areas are enclosed (hence "Close the lines" on the cards).

Card tick boxes: under the name line, every card except the clicker and the flexi (clickers are always flat since
2026-11-15: their card says "Your drawing becomes a button that clicks!" instead) shows the five shapes, each
with a real render of a sample heart, and a tick box: Flat, Puffy, Raised lines, Puffy + lines,
Figurine. A "neat lines" box beside the name turns on tidy. The run reads the ticks itself and
says so in the fixes ("shape ticked on the card: Puffy"); no tick means flat; two ticks use the
stronger mark with a `check:` line. Cards printed before the boxes still read (no ticks).

Shape styles from the command line: `--style puffy` (or `outlined`, `puffy-outlined`, `flat`)
for every card in a run, or per card with `--style clip-03=puffy`; repeat the flag for several
cards. Order: a style named for that card, then the card's tick, then a style for every card,
then flat. "Make card 3 puffy with a raised outline" is `--style clip-03=puffy-outlined`.
A second copy of a card number in one batch is named `-b` (`clip-01-b`); per-card flags
(`--style`, `--tidy`, `--figurine-back`, `--figurine-base`, `--names`, `--map`, `--no-dots`, `--scale`) take that exact
card name too, even when the piece is named after the kid. To let
Allen try the styles on one print, give each charm a different style (two per style).
Flat pieces are built mirrored on purpose (they print face-down); shaped ones are not.

Tidy: the card's "neat lines" box, `--tidy` for every card, or `--tidy clip-03` for one (repeat for more). "Tidy card 3"
or "make them all tidy" means this. It redraws the outline color's strokes at one even
thickness with smooth edges; dots, blobs and colored-in areas keep their shape, other colors
only get smooth edges. Off by default; it works with any shape style. Never an AI redraw.

Eyes and small dots (Allen, 2026-11-12): small round dots are kept (eyes, wing dots), stay round,
and a pair of eyes is made the same shape and size; they are circled in blue on the preview and
listed in the fixes. A pencil speck looks exactly like a dot, so if a drawing gets dots it does not
have (test drive 4's rainbow has no face), run again with `--no-dots <card>` (repeat for more, or
`--no-dots` for all). Decided by shape and position only, never by how dark the ink is.
Pencil drafts (Allen, 2026-11-14: kids may draft in pencil and erase before the marker): pencil is read on
purpose (test drive 4 was drawn in pencil). A well-erased line is too faint to read; one still clearly
visible after erasing reads as a line and prints. Look for stray lines on the contact sheet; if a card has
one, run again with `--no-pencil <card>` (repeat for more, or `--no-pencil` for all): only the marker is read.
Separate marks drawn around the drawing get joined to it with base-color bridges ("N separate pieces
joined"); when Allen says they are nothing (Areen's cat clicker, 2026-11-15), run again with
`--drop-strays <card>`: only the biggest piece is kept, with everything inside its outline.
Very light pencil (Avery's giraffe, 2026-11-15) comes back as broken dashes: `--light-pencil <card>` reads
it whole (`reader.light_ink_value_max` 0.80 instead of 0.60 for that card).
Several uploads together (Allen at the party, 2026-11-15: "I'll need all of them together, can split into a
few different plates, and give me the ETAs"): copy the PDFs into one folder, run `names` on it (the cards
renumber: key-01, key-01-b, ...), redo every per-card fix under the new card names, and use
`--separate-plates`: flat pieces, flexis and clicker cases each get plates of their own, so the quick flat
pieces come off first; give each plate's rough time.
A drawing too small for its details (the butterfly's 4 mm face: its U-shaped smile filled in at the
1 mm line width) can be made bigger: `--scale fig-01=1.5` (before the print fixes, so lines and
gaps grow too; `--scale 1.5` for every card). Allen said yes to 1.5 for that butterfly. Colors are read at the
drawn size (read 3.9 times bigger, a pen line split into a black middle and a gray edge: Alison's dog, 2026-11-15).
Several drawings on one card, each its own piece (Alison, 2026-11-15: "Make each drawing into individual key
chains"): `python tools/split_card.py <card.pdf> photos/<batch>/cards` writes one card copy per drawing (the
others painted over in paper color; eyes, mouths and nearby loose marks stay with their drawing) and prints a
`--scale` for each copy that makes it about 40 mm (`--target`); then `names` and `run` on that folder with
those scales. Her eight doodles were 10-18 mm at the card's scale and became 40-52 mm keychains, one plate.
Ring eyes and little closed shapes (a beak, a small heart) keep the white inside them, widened
to 0.4 mm where she drew a hairline (the bird hair clip, 2026-11-12), so they no longer print as
black blobs; the fixes say "small hole(s) inside little closed marks kept".

Figurines: `--style figurine` (or `--style fig-02=figurine`) rounds the drawing's front like a
balloon, thick where the drawing is wide. By default the back stays **flat**, so it is still the
card's product at the card's size (clip pad, glued magnet, ring tab, loop all work) and it prints
back-down with no supports, on the normal plates. The dome is capped per product
(`figurine.flat_back_max_dome`, e.g. 5 mm on hair clips). A round back makes a standalone 60 mm
figure instead (the card's ring, clip or loop is dropped): `--figurine-back fig-02=blank` (plain
back, for characters) or `=mirror` (front colors on the back too). Round-back figures stand on a
flat-cut bottom; `--figurine-base fig-02=disc` adds a round stand, `none` keeps it round. They
go on their own plates with tree supports on and 0.16 mm layers (never with the charms and cases:
supports on a shared plate also filled the hollow in Allen's clicker case).

Optional extras, only when Allen asks: the marker calibration card (`calibrate`), strict
color checking (`run --ask-colors`, which stops with `QUESTION.md` and exit code 2), swap
plates (`--off-palette swap`), and the filament chip plate (`chips`).

## Commands that exist today

| Task | Command |
| --- | --- |
| Record a spool in a slot | `python -m charm_maker load <slot> "<spool>" [--color "#RRGGBB"]` |
| Show slots and calibration | `python -m charm_maker slots` |
| Print the cards | `python -m charm_maker cards` (blank cards, plus calibration if slots are loaded; `--half-drawn` adds pre-set outlines, which Allen said he does not need) |
| One card of each type | `python -m charm_maker cards --count 1 --out output/cards-one-each` (7 pages; Allen can print a page as often as he likes: repeats read as `key-01`, `key-01-b`, and pieces are named after the kid anyway) |
| Read a calibration scan | `python -m charm_maker calibrate <scan>` |
| Chip plate (printer tour) | `python -m charm_maker chips` (writes `output/chips/`) |
| Kids' names first | `python -m charm_maker names photos/ --out output/<batch>` (writes `names.png`) |
| Photos to plates | `python -m charm_maker run photos/ --out output/<batch> [--names key-01=Jack ...]` |
| Ignore an erased pencil draft | add `--no-pencil key-03` to `run` (repeat for more cards; alone, every card) |
| Leave out stray marks around a drawing | add `--drop-strays click-01-c` to `run`: only the main drawing (everything inside its outline stays) |
| One piece bigger than drawn | add `--scale fig-01=1.5` to `run` (any factor from 0.25 to 4; repeat for more cards) |
| Each drawing on a card its own piece | `python tools/split_card.py <card> photos/<batch>/cards` (prints the `--scale` flags) |
| Clicker cases on their own plate | add `--separate-plates` to `run` (the default puts the cases with the charms, as many plates as the bed needs; `printer.one_plate` in config; round-back figurines always get their own plate) |
| Quick plate (when Allen asks) | add `--quick key-03 ear-01` to `run`: those cards also on a quick plate; the run lists what to delete from the kids' plates |
| A plate per kid | add `--per-kid` to `run` (default: everything on one plate) |
| Just some pieces | add `--only mia key-03` to `run`: only those kids (by the name read) or cards |
| Build the fit-test plate | `python -m charm_maker fit-test` (writes `output/fit-test/`) |
| Flexi joint test plate | `python -m charm_maker fit-test --only flexi_joint_gap --out output/fit-test-flexi` (pieces 19-22) |
| Make a card into another product | add `--as key-02=flexi` to `run` (repeat for more cards) |
| Keep a flexi's face whole | add `--keep-whole flexi-01=0-40` to `run`: no cuts in that band (percent from the top) |
| A flexi creature from the parts | `python -m charm_maker creature --head cat --body regular --legs paws --tail cat --name mia` |
| Picture of every creature part | `python -m charm_maker creature-library` (writes `output/creature-library/`) |
| Reprint one fit-test group | `python -m charm_maker fit-test --only earring_hole_diameter --out output/fit-test-earrings` |
| Record fit results | `python -m charm_maker fit-results <piece numbers>` |
| Build only the stand | `python -m charm_maker stand` |
| Test-drive pack | `python -m charm_maker test-drive` |
| Poop containers | `python -m charm_maker poop-containers [--kinds ...] [--sizes ...]` |
| Screw top for a downloaded model | `python -m charm_maker screw-top <model> --cut <mm> [--scale 1.15]` |
| Tests | `python -m pytest -q` |

## When Allen reports fit-test results

He will say something like "clip 2, keyring 5, earring 8, switch 11, stem 14, necklace 17".
Run `python -m charm_maker fit-results 2 5 8 11 14 17`, show him the changed lines of
`config.yaml`, commit, and move to the next milestone. If a group had no fit, add new
candidates to that group's `candidates` in `config.yaml`, rebuild the plate, and send only
the new coupons (one small plate).

Piece numbers map to groups in config order: 1-3 clip pocket, 4-6 keyring hole,
7-9 earring jump-ring hole (small top tab, front to back), 10-12 switch housing (cutout in the lid), 13-15 stem socket,
16-18 necklace loop (sideways hole), 19-22 flexi joint gap (a block with a swinging arm; he may say "joint 20").

## Reading the results

- `contact-sheet.png`: every design, actual size and zoomed, with its fixes. Show this first.
- `designs/<card>-preview.png`: the same per design, plus the name crop from the card.
- `designs/<card>.json`: sizes, filament per part, fixes and warnings, for your own checks.
- `PRINT_NOTES.md`: filament per AMS slot for each plate, layer height, plate type, finishing.
- `plates/<kids-and-pieces>.3mf` and `...-map.png`: everything from an upload on one plate, clicker cases
  included (Allen, 2026-11-15 at the party: "I need everything on one plate, its becoming too many files
  for me to keep track"; a second plate only when the bed is full), named after the kids and what they
  made: `alison-clicker-earrings_madison-necklace.3mf` (past about 80 letters `_and-3-more`). Bambu Studio
  shows the same name on the plate. Round-back figurines get a `-figurines` plate (supports);
  `--separate-plates` gives clicker cases a `-clicker-cases` plate; `--per-kid` gives each kid a plate
  (his 2026-11-14 wish, since replaced). Two plates in one run never share a name (`-2`). The
  map is who's who, each piece's name where it sits on the plate (send it with the plate; it stops
  matching if Allen presses Arrange).
- **Quick plate, only when Allen asks** ("when I ask give the quick one for each on a separate plate and
  tell me which one I need to take out from the main plate"). Never pick for him: kids choose when
  times are close ("if they r close, I will give kids the choice"). When he names the pieces, run the
  same upload again with `--quick <cards>` (cards from the quickest-first list) to a new folder: the
  main plate comes out the same as before and a `quick_<kids-and-pieces>.3mf` plate is added; send
  only the quick plate and its map, and pass on the run's "take these out" lines (which piece to delete
  from the main plate in Bambu Studio, so nothing prints twice).
- Rough print times (Allen, 2026-11-14: "estimate the time ... which each kid's print would be the
  fastest"): the run prints "quickest first", each kid's pieces with rough minutes of printing (a
  clicker counts with its case, earrings as a pair), and each plate's rough total and color changes;
  `PRINT_NOTES.md` has both. The model (`printtime.py`, `print_time:` in config) counts plastic, a
  floor per layer and AMS color changes (1.5 min each), so flat one-color pieces are quickest and
  multicolor figurines and puffy pieces slowest. It ranks well; the minutes are a guess (Allen,
  2026-11-14: "an estimate in terms of time will be fine", so no calibration needed; tune `print_time`
  only if he gives Bambu Studio's time for a plate). Long ones read "1 h 10 min". Pieces within 5 minutes (or a quarter)
  of a kid's quickest are marked "close: let Jack pick".
- `names.png`: from the `names` step, each card's name line.
- `QUESTION.md`: only in strict mode (`--ask-colors`), written instead of plates.
- Any `check:` line in the run output means something Allen should look at: an untested fit
  value, a color that starts on a spool that doesn't really match, two colors starting on
  the same spool, more than 3 ink colors, fewer than 4 markers found, a renamed duplicate, a
  drawn color too small to print as its own color (it prints in its neighbor's color).

Filament overrides in plain words ("card 3's pink should be Magenta") become
`--map "clip-03 pink=Magenta"`; run again. Names are matched against the loaded spools
first, then `filaments:` (the spools Allen owns). A spool that isn't loaded means a swap
plate, and the print notes say what goes in and out of which slot.

## Handing files over

In a cloud session, send every `output/.../plates/*.3mf` (not the `-plain` copies), the plate maps,
the contact sheet and `PRINT_NOTES.md` with the file tool, and name each plate in the reply (a clicker's
case is on the same plate as the charms unless `--separate-plates`). For the printer tour, send `output/chips/filament-chips.3mf` and `CHIPS.md`. Tell Allen: Bambu Studio, **File > Import > Import 3MF/STL/STEP/SVG/OBJ/AMF...**,
pick the file, choose **Load geometry only** if asked.

## Test drive

`python -m charm_maker test-drive` writes `output/test-drive/test-drive-pack.pdf`: a parent
page (print at Actual size, markers, what to draw on each card, how to scan with iPhone
Notes, what to look for) and six blank cards: hair clip 01 and 02, keychain 01 and 02,
magnet figure 01, necklace pendant 01. When Allen uploads
the scan and says "test drive", run it like any batch (with `--style` for any shapes she picked:
the parent page offers flat, puffy, raised outline and figurine), show the contact sheet, and ask
what his daughter liked and what looked wrong. Note which problems are real-world ones to
fix (and add a regression test in `tests/test_real_world.py`).

## Poop containers (party favors, parked 2026-11-13)

See-through containers kids fill with printer poop and twist shut. Everything prints with
no supports and the lid closes in one turn (right-hand thread: clockwise to close). Head lids
(duck, bear, heart) stop facing front: a sloped crown on the jar's rim meets the lid's ceiling
there, and the collar sits just above the body (Allen's first duck turned about 45 degrees past
front, 2026-11-12). The downloaded-model screw top stops the same way: the head sits 0.1 mm over
the flat cut.

```bash
python -m charm_maker poop-containers --kinds jar-round bear heart --sizes medium
```

Windows (Allen, 2026-11-13, after filling his printed duck: the 4 mm diamond holes hid the
poop): tall windows 8 mm wide with 1.8 mm bars and pointed 45-degree tops (no supports), a solid
ring between rows on tall walls, and 10 mm diamond windows straight down through roofs. 40 to 75%
more window than before; `poop_jar.windows: diamonds` brings the old mesh back. The duck's
belly is taller for bigger windows; its sloped back stays mostly solid (little room there).

Kinds: `jar-round`, `jar-hex`, `bear` (bear-head lid), `duck`, `heart`, `star`, `cloud`.
Sizes: `small`, `medium`, `tall`. Each folder has the 3MF (body + lid parts), a preview
with fake poop inside, the print layout and `PRINT_NOTES.md`. The thread clearance
(`poop_jar.thread_clearance`, 0.4 mm) is untested: have Allen print one and try the lid.

To give a downloaded "poop eater" (lattice body, solid head, filled by a print pause) a
twist-off head:

```bash
python -m charm_maker screw-top path/to/model.3mf --cut 50 --name duck
```

`--cut` is the height to split the head off. Pick it from horizontal slices: above where the
lattice wraps the neck and where the head is wide enough for the socket; the tool refuses a
cut that leaves an opening under 18 mm and warns if the head would touch the body while
unscrewing. Downloaded models keep their license: the output is for Allen's own printing.
Never commit it. Sebo3D's duck (MakerWorld, Standard Digital File License) worked at
`--cut 50`: 20 mm opening; its head still needs the original's tree supports for the beak.

## Checking against real drawings

Synthetic test cards are clean; real ones are not. `tools/try_real_drawings.py` places
six real kids' drawings (Meta's Animated Drawings examples, MIT license) onto design cards,
fakes phone photos and leaves them for a normal run. Use it after changing ink, color or
shape code, and look at the contact sheet:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/facebookresearch/animateddrawings /tmp/ad
python tools/try_real_drawings.py /tmp/ad output/real-drawings
python -m charm_maker run output/real-drawings/cards --out output/real-drawings/out
```

Expected: purple figure in purple; candy corn with black eyes, orange and yellow; girl
with eyes and smile in black; pig outline in pink; garlic in blue with a red tongue; bug
in blue, whole (its faint body outline is found since pencil detection). Never commit the outputs.

## Housekeeping

- Record every choice the spec did not settle as one line in `DECISIONS.md`.
- For a model that is not a card: its full story goes in `docs/projects.md`, a one-line status in the list under
  "Other models" above.
- Add to `CHANGELOG.md` at the end of each milestone.
- Commit on the branch the session is given (it was `claude/jolly-keller-ifv0pq`), and open a
  pull request to `main` for Allen to merge; he merges with one button. Never push to `main`.
