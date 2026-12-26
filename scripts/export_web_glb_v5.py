"""
export_web_glb_v5.py - Export lightweight PBR-faithful Draco-compressed GLB for Three.js web game.
Usage:
  blender -b campus_v5_1to1.blend --python scripts/export_web_glb_v5.py
"""
from pathlib import Path
import bpy
import os

SCRIPTS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPTS_DIR.parent
OUT_GLB = PROJECT_DIR / "web" / "assets" / "campus_light.glb"
OUT_GLB.parent.mkdir(parents=True, exist_ok=True)

scene = bpy.context.scene
scene.frame_set(268)  # Summer daylight base state

# 1. Remove cameras, lights, survey references, armatures, and hidden/render-only objects
REMOVE_COLLECTIONS = {"Survey_Reference", "植被母本 · Geometry Nodes", "Cameras", "Lights", "Lighting", "Campus_Kittens", "Shared_Bike_Rider"}
removed_objs = 0
for obj in list(bpy.data.objects):
    col_names = {c.name for c in obj.users_collection}
    # Keep Spring/Summer base layers; hide Autumn fallen leaves & Winter snow boxes so web starts clean in Spring/Summer
    if any(k in obj.name for k in ("秋季专属", "冬季专属")):
        bpy.data.objects.remove(obj, do_unlink=True)
        removed_objs += 1
        continue
    if any(k in obj.name for k in ("春季专属", "夏季专属")):
        obj.hide_viewport = False
        obj.hide_render = False
        obj.hide_set(False)
        continue

    should_remove = (
        obj.type in {"CAMERA", "LIGHT", "SPEAKER", "LIGHT_PROBE", "ARMATURE"}
        or bool(col_names & REMOVE_COLLECTIONS)
        or obj.hide_viewport
        or obj.hide_render
        or obj.hide_get()
        or any(k in obj.name for k in ("行人", "学生", "Character", "Person", "Rig", "Survey", "Ref_", "Cat_", "Hero_"))
    )
    if should_remove:
        bpy.data.objects.remove(obj, do_unlink=True)
        removed_objs += 1

# 2. Merge duplicate materials and sanitize EVERY material to clean glTF-2.0-compatible Principled BSDF!
mat_before = len(bpy.data.materials)
base_map = {}
for m in list(bpy.data.materials):
    base = m.name.split(".")[0] if "." in m.name and m.name.rsplit(".", 1)[1].isdigit() else m.name
    if base in bpy.data.materials and m.name != base:
        base_map[m] = bpy.data.materials[base]

for obj in bpy.data.objects:
    if obj.type == "MESH" and obj.data and obj.data.materials:
        for i, m in enumerate(obj.data.materials):
            if m in base_map:
                obj.data.materials[i] = base_map[m]

for m in list(bpy.data.materials):
    if m.users == 0:
        bpy.data.materials.remove(m)
mat_after = len(bpy.data.materials)

# Scanned PBR texture mapping for key architectural/ground materials (glTF supports UV -> Mapping -> Image Texture!)
SCANNED_PBR_MAP = {
    "road": ("asphalt_albedo.jpg", "asphalt_normal_gl.jpg", 1.35, 0.72),
    "walk": ("granite_paver_albedo.jpg", "granite_paver_normal_gl.jpg", 1.60, 0.65),
    "granite": ("granite_paver_albedo.jpg", "granite_paver_normal_gl.jpg", 1.40, 0.58),
    "redbrick": ("redbrick_albedo.jpg", "redbrick_normal_gl.jpg", 1.80, 0.68),
    "brick2": ("redbrick_albedo.jpg", "redbrick_normal_gl.jpg", 1.80, 0.68),
    "bark": ("bark_real_albedo.jpg", "bark_real_normal_gl.jpg", 2.20, 0.85),
    "plumBark": ("bark_real_albedo.jpg", "bark_real_normal_gl.jpg", 2.40, 0.82),
    "pearBark": ("bark_real_albedo.jpg", "bark_real_normal_gl.jpg", 2.50, 0.84),
    "hill_surface": ("hill_terrain_albedo.jpg", "hill_terrain_normal_gl.jpg", 0.35, 0.88),
    "rock": ("hill_terrain_albedo.jpg", "hill_terrain_normal_gl.jpg", 0.85, 0.85),
    "outer": ("hill_terrain_albedo.jpg", None, 0.28, 0.90),
}

def find_image_by_name(name_substr):
    for im in bpy.data.images:
        if name_substr in im.name:
            return im
    return None

def sanitize_material_for_gltf(m):
    """Replace unsupported procedural Blender nodes (ValToRGB/MixRGB/Brick/Noise) with clean glTF 2.0 PBR nodes."""
    if not m.use_nodes or not m.node_tree:
        return
    nt = m.node_tree
    old_bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if old_bsdf is None:
        return

    # Capture scalar properties & any existing image textures before rebuilding node tree
    rough_val = float(old_bsdf.inputs["Roughness"].default_value) if not old_bsdf.inputs["Roughness"].is_linked else 0.65
    metal_val = float(old_bsdf.inputs["Metallic"].default_value) if not old_bsdf.inputs["Metallic"].is_linked else 0.0
    emit_col = tuple(old_bsdf.inputs["Emission Color"].default_value) if "Emission Color" in old_bsdf.inputs else (0, 0, 0, 1)
    emit_str = float(old_bsdf.inputs["Emission Strength"].default_value) if ("Emission Strength" in old_bsdf.inputs and not old_bsdf.inputs["Emission Strength"].is_linked) else 0.0

    # Collect existing TEX_IMAGE nodes (for emblems, sprigs, etc.)
    img_nodes = [n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image is not None]
    diff_col = tuple(m.diffuse_color[:3]) + (1.0,)

    # Special case: explicit emblems (`emblem_hd`, `lib_emblem_bronze_gold`)
    if m.name in ("emblem_hd", "lib_emblem_bronze_gold"):
        alb_im = find_image_by_name("chnu_emblem_albedo" if m.name == "emblem_hd" else "chnu_library_emblem_albedo")
        if alb_im:
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            bsdf.inputs["Roughness"].default_value = 0.28
            bsdf.inputs["Metallic"].default_value = 0.15 if m.name == "emblem_hd" else 0.65
            tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = alb_im
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return

    # Special case: foliage alpha sprigs (`sprig_*`)
    if m.name.startswith("sprig_"):
        # Pick summer/evergreen RGBA texture
        pref = "sprig_conifer_evergreen_rgba"
        if "pear" in m.name:
            pref = "sprig_pear_summer_rgba"
        elif "purple_plum" in m.name:
            pref = "sprig_purple_plum_summer_rgba"
        elif "willow" in m.name:
            pref = "sprig_willow_summer_rgba"
        elif "plane" in m.name:
            pref = "sprig_plane_summer_rgba"
        sprig_im = find_image_by_name(pref) or (img_nodes[0].image if img_nodes else None)
        if sprig_im:
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            bsdf.inputs["Roughness"].default_value = 0.58
            bsdf.inputs["Metallic"].default_value = 0.0
            tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = sprig_im
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
            nt.links.new(tx.outputs["Alpha"], bsdf.inputs["Alpha"])
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
            if hasattr(m, "blend_method"):
                m.blend_method = "CLIP"
                m.alpha_threshold = 0.45
        return

    # Special case: Scanned PBR textures (asphalt, granite, redbrick, bark, terrain)
    if m.name in SCANNED_PBR_MAP:
        alb_name, nrm_name, uv_sc, rgh = SCANNED_PBR_MAP[m.name]
        alb_im = find_image_by_name(alb_name)
        nrm_im = find_image_by_name(nrm_name) if nrm_name else None
        if alb_im:
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            bsdf.inputs["Roughness"].default_value = rgh
            bsdf.inputs["Metallic"].default_value = 0.0
            uv_n = nt.nodes.new("ShaderNodeTexCoord")
            mp_n = nt.nodes.new("ShaderNodeMapping")
            mp_n.inputs["Scale"].default_value = (uv_sc, uv_sc, uv_sc)
            nt.links.new(uv_n.outputs["UV"], mp_n.outputs[0] if False else mp_n.inputs["Vector"])
            tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = alb_im
            nt.links.new(mp_n.outputs["Vector"], tx.inputs["Vector"])
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
            if nrm_im:
                nrm_im.colorspace_settings.name = "Non-Color"
                tx_n = nt.nodes.new("ShaderNodeTexImage"); tx_n.image = nrm_im
                nt.links.new(mp_n.outputs["Vector"], tx_n.inputs["Vector"])
                nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.55
                nt.links.new(tx_n.outputs["Color"], nm.inputs["Color"])
                nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
            return

    # All other architectural / sports / glass / water / ground materials: clean Principled BSDF with exact diffuse_color!
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    if m.name == "lake":
        bsdf.inputs["Base Color"].default_value = (0.025, 0.145, 0.140, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.08
        bsdf.inputs["Metallic"].default_value = 0.25
    elif m.name.startswith("g") and len(m.name) == 2 and m.name[1].isdigit():
        bsdf.inputs["Base Color"].default_value = diff_col
        bsdf.inputs["Roughness"].default_value = 0.07
        bsdf.inputs["Metallic"].default_value = 0.45
    elif m.name == "turf":
        bsdf.inputs["Base Color"].default_value = (0.14, 0.30, 0.08, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
    elif m.name == "hedge":
        bsdf.inputs["Base Color"].default_value = (0.07, 0.17, 0.04, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.85
    else:
        bsdf.inputs["Base Color"].default_value = diff_col
        bsdf.inputs["Roughness"].default_value = rough_val
        bsdf.inputs["Metallic"].default_value = metal_val

    if emit_str > 0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emit_col
        bsdf.inputs["Emission Strength"].default_value = min(1.5, emit_str * 0.4)

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

for m in bpy.data.materials:
    sanitize_material_for_gltf(m)

# 3. Downscale oversized textures to max 512px (1024px for emblem_hd) to keep GLB 15~32 MB!
resized_imgs = 0
for img in bpy.data.images:
    try:
        w, h = img.size[0], img.size[1]
        max_dim = 1024 if "emblem" in img.name else 512
        if w > max_dim or h > max_dim:
            scale = float(max_dim) / max(w, h)
            nw, nh = max(64, int(w * scale)), max(64, int(h * scale))
            img.scale(nw, nh)
            img.pack()
            resized_imgs += 1
    except Exception:
        pass

scatter_objs = [o for o in bpy.data.objects if "散布" in o.name]
print(f"[EXPORT_GLB] Removed {removed_objs} objs | Materials: {mat_before} -> {mat_after} | Resized imgs: {resized_imgs} | Scatter objs: {len(scatter_objs)}", flush=True)

def do_export(filepath: Path, img_fmt: str = "JPEG", img_quality: int = 75):
    kwargs = dict(
        filepath=str(filepath),
        export_format="GLB",
        use_visible=True,
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
        export_draco_position_quantization=14,
        export_draco_normal_quantization=10,
        export_draco_texcoord_quantization=10,
        export_image_format=img_fmt,
        export_image_quality=img_quality,
    )
    op_props = {p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties}
    filtered = {k: v for k, v in kwargs.items() if k in op_props}
    bpy.ops.export_scene.gltf(**filtered)
    return filepath.stat().st_size / (1024 * 1024)

# First attempt: keep everything including GN trees!
size_mb = do_export(OUT_GLB, img_fmt="AUTO", img_quality=76)
print(f"[EXPORT_GLB] Attempt 1 (with scatter, AUTO): {size_mb:.2f} MB", flush=True)

if size_mb > 38.0 and scatter_objs:
    # Hide only ultra-dense distant outer bush/mountain scatter if >38MB, keep campus avenues & core trees!
    for o in scatter_objs:
        if any(k in o.name for k in ("bush", "azalea")):
            o.hide_viewport = True
            o.hide_set(True)
    size_mb = do_export(OUT_GLB, img_fmt="AUTO", img_quality=72)
    print(f"[EXPORT_GLB] Attempt 2 (without dense bush scatter): {size_mb:.2f} MB", flush=True)

if size_mb > 38.0 and scatter_objs:
    for o in scatter_objs:
        o.hide_viewport = True
        o.hide_set(True)
    size_mb = do_export(OUT_GLB, img_fmt="AUTO", img_quality=72)
    print(f"[EXPORT_GLB] Attempt 3 (without GN scatter): {size_mb:.2f} MB", flush=True)

min_x = min_y = min_z = 1e9
max_x = max_y = max_z = -1e9
for o in bpy.data.objects:
    if o.type == "MESH" and not o.hide_viewport and not o.hide_get():
        for corner in o.bound_box:
            wc = o.matrix_world @ __import__("mathutils").Vector(corner)
            tx, ty, tz = wc.x, wc.z, -wc.y
            min_x, max_x = min(min_x, tx), max(max_x, tx)
            min_y, max_y = min(min_y, ty), max(max_y, ty)
            min_z, max_z = min(min_z, tz), max(max_z, tz)

print(f"[EXPORT_GLB] DONE: {OUT_GLB} ({size_mb:.2f} MB) | Three.js BBox X:[{min_x:.1f},{max_x:.1f}] Y:[{min_y:.1f},{max_y:.1f}] Z:[{min_z:.1f},{max_z:.1f}]", flush=True)
