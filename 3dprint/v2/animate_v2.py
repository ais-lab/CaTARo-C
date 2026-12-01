"""
3D Mechanical Animation Pipeline for Joint Module v2 (3dprint/v2).

Highlights:
  - Phase 1 (0..41):   Exploded -> Assembled (unclamped, SG90 = 0 deg)
  - Phase 2 (42..95):  Free Rotation (SG90 = 0 deg, 0.0 N.m) -- fast theta1 sweep
  - Phase 3 (96..155): Clutch Preload Adjustment (SG90: 0 -> 180 deg) -- closes 8 disc gaps
  - Phase 4 (156..215): High-Friction Rotation (SG90 = 180 deg, 0.81 N.m) -- slow resisted theta1 sweep
  - Phase 5 (216..263): Mid-Preload (SG90: 180 -> 90 deg) + theta2 Abd/Add 2-DOF sweep

Usage:
  1. Test keyframes via Blender:
     xvfb-run -a blender --background --python 3dprint/v2/animate_v2.py -- --engine BLENDER_EEVEE --test-keyframes
  2. Render all frames:
     xvfb-run -a blender --background --python 3dprint/v2/animate_v2.py -- --engine BLENDER_EEVEE --render
  3. Overlay telemetry HUD & encode MP4 + GIF:
     python3 3dprint/v2/animate_v2.py --post
"""
import argparse
import math
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STL_DIR = os.path.join(SCRIPT_DIR, "stl")
DUMMY_DIR = os.path.join(STL_DIR, "fit_test_dummies")
FRAME_DIR = "/tmp/v2_anim_frames"
HUD_DIR = "/tmp/v2_anim_hud"
OUT_MP4 = os.path.join(SCRIPT_DIR, "v2_animation.mp4")
OUT_GIF = os.path.join(SCRIPT_DIR, "v2_animation.gif")
FFMPEG = "/home/elchris/miniforge3/bin/ffmpeg"

TOTAL_FRAMES = 264
FPS = 24
RES_X, RES_Y = 960, 540


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def eval_telemetry(frame):
    """Return exact kinematic state & HUD telemetry for a given frame [0, 263]."""
    # Camera presets:
    #   iso:   loc=(1.65, -3.00, 1.05), target=(-0.48, 0.0, -0.12)
    #   dual:  loc=(1.10, -2.35, 0.85), target=(-0.52, 0.0, -0.08)
    #   close: loc=(0.35, -1.75, 0.68), target=(-0.68, 0.0,  0.14)
    cam_iso = ((1.65, -3.00, 1.05), (-0.48, 0.0, -0.12))
    cam_dual = ((1.10, -2.35, 0.85), (-0.52, 0.0, -0.08))
    cam_close = ((0.35, -1.75, 0.68), (-0.68, 0.0, 0.14))

    if frame < 42:
        phase = "Phase 1: Exploded -> Assembled"
        regime = "UNCLAMPED"
        explode = 1.0 - smoothstep(frame / 36.0)
        housing_alpha = 1.0 if frame < 36 else lerp(1.0, 0.15, smoothstep((frame - 36) / 6.0))
        servo_deg = 0.0
        theta1_deg = 0.0
        theta2_deg = 0.0
        t_cam = 0.0 if frame < 34 else smoothstep((frame - 34) / 8.0)
        cam_pos = tuple(lerp(cam_iso[0][k], cam_dual[0][k], t_cam) for k in range(3))
        cam_tgt = tuple(lerp(cam_iso[1][k], cam_dual[1][k], t_cam) for k in range(3))
    elif frame < 96:
        phase = "Phase 2: Free Rotation (Fast, No Drag)"
        regime = "FREE"
        explode = 0.0
        housing_alpha = 0.15
        servo_deg = 0.0
        # Fast effortless sweep: 0 -> +110 deg in 20 frames (0.83s), back in 20 frames
        u = (frame - 42) / 53.0
        if u < 0.12:
            theta1_deg = 0.0
        elif u < 0.50:
            theta1_deg = 110.0 * smoothstep((u - 0.12) / 0.38)
        elif u < 0.88:
            theta1_deg = lerp(110.0, 0.0, smoothstep((u - 0.50) / 0.38))
        else:
            theta1_deg = 0.0
        theta2_deg = 0.0
        cam_pos, cam_tgt = cam_dual
    elif frame < 156:
        phase = "Phase 3: Clutch Preload Adjustment"
        regime = "CLAMPING..."
        explode = 0.0
        housing_alpha = 0.15
        if frame < 104:
            servo_deg = 0.0
        elif frame <= 144:
            servo_deg = 180.0 * smoothstep((frame - 104) / 40.0)
        else:
            servo_deg = 180.0
        theta1_deg = 0.0
        theta2_deg = 0.0
        if frame < 110:
            t_cam = smoothstep((frame - 96) / 14.0)
            cam_pos = tuple(lerp(cam_dual[0][k], cam_close[0][k], t_cam) for k in range(3))
            cam_tgt = tuple(lerp(cam_dual[1][k], cam_close[1][k], t_cam) for k in range(3))
        elif frame >= 146:
            t_cam = smoothstep((frame - 146) / 10.0)
            cam_pos = tuple(lerp(cam_close[0][k], cam_dual[0][k], t_cam) for k in range(3))
            cam_tgt = tuple(lerp(cam_close[1][k], cam_dual[1][k], t_cam) for k in range(3))
        else:
            cam_pos, cam_tgt = cam_close
    elif frame < 216:
        phase = "Phase 4: Clamped Rotation (Slow, High Friction)"
        regime = "HIGH FRICTION"
        explode = 0.0
        housing_alpha = 0.18
        servo_deg = 180.0
        # Slow, heavily resisted sweep: 0 -> +110 deg over 42 frames (1.75s), then back
        u = (frame - 156) / 59.0
        if u < 0.71:
            theta1_deg = 110.0 * smoothstep(u / 0.71)
        else:
            theta1_deg = lerp(110.0, 0.0, smoothstep((u - 0.71) / 0.29))
        theta2_deg = 0.0
        cam_pos, cam_tgt = cam_dual
    else:
        phase = "Phase 5: Mid-Preload + Theta2 2-DOF Sweep"
        regime = "MID FRICTION"
        explode = 0.0
        housing_alpha = lerp(0.18, 1.0, smoothstep((frame - 216) / 14.0))
        servo_deg = lerp(180.0, 90.0, smoothstep((frame - 216) / 16.0))
        u = (frame - 216) / 47.0
        if u < 0.45:
            t_s = smoothstep(u / 0.45)
            theta2_deg = 55.0 * t_s
            theta1_deg = 35.0 * t_s
        elif u < 0.85:
            t_s = smoothstep((u - 0.45) / 0.40)
            theta2_deg = lerp(55.0, -8.0, t_s)
            theta1_deg = lerp(35.0, 15.0, t_s)
        else:
            t_s = smoothstep((u - 0.85) / 0.15)
            theta2_deg = lerp(-8.0, 0.0, t_s)
            theta1_deg = lerp(15.0, 0.0, t_s)
        t_cam = smoothstep((frame - 216) / 14.0)
        cam_pos = tuple(lerp(cam_dual[0][k], cam_iso[0][k], t_cam) for k in range(3))
        cam_tgt = tuple(lerp(cam_dual[1][k], cam_iso[1][k], t_cam) for k in range(3))

    u_clamp = servo_deg / 180.0
    gap_now = 0.30 * (1.0 - u_clamp)
    cam_deg = -servo_deg * (29.0 / 44.0)
    cf_x_off = -1.0 + 4.5 * u_clamp
    pp_x_off = -8.0 * gap_now
    x_pp_back = -61.0 + pp_x_off
    x_cf_front = -75.0 + cf_x_off
    spring_scale_x = (x_pp_back - x_cf_front) / 15.0

    clamp_n = 18.5 * u_clamp
    torque_nm = clamp_n * 8.0 * 0.25 * 0.022

    return {
        "phase": phase,
        "regime": regime,
        "explode": explode,
        "housing_alpha": housing_alpha,
        "servo_deg": servo_deg,
        "cam_deg": cam_deg,
        "u_clamp": u_clamp,
        "gap_now": gap_now,
        "cf_x_off": cf_x_off,
        "pp_x_off": pp_x_off,
        "x_pp_back": x_pp_back,
        "spring_scale_x": spring_scale_x,
        "clamp_n": clamp_n,
        "torque_nm": torque_nm,
        "theta1_deg": theta1_deg,
        "theta2_deg": theta2_deg,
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

    if args.engine == "CYCLES":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 16
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.cycles.transmission_bounces = 4
        scene.cycles.transparent_max_bounces = 8
    else:
        scene.render.engine = "BLENDER_EEVEE"
        scene.eevee.taa_render_samples = 8
        scene.eevee.use_gtao = False

    # World background (#1e2430)
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.048, 0.060, 0.088, 1.0)
    bg.inputs[1].default_value = 0.85

    def make_mat(name, rgba, metallic=0.05, roughness=0.45, alpha=1.0):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Alpha"].default_value = alpha
        if alpha < 0.99 or name.startswith("Housing"):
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
        "Sdisc": make_mat("Mat_Sdisc", (0.22, 0.25, 0.30, 1.0), metallic=0.45, roughness=0.35),
        "PP": make_mat("Mat_PP", (0.72, 0.75, 0.79, 1.0), metallic=0.30, roughness=0.35),
        "Spring": make_mat("Mat_Spring", (0.80, 0.44, 0.18, 1.0), metallic=0.75, roughness=0.28),
        "CF": make_mat("Mat_CF", (0.95, 0.62, 0.14, 1.0), roughness=0.36),
        "CR": make_mat("Mat_CR", (0.92, 0.78, 0.16, 1.0), roughness=0.34),
        "PG": make_mat("Mat_PG", (0.88, 0.26, 0.22, 1.0), roughness=0.35),
        "SG90": make_mat("Mat_SG90", (0.12, 0.42, 0.85, 1.0), roughness=0.35),
        "AS5600": make_mat("Mat_AS5600", (0.12, 0.55, 0.24, 1.0), roughness=0.40),
        "PTFE": make_mat("Mat_PTFE", (0.94, 0.94, 0.95, 1.0), roughness=0.25),
        "MS": make_mat("Mat_MS", (0.14, 0.68, 0.68, 1.0), roughness=0.35),
        "Magnet": make_mat("Mat_Magnet", (0.85, 0.18, 0.20, 1.0), metallic=0.65, roughness=0.25),
        "Theta2": make_mat("Mat_Theta2", (0.76, 0.56, 0.34, 1.0), metallic=0.35, roughness=0.45),
    }

    for skey in ("Spring", "Sdisc"):
        bsdf = mats[skey].node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Emission"].default_value = (1.0, 0.28, 0.05, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.0

    # Root Empty (maps STL X=axis1, Y=Up, Z=Fwd to Blender X, Z, -Y in meters via 0.01 scale)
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

    # Static / grounded parts under ROOT
    p1 = import_stl(os.path.join(STL_DIR, "P1v2_cup_plusX_snap.stl"), "P1", root, mats["P1"])
    p2 = import_stl(os.path.join(STL_DIR, "P2v2_cup_with_drum.stl"), "P2", root, mats["P2"])
    p7 = import_stl(os.path.join(STL_DIR, "P7v2_cap_parent_link.stl"), "P7", root, mats["P7"])
    sg90 = import_stl(os.path.join(DUMMY_DIR, "DUMMY_SG90_servo.stl"), "SG90", root, mats["SG90"])
    as5600 = import_stl(os.path.join(DUMMY_DIR, "DUMMY_AS5600_board_23x23x1.6.stl"), "AS5600", root, mats["AS5600"])
    ptfe = import_stl(os.path.join(DUMMY_DIR, "DUMMY_PTFE_washer_44x37x0.5.stl"), "PTFE", root, mats["PTFE"])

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

    # PIVOT_THETA1 parts
    shaft = import_stl(os.path.join(STL_DIR, "PS_printed_Dshaft_8.stl"), "PS_Shaft", pivot_t1, mats["Shaft"])
    p5 = import_stl(os.path.join(STL_DIR, "P5v2_hub_Dbore.stl"), "P5_Hub", pivot_t1, mats["P5"])
    f_discs = [
        import_stl(os.path.join(STL_DIR, "F_friction_disc_pattern_H.stl"), f"F_disc_{i+1}", pivot_t1, mats["Fdisc"], loc=(-5.0 * i, 0.0, 0.0))
        for i in range(4)
    ]
    ms = import_stl(os.path.join(STL_DIR, "MS_magnet_sleeve.stl"), "MS", pivot_t1, mats["MS"])
    magnet = import_stl(os.path.join(DUMMY_DIR, "DUMMY_magnet_6x2.5.stl"), "Magnet", pivot_t1, mats["Magnet"])

    t2_files = [
        "DUMMY_theta2_felt_washer_22x8.6x2.stl",
        "DUMMY_theta2_steel_washer_22x8.6x1.stl",
        "DUMMY_theta2_wave_spring_20x12x5.stl",
        "DUMMY_theta2_shim_20x8.6x1.stl",
    ]
    for fn in t2_files:
        fp = os.path.join(DUMMY_DIR, fn)
        import_stl(fp, f"{fn}_pZ", pivot_t1, mats["Theta2"])
        import_stl(fp, f"{fn}_mZ", pivot_t1, mats["Theta2"], scale=(1.0, 1.0, -1.0))

    # PIVOT_THETA2 parts
    p3 = import_stl(os.path.join(STL_DIR, "P3v2_ball_plusZ_snap.stl"), "P3", pivot_t2, mats["P3"])
    p4 = import_stl(os.path.join(STL_DIR, "P4v2_ball_minusZ_snap.stl"), "P4", pivot_t2, mats["P4"])
    p6 = import_stl(os.path.join(STL_DIR, "P6_child_link_v1_unchanged.stl"), "P6", pivot_t2, mats["P6"])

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

    add_area_light("KeyLight", (2.2, -2.5, 2.2), (-0.4, 0.0, -0.2), energy=220.0, size=2.5, color=(1.0, 0.98, 0.95))
    add_area_light("FillLight", (-2.6, -2.0, 1.2), (-0.4, 0.0, -0.2), energy=95.0, size=3.0, color=(0.82, 0.90, 1.0))
    add_area_light("RimLight", (0.2, 2.5, 1.8), (-0.4, 0.0, -0.2), energy=140.0, size=2.0, color=(0.90, 0.95, 1.0))

    # Camera + Track-To target
    cam_target = bpy.data.objects.new("CAM_TARGET", None)
    scene.collection.objects.link(cam_target)
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = 40.0
    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = cam_target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    def apply_state(frame):
        st = eval_telemetry(frame)
        ex = st["explode"]
        gap = st["gap_now"]
        uc = st["u_clamp"]

        # Housing alpha
        for hkey in ("P1", "P2", "P7"):
            m = mats[hkey]
            bsdf = m.node_tree.nodes.get("Principled BSDF")
            a = st["housing_alpha"]
            bsdf.inputs["Alpha"].default_value = a
            m.blend_method = "OPAQUE" if a >= 0.99 else "BLEND"

        # Clamp-force glow on F discs, Spring, and subtly S discs
        mats["Fdisc"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.65 * uc
        mats["Spring"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.65 * uc
        mats["Sdisc"].node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.25 * uc

        # Exploded + axial clamp offsets (mm)
        p1.location = (45.0 * ex, 0.0, 0.0)
        p7.location = (-60.0 * ex, 0.0, 0.0)
        sg90.location = (-60.0 * ex, 24.0 * ex, 0.0)
        as5600.location = (-72.0 * ex, 0.0, 0.0)
        ptfe.location = (-45.0 * ex, 0.0, 0.0)
        cr.location = (-36.0 * ex, 0.0, 0.0)
        pinion_pivot.location = (-36.0 * ex, 36.5 + 18.0 * ex, 0.0)

        cf.location = (-26.0 * ex + st["cf_x_off"], 0.0, 0.0)
        spring_anchor.location = (st["x_pp_back"] - 16.0 * ex, 0.0, 0.0)
        cws_spring.scale = (st["spring_scale_x"], 1.0, 1.0)
        pp.location = (-9.0 * ex + st["pp_x_off"], 0.0, 0.0)

        for i, fd in enumerate(f_discs):
            fd.location = (-5.0 * i - (2 * i + 1) * gap - (1.0 + 1.8 * i) * ex, 0.0, 0.0)
        for i, sd in enumerate(s_discs):
            sd.location = (-5.0 * i - (2 * i + 2) * gap - (2.0 + 1.8 * i) * ex, 0.0, 0.0)

        ms.location = (-42.0 * ex, 0.0, 0.0)
        magnet.location = (-50.0 * ex, 0.0, 0.0)
        shaft.location = (22.0 * ex, 0.0, 0.0)

        p3.location = (0.0, 0.0, 26.0 * ex)
        p4.location = (0.0, 0.0, -26.0 * ex)
        p6.location = (0.0, -20.0 * ex, 0.0)

        # Rotations
        pinion_pivot.rotation_euler = (math.radians(st["servo_deg"]), 0.0, 0.0)
        cr.rotation_euler = (math.radians(st["cam_deg"]), 0.0, 0.0)
        pivot_t1.rotation_euler = (math.radians(st["theta1_deg"]), 0.0, 0.0)
        pivot_t2.rotation_euler = (0.0, 0.0, math.radians(st["theta2_deg"]))

        # Camera position & target
        cam_obj.location = st["cam_pos"]
        cam_target.location = st["cam_tgt"]

    os.makedirs(FRAME_DIR, exist_ok=True)
    if args.test_keyframes:
        frames_to_render = [65, 100, 145, 190]
    elif args.benchmark_one:
        frames_to_render = [145]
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
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    font_sm = None
    for fp in font_paths:
        if os.path.exists(fp):
            font_sm = ImageFont.truetype(fp, 16)
            break
    if font_sm is None:
        font_sm = ImageFont.load_default()

    regime_colors = {
        "UNCLAMPED": (148, 163, 184, 255),
        "FREE": (52, 211, 153, 255),
        "CLAMPING...": (251, 191, 36, 255),
        "HIGH FRICTION": (248, 113, 113, 255),
        "MID FRICTION": (56, 189, 248, 255),
    }

    for f in range(TOTAL_FRAMES):
        src = os.path.join(FRAME_DIR, f"frame_{f:04d}.png")
        if not os.path.exists(src):
            raise FileNotFoundError(f"Missing rendered frame: {src}")
        st = eval_telemetry(f)
        img = Image.open(src).convert("RGBA")
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # Top-left title badge (sized dynamically to text width)
        title_str = f"Joint Module v2 (Rev C/D)  |  {st['phase']}"
        tb = draw.textbbox((28, 22), title_str, font=font_sm)
        badge_r = max(480, tb[2] + 18)
        draw.rounded_rectangle([16, 14, badge_r, 52], radius=8, fill=(15, 23, 42, 205), outline=(71, 85, 105, 200), width=1)
        draw.text((28, 22), title_str, font=font_sm, fill=(241, 245, 249, 255))

        # Top-right regime pill
        r_col = regime_colors.get(st["regime"], (241, 245, 249, 255))
        r_tb = draw.textbbox((0, 0), st["regime"], font=font_sm)
        r_w = (r_tb[2] - r_tb[0]) + 28
        draw.rounded_rectangle([RES_X - r_w - 16, 14, RES_X - 16, 52], radius=8, fill=(15, 23, 42, 215), outline=r_col, width=2)
        draw.text((RES_X - r_w - 2, 22), st["regime"], font=font_sm, fill=r_col)

        # Bottom telemetry bar
        draw.rectangle([0, RES_Y - 52, RES_X, RES_Y], fill=(15, 23, 42, 225))
        draw.line([(0, RES_Y - 52), (RES_X, RES_Y - 52)], fill=r_col, width=2)

        hud_text = (
            f"θ1: {st['theta1_deg']:+6.1f}°   |   "
            f"θ2: {st['theta2_deg']:+5.1f}°   |   "
            f"SG90: {st['servo_deg']:5.1f}°   |   "
            f"Cam: {st['cam_deg']:+6.1f}°   |   "
            f"Clamp: {st['clamp_n']:4.1f} N ({st['torque_nm']:.2f} N·m)"
        )
        draw.text((24, RES_Y - 36), hud_text, font=font_sm, fill=(226, 232, 240, 255))

        # Progress bar along very bottom
        prog_w = int(RES_X * (f + 1) / TOTAL_FRAMES)
        draw.rectangle([0, RES_Y - 4, prog_w, RES_Y], fill=r_col)

        out = Image.alpha_composite(img, overlay).convert("RGB")
        out.save(os.path.join(HUD_DIR, f"frame_{f:04d}.png"))

    # Encode MP4 (H.264 yuv420p)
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

    # Encode palette-optimized GIF (640x360, 15 fps)
    palette = "/tmp/v2_palette.png"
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
    p.add_argument("--engine", choices=["CYCLES", "BLENDER_EEVEE"], default="BLENDER_EEVEE")
    p.add_argument("--test-keyframes", action="store_true")
    p.add_argument("--benchmark-one", action="store_true")
    p.add_argument("--render", action="store_true")
    p.add_argument("--post", action="store_true")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    if args.post:
        run_post()
    else:
        run_blender(args)
