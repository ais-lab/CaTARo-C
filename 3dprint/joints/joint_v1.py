"""
2-Axis Passive Joint Module v1 (Universal Type, Shoulder Configuration) — 3D Print Prototype
Coordinate system matches the simulator: X = Axis 1, Y = Up, Z = Forward. Units: mm.
At zero pose, the child link points in the -Y direction.
"""
import math, os, sys
import cadquery as cq
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.gp import gp_Ax1, gp_Pnt, gp_Dir
import functools
for _n in ("union", "cut", "intersect"):
    _f = getattr(cq.Workplane, _n)
    def _w(self, *a, _f=_f, **k):
        k.setdefault("clean", False); return _f(self, *a, **k)
    setattr(cq.Workplane, _n, _w)

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

# ---------------- Parameters ----------------
RB, TB = 30.0, 2.4            # Inner ball outer radius / shell thickness
GAP = 1.2                     # Clearance between inner ball and outer cup
RCi = RB + GAP                # Outer cup inner radius
TC = 2.4
RC = RCi + TC                 # Outer cup outer radius
RBi = RB - TB
HUB = 24.0                    # Hub cube side length
PIN_D, HOLE_D = 8.0, 8.4      # Axis pin diameter / hole diameter (incl. print clearance)
LINK_D = 16.0                 # Bone link diameter
T1 = (-50.0, 180.0)           # θ1 range of motion (flexion/extension)
T2 = (-10.0, 60.0)            # θ2 range of motion (abduction/adduction)
MARGIN = 3.0                  # Opening margin [deg]
SLOT_CLR = 0.8                # Slot per-side clearance
L_PARENT = 75.0               # Parent link length (from outer cup surface)
L_CHILD = 75.0                # Child link length (from inner ball surface)

rho = math.degrees(math.atan((LINK_D/2)/RC)) + MARGIN          # Angular radius of opening
w = math.degrees(math.asin((PIN_D/2 + SLOT_CLR)/RB))           # Slot half-width
d2r = math.radians

def V(x, y, z): return cq.Vector(x, y, z)

def udir(lon, lat):
    lon, lat = d2r(lon), d2r(lat)
    return (math.sin(lat), -math.cos(lat)*math.cos(lon), math.cos(lat)*math.sin(lon))

def revolve(points, axis, angle):
    face = cq.Face.makeFromWires(cq.Wire.makePolygon([V(*p) for p in points], close=True))
    mk = BRepPrimAPI_MakeRevol(face.wrapped, gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(*axis)), d2r(angle))
    return cq.Workplane().add(cq.Shape.cast(mk.Shape()))

def cone(direction, half_angle, h=50.0):
    return cq.Workplane().add(cq.Solid.makeCone(0, h*math.tan(d2r(half_angle)), h, V(0, 0, 0), V(*direction)))

def sphere(r): return cq.Workplane().add(cq.Solid.makeSphere(r, angleDegrees1=-90, angleDegrees2=90))

def cyl(d, p0, p1):
    a, b = cq.Vector(*p0), cq.Vector(*p1)
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, (b-a).Length, a, (b-a).normalized()))

def halfspace(axis, sign, size=400):
    c = [0, 0, 0]; c["xyz".index(axis)] = sign*size/2
    return cq.Workplane().box(size, size, size).translate(tuple(c))

# ---------------- Outer cup opening (generated from ROM) ----------------
def opening_solid():
    R = RC + 15
    lats = [T2[0]-rho + i*((T2[1]-T2[0]+2*rho)/40) for i in range(41)]
    pts = [(0, 0, 0)] + [tuple(R*c for c in udir(T1[0], la)) for la in lats]
    body = revolve(pts, (-1, 0, 0), T1[1]-T1[0])        # Sweep along longitude
    n = 15
    for lon in T1:                                       # Round longitude ends with cones
        for i in range(n+1):
            la = T2[0] + (T2[1]-T2[0])*i/n
            body = body.union(cone(udir(lon, la), rho, R))
    return body

# ---------------- Inner ball slot (clearance path for Axis 1 pins) ----------------
def slot_solid():
    R = RB + 5
    def p(t, e):
        t, e = d2r(t), d2r(e)
        return (R*math.cos(e)*math.cos(t), -R*math.cos(e)*math.sin(t), R*math.sin(e))
    es = [-w + i*(2*w/12) for i in range(13)]
    body = revolve([(0, 0, 0)] + [p(T2[0], e) for e in es], (0, 0, -1), T2[1]-T2[0])
    for t in T2:
        tt = d2r(t)
        body = body.union(cone((math.cos(tt), -math.sin(tt), 0), w, R))
    return body.union(body.rotate((0, 0, 0), (0, 0, 1), 180))   # -X side (double-supported)

# ---------------- Parts ----------------
def hub():
    h = cq.Workplane().box(HUB, HUB, HUB).edges().fillet(2.0)
    h = h.cut(cq.Workplane().box(12, 16, 12).translate((0, 4, 0)))       # Top pocket (for future sensor)
    tipX = RCi + 6.5          # 0.3 mm short of cup blind-hole bottom (= RCi + 6.8)
    tipZ = RBi - 1.6 - 0.3    # 0.3 mm short of inner-ball boss hole bottom
    for s in (1, -1):
        h = h.union(cyl(PIN_D, (s*(HUB/2-1), 0, 0), (s*tipX, 0, 0)).faces(">X" if s > 0 else "<X").chamfer(0.6))
        h = h.union(cyl(PIN_D, (0, 0, s*(HUB/2-1)), (0, 0, s*tipZ)).faces(">Z" if s > 0 else "<Z").chamfer(0.6))
    return h

COLS = [136, 275, 315]       # Inner ball fastening column angles (phi: from +X toward -Y), radius 23 mm
COL_R = 23.0

def ball_half(sign):
    shell = sphere(RB).cut(sphere(RBi))
    solid_ball = sphere(RB)
    # Inner pole boss (bearing for Z pin)
    boss = cyl(16, (0, 0, sign*(RBi-6.6)), (0, 0, sign*(RB+1))).intersect(solid_ball)
    b = shell.union(boss)
    # Fastening columns
    for ph in COLS:
        x, y = COL_R*math.cos(d2r(ph)), -COL_R*math.sin(d2r(ph))
        b = b.union(cyl(8, (x, y, 0), (x, y, sign*RB)).intersect(solid_ball))
    # Child link mounting pad (flattened on the inside)
    pad = cq.Workplane().box(18, 10, 18).translate((0, -RBi-2.0, 0)).intersect(solid_ball)
    pad = pad.cut(cq.Workplane().box(40, 40, 40).translate((0, -24.6+20, 0)))
    b = b.union(pad)
    # Split in half
    b = b.intersect(halfspace("z", sign))
    # Z pin hole (blind hole)
    b = b.cut(cyl(HOLE_D, (0, 0, sign*(RBi-6.7)), (0, 0, sign*(RBi-1.6))))
    # Child link square hole
    b = b.cut(cq.Workplane().box(12.4, 10, 12.4).translate((0, -24.6-5, 0)))
    # Pin clearance slot
    b = b.cut(slot_solid())
    # Screw holes
    for ph in COLS:
        x, y = COL_R*math.cos(d2r(ph)), -COL_R*math.sin(d2r(ph))
        if sign > 0:   # Through-hole + outer counterbore
            b = b.cut(cyl(3.3, (x, y, -1), (x, y, RB+2)))
            b = b.cut(cyl(6.2, (x, y, 13.0), (x, y, RB+2)))
        else:          # Pilot hole (for M3 self-tapping)
            b = b.cut(cyl(2.6, (x, y, 1), (x, y, -13)))
    return b

EARS = [-95, -120, -145]     # Outer cup fastening ear longitudes

def ear(sign, lon):
    e = cq.Workplane().box(5, 8.6, 10).translate((sign*2.5, -(32.4+4.3), 0))
    e = e.cut(cyl(3.3, (-10, -37.6, 0), (10, -37.6, 0)))
    return e.rotate((0, 0, 0), (1, 0, 0), -lon)

def cup_half(sign, opening):
    c = sphere(RC).cut(sphere(RCi)).intersect(halfspace("x", sign))
    for lon in EARS:
        c = c.union(ear(sign, lon))
    c = c.cut(opening)
    if sign > 0:
        c = c.union(cyl(16, (RCi+0.3, 0, 0), (RCi+8, 0, 0)))
    else:   # Integrated parent link
        c = c.union(cyl(LINK_D+4, (-(RCi+0.3), 0, 0), (-(RC+L_PARENT), 0, 0)))
        c = c.cut(cyl(4.2, (-(RC+L_PARENT)+15, 0, 0), (-(RC+L_PARENT)-1, 0, 0)))   # End mounting hole
    c = c.cut(cyl(HOLE_D, (sign*(RCi-1), 0, 0), (sign*(RCi+6.8), 0, 0)))          # X pin blind hole
    return c

def child_link():
    flange = cq.Workplane().box(10, 3, 20).translate((0, -23.1, 0))   # Elongated along Z to clear Axis 1 pin sweep plane (XY)
    neck = cq.Workplane().box(12, 6.0, 12).translate((0, -24.6-3.0, 0))
    rod = cyl(LINK_D, (0, -28.0, 0), (0, -(RB+L_CHILD), 0)).cut(sphere(RB+0.2))
    l = flange.union(neck).union(rod)
    l = l.cut(cyl(4.2, (0, -(RB+L_CHILD)+15, 0), (0, -(RB+L_CHILD)-1, 0)))
    return l

if __name__ == "__main__":
    print(f"rho={rho:.1f}deg  w={w:.1f}deg")
    op = opening_solid()
    parts = {
        "P1_cup_plusX": cup_half(1, op),
        "P2_cup_minusX_with_parent_link": cup_half(-1, op),
        "P3_ball_plusZ": ball_half(1),
        "P4_ball_minusZ": ball_half(-1),
        "P5_hub_with_pins": hub(),
        "P6_child_link": child_link(),
    }
    for k, v in parts.items():
        s = v.val() if len(v.vals()) == 1 else cq.Compound.makeCompound(v.vals())
        print(k, "valid", s.isValid(), "vol %.0f mm3" % s.Volume(), "solids", len(v.solids().vals()))
        cq.exporters.export(v, f"{OUT}/{k}.step")
        cq.exporters.export(v, f"{OUT}/{k}.stl", tolerance=0.05, angularTolerance=0.1)
    asm = cq.Assembly(name="joint_v1_assembly")
    cols = {"P1": (0.62,0.66,0.72), "P2": (0.75,0.78,0.82), "P3": (0.2,0.65,0.59), "P4": (0.42,0.79,0.74), "P5": (0.88,0.54,0.12), "P6": (0.16,0.62,0.56)}
    for k, v in parts.items():
        asm.add(v, name=k, color=cq.Color(*cols[k[:2]]))
    asm.save(f"{OUT}/ASSEMBLY_joint_v1.step")
    print("done")
