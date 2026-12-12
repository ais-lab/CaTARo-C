# Related Work: 3D-Printed Surface Patterns for Reproducible Friction

This survey compiles **8 peer-reviewed tribology, clutch-engineering, FDM polymer, and bio-inspired surface-texturing studies** to guide the friction disc design for **Joint Module v2** ([3dprint/v2/README.md](../../3dprint/v2/README.md), [friction_discs_v2.py](../../3dprint/v2/friction_discs_v2.py)): an **8-face, Ø48 mm rotary friction clutch** (`0–18.5 N` clamp force, `0–0.8 N·m` target torque, printed on a `0.4 mm` FDM nozzle) that must feel **smooth, bidirectional, and free of stick-slip** for elderly caregiving training.

---

## 1. Literature Index

| Study | Pattern / Topic | Key Geometry & Effect | Summary |
| :--- | :--- | :--- | :--- |
| **Etsion (2005)**, *J. Tribology* | Circular micro-dimples | Area density `5%–20%`; traps wear debris, retains lubricant film, prevents 3-body abrasion | [etsion_2005_laser_surface_texturing.md](etsion_2005_laser_surface_texturing.md) |
| **Gachot et al. (2017)**, *Wear* | Critical assessment: dimples vs. grooves | Optimal void fraction `5%–20%` (`>25%` hurts load capacity); dimples = isotropic/no edge catch; grooves = radial flushing | [gachot_2017_surface_texturing_review.md](gachot_2017_surface_texturing_review.md) |
| **Li et al. (2017)**, *Proc. IMechE Part J* | Rotary clutch grooves (radial, waffle, spiral) | Radial & waffle are bidirectional; spiral pumps directionally (asymmetric for flexion vs. extension) | [li_2017_clutch_groove_wear.md](li_2017_clutch_groove_wear.md) |
| **Yu et al. (2020)**, *Ind. Lubr. Tribol.* | Radial (RG) vs. waffle (WG) clutch stability | Waffle grooves improve COF stability & thermal uniformity; radial gives simpler, stiffer pads on narrow rings | [yu_2020_clutch_radial_waffle_stability.md](yu_2020_clutch_radial_waffle_stability.md) |
| **Amirruddin et al. (2022)**, *Mater. Today Proc.* | FDM raster angle & layer height (PLA/ABS) | `90°` transverse raster spikes COF & chatter; `0°` longitudinal (concentric) slides smoothly; PLA $\mu \approx 0.25\text{–}0.35$, ABS $\approx 0.35\text{–}0.45$ | [amirruddin_2022_fdm_raster_tribology.md](amirruddin_2022_fdm_raster_tribology.md) |
| **Aslan, Akıncıoğlu & Şirin (2023–2025)**, *RPJ / IMechE / JAPS* | FDM infill density & pattern (PLA, ABS, PETG) | `100%` infill prevents subsurface pillowing under clamp load; dissimilar pairs reduce adhesive stick-slip | [aslan_2025_petg_pla_abs_infill_friction.md](aslan_2025_petg_pla_abs_infill_friction.md) |
| **Ou et al. (2016)**, *ACM CHI (Cilllia)* | Tilted 3D-printed micro-pillars | Programmable directional friction via tilt/height/density, but needs DLP/SLA & fatigues under high rotary shear | [ou_2016_cilllia_3d_printed_pillars.md](ou_2016_cilllia_3d_printed_pillars.md) |
| **Shiratori et al. (2022)**, *IEEE MEMS* | Bio-inspired tree-frog hexagonal pillars | Honeycomb hex pads + narrow channels give isotropic, ripple-free high shear friction in compliant elastomers/TPU | [shiratori_2022_bioinspired_hexagonal_friction.md](shiratori_2022_bioinspired_hexagonal_friction.md) |

---

## 2. Pattern Family Comparison (for FDM `0.4 mm` Nozzle)

| Pattern Family | Mechanism / Effect | Bidirectional? | Torque Ripple Risk | FDM `0.4 mm` Printability | Fit for `v2` Clutch |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **1. Narrow Annular Ring + Radial Grooves** *(current `v2` Rev D)* | Fixes $r_{\text{eff}}$ despite warp; sweeps out polymer dust & holds grease | Yes | Low (slight 12/rev if sharp edges) | **Excellent** (`0.4 mm` pad = 2 layers, `1.2 mm` grooves) | **Top Candidate (#1)** |
| **2. Waffle / Cross-Hatch Annulus** *(radial + 1 concentric groove)* | Breaks up large stiction patches; best grease retention & COF stability | Yes | Low | **Good** (needs slightly wider ring `~4.5–5.0 mm`) | **Top Candidate (#2)** |
| **3. Staggered Circular Dimples (`10–15%` density)** | Traps debris & grease with **100% continuous land** (zero edge cogging) | Yes | **None** | **Good** (`Ø1.6–2.0 mm × 0.4 mm` holes in flat ring) | **Top Candidate (#3A)** |
| **4. Bio-Inspired Macro-Hexagonal TPU Pad Liner** | Conformal high-$\mu$ (`0.4–0.6`) elastomer islands + isotropic drainage channels | Yes | **None** | **Good in TPU 95A** (`2.5–3 mm` hexes, `0.8–1.0 mm` channels) | **Top Candidate (#3B)** |
| **5. Spiral Grooves** | Hydrodynamic pumping outward/inward | **No** (asymmetric) | Low | Good | Reject (flexion $\neq$ extension) |
| **6. Tilted Micro-Pillars / Compliant Bumps** | Mechanical interlocking / directional grip | **No** / high ripple | **High** | Poor on FDM (`0.4 mm` nozzle) | Reject (unnatural cogging & fatigue) |

---

## 3. Three Best-Fit Candidates for Our Use Case (`Joint Module v2`)

### Candidate 1 (Primary Baseline): Narrow Annular Pad Ring + 12 Radial Grooves + Concentric Infill
- **Backed by:** Li et al. (2017), Amirruddin et al. (2022), Aslan et al. (2023–2025).
- **Exact Geometry:** Already implemented in [friction_discs_v2.py](../../3dprint/v2/friction_discs_v2.py) (`H` variant: `r = 20.5–23.5 mm`, `r_eff = 22.0 mm`, `0.4 mm` raised pad height, `12 × 1.2 mm` radial grooves, `~15%` groove void fraction).
- **Recommended Print & Pairing:**
  - `100%` infill, **concentric top infill** (aligns native FDM ridges along the circular sliding path to eliminate 90° cross-grain chatter).
  - **Dissimilar rigid pair:** `F` discs in **PETG**, `S` discs + `PP` in **ABS** (or PLA if no enclosure), lightly flat-lapped on 800-grit sandpaper.
- **Why Best Fit:** Directly solves FDM disc warping (locks $r_{\text{eff}}$), prints cleanly without supports, and lets you switch torque bands (`L / S / H`) at print time.

### Candidate 2 (Best for Greased / Ultra-Smooth Stability): Waffle-Grooved Annulus (12 Radial + 1 Concentric Sub-Groove)
- **Backed by:** Yu et al. (2020), Li et al. (2017), Gachot et al. (2017).
- **Exact Geometry:** Widen the pad ring slightly to `r = 19.0–23.5 mm` (`4.5 mm` radial width) and add **one `0.8–1.0 mm` wide concentric circumferential groove** at mid-radius (`r = 21.25 mm`) intersecting the `12` radial grooves—splitting the ring into **24 discrete trapezoidal pads** (`~18–20%` total groove area).
- **Recommended Operating Mode:** Apply a **thin film of damping grease** (e.g., Nyogel 774 / silicone damping grease) into the waffle channels.
- **Why Best Fit:** If Candidate 1 shows dry stick-slip or COF drift during the 30-minute load-cell bench test, the waffle grid breaks up continuous stiction and acts as a closed reservoir that keeps damping grease evenly distributed—giving the smooth, viscous feel closest to elderly joint hysteresis (Such et al., 1975).

### Candidate 3 (Best Zero-Ripple / High-$\mu$ Low-Force Option): Staggered Dimple Ring (`12%` Density) OR Macro-Hexagonal TPU 95A Liner
- **Backed by:** Etsion (2005), Gachot et al. (2017), Shiratori et al. (2022).
- **Two Easy-to-Test Sub-Variants:**
  - **3A — Rigid Dimpled Annulus (Zero Cogging):** Keep the solid annular ring (`r = 19.5–23.5 mm`, `0.4 mm` raised), replace the 12 through-grooves with **two staggered rows of `Ø1.6–1.8 mm × 0.4 mm` deep circular dimples** (`~12%` area density). Eliminates any faint 12-per-revolution edge-catching while still trapping polymer dust and grease.
  - **3B — 3D-Printed TPU 95A Hexagonal-Channel Disc (`0.8–1.0 mm` thick):** Print a thin **TPU 95A** friction liner with `2.8 mm` flat-to-flat hexagonal pads separated by `0.9 mm` channels (`0.4 mm` relief) glued onto flat `F` carriers (replacing bought felt). Because TPU 95A on PLA/PETG achieves higher $\mu$ (`~0.4–0.55`), the SG90 reaches `0.8 N·m` at **lower clamp force (`~10–12 N`)**, cutting PLA creep and servo load by ~40%.

---

## 4. Recommended Bench-Test Matrix (on the Load-Cell Rig)
To select the final production pattern objectively, print and run a 30-minute cyclic test at fixed preload (`SG90 = 180°`) comparing:
1. **Candidate 1 (PETG `F` vs. ABS/PLA `S`, dry)** — current Rev D `H` pattern, concentric infill, lapped.
2. **Candidate 2 (Waffle `H` + thin damping grease)** — check stick-slip elimination and velocity damping.
3. **Candidate 3B (TPU 95A macro-hex liner vs. PLA/PETG `S`)** — check higher $\mu$ / lower required clamp force and wear repeatability.
4. **Reference Baseline:** Bought `1 mm` felt on PETG/PLA (Rev B baseline).
