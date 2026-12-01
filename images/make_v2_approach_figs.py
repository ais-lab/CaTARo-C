"""Generate one illustrative figure per v2 approach (A–E) for DESIGN_V2_README.md.

Left panel: schematic. Right panel: expected behaviour from the design-estimate
numbers in the README (illustrative, not measured).

Run:  python3 images/make_v2_approach_figs.py   (writes images/v2_fig_[A-E]_*.png)
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle, Wedge

OUT = Path(__file__).resolve().parent
plt.rcParams.update({"font.size": 10, "axes.titleweight": "bold", "axes.titlesize": 12})

C_PRINT = "#94a3b8"   # printed part
C_DARK = "#334155"
C_HUB = "#f59e0b"
C_PIN = "#fbbf24"
C_RUBBER = "#0d9488"
C_BAND = "#2563eb"
C_TPU = "#e11d48"
C_STEEL = "#64748b"
C_FRIC = "#a16207"
C_SPRING = "#16a34a"


def fig2(title):
    fig = plt.figure(figsize=(13, 5))
    fig.suptitle(title, fontsize=14, fontweight="bold")
    return fig


def schematic_ax(fig, pos=121):
    ax = fig.add_subplot(pos)
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def note(fig):
    fig.text(0.99, 0.01, "Illustrative — design estimates, not measured data",
             ha="right", va="bottom", fontsize=8, color="#64748b", style="italic")


def save(fig, name):
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)
    print("wrote", OUT / name)


def arrow(ax, p0, p1, color="#dc2626", lw=2, **kw):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=15,
                                 color=color, lw=lw, **kw))


# ---------------------------------------------------------------- A
def fig_a():
    fig = fig2("A. Thumb-Screw Preload Friction Collar")
    ax = schematic_ax(fig)
    ax.set_title("Section through pin boss")
    ax.add_patch(Rectangle((0, 1), 3, 4, fc=C_HUB, ec="#92400e", lw=1.5))
    ax.text(1.5, 3, "P5 hub", ha="center", va="center", fontweight="bold")
    ax.add_patch(Rectangle((3, 2.5), 3.2, 1, fc=C_PIN, ec="#92400e"))
    ax.text(4.6, 3, "Ø8 pin", ha="center", va="center", fontsize=9)
    ax.add_patch(Rectangle((3.7, 3.6), 2.5, 1.6, fc=C_PRINT, ec=C_DARK))
    ax.add_patch(Rectangle((3.7, 0.8), 2.5, 1.6, fc=C_PRINT, ec=C_DARK))
    ax.text(4.95, 0.45, "P1/P3 boss (printed)", ha="center", fontsize=9)
    for y in (3.75, 2.25):
        ax.add_patch(Circle((3.35, y), 0.33, fc=C_RUBBER, ec="#134e4a"))
    ax.text(2.2, 5.6, "O-ring / TPU washer", color=C_RUBBER, fontweight="bold")
    ax.add_patch(Rectangle((6.2, 1.8), 0.6, 2.4, fc=C_DARK))
    ax.add_patch(Rectangle((6.8, 2.7), 0.9, 0.6, fc=C_DARK))
    ax.add_patch(Rectangle((7.7, 1.9), 0.5, 2.2, fc="#0f172a"))
    ax.text(7.3, 4.5, "M3 thumb-screw", ha="center", fontweight="bold")
    arrow(ax, (8.6, 3), (6.9, 3))
    ax.text(8.7, 3, "axial\npreload N", color="#dc2626", va="center", fontsize=9)
    ax.text(4.5, -0.4, "⚠ v1 X-pins sit in blind holes — screw path must be redesigned",
            ha="center", fontsize=8.5, color="#b45309")
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-0.8, 6.2)

    ax2 = fig.add_subplot(122)
    N = np.linspace(0, 320, 200)
    r = 0.0055
    for mu, ls in ((0.3, "-"), (0.5, "--")):
        ax2.plot(N, mu * N * r, ls, lw=2.2, color=C_RUBBER, label=f"μ = {mu}, r_eff = 5.5 mm")
    ax2.axvspan(100, 320, color="#fee2e2", alpha=0.7, label="> ~100 N on printed boss: creep / crack risk")
    ax2.axhspan(0.42, 0.73, color="#dbeafe", alpha=0.6, label="0.42–0.73 N·m (v0 elbow measurements)")
    ax2.annotate("0.8 N·m needs ≈ 290 N\n(μ = 0.5)", xy=(291, 0.8), xytext=(185, 1.02),
                 arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax2.set_xlabel("Axial preload N [N]")
    ax2.set_ylabel("Friction torque τ = μ N r_eff [N·m]")
    ax2.set_title("Required preload for target torque")
    ax2.set_xlim(0, 320)
    ax2.set_ylim(0, 1.8)
    ax2.grid(alpha=0.3)
    ax2.legend(fontsize=8.5, loc="upper left")
    note(fig)
    save(fig, "v2_fig_A_preload_collar.png")


# ---------------------------------------------------------------- B
def fig_b():
    fig = fig2("B. Notched Ligament Bands + TPU Rim Liner")
    ax = schematic_ax(fig)
    ax.set_title("Side view (θ1 plane)")
    ax.add_patch(Circle((0, 0), 3.4, fc="#cbd5e1", ec=C_DARK, lw=1.5))
    ax.add_patch(Circle((0, 0), 3.0, fc="#5eead4", ec="#134e4a"))
    ax.add_patch(Rectangle((-9, -0.8), 5.8, 1.6, fc=C_PRINT, ec=C_DARK))
    ax.text(-6.1, 0, "P2 parent link", ha="center", va="center", fontweight="bold")
    ang = np.deg2rad(-55)
    d = np.array([np.cos(ang), np.sin(ang)])
    n = np.array([-d[1], d[0]])
    p0, p1 = 2.2 * d, 8.5 * d
    ax.add_patch(Polygon([p0 + 0.7 * n, p1 + 0.7 * n, p1 - 0.7 * n, p0 - 0.7 * n],
                         fc=C_RUBBER, ec="#134e4a"))
    ax.text(*(p1 + np.array([1.6, 0])), "P6 child", color=C_RUBBER, fontweight="bold")
    ax.add_patch(Arc((0, 0), 6.9, 6.9, theta1=-75, theta2=-35, color=C_TPU, lw=7))
    ax.annotate("TPU rim liner\n(soft stop, ~2–5°)", xy=(0.9, -3.4), xytext=(-8.5, -5.5), color=C_TPU, fontweight="bold", fontsize=9, arrowprops=dict(arrowstyle="->", color=C_TPU))
    notches = [(-8.2, 0.8), (-7.0, 0.8), (-5.8, 0.8), (-4.6, 0.8)]
    for x, y in notches:
        ax.add_patch(Rectangle((x - 0.2, y), 0.4, 0.45, fc=C_DARK))
    ax.text(-6.4, 1.6, "notches 1–4", ha="center", fontsize=9)
    child_peg = 6.0 * d + 0.7 * n
    ax.add_patch(Rectangle(child_peg - 0.2, 0.4, 0.4, fc=C_DARK))
    for (x, y), alpha in zip(notches[1:3], (1.0, 0.35)):
        pts = np.array([[x, y + 0.45], [-1.5, 3.9], child_peg])
        ax.plot(pts[:, 0], pts[:, 1], color=C_BAND, lw=2.5, alpha=alpha)
    ax.text(-3.2, 4.3, "silicone band (move notch → shift onset)", color=C_BAND, fontweight="bold", fontsize=9)
    ax.set_xlim(-10, 8)
    ax.set_ylim(-8.5, 5.5)

    ax2 = fig.add_subplot(122)
    th = np.linspace(0, 150, 600)
    stop = 142
    for i, (onset, k) in enumerate(((95, 1.6), (110, 1.9), (125, 2.4)), 1):
        s = np.clip(np.deg2rad(th - onset), 0, None)
        tau = k * s + 3.0 * s**2
        ax2.plot(th, tau, lw=2.2, color=C_BAND, alpha=[1, 0.7, 0.45][i - 1],
                 label=f"band in notch {i}: onset ≈ {onset}°")
    liner = 0.6 * np.clip(th - (stop - 4), 0, None) ** 1.5
    ax2.plot(th, liner, lw=2.2, color=C_TPU, label="TPU liner alone (last ~4°)")
    ax2.axvline(stop, ls=":", color=C_DARK)
    ax2.text(stop + 0.8, 0.15, "ROM\nlimit", ha="left", fontsize=8.5)
    ax2.axvspan(stop / 2, stop, color="#fef3c7", alpha=0.5, label="Lee 2025 '50–100% ROM' ramp zone")
    ax2.set_xlabel("Flexion θ1 [deg]")
    ax2.set_ylabel("Resisting torque [N·m]")
    ax2.set_title("Band onset vs notch; liner only acts near the stop")
    ax2.set_xlim(0, 150)
    ax2.set_ylim(0, 4)
    ax2.grid(alpha=0.3)
    ax2.legend(fontsize=8.5, loc="upper left")
    note(fig)
    save(fig, "v2_fig_B_bands_liner.png")


# ---------------------------------------------------------------- C
def fig_c():
    fig = fig2("C. Inline θ3 Axial Rotation Collar")
    ax = schematic_ax(fig)
    ax.set_title("Side view            Top view (pin-in-slot stop)", loc="left")
    ax.add_patch(Rectangle((0, 4.2), 1.6, 3, fc=C_RUBBER, ec="#134e4a"))
    ax.text(0.8, 5.7, "P6\nupper", ha="center", va="center", color="white", fontweight="bold", fontsize=9)
    ax.add_patch(Rectangle((-1.0, 2.2), 3.6, 2.0, fc="#cbd5e1", ec=C_DARK, lw=1.5))
    ax.text(0.8, 3.2, "collar", ha="center", va="center", fontweight="bold")
    ax.add_patch(Rectangle((-1.15, 2.55), 0.3, 0.3, fc=C_RUBBER))
    ax.add_patch(Rectangle((2.45, 2.55), 0.3, 0.3, fc=C_RUBBER))
    ax.text(-1.4, 2.7, "O-ring\ndrag", color=C_RUBBER, fontsize=8.5, ha="right", va="center")
    ax.add_patch(Rectangle((0, -0.8), 1.6, 3.0, fc="#0f766e", ec="#134e4a"))
    ax.text(0.8, 0.7, "lower\nlink", ha="center", va="center", color="white", fontweight="bold", fontsize=9)
    ax.add_patch(FancyArrowPatch((3.2, 2.4), (3.2, 4.0), connectionstyle="arc3,rad=-0.5",
                                 arrowstyle="<|-|>", mutation_scale=12, color=C_BAND, lw=1.8))
    ax.text(3.5, 3.2, "θ3", color=C_BAND, fontweight="bold")
    cx, cy, R = 8, 3, 2.6
    ax.add_patch(Circle((cx, cy), R, fc="#cbd5e1", ec=C_DARK, lw=1.5))
    ax.add_patch(Circle((cx, cy), 0.9, fc="#0f766e"))
    lo, hi = -65, 75
    ax.add_patch(Wedge((cx, cy), R - 0.4, 90 - hi, 90 - lo, width=0.5, fc="white", ec=C_DARK))
    ax.add_patch(Wedge((cx, cy), R - 0.4, 90 - 30, 90 - lo, width=0.5, fc="#fecaca", ec="none", alpha=0.9))
    pin = (cx + (R - 0.65) * np.cos(np.deg2rad(90)), cy + (R - 0.65) * np.sin(np.deg2rad(90)))
    ax.add_patch(Circle(pin, 0.22, fc="#0f172a"))
    ax.text(cx, cy - R - 0.6, "slot = ROM; insert (red) limits ER", ha="center", fontsize=8.5)
    ax.set_xlim(-3.6, 11.5)
    ax.set_ylim(-1.6, 7.6)

    ax2 = fig.add_subplot(122)
    rows = [("v1 (locked)", 0, 0, C_DARK),
            ("v2 Healthy Elderly", -65, 75, C_BAND),
            ("v2 Frozen shoulder", -65, 30, C_TPU)]
    for i, (lab, a, b, c) in enumerate(rows):
        if a == b:
            ax2.plot([a], [i], "o", color=c, ms=9)
        else:
            ax2.barh(i, b - a, left=a, color=c, alpha=0.8, height=0.5)
            ax2.text(b + 2, i, f"{a}° … +{b}°", va="center", fontsize=9)
    ax2.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax2.axvline(0, color="#94a3b8", lw=1)
    ax2.set_xlim(-90, 110)
    ax2.invert_yaxis()
    ax2.set_xlabel("θ3 rotation [deg]   (− internal / + external)")
    ax2.set_title("Target θ3 ranges (refs [2, 3, 13])")
    ax2.grid(axis="x", alpha=0.3)
    note(fig)
    save(fig, "v2_fig_C_theta3_collar.png")


# ---------------------------------------------------------------- D
def fig_d():
    fig = fig2("D. Structural Hardening: narrower T1 → wider, thicker cup")
    ax = fig.add_subplot(121, projection="polar")
    ax.set_title("θ1 range of motion (flexion +)", pad=18)
    for (a, b), c, lab, rr in (((-50, 180), "#94a3b8", "v1: −50° … 180°", 1.0),
                               ((-35, 142), C_BAND, "v2: −35° … 142°", 0.8)):
        t = np.deg2rad(np.linspace(a, b, 200))
        ax.fill_between(t, 0, rr, color=c, alpha=0.45, label=lab)
    ax.set_theta_zero_location("S")
    ax.set_theta_direction(-1)
    ax.set_yticks([])
    ax.set_thetagrids([0, 45, 90, 135, 180, 270, 315], ["0°", "45°", "90°", "135°", "180°", "−90°", "−45°"])
    ax.legend(loc="lower left", bbox_to_anchor=(-0.3, -0.12), fontsize=9)

    ax2 = schematic_ax(fig, 122)
    ax2.set_title("Cup shell (P1) — less cut-out, thicker wall")
    for x0, tc, cut, lab, olab in ((0, 0.24, 115, "v1: TC 2.4 mm, PLA", "large opening (180° flexion)"),
                             (8, 0.33, 75, "v2: TC 3.0–3.5 mm, PETG/ASA", "smaller opening (142°)")):
        r_out = 3.36 + (tc - 0.24) * 10
        ax2.add_patch(Wedge((x0, 0), r_out, 90 + cut / 2, 90 - cut / 2 + 360,
                            width=tc * 4, fc=C_PRINT if x0 == 0 else "#60a5fa", ec=C_DARK))
        ax2.add_patch(Circle((x0, 0), 3.0, fc="#5eead4", ec="#134e4a", alpha=0.6))
        ax2.text(x0, -4.6, lab, ha="center", fontweight="bold", fontsize=9.5)
        ax2.text(x0, 4.3, olab, ha="center", fontsize=9)
    ax2.set_xlim(-4.8, 12.8)
    ax2.set_ylim(-5.4, 5.2)
    note(fig)
    save(fig, "v2_fig_D_hardening.png")


# ---------------------------------------------------------------- E
def zigzag(ax, x0, x1, y, h, n=7, **kw):
    xs = np.linspace(x0, x1, 2 * n + 1)
    ys = [y + (h if i % 2 else -h) if 0 < i < 2 * n else y for i in range(len(xs))]
    ax.plot(xs, ys, **kw)


def fig_e():
    fig = fig2("E. SG90-Adjusted Spring-Preloaded Clutch Pack")
    ax = schematic_ax(fig)
    ax.set_title("Half-section along joint axis")
    ax.add_patch(Rectangle((-1, -0.45), 15.5, 0.9, fc="#cbd5e1", ec=C_DARK))
    ax.text(12.6, -1.0, "forearm shaft (hex)", ha="center", va="top", fontsize=8.5)
    ax.add_patch(Rectangle((-1.2, 0.45), 2.4, 4.1, fc=C_PRINT, ec=C_DARK, hatch="//"))
    ax.add_patch(Polygon([[-1.2, 4.55], [15, 4.55], [15, 5.2], [-1.2, 5.2]], fc=C_PRINT, ec=C_DARK, hatch="//"))
    ax.text(7, 5.55, "upper-arm housing (fixed side)", ha="center", fontsize=9)
    ax.text(0, 2.5, "shaft\nshoulder", ha="center", va="center", fontsize=8.5)
    x = 1.4
    for i in range(7):
        steel = i % 2 == 0
        y0, y1 = (1.0, 4.55) if steel else (0.45, 4.0)
        ax.add_patch(Rectangle((x, y0), 0.35, y1 - y0, fc=C_STEEL if steel else C_FRIC, ec="#0f172a", lw=0.8))
        x += 0.45
    ax.annotate("keyed discs\nS: steel → housing\nF: felt/cork → shaft", xy=(3.0, 4.2),
                xytext=(-1.4, 5.9), arrowprops=dict(arrowstyle="->"), fontsize=8.5)
    ax.add_patch(Rectangle((4.6, 0.6), 0.5, 3.8, fc="#475569", ec="#0f172a"))
    ax.text(4.85, -1.0, "pressure\nplate", ha="center", va="top", fontsize=8.5)
    for yy in (1.4, 3.4):
        zigzag(ax, 5.1, 7.6, yy, 0.35, color=C_SPRING, lw=2.2)
    ax.text(6.35, 2.4, "metal spring\nN = k·x", ha="center", va="center", color=C_SPRING, fontweight="bold", fontsize=9)
    ax.add_patch(Polygon([[7.6, 0.6], [8.3, 0.6], [8.8, 4.4], [7.6, 4.4]], fc="#f97316", ec="#7c2d12"))
    ax.text(8.0, -1.0, "cam ring\n(self-locking)", ha="center", va="top", fontsize=8.5, color="#c2410c")
    ax.add_patch(Rectangle((8.9, 0.6), 0.35, 3.8, fc="#0f172a"))
    ax.text(9.6, 1.0, "nut on\nshaft", fontsize=8.5)
    ax.add_patch(Rectangle((10.5, 2.0), 3.3, 2.3, fc="#1d4ed8", ec="#1e3a8a"))
    ax.text(12.15, 3.15, "SG90 /\nMG90S", ha="center", va="center", color="white", fontweight="bold")
    ax.add_patch(Circle((9.9, 3.5), 0.55, fc="none", ec="#7c2d12", lw=2, ls="--"))
    ax.text(10.15, 2.6, "1:2 gear", ha="center", fontsize=8, va="top")
    ax.text(6.5, -2.4, "clamp loop closes through the shaft — lid carries no load", ha="center",
            fontsize=8.5, color="#dc2626")
    ax.set_xlim(-1.6, 15.2)
    ax.set_ylim(-2.8, 7.0)

    ax2 = fig.add_subplot(122)
    n, mu, r = 6, 0.3, 0.020
    cam = np.linspace(0, 120, 400)
    x_mm = 3.0 * cam / 120
    k_s = 15.0
    tau_s = n * mu * k_s * x_mm * r
    err = 0.1
    ax2.plot(cam, tau_s, color=C_SPRING, lw=2.5, label="series spring k = 15 N/mm")
    ax2.fill_between(cam, n * mu * k_s * np.clip(x_mm - err, 0, None) * r,
                     n * mu * k_s * (x_mm + err) * r, color=C_SPRING, alpha=0.2,
                     label="±0.1 mm servo error → ±0.05 N·m")
    k_d = 300.0
    tau_d = n * mu * k_d * x_mm * r
    ax2.plot(cam, tau_d, color=C_TPU, lw=2.5, label="direct pad, stiff stack k ≈ 300 N/mm")
    ax2.fill_between(cam, n * mu * k_d * np.clip(x_mm - err, 0, None) * r,
                     n * mu * k_d * (x_mm + err) * r, color=C_TPU, alpha=0.2,
                     label="±0.1 mm servo error → ±1 N·m")
    ax2.axhspan(0.1, 0.8, color="#dbeafe", alpha=0.5, label="target 0.1–0.8 N·m")
    ax2.set_xlabel("Cam rotation [deg]   (3 mm lift over 120°)")
    ax2.set_ylabel("Friction torque τ = n μ N r_eff [N·m]")
    ax2.set_title("Same servo error, very different torque error\n(n = 6, μ = 0.3, r_eff = 20 mm)")
    ax2.set_xlim(0, 120)
    ax2.set_ylim(0, 1.2)
    ax2.grid(alpha=0.3)
    ax2.legend(fontsize=8.5, loc="center right")
    note(fig)
    save(fig, "v2_fig_E_clutch_pack.png")


if __name__ == "__main__":
    fig_a()
    fig_b()
    fig_c()
    fig_d()
    fig_e()
