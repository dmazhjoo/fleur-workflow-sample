# GrCoPt_supercell_render.py
# Blender script for struct_supercell.pdb (C, Co, Pt)
import bpy
import os
from mathutils import Vector, Matrix

# Paths

THIS_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
PDB_PATH = os.path.abspath(os.path.join(THIS_DIR, "..", "struct_grcopt.pdb"))
OUTPUT_PATH = os.path.abspath(os.path.join(THIS_DIR, "..", "grcopt_render.png"))
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False, confirm=False)

# Covalent radii & colors

COVALENT_RADII = {"C":0.76, "Co":1.26, "Pt":1.60}
ELEMENT_COLORS = {
    "C": (0.384, 0.365, 0.365, 1),   # #625D5D
    "Co": (0.0, 0.278, 0.671, 1.0),  # #0047AB
    "Pt": (0.894, 0.898, 0.886, 1.0) # #E4E5E2
}
DEFAULT_COLOR = (0.6,0.6,0.6,1.0)
SPHERE_SCALE = 0.6
BOND_RADIUS = 0.08

# Read atoms
atoms = []
atom_index_map = {}
with open(PDB_PATH, 'r') as f:
    for line in f:
        if line.startswith("HETATM") or line.startswith("ATOM"):
            index = int(line[6:11].strip())
            el = line[76:78].strip() if len(line)>=78 else line[12:16].strip()[0]
            x = float(line[30:38].strip())
            y = float(line[38:46].strip())
            z = float(line[46:54].strip())
            atom = {"index": index, "element": el.capitalize(), "co": Vector((x,y,z))}
            atoms.append(atom)
            atom_index_map[index] = atom

# Materials helper
material_cache = {}
def get_material_for(el):
    if el in material_cache:
        return material_cache[el]

    color = ELEMENT_COLORS.get(el, DEFAULT_COLOR)

    mat = bpy.data.materials.new(name=f"mat_{el}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color

    # Per-element material properties
    if el == "Pt":
        bsdf.inputs["Metallic"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.25
    elif el == "Co":
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.25
    elif el == "C":
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.25
    else:
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.35

    material_cache[el] = mat
    return mat

# Create spheres
for atom in atoms:
    r = COVALENT_RADII.get(atom["element"], 0.7)
    bpy.ops.mesh.primitive_uv_sphere_add(location=atom["co"], segments=32, ring_count=16, radius=r*SPHERE_SCALE)
    sph = bpy.context.active_object
    sph.name = f"atom_{atom['element']}_{atom['index']}"
    for f in sph.data.polygons:
        f.use_smooth = True
    sph.data.materials.append(get_material_for(atom["element"]))

# Lighting
bpy.ops.object.light_add(type='POINT', location=(8, -8, 8))
L1 = bpy.context.active_object
L1.data.energy = 200  # intensity
L1.data.shadow_soft_size = 0.5  # optional, smaller = sharper shadows

bpy.ops.object.light_add(type='POINT', location=(-8, 8, 6))
L2 = bpy.context.active_object
L2.data.energy = 80   # intensity
L2.data.shadow_soft_size = 0.5

# Camera
coords = [a["co"] for a in atoms]
minc = Vector((min(c.x for c in coords), min(c.y for c in coords), min(c.z for c in coords)))
maxc = Vector((max(c.x for c in coords), max(c.y for c in coords), max(c.z for c in coords)))
center = (minc + maxc)/2
dims = maxc - minc
max_dim = max(dims.x, dims.y, dims.z) if dims.length>0 else 5.0

cam_data = bpy.data.cameras.new("Camera")
cam_obj = bpy.data.objects.new("Camera", cam_data)
bpy.context.collection.objects.link(cam_obj)
bpy.context.scene.camera = cam_obj

# Camera on top
cam_obj.location = center + Vector((0, 0, max_dim*3.0))  # directly above
cam_obj.rotation_euler = (0, 0, 0)  # look along -Z by default

# Make camera look at center
direction = center - cam_obj.location
cam_obj.rotation_euler = direction.to_track_quat('-Z','Y').to_euler()

# HDRI World / Environment 
HDRI_PATH = os.path.join(THIS_DIR, "..", "forest.exr") # HDRI in same folder
world = bpy.data.worlds["World"]
world.use_nodes = True
nodes = world.node_tree.nodes
links = world.node_tree.links
nodes.clear()

env_tex = nodes.new("ShaderNodeTexEnvironment")
env_tex.image = bpy.data.images.load(HDRI_PATH)

bg = nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.0

output = nodes.new("ShaderNodeOutputWorld")

links.new(env_tex.outputs["Color"], bg.inputs["Color"])
links.new(bg.outputs["Background"], output.inputs["Surface"])
# Render
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.film_transparent = True
scene.render.filepath = OUTPUT_PATH

try:
    scene.cycles.device = 'GPU'
except Exception:
    pass

#print("Rendering to:", OUTPUT_PATH)
bpy.ops.render.render(write_still=True)
#print("Render finished.")
