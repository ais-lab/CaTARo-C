#!/usr/bin/env python3
"""
Interactive 3D GUI for Shoulder ROM Comparison (joint_v1.py vs. Elderly & Contracture).
Highlights anatomical vs. mechanical limits around the X-axis:
  - -X side (θ2 < -10°): Torso/ribcage block (anatomically realistic)
  - Posterior (θ1 < -50°): Hyperextension limit (anatomically unreachable)
  - +X cap (θ2 > +60°): P1 bearing boss limit vs. 60°->132° scapulothoracic abduction

Run:
    python3 view_rom_3d.py
Optional headless snapshot:
    python3 view_rom_3d.py --save snapshot.png
"""
import argparse
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.widgets import Slider, CheckButtons, Button
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

R_TIP = 105.0  # RB (30 mm) + L_CHILD (75 mm)

PROFILES = {
    "Elderly Total (+Scapula)": {
        "t1": (-35.0, 142.0), "t2": (-10.0, 132.0), "t3": (-65.0, 75.0),
        "r": R_TIP * 1.04, "color": "#8B5CF6", "alpha": 0.12,
        "label": "Elderly Total (+Scapula): θ2 up to 132°",
    },
    "joint_v1 CAD (GH 2-DOF)": {
        "t1": (-50.0, 180.0), "t2": (-10.0, 60.0), "t3": (0.0, 0.0),
        "r": R_TIP * 1.00, "color": "#0E7490", "alpha": 0.24,
        "label": "joint_v1 CAD: θ1[−50,180], θ2[−10,60] (+X boss cap)",
    },
    "Healthy Elderly (GH ≤60°)": {
        "t1": (-35.0, 142.0), "t2": (-10.0, 60.0), "t3": (-65.0, 75.0),
        "r": R_TIP * 0.96, "color": "#D97706", "alpha": 0.30,
        "label": "Healthy Elderly (GH): θ1[−35,142], θ2≤60°",
    },
    "Contracture / Frozen": {
        "t1": (-15.0, 85.0), "t2": (0.0, 30.0), "t3": (-30.0, 25.0),
        "r": R_TIP * 0.92, "color": "#DC2626", "alpha": 0.42,
        "label": "Contracture / Frozen: θ1[−15,85], θ2[0,30]",
    },
}


def udir(t1_deg, t2_deg):
    """Same kinematics as joint_v1.py: X=Axis1, Y=Up, Z=Fwd, zero pose=-Y."""
    lon = np.radians(t1_deg)
    lat = np.radians(t2_deg)
    return np.sin(lat), -np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon)


def draw_box(ax, x_rng, y_rng, z_rng, color, alpha, edge_color, lw=1.2):
    x0, x1 = x_rng
    y0, y1 = y_rng
    z0, z1 = z_rng
    verts = [
        [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],
        [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
        [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
        [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
        [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
    ]
    poly = Poly3DCollection(verts, facecolors=color, linewidths=lw, edgecolors=edge_color, alpha=alpha)
    ax.add_collection3d(poly)
    return poly


def build_gui(save_path=None):
    fig = plt.figure(figsize=(14.8, 8.4), facecolor="#F7F9FC")
    try:
        fig.canvas.manager.set_window_title("3-Axis Shoulder ROM Viewer — joint_v1.py")
    except Exception:
        pass

    ax3d = fig.add_axes([0.03, 0.16, 0.54, 0.72], projection="3d", facecolor="#F7F9FC")
    ax_vol = fig.add_axes([0.60, 0.37, 0.37, 0.51], projection="3d", facecolor="#FFFFFF")

    fig.suptitle("Interactive 3-Axis Shoulder ROM Comparison (Drag to Orbit, Sliders to Pose)",
                 fontsize=13.5, fontweight="bold", color="#162232", y=0.97)

    # Reference wireframe sphere
    u_s = np.linspace(0, 2 * np.pi, 32)
    v_s = np.linspace(-np.pi / 2, np.pi / 2, 17)
    xs = R_TIP * np.outer(np.cos(v_s), np.cos(u_s))
    ys = R_TIP * np.outer(np.cos(v_s), np.sin(u_s))
    zs = R_TIP * np.outer(np.sin(v_s), np.ones_like(u_s))
    sphere_wf = ax3d.plot_wireframe(xs, ys, zs, color="#CBD5E1", alpha=0.28, linewidth=0.55)

    # Plot ROM workspace patches & store artists for toggling
    artists = {}
    for name, cfg in PROFILES.items():
        t1 = np.linspace(cfg["t1"][0], cfg["t1"][1], 40)
        t2 = np.linspace(cfg["t2"][0], cfg["t2"][1], 24)
        T1g, T2g = np.meshgrid(t1, t2)
        X, Y, Z = udir(T1g, T2g)
        r = cfg["r"]
        surf = ax3d.plot_surface(r * X, r * Z, r * Y, color=cfg["color"], alpha=cfg["alpha"],
                                 shade=True, linewidth=0, antialiased=True)
        bt1 = np.concatenate([t1, np.full_like(t2, cfg["t1"][1]), t1[::-1], np.full_like(t2, cfg["t1"][0])])
        bt2 = np.concatenate([np.full_like(t1, cfg["t2"][0]), t2, np.full_like(t1, cfg["t2"][1]), t2[::-1]])
        bx, by, bz = udir(bt1, bt2)
        edge, = ax3d.plot(r * bx, r * bz, r * by, color=cfg["color"], linewidth=1.7, label=cfg["label"])
        artists[name] = (surf, edge)

    # Coordinate triad + anatomical boundary callouts around X-axis
    ax3d.quiver(0, 0, 0, 52, 0, 0, color="#DC2626", linewidth=1.6, arrow_length_ratio=0.15)
    ax3d.text(56, 0, 0, "+X (Boss Cap 60°)", fontsize=8.2, fontweight="bold", color="#DC2626")
    ax3d.quiver(0, 0, 0, -52, 0, 0, color="#64748B", linewidth=1.3, arrow_length_ratio=0.15)
    ax3d.text(-112, 0, -8, "−X (Torso Block −10°)", fontsize=8.0, fontweight="bold", color="#475569")
    ax3d.quiver(0, 0, 0, 0, 52, 0, color="#2563EB", linewidth=1.6, arrow_length_ratio=0.15)
    ax3d.text(0, 56, 0, "+Z (Fwd)", fontsize=8.2, fontweight="bold", color="#2563EB")
    ax3d.quiver(0, 0, 0, 0, 0, 52, color="#16A34A", linewidth=1.6, arrow_length_ratio=0.15)
    ax3d.text(0, 0, 56, "+Y (Up)", fontsize=8.2, fontweight="bold", color="#16A34A")

    # Posterior hyperextension boundary marker (-50 deg)
    px, py, pz = udir(-50.0, 0.0)
    ax3d.text(R_TIP * px, R_TIP * pz - 12, R_TIP * py - 12,
              "Ext. Limit (−50°)", fontsize=7.8, color="#334155", fontweight="bold")

    # Live child-link vector (starts at 0, 0)
    lx0, ly0, lz0 = udir(0.0, 0.0)
    link_line, = ax3d.plot([0, R_TIP * lx0], [0, R_TIP * lz0], [0, R_TIP * ly0],
                           color="#0F172A", linewidth=3.2, marker="o", markersize=5)

    ax3d.set_xlim(-122, 122)
    ax3d.set_ylim(-122, 122)
    ax3d.set_zlim(-122, 122)
    ax3d.set_box_aspect((1, 1, 1))
    ax3d.view_init(elev=22, azim=-42)
    ax3d.set_xlabel("X: Axis 1 [mm]")
    ax3d.set_ylabel("Z: Forward [mm]")
    ax3d.set_zlabel("Y: Up [mm]")
    ax3d.set_title("3D Child-Link Workspace (R = 105 mm)", fontweight="bold", pad=6)
    ax3d.legend(loc="upper left", fontsize=7.8, frameon=True, facecolor="white")

    # Panel B: 3-Axis Joint-Space Envelope (θ1 × θ2 × θ3)
    draw_box(ax_vol, (-60, 180), (-30, 180), (-70, 90), "#94A3B8", 0.08, "#64748B", lw=0.9)
    draw_box(ax_vol, (-35, 142), (-20, 132), (-65, 75), "#F59E0B", 0.16, "#B45309", lw=1.2)
    draw_box(ax_vol, (-15, 85), (0, 30), (-30, 25), "#EF4444", 0.28, "#991B1B", lw=1.3)
    draw_box(ax_vol, (-50, 180), (-10, 60), (-1, 1), "#06B6D4", 0.52, "#0E7490", lw=1.8)
    pose_pt, = ax_vol.plot([0.0], [0.0], [0.0], marker="o", markersize=7, color="#0F172A", zorder=10)

    ax_vol.set_xlim(-70, 195)
    ax_vol.set_ylim(-40, 195)
    ax_vol.set_zlim(-80, 100)
    ax_vol.view_init(elev=22, azim=-48)
    ax_vol.set_xlabel("θ1 Flex/Ext [°]", fontsize=8.8)
    ax_vol.set_ylabel("θ2 Abd/Add [°]", fontsize=8.8)
    ax_vol.set_zlabel("θ3 Int/Ext Rot [°]", fontsize=8.8)
    ax_vol.set_title("3-Axis Joint Space (θ1 × θ2 × θ3)", fontweight="bold", pad=6)
    ax_vol.legend(handles=[
        Patch(facecolor="#94A3B8", alpha=0.25, edgecolor="#64748B", label="Textbook 3-DOF"),
        Patch(facecolor="#F59E0B", alpha=0.35, edgecolor="#B45309", label="Healthy Elderly 3-DOF"),
        Patch(facecolor="#EF4444", alpha=0.45, edgecolor="#991B1B", label="Contracture 3-DOF"),
        Patch(facecolor="#06B6D4", alpha=0.65, edgecolor="#0E7490", label="joint_v1 (θ3=0°, θ2≤60°)"),
    ], loc="upper left", fontsize=7.6, frameon=True, facecolor="white")

    # Status readout box
    status_txt = fig.text(0.60, 0.295, "", fontsize=9.0, fontweight="bold", color="#0F172A",
                          bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#CBD5E1"))

    # Interactive sliders & toggles
    ax_s1 = fig.add_axes([0.10, 0.085, 0.44, 0.03], facecolor="#E2E8F0")
    ax_s2 = fig.add_axes([0.10, 0.038, 0.44, 0.03], facecolor="#E2E8F0")
    s_t1 = Slider(ax_s1, "θ1 Flex/Ext [°]", -50.0, 180.0, valinit=0.0, valstep=1.0, color="#0E7490")
    s_t2 = Slider(ax_s2, "θ2 Abd/Add [°]", -10.0, 132.0, valinit=0.0, valstep=1.0, color="#8B5CF6")

    ax_chk = fig.add_axes([0.60, 0.035, 0.25, 0.22], facecolor="white")
    chk_labels = list(PROFILES.keys()) + ["Reference Sphere"]
    chk = CheckButtons(ax_chk, chk_labels, [True, True, True, True, True])

    ax_rst = fig.add_axes([0.87, 0.035, 0.10, 0.05])
    btn_rst = Button(ax_rst, "Reset (0°, 0°)", color="#E2E8F0", hovercolor="#CBD5E1")

    def update(_=None):
        t1, t2 = s_t1.val, s_t2.val
        x, y, z = udir(t1, t2)
        link_line.set_data_3d([0, R_TIP * x], [0, R_TIP * z], [0, R_TIP * y])
        pose_pt.set_data_3d([t1], [t2], [0.0])

        in_con = (-15 <= t1 <= 85) and (0 <= t2 <= 30)
        in_v1 = (-50 <= t1 <= 180) and (-10 <= t2 <= 60)
        in_eld = (-35 <= t1 <= 142) and (-10 <= t2 <= 132)
        if t2 > 60:
            zone = "Beyond +X Boss Cap (>60° GH; needs scapula)"
        elif in_con:
            zone = "Contracture + Elderly + joint_v1"
        elif in_eld and in_v1:
            zone = "Healthy Elderly (GH) + joint_v1"
        else:
            zone = "joint_v1 CAD only"
        status_txt.set_text(f"θ1={t1:+.0f}°, θ2={t2:+.0f}° | {zone}")
        fig.canvas.draw_idle()

    def on_check(label):
        if label == "Reference Sphere":
            sphere_wf.set_visible(not sphere_wf.get_visible())
        else:
            surf, edge = artists[label]
            vis = not surf.get_visible()
            surf.set_visible(vis)
            edge.set_visible(vis)
        fig.canvas.draw_idle()

    def on_reset(_):
        s_t1.reset()
        s_t2.reset()

    s_t1.on_changed(update)
    s_t2.on_changed(update)
    chk.on_clicked(on_check)
    btn_rst.on_clicked(on_reset)
    update()

    if save_path:
        fig.savefig(save_path, dpi=150)
        print("Saved:", save_path)
    else:
        plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", help="Save a static snapshot instead of opening GUI")
    args = parser.parse_args()
    build_gui(save_path=args.save)
