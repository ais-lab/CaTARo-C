"""
Joint v2: 3D-Printed PETG Slotted Flexure Compression Spring (replaces bought Samini/CWS spring).

Fits directly into the spring cavity between CF_cam_follower_M36 (X = -75.0) and
PP_pressure_plate (X = -61.0), clearing both the Ø8 D-shaft and the R=26.0 drum ID.

Geometry & PETG Mechanics (E ≈ 2100 MPa):
  - Length:      L = 14.0 mm (X = -75.0 .. -61.0)
  - Diameters:   OD = 36.0 mm (R_out = 18.0), ID = 30.0 mm (R_in = 15.0), wall b = 3.0 mm
  - Flexures:    2 active wave-beam rings (thickness t = 1.4 mm = 7 layers @ 0.20 mm),
                 3 posts per slot (120° pitch, 60° staggered between adjacent slots),
                 slot gap = 2.2 mm (max travel 4.4 mm before solid; working stroke 1.32 mm).
  - Effective beam span: L_b ≈ 30.6 mm (mean R = 16.5 mm, post width 4.0 mm).
  - Analytical stiffness: k_total ≈ 14.5 N/mm -> ~19.1 N at 1.32 mm compression.
  - Max bending strain at 1.32 mm stroke: ε_max ≈ 0.59% (well within PETG elastic limit).

Print orientation: flat on either end face (X axis vertical on bed), PETG, 100% infill,
0.20 mm layer height, no supports needed (bridges are short/clean or use light tree support).

Run:  python spring_v2.py <step_dir> <stl_dir>
"""
import math
import os
import sys
import cadquery as cq

X0, X1 = -75.0, -61.0
R_IN, R_OUT = 15.0, 18.0
T_END = 2.3
T_SLOT = 2.2
T_BEAM = 1.4
N_POSTS = 3
POST_W = 4.0


def cyl_x(r, x0, x1):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, 0, 0), cq.Vector(1, 0, 0)))


def slot_cut(x_start, x_end, phase_deg):
    """Cut a full annular slot leaving N_POSTS vertical connecting posts of width POST_W."""
    ring = cyl_x(R_OUT + 1.0, x_start, x_end).cut(cyl_x(R_IN - 1.0, x_start - 0.5, x_end + 0.5))
    post_angle = math.degrees(POST_W / ((R_IN + R_OUT) / 2.0))
    for k in range(N_POSTS):
        ang = phase_deg + k * (360.0 / N_POSTS)
        post = cq.Workplane().add(
            cq.Solid.makeBox(
                (x_end - x_start) + 1.0,
                (R_OUT - R_IN) + 4.0,
                POST_W,
                cq.Vector(x_start - 0.5, R_IN - 2.0, -POST_W / 2.0),
            )
        ).rotate((0, 0, 0), (1, 0, 0), ang)
        ring = ring.cut(post)
    return ring


def build_spring():
    body = cyl_x(R_OUT, X0, X1).cut(cyl_x(R_IN, X0 - 1.0, X1 + 1.0))
    s1 = X0 + T_END
    s2 = s1 + T_SLOT + T_BEAM
    s3 = s2 + T_SLOT + T_BEAM
    assert abs((s3 + T_SLOT + T_END) - X1) < 1e-6, "Axial stackup must equal X1 - X0 = 14.0 mm"

    body = body.cut(slot_cut(s1, s1 + T_SLOT, 0.0))
    body = body.cut(slot_cut(s2, s2 + T_SLOT, 60.0))
    body = body.cut(slot_cut(s3, s3 + T_SLOT, 0.0))
    return body


if __name__ == "__main__":
    step_dir = sys.argv[1] if len(sys.argv) > 1 else "3dprint/v2/step"
    stl_dir = sys.argv[2] if len(sys.argv) > 2 else "3dprint/v2/stl"
    os.makedirs(step_dir, exist_ok=True)
    os.makedirs(stl_dir, exist_ok=True)

    sp = build_spring()
    s = sp.val()
    bb = s.BoundingBox()
    print(f"SP_printed_spring_PETG: valid={s.isValid()} solids={len(sp.solids().vals())} vol={s.Volume():.1f} mm3")
    print(f"  bbox X=[{bb.xmin:.2f},{bb.xmax:.2f}] Y=[{bb.ymin:.2f},{bb.ymax:.2f}] Z=[{bb.zmin:.2f},{bb.zmax:.2f}]")

    cq.exporters.export(sp, os.path.join(step_dir, "SP_printed_spring_PETG.step"))
    cq.exporters.export(sp, os.path.join(stl_dir, "SP_printed_spring_PETG.stl"), tolerance=0.02, angularTolerance=0.05)

    # Quick interference check against PP, CF, P2, PS_Shaft if present
    for label, fn in (
        ("PP", "PP_pressure_plate_pattern_H.step"),
        ("CF", "CF_cam_follower_M36.step"),
        ("P2", "P2v2_cup_with_drum.step"),
        ("Shaft", "PS_printed_Dshaft_8.step"),
    ):
        fp = os.path.join(step_dir, fn)
        if os.path.exists(fp):
            other = cq.importers.importStep(fp).val()
            inter = s.intersect(other)
            print(f"  overlap vs {label}: {inter.Volume():.4f} mm3")
