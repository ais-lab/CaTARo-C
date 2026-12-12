# Hexagonal Microstructure Bioinspired by the Toe Pad of a Tree Frog for Increasing Adhesive Force in Shear Direction

- **Authors:** Toshihiro Shiratori, Masato Suzuki, Tomokazu Takahashi, Seiji Aoyagi
- **Year:** 2022
- **Venue:** *35th IEEE International Conference on Micro Electro Mechanical Systems (IEEE MEMS 2022)*
- **Category:** Bio-Inspired Hexagonal Pillar & Drainage-Channel Friction Textures

## Study Overview
Bio-inspired friction surface modeled after tree frog toe pads, using closely packed **hexagonal pillars separated by narrow interconnected channels** to maximize uniform shear friction and control thin boundary films across all sliding directions.

## Geometry & Parameters
- **Pattern:** Honeycomb array of flat-topped **hexagonal pads/pillars** separated by a continuous network of narrow channels (`~10%–20%` channel area fraction).
- **Material Pairing:** Compliant elastomers (PDMS, silicone, or **3D-printed TPU 85A–95A** in macro-scale FDM adaptations).

## Tribological Effect
- **Isotropic Multi-Directional Shear:** Unlike linear or radial grooves, hexagonal packing presents the same edge density in all sliding directions, eliminating directional torque ripple or cogging.
- **Compliant Conformal Contact + Channel Drainage:** Each hexagonal island deforms independently to conform to minor counterface unevenness, while the surrounding channels evacuate debris or excess fluid/grease—delivering high, repeatable shear friction ($\mu \approx 0.4\text{–}0.8+$ in soft elastomers/TPU) with reduced stick-slip.

## Relevance to `Joint Module v2` (FDM Rotary Clutch)
- Inspires a **3D-printed TPU 95A macro-hexagonal pad disc/liner** (e.g., `2.5–3.0 mm` flat-to-flat hex pads separated by `0.8–1.0 mm` channels, `0.4–0.6 mm` relief depth, printable on a `0.4 mm` FDM nozzle): provides higher $\mu$ than rigid PLA/PETG so the SG90 requires lower clamp force (`~10–12 N` instead of `18.5 N`) with zero cogging ripple.
