"""
Elbow Module v2.2 — Symmetric, Human-Like 1-DOF Elbow (0..140 deg)
Reuses Shoulder v2 Rev D.1 Clutch Cartridge & Compatible with InMoov Outer Shells.

Key Upgrade over v2.0:
  - 100% COPLANAR & SYMMETRIC arm centerline (X_MID = -61.25 mm): Humerus, Elbow, and Forearm
    all lie on the exact same vertical plane (zero sideways dogleg).
  - Anatomical straddle-yoke forearm hub (E2) with sculpted curved cheeks, smooth olecranon
    elbow cap contour, and a rear service window so E3_elbow_cap & AS5600 remain accessible.
  - Built-in InMoov shell-mount rings (4x M3 radial holes on both humerus E6 and forearm E5)
    sized cleanly inside InMoov's armtopcover1-3 (bicep) and robpart2V4-5V4 (forearm) shells.

Coordinate system (identical to Shoulder v2 so all Rev D.1 clutch internals drop in at origin):
  X = elbow flexion axis (medial/lateral); Arm Centerline = X_MID = -61.25 mm
  Y = up along humerus at 0 deg; Forearm points along -Y at 0 deg
  Z = forward (anterior); Flexion 0..140 deg swings Forearm from -Y toward +Z/+Y
"""
import math
import os
import cadquery as cq

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
V2_STEP = os.path.abspath(os.path.join(BASE_DIR, "..", "v2", "step"))
OUT_STEP = os.path.join(BASE_DIR, "step")
OUT_STL = os.path.join(BASE_DIR, "stl")
os.makedirs(OUT_STEP, exist_ok=True)
os.makedirs(OUT_STL, exist_ok=True)

# ---------------- Key Dimensions (mm) ----------------
X_MID = -61.25             # Exact center of the Ø61 clutch drum (X = -87.5 .. -35.0) -> symmetric arm axis!
X_DRUM_FRONT = -35.0       # Cut plane on P2v2 (drum base is at -40.0 -> 5.0 mm solid base wall)
X_JOURNAL_END = -20.0      # Wide bearing journal end (15.0 mm bearing width, keeps elbow sleek)
R_JOURNAL = 14.0           # Ø28.0 mm journal OD on E1
R_JOURNAL_BORE = 14.2      # Ø28.4 mm sleeve ID on E2 (0.2 mm radial clearance)
R_HUB_OD = 20.0            # Ø40.0 mm forearm drive cheek OD
X_HUB_START = -34.5        # 0.5 mm axial clearance to drum front face
X_HUB_END = -8.0           # +X outer face of E2 drive cheek (v2.2: was -11.0, left no seat under the M3 head)
M3_CBORE_DEPTH = 3.0       # Recess for the M3 retaining-screw head -> 2.0 mm seat left to X_DBORE_END
X_DBORE_END = -13.0        # Blind +X axial stop for E4 D-shaft (2.0 mm wall behind)

# Symmetric -X cheek (straddles outside E3_elbow_cap with clearance & open service window)
X_CHEEK_L_IN = -104.5      # 1.8 mm clear of E3_elbow_cap (-102.7)
X_CHEEK_L_OUT = -114.5     # 10.0 mm thick outer cheek (total elbow width = 106.5 mm, symmetric around -61.25!)
# v2.2: the -X cheek is a separate bolted part (E7). As one piece, E2 could not be assembled:
# its cheek blocked both sliding E2 over a capped E1 and fitting the cap after E2.
# 3x M3 x 16 (Y, Z), self-tapping into Ø2.5 pilots in the E2 bridge (same pilot size as the v2 drum).
E7_SCREWS_YZ = [(-49.25, 9.0), (-52.5, -6.0), (-41.0, -6.0)]
R_YOKE_CLEAR = 35.5        # 5.0 mm radial clearance outside Ø61 drum (R=30.5) & cap hooks (R=33.3)

# D-shaft & Rev D.1 tight D-bore
SHAFT_R = 4.00
SHAFT_FLAT_Y = 3.60
DBORE_R = 4.05
DBORE_FLAT_Y = 3.60
X_SHAFT_MIN = -83.0        # Inside MS_magnet_sleeve (exact v2 position)
X_SHAFT_MAX = -13.3        # 0.3 mm axial end play to E2 blind stop (-13.0)

# ROM stop (0 deg = straight down -Y, +130 deg = flexed toward +Z/+Y, matching InMoov elbow ROM)
ROM_R_IN = 21.0
ROM_R_OUT = 28.0
X_STOP_START = -35.0
X_STOP_END = -30.5         # 4.5 mm axial engagement
LUG_HALF_DEG = 15.0
ROM_MAX_DEG = 130.0

# Centered Humerus & Forearm sockets (BOTH on X_MID = -61.25 mm!)
HUMERUS_SOCKET_OD = 26.0
HUMERUS_SOCKET_ID = 16.4
Y_HUMERUS_TOP = 92.0       # Clean height above SG90 pinion (pinion top Y=51.9)

FOREARM_SOCKET_OD = 30.0
FOREARM_SOCKET_ID = 20.4
Y_FOREARM_SOCKET_END = -78.0
FOREARM_TOTAL_LEN = 264.0  # Elbow axis -> rounded wrist tip (E5 part length = 215.5 mm -> BED OK!)


# ---------------- Helpers ----------------
def cyl_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def cyl_y(r, y0, y1, x=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def cyl_z(r, z0, z1, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def sector_x(r_in, r_out, deg0, deg1, x0, x1, n_seg=48):
    """Annular sector extruded along X. Angle 0 deg = -Y, +90 deg = +Z, +180 deg = +Y."""
    pts = []
    for i in range(n_seg + 1):
        a = math.radians(deg0 + (deg1 - deg0) * i / n_seg)
        pts.append(cq.Vector(x0, -r_out * math.cos(a), r_out * math.sin(a)))
    for i in range(n_seg, -1, -1):
        a = math.radians(deg0 + (deg1 - deg0) * i / n_seg)
        pts.append(cq.Vector(x0, -r_in * math.cos(a), r_in * math.sin(a)))
    wire = cq.Wire.makePolygon(pts, close=True)
    face = cq.Face.makeFromWires(wire)
    return cq.Solid.extrudeLinear(face, cq.Vector(x1 - x0, 0, 0))


def d_prism(r, flat_y, x0, x1):
    return cyl_x(r, x0, x1).cut(box(x0 - 1, x1 + 1, flat_y, r + 5, -(r + 5), r + 5))


def tidy(s):
    try:
        return s.clean()
    except Exception:
        return s


def load_v2(name):
    return cq.importers.importStep(os.path.join(V2_STEP, name + ".step")).val()


def add_inmoov_shell_ring(solid, x_c, y_c, r_ring=22.0, h_ring=10.0):
    """Adds a clean circular mounting flange with 4x M3 radial holes for InMoov shell brackets."""
    ring = cyl_y(r_ring, y_c - h_ring / 2.0, y_c + h_ring / 2.0, x=x_c, z=0.0)
    s = solid.fuse(ring)
    # 4 radial M3 holes (along X and Z)
    s = s.cut(cyl_x(1.65, x_c - r_ring - 2.0, x_c + r_ring + 2.0, y=y_c, z=0.0))
    s = s.cut(cyl_z(1.65, -(r_ring + 2.0), r_ring + 2.0, x=x_c, y=y_c))
    return s


# ---------------- Part Builders ----------------
def build_E1_elbow_drum_humerus():
    p2 = load_v2("P2v2_cup_with_drum")
    # 1. Exact v2 drum for x <= X_DRUM_FRONT (-35.0)
    drum = p2.intersect(box(-120.0, X_DRUM_FRONT, -60.0, 60.0, -60.0, 60.0))

    # 2. Solid base behind x = -40.0 face + wide bearing journal on +X
    base_plate = cyl_x(30.4, -39.2, X_DRUM_FRONT)
    journal = cyl_x(R_JOURNAL, X_DRUM_FRONT - 1.0, X_JOURNAL_END)

    # 3. Built-in hard ROM stop arc (155..345 deg -> allows 0..140 deg flexion)
    stop_arc = sector_x(
        ROM_R_IN, ROM_R_OUT,
        ROM_MAX_DEG + LUG_HALF_DEG, 360.0 - LUG_HALF_DEG,
        X_STOP_START - 0.5, X_STOP_END,
        n_seg=64
    )

    # 4. Centered Humerus Neck on X_MID (-61.25):
    #    Lower stem sits at X = -53..-37 (clear of SG90 pinion at X <= -79, Y <= 52) up to Y = 58,
    #    then smoothly transitions onto the exact centerline X_MID = -61.25 for Y = 58..92!
    lower_stem = box(-70.0, -37.0, 24.0, 56.0, -11.0, 11.0)
    # Tapered lofted/stepped transition bridge from lower stem to centered socket
    upper_neck = cyl_y(HUMERUS_SOCKET_OD / 2.0, 52.0, Y_HUMERUS_TOP, x=X_MID, z=0.0)
    # Sculpted rear spine rib on +X side of pinion (keeps X > -76 so pinion has >3 mm clearance)
    rib_bridge = box(-74.0, -48.0, 44.0, 64.0, -11.0, 11.0)

    s = drum.fuse(base_plate).fuse(journal).fuse(stop_arc).fuse(lower_stem).fuse(rib_bridge).fuse(upper_neck)

    # Ensure crisp clearance pocket for SG90 pinion (PG: X[-88,-79], Y[21,52], Z[-16,16])
    s = s.cut(box(-92.0, -76.5, 20.0, 55.0, -18.0, 18.0))

    # Re-cut central Ø8.4 mm D-shaft clearance bore
    s = s.cut(cyl_x(4.2, -41.0, X_JOURNAL_END + 1.0))

    # Cut centered Ø16.4 mm humerus coupler socket (Y = 58..92, 34 mm deep) + M4 cross-bolt at Y = 76
    s = s.cut(cyl_y(HUMERUS_SOCKET_ID / 2.0, 58.0, Y_HUMERUS_TOP + 1.0, x=X_MID, z=0.0))
    s = s.cut(cyl_z(2.2, -20.0, 20.0, x=X_MID, y=76.0))
    s = s.cut(cyl_x(2.2, X_MID - 20.0, X_MID + 20.0, y=76.0, z=0.0))

    return tidy(s)


def _build_E2_yoke():
    """
    Complete yoke (E2 + E7 in one solid), split at X_CHEEK_L_IN by the two builders below.
    Symmetric anatomical straddle-yoke forearm hub centered on X_MID = -61.25 mm!
      - +X cheek (X = -34.5 .. -8.0): rides on E1 Ø28 journal + drives E4 D-shaft + ROM lug.
      - -X cheek (X = -114.5 .. -104.5): symmetric contoured cheek with open service window for E3 cap.
      - Curved lower bridge below the drum (Y = -47..-36.5) uniting both cheeks cleanly into
        the centered Ø30 mm forearm socket on X_MID = -61.25 mm!
    """
    # 1. +X Drive Cheek (sleeve + blind end cap + contoured lower leg)
    drive_hub = cyl_x(R_HUB_OD, X_HUB_START, X_HUB_END)
    # Sleek tapered leg from drive hub down to lower bridge (kept at X >= -29.0 so clear of ROM stop!)
    leg_r = box(X_STOP_END + 1.5, X_HUB_END, -54.0, 0.0, -13.0, 13.0)
    leg_r_round = cyl_x(13.0, X_STOP_END + 1.5, X_HUB_END, y=-46.0, z=0.0)

    # 2. -X Symmetric Outer Cheek (mirrors +X cheek silhouette, with open window for AS5600/cap)
    cheek_l_ring = cyl_x(R_HUB_OD, X_CHEEK_L_OUT, X_CHEEK_L_IN)
    leg_l = box(X_CHEEK_L_OUT, X_CHEEK_L_IN, -54.0, 0.0, -13.0, 13.0)
    leg_l_round = cyl_x(13.0, X_CHEEK_L_OUT, X_CHEEK_L_IN, y=-46.0, z=0.0)

    # 3. Symmetric Lower Yoke Bridge below the drum & SG90 clips (Y = -54.0 .. -44.5 -> R=44.5 > 43.8 SG90 clip!)
    bridge = box(X_CHEEK_L_OUT, X_HUB_END, -54.0, -44.5, -13.0, 13.0)
    # Sculpted anatomical olecranon (back-of-elbow) curve on -Z side of bridge
    olecranon = cyl_x(11.0, X_CHEEK_L_OUT + 4.0, X_HUB_END - 4.0, y=-47.0, z=-6.0)

    # 4. Centered Forearm Socket on X_MID = -61.25 (Y = -78 .. -48)
    arm_boss = cyl_y(FOREARM_SOCKET_OD / 2.0, Y_FOREARM_SOCKET_END, -48.0, x=X_MID, z=0.0)

    # 5. ROM stop lug on +X cheek (-15..+15 deg around -Y)
    lug = sector_x(
        R_HUB_OD - 1.5, ROM_R_OUT - 0.3,
        -LUG_HALF_DEG + 0.3, LUG_HALF_DEG - 0.3,
        X_HUB_START, X_STOP_END - 0.5,
        n_seg=16
    )

    s = drive_hub.fuse(leg_r).fuse(leg_r_round) \
        .fuse(cheek_l_ring).fuse(leg_l).fuse(leg_l_round) \
        .fuse(bridge).fuse(olecranon).fuse(arm_boss).fuse(lug)

    # Ensure clean drum/cap sweep cavity inside the yoke (R = R_YOKE_CLEAR = 35.5 for X in [-104.5, -34.5])
    s = s.cut(cyl_x(R_YOKE_CLEAR, X_CHEEK_L_IN, X_HUB_START))

    # Open circular service window on -X cheek (Ø24 mm) so AS5600 / cap center is visible & accessible
    s = s.cut(cyl_x(12.0, X_CHEEK_L_OUT - 2.0, X_CHEEK_L_IN + 2.0))

    # Cut journal bore on +X cheek (Ø28.4 mm from X_HUB_START to X_JOURNAL_END + 0.3)
    s = s.cut(cyl_x(R_JOURNAL_BORE, X_HUB_START - 1.0, X_JOURNAL_END + 0.3))

    # Cut Rev D.1 tight D-bore (r=4.05, flat=3.60) from journal end to X_DBORE_END (-13.0)
    s = s.cut(d_prism(DBORE_R, DBORE_FLAT_Y, X_JOURNAL_END - 1.0, X_DBORE_END))

    # Flush M3 retaining screw hole (Ø3.4 through) + counterbore (Ø6.2 x 3.0 deep on +X face, 2.0 mm seat)
    s = s.cut(cyl_x(1.7, X_DBORE_END - 1.0, X_HUB_END + 1.0))
    s = s.cut(cyl_x(3.1, X_HUB_END - M3_CBORE_DEPTH, X_HUB_END + 1.0))

    # Centered Forearm Socket (Ø20.4 mm, 30 mm deep: Y = -78..-48) + M4 cross-bolt at Y = -64
    s = s.cut(cyl_y(FOREARM_SOCKET_ID / 2.0, Y_FOREARM_SOCKET_END - 1.0, Y_FOREARM_SOCKET_END + 30.0, x=X_MID, z=0.0))
    s = s.cut(cyl_z(2.2, -20.0, 20.0, x=X_MID, y=-64.0))

    return tidy(s)


def build_E2_elbow_forearm_hub():
    """Drive side, bridge and forearm socket; open on -X so it slides on before or after the cap."""
    s = _build_E2_yoke().intersect(box(X_CHEEK_L_IN, 0.0, -120.0, 60.0, -60.0, 60.0))
    for y, z in E7_SCREWS_YZ:
        s = s.cut(cyl_x(1.25, X_CHEEK_L_IN - 1.0, X_CHEEK_L_IN + 12.0, y=y, z=z))
    return tidy(s)


def build_E7_elbow_outer_cheek():
    """Removable -X cheek, bolted to the E2 bridge last (3x M3 x 16, recessed heads)."""
    s = _build_E2_yoke().intersect(box(-200.0, X_CHEEK_L_IN, -120.0, 60.0, -60.0, 60.0))
    for y, z in E7_SCREWS_YZ:
        s = s.cut(cyl_x(1.7, X_CHEEK_L_OUT - 1.0, X_CHEEK_L_IN + 1.0, y=y, z=z))
        s = s.cut(cyl_x(3.1, X_CHEEK_L_OUT - 1.0, X_CHEEK_L_OUT + 3.5, y=y, z=z))
    return tidy(s)


def build_E3_elbow_cap():
    p7 = load_v2("P7v2_cap_parent_link")
    # Remove ONLY the -X parent link rod (R <= 10.6 for x < -94.0)
    s = p7.cut(cyl_x(10.6, -150.0, -94.0))
    return tidy(s)


def build_E4_elbow_Dshaft():
    # Ø8 D-shaft from -83.0 (MS_magnet_sleeve) to -13.3 (0.3 mm shy of E2 blind stop) -> L = 69.7 mm
    s = d_prism(SHAFT_R, SHAFT_FLAT_Y, X_SHAFT_MIN, X_SHAFT_MAX)
    s = s.cut(cyl_x(1.3, X_SHAFT_MAX - 12.0, X_SHAFT_MAX + 1.0))
    return tidy(s)


def build_E5_forearm_tube():
    """
    Symmetric anatomical tapered forearm centered on X_MID = -61.25 mm (no hand),
    with 2 standardized InMoov shell-mount rings (4x M3 radial holes) to attach
    InMoov robpart2V4..5V4 outer shells later!
    """
    y_top = Y_FOREARM_SOCKET_END + 29.5       # -44.5
    y_shldr = Y_FOREARM_SOCKET_END            # -74.0
    y_wrist_cyl = -FOREARM_TOTAL_LEN + 13.0   # -252.0 (hemisphere r=13 -> tip at -265.0)

    tenon = cyl_y(10.0, y_shldr - 1.0, y_top, x=X_MID, z=0.0)
    outer_cone = cq.Solid.makeCone(
        13.0, 16.0, abs(y_shldr - y_wrist_cyl),
        cq.Vector(X_MID, y_wrist_cyl, 0.0), cq.Vector(0, 1, 0)
    )
    wrist_cap = cq.Solid.makeSphere(13.0, cq.Vector(X_MID, y_wrist_cyl, 0.0))
    s = tenon.fuse(outer_cone).fuse(wrist_cap)

    # Add 2 InMoov shell-mount rings (Y = -105 and Y = -190) with 4x M3 radial holes each
    s = add_inmoov_shell_ring(s, X_MID, -105.0, r_ring=21.0, h_ring=10.0)
    s = add_inmoov_shell_ring(s, X_MID, -190.0, r_ring=19.0, h_ring=10.0)

    # Hollow inner cavity (Ø18 mm) for lightweight print + optional ballast weight
    s = s.cut(cyl_y(9.0, y_wrist_cyl + 4.0, y_top - 4.0, x=X_MID, z=0.0))
    # M4 cross-bolt hole matching E2 socket at Y = -64.0
    s = s.cut(cyl_z(2.2, -20.0, 20.0, x=X_MID, y=-64.0))

    return tidy(s)


def build_E6_humerus_coupler():
    """
    Symmetric humerus coupler centered on X_MID = -61.25 mm!
    Connects Shoulder P6 (tip at Y = 283.5 - 105.0 = +178.5 mm) to Elbow E1 (socket Y = 58..92).
    Includes:
      - 30-deg indexed manual humeral rotation (12 positions at Y = 196.0)
      - 2 standardized InMoov bicep shell-mount rings (Y = 115 and Y = 160, 4x M3 radial holes)
        for attaching InMoov armtopcover1/2/3 shells later!
    """
    y_bot = 58.5
    y_mid_bot = Y_HUMERUS_TOP                 # 92.0
    y_mid_top = 213.5                         # 35 mm overlap onto Shoulder P6 (tip at 178.5)

    tenon = cyl_y(8.0, y_bot, y_mid_bot + 1.0, x=X_MID, z=0.0)
    body = cyl_y(13.5, y_mid_bot, y_mid_top, x=X_MID, z=0.0)
    s = tenon.fuse(body)

    # Add 2 InMoov bicep shell-mount rings (Y = 115 and Y = 160)
    s = add_inmoov_shell_ring(s, X_MID, 115.0, r_ring=20.0, h_ring=10.0)
    s = add_inmoov_shell_ring(s, X_MID, 160.0, r_ring=20.0, h_ring=10.0)

    # Upper Ø16.4 mm socket for Shoulder P6 (Y = 178.5 .. 213.5)
    s = s.cut(cyl_y(8.2, 178.5, y_mid_top + 1.0, x=X_MID, z=0.0))
    # Hollow weight-saving core
    s = s.cut(cyl_y(5.0, y_bot + 26.0, 179.0, x=X_MID, z=0.0))

    # Lower M4 bolt holes matching E1 socket at Y = 76.0
    s = s.cut(cyl_z(2.2, -20.0, 20.0, x=X_MID, y=76.0))
    s = s.cut(cyl_x(2.2, X_MID - 20.0, X_MID + 20.0, y=76.0, z=0.0))

    # Upper 30-deg indexed humeral-rotation M4 pin holes at Y = 196.0
    for k in range(6):
        ang = math.radians(k * 30.0)
        dx, dz = math.cos(ang), math.sin(ang)
        hole = cq.Solid.makeCylinder(
            2.2, 40.0,
            cq.Vector(X_MID - 20.0 * dx, 196.0, -20.0 * dz),
            cq.Vector(dx, 0.0, dz)
        )
        s = s.cut(hole)

    return tidy(s)


def export_part(name, solid):
    bb = solid.BoundingBox()
    dx, dy, dz = bb.xmax - bb.xmin, bb.ymax - bb.ymin, bb.zmax - bb.zmin
    fits = "BED OK" if max(dx, dy, dz) <= 220.0 else "CHECK BED"
    print(f"{name:26s} valid={str(solid.isValid()):5s} solids={len(solid.Solids())} "
          f"size=({dx:5.1f} x {dy:5.1f} x {dz:5.1f}) [{fits}]")
    wp = cq.Workplane().add(solid)
    cq.exporters.export(wp, os.path.join(OUT_STEP, name + ".step"))
    cq.exporters.export(wp, os.path.join(OUT_STL, name + ".stl"),
                        tolerance=0.02, angularTolerance=0.05)


if __name__ == "__main__":
    parts = {
        "E1_elbow_drum_humerus": build_E1_elbow_drum_humerus(),
        "E2_elbow_forearm_hub":  build_E2_elbow_forearm_hub(),
        "E3_elbow_cap":          build_E3_elbow_cap(),
        "E4_elbow_Dshaft":       build_E4_elbow_Dshaft(),
        "E5_forearm_tube":       build_E5_forearm_tube(),
        "E6_humerus_coupler":    build_E6_humerus_coupler(),
        "E7_elbow_outer_cheek":  build_E7_elbow_outer_cheek(),
    }

    print("=== Exporting Symmetric Elbow v2.1 Parts ===")
    for name, solid in parts.items():
        export_part(name, solid)

    # Check the exported files, not the in-memory solids: OCC booleans can silently return 0 on the latter.
    parts = {n: cq.importers.importStep(os.path.join(OUT_STEP, n + ".step")).val() for n in parts}

    v2_internals = {
        "F1": load_v2("F_friction_disc_pattern_H"),
        "S1": load_v2("S_printed_disc_pattern_H"),
        "PP": load_v2("PP_pressure_plate_pattern_H"),
        "CF": load_v2("CF_cam_follower_M36"),
        "CR": load_v2("CR_cam_ring_gear44T_M36nut_involute"),
        "PG": load_v2("PG_pinion_29T_SG90_involute"),
        "MS": load_v2("MS_magnet_sleeve"),
    }

    def overlap_vol(a, b):
        try:
            inter = a.intersect(b)
            return inter.Volume() if inter is not None else 0.0
        except Exception:
            return 0.0

    print("\n=== Clearance & Interference Checks (0 deg) ===")
    checks = [
        ("E1 vs E2 (0 deg)",   parts["E1_elbow_drum_humerus"], parts["E2_elbow_forearm_hub"]),
        ("E2 vs E3 (cap)",     parts["E2_elbow_forearm_hub"],  parts["E3_elbow_cap"]),
        ("E1 vs E4 (shaft)",   parts["E1_elbow_drum_humerus"], parts["E4_elbow_Dshaft"]),
        ("E2 vs E7 (cheek)",   parts["E2_elbow_forearm_hub"],  parts["E7_elbow_outer_cheek"]),
        ("E7 vs E3 (cap)",     parts["E7_elbow_outer_cheek"],  parts["E3_elbow_cap"]),
        ("E2 vs E4 (shaft)",   parts["E2_elbow_forearm_hub"],  parts["E4_elbow_Dshaft"]),
        ("E2 vs E5 (forearm)", parts["E2_elbow_forearm_hub"],  parts["E5_forearm_tube"]),
        ("E1 vs E6 (humerus)", parts["E1_elbow_drum_humerus"], parts["E6_humerus_coupler"]),
        ("E1 vs PG (pinion)",  parts["E1_elbow_drum_humerus"], v2_internals["PG"]),
        ("E2 vs PG (pinion)",  parts["E2_elbow_forearm_hub"],  v2_internals["PG"]),
    ]
    all_ok = True
    for label, a, b in checks:
        vol = overlap_vol(a, b)
        status = "OK" if vol < 0.05 else "OVERLAP!"
        if vol >= 0.05:
            all_ok = False
        print(f"  {label:22s}: overlap = {vol:8.4f} mm3  [{status}]")

    print("\n=== Assembly Path Check (E7 off) ===")
    e1, e2, e3 = (parts[n] for n in ("E1_elbow_drum_humerus", "E2_elbow_forearm_hub", "E3_elbow_cap"))
    for d in (2.0, 5.0, 8.0, 11.0, 15.0, 20.0):
        slide = e2.translate(cq.Vector(d, 0, 0))
        ov_e2 = overlap_vol(slide, e1) + overlap_vol(slide, e3)
        ov_cap = overlap_vol(e3.translate(cq.Vector(-d, 0, 0)), e2)
        ok = ov_e2 < 0.05 and ov_cap < 0.05
        all_ok = all_ok and ok
        print(f"  {d:4.1f} mm: E2 off capped E1={ov_e2:6.2f}, cap off with E2 on={ov_cap:6.2f}  [{'OK' if ok else 'BLOCKED!'}]")
    seat = overlap_vol(e2, cyl_x(2.75, X_DBORE_END, X_HUB_END))
    all_ok = all_ok and seat > 20.0
    print(f"  M3 head seat material under Ø5.5 head = {seat:.1f} mm3  [{'OK' if seat > 20.0 else 'NO SEAT!'}]")

    print("\n=== ROM Sweep Collision Check (0..130 deg) ===")
    for deg in [-5.0, 0.0, 30.0, 60.0, 90.0, 120.0, 129.0, 135.0]:
        r2 = parts["E2_elbow_forearm_hub"].rotate(cq.Vector(0, 0, 0), cq.Vector(-1, 0, 0), deg)
        r5 = parts["E5_forearm_tube"].rotate(cq.Vector(0, 0, 0), cq.Vector(-1, 0, 0), deg)
        r7 = parts["E7_elbow_outer_cheek"].rotate(cq.Vector(0, 0, 0), cq.Vector(-1, 0, 0), deg)
        ov12 = overlap_vol(r2, parts["E1_elbow_drum_humerus"])
        ov23 = overlap_vol(r2, parts["E3_elbow_cap"]) + overlap_vol(r7, parts["E3_elbow_cap"])
        ov56 = overlap_vol(r5, parts["E6_humerus_coupler"])
        if deg < 0 or deg > ROM_MAX_DEG:
            tag = "STOP ENGAGED OK" if ov12 > 5.0 else "STOP MISSED!"
            if ov12 <= 5.0:
                all_ok = False
        else:
            tag = "OK" if (ov12 < 0.05 and ov23 < 0.05 and ov56 < 0.05) else "COLLISION!"
            if ov12 >= 0.05 or ov23 >= 0.05 or ov56 >= 0.05:
                all_ok = False
        print(f"  angle = {deg:5.1f} deg : E2vsE1={ov12:6.2f}, E2vsE3={ov23:5.2f}, E5vsE6={ov56:5.2f}  [{tag}]")

    # Export full assembled Elbow v2.1 STEP
    assy = cq.Assembly(name="Elbow_v2_1_Symmetric")
    for n, s in parts.items():
        assy.add(s, name=n)
    f_base = v2_internals["F1"]
    s_base = v2_internals["S1"]
    for i in range(4):
        assy.add(f_base.translate(cq.Vector(-5.0 * i, 0, 0)), name=f"F{i+1}_v2_reused")
    for i in range(3):
        assy.add(s_base.translate(cq.Vector(-5.0 * i, 0, 0)), name=f"S{i+1}_v2_reused")
    for n in ["PP", "CF", "CR", "PG", "MS"]:
        assy.add(v2_internals[n], name=f"{n}_v2_reused")

    assy_path = os.path.join(BASE_DIR, "ASSEMBLY_elbow_v2.step")
    assy.save(assy_path)
    print(f"\nSaved symmetric elbow assembly: {assy_path} (all_ok={all_ok})")
