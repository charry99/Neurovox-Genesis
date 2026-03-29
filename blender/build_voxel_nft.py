import bpy
import json
import os
from mathutils import Vector

# ----------------------------
# Helpers
# ----------------------------

def clean_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    for block in bpy.data.meshes:
        if block.users == 0:
            bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        if block.users == 0:
            bpy.data.materials.remove(block)

def make_material(name, color=(1,1,1,1), metallic=0.0, roughness=0.5, emission=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    bsdf = nodes.get("Principled BSDF")

    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = 0.5

    # Add subtle emission glow
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission

    return mat

def add_cube(name, location, scale, material=None):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if material:
        if len(obj.data.materials) == 0:
            obj.data.materials.append(material)
        else:
            obj.data.materials[0] = material
    return obj

def parent_objects(parent, objects):
    for obj in objects:
        obj.parent = parent

# build at x offset for group render

def build_character_at_x(traits, x_offset):
    root = build_character(traits)
    root.location.x = x_offset
    return root

# ----------------------------
# Scene setup
# ----------------------------

def setup_camera_and_lights():
    bpy.ops.object.camera_add(location=(0, -9, 5), rotation=(1.2, 0, 0))
    cam = bpy.context.active_object
    bpy.context.scene.camera = cam

    # Key light
    bpy.ops.object.light_add(type='AREA', location=(4, -4, 6))
    key = bpy.context.active_object
    key.data.energy = 4000

    # Fill light
    bpy.ops.object.light_add(type='AREA', location=(-4, -2, 4))
    fill = bpy.context.active_object
    fill.data.energy = 1200

    # Rim light (important for premium look)
    bpy.ops.object.light_add(type='AREA', location=(0, 4, 6))
    rim = bpy.context.active_object
    rim.data.energy = 2500

def setup_world(bg_color=(0.7, 0.85, 0.95, 1.0)):
    world = bpy.data.worlds["World"]
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = bg_color
    bg.inputs[1].default_value = 1.0

# ----------------------------
# Character builder
# ----------------------------

def build_character(traits):
    body_mat = make_material("Skin", traits["materials"]["skin"], metallic=0.0, roughness=0.65)
    shirt_mat = make_material("Top", traits["materials"]["top"], metallic=0.1, roughness=0.5)
    pants_mat = make_material("Bottom", traits["materials"]["bottom"], metallic=0.0, roughness=0.5)
    shoe_mat = make_material("Shoes", traits["materials"]["shoes"], metallic=0.3, roughness=0.3)
    hair_mat = make_material("Hair", traits["materials"]["hair"], metallic=0.0, roughness=0.65)
    face_mat = make_material("Face", traits["materials"]["face"], emission=0.0, roughness=0.2)
    acc_mat = make_material("Accessory", traits["materials"]["accessory"], metallic=0.8, roughness=0.2)

    bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0))
    root = bpy.context.active_object
    root.name = "VoxelCharacter"

    parts = []

    # torso
    parts.append(add_cube("Torso", (0, 0, 2.6), (1.0, 0.55, 1.4), shirt_mat))
    # neck
    parts.append(add_cube("Neck", (0, 0, 4.2), (0.22, 0.22, 0.18), body_mat))
    # head
    parts.append(add_cube("Head", (0, 0, 5.1), (0.95, 0.95, 0.95), body_mat))

    # arms
    parts.append(add_cube("Arm_L_Upper", (-1.35, 0, 2.95), (0.25, 0.25, 0.9), shirt_mat))
    parts.append(add_cube("Arm_R_Upper", ( 1.35, 0, 2.95), (0.25, 0.25, 0.9), shirt_mat))
    parts.append(add_cube("Arm_L_Lower", (-1.35, 0, 1.55), (0.22, 0.22, 0.75), body_mat))
    parts.append(add_cube("Arm_R_Lower", ( 1.35, 0, 1.55), (0.22, 0.22, 0.75), body_mat))

    # legs
    parts.append(add_cube("Leg_L", (-0.45, 0, 0.8), (0.34, 0.34, 1.25), pants_mat))
    parts.append(add_cube("Leg_R", ( 0.45, 0, 0.8), (0.34, 0.34, 1.25), pants_mat))

    # shoes
    parts.append(add_cube("Shoe_L", (-0.45, 0.12, -0.62), (0.42, 0.58, 0.2), shoe_mat))
    parts.append(add_cube("Shoe_R", ( 0.45, 0.12, -0.62), (0.42, 0.58, 0.2), shoe_mat))

    # face variants
    face = traits["face"]
    if face == "normal":
        parts.append(add_cube("Eye_L", (-0.28, -0.92, 5.2), (0.10, 0.05, 0.10), face_mat))
        parts.append(add_cube("Eye_R", ( 0.28, -0.92, 5.2), (0.10, 0.05, 0.10), face_mat))
    elif face == "visor":
        parts.append(add_cube("Visor", (0, -0.9, 5.15), (0.62, 0.08, 0.22), face_mat))
    elif face == "robot":
        parts.append(add_cube("EyeStrip", (0, -0.9, 5.2), (0.55, 0.06, 0.08), face_mat))
        parts.append(add_cube("MouthPlate", (0, -0.92, 4.8), (0.32, 0.04, 0.12), acc_mat))

    # hair
    hair = traits["hair"]
    if hair == "cap":
        parts.append(add_cube("CapTop", (0, 0, 6.0), (1.0, 1.0, 0.22), hair_mat))
        parts.append(add_cube("CapFront", (0, -0.85, 5.65), (0.55, 0.14, 0.08), hair_mat))
    elif hair == "curly":
        for x in (-0.65, -0.25, 0.15, 0.55):
            parts.append(add_cube(f"Curl_{x}", (x, -0.15, 5.95), (0.20, 0.20, 0.22), hair_mat))
        for x in (-0.85, 0.85):
            parts.append(add_cube(f"SideHair_{x}", (x, 0.0, 5.2), (0.18, 0.18, 0.7), hair_mat))
    elif hair == "long":
        parts.append(add_cube("HairTop", (0, 0, 6.0), (1.0, 1.0, 0.18), hair_mat))
        parts.append(add_cube("HairBack", (0, 0.65, 4.95), (0.92, 0.22, 1.0), hair_mat))
        parts.append(add_cube("HairSide_L", (-0.9, 0, 4.9), (0.12, 0.18, 0.95), hair_mat))
        parts.append(add_cube("HairSide_R", ( 0.9, 0, 4.9), (0.12, 0.18, 0.95), hair_mat))

    # accessory
    accessory = traits["accessory"]
    if accessory == "chain":
        parts.append(add_cube("Chain", (0, -0.54, 3.38), (0.34, 0.04, 0.08), acc_mat))
    elif accessory == "headphones":
        parts.append(add_cube("Headphone_L", (-1.12, 0, 5.1), (0.12, 0.3, 0.55), acc_mat))
        parts.append(add_cube("Headphone_R", ( 1.12, 0, 5.1), (0.12, 0.3, 0.55), acc_mat))
        parts.append(add_cube("Headphone_Band", (0, 0.0, 6.12), (0.85, 0.12, 0.08), acc_mat))
    elif accessory == "glasses":
        parts.append(add_cube("Glass_L", (-0.26, -0.95, 5.15), (0.17, 0.03, 0.15), acc_mat))
        parts.append(add_cube("Glass_R", ( 0.26, -0.95, 5.15), (0.17, 0.03, 0.15), acc_mat))
        parts.append(add_cube("Glass_Bridge", (0, -0.95, 5.15), (0.07, 0.02, 0.03), acc_mat))

    parent_objects(root, parts)
    return root

# ----------------------------
# Config loading
# ----------------------------

def load_traits(config_path):
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_trait_combos(combos_path):
    with open(combos_path, "r", encoding="utf-8") as f:
        return json.load(f)

def render_and_save(filepath):
    """Render the current scene and save to filepath"""
    # Ensure filepath is absolute
    if not os.path.isabs(filepath):
        filepath = bpy.path.abspath(filepath)
    bpy.context.scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)

def main():
    print("Starting NFT rendering script...")

    # Load base config and trait combinations
    config_path = bpy.path.abspath("//config/traits.json")
    combos_path = bpy.path.abspath("//output/trait_combos.json")

    print(f"Config path: {config_path}")
    print(f"Combos path: {combos_path}")

    base_config = load_traits(config_path)
    trait_combos = load_trait_combos(combos_path)

    print(f"Loaded {len(trait_combos)} trait combinations")
    print(f"Base config keys: {list(base_config.keys())}")

    # Create images directory
    images_dir = bpy.path.abspath("//output/images")
    os.makedirs(images_dir, exist_ok=True)

    # Setup scene once (camera, lights, world)
    clean_scene()
    setup_world((0.02, 0.02, 0.03, 1))
    setup_camera_and_lights()

    # Configure render settings for premium quality
    bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.cycles.samples = 128
    bpy.context.scene.render.resolution_x = 1024
    bpy.context.scene.render.resolution_y = 1024
    bpy.context.scene.render.film_transparent = True

    # Process each trait combination
    for idx, combo in enumerate(trait_combos, start=1):
        print(f"Rendering NFT #{idx}: {combo}")

        # Merge combo traits with base materials
        traits = {
            "face": combo["face"],
            "hair": combo["hair"],
            "accessory": combo["accessory"],
            "materials": base_config["materials"]
        }

        # Clean scene objects (keep camera/lights)
        bpy.ops.object.select_all(action='SELECT')
        for obj in bpy.context.selected_objects:
            if obj.type != 'CAMERA' and obj.type != 'LIGHT':
                bpy.data.objects.remove(obj)

        # Build character
        build_character(traits)

        # Render and save
        image_path = f"//output/images/{idx}.png"
        render_and_save(image_path)

        print(f"Saved {image_path}")

    print(f"Rendered {len(trait_combos)} NFT images to {images_dir}")

    # Build 4-character group frame
    print("Building group shot (first 4 combos)")
    bpy.ops.object.select_all(action='SELECT')
    for obj in bpy.context.selected_objects:
        if obj.type != 'CAMERA' and obj.type != 'LIGHT':
            bpy.data.objects.remove(obj)

    positions = [-6.0, -2.0, 2.0, 6.0]
    for pos, combo in zip(positions, trait_combos[:4]):
        traits = {
            "face": combo["face"],
            "hair": combo["hair"],
            "accessory": combo["accessory"],
            "materials": base_config["materials"]
        }
        build_character_at_x(traits, pos)

    bpy.context.scene.render.resolution_x = 2048
    bpy.context.scene.render.resolution_y = 1024
    group_image_path = "//output/images/group_4.png"
    render_and_save(group_image_path)
    print(f"Saved group shot {group_image_path}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error in main(): {e}")
        import traceback
        traceback.print_exc()
