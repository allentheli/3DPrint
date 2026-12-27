# Battle disc game: project brief

Saved from Allen's brief of 2026-12-11, word for word below the line, except the last section, which his
message cut off (see the note there). His job 1 results, a design update and job 2 (2026-12-12) are added at the end,
also word for word: **where the design update differs from the earlier sections (rules, classes, the open problem),
the update wins.** What has been built and decided since is in `PROGRESS.md`: read it first. His bigger picture
(history, physics model, cast, arena, rules, print rules) is `research-brief.md`, his own document. The rest of this
repository is the Charm Maker and other models (`../CLAUDE.md`); this game lives only in this folder.

---

## How to work with me
- I don't code. Write and run everything yourself, and explain results in plain language.
- Make implementation choices yourself. Ask me only about game-design decisions.
- Printer: Bambu Lab X2D, sliced in Bambu Studio. All printed parts are PLA. No TPU. A steel washer sealed inside a piece is allowed later for weight.
- Play surface: a wooden table. Players are adults and children aged 4 and 7, so no sharp points and no small loose parts.
- First, save this brief as CLAUDE.md in the project folder. Keep a PROGRESS.md log of what you built and decided, so a later session can pick up.

## The game
A two-player tabletop game based on 鬥片 / 拼拼 (尪仔仙), a Taiwanese children's game from the 1990s. Players take turns flicking a flat plastic piece with one finger. Landing on top of an opponent's piece captures it.

Flicks are part of the skill:
- Straight flick: the piece slides.
- Down-and-forward flick on the back edge, like a skateboard ollie: the piece hops.
- Hard downward flick: the piece can fly and may flip.
- Small flick when the target is close.

Draft rules: one finger, one motion. Stacking on top captures. A piece that ends up under another is out, whoever shot. A piece that leaves the table is out. A piece that lands upside down plays on.

## Design so far (all untested)
- Base piece: about 40 mm across. Originals were 2 to 4 mm thick and weighed 2 g or less. Both thin and thick ones existed, so thickness can vary by class.
- Five classes are drafted as small variations of the base piece: Flat (round pawn), Curl (teardrop, strong attack, weak defence), Pagoda (octagon, domed faces), Idol (larger commander with a raised figure), Ram (hexagon slab that slides and cannot hop). Classes differ modestly, so skill can beat class.
- A piece can be built from more than one printed part, for example a base with a design that fits on top. Keep the working rim in one part, so the edge stays crisp and no seam lands on it.
- Version 1 is pieces only: two teams with identical pieces in two colours, played on a bare table. Version 2 adds an arena with walls. Themed teams, such as mermaids against unicorns, come later.

## The open problem
The base piece is the least certain part. A down-and-forward flick tips the nose up only if the finger presses on a part of the piece that hangs past its resting footprint. Call that overhang the band. The working theory is that the band must be a few millimetres wide for a fingertip, and wide compared with the thickness, so a narrow 45° chamfer may only slide. A straight back edge, as on a hexagon, may also tip more steadily than a round one, because it rocks on a line and not on a point. All of this is untested, and the first print exists to test it. Solid PLA is also heavier than the originals.

## Roadmap
1. First print: fifteen plain test pieces (this job).
2. Lock the base piece from my flick-test results.
3. Five classes as plain shapes, two of each.
4. Final two-team set for version 1.
Later: the arena (version 2), then themes. Do only step 1 now.

## Job 1: fifteen test pieces
Write one parametric script (CadQuery or OpenSCAD, whichever you can run and verify) that builds every part from a single parameter table and exports one STL per printed part.

Geometry: the plate-side face is at Z = 0 and the upper face is at Z = T. Each face has an edge given as lift × width: a straight cut that starts on the face, at a distance of width in from the outline, and ends on the rim at a height of lift from that face. So 0.6 × 0.6 is a 45° chamfer, and 0.6 × 4.0 is a slope of about 8.5°. Square means no cut.

Outlines: P1 to P12 and P15 are discs 40.0 mm across. P13 and P14 are regular hexagons, 40.0 mm across the flats, with corners rounded to a 2 mm radius. On the hexagons the edge cut runs square to each side and follows the rounded corners.

| ID | T (mm) | Plate-side edge | Upper edge | Print | Tests |
|---|---|---|---|---|---|
| P1 | 1.6 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Thinnest |
| P2 | 2.0 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Reference |
| P3 | 2.4 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Thickness step |
| P4 | 3.0 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Thickness step |
| P5 | 3.0 | 0.6 × 0.6 | 0.6 × 0.6 | Light: 2 walls, 3 top and bottom layers, 10% infill | P4 with less weight |
| P6 | 3.0 | 0.6 × 0.6 | 0.6 × 5.0 | Solid | Thick, wide band |
| P7 | 2.0 | 0.6 × 1.0 | 0.6 × 1.0 | Solid | Edge of about 30° |
| P8 | 2.0 | 0.6 × 0.6 | 0.6 × 3.0 | Solid | Wide band, one face |
| P9 | 2.0 | 0.6 × 0.6 | 0.6 × 5.0 | Solid | Wider band, one face |
| P10 | 2.0 | 0.6 × 4.0 | 0.6 × 4.0 | Solid, with supports | Wide band, both faces |
| P11 | 2.0 | 0.6 × 0.6 | Square | Solid | One-sided chamfer |
| P12 | 2.0 | Square | Square | Solid | Control: should only slide |
| P13 | 2.0 | 0.6 × 0.6 | 0.6 × 0.6 | Solid | Hexagon version of P2 |
| P14 | 2.0 | 0.6 × 0.6 | 0.6 × 5.0 | Solid | Hexagon version of P9 |

P15 is a two-part piece that gets a wide band on both faces without supports:
- Base: a disc 40.0 mm across and 1.4 mm thick. Plate-side edge square, upper edge 0.6 × 4.0. Engrave a locating circle 32.4 mm across, 0.3 mm deep and 0.4 mm wide, on the plate-side face.
- Foot: a disc 32.0 mm across and 0.6 mm thick.
- I glue the foot to the centre of the base's plate-side face. Assembled, the piece is 2.0 mm thick with a 4 mm band lifted 0.6 mm on both faces.

Details:
- Round sharp corners by about 0.2 mm where the geometry allows.
- Engrave the ID 0.3 mm deep in the centre of both faces, about 8 mm tall, readable on each face. On P15, engrave the upper face of the base only.
- Add a 2 mm dot, 0.3 mm deep, beside the ID on the plate-side face only. Skip it on P15.
- Report each part's volume and its mass at 1.24 g/cm³. Solid discs should run from about 2.4 g (P1) to 4.6 g (P4).

Checks before you hand over:
1. Measure each mesh: size, thickness, and the lift and width of each edge. Show a table against this spec and flag anything off by more than 0.05 mm.
2. Confirm every part is watertight.
3. Render a cross-section image of each part and one sheet of top views, and look at them yourself. For the hexagons, cut one section through the middle of a side and one through a corner.

Deliverables:
- One STL per printed part, plate-side face down: P1.stl to P14.stl, P15_base.stl and P15_foot.stl.
- The script and its parameter table.
- A README with the print settings, click-by-click Bambu Studio steps, and the flick test. Include how to give P5 its light settings and P10 its supports when all parts share one plate, and how to glue P15. Check current Bambu Studio documentation for these steps instead of relying on memory.
- A one-page printable tally sheet for the flick test.

Print settings: PLA, 0.4 mm nozzle, 0.12 mm layers, 100% infill for solid parts. Elephant-foot compensation on, at about 0.15 mm. Supports for P10 only. P7's plate-side edge is a steep overhang: print it without supports. Print all parts flat on one plate, and have me note whether the plate is smooth or textured.

Flick test:
1. Quick screen: 5 straight flicks and 5 down-and-forward flicks per piece. Note whether it slides, rocks or hops, and roughly how far

> **Note (2026-12-11):** Allen's message ended mid-sentence here. Later the same day he dropped the written flick
> test and the tally sheet: "I will judge the pieces by feel." See `PROGRESS.md` for how he wants handovers.

---

## Job 1 results (Allen, 2026-12-12)

Job 1 results: I printed all fifteen and flicked them. They are all far too flat. Only the wide-band pieces (P6, P8, P9, P10, P14) lifted at all, and only a little. The narrow 45° edges did nothing.

## Design update (Allen, 2026-12-12; replaces the earlier design, rules and classes where they differ)

- The band is the engine: the ring around the edge of the underside that slopes up off the table. Lift is the gap under the rim. Width is how far in from the edge the slope starts.
- Moves: a straight push slides the piece. Down and forward on the band tilts the front up, and the piece slides nose-high onto a target. A quick down flick on the band makes it fly and flip. A sideways flick on a part that sticks out makes it spin.
- Rules: any overlap wins, meaning a piece with any part resting on top of an enemy piece captures it. A piece that ends up under another is out. A piece that leaves the table is out. No single capture ends the game.
- A piece has two parts. The base carries the band and decides how the piece moves. The top is a solid cap that rises 1 to 5 mm out of the base, and decides how the piece defends and reaches. A hexagon plug on the top's underside presses into a hexagon hole through the base. Bases print band-up. Tops print upright on supports.
- Rules for tops: a defensive wall or dome runs flush to the base's outer edge, because any bare ledge is a way in. A part that sticks out past the rim hangs about 1 mm below the top of the base, so it meets other rims and does not glide over them. Parts can stick out a long way, and a top can carry several.
- Bases are band recipes, still untested: balanced, glider (low lift on a wide band) and flyer (high lift on a steep band).
- Version 1 theme: cats in costume, in two colours with the same cast: cat-cat (the pawn, several copies), unicorn cat (horn), princess cat (dome), wizard cat (hat and staff), mermaid cat (tail), fairy cat (wings) and shield cat (wall). The art is not started. This job uses plain stand-in shapes.

## Job 2: band and top test pieces (Allen, 2026-12-12; replaces any earlier Job 2)

Same script and rules as Job 1: engraved IDs where they fit, checks run by you, no extra documents. Every base piece is a disc 40.0 mm across, printed flat. The band is on the upper face, and I play that face down. Unless stated otherwise, the plate-side edge is 0.6 × 0.6, the rim is 1.0 mm thick, and the print is solid with no supports.

Band grid, as lift × width:

| ID | Band | T (mm) |
|---|---|---|
| B1 | 1.2 × 5 | 2.8 |
| B2 | 1.2 × 8 | 2.8 |
| B3 | 1.8 × 5 | 3.4 |
| B4 | 1.8 × 8 | 3.4 |
| B5 | 1.8 × 11 | 3.4 |
| B6 | 2.6 × 5 | 4.2 |
| B7 | 2.6 × 8 | 4.2 |
| B8 | 2.6 × 11 | 4.2 |

Variants:
- B9: B4 with the band as a circular arc, not a straight slope. It leaves the face smoothly, 8.0 mm in from the outline, and reaches the rim at a lift of 1.8 mm.
- B10: B4 with a round pocket 18 mm across and 2.2 mm deep in the centre of the upper face, to cut weight. Engrave its ID on the plate-side face only.
- B11: B7 with a round pocket 18 mm across and 3.0 mm deep in the centre of the upper face. Engrave its ID on the plate-side face only.

Wildcards:
- B12, tail ramp: T 3.4 mm, with a 0.6 × 0.6 edge all round on both faces. Then cut the upper face with one flat ramp at the tail. The ramp starts on a straight line 10 mm in from the edge and reaches a lift of 1.8 mm at the tail tip. Engrave a small arrow on both faces that points away from the tail.
- B13, thin saucer: a shell 1.4 mm thick and 40.0 mm across. The underside is flat out to 17.5 mm from the centre, then rises at 45° to reach 2.5 mm above the table at the rim. Cut the rim vertically and round its top corner. The piece is about 4.5 mm tall. Print it with the flat centre on the plate.
- B14, B4 the other way up: the same shape as B4, exported with the band facing down. I print it with supports under the band.

Socket and tops:
- S1, socketed base: B4 with a regular hexagon hole straight through its centre, 12.0 mm across the flats. Round the hexagon's corners to 0.6 mm and add a 0.3 mm chamfer at both ends of the hole. Engrave its ID on the plate-side face, between the hole and the rim.
- Every plug is a hexagon prism 2.5 mm long with corners rounded to 0.6 mm and a 0.3 mm chamfer on its end. It pushes into S1 from the top face.
- TP1 to TP4, fit tiles: a round tile 20 mm across and 1.2 mm thick with a plug on one face. The plugs measure 11.8, 11.7, 11.6 and 11.5 mm across the flats. Engrave 8, 7, 6 and 5 in the tile face. Print these tile-down with the plug pointing up.
- C1 to C7 are tops: solid caps that sit on S1 and rise out of its top face. Each has an 11.7 mm plug on its underside and prints upright, plug-down, on supports. Round the top edges by 0.6 mm.
- C1, flat with a ledge: round, 34 mm across and 2.0 mm thick.
- C2, dome to the edge: round and 40 mm across, so it is flush with the base's outer edge. It is 1.2 mm thick at the edge and rises in a smooth dome to 4.0 mm at the centre.
- C3, shield wall: round, 40 mm across and 2.0 mm thick. Add a wall on the outer edge, 2.5 mm thick and 5.0 mm tall measured from the cap's underside, running one third of the way round. Round the wall's ends.
- C4, C5 and C6, one arm: C1 plus a straight arm 6 mm wide whose top is level with the cap's top. The arm runs from the centre to 24, 28 and 34 mm from the centre, so it sticks out 4, 8 and 14 mm past the base. From 20.4 mm outward, the arm's underside drops 1.0 mm below the cap's underside, so it hangs just below the top of the base. Give the arm a fully rounded end and point it at a corner of the hexagon.
- C7, wings: C1 plus two such arms on opposite sides, each sticking out 8 mm past the base.

Plates: put B1 to B13, S1 and TP1 to TP4 on plate 1, printed with supports off. Put C1 to C7 and B14 on plate 2, printed with supports on. Tell me the Bambu Studio steps for the supports.

Report each part's mass. Expect about 3.7 to 3.9 g for B1 and B2, 4.0 to 4.6 g for B3 to B5, 4.7 to 5.6 g for B6 to B8, 3.6 g for B10, 4.2 g for B11 and 3.8 g for S1. Give me the STLs and only what I need to print them.

## Job 2 results (Allen, 2026-12-12, word for word; my questions in brackets)

the edges r not sharp enough, the band doesnt go all the way up to the top? so a lot of times the piece just bump into
each other instead of going over?

1. [your picks for glider, flyer, balanced] in terms of the band and shape, B1-8 all works
2. [too much: rocking, sliding] the choices r above, there will be a variety
3. [B9 vs B4] doest really matter
4. [weight: B10, B11 vs B4, B7] doesnt really matter, but with the tops going just need more sturdy
5. [B12, B13] drop
6. [B14 vs B4, supports] it was still kind of hard to peel off, I want the peices to be modular, so it can print separate
7. [does a top's weight reduce the hop] doesnt matter
8. [can the band still be pressed through C2's dome edge] yeah
9. [arms C4 to C6] its all fine
10. [C3's wall, C7's wings] the wall is good, C7 dont really spin, the bottom was not smooth enough, which is fine,
11. [push the 85 or 90 tile out by hand] yeah both can be pushed out, but 90 is just slightly on the tihgt side, I thought
    we settled at 11.88

the top is prob at the right height, ideally it doesnt go taller than what we have now

## Bases and toppers; job 3 (Allen, 2026-12-12, word for word)

ok we can do a job 3, but in addition to what we just discussed, I also want to add the following
now we have a few different types of bands, I want u to assign them to different shapes of outline below and also review
the rest

- Every topper must fit every base.
- Four base outlines: round, hexagon, flower and star. Each follows three rules. Nothing sticks out past a shared circle 40.0 mm across. Every base touches that circle at six ports: arcs 6 mm long, centred on the six corners of the hexagon hole. Every base keeps a solid middle 32 mm across, where the cat sits. Between ports the outline cuts inward.
- Footprints are round. Each band's width sets its footprint: the footprint's diameter is 40 mm minus twice the width. The band is a ruled surface: straight lines running outward from the footprint's edge, on the table, to the outline's edge, at the band's lift.
- All bases share one height: that of the tallest band I picked. A band with less lift gets a thicker rim.
- Toppers are the cat itself: outline, costume and working parts, with no round background, rising 1 to 5 mm from the base, with the hexagon plug. They print upright on supports.
- Any part of a topper that sticks out past the 40 mm circle points at a port, and its underside drops 1.0 mm below the top of the base, starting 20.4 mm from the centre. Parts that run along the edge, like a dome or a wall, end in the same lip, and a wall's ends sit on ports.

Job 3: the four outline bases.
- Round: the full circle.
- Hexagon: straight lines between the port arcs.
- Flower: six rounded petals that run along each port arc and sweep in to a valley 16 mm from the centre, midway between ports, valleys rounded 2 mm.
- Star: straight lines from each port arc to a valley 16 mm from the centre, midway between ports, valleys rounded 2 mm.

Each base has its assigned band, a round footprint, and the hexagon hole, 12.0 mm across the flats with its corners on the ports. Keep at least 3 mm of band everywhere and 2 mm of footprint around the hole. If a combination breaks that, shrink the footprint as little as possible and tell me. Engrave each base's ID on the deck between the hole and the rim. Print band-up with no supports. Same script and rules as before, checks run by you, no extra documents. Report each part's mass, and give me the files and only what I need to print them.

## The walls (Allen, 2026-12-12, word for word)

I am torn on what to do with the walls

Let's just do no wall

I think that would be best?

What was asking is whether u think no wall would be best

## Crisper hexagon and star (Allen, 2026-12-12, word for word)

I want the hexagon and star to have crisper/sharper edges

## Tops: two sets; cat tops first (Allen, 2026-12-12, word for word)

(With his concept sheet `Cat_tops_character_concepts.pdf`, "Cat tops, second concept pass": cat-cat (pawn), unicorn
cat (reach), princess cat (defence), wizard cat (lever), mermaid cat (launcher), fairy cat (spin), shield cat (wall);
style rules: one plum outline everywhere, every cat its own coat, one body, seven costumes, the costume does the work in
play, coral and mint rings mark the teams; "On the printed piece, each shape becomes a low rounded mound, 1 to 5 mm
tall." Not in git: a new session asks him to upload it again.)

ok as that is printing, we can work on the top now, I want two sets of tops, one as the cat army as it is, the other one
inspired by the chinese chess
we will work on the cat top first, now the "weapons" of those need to come out more

## Cat tops, on the first sheet (Allen, 2026-12-12, word for word)

the hermaid tail fins r facing the wrong way, it should face outward
and the cats done look as cute as the original
the come should be similar to the prior ones we printed too
the wizzard head can come out too and should be a little slopped so people can slide off
the fairy doesnt need to spin, wings can be a little shorter maybe 12 and 8mm?

can loose some of the pattern or detail if you need to, and we just need the cat itself not the background

## Cat tops, on the second sheet (Allen, 2026-12-12, word for word)

mermaid cat is missing one ear
the shield cat's tail has an extra piece of back ground near the 5:00
and if u need to check the charm maker skills that we made in github that convert's kids drawing into 3d printing

## Cat tops in 3D (Allen, 2026-12-12, word for word)

I think only the princess should be the dome rounded shape, the others maybe outlines? with the exception of their
weapons if applicable

make the color two tone

just like black and while or which every 2 color I choose for each team

the princes rim can just be circle dont worry about the little circle pattern

the wizzard wand needs to be more attached to the body probably?
and give the cat tails some pattern or stripe, it all look like bananna now
give some scales to the mermaid tail
and lines to the unicorn horn
the shield top can just be blank or dots

maybe the unicorn should still have rainbow tail pattern

## Plug and topper height after more play (Allen, 2026-12-12, word for word)

alrite I test played it some more, 11.85 would be better, 11.88 is too tight somehow on the job 3 plate, and I want the
topper to not be too thick (with the few exceptions that we made), it makes it harder to get on it
how tall was the topper piece that we made at job 3

## Cat tops: princess, mermaid, wings (Allen, 2026-12-12, word for word)

complete the circle on the princess, and the mermaid's half should be a complete line instead of dotted lines, and the
the wing some slight patter so its clear that those r wings

do u think we can go lower than 2mm?

## Cat tops at 1.6 mm (Allen, 2026-12-12, word for word)

ok lets do 1.6, and I want the lines to be smoother, like the scales, cat tails, wizard, etc. the inner side vertical
part of the shield should be one solid color, there is some pattern on them

## Supports (Allen, 2026-12-12, word for word)

r we using the PETG support?

ok it doesnt have the support on, I'll try without PETG, what setting should I use with just normal PLA support

## Outline colour (Allen, 2026-12-12, word for word)

outline should be black, but the underside doesnt need to be

## Cat tops printed (Allen, 2026-12-13, word for word)

I printed the toppers, few of them few a little loose in the discs printed for job 3

what size r they in the last plate

I wonder if the printed printed it smaller somehow when we use the support and did it right side up, because the prior
test plate when we did 11.85 it was fine

ok I measured it, 11.85 plug measured at 11.3-11.4-11.5 from parallel sides to parallel sides, and the printed tops are
similar, but when I try to put the top through the base from the other end (the side of the band, it fits good, but
the right way it is too loose, is the base thing not a cylinder? or is it something with printing? the elephant foot?)
how can we fix

how long is the hexagon hole

and give me the final bases

## Worried about the next plate (Allen, 2026-12-13, word for word)

was the test peg length in the prior plates longer than the topper plate before the mod?

I am worried about printing another plate of the topper set and it wont fit, since the test plug fits but the topper
didnt for some reason

whats the point of the bit thinner one

its C

is there room to put more bases on there? so it can print overnight

we dont need to fit 30

just whats realistic is ok

## Name and storage box (Allen, 2026-12-13, word for word)

I want a name for the game in English and Chinese and make a storage box for it
I ended up gluing the top and the bottom since even with the changes it still prints loose
So the storage box should have two compartments that would fit the 14 pieces (two identical teams)
I need a few name suggestions, the working name is rune clash: battle disc game
Chinese would be xx之鬥： 現代鬥片

I found https://makerworld.com/en/models/1613400-customizable-box-with-slide-lid-parametric-box?from=search#profileId-1702185
give me the dimension that you think we need, and I can come up with it

then once we have it then you can design the top, and add a partition so the team can be stored separately

its ok if the pieces are laying on top of each otehr
they can be stacked even more, kind of just thrown in there

lets go with Flick Clash 彈指之鬥

(With his box file `Box_with_Slide_Lid.3mf`, made with MakerWorld's customizer from model 1613400: 120 x 105 x 30 mm
outside, a divider across the middle. Not in git: a new session asks him to upload it again.)

would it fit?

## MakerWorld (Allen, 2026-12-14, word for word)

Ok so I want to publish it on makerworld. Organize it into 4 plates. One is the top and the other is the base and there
should be a few extra round ones so the numbers match. And the box on the 3rd plate all in one file. Look at the
pictures to figure out which base goes into which character top, and they should be glued. And the rule is two
identical team facing each other and whoever runs out of pieces first looses. And write up a nice passage for it too
and the tradition and back ground etc

(With his photo of the two finished, hand-coloured teams; not in git.)

## Game manual (Allen, 2026-12-14, word for word)

Once those r all done, make a game manual
And we also need to say battle disc game, and also the color is colored after it's printed by acrylic marker and user
can do what they want

## The lid stays (Allen, 2026-12-14, word for word)

No don't change the lid, since I already am printing it so it needs to match

## Rules for the manual: standby, more players, house rules (Allen, 2026-12-14, word for word)

the manual is close, each get seven, but only one piece from each team play first while the others r on standby off
the field
more than 2 people can play at a time, each controlling their own piece
and also encourage people to come up with their own house rules etc

and write another section that is a little more nostalgic for this tradition

## Remember, in Chinese too (Allen, 2026-12-14, word for word)

love the remember passage, do it in traditional chinese too

and with all those in mind update the description too

## The bases, and 啪 (Allen, 2026-12-14, word for word)

say something that the bases are carefully designed to get the lift etc
啪 is better

do u think its too much or complicated?

ok yeah do that

## Fingernails (Allen, 2026-12-14, word for word)

on the PDF the how to play, 1, 2 and 4 panel, the lighter part of the finger (the finger nail) should be facing up

## The photo as printed (Allen, 2026-12-14, word for word)

(With his photo of one finished, hand-coloured team on a wooden table; not in git.)

Make pieces in this photo into the original black and white like if the kids have not colored them as if they just came
out of the printer so people know what the printer looks like

keep working at it
I am thinking whether we should share the box, I am concern about the license on it

## Compare with the print files; our own box (Allen, 2026-12-14, word for word)

u need to compare it to the print files, some of them are off

ok design it so it looks similar enough that I dont need to print another box

## A GIF of play (Allen, 2026-12-14, word for word)

(With his video IMG_0061.mov, 2.9 s: the princess cat flicked onto the fairy cat; not in git.)

Make this into a gif so I can upload

## Box fit (Allen, 2026-12-14, word for word)

the box and lid would fit ok?

## No supports for the box (Allen, 2026-12-16, word for word)

I want to do the box without support
