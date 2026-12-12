# Cilllia: 3D Printed Micro-Pillar Structures for Surface Texture, Actuation and Sensing

- **Authors:** Jifei Ou, Gershon Dublon, Chin-Yi Cheng, Felix Heibeck, Karl Willis, Hiroshi Ishii (MIT Media Lab)
- **Year:** 2016
- **Venue:** *Proceedings of the ACM CHI Conference on Human Factors in Computing Systems (CHI 2016)*
- **Category:** 3D-Printed Programmable & Directional Friction Surfaces

## Study Overview
Demonstrated computational generation and 3D printing of dense arrays of hair-like micro-pillars directly on flat and curved surfaces to program **directional (anisotropic) friction**, passive mechanical adhesion, and tactile surface feel.

## Geometry & Parameters
- **Pattern:** Dense arrays of tilted micro-pillars (down to `~50 µm` tip thickness, sub-mm to mm height) defined parametrically by **tilt angle**, **height**, **thickness**, and **packing density**.
- **Fabrication:** High-resolution photopolymer **DLP/SLA** 3D printing (voxel-level bitmap control).

## Tribological Effect
- **Programmable Directional Friction:** Tilting the pillars creates strong asymmetric sliding resistance (low friction sliding *with* the tilt; high mechanical interlocking / bristle buckling sliding *against* the tilt).
- **Scale & Durability Trade-Off:** Fine micro-pillars excel at light-load tactile/haptic interaction and directional gripping, but under continuous high-normal-load rotary shear (`~18.5 N` in a clutch), slender printed bristles fatigue, bend permanently, or shear off—and cannot be resolved cleanly on a `0.4 mm` FDM nozzle.

## Relevance to `Joint Module v2` (FDM Rotary Clutch)
- Useful reference for **why directional bristle/pillar arrays are NOT ideal** for `v2`'s bidirectional `18.5 N` FDM clutch (requires DLP/SLA resolution, introduces directional asymmetry, and suffers bending fatigue), unless scaled up as thick compliant TPU ribs for unidirectional ratcheting/contracture stops.
