# Effect of Layer Thickness and Raster Angle on the Tribological Behavior of 3D Printed Materials

- **Authors:** M. S. Amirruddin, K. I. Ismail, T. C. Yap
- **Year:** 2022
- **Journal:** *Materials Today: Proceedings*
- **Category:** FDM-Native Surface Texture & Raster Anisotropy (PLA / ABS)

## Study Overview
Pin-on-disc tribological investigation of how native FDM/FFF toolpath topography—specifically **layer thickness** (`~0.127–0.33 mm`) and **raster angle** (`0°`, `45°`, `90°` relative to sliding)—controls the coefficient of friction (COF) and wear rate of 3D-printed **PLA** and **ABS**.

## Geometry & Parameters
- **Intrinsic Micro-Grooves:** Extruded FDM beads form periodic parallel ridges whose pitch equals nozzle extrusion width (`~0.4–0.45 mm`) and peak-to-valley roughness scales with layer thickness.
- **Orientation:** Sliding **parallel (0° / longitudinal)** vs. **perpendicular (90° / transverse)** to the printed raster lines.

## Tribological Effect
- **Anisotropic Friction:** Transverse sliding (`90°`) yields a **higher initial COF** and stronger vibration/wear because the counterface must mechanically climb and interlock over successive raster ridges. Longitudinal sliding (`0°`) aligns with the extrusion tracks, producing smoother motion and lower, steadier COF.
- **Running-In Wear:** Thicker layers amplify initial macro-roughness and cause larger COF drift during early running-in as peak ridges shear off.
- **Material Baseline:** Dry FDM PLA typically shows $\mu \approx 0.25\text{–}0.35$ (prone to thermal softening near $T_g \approx 60^\circ\text{C}$), whereas ABS trends slightly higher ($\mu \approx 0.35\text{–}0.45$) with better thermal stability.

## Relevance to `Joint Module v2` (FDM Rotary Clutch)
- Proves why **slicer top-layer pattern matters as much as CAD geometry**: using **concentric top infill** on the `F`/`S` clutch pads aligns the native extrusion lines *longitudinally* along the circular sliding direction (eliminating 90° cross-grain chatter), while rectilinear infill creates direction-dependent roughness twice per revolution.
