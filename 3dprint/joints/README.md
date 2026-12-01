# 2-Axis Passive Joint Module v1 (Universal Type, Shoulder Configuration) — 3D Print Data

- Coordinate system matches the simulator: X = Axis 1, Y = Up, Z = Forward (units: mm)
- Range of motion (ROM): θ1 (flexion/extension) −50° to 180°, θ2 (abduction/adduction) −10° to 60°
- Key dimensions: Inner ball Ø60 mm (wall thickness 2.4 mm), outer cup Ø67.2 mm (wall thickness 2.4 mm), clearance 1.2 mm, axis pins Ø8 mm (holes Ø8.4 mm), bone links Ø16–20 mm

## Parts (All 3D-Printed, 6 Parts Total)

| File | Description | Print Orientation | Supports |
|---|---|---|---|
| P1_cup_plusX | Outer cup +X half (with Axis 1 blind-hole boss) | Mating plane (x = 0) down | Minimal inside dome |
| P2_cup_minusX_with_parent_link | Outer cup −X half + integrated parent link (② + ⑦) | Mating plane down (link pointing straight up) | Minimal inside dome |
| P3_ball_plusZ | Inner ball +Z half (with screw through-holes & counterbores) | Mating plane (z = 0) down | Under inner pole boss |
| P4_ball_minusZ | Inner ball −Z half (with M3 pilot holes) | Mating plane down | Under inner pole boss |
| P5_hub_with_pins | Hub + 4 integrated axis pins (combines ⑤⑥⑨⑩) | Pocket facing up (+Y up) | Under the 4 pins (tree supports recommended) |
| P6_child_link | Child link (inner flange + square neck) | Standing upright with flange down | Minimal under shoulder |

- `ASSEMBLY_joint_v1.step`: Assembled state at zero pose (for verification)
- `joint_v1.py`: Generation script (CadQuery). Edit the parameters at the top (ROM, diameters, clearances) to regenerate.

## Hardware (Purchased Parts)

- M3×20 socket head cap screws ×3 (for fastening the inner ball: insert through P3 counterbores and thread directly into P4 pilot holes)
- M3×12 bolts + M3 nuts ×3 (for fastening the outer cup ears/tabs)

No bearings or metal shafts are used. Rotation relies on plain-bearing (sliding) contact between the pins printed integrally with the hub and the holes in each shell.

## Assembly Order

1. Place P4 with its mating face up, and insert the −Z pin of P5 (hub) into the hole in P4's inner boss.
2. Seat the flange of P6 onto the flat inner pad and pass its square neck through the cutout in P4.
3. Cover with P3, engaging the +Z pin into P3's boss hole. Fasten the three M3×20 screws → inner ball subassembly complete (verify smooth θ2 rotation).
4. Close P1 and P2 from the ±X directions so the hub's X pins pass through the inner ball's slots and seat into the blind holes of the outer cup. Fasten the three ears with the M3×12 bolts and nuts.
5. Move the child link through its travel and verify that it stops cleanly against the rim of the outer cup opening at the ROM limits.

## Verified Checks

- All parts generate cleanly as single valid solids.
- No interference between parts within the range of motion (6 points in θ1 × 5 points in θ2 = 30 poses).
- Outside the range of motion (θ2 = 72°, −25°; θ1 = −70°, 200°), the child link contacts the outer cup and stops cleanly.

## Notes

- Pin-to-hole fit (Ø8.4 mm hole vs. Ø8.0 mm pin) depends on your 3D printer. If too tight, ream the holes with an 8.5 mm drill bit. If too loose, reduce `HOLE_D` in the script and regenerate.
- Because the shoulder has a large range of motion, the remaining shell area of the outer cup is small (P1 has a flared/trumpet shape).
- The upper limit of θ2, set to 70° in the simulator, is reduced to 60° at actual hardware dimensions (Ø16 mm link, Ø8 mm pins).
