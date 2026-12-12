"""
Joint v2 Rev D: printed friction pack with a raised pad pattern (replaces the felt liners).

Friction torque of the pack:  T = n_faces * mu * N * r_eff        (8 faces)
  * N, the clamp force, is set continuously by the SG90 (0 .. ~18.5 N with the Samini 11-1340 spring).
  * mu is a material property; a surface pattern hardly changes it (dry PETG on PLA ~0.25-0.35).
  * r_eff is set by WHERE the faces touch. Only the raised pads touch, so the pad ring fixes r_eff
    (a flat printed face touches at random high spots and its r_eff wanders). Three pad radii give
    three torque ranges, chosen at print time:
        L  pads r 10.0 .. 13.0  -> r_eff 11.6 mm
        S  pads r 15.5 .. 18.5  -> r_eff 17.0 mm
        H  pads r 20.5 .. 23.5  -> r_eff 22.0 mm   (default; meets 0.8 N.m for mu >= 0.25)
  * 12 radial grooves (1.2 mm) cut through the pad ring carry wear debris (and grease, if used) out.

One patterned face per sliding pair, always the +X face, so every part prints pads-up with a flat
bottom on the bed (no overhangs):
    drum base (x -40) | F1+ ... F1- | S1+ ... S1- | F2+ ... | S3- | F4+ ... F4- | PP+ (x -58)
  F discs (new, x4): OD 48, 2.6 core + 0.4 pads on +X, D-bore r 4.05 / flat y 3.60 (Rev D.1: 0.05 radial,
                     0 on the flat -> ±1.7° play nominal, less as printed). "4H"/"4W" engraved on the +X core face.
  S discs (x3) and the pressure plate: the 0.4 mm relief (pad pattern) is cut into their +X face,
                     inside r 24.6 (tabs and their engraved numbers untouched). Thickness unchanged.

Run:  python friction_discs_v2.py <out_dir> <S unpatterned step> <PP unpatterned step> [--no-numbers]
Writes per variant v in L,S,H:  F_friction_disc_pattern_v, S_printed_disc_pattern_v,
PP_pressure_plate_pattern_v (.step/.stl), plus for the CAD model F_pattern_H_x4_assembled.step and
relief_cutters_H_S1S2S3PP.step (tool bodies to cut the H pattern into the SolidCraft S1-S3 and PP).
"""
import math, sys, os
import cadquery as cq

NUMBERS = "--no-numbers" not in sys.argv
sys.argv = [a for a in sys.argv if a != "--no-numbers"]
NUM_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

R_OUT, T_DISC, T_PAD = 24.0, 3.0, 0.4
BORE_R, FLAT_Y = 4.05, 3.60               # Rev D.1: was 4.15 / 3.75 (±13° play incl. radial slop); now ±1.7° nominal
R_RELIEF_MAX = 24.6                 # S / PP relief stops here (disc OD 24.5; tabs beyond)
N_GROOVES, GROOVE_W = 12, 1.2
VARIANTS = {"H": (20.5, 23.5), "W": (19.0, 23.5)}
WAFFLE_GROOVE_W = 1.0
WAFFLE_SUB_RING = (20.80, 21.70)             # 0.9 mm concentric sub-groove for Pattern 2 (Waffle)
F_FACES_X = [-40.0, -45.0, -50.0, -55.0]     # +X face of F1..F4 (each spans x-3 .. x)
S_FACES_X = [-43.0, -48.0, -53.0]            # +X face of S1..S3 (each spans x-2 .. x)
PP_FACE_X = -58.0


def r_eff(ri, ro):
    return 2 / 3 * (ro ** 3 - ri ** 3) / (ro ** 2 - ri ** 2)


def cyl_x(r, x0, x1):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, 0, 0), cq.Vector(1, 0, 0)))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().add(cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0)))


def relief(variant, x_face, r_min=3.0, r_max=R_RELIEF_MAX):
    """Material removed from a face at x_face (normal +X) so that only the pad ring stands proud."""
    ri, ro = VARIANTS[variant]
    a, b = x_face - T_PAD, x_face + 0.1
    cut = cyl_x(ri, a, b).cut(cyl_x(r_min, a - 1, b + 1)).union(cyl_x(r_max, a, b).cut(cyl_x(ro, a - 1, b + 1)))
    gw = WAFFLE_GROOVE_W if variant == "W" else GROOVE_W
    for k in range(N_GROOVES):
        g = box(a, b, ri - 0.5, ro + 0.5, -gw / 2, gw / 2)
        cut = cut.union(g.rotate((0, 0, 0), (1, 0, 0), 360 / N_GROOVES * (k + 0.5)))
    if variant == "W":
        sri, sro = WAFFLE_SUB_RING
        cut = cut.union(cyl_x(sro, a, b).cut(cyl_x(sri, a - 1, b + 1)))
    return cut


def engrave_face(wp, x_face, label, y_pos):
    if not NUMBERS:
        return wp
    pl = cq.Plane(origin=(x_face - T_PAD, 0, 0), xDir=(0, 0, -1), normal=(1, 0, 0))
    return wp.cut(cq.Workplane(pl).center(0, y_pos)
                  .text(label, 2.5 / 0.73, -0.3, fontPath=NUM_FONT,
                        halign="center", valign="center", combine=False))


def f_disc(variant, x_face=-40.0):
    x0 = x_face - T_DISC
    d = cyl_x(R_OUT, x0, x_face).cut(relief(variant, x_face, r_max=R_OUT + 0.5))
    d = d.cut(cyl_x(BORE_R, x0 - 1, x_face + 1).cut(box(x0 - 2, x_face + 2, FLAT_Y, 10, -10, 10)))
    return engrave_face(d, x_face, "4" + variant, -7.6)


def s_disc(s0, variant):
    wp = cq.Workplane().add(s0).cut(relief(variant, S_FACES_X[0]))
    return engrave_face(wp, S_FACES_X[0], "5" + variant, -10.5)


def pp_disc(pp0, variant):
    wp = cq.Workplane().add(pp0).cut(relief(variant, PP_FACE_X))
    return engrave_face(wp, PP_FACE_X, "6" + variant, -10.5)


def report(name, wp):
    s = wp.val()
    print(f"{name}: valid={s.isValid()} solids={len(wp.solids().vals())} vol={s.Volume():.1f}")


def export(wp, path):
    cq.exporters.export(wp, path + ".step")
    cq.exporters.export(wp, path + ".stl", tolerance=0.02, angularTolerance=0.05)


if __name__ == "__main__":
    out, s_step, pp_step = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    s0 = cq.importers.importStep(s_step).val()
    pp0 = cq.importers.importStep(pp_step).val()
    for v, (ri, ro) in VARIANTS.items():
        print(f"variant {v}: pads r {ri}-{ro}, r_eff {r_eff(ri, ro):.2f} mm")
        for name, wp in ((f"F_friction_disc_pattern_{v}", f_disc(v)),
                         (f"S_printed_disc_pattern_{v}", s_disc(s0, v)),
                         (f"PP_pressure_plate_pattern_{v}", pp_disc(pp0, v))):
            report(name, wp)
            export(wp, f"{out}/{name}")
    cq.exporters.export(cq.Workplane().add(cq.Compound.makeCompound([f_disc("H", x).val() for x in F_FACES_X])),
                        f"{out}/F_pattern_H_x4_assembled.step")
    cutters = [relief("H", x).val() for x in S_FACES_X + [PP_FACE_X]]
    cq.exporters.export(cq.Workplane().add(cq.Compound.makeCompound(cutters)), f"{out}/relief_cutters_H_S1S2S3PP.step")
