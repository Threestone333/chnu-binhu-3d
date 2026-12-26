"""
export_web_glb_v5.py - Export lightweight Draco-compressed GLB for Three.js web viewer.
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

# 1. Remove cameras, lights, survey references, and template/hidden character objects
REMOVE_COLLECTIONS = {"Survey_Reference", "植被母本 · Geometry Nodes", "Cameras", "Lights"}
removed_objs = 0
for obj in list(bpy.data.objects):
    col_names = {c.name for c in obj.users_collection}
    is_season = any(k in obj.name for k in ("春季专属", "夏季专属", "秋季专属", "冬季专属"))
    if is_season:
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
        or any(k in obj.name for k in ("行人", "学生", "Character", "Person", "Rig", "Survey", "Ref_"))
    )
    if should_remove:
        bpy.data.objects.remove(obj, do_unlink=True)
        removed_objs += 1

# 2. Merge duplicate materials (e.g., Mat.001 -> Mat) and deduplicate identical Principled materials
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

# 3. Downscale oversized textures to max 1024px to keep GLB lightweight
resized_imgs = 0
for img in bpy.data.images:
    try:
        w, h = img.size[0], img.size[1]
        if w > 1024 or h > 1024:
            scale = 1024.0 / max(w, h)
            nw, nh = max(64, int(w * scale)), max(64, int(h * scale))
            img.scale(nw, nh)
            img.pack()
            resized_imgs += 1
    except Exception:
        pass

# 4. Inspect scatter objects (Geometry Nodes) and cap density if huge
scatter_objs = [o for o in bpy.data.objects if "散布" in o.name]
print(f"[EXPORT_GLB] Removed {removed_objs} objects | Materials: {mat_before} -> {mat_after} | Resized imgs: {resized_imgs} | Scatter objs: {len(scatter_objs)}", flush=True)

def do_export(filepath: Path, img_fmt: str = "WEBP", img_quality: int = 75):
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
    # Filter kwargs to those supported by current Blender glTF exporter
    op_props = {p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties}
    filtered = {k: v for k, v in kwargs.items() if k in op_props}
    bpy.ops.export_scene.gltf(**filtered)
    return filepath.stat().st_size / (1024 * 1024)

# First attempt: keep everything visible (use standard glTF 2.0 JPEG to avoid EXT_texture_webp loader bug)
size_mb = do_export(OUT_GLB, img_fmt="JPEG", img_quality=78)
print(f"[EXPORT_GLB] Attempt 1 (with scatter, JPEG): {size_mb:.2f} MB", flush=True)

# If over 38 MB, hide ultra-dense Geometry Nodes scatter layers and re-export
if size_mb > 38.0 and scatter_objs:
    for o in scatter_objs:
        o.hide_viewport = True
        o.hide_set(True)
    size_mb = do_export(OUT_GLB, img_fmt="JPEG", img_quality=72)
    print(f"[EXPORT_GLB] Attempt 2 (without dense GN scatter, JPEG): {size_mb:.2f} MB", flush=True)

# If still over 38 MB, downscale images to 512px and re-export with JPEG
if size_mb > 38.0:
    for img in bpy.data.images:
        try:
            w, h = img.size[0], img.size[1]
            if w > 512 or h > 512:
                scale = 512.0 / max(w, h)
                img.scale(max(64, int(w * scale)), max(64, int(h * scale)))
                img.pack()
        except Exception:
            pass
    size_mb = do_export(OUT_GLB, img_fmt="JPEG", img_quality=65)
    print(f"[EXPORT_GLB] Attempt 3 (512px JPEG): {size_mb:.2f} MB", flush=True)

# Print bounding box of exported visible meshes in Three.js Y-up coords (X, Z, -Y)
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
