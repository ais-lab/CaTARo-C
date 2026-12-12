# A Critical Assessment of Surface Texturing for Friction and Wear Improvement

- **Authors:** Carsten Gachot, Andreas Rosenkranz, Stephen M. Hsu, Hamilton L. Costa
- **Year:** 2017
- **Journal:** *Wear*, 372–373, 21–41
- **Category:** Critical Review — Dimples vs. Grooves & Area Density Limits

## Study Overview
Comprehensive critical review evaluating when surface texturing actually improves friction stability and wear—and when it fails—across metals and polymers under dry, boundary, mixed, and hydrodynamic sliding regimes.

## Geometry & Parameters
- **Patterns Compared:** Closed circular/hexagonal dimples vs. continuous parallel/radial/cross-hatch grooves.
- **Area Density Window:** Optimal textured area ratio typically **5%–20%** (peaking around **8%–15%** for many polymer/boundary contacts).
- **Failure Threshold:** Above **~25%–30%** textured area, the remaining load-bearing plateau shrinks too much, elevating local contact stress, accelerating edge wear, and increasing friction instability.

## Tribological Effect
- **Dimples vs. Grooves:** Closed dimples excel at debris trapping and isotropic (direction-independent) sliding without edge-catching; continuous grooves excel at evacuating debris/fluid radially and breaking up large flat stiction zones.
- **Dry Polymer Caveat:** In dry sliding, sharp texture edges can act as micro-cutting tools against a softer counterface unless edges are chamfered/lapped or paired with a thin boundary lubricant.

## Relevance to `Joint Module v2` (FDM Rotary Clutch)
- Validates keeping the groove/dimple void fraction on our `Ø48 mm` discs in the **10%–20%** range so contact pressure stays uniform under `18.5 N` clamp load, and confirms why lightly lapping the printed pad edges prevents micro-plowing.
