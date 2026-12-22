# Prusa CORE One magnetic spool cover (v3): review guide

A fastener-free side cover for the CORE One's spool. It has four glued PETG corner parts, a 3 mm cast acrylic window in a hidden groove, six 19 × 7 × 1.5 mm magnets in the wall ends, two glued-on legs that stand on the table, and a desiccant basket on dovetail rails. Revision v3.

The `.sc` file is **generated** by `tools/build_cad.py` from `design/parameters.json`, using the geometry defined in `tools/gen_concepts.py`. That is the same source the concept drawings and the dimension checks use. Edit `parameters.json`, then run `tools/make_cad.sh`. Edits made in the app are lost on the next rebuild.

**Open it:** `cad/pco_filament_cover.sc`. It is saved at the home pose: the cover in its installed position (z = 0 is the steel face, z points out from the printer), with the basket against its stops.

## How it is organised
| Sub-assembly | Moves on | What is in it | Parts |
|---|---|---|---:|
| Cover | grounded | Corner TL, TR, BL, BR; Window; Wall magnet 01–06; Leg left, right | 13 |
| Basket assembly | joint `Basket slide` | Basket | 1 |
| Test pieces | fixed (in the Cover rigid group) | Magnet test coupon | 1 |

Each moving group is one `joint.rigid_group`. Colours:
- **PETG parts:** orange, with the basket in a darker orange.
- **Acrylic:** light blue at 30 % opacity.
- **Magnets:** grey.

Frame of reference:
- **x:** across the printer's depth.
- **y:** up.
- **z:** out from the steel.

## Joints: drive these
| Joint | Type | Joins | Range from home | Notes |
|---|---|---|---|---|
| Basket slide | slider along z | Cover → Basket assembly | −80 … 0 mm | 0 is against the rail stops. At −80 the basket is fully out past the contact face. |

Motion study `Basket out and back`: the basket slides out to −80 and back in, over 40 steps.

## Where the parts came from
- **Manufacturer models:** none. The magnets are ones the owner has on hand.
- **Modelled from stated dimensions (2 kinds):**
  - The magnets, as six plain 19 × 7 × 1.5 blocks.
  - The acrylic window, as a 260 × 300 × 3 sheet.
- **Modelled for this design:** the four corners, the basket, the legs and the coupon.
- **Licences:** nothing third-party is included.

## Materials and mass
- **Materials:**
  - PETG at 1.27 g/cm³.
  - Cast acrylic (PMMA) at 1.19 g/cm³.
  - NdFeB at 7.5 g/cm³.
  - No body is left on `Default`.
- **Mass by group (solid PETG):**
  - Cover: 0.928 kg, which includes the 0.28 kg window and the coupon.
  - Basket assembly: 0.104 kg.
  - PETG parts total: 743 g with both legs.

  In use the cover is about 1.13 kg, with 0.1 kg of desiccant and 15 g of epoxy.

## Checks run (`tools/make_cad.sh` runs all of these and stops on a failure)
| Check | Result |
|---|---|
| Dimension checks (`gen_concepts.py`) | All pass |
| Volume of each body vs a hand calculation (`check_model.py`) | Frame: exact (408 823 mm³ before bosses). Magnet pockets, tongues, grooves, basket, window and magnets: exact. Corners in total: within 0.02 %. |
| Degrees of freedom and joint conflicts | No conflicts, nothing floating; only the basket group moves (1 dof) |
| Joint to both limits | At −80 the basket's front is at z = 0; at 0 it is back at the stops |
| Slide collision sweep (41 poses) | Clear against the whole cover |
| Static interference at home | 0 interferences (15 bodies; contacts only: window on the lip, basket on the rails and stops, seam faces, legs on the bottom wall) |
| Materials (Default bodies) | 0 |
| Print faces | Set on all 7 printed STLs |
| STLs (`check_stl.py`) | All watertight, at z = 0, and within the 250 × 220 × 270 bed. No downward surface steeper than 45° except the basket's bridges (two 10.4 mm slot roofs) and the coupon's 5 mm hole. |
| BOM generated from model | `cad/bom_from_model.csv` |

Intended contacts are touching faces only, so no pairs were excluded.

## Decisions made, for your review
- **Corner split.**
  - TL and BR carry tongues on both seams, and TR and BL have grooves on both. Two part types alternate around the ring, so each corner fits only its neighbours.
  - The tongue is 1.2 × 4 mm. The groove is 0.2 mm wider and 0.3 mm deeper and longer. That leaves 0.8 mm of wall either side of the groove in the 3 mm wall.
  - The tongue's end is chamfered at 45°, so it prints face-down without an overhang.
- **Cover raised 5 mm** relative to the spool, so its bottom edge clears the 2 mm lip on the steel. The legs are 27 mm.
- **Rounded leg edge:** R10 on the front bottom edge, so the cover rolls forward to come off. The top clears the spool at about 14°; the front edge meets the table at about 17°.
- **Rail stop width:** 14 mm, unchanged from v2. The stops no longer hold magnets.
- **Basket orientation:** printed on its underside. The dovetail slot roofs then bridge 10.4 mm. That is easier than printing it on its back, which would leave a 177 mm roof.
- **Coupon:** a 36 × 18 mm stub of the 9.6 mm magnet boss with one pocket. Print 1.
- **Edges:** sharp outside edges and corners, as in the concepts. The visible edge relies on the slicer's elephant-foot compensation, not a modelled chamfer.

## Open questions
- **Test print: pending.** Nothing has been printed yet; the owner will test print when time allows. Start with the magnet coupon (does a magnet sit flush?), then one corner to check the rim finish and seam fit.
- **Printer measurements:** the outline depends on the measurements in `docs/design-notes.md` (side face size, spool position, steel coating). Check them before printing the corners.
- **Magnets:** the grade and magnetisation direction are assumed (N35, through the 1.5 mm side). Check that the 19 × 7 face grips steel.
- **Basket:** nothing holds it on the rails when the cover is off and tilted toward the open side.
- **Groove walls:** a 0.8 mm skin outside the seam groove is about two perimeters. If the seam shows through, widen the wall or move to a 1.0 mm tongue.

## How to change it
- `design/parameters.json` holds every dimension.
- `tools/gen_concepts.py` derives the sections and runs the dimension checks.
- `tools/build_cad.py` builds the model, with the part names, BOM metadata, joints and exports.
- `tools/make_cad.sh` rebuilds everything and runs every check (headless, capped at 10 GB).
