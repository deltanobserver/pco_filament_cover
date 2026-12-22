# Prusa CORE One — magnetic spool cover

A removable, fastener-free cover for the filament spool on the side of a **Prusa CORE One**.
It stands on the table on two short legs. **Six flat magnets** (19 × 7 × 1.5 mm) glued into the plain, flangeless printed **PETG**
walls hold it upright against the printer's steel side. A clear **cast acrylic (Perspex) window** is slotted in behind an opaque rim,
held by a 45° wedge and small hidden glue dabs, so no glue shows from outside. A **desiccant basket** sits on the floor. To change
filament, use the **finger pulls** to tilt the top away from the printer, then lift the whole cover off.

![CAD model, front](cad/renders/front_iso.png)

> **Status: CAD done; test print pending.** Not printed yet: the owner will do the test print when time allows,
> starting with the magnet test coupon. The STL files below are exported from the SolidCraft model and checked
> (watertight, fit the bed, no support needed). Before printing the big parts, check the printer
> measurements in the [design notes](docs/design-notes.md#assumptions-to-verify-on-the-printer-blocking-cad-freeze)
> and print the magnet test coupon. If a measurement differs, change `design/parameters.json` and run `tools/make_cad.sh`.

## At a glance

| | |
|---|---|
| Outside | 266 × 306 × 106.6 mm, no flange, plus 27 mm legs |
| Inside | 260 × 300 × 100 mm (fits a 1 kg spool, Ø200 × 70) |
| Window | 3 mm cast acrylic, 260 × 300 mm, edges hidden in a groove behind a 9 mm rim |
| Support | 2 separate legs, 40 × 20 × 27 mm, glued under the bottom wall; the table carries the weight. The front edge is rounded (R10) so the cover tilts off |
| Retention | 6 × 19×7×1.5 mm magnets (2 top, 2 each side), ≈3.4 kgf estimated pull-off |
| Desiccant | removable 180 × 60 × 32 mm basket on dovetail rails with end stops |
| Printing | 4 corner parts, basket, 2 legs, 1 coupon, no supports, ≈745 g PETG (from the model) |
| Mass in use | ≈1.13 kg with window, desiccant and glue |
| Fasteners | none |

## Shopping list (BOM)

Everything to buy for one cover. No prices: they vary by region and change often.

| # | Buy | Spec | Qty to buy | Where | Notes |
|---|-----|------|-----------|-------|-------|
| 1 | **Cast acrylic sheet** (Perspex) | **3 mm clear cast PMMA, cut to 260 × 300 mm**, square corners (fits an A3 sheet, 300 mm along the long side) | 1 | Any cut-to-size plastics shop, e.g. [Cut My (UK)](https://cutmy.co.uk/plastic/acrylic-perspex-sheets/clear), [TAP Plastics (US)](https://tapplastics.com/acrylic_sheets_cast_clear), [Acme Plastics (US)](https://acmeplastics.com/cut-to-size-clear-acrylic-sheet-cast) | Ask for **cast**, not extruded. ±1 mm cut tolerance is fine, and sawn edges are fine because they're hidden. |
| 2 | **Flat magnets** | **19 × 7 × 1.5 mm**, magnetised through the 1.5 mm side | **6** | Already on hand | Check that the 19 × 7 face is the one that grips steel. |
| 3 | **Clear two-part epoxy** | Structural, solvent-free, ~30 min pot life, e.g. Loctite EA E-30CL | ~30 ml (one 50 ml cartridge, with mixing nozzles) | [McMaster-Carr (E-30CL)](https://www.mcmaster.com/loctite-e-30cl) or any hardware store | Glues the seams, the window and the magnets. Don't use solvent cement or superglue: both can craze or fog acrylic. |
| 4 | **Silica gel packs** | 10 g, orange-indicating (orange → green when spent), rechargeable | 10 | e.g. [Dry & Dry 10 g × 50](https://www.walmart.com/ip/10-Gram-50-Packs-Dry-Dry-Food-Safe-Orange-Indicating-Orange-to-Dark-Green-Mixed-Silica-Gel-Packets-FDA-Compliant/119952149) | The basket's inside is about 177 × 57 × 26 mm (≈260 cm³). |
| 5 | **PETG filament** | 1.75 mm, any colour | 1 kg spool | e.g. [Prusament PETG](https://www.prusa3d.com/product/prusament-petg-jet-black-1kg/) | The parts are ≈745 g. |

**Tools and consumables** (you may already have them):
- 240-grit sandpaper, isopropyl alcohol, masking tape and nitrile gloves
- mixing cups and sticks, and baking paper as release film
- a 2.6 mm thick spacer sheet smaller than 248 × 288 mm (cardboard or MDF)
- a 300 mm steel ruler or bar

**Optional:** 1.2 m of thin (≤1 mm) closed-cell foam or felt tape, 4–5 mm wide, only if the wall ends don't seal on the steel. It costs magnet pull.

More detail (alternatives, and why each was chosen): [BOM.md](BOM.md) and [bom.csv](bom.csv). The part list generated
from the CAD model is [cad/bom_from_model.csv](cad/bom_from_model.csv).

## Parts to print

All PETG, no supports. Each STL is already laid on its print face.

| File | Qty | Size (mm) | PETG | Print on |
|------|-----|-----------|------|----------|
| [corner_TL_grip_tongues.stl](cad/stl/corner_TL_grip_tongues.stl) | 1 | 137 × 157 × 106.6 | 156 g | front face (rim) down |
| [corner_TR_grip_grooves.stl](cad/stl/corner_TR_grip_grooves.stl) | 1 | 133 × 153 × 106.6 | 153 g | front face down |
| [corner_BL_rail_grooves.stl](cad/stl/corner_BL_rail_grooves.stl) | 1 | 133 × 153 × 106.6 | 133 g | front face down |
| [corner_BR_rail_tongues.stl](cad/stl/corner_BR_rail_tongues.stl) | 1 | 137 × 157 × 106.6 | 136 g | front face down |
| [basket.stl](cad/stl/basket.stl) | 1 | 180 × 60 × 32 | 104 g | underside down (the slot roofs are short bridges) |
| [leg.stl](cad/stl/leg.stl) | 2 | 40 × 20 × 27 | 26 g each | on its end, as exported. Glue on last, **rounded edge down and away from the printer**. |
| [magnet_coupon.stl](cad/stl/magnet_coupon.stl) | 1 | 36 × 9.6 × 18 | 7 g | as exported. **Print this first.** |

- **Plates:** two corners fit on the 250 × 220 bed if you turn one 180° so the L shapes nest. Pair TL with BR and TR with BL. Print the basket, legs and coupon together.
- **Settings:**
  - 0.4 mm nozzle, 0.2 mm layers, and a smooth PEI sheet for a clean visible rim.
  - 3 perimeters (4 on the legs) and 15 % gyroid infill. The 3 mm walls come out almost solid either way.
  - At least 5 top and bottom layers, for solid magnet pocket floors and flat wall ends.
  - Keep elephant-foot compensation on, since the visible edge is the first layer.
  - No brim unless a corner lifts, because a brim leaves a trim mark on the rim.
- **Seams:** TL and BR have tongues on both ends, and TR and BL have grooves. Each corner fits only its neighbours.
- **Assembly:** follow the [assembly steps](docs/design-notes.md#assembly) in the design notes:
  1. Check a magnet fits the coupon flush.
  2. Glue the window and the seams in one session, face-down.
  3. Fit the magnets, set flush against a steel bar.
  4. Stand the cover on the loose legs against the printer. If the height is right, glue them on; if not, change `table_to_spool_centre`, rebuild and reprint only the legs.

## Drawings and CAD

| | |
|---|---|
| [cad/pco_filament_cover.sc](cad/pco_filament_cover.sc) | SolidCraft assembly: Cover (grounded), Basket assembly on a `Basket slide` joint (0 to −80 mm), Test pieces |
| [cad/pco_filament_cover.step](cad/pco_filament_cover.step) | STEP of every body, for other CAD tools |
| [cad/pco_filament_cover_REVIEW.md](cad/pco_filament_cover_REVIEW.md) | Model review: structure, checks, decisions, open items |
| [01 Pictorial](docs/concepts/01-concept-pictorial.svg) · [02 Orthographic](docs/concepts/02-orthographic.svg) · [03 Details](docs/concepts/03-construction-details.svg) · [04 Print plan](docs/concepts/04-print-plan.svg) · [05 Installed](docs/concepts/05-installed.svg) | Concept drawings with dimensions |

## Repo layout

```
design/parameters.json          driving dimensions (single source of truth)
design/derived_dimensions.json  every derived size + all fit, visibility and printability checks
tools/gen_concepts.py           redraws the SVGs and runs the dimension checks
tools/build_cad.py              writes the SolidCraft build script from parameters.json
tools/make_cad.sh               rebuilds the model, STEP and STLs headless, then checks them
tools/check_model.py            assembly checks: joints, interference, slide, materials, volumes vs hand calc
tools/check_stl.py              STL checks: watertight, bed fit, overhangs > 45°
cad/                            model, STEP, STLs, renders, check results
docs/                           concept drawings, design notes, review page
BOM.md, bom.csv                 purchased parts with sources
```

To change the design, edit `design/parameters.json` and run `tools/make_cad.sh` (it needs `solidcraft-cli`).
It stops with an error if any dimension, model or STL check fails. The next rebuild overwrites any edits
made in the SolidCraft app.

## License

MIT — see [LICENSE](LICENSE).
