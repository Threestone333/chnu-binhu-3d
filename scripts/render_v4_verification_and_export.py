"""
render_v4_verification_and_export.py
1. Opens `result/project/campus_master.blend` on NVIDIA GeForce RTX 3060 Ti (Cycles OptiX).
2. Renders Stage 2, 3, and 5 verification images into `result/previews/` (top view, 3 hills, fixed roads,
   south flagpole, gate pear trees spring/summer, Green Lake purple-leaf plums, and 3-sun-angle morning/noon/evening shadow tests).
3. Exports clean UV-mapped modular `.glb` assets into `result/model/{terrain,buildings,roads,vegetation}/`
   + `vegetation_instances.json` for direct 1:1 coordinate import into Unreal Engine 5.9!
"""
from pathlib import Path
import bpy, sys, json, math, random
from math import radians, sin, cos, atan2
from mathutils import Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPTS_DIR.parent
RESULT_DIR = PROJECT_DIR.parent
PREV_DIR = RESULT_DIR / "previews"
MODEL_DIR = RESULT_DIR / "model"
sys.path.insert(0, str(SCRIPTS_DIR))
from device_v3 import configure_rtx_3060_ti

for sub in ["terrain", "buildings", "roads", "vegetation"]:
    (MODEL_DIR / sub).mkdir(parents=True, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=str(PROJECT_DIR / "campus_master.blend"))
s = bpy.context.scene
configure_rtx_3060_ti(s, log_tag="v4_verify_and_export")

s.render.resolution_x = 1920
s.render.resolution_y = 1080
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.cycles.samples = 20
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.04
s.render.use_persistent_data = True

cams = {o.name: o for o in s.objects if o.type == "CAMERA"}

def render_view(cam_name, frame, out_rel):
    s.frame_set(frame)
    s.camera = cams[cam_name]
    out_p = PREV_DIR / out_rel
    out_p.parent.mkdir(parents=True, exist_ok=True)
    s.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print("RENDERED_PREVIEW:", out_rel, out_p.stat().st_size // 1024, "KB", flush=True)

# 1. Stage 1/2/5 Verification Renders
render_view("01 校园全景", 4, "campus_top_view.png")
render_view("33 图书馆后山坡(Library_Rear_Hill)", 4, "terrain_verification/library_rear_hill.png")
render_view("34 一期宿舍与后方大山体(Dormitory_Phase1_Mountain)", 4, "terrain_verification/dorm_phase1_mountain.png")
render_view("35 校园东侧山丘(Campus_East_Hill)", 4, "terrain_verification/campus_east_hill.png")
render_view("39 图书馆西侧学思路与文源楼", 4, "road_verification/xuesi_road_library_wenyuan.png")
render_view("40 文津楼西侧道路校核", 4, "road_verification/wenjin_west_road.png")
render_view("38 第二运动场南侧围栏内旗杆(B_288校核)", 4, "road_verification/stadium2_south_flagpole.png")
render_view("03 菜鸟驿站(校准)", 4, "road_verification/cainiao_station_roads.png")
render_view("36 南大门与门口梨树近景", 1, "vegetation_verification/south_gate_pear_spring_blossoms.png")
render_view("36 南大门与门口梨树近景", 4, "vegetation_verification/south_gate_pear_summer_foliage.png")
render_view("37 绿思湖与紫叶李林近景", 4, "vegetation_verification/green_lake_purple_plum.png")
render_view("25 绿思湖·日新亭、九曲桥、拱桥与雅园", 1, "vegetation_verification/season_1_spring_lake.png")
render_view("25 绿思湖·日新亭、九曲桥、拱桥与雅园", 4, "vegetation_verification/season_2_summer_lake.png")
render_view("25 绿思湖·日新亭、九曲桥、拱桥与雅园", 7, "vegetation_verification/season_3_autumn_lake.png")
render_view("25 绿思湖·日新亭、九曲桥、拱桥与雅园", 10, "vegetation_verification/season_4_winter_lake.png")

# 2. Stage 3 Three-Sun-Angle Shadow & Reflection Verification (Morning 08:00, Noon 12:15, Late Afternoon 17:15)
s.frame_set(4)
sun_obj = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")
sky_node = next(n for n in s.world.node_tree.nodes if n.type == "TEX_SKY")
orig_rot = sun_obj.rotation_euler.copy()
orig_energy = sun_obj.data.energy
orig_color = tuple(sun_obj.data.color)
orig_elev = sky_node.sun_elevation
orig_azim = sky_node.sun_rotation

for slug, elev_deg, azim_deg, energy, col_rgb in [
    ("sun_1_morning_0800", 24.0, 96.0, 5.8, (1.0, 0.91, 0.80)),
    ("sun_2_noon_1215", 68.0, 178.0, 8.2, (1.0, 0.98, 0.95)),
    ("sun_3_late_afternoon_1715", 16.5, 266.0, 4.9, (1.0, 0.78, 0.56)),
]:
    el = radians(elev_deg); az = radians(azim_deg)
    # Sun direction vector pointing toward sun in +X East, +Y North, +Z Up
    svec = Vector((cos(el) * sin(az), cos(el) * cos(az), sin(el))).normalized()
    sun_obj.rotation_euler = (-svec).to_track_quat("-Z", "Y").to_euler()
    sun_obj.data.energy = energy
    sun_obj.data.color = col_rgb
    sky_node.sun_elevation = el
    sky_node.sun_rotation = atan2(-svec.x, svec.y)
    s.camera = cams["02 图书馆正立面"]
    out_p = PREV_DIR / "lighting_verification" / f"{slug}_library_shadows.png"
    s.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print("RENDERED_SUN_ANGLE:", out_p.name, flush=True)

# Restore Summer daylight frame 4 state cleanly
sun_obj.rotation_euler = orig_rot
sun_obj.data.energy = orig_energy
sun_obj.data.color = orig_color
sky_node.sun_elevation = orig_elev
sky_node.sun_rotation = orig_azim
s.frame_set(4)

# ============================================================================
# 3. EXPORT MODULAR UV-MAPPED GLB ASSETS FOR UNREAL ENGINE 5.9 (Summer State Frame 4)
# ============================================================================
def export_objects_glb(objs, out_path):
    bpy.ops.object.select_all(action="DESELECT")
    valid = []
    for o in objs:
        if o and o.type == "MESH" and len(o.data.polygons) > 0:
            o.hide_set(False)
            o.hide_viewport = False
            o.select_set(True)
            valid.append(o)
    if not valid:
        print("SKIP_EMPTY_GLB:", out_path)
        return
    bpy.context.view_layer.objects.active = valid[0]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT",
        export_image_format="JPEG",
        export_jpeg_quality=88,
    )
    print(f"EXPORTED_GLB: {out_path.relative_to(MODEL_DIR)} ({out_path.stat().st_size // 1024} KB, {len(valid)} objs)", flush=True)

# A. Terrain GLBs (3 standalone hills + flat ground & lakes)
for hill_name in ["Library_Rear_Hill", "Dormitory_Phase1_Mountain", "Campus_East_Hill"]:
    ho = bpy.data.objects.get(hill_name)
    export_objects_glb([ho], MODEL_DIR / "terrain" / f"{hill_name}.glb")

ground_objs = [o for o in bpy.data.collections["Campus_Ground"].objects if o.type == "MESH" and not o.name.startswith("Terrain")]
lake_surface_objs = [o for o in bpy.data.collections["Green_Lake"].objects if "湖面" in o.name or "水面" in o.name]
export_objects_glb(ground_objs + lake_surface_objs, MODEL_DIR / "terrain" / "Campus_Ground_And_Lakes.glb")
outer_dem_obj = [o for o in bpy.data.collections["Campus_Ground"].objects if o.name.startswith("Terrain")]
export_objects_glb(outer_dem_obj, MODEL_DIR / "terrain" / "Outer_DEM_Skirt.glb")

# B. Road Network & Street Furniture GLB
road_objs = [o for o in bpy.data.collections["Campus_Roads"].all_objects if o.type == "MESH"]
lamp_meshes = [o for o in bpy.data.collections["Lighting"].all_objects if o.type == "MESH"]
export_objects_glb(road_objs + lamp_meshes, MODEL_DIR / "roads" / "Campus_Roads_And_Furniture.glb")

# C. Modular Building & Structure GLBs
bldg_groups = [
    ("South_Gate", bpy.data.collections["South_Gate"].all_objects),
    ("Southwest_Gate", bpy.data.collections["Southwest_Gate"].all_objects),
    ("North_Gate", bpy.data.collections["North_Gate"].all_objects),
    ("Library", bpy.data.collections["Library"].all_objects),
    ("Teaching_Buildings", bpy.data.collections["Teaching_Buildings"].all_objects),
    ("Campus_Buildings", bpy.data.collections["Campus_Buildings"].all_objects),
    ("Sports_Areas", bpy.data.collections["Sports_Areas"].all_objects),
    ("Parcel_Station", bpy.data.collections["Parcel_Station"].all_objects),
    ("Green_Lake_Structures", [o for o in bpy.data.collections["Green_Lake"].all_objects if "湖面" not in o.name and "水面" not in o.name]),
]
for gname, gobjs in bldg_groups:
    # Convert 3D text signage curves temporarily or include mesh objects; convert FONT curves to mesh copies so gate/building Chinese signs appear in UE5!
    temp_meshes = []
    mesh_list = []
    for o in gobjs:
        if o.type == "MESH":
            mesh_list.append(o)
        elif o.type == "CURVE":
            deps = bpy.context.evaluated_depsgraph_get()
            eval_o = o.evaluated_get(deps)
            me_c = bpy.data.meshes.new_from_object(eval_o)
            tmp_o = bpy.data.objects.new(o.name + "_MeshTmp", me_c)
            tmp_o.matrix_world = o.matrix_world.copy()
            s.collection.objects.link(tmp_o)
            temp_meshes.append(tmp_o)
            mesh_list.append(tmp_o)
    export_objects_glb(mesh_list, MODEL_DIR / "buildings" / f"{gname}.glb")
    for tmp_o in temp_meshes:
        me_tmp = tmp_o.data
        bpy.data.objects.remove(tmp_o, do_unlink=True)
        bpy.data.meshes.remove(me_tmp)

# D. Export Individual Photorealistic Botanical Tree Species GLBs (with PNG alpha-cutout sprigs preserved!) + Instance Transform Table!
tpl_col = bpy.data.collections.get("植被母本 · Geometry Nodes")
species_list = ["pear", "purple_plum", "plane", "plane2", "poplar", "willow", "metasequoia", "pine", "bush", "azalea"]
for sp in species_list:
    tr = bpy.data.objects.get(f"{sp} · 枝干")
    cn = bpy.data.objects.get(f"{sp} · 树冠")
    objs_sp = [x for x in (tr, cn) if x is not None]
    if not objs_sp:
        continue
    for x in objs_sp:
        x.hide_render = False
        x.hide_set(False)
    bpy.ops.object.select_all(action="DESELECT")
    for x in objs_sp:
        x.select_set(True)
    bpy.context.view_layer.objects.active = objs_sp[0]
    out_sp = MODEL_DIR / "vegetation" / f"Tree_{sp}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out_sp),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT",
        export_image_format="AUTO",  # preserves RGBA PNG alpha channel on leaf sprigs!
    )
    print(f"EXPORTED_TREE_GLB: Tree_{sp}.glb ({out_sp.stat().st_size // 1024} KB)", flush=True)

# Save exact 3D vegetation instance list (x, y, z, scale, yaw_deg) for UE 5.9 HISM instancing!
D_geo = json.loads((SCRIPTS_DIR / "geo_v4.json").read_text(encoding="utf8"))
rng_inst = random.Random(20261224)
veg_instances = {}
for sp, pts in D_geo["plants"].items():
    veg_instances[sp] = [
        [round(p[0], 2), round(p[1], 2), round((p[3] if len(p) > 3 else 0.0) - 0.03, 2),
         round(p[2] * 1.05, 3), round(rng_inst.uniform(0.0, 360.0), 1)]
        for p in pts
    ]
(MODEL_DIR / "vegetation" / "vegetation_instances.json").write_text(json.dumps(veg_instances), encoding="utf8")
print("SAVED vegetation_instances.json, species count:", len(veg_instances))
