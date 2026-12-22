# Bill of materials (v3)

One cover. Prices vary by region and change often, so none are listed: check the linked vendor.
A machine-readable copy is in [`bom.csv`](bom.csv). Derived sizes come from
[`design/derived_dimensions.json`](design/derived_dimensions.json).

## Purchased parts

| # | Part | Spec | Qty | Example sources | Notes |
|---|------|------|-----|-----------------|-------|
| 1 | Clear cast acrylic (Perspex) window | 3 mm cast PMMA, **260 × 300 mm**, square corners, sawn edges are fine because they're hidden | 1 | [Cut My (UK)](https://cutmy.co.uk/plastic/acrylic-perspex-sheets/clear) · [TAP Plastics (US)](https://tapplastics.com/acrylic_sheets_cast_clear) · [Acme Plastics (US)](https://acmeplastics.com/cut-to-size-clear-acrylic-sheet-cast) | Sits in a groove behind the 9 mm PETG rim, so its edge never shows. The ±1 mm cut tolerance is covered: +1 mm still clears the groove bottom, and a −1 mm window pushed to one side is still held 2 mm inside the band. 3 mm cast sheet varies in thickness, so the groove is 3.6 mm wide. |
| 2 | Flat magnets | **19 × 7 × 1.5 mm**, magnetised through the 1.5 mm side | 6 (2 in the top wall, 2 in each side wall) | On hand | Grade unknown, so N35 is assumed for the estimates. The legs carry the weight; the magnets only stop the cover tipping. Polarity doesn't matter. |
| 3 | Clear two-part epoxy | Structural, solventless, ~30 min pot life, e.g. **Loctite EA E-30CL** | ~30 ml | [McMaster-Carr (E-30CL)](https://www.mcmaster.com/loctite-e-30cl) · [Henkel data](https://www.henkel-adhesives.com/us/en/product/structural-adhesives/loctite_ea_e-30cl.html) | Bonds the magnets, the window (small dabs at the lip corner) and the four seams (whole face). Allow 24 h cure at 22 °C. Avoid solvent cements, which craze acrylic. |
| 4 | Silica gel desiccant packs | 10 g, orange-indicating (orange → green when spent), rechargeable | 8–10 | [Dry & Dry 10 g ×50](https://www.walmart.com/ip/10-Gram-50-Packs-Dry-Dry-Food-Safe-Orange-Indicating-Orange-to-Dark-Green-Mixed-Silica-Gel-Packets-FDA-Compliant/119952149) · [wisedry 20 g rechargeable](https://www.walmart.com/ip/wisedry-20-Gram-12-Packs-Rechargeable-Silica-Gel-Packets-Microwave-Fast-Reactivate-2MINS-Moisture-Absorber-Desiccant-Packs-Orange-Indicating-Beads-Fo/2092689921) | The basket's inside is about 177 × 57 × 26 mm (≈260 cm³). |
| 5 | PETG filament | 1.75 mm, any colour | 1 kg spool | [Prusament PETG](https://www.prusa3d.com/product/prusament-petg-jet-black-1kg/) | The CAD parts total about 745 g solid (4 corners, basket, 2 legs, 1 coupon), so one 1 kg spool is enough. |

## Optional

| # | Part | Spec | Qty | Notes |
|---|------|------|-----|-------|
| 6 | Thin closed-cell foam or felt tape | 4–5 mm wide, ≤1 mm thick | ~1.2 m | Only if the wall end doesn't seal well on the steel. It costs magnet pull. |

## Consumables

240-grit sandpaper (scuff the acrylic edge strip and the bond faces; lap the contact face), isopropyl alcohol, masking tape, nitrile gloves, mixing cups and sticks, release film (baking paper), a 2.6 mm spacer sheet smaller than 248 × 288, and a 300 mm carbon-steel bar or ruler to set the magnets flush.

## Printed parts (PETG)

STL files are in [`cad/stl/`](cad/stl), each already laid on its print face. Masses are from the CAD model, solid.

| Part | STL | Qty | Mass | Print notes |
|------|-----|-----|------|-------------|
| Corner TL: finger pull, **tongues** on both seams | `corner_TL_grip_tongues.stl` | 1 | 156 g | front face down, no supports |
| Corner TR: finger pull, **grooves** on both seams | `corner_TR_grip_grooves.stl` | 1 | 153 g | front face down |
| Corner BL: basket rail + stop, **grooves** | `corner_BL_rail_grooves.stl` | 1 | 133 g | front face down |
| Corner BR: basket rail + stop, **tongues** | `corner_BR_rail_tongues.stl` | 1 | 136 g | front face down |
| Desiccant basket 180 × 60 × 32, dovetail slots | `basket.stl` | 1 | 104 g | underside down; the slot roofs are 10 mm bridges |
| Leg 40 × 20 × 27 mm, R10 front edge | `leg.stl` | 2 | 26 g each | on its end, as exported; rounded edge goes down and away from the printer; glue on last, after checking the height |
| Magnet test coupon (36 mm wall stub, 1 pocket) | `magnet_coupon.stl` | 1 | 7 g | print first, check a magnet sits flush |

**Not used:** screws, bolts, heat-set inserts, clips, flange. Only magnets, printed parts and epoxy, all bonded out of sight.
