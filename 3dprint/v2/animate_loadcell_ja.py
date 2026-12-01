"""
3D Mechanical Animation Pipeline for Load-Cell Torque Evaluation (Japanese, Minimal Text).

Reuses the 3dprint/v2 Rev C/D shoulder joint assembly and mounts the handheld
parallel-beam load-cell handle (r = 90 mm, NAU7802 -> XIAO) onto P6_child_link.

Phases (240 frames @ 24 fps = 10.0 s):
  - Phase 1 (0..47):   治具装着・構成 (Mount load-cell handle onto P6 at r = 90 mm)
  - Phase 2 (48..119): 低抵抗 (SG90 = 0°, τ ≈ ±0.10 N·m, F ≈ ±1.1 N)
  - Phase 3 (120..155): クラッチ締付 (SG90: 0° -> 180°, closes 8 disc gaps)
  - Phase 4 (156..239): 高抵抗 (SG90 = 180°, τ ≈ ±0.81 N·m, F ≈ ±9.0 N)

Usage:
  1. Test keyframes:
     xvfb-run -a blender --background --python 3dprint/v2/animate_loadcell_ja.py -- --test-keyframes
  2. Render all 240 frames:
     xvfb-run -a blender --background --python 3dprint/v2/animate_loadcell_ja.py -- --render
  3. Overlay Japanese HUD + mini τ-θ1 plot & encode MP4/GIF:
     python3 3dprint/v2/animate_loadcell_ja.py --post
"""
import argparse
import math
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STL_DIR = os.path.join(SCRIPT_DIR, "stl")
DUMMY_DIR = os.path.join(STL_DIR, "fit_test_dummies")
FRAME_DIR = "/tmp/lc_anim_frames"
HUD_DIR = "/tmp/lc_anim_hud"
OUT_MP4 = os.path.join(SCRIPT_DIR, "loadcell_torque_eval_ja.mp4")
OUT_GIF = os.path.join(SCRIPT_DIR, "loadcell_torque_eval_ja.gif")
FFMPEG = "/home/elchris/miniforge3/bin/ffmpeg"

TOTAL_FRAMES = 240
FPS = 24
RES_X, RES_Y = 960, 540
LEVER_R_MM = 90.0
LEVER_R_M = 0.090


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def eval_theta1(frame):
    """Return theta1 [deg] for any frame."""
    if frame < 48:
        return 0.0
    if frame < 120:
        # Phase 2: 0 -> +90 -> 0
        u = (frame - 48) / 71.0
        if u < 0.08:
            return 0.0
        if u < 0.48:
            return 90.0 * smoothstep((u - 0.08) / 0.40)
        if u < 0.56:
            return 90.0
        if u < 0.94:
            return lerp(90.0, 0.0, smoothstep((u - 0.56) / 0.38))
        return 0.0
    if frame < 156:
        return 0.0
    # Phase 4: 0 -> +90 -> 0 (slower)
    u = (frame - 156) / 83.0
    if u < 0.06:
        return 0.0
    if u < 0.52:
        return 90.0 * smoothstep((u - 0.06) / 0.46)
    if u < 0.60:
        return 90.0
    if u < 0.96:
        return lerp(90.0, 0.0, smoothstep((u - 0.60) / 0.36))
    return 0.0


def eval_telemetry(frame):
    """Return kinematic state, load-cell force/torque, and Japanese HUD labels."""
    cam_full = ((1.95, -4.05, 0.85), (-0.42, 0.25, -0.72))
    cam_close = ((0.35, -1.75, 0.68), (-0.68, 0.0, 0.14))

    theta1_deg = eval_theta1(frame)
    dt = 1.0 / FPS
    t_prev = eval_theta1(max(0, frame - 1))
    t_next = eval_theta1(min(TOTAL_FRAMES - 1, frame + 1))
    omega_deg_s = (t_next - t_prev) / (2.0 * dt) if 0 < frame < TOTAL_FRAMES - 1 else 0.0

    if frame < 48:
        phase = "トルク評価治具  |  装着・構成"
        regime = "準備"
        rig_y_off = -24.0 * (1.0 - smoothstep(frame / 34.0))
        housing_alpha = 1.0 if frame < 34 else lerp(1.0, 0.20, smoothstep((frame - 34) / 14.0))
        servo_deg = 0.0
        marker_alpha = smoothstep((frame - 20) / 16.0)
        cam_pos, cam_tgt = cam_full
    elif frame < 120:
        phase = "トルク評価  |  低抵抗 (SG90: 0°)"
        regime = "低抵抗"
        rig_y_off = 0.0
        housing_alpha = 0.20
        servo_deg = 0.0
        marker_alpha = 1.0
        cam_pos, cam_tgt = cam_full
    elif frame < 156:
        phase = "トルク評価  |  クラッチ締付"
        regime = "締付中"
        rig_y_off = 0.0
        housing_alpha = 0.18
        marker_alpha = 0.2
        if frame < 126:
            servo_deg = 0.0
        elif frame <= 148:
            servo_deg = 180.0 * smoothstep((frame - 126) / 22.0)
        else:
            servo_deg = 180.0
        if frame < 128:
            t_c = smoothstep((frame - 120) / 8.0)
            cam_pos = tuple(lerp(cam_full[0][k], cam_close[0][k], t_c) for k in range(3))
            cam_tgt = tuple(lerp(cam_full[1][k], cam_close[1][k], t_c) for k in range(3))
        elif frame >= 148:
            t_c = smoothstep((frame - 148) / 8.0)
            cam_pos = tuple(lerp(cam_close[0][k], cam_full[0][k], t_c) for k in range(3))
            cam_tgt = tuple(lerp(cam_close[1][k], cam_full[1][k], t_c) for k in range(3))
        else:
            cam_pos, cam_tgt = cam_close
    else:
        phase = "トルク評価  |  高抵抗 (SG90: 180°)"
        regime = "高抵抗"
        rig_y_off = 0.0
        housing_alpha = 0.20
        servo_deg = 180.0
        marker_alpha = 1.0
        cam_pos, cam_tgt = cam_full

    u_clamp = servo_deg / 180.0
    gap_now = 0.30 * (1.0 - u_clamp)
    cam_deg = -servo_deg * (29.0 / 44.0)
    cf_x_off = -1.0 + 4.5 * u_clamp
    pp_x_off = -8.0 * gap_now
    x_pp_back = -61.0 + pp_x_off
    x_cf_front = -75.0 + cf_x_off
    spring_scale_x = (x_pp_back - x_cf_front) / 15.0
    clamp_n = 18.5 * u_clamp

    # Measured torque & tangential force at r = 90 mm
    base_tau = 0.10 + 0.71 * u_clamp
    tau_meas = math.tanh(omega_deg_s / 14.0) * (base_tau + 0.0005 * abs(omega_deg_s))
    force_n = tau_meas / LEVER_R_M

    return {
        "phase": phase,
        "regime": regime,
        "rig_y_off": rig_y_off,
        "housing_alpha": housing_alpha,
        "marker_alpha": marker_alpha,
        "servo_deg": servo_deg,
        "cam_deg": cam_deg,
        "u_clamp": u_clamp,
        "gap_now": gap_now,
        "cf_x_off": cf_x_off,
        "pp_x_off": pp_x_off,
        "x_pp_back": x_pp_back,
        "spring_scale_x": spring_scale_x,
        "clamp_n": clamp_n,
        "theta1_deg": theta1_deg,
        "omega_deg_s": omega_deg_s,
        "tau_meas": tau_meas,
        "force_n": force_n,
        "cam_pos": cam_pos,
        "cam_tgt": cam_tgt,
    }


def run_blender(args):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start = 0
    scene.frame_end = TOTAL_FRAMES - 1
    scene.render.fps = FPS
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 8
    scene.eevee.use_gtao = False

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.048, 0.060, 0.088, 1.0)
    bg.inputs[1].default_value = 0.85

    def make_mat(name, rgba, metallic=0.05, roughness=0.45, alpha=1.0, emission=(0, 0, 0, 1), em_str=0.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Alpha"].default_value = alpha
        bsdf.inputs["Emission"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = em_str
        if alpha < 0.99 or name.startswith("Housing") or name == "Mat_Marker":
            mat.blend_method = "BLEND"
            if hasattr(mat, "shadow_method"):
                mat.shadow_method = "NONE"
        return mat

    def make_striped_fdisc_mat():
        mat = bpy.data.materials.new("Mat_Fdisc")
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Metallic"].default_value = 0.08
        bsdf.inputs["Roughness"].default_value = 0.55
        bsdf.inputs["Emission"].default_value = (1.0, 0.28, 0.05, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.0

        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        atan = nt.nodes.new("ShaderNodeMath")
        atan.operation = "ARCTAN2"
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 6.0
        cos_n = nt.nodes.new("ShaderNodeMath")
        cos_n.operation = "COSINE"
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.25
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.inputs["Color1"].default_value = (0.52, 0.30, 0.16, 1.0)
        mix.inputs["Color2"].default_value = (0.95, 0.82, 0.48, 1.0)

        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["Y"], atan.inputs[0])
        nt.links.new(sep.outputs["Z"], atan.inputs[1])
        nt.links.new(atan.outputs["Value"], mul.inputs[0])
        nt.links.new(mul.outputs["Value"], cos_n.inputs[0])
        nt.links.new(cos_n.outputs["Value"], gt.inputs[0])
        nt.links.new(gt.outputs["Value"], mix.inputs["Fac"])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
        return mat

    mats = {
        "P1": make_mat("Housing_P1", (0.28, 0.44, 0.65, 1.0), roughness=0.40),
        "P2": make_mat("Housing_P2", (0.36, 0.46, 0.58, 1.0), roughness=0.42),
        "P7": make_mat("Housing_P7", (0.62, 0.66, 0.72, 1.0), roughness=0.42),
        "P3": make_mat("Mat_P3", (0.10, 0.62, 0.60, 1.0), roughness=0.38),
        "P4": make_mat("Mat_P4", (0.24, 0.74, 0.70, 1.0), roughness=0.38),
        "P5": make_mat("Mat_P5", (0.92, 0.52, 0.10, 1.0), roughness=0.35),
        "P6": make_mat("Mat_P6", (0.08, 0.50, 0.48, 1.0), roughness=0.38),
        "Shaft": make_mat("Mat_Shaft", (0.42, 0.45, 0.50, 1.0), metallic=0.55, roughness=0.32),
        "Fdisc": make_striped_fdisc_mat(),
        "Sdisc": make_mat("Mat_Sdisc", (0.22, 0.25, 0.30, 1.0), metallic=0.45, roughness=0.35, emission=(1.0, 0.28, 0.05, 1.0)),
        "PP": make_mat("Mat_PP", (0.72, 0.75, 0.79, 1.0), metallic=0.30, roughness=0.35),
        "Spring": make_mat("Mat_Spring", (0.80, 0.44, 0.18, 1.0), metallic=0.75, roughness=0.28, emission=(1.0, 0.28, 0.05, 1.0)),
        "CF": make_mat("Mat_CF", (0.95, 0.62, 0.14, 1.0), roughness=0.36),
        "CR": make_mat("Mat_CR", (0.92, 0.78, 0.16, 1.0), roughness=0.34),
        "PG": make_mat("Mat_PG", (0.88, 0.26, 0.22, 1.0), roughness=0.35),
        "SG90": make_mat("Mat_SG90", (0.12, 0.42, 0.85, 1.0), roughness=0.35),
        "AS5600": make_mat("Mat_AS5600", (0.12, 0.55, 0.24, 1.0), roughness=0.40),
        "PTFE": make_mat("Mat_PTFE", (0.94, 0.94, 0.95, 1.0), roughness=0.25),
        "MS": make_mat("Mat_MS", (0.14, 0.68, 0.68, 1.0), roughness=0.35),
        "Magnet": make_mat("Mat_Magnet", (0.85, 0.18, 0.20, 1.0), metallic=0.65, roughness=0.25),
        "Theta2": make_mat("Mat_Theta2", (0.76, 0.56, 0.34, 1.0), metallic=0.35, roughness=0.45),
        # Load cell rig materials
        "BlackPrint": make_mat("Mat_BlackPrint", (0.07, 0.07, 0.09, 1.0), metallic=0.05, roughness=0.58),
        "Aluminum": make_mat("Mat_Aluminum", (0.76, 0.78, 0.82, 1.0), metallic=0.85, roughness=0.28),
        "StrainPad": make_mat("Mat_StrainPad", (0.95, 0.35, 0.08, 1.0), roughness=0.35, emission=(1.0, 0.30, 0.06, 1.0)),
        "ForceArrow": make_mat("Mat_ForceArrow", (0.20, 0.85, 0.55, 1.0), roughness=0.30, emission=(0.20, 0.85, 0.55, 1.0), em_str=0.45),
        "Marker": make_mat("Mat_Marker", (0.22, 0.75, 0.97, 1.0), roughness=0.30, emission=(0.22, 0.75, 0.97, 1.0), em_str=0.5),
    }

    root = bpy.data.objects.new("ROOT", None)
    scene.collection.objects.link(root)
    root.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    root.scale = (0.01, 0.01, 0.01)

    pivot_t1 = bpy.data.objects.new("PIVOT_THETA1", None)
    scene.collection.objects.link(pivot_t1)
    pivot_t1.parent = root

    pivot_t2 = bpy.data.objects.new("PIVOT_THETA2", None)
    scene.collection.objects.link(pivot_t2)
    pivot_t2.parent = pivot_t1

    pinion_pivot = bpy.data.objects.new("PINION_PIVOT", None)
    scene.collection.objects.link(pinion_pivot)
    pinion_pivot.parent = root
    pinion_pivot.location = (0.0, 36.5, 0.0)

    spring_anchor = bpy.data.objects.new("SPRING_ANCHOR", None)
    scene.collection.objects.link(spring_anchor)
    spring_anchor.parent = root
    spring_anchor.location = (-60.5, 0.0, 0.0)

    def import_stl(filepath, name, parent, mat, loc=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0), mesh_offset=None):
        bpy.ops.import_mesh.stl(filepath=filepath)
        obj = bpy.context.selected_objects[0]
        obj.name = name
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        if mesh_offset is not None:
            ox, oy, oz = mesh_offset
            for v in obj.data.vertices:
                v.co.x += ox
                v.co.y += oy
                v.co.z += oz
            obj.data.update()
        obj.parent = parent
        obj.location = loc
        obj.scale = scale
        return obj

    def add_box(name, parent, mat, loc, size):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
        obj = bpy.context.selected_objects[0]
        obj.name = name
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        obj.parent = parent
        obj.location = loc
        obj.scale = size
        return obj

    def add_cyl(name, parent, mat, loc, radius, depth, rot=(0.0, 0.0, 0.0)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=(0, 0, 0))
        obj = bpy.context.selected_objects[0]
        obj.name = name
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        obj.parent = parent
        obj.location = loc
        obj.rotation_euler = rot
        return obj

    # v2 joint parts
    import_stl(os.path.join(STL_DIR, "P1v2_cup_plusX_snap.stl"), "P1", root, mats["P1"])
    import_stl(os.path.join(STL_DIR, "P2v2_cup_with_drum.stl"), "P2", root, mats["P2"])
    import_stl(os.path.join(STL_DIR, "P7v2_cap_parent_link.stl"), "P7", root, mats["P7"])
    import_stl(os.path.join(DUMMY_DIR, "DUMMY_SG90_servo.stl"), "SG90", root, mats["SG90"])
    import_stl(os.path.join(DUMMY_DIR, "DUMMY_AS5600_board_23x23x1.6.stl"), "AS5600", root, mats["AS5600"])
    import_stl(os.path.join(DUMMY_DIR, "DUMMY_PTFE_washer_44x37x0.5.stl"), "PTFE", root, mats["PTFE"])

    s_discs = [
        import_stl(os.path.join(STL_DIR, "S_printed_disc_pattern_H.stl"), f"S_disc_{i+1}", root, mats["Sdisc"], loc=(-5.0 * i, 0.0, 0.0))
        for i in range(3)
    ]
    pp = import_stl(os.path.join(STL_DIR, "PP_pressure_plate_pattern_H.stl"), "PP", root, mats["PP"])
    cws_spring = import_stl(
        os.path.join(DUMMY_DIR, "DUMMY_spring_Samini_11-1340_OD13_ID9.8_L15.stl"),
        "CWS_Spring",
        spring_anchor,
        mats["Spring"],
        mesh_offset=(60.5, 0.0, 0.0),
    )
    cf = import_stl(os.path.join(STL_DIR, "CF_cam_follower_M36.stl"), "CF", root, mats["CF"])
    cr = import_stl(os.path.join(STL_DIR, "CR_cam_ring_gear44T_M36nut_involute.stl"), "CR", root, mats["CR"])
    pg = import_stl(
        os.path.join(STL_DIR, "PG_pinion_29T_SG90_involute.stl"),
        "PG",
        pinion_pivot,
        mats["PG"],
        mesh_offset=(0.0, -36.5, 0.0),
    )

    import_stl(os.path.join(STL_DIR, "PS_printed_Dshaft_8.stl"), "PS_Shaft", pivot_t1, mats["Shaft"])
    import_stl(os.path.join(STL_DIR, "P5v2_hub_Dbore.stl"), "P5_Hub", pivot_t1, mats["P5"])
    f_discs = [
        import_stl(os.path.join(STL_DIR, "F_friction_disc_pattern_H.stl"), f"F_disc_{i+1}", pivot_t1, mats["Fdisc"], loc=(-5.0 * i, 0.0, 0.0))
        for i in range(4)
    ]
    import_stl(os.path.join(STL_DIR, "MS_magnet_sleeve.stl"), "MS", pivot_t1, mats["MS"])
    import_stl(os.path.join(DUMMY_DIR, "DUMMY_magnet_6x2.5.stl"), "Magnet", pivot_t1, mats["Magnet"])

    for fn in (
        "DUMMY_theta2_felt_washer_22x8.6x2.stl",
        "DUMMY_theta2_steel_washer_22x8.6x1.stl",
        "DUMMY_theta2_wave_spring_20x12x5.stl",
        "DUMMY_theta2_shim_20x8.6x1.stl",
    ):
        fp = os.path.join(DUMMY_DIR, fn)
        import_stl(fp, f"{fn}_pZ", pivot_t1, mats["Theta2"])
        import_stl(fp, f"{fn}_mZ", pivot_t1, mats["Theta2"], scale=(1.0, 1.0, -1.0))

    import_stl(os.path.join(STL_DIR, "P3v2_ball_plusZ_snap.stl"), "P3", pivot_t2, mats["P3"])
    import_stl(os.path.join(STL_DIR, "P4v2_ball_minusZ_snap.stl"), "P4", pivot_t2, mats["P4"])
    import_stl(os.path.join(STL_DIR, "P6_child_link_v1_unchanged.stl"), "P6", pivot_t2, mats["P6"])

    # ---------------- Load-Cell Handheld Jig (mounted at r = 90 mm) ----------------
    lc_rig = bpy.data.objects.new("LOADCELL_RIG", None)
    scene.collection.objects.link(lc_rig)
    lc_rig.parent = pivot_t2

    # 1. Black collar around P6 + adapter arm
    add_cyl("LC_Collar", lc_rig, mats["BlackPrint"], (0.0, -90.0, 0.0), radius=12.0, depth=18.0, rot=(math.radians(90.0), 0.0, 0.0))
    add_box("LC_Arm", lc_rig, mats["BlackPrint"], (0.0, -90.0, 21.0), (14.0, 14.0, 34.0))
    add_box("LC_Clamp", lc_rig, mats["BlackPrint"], (0.0, -90.0, 40.0), (16.0, 18.0, 12.0))

    # 2. Silver Parallel-Beam Load Cell Bar with clean Figure-8 recessed cutout
    add_box("LC_Bar", lc_rig, mats["Aluminum"], (0.0, -112.0, 50.0), (12.7, 66.0, 12.7))
    for cy in (-108.0, -116.0):
        add_cyl(f"LC_Hole_{int(abs(cy))}", lc_rig, mats["BlackPrint"], (0.0, cy, 50.0), radius=3.8, depth=13.1, rot=(0.0, math.radians(90.0), 0.0))
    add_box("LC_Hole_Slit", lc_rig, mats["BlackPrint"], (0.0, -112.0, 50.0), (13.1, 8.0, 2.8))

    # Emissive strain-gauge pad on +X side of LC_Bar (above figure-8 cutout)
    add_box("LC_StrainPad", lc_rig, mats["StrainPad"], (6.5, -99.0, 50.0), (0.6, 10.0, 6.0))

    # 3. Black Rectangular D-Handle Grip
    add_box("LC_Grip_Top", lc_rig, mats["BlackPrint"], (0.0, -141.0, 38.0), (14.0, 10.0, 40.0))
    add_box("LC_Grip_Bot", lc_rig, mats["BlackPrint"], (0.0, -177.0, 38.0), (14.0, 10.0, 40.0))
    add_box("LC_Grip_Back", lc_rig, mats["BlackPrint"], (0.0, -159.0, 53.0), (14.0, 26.0, 10.0))
    add_box("LC_Grip_Front", lc_rig, mats["BlackPrint"], (0.0, -159.0, 23.0), (14.0, 26.0, 10.0))

    # 4. Dynamic 3D Force Arrow (anchored on grip, scaled by |F|)
    force_pivot = bpy.data.objects.new("FORCE_ARROW_PIVOT", None)
    scene.collection.objects.link(force_pivot)
    force_pivot.parent = lc_rig
    force_pivot.location = (0.0, -159.0, 38.0)

    # Unit arrow along +Z: shaft z=25..65, cone z=65..82 (later scaled in Z)
    add_cyl("Arrow_Shaft", force_pivot, mats["ForceArrow"], (0.0, 0.0, 44.0), radius=3.0, depth=38.0)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=7.5, radius2=0.0, depth=18.0, location=(0.0, 0.0, 0.0))
    cone_obj = bpy.context.selected_objects[0]
    cone_obj.name = "Arrow_Tip"
    cone_obj.data.materials.clear()
    cone_obj.data.materials.append(mats["ForceArrow"])
    cone_obj.parent = force_pivot
    cone_obj.location = (0.0, 0.0, 72.0)

    # 5. Lever-arm r = 90 mm marker line beside P6
    add_cyl("Marker_Line", pivot_t2, mats["Marker"], (13.0, -45.0, 0.0), radius=0.9, depth=90.0, rot=(math.radians(90.0), 0.0, 0.0))
    add_box("Marker_Tick0", pivot_t2, mats["Marker"], (13.0, 0.0, 0.0), (1.8, 1.8, 8.0))
    add_box("Marker_Tick90", pivot_t2, mats["Marker"], (13.0, -90.0, 0.0), (1.8, 1.8, 8.0))

    # Studio 3-point lighting
    def add_area_light(name, loc, target, energy, size, color=(1.0, 1.0, 1.0)):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        direction = Vector(target) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lobj

    add_area_light("KeyLight", (2.4, -2.8, 2.2), (-0.4, 0.0, -0.4), energy=240.0, size=2.8, color=(1.0, 0.98, 0.95))
    add_area_light("FillLight", (-2.6, -2.2, 1.2), (-0.4, 0.0, -0.4), energy=110.0, size=3.2, color=(0.82, 0.90, 1.0))
    add_area_light("RimLight", (0.2, 2.6, 1.8), (-0.4, 0.0, -0.4), energy=150.0, size=2.2, color=(0.90, 0.95, 1.0))

    cam_target = bpy.data.objects.new("CAM_TARGET", None)
    scene.collection.objects.link(cam_target)
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = 36.0
    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = cam_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    def apply_state(frame):
        st = eval_telemetry(frame)
        gap = st["gap_now"]
        uc = st["u_clamp"]

        for hkey in ("P1", "P2", "P7"):
            m = mats[hkey]
            m.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = st["housing_alpha"]
            m.blend_method = "OPAQUE" if st["housing_alpha"] >= 0.99 else "BLEND"

        mats["Fdisc"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.65 * uc
        mats["Spring"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.65 * uc
        mats["Sdisc"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.25 * uc
        mats["Marker"].node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = st["marker_alpha"]

        # Clutch axial gaps & clamping
        cf.location = (st["cf_x_off"], 0.0, 0.0)
        spring_anchor.location = (st["x_pp_back"], 0.0, 0.0)
        cws_spring.scale = (st["spring_scale_x"], 1.0, 1.0)
        pp.location = (st["pp_x_off"], 0.0, 0.0)
        for i, fd in enumerate(f_discs):
            fd.location = (-5.0 * i - (2 * i + 1) * gap, 0.0, 0.0)
        for i, sd in enumerate(s_discs):
            sd.location = (-5.0 * i - (2 * i + 2) * gap, 0.0, 0.0)

        # Rotations
        pinion_pivot.rotation_euler = (math.radians(st["servo_deg"]), 0.0, 0.0)
        cr.rotation_euler = (math.radians(st["cam_deg"]), 0.0, 0.0)
        pivot_t1.rotation_euler = (math.radians(st["theta1_deg"]), 0.0, 0.0)

        # Load-cell mount slide & force arrow
        lc_rig.location = (0.0, st["rig_y_off"], 0.0)
        f_abs = abs(st["force_n"])
        strain_bsdf = mats["StrainPad"].node_tree.nodes.get("Principled BSDF")
        strain_bsdf.inputs["Emission Strength"].default_value = 1.6 * min(1.0, f_abs / 9.0)

        arrow_bsdf = mats["ForceArrow"].node_tree.nodes.get("Principled BSDF")
        if f_abs < 0.15:
            force_pivot.scale = (0.001, 0.001, 0.001)
            force_pivot.hide_render = True
        else:
            force_pivot.hide_render = False
            # Positive flexion (+theta1) moves -Y toward -Z -> hand pushes -Z
            sign_z = -1.0 if st["force_n"] > 0 else 1.0
            len_scale = 0.50 + 0.75 * min(1.0, f_abs / 9.0)
            force_pivot.rotation_euler = (math.radians(180.0) if sign_z < 0 else 0.0, 0.0, 0.0)
            force_pivot.scale = (1.0, 1.0, len_scale)
            col = (0.20, 0.85, 0.55, 1.0) if uc < 0.5 else (0.98, 0.35, 0.22, 1.0)
            arrow_bsdf.inputs["Base Color"].default_value = col
            arrow_bsdf.inputs["Emission"].default_value = col

        cam_obj.location = st["cam_pos"]
        cam_target.location = st["cam_tgt"]

    os.makedirs(FRAME_DIR, exist_ok=True)
    if args.test_keyframes:
        frames_to_render = [10, 75, 145, 195]
    else:
        frames_to_render = list(range(TOTAL_FRAMES))

    for f in frames_to_render:
        apply_state(f)
        scene.frame_set(f)
        scene.render.filepath = os.path.join(FRAME_DIR, f"frame_{f:04d}.png")
        bpy.ops.render.render(write_still=True)


def run_post():
    from PIL import Image, ImageDraw, ImageFont

    os.makedirs(HUD_DIR, exist_ok=True)
    font_candidates = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/opentype/ipaexfont-gothic/ipaexg.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    font_md = None
    font_xs = None
    for fp in font_candidates:
        if os.path.exists(fp):
            font_md = ImageFont.truetype(fp, 16)
            font_xs = ImageFont.truetype(fp, 12)
            break
    if font_md is None:
        font_md = ImageFont.load_default()
        font_xs = ImageFont.load_default()

    regime_colors = {
        "準備": (148, 163, 184, 255),
        "低抵抗": (52, 211, 153, 255),
        "締付中": (251, 191, 36, 255),
        "高抵抗": (248, 113, 113, 255),
    }

    # Precompute telemetry history for live tau-theta1 mini-plot
    hist = [eval_telemetry(i) for i in range(TOTAL_FRAMES)]

    for f in range(TOTAL_FRAMES):
        src = os.path.join(FRAME_DIR, f"frame_{f:04d}.png")
        if not os.path.exists(src):
            raise FileNotFoundError(f"Missing rendered frame: {src}")
        st = hist[f]
        img = Image.open(src).convert("RGBA")
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # Top-left title badge
        title_str = st["phase"]
        tb = draw.textbbox((28, 20), title_str, font=font_md)
        badge_r = max(300, tb[2] + 20)
        draw.rounded_rectangle([16, 14, badge_r, 52], radius=8, fill=(15, 23, 42, 210), outline=(71, 85, 105, 200), width=1)
        draw.text((28, 21), title_str, font=font_md, fill=(241, 245, 249, 255))

        # Top-right regime pill
        r_col = regime_colors.get(st["regime"], (241, 245, 249, 255))
        r_tb = draw.textbbox((0, 0), st["regime"], font=font_md)
        r_w = (r_tb[2] - r_tb[0]) + 32
        draw.rounded_rectangle([RES_X - r_w - 16, 14, RES_X - 16, 52], radius=8, fill=(15, 23, 42, 215), outline=r_col, width=2)
        draw.text((RES_X - r_w, 21), st["regime"], font=font_md, fill=r_col)

        # Bottom-right mini tau-theta1 plot (224x126 px above bottom bar)
        pw, ph = 224, 126
        px0, py0 = RES_X - pw - 16, RES_Y - 52 - ph - 12
        draw.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=8, fill=(15, 23, 42, 215), outline=(71, 85, 105, 200), width=1)
        gx0, gy0 = px0 + 38, py0 + 22
        gx1, gy1 = px0 + pw - 14, py0 + ph - 24
        ymid = (gy0 + gy1) // 2
        draw.line([(gx0, ymid), (gx1, ymid)], fill=(100, 116, 139, 180), width=1)
        draw.line([(gx0, gy0), (gx0, gy1)], fill=(148, 163, 184, 200), width=1)
        draw.text((px0 + 10, py0 + 4), "τ [N·m]", font=font_xs, fill=(203, 213, 225, 255))
        draw.text((gx1 - 32, gy1 + 4), "θ1 [°]", font=font_xs, fill=(203, 213, 225, 255))
        draw.text((px0 + 8, gy0 - 5), "+1", font=font_xs, fill=(148, 163, 184, 220))
        draw.text((px0 + 8, gy1 - 8), "-1", font=font_xs, fill=(148, 163, 184, 220))

        def to_xy(th, tau):
            x = gx0 + (th / 95.0) * (gx1 - gx0)
            y = ymid - (tau / 1.0) * ((gy1 - gy0) / 2.0)
            return (x, y)

        # Low-resistance trace (frames 48..119)
        low_pts = [to_xy(hist[k]["theta1_deg"], hist[k]["tau_meas"]) for k in range(48, min(f + 1, 120))]
        if len(low_pts) >= 2:
            draw.line(low_pts, fill=(52, 211, 153, 235), width=2)
        # High-resistance trace (frames 156..239)
        if f >= 156:
            high_pts = [to_xy(hist[k]["theta1_deg"], hist[k]["tau_meas"]) for k in range(156, f + 1)]
            if len(high_pts) >= 2:
                draw.line(high_pts, fill=(248, 113, 113, 245), width=2)
        # Current dot
        cx, cy = to_xy(st["theta1_deg"], st["tau_meas"])
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=r_col, outline=(255, 255, 255, 255))

        # Bottom telemetry bar
        draw.rectangle([0, RES_Y - 52, RES_X, RES_Y], fill=(15, 23, 42, 225))
        draw.line([(0, RES_Y - 52), (RES_X, RES_Y - 52)], fill=r_col, width=2)

        hud_text = (
            f"θ1: {st['theta1_deg']:+5.1f}°   |   "
            f"r: 90 mm   |   "
            f"F: {st['force_n']:+5.1f} N   |   "
            f"τ = F·r: {st['tau_meas']:+5.2f} N·m   |   "
            f"NAU7802 → XIAO"
        )
        draw.text((24, RES_Y - 36), hud_text, font=font_md, fill=(226, 232, 240, 255))

        prog_w = int(RES_X * (f + 1) / TOTAL_FRAMES)
        draw.rectangle([0, RES_Y - 4, prog_w, RES_Y], fill=r_col)

        out = Image.alpha_composite(img, overlay).convert("RGB")
        out.save(os.path.join(HUD_DIR, f"frame_{f:04d}.png"))

    subprocess.run(
        [
            FFMPEG, "-y",
            "-framerate", str(FPS),
            "-i", os.path.join(HUD_DIR, "frame_%04d.png"),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "20",
            "-movflags", "+faststart",
            OUT_MP4,
        ],
        check=True,
    )

    palette = "/tmp/lc_palette.png"
    vf_base = "fps=15,scale=640:360:flags=lanczos"
    subprocess.run(
        [
            FFMPEG, "-y",
            "-framerate", str(FPS),
            "-i", os.path.join(HUD_DIR, "frame_%04d.png"),
            "-vf", f"{vf_base},palettegen=stats_mode=diff",
            palette,
        ],
        check=True,
    )
    subprocess.run(
        [
            FFMPEG, "-y",
            "-framerate", str(FPS),
            "-i", os.path.join(HUD_DIR, "frame_%04d.png"),
            "-i", palette,
            "-lavfi", f"{vf_base}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5",
            OUT_GIF,
        ],
        check=True,
    )
    print("Created:", OUT_MP4, OUT_GIF)


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--test-keyframes", action="store_true")
    p.add_argument("--render", action="store_true")
    p.add_argument("--post", action="store_true")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    if args.post:
        run_post()
    else:
        run_blender(args)
