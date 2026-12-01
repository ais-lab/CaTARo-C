#!/usr/bin/env python3
"""
Rerun 3D Visualization for 2-Axis Passive Joint Module v1 (STL Meshes + ROM Envelopes).

Run live viewer:
    python3 rerun_rom_viz.py

Save recording (.rrd) without launching GUI:
    python3 rerun_rom_viz.py --save joint_rom.rrd
"""
import argparse
import os
import struct
import numpy as np
import rerun as rr

JOINTS_DIR = os.path.dirname(os.path.abspath(__file__))
R_TIP = 105.0  # RB (30 mm) + L_CHILD (75 mm)

PARTS = [
    ("world/joint/P1_cup_plusX",                  "P1_cup_plusX.stl",                  [130, 145, 165, 150]),
    ("world/joint/P2_cup_minusX_parent",          "P2_cup_minusX_with_parent_link.stl",[165, 178, 194, 150]),
    ("world/joint/axis1/P5_hub_with_pins",        "P5_hub_with_pins.stl",              [230, 120,  20, 255]),
    ("world/joint/axis1/axis2/P3_ball_plusZ",     "P3_ball_plusZ.stl",                 [ 24, 145, 138, 255]),
    ("world/joint/axis1/axis2/P4_ball_minusZ",    "P4_ball_minusZ.stl",                [ 56, 188, 175, 255]),
    ("world/joint/axis1/axis2/P6_child_link",     "P6_child_link.stl",                 [ 18, 115, 118, 255]),
]


def load_binary_stl(path):
    """Load binary STL into (vertices, triangle_indices, vertex_normals)."""
    with open(path, "rb") as f:
        f.read(80)  # header
        n_tris = struct.unpack("<I", f.read(4))[0]
        rec = np.frombuffer(f.read(n_tris * 50), dtype=np.dtype([
            ("n", "<f4", 3),
            ("v", "<f4", (3, 3)),
            ("attr", "<u2"),
        ]))
    verts = rec["v"].reshape(-1, 3)
    norms = np.repeat(rec["n"], 3, axis=0)
    tris = np.arange(len(verts), dtype=np.uint32).reshape(-1, 3)
    return verts, tris, norms


def udir(t1_deg, t2_deg):
    """Same kinematics as joint_v1.py: X=Axis1, Y=Up, Z=Fwd, zero pose=-Y."""
    lon = np.radians(t1_deg)
    lat = np.radians(t2_deg)
    return np.stack([
        np.sin(lat),
        -np.cos(lat) * np.cos(lon),
        np.cos(lat) * np.sin(lon),
    ], axis=-1)


def log_rom_envelope(entity, t1_rng, t2_rng, r, rgba, n_lat=6, n_lon=8):
    """Log latitude/longitude wireframe patch on the R_TIP sphere."""
    strips = []
    t1_dense = np.linspace(t1_rng[0], t1_rng[1], 48)
    t2_dense = np.linspace(t2_rng[0], t2_rng[1], 24)
    for lat in np.linspace(t2_rng[0], t2_rng[1], n_lat):
        strips.append(r * udir(t1_dense, np.full_like(t1_dense, lat)))
    for lon in np.linspace(t1_rng[0], t1_rng[1], n_lon):
        strips.append(r * udir(np.full_like(t2_dense, lon), t2_dense))
    rr.log(entity, rr.LineStrips3D(strips, colors=[rgba] * len(strips), radii=0.6), static=True)


def build_trajectory():
    """Generate smooth (theta1, theta2) ROM sweep trajectory in degrees."""
    pts = []
    # 1. Axis 1 Flexion/Extension: 0 -> -50 -> +180 -> 0
    for a, b, n in [(0, -50, 20), (-50, 180, 55), (180, 0, 35)]:
        for t in np.linspace(a, b, n, endpoint=False):
            pts.append((float(t), 0.0))
    # 2. Axis 2 Abduction/Adduction: 0 -> +60 -> -10 -> 0
    for a, b, n in [(0, 60, 25), (60, -10, 25), (-10, 0, 10)]:
        for t in np.linspace(a, b, n, endpoint=False):
            pts.append((0.0, float(t)))
    # 3. Combined Elderly + Contracture workspace sweep
    for k in np.linspace(0, 2 * np.pi, 70):
        t1 = 55.0 + 75.0 * np.sin(k)
        t2 = 25.0 + 30.0 * np.cos(2 * k)
        pts.append((float(np.clip(t1, -50, 180)), float(np.clip(t2, -10, 60))))
    pts.append((0.0, 0.0))
    return pts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", help="Save .rrd file instead of spawning Rerun viewer")
    args = parser.parse_args()

    rr.init("joint_v1_rom_3d")
    if args.save:
        rr.save(args.save)
    else:
        rr.spawn()

    # Match simulator/CAD coordinates: X = Axis 1, Y = Up, Z = Forward (mm)
    rr.log("world", rr.ViewCoordinates.RIGHT_HAND_Y_UP, static=True)
    rr.log("world/axes", rr.TransformAxes3D(axis_length=45.0), static=True)

    # Load all 6 STL meshes in their assembled zero-pose positions
    for entity, fname, rgba in PARTS:
        verts, tris, norms = load_binary_stl(os.path.join(JOINTS_DIR, fname))
        rr.log(
            entity,
            rr.Mesh3D(
                vertex_positions=verts,
                triangle_indices=tris,
                vertex_normals=norms,
                albedo_factor=rgba,
            ),
            static=True,
        )

    # Log 3D ROM comparison envelopes at child-link tip radius (105 mm)
    log_rom_envelope("world/rom_envelopes/joint_v1_CAD",       (-50, 180), (-10,  60), R_TIP * 1.00, [ 14, 116, 144, 220])
    log_rom_envelope("world/rom_envelopes/healthy_elderly_GH", (-35, 142), (-10,  60), R_TIP * 0.96, [217, 119,   6, 220])
    log_rom_envelope("world/rom_envelopes/elderly_scapula",    (-35, 142), (-10, 132), R_TIP * 1.04, [139,  92, 246, 170])
    log_rom_envelope("world/rom_envelopes/contracture_frozen", (-15,  85), (  0,  30), R_TIP * 0.92, [220,  38,  38, 240])

    # Animate kinematic transforms & log angle time series
    traj = build_trajectory()
    tip_trail = []
    for idx, (t1, t2) in enumerate(traj):
        rr.set_time("frame", sequence=idx)
        rr.log(
            "world/joint/axis1",
            rr.Transform3D(
                rotation=rr.RotationAxisAngle(axis=[1.0, 0.0, 0.0], radians=-np.radians(t1))
            ),
        )
        rr.log(
            "world/joint/axis1/axis2",
            rr.Transform3D(
                rotation=rr.RotationAxisAngle(axis=[0.0, 0.0, 1.0], radians=np.radians(t2))
            ),
        )
        tip = R_TIP * udir(t1, t2)
        tip_trail.append(tip)
        rr.log("world/tip_trail", rr.LineStrips3D([np.array(tip_trail)], colors=[[15, 23, 42, 200]], radii=0.9))
        rr.log("angles/theta1_flex_ext_deg", rr.Scalars(t1))
        rr.log("angles/theta2_abd_add_deg", rr.Scalars(t2))

    if args.save:
        print(f"Saved {len(traj)} frames + 6 STL meshes to {args.save}")
    else:
        print(f"Streamed {len(traj)} frames + 6 STL meshes to Rerun viewer.")


if __name__ == "__main__":
    main()

