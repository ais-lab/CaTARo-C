# CaTARo-C Upper Body v2 — Design Description & Complete Bill of Materials (BOM)

**Scope:** Bare-minimum, 100% 3D-printable InMoov-scale upper body (**Chest to Waist + Left & Right Shoulders + Left & Right Elbows**, hands omitted), designed for symptom-switching caregiving training (**Healthy, Elderly, Muscle Contracture, Hemiplegia**).

Every structural and mechanical part fits a standard **`220 × 220 mm`** 3D printer bed (max part dimension `215.5 mm`) and is compatible with attaching official **InMoov** outer shells later.

---

## 1. System Architecture & Key Dimensions

```text
         L-Shoulder v2 (2-DOF)         Chest Hub T1 (200 mm)        R-Shoulder v2 (2-DOF, mirrored)
        [Ball][Clutch][Ø20 Link]===[ XIAO + TCA9548A + 6V Bus ]===[Ø20 Link][Clutch][Ball]
                  │                          │    │                         │
          Humerus E6 (283.5 mm)        Spine T3 (x2 stacked)         Humerus E6 (283.5 mm)
          (30° indexed twist +         (408 mm waist->shoulder       (30° indexed twist +
           InMoov shell rings)          + optional T5 rib arcs)       InMoov shell rings)
                  │                          │                              │
         L-Elbow v2.1 (1-DOF)          ┌─────┴─────┐                 R-Elbow v2.1 (1-DOF, mirrored)
        [Symmetric Straddle Yoke]      │Waist Base │                [Symmetric Straddle Yoke]
                  │                    │T4 (210×170│                        │
         Forearm E5 (264 mm,           │ clampable)│                Forearm E5 (264 mm,
          rounded cap, no hand,        └───────────┘                 rounded cap, no hand,
          InMoov shell rings)                                        InMoov shell rings)
```

| Dimension | Value | Reference |
|---|---|---|
| **Waist base → Shoulder center** | **408.0 mm** | Matches official InMoov URDF (`408 mm`) |
| **Shoulder-to-shoulder center span** | **410.0 mm** (`X = ±205 mm`) | Fits InMoov adult torso (`380–442 mm`) |
| **Shoulder → Elbow center (Humerus)** | **283.5 mm** | Matches official InMoov URDF (`283.5 mm`) |
| **Elbow → Wrist tip (Forearm, no hand)** | **264.0 mm** | Smooth rounded end-cap; fits `220 × 220 mm` bed |
| **Active resistance DOFs** | **4** (L/R Shoulder $\theta_1$ + L/R Elbow) | All 4 use the **exact same Rev D.1 clutch cartridge** |
| **Passive DOFs** | **2** (L/R Shoulder $\theta_2$ abduction) + **2** manual `30°` humeral twist | Expandable later |

---

## 2. Subsystem Design Descriptions

### A. Shared Rev D.1 Friction-Clutch Cartridge (All 4 Active Joints)
Detailed in [v2/README.md](v2/README.md). Every active joint (both shoulders and both elbows) uses the exact same internal cartridge:
- **8 dissimilar friction faces:** 4× **PETG** `F` discs (keyed to the `Ø8` D-shaft) interleaved with 3× **PLA** `S` discs + 1× **PLA** `PP` pressure plate (keyed to the `Ø61` drum).
- **Printed pad textures:**
  - **Pattern `H` (`4H`/`5H`/`6H`, default):** `r_eff = 22.0 mm`, 12 radial debris grooves, run **dry** → **`0–0.98 N·m`** (`≥ 0.8 N·m` requirement met for $\mu \ge 0.25$).
  - **Pattern `W` (`4W`/`5W`/`6W`, optional):** Waffle annulus (12 radial + 1 concentric groove = 24 pads) tuned for thin damping grease / anti-stick-slip (`~0.39 N·m` max).
- **Actuation & self-locking preload:** `MG90S`/`SG90` drives a printed `29T : 44T` (`m1`) involute gear pair into a self-locking **`M36 × 4`** printed cam thread (`1.32 mm` axial lift over `180°` servo travel) compressing a **Samini `11-1340`** series spring (`14.0 N/mm` → `0–18.5 N` clamp force). Because the thread lead angle (`2.2°`) is below the friction angle (`~10°`), the servo can be powered off between symptom changes.
- **Angle sensing:** Contactless **AS5600** magnetic encoder snapped into the cap pocket, reading a `Ø6 × 2.5 mm` **diametrically** magnetized magnet on the shaft end (`MS_magnet_sleeve` with Rev D.1 axial thrust flange).

### B. Shoulder Module v2 (2-DOF Ball-and-Cup + Clutch)
Files in [v2/](v2/).
- **$\theta_1$ (Flexion/Extension):** `-50°` to `+180°`, driven through the printed `Ø8` D-shaft (`PS_printed_Dshaft_8`, `120.7 mm`) into the Rev D.1 clutch drum on the medial (`-X`) side.
- **$\theta_2$ (Abduction/Adduction):** `-10°` to `+60°`, passive drag via optional felt/wave-spring pack on the hub Z-pins.
- **Tool-free snap-fit fastening (Rev C/D.1):** Cup halves, ball halves, cap, SG90, and AS5600 all snap together in PLA (`≤ 1.5%` root strain); optional M3 screw holes are kept on structural joints.
- **Torso interface:** `P7v2_cap_parent_link` terminates in a `Ø20.0 × 44 mm` cylinder with an axial `Ø4.2 × 15 mm` M4 bolt hole.

### C. Elbow Module v2.1 (1-DOF Symmetric, InMoov-Shell-Compatible)
Files in [elbow_v2/](elbow_v2/) (see [elbow_v2/README.md](elbow_v2/README.md)).
- **100% coplanar & symmetric (`X_MID = -61.25 mm`):** Shoulder `P6`, Humerus (`E6`), Elbow (`E1`/`E2`), and Forearm (`E5`) lie on a single vertical plane with zero sideways dogleg.
- **Anatomical straddle yoke (`E2_elbow_forearm_hub`):** `+X` cheek rides on `E1`'s `Ø28 × 15 mm` wide bearing journal (taking radial/bending loads off the D-shaft) and drives the shortened `69.7 mm` `E4_elbow_Dshaft`; the separate bolted `-X` cheek (`E7_elbow_outer_cheek`) mirrors the contour with a `Ø24 mm` circular service window for `E3_elbow_cap` & the AS5600.
- **Hard ROM stops (`0°–130°`):** Solid `190°` stop arc on `E1` mates with a `±15°` lug on `E2` — verified `0.000 mm³` interference across `0°–129°` and symmetric hard-stop engagement at `< 0°` (no hyperextension) and `> 130°`.
- **Manual humeral rotation:** `E6_humerus_coupler` has 12-position (`30°`-indexed) M4 pin holes where it mates with Shoulder `P6`.
- **InMoov shell compatibility:** Both `E6_humerus_coupler` and `E5_forearm_tube` include **2 standardized shell-mount rings (`4 × M3` radial holes each)** sized to fit inside InMoov's `armtopcover1–3` (bicep) and `robpart2V4–5V4` (forearm) shells.

### D. Bare-Minimum Chest-to-Waist Skeleton (`torso_v2`)
Files in [torso_v2/](torso_v2/) (see [torso_v2/README.md](torso_v2/README.md)).
- **`T1_chest_hub` (`200 × 94 × 72 mm`):** Central hollow electronics bay (`112 × 52 × 65 mm` interior) for `XIAO RP2040` + `TCA9548A` + power bus, plus Left & Right **`Ø20.4 mm` split-clamp sockets** that bolt axially into `P7v2` and pinch-clamp to lock rotation without modifying `P7v2`.
- **`T2_chest_cover`:** Snap-on ventilated front cover with USB-C/cable slots.
- **`T3_spine_segment` (`×2` identical prints):** Interlocking hollow box-truss (`48 × 48 mm` outer, `26 × 26 mm` internal cable channel) stacking male-to-female from the waist base to the chest hub.
- **`T4_waist_base` (`210 × 170 × 46 mm`):** Wide flat pelvis/waist base with central male spine tenon, 4 corner `Ø8.5 mm` M8/C-clamp holes, and 2 side strap/counterweight slots so the robot stays stable on a table or chair during caregiving drills.
- **`T5_rib_arc` (`×2`, optional):** Minimalist front chest/rib contour hoops for caregiver grip when running without InMoov outer shells.

### E. InMoov Outer-Shell Compatibility Reference
- Reference assembly: [torso_v2/InMoov_Reference_Shells.glb](torso_v2/InMoov_Reference_Shells.glb) (from [inmoov_ref/](inmoov_ref/)).
- `E5_forearm_tube` and `E6_humerus_coupler` sit dead-center inside `InMoov_Forearm` and `InMoov_BicepCover`, and `T1`/`T3`/`T4` sit cleanly inside `InMoov_ChestShell`/`Torso`/`Stomach`.
- *Note if mounting InMoov deltoid/elbow shells later:* Unbolt `T5_rib_arc` when attaching `InMoov_ChestShell`, and shorten each `T3_spine_segment` by `20 mm` (`-40 mm` total) if you want the shoulder balls and elbow hinges to align vertically with InMoov's `368 mm` deltoid / `84.5 mm` elbow shells.

---

## 3. Complete Bill of Materials (BOM) — Materials to Buy

Quantities are listed for **1-Arm Prototype (Torso + 1 Shoulder + 1 Elbow = 2 active joints)** and **Full Upper Body (Torso + 2 Shoulders + 2 Elbows = 4 active joints)**.

### 3.1 3D-Printing Filaments (Required)
| Filament | Qty (1-Arm) | Qty (Full 2-Arm) | Used For |
|---|---|---|---|
| **PLA (1.75 mm)** | ~1.0 kg (1 spool) | **~1.5–2.0 kg (2 spools)** | All structural parts (`T1–T5`, `P1–P7`, `E1–E3`, `E5–E7`, `CR`, `PG`, `CF`, `MS`), plus `S` discs & `PP` pressure plates |
| **PETG (1.75 mm)** | ~0.25 kg (1 spool) | **~0.5 kg (1 spool)** | All `F` friction discs (dissimilar PETG-on-PLA contact), `PS`/`E4` D-shafts (tougher than PLA if knocked), and optional `SP_printed_spring_PETG` |

### 3.2 Required Bought Mechanical Parts (Clutch Internals)
| Item | Spec | Qty (1-Arm) | Qty (Full 2-Arm) | Verified Links / Notes |
|---|---|---|---|---|
| **Compression spring** | **Samini `11-1340`** (SWP-A piano wire Ø1.6, OD 13 × ID 9.8 × L 15 mm, **14.0 N/mm**) | **2** *(+1 spare)* | **4** *(buy 5–6)* | [MonotaRO 0730/5567](https://www.monotaro.com/p/0730/5567/) · [MISUMI 11-1340](https://jp.misumi-ec.com/vona2/detail/221000765160/?HissuCode=11-1340). Lightly grease SWP-A piano wire (prevents rust). *Drop-in softness options (same OD 13 × L 15):* `12-1340` (11.5 N/mm SUS, [MonotaRO](https://www.monotaro.com/p/0731/5893/)), `11-1330` (8.33 N/mm, [MonotaRO](https://www.monotaro.com/p/0730/5472/)), `12-1330` (~6.8 N/mm, [MonotaRO](https://www.monotaro.com/p/0731/5805/)), `12-1350` (19.39 N/mm, [MonotaRO](https://www.monotaro.com/p/0731/5988/)). |
| **PTFE thrust washer** | **OD 44 × ID 37 × 0.5 mm** | **2** | **4** | **Mandatory** between cam ring `CR` and cap (`P7v2`/`E3`) so servo does not stall. Easiest/cheapest: cut 4 rings from a `0.5 mm` PTFE sheet ([MonotaRO 0.5 mm PTFE Sheet](https://www.monotaro.com/s/q-ptfe%E3%82%B7%E3%83%BC%E3%83%88%200%252E5/)) or browse [MonotaRO PTFE Washers](https://www.monotaro.com/s/q-ptfe%20%E3%83%AF%E3%83%83%E3%82%B7%E3%83%A3%E3%83%BC/). |

### 3.3 Required Consumables & Lubricants
| Item | Qty | Purpose & Warning |
|---|---|---|
| **Silicone or PTFE grease** | 1 tube | **Mandatory** on every `M36×4` printed cam thread, PTFE washer, and light coat on SWP-A springs. **Keep strictly OFF dry Pattern `H` friction discs.** ([KURE Silicone Grease Mate Paste 50g](https://www.monotaro.com/p/3704/9406/) or [AZ Silicone Grease 20g](https://www.monotaro.com/p/5841/2681/)) |
| **600–800 grit sandpaper** | 1–2 sheets | Flat-lapping raised friction pads and sanding printed D-shafts/bores to a clean sliding fit. ([Sankyo FUJI STAR DCCS #600/#800](https://www.monotaro.com/g/00001393/)) |
| **Silicone damping grease** *(optional, e.g. Nyogel 774)* | 1 small jar | Only needed if running **greased Pattern `W`** (waffle) discs for lighter, smoother drag (~0.39 N·m max). |

### 3.4 Required Electronics & Power
| Item | Spec | Qty (1-Arm) | Qty (Full 2-Arm) | Notes |
|---|---|---|---|---|
| **Micro servo** | **MG90S** *(recommended: metal gears)* or **SG90** | **2** | **4** | Includes M2 horn screw for `PG` pinion. |
| **Magnetic encoder + magnet** | **AS5600 breakout (`23 × 23 mm`)** + **`Ø6 × 2.5 mm` *diametric* magnet** | **2 sets** | **4 sets** | Magnet **must be diametrically magnetized** (not axial); usually bundled with AS5600 board. |
| **Microcontroller** | **Seeed Studio XIAO RP2040** | **1** | **1** | Mounts inside `T1_chest_hub`. (You already own one from v0.) |
| **I²C multiplexer** | **TCA9548A** (or PCA9548A) 8-ch I²C mux breakout | **1** | **1** | **Required** because every AS5600 has a fixed I²C address (`0x36`). Mounts inside `T1_chest_hub`. |
| **Servo PWM driver** *(optional)* | **PCA9685** 16-ch PWM breakout | 0–1 | 0–1 | Optional (XIAO RP2040 can drive 4 servos directly, or reuse your v0 PCA9685). |
| **Power supply** | **5–6 V DC, ≥ 3 A** (6 V recommended for +20% servo torque) | **1** | **1** | Dedicated servo rail; share GND with XIAO RP2040. |
| **Wiring & connectors** | 26–28 AWG silicone wire, 4-pin JST/Dupont headers | 1 kit | 1 kit | Route through hollow `T3` spine and humerus/forearm channels. |

### 3.5 Required Structural Fasteners (Torso Skeleton & Elbows)
All M3/M4 stainless socket-head bolts can be ordered from one MonotaRO series page: **[Osaka Damashii SUS Socket Head Cap Screws](https://www.monotaro.com/g/00010573/)**; nuts: **[M4 SUS Hex Nut](https://www.monotaro.com/p/2876/3667/)** / **[M3–M4 SUS Hex Nut Series](https://www.monotaro.com/g/00010612/)**.

| Fastener | Size | Qty (1-Arm) | Qty (Full 2-Arm) | Where Used |
|---|---|---|---|---|
| **M3 × 10 socket/pan screw** | M3 × 10 | **1** | **2** | Flush axial retention screw through `+X` face of `E2_elbow_forearm_hub` into `E4` D-shaft end |
| **M3 × 16 socket-head screw** | M3 × 16 | **3** | **6** | `E7_elbow_outer_cheek` → `E2` bridge (self-tapping into `Ø2.5` pilots, no nuts) |
| **M4 × 20 bolt** | M4 × 20 | **1** | **2** | Axial mount from inside `T1_chest_hub` into Shoulder `P7v2` parent link |
| **M4 × 25 bolt + M4 nut** | M4 × 25 | **1** | **2** | Split-clamp pinch bolt on `T1_chest_hub` shoulder sockets (locks rotation) |
| **M4 × 30 bolt + M4 nut** | M4 × 30 | **3** | **6** | `E5 ↔ E2` (forearm), `E6 ↔ E1` (lower humerus), `E6 ↔ Shoulder P6` (indexed upper humerus) |
| **M4 × 55 bolt + M4 nut** *(or printed Ø4 pins)* | M4 × 55 | **3** | **3** | Cross-bolts locking spine stack (`T4 ↔ T3_low ↔ T3_up ↔ T1`; 1 per joint — the two crossed holes meet in the middle). At `T1` the head goes in the front recess and the nut in the rear hex pocket |
| **M4 × 20 bolt + M4 heat-set insert** *(optional)* | M4 × 20; insert ≤ 8 mm long for a `Ø5.6` hole | **2** | **2** | Upper `T5_rib_arc` onto `T1` (blind holes, no nut access) |
| **M4 × 25 bolt + M4 nut** *(optional)* | M4 × 25 | **2** | **2** | Lower `T5_rib_arc` onto upper `T3` (20 mm grip) |
| **M8 bolts or C-clamps** *(optional)* | M8 | 2–4 | 2–4 | Securing `T4_waist_base` (`Ø8.5 mm` corner holes) to a bench/table/chair |

### 3.6 Optional Hardware (Passive Shoulder $\theta_2$ Drag & Backup Snap Screws)
- **Passive Shoulder $\theta_2$ Drag Pack** (`2 sets` per shoulder → `2 sets` for 1-arm, `4 sets` for full 2-arm):
  - Felt washer `22 × 8.6 × 2 mm` (`×2` per shoulder — cut from [MonotaRO 2 mm Hard Felt Sheet](https://www.monotaro.com/g/00403164/))
  - Steel washer `22 × 8.6 × 1 mm` (`×2` per shoulder — [MonotaRO SUS Flat Washer M8](https://www.monotaro.com/g/06150313/))
  - Wave spring `Ø20 / Ø12 × 5 mm` (`×2` per shoulder — [MonotaRO Wave Springs](https://www.monotaro.com/g/04341368/) or [Wave Washers](https://www.monotaro.com/g/00045508/))
  - Shim washer `20 × 8.6 × 1 mm` (`×2` per shoulder — [Iwata Shim Ring ID8×OD20×1.0](https://www.monotaro.com/p/4579/9564/))
- **Backup Screws for Snap-Fit Shoulder/Elbow Joints** *(all snap tool-free; add for heavy/long-term use)*:
  - `M3 × 20` (`×3` per shoulder — ball halves `P3v2 ↔ P4v2`, most recommended backup)
  - `M3 × 12` + nuts (`×3` per shoulder — cup halves `P1v2 ↔ P2v2`)
  - `M3 × 10` (`×3` per joint — cap → drum)
  - `M2 × 6` (`×2` per joint — servo tabs; included with MG90S/SG90)
- **Future InMoov Shell Attachment:** `M3 × 8–12` screws (`×16` per arm) into the `4 × M3` shell-mount rings on `E5` and `E6`.

### 3.7 Superseded Parts — Do NOT Buy
- ~~Sunes CWS wave spring (`WP29.5P080N7`)~~ → replaced by Samini `11-1340`
- ~~1 mm felt/cork sheet for $\theta_1$ friction faces~~ → replaced by printed `H`/`W` pads
- ~~B10K rotary potentiometers~~ → replaced by AS5600
- ~~Ø8 steel D-shafts & laser-cut steel S-discs~~ → all 3D-printed

---

## 4. Complete 3D-Print Manifest

> **Mirroring note for Full 2-Arm Build:** All `v2/stl/` and `elbow_v2/stl/` files are modeled for the **Left Arm (`+X`)**. For the **Right Arm (`-X`)**, mirror the **asymmetric housings** (`P1v2`, `P2v2`, `P3v2`, `P4v2`, `P7v2`, `E1`, `E2`, `E3`, `E7`) across the **YZ plane (X-axis mirror)** in your slicer. Symmetric/internal parts (`F`, `S`, `PP`, `CF`, `CR`, `PG`, `MS`, `PS`, `E4`, `E5`, `E6`, `P5v2`, `P6`) do **not** need mirroring (`CR`/`CF` threads must NOT be mirrored so thread handedness stays consistent!).

### 4.1 Shared Clutch Internals (`3dprint/v2/stl/`)
| STL File | Qty (1-Arm / 2 joints) | Qty (Full / 4 joints) | Material | Key Print Settings |
|---|---|---|---|---|
| `F_friction_disc_pattern_H.stl` *(or `_W`)* | 8 | **16** | **PETG** | Flat, pads up, 0.2 mm layers, 100% infill, concentric top |
| `S_printed_disc_pattern_H.stl` *(or `_W`)* | 6 | **12** | **PLA** | Flat, pads up, concentric top |
| `PP_pressure_plate_pattern_H.stl` *(or `_W`)* | 2 | **4** | **PLA** | Flat, pads up |
| `CF_cam_follower_M36.stl` | 2 | **4** | **PLA** | Flat on flange, 0.12–0.16 mm layers |
| `CR_cam_ring_gear44T_M36nut_involute.stl` | 2 | **4** | **PLA** | Flat, 0.12–0.16 mm layers; grease thread |
| `PG_pinion_29T_SG90_involute.stl` | 2 | **4** | **PLA** | Flat, 0.12–0.16 mm layers |
| `MS_magnet_sleeve.stl` | 2 | **4** | **PLA** | Flange down |
| `SP_printed_spring_PETG.stl` *(optional)* | *(2)* | *(4)* | **PETG** | Optional all-printed replacement for Samini `11-1340`; flat, 100% infill |

### 4.2 Shoulder v2 Structural Parts (`3dprint/v2/stl/`)
| STL File | Qty (1-Arm) | Qty (Full 2-Arm) | Material | Critical Orientation |
|---|---|---|---|---|
| `P1v2_cup_plusX_snap.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | **On its side** (X horizontal), tree supports |
| `P2v2_cup_with_drum.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | Mating plane down (drum upright) |
| `P3v2_ball_plusZ_snap.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | Mating plane down |
| `P4v2_ball_minusZ_snap.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | **On its side** (Z horizontal), tree supports |
| `P5v2_hub_Dbore.stl` | 1 | **2** | **PLA** | Flat |
| `P6_child_link_v1_unchanged.stl` | 1 | **2** | **PLA** | Flat or upright |
| `P7v2_cap_parent_link.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | **On its side** (X horizontal, `-Y` down), tree supports |
| `PS_printed_Dshaft_8.stl` | 1 | **2** | **PETG** *(rec.)* | **Lying flat, flat side down, 100% infill** |

### 4.3 Elbow v2.1 Structural Parts (`3dprint/elbow_v2/stl/`)
| STL File | Qty (1-Arm) | Qty (Full 2-Arm) | Material | Critical Orientation |
|---|---|---|---|---|
| `E1_elbow_drum_humerus.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | Drum cap-end down (tree supports under neck) or on side |
| `E2_elbow_forearm_hub.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | Flat on `+X` cheek, light tree supports |
| `E7_elbow_outer_cheek.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | Flat, inner face (no counterbores) down |
| `E3_elbow_cap.stl` | 1 | **2** *(1 L + 1 X-mirrored R)* | **PLA** | **On its side** (X horizontal, `-Y` down), tree supports |
| `E4_elbow_Dshaft.stl` | 1 | **2** | **PETG** *(rec.)* | **Lying flat, flat side down, 100% infill** |
| `E5_forearm_tube.stl` | 1 | **2** | **PLA** | Upright (tenon down, `215.5 mm` tall) |
| `E6_humerus_coupler.stl` | 1 | **2** | **PLA** | Upright (tenon down, `155.0 mm` tall) |

### 4.4 Chest-to-Waist Skeleton (`3dprint/torso_v2/stl/`)
| STL File | Qty (1-Arm & Full) | Size (mm) | Material | Orientation |
|---|---|---|---|---|
| `T1_chest_hub.stl` | **1** | `200 × 94 × 72` | **PLA** | Back face down (`-Z` on bed) |
| `T2_chest_cover.stl` | **1** | `120 × 60 × 10.5` | **PLA** | Flat outer face down |
| `T3_spine_segment.stl` | **2** | `88 × 193 × 52` | **PLA** | Upright (`Y` vertical, mortise down) |
| `T4_waist_base.stl` | **1** | `210 × 46 × 170` | **PLA** | Flat bottom down (`Y` vertical) |
| `T5_rib_arc.stl` | **2** *(opt.)* | `200 × 26 × 82` | **PLA** | Flat (`Y` vertical) |

---

## 5. High-Level Assembly Sequence

1. **Assemble Torso Skeleton:** Stack `T4_waist_base` → `T3_spine_segment` (`×2`) → `T1_chest_hub`, secure with `3 × M4 × 55` cross-bolts (front to back, 1 per joint; fit the `T1` bolt before the upper `T5` rib), and clamp/bolt `T4` to a sturdy table or chair.
2. **Assemble Shoulder v2 Unit(s):** Follow [v2/README.md](v2/README.md) steps 1–7 (grease `M36×4` thread + PTFE washer; keep dry `H` discs grease-free; set servo to minimum preload before fitting `PG` pinion).
3. **Mount Shoulders to `T1_chest_hub`:** Slide each `P7v2` `Ø20` parent link into `T1`'s shoulder socket, fasten the axial `M4 × 20` bolt from inside the electronics bay, and tighten the `M4 × 25` top split-clamp bolt.
4. **Assemble Elbow v2.1 Unit(s):** Stack the reused Rev D.1 clutch internals inside `E1`, snap on `E3_elbow_cap` & servo, slide `E2_elbow_forearm_hub` onto `E1`'s `Ø28` journal, insert `E4_elbow_Dshaft` into `MS_magnet_sleeve` and `E2`'s D-bore, fasten the flush `M3 × 10` retaining screw, then bolt on `E7_elbow_outer_cheek` (`3 × M3 × 16`) last.
5. **Connect Humerus & Forearm:** Bolt `E6_humerus_coupler` between Shoulder `P6` (choose your desired `30°` humeral twist index) and Elbow `E1` (`2 × M4 × 30`), then bolt `E5_forearm_tube` into `E2` (`1 × M4 × 30`).
6. **Wire Electronics in `T1_chest_hub`:** Connect all `AS5600` encoders to separate channels of the `TCA9548A` I²C mux → `XIAO RP2040`, connect all `MG90S` servos to the `5–6 V` power bus + PWM pins, snap on `T2_chest_cover`, and calibrate torque vs. servo angle.

---

## 6. Repository File Map
- [v2/](v2/) — Shoulder v2 CAD, Rev D.1 clutch internals, fit-test dummies, and [v2/README.md](v2/README.md)
- [elbow_v2/](elbow_v2/) — Symmetric Elbow v2.1 CAD (`ASSEMBLY_elbow_v2.step`), STLs, and [elbow_v2/README.md](elbow_v2/README.md)
- [torso_v2/](torso_v2/) — Chest-to-Waist Skeleton CAD (`ASSEMBLY_torso_v2.step`, `ASSEMBLY_upper_body_v2.step`), InMoov shell overlay (`InMoov_Reference_Shells.glb`), and [torso_v2/README.md](torso_v2/README.md)
- [inmoov_ref/](inmoov_ref/) — Full downloaded InMoov STL library (350 STLs) + official URDF & assembled shell meshes
