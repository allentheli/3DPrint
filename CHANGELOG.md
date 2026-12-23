# Changelog

## Knit gift: sharper photos (2026-12-23)

- Allen: the printed tram photo "looks blurry, like it seems out of focus". `litho.py sharpen= sharp_r=` sharpens the
  photo before it becomes thickness (unsharp mask; off by default, old commands build the same mesh), `part=` and
  `notches=` build a marked piece of the picture for a test, and every run writes a lit simulation (`<out>_glow.png`).
  The photos print with 5 walls (no zig-zag infill inside). `knit-photos.3mf` rebuilt sharpened (same size, frame and
  bumps); `photo-sharpness-test.3mf` (`print_files.py stage=photo_test`): the two middle faces two ways, about 1 h 10 min.
- No time to test: the photos are sharpened 1.3 (best guess) and thinner, 0.6-2.4 mm (Allen wanted them even sharper);
  `litho.py frame_t=` keeps the 3 mm frame, so the fit is the same.

## Knit gift: gentler moves for the photos and the pen holder (2026-12-21)

- Allen's X2D warned "Multiple motion step loss detected" (0300-800C) on the knit tray and stand. Allen: "Update the
  pen holder and the photo part of the stand to decrease the risk of this happening". `bambu_project.gentle_moves`
  lowers a project's accelerations (2500 printing, 1500 outer wall and top, 5000 travel; never raises one), turns on
  Avoid crossing walls and lifts the nozzle 0.8 mm (or keeps the lift). Project-wide in Bambu Studio, so the photos are
  now their own file (`knit-photos.3mf`, `print_files.py photo_file=1`) and `knit-stand.3mf` is the stand and plug,
  unchanged; the pen holder file has them (`org_print_files.py gentle=1`), the tray not. PrusaSlicer: photo 4.4 -> 5.0
  h, pen holder 6.8 -> 7.9 h. Tests: `test_bambu_project.py`.
- The pen holder's 2026-12-20 times had been sliced at 10000 acceleration; corrected (about 6 h now, my guess).

## Knit gift: faster stand and pen holder, smooth inside the pen holder (2026-12-20)

- Allen: "it still takes a long time, anyway we can shorten it?". The stand's hidden inside is lighter
  (`print_files.py inside=quick`, the default: 2 walls, 5 top / 3 bottom layers, adaptive cubic, infill combination):
  PrusaSlicer 15.2 h / 284 g instead of 21.3 h / 378 g, about 12-13 h in Bambu Studio for the stand and plug (my guess).
  The knit's outer wall, the pocket, plug and photos print as before. Thicker layers (0.24 mm) and inside acceleration
  were tried and not used (longer; project-wide in Bambu Studio).
- Allen: "the inside can be smooth ... I want it to print faster too". `skein_solid.py yarn=1 hole=0` (skein4,
  `skein2.inner_rows(smooth=True)`): the edge and its yarn coil kept, the hole plain with a flat floor. The pen holder
  prints at 0.16 mm with the stand's quick inside: about 5 h instead of 9 (PrusaSlicer 6.4 h with the solid bottom,
  was about 12). MakerWorld text and pictures redone.

## Knit gift: the stand at 85% (2026-12-20)

- Allen found the stand big. `tools/knit_gift/scale_stand.py` scales the stand's inputs (pillow, bolster, photo) and
  prints the settings; stand16 is 184 x 188 x 146 mm with 129 x 87 mm photos, about 16-18 h instead of 23-25. The
  light's pocket, plug, cord slot, photo grip and knit size are unchanged; the cord's lower floor runs on over the
  bolster (`cable_ramp_len`). `stand_solid`, `stand_checks`, `mock_stand`, `ceiling_check` and `print_files` follow
  the plate curve and photo size; the stand's print files get their own titles.

## Knit gift: tray and pen holder as two files, pen holder for MakerWorld (2026-12-20)

- Allen will publish them on MakerWorld. `knit-tray.3mf` and `skein-pen-holder.3mf`, one plate each, with their own
  title and print profile (`bambu_project.write_project(meta=...)`; files built from his Taipei project had kept the
  lamp's title). The pen holder's page text (`docs/makerworld/skein-pen-holder.txt`) and pack
  (`makerworld_pack.py --model skein`). The tray stays personal: its shape was measured from a Standard-license model.

## Knit gift: a heavier pen holder bottom (2026-12-20)

- Allen asked whether the pen holder should be heavier at the bottom. Its bottom 30 mm now prints solid (a modifier in
  the print file), so it takes about 60% more push to knock over with pens in it. `bambu_project` parts can carry
  their own settings (a fifth item); new test `tests/test_bambu_project.py`.

## Knit gift: room for the light's cord (2026-12-20)

- Allen asked whether the light's cord has room to come out. It did to run out, but had to fold at a right angle at
  the light's edge (a 3 mm cord bent 2.8 mm round). The cable slot's floor now slopes down behind the light
  (`stand_solid.py cable_ramp=6`, stand14): the cord bends about 9 mm round. `cable_check.py` measures it. The stand
  and fit test files are rewritten; nothing else changed.

## Knit gift: knit swatch (2026-12-19)

- `print_files.py stage=swatch` writes `knit-swatch.3mf`: a piece of the stand's back (23 x 83 x 40 mm) cut beside the
  light, printed at the stand's own tilt and with its settings, to check the bold knit in about 40 minutes.

## Knit gift: the stand gets the bold knit; fewer triangles (2026-12-19)

- Allen: "lets update the stand too" (he had meant the pen holder when he said keep it). The stand (stand13) now has the
  bold knit: faces split finer first (`solidlib.refine`), and each stitch's underside filled where the surface faces
  down (`solidlib.underfill`), so the deep knit adds no supports (fewer than before; PrusaSlicer 30.6 h, about 23-25 h
  in Bambu Studio). Phone, photo, plug and the fit test are unchanged.
- "simplify without loosing detail": `solidlib.simplify` (pyfqmr lossless, eps 0.004): stand 5.5 M to 2.1 M faces, tray
  2.2 M to 1.1 M (trayN4), the surface moving at most 0.04 mm. Both print files rewritten.

## Knit gift: Nuvia-look tray with a bold knit (2026-12-19)

- Allen picked "Nuvia look bold knit" after sending five downloads as inspiration. New `tools/knit_gift/tray_nuvia.py`
  (trayN3): a padded fabric tray in the Nuvia's proportions (our own shape: upright bulged sides, a narrow rounded crest,
  a long soft shoulder inside with folds bunched at the corners, a flat floor 160 x 86 mm), 211 x 137 x 35 mm, no
  supports, about 8.5 h (my guess), 182 g. `knit_tile.py bold`: a bolder stitch (5.4 x 3.9 mm, 1.35 mm deep, a groove
  between the columns); `solidlib.coarse_base` replaces the flat base's tiny triangles (2.2 M faces instead of 3.0 M).
  The print file's tray now has Arachne walls. The stand and the pen holder are unchanged.

## Knit gift: knit on the tray's lower sides (2026-12-14)

- Allen: "the bottom sides of the tray has no knitted texture?". The 45-degree slope under the pillow now carries the
  bottom panel's knit (60% deep where it faces down, so still no supports), and above the seam the rows are counted
  from the seam (the sim had stretched those stitches 2-10 times), with a thin plain seam line up each corner
  (`tray_solid.py knit_fill=0.6 fill_blur=1.5`, trayL6, in `knit-tray-and-pen-holder.3mf`). About 50 min more to print.

## Knit gift: flat-rim tray, yarn inside the pen holder (2026-12-14)

- The tray keeps its pillow shape, with a level flat ledge around the opening and tray walls down to its flat floor
  (Allen: only the tray area and its rim flat, the pillow outline stays; `tray_solid.py ledge=1`). A first try with
  straight sides all round (`tray_flat.py`) is kept as an option.
- The pen holder looks like yarn from every angle: wound plied yarn inside the hole and on its floor, bands to the edge,
  two turns of plied yarn round the opening (`skein_solid.py yarn=1`; `skein2.build(inner_yarn=True)`).
- Both still print without supports, in the same `knit-tray-and-pen-holder.3mf`. `settle` and `printable_fill` moved to
  `solidlib.py`.

## Knit gift: tray and pen holder print files (2026-12-13)

- The cushion tray and the yarn-skein pen holder are printable, both without supports, in one file
  (`knit-tray-and-pen-holder.3mf`, his X2D project as the template): the tray's hidden underside slopes in at 45 degrees
  under its lower curve (`tray_solid.py`), the skein is closed as a solid with its loose strands fused on and a flat
  48 mm foot (`skein_solid.py`). Shared voxel and knit pieces in `solidlib.py`; `mock_piece.py` renders the printed
  meshes; `org_print_files.py` writes the file.

## Knit gift: flat bottom, prime tower fits (2026-12-13)

- The knit stand's hidden middle underneath is filled flat to the table (`stand_solid.py flat_mid=25`, stand10): it stands on twice the area, needs half the supports and prints about 3 h faster in my slicer, and looks the same from the side and behind. Filling the bolster's back curl too (`flat_back`) is there as an option.
- Plate 1's prime tower no longer touches the stand's outline in Bambu Studio's check: `print_files.tower_place` turns the stand (83 degrees here) and puts the tower in the corner that opens, sized by Bambu's own rules for a rib-wall tower with its brim; `plug_spot` keeps out of the tower; his tower width setting is left alone.

## Knit gift: smoother back, PETG supports (2026-12-13)

- The stand prints about 16% faster with its look and strength unchanged (Allen: 28-30 h in Bambu Studio, quality first): only its hidden infill is combined, printed every second layer. Faster inside speeds, adaptive cubic infill and fewer top layers were tried and left out (`print_files.py inside=fast` has them).
- The bunched strip of fabric above the plug on the stand's back is ironed flush with the rest of the back, knit kept at its normal stitch size (`iron.py`; `stand_solid.py` reads the ironed knit coordinates). Phone fit, base and plug unchanged.
- PETG support interface (Allen asked), set in the stand file itself: Bambu's PETG Basic preset in filament 9 on the X2D's second nozzle (`tools/knit_gift/bambu_filament.py`, from Bambu Studio's public profiles), the plate kept at the PLA's 55 degrees, plate 1's filaments pinned to their nozzles and the stand's support interface settings filled in (`bambu_project.write_project` takes plate settings and a project-settings edit). The stand sits 6 mm right of the plate's middle so that nozzle reaches all of it, and the stand plate's prime tower is placed clear of the stand (`bambu_project.write_project` takes a prime tower spot per plate).

## Knit gift: print files and a fit test (2026-12-13)

- Print files for Allen's X2D (`print_files.py`, his Taipei 101 project as the template): `knit-stand.3mf` with the stand, its plug, the tram photo and the two spare photos on four plates, each with its settings set. The stand carries a support blocker (`no-supports-inside`) that keeps tree supports out of the puck tunnel and the light box; `tools/bambu_project.py` can now write a part as a support blocker, modifier or negative part.
- A fit test of about an hour, cut straight out of the stand and the photo (`knit-stand-fit-test.3mf`): a ring of the puck tunnel with its ribs and cable slot, the start of the plug, and the photo seat's corner in gray, plus the photo's matching corner in white.
- The light chamber's ceiling now slopes at 45 degrees (it would have sagged); the plug has a finger pocket so Emma can pull it out to swap photos. Both Taipei and Cranbrook stands in Allen's files measure the same 59.8 mm puck pocket as ours.

## Knit gift: the stand's print model and the photos (2026-12-13)

- The approved knit stand now stands on its own: a small knit bolster (a copy of its roll, made smaller) is tucked under the back cushion and fused in. The top, the front and the phone fit are unchanged; an earlier try that settled the back onto the table flattened the top and was dropped.
- One solid with the knit baked in: the lithophane presses into a recess from the front, a light chamber behind it, and the LED puck behind that in a teardrop tunnel closed by a knit plug from the back (`stand_solid.py`, `stand_checks.py`, `make_bolster.py`, `puck_search.py`, `stability.py`, `mock_stand.py`).
- Sturdier bottom (Allen: "make sure the stand is sturdy enough especially at the bottom"): the light chamber no longer thins the lower back cushion to a 3 mm skin, and the bolster joint is bigger. `sturdy.py` measures thin spots and the solid area of each printed layer.
- The puck pocket and cable slot copy the printed Taipei 101 and Cranbrook lamps (59.8 x 8.5 mm pocket, 6 x 5 mm slot); the plug is a full piece.
- Lithophanes from Allen's photos (`litho.py`, with a crop box and gentle face brightening): the aerial tram photo goes in the stand, the rose garden and kitchen photos are swap spares. The photos stay out of git.

## Housekeeping: shorter notes, picture helpers saved (2026-12-08)

- `CLAUDE.md` is down from 96 KB to about 40 KB: the long histories of the models that are not cards moved word for word to `docs/projects.md`; `CLAUDE.md` keeps a one-line status for each, the shared lamp numbers and the lessons from the printed models.
- The mock-up renderer (`tools/render3d/`) and the picture-sheet maker (`tools/picture_sheet.py`) are in the project now, so a new session can make the same pictures.

## Cranbrook box: a better archer (2026-12-08)

- The plain lid's archer can now carry the bronze plaque's own detail, traced from the photo: `--archer drawing` (the outline with the creases drawn in) or `--archer solid` (a gold figure with the creases cut in white, like a medal). `archer-styles-mockup.png` compares them with the outline.
- The solid archer, refined for printing (Allen picked solid): the raised arm without the little marks, the bowstring a clean straight line across the chest to the hand, the hand outlined, a slightly bolder bow. `solid-archer-refined.png`.
- No names on the lamp stands after all (Allen): every lamp is the plain `cranbrook-lamp-2-plates.3mf`.
- The archer's kneeling leg follows the plaque: the thigh and the calf on the ground are apart down to the knee (they had merged into one thick block). Every lid with the archer is rebuilt; `kneeling-leg-before-after.png`.

## Cranbrook box: a plainer lid option (2026-12-07)

- `cranbrook_gift_box.py --lid archer` writes `output/cranbrook-gift-box-archer/`: the same box with a lid that has only the archer as a gold line drawing (86 mm tall) over KEEP AIMING HIGH in spaced-out letters; two filaments instead of four. `lid-archer-mockup.png` compares it with the emblem lid. The emblem lid is unchanged and still the default.

## Cranbrook: friends' names and a new box (2026-12-07)

- Edward's and Dan's lamps: `cranbrook_tower_lamp.py --for "EDWARD G. CHEN" "DAN PAN"` writes a print file for each, the same tower and a stand with the name on its right side in gold like the other words (the left side plain).
- The Cranbrook keepsake box redesigned: the lid has no posts or ribs under it any more, just three thin fins: two hold the lamp's stand in the box, and all three hold the lid up like a photo frame out of it (leaning 12 degrees). The third runs along the right wall against the rim, so the well for the remote and cables stays clear. Thicker walls with brick on the outside, a deeper lid rim, a bevelled lid edge. Both the school-color and the black-and-white versions.

## Cranbrook tower for white PLA (2026-12-07)

- After Allen's lit Cathedral: the Cranbrook tower is now made for white PLA. Its windows are thinner (a 0.45 mm skin, like the Cathedral's, was 0.6 mm), so they glow brighter, and its floor (hidden in the stand) is open in the middle so the light shines straight in; a 6 mm ring of floor stays for the tower to stand on, with the brim. `white-before-after.png`. The print notes have PrusaSlicer's times (tower about 3 h 45 min, stand 1 h 45 min).

## Paint palette: tighter lid (2026-12-07)

- Allen: "doesnt seem it will be very tight". A thin raised rim (1 mm wide, 0.5 mm tall) now rings every well, and the lid presses only on the rims (about 470 mm2 instead of the whole 2,340 mm2 top: about 5 times the pressure). The lid's slope pulls further (it tightens about 50 degrees before the stop instead of 27), so it still gets tight if the print comes out up to about 1 mm looser than drawn (before: about 0.4 mm). The skirt's bottom now stays 0.8 mm over the shoulder (was 0.3), so the rims, not the skirt, take the squeeze. Same height, plastic and time. `tightness-before-after.png`. The friend's comparison page is updated.

## Paint palette (2026-12-07)

- A round paint palette with a quarter-turn lid (`tools/paint_palette.py`): 90 mm across, 24 mm tall, eight 18 mm wells round a 28 mm mixing well, knurled sides. The lid's three tabs slide under three hooks on the base and pull it down onto the tops of the wells, so every well closes on its own. One plate, one filament, no supports, about 3 hours.

## Cathedral base brim (2026-12-07)

- The Cathedral base now prints with an 8 mm brim (set in the file): under the entrance porch its first layer is a row of thin strips that lifted on Allen's print, and the brim holds them down. Nothing else in the file changed. The print notes and the MakerWorld text say so.

## Cathedral of Learning on MakerWorld (2026-12-06)

- The page text for the Cathedral of Learning lamp (`docs/makerworld/cathedral-of-learning-lamp.txt`) and `tools/makerworld_pack.py --model cathedral`: the print file with its title and print profile filled in, and the assembly pictures.
- The Taipei 101 page's assembly step now says to lay the light in glowing side down (it said up).

## Trimmer tip drying stand (2026-12-06)

- A little oval table, 60 x 40 mm and 32 mm tall, to dry the nose hair trimmer's tips (`tools/trimmer_stand.py`): each part (the 15.2 mm head and the 7.3 mm piece, 30 mm apart) stands between three thin ribs in an opening with air all round, touches only where its rim rests on the ribs' slopes, and drips straight down. One filament, no supports, about 30 minutes.

## Cranbrook box in black and white, Cathedral fixes (2026-12-06)

- The Cranbrook keepsake box in black and white (`--colors bw`): a white box, all emblems black, a white line where the K crosses the C, the crown white with a black outline.
- Cathedral: the base's front edge under the main entrance no longer starts as a knife edge (Bambu Studio's "floating regions"); a new check finds spots over layers too thin to print.
- Cathedral: the tower is open at the bottom so the light shines straight in (white PLA).

## Cathedral of Learning lamp (2026-12-05)

- A lamp of Pitt's Cathedral of Learning from the USGS LiDAR, OpenStreetMap and Commons photos, at 1:640 (267 mm tall) on the building's real base (160 x 131 mm), like the ZedPrints one but with the whole ground floor.
- The light sits in a round pocket under the tower, 0.4 mm round it like the Taipei 101 stand's, with lips to drop it in and a notch for its cable (the four posts before it would not have let the light in).
- Print files: the tower standing (hollow, closed rooms, every ceiling at 45 degrees, windows 0.45 mm thin so they glow), the base upside down over the puck light with the Taipei's tested socket, and the two front arms glued on. No supports. Not printed yet.

## Party days (2026-11-14 and 15)

- Plates are named after the kids and what they made (`alison-clicker-earrings_madison-necklace.3mf`), and everything from an upload goes on one plate, clicker cases included (`--separate-plates` splits flat pieces, flexis and cases).
- Rough print times: each kid's pieces quickest first (close ones marked so the kid can pick), each plate's total; `--quick` makes a quick plate and lists what to take off the main one.
- Reading fixes from real party scans: ticks over a box outline or in faint pencil, `--no-pencil` for erased drafts, `--light-pencil` for very light pencil, `--drop-strays` for marks around a drawing that are nothing, `--only` for some kids or cards.
- Clickers are always flat; their card has no shape boxes now.
- Flat pieces: the print notes say to use Arachne walls (fewer holes on the face).
- Several drawings on one card can each become their own piece (`tools/split_card.py`; Alison's eight keychains). `--scale` reads colors at the drawn size, so a pen line no longer splits into black and gray when made much bigger.
- Antibody earrings for Allen's wife (`tools/antibody_earrings.py`).

## Party prep (2026-11-13)

- Magnet figures are fridge magnets: new cards drop the "stand here" line; the print notes say to glue the magnet in the middle of the back.
- Coloring is optional: the cards say "Draw big and bold", "Close the lines", "Color it in, or we will". Allen fills the colors of line drawings in Bambu Studio.
- Rehearsal on every real scan so far: 23 pieces, 4 plates, about a minute, no problems.
- Allen printed the shark duck flexi: "it works well". Flexis are proven for the party.
- Allen tried a fridge magnet (works) and filling a line drawing with Bambu Studio's fill tool (works when the areas are enclosed).
- 2 tests updated.

## Poop containers you can see into (2026-11-13)

- Allen filled his printed duck and couldn't see the poop through the 4 mm diamond holes. Every container now has tall windows, 8 mm wide with thin bars and pointed tops (still no supports), and bigger windows in the roofs: 40 to 75% more window, in openings you can see through. The duck's belly is a little taller for bigger windows.
- The lids, the thread and the head stop are unchanged. 1 test updated.
- Then parked: Allen found a container on MakerWorld that can work.

## Flexis: the drawing in wiggly strips (2026-11-13)

- New product, the flexi (Allen's call, from two flat Pusheen flexis): the kid's drawing as a flat toy about 80 mm long and 7 mm thick, cut into strips that slide and wiggle, printed flat and already linked. Its own card (`cards --products flexi`).
- The joint is Bambu Lab's MakerLab Flexi joint, copied size for size from the CC0 Pusheen Cat Flexi Toy Allen uploaded: a tab with a round tunnel around a pin, 0.47 mm all around. It holds in every direction and slides 0.8 mm along the pin. Proven, so no fit test.
- The cuts keep the face whole: never through the eyes, teeth or other small marks; the cut heights are chosen together, with fewer strips if needed.
- `run --as key-02=flexi` makes any card a flexi (or another product). First try: the shark duck, 3 strips and 4 joints.
- The flexi card is part of the normal card set, with a real render of a sample flexi and "Draw it big and tall".
- The 3D mix-and-match animals are now "creatures": `creature` and `creature-library` (were `flexi` and `flexi-library`).
- 6 new tests.

## Flexi toys from ready-made parts (2026-11-13)

- `flexi` puts a flexi toy together from a mix-and-match set: heads (cat, bear, bunny, fish), bodies (short 2 pieces, regular 3, long 6), legs (chunky paws or none) and tails (cat, fish fin, none). Every piece meets the next at the same ring joint, so any head fits any body and any tail. It prints in one go, linked, standing on its flat belly, with no supports.
- Each pair of legs is built onto its own piece only (front legs on the chest, back legs on the hips) and never crosses a seam.
- The kid draws the face on the head's face guide (a soft picture of the head, printed twice its real size in the card's light guide color, which the reader removes); `--face` paints each color onto the head's surface as its own part. Cat, bear and bunny faces are drawn from the front, the fish from the side (painted on both sides).
- Every toy is checked: one solid per piece, no two pieces touching as printed, and how far each joint turns before something bumps (a check line under 20 degrees). Bumping while bending is fine (Allen).
- `flexi-library` draws every part and writes each head's face guide.
- Out: the 3MF (one object, every piece and face color its own part), a preview (front corner, side, wiggled from above), PRINT_NOTES.md and a report.
- Not printed yet: the cat prototype is on Allen's printer, the joint gap waits on the test plate.
- 8 new tests.

## Flexi joint test (2026-11-13)

- First step toward flexi toys kids draw themselves, shark style (head, upper body, torso, lower body, tail): a joint test plate, pieces 19-22, one per gap (0.30 to 0.60 mm, around the gaps of the flexi shark and kitten Allen showed), 8 mm tall. The joint is the usual flexi one: a ring around an upright pin. Each is a block with an arm on a round knob, printed already joined, no supports. `fit-test --only flexi_joint_gap` builds it; report the best number like the other fit tests.
- The fit test's top view draws two-piece coupons.
- 1 new test, 2 updated.

## Eyes are kept, round and matching (2026-11-12)

- Small round dots (eyes, dots on a wing, boba pearls) are no longer removed as specks: the cat and the butterfly have their eyes back.
- Eyes stay round and apart: a line next to an eye gives way, and the gap-filling for crayon coloring no longer glues an eye, smile or nose to the line beside it. Marks drawn closer than 0.4 mm get a 0.4 mm gap so they print as two.
- A pair of eyes gets the same shape and size, each where it was drawn.
- Kept dots are circled in blue on the preview. A pencil speck looks just like a dot, so `--no-dots <card>` removes them for that drawing (test drive 4's rainbow).
- Clicker assembly note: the ring goes through the tab halfway up the side.
- `--scale fig-01=1.5` makes one piece bigger (or smaller) than drawn, before the print fixes. The butterfly at 1.5 times keeps its two eyes and J-shaped smile.
- Ring eyes and little closed shapes keep the white inside them (the bird's ring-in-a-ring eyes, its outlined beak and heart cheeks, the ice cream's oval sprinkles), widened to a printable 0.4 mm where she drew a hairline.
- Checked against every real scan so far (pen, marker and pencil). 6 new tests.

## Figurine clickers, every color its own part (2026-11-11)

- Clicker keycaps can be puffy, raised lines or figurine (the kids' favorite). A shaped keycap prints face-up, so its post is a separate small piece glued into a dent in the keycap's back; the print notes say so. The clicker card now has the shape tick boxes.
- Every drawn color stays its own part (up to 8); a drawing with more colors than the 4 AMS slots gets a check line, and Claude asks Allen which share a spool.
- Earring hole 1.8 mm (was 1.5), same 1 mm to the edge.
- A clicker drawing smaller than 16 mm is scaled up by default (Allen's call); a setting keeps its size and grows the border instead.
- Poop container heads (duck, bear, heart) and screw-top heads stop facing front when screwed shut (they could turn about 45 degrees past front). 2 new tests.
- The name picture reaches up to the drawing box, so tall handwriting is no longer cut off at the top.
- Allen's prints: the cup clicker and Alison's pendant came out well.
- 4 new tests, 2 updated.

## Clicker case is a cup (2026-11-11)

- After the first printed clicker (switch top showing, keycap floating over a gap), the case is now a cup: the switch sits inside it, the keycap sits in its drawing-shaped opening with 0.6 mm to spare and its face 1.5 mm above the rim, and presses down into it. Nothing of the switch or the gap shows. Same overall height (about 25 mm plus the keycap), now one solid shape.
- Clicker keycaps are filled out behind the drawing to the switch's 15.6 mm square, so they cover it.
- The clicker's ring post is now a short tab halfway up the side (9.5 mm tall instead of the case's whole height). Its underside slopes back to the wall at 45 degrees, so the case prints with no supports (Allen: supports also filled the inside of the case).
- The assembled preview shows the keycap in the cup. Print notes and assembly steps updated. 1 new test, 2 updated.

## Pieces named after the kid (2026-11-10)

- New quick first step, `names`: every card's handwritten name line on one sheet. Claude reads it and runs with `--names key-01=Jack`, and every file, Bambu Studio part, preview and print note says `keychain-jack` instead of `key-01` (a second one is `keychain-jack-2`). The card number stays in the preview and still works for every flag. A blank name keeps the card number.
- Each plate gets a who's-who map (`plate-N-map.png`): the plate from above with each kid's name on their piece.
- The card's name label is now a bold "Your name:".
- The earring card says "Draw just ONE earring. We print a mirror-image pair." under the title (the title "Earrings (a pair)" read like "draw two").
- Earring pairs are now mirror images by default (Allen's call): the second one is flipped left to right.
- The name picture now starts where the line starts, so it shows only the handwriting (it caught the end of the bigger "Your name:" label).
- First real scan with the new card (a pendant): the handwritten name and the Figurine tick were both read correctly.
- A thin strip of color between two lines (a straw colored in yellow) is kept: the lines thicken on the paper side instead of over it, plain and with neat lines. 2 new tests (fail on the old code).
- A color that thins out to a faint streak past a line is joined back into one piece along that streak, 0.5 mm wide so it prints (her straw is now one continuous yellow strip). A plain dark bar between two patches is never bridged. 2 new tests.
- Clicker fit results recorded: switch hole 13.9 mm, keycap socket 0.10 mm (tested 2026-11-11).
- Clip pocket 11.2 mm, keyring hole 4.5 mm and necklace loop 3.5 mm recorded from the fit test (2026-11-11). Only the earring hole is left.
- `run --one-plate` puts everything (clicker cases and figurines too) on one plate in one 3MF, with print notes for the mixed plate. Plate-map labels no longer overlap on small pieces. 1 new test.
- Earrings hang from a 4 mm jump ring (Allen's call): a small tab above the balance point with a 1.5 mm hole front to back and 1 mm of plastic around it, instead of the sideways loop a jump ring could not get around. Fit pieces 7-9 are the new tabs; `fit-test --only earring_hole_diameter` prints just those three. 3 new tests, 3 updated.
- 2 new tests.

## Kids pick the shape on the card (2026-11-10)

- Every card (except clicker) now shows the five shapes under the name line, each with a small 3D picture the tool renders itself from a sample heart: Flat, Puffy, Raised lines, Puffy + lines, Figurine. The kid ticks one; no tick means flat. A "neat lines" box beside the name turns on tidy.
- The run reads the ticks and says so in each design's fixes; two ticked shapes use the stronger mark and warn. A style named for one card on the command line still wins; a style for all cards does not override a tick.
- Older cards still read (no ticks); the drawing box and markers did not move. The three kid rules ("use the colors in the printer", "big and bold", "color it in") moved to a compact strip between the bottom markers.
- Clicker keycaps can now be 16 to 40 mm (were 16 to 22); the clicker card's drawing box grew to match, so clicker cards printed before must be reprinted.
- 4 new tests.

## Milestone 3: clicker keychain (2026-11-10)

- Each clicker card makes two pieces. The keycap is the drawing as a flat charm with a 5.5 mm round post and the cross socket for the MX stem on its back, under the drawing's middle (a backer disc if the drawing is too thin there); it prints face-down with the charms. Clicker keycaps are always flat (the post is on the back).
- The case is shaped like the drawing (Allen's call): its outline 1 mm bigger all round, smoothed, never smaller than the 18.8 mm box the switch needs. A 1.5 mm lid holds the switch hole right under the keycap's post; below it a 15.6 mm square hollow 9 mm deep for the switch body and pins, a floor with a push-out hole, and a ring tab at the top, flat on the bed. It prints upright on its own plate, 0.2 mm layers, one filament, no supports (the lid overhangs the hollow by under 1 mm).
- Pressed all the way down, the keycap clears the switch housing by 1.5 mm (housing taken at 7 mm above the plate, the high end of the published 6.6 to 7).
- The ring hangs from a post at the top that stands the case's full height, the hole running left to right at half height, so the ring never passes under the case and the clicker sits flat on a table (Allen's call). Teardrop hole, no supports.
- The clicker card has a "cover the square" guide the size of the smallest keycap (16 mm), so the keycap covers the switch (Allen's call). A drawing still smaller is scaled up to 16 mm (never past 22 mm), with a note; only its size changes. The keycap post sits at the drawing's balance point, or as near it as fits.
- Sizes come from the fit test (switch hole, stem fit, ring hole), with a check line while untested. The case preview shows the clicker assembled. The glue-on fallback (a plain charm for a store-bought blank keycap) is one setting.
- `cards` now prints clicker cards too.
- 10 new tests. Not printed yet.


## Screw-top notes measure the head (2026-11-10)

- The twist-off head's print notes always said "no supports", but a downloaded model's head can overhang on its own (Sebo3D's duck: the beak, 109 mm² steeper than 45 degrees). The notes now measure the head and, when it overhangs, say to turn tree supports on for the head, as the original does. 1 new test.


## Switch housings in the fit test (2026-11-10)

- Checked established clicker designs (popular MakerWorld clickers, a clicker generator, keyboard builders): no clicker-specific standard; all use the MX keyboard standard (14.0 mm square cutout, 1.5 mm plate, plate top 5 mm above the PCB) and a printed fit test. The switch holes (13.9 / 14.0 / 14.1) already bracket it; the keycap clearances are now 0.10 / 0.15 / 0.20 mm, centered on the common printed-clicker default of 0.15 in 0.05 mm steps (they were 0.15 / 0.25 / 0.35).

- Keycap posts (pieces 13 to 15) are now the real keycap size, 5.5 mm round, as Allen asked, so the fit found is the fit the clicker keycap gets. Only the arm thickness varies (1.32 / 1.42 / 1.52 mm and 1.46 / 1.56 / 1.66 mm); the cross length is a fixed 4.2 mm, which keeps about 0.5 mm of plastic at the cross tips (a 0.37 mm wall on piece 15 otherwise). The guide asks Allen to report a cracked post.

- Allen's switch (photo): MX-style blue clicky. Fit-test pieces 10 to 12 are now small closed housings like the clicker case, as he asked: a 1.5 mm lid with the square hole (13.9 / 14.0 / 14.1 mm), a 15.6 mm square hollow 9 mm deep for the switch body and pins, and a floor with a 6 mm push-out hole to move the switch between the three boxes. The lid overhangs the hollow by only 0.8 mm, so no supports.
- 1 new test; the size test knows the taller pieces.


## Trying the 3D styles (2026-11-10)

- A sampler plate of the eight test-drive charms, two in each style (puffy, raised outline, puffy with raised outline, figurine front), and a picture of every charm in every style.
- Per-card styles and figurine options take the exact name of a second copy of a card (`clip-01-b`), not only the card number.
- A one-color line drawing (pencil, a single colored pen) gets its lines raised by the raised-outline styles, whatever their shade; before, only an ink dark enough counted, so the pencil butterfly and rainbow got nothing raised. A one-color colored-in area still gets nothing raised.
- Shaped pendants and earrings: the loop rises above the charm, and cutting out the colors cut notches into it where ink reached under it (the rainbow's sun rays). The loop now stays whole and the hidden bit of color is trimmed, with a note.
- 4 new tests.

## Eyes stay eyes (2026-11-10)

- The brown house creature (test drive 3) lost its eyes: on a 22 mm hair clip its 0.5 mm eyes sat 0.3 mm above the mouth, and thickening every line to 1 mm merged eyes and mouth into one blob. Thickening now never merges separate marks: each keeps at least 0.4 mm from its neighbor (or the gap she drew, if smaller), even if it then stays a little thinner than 1 mm. Tidy's redraw follows the same rule, and smoothing never wipes out a tiny mark.
- Also keeps the hair clip cat's whiskers apart.
- 2 new regression tests (plain and tidy).

## Tidy (2026-11-10)

- New option `--tidy` (every card) or `--tidy <card>`: a clean, sticker-like version of the kid's own lines. The outline color's strokes are redrawn along their middle at one even thickness (her typical line width, 1.0 to 1.6 mm), with wobbly and grainy edges smoothed. Eyes, noses, filled areas and separate dots keep their shape; other colors only get smooth edges and fill up to the outline, including the thin white sliver kids leave between coloring and outline. No AI, nothing leaves the session. Off by default.
- Checked on all eight test-drive cards and the six real drawings.
- 5 new tests: even width, smoother edges, eyes and a short mouth survive, colors meet a thinner outline with no gap, off unless asked and per card from the command line.


## Test drive 4 (2026-11-10)

Five cards in one Notes scan: a bird pendant, a butterfly keychain, two dog magnets and a rainbow pendant.

- The butterfly and the rainbow were drawn in pencil and mostly lost: gray marks were not ink. A pencil line is now ink when it is a thin gray stroke clearly darker than the paper right around it (its core at least 20 Lab units darker, growing along its grainy edges down to 10). Broad shadows are not lines, and drawings showing through from the back of the page (7 at most) stay out.
- The gray rim right next to existing ink is left out, so ink lines don't thicken; a pencil stroke touching ink is judged by the rest of it.
- The faint body outline of the real bug drawing is now found too, so the bug comes out whole instead of in pieces. The other real drawings gain 1 to 5% line area; the earlier test-drive scans are unchanged.
- 1 new regression test.

## Test drive 3 (2026-11-10)

A brown house-like character with a yellow window on hair clip card 01.

- The yellow window (7.8 mm² at real size) printed brown. A marker's color spreads over many nearby shades; the yellow was spread over 156, none big enough to start a color. Shades clearly unlike every color already found (more than twice the merge distance) are now pooled with their neighbors. Shades of a pen already found are not, so the real garlic drawing's blue pen stays one color; the six real drawings and the first two scans come out unchanged.
- 1 new regression test.

## Test drive 2 (2026-11-10)

Second real scan: a loaf-shaped cat on keychain card 01.

- Short slanted strokes (whiskers 1.7 mm long) were removed as specks: the length was measured upright, so a stroke at 45 degrees looked 1.44 mm, under the 1.5 mm that protects thin strokes. Marks are now measured along their length. Round dots are still specks. On the real drawings this also keeps three dashes of the bug's faint outline.
- 1 new regression test.

## Test drive 1 (2026-11-10)

First real scan: a cat on hair clip card 01, scanned with iPhone Notes.

- Scanned PDFs are read at the photo's own resolution. iPhone Notes makes 27 x 36 inch pages, so the old fixed 300 dpi blew the photo up 4x (8196 x 10753 px) and two of the four corner markers were missed. Now 1966 x 2579 px, all four found, ten times faster.
- When a card is missing a corner marker, the reader looks again on smaller copies of the image (for 48 MP phone photos too).
- A drawn color too small to print as its own color (the cat's 0.6 mm pink tongue) used to print in its neighbor's color without a word. Now a `check:` line says so and where it went.
- 4 new regression tests in `tests/test_real_world.py`.

## Figurines (2026-11-10)

- New style `figurine` for any card: the drawing's front inflated like a balloon, thick where the drawing is wide. One solid split into the kid's color parts.
- Flat back by default: still the card's hair clip, magnet, keychain, pendant or earring, at the card's size, printed face-up with no supports. The rounded front is capped per product (5 mm on hair clips, up to 10 mm on magnets).
- Round backs for a standalone 60 mm figure (`--figurine-back blank` or `mirror`); bottom flat, disc stand or round (`--figurine-base`); per card or for the whole run. They go on their own plates; print notes turn tree supports on, use 0.16 mm layers and say to peel the supports off.
- Fixed while building this: a figurine from a keychain card no longer gets the split-ring finishing step.
- Fixed for every style: where two crayon colors interlock (the candy corn), the traced outline of one color closed over the other's thin teeth, so the two color parts overlapped by a fraction of a cubic millimetre. Earlier colors now keep the shared border; overlap on all six real drawings is now zero. Regression test in `tests/test_real_world.py`.
- The test-drive parent page now offers the shapes (flat, puffy, raised outline, figurine) and still fits on one page.
- 20 new tests: one sound body with no part overlap for every back and base and every product, flat back on the bed, clip pocket and ring hole kept, dome caps, colors only on the front, size, flat bottom and plain disc, plates and notes, interlocking colors.

## Test drive (2026-11-09)

- `test-drive`: a parent page and six blank cards (two hair clips, two keychains, a magnet figure, a necklace) for trying the whole flow with one kid. A test renders every card and reads it back.
- Half-drawn (pre-set outline) cards are now only made with `cards --half-drawn`.

## Poop containers (2026-11-09)

- `poop-containers`: see-through party favors kids fill with printer poop and twist shut: round and hex jars, a bear whose head is the lid, a duck, and heart, star and cloud jars. Diamond mesh, right-hand screw lid that closes in one turn, no supports.
- `screw-top`: turns a downloaded poop-eater model's head into a twist-off lid (cut, threaded neck, threaded socket with a cone ceiling, filling hole, clearance for the turning head). Done for Sebo3D's voronoi duck.
- 32 new tests: watertight single bodies, no overlap closed or while unscrewing, right-hand thread, no supports, see-through and fillable, screw top on a stand-in model.

## Real drawings (2026-11-09)

- Tested on six real kids' drawings (MIT-licensed examples) placed on cards: bold marker, crayon, thin gray pen, faint pink pen, ballpoint with a hard shadow, faint light-blue pen. Before: two found no ink, faces lost their smiles, crayon striped, eyes vanished, pale inks started on white. After: all six come out faithful.
- Ink detection finds faint colored pens, keeps 1-2 pixel lines, removes guide colors only near printed guides.
- Thin short marks are no longer specks; crayon gaps under 0.5 mm are filled.
- Color separation keeps small dark colors (eyes) under the 3-color cap; colors are judged by their strongest pixels; inks never start on white.
- `tools/try_real_drawings.py` repeats the check. 6 new regression tests rebuild each failure on synthetic cards.

## Shape styles (2026-11-09)

- New styles for every product: puffy, outlined (raised dark outline) and puffy-outlined, per run or per card with `--style`. Flat stays the default.
- Fix: flat pieces are now built mirrored. They print face-down, so without this the face read backwards when turned over.
- Previews show the style and a 3D view of the front; print notes explain face-up printing.
- 30 new tests: every style on every product is one watertight body with no overlapping parts, colors on top, the outline raised by 0.6 mm, the clip pocket and sideways loops still correct, flat faces reading right when turned over.

## Simplified, plus pendant, earrings and magnet figures (2026-11-09)

- Every distinct ink color becomes its own named part; the run never stops to ask about colors. Loaded slots, if set, give each part a starting spool. Calibration card, strict mode (`--ask-colors`), swap plates and chips are optional.
- Necklace pendants and earrings: a loop on top with the hole running left to right, above the balance point, flush with the face, support-free. Earrings come as a pair (identical or mirrored) or as studs.
- Magnet figures: flat back for a glued-on magnet.
- Products are for everyone (earrings for adults); one set of cards for all.
- Fit test: sideways earring and necklace loops replace the jump-ring holes and magnet pockets.
- 11 new tests, including that loop holes run left to right, never front to back, sit over the balance point and leave the face colors clear.

## Milestone 2: party batch and loaded palette (2026-11-09)

- Loaded AMS slots in `config.yaml`, with `load` and `slots` commands; spool swaps in plain words become one command.
- Kid cards now say "Use the colors in the printer" (printer picture), "Big and bold" and "Color it in".
- Half-drawn cards: cloud, heart, cat, star and bow outlines printed in black, two of each per product, read as part of the design.
- Marker calibration card: one box per loaded filament; scans are read by `calibrate` or straight from a batch folder, and the marker colors are saved into config.
- Kid ink is matched to the calibrated markers. Colors that aren't loaded become flagged parts and one question per batch (nearest loaded color, or own plate with a spool swap); nothing is merged silently. A batch also asks once if the calibration card hasn't been scanned.
- Swap plates with take-out and put-back steps in the print notes, printed after the plates without swaps.
- Filament chip plate (`chips`): one tag per loaded spool with its slot number cut in, notes for Print sequence By object.
- 15 new tests, including a calibration scan plus eight cards in one request becoming one plate with only the loaded spools.

## Milestone 1: cards, hair clips and keychains (2026-11-09)

- `python -m charm_maker cards` writes the design-card PDF (hair clip and keychain cards, 10 each) with ArUco markers, light guides, kid-facing pictures, a name line and a 50 mm check ruler.
- `python -m charm_maker run` turns photos, HEIC files or PDF scans of filled-in cards into packed plates: marker reading and straightening, lighting flattening, guide removal, black plus one color separation, speck removal, hole filling, thin-line thickening, die-cut border, bridges, corner rounding, clip pocket or ring tab, flush 0.6 mm color face, Bambu-style multi-part 3MF plus a plain 3MF and STLs, per-design previews at actual size and 4x, a contact sheet, print notes and a JSON summary per design.
- Drawings on plain paper work with `--product`; filament overrides with `--map`.
- 21 new tests, including an end-to-end run on synthetic warped card photos that checks the scale (a 60 mm ring on the card becomes 20 mm), guide removal next to yellow, logged fixes, watertight single-piece solids, pocket and hole walls, plate limits and file structure.

## Milestone 0: fit test (2026-11-09)

- `config.yaml` with every product, hardware size, fit-critical value (with `tested` flags) and an empty filament list.
- `python -m charm_maker fit-test` builds an 18-coupon single-color fit plate plus one figure stand: 3MF with named objects, one STL per piece, a merged STL, a shaded preview, an actual-size plan view, stand views and a printable guide (Markdown and PDF).
- `python -m charm_maker fit-results` writes Allen's results into `config.yaml`.
- Figure stand builder (`charm_maker/stand.py`) with the teardrop washer recess.
- 12 automated tests: watertight single-part solids, sizes, pocket and hole diameters, wall thickness, stand recess volume, plate layout, config writing.
