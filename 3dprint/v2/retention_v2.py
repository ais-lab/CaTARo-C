"""
Joint v2 Rev D.1: fit and retention fixes (CadQuery). Edits four existing parts in place.

1. CF_cam_follower_M36 - spring pocket 0.6 -> 0.5 mm deep (floor x -75.6 -> -75.5), so the
   15.0 mm Samini 11-1340 touches both seats at the minimum-preload end (0 N, no 0.1 mm slack).
   The spring stays centred by the two Ø13.6 seats (0.3 mm radial); the Ø8 shaft in its Ø9.8 ID
   limits any drift to 0.9 mm, and L0/D = 1.3 cannot buckle.

2. P7v2_cap_parent_link - raised thrust land r 12.2 .. 15.6, up to x -87.1 (0.4 tall) on the cap face
   (x -87.5): the axial stop for the magnet sleeve. It is cut into pads to stay clear of the AS5600
   pocket (|y|,|z| <= 12.2), the latch slots (|y| < 4.2) and the wire groove (|z| < 3.5 on -Y), so the
   board still drops straight in.
   (A centring spigot for the cam ring was tried and dropped: the follower's thread end leaves only
   0.3 mm of the ring bore free above the cap, and the thread already holds the ring within 0.3 mm.)

3. MS_magnet_sleeve - flange on its -X end: r 3.5 .. 13.5 at x -86.8 .. -86.0, stepping out to r 15.6
   at x -86.8 .. -86.5 (clear of the follower thread end above it and the cam ring bore r 16.1).
   The shaft end pushes
   on the sleeve floor, the flange stops on the cap's thrust land: the shaft now has a -X stop
   (0.3 mm gap) as well as the +X stop in the P1 blind hole (0.3 mm). Total end play 0.6 mm, and
   the magnet can no longer reach the AS5600 (magnet face stays at x -86.0 +/- 0.3).

4. P5v2_hub_Dbore - D-bore r 4.10 / flat 3.6 -> r 4.05 / flat 3.60 (fills 0.05 mm of the round part).
   The radial slop lets the D turn: +/-3.5 deg before, +/-1.7 deg now (nominal; a printed hole comes
   out slightly small, so ream/sand to a sliding fit and the play drops further). Same bore as the
   F discs (friction_discs_v2.py BORE_R / FLAT_Y).

Run:  python retention_v2.py <step_dir> <stl_dir> <tools_out_dir>
      (reads and overwrites the four STEP files in <step_dir>; writes the add/cut tool bodies for the
       SolidCraft model to <tools_out_dir>)
"""
import os
import sys
import cadquery as cq

X_CAP = -87.5
LAND = (12.2, 15.6, -87.1)     # r_in, r_out, top x
FLANGE = (3.5, 13.5, -86.8, -86.0)        # inner part, under the magnet-sleeve end
FLANGE_RIM = (13.4, 15.6, -86.8, -86.5)    # outer step: below the follower's thread end (x -86.0,
                                           # -86.35 with full thread slack) and 0.5 inside the cam ring bore
POCKET_HALF, LATCH_HALF_Y, GROOVE_HALF_Z = 12.2, 4.2, 3.5
HUB_BORE_R, HUB_FLAT_Y = 4.05, 3.60


def cyl_x(r, x0, x1):
    return cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, 0, 0), cq.Vector(1, 0, 0))


def ring_x(ri, ro, x0, x1):
    return cyl_x(ro, x0, x1).cut(cyl_x(ri, x0 - 1, x1 + 1))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cap_rings():
    keep_out = [box(-95, -80, -POCKET_HALF, POCKET_HALF, -POCKET_HALF, POCKET_HALF),
                box(-95, -80, -LATCH_HALF_Y, LATCH_HALF_Y, -30, 30),           # latch slots (+/-Z)
                box(-95, -80, -40, 0, -GROOVE_HALF_Z, GROOVE_HALF_Z)]          # wire groove (-Y)
    rings = []
    for ri, ro, top in (LAND,):
        r = ring_x(ri, ro, X_CAP - 0.05, top)
        for k in keep_out:
            r = r.cut(k)
        rings += [p for p in r.Solids() if p.Volume() > 2.0]   # drop slivers beside the latch slots
    return cq.Compound.makeCompound(rings)


def d_bore(r, flat, x0, x1):
    return cyl_x(r, x0, x1).cut(box(x0 - 1, x1 + 1, flat, 20, -20, 20))


def tidy(s):
    """clean() merges coplanar faces; it fails on the helical thread faces, so keep the raw result there."""
    try:
        return s.clean()
    except Exception:
        return s


def load(p):
    return cq.importers.importStep(p).val()


def report(name, s):
    bb = s.BoundingBox()
    print(f"{name}: valid={s.isValid()} solids={len(s.Solids())} vol={s.Volume():.2f} "
          f"x[{bb.xmin:.2f},{bb.xmax:.2f}]")


if __name__ == "__main__":
    step_dir, stl_dir, tools = sys.argv[1:4]
    os.makedirs(tools, exist_ok=True)
    P = lambda n: os.path.join(step_dir, n + ".step")

    tool = {}
    tool["CF_add_pocket_floor"] = ring_x(4.6, 6.8, -75.6, -75.5)
    tool["P7_add_thrust_land"] = cap_rings()
    tool["MS_add_flange"] = ring_x(*FLANGE).fuse(ring_x(*FLANGE_RIM))
    # hub: material between the old bore (r 4.10) and the new one (r 4.05), inside the hub only
    hub0 = load(P("P5v2_hub_Dbore"))
    tool["P5_add_Dbore_sleeve"] = d_bore(4.10, HUB_FLAT_Y, -12, 12).cut(d_bore(HUB_BORE_R, HUB_FLAT_Y, -13, 13)) \
        .intersect(cq.Solid.makeBox(24, 24, 24, cq.Vector(-12, -12, -12)).cut(
            cq.Solid.makeBox(12, 30, 12, cq.Vector(-6, -15, -6))))   # not inside the centre window

    out = {}
    out["CF_cam_follower_M36"] = tidy(load(P("CF_cam_follower_M36")).fuse(tool["CF_add_pocket_floor"]))
    out["P7v2_cap_parent_link"] = tidy(load(P("P7v2_cap_parent_link")).fuse(tool["P7_add_thrust_land"]))
    out["MS_magnet_sleeve"] = tidy(load(P("MS_magnet_sleeve")).fuse(tool["MS_add_flange"]))
    out["P5v2_hub_Dbore"] = tidy(hub0.fuse(tool["P5_add_Dbore_sleeve"]))

    for n, s in out.items():
        report(n, s)
        # P7 comes from SolidCraft already flagged invalid by OCC (valid=False before any edit);
        # require one solid, and validity only where the input was valid.
        assert len(s.Solids()) == 1 and (s.isValid() or not load(P(n)).isValid()), n
        cq.exporters.export(cq.Workplane().add(s), P(n))
        cq.exporters.export(cq.Workplane().add(s), os.path.join(stl_dir, n + ".stl"),
                            tolerance=0.02, angularTolerance=0.05)
    for n, s in tool.items():
        cq.exporters.export(cq.Workplane().add(s), os.path.join(tools, n + ".step"))
