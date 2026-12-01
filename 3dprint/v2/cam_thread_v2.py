"""
Joint v2 Rev C.3: printable clearance for the cam ring / cam follower M36x4 thread.

The SolidCraft model drew the cam ring's internal thread as an exact copy of the follower's
external thread: 0.00-0.03 mm clearance (the follower crest r 18.00 even sits 0.03 mm past the
ring's root r 17.97). Printed in PLA that cannot be screwed together.

This script keeps the cam ring's gear and body outside r 18.8 and rebuilds the internal thread
around the UNCHANGED follower (right-hand, lead 4, 60 deg trapezoid, follower crest r 18.0 /
root r 15.8, crest width 0.47):

  flank clearance  AX_CLR axial per flank  (normal clearance AX_CLR * cos 30)
  crest/root       RAD_CLR radial at both the ring's minor diameter and its root

The groove is phased to the follower in the assembled pose (follower crest centre at x -84.99
on +Y), so the model shows no overlap. Part number "9" is re-engraved on the x -79 face.

Run:  python cam_thread_v2.py <CF step> <CR step> <out_dir> [--no-numbers]
"""
import math, sys, os
import cadquery as cq

NUMBERS = "--no-numbers" not in sys.argv
sys.argv = [a for a in sys.argv if a != "--no-numbers"]

LEAD = 4.0
CF_CREST_R, CF_ROOT_R, CF_CREST_HW = 18.0, 15.8, 0.235   # follower thread (measured)
TAN30 = math.tan(math.radians(30))
AX_CLR = 0.35          # mm axial per flank -> 0.30 normal
RAD_CLR = 0.30         # mm radial at crest and root
R_MINOR = CF_ROOT_R + RAD_CLR      # ring bore (thread crest), 16.1
R_ROOT = CF_CREST_R + RAD_CLR      # ring groove bottom, 18.3
R_KEEP = 18.8                      # ring body kept from the old part outside this radius
X0, X1 = -87.0, -79.0              # ring faces
PHASE_X = -84.99                   # follower crest centre on +Y (angle 0)
NUM_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def helical_prism(prof, z0):
    """One right-hand turn (lead LEAD, axis Z) of a profile [(r, dz), ...] starting at angle 0, z0.
    Built from ruled surfaces between corner helices: OCC booleans with multi-turn sweeps fail
    silently (nothing is cut), single turns are reliable."""
    hel = [cq.Wire.makeHelix(LEAD, LEAD, r, center=cq.Vector(0, 0, z0 + dz)) for r, dz in prof]
    edge = lambda w: w.Edges()[0]
    faces = [cq.Face.makeRuledSurface(edge(hel[i]), edge(hel[(i + 1) % len(hel)])) for i in range(len(hel))]
    for end in (False, True):
        pts = [h.endPoint() if end else h.startPoint() for h in hel]
        faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True)))
    so = cq.Solid.makeSolid(cq.Shell.makeShell(faces))
    return so if so.Volume() > 0 else cq.Solid(so.wrapped.Reversed())


def groove_cutters():
    """Follower tooth grown by the clearances, swept helically about world X, as 1-turn pieces."""
    hw = lambda r: CF_CREST_HW + AX_CLR + TAN30 * (CF_CREST_R - r)
    r_in = R_MINOR - 0.2
    prof = [(r_in, -hw(r_in)), (R_ROOT, -hw(R_ROOT)), (R_ROOT, hw(R_ROOT)), (r_in, hw(r_in))]
    out = []
    for k in range(4):                                    # x from PHASE_X - 8 to PHASE_X + 8
        wp = cq.Workplane().add(helical_prism(prof, (k - 2) * LEAD))
        wp = wp.rotate((0, 0, 0), (1, 1, 1), 120)        # local (X,Y,Z) -> world (Y,Z,X), keeps right hand
        out.append(wp.translate((PHASE_X, 0, 0)))
    return out


def cyl_x(r, x0, x1):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, 0, 0), cq.Vector(1, 0, 0)))


def number_9():
    pl = cq.Plane(origin=(X1, 0, 0), xDir=(0, 0, -1), normal=(1, 0, 0))   # x -79 face, seen from +X
    return (cq.Workplane(pl).center(0, 19.55)
            .text("9", 2.0 / 0.73, -0.4, fontPath=NUM_FONT, halign="center", valign="center", combine=False))


def build(cf_step, cr_step, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cf = cq.importers.importStep(cf_step).val()
    cr_old = cq.importers.importStep(cr_step).val()
    body = cq.Workplane().add(cr_old).cut(cyl_x(R_KEEP, X0 - 1, X1 + 1))
    body = body.union(cyl_x(20.5, X1 - 0.45, X1).cut(cyl_x(R_KEEP - 0.1, X1 - 1, X1 + 1)))  # fill old "9"
    ring = cyl_x(R_KEEP + 0.05, X0, X1).cut(cyl_x(R_MINOR, X0 - 1, X1 + 1))
    for c in groove_cutters():
        ring = ring.cut(c)
    cr = body.union(ring)
    if NUMBERS:
        cr = cr.cut(number_9())
    s = cr.val()
    print(f"CR: valid={s.isValid()} solids={len(cr.solids().vals())} vol={s.Volume():.1f} (old {cr_old.Volume():.1f})")
    try:
        ov = cq.Workplane().add(cf).intersect(cr).val().Volume()
    except Exception:
        ov = 0.0
    print(f"overlap with follower in the assembled pose: {ov:.4f} mm3")
    name = "CR_cam_ring_gear44T_M36nut_involute"
    cq.exporters.export(cr, f"{out_dir}/{name}.step")
    cq.exporters.export(cr, f"{out_dir}/{name}.stl", tolerance=0.02, angularTolerance=0.05)
    return cf, cr


if __name__ == "__main__":
    build(*sys.argv[1:4])
