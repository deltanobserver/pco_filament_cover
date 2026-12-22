# Prusa CORE One — magnetic spool cover (v4)

A shallow glued frame with a clear window that closes the spool recess on the right side of a **Prusa CORE One / CORE One+**.
Twenty disc magnets hold it to the steel border, two side nubs are the hand holds, and two low baskets in the bottom corners hold the desiccant. No screws.

![Front](cad/renders/front.png)

> **Status: CAD done, nothing printed yet.** Do the three checks below before printing the corners.

| | |
|---|---|
| Frame | 330 × 324 × 40 mm, 10.5 mm walls with the magnets buried in them, 24 mm rim, 12 mm rounded corners; 348 mm wide over the nubs |
| Space inside | 34 mm from the steel to the window, plus the printer's 80 mm recess |
| Window | 3 mm cast acrylic, 303 × 297 mm, **±5 mm** (298–308 × 292–302): one cut from an A3 sheet |
| Magnets | 20 discs, 8 × 3 mm (6 top, 6 bottom, 4 each side) |
| Hand holds | 100 mm long, stick out 9 mm, 16 mm finger gap behind |
| Baskets | 2 × 69 × 30 × 50 mm, about 170 cm³ together, 10 mm clear of a 200 mm spool |
| Mass | about 1.14 kg with window, magnets and empty baskets, if the plastic is solid; less with 15 % infill |

## Check on the printer first
1. **Panel:** the recess opening should measure about **302 × 297 mm**. Prusa's CAD is for the original CORE One.
2. **Depth:** the spool and holder must stick out **less than 34 mm** past the steel border.
3. **Magnets:** a disc should sit flush in `disc_test_bar.stl`.
4. **Holding power:** print `disc_test_bar.stl`, fix 4 discs flush in it, stick it to the printer's side with the long edge level, and hang a weight from the hole. It should hold **500 g** without creeping overnight. That means 20 discs hold about 2.5 kg, twice the loaded cover.

## Print (PETG, no supports)
| File | Qty | Notes |
|---|---|---|
| `corner_TL`, `corner_TR`, `corner_BL`, `corner_BR` | 1 each | rim face down, as exported |
| `basket` | 2 | same part both sides |
| `disc_test_bar` | 1 | print first |

0.2 mm layers, 4 perimeters, 15 % infill, 5 top and bottom layers, elephant-foot compensation on.

## Assemble
1. Dry fit the four corners face down on a flat board. Each joint is a 10 mm half lap.
2. Epoxy the laps and butt faces, square the frame up, and let it cure.
3. Peel the film back 20 mm around the window's edge and scuff that border. From behind, lay the window on the rim and centre it with card strips. Run a bead of epoxy along its edge, onto the rim and wall beside it. **Keep glue out from under the window**, so none shows from the front.
   When it has set, glue a basket to the floor in each bottom corner, 1.5 mm from the side wall and 1 mm in from the back face.
4. Glue the magnets in flush, cured against a flat steel bar with baking paper between.
5. Fill the baskets from the top with the cover off the printer. Keep the cover upright, or the desiccant falls out.

## Change it
Edit `design/parameters.json`, then run `tools/make_cad.sh` (needs `solidcraft-cli`). It stops if a size, model or STL check fails.
Details: [review notes](cad/pco_filament_cover_REVIEW.md), [bom.csv](bom.csv). The previous design is in [docs/archive-v3](docs/archive-v3).

## License
MIT, see [LICENSE](LICENSE). Prusa's panel CAD isn't included: [cad/reference/SOURCES.md](cad/reference/SOURCES.md) says where to get it.
