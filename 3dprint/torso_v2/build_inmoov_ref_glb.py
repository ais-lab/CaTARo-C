"""
Assembles the official InMoov upper-body outer shells (from MyRobotLab/inmoov_ros meshes & URDF)
into a single multi-node GLB file in the EXACT same (X=Left, Y=Up, Z=Forward) frame as
ASSEMBLY_upper_body_v2.step (in meters), so SolidCraft `file.insert_mesh(..., up="y")`
aligns them 1:1 with the v2 skeleton!
"""
import bpy, math, os
from mathutils import Matrix, Vector

MESH_DIR = "/home/elchris/projects/Sugiyama/3dprint/inmoov_ref/inmoov_meshes/inmoov_meshes/meshes"
OUT_GLB = "/home/elchris/projects/Sugiyama/3dprint/torso_v2/InMoov_Reference_Shells.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)

def make_ghost_mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = "BLEND"
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Alpha"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.45
    return m

mat_torso = make_ghost_mat("InMoov_Torso_Ghost", (0.35, 0.72, 0.95, 1.0))
mat_arm   = make_ghost_mat("InMoov_Arm_Ghost",   (0.45, 0.85, 0.65, 1.0))

# Map InMoov ROS (X=Fwd, Y=Left, Z=Up) -> Our STEP frame (X=Left, Y=Up, Z=Fwd)
#   X_our = +Y_ros
#   Y_our = +Z_ros
#   Z_our = +X_ros
# det = +1 (pure right-handed rotation!)
R_ROS_TO_OUR = Matrix((
    (0.0, 1.0, 0.0, 0.0),
    (0.0, 0.0, 1.0, 0.0),
    (1.0, 0.0, 0.0, 0.0),
    (0.0, 0.0, 0.0, 1.0),
))

def add_part(stl_name, node_name, pos_ros_mm, mat, flex_deg=0.0):
    path = os.path.join(MESH_DIR, stl_name)
    bpy.ops.import_mesh.stl(filepath=path)
    obj = bpy.context.active_object
    obj.name = node_name
    obj.data.name = node_name

    # Build full transform in meters and bake directly into mesh vertices so glTF node transforms are identity
    T_scale = Matrix.Scale(0.001, 4)
    # Elbow flexion: swing forearm forward (+X_ros) = negative rotation about +Y_ros
    T_flex = Matrix.Rotation(math.radians(-flex_deg), 4, 'Y') if flex_deg != 0.0 else Matrix.Identity(4)
    T_trans = Matrix.Translation(Vector((pos_ros_mm[0]*0.001, pos_ros_mm[1]*0.001, pos_ros_mm[2]*0.001)))
    M_fix = Matrix.Rotation(math.radians(90.0), 4, 'X') @ Matrix.Rotation(math.radians(180.0), 4, 'Z')
    M = M_fix @ R_ROS_TO_OUR @ T_trans @ T_flex @ T_scale

    obj.data.transform(M)
    obj.matrix_world = Matrix.Identity(4)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj

# Official InMoov URDF positions (mm, ROS frame, waist_pan = 0 -> shoulder_out = +408 mm = exact Y_SHOULDER!)
add_part("mid_stomach.stl", "InMoov_MidStomach", (0.0, 0.0, 0.0), mat_torso)
add_part("top_stomach.stl", "InMoov_TopStomach", (0.0, 0.0, 0.0), mat_torso)
add_part("torso.stl",       "InMoov_TorsoFrame", (0.0, 0.0, 110.0), mat_torso)
add_part("chest.stl",       "InMoov_ChestShell", (42.0, 0.0, 135.0), mat_torso)
add_part("disk.stl",        "InMoov_ChestDisk",  (46.0, 0.0, 90.0), mat_torso)

# Left Arm (+Y_ros = +X_our Left)
add_part("l_shoulder_base.stl", "InMoov_L_ShoulderBase", (0.0,  143.0, 408.0), mat_arm)
add_part("l_shoulder.stl",      "InMoov_L_Shoulder",     (0.0,  155.0, 368.0), mat_arm)
add_part("bicepcover.stl",      "InMoov_L_BicepCover",   (0.0,  221.0, 308.0), mat_arm)
add_part("l_forearm.stl",       "InMoov_L_Forearm",      (-28.8, 221.0, 84.5), mat_arm, flex_deg=-35.0)

# Right Arm (-Y_ros = -X_our Right)
add_part("r_shoulder_base.stl", "InMoov_R_ShoulderBase", (0.0, -143.0, 408.0), mat_arm)
add_part("r_shoulder.stl",      "InMoov_R_Shoulder",     (0.0, -155.0, 368.0), mat_arm)
add_part("bicepcover.stl",      "InMoov_R_BicepCover",   (0.0, -221.0, 308.0), mat_arm)
add_part("r_forearm.stl",       "InMoov_R_Forearm",      (-26.8, -221.0, 84.5), mat_arm, flex_deg=-35.0)

# Export raw baked (X_left, Y_up, Z_fwd) vertices without Blender re-rotating them (export_yup=False)
# Then SolidCraft `file.insert_mesh(..., up="y")` applies the exact same stand-up as ASSEMBLY_upper_body_v2.step!
bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format="GLB",
    export_yup=False,
    export_materials="EXPORT",
)
print("Exported aligned Y-up GLB:", OUT_GLB)
