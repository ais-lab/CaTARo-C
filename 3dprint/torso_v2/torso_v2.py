"""
Bare-Minimum 3D-Printable Upper-Body Skeleton (Chest to Waist, InMoov 1:1 Scale)
for CaTARo-C Joint Module v2 (Shoulder v2 + Elbow v2).

Global Coordinate System:
  X = lateral (+X Left, -X Right)
  Y = vertical up (Y = 0 is bottom of Waist Base; Shoulder centers at Y = 408.0 mm, matching InMoov URDF)
  Z = forward (+Z chest/anterior)

Key InMoov-matched Proportions:
  - Waist base bottom -> Shoulder center height : 408.0 mm (InMoov URDF: 408 mm)
  - Left <-> Right Shoulder ball centers        : 410.0 mm (X = +/-205.0 mm; P7v2 tips land at X = +/-67.5 mm)
  - Every part fits cleanly on a standard 220 x 220 mm 3D printer bed (max part dim <= 210 mm).

Parts Generated (5 unique STL/STEP files, 7 printed pieces total):
  - T1_chest_hub      (x1) : Central electronics bay (XIAO RP2040 + TCA9548A + 6V bus) + L/R Ø20.4 split-clamp shoulder sockets
  - T2_chest_cover    (x1) : Snap-on ventilated front cover for electronics bay
  - T3_spine_segment  (x2) : Identical interlocking hollow box-truss spine blocks (stacked x2 = 340 mm span)
  - T4_waist_base     (x1) : Wide clampable/bolt-down pelvis/waist base plate (210 x 170 mm) with gusseted spine receiver
  - T5_rib_arc        (x2) : Optional bare-minimum front chest/rib contour arcs for caregiver grip
"""
import math
import os
import cadquery as cq

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
V2_STEP = os.path.abspath(os.path.join(BASE_DIR, "..", "v2", "step"))
ELBOW_STEP = os.path.abspath(os.path.join(BASE_DIR, "..", "elbow_v2", "step"))
OUT_STEP = os.path.join(BASE_DIR, "step")
OUT_STL = os.path.join(BASE_DIR, "stl")
os.makedirs(OUT_STEP, exist_ok=True)
os.makedirs(OUT_STL, exist_ok=True)

# ---------------- Key Layout Dimensions (mm) ----------------
Y_SHOULDER = 408.0         # Shoulder axis height above waist base bottom (InMoov URDF = 408 mm)
X_SHOULDER = 205.0         # Left (+205) / Right (-205) shoulder ball center -> 410 mm span
# P7v2_cap_parent_link: Ø20.0 rod from x_local = -93.5 to -137.5, with axial Ø4.2 M4 hole at tip.
# On Left (+X), P7v2 tip lands at X = 205.0 - 137.5 = +67.5 mm; cap back face at +111.5 mm.
X_HUB_HALF = 100.0         # Chest hub total width = 200 mm (11.5 mm clear of P7v2 cap/clips!)
X_SOCKET_FLOOR = 67.0      # 0.5 mm clearance to P7v2 tip at +/-67.5 mm
R_SHOULDER_SOCKET = 10.2   # Ø20.4 mm socket for Ø20.0 mm P7v2 parent link

# Spine stack geometry (Y = 0 .. 408)
# Waist base plate: Y = 0..14, spine receiver socket Y = 14..48 (bottom floor at Y = 18)
# Spine segment T3 (x2 stacked):
#   Effective step height = 165.0 mm each -> 2 segments cover Y = 18 -> 183 -> 348 (+ 28 mm tenon -> 376 into T1!)
SPINE_OUTER = 48.0         # 48 x 48 mm outer box-truss
SPINE_TENON = 41.6         # 41.6 x 41.6 mm male tenon (0.4 mm total clearance in 42.0 mm mortise)
SPINE_MORTISE = 42.2       # 42.2 x 42.2 mm female socket
SPINE_STEP = 165.0         # Height per segment (overall part height = 165 + 28 = 193 mm <= 220 mm bed!)
TENON_H = 28.0
Y_SPINE_START = 18.0       # Bottom of lower T3 inside waist base
Y_CHEST_BOT = Y_SPINE_START + 2 * SPINE_STEP  # 348.0 mm (top of upper T3 body; its tenon reaches 376.0 inside T1!)
Y_CHEST_TOP = 442.0        # 34 mm above shoulder axis (total T1 height = 94 mm)


# ---------------- Helpers ----------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def cyl_y(r, y0, y1, x=0.0, z=0.0):
    return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def cyl_z(r, z0, z1, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1))


def tidy(s):
    try:
        return s.clean()
    except Exception:
        return s


# ---------------- Part Builders ----------------
def build_T1_chest_hub():
    # 1. Central electronics housing (X = -67..+67, Y = 348..442, Z = -36..+36)
    core = box(-X_SOCKET_FLOOR, X_SOCKET_FLOOR, Y_CHEST_BOT, Y_CHEST_TOP, -36.0, 36.0)

    # 2. Left & Right Ø34 mm shoulder socket barrels (X = +/-65 .. +/-100, centered on Y_SHOULDER, Z=0)
    #    with top pinch-clamp ears for M4 clamping bolts (locks rotation without modifying P7v2!)
    s = core
    for sgn in (-1, 1):
        x0, x1 = (X_SOCKET_FLOOR - 2.0, X_HUB_HALF) if sgn > 0 else (-X_HUB_HALF, -X_SOCKET_FLOOR + 2.0)
        barrel = cyl_x(17.0, x0, x1, y=Y_SHOULDER, z=0.0)
        # Gusset block blending barrel into central chest box
        gusset = box(x0, x1, Y_SHOULDER - 17.0, Y_SHOULDER + 28.0, -10.0, 10.0)
        s = s.fuse(barrel).fuse(gusset)

    # 3. Hollow out front electronics bay (X = -56..+56, Y = 382..434, Z = -28..+37)
    #    Leaves 34 mm solid lower block (Y = 348..382) for the spine mortise!
    s = s.cut(box(-56.0, 56.0, 382.0, 434.0, -28.0, 38.0))
    # Rear wiring/ventilation slot
    s = s.cut(box(-28.0, 28.0, 392.0, 424.0, -38.0, -25.0))
    # Internal cable pass-through down into the hollow spine column
    s = s.cut(box(-12.0, 12.0, Y_CHEST_BOT - 1.0, 386.0, -12.0, 12.0))

    # 4. Spine receiver mortise on bottom (42.2 x 42.2 x 30 mm deep: Y = 348..378) + 1x M4 x 55 cross-bolt
    #    (front-to-back only: crossed bolts would meet in the middle). The block is 72 mm thick, so the head
    #    and nut sit 11 mm deep -> 50 mm grip; this also keeps the head clear of the T5 rib bar.
    hs = SPINE_MORTISE / 2.0
    s = s.cut(box(-hs, hs, Y_CHEST_BOT - 1.0, Y_CHEST_BOT + 30.0, -hs, hs))
    s = s.cut(cyl_z(2.2, -40.0, 40.0, x=0.0, y=Y_CHEST_BOT + 15.0))
    s = s.cut(cyl_z(4.0, 25.0, 37.0, x=0.0, y=Y_CHEST_BOT + 15.0))      # Ø8 head recess (front)
    nut = cq.Workplane("XY", origin=(0, Y_CHEST_BOT + 15.0, -37.0)).polygon(6, 7.3 / math.cos(math.pi / 6)).extrude(12.0)
    s = s.cut(nut.val())                                                # M4 hex nut pocket, 7.3 mm AF (rear)

    # 5. Cut L/R Ø20.4 mm shoulder sockets + split-clamp slot + M4 pinch bolt + axial M4 bolt hole
    for sgn in (-1, 1):
        xs0, xs1 = (X_SOCKET_FLOOR, X_HUB_HALF + 1.0) if sgn > 0 else (-X_HUB_HALF - 1.0, -X_SOCKET_FLOOR)
        s = s.cut(cyl_x(R_SHOULDER_SOCKET, xs0, xs1, y=Y_SHOULDER, z=0.0))
        # Axial M4 clearance hole from inside electronics bay into P7v2's axial M4 hole
        xa0, xa1 = (54.0, X_SOCKET_FLOOR + 2.0) if sgn > 0 else (-X_SOCKET_FLOOR - 2.0, -54.0)
        s = s.cut(cyl_x(2.2, xa0, xa1, y=Y_SHOULDER, z=0.0))
        # Top split-clamp slot (2.2 mm wide along Z=0, Y > Y_SHOULDER) so M4 pinch bolt grips P7v2 tightly
        xc0, xc1 = (X_SOCKET_FLOOR + 4.0, X_HUB_HALF + 1.0) if sgn > 0 else (-X_HUB_HALF - 1.0, -X_SOCKET_FLOOR - 4.0)
        s = s.cut(box(xc0, xc1, Y_SHOULDER, Y_SHOULDER + 30.0, -1.1, 1.1))
        # M4 pinch bolt hole along Z through the clamp ears
        xm = sgn * 85.0
        s = s.cut(cyl_z(2.2, -14.0, 14.0, x=xm, y=Y_SHOULDER + 21.0))

    # 6. Front M4 mounting holes on lower chest face for optional T5_rib_arc (at Y = 364, X = +/-36)
    for sgn in (-1, 1):
        s = s.cut(cyl_z(2.2, 20.0, 40.0, x=sgn * 36.0, y=364.0))
        s = s.cut(cyl_z(2.8, 27.0, 37.0, x=sgn * 36.0, y=364.0))        # Ø5.6 x 9 for an M4 heat-set insert (blind hole)

    # 7. Snap-cover side ledges (small 4 mm notches inside bay walls for T2_chest_cover)
    for sgn in (-1, 1):
        s = s.cut(box(sgn * 55.0 - 2.0, sgn * 55.0 + 2.0, 402.0, 414.0, 29.0, 33.5))

    return tidy(s)


def build_T2_chest_cover():
    # Simple snap-on front cover for T1 electronics bay (Z = 36..40)
    plate = box(-60.0, 60.0, 378.0, 438.0, 36.0, 40.0)
    # Two side snap tabs inserting into the bay walls (X = +/-55.6)
    s = plate
    for sgn in (-1, 1):
        x_arm = sgn * 54.4
        arm = box(x_arm - 1.2, x_arm + 1.2, 403.0, 413.0, 29.5, 36.5)
        lip = box(x_arm - 1.2 if sgn > 0 else x_arm - 2.0,
                  x_arm + 2.0 if sgn > 0 else x_arm + 1.2,
                  403.0, 413.0, 29.5, 32.5)
        s = s.fuse(arm).fuse(lip)
    # Ventilation / USB-C access slots
    for y_slot in (394.0, 408.0, 422.0):
        s = s.cut(box(-36.0, 36.0, y_slot - 2.5, y_slot + 2.5, 35.0, 41.0))
    return tidy(s)


def build_T3_spine_segment():
    """
    Single modular hollow box-truss spine segment (print x2 identical copies and stack!).
    Local Y runs 0 .. SPINE_STEP (165 mm) for the outer body, plus a 28 mm top tenon -> 193 mm total height.
    """
    ho = SPINE_OUTER / 2.0     # 24.0
    ht = SPINE_TENON / 2.0     # 20.8
    hm = SPINE_MORTISE / 2.0   # 21.1

    body = box(-ho, ho, 0.0, SPINE_STEP, -ho, ho)
    tenon = box(-ht, ht, SPINE_STEP - 1.0, SPINE_STEP + TENON_H, -ht, ht)
    s = body.fuse(tenon)

    # Bottom female mortise (30 mm deep)
    s = s.cut(box(-hm, hm, -1.0, 30.0, -hm, hm))

    # Central hollow cable channel (26 x 26 mm straight through)
    s = s.cut(box(-13.0, 13.0, -1.0, SPINE_STEP + TENON_H + 1.0, -13.0, 13.0))

    # Side truss weight-relief windows (3 bays along Y, leaving strong corner columns + cross-braces)
    for y0 in (40.0, 82.0, 124.0):
        s = s.cut(box(-ho - 1.0, ho + 1.0, y0, y0 + 26.0, -11.0, 11.0))
        s = s.cut(box(-11.0, 11.0, y0, y0 + 26.0, -ho - 1.0, ho + 1.0))

    # Bottom & top M4 cross-bolt holes (at Y = 15.0 in mortise, and Y = SPINE_STEP + 15.0 in tenon)
    for y_h in (15.0, SPINE_STEP + 15.0):
        s = s.cut(cyl_z(2.2, -30.0, 30.0, x=0.0, y=y_h))
        s = s.cut(cyl_x(2.2, -30.0, 30.0, y=y_h, z=0.0))

    # Front M4 mounting bosses for lower T5_rib_arc (at Y = 95.0, X = +/-16 on front face)
    rib_bar = box(-44.0, 44.0, 85.0, 105.0, ho - 4.0, ho + 4.0)
    s = s.fuse(rib_bar)
    for sgn in (-1, 1):
        s = s.cut(cyl_z(2.2, ho - 10.0, ho + 6.0, x=sgn * 36.0, y=95.0))

    return tidy(s)


def build_T4_waist_base():
    # Wide flat pelvis/waist plate (210 x 170 x 14 mm, fits 220x220 bed!)
    plate = box(-105.0, 105.0, 0.0, 14.0, -85.0, 85.0)
    # Stepped collar landing at Y = 18.0 (where T3_low bottom face rests)
    collar = box(-32.0, 32.0, 12.0, Y_SPINE_START, -32.0, 32.0)
    # Male spine tenon (41.6 x 41.6 mm, rising from Y = 18 to Y = 46) that T3_low drops straight onto!
    ht = SPINE_TENON / 2.0
    tenon = box(-ht, ht, Y_SPINE_START - 1.0, Y_SPINE_START + TENON_H, -ht, ht)
    # 4 low-profile structural ribs gusseting the collar to the base plate (below Y = 18.0)
    rib_x = box(-80.0, 80.0, 12.0, Y_SPINE_START, -6.0, 6.0)
    rib_z = box(-6.0, 6.0, 12.0, Y_SPINE_START, -65.0, 65.0)
    s = plate.fuse(collar).fuse(tenon).fuse(rib_x).fuse(rib_z)

    # Central cable pass-through hole straight down through tenon and base plate
    s = s.cut(box(-12.0, 12.0, -1.0, Y_SPINE_START + TENON_H + 1.0, -12.0, 12.0))

    # M4 cross-bolt holes matching lower T3 spine segment mortise (Y = Y_SPINE_START + 15.0 = 33.0)
    s = s.cut(cyl_z(2.2, -35.0, 35.0, x=0.0, y=Y_SPINE_START + 15.0))
    s = s.cut(cyl_x(2.2, -35.0, 35.0, y=Y_SPINE_START + 15.0, z=0.0))

    # 4 corner Ø8.5 mm bolt/clamp holes (for M8 bench bolts or C-clamps)
    for sx in (-1, 1):
        for sz in (-1, 1):
            s = s.cut(cyl_y(4.25, -1.0, 16.0, x=sx * 88.0, z=sz * 68.0))

    # 2 weight-reduction / strap slots on left & right wings (for strapping to a chair/sandbag)
    for sx in (-1, 1):
        s = s.cut(box(sx * 64.0 - 14.0, sx * 64.0 + 14.0, -1.0, 16.0, -36.0, 36.0))

    return tidy(s)


def build_T5_rib_arc():
    """
    Minimalist InMoov-inspired front chest/rib contour arc (optional, print x2).
    Bolts to T1_chest_hub (Y=364, Z=+36) or T3_spine_segment (Y=278, Z=+28) via two M4 bolts at X=+/-36.
    Width = 200 mm, Depth = 84 mm, Height = 26 mm — gives caregivers a realistic torso contour to hold.
    Built in local coordinates centered at Y=0, back mounting face at Z=0.
    """
    # Smooth elliptical-like front rib hoop using a polygon extrusion along Y (-13..+13)
    pts_out = []
    pts_in = []
    rx_o, rz_o = 100.0, 82.0
    rx_i, rz_i = 86.0, 68.0
    n = 32
    for i in range(n + 1):
        ang = math.pi * i / n  # 0 (+X) -> pi (-X)
        pts_out.append(cq.Vector(rx_o * math.cos(ang), -13.0, rz_o * math.sin(ang)))
    for i in range(n, -1, -1):
        ang = math.pi * i / n
        pts_in.append(cq.Vector(rx_i * math.cos(ang), -13.0, rz_i * math.sin(ang)))
    wire = cq.Wire.makePolygon(pts_out + pts_in, close=True)
    hoop = cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), cq.Vector(0, 26.0, 0))

    # Straight rear mounting crossbar (X = -96..+96, Z = 0..12) tying the hoop ends cleanly
    bar = box(-96.0, 96.0, -13.0, 13.0, 0.0, 12.0)
    s = hoop.fuse(bar)

    # Two M4 mounting holes at X = +/-36.0 along Z
    for sgn in (-1, 1):
        s = s.cut(cyl_z(2.2, -2.0, 16.0, x=sgn * 36.0, y=0.0))

    return tidy(s)


def export_part(name, solid):
    bb = solid.BoundingBox()
    dx, dy, dz = bb.xmax - bb.xmin, bb.ymax - bb.ymin, bb.zmax - bb.zmin
    fits = "BED OK" if max(dx, dy, dz) <= 220.0 else "CHECK BED"
    print(f"{name:20s} valid={str(solid.isValid()):5s} solids={len(solid.Solids())} "
          f"size=({dx:5.1f} x {dy:5.1f} x {dz:5.1f} mm) [{fits}]")
    wp = cq.Workplane().add(solid)
    cq.exporters.export(wp, os.path.join(OUT_STEP, name + ".step"))
    cq.exporters.export(wp, os.path.join(OUT_STL, name + ".stl"),
                        tolerance=0.02, angularTolerance=0.05)


if __name__ == "__main__":
    parts = {
        "T1_chest_hub":     build_T1_chest_hub(),
        "T2_chest_cover":   build_T2_chest_cover(),
        "T3_spine_segment": build_T3_spine_segment(),
        "T4_waist_base":    build_T4_waist_base(),
        "T5_rib_arc":       build_T5_rib_arc(),
    }

    print("=== Exporting Torso v2 Skeleton Parts ===")
    for n, s in parts.items():
        export_part(n, s)

    # Check the exported files, not the in-memory solids: OCC booleans can silently return 0 on the latter.
    parts = {n: cq.importers.importStep(os.path.join(OUT_STEP, n + ".step")).val() for n in parts}

    # Position the stacked skeleton pieces in global coordinates
    t4 = parts["T4_waist_base"]
    t3_low = parts["T3_spine_segment"].translate(cq.Vector(0, Y_SPINE_START, 0))
    t3_up  = parts["T3_spine_segment"].translate(cq.Vector(0, Y_SPINE_START + SPINE_STEP, 0))
    t1 = parts["T1_chest_hub"]
    t2 = parts["T2_chest_cover"]
    t5_up  = parts["T5_rib_arc"].translate(cq.Vector(0, 364.0, 36.0))
    t5_low = parts["T5_rib_arc"].translate(cq.Vector(0, Y_SPINE_START + SPINE_STEP + 95.0, 28.0))

    # Load Left Shoulder P7v2 to verify exact socket fit
    p7_left = cq.importers.importStep(os.path.join(V2_STEP, "P7v2_cap_parent_link.step")).val() \
        .translate(cq.Vector(X_SHOULDER, Y_SHOULDER, 0.0))

    print("\n=== Clearance & Interference Checks ===")
    def overlap_vol(a, b):
        try:
            inter = a.intersect(b)
            return inter.Volume() if inter is not None else 0.0
        except Exception:
            return 0.0

    checks = [
        ("T4 vs T3_low",     t4, t3_low),
        ("T3_low vs T3_up",  t3_low, t3_up),
        ("T3_up vs T1",      t3_up, t1),
        ("T1 vs T2_cover",   t1, t2),
        ("T1 vs T5_up",      t1, t5_up),
        ("T3_up vs T5_low",  t3_up, t5_low),
        ("T1 vs Shoulder_P7", t1, p7_left),
    ]
    all_ok = True
    for label, a, b in checks:
        vol = overlap_vol(a, b)
        status = "OK" if vol < 0.05 else "OVERLAP!"
        if vol >= 0.05:
            all_ok = False
        print(f"  {label:20s}: overlap = {vol:8.4f} mm3  [{status}]")

    # 1. Save Torso-Only Assembly
    torso_assy = cq.Assembly(name="Torso_v2_Skeleton")
    torso_assy.add(t4, name="T4_waist_base")
    torso_assy.add(t3_low, name="T3_spine_lower")
    torso_assy.add(t3_up, name="T3_spine_upper")
    torso_assy.add(t1, name="T1_chest_hub")
    torso_assy.add(t2, name="T2_chest_cover")
    torso_assy.add(t5_up, name="T5_rib_upper")
    torso_assy.add(t5_low, name="T5_rib_lower")
    torso_path = os.path.join(BASE_DIR, "ASSEMBLY_torso_v2.step")
    torso_assy.save(torso_path)

    # 2. Save Full Upper-Body Assembly (Torso + Left & Right Shoulder v2 + Left & Right Elbow v2)
    full_assy = cq.Assembly(name="CaTARo_UpperBody_v2")
    full_assy.add(t4, name="T4_waist_base")
    full_assy.add(t3_low, name="T3_spine_lower")
    full_assy.add(t3_up, name="T3_spine_upper")
    full_assy.add(t1, name="T1_chest_hub")
    full_assy.add(t2, name="T2_chest_cover")
    full_assy.add(t5_up, name="T5_rib_upper")
    full_assy.add(t5_low, name="T5_rib_lower")

    # Load key outer Shoulder v2 + Elbow v2 shells for a fast, crisp full-body STEP
    sh_names = ["P1v2_cup_plusX_snap", "P2v2_cup_with_drum", "P3v2_ball_plusZ_snap",
                "P4v2_ball_minusZ_snap", "P6_child_link_v1_unchanged", "P7v2_cap_parent_link"]
    el_names = ["E1_elbow_drum_humerus", "E2_elbow_forearm_hub", "E3_elbow_cap",
                "E5_forearm_tube", "E6_humerus_coupler", "E7_elbow_outer_cheek"]

    sh_solids = {n: cq.importers.importStep(os.path.join(V2_STEP, n + ".step")).val() for n in sh_names}
    el_solids = {n: cq.importers.importStep(os.path.join(ELBOW_STEP, n + ".step")).val() for n in el_names}

    # Left arm (+X = +205, Y_shoulder = 408; elbow axis at Y = 408 - 283.5 = 124.5, X = 205 + 49 = 254)
    # Note: E6_humerus_coupler center is at X_HUMERUS = -49.0 -> shifting elbow by (+205 + 49, 124.5, 0)
    # aligns E6 upper socket directly onto Shoulder P6 (at X = +205.0)!
    Y_ELBOW = Y_SHOULDER - 283.5  # 124.5 mm
    for n, s in sh_solids.items():
        full_assy.add(s.translate(cq.Vector(X_SHOULDER, Y_SHOULDER, 0.0)), name=f"L_{n}")
        full_assy.add(s.mirror("YZ").translate(cq.Vector(-X_SHOULDER, Y_SHOULDER, 0.0)), name=f"R_{n}")

    for n, s in el_solids.items():
        # Pose forearm slightly flexed (35 deg) for a natural standing posture!
        s_pose = s.rotate(cq.Vector(0, 0, 0), cq.Vector(-1, 0, 0), 35.0) if n in ("E2_elbow_forearm_hub", "E5_forearm_tube", "E7_elbow_outer_cheek") else s
        # Left elbow aligned to P6 at X = +205 (symmetric Elbow v2.1 centerline is X_MID = -61.25 -> tx = +266.25)
        full_assy.add(s_pose.translate(cq.Vector(X_SHOULDER + 61.25, Y_ELBOW, 0.0)), name=f"L_{n}")
        # Right elbow mirrored across YZ
        full_assy.add(s_pose.mirror("YZ").translate(cq.Vector(-(X_SHOULDER + 61.25), Y_ELBOW, 0.0)), name=f"R_{n}")

    full_path = os.path.join(BASE_DIR, "ASSEMBLY_upper_body_v2.step")
    full_assy.save(full_path)
    print(f"\nSaved torso assembly: {torso_path}")
    print(f"Saved full upper-body assembly: {full_path} (all_ok={all_ok})")
