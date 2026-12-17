# Models

Two independent subjects live in this project.

## 1. Frigate-class combat support vessel

Conceptual design demonstration.

| Script | Output | Purpose |
| --- | --- | --- |
| src/hull.py | STEP/hull.step | Hull shell, weather deck, waterline/boot-top bands, flat keel, bilge keels |
| src/superstructure.py | STEP/superstructure.step | Deckhouse levels, panoramic bridge, wings, integrated mast, funnel, hangar |
| src/deck_equipment.py | STEP/deck_equipment.step | Gun turret, VLS, boats and davits, ground tackle, flight deck, fittings |
| src/propulsion.py | STEP/propulsion.step | Shafts, propellers, rudders, machinery, engine-room piping |
| src/compartments.py | STEP/compartments.step | Watertight bulkheads, frames, internal decks, seven compartments |
| src/warship.py | STEP/warship.step | Complete assembly (root) |
| src/cutaway.py | STEP/cutaway.step | Starboard half removed, internals exposed |
| src/exploded.py | STEP/exploded.step | Subsystems separated along the axes |

## 2. Submarine diesel generator set

V16 turbocharged diesel direct-coupled to an alternator, 1 200 kW, built to the
concept brief in `views/dg_parts_list.md`.

| Script | Output | Purpose |
| --- | --- | --- |
| src/dg_engine.py | STEP/dg_engine.step | Block, crankcase, pan, bed, heads, crank train, pistons, valve train, flywheel |
| src/dg_aux.py | STEP/dg_aux.step | Turbocharger, charge-air cooler, fuel, lube, cooling, exhaust, intake |
| src/dg_generator.py | STEP/dg_generator.step | Alternator frame, end shields, terminal box, air cooler, bed |
| src/dg_mounting.py | STEP/dg_mounting.step | Resilient mounts, watertight exhaust penetration |
| src/dg_mounting.py | STEP/dg_staging.step | Engine room walkways and handrails (compartment fitting) |
| src/dg_enclosure.py | STEP/dg_enclosure.step, STEP/dg_enclosure_closed.step | Acoustic enclosure frame / panelled — separate, lower priority |
| src/dg_set.py | STEP/dg_set.step, STEP/dg_installed.step | Complete set / set plus walkways |
| src/dg_cutaway.py | STEP/dg_cutaway.step | Cylinder 1 axial section |
| src/dg_exploded.py | STEP/dg_exploded.step | Systems separated |

Build: `python src/warship.py` or `python src/dg_set.py` from the project root
builds that assembly and its dependencies. Unchanged models are current.

## Shared code

- `src/lib/params.py` — principal dimensions and colour palette (vessel)
- `src/lib/shapes.py` — hull form curves, station lofting, deck plate, shell bands
- `src/lib/parts.py` — reusable fittings (boxes, tubes, railings, ladders, stairs,
  bollards, hatches, vents, radomes)
- `src/lib/dg.py` — diesel generator dimensions, bank-frame transforms, palette

## Coordinate systems

- Vessel: +Z up, Z = 0 at the design waterline, +X forward (bow).
- Diesel generator: +Z up, Z = 0 on the crankshaft axis, +X toward the generator.

Units: millimetres throughout.

## Principal dimensions

Vessel: length overall 132 000 mm, beam 16 200 mm, design draft 4 800 mm,
weather deck at midships 6 700 mm above the waterline.

Diesel generator set: 4 800 × 1 900 × 2 600 mm (L × W × H), bore 200 mm,
stroke 260 mm, 60° V16, 1 200 kW at 1 500 rpm.

## Views

`views/` holds rendered review images produced with `cadgen step snapshot`
(see `tmp/*_job.json` for the exact camera settings). Vessel views are numbered
`NN_*`; diesel generator views are `dg_NN_*`, with the parts list in
`views/dg_parts_list.md`.

## Known limitations

- The hull is a single lofted solid; it is not hollowed, so the shell has no
  modelled plating thickness.
- `viewLabels` renders the view name only; per-part labels are not drawn.
- Compartments are simplified box volumes trimmed to the hull, not detailed
  outfit models.
