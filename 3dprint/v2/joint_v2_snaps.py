"""
Joint v2 — snap-fit versions of the v1 cup and ball halves (hybrid: snap + optional screw).

Regenerates P1 (cup +X), P3 (ball +Z) and P4 (ball -Z) from joint_v1.py and adds:
  * P1: per fastening ear, a radially flexing snap hook over the ear's outer face that clicks
        behind the matching P2 ear, plus 2 rigid cheeks that straddle the P2 ear and lock rotation
        about the shared theta1 axis. The M3 bolt holes are unchanged, so bolts can be added later.
  * P4: two internal cantilever hooks (phi = 117 deg and 295 deg, the only sectors clear of the
        shaft sweep, the fastening columns and the child-link flange).
  * P3: two ledges the P4 hooks catch, plus a 2.2 mm release hole above each hook
        (push a pin in to cam the hook inward). The M3 screw holes are unchanged.

Same coordinates as v1: X = theta1 axis, Y = up, Z = forward, mm.
Run:  python joint_v2_snaps.py <out_dir> [<P2v2 STEP exported from SolidCraft>] [--no-numbers]
      (the optional second argument re-cuts the drum snap pockets, see fix_drum_snap_pockets)
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "joints"))
import cadquery as cq
import joint_v1 as v1            # reuses all v1 parameters and part builders

# Part numbers (Rev C.2): small engraved numbers matching DESIGN_V2_README Section E.1 (17 = P3, 18 = P4).
# P1's number (16) is cut in SolidCraft (timeline group PART_NUMBERS). Pass --no-numbers to leave them off.
NUMBERS = "--no-numbers" not in sys.argv
sys.argv = [a for a in sys.argv if a != "--no-numbers"]
NUM_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
NUM_CAP = 3.5          # capital height, mm (font size ~ cap / 0.73)

OUT = sys.argv[1] if len(sys.argv) > 1 else "out_snaps"
os.makedirs(OUT, exist_ok=True)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def prism_xz(pts, y0, y1):
    """Polygon in the XZ plane, extruded along Y from y0 to y1."""
    face = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(x, y0, z) for x, z in pts], close=True))
    return cq.Workplane().add(cq.Solid.extrudeLinear(face, cq.Vector(0, y1 - y0, 0)))


# ---------------- Cup ear snap hook (P1 -> P2 ear) ----------------
# Local frame = v1 ear frame before rotation: ear at -Y, radial r = -y, ear spans x 0..5 (P1) and
# -5..0 (P2), z -5..5, r 32.4..41. P1 and P2 share the theta1 shaft axis (X), so rotation about X
# is the one free motion the ear fastening must stop on its own.
#
# Rev C.1 layout (Rev C had a side-flexing hook on the +z side of each ear only, so rotating P1
# about X slid all 3 lips off the ears, or pried them off the other way):
#   * 2 rigid CHEEKS per ear straddle the P2 ear sides (0.2 mm gap): they lock rotation about X both ways.
#   * the HOOK runs over the ear's outer face and flexes radially; its lip drops 0.8 mm behind the
#     P2 ear back face (x = -5) and only resists separation along X. Thumb tab lifts it outward.
# Sized for PLA (Rev C.2): root strain 1.5*t*d/L^2 = 1.5*1.2*0.7/9.4^2 = 1.4 % (PLA limit ~1.5 % in-plane
# for repeated snapping). Print P1 with X horizontal so the arms bend within the layers.
EAR_ARM_T = 1.2      # arm thickness (flex direction = radial)
EAR_GAP = 0.4        # arm-to-ear outer-face gap (0.4 so the arm does not fuse to the P1 ear when printed)
EAR_ENG = 0.7        # lip engagement behind the P2 ear
EAR_RO = 41.0        # ear outer radius (32.4 + 8.6)
CHEEK_GAP, CHEEK_T = 0.2, 1.4
ARM_HW = 3.0         # arm half-width (z)


def box_r(x0, x1, r0, r1, z0, z1):
    """box() with the radial band given as r (local y = -r)."""
    return box(x0, x1, -r1, -r0, z0, z1)


def prism_xr(pts, z0, z1):
    """Polygon in (x, r), extruded along z from z0 to z1."""
    face = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(x, -r, z0) for x, r in pts], close=True))
    return cq.Workplane().add(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - z0)))


def ear_hook():
    ra = EAR_RO + EAR_GAP                      # arm inner face r 41.3
    root = box_r(4.0, 5.0, EAR_RO - 0.8, ra + EAR_ARM_T, -ARM_HW, ARM_HW)      # fused to the P1 ear top
    arm = box_r(-6.4, 4.0, ra, ra + EAR_ARM_T, -ARM_HW, ARM_HW)                 # free length ~9.4 mm to the lip
    rl = EAR_RO - EAR_ENG                      # lip bottom r 40.3
    # Lip: flat catch face at x = -5.1 (0.1 mm behind the ear back face), 45 deg lead-in on the
    # leading lower corner; the tip at x = -6.4 sits 0.2 mm above the ear so the ear corner meets the ramp.
    lip = prism_xr([(-6.4, ra), (-5.1, ra), (-5.1, rl), (-5.5, rl), (-6.4, rl + 0.9)], -ARM_HW, ARM_HW)
    tab = box_r(-10.0, -6.4, ra, ra + 3.0, -ARM_HW, ARM_HW)                     # thumb tab, lift outward
    h = root.union(arm).union(lip).union(tab)
    for sgn in (1, -1):                        # rigid anti-rotation cheeks, r 34..40.6
        z_in, z_out = 5.0 + CHEEK_GAP, 5.0 + CHEEK_GAP + CHEEK_T
        over_p2 = box_r(-4.0, 0.5, 34.0, 40.6, z_in, z_out)
        on_p1 = box_r(0.5, 5.0, 34.0, 40.6, 5.0 - 0.3, z_out)    # fused to the P1 ear side
        for c in (over_p2, on_p1):
            h = h.union(c if sgn > 0 else c.mirror("XY"))
    return h


def cup_plus_x_snap(opening):
    c = v1.cup_half(1, opening)
    for lon in v1.EARS:
        c = c.union(ear_hook().rotate((0, 0, 0), (1, 0, 0), -lon))
    return c


# ---------------- Ball internal snaps (P4 hook -> P3 ledge) ----------------
BALL_SNAP_PHI = [117.0, 295.0]   # phi from +X toward -Y (same convention as v1.COLS)


def ball_hook_local():
    """Hook built pointing along +X (phi = 0); rotate to phi afterwards."""
    root = box(19.6, 28.5, -2.0, 2.0, -9.0, -6.0)           # buried in the P4 wall
    arm = box(19.6, 21.2, -2.0, 2.0, -6.0, 7.0)             # free length ~11.6 mm to the lip, t 1.6
    # Lip: flat catch on the ledge top (z = 5.0), 0.8 mm engagement (Rev C.2, PLA: strain
    # 1.5*1.6*0.8/11.6^2 = 1.4 %). The lead-in is one 45 deg ramp from the arm face (r 21.2) to the
    # lip tip (r 22.4), so no flat land meets the ledge edge (r 21.6) on the way in.
    # Print P4 on its side (Z horizontal) so the arms bend within the layers.
    lip = prism_xz([(21.2, 5.1), (22.4, 5.1), (22.4, 5.8), (21.2, 7.0)], -2.0, 2.0)
    return root.union(arm).union(lip)


def ball_ledge_local():
    return box(21.6, 28.8, -2.5, 2.5, 0.0, 5.0)              # fused into the P3 wall


def release_hole_local():
    """Vertical hole through P3 above the lip ramp: push a pin in to cam the hook inward.
    Pin (2.0) footprint r 21.3..23.5 stays outside the arm (r <= 21.2), so it lands only on the ramp;
    the hook clears the ledge (0.8 mm in) when the pin tip reaches z ~6.1, above the ledge top."""
    return v1.cyl(2.2, (22.4, 0, 7.1), (22.4, 0, 40))


def at_phi(shape, phi):
    return shape.rotate((0, 0, 0), (0, 0, 1), -phi)


def pole_number(text, sign):
    """Engraving tool for a number at the ball pole (z = sign*RB): ~0.5 mm deep, readable from outside."""
    pl = cq.Plane(origin=(0, 0, sign * (v1.RB + 0.2)), xDir=(1, 0, 0), normal=(0, 0, sign))
    return (cq.Workplane(pl).text(text, NUM_CAP / 0.73, -0.7, fontPath=NUM_FONT,
                                  halign="center", valign="center", combine=False))


def ball_plus_z_snap():
    b = v1.ball_half(1)
    for ph in BALL_SNAP_PHI:
        b = b.union(at_phi(ball_ledge_local(), ph)).intersect(v1.sphere(v1.RB))
        b = b.cut(at_phi(release_hole_local(), ph))
    if NUMBERS:
        b = b.cut(pole_number("17", 1))
    return b


def ball_minus_z_snap():
    b = v1.ball_half(-1)
    for ph in BALL_SNAP_PHI:
        b = b.union(at_phi(ball_hook_local(), ph)).intersect(v1.sphere(v1.RB))
    if NUMBERS:
        b = b.cut(pole_number("18", -1))
    return b


def fix_drum_snap_pockets(p2_step_in, out_base):
    """Re-cut the 3 cap snap pockets on the drum of the SolidCraft-exported P2v2.

    SolidCraft 0.30 drops a pocket from its exported B-rep (its own volume check shows it
    cut, the exported solid does not). Cutting all three again here is idempotent.
    Pocket: x -79.25..-76.85, 7.2 wide, from r 29.2 outward, at 45/165/285 deg
    (angle measured from +Y toward +Z).
    """
    p2 = cq.importers.importStep(p2_step_in)
    for a in (45, 165, 285):
        tool = box(-79.25, -76.85, -3.6, 3.6, 29.2, 31.4).rotate((0, 0, 0), (1, 0, 0), a - 90)
        p2 = p2.cut(tool)
    report("P2v2_cup_with_drum (pockets fixed)", p2)
    cq.exporters.export(p2, out_base + ".step")
    cq.exporters.export(p2, out_base + ".stl", tolerance=0.05, angularTolerance=0.1)
    return p2


def report(name, wp):
    s = wp.val() if len(wp.vals()) == 1 else cq.Compound.makeCompound(wp.vals())
    print(f"{name}: valid={s.isValid()} vol={s.Volume():.0f} mm3 solids={len(wp.solids().vals())}")
    return s


if __name__ == "__main__":
    if len(sys.argv) > 2:
        fix_drum_snap_pockets(sys.argv[2], f"{OUT}/P2v2_cup_with_drum")
        sys.exit(0)
    op = v1.opening_solid()
    parts = {
        "P1v2_cup_plusX_snap": cup_plus_x_snap(op),
        "P3v2_ball_plusZ_snap": ball_plus_z_snap(),
        "P4v2_ball_minusZ_snap": ball_minus_z_snap(),
    }
    for k, v in parts.items():
        report(k, v)
        cq.exporters.export(v, f"{OUT}/{k}.step")
        cq.exporters.export(v, f"{OUT}/{k}.stl", tolerance=0.05, angularTolerance=0.1)

    # --- Sanity checks (volumes of unwanted overlaps; should all be ~0) ---
    p2 = v1.cup_half(-1, op)
    hub, link = v1.hub(), v1.child_link()
    def ov(a, b):
        try:
            return a.intersect(b).val().Volume()
        except Exception:
            return 0.0
    hooks = [ear_hook().rotate((0, 0, 0), (1, 0, 0), -lon) for lon in v1.EARS]
    for lon, h in zip(v1.EARS, hooks):
        bb = h.val().BoundingBox()
        ang = math.degrees(math.atan2(bb.center.z, bb.center.y))
        print(f"ear hook lon {lon}: centre angle in YZ {ang:.1f} deg | overlap P2 {ov(h, p2):.3f} | "
              f"overlap opening {ov(h, op):.3f} | overlap ball {ov(h, v1.sphere(v1.RB)):.3f}")
    bh = [at_phi(ball_hook_local(), ph) for ph in BALL_SNAP_PHI]
    for ph, h in zip(BALL_SNAP_PHI, bh):
        print(f"ball hook phi {ph}: overlap P3 {ov(h, parts['P3v2_ball_plusZ_snap']):.3f} | "
              f"hub {ov(h, hub):.3f} | child link {ov(h, link):.3f}")
    print("done")
