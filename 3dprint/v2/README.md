# Joint Module v2 — v1 shoulder joint + switchable θ1 friction clutch (Design 2E)

Built in SolidCraft from the v1 STEP parts. Implements Section **2E** of [DESIGN_V2_README.md](../../DESIGN_V2_README.md) on the v1 2-DOF ball-and-cup joint. Same coordinate system as v1: **X = θ1 (flexion) axis, Y = up, Z = forward**, mm.

**Rev B (printed version):** all mechanical parts are 3D printed except the bought spring(s), fasteners/washers and the electronics. (Rev B–C used felt liners on the friction discs; Rev D replaces them with printed pad patterns.)

**Rev C (snap-fit fastening):** every joint now snaps together, so the module can be assembled and taken apart without tools. Load-bearing joints keep their screw holes, so screws can be added later; light parts snap only. See [Fastening](#fastening-snap-fit--optional-screws-rev-c).

**Rev D (catalogue spring + printed friction pack):** the series spring is now a stock **Samini 11-1340** compression spring (MonotaRO / MISUMI), and the felt liners are replaced by **printed friction discs with a raised pad pattern** whose radius sets the torque range (L / S / H). See [Spring and force analysis](#spring-and-force-analysis-rev-d) and [Printed friction pack](#printed-friction-pack-rev-d).

**Rev D.1 (fit and retention fixes, `retention_v2.py`):** the spring now touches the follower at the minimum setting (pocket 0.6 → 0.5 mm); the D-shaft has a −X stop (a flange on the magnet sleeve bears on a new thrust land on the cap), so it can no longer slide toward the AS5600; and the D-bores of the hub and F discs are tightened to r 4.05 / flat 3.60, cutting the rotational play from ±13° (F discs) and ±3.5° (hub) to ±1.7°. See [Fit and retention (Rev D.1)](#fit-and-retention-rev-d1).

![v2 iso](preview_iso.png)

*Section through the XY plane: cup and ball (right), friction pack, spring, threaded cam and cap with parent link (left), SG90 on top:*

![v2 section](section_xy.png)

*Section through the 45° plane, showing the cap snap hooks (top and bottom) engaging pockets in the drum:*

![v2 snap section](section_snap.png)

## What changed from v1

| Item | v1 | v2 |
|---|---|---|
| θ1 axis | Two printed Ø8 pins on the hub | One **printed Ø8 D-shaft** through a D-bore in the hub (P5v2) |
| θ1 resistance | Loose plain bearing | **Friction pack with 8 friction faces**, preload set by SG90/MG90S through a self-locking M36 thread and a series spring |
| θ1 angle sensing | None | **AS5600 magnetic encoder** in the cap, with a diametric magnet on the shaft end |
| Parent link | Part of P2 | Moved to the cap (P7v2), which **snaps** onto the drum on P2 |
| θ2 resistance | Loose plain bearing | Passive felt washer + wave spring inside the ball (fixed preload, set with shims) |
| Fastening | M3 screws on cup and ball halves | **Snap fits everywhere**; screw holes kept on cup, ball and cap as an option (Rev C) |
| P1, P3, P4 | — | Regenerated from v1 with snap features (P1v2, P3v2, P4v2) |
| P6 | — | **Unchanged** (v1 file reused) |

### Rev B changes (all-printed)

| Item | Rev A | Rev B |
|---|---|---|
| θ1 shaft | Ø8 steel D-shaft | **Printed** Ø8 D-shaft, 120.7 mm |
| Drum-keyed discs S1–S3 | 1.5 mm laser-cut steel | **Printed**, 2 mm |
| Spring | "OD 26 / ID 21 coil, k ≈ 16" — not buildable (would be solid at its installed length) | Sunes CWS coiled wave spring WP29.5P080N7 (OD 29.5, free 13.9 mm, 15.7 N/mm) — *replaced in Rev D by the Samini 11-1340, see below* |
| Spring cavity | 8 mm | 13.9 mm; drum, shaft and everything behind the plate moved 7.5 mm toward −X |
| Cap → drum | 4 × M3 screws | **3 snap hooks** at 45°/165°/285° with thumb tabs, catching pockets in the drum (Rev C; Rev B had 4) |

### Changes from the Section 2E proposal (and why)

1. **The clutch sits on the −X (P2 / torso) side, not +X.** The cup opening reaches about 77° latitude toward +X, so a drum on P1 would hit the child link at high abduction (θ2 → 60°). On −X the opening only reaches about −27°, so the drum stays clear.
2. **The clamp-force loop closes through the drum and cap, not the shaft.** Closing it on the shaft would need a thrust bearing between the cam and a shaft collar. With 8 friction faces the clamp force is only about 21 N (18.5 N in Rev D), and it runs through a closed, round tube (and, in Rev B, the four snap hooks). This is not like v0's cantilevered lid.
3. **The cam is a printed M36×4 thread**, not a face cam. Its lead angle is about 2.2°, so it self-locks, and it is easy to model and print.
4. **The B10K pot is replaced by an AS5600** because the parent link occupies the end of the shaft axis. This also addresses the open "easier-to-mount potentiometer" item.

## Fastening: snap-fit + optional screws (Rev C)

| Joint | Load | Snap | Screws |
|---|---|---|---|
| **Cup halves P1v2 ↔ P2v2** (3 ears) | High (arm load, shaft bearing, shaft drag about θ1) | Per P1 ear: **2 rigid cheeks** (1.4 mm, 0.2 mm gap) straddle the P2 ear and lock rotation about the shared θ1 axis (±0.3°), plus **1 hook over the ear's outer face** (arm 9.4 × 6 × 1.2 mm, lip 0.7 mm, 0.4 mm gap to the ear, ≈ 1.4 % strain) that flexes radially and clicks behind the P2 ear. **Thumb tab** (3.6 × 3 mm) past the lip: lift it outward to free the lip. (Rev C.1: in Rev C the hooks flexed sideways and all sat on the same side of their ears, so turning P1 about the θ1 axis by ≈ 1° slid all 3 lips off.) | **Optional**: M3 × 12 + nut through the existing ear holes (unchanged) |
| **Ball halves P3v2 ↔ P4v2** | Medium (≈ 10 N apart from the θ2 wave springs, arm load) | 2 internal hooks on P4 (arm 11.6 × 4 × 1.6 mm, lip 0.8 mm, ≈ 1.4 % strain) catch ledges inside P3, at φ = 117° and 295° — the only sectors clear of the shaft sweep (checked against the full θ2 sweep), the 3 fastening columns and the child-link flange. Lead-in is one 45° ramp. Release: with the cup removed, push a Ø2 pin into the 2 release holes on P3 (r 22.4) to cam the hooks inward. | **Optional**: M3 × 20 into the existing column holes (unchanged) |
| **Cap P7v2 ↔ drum P2v2** | Medium (≤ 20 N spring reaction) | **3 hooks at 45°/165°/285°** (120° apart, one-hand squeeze; arm 9.2 × 6 × 1.1 mm, lip 0.7 mm, ≈ 1.4 % strain), each with a **thumb tab** (3.5 × 3 mm) past the lip. Lift the 3 tabs and the spring pushes the cap off (set the servo to minimum preload first). | **Optional**: 3 × M3 × 10 at 67.5°/112.5°/247.5° (cap Ø3.4 holes, drum Ø2.5 pilots, 10 mm deep), clear of the hooks, key slots and pinion window |
| **SG90 ↔ cap** | Low (≈ 0.1 N·m) | **Snap only, half-permanent**: 2 clips (free arm 7.7 × 6 × 1.0 mm — a 0.4 mm relief slot frees it from the root block — lip 0.6 mm, **flat catch face**, 45° lead-in, ≈ 1.5 % strain) grip the ends of the servo's mounting tabs, so it does not pull out. Release: push the 2 **thumb tabs** (3.2 × 6 × 3.2 mm, at the clip tips) outward and lift the servo. 4 side stops locate it in Y. | Backup: the M2 pilots are still there |
| **AS5600 board ↔ cap** | None | **Snap only, half-permanent**: 2 latches on the ±Z pocket walls (lip **0.6 mm, flat catch face**, 45° lead-in). Rev C.2: the arm runs through the cap in a slot and is rooted on a small U-bracket on the back of the cap, so its free length is 8.9 mm (was 4.4 mm, ≈ 4.4 % strain; now ≈ 1.1 %). Release (cap off): push each latch tip outward into its slot with a fingernail or a small flat screwdriver. Pocket 1 mm deeper; magnet–chip gap ≈ 2 mm (AS5600 range 0.5–3 mm). | — |
| Magnet sleeve, pinion | — | Press fit / servo horn screw (unchanged) | — |

Strains are root strains of a straight cantilever, ε = 1.5·t·δ/L² (t arm thickness, δ lip deflection, L root-to-lip length). All are ≤ 1.5 % so they suit **PLA** (see [PLA check](#pla-check-rev-c2)).

![ball snaps](section_ball_snaps.png)

*Cup ear hooks (Rev C.1), magenta = P1, blue = P2: each P2 ear is straddled by 2 rigid cheeks; the hook runs over the ear's outer face with its thumb tab past the lip.*

![ear hooks](view_ear_hooks_C1.png)
*Section through the ball along the φ = 117° plane (the 295° hook is just off the opposite side): hub with θ2 packs (centre), P4 hooks catching the P3 ledges (left and right, at the equator), cup ear hooks (bottom).*

![servo clips](view_servo_clips.png)
*Servo held by two snap clips on the cap; the optional cap screw holes are visible on the cap face.*

**Sources:** P1v2, P3v2 and P4v2 are regenerated from `joint_v1.py` by [`joint_v2_snaps.py`](joint_v2_snaps.py) (CadQuery), because SolidCraft could not union new features onto the imported v1 ball. The cap, servo and encoder features are in the SolidCraft timeline.

## Design numbers (estimates, to be confirmed on the bench)

| Quantity | Value |
|---|---|
| Friction faces | 8: base/F1, F1/S1, S1/F2, F2/S2, S2/F3, F3/S3, S3/F4, F4/plate — printed PETG F discs on printed PLA (Rev D, no felt) |
| Effective radius | Set by the printed pad ring: **L 11.6 / S 17.0 / H 22.0 mm** (H is the default) |
| Servo → cam gear | 29T pinion : 44T ring, module 1, ratio 1.52 → 180° servo = 118.6° cam |
| Thread lift | M36×4: 118.6° → **1.32 mm** |
| Spring | **Samini 11-1340**, 14.0 N/mm: 1.32 mm lift → **≈ 18.5 N** (16.6–20.3 N over the ±10 % rate tolerance); installed at its free length (0 N) at the minimum-preload end; uses 1.3 of its 7.6 mm travel |
| Max friction torque | 8 × μ × 18.5 N × r_eff → **≈ 0.98 N·m** with the H pads at μ 0.3 (requirement 0.8 N·m; met for μ ≥ 0.25) |
| Resolution | 1° servo ≈ 0.10 N ≈ 0.005 N·m (H pads) |
| Servo load | ≈ 0.075 N·m (≈ 42 % of SG90 stall) with a greased thread (μ 0.15) and a PTFE washer (μ 0.1) |
| Printed shaft torsion | 0.8 N·m on the Ø8 D-section ≈ 10 MPa shear; PLA or PETG printed lying flat ≈ 25–30 MPa → safety factor ≈ 2.5 |
| Snap hooks (cap) | Arm 9.2 × 6 × 1.1 mm, lip 0.7 mm; ≈ 1.4 % strain (Rev C.2, PLA); ≤ 20 N spring reaction (Rev D) shared by 3 flat lips |
| Gear teeth (PLA) | Servo stall 0.18 N·m → 12 N at the pinion pitch circle; Lewis bending ≈ 12 / (8 × 1 × 0.36) ≈ 4 MPa vs. ≈ 40 MPa for PLA → safety factor ≈ 10 |
| θ2 drag (passive) | ≈ 0.05 N·m with a ~10 N wave spring (adjust with shims) |

## Layout along the θ1 axis (x, mm)

`+37.7` shaft tip in P1 blind hole · `±12` hub (D-bore) · `−30.9…−40` plain bearing in P2 · `−40` drum base face · `−40…−58` F1 S1 F2 S2 F3 S3 F4 (F 3 mm, S 2 mm) · `−58…−61` pressure plate (0.5 mm spring seat) · `−60.5…−75.5` Samini 11-1340 spring (15 mm, in seats on both ends) · `−75…−86` cam follower (M36 external, 0.5 mm spring pocket) · `−79…−86.8` magnet sleeve (thrust flange `−86…−86.8`) · `−79…−87` cam ring (M36 internal + 44T) · `−87…−87.5` PTFE washer · `−87.5` drum end / cap face (thrust land to `−87.1`) · `−87.5…−93.5` cap · `−93.5…−137.5` parent link (M4 torso hole). Snap pockets on the drum OD at `−79.2…−77`. SG90 at (y = 36.5, z = 0) behind the cap; pinion meshes through a window in the drum wall.

## Parts

### Print (PLA — checked in Rev C.2; PETG also works)

**Orientation rule for every snap:** the flexing arm must lie *in* the layers (arm length horizontal on the bed). An arm that stands up along Z bends across the layer lines and snaps at about a third of the strain. The orientations below follow that rule; use tree supports where noted.

| File | Qty | Notes |
|---|---|---|
| `stl/P1v2_cup_plusX_snap.stl` | 1 | v1 cup +X half + 3 ear snap hooks (radial flex, thumb tabs) + 6 anti-rotation cheeks (bolt holes kept). **Print on its side** (θ1 axis X horizontal), ear cluster facing sideways, tree supports. *Not* mating-plane down: the hooks and cheeks stick out past the mating plane. |
| `stl/P2v2_cup_with_drum.stl` | 1 | Cup −X half + drum (Ø61, 3 key slots, pinion window, 3 snap pockets, 3 optional M3 pilots). Print with the mating plane down so the drum stands upright. |
| `stl/P3v2_ball_plusZ_snap.stl` | 1 | v1 ball +Z half + 2 internal snap ledges + 2 Ø2.2 release holes (screw holes kept). Mating plane down. |
| `stl/P4v2_ball_minusZ_snap.stl` | 1 | v1 ball −Z half + 2 internal snap hooks (pilot holes kept). **Print on its side** (Z horizontal), turned so the 2 hooks are at the same height, tree supports. *Not* mating-plane down: the hooks stick 7 mm out past the mating plane, and standing up they would bend across the layers. |
| `stl/P7v2_cap_parent_link.stl` | 1 | Cap + 3 snap hooks with thumb tabs + 3 optional M3 holes + parent link + AS5600 pocket with 2 snap latches + wire groove + SG90 pads with 2 snap clips and side stops + 0.4 mm thrust land (7 pads, r 12.2–15.6) around the AS5600 pocket (Rev D.1). **Print on its side** (link axis X horizontal), servo pads on top (−Y side down), tree supports. All 7 snap arms then lie in the layers. (Rev C said "cap face down" — that stands the arms up across the layers, the weak direction.) |
| `stl/P5v2_hub_Dbore.stl` | 1 | v1 hub with the printed X pins removed and a D-bore r 4.05 / flat 3.60 (Rev D.1; was r 4.1). Ream or sand to a sliding fit on the shaft: the tighter it is, the less dead band. |
| `stl/PS_printed_Dshaft_8.stl` | 1 | Ø8 D-shaft, 120.7 mm. Print **lying flat, flat side down, 100 % infill** (PLA is fine for strength — SF ≈ 2.5 in torsion — but brittle if the arm is knocked; PETG is tougher). Sand lightly to slide through the hub/discs. |
| `stl/F_friction_disc_pattern_H.stl` | 4 | **Printed friction disc** (Rev D): Ø48 × 3, D-bore r 4.05 / flat 3.60 (Rev D.1), 0.4 mm pad ring r 20.5–23.5 with 12 radial grooves on the +X face (Pattern 1). **PETG.** Print flat, pads up, 0.2 mm layers, 100 % infill, concentric top infill. **`_W`** (Pattern 2, Waffle: r 19.0–23.5, 12 radial 1.0 mm grooves + 1 concentric 0.9 mm sub-groove = 24 pads) is tuned for thin damping grease / anti-stick-slip. |
| `stl/S_printed_disc_pattern_H.stl` | 3 | Ø49 × 2 + 3 tabs, Ø10 bore; matching pad ring (`_H` / **`_W`**) on the +X face. **PLA** (or ABS; PETG with grease on `_W`). Print flat, pads up, concentric top infill. |
| `stl/PP_pressure_plate_pattern_H.stl` | 1 | Keyed (3 tabs); matching pad ring (`_H` / **`_W`**) on the +X face (toward F4); Ø13.6 × 0.5 spring seat on the −X face. **PLA.** Print pads up. |
| `stl/SP_printed_spring_PETG.stl` | 1 | **Optional 3D-printed PETG compression spring** (`spring_v2.py`; replaces bought Samini 11-1340): OD 36 / ID 30 / L 14.0 mm, 2 staggered 3-post flexure beam rings (`t = 1.4 mm`, `k ≈ 14.5 N/mm`, `~19.1 N` at 1.32 mm stroke, `ε_max ≈ 0.59 %`). Print flat on either end face (X vertical) in **PETG**, 100 % infill, 0.20 mm layers. |
| `stl/CF_cam_follower_M36.stl` | 1 | Keyed flange + external M36×4 thread; Ø13.6 × 0.5 spring pocket (Rev D.1) with a floor ring (Ø9.2 bore) so the Ø13 spring has a full seat |
| `stl/CR_cam_ring_gear44T_M36nut_involute.stl` | 1 | **44T m1 involute gear** (Rev C.2, `gears_v2.py`) + internal M36×4 thread with **0.3 mm printing clearance** (Rev C.3, `cam_thread_v2.py`). Print flat, 0.12–0.16 mm layers. Grease the thread. |
| `stl/PG_pinion_29T_SG90_involute.stl` | 1 | **29T m1 involute pinion** (Rev C.2), Ø4.7 bore for the servo spline, plus an M2 screw. Print flat, 0.12–0.16 mm layers. |
| `stl/MS_magnet_sleeve.stl` | 1 | Fits on the shaft end; Ø6 × 2.5 magnet pocket; **Ø31.2 thrust flange** on the magnet end (Rev D.1), the shaft's −X stop. Print flange down. |
| `stl/P6_child_link_v1_unchanged.stl` | 1 | Same as v1 |

### Fit-test dummies (print once, in any material, to check sizes before buying)

`stl/fit_test_dummies/` holds printable copies of every bought part, in its assembled size: `DUMMY_SG90_servo` (body, mounting tabs and Ø4.6 spline stub — test the clips and the pinion fit), `DUMMY_AS5600_board_23x23x1.6` (test the latches), `DUMMY_magnet_6x2.5`, `DUMMY_spring_Samini_11-1340_OD13_ID9.8_L15` (solid tube: test the spring seats), `DUMMY_PTFE_washer_44x37x0.5`, and the θ2 pack (`DUMMY_theta2_felt_washer…`, `…steel_washer…`, `…wave_spring…`, `…shim…`). They are not functional. The D-shaft is already a printed part (`PS_printed_Dshaft_8`). The real SG90 spline is serrated (Ø4.8 over the teeth), so the pinion's final fit can only be checked on the real servo.

### Bought

| Item | Qty | Notes |
|---|---|---|
| **Samini 11-1340** compression spring — SWP-A piano wire Ø1.6, OD 13, ID 9.8, free length 15, **14.0 N/mm** (±10 %), max deflection 7.6 mm, max load 105 N | 1 (buy 2) | Samini catalogue ([search](https://www.samini.co.jp/products/search_product/search.php)); sold on MonotaRO and MISUMI under the same number. Stainless alternative: **12-1340** (SUS304, same size, 11.5 N/mm → ≈ 15 N, H pads reach 0.8 N·m only for μ ≥ 0.33). Grease it lightly (piano wire rusts). |
| PTFE washer 44 × 37 × 0.5 | 1 | Between the cam ring and the cap |
| **Grease** (plastic-safe: PTFE- or silicone-based) | 1 small tube | **Required**: cam thread and both faces of the PTFE washer (dry, the servo needs ≈ 2× the torque, close to stall); a light coat on the steel spring. Keep it off the friction discs. |
| AS5600 board (23 × 23) + Ø6 × 2.5 diametric magnet | 1 | I²C to the XIAO RP2040 |
| SG90 (or **MG90S**, recommended) | 1 | Spline toward +X |
| M2 × 6 screws (servo tabs; come with the servo) | 2 | **Optional** — the servo snaps in |
| M3 × 10 screws (cap → drum) | 3 | **Optional** — the cap snaps on |
| θ2 pack per side: felt washer 22 × 8.6 × 2, steel washer 22 × 8.6 × 1, wave spring Ø20/Ø12 × 5, shim 20 × 8.6 × 1 | 2 sets | Between the hub face (z = ±12) and the ball pole boss (z = ±21). The nominal stack (2 + 1 + 5 + 1 = 9 mm) exactly fills the 9 mm gap, so the wave spring has **no preload at nominal**: buy shims in several thicknesses (e.g. 0.1 / 0.2 / 0.5 mm, ID 8.6) and stack them until the drag is right. |
| v1 hardware: M3 × 20 × 3 (ball), M3 × 12 + nuts × 3 (cup) | | **Optional** — the halves snap together; add the screws for long-term use or high loads |

## Assembly order

1. **θ2 packs:** stack felt, steel washer, wave spring and shim on each hub Z pin. Then assemble the ball (P4v2, P6, P3v2) around the hub as in v1 steps 1–3; press P3v2 down until both internal hooks click. *Optional:* add the 3 × M3 × 20 screws.
2. Close P1v2 and P2v2 around the ball as in v1 step 4 until the 3 ear hooks click. *Optional:* add the 3 × M3 × 12 bolts and nuts.
3. Slide the **printed D-shaft** in from the open drum end: through the P2 bearing, the ball slot and the hub D-bore, into the P1 blind hole.
4. Inside the drum, stack F1, S1, F2, S2, F3, S3, F4 (F on the shaft flat, S tabs in the slots), then the pressure plate (pads toward F4), the spring (into the plate's seat) and the follower (spring in its pocket, tabs in the slots). All pads face +X (toward the cup). Run the pack dry; keep grease off the discs.
5. Screw the cam ring onto the follower **until the spring is just touching** (minimum-preload end), add the PTFE washer, and push the magnet sleeve (magnet in, flange toward the cap) onto the shaft end until it sits on the shaft's end face.
6. Press the AS5600 into the cap pocket until both latches click, and route its wires through the groove. Line the 3 hooks up with the 3 drum pockets and **push the cap on until all 3 hooks click**. *Optional:* add 3 × M3 × 10. To remove: set the servo to minimum preload and lift the 3 thumb tabs.
7. Push the servo onto the cap pads (between the side stops) until both clips click, with the pinion meshing through the window. **Before fitting the pinion,** set the servo to its minimum-preload end.

**Disassembly (no tools except a Ø2 pin):** servo (push the 2 clip thumb tabs outward, lift) → cap (servo to minimum preload, lift the 3 thumb tabs) → pack → cup (lift the 3 ear thumb tabs outward, after removing any bolts) → ball (Ø2 pin into the 2 release holes on P3, after removing any screws). The AS5600 board comes out after pushing its 2 latch tips outward.
8. Calibrate: map torque against servo command on the test rig (see Section 2E validation plan).

## PLA check (Rev C.2)

Written for printing every part in PLA. What was checked, what changed, and what PLA still cannot do.

**Snap fits.** PLA cracks at about half the strain PETG takes, and across layer lines at roughly a third. Rev C.1 was sized for PETG and its print notes stood several arms upright (across the layers), so in PLA most snaps would have broken on the first click.

| Snap | Rev C.1 strain | Rev C.2 strain | How |
|---|---|---|---|
| Cup ear hooks ×3 | 2.1 % | **1.4 %** | arm 1.4 → 1.2 mm, lip 0.8 → 0.7 mm, root moved 0.5 mm back; gap to the ear 0.3 → 0.4 mm so it does not fuse when printed |
| Ball hooks ×2 | 1.8 % | **1.4 %** | lip 1.0 → 0.8 mm |
| Cap hooks ×3 | 3.3 % | **1.4 %** | arm 1.6 → 1.1 mm, lip 1.1 → 0.7 mm |
| Servo clips ×2 | 3.2 % | **1.5 %** | arm 1.2 → 1.0 mm, lip 0.8 → 0.6 mm, 0.4 mm relief slot so the arm flexes from x −91 instead of −92 |
| AS5600 latches ×2 | 4.4 % | **1.1 %** | arm lengthened through the cap onto a U-bracket on its back face (free length 4.4 → 8.9 mm) |

The anti-rotation cheeks on P1 do not flex. Every snap was re-checked in CadQuery after the resize: flat catch on pull-out, ramp on push-in, no overlap at rest (see Checks). **The orientation in the print table matters as much as the dimensions.**

**Other parts in PLA:**

| Item | Verdict |
|---|---|
| Gears (29T/44T, m1) | OK. ≈ 4 MPa tooth bending at servo stall vs. ≈ 40 MPa strength. Use the involute files. |
| Printed D-shaft | OK for strength (SF ≈ 2.5 in torsion), but PLA is brittle: a knock on the arm can snap it at the D-flat. PETG is the safer material for this one part. |
| Spring preload path (cam ring thread, follower, pressure plate, cap hooks) and the friction pads | **Watch for creep and wear.** These carry the spring force all the time. Every 0.05 mm of creep or pad wear loses ≈ 0.7 N of the ≈ 18.5 N preload (≈ 4 % of the friction torque). Re-run the torque calibration after the first week, then monthly. |
| Heat | PLA softens at ≈ 55–60 °C. Keep the joint out of hot cars and direct sun, and do not leave the servo stalled. |
| Friction pack (PETG F discs on PLA) | OK at 0.05–0.11 MPa pad pressure; μ will settle during run-in and may drift as the pads polish — see [Printed friction pack](#printed-friction-pack-rev-d). |
| Screw holes and pilots | Unchanged; PLA holds self-tapping M3 well. |

## Part numbers (engraved)

Every printed part carries a small engraved number (DejaVu Sans Bold, 2.0–3.5 mm tall, 0.3–0.5 mm deep) matching the **#** in [DESIGN_V2_README Section E.1](../../DESIGN_V2_README.md). Each sits on a face that does no work (no friction, catch, thread or bearing face):

| # | Part | Where |
|---|---|---|
| 1 | P5v2 hub | −Y face |
| 2 | D-shaft | tip end face (inside the P1 blind hole) |
| 3 | P2v2 cup + drum | drum outside, 225° (between the −Y and −Z key slots), x ≈ −55 |
| 4 | F friction discs ×4 | "4L" / "4S" / "4H" (pattern variant) on the recessed +X core face near the bore, −Y side (engraved by `friction_discs_v2.py`) |
| 5 | S counter discs ×3 | +X face of the −Y tab (outside the pads) |
| 6 | Pressure plate | +X face of the −Y tab |
| 8 | Cam follower | +X face of the −Y tab (outside the spring seat) |
| 9 | Cam ring | x −79 face, band between thread root and gear root (2.0 mm text; engraved by `cam_thread_v2.py`) |
| 11 | Pinion | front face (x −79) |
| 13 | P7v2 cap + parent link | back face of the cap, −Y side |
| 14 | Magnet sleeve | outside, −Y (2.5 mm text) |
| 16 | P1v2 cup +X half | outer end of the pin boss (0.3 mm deep; 0.9 mm wall left) |
| 17 / 18 | P3v2 / P4v2 ball halves | at the +Z / −Z pole |
| 19 | P6 child link | rod end face, beside the M4 hole |

Not numbered (bought): 7 spring, 10 PTFE washer, 12 servo, 15 AS5600, 20 θ2 pack.

**Printing:** the strokes are ≥ 0.5 mm, fine for a 0.4 mm nozzle at 0.2 mm layers. On top faces they come out as 2 layers deep; on walls they print sideways and stay legible down to the 2.4 mm text.

**To turn them off:**
- *SolidCraft:* suppress the timeline group **`PART_NUMBERS`** (all 36 sketch/cut features: everything except the ball halves). Suppressed, every part returns to its exact un-numbered volume (checked).
- *Ball halves (17, 18):* SolidCraft cannot cut its imported spherical bodies, so these two are engraved by `joint_v2_snaps.py`. Run `python joint_v2_snaps.py <out> --no-numbers` and re-insert P3v2/P4v2 to drop them.
- *Cam ring (9):* engraved by `cam_thread_v2.py` (Rev C.3); add `--no-numbers` and re-insert CRv2 to drop it.
- *F discs (4x):* engraved by `friction_discs_v2.py` (Rev D); add `--no-numbers` to drop it. The old `No04_F*` features in `PART_NUMBERS` act on the hidden `OLD_F*_felt_carrier` bodies only.

## Checks done and open issues

- **Interference (Rev C):** checked in SolidCraft and, where its kernel could not decide, in CadQuery: no overlaps between any parts, including P1v2/P2v2/P3v2/P4v2, cap/drum, cap/servo and cap/AS5600. Ball hooks were checked against the hub, child link and a sweep of the shaft over the full θ2 range; ear hooks against P2, the ball and the cup opening.
- **SolidCraft export defect:** SolidCraft 0.30 dropped a drum snap pocket from its exported P2v2 even though its own model shows it. The `P2v2_cup_with_drum` STEP/STL in this folder are re-cut with `python joint_v2_snaps.py <out> <exported P2v2.step>`. **Re-run that step after any re-export of P2v2 from the `.sc` file.**
- **Snap strains are hand estimates** (beam formula, Rev C.2): ear hooks ≈ 1.4 %, ball hooks ≈ 1.4 %, cap hooks ≈ 1.4 %, servo clips ≈ 1.5 %, AS5600 latches ≈ 1.1 %; all within PLA's ≈ 1.5 % for repeated snapping, *if* printed in the orientations above.
- **Snap engagement check (Rev C.1, CadQuery on the exported solids):** each snapped part was moved 0.15–1.5 mm in its release direction (must collide on a flat face, contact volume ∝ distance) and slid in from outside (must first touch on a ramp, contact volume ∝ distance²). All 12 snaps pass (re-run after the Rev C.2 PLA resize): cup ears ×3 (0.1 mm play; rotation about the θ1 axis also tested: blocked at ±0.3° by the cheeks, and pulling apart at that limit is still blocked), cap hooks ×3 (0.25 mm play, taken up by the spring), ball hooks ×2, servo clips ×2, AS5600 latches ×2. No overlap at rest. Not checked: real pull-out force, which depends on the print. Print a test pair first and adjust the lip depth if they are too stiff or too loose.
- **Interference (Rev B):** all solid pairs in the assembled pose were checked in SolidCraft: **no overlaps**. The snap arms clear the drum OD by 0.2 mm and the lips sit in the pockets with 0.2 mm axial play. The follower/cam-ring thread pair could not be checked then (see Rev C.3 below).
- **Spring and friction pack (Rev D), checked in CadQuery:** spring (OD 13 / ID 9.8 × 15) clears the follower, plate and shaft (0.9 mm radial to the shaft); follower floor ring clears the shaft (0.6 mm) and the magnet sleeve (0.5 mm axial), also at full stroke; F discs (Ø48) clear the drum bore (2 mm), shaft, S discs and plate. **Contact check:** at every one of the 8 interfaces the touching area is exactly the pad ring (371.5 mm² for H), so only the pads carry load. Not checked: real μ, wear rate, stick-slip — bench only.
- **Spring part numbers:** an earlier note listed the Sunes CWS WP29.5P080N7 wave spring as MonotaRO 8278-0418. That listing could not be verified from here (MonotaRO blocks automated reading). If it exists as described, it would also fit (it sits on the flat faces outside the new seats), but Rev D is built and analysed for the Samini 11-1340.
- **Cam thread fit (Rev C.3):** the Rev C.2 cam ring's internal thread was an exact copy of the follower's thread: 0.00–0.03 mm clearance, with the follower crest (r 18.00) 0.03 mm past the ring's root (r 17.97). Printed in PLA it could not be screwed on. `cam_thread_v2.py` rebuilds only the ring's thread (inside r 18.8; gear and body unchanged) around the unchanged follower: 0.35 mm axial per flank (0.30 mm normal to the 30° flank), ring bore r 15.83 → **16.1** and ring root r 17.97 → **18.3** (0.3 mm radial at crest and root). Thread engagement drops from 2.1 to 1.9 mm radial, still ample for ≤ 21 N. Checked in CadQuery: section clearance 0.27–0.29 mm all round; no overlap in the assembled pose or with the follower screwed 30°, 118° (full servo stroke) and 200° along the helix; no overlap with the pinion. If your printer still binds, raise `AX_CLR`/`RAD_CLR` by 0.05–0.1 and re-run; if it is sloppy, lower them. The old ring is kept in `step|stl/superseded/CR_cam_ring_RevC2_zero_thread_clearance.*` — do not print it.
- **Gears (Rev C.2):** true involute teeth (m1, 20°) from `gears_v2.py`, with 0.3 mm total backlash and 0.35 mm tip clearance at the unchanged 36.5 mm centre distance. CadQuery mesh check through one full tooth pitch: no overlap; turning the pinion with the ring held shows ±0.6° free play before contact, as designed. The SolidCraft model keeps the old sketch-tooth bodies hidden (`OLD_*`); the files in `stl/superseded/` are those old gears — do not print them.
- **Mesh files:** every STL in `stl/` was checked to be one watertight body; one or two zero-thickness slivers that the exporters left were removed. The cap STL is written by CadQuery from its STEP because SolidCraft's STL of it was not stitched; the hub STL is written by SolidCraft because CadQuery's mesh of its imported pins is not stitched.
- **Fit and retention (Rev D.1), checked in CadQuery and SolidCraft:** no overlaps between the changed parts (cap, magnet sleeve, follower, hub, F discs) and everything around them, including the cam ring, follower (also at full thread slack, −0.35 mm), PTFE washer, AS5600 board, magnet, spring, shaft and ball halves. The board's insertion path (23 × 23 box from the pocket to the cap face) meets only the two latch lips, as before. Magnet sleeve: 0.3 mm to the thrust land (touches at −0.31 mm), 0.48 mm to the follower floor ring, 0.5 mm radial to the cam ring bore, 2.1 mm to the board. The spring touches both seats (0 mm gap). D-bore play: computed by searching shaft rotation and offset in the bore (2D), not measured.
- **θ1/θ2 range clearance of the new drum** was checked by geometry (the opening's latitude limits), **not by a motion sweep**.
- **Only 2 ball snaps fit** (on opposite sides). They hold the halves for handling and the θ2 spring preload; for long-term use add the 3 column screws.
- **Not applied yet** (Section 2D/2C): T1 narrowing, thicker cup wall, PETG shells and the θ3 collar. CadQuery now runs here (scratch virtualenv), so these can be added to `joint_v2_snaps.py` next.
- The servo body sits behind the cap at +Y (r 30.6–42.4 mm), so leave room for it in the torso/clavicle frame. The joint is now 7.5 mm longer along −X than Rev A.

## Servo capacity check

Torque needed at the servo while adjusting (thread: M36×4, mean Ø33.4, 30° flank; collar: PTFE washer, mean r 20.25 mm; gear ratio 1.52, ≈ 90 % gear efficiency). SG90 stall ≈ 0.18 N·m (1.8 kgf·cm at 4.8 V).

| Case | Clamp force | Torque at cam ring | Torque at servo | % of SG90 stall |
|---|---|---|---|---|
| **Rev D as built**: Samini 11-1340, thread greased (μ 0.15), PTFE washer (μ 0.1) | 18.5 N | 0.066 (thread) + 0.037 (washer) ≈ 0.10 N·m | **≈ 0.075 N·m** | ≈ 42 % — OK |
| Same, spring at +10 % rate | 20.3 N | ≈ 0.11 N·m | ≈ 0.083 N·m | ≈ 46 % — OK |
| Same, dry thread (μ 0.3) and printed washer (μ 0.25) | 18.5 N | ≈ 0.21 N·m | ≈ 0.16 N·m | ≈ 87 % — marginal |
| *Rev B–C (CWS spring, 15.7 N/mm), greased* | 21 N | ≈ 0.12 N·m | ≈ 0.085 N·m | ≈ 48 % |

Model: thread torque = F · r_m · (tan λ + μ/cos 30°) / (1 − μ/cos 30° · tan λ) with r_m 16.7 mm, tan λ = 4 / (π · 33.4); washer torque = μ · F · 20.25 mm; servo torque = ring torque / (1.52 × 0.9). Greased, that is **0.0041 N·m at the servo per newton of clamp force**.

- **Grease on the thread and the PTFE washer are required**, not optional (dry it is 0.0085 N·m per newton, close to stall). Keep grease off the friction discs.
- The cam is self-locking (lead angle 2.2° vs. friction angle ≈ 10°), so the servo only works while changing the setting; it can be switched off afterwards.
- **MG90S is not stronger** than the SG90 (≈ 1.8 kgf·cm at 4.8 V, ≈ 2.2 at 6 V). Its benefit is metal gears: less backlash and drift. Running either at 6 V gives ≈ 20 % more torque.
- The limit is energy, not just torque: the servo only travels 180°, and spring energy grows with force² (F²/2k), while the thread loses ≈ 70 % to friction. Doubling the clamp force needs ≈ 4× the work.

## Spring and force analysis (Rev D)

**Requirement.** θ1 resistance adjustable from **0** (Hemiplegia mode: spring at its free length) to **≥ 0.8 N·m**, set by the SG90 within its 180° travel, at no more than about half of the servo's stall torque.

**Spring choice.** No catalogue spring matches the old 13.9 mm cavity at ≈ 16 N/mm. All 1,474 sizes in Samini's compression spring catalogue were filtered against the space limits (OD ≤ 45, ID ≥ 9.5 for the turning Ø8 shaft, rate 10–25 N/mm, short). A 20 mm spring such as **12-1450** (17.6 N/mm) would need a 6 mm pocket in the follower, but the magnet sleeve sits inside the follower bore from x −79, so only ≈ 3 mm is available. The **11-1340** needs only 1.1 mm, split into two seats.

| | Value |
|---|---|
| Part | **Samini 11-1340**: SWP-A piano wire Ø1.6, OD 13, ID 9.8, free length 15.0 mm, 14.0 N/mm (catalogue tolerance ±10 %), total deflection 7.6 mm, max load 105 N |
| Seats | Pressure plate: Ø13.6 × 0.5 mm counterbore. Follower: Ø13.6 × 0.5 mm pocket (Rev D.1; was 0.6), with its bore narrowed to Ø9.2 for 3 mm behind the pocket so the spring end sits on a full ring (the old Ø13 bore was wider than the spring's ID). Floor to floor is exactly 15.0 mm, the spring's free length: it touches both seats at 0 N at the minimum setting. (Rev D left 0.1 mm of slack, which made the spring look detached in CAD and let it rattle.) |
| Clearances | Spring ID to shaft: 0.9 mm radial (both ends are located, so it cannot drift onto the turning shaft). Follower floor ring: 0.6 mm to the shaft, 0.5 mm to the magnet sleeve. |
| Stroke | 180° servo → 118.6° cam ring → **1.32 mm** (M36×4) |
| Force at full stroke | 14.0 × 1.32 = **18.5 N** (16.6–20.3 N over the rate tolerance) |
| Spring use | 1.32 of 7.6 mm (17 %); 18.5 of 105 N: far from solid, no set |

**Friction torque.** T = 8 faces × μ × N × r_eff. With the printed pads, r_eff is fixed by the pad ring (see next section), and μ for dry PETG on PLA is estimated at 0.25–0.35 (to be measured).

| Pad variant | r_eff | T at 18.5 N, μ 0.25 | μ 0.30 | μ 0.35 | greased (μ ≈ 0.12) |
|---|---|---|---|---|---|
| L (r 10–13) | 11.6 mm | 0.43 N·m | 0.51 N·m | 0.60 N·m | 0.21 N·m |
| S (r 15.5–18.5) | 17.0 mm | 0.63 N·m | 0.76 N·m | 0.88 N·m | 0.30 N·m |
| **H (r 20.5–23.5)** | **22.0 mm** | **0.82 N·m** | **0.98 N·m** | **1.14 N·m** | 0.39 N·m |
| *Felt (r 16, μ 0.3), for comparison* | 16 mm | — | 0.71 N·m | — | — |

- **H meets the 0.8 N·m requirement for μ ≥ 0.25** (μ ≥ 0.27 if the spring is 10 % soft). With the old felt layout, the 11-1340 would have reached only ≈ 0.71 N·m: the larger pad radius is what makes the softer catalogue spring work.
- **Torque is linear in servo angle** from 0 to the maximum: ≈ 0.10 N and ≈ 0.0054 N·m per servo degree (H, μ 0.3).
- **Sensitivity:** a 0.1 mm error in thread position, backlash or creep is 1.4 N, about ±0.07 N·m at the H maximum. The series spring is still what keeps this small (a rigid pad would give several N·m).
- **The spring is not a joint spring.** It only sets the clamp force; the arm feels pure friction (constant drag, no return toward a position), as before.

**Servo load** — see [Servo capacity check](#servo-capacity-check): ≈ 0.075 N·m, **≈ 42 % of SG90 stall** greased (≈ 46 % with a 10 % stiff spring). Lower than Rev B–C (48 %) because the spring force is lower. Still self-locking (lead angle 2.2° vs. friction angle ≈ 10°), so the servo can be switched off between adjustments.

## Printed friction pack (Rev D)

![friction disc patterns](view_friction_disc_patterns.png)

*F disc variants L, S and H (Ø48, pads up) and an S disc with the H pattern. The engraved "4L/4S/4H" sits on the recessed core face.*

**What a surface pattern can and cannot adjust.** Friction torque is μ × N × r_eff per face.
- **N** is adjusted continuously by the servo (0–18.5 N).
- **μ** is a material property; a printed pattern barely changes it, and stick-slip and polishing are material effects too.
- **r_eff** is where the pattern works: only the raised pads touch, so the pad ring fixes the radius at which the friction acts. A flat printed face touches at random high spots, so its r_eff (and torque) wanders from print to print; pads make it repeatable and selectable.

So the pattern gives three **torque ranges**, picked at print time, and the servo sets the level within the range:

| Variant | Pad ring | r_eff | Pad area per face | Pad pressure at 18.5 N | Range (μ 0.3) | Use |
|---|---|---|---|---|---|---|
| L | r 10.0–13.0 | 11.6 mm | 174 mm² | 0.11 MPa | 0–0.51 N·m | Mild symptoms, fine resolution |
| S | r 15.5–18.5 | 17.0 mm | 277 mm² | 0.07 MPa | 0–0.76 N·m | Middle |
| **H (default)** | r 20.5–23.5 | 22.0 mm | 372 mm² | 0.05 MPa | 0–0.98 N·m | Meets the 0.8 N·m requirement |

**Geometry.**
- **Pads:** a 3 mm wide, 0.4 mm high ring, cut by **12 radial grooves** (1.2 mm wide) that carry wear debris out of the contact.
- **One patterned face per sliding pair, always the +X face** (toward the cup). Each F disc, S disc and the pressure plate prints with its pads on top and a flat bottom on the bed, so nothing overhangs. Going along the stack: drum base ↔ F1 pads, F1 back ↔ S1 pads, S1 back ↔ F2 pads, … F4 back ↔ plate pads.
- **F discs** are new: Ø48 (was Ø44; 2 mm clear of the drum bore) × 3 mm = 2.6 core + 0.4 pads. D-bore r 4.05 with the flat at y 3.60 (Rev D.1; Rev D had r 4.15 / flat 3.75, which let the shaft turn ±13° in the discs before they gripped).
- **S discs and the plate** keep their thickness; the 0.4 mm relief is cut into their +X face inside r 24.6, so their tabs and engraved numbers are untouched.
- The stack length (x −40 to −61) is unchanged.

**Materials.** F discs in **PETG**, S discs and plate in **PLA** (the drum base is PLA too), so every one of the 8 faces is PETG on PLA. Dissimilar plastics wear and squeal less than like-on-like. Print the pads at 0.2 mm layers with ironing, and run the pack **dry**.

**Second adjustment: lubrication.** A thin film of damping grease on the pads drops μ to ≈ 0.10–0.15 and makes sliding smoother, at ≈ 0.4× the torque (H greased ≈ 0.39 N·m max). Useful for a "light" range; it cannot reach 0.8 N·m.

**Mixing variants.** Of the 8 faces, 4 use the F disc pads, 3 the S disc pads and 1 the plate pads. Printing F discs and S discs/plate in different variants gives intermediate ranges, e.g. F = H with S and plate = S → r_eff ≈ 19.5 mm.

**Risks (bench test before trusting the calibration):**

| Risk | Why | What to do |
|---|---|---|
| μ outside 0.25–0.35 | Dry polymer μ depends on the filament, print and humidity | Measure the torque at full stroke; if H falls short, check μ, then consider 12 faces |
| Stick-slip (jerky feel at very low speed) | Static μ > sliding μ for dry plastics | The grooves help a little; a trace of grease removes it at the cost of torque (see above) |
| Drift during run-in and polishing | Pads polish over the first hours | Run in for ≈ 30 min at mid preload, then calibrate; repeat the 30-minute repeatability test (Section 2E validation) |
| Wear | 0.1 mm total wear lets the spring extend → −1.4 N (≈ −8 %) at the same servo angle | Recalibrate monthly; reprint the pads when the grooves are half gone |

To make the L or S variant, or to regenerate the files, run `friction_discs_v2.py` (see [Files](#files)). Swapping the range means reprinting 4 F discs, 3 S discs and the plate. The felt layout is no longer modelled (the old carriers are hidden as `OLD_F*_felt_carrier` in the `.sc` and kept in `stl/superseded/`).

## Fit and retention (Rev D.1)

Three things looked wrong in the Rev D model. What each one was, and what changed:

| Symptom | Cause | Rev D.1 |
|---|---|---|
| Spring does not touch the cam follower | The follower pocket was 0.6 mm deep, the plate seat 0.5 mm: 15.1 mm floor to floor for a 15.0 mm spring. The 0.1 mm was deliberate (0 N at the minimum setting) but left the spring loose. | Pocket 0.5 mm: floor to floor = free length, touching at 0 N. The spring stays centred by the two Ø13.6 seats (0.3 mm radial); the shaft limits any drift to 0.9 mm, and at L/D = 1.3 it cannot buckle. Deeper seats are not possible without making the plate or follower thicker: both seat faces are their print-bed faces. |
| Cam ring does not touch the cap | By design. The ring turns (the servo drives it), so it is not fixed to the cap: the spring pushes the follower, the thread pushes the ring, and the ring presses the 0.5 mm PTFE washer against the cap face. Radially the ring is held only by the thread (0.3 mm clearance). | Unchanged. The pinion's tooth force pushes the ring *away* from the pinion, so the clearance shows up as a little extra backlash, never as binding. A centring spigot on the cap was tried and dropped: the follower's thread end leaves only 0.3 mm of the ring bore free above the cap, and the spigot would have tightened the 0.3 mm only to 0.2 mm. |
| D-shaft has no stop | **Axial:** only a +X stop (shaft tip 0.3 mm from the bottom of the P1 blind hole). Toward −X nothing held it: the hub and the F discs slide on the D, so the shaft and magnet sleeve could slide about 1.4 mm until the magnet hit the AS5600 chip. The concept's "thrust shoulder on the shaft" was dropped in v2 and nothing replaced it. **Rotational:** the D-bores were loose: F discs r 4.15 / flat 3.75 → **±13°** of free turn before they grip (the radial slop adds to the flat gap); hub r 4.1 / flat 3.6 → ±3.5°. | **−X stop:** the magnet sleeve gets a flange (r 3.5–13.5 × 0.8 mm, stepping out to r 15.6 × 0.3 mm) and the cap a 0.4 mm thrust land (7 pads, r 12.2–15.6, cut around the AS5600 pocket, latch slots and wire groove so the board still drops in). The shaft end pushes on the sleeve floor, the flange stops on the land: end play 0.3 + 0.3 mm, and the magnet face stays at x −86.0 ± 0.3 (about 1.4 mm from the chip, taking a 1.5 mm SOIC-8 on the magnet side of the board). The stop is a sliding contact only when something pushes the shaft; the arm load is radial. **D-bores:** hub and F discs r 4.05 / flat 3.60 → ±1.7° nominal; a printed hole comes out slightly small, so ream or sand each to a sliding fit and the play drops further. |

Replaced Rev D parts are kept in `step|stl/superseded/*_RevD.*`.

## Simulation and verification plan (paused)

Not started yet. What can be checked by simulation and what needs the bench:

| Question | Tool | Effort | Notes |
|---|---|---|---|
| Does the drum or cup hit the child link anywhere in the θ1 × θ2 range? | Python collision sweep of the STL meshes over a θ1 × θ2 grid (trimesh + python-fcl) | ≈ 1–2 h | Replaces the geometry-only clearance check above |
| How each symptom mode feels: resistance torque vs. speed, interaction with arm weight, whether the arm holds its pose | **MuJoCo** (`pip install mujoco`): hinge joints with `frictionloss` changed at runtime (= the SG90 setting), damping and link masses | ≈ ½ day | Also a dry run for the rig protocol and for building the RP2040 lookup table. MuJoCo reduces meshes to convex hulls for contact, so it **cannot** do collision checks on the cup/ball |
| Printed shaft strength and snap-hook strain | FEA in FreeCAD (FEM workbench + CalculiX; installed) | ≈ ½ day | Optional; hand estimates above give SF ≈ 2.5 for the shaft and ≈ 2.6 % hook strain |
| Range-of-motion animation and presentation renders | Blender (installed) | — | Visual only; its physics engine cannot model the disc pack or the threaded cam |
| Friction stability of the printed pads (μ, drift, stick-slip, wear), thread self-locking, creep and preload loss | **Bench test only** | — | See the Section 2E validation plan; no simulator models these reliably |

Suggested order when resumed: (1) collision sweep, (2) MuJoCo joint model, (3) FEA if needed.

## Files

- `joint_v2_assembly.sc` — SolidCraft design (editable timeline)
- `ASSEMBLY_joint_v2.step` — full assembly including the bought-part placeholders (`BUY_*`)
- `joint_v2_snaps.py` — CadQuery script that builds P1v2/P3v2/P4v2 (snap versions of the v1 halves) and re-cuts the drum snap pockets
- `gears_v2.py` — CadQuery script that puts involute teeth (with backlash) on the pinion and cam ring and checks the mesh
- `friction_discs_v2.py` — CadQuery script for the printed friction pack (Rev D): F discs and the pad relief on the S discs and pressure plate, variants L / S / H: `python friction_discs_v2.py <out> step/pattern_base/S_printed_disc_unpatterned.step step/pattern_base/PP_pressure_plate_unpatterned.step [--no-numbers]`
- `step/pattern_base/` — S disc and pressure plate without pads (input for `friction_discs_v2.py`)
- `view_friction_disc_patterns.png` — the three F disc variants and an S disc
- `retention_v2.py` — CadQuery script for the Rev D.1 fixes (follower pocket, cap thrust land, magnet-sleeve flange, hub D-bore); edits the four STEP files in place: `python retention_v2.py <step dir> <stl dir> <tools out dir>`. The F disc bore is set in `friction_discs_v2.py`. In the `.sc` the same changes are timeline features (`CF_spring_pocket_11-1340` 0.5, `MS_thrust_flange*`, `HubDSk` r 4.05, `Combine8` with `CapThrustLandTool`, `Fv2_pattern_H_D1`).
- `cam_thread_v2.py` — CadQuery script that rebuilds the cam ring's internal thread with printing clearance around the follower (Rev C.3): `python cam_thread_v2.py <CF step> <CR step> <out> [--no-numbers]`. Run it **after** `gears_v2.py`: re-running `gears_v2.py` alone brings back the zero-clearance thread.
- `stl/fit_test_dummies/` — printable size-test copies of the bought parts
- `view_ear_hooks_C1.png` — the ear hooks and cheeks
- `step/` — STEP for every printed part (same names as `stl/`); `step/fit_test_dummies/` — STEP of the bought-part dummies
- `stl/` — print files
