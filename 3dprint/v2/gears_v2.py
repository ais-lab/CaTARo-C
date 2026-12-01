"""
Joint v2: printable involute teeth for the preload drive (29T pinion on the SG90, 44T cam ring).

The SolidCraft model drew the teeth as simplified sketch shapes with zero backlash
(centre distance 36.5 = m(29+44)/2 exactly), which binds when printed. This script keeps each
part's body (pinion hub + spline bore; cam ring + internal M36x4 thread) and replaces only the
toothed rim with true involute teeth sized for FDM:

  module 1, pressure angle 20 deg, centre distance unchanged (36.5 mm)
  backlash: each tooth thinned by BL_EACH at the pitch circle -> 2*BL_EACH total circular backlash
  tip radius reduced by TIP_CUT -> tip clearance 0.25 m + TIP_CUT

Same coordinates as the assembly: X = gear axis, cam ring centred on X, pinion at (y 36.5, z 0).
Run:  python gears_v2.py <in.step with PG and CR bodies> <out_dir>
"""
import math, sys, os
import cadquery as cq

M, PA = 1.0, math.radians(20.0)
BL_EACH = 0.15       # tooth thinning per gear at the pitch circle, mm (total backlash 0.3 mm)
TIP_CUT = 0.10       # mm off each tip radius (tip clearance 0.35 mm)
CENTRE_PG = (36.5, 0.0)   # pinion axis (y, z)
X0, X1 = -87.0, -79.0     # toothed face width (both gears), x range


def involute_profile(z, phase_deg, cy=0.0, cz=0.0, n_flank=14):
    """Closed outline (list of (y, z)) of an involute spur gear, tooth centres at phase + k*360/z."""
    rp = M * z / 2
    rb = rp * math.cos(PA)
    ra = rp + M - TIP_CUT
    rf = rp - 1.25 * M
    inv = lambda a: math.tan(a) - a
    s_p = math.pi * M / 2 - BL_EACH                     # tooth thickness at pitch circle
    psi = s_p / (2 * rp)                                # half-tooth angle at pitch circle
    def half_angle(r):                                  # angular half-thickness at radius r
        if r <= rb:
            return psi + inv(PA)                        # radial flank below the base circle
        return psi + inv(PA) - inv(math.acos(rb / r))
    r_start = max(rf, rb)
    radii = [r_start + (ra - r_start) * i / n_flank for i in range(n_flank + 1)]
    pts = []
    pitch = 2 * math.pi / z
    for k in range(z):
        c = math.radians(phase_deg) + k * pitch
        flank = [(r, half_angle(r)) for r in radii]
        if rf < r_start:                                # radial segment from the root circle
            flank = [(rf, half_angle(r_start))] + flank
        left = [(r, c - a) for r, a in flank]           # root -> tip
        right = [(r, c + a) for r, a in reversed(flank)]  # tip -> root
        # tip land (2 extra points)
        a_tip = half_angle(ra)
        tip = [(ra, c - a_tip + f * 2 * a_tip) for f in (1 / 3, 2 / 3)]
        # root land up to the next tooth (2 extra points)
        a_root = half_angle(r_start)
        nxt = c + pitch
        root = [(rf, c + a_root + f * (pitch - 2 * a_root)) for f in (1 / 3, 2 / 3)]
        for r, a in left + tip + right + root:
            pts.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return pts, rf, ra


def gear_solid(z, phase_deg, cy=0.0, cz=0.0):
    pts, rf, ra = involute_profile(z, phase_deg, cy, cz)
    wire = cq.Wire.makePolygon([cq.Vector(X0, y, zz) for y, zz in pts], close=True)
    face = cq.Face.makeFromWires(wire)
    return cq.Workplane().add(cq.Solid.extrudeLinear(face, cq.Vector(X1 - X0, 0, 0))), rf, ra


def cyl_x(r, x0, x1, cy=0.0, cz=0.0):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, cy, cz), cq.Vector(1, 0, 0)))


# Mesh phasing: the line of centres is +Y from the cam ring. Angles are measured in the YZ plane
# from +Y toward +Z. A cam ring tooth points at the pinion (90 deg in atan2(z, y) terms -> 0 deg here),
# so the pinion has a gap facing the ring: tooth centres offset by half a pitch from 180 deg.
CR_PHASE = 0.0
PG_PHASE = 180.0 + 180.0 / 29


def build(in_step, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    sol = [s for v in cq.importers.importStep(in_step).vals() for s in v.Solids()]
    pick = lambda vol: min(sol, key=lambda s: abs(s.Volume() - vol))
    pg_old, cr_old = pick(5096.6), pick(4929.1)

    # Pinion: keep everything inside the root circle (hub, spline bore), add involute teeth.
    pg_teeth, rf, ra = gear_solid(29, PG_PHASE, *CENTRE_PG)
    core = cq.Workplane().add(pg_old).intersect(cyl_x(rf - 0.05, -90, -70, *CENTRE_PG))
    pg = core.union(pg_teeth.cut(cyl_x(2.35, -90, -70, *CENTRE_PG)))   # spline bore stays open
    # Cam ring: keep the threaded body inside r 20.6, add the involute rim (fused over r 20.0..20.6).
    cr_teeth, rf2, ra2 = gear_solid(44, CR_PHASE)
    core2 = cq.Workplane().add(cr_old).intersect(cyl_x(rf2 - 0.15, -90, -70))
    cr = core2.union(cr_teeth.cut(cyl_x(rf2 - 0.75, -90, -70)))
    for name, wp in (("PG_pinion_29T_SG90_involute", pg), ("CR_cam_ring_gear44T_M36nut_involute", cr)):
        s = wp.val()
        print(f"{name}: valid={s.isValid()} solids={len(wp.solids().vals())} vol={s.Volume():.0f}")
        cq.exporters.export(wp, f"{out_dir}/{name}.step")
        cq.exporters.export(wp, f"{out_dir}/{name}.stl", tolerance=0.02, angularTolerance=0.05)
    print(f"pinion root/tip r {rf:.2f}/{ra:.2f}, ring root/tip r {rf2:.2f}/{ra2:.2f}, "
          f"tip clearance {36.5 - ra - rf2:.2f} / {36.5 - ra2 - rf:.2f} mm")
    return pg, cr


def mesh_check(pg, cr, steps=12):
    """Rotate the pair through one ring tooth pitch; any overlap means binding."""
    worst = 0.0
    for i in range(steps + 1):
        a = 360.0 / 44 * i / steps
        crr = cr.rotate((0, 0, 0), (1, 0, 0), a)
        pgr = pg.rotate((0, CENTRE_PG[0], CENTRE_PG[1]), (1, CENTRE_PG[0], CENTRE_PG[1]), -a * 44 / 29)
        try:
            v = crr.intersect(pgr).val().Volume()
        except Exception:
            v = 0.0
        worst = max(worst, v)
        print(f"  ring {a:5.2f} deg: overlap {v:.4f} mm3")
    return worst


if __name__ == "__main__":
    pg, cr = build(sys.argv[1], sys.argv[2])
    print("mesh check, worst overlap", mesh_check(pg, cr))
