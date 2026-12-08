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
- **Treasure chest (2026-11-17, Allen's daughter's own design, not a card):** `python tools/treasure_chest.py
  [--width 120]` writes `output/treasure-chest/`: box + lid on one plate (0.20 mm, no supports, about 230 g), four
  heart gems on another (two snug, two 0.1 mm looser: the gem fit is untested; both heart holes take the same gem,
  so one can sit in the lock and one on top, Allen 2026-11-21). Her labels: C wooden base, planks with
  round holes, D domed lid, A short lock plate, B heart gem that fits in A; read as a heart that locks the lid
  across the seam and otherwise sits in a setting on top. Hinge: printed knuckles with 1.75 mm filament pins,
  stops at about 96 degrees; a back foot rail keeps the open chest from tipping. Allen started printing the chest
  on 2026-11-21 (so its holes are fixed now).
- **Second treasure box (2026-11-22, the other daughter's drawing; Allen: "Don't need to be faithful ... make it
  nicer", the first chest "took a while to print"):** `python tools/treasure_box.py` writes `output/treasure-box-2/`:
  100 x 74 x 94 mm, flat tray lid (about half the plastic of the first chest, whose domed lid was mostly solid),
  her bread cat, two heart-pad paw prints and smiling star with feet raised on the lid top in the box color (Allen:
  "not colored but raised"; the lid prints right side up with 2 thin 0.9 mm dividers inside so its top bridges only ~31 mm, Allen's pick over
  supports;
  `top_style: color` in the script gives the inlaid, upside-down version), puppy hearts, lattice heart, stars and small paws raised in the box
  color on the fronts, an ice cream gem as the lock across the seam (snug + looser), the same filament-pin hinge.
  Light blue box, pink ice cream on its own plate (Allen). No sharp edges (Allen, 2026-11-22): hinge knuckles with
  rounded outlines and bevelled sides, the block behind the lock rounded, rim inner edges bevelled. 2026-11-23: the
  box printed fine; the lid came loose from the plate overnight (spaghetti): it stood on a thin rim (about 560 mm2,
  less after the inner bevel). Now a 45-degree foot inside the lid's rim (about 1,600 mm2 on the plate) plus a brim
  in Bambu Studio (Others, Brim type: Outer and inner brim). Fallback if it still lifts: print the lid upside down
  (top on the plate) with the pictures colored (`top_style: color`) or cut in. Colored front pictures (glued-in pieces) not built. Not printed.
- **Turkey crown (2026-11-25, Allen: "funny but fancy Thanksgiving turkey crown" for a yearly photo):**
  `python tools/turkey_crown.py` writes `output/turkey-crown/`: "King of the Feast", two flat 1.6 mm pieces
  (front 230 x 91 mm, back 170 x 26 mm) that bend round the head, joined at the sides by two hair ties over red
  mushroom buttons (fits kids and grown-ups). Gold crown, raised border and pearls, red domed jewels, faceted
  orange gem; a cartoon turkey medallion (banded tail fan, googly eyes, wattle, its own tiny crown); drumstick, pie,
  pumpkin and corn on the points; GOBBLE GOBBLE on the back. Face-up, colors only in the raised layers (gold,
  brown, orange, red in slots 1-4; about 18 color changes, roughly 2 h, 40 g). Not printed yet.
- **Imperial turkey crown (2026-11-25, from a MakerWorld photo Allen sent as inspiration; our own design):**
  `python tools/turkey_crown_3d.py` writes `output/turkey-crown-3d/`: one piece printed standing, 177 x 177 x 188 mm,
  open band 167 mm inside (sits on top of the head), pearl rows, domed jewels, scrolls, crossed-drumstick crests,
  turkey-feather fleurs, maple leaves, pearl-tipped spikes, four beaded gothic arches (never past 50 degrees from
  upright, so no supports) to an orb, a turkey on a flat platform on top (brown in slot 2: one color change). Brim
  recommended (tall piece on a thin ring). Roughly 5 h, 120 g. Not printed yet.
- **Turkey trophy crown (2026-11-25, Allen's two MakerWorld downloads, Standard Digital File License, never in git;
  he picked this over our own crowns):** `python -I tools/turkey_trophy_crown.py <Crown01.3mf> <turkey_ams.3mf>`
  (`photos/crown-model/`, `photos/turkey-model/`) writes `output/turkey-trophy-crown/`: the low-poly crown, the turkey
  (x1.2) cut flat at the belly with its whole tail fan wrapped round the crown's front (following the crown's
  curve and flare, 1.5 mm into it) under the front point, like a trophy mount (Allen: no plaque needed, "the
  turkey tail fan is important"); 10 low-poly gems in the big bottom triangles. One color, parts crown /
  turkey-trophy / gems for him to color. No supports (beak tip ~3 mm2 in the air). 2026-11-25 later: sits on top of the
  head as is (43 cm round inside; Allen: "as is is fine"); two 5 mm teardrop holes low on the band, opposite, just
  behind the sides (98.6 and 278.6 degrees, between gems) for a chin elastic; the turkey fused in (solid filled in
  behind its whole outline, 12.6 cm3 into the wall, trimmed flush with the crown's real inside), so the parts are now
  crown-with-turkey (one solid) and gems. Allen's Bambu Studio screenshot (from below) still showed a gap behind the
  butt and the lowest tail feathers (they sit in front of the fan's back): the turkey's back half is now pushed
  straight back into the crown (swept 16 mm), head, neck and chest untouched. Not printed yet.
- **Turkey royal scepter (2026-11-25, to go with the trophy crown):** Allen's download, Fran Gaur's SPQR Roman scepter
  (`photos/scepter-models/SPQR_A1mini_0.16.3mf`, Standard Digital File License, never in git), with our own turkey in the
  eagle's place: `python -I tools/turkey_scepter.py <SPQR .3mf>` writes `output/turkey-scepter/mockup.glb` (scepter stacked
  as screwed together, thunderbolts in the plaque's side slots). The turkey: fan 235 mm wide like the eagle's wings (bands,
  gold band, gold pearls), bronze scalloped breast, barred wings, red head with snood and wattle, googly eyes looking
  different ways, a crooked gold crown; flat back, relief like the eagle. No legs (Allen: a weak spot): the body sits on
  a round gold base, its toes peeking out onto it. Allen circled the SPQR plaque and thunderbolts: "make the circular base
  larger and replace the circled red part", so the top piece is cut just above the column's top ring and a 10 cm base sits
  there (45-degree flare from the column, beaded lip and rim, 18 ruby/sapphire/emerald jewels). "Make the tip of each of
  the turkey feather tails into gems too": each back-row feather ends in a jewel in a gold setting (mirrored colors;
  the pearls are gone). "Make the gems like gem shaped hexagonal": every jewel is a hexagonal cut gem (girdle, star facets,
  flat table) in a hexagonal gold setting, the feather-tip ones a little longer along the feather. Allen: the scepter
  need not match the file exactly. Whole scepter about 60 cm, fan 22 cm wide.
  **Print files (2026-11-25, Allen: one color, the kids color it with acrylic markers; "print it in parts if you must";
  "mindful of the time"):** `turkey-scepter-1-turkey.3mf` (the turkey on its back: everything in front of the fan has a
  tapered wall back to the flat back, so no supports; a 24 x 12 x 10 mm tab under the belly; the toes moved onto the
  turkey) and `turkey-scepter-2-shaft.3mf` (the base fused to the top of the column, upside down on the base's flat top,
  plus the original middle and bottom ball as the file prints them). The tab is glued into a slot in the base top
  (0.25 mm gap, untested; pointed slot end, no bridge). 0.24mm Draft, 10% infill, no supports, outer brim on plate 2.
  My rough estimate: 4 h + 7 h (Bambu Studio's is the real one); leaving out the middle saves about 1.5 h (46 cm long).
  Double-checked before printing (Allen: "we only got one shot"): files reloaded closed (the fan is built without color
  bands for the print, which had left 46 non-manifold edges; one edge in the designer's own middle piece remains), no
  spot over air at 45 degrees, one first-layer patch per piece (rim beads moved in: they were 72 loose dots), tab gap
  0.25 mm, screws mesh with no overlap (stack offset corrected 0.1 mm), and the screw holes of the middle and bottom ball
  got a 45-degree roof (flat 18 mm ceilings sat 0.3 mm past the peg tip). Plate 2: 3 walls, 15% infill (the designer's).
  Then Allen: "the turkey only look good straight on especially that thing on its beak" (the walls back to the flat
  back made the snood a fin and the eyes tubes from the side). Now only the neck and head have walls (hidden in the
  fan); eyes, beak, wattle, snood and crown are real 3D. The snood runs from the forehead along the beak, over its tip,
  and rests on the wattle. Still no supports: the eyes start inside the head; overhang specks total about 77 mm2
  (largest 9 mm2, under the crown). Not printed yet.
- **Golden Drumstick trophy (2026-11-26, Allen picked it from my Thanksgiving photo-prop ideas):** `python tools/golden_drumstick.py`
  writes `output/golden-drumstick/mockup.glb`: two-tier walnut base, gold plaque "GOLDEN DRUMSTICK / BIGGEST EATER 2026"
  (raised letters, shrunk to fit), round gold pedestal, a giant gold drumstick the cartoon way (meat down, bone up at
  18 degrees; standing on the bone with the knob down looked wrong), a three-tooth bite out of its right side (paler
  inside), the scepter turkey's crown on the knob, gold laurel branches rooted on the base. 110 x 72 x 176 mm. Mock-up
  sent; no print files yet. Then Allen: "give me a 2nd version ... I want multiple awards/trophies, one is champion of
  potatoes among others": `python tools/thanksgiving_trophies.py [--only ...]` writes one GLB per award and
  `awards-lineup.png` to `output/thanksgiving-trophies/`, all on the same base (`golden_drumstick.base()`): drumstick
  (version 1), drumstick-2 (two-handled cup with two crossed drumsticks and a red "#1"), potatoes (CHAMPION OF
  POTATOES / MOST MASHED: mashed-potato volcano, gravy crater and drips, butter pat, gold fork stuck in it), pie (PIE
  MASTER / LAST SLICE: pumpkin slice, crimped crust, whipped-cream swirl), gravy (GRAVY BOAT CAPTAIN / MOST GRAVY: boat
  on a saucer with a mast, sail and flag), food-coma (FOOD COMA CHAMPION / FIRST ASLEEP: roast turkey on a platter,
  "Zzz" thought bubble). Then Allen: "maybe others are just trophies with different words? ... and we can still have
  the golden drumstick": the default run is now the Golden Drumstick (version 1) plus six word awards, all the same
  trophy cup (`trophy_cup`: shaped to print standing with no supports, nothing past 45 degrees, angular handles,
  shallow dish on top, red "#1") with only the plaque changed (`WORD_AWARDS`, or `--words "TITLE|LINE 2" ...`):
  CHAMPION OF POTATOES / MOST MASHED, PIE MASTER / LAST SLICE, GRAVY BOAT CAPTAIN / MOST GRAVY, FOOD COMA CHAMPION /
  FIRST ASLEEP, LEFTOVER LEGEND / SECONDS AND THIRDS, CORNIEST JOKE / BEST WORST JOKE (all "2026"). The food toppers
  stay available with `--only potatoes pie gravy food-coma drumstick-2`. Rough estimate about 3 h each at full size
  (the solid base is most of it), about 2 h at 80%. Mock-ups only; no print files yet.
- **Cup awards (2026-11-26, Allen: "we can use this, and we can edit the text"):** BK-Projects' "Trophy Cup with Easy
  Customizable Text Plate" (`photos/cup-trophy/CupBambu.3mf`, MakerWorld Standard Digital File License, never in git):
  gold cup on a brown base with a 1.1 mm recess front and back for a separate 45 x 17.5 x 2 mm plate (glued).
  `python -I tools/cup_awards.py <CupBambu.3mf> [--awards "LINE 1|LINE 2" ...]` writes `output/cup-awards/`:
  `award-plates.3mf` (the designer's plate as is, our raised text 0.6 mm, Inter Bold with rounded corners, up to 4.8 mm,
  shrunk to fit 40.5 mm; gold slot 1, text slot 2), `award-plates.png` (numbered), `mockup.glb`. Allen's texts: I ATE /
  - 2026, THANKSGIVING CHAMPION, LEFTOVER LEGEND ("is good LOL"); potato fan options TOP TATER, SPUD STUD, MASHED POTATO
  MVP, CHAMPION OF POTATOES; more: STRETCHY PANTS AWARD, MOST STUFFED, GRAVY BOSS, PIE MASTER, FOOD COMA CHAMPION,
  TURKEY WHISPERER, SECONDS AND THIRDS CLUB, PROFESSIONAL NAPPER, WORLD'S BEST DISHWASHER. Allen: "I like the year on
  them 2026": every plate without a year gets a small third line `--year 2026` (titles 3.9 mm, year 3.0 mm). Cups print from his file
  (about 2 h each, my guess). Arachne for the thin letters. Not printed yet.
- **Medals (2026-11-26, Allen: the cups take "a long time to print, especially 5 of them"; "medals can be good, but I
  dont have ribbons"):** `python tools/medals.py [--awards ...] [--year 2026]` writes `output/medals/`: 60 mm gold
  medals, 3 mm, raised rim and laurel, the award (same texts as the cup plates) and 2026 in raised letters (slot 2), a
  top tab with a 13 x 3.6 mm slot for kitchen twine, yarn, a shoelace or gift-wrap ribbon; 9 per plate
  (`medals-1.3mf`, `medals-2.3mf`), `medals.txt`, `medals-picture.png`. About 20 min each (my guess). Then Allen: "lets
  try medals, and I want it to have a somewhat 3D turkey on top that doesnt stuck out too much": 68 mm now, a low-relief
  turkey in the upper half (two rows of fan feathers, body, wings, head, googly eyes with dark pupil caps sunk 0.1 mm
  into the eyes, beak, wattle, a tapered little crown with balls on its points; at most about 3 mm off the face), the
  words under it (`text_y`), laurel lower down; 6 per plate (`medals-1..3.3mf`), `medal-closeup.png`. Files closed (0
  odd edges), nothing over air; about 25 min each (my guess). Allen's picks (2026-11-26), `output/medals-picked/`, 6 + 5
  (`--per-plate 6`): LEFTOVER LEGEND, TIPSY TURKEY / WINE NOT? (was SPUD STUD), MOST STUFFED, WEIRD UNCLE (was GRAVY BOSS), FUN AUNT, PIE MASTER | CLEAN PLATE CLUB, WISHBONE WINNER, GOBBLE
  GOBBLE GURU, DESSERT FIRST CLUB, MOST THANKFUL (all with 2026). Not printed yet.
- **Coloring guide (2026-11-26, Allen: kids color the scepter and the crown with acrylic markers; crown printed
  yellow, scepter turkey white, its stick and base yellow):** `output/coloring-guide/coloring-guide.pdf` (Letter,
  landscape, 2 pages: big renders, a close-up, and a swatch list of which color goes where). Scepter: our mock-up
  colors, with "gold" shown as yellow marker. Crown: the trophy crown rebuilt (`turkey_trophy_crown.build`, cut 17,
  scale 1.2) and the turkey colored from the downloaded model's own Bambu paint (`paint_color` per triangle, decoded:
  unpainted = filament 1 brown, then orange, red, white), carried through the same shift/scale/wrap and matched to the
  final faces within 0.8 mm (1.6 mm colored filler behind the fan); the 12 tip balls (icosahedra, faces of ~20 mm2) and
  10 band gems in red/blue/green (Allen: "I want the crown top the circular stuff at the tips to be colored"). Built
  with one-off scripts in the session scratchpad and the three.js renderer there (not in git).
- **Astoria Column souvenir (2026-11-29, Allen's family visited; "Make the outside picture as accurate as you can"):**
  `python -I tools/astoria_column.py photos/astoria-column/pusterla-sketch.jpg [--height 220]` writes
  `output/astoria-column/`. The mural is Attilio Pusterla's own drawing of the whole frieze, unrolled (Friends of the
  Astoria Column, astoriacolumn.org "Artwork of the Column", the map image `wp-content/uploads/2019/08/artwork.jpg`, kept in
  `photos/`, never in git): a trapezoid (the shaft narrows ~16%), its slanted cut edges meet on the east side, its middle
  faces west (Lewis/Clark/Jefferson medallion over the door, checked against Commons photos from the west). The drawn band
  lines are traced and straightened onto one helix (pitch 129 px, 12.8 turns) and get a dark ribbon like the real
  lettered bands; dark = cut 0.55 mm in (sgraffito), a thinned brown acrylic wash wiped off shows the picture. Shape from
  photos and published numbers (125 ft, deck ~110 ft): two-step base with the west door, wreath torus, tapered shaft,
  zigzag band, bead, egg-and-dart capital, square deck, railing, lantern, ribbed dome, finial; our plinth says ASTORIA
  COLUMN / ASTORIA, OREGON 1926. Two pieces, no supports: the column (190 mm) and the deck, lantern and dome standing on
  the deck's flat underside (a 45-degree chamfer under the deck hid the capital), glued over a 3 mm peg (0.2 mm gap).
  Allen prints both in white: default `astoria-column.3mf`, both on one plate, one filament; `--colors` gives two plates
  (cream base then tan; cream deck then gray dome). Allen worried it could fall over: an 8 mm outer brim is set on the
  column object in the 3MF (`brim_type`/`brim_width` metadata; not confirmed in Bambu Studio, the notes say how to check
  and set it by hand). 0.12 mm, Arachne, Seam position Back (east, where the drawing's ends meet). About 3 h, 47 g (my
  guess). **Printed 2026-11-30 (white, brown wash): shape good, but "the mural pictures don't show up well"**: people are
  5-8 mm tall, the cuts read as speckles; bolder thresholds/morphology only made blobs. Fix: `astoria-column-mural-wrap.pdf`
  (always written): the straightened mural in sepia on paper, cut to the shaft's exact cone development (76 mm round at
  the bottom, 65 at the top, 146 mm tall, 4.6-degree arc, 6 mm glue tab, a 50 mm check line), Letter, two copies; it
  goes over the print he has. `--plain-shaft` builds a smooth shaft for a reprint under the paper. Wrap not tried yet.
  Then Allen: "try" a simplified mural with deeper cuts: `--style landmarks` (depth 1.0 mm) cuts only medallion rings
  (clean discs inside), dark figures' silhouettes in boxes, traced hulls and rigging (0.7 mm lines) and the ribbons;
  data in `RINGS`/`SHAPES`/`HULLS`/`LINES` (unrolled-drawing columns/rows), so far only the bottom 50 mm (rows
  1086-1656: trefoil, Gray medallion and ship, Corps' boat, Broughton ship, Gray and Broughton, canoes, Fort Clatsop
  people). `--test-section 50 --out output/astoria-column-test` writes that piece alone (24 x 50 mm, ~38 min). Waiting on
  his test print; if it reads, trace the other ~8 turns (Astor medallion, signs, Tonquin, Fort Astoria, seal, railroad).
- **Astoria-Megler Bridge (2026-11-30, Allen's photo from the Holiday Inn; he picked a 3D desk model):** `python
  tools/astoria_bridge.py [--scale 3000]` writes `output/astoria-bridge/mockup.glb` and `bridge-mockup.png`. Our own
  design from photos and published sizes: the three-span continuous truss 188 + 376 + 188 m, 60 m clear at mid-channel
  (deck crest, ~5% beyond), depth 12 m at the anchors, 46 m peaks over the towers, 14 m across the middle 188 m; Warren
  with verticals, 23.5 m panels, mid struts in deep panels, top bracing, deck; steel towers (battered legs, crossed
  bracing) on round-ended concrete piers with timber fenders; anchor piers; the Astoria approach curving toward the shore
  (hotel side, -y); two 110 m through trusses and a girder span toward Washington; river base with rows of old pilings
  (members at least 0.8 mm, pilings 1.2 m+ radius: bigger than real). 39 x 5 x 4.5 cm at 1:3000: two prints. Allen: "too
  big/long, maybe we take a small section": `--section tower` (now the default, 1:2000, `mockup-tower.glb`,
  `bridge-tower-mockup.png`): from a stub of the curving Astoria approach and the anchor pier, over the near tower, to the
  middle of the main span (cut at the panel point there), like his photo's framing; 22.5 x 6 x 6.3 cm, one plate. Members
  1.0 / 0.8 mm (2.0 / 1.6 m real). Mock-up only; print plan not settled (upright with supports under the deck is likely).
  Allen: "do both options": the name ASTORIA-MEGLER BRIDGE · 2026 raised on the base's front edge (cream) and the
  Washington hills as two ridges along the back (`HILLS_FRONT`/`HILLS_BACK`, kept below the road); `--plain` leaves them
  off; `bridge-tower-extras-mockup.png`.
- **Mount Hood night light (2026-12-01, Allen: "Can we make a mount hood night light?"):** `python -I
  tools/mount_hood_light.py` writes `output/mount-hood-light/` (`view.png`, `lit-preview.png`, `mockup.glb`,
  `mockup-lit.glb`, `mount-hood-light-mockup.png`, print files). The picture is ours: real elevation (AWS Terrain Tiles z13, from
  USGS 3DEP etc., cached in `photos/mount-hood/tiles`, not in git; summit reads 3,426 m vs 3,429 m) ray-marched from the
  south end of Trillium Lake (45.26776, -121.74139, 34-degree view), the lake found as the flat low patch and mirrored,
  conifer cones added below 1,650 m (the data is bare ground), snow above ~1,750 m, haze 13 km. Lantern 114 x 120 mm:
  front 150 degrees a lithophane (0.8-3.0 mm, darks lifted g**0.75, relief inside, 3 mm rim) and the back wall printed as
  one shade with 1.5 mm rims top and bottom in grooves (0.3 mm gap) in the base and cap (the cap's groove has a 45-degree
  roof); the light lies face up in a pocket on top of the base, its cable down a slot to the back. **Print files
  (2026-12-03):** `mount-hood-1-shade.3mf` (standing, 0.12 mm; 100% infill, Arachne and seam Back set on the object in the
  3MF, not confirmed in Bambu Studio) and `mount-hood-2-base-cap.3mf` (0.20 mm), all white, `PRINT_NOTES.md`,
  `how-it-goes-together.png`. Not printed yet.
- **LED lights (Allen measured them, 2026-12-03):** the LED Lamp Kit 001 light (3DZWMAN 12-pack, RGB, $50) is 59.0 mm
  across and 7.9 mm thick, aluminum back with two small holes and a dark spot in the middle; the cable leaves the back
  at the edge through a notch, with a switch box on the cord. Pockets are 0.4 mm bigger all round and 0.6 mm deeper
  (untested). His LED tea lights are 35.7 mm across and 33.3 mm tall to the flame tip, the switch underneath (body
  height without the flame not measured: ask only for a piece the candle sits down into).
- **Taipei 101 lamp (2026-12-01, Allen: "Taipei 101 3d model lamp. Do a mock up"):** `python -I tools/taipei101_lamp.py
  [--height 220]` writes `output/taipei101-lamp/` (`mockup.glb`, `mockup-lit.glb`, `taipei101-lamp-mockup.png`, print
  files). From the
  published design: 508 m tip (roof 449), 25-floor base leaning in ~5 degrees (half-widths 36 -> 27.5 m), a band with a
  coin disc (square hole) on each face, eight 8-floor sections flaring out 7 degrees (25 -> 29.1 m), stepped top floors
  from the top of section 8 (386.8 m), a 60 m spire with a ball at its foot; "double stair-step" notched corners; floor
  grooves 0.2 mm. Hollow shell (1.2 mm walls) for translucent filament, the hollow shrinking at most 45 degrees going up
  (shelves inside every section joint, a pointed roof under the solid top), so nothing prints over air (checked: 0
  spots); a 0.6 mm floor (light passes; it gives the 31 mm wide, 220 mm tall tower a whole footprint) and a spire tip no
  thinner than 1.2 mm. Allen (2026-12-03): Bambu Studio said the tower needs support: each coin is taller than the band,
  so its bottom hung clear of the base wall and started in mid-air at 45.7 mm (my 1.5 mm-wide check missed it). Now a
  45-degree chin behind and under each coin, a 45-degree bevel under the band's lip and sloped undersides on the spire
  rings; a stricter check (0.12 mm layers, islands and anything past 60 degrees, slivers under ~0.4 mm ignored) finds
  no islands, only the coins' 1.7 mm square-hole ceilings (0.1 mm2 each); `coin-closeup.png`. Plinth 76 mm square x 20 mm: the light goes in from below, face up, under a square opening into
  the tower, its cable out the back in a 5 mm slot along the bottom; the tower stands in a 1.5 mm recess (0.25 mm gap,
  untested); TAIPEI 101 raised on the front (own part, the body's filament by default). Allen (2026-12-03): the stand
  "covers a lot of the light, it is only a little square that shows": the tower's foot is only 31 mm, so the rest of
  the light now shines through a 1 mm white top skin in a 52 mm circle round it (a hollow over the light, round a
  square tube that holds the tower's ledge); the top 1 mm is the part `glow-top` (slot 1, white, printed first since
  the stand is upside down), the body and name slot 2: one color change; `light-before-after.png`. Glowing area about
  1,000 mm2 more than the 800 mm2 square. Then Allen: the square that holds the tower, joined to the rest only by that
  1 mm skin, "seems unstable" (true: it was a separate piece in the body): four 2 mm ribs on the diagonals (the narrowest
  gap) now join it all the way down the window (`RIB`), 4 thin shadow lines in the glow; `stand-ribs.png`. His own
  colors (his file from Bambu Studio: everything white, filament 2, the letters painted gold Silk+, filament 9; 0.16 mm,
  prime tower) are kept: `taipei101-2-plinth-allen-colors.3mf` is his file with only the body's mesh swapped (checked
  against his part to 0.00001 mm; the paint on the letters untouched). 1:2309, 238 mm tall assembled; fits
  Allen's X2D (256 x 256 x 256-260 mm). **Print files (2026-12-03):** `taipei101-1-tower.3mf` (standing, 0.12 mm,
  Arachne, 8 mm outer brim set on the object), `taipei101-2-plinth.3mf` (upside down, 0.20 mm), `PRINT_NOTES.md`,
  `how-it-goes-together.png`. **Printed 2026-12-03** (clear PLA tower, his all-white stand with gold letters, lit blue):
  it glows; the light "fits the base well" (pocket 0.4 mm: tested). But the tower in the 1.5 mm recess "needs glue ... not
  very secure at all", and the infill inside the 45-degree inner ledges (top of each section) showed through as V marks.
  Fixed, not printed: an 8 mm hidden straight foot under the tower (the base leans in, so a deep socket round the base
  would touch only at the bottom) in a square socket (`SOCKET`: gap 0.15 untested, chamfered mouth and foot edge, a
  45-degree seat; tube walls 1.6 mm), tower 228 mm tall, 240 assembled; the tower object gets **wall loops 8** + Arachne
  in the 3MF (PrusaSlicer 2.7, installed here with apt, sliced it: 3 walls leave infill in the ledges, 8 leave none but
  the floor; with Classic walls a zigzag gap fill runs inside the 1.2 mm wall on most layers, 29% of the plastic, so
  Arachne it is, Allen asked 2026-12-04). Allen (2026-12-04) skipped the fit test: "just make sure its a snug fit", so eight crush ribs (`RIBS`, two
  per socket wall at +-7 mm, trapezoids 1.6 -> 0.4 mm wide) stand in 0.35 mm, biting 0.2 mm into the foot over the
  socket's lower ~5 mm, fading out toward the mouth; too tight = shave the ribs with a hobby knife. `socket-ribs.png`
  (top view, the bite in red), `socket-before-after.png` (side cut). **2026-12-04: his printed new tower does not go
  into the (failed) new stand's socket at all: "The hole appears not big enough".** So `--fit-test --template <his
  .3mf>` writes `taipei101-socket-test.3mf`: three rings cut from the real stand round the socket (upside down, white
  filament 2, 0.16 mm, Arachne), gaps 0.20 / 0.25 / 0.30 mm (1 / 2 / 3 dots) with ribs biting 0.10 mm (`FIT_GAPS`,
  `FIT_BITE`; `RIBS['bite']` now, ribs stand in gap + bite); about 28 min, 12 g (my guess). His printed tower is the
  other half (the first stand's 1.5 mm recess at 0.25 took his first tower loosely). **2026-12-05: all three rings
  fit; Allen first said "do the middle so its not too snug", then after trying again "the one with one dot is
  better"**, so `SOCKET['gap']` 0.20 and `RIBS['bite']` 0.10 (tested: the stand matches the 1-dot ring exactly round the
  socket), stand and his colors file rebuilt; the Cranbrook socket got the
  same numbers (octagonal, 5 mm deep: not itself tested). **Printed 2026-12-05** (his colors file, the 0.20 one: checked
  against a fresh build; he first called it the 2-dot size, then "it was the one dot one I think"): "worked well".
  His colors file is respliced each time: `python -I tools/taipei101_allen_file.py <his stand .3mf>` (his upload is not
  in git; a new session asks him for `taipei101-2-plinth_1.3mf` again) writes `taipei101-2-plinth-allen-colors.3mf` and
  (Allen, 2026-12-04: "put it on one file 2 plate") `taipei101-lamp-2-plates.3mf`: his file, plate 1 the tower
  (filament 1; 0.12 mm, 8 walls, Arachne, brim set on the object), plate 2 his stand moved 307.2 mm right (Bambu's
  plate spacing, 1.2 bed widths, read from his downloads); opened with File > Open Project, not yet in Bambu Studio. The white stand's blotches when lit (its infill) are left as they
  are. Allen cut the 0.6 mm floor out of his first tower (2026-12-04, before/after photos): the bottom of
  the base became a blown-out hot spot, the sections above looked about the same, so the floor stays (rooms lit
  differently in the two photos; open it only if he prefers it in person). **Letters (2026-12-04):** Allen printed the
  new stand (socket, crush ribs): the T and A of TAIPEI 101 tore off, and every letter's top was rough on both stands.
  The stand prints upside down, so the 0.7 mm raised letters' tops started as ledges in mid-air (silk PLA curls).
  His first stand's letters (Dec 3 photo) were crisp; the two new ones (same file letters, same front wall, same
  settings, same Silk+ Gold spool: Allen) came out blobby and hairy. Allen: "a sure fix". Then his photo of the failed
  stand: white where the T and A came off, so the gold was only in the raised letters, while his first stand's gold
  (painted in Bambu Studio, whose code, like PrusaSlicer's, runs paint into the wall: 8-10 mm in a PrusaSlicer slice of
  his file) likely went deep; why it didn't on the second is not known, so depth is built in, not painted: the letters
  are now **inlaid flush, 6 mm deep** (about 1 g of gold, 260 mm of gold line per layer vs 290 in his first and 37 at
  1 mm; at least 1.6 mm of white before the hollows; `gold-in-the-slices.png`) (`NAME`, `relief()` in `taipei101_lamp.py`, used by the Cranbrook
  stand too; `proud > 0` gives raised letters with 45-degree tops), nothing over air; **Arachne** set on the stand
  object (a PrusaSlicer 2.7 test slice of the gold and white separately: with Arachne every stroke and the white
  inside the letters fill with nothing over 0.2 mm missed; with Classic ~0.5 mm pits in the white inside 0, P, A).
  His colors file gets the new name part with filament 9 set on it (his paint's filament) instead of paint;
  `letters-before-after.png`, `letters-first-vs-new.png`. Printed 2026-12-05 with the 0.20 socket: "flushed text worked well".
  Allen will publish it on MakerWorld as his original model. The page text is in git, `docs/makerworld/taipei101-lamp.txt`
  (title, category, tags, building facts, light, gift box, displaying the lid on any stand, the card, settings, assembly,
  the print profile's name and description, a bill of materials). 2026-12-05, Allen: the gift box goes on the same page,
  "can say they can use any stand for the lid", then one file ("seems like I can only upload one 3mf file at a time";
  MakerWorld's wiki: one Bambu Studio 3MF per print profile, more added later with Add Print Profile; it cloud-slices
  each profile itself and wants a photo of the print). `python -I tools/makerworld_pack.py` writes
  `output/makerworld-taipei101/taipei101-lamp-and-gift-box.3mf` (`bambu_project.merge_projects` of the lamp's and the
  box's 2-plate files: plates tower, stand, gift box tray, gift box lid, in Bambu Studio's 2 x 2 plate grid, read from its
  PartPlate source; Title, ProfileTitle, ProfileDescription filled in), the card and the text. Allen found where the PDF
  goes himself. Not uploaded yet; not yet opened in Bambu Studio; the fixed tray and the newest stand printed 2026-12-05.
  Cover (Allen: "make this 4:3 and nice"; MakerWorld covers are 4:3, its app crops a square from the middle): `python -I
  tools/cover_4x3.py photos/taipei101-photos/lit-blue-2026-12-04.jpg output/makerworld-taipei101/cover-4x3.jpg --rows
  30 1290 --cols 112 932 --center 522 700`: his photo sharp in the middle (the outlet left out), the sides continued
  from its own edge colours and blurred, a vignette; nothing generated; no EXIF.
- **Taipei 101 gift box (2026-12-04, Allen: "a nice box for the whole tower and base ... room for the puck light and
  its wire"; of three brainstormed options he picked the all-printed one with less plastic: "seems like a lot of filament,
  especially for something that people will just put away"):** `python -I tools/taipei101_gift_box.py` writes
  `output/taipei101-gift-box/` (`gift-box-mockup.png`, `box-*.png`, `mockup-*.glb`). 236 x 121 x 36 mm, flat; the floor
  and lid an open lattice of the building's coin (ring, square hole, diagonal spokes; rings linked), 1.2 mm walls; inside,
  the tower lies on 8 ribs notched to its own cross-section (spire held too), the stand face up front left (name to the
  front), a well front right with a ring for the light (a gap in it for the cable) and Allen's remote (84.4 x 51.3 x 6.4 mm,
  measured; four 4 mm corner stops at the back right, 0.8 mm clearance, the cable coiled on top) with a 24 mm channel in
  front of it for the switch box on the cord (about 50 x 17 x 12 mm from his photo, not measured) and the plug; the lid has a solid
  band with the tower's silhouette and a panel with TAIPEI 101 / 台北101 (Noto Sans CJK TC), gold inlaid 0.6 mm (prints
  face down), a 4 mm rim inside the walls (0.3 mm gap, untested), a thumb notch in the front wall. Black + gold Silk+ in
  the mock-up. About 69 g + 40 g, ~4 h (my guess). **Print file (2026-12-04, Allen: "2 plates"):** `--template <his
  stand .3mf>` (his X2D project, same as for the lamp) writes `taipei101-gift-box-2-plates.3mf` (plate 1 the tray right
  side up; plate 2 the lid face down, gold in its first 3 layers; filament 5 black, 9 gold Silk+; 0.2 mm and Arachne set
  on the objects; written by `tools/bambu_project.py`, read back closed and on its plates; no islands, no overhang past
  60 degrees) and `PRINT_NOTES.md`.
  **Printed 2026-12-05: the tray warped** (black, Textured PEI: its ends curled up, it rocks on the counter; photos).
  Now an 8 mm outer brim set on the tray object, the floor's solid border 10 mm (was 4) and solid corner braces (legs
  30 mm); first layer 17,300 mm2 (was 15,100), about 72 g (was 68). `floor-before-after.png`. Allen printed the fixed
  tray 2026-12-05 (no problem reported).
  Allen (2026-12-05): the lid "turned out very pretty"; he is printing a folding phone stand from MakerWorld (Anycall's
  "Pocket Phone Stand (Print-in-Place)", Exclusive) to go in the box so the lid can stand behind the lamp and throw its
  lattice shadow on the wall. Its folded size is not known yet (is there room over the stand in the tray, about 13 mm?).
- **Taipei 101 instructions (2026-12-05, Allen: "an instruction sheet like that of ikea furniture for assembling the
  lamp and include displaying the lid"; then "shrink the whole thing down so it can fit inside a smaller card that can
  fit on the box", and no wall behind the lamp in step 6):** `python -I tools/taipei101_instructions.py` writes
  `output/taipei101-lamp/instructions/taipei101-lamp-instructions-card.pdf` (one Letter page, 300 dpi), `print-sheet.png`,
  `card-front.png`, `card-back.png`. A 215.9 x 108 mm card (Letter's width; the box is 236 x 120, inside the lid's rim
  about 230 x 115 with 1.8 mm over the lying tower: computed, not tried): printed on one side, cut on the lower dashed
  line, folded on the middle one, print outside (the fold is the top edge; turned over top to bottom the back reads the
  right way up). Front: TAIPEI 101 / 台北101, the lamp with the lid on its stand behind it, the parts (1x each), 1 person,
  no tools. Back: steps 1-7 (open the box; the light into the upside-down stand glowing side down, right/wrong boxes;
  turn it over; the tower down into the socket, held low not by the spire; plug in, switch, the remote's colors;
  unfold the stand, lid in, lamp in front; everything back in the box, lid on). No words. The drawings are line art of
  our own 3D models: `tools/line_drawing.py` (three.js renders part ids, normals and depth headless, Python draws lines
  where parts change, the surface turns past 32 degrees or the depth jumps; `fit()` sizes a drawing to its box; a
  `thin` part keeps fine lines, for the lid's lattice; `tools/lineart/`, needs `npm install` there once per session).
  The folding stand, USB plug, wall adapter and remote are generic shapes; whether the light kit comes with a wall
  adapter is not known. About 25 s to build. The first version (4 Letter pages) is in git history (commit 3fabca0).
- **Cranbrook tower lamp (2026-12-04, Allen and friends' school, Cranbrook Kingswood; "make a model mock up, I want
  to make a lamp of it as gifts for them"):** `python -I tools/cranbrook_tower_lamp.py` writes
  `output/cranbrook-tower-lamp/` (`mockup-2005.glb`, `mockup-today.glb`, `mockup-night.glb`, `cutaway.glb`,
  `cranbrook-lamp-mockup.png`). Hoey Hall's octagonal brick tower (Saarinen, 1927, built as an observatory); no
  published sizes, so the shape is measured on Allen's photo (2005, green dome) and two Commons photos from 2022 (new
  copper dome with seams, a black railing on the ledge), in `photos/cranbrook-tower/`, not in git. 190 mm tall (about
  1:125, my estimate of ~24 m real) on an 80 mm stand with CRANBROOK in gold (inlaid flush 6 mm deep, like the Taipei stand's new letters); hollow 1.2 mm shell, windows
  recessed to 0.6 mm (glow brighter), brick courses as grooves; the light (the 59 mm puck) in a pocket under the
  stand, the tower in a Taipei-style socket with crush ribs (0.20 mm gap, ribs 0.10 mm: Taipei's tested numbers; this octagon untested). **Print file (2026-12-04, Allen picked one
  filament that glows, "Do A"):** `--template <his X2D project>` (his Taipei stand upload, as for the gift box) writes
  `cranbrook-lamp-2-plates.3mf`: plate 1 the tower as one solid, standing, filament 1 (white or clear), 0.12 mm, 8 walls,
  Arachne, seam Back, 8 mm outer brim (set on the object); plate 2 the stand upside down, filament 2 white with
  CRANBROOK in gold Silk+ (9), 0.16 mm. 2005 dome (stepped rings), no railing (too thin to print). Read back closed and
  on its plates; no islands; `PRINT_NOTES.md`, `how-it-goes-together.png`. Not printed; not yet opened in Bambu Studio.
  **Windows and detail (2026-12-05, Allen: "should be some more detail ... r the number and placement of the windows
  correct?"; "look for more photos"):** five more Commons photos (2006 from the left side, a 2008 dome close-up, two
  older quad views, one from the playing field behind showing the back), in `photos/cranbrook-tower/`. The front three
  faces were right. Added: face +2's high window (it was blank), plus a little round window, a slit and a small low
  window on +2 (toward the back corner), a small low window on -2, a half-round grille at the foot of +1; the square
  brick shaft up the back (likely a chimney: 6 mm proud, to ~161 mm, three slits, stone band, hipped cap; hollow, its
  foot sloped at 45 degrees), brick arches over the windows and the door, the dome's observatory shutter, today's
  dome in courses. Low on the back is hidden by roofs in every photo (plain). `windows-check.png` (photos beside the
  model). Still one closed solid, no islands, nothing past 60 degrees. Not printed.
  **More light, strong socket (2026-12-05, Allen: the Taipei stand "allows more light to shine through, this one
  doesnt"; then "Is the connection thick enough? Needs to be strong too"):** as on the Taipei stand, a round hollow over
  the light up to a 1 mm top skin that glows in a 68 mm ring round the tower (about 1,240 mm2; before, only the tower
  lit); the hollow rises straight to 10 mm (2.4 mm of white behind the gold letters), then widens at 45 degrees (no
  supports upside down); the light rests on a 1.5 mm ledge. The socket is a 2 mm tube tied to the stand by eight 3 mm
  ribs, one behind every face (`GLOW`; Taipei's: 1.6 mm, four 2 mm). Fit re-checked on the written 3MF: only the crush
  ribs touch, the back shaft clears the stand by 1 mm. `light-before-after.png`. Not printed.
  **Words, socket, colors (2026-12-05):** Allen asked for a square bottom like the Taipei's ("no reason why the bottom
  needs to be 8 sided"); kept octagonal (the hidden foot is the tower's own outline carried down: a square one would
  hang over air or leave holes round the tower), but now 8 mm deep with the Taipei's rib shape (full height, 1 mm ramp
  under the mouth; before, they faded from the seat and bit only 1.4 mm), same gap and bite. The half-round grille at
  the foot of face +1 was a whole circle cutting 3 mm into the hidden foot (one rib bit less): clipped (`arched`).
  Stand words: CRANBROOK 2006 on the front, KEEP AIMING HIGH on the back (`--name`, `--back`), same height, gold inlaid;
  `stand-words.png`. The stand is three parts so Allen can change colors per part ("I may change it into the school
  color"): base (filament 2), glow-top (its top 1 mm, filament 2, keep white) and words (9); PRINT_NOTES.md has the
  steps. Tower 199 mm with its 9.2 mm foot. Not printed.
  **White PLA (2026-12-07):** Allen lit his printed Cathedral (white, green and blue light; photos): "White does look
  nice when there r windows". So the Cranbrook tower is for white PLA, with the Cathedral's two lessons: windows to a
  0.45 mm skin (`WIN_DEPTH` 0.75; was a 0.6 mm skin) and the floor open in the middle (`FLOOR_RING`: a 6 mm ring of the
  0.6 mm floor inside the walls stays as the first layer, 790 mm2 plus the 8 mm brim; the opening about 33 mm across;
  the foot's chamfer leaves no room to stand on the walls alone). `white-before-after.png`. PrusaSlicer here: tower
  3 h 44 min, about 52 g; stand 1 h 45 min. `thin_starts` now runs on both plates (none). Ideas offered for his
  classmates (they gave him the printer; class of 2006, 20 years; the motto "Aim High"): "made on the printer you gave
  me" inside the box lid, the graduation-night sky as glowing stars in the stand's ring, each friend's name on the
  stand's blank sides, the light in the school blue, a card; he has not picked yet. Not printed.
  **Names (2026-12-07, Allen: "Names would be nice, Edward G Chen, and Dan Pan"):** `--for "EDWARD G. CHEN" "DAN PAN"`
  (with `--template`) also writes `cranbrook-lamp-edward-g-chen.3mf` and `cranbrook-lamp-dan-pan.3mf`: the same tower,
  the stand with the friend's name on its right side, gold inlaid like the rest, the same letter height (the longest
  line, CRANBROOK 2006, sets it: about 5.2 mm, as before); the left side plain (Allen: "I don't think we need to say 20
  years"; `--left` puts words there); the period after the G is mine. Each checked: no islands, no thin starts, at least 1.6 mm of white behind the gold.
  `stand-names.png`. **Dropped (2026-12-08, Allen: "I dont quite like having their names on the base actually, forget
  about the name")**: every lamp is the plain `cranbrook-lamp-2-plates.3mf` (CRANBROOK 2006 front, KEEP AIMING HIGH back,
  sides plain; rebuilt, the same shapes); the two name files were deleted from `output/`; `--for` still exists. Not printed.
- **Cranbrook keepsake box (2026-12-05, Allen: a box "to ship it safely to them across the country"; for the lid "the
  archer on one side and the kingswood crowned tree on the other and the letter C overlap with K in the middle", to be
  "displayed nicely"):** `python -I tools/cranbrook_gift_box.py [--template <his X2D .3mf>] [--top ...] [--bottom ...]`
  writes `output/cranbrook-gift-box/` (`mockup-*.glb`,
  `cranbrook-gift-box-2-plates.3mf`, `PRINT_NOTES.md`). 206 x 149 x 52 mm. Tray: the tower on its side (face -2 down,
  the back shaft toward the back) on five floor ribs notched to its outline 0.6 mm clear at heights -5, 26, 80, 124 and
  147.5 mm (no windows; the last, just over the stone ledge, stops it sliding toward the dome; the lid's rim at the left
  wall stops the foot), five matching ribs under the lid; the stand right way up front left with the light in its
  pocket, turned so its cable slot faces the well (name toward the left wall), four lid posts 0.6 mm over its corners;
  the well front right (remote in corner stops, switch box and plug in front, cable coiled on the remote, tissue on
  top); a full-height wall between the rows; brick-bond lattice floor, 10 mm solid border, corner braces, 8 mm brim.
  Lid solid, face down, inlaid 0.6 mm: CRANBROOK KINGSWOOD, the archer medallion, CK, the tree medallion, KEEP AIMING
  HIGH, a gold frame line (the two lines of words are mine; `--top ''`/`--bottom ''` drop them); every element its own
  part (archer, C, title 8 Silk blue; K, tree 6 Matte green; crown, rings, frame, motto 9 gold; lid and tray 2 white).
  The emblems (`tools/cranbrook_emblems.py`) are traced, not drawn: CK from Allen's image by its three colors; the
  archer by GrabCut from the school's bronze plaque photo (`photos/cranbrook-logo/zoom-508017_415160.jpg`), its bow,
  strings, arrow and ground line laid on the plaque's own lines; the tree by GrabCut from the school's crowned-tree
  sculpture photo (`zoom-522580_432082.jpg`), cut where the trunk meets the base, the crown its lit half mirrored plus
  its back points and fleur-de-lis tip (photos not in git; a new session asks Allen for the CK image again). About
  121 g + 67 g, 4.2 h + 2.3 h (my guess). Behind the lamp the tower hides the CK, so it displays beside it.
  **Redesign (2026-12-07, Allen: "make it nicer, and withstand the shipping. Currently the lid has columns on them that
  would make display hard. Can we have a stand build into the lid so they can just stand it up like a photo frame"):**
  the lid's five ribs and four posts are gone. Its flat underside comes down to 0.6 mm over the tower's highest ledge
  (about 1 mm over the rest; the tray's notched ribs still hold it sideways), and three 2 mm fins on its back (`fin`)
  are its stand: two over the stand's side borders, 36 mm from its middle (outside the glowing ring), stopping 0.6 mm
  over it in the box, and one fused to the inside of the lid's rim along the right wall (Allen: the stand-side fins
  "is nice but we may need the extra space on the remote and lamp side"; the two over the well went, and the stand's
  two alone would leave the lid only 5.8 mm from tipping to the right). Off the box the lid stands on its bottom edge
  and the fins' corners, leaning back 12 degrees, 147 mm tall, 40 mm deep; its weight 16.3 mm behind the front edge
  and at least 12.2 mm inside every edge of what it stands on (checked on the model, `displayed()`; the run asserts
  over 8 mm). The run also checks the lid doesn't touch the tray. Sturdier and nicer: walls 2.0 mm (were 1.6) with the
  tower's brick on the outside (`brick_face`: V-grooved courses and head joints in running bond, so nothing
  overhangs), the lid 1.6 mm (was 1.4) with a bevelled face edge, its rim 7 mm deep (was 4). 207 x 150 x 51 mm.
  PrusaSlicer here: tray 139 g, 5 h 40 min; lid 82 g, 1 h 50 min plus color changes (`SLICED`). No islands, no thin starts,
  nothing past 60 degrees on the lid, 7.9 mm2 specks on the tray. `cranbrook-box-mockup.png`, `box-cut-through.png`
  and `lid-before-after.png` are made by scratchpad scripts (not in git). Not printed.
  **Black and white (2026-12-06, Allen: "an alternative single black and white version"):** `--colors bw` writes
  `output/cranbrook-gift-box-bw/` (`cranbrook-gift-box-bw-2-plates.3mf`, `cranbrook-box-bw-mockup.png`; the same new box):
  box and lid white (2), every emblem black (5, PLA Basic black, inlaid 0.6 mm); a 0.8 mm white keyline round the K
  where it crosses the C; the crown left white with a 0.8 mm black outline (black on the black tree it read as a
  jumble). Black on white rather than white on black: 0.6 mm of white over black looks gray. School
  logos: fine for gifts, not for MakerWorld. Not printed.
  **Plain lid option (2026-12-07, Allen: "would look more premium if we just have the outline of the archer and the
  words keep aiming high? Can we see a mock up?"):** `--lid archer` writes `output/cranbrook-gift-box-archer/` (the same
  box; with `--colors bw`, `...-bw-archer`): the archer alone as a line drawing (`cranbrook_emblems.archer_outline`: the
  traced figure's edge 1.0 mm wide, smoothed 1.5 mm, bow and strings stopping at it, the ground line, no ring), 86 mm
  tall, over KEEP AIMING HIGH in spaced-out capitals (`tracked_text`), both gold Silk+ (9), nothing else; parts archer
  and motto (navy: give both filament 8). `lid-archer-mockup.png` (scratchpad sheet script) compares it with the emblem
  lid, gold and navy. Not printed.
  **Better archer (2026-12-08, Allen: "can we look at the archer logo and make it better? it doesnt need to be just the
  outline"):** `--archer drawing|solid` (with `--lid archer`; folders `...-archer-drawing`, `...-archer-solid`). The
  plaque photo's own modelling is traced (`relief_lines`: dark ridges in its lightness, Sato filter, hysteresis, thinned;
  nothing within ~1.2 mm of the edge; knots like the face, ear and knuckles dropped, `max_wiggle`), each crease one
  smooth stroke (`stroke_paths`): the bowstring across the chest, the shoulder, the front thigh over the back leg, the
  kneeling shin. drawing = the outline plus those lines (0.7 mm); solid = the figure filled gold with them cut in white
  (0.8 mm), like a struck medal. `archer-styles-mockup.png` (in `...-archer-solid`) shows all three. Allen: the kneeling
  leg "looks kind of weird", then "the thigh and calf [are] morphed together": GrabCut had filled the plaque's sliver of
  background between the back thigh and the calf on the ground; it is now read off the photo (`ARCHER['kneel_box']`,
  `['kneel_gap']`) and cut again after the smoothing, at least 0.6 mm wide, so the two stay apart to the knee (the
  medallion archer on the emblem lids too); `kneeling-leg-before-after.png`. **Allen picked solid (2026-12-08)**, gold,
  "make sure both arms are clear and the bow line looks better": the two little marks on the raised forearm and the
  lumpy band where the bowstring crosses the chest are left out (`ARCHER['drop_creases']`); the string is cut straight
  across the body from the nock toward its tip, the drawing fist gets its right edge from the photo (`fist_edge`), and
  the lid's bow is bolder than the medallion's (`archer_art(bow_w=(1.0, 2.3))`, grip 2.3 mm, tips 1.0, strings 0.8).
  `solid-archer-refined.png`. Handed over: `output/cranbrook-gift-box-archer-solid/cranbrook-gift-box-archer-solid-2-plates.3mf`
  (archer and motto filament 9 gold Silk+). The arrow still passes behind the head (on the plaque it crosses the face).
  Not printed.
  Not printed.
- **Cathedral of Learning lamp (2026-12-05, Allen: "go do research so we get the design perfect, and end up something
  like this https://zedprints.com/products/cathedral-of-learning size can be modified to fit the x2d"):** `python -I
  tools/cathedral_of_learning_lamp.py` writes `output/cathedral-of-learning-lamp/` (`mockup.glb`, `mockup-lit.glb`,
  `cathedral-lamp-mockup.png`). Our own model, measured: every block's plan and height from the USGS 3DEP LiDAR
  (PA_WesternPA_2_2019 on AWS, read with laspy; cached in `photos/cathedral-of-learning/lidar/`, not in git; the crown's
  top comes back as class 18 "noise" and is used), turned 43.4 degrees to the building's axes, heights above the low
  Forbes grade (276.5 m): shaft 125, crown 147.5, upper crown 158.5 with corner towers and pinnacles to 164.5 (the
  published 163 m), mast 171; NE bay 48.5 (main entrance), NW/SE wings 63, SW block 97.5 then 40, base 20.5, its long
  front arms 14. Base outline from OpenStreetMap (way 841117946, ODbL). Faces from 17 Commons photos of every side
  (`photos/cathedral-of-learning/commons/`, not in git): piers standing 1 m proud, each window column a continuous strip
  (recessed 0.3 mm, windows to a 0.6 mm skin so they glow), tracery windows at the top of each block, stepped shaft
  corners with clasping buttresses, the belvedere's three open arches, the portal with its gable and turrets, three rows
  of base windows. 1:640: 160 x 131 x 267 mm. ZedPrints keeps only a small base; ours is the real footprint. Windows:
  Allen asked holes or thinner; thinner (holes would let the light's glare and dust in, and leave bridges): a 0.45 mm
  skin, one printed line. **Print files (2026-12-05, Allen: "do the real base"):** `--template <his X2D .3mf>` (his
  Taipei stand upload) writes `cathedral-lamp-2-plates.3mf`, `PRINT_NOTES.md`, `how-it-goes-together.png`. Plate 1 the
  tower (243 mm with its 8 mm hidden foot, the NE bay down to the ground; filament 1, 0.12 mm, 8 walls, Arachne, seam
  Back, 8 mm brim, about 173 g): hollow, 11 closed rooms (shaft, crown, corner rooms, two cells per lower block), every
  ceiling at 45 degrees, 1.2 mm between rooms; where the NE bay stands in front of the base the cut follows a 45-degree
  slope column by column (`front_zone`, `under_slope`), so neither piece hangs over air. Plate 2 upside down (filament
  2, 0.16 mm, Arachne): the base (111 x 131 x 32 mm, about 54 g) with the socket (Taipei numbers: 0.20 mm gap, ribs
  biting 0.10; this shape untested), a hollow over the puck, a cable slot at the back, and the two long front arms (twins, 6 g; lower than the base roof, so glued into 0.6 mm pockets in
  the front corners, 0.15 mm gap, untested). Fixed on the way (the mock-up too): the lantern floated 1.7 mm over the
  crown roof and the mast was cut loose by the court; crown piers stood on air (now from the crown's foot, corbelled);
  the gable's through-hole is a niche; hidden window grooves of taller blocks filled where lower roofs meet them; cuts
  offset 0.001 mm from model faces (coplanar cuts changed with import order). Checked: one solid per piece, rooms
  closed, no islands, specks past 60 degrees 11.7 mm2 (tower) and 7.4 mm2 (base); only the crush ribs touch. Times my
  guess (8-10 h + 2-3 h). **Light pocket (2026-12-05, Allen: "theres no snug pocket for it like we did before?"):** the
  four square posts that were to centre the light had corners 0.18 mm inside its circle (it would not have fitted).
  Now `light_ring`: a round wall 0.4 mm round the light (the Taipei stand's tested pocket), from the table up, 1.6 mm,
  hanging from the base above it (upside down it must start on plastic): above the light is mostly the opening into
  the tower, so the wall runs up into the socket's wall only at the four inside corners of the tower's cross (132
  degrees, wherever there is 1 mm of solid above), and between them closes in at 45 degrees (V-shaped tops, lowest
  6.9 mm, so the light also shines out sideways); 1.5 mm lips 0.6 mm over the light where the wall is tall (308 degrees)
  catch it when the base is turned over to put it in; a 5 x 6 mm cable notch toward the back slot.
  `light-pocket.png`. Same checks pass (7.4 mm2 specks on plate 2). Allen: all white PLA Basic (filaments 1 and 2 are
  both white in his project already). **2026-12-06, Allen sliced it: "the base plate has floating parts"**: under the
  entrance bay the base's slope started as a knife edge on the plate (0.1-0.3 mm for 2 layers, which Bambu Studio leaves
  out, so the 0.44 mm third layer started in the air); my island check missed it (those spots do touch the layer below).
  Now the slope starts 0.6 mm behind the front (`SEAM_BAND`: a flat band on the base, a 0.6 mm ledge on the tower) and
  `taipei101_gift_box.thin_starts` (spots over layers thinner than a line) runs on both plates: none.
  `base-edge-before-after.png`. And Allen: "make the bottom hollow since we decide to use white PLA": the tower's rooms
  are open at the bottom (it stands on its walls, 1,013 mm2, plus the brim; 170 g), the light shines straight in;
  `tower-bottom-before-after.png`. Expect the lowest floors brighter than the top. Allen: Bambu Studio says **22 h**
  for the tower (my 8-10 h guess was far off); PrusaSlicer here with Bambu-like speeds agrees (22.9 h at 0.12 mm, 8
  walls; 21.6 h with 3 walls; 17.4 h at 0.16; 14.2 h at 0.20); the base plate about 4.5 h. Allen started printing the
  tower 2026-12-06.
  **MakerWorld (2026-12-06, Allen: "publish the cathedral of learning like we did with the taipei 101"):** the page
  text is in git, `docs/makerworld/cathedral-of-learning-lamp.txt` (title, category, tags, description with building
  facts checked on Pitt's pages, the buy-a-brick dimes, the model, light, settings, assembly, print profile, bill of
  materials, credits: USGS lidar, OpenStreetMap's required ODbL notice, not affiliated with Pitt); `python -I
  tools/makerworld_pack.py --model cathedral` writes `output/makerworld-cathedral/` (`cathedral-of-learning-lamp.3mf`:
  the 2-plate file as printed, Title / ProfileTitle / ProfileDescription filled in; the text; how-it-goes-together,
  side-wings and mock-up pictures). Publish after his print: MakerWorld wants a photo of the print, and the socket,
  light pocket and wing fit are untested. Not uploaded.
  **Base brim (2026-12-07, Allen printed plate 2: "at the beginning there is very little contact and it got messed
  up", at the front, under the porch):** there the base's first layer is 9 thin strips (the SEAM_BAND, 1-5 mm2 each,
  22 mm2 in all) that join the rest only 6 mm up; they can't be widened (the printed tower sits right behind them), so
  the base object gets an 8 mm outer brim (`BASE_SETTINGS`; the arms, one 414 mm2 patch each, none). PrusaSlicer here
  warns "Low bed adhesion" without it, not with it; +7 min. The brim also fills the roof's opening (it is open to the
  front): peel it out, scrape the socket's edge. Meshes byte-identical to the file printed; `base-first-layer-brim.png`
  (the first layer from a PrusaSlicer slice, before/now). The MakerWorld text and file say the same. Not reprinted.
- **Trimmer tip drying stand (2026-12-06, Allen: an oval table with four legs, holes 15.2 and 7.3 mm about 3 cm apart,
  oval about 6 cm long, about 3.2 cm tall, to dry his nose hair trimmer's tips after washing):** `python -I
  tools/trimmer_stand.py [--template <his X2D .3mf>]` writes `output/trimmer-stand/` (`trimmer-stand.3mf`, `.stl`,
  `trimmer-stand.png`: views from above and a cut-through, `PRINT_NOTES.md`). His caliper photos showed 15.2 and 7.3 mm
  are the parts (the metal cutter head across its wide base; a small white plastic piece); then "the hole holds it as
  it dries, and it should minimize the contact area": each part stands in an opening 2.4 mm clear of it (20.0 / 12.1
  mm), held by three 1.2 mm ribs whose tips are 0.4 mm from it (the Taipei light pocket's tested room), 3 mm straight
  then a 45-degree slope its wide end rests on, 3.4 mm below the face: it touches only at three small spots, open
  below so it drips straight down. Top 60 x 40 x 5 mm (the 40 is my choice), openings 30 mm apart; a slim apron joins
  four tapered legs (at 52 degrees on the apron's oval, clear of the openings) that lean out 7%; 32 mm tall. Prints
  upside down, one filament, 0.2 mm, no supports; about 30 min, 9 g (PrusaSlicer). Not printed.
- **Paint palette (2026-12-07, Allen sent a product picture, "ask me clarifying questions then build this", and TuTu's
  MakerWorld "Standard Palette - 8 Wells" as inspiration: Standard Digital File License, kept in the scratchpad only,
  nothing copied; its lid screws down until its flat underside presses on the flat tops of the wells):** his answers:
  twist lock, no O-ring (tight plastic fit), wells part of the base, plain lid. `python -I tools/paint_palette.py
  [--template <his X2D .3mf>]` writes `output/paint-palette/` (`paint-palette.3mf` one plate, `PRINT_NOTES.md`,
  `mockup-open.glb`, `mockup-closed.glb`, STLs; `palette-sheet.png` is made by a scratchpad script). 90 x 24 mm as in his
  picture; eight 18 mm wells 11 deep on a 55 mm circle round a 28 mm mixing well 8 deep, rounded bottoms; base knurled
  (diamond, 45-degree grooves) to a shoulder at 15 mm, neck to the deck at 20; lid 4 mm top, knurled 2.2 mm skirt. Lock:
  three 85-degree hooks on the neck and three 25-degree tabs in the skirt, 45-degree mating faces (no supports either
  way), 0.3 mm radial play; the hooks' undersides slope 1.2 mm over the turn (1.1 degrees, self-locking), so the lid
  tightens wherever its underside meets the deck (designed 27 degrees before the stop; a 0.2 mm error moves that about
  13 degrees) rather than at a fixed interference; stop blocks end the 86-degree turn; clockwise closes. Checked: lid
  drops in with no overlap, turns free to 27 degrees before the stop, then presses; one solid each, no islands, nothing
  past 60 degrees. 0.16 mm, 3 walls, Arachne set on the objects; PrusaSlicer 3 h 15 min, 64 g. Not printed.
  **Tighter lid (2026-12-07, Allen: "doesnt seem it will be very tight"):** the first version tightened only 27 degrees
  before the stop (a print 0.4 mm looser would just touch at the stop) and pressed on the whole flat top (2,340 mm2).
  Now a rim 1 mm wide, 0.5 mm proud round every well (its top the old 20 mm deck; the neck 0.5 mm lower), the lid
  presses only there (about 470 mm2); press 1.0, entry gap 0.6: tight about 50 degrees before the stop, still tight
  with a print 1.0 mm looser; the skirt 0.8 mm over the shoulder (was 0.3, could have bottomed out first).
  `tightness-before-after.png` (made by a scratchpad script). Same 64 g, about 3 h 15 min. Not printed.
  The palette is for a friend of Allen's (who sent the picture). For them, 2026-12-07: a private comparison page,
  their picture beside ours (same / changed / left out, the Chinese labels kept), at
  https://claude.ai/artifact/X7ETVNHaFATUJugxftX8BA (Allen shares it; its source is not in git: read it with the Artifact
  tool to change it). Not a copy of TuTu's file: same common idea, different sizes, wells, lock and grip; nothing taken.
- **Star tree topper (2026-11-22, Allen: "Give me a star with names"):** `python tools/star_topper.py Allen Emma
  Madison Alison [--size 176]` writes `output/star-topper/`: a chunky gold star, face-up, one name raised on each
  side arm (top left, top right, bottom left, bottom right, in the order given; Inter Bold, one size, as big as fits:
  11 mm), a raised heart in the middle, a raised border; raised parts are separate parts (one color change). A cone
  mount (tree tips 9-26 mm) prints standing beside it; the star's tab is glued into its slot. Not printed yet.
- Uploaded scans and downloaded models are not in git (private). A new session that needs
  them asks Allen to upload again (the duck model: `screw-top ... --cut 50`).

## Setup in a fresh session

The cloud environment's setup script may already have installed the packages; if
`python -c "import manifold3d, cv2, pymupdf"` works, skip the install (a clean one takes
about 4 minutes).

```bash
pip install -r requirements.txt
```

Run `python -m pytest -q` (about 2.5 minutes) only after changing code, never before
processing an upload.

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
- Add to `CHANGELOG.md` at the end of each milestone.
- Commit on the branch the session is given (it was `claude/jolly-keller-ifv0pq`), and open a
  pull request to `main` for Allen to merge; he merges with one button. Never push to `main`.
