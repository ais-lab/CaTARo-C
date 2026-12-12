import bpy, math, os

BASE = "/home/elchris/projects/Sugiyama/3dprint/elbow_v2"
V2_STL = "/home/elchris/projects/Sugiyama/3dprint/v2/stl"
E_STL = os.path.join(BASE, "stl")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16
scene.eevee.use_gtao = False
scene.render.resolution_x = 1280
scene.render.resolution_y = 900
scene.render.film_transparent = False

world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.93, 0.94, 0.96, 1.0)
    bg.inputs[1].default_value = 0.35

def make_mat(name, rgba, rough=0.38, metal=0.05):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

mats = {
    "drum":    make_mat("drum",    (0.20, 0.45, 0.78, 1.0)),  # blue
    "hub":     make_mat("hub",     (0.90, 0.42, 0.16, 1.0)),  # orange
    "cap":     make_mat("cap",     (0.28, 0.32, 0.38, 1.0)),  # dark slate
    "shaft":   make_mat("shaft",   (0.75, 0.78, 0.82, 1.0), 0.25, 0.5),
    "forearm": make_mat("forearm", (0.85, 0.87, 0.90, 1.0)),  # light gray
    "humerus": make_mat("humerus", (0.35, 0.62, 0.48, 1.0)),  # teal-green
    "disc_f":  make_mat("disc_f",  (0.85, 0.22, 0.22, 1.0)),  # red (PETG)
    "disc_s":  make_mat("disc_s",  (0.92, 0.78, 0.22, 1.0)),  # yellow (PLA)
    "gear":    make_mat("gear",    (0.55, 0.35, 0.75, 1.0)),  # purple
}

def load_stl(path, name, mat, loc=(0,0,0), rot_x_deg=0.0):
    bpy.ops.import_mesh.stl(filepath=path)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (0.001, 0.001, 0.001)
    obj.location = (loc[0]*0.001, loc[1]*0.001, loc[2]*0.001)
    if rot_x_deg != 0.0:
        obj.rotation_euler = (math.radians(-rot_x_deg), 0.0, 0.0)
    obj.data.materials.append(mat)
    return obj

# Lights
def add_light(loc, energy, size=1.0):
    ld = bpy.data.lights.new("L", type="AREA")
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new("L", ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    direction = (-loc[0], -loc[1], -loc[2])
    lo.rotation_euler = bpy.data.objects.new("tmp", None).rotation_euler
    from mathutils import Vector
    lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

add_light((0.6, 0.6, 0.8), 10, 0.6)
add_light((-0.7, 0.4, 0.5), 5, 0.8)
add_light((0.2, -0.6, -0.5), 3, 0.8)

# Camera helper
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

from mathutils import Vector
def aim_cam(loc, target, lens=45):
    cam.location = Vector(loc)
    # Keep +Y (humerus up) as camera up!
    z_axis = (Vector(loc) - Vector(target)).normalized()
    up = Vector((0, 1, 0))
    x_axis = up.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    from mathutils import Matrix
    rot = Matrix((x_axis, y_axis, z_axis)).transposed().to_4x4()
    cam.matrix_world = Matrix.Translation(Vector(loc)) @ rot
    cam_data.lens = lens

# --- Render 1: Assembled Elbow v2 flexed to 60 deg ---
objs = []
objs.append(load_stl(os.path.join(E_STL, "E1_elbow_drum_humerus.stl"), "E1", mats["drum"]))
objs.append(load_stl(os.path.join(E_STL, "E6_humerus_coupler.stl"),    "E6", mats["humerus"]))
objs.append(load_stl(os.path.join(E_STL, "E3_elbow_cap.stl"),          "E3", mats["cap"]))
objs.append(load_stl(os.path.join(E_STL, "E4_elbow_Dshaft.stl"),       "E4", mats["shaft"]))
objs.append(load_stl(os.path.join(E_STL, "E2_elbow_forearm_hub.stl"),  "E2", mats["hub"], rot_x_deg=60))
objs.append(load_stl(os.path.join(E_STL, "E5_forearm_tube.stl"),       "E5", mats["forearm"], rot_x_deg=60))
objs.append(load_stl(os.path.join(V2_STL, "PG_pinion_29T_SG90_involute.stl"), "PG", mats["gear"]))
objs.append(load_stl(os.path.join(V2_STL, "CR_cam_ring_gear44T_M36nut_involute.stl"), "CR", mats["gear"]))

aim_cam((0.34, 0.10, 0.42), (-0.04, 0.0, 0.05), lens=38)
scene.render.filepath = os.path.join(BASE, "preview_assembled_60deg.png")
bpy.ops.render.render(write_still=True)

# --- Render 2: Exploded along X (showing reused v2 clutch stack) ---
for o in objs:
    bpy.data.objects.remove(o, do_unlink=True)

load_stl(os.path.join(E_STL, "E5_forearm_tube.stl"),      "E5", mats["forearm"], loc=(95, 0, 0))
load_stl(os.path.join(E_STL, "E2_elbow_forearm_hub.stl"), "E2", mats["hub"],     loc=(70, 0, 0))
load_stl(os.path.join(E_STL, "E4_elbow_Dshaft.stl"),      "E4", mats["shaft"],   loc=(35, 0, 0))
load_stl(os.path.join(E_STL, "E1_elbow_drum_humerus.stl"),"E1", mats["drum"],    loc=(0, 0, 0))
load_stl(os.path.join(E_STL, "E6_humerus_coupler.stl"),   "E6", mats["humerus"], loc=(0, 35, 0))
load_stl(os.path.join(V2_STL, "F_friction_disc_pattern_H.stl"), "F1", mats["disc_f"], loc=(-45, 0, 0))
load_stl(os.path.join(V2_STL, "S_printed_disc_pattern_H.stl"),  "S1", mats["disc_s"], loc=(-58, 0, 0))
load_stl(os.path.join(V2_STL, "PP_pressure_plate_pattern_H.stl"),"PP", mats["disc_s"], loc=(-75, 0, 0))
load_stl(os.path.join(V2_STL, "CF_cam_follower_M36.stl"),       "CF", mats["gear"],   loc=(-95, 0, 0))
load_stl(os.path.join(V2_STL, "CR_cam_ring_gear44T_M36nut_involute.stl"), "CR", mats["gear"], loc=(-120, 0, 0))
load_stl(os.path.join(V2_STL, "MS_magnet_sleeve.stl"),          "MS", mats["shaft"],  loc=(-140, 0, 0))
load_stl(os.path.join(V2_STL, "PG_pinion_29T_SG90_involute.stl"),"PG", mats["gear"],  loc=(-160, 0, 0))
load_stl(os.path.join(E_STL, "E3_elbow_cap.stl"),               "E3", mats["cap"],    loc=(-175, 0, 0))

aim_cam((0.12, 0.14, 0.56), (-0.06, -0.02, 0.0), lens=36)
scene.render.filepath = os.path.join(BASE, "preview_exploded.png")
bpy.ops.render.render(write_still=True)
print("Renders saved successfully.")
