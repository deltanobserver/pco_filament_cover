# Prusa CORE One — magnetic spool cover (v6)

A shallow frame, screwed together from four corners, with a clear window that closes the spool recess on the right side of a **Prusa CORE One / CORE One+**.
Twelve disc magnets hold it to the steel border without covering any of the panel's screw holes, two side nubs are the hand holds, and two low baskets in the bottom corners hold the desiccant. The joint screws sit inside the frame, out of sight.

![Front](cad/renders/front.png)

> **Status: CAD done, the v6 joint has not been printed yet.** Do the checks below before printing the corners.

| | |
|---|---|
| Frame | 330 × 332 × 40 mm, 14.6 mm walls with the magnets buried in them, 28 mm rim, 16 mm rounded corners; 348 mm wide over the nubs |
| Space inside | 34 mm from the steel to the window, plus the printer's 80 mm recess |
| Window | 3 mm cast acrylic, 295 × 297 mm, **±5 mm** (290–300 × 292–302): one cut from an A3 sheet |
| Magnets | 12 discs, 12 × 3 mm, in 20 pockets (6 top, 6 bottom, 4 each side); 8 pockets are spare |
| Joints | 4 keyed laps, 20 mm long, each with two M3 × 8 screws into M3 × 4 × 5 heat-set inserts; heads sit 0.4 mm below the surface |
| Hand holds | 100 mm long, stick out 9 mm, 16 mm finger gap behind |
| Baskets | 2 × 64.5 × 30 × 50 mm, about 158 cm³ together, 10 mm clear of a 200 mm spool |
| Mass | about 1.39 kg with window, magnets, screws and empty baskets, if the plastic is solid; less with 15 % infill |

## Check on the printer first
1. **Panel:** the recess opening should measure about **302 × 297 mm**. Prusa's CAD is for the original CORE One.
2. **Depth:** the spool and holder must stick out **less than 34 mm** past the steel border.
3. **Magnets:** a disc should sit flush in `disc_test_bar.stl`.
4. **Holding power:** print `disc_test_bar.stl`, fix 4 discs flush in it, stick it to the printer's side with the long edge level, and hang a weight from the hole. It should hold **650 g** without creeping overnight. That means 12 discs hold about 1.9 kg, twice the loaded cover (estimated at 0.9 to 1.0 kg with 15 % infill). If it holds less, fill the spare pockets.
5. **Joint:** print `joint_test_A` and `joint_test_B` (26 g). Melt two inserts into A, slide B on and screw them together. The faces should line up, the inserts should grip, and the heads should sit below the surface. If the inserts are loose or too tight, change `insert_hole_d` (now 4.6 mm); if the pieces won't slide together, raise `key_clear`.

## Print (PETG, no supports)
| File | Qty | Notes |
|---|---|---|
| `corner_TL`, `corner_TR`, `corner_BL`, `corner_BR` | 1 each | rim face down, as exported |
| `basket` | 2 | same part both sides |
| `disc_test_bar`, `joint_test_A`, `joint_test_B` | 1 each | print first |

0.2 mm layers, 4 perimeters, 15 % infill, 5 top and bottom layers, elephant-foot compensation on.

## Assemble
![Joint, cut through a screw](cad/renders/joint.png)

1. Melt the 8 inserts (M3 × 4 × 5) into the outer tabs from the inside: 4 in `corner_TL`, 2 each in `corner_TR` and `corner_BR`. Stop 0.4 mm below the surface and trim any plastic that stands proud, or the joint won't close.
2. On a flat board, face down, slide TR onto TL and BL onto BR. The ridge runs in the groove. Then slide the two halves together. Push each joint shut on the inside, check the frame is square, and tighten the 8 screws (M3 × 8) from inside the frame. Snug is enough. No glue.
3. Peel the film back 20 mm around the window's edge and scuff that border. From behind, lay the window on the rim and centre it with card strips. Run a bead of epoxy along its edge, onto the rim and wall beside it. **Keep glue out from under the window**: the ledge is flat, with no groove to stop glue creeping into view. Gluing the window bridges the joints, so do it last; the frame can't be taken apart afterwards.
   When it has set, glue a basket to the floor in each bottom corner, 1.5 mm from the side wall and 1 mm in from the back face.
4. Glue 3 magnets into each corner piece: the pockets 30 mm and 140 mm from the middle of the top or bottom edge, and the one 50 mm from the middle of the side. Set them flush, cured against a flat steel bar with baking paper between.
5. Fill the baskets from the top with the cover off the printer. Keep the cover upright, or the desiccant falls out.

## Change it
Edit `design/parameters.json`, then run `tools/make_cad.sh` (needs `solidcraft-cli`). It stops if a size, model or STL check fails.
Details: [review notes](cad/pco_filament_cover_REVIEW.md), [bom.csv](bom.csv). The previous design is in [docs/archive-v3](docs/archive-v3).

## License
MIT, see [LICENSE](LICENSE). Prusa's panel CAD isn't included: [cad/reference/SOURCES.md](cad/reference/SOURCES.md) says where to get it.
