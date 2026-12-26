"""
build_v5_mcp.py - Master 1:1 Blender 5.3 MCP Scene Builder (CHNU Binhu Campus v5)
Runs directly inside live Blender 5.3.1 via Blender MCP (`execute_blender_code`).

Strictly enforces:
- NVIDIA GeForce RTX 3060 Ti Cycles GPU Compute (OPTIX raytracing + OPTIX GPU Denoising; iGPU & CPU disabled)
- 1:1 fixes across ①正大门, ②西南门(无校名), ③图书馆与西向红砖四坡顶行政楼, ④绿思湖仅折桥/无直桥/无亭,
  ⑤一期食堂(澡堂/医务室/超市清晰3D标签), ⑥二期建筑群(红顶幼儿园/合院二期食堂/平顶高层公寓), ⑦西侧山体(无湖有山+裸岩山林),
  ⑧快递站(菜鸟驿站+斜向海川路+图书馆后山坡), 1:1全校道路+最外围完整围栏, 全校彻底零长椅!
- Featured dynamic assets: 4 animated Campus Kittens (橘猫/三花/奶牛猫/狸花猫) + Shared-Bicycle Student Rider starting outside Main South Gate
- Cinematic 4-season Nishita Physical Sky + Volumetric Atmospheric Mist + Dappled Leaf Shadows + Real Water/Glass Reflections
"""
from pathlib import Path
import bpy, sys, os, json, math, random, importlib
from math import pi, cos, sin, radians, sqrt, atan2, hypot
from mathutils import Vector, Matrix


def build_complete_v5_scene():
    SCRIPTS_DIR = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd() / 'scripts'
    PROJECT_DIR = SCRIPTS_DIR.parent
    RESULT_DIR = PROJECT_DIR.parent
    TEX_DIR = RESULT_DIR / 'model' / 'textures'
    MODEL_DIR = RESULT_DIR / 'model'
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))

    import scene_parts_v5
    import cats_and_cyclist_v5
    importlib.reload(scene_parts_v5)
    importlib.reload(cats_and_cyclist_v5)

    D = json.loads((SCRIPTS_DIR / 'geo_v5.json').read_text(encoding='utf8'))
    rng = random.Random(9473)
    ran = rng.uniform

    # Clean existing scene objects/data in live Blender without breaking active MCP timer/window context!
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for col_old in list(bpy.data.collections):
        bpy.data.collections.remove(col_old)
    bpy.data.orphans_purge(do_recursive=True)

    s = bpy.context.scene
    s.name = '淮北师范大学 · 滨湖校区 | 1:1高精度四季数字孪生 v5'
    s.unit_settings.system = 'METRIC'
    s.unit_settings.scale_length = 1.0

    # 1. Strictly Lock Cycles to NVIDIA GeForce RTX 3060 Ti (OPTIX -> CUDA fallback; CPU & iGPU OFF!)
    s.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    chosen_backend = None
    for backend in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            found = False
            for dev in prefs.devices:
                use_it = ('3060' in dev.name) and (dev.type == backend)
                dev.use = bool(use_it)
                if use_it:
                    found = True
            if found:
                chosen_backend = backend
                break
        except Exception:
            pass
    assert chosen_backend in ('OPTIX', 'CUDA'), f"RTX 3060 Ti not detected! Backend={chosen_backend}"
    s.cycles.device = 'GPU'
    s.cycles.use_denoising = True
    if hasattr(s.cycles, 'denoiser'):
        try:
            s.cycles.denoiser = 'OPTIX' if chosen_backend == 'OPTIX' else 'OPENIMAGEDENOISE'
        except Exception:
            pass
    if hasattr(s.cycles, 'denoising_use_gpu'):
        s.cycles.denoising_use_gpu = True

    C = {}
    def col(k, parent=None):
        if k not in C:
            c = C[k] = bpy.data.collections.new(k)
            (C[parent] if parent else s.collection).children.link(c)
        return C[k]

    for k in (
        'Campus_Ground Campus_Terrain Campus_Roads Campus_Buildings Library Teaching_Buildings '
        'South_Gate Southwest_Gate North_Gate Campus_Vegetation Green_Lake '
        'Sports_Areas Parcel_Station Season_Spring Season_Summer Season_Autumn Season_Winter '
        'Campus_Kittens Shared_Bike_Rider Lighting Cameras Survey_Reference'
    ).split():
        col(k)

    def obj(name, data, c, loc=(0, 0, 0)):
        o = bpy.data.objects.new(name, data)
        (col(c) if isinstance(c, str) else c).objects.link(o)
        o.location = loc
        return o

    # Import Copernicus GLO-30 DEM outer terrain skirt
    before_imp = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SCRIPTS_DIR / 'base.glb'))
    terrain = None
    for o in [x for x in bpy.data.objects if x not in before_imp]:
        if o.name.startswith('Terrain'):
            for uc in list(o.users_collection):
                uc.objects.unlink(o)
            C['Campus_Ground'].objects.link(o)
            terrain = o
            for v in o.data.vertices:
                x, y, z = v.co
                in_flat_core = (-822 <= x <= 775 and -330 <= y <= 605) and not (x < -215 and y > 140) and not (x > 520 and y < 140)
                v.co.z = -0.46 if in_flat_core else max(-0.46, z)
        else:
            bpy.data.objects.remove(o, do_unlink=True)

    def clr(t):
        return tuple(((int(t[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in [0, 2, 4]) + (1,)

    SEASON_START_FRAMES = [
        (1, 0, 0), (2, 0, 1), (3, 0, 2),
        (4, 1, 0), (5, 1, 1), (6, 1, 2),
        (7, 2, 0), (8, 2, 1), (9, 2, 2),
        (10, 3, 0), (11, 3, 1), (12, 3, 2),
    ]
    # Smooth Continuous 4-Season Transition Windows across V6 30.0s Slow Drone Film (Frames 101..1000 = 900 frames @ 30fps):
    #   Every adjacent season pair has an 85-frame (~2.83s, within 2.5~3.0s) continuous Bezier/sinusoidal overlap transition!
    #   - Spring (101..225) --85f smooth overlap--> Summer (310..445) --85f smooth overlap-->
    #     Autumn & Golden Hour (530..755) --85f smooth overlap--> Winter Dusk & Snow (840..1000)
    SMOOTH_SEASON_CURVE = [
        (101, 0), (225, 0),
        (310, 1), (445, 1),
        (530, 2), (755, 2),
        (840, 3), (1000, 3),
    ]

    def apply_smooth_after_100(id_data):
        """Keeps static audit frames 1..12 CONSTANT, while making drone animation frames >=101 smooth BEZIER!"""
        ad = getattr(id_data, 'animation_data', None)
        if not ad or not ad.action:
            return
        fcurves = getattr(ad.action, 'fcurves', None)
        all_fcs = []
        if fcurves is None and hasattr(ad.action, 'layers'):
            for lay in ad.action.layers:
                for st in getattr(lay, 'strips', []):
                    for cb in getattr(st, 'channelbags', []):
                        all_fcs.extend(cb.fcurves)
        elif fcurves:
            all_fcs.extend(fcurves)
        for fc in all_fcs:
            for kp in fc.keyframe_points:
                if kp.co.x < 95:
                    kp.interpolation = 'CONSTANT'
                else:
                    kp.interpolation = 'BEZIER'
                    kp.handle_left_type = 'AUTO_CLAMPED'
                    kp.handle_right_type = 'AUTO_CLAMPED'

    def anim_season(target, attr, vals_4, owner=None):
        is_bool = isinstance(vals_4[0], bool)
        for fr, s_idx, _ in SEASON_START_FRAMES:
            setattr(target, attr, vals_4[s_idx])
            target.keyframe_insert(data_path=attr, frame=fr)
        for fr, s_idx in SMOOTH_SEASON_CURVE:
            setattr(target, attr, vals_4[s_idx])
            target.keyframe_insert(data_path=attr, frame=fr)
        if is_bool:
            # Boolean properties cannot interpolate smoothly; handled via continuous scale/shader blend instead!
            pass
        apply_smooth_after_100(owner or getattr(target, 'id_data', None))

    def anim_season_tod(target, attr, fn_s_tod, owner=None):
        for fr, s_idx, t_idx in SEASON_START_FRAMES:
            setattr(target, attr, fn_s_tod(s_idx, t_idx))
            target.keyframe_insert(data_path=attr, frame=fr)
        # Smoothly ramp up streetlamp & interior window warm glow during Golden Hour -> Winter Dusk (frames 660..1000)!
        tod_curve = [
            (101, fn_s_tod(0, 0)),
            (580, fn_s_tod(1, 0)),
            (715, fn_s_tod(2, 1) * 0.42),
            (850, fn_s_tod(3, 1) * 0.88),
            (1000, fn_s_tod(3, 2) * 0.78),
        ]
        for fr, val in tod_curve:
            setattr(target, attr, val)
            target.keyframe_insert(data_path=attr, frame=fr)
        apply_smooth_after_100(owner or getattr(target, 'id_data', None))

    M = {}
    night_sockets = []

    def get_bsdf(nt):
        return next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def mat(k, c, r=.64, metal=0, grain=0, emit=0):
        m = bpy.data.materials.new(k)
        M[k] = m
        m.use_nodes = True
        m.diffuse_color = clr(c)
        nt = m.node_tree
        N = nt.nodes.new; link = nt.links.new
        b = get_bsdf(nt)
        b.inputs['Base Color'].default_value = clr(c)
        b.inputs['Roughness'].default_value = r
        b.inputs['Metallic'].default_value = metal
        if grain:
            tc = N('ShaderNodeTexCoord'); tc.location = (-1050, 0)
            a = N('ShaderNodeTexNoise'); a.location = (-840, 0)
            a.inputs['Scale'].default_value = grain
            a.inputs['Detail'].default_value = 4.5
            a.inputs['Roughness'].default_value = .66
            link(tc.outputs['Object'], a.inputs[0])
            mix = N('ShaderNodeValToRGB'); mix.location = (-560, 230)
            for e, t in zip(mix.color_ramp.elements, [.48, 1.30]):
                e.color = tuple(min(1.0, v * t) for v in clr(c)[:3]) + (1,)
            link(a.outputs[0], mix.inputs[0])
            link(mix.outputs[0], b.inputs['Base Color'])
            bump = N('ShaderNodeBump'); bump.location = (-370, -120)
            bump.inputs['Strength'].default_value = .22 if k != 'lake' else .42
            bump.inputs['Distance'].default_value = .07 / grain
            link(a.outputs[0], bump.inputs['Height'])
            link(bump.outputs[0], b.inputs['Normal'])
        if emit:
            b.inputs['Emission Color'].default_value = clr('ffdb9c' if k != 'light' else 'ffedc6')
            night_sockets.append((b.inputs['Emission Strength'], emit, nt))
        return m

    for k, c, g in [
        ('turf', '779850', .14), ('rock', '8b7e70', 3.4), ('bark', '543f30', 4.0),
        ('hedge', '45642d', 5.0), ('redbrick', '964e38', 3.4), ('brick2', 'a65942', 3.0),
        ('rose', 'b58f7f', 1.6), ('cream', 'ebe3d3', 2.0), ('sand', 'd3ba9a', 2.0),
        ('paint', 'f1f0e8', 0), ('granite', 'aca9a1', 2.0), ('stone', '5f5552', 1.6),
        ('road', '484d52', 5.2), ('walk', 'bebbb4', 2.0), ('wood', 'a47447', 4.0),
        ('box', 'bd915d', 0), ('tiles', '3d4b59', 3.0), ('grass', '478d4c', .6),
        ('stripe', '559b5b', .6), ('rubber', 'b55742', 6.0), ('blue', '2f86c2', 6.0),
        ('court', '3f8f86', 6.0), ('key', '2e6586', 4.0), ('autumn', 'd8ac66', .4),
        ('coal', '242930', 0), ('line', 'f4f0e4', 0), ('yellow', 'f2be3e', 0),
        ('flag', 'c23028', 1.8), ('jade', '13523e', 0),
    ]:
        mat(k, c, grain=g)

    for k, c, r, mt in [
        ('steel', '495558', .29, .68), ('edge', 'd2d4d0', .26, .52),
        ('gold', 'ddb057', .25, .66), ('link', '17554e', .43, .45),
        ('bronze', '5c4231', .33, .60), ('rim', 'df5824', .30, .38),
    ]:
        mat(k, c, r, mt)

    for j, c in enumerate(['425966', '607a82', '364c5a', '768991', '263d47', '586e79']):
        # Physical architectural curtain-wall glass with authentic Fresnel reflection + subtle refraction!
        b = get_bsdf(mat('g' + str(j), c, .042, .38, emit=[1.15, 0, .48, 2.2, 0, .28][j]).node_tree)
        if 'IOR' in b.inputs:
            b.inputs['IOR'].default_value = 1.52
        if 'Transmission Weight' in b.inputs:
            b.inputs['Transmission Weight'].default_value = .28
        if 'Coat Weight' in b.inputs:
            b.inputs['Coat Weight'].default_value = .92
        if 'Coat Roughness' in b.inputs:
            b.inputs['Coat Roughness'].default_value = .022

    mat('light', 'fff8dd', .32, emit=10)
    lake_m = mat('lake', '245958', .036, .22, 2.4)
    lake_b = get_bsdf(lake_m.node_tree)
    if 'IOR' in lake_b.inputs:
        lake_b.inputs['IOR'].default_value = 1.333
    if 'Transmission Weight' in lake_b.inputs:
        lake_b.inputs['Transmission Weight'].default_value = .22
    if 'Coat Weight' in lake_b.inputs:
        lake_b.inputs['Coat Weight'].default_value = .95
    if 'Coat Roughness' in lake_b.inputs:
        lake_b.inputs['Coat Roughness'].default_value = .018
    mat('outer', '758653', .92, 0, .09)
    mat('snow', 'eff4f8', .74, 0, 1.8)
    mat('rapeseed', 'f5c722', .58, 0, 1.5)
    mat('lotusLeaf', '3a783e', .48, 0, 1.2)
    mat('lotusPink', 'f49ab0', .44, 0, 0)
    mat('fallGold', 'e29c2c', .68, 0, .8)
    mat('fallRed', 'c44a27', .68, 0, .8)

    for name in ('turf', 'hedge', 'outer', 'grass', 'stripe', 'court', 'blue', 'rubber', 'snow'):
        b = get_bsdf(M[name].node_tree)
        if 'Specular IOR Level' in b.inputs:
            b.inputs['Specular IOR Level'].default_value = .14

    if terrain:
        terrain.data.materials.clear()
        terrain.data.materials.append(M['outer'])
        for poly in terrain.data.polygons:
            poly.use_smooth = True

    # Procedural masonry & granite joint relief
    for k, w, d, step in [('rose', 1.28, .72, .009), ('redbrick', .31, .107, .006), ('brick2', .31, .107, .006), ('walk', 1.1, .65, .009), ('sand', 1.04, .63, .009)]:
        m = M[k]; nt = m.node_tree; N = nt.nodes.new; ln = nt.links.new
        ramp = next(z for z in nt.nodes if z.type == 'VALTORGB')
        coord = next(z for z in nt.nodes if z.type == 'TEX_COORD')
        vec = N('ShaderNodeVectorRotate'); vec.rotation_type = 'X_AXIS'
        vec.inputs['Angle'].default_value = pi / 2 if k != 'walk' else 0
        ln(coord.outputs['Object'], vec.inputs['Vector'])
        brick = N('ShaderNodeTexBrick')
        brick.offset = .5 if 'brick' in k else 0
        brick.inputs['Scale'].default_value = 1
        brick.inputs['Mortar Size'].default_value = step
        brick.inputs['Brick Width'].default_value = w
        brick.inputs['Row Height'].default_value = d
        ln(vec.outputs[0], brick.inputs['Vector'])
        brick.inputs['Color1'].default_value = (.84, .84, .84, 1)
        brick.inputs['Color2'].default_value = (1, 1, 1, 1)
        brick.inputs['Mortar'].default_value = (.45, .44, .43, 1)
        mix = N('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = .74
        ln(ramp.outputs[0], mix.inputs[1]); ln(brick.outputs[0], mix.inputs[2])
        b = get_bsdf(nt); ln(mix.outputs[0], b.inputs['Base Color'])
        bump = next(z for z in nt.nodes if z.type == 'BUMP')
        bump2 = N('ShaderNodeBump')
        bump2.inputs['Strength'].default_value = .29; bump2.inputs['Distance'].default_value = .022; bump2.invert = True
        ln(brick.outputs['Fac'], bump2.inputs['Height']); ln(bump.outputs[0], bump2.inputs['Normal']); ln(bump2.outputs[0], b.inputs['Normal'])

    for k, hx, rough, g in [
        ('sail', 'f8f7f0', .48, 1.5), ('seatBlue', '5d7d92', .52, 0), ('seatCoral', 'b06454', .52, 0),
        ('skytrack', '72b2cc', .64, 4), ('lime', '92b64b', .77, .38), ('deep', '416a38', .79, .38),
        ('gardenPath', 'e2d3b8', .82, 2), ('porphyry', '9e6b58', .58, 2.3), ('azure', '184f86', .40, .35),
    ]:
        mat(k, hx, rough, grain=g)

    def attach_scanned_pbr(mat_key, prefix, uv_scale=1.0, normal_strength=0.55, blend_albedo=0.38):
        albedo_p = TEX_DIR / f'{prefix}_albedo.jpg'
        norm_p = TEX_DIR / f'{prefix}_normal_gl.jpg'
        rough_p = TEX_DIR / f'{prefix}_roughness.jpg'
        if not (albedo_p.exists() and norm_p.exists()):
            return
        m = M[mat_key]
        nt = m.node_tree; N = nt.nodes.new; ln = nt.links.new
        bsdf = get_bsdf(nt)
        uv_n = N('ShaderNodeTexCoord')
        mp_n = N('ShaderNodeMapping')
        mp_n.inputs['Scale'].default_value = (uv_scale, uv_scale, uv_scale)
        ln(uv_n.outputs['UV'], mp_n.inputs['Vector'])
        if blend_albedo > 0:
            im_alb = bpy.data.images.load(str(albedo_p), check_existing=True)
            tx_alb = N('ShaderNodeTexImage'); tx_alb.image = im_alb
            ln(mp_n.outputs['Vector'], tx_alb.inputs['Vector'])
            old_sock = bsdf.inputs['Base Color'].links[0].from_socket if bsdf.inputs['Base Color'].is_linked else None
            mix_c = N('ShaderNodeMixRGB'); mix_c.blend_type = 'MULTIPLY' if old_sock else 'MIX'
            mix_c.inputs[0].default_value = blend_albedo
            if old_sock:
                ln(old_sock, mix_c.inputs[1]); ln(tx_alb.outputs['Color'], mix_c.inputs[2])
            else:
                mix_c.inputs[1].default_value = bsdf.inputs['Base Color'].default_value
                ln(tx_alb.outputs['Color'], mix_c.inputs[2])
            ln(mix_c.outputs['Color'], bsdf.inputs['Base Color'])
        im_nrm = bpy.data.images.load(str(norm_p), check_existing=True)
        im_nrm.colorspace_settings.name = 'Non-Color'
        tx_nrm = N('ShaderNodeTexImage'); tx_nrm.image = im_nrm
        ln(mp_n.outputs['Vector'], tx_nrm.inputs['Vector'])
        nrm_map = N('ShaderNodeNormalMap'); nrm_map.inputs['Strength'].default_value = normal_strength
        ln(tx_nrm.outputs['Color'], nrm_map.inputs['Color'])
        ln(nrm_map.outputs['Normal'], bsdf.inputs['Normal'])
        if rough_p.exists():
            im_rgh = bpy.data.images.load(str(rough_p), check_existing=True)
            im_rgh.colorspace_settings.name = 'Non-Color'
            tx_rgh = N('ShaderNodeTexImage'); tx_rgh.image = im_rgh
            ln(mp_n.outputs['Vector'], tx_rgh.inputs['Vector'])
            ln(tx_rgh.outputs['Color'], bsdf.inputs['Roughness'])

    # Seasonal ground & hillside materials with progressive Winter mountain snow blanket!
    mat('hill_surface', '58783a', .88, 0, .24)
    hill_nt = M['hill_surface'].node_tree
    hill_ramp = next(u for u in hill_nt.nodes if u.type == 'VALTORGB')
    for e_h, mult_h in zip(hill_ramp.color_ramp.elements, [.54, 1.22]):
        anim_season(e_h, 'color', [tuple(min(1.0, v * mult_h) for v in clr(c)[:3]) + (1,) for c in ['78a44a', '4d7434', '9c7d42', '8f99a3']], owner=hill_nt)

    for ground_k, seasonal_hexes in [
        ('turf', ['8fb354', '6e9348', 'b49b4e', '9a947b']),
        ('outer', ['849e5d', '708951', '9d8b5b', '8f8c7a']),
        ('hedge', ['5c8236', '42612b', '6d602d', '455636']),
    ]:
        nt = M[ground_k].node_tree
        ramp = next(u for u in nt.nodes if u.type == 'VALTORGB')
        for e, mult in zip(ramp.color_ramp.elements, [.52, 1.26]):
            anim_season(e, 'color', [tuple(min(1.0, v * mult) for v in clr(c)[:3]) + (1,) for c in seasonal_hexes], owner=nt)
        if ground_k in ('turf', 'outer'):
            N = nt.nodes.new; ln = nt.links.new
            bsdf = get_bsdf(nt)
            tc = next(u for u in nt.nodes if u.type == 'TEX_COORD')
            sn_noise = N('ShaderNodeTexNoise')
            sn_noise.inputs['Scale'].default_value = 0.085 if ground_k == 'turf' else 0.025
            sn_noise.inputs['Detail'].default_value = 6.0
            ln(tc.outputs['Object'], sn_noise.inputs['Vector'])
            sn_ramp = N('ShaderNodeValToRGB')
            sn_ramp.color_ramp.elements[0].position = 0.27; sn_ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
            sn_ramp.color_ramp.elements[1].position = 0.56; sn_ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
            ln(sn_noise.outputs['Fac'], sn_ramp.inputs['Fac'])
            sn_amt = N('ShaderNodeMath'); sn_amt.operation = 'MULTIPLY'
            ln(sn_ramp.outputs['Color'], sn_amt.inputs[0])
            anim_season(sn_amt.inputs[1], 'default_value', [0.0, 0.0, 0.0, 0.88 if ground_k == 'turf' else 0.78], owner=nt)
            sn_mix = N('ShaderNodeMixRGB')
            sn_mix.inputs[2].default_value = clr('edf2f7')
            ln(sn_amt.outputs['Value'], sn_mix.inputs[0])
            ln(ramp.outputs['Color'], sn_mix.inputs[1])
            ln(sn_mix.outputs['Color'], bsdf.inputs['Base Color'])

    lake_nt = M['lake'].node_tree
    lake_ramp = next(u for u in lake_nt.nodes if u.type == 'VALTORGB')
    for e, mult in zip(lake_ramp.color_ramp.elements, [.55, 1.25]):
        anim_season(e, 'color', [tuple(min(1.0, v * mult) for v in clr(c)[:3]) + (1,) for c in ['36726d', '2a615c', '355f68', '6d8898']], owner=lake_nt)
    anim_season(get_bsdf(lake_nt).inputs['Roughness'], 'default_value', [0.10, 0.09, 0.11, 0.06], owner=lake_nt)
    anim_season(get_bsdf(M['road'].node_tree).inputs['Roughness'], 'default_value', [0.64, 0.66, 0.63, 0.45], owner=M['road'].node_tree)

    attach_scanned_pbr('road', 'asphalt', uv_scale=1.35, normal_strength=0.65, blend_albedo=0.45)
    attach_scanned_pbr('walk', 'granite_paver', uv_scale=1.60, normal_strength=0.45, blend_albedo=0.35)
    attach_scanned_pbr('granite', 'granite_paver', uv_scale=1.40, normal_strength=0.38, blend_albedo=0.28)
    attach_scanned_pbr('redbrick', 'redbrick', uv_scale=1.80, normal_strength=0.58, blend_albedo=0.42)
    attach_scanned_pbr('brick2', 'redbrick', uv_scale=1.80, normal_strength=0.52, blend_albedo=0.36)
    attach_scanned_pbr('bark', 'bark_real', uv_scale=2.20, normal_strength=0.85, blend_albedo=0.55)
    attach_scanned_pbr('hill_surface', 'hill_terrain', uv_scale=0.35, normal_strength=0.82, blend_albedo=0.52)
    # Layer progressive Winter snow cover AFTER scanned PBR albedo on `hill_surface` so mountains genuinely blanket in snow!
    do_hill_snow = True
    if do_hill_snow:
        N_h = hill_nt.nodes.new; ln_h = hill_nt.links.new
        bsdf_h = get_bsdf(hill_nt)
        base_col_src = bsdf_h.inputs['Base Color'].links[0].from_socket if bsdf_h.inputs['Base Color'].is_linked else hill_ramp.outputs['Color']
        tc_h = next(u for u in hill_nt.nodes if u.type == 'TEX_COORD')
        sn_nh = N_h('ShaderNodeTexNoise')
        sn_nh.inputs['Scale'].default_value = 0.032
        sn_nh.inputs['Detail'].default_value = 6.5
        ln_h(tc_h.outputs['Object'], sn_nh.inputs['Vector'])
        sn_rh = N_h('ShaderNodeValToRGB')
        sn_rh.color_ramp.elements[0].position = 0.22; sn_rh.color_ramp.elements[0].color = (0, 0, 0, 1)
        sn_rh.color_ramp.elements[1].position = 0.54; sn_rh.color_ramp.elements[1].color = (1, 1, 1, 1)
        ln_h(sn_nh.outputs['Fac'], sn_rh.inputs['Fac'])
        sn_mh = N_h('ShaderNodeMath'); sn_mh.operation = 'MULTIPLY'
        ln_h(sn_rh.outputs['Color'], sn_mh.inputs[0])
        anim_season(sn_mh.inputs[1], 'default_value', [0.0, 0.0, 0.0, 0.90], owner=hill_nt)
        sn_mixh = N_h('ShaderNodeMixRGB')
        sn_mixh.inputs[2].default_value = clr('eef4f9')
        ln_h(sn_mh.outputs['Value'], sn_mixh.inputs[0])
        ln_h(base_col_src, sn_mixh.inputs[1])
        ln_h(sn_mixh.outputs['Color'], bsdf_h.inputs['Base Color'])
    attach_scanned_pbr('rock', 'hill_terrain', uv_scale=0.85, normal_strength=0.92, blend_albedo=0.45)
    attach_scanned_pbr('outer', 'hill_terrain', uv_scale=0.28, normal_strength=0.65, blend_albedo=0.40)

    def gl():
        return 'g' + str(rng.randrange(6))

    class Batch:
        def __init__(self):
            self.v = []; self.f = []; self.m = []; self.keys = {}; self.uv_flat = []
        def put(self, m, v, f=None, uvs=None):
            j = len(self.v)
            v_list = [tuple(pt) for pt in v]
            self.v.extend(v_list)
            if f is None:
                f = [tuple(range(len(v_list)))]
            for fi, face in enumerate(f):
                face_t = tuple(j + i for i in face)
                self.f.append(face_t)
                if uvs is not None:
                    f_uv = uvs if isinstance(uvs[0], (tuple, list)) and len(uvs) == len(face) else uvs[fi]
                    for u_c, v_c in f_uv:
                        self.uv_flat.extend((float(u_c), float(v_c)))
                else:
                    p0, p1, p2 = self.v[face_t[0]], self.v[face_t[1]], self.v[face_t[2]]
                    ax, ay, az = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
                    bx_v, by_v, bz_v = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
                    nx, ny, nz = abs(ay * bz_v - az * by_v), abs(az * bx_v - ax * bz_v), abs(ax * by_v - ay * bx_v)
                    if nz >= nx and nz >= ny:
                        for idx_v in face_t:
                            pv = self.v[idx_v]; self.uv_flat.extend((pv[0] * 0.22, pv[1] * 0.22))
                    elif nx >= ny:
                        for idx_v in face_t:
                            pv = self.v[idx_v]; self.uv_flat.extend((pv[1] * 0.32, pv[2] * 0.32))
                    else:
                        for idx_v in face_t:
                            pv = self.v[idx_v]; self.uv_flat.extend((pv[0] * 0.32, pv[2] * 0.32))
            self.m.extend([self.keys.setdefault(m, len(self.keys))] * len(f))
        def done(self, n, c, at=(0, 0, 0), bev=0):
            me = bpy.data.meshes.new(n)
            me.from_pydata(self.v, [], self.f)
            for k in self.keys:
                me.materials.append(M[k])
            me.polygons.foreach_set('material_index', self.m)
            if self.uv_flat and len(self.uv_flat) == len(me.loops) * 2:
                uv_lay = me.uv_layers.new(name='UVMap')
                uv_lay.data.foreach_set('uv', self.uv_flat)
            me.update()
            o = obj(n, me, c, at)
            if bev:
                a = o.modifiers.new('细倒角', 'BEVEL')
                a.width = bev; a.segments = 2; a.limit_method = 'ANGLE'
            self.__init__()
            return o

    A = Batch()
    done = A.done
    cubeF = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    snow_boxes = []
    snow_hip_roofs = []

    def box(m, x, y, z, w, d, h, a=0):
        co = cos(a); si = sin(a)
        A.put(m, [(x + u * co - v * si, y + u * si + v * co, z + t)
                  for t in (-h / 2, h / 2)
                  for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], cubeF)

    def rod(m, p, q, r, n=7, r2=None):
        p = Vector(p); q = Vector(q)
        dv = q - p
        if dv.length < 1e-5:
            return
        d = dv.normalized(); u = d.orthogonal().normalized(); v = d.cross(u)
        A.put(m, [t + (u * cos(i * 2 * pi / n) + v * sin(i * 2 * pi / n)) * k
                  for t, k in [(p, r), (q, r if r2 is None else r2)] for i in range(n)],
              [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

    def line(m, p, q, z, w, h=.014):
        x, y = p; u, v = q
        box(m, (x + u) / 2, (y + v) / 2, z, hypot(u - x, v - y) + w * .25, w, h, atan2(v - y, u - x))

    def rim(m, pts, z, w, h=.014):
        for a, b in zip(pts, pts[1:]):
            line(m, a, b, z, w, h)

    def circle(m, x, y, z, r, w, a=0, b=2 * pi, n=48):
        rim(m, [(x + r * cos(a + i * (b - a) / n), y + r * sin(a + i * (b - a) / n)) for i in range(n + 1)], z, w)

    def rect(m, x, y, z, w, d, b):
        rim(m, [(x + i * w / 2, y + j * d / 2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]], z, b)

    def fill(m, P, z):
        for p in P:
            if (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) < (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]):
                p = p[::-1]
            A.put(m, [(x, y, z) for x, y in p])

    def roof(x, y, z, w, d, h, m='tiles', add_snow=True):
        u = w / 2; v = d / 2; l = min(u, v) * .92
        A.put(m, [(x + a, y + b, z + t) for t, U, V in [(0, u, v), (h, u - l, v - l)] for a, b in [(-U, -V), (U, -V), (U, V), (-U, V)]], cubeF)
        box('cream', x, y, z - .26, w + .15, d + .15, .54)
        if add_snow and m in ('tiles', 'flag', 'brick2'):
            snow_hip_roofs.append((x, y, z + 0.16, w * 1.002, d * 1.002, h * 0.99))

    def stairs(x, y, z, w, num, t=.36):
        for j in range(num):
            h = z * (num - j) / num
            box('granite', x, y - (j + .5) * t, h / 2, w, t + .004, h)

    font = bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf', check_existing=True)
    def label(txt, m, x, y, z, size, c, ang=0, vert=False):
        cu = bpy.data.curves.new(txt, 'FONT')
        cu.font = font; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        cu.body = '\n'.join(txt) if vert else txt
        cu.space_line = .93; cu.size = size; cu.extrude = .022; cu.bevel_depth = .005; cu.bevel_resolution = 1
        o = obj(txt, cu, c, (x, y, z))
        o.rotation_euler = (pi / 2, 0, ang)
        cu.materials.append(M[m])
        return o

    # 2. Ground, Sidewalks, Curbs, 1:1 Asphalt Road Network & Garden Trails
    for m, k, z, n in [
        ('outer', 'skirt', 0, '校外过渡地表'),
        ('turf', 'base', 0, '校园草坪地表'),
        ('walk', 'sidewalk', .075, '花岗岩路缘石与人行道'),
        ('road', 'asphalt', .042, '校内外沥青与水泥路面'),
    ]:
        fill(m, D[k], z)
        done(n, 'Campus_Ground' if k in ('base', 'skirt') else 'Campus_Roads')

    fill('gardenPath', D['garden'], .073)
    done('园林曲线步道、环湖道与景观小广场', 'Campus_Roads')

    for x, y, w, h in [(118, 122, 59, 42), (113, -168, 44, 24)]:
        box('road', x, y, .077, w, h, .014)
        cols_p = [x - 16, x + 16] if w > 40 else [x]
        for u in cols_p:
            for i in range(int(h / 2.7)):
                box('line', u, y - h / 2 + 2.7 * i, .098, 5.2 if w > 10 else 2.8, .09, .011)
    done('停车场及车位划线', 'Campus_Roads')

    # 3. Four Standalone Real Topographic Landforms (including ⑦ West_Mountain!)
    def build_standalone_hill_object(obj_name, hill_dicts):
        if isinstance(hill_dicts, dict):
            hill_dicts = [hill_dicts]
        for hd in hill_dicts:
            if hd['verts'] and hd['faces']:
                A.put('hill_surface', hd['verts'], hd['faces'])
        o = done(obj_name, 'Campus_Terrain')
        for poly in o.data.polygons:
            poly.use_smooth = True
        return o

    west_mtn_obj = build_standalone_hill_object('West_Mountain', D['hills']['West_Mountain'])
    lib_hill_obj = build_standalone_hill_object('Library_Rear_Hill', D['hills']['Library_Rear_Hill'])
    dorm_mtn_obj = build_standalone_hill_object('Dormitory_Phase1_Mountain', D['hills']['Dormitory_Phase1_Mountain'])
    east_hill_obj = build_standalone_hill_object('Campus_East_Hill', [D['hills']['Campus_East_Hill_Inner'], D['hills']['Campus_East_Hill_Outer']])

    # Boulevard central green medians & Road Markings / Zebra Crossings
    for x, yy, ends, mw in [(530, 551, 566, 1.25), (158, -174, -64, 1.25), (158, 18, 114, 1.25), (176, 176, 310, 1.25), (-194.5, 6, 180, 3.4)]:
        box('granite', x, (yy + ends) * .5, .17, mw, ends - yy, .34)
        box('hedge', x, (yy + ends) * .5, .42, mw - .28, ends - yy - .26, .40)
        snow_boxes.append((x, (yy + ends) * .5, .65, mw - .32, ends - yy - .3, .08, 0.0))
    done('林荫大道中央绿化分隔带', 'Campus_Roads')

    for i, (name, path, w) in enumerate(D['roads']):
        for p, q in zip(path, path[1:]):
            x, y = p; a, b = q; L_seg = hypot(x - a, y - b); ang = atan2(b - y, a - x)
            if w >= 6:
                for j in range(1, int(L_seg), 6):
                    box('yellow', x + j * cos(ang), y + j * sin(ang), .052, 2.0, .13, .009, ang)
                for t in [-1, 1]:
                    d = t * (w / 2 - .38)
                    if L_seg > 6:
                        box('paint', (x + a) / 2 - d * sin(ang), (y + b) / 2 + d * cos(ang), .053, L_seg - 4, .11, .012, ang)
        if A.v:
            done(f'路面标线 {i:02d} · {name}', 'Campus_Roads')

    for x, y in [(-43, -18), (-186, -21), (-334, -15), (158, 18), (500, 21), (-568, -128), (-509, -138), (-509, -233), (324, 22), (424, 172), (-186, 154)]:
        for i in range(9):
            box('paint', x - 3.2 + .8 * i, y, .058, .42, 3.3, .012)
    done('主要路口人行斑马线', 'Campus_Roads')

    # 4. Verified Lake ONLY: ④ 绿思湖 (圈6东侧错误湖泊已彻底删除!)
    lake_names = ['绿思湖 · 护岸与湖面']
    for j, poly in enumerate(D['L']):
        A.put('lake', [(x, y, -.06) for x, y in poly[:-1]][::-1])
        rim('stone', poly, 0, .46, .28)
        done(lake_names[min(j, len(lake_names) - 1)], 'Green_Lake')

    # 5. Stadiums & Fences
    def fence(x, y, w, d, h, name, gate=4):
        c = 'Sports_Areas'
        def panel(px, py, dx, dy, L_p):
            if L_p <= 0:
                return
            n_p = int(L_p / 3) + 1
            for i in range(n_p + 1):
                t = i * L_p / n_p
                rod('link', (px + dx * t, py + dy * t, .09), (px + dx * t, py + dy * t, h + .12), .055)
            for z in [.24, h / 2, h]:
                line('link', (px, py), (px + dx * L_p, py + dy * L_p), z, .064, .074)
            line('stone', (px, py), (px + dx * L_p, py + dy * L_p), .12, .28, .24)
            for sy in [-1, 1]:
                for i in range(-int(h / .16), int(L_p / .16) + 1):
                    base = i * .16; t = max(0, -base); u = min(h - .25, L_p - base)
                    if u < t + .01:
                        continue
                    A.put('link', [(px + dx * (base + j + dw), py + dy * (base + j + dw), .25 + j if sy == 1 else h - j)
                                   for j, dw in [(t, -.005), (t, .005), (u, .005), (u, -.005)]])
        for sign in [-1, 1]:
            panel(x - w / 2, y + d / 2 * sign, 1, 0, w)
            for a in [-1, 1]:
                if w > 95 and sign < 0:
                    u = 52 if x > 0 else 43
                    panel(x + sign * w / 2, y + a * gate / 2, 0, a, u - 2 - gate / 2)
                    panel(x + sign * w / 2, y + a * (u + 2), 0, a, d / 2 - u - 2)
                else:
                    panel(x + sign * w / 2, y + a * gate / 2, 0, a, (d - gate) / 2)
        done(name + ' · 墨绿菱形球场围网', c)

    def lighting_tower(x, y, h):
        rod('edge', (x, y, .08), (x, y, h), .195, 10, .09)
        for j in range(3):
            box('steel', x, y, h + .53 * j, 2.6, .21, .09)
            for i in range(-2, 3):
                box('coal', x + i * .51, y - .11, h + .53 * j, .48, .26, .45)
                box('light', x + i * .51, y - .26, h + .53 * j, .4, .04, .37)

    def stadium(x, y, n, blue):
        c = 'Sports_Areas'
        pad = 'skytrack' if blue else 'rubber'
        def oval(r):
            return [(x + r * cos(i * pi / 70), y + 42.2 + r * sin(i * pi / 70)) for i in range(71)] + \
                   [(x + r * cos(i * pi / 70 + pi), y - 42.2 + r * sin(i * pi / 70 + pi)) for i in range(71)]
        box(pad, x, y, .05, 99.9, 187.9, .10)
        A.put(pad, [(u, v, .112) for u, v in oval(48.8)])
        A.put(pad if blue else 'grass', [(u, v, .124) for u, v in oval(36.45)])
        for j in range(9):
            pts = oval(36.5 + j * 1.22); rim('line', pts + pts[:1], .132, .069)
        for i in range(20):
            box(('lime' if i % 2 else 'deep') if blue else ('stripe' if i % 2 else 'grass'),
                x, y - 49.875 + i * 5.25, .14, 68, 5.25, .014)
        rect('line', x, y, .157, 68, 105, .126)
        circle('line', x, y, .157, 9.15, .128)
        box('line', x, y, .157, 68, .13, .018)
        for t in [-1, 1]:
            for a, b in [(40.32, 16.5), (18.32, 5.5)]:
                rect('line', x, y + t * (52.5 - b / 2), .159, a, b, .123)
            for a in [-1, 1]:
                rod('paint', (x + a * 3.66, y + t * 52.5, .14), (x + a * 3.66, y + t * 52.5, 2.58), .066)
                lighting_tower(x + a * 48, y + t * 59, 20)
            rod('paint', (x - 3.66, y + t * 52.5, 2.58), (x + 3.66, y + t * 52.5, 2.58), .07)
        done(n + ' · 400米标准跑道与足球场', c)
        fence(x, y, 99.8, 187.8, 4.25, n, 5.5)

    for i, (x, y, n) in enumerate(D['fields']):
        stadium(x, y, n, i)

    def window(x, y, z, w, h, sg=-1, trim='cream', glass=None, parts=3):
        box(trim, x, y + sg * .05, z, w + .24, .18, h + .23)
        box(glass or gl(), x, y + sg * .152, z, w, .065, h)
        for j in range(1, parts):
            box('paint', x - w / 2 + w * j / parts, y + sg * .196, z, .058, .072, h)
        box('paint', x, y + sg * .192, z + h * .22, w, .074, .062)
        box(trim, x, y + sg * .16, z - h / 2 - .07, w + .30, .36, .14)

    # 6. ③ 淮北师范大学图书馆 (BH001) + 明德广场 + 滨湖报告厅广场
    def build_library_and_plazas():
        c = 'Library'
        for x, w, y, h in [(8, 70, 56, 47.8), (-41, 19.5, 57.2, 44.8), (57, 19.5, 57.2, 44.8), (-29, 4.5, 59, 44.1), (45, 4.5, 59, 44.1)]:
            end = 116 if w == 19.5 else 82
            mid = (y + end) / 2; d = end - y
            box('rose', x, mid, h / 2, w, d, h)
            box('stone', x, mid, 5.35, w + .34, d + .30, 10.7)
            box('sand', x, mid, 10.64, w + .88, d + .88, .48)
            box('cream', x, mid, 10.99, w + .98, d + .98, .18)
            box('sand', x, mid, 39.35, w + .80, d + .82, .65)
            box('cream', x, mid, 39.82, w + 1.12, d + 1.06, .30)
            if w > 5:
                roof(x, mid, h + 1, w + 3.2, d + 2.2, 3.8 if w > 20 else 3.1)
                box('sand', x, mid, h + .02, w + 2.6, d + 1.7, 1.28)
                box('cream', x, mid, h + .72, w + 3.1, d + 2.0, .26)
                for dx_c in range(-int(w / 2) + 1, int(w / 2), 2):
                    box('cream', x + dx_c, y - .52, h - .35, .42, .56, .44)
        for idx in range(7):
            x = 8 + (idx - 3) * 8.57
            for j in range(6):
                z = 13.36 + 4.69 * j
                if j < 2 and abs(idx - 3) <= 1:
                    continue
                box('sand', x, 55.82, z - 1.8, 6.15, .49, 1.04)
                for t in [-1, 1]:
                    window(x + t * 1.78, 55.88, z, 2.12, 2.68, -1, 'sand')
        for i in range(8):
            x = 8 + (i - 3.5) * 8.57
            box('rose', x, 55.58, 25.12, 2.72, .92, 28.15)
            box('sand', x, 55.32, 39.24, 2.98, 1.32, .38)
        for t in [-1, 1]:
            for j in range(9):
                window(8 + t * (5.8 + 2.92 * j), 56, 43.58, 1.24, 4.78, -1, 'sand', 'g1', 2)
            for j in range(7):
                z = 13.36 + 4.69 * j
                for a in [-5.95, -2, 2, 5.95]:
                    window(8 + 49 * t + a, 57.2, z, 2.47 if abs(a) == 2 else .82, 2.68 if j != 6 else 2.3, -1, 'rose', None, 3 if abs(a) == 2 else 1)
                window(8 + 37 * t, 59, z, 3.46, 3.75, -1, 'sand', 'g1', 4)
            for j in range(10):
                for k in range(7):
                    y = 60 + j * 5.75; z = 13.36 + k * 4.69
                    box('sand', 8 + t * 58.82, y, z, .31, 3.46, 3.22)
                    box(gl(), 8 + t * 59.02, y, z, .12, 3.13, 2.88)
        done('BH001 图书馆主楼 | 七开间壁柱立面', c)

        box('stone', 8, 99, 6.1, 79, 34, 12.2)
        box('rose', 8, 109.1, 24.15, 79, 13.8, 24.22)
        box('sand', 8, 109.1, 36.42, 79.3, 14, .43)
        snow_boxes.append((8, 109.1, 36.7, 78.6, 13.4, 0.14, 0.0))
        for i in range(6):
            x = 8 + (i - 2.5) * 11.72
            box('cream', x, 92.1, 13, 11, 19, 1.5)
            roof(x, 92.1, 14.03, 10.8, 18.85, 1.4, 'g2', add_snow=False)
        box('rose', 8, 129, 5.47, 76, 26, 10.94)
        box('sand', 8, 129, 11.03, 78, 28, .79)
        snow_boxes.append((8, 129, 11.65, 75.5, 25.5, 0.13, 0.0))
        for k in range(15):
            x = 8 + (k - 7) * 5
            window(x, 142, 5.63, 3.6, 6.54, 1, 'stone', 'g2', 4)
        box('cream', 8, 144.2, 4.6, 16.5, 4.2, .48)
        stairs(8, 145.6, .62, 14.0, 4, -.38)
        label('滨湖报告厅', 'gold', 8, 146.35, 4.62, .72, c, pi)
        done('BH001 北侧滨湖报告厅与采光内院', c)

        # 10. Real Photo-Matched Top-Attic Sculpted 3D Bronze & Champagne-Gold CHNU Emblem + South Portico + 38-Step Grand Staircase
        if 'lib_emblem_bronze_gold' not in M:
            m_le = bpy.data.materials.new('lib_emblem_bronze_gold')
            m_le.use_nodes = True
            nt_le = m_le.node_tree
            bsdf_le = get_bsdf(nt_le)
            if 'Coat Weight' in bsdf_le.inputs:
                bsdf_le.inputs['Coat Weight'].default_value = 0.72
            if 'Coat Roughness' in bsdf_le.inputs:
                bsdf_le.inputs['Coat Roughness'].default_value = 0.045
            alb_lp = TEX_DIR / 'chnu_library_emblem_albedo.png'
            met_lp = TEX_DIR / 'chnu_library_emblem_metallic.png'
            rgh_lp = TEX_DIR / 'chnu_library_emblem_roughness.png'
            bmp_lp = TEX_DIR / 'chnu_library_emblem_bump.png'
            if alb_lp.exists():
                im_la = bpy.data.images.load(str(alb_lp), check_existing=True)
                tn_la = nt_le.nodes.new('ShaderNodeTexImage'); tn_la.image = im_la
                nt_le.links.new(tn_la.outputs['Color'], bsdf_le.inputs['Base Color'])
            if met_lp.exists():
                im_lm = bpy.data.images.load(str(met_lp), check_existing=True)
                im_lm.colorspace_settings.name = 'Non-Color'
                tn_lm = nt_le.nodes.new('ShaderNodeTexImage'); tn_lm.image = im_lm
                nt_le.links.new(tn_lm.outputs['Color'], bsdf_le.inputs['Metallic'])
            if rgh_lp.exists():
                im_lr = bpy.data.images.load(str(rgh_lp), check_existing=True)
                im_lr.colorspace_settings.name = 'Non-Color'
                tn_lr = nt_le.nodes.new('ShaderNodeTexImage'); tn_lr.image = im_lr
                nt_le.links.new(tn_lr.outputs['Color'], bsdf_le.inputs['Roughness'])
            if bmp_lp.exists():
                im_lb = bpy.data.images.load(str(bmp_lp), check_existing=True)
                im_lb.colorspace_settings.name = 'Non-Color'
                tn_lb = nt_le.nodes.new('ShaderNodeTexImage'); tn_lb.image = im_lb
                bm_le = nt_le.nodes.new('ShaderNodeBump')
                bm_le.inputs['Strength'].default_value = 0.88
                bm_le.inputs['Distance'].default_value = 0.055
                nt_le.links.new(tn_lb.outputs['Color'], bm_le.inputs['Height'])
                nt_le.links.new(bm_le.outputs['Normal'], bsdf_le.inputs['Normal'])
            M['lib_emblem_bronze_gold'] = m_le

        # Sculpted 5.36m-diameter 3D Bronze-and-Gold Emblem mounted flush on South Attic Center (X=8.0, Y=55.47..56.02, Z=43.58)
        lx_e, ly_wall, lz_e = 8.0, 56.02, 43.58
        r_lib_e = 2.68
        n_lib_seg = 64
        rod('bronze', (lx_e, ly_wall, lz_e), (lx_e, 55.66, lz_e), r_lib_e + 0.10, n_lib_seg)
        rod('gold',   (lx_e, 55.72, lz_e),   (lx_e, 55.58, lz_e), r_lib_e + 0.04, n_lib_seg)
        rod('bronze', (lx_e, 55.62, lz_e),   (lx_e, 55.54, lz_e), r_lib_e - 0.05, n_lib_seg)
        for rad_ring, th_ring, y_front in [(r_lib_e - 0.03, 0.075, 55.47), (r_lib_e * 0.645, 0.055, 55.49)]:
            for ks in range(n_lib_seg):
                a0_r = 2.0 * pi * ks / n_lib_seg
                a1_r = 2.0 * pi * (ks + 1) / n_lib_seg
                p0_r = (lx_e + rad_ring * cos(a0_r), y_front, lz_e + rad_ring * sin(a0_r))
                p1_r = (lx_e + rad_ring * cos(a1_r), y_front, lz_e + rad_ring * sin(a1_r))
                rod('gold', p0_r, p1_r, th_ring * 0.55, 8)
        lib_ev, lib_euv = [], []
        for ks in range(n_lib_seg):
            ang_le = 2.0 * pi * ks / n_lib_seg
            cs_le, sn_le = cos(ang_le), sin(ang_le)
            lib_ev.append((lx_e + (r_lib_e - 0.04) * cs_le, 55.52, lz_e + (r_lib_e - 0.04) * sn_le))
            lib_euv.append((0.5 + 0.492 * cs_le, 0.5 + 0.492 * sn_le))
        A.put('lib_emblem_bronze_gold', lib_ev, [tuple(range(n_lib_seg))], uvs=lib_euv)
        box('stone', 8, 54.5, 8.4, 29, 3.2, 16.8)
        for x in [-.6, 8, 16.6]:
            box('g4', x, 52.83, 11.12, 6.76, .25, 9.56)
        for x, couplet in [(-5.4, '上庠五秩传薪火'), (3.5, None), (12.5, None), (21.4, '古城千年绘锦章')]:
            box('rose', x, 48.51, 11.26, 1.69, 1.72, 10.42)
            if couplet:
                box('flag', x, 47.62, 11.78, 1.06, .15, 8.35)
                label(couplet, 'gold', x, 47.52, 11.82, .58, c, vert=True)
        box('sand', 8, 50.75, 16.81, 32.2, 10.6, 1.26)
        snow_boxes.append((8, 50.75, 17.64, 32.0, 10.4, 0.12, 0.0))
        box('granite', 8, 51, 3.25, 38, 10, 6.5)
        stairs(8, 46, 6.5, 37.65, 38, .342)
        for t in [-1, 1]:
            x = 8 + t * 19.2
            for j in range(9):
                h = 7.42 - j * .713
                box('sand', x, 45.275 - 1.445 * j, h / 2, 1.69, 1.45, h)
        done('图书馆南主入口 | 四柱对联雨棚与38级花岗岩大阶梯', c, bev=.025)

        mat('Mingde · 浅灰花岗岩', 'c7c3bc', .70, 0, 2.9)
        mat('Mingde · 米灰花岗岩', 'd2ccc0', .70, 0, 2.9)
        mat('Mingde · 灰色嵌带', '777679', .68, 0, 2.8)
        mat('Mingde · 秋色地被', '8e7148', .88, 0, 3.6)
        mat('Mingde · 低绿地被', '69903f', .88, 0, 3.2)
        for y0, y1 in [(-196, -10), (10, 33), (142, 155)]:
            for i in range(-43, 43):
                l = 5 + i
                for j in range(y0, y1):
                    xx = abs(i + .5)
                    k = 'Mingde · 浅灰花岗岩' if (i // 3 + j // 3) % 2 else 'Mingde · 米灰花岗岩'
                    if xx >= 39 or 16 < xx < 20 or (j < 0 and (j + 186) % 22 < 5) or j in [11, 12, 13, 29, 30, 31, 143, 153]:
                        k = 'Mingde · 灰色嵌带'
                    if j < 0 and (xx < 4 or 5 < xx < 14):
                        for n, v in enumerate([-32, -76, -120, -164]):
                            if .69 < abs(j + .5 - v) < 10:
                                k = 'Mingde · 低绿地被' if n < 3 else 'Mingde · 秋色地被'
                    if 36 <= xx < 40 and j < 0 and abs((j + 182 + 11) % 22 - 11) < 7:
                        k = 'hedge'
                    A.put(k, [(l, j, .077), (l + 1, j, .077), (l + 1, j + 1, .077), (l, j + 1, .077)])
        done('07 明德广场与 10 滨湖报告厅广场 · 花岗岩几何铺装', 'Campus_Ground')

        for u in [-13, 23]:
            for v in [-186, -142, -98, -54, -10]:
                box('porphyry', u, v, 1.81, .81, .81, 3.48)
                box('edge', u, v, 3.59, .86, .86, .14)
        for i, ch in enumerate("I愛HBNU"):
            x = .69 + i * 1.72
            if i != 1:
                label(ch, ['yellow', 'flag', 'key', 'court', 'yellow', 'brick2'][i], x, -176.8, 1.18, 1.81, 'Campus_Ground')
            else:
                pts = [(x + .052 * 16 * sin(a) ** 3, -176.82, 1.23 + .048 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)))
                       for a in [j * pi / 32 for j in range(64)]]
                A.put('flag', pts[::-1])
        box('granite', 5, -176.75, .251, 10.6, .85, .48)
        done('明德广场 · 文化景柱与 I♥HBNU 字景', 'Campus_Ground')

    build_library_and_plazas()

    # 7. Teaching Buildings, Phase-1 Canteen/Service Base, Phase-1 & Phase-2 Dormitories (with Flat Parapet Roofs on High-Rise Towers!)
    CUSTOM_SKIP_IDS = {'BH001', 'BH006', 'BH023', 'BH024', 'BH025', 'BH026', 'BH027', 'BH063', 'BH065', 'BH066', 'BH067'}

    def build_general_building_v5(b):
        bid = b['id']
        disp_name = b.get('official_name') or b['name']
        name = f"{bid} {disp_name}"
        kind = b['kind']
        ac = (kind == 'academic')
        tw = (kind == 'tower')
        res = (kind == 'residence')
        is_canteen_complex = bid in ('BH021', 'BH022')

        if bid == 'BH064':
            n = 1
        elif is_canteen_complex:
            n = 3
        elif res:
            ex_x, ex_y = b['eastNorth']
            if ex_x < -30 and ex_y < 400:
                n = 6  # Aerial #02/#09: SW blocks of 家属区 are 6-story pitched-roof apartments!
            else:
                n = 15 if ex_y > 460 else 11
        elif tw:
            n = 12 if bid in ('BH016', 'BH017', 'BH018', 'BH019', 'BH059', 'BH060', 'BH061', 'BH062') else 14
        else:
            n = {'academic': 5, 'office': 5, 'dorm': 6, 'food': 3, 'service': 2, 'school': 3}.get(kind, 4)

        is_highrise_flat = (tw or (res and n >= 10) or bid == 'BH064')
        step = 4.2 if (ac or is_canteen_complex) else 3.25
        h = step * n + .52
        c = 'Teaching_Buildings' if ac else 'Campus_Buildings'
        wall = 'brick2' if (bid in ('BH002', 'BH005') or tw or (res and n >= 10)) else 'redbrick'

        if ac:
            col(name, c); c = name
            for u, v in [(x, y) for x, y, w, d in b['boxes'] if w <= 12]:
                box('walk', u, v, .027, 12, 26, .054)
            if bid != 'BH005':
                for j in ([0] if bid == 'BH004' else [0, 1]):
                    u, v, w, d = b['boxes'][j]; v -= 23
                    box('walk', u, v, .04, 86, 27.9, .08)
                    for t in [-1, 1]:
                        box('granite', u + t * 16, v + 1, .22, 14, 8, .4)
                        box('hedge', u + t * 16, v + 1, .49, 13.5, 7.5, .61)
                        box('turf', u + t * 16, v + 1, .83, 11.5, 5.7, .1)
                        snow_boxes.append((u + t * 16, v + 1, .90, 13.0, 7.0, .08, 0.0))
            done(name + ' 内院铺装', c)

        for idx, (x, y, w, d) in enumerate(b['boxes']):
            if d > w and w <= 12 and ac:
                for i in range(n):
                    z = .25 + step * i
                    box('cream', x, y, z, w, d, .46)
                    for j in [-1, 1]:
                        u = x + j * (w / 2 - .34)
                        if i > 0:
                            box(wall, u, y, z + .77, .46, d, 1.19)
                            box('cream', u, y, z + 1.4, .55, d, .136)
                        for k in range(5):
                            box(wall, u, y + (k - 2) * (d - .67) / 4, z + step / 2, .69, .69, step)
                box('cream', x, y, h, w + .7, d, .49)
                snow_boxes.append((x, y, h + .30, w + .4, d - .2, .10, 0.0))
                done(f'{name} 架空连廊 {idx}', c)
                continue

            box(wall, x, y, h / 2, w, d, h)
            box('stone', x, y, .52, w + .24, d + .26, 1.04)
            box('cream', x, y, h - step / 2, w + .28, d + .25, step * .99)
            box('cream', x, y, h - step, w + .84, d + .84, .29)

            if is_highrise_flat:
                # Authentic Flat Parapet Roof + Elevator Penthouse + Solar Water Heaters (Aerial #13/#19/#27!)
                box('paint', x, y, h + 0.36, w + 0.75, d + 0.75, 0.72)
                box('granite', x, y, h + 0.08, w - 0.3, d - 0.3, 0.16)
                snow_boxes.append((x, y, h + 0.22, w - 0.5, d - 0.5, 0.12, 0.0))
                if n >= 10:
                    for px_e in [-w * 0.22, w * 0.22]:
                        box('cream', x + px_e, y + 1.2, h + 1.65, 6.8, 5.4, 2.9)
                        box('paint', x + px_e, y + 1.2, h + 3.20, 7.3, 5.9, 0.26)
                    for sx_s in range(-int(w * 0.38), int(w * 0.38), 7):
                        box('azure', x + sx_s, y - d * 0.22, h + 0.65, 4.8, 2.1, 0.12)
            else:
                roof(x, y, h + .7, w + 2.02, d + 2.02, 2.94 if d > 12 else 1.95)

            if tw:
                # Crisp modern white vertical slab framing bands (#13/#19!)
                for vx_b in [-w * 0.48, -w * 0.16, w * 0.16, w * 0.48]:
                    box('paint', x + vx_b, y, h / 2, 1.45, d + 0.48, h + 0.2)

            if (ac or is_canteen_complex) and w > d:
                for sign in [-1, 1]:
                    box('cream', x + sign * (w / 2 - 2.65), y, h / 2, 5.38, d + .55, h)
                    for diff in [-1, 1]:
                        box(wall, x + sign * (w / 2 - 2.65) + diff * 2.05, y, h / 2, 1.16, d + .76, h)
                    if ac and bid in ('BH002', 'BH003'):
                        xx = x + sign * (w / 2 - 7.4)
                        box(wall, xx, y, h / 2, 15.1, d + 2.46, h)
                        box('cream', xx, y, h - 1.72, 15.24, d + 2.72, 3.58)
                        for k in range(n):
                            for a in [-1, 1]:
                                for u in [-4.7, 0, 4.7]:
                                    window(xx + u, y + a * (d / 2 + 1.38), 2.53 + step * k, 3.5, 2.17, a)
                        roof(xx, y, h + 1.67, 16.64, d + 3.43, 3.18)

            bcount = max(2, round((w - (12 if ac or tw else 3)) / (5.8 if ac else 4.6)))
            pitch = (w - (12 if ac or tw else 3)) / bcount
            for j in range(n):
                z = .32 + step * (j + .55)
                for t in [-1, 1]:
                    f = y + t * d / 2
                    if ac or tw or is_canteen_complex or j == 0:
                        box('cream', x, f + t * .13, z - step * .48, w + .42, .42, .285)
                    for i in range(bcount):
                        u = x + (i + .5 - bcount / 2) * pitch
                        if ac or is_canteen_complex:
                            window(u, f + t * .062, z, pitch * .72, step * .54, t, 'cream', None, 3 if is_canteen_complex else 4)
                            if i % 2 == 0:
                                box('cream' if is_canteen_complex else wall, u - pitch * .5, f + t * .33, z - .22, .52, .62, step)
                        else:
                            a = pitch * (.78 if tw else .68)
                            box('cream', u, f + t * .14, z, a + .21, .16, step * .593)
                            box(gl(), u, f + t * .24, z, a, .09, step * .525)
                            if tw or kind == 'dorm' or (res and n >= 10 and i % 2 == 0):
                                box('cream', u, f + t * .38, z - step * .29, a + .28, .76, .19)
                                box('steel', u, f + t * .7, z - step * .12, a + .24, .065, .064)

            # North 3-Story White Colonnade for 岸香餐厅 (BH021) & 综合楼 (BH022) (A_108s.jpg!)
            if is_canteen_complex and idx == 0:
                fn = y + d / 2
                box('cream', x, fn + 2.1, 4.45, 28.0, 4.2, .48)
                box('granite', x, fn + 2.1, 0.42, 28.4, 4.4, .84)
                for col_i in range(-3, 4):
                    box('paint', x + col_i * 4.4, fn + 3.95, 4.55, .68, .68, 8.3)
                box('cream', x, fn + 2.1, 8.85, 28.8, 4.5, .56)
                if bid == 'BH021':
                    label('一期食堂 · 岸香餐厅', 'flag', x, fn + 4.44, 8.85, 0.96, c, pi)
                elif bid == 'BH022':
                    label('学生综合服务中心', 'flag', x, fn + 4.44, 8.85, 0.96, c, pi)

            if ac:
                o = done(f'{name} 教学翼 {idx}', c)
                o['建筑编号'] = bid
        if not ac:
            o = done(name, c)
            o['层数'] = n
            o['建筑编号'] = bid

    for b in D['B']:
        if b['id'] not in CUSTOM_SKIP_IDS:
            build_general_building_v5(b)

    # Teaching Building Signature Entrances: 文津楼 East Twin Towers + 工科楼 West Dual Halls
    def build_signature_entrances():
        c = 'BH004 文津楼'
        for t in [-1, 1]:
            v = -116 + t * 15.44
            box('redbrick', -82.48, v, 11.85, 7.22, 8.35, 23.7)
            for j in range(5):
                z = .38 + 4.2 * j
                box('paint', -78.78, v, z + 1.93, .35, 4.45, 3.71)
                box('g0', -78.51, v + t * 1.32, z + 2.18, .21, 1.41, 1.94)
            box('paint', -82.48, v, 21.1, 7.88, 8.9, .59)
            box('cream', -82.48, v, 22.9, 7.4, 8.4, 3.17)
            roof(-82.48, v, 24.9, 9.36, 10.34, 1.91)
        for z in [8.3, 8.75]:
            pts = [(-78.2 + 1.15 * cos(a * pi / 2), -116 + a * 12) for a in [i / 12 for i in range(-12, 13)]]
            rim('cream' if z > 8.4 else 'redbrick', pts, z, 1.14, .22 if z > 8.4 else 1.12)
        box('paint', -83.6, -116, 21.2, 3.1, 24, .85)
        label('文 津 楼', 'gold', -79.37, -143.35, 14.62, 1.11, c, pi / 2)
        done('文津楼 · 东门弧形砖廊与双塔门楼', c)

        c_gk = 'BH005 工科楼（博雅楼）'
        for v in [59.5, 104.5]:
            box('brick2', 352, v, 4.01, 11.8, 14.5, 8.02)
            for j in range(2):
                box('g0', 345.97, v, j * 3.8 + 2.16, .24, 12.5, 3.24)
            roof(351.52, v, 8.64, 13.73, 15.1, 1.7)
        done('工科楼 · 西侧双门厅', c_gk)

    build_signature_entrances()

    # North Gate (学校北门 at (530, 578) — South Gate is built 1:1 in scene_parts_v5!)
    def build_north_gate():
        cn = 'North_Gate'
        box('granite', 530, 578, .061, 47, 18, .122)
        for a in [-1, 1]:
            for offset, H in [(8.6, 14.32), (17.45, 13.72)]:
                u = 530 + a * offset
                for p in [-1, 1]:
                    x = u + p * 1.13
                    box('rose', x, 578, H / 2, 1.75, 5.24, H)
                    box('stone', x, 578, .58, 1.91, 5.5, 1.16)
                box('porphyry', u, 578, (H - 1.34) / 2, 1.16, 4.42, H - 1.34)
            box('rose', 530 + a * 13, 578, 10.61, 6.74, 4.91, 3.28)
            box('rose', 530 + a * 25, 578, 4.73, 11.65, 2.49, .82)
            for i in range(7):
                box('rose', 530 + a * (20.96 + i * 1.52), 578, 2.33, .59, 2.24, 4.66)
        box('porphyry', 530, 578, 11.54, 14.42, 4.78, 3.44)
        box('sand', 530, 578, 13.24, 14.68, 4.97, .27)
        snow_boxes.append((530, 578, 13.52, 14.2, 4.6, 0.12, 0.0))
        box('rose', 530, 573.3, 1.68, 2.84, 4.88, 2.94)
        box('cream', 530, 573.3, 3.36, 3.72, 5.89, .42)
        done('学校北门 · 三开间门楼与两翼透空格栅', cn, bev=.024)
        label('淮北师范大学', 'gold', 530, 580.46, 11.61, 1.72, cn, pi)

    build_north_gate()

    # 8. Execute All 1:1 Custom Parts (①正大门, ②西南门, ③行政楼, ④绿思湖仅折桥, ⑤澡堂/医务室/超市, ⑥二期红顶幼儿园/二期食堂, ⑦西侧山岩, ⑧快递站, 外围围栏, 零长椅!)
    scene_parts_v5.build_all_custom_parts_v5(dict(
        A=A, M=M, D=D, box=box, rod=rod, line=line, rim=rim, circle=circle, rect=rect,
        roof=roof, stairs=stairs, window=window, label=label, done=done, col=col,
        fence=fence, lighting_tower=lighting_tower, ran=ran, rng=rng, gl=gl,
        snow_boxes=snow_boxes,
    ))

    # 9. Photorealistic 4-Season Botanical Vegetation System (Geometry Nodes + Alpha Sprigs + SSS)
    def blob(m, x, y, z, a, b, h, n=9, noise=.14):
        p = []; faces = []
        for j in range(5):
            phi = -1.42 + j * .71
            for i in range(n):
                ang = 2 * pi * (i + j * .38) / n
                sc = ran(1 - noise, 1 + noise)
                p.append((x + cos(ang) * cos(phi) * sc * a, y + sin(ang) * cos(phi) * sc * b, z + sin(phi) * h * sc))
                if j:
                    u = (j - 1) * n + i; v = (j - 1) * n + (i + 1) % n
                    faces.extend([(u, v, v + n), (u, v + n, u + n)])
        A.put(m, p, faces + [tuple(reversed(range(n))), tuple(range(n * 4, n * 5))])

    mat('plumBark', '3c2832', .78, 0, 3.5)
    attach_scanned_pbr('plumBark', 'bark_real', uv_scale=2.4, normal_strength=0.65, blend_albedo=0.35)
    mat('pearBark', '4a3b31', .82, 0, 4.2)
    attach_scanned_pbr('pearBark', 'bark_real', uv_scale=2.5, normal_strength=0.92, blend_albedo=0.48)

    def make_sprig_mat(mat_key, seasonal_prefixes, sss_weight=0.26, rough=0.54):
        m = bpy.data.materials.new(mat_key)
        M[mat_key] = m; m.use_nodes = True
        if hasattr(m, 'blend_method'):
            m.blend_method = 'CLIP'
        if hasattr(m, 'surface_render_method'):
            m.surface_render_method = 'DITHERED'
        nt = m.node_tree; N = nt.nodes.new; ln = nt.links.new
        bsdf = get_bsdf(nt)
        bsdf.inputs['Roughness'].default_value = rough
        if 'Subsurface Weight' in bsdf.inputs:
            bsdf.inputs['Subsurface Weight'].default_value = sss_weight
        tex_nodes = []
        for pfx in seasonal_prefixes:
            im = bpy.data.images.load(str(TEX_DIR / f'{pfx}_rgba.png'), check_existing=True)
            tn = N('ShaderNodeTexImage'); tn.image = im
            tex_nodes.append(tn)
        nrm_p = TEX_DIR / f'{seasonal_prefixes[min(1, len(seasonal_prefixes)-1)]}_normal_gl.png'
        if nrm_p.exists():
            im_n = bpy.data.images.load(str(nrm_p), check_existing=True)
            im_n.colorspace_settings.name = 'Non-Color'
            tn_n = N('ShaderNodeTexImage'); tn_n.image = im_n
            nm = N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.72
            ln(tn_n.outputs['Color'], nm.inputs['Color']); ln(nm.outputs['Normal'], bsdf.inputs['Normal'])
        if len(tex_nodes) == 1:
            ln(tex_nodes[0].outputs['Color'], bsdf.inputs['Base Color'])
            ln(tex_nodes[0].outputs['Alpha'], bsdf.inputs['Alpha'])
        else:
            t_spr, t_sum, t_aut = tex_nodes[0], tex_nodes[1], tex_nodes[2]
            spr_col_out = t_spr.outputs['Color']
            if seasonal_prefixes[0] == seasonal_prefixes[1]:
                # Tint Spring leaves to fresh tender sprout-green (`嫩绿新叶`), smoothly deepening to dense dark green in Summer!
                hsv_spr = N('ShaderNodeHueSaturation')
                hsv_spr.inputs['Hue'].default_value = 0.475
                hsv_spr.inputs['Saturation'].default_value = 1.18
                hsv_spr.inputs['Value'].default_value = 1.34
                ln(t_spr.outputs['Color'], hsv_spr.inputs['Color'])
                spr_col_out = hsv_spr.outputs['Color']
            mx1_c = N('ShaderNodeMixRGB'); ln(spr_col_out, mx1_c.inputs[1]); ln(t_sum.outputs['Color'], mx1_c.inputs[2])
            anim_season(mx1_c.inputs[0], 'default_value', [0.0, 1.0, 1.0, 1.0], owner=nt)
            mx2_c = N('ShaderNodeMixRGB'); ln(mx1_c.outputs['Color'], mx2_c.inputs[1]); ln(t_aut.outputs['Color'], mx2_c.inputs[2])
            anim_season(mx2_c.inputs[0], 'default_value', [0.0, 0.0, 1.0, 1.0], owner=nt)
            ln(mx2_c.outputs['Color'], bsdf.inputs['Base Color'])

            mx1_a = N('ShaderNodeMath'); mx1_a.operation = 'MULTIPLY'
            s_w0 = N('ShaderNodeValue'); anim_season(s_w0.outputs[0], 'default_value', [1.0, 0.0, 0.0, 0.0], owner=nt)
            ln(t_spr.outputs['Alpha'], mx1_a.inputs[0]); ln(s_w0.outputs[0], mx1_a.inputs[1])
            mx2_a = N('ShaderNodeMath'); mx2_a.operation = 'MULTIPLY'
            s_w1 = N('ShaderNodeValue'); anim_season(s_w1.outputs[0], 'default_value', [0.0, 1.0, 0.0, 0.0], owner=nt)
            ln(t_sum.outputs['Alpha'], mx2_a.inputs[0]); ln(s_w1.outputs[0], mx2_a.inputs[1])
            mx3_a = N('ShaderNodeMath'); mx3_a.operation = 'MULTIPLY'
            s_w2 = N('ShaderNodeValue'); anim_season(s_w2.outputs[0], 'default_value', [0.0, 0.0, 1.0, 1.0], owner=nt)
            ln(t_aut.outputs['Alpha'], mx3_a.inputs[0]); ln(s_w2.outputs[0], mx3_a.inputs[1])
            add1 = N('ShaderNodeMath'); add1.operation = 'ADD'; ln(mx1_a.outputs[0], add1.inputs[0]); ln(mx2_a.outputs[0], add1.inputs[1])
            add2 = N('ShaderNodeMath'); add2.operation = 'ADD'; ln(add1.outputs[0], add2.inputs[0]); ln(mx3_a.outputs[0], add2.inputs[1])
            ln(add2.outputs[0], bsdf.inputs['Alpha'])
        return m

    make_sprig_mat('sprig_pear', ['sprig_pear_spring', 'sprig_pear_summer', 'sprig_pear_autumn'], sss_weight=0.25, rough=0.46)
    make_sprig_mat('sprig_purple_plum', ['sprig_purple_plum_spring', 'sprig_purple_plum_summer', 'sprig_purple_plum_autumn'], sss_weight=0.30, rough=0.50)
    make_sprig_mat('sprig_plane', ['sprig_plane_summer', 'sprig_plane_summer', 'sprig_plane_autumn'], sss_weight=0.26, rough=0.56)
    make_sprig_mat('sprig_willow', ['sprig_willow_summer', 'sprig_willow_summer', 'sprig_plane_autumn'], sss_weight=0.28, rough=0.52)
    make_sprig_mat('sprig_conifer', ['sprig_conifer_evergreen'], sss_weight=0.14, rough=0.64)
    make_sprig_mat('sprig_metaseq', ['sprig_conifer_evergreen', 'sprig_conifer_evergreen', 'sprig_pear_autumn'], sss_weight=0.22, rough=0.58)
    mat('petalPink', 'ff9eb5', .52); mat('petalWhite', 'fff9f8', .48)

    SPRIG_QUAD_UV = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    def put_sprig_cluster(mat_name, origin, dir_vec, card_len, card_w, droop=0.0):
        d = dir_vec.normalized()
        side = d.cross(Vector((0, 0, 1)))
        side = Vector((1, 0, 0)) if side.length < 1e-4 else side.normalized()
        up_v = side.cross(d).normalized()
        tip = origin + d * card_len + Vector((0, 0, -droop * card_len))
        for roll_ang in (0.18, 1.18):
            ax_w = (side * cos(roll_ang) + up_v * sin(roll_ang)) * (card_w * 0.5)
            A.put(mat_name, [origin - ax_w * 0.72, origin + ax_w * 0.72, tip + ax_w, tip - ax_w], [(0, 1, 2, 3)], uvs=SPRIG_QUAD_UV)

    templates = col('植被母本 · Geometry Nodes', 'Campus_Vegetation')
    def src(k):
        o = done(k, templates); o.hide_render = True; o.hide_set(True); return o

    def make_tree_templates(k):
        willow = (k == 'willow'); fir = (k == 'pine'); metaseq = (k == 'metasequoia')
        pear = (k == 'pear'); pplum = (k in ('purple_plum', 'cherry')); bush = k in ('bush', 'azalea'); tall = (k == 'poplar')
        bark_m = 'plumBark' if pplum else ('pearBark' if pear else 'bark')
        height = 1.25 if bush else 12.2 if metaseq else 10.4 if tall else 8.8 if fir else 5.9 if pear else 5.4 if pplum else 8.2 if willow else 9.6
        radius = 1.15 if bush else 2.25 if metaseq else 2.15 if tall else 2.45 if fir else 2.75 if pear else 2.55 if pplum else 3.85
        lean_x = ran(-0.20, 0.20) if not metaseq else 0.03
        lean_y = ran(-0.20, 0.20) if not metaseq else -0.02
        base_r = 0.08 if bush else 0.27 if metaseq else 0.21 if (pear or pplum) else 0.26
        if not bush:
            rod(bark_m, (0, 0, -0.08), (lean_x * 0.1, lean_y * 0.1, 0.42), base_r * 1.38, 10, base_r * 1.04)
            if not fir:
                rod('paint', (0, 0, 0.02), (lean_x * 0.22, lean_y * 0.22, 1.05 if not (pear or pplum) else 0.76), base_r * 1.03, 10, base_r * 0.88)
        fork_z = height * (0.88 if (metaseq or fir) else 0.36 if (pear or pplum) else 0.44)
        p_fork = Vector((lean_x, lean_y, fork_z))
        rod(bark_m, (0, 0, -0.05), p_fork, base_r, 10, base_r * (0.35 if (metaseq or fir) else 0.72))
        if metaseq or fir:
            rod(bark_m, p_fork, Vector((lean_x * 1.2, lean_y * 1.2, height * 0.96)), base_r * 0.35, 8, 0.025)
        twig_Anchors = []
        n_primary = 7 if bush else 15 if (metaseq or fir) else 7 if (pear or pplum) else 8
        for j in range(n_primary):
            a1 = j * (2 * pi / n_primary) + ran(-0.26, 0.26)
            if metaseq or fir:
                t_h = 0.22 + 0.72 * (j / max(1, n_primary - 1))
                p_start = Vector((lean_x * t_h, lean_y * t_h, height * t_h))
                reach = radius * max(0.26, 1.18 - 0.88 * (j / max(1, n_primary - 1))) * ran(0.85, 1.12)
                p_mid = p_start + Vector((reach * 0.58 * cos(a1), reach * 0.58 * sin(a1), height * (0.04 if fir else 0.07)))
                r1 = base_r * max(0.16, 0.44 * (1.1 - t_h))
            else:
                z_st = fork_z * ran(0.72, 1.0) if not bush else ran(0.05, 0.28)
                p_start = Vector((lean_x * (z_st / max(0.2, fork_z)), lean_y * (z_st / max(0.2, fork_z)), z_st))
                reach = radius * ran(0.62, 0.96)
                p_mid = p_start + Vector((reach * 0.56 * cos(a1), reach * 0.56 * sin(a1), height * ran(0.24, 0.46)))
                r1 = base_r * (0.48 if not bush else 0.42)
            rod(bark_m, p_start, p_mid, r1, 7, r1 * 0.58)
            n_sec = 2 if (metaseq or fir or bush) else 3
            for s_idx in range(n_sec):
                a2 = a1 + (s_idx - (n_sec - 1) / 2) * ran(0.48, 0.74) + ran(-0.18, 0.18)
                p_sec = p_mid + Vector((reach * 0.46 * cos(a2), reach * 0.46 * sin(a2),
                                        height * (ran(-0.04, 0.09) if (fir or willow) else ran(0.08, 0.24))))
                rod(bark_m, p_mid, p_sec, r1 * 0.56, 6, r1 * 0.26)
                for tw_i in range(2 if bush else 3):
                    a3 = a2 + (tw_i - 1) * 0.62 + ran(-0.25, 0.25)
                    tw_len = radius * ran(0.22, 0.38)
                    dz_tw = -tw_len * ran(0.55, 1.15) if willow else tw_len * ran(0.05, 0.58)
                    p_tip = p_sec + Vector((tw_len * cos(a3), tw_len * sin(a3), dz_tw))
                    rod(bark_m, p_sec, p_tip, max(0.008, r1 * 0.25), 5, 0.005)
                    twig_Anchors.append((p_sec, p_tip, (p_tip - p_sec).normalized()))
        trunk = src(k + ' · 枝干')
        if pear:
            sprig_m, c_len, c_w, drp = 'sprig_pear', 1.18, 0.98, 0.06
        elif pplum:
            sprig_m, c_len, c_w, drp = 'sprig_purple_plum', 1.12, 0.92, 0.05
        elif willow:
            sprig_m, c_len, c_w, drp = 'sprig_willow', 2.35, 0.96, 0.72
        elif fir:
            sprig_m, c_len, c_w, drp = 'sprig_conifer', 1.15, 0.92, 0.08
        elif metaseq:
            sprig_m, c_len, c_w, drp = 'sprig_metaseq', 1.25, 0.88, 0.04
        elif bush:
            sprig_m, c_len, c_w, drp = ('sprig_purple_plum' if k == 'azalea' else 'sprig_conifer'), 0.68, 0.62, 0.05
        else:
            sprig_m, c_len, c_w, drp = 'sprig_plane', 1.48, 1.28, 0.08
        for p_sec, p_tip, d_tw in twig_Anchors:
            sc_c = ran(0.82, 1.24)
            put_sprig_cluster(sprig_m, p_sec.lerp(p_tip, 0.35), (d_tw + Vector((ran(-.3, .3), ran(-.3, .3), ran(.08, .3)))).normalized(), c_len * 0.88 * sc_c, c_w * 0.88 * sc_c, droop=drp * 0.6)
            put_sprig_cluster(sprig_m, p_tip - d_tw * 0.18, (d_tw + Vector((ran(-.25, .25), ran(-.25, .25), ran(-.1, .25)))).normalized(), c_len * sc_c, c_w * sc_c, droop=drp)
        canopy = src(k + ' · 树冠')
        return trunk, canopy

    def scatter_species(k, pts):
        trunk, leaves = make_tree_templates(k)
        verts = [(p[0], p[1], (p[3] if len(p) > 3 else 0.0) - 0.03) for p in pts]
        if not verts:
            return
        me = bpy.data.meshes.new(k)
        me.from_pydata(verts, [], [])
        for name, vals in [('size', [p[2] for p in pts]), ('spin', [ran(0, 6.28) for _ in pts])]:
            me.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', vals)
        o = obj(f'{k} · 散布 {len(pts)}', me, 'Campus_Vegetation')
        ng = bpy.data.node_groups.new('四季 · ' + k, 'GeometryNodeTree')
        for a in ['INPUT', 'OUTPUT']:
            ng.interface.new_socket(name='Geometry', in_out=a, socket_type='NodeSocketGeometry')
        link = ng.links.new
        inp = ng.nodes.new('NodeGroupInput'); outp = ng.nodes.new('NodeGroupOutput')
        inst = ng.nodes.new('GeometryNodeInstanceOnPoints'); join = ng.nodes.new('GeometryNodeJoinGeometry')
        link(inp.outputs[0], inst.inputs['Points']); link(join.outputs[0], inst.inputs['Instance']); link(inst.outputs[0], outp.inputs[0])
        evergreen = k in ('pine', 'bush', 'azalea')
        for j, source in enumerate([trunk, leaves]):
            info = ng.nodes.new('GeometryNodeObjectInfo'); info.inputs['Object'].default_value = source
            port = info.outputs['Geometry']
            if j == 1 and not evergreen:
                # Smoothly scale deciduous leaf clusters 1.0 -> 0.0 during Autumn->Winter (frames 555..615) so trees shed leaves WITHOUT a 1-frame pop!
                xform = ng.nodes.new('GeometryNodeTransform')
                c_sc = ng.nodes.new('ShaderNodeCombineXYZ')
                v_sc = ng.nodes.new('ShaderNodeValue')
                anim_season(v_sc.outputs[0], 'default_value', [1.0, 1.0, 1.0, 0.0], owner=ng)
                for ax_i in ('X', 'Y', 'Z'):
                    link(v_sc.outputs[0], c_sc.inputs[ax_i])
                link(port, xform.inputs['Geometry'])
                link(c_sc.outputs[0], xform.inputs['Scale'])
                port = xform.outputs['Geometry']
            link(port, join.inputs[0])
        sz_attr = ng.nodes.new('GeometryNodeInputNamedAttribute'); sz_attr.data_type = 'FLOAT'; sz_attr.inputs['Name'].default_value = 'size'
        sz_mult = ng.nodes.new('ShaderNodeMath'); sz_mult.operation = 'MULTIPLY'
        link(sz_attr.outputs['Attribute'], sz_mult.inputs[0])
        anim_season(sz_mult.inputs[1], 'default_value', [0.98, 1.07, 1.01, 0.98], owner=ng)
        link(sz_mult.outputs['Value'], inst.inputs['Scale'])
        sp_attr = ng.nodes.new('GeometryNodeInputNamedAttribute'); sp_attr.data_type = 'FLOAT'; sp_attr.inputs['Name'].default_value = 'spin'
        comb = ng.nodes.new('ShaderNodeCombineXYZ')
        link(sp_attr.outputs['Attribute'], comb.inputs['Z']); link(comb.outputs[0], inst.inputs['Rotation'])
        o.modifiers.new('植被分布 · 四季', 'NODES').node_group = ng

    for k, p in D['plants'].items():
        scatter_species(k, p)

    # 10. Four Seasonal Geometry Layers — Smooth Vertical Scale Cross-Fades (ZERO single-frame pops!)
    def bind_season_visibility(objects_list, active_season_idx):
        # Static frames 1..12 + smooth Bezier Z-scale emergence/recession across frames 101..700!
        scale_z_4 = [1.0 if i == active_season_idx else 0.001 for i in range(4)]
        loc_z_4 = [0.0 if i == active_season_idx else -0.35 for i in range(4)]
        for o in objects_list:
            for fr, s_idx, _ in SEASON_START_FRAMES:
                o.scale = (1.0, 1.0, scale_z_4[s_idx])
                o.location.z = loc_z_4[s_idx]
                o.keyframe_insert(data_path='scale', frame=fr)
                o.keyframe_insert(data_path='location', frame=fr)
            for fr, s_idx in SMOOTH_SEASON_CURVE:
                o.scale = (1.0, 1.0, scale_z_4[s_idx])
                o.location.z = loc_z_4[s_idx]
                o.keyframe_insert(data_path='scale', frame=fr)
                o.keyframe_insert(data_path='location', frame=fr)
            apply_smooth_after_100(o)

    fx0, fy0, fx1, fy1 = D['flower_sea']
    nx_f, ny_f = 30, 34
    f_pts, f_faces = [], []
    for ix in range(nx_f + 1):
        ux = fx0 + 2.0 + (fx1 - fx0 - 4.0) * (ix / nx_f)
        for iy in range(ny_f + 1):
            uy = fy0 + 2.0 + (fy1 - fy0 - 4.0) * (iy / ny_f)
            f_pts.append((ux, uy, 0.56 + 0.16 * sin(ux * 0.19) * cos(uy * 0.17) + ran(-0.06, 0.08)))
            if ix > 0 and iy > 0:
                k_f = len(f_pts) - 1
                f_faces.append((k_f - (ny_f + 2), k_f - 1, k_f, k_f - (ny_f + 1)))
    box('lime', (fx0 + fx1) / 2, (fy0 + fy1) / 2, 0.26, fx1 - fx0 - 4.2, fy1 - fy0 - 4.2, 0.48)
    A.put('rapeseed', f_pts, f_faces)
    for bx_s, by_s, bw_s, bd_s in [(5, -180, 10.2, 1.6), (43.2, -236.4, 22.0, 1.2)]:
        box('petalPink', bx_s, by_s, 0.72, bw_s, bd_s, 0.22)
    spring_obj = done('春季专属 · 金色油菜花海与门前春花坛', 'Season_Spring')
    bind_season_visibility([spring_obj], 0)

    for lx, ly, rx, ry, cnt in [(-252, -32, 14, 10, 60), (-220, -28, 12, 9, 45)]:
        for _ in range(cnt):
            ang_l = ran(0, 2 * pi); rad_l = sqrt(ran(0, 1))
            px, py = lx + rx * rad_l * cos(ang_l), ly + ry * rad_l * sin(ang_l)
            rod('lotusLeaf', (px, py, -0.045), (px, py, -0.025), ran(0.32, 0.58), 10)
            if ran(0, 1) < 0.28:
                blob('lotusPink' if ran(0, 1) < 0.75 else 'petalWhite', px + ran(-.15, .15), py + ran(-.15, .15), 0.12, 0.14, 0.14, 0.16, 6, 0.1)
    summer_obj = done('夏季专属 · 绿思湖荷叶荷花', 'Season_Summer')
    bind_season_visibility([summer_obj], 1)

    for ax0, ay0, ax1, ay1, cnt in [
        (-265, -72, -170, -48, 360), (-324, -84, -270, -10, 260), (-554, -126, -480, -76, 220),
        (-515, -234, -503, -138, 160), (-38, -184, -27, -12, 150), (38, -184, 49, -12, 150), (-185, -8, 150, 12, 220),
    ]:
        for _ in range(cnt):
            ls = ran(0.22, 0.46)
            box(rng.choice(['fallGold', 'fallRed', 'autumn']), ran(ax0, ax1), ran(ay0, ay1), 0.088, ls, ls * 0.65, 0.014, ran(0, pi))
    autumn_obj = done('秋季专属 · 全校林荫道与湖岸飘落金秋落叶层', 'Season_Autumn')
    bind_season_visibility([autumn_obj], 2)

    for sx, sy, sz, sw, sd, sh, sang in snow_boxes:
        box('snow', sx, sy, sz, sw, sd, sh, sang)
    for rx, ry, rz, rw, rd, rh in snow_hip_roofs:
        u = rw / 2; v = rd / 2; l = min(u, v) * .92
        A.put('snow', [(rx + a, ry + b, rz + t) for t, U, V in [(0, u, v), (rh, u - l, v - l)] for a, b in [(-U, -V), (U, -V), (U, V), (-U, V)]], cubeF)
    for poly in D['L']:
        rim('snow', poly[::2] + poly[:1], 0.16, 0.36, 0.05)
    winter_obj = done('冬季专属 · 全校屋顶、折桥与绿篱三维积雪层', 'Season_Winter')
    bind_season_visibility([winter_obj], 3)

    # 11. Featured Animated Campus Kittens (keep kittens alive; hide cyclist follow-target for pure drone film!)
    built_cats, hero_cyclist = cats_and_cyclist_v5.build_all_kittens_and_cyclist(s, D, TEX_DIR, MODEL_DIR)
    for o_cyc in bpy.data.collections['Shared_Bike_Rider'].objects:
        o_cyc.hide_render = True
        o_cyc.hide_set(True)

    # 12. Cinematic 4-Season Physical Sky + Volumetric Atmospheric Mist + Streetlamps & Warm Window Glow
    def add_point_light(n, loc, watts, r, colr=(1, .68, .36)):
        a = bpy.data.lights.new(n, 'POINT')
        a.color = colr; a.shadow_soft_size = r
        anim_season_tod(a, 'energy', lambda s_i, t_i: [0.0, watts * 0.32, watts][t_i], owner=a)
        return obj(n, a, 'Lighting', loc)

    for j, lamp_pt in enumerate(D['lamps']):
        x, y = lamp_pt[0], lamp_pt[1]
        zl = lamp_pt[2] if len(lamp_pt) > 2 else 0.0
        if (abs(x - 18) < 56 and y < -205) or (abs(x - (-509)) < 26 and y < -236):
            continue
        rod('edge', (x, y, zl), (x, y, zl + 7.6), .087, 7, .054)
        rod('key', (x, y, zl), (x, y, zl + 1.55), .118)
        rod('edge', (x, y, zl + 7.15), (x + 1.42, y, zl + 7.61), .039)
        box('light', x + 1.43, y, zl + 7.59, .75, .29, .14)
        if j % 4 == 0:
            add_point_light('路灯 · ' + str(j), (x + 1.43, y, zl + 7.26), 340, .68)
    done('全校行道灯', 'Lighting')

    for sock, power, owner_nt in night_sockets:
        anim_season_tod(sock, 'default_value', lambda s_i, t_i, pw=power: [0.0, pw * 0.18, pw * 0.90][t_i], owner=owner_nt)

    s.world = bpy.data.worlds.new('淮北滨湖 · 电影级四季物理天光')
    s.world.use_nodes = True
    w_nt = s.world.node_tree
    sky = w_nt.nodes.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'NISHITA'
    except Exception:
        sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = False
    bg = next(n for n in w_nt.nodes if n.type == 'BACKGROUND')
    w_nt.links.new(sky.outputs[0], bg.inputs['Color'])

    # Bounded High-Altitude Physical Volumetric Atmospheric Scatter (`Volume Scatter`) for aerial perspective & Tyndall warmth!
    vol_mat = bpy.data.materials.new('大气高空轻薄体积雾 · Volume_Scatter')
    vol_mat.use_nodes = True
    v_nt = vol_mat.node_tree
    for nd in list(v_nt.nodes):
        if nd.type != 'OUTPUT_MATERIAL':
            v_nt.nodes.remove(nd)
    v_out = next(nd for nd in v_nt.nodes if nd.type == 'OUTPUT_MATERIAL')
    v_scat = v_nt.nodes.new('ShaderNodeVolumeScatter')
    v_scat.inputs['Anisotropy'].default_value = 0.62
    anim_season(v_scat.inputs['Density'], 'default_value', [0.00014, 0.00008, 0.00019, 0.00028], owner=v_nt)
    anim_season(v_scat.inputs['Color'], 'default_value', [
        (0.86, 0.93, 1.00, 1.0),
        (0.88, 0.95, 1.00, 1.0),
        (1.00, 0.84, 0.66, 1.0),
        (0.80, 0.88, 0.98, 1.0),
    ], owner=v_nt)
    v_nt.links.new(v_scat.outputs['Volume'], v_out.inputs['Volume'])

    vol_me = bpy.data.meshes.new('Atmospheric_Volume_Domain_Mesh')
    vx0, vx1, vy0, vy1, vz0, vz1 = -1650.0, 1650.0, -1150.0, 1350.0, -2.0, 320.0
    vol_verts = [(vx0, vy0, vz0), (vx1, vy0, vz0), (vx1, vy1, vz0), (vx0, vy1, vz0),
                 (vx0, vy0, vz1), (vx1, vy0, vz1), (vx1, vy1, vz1), (vx0, vy1, vz1)]
    vol_faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    vol_me.from_pydata(vol_verts, [], vol_faces)
    vol_me.materials.append(vol_mat)
    vol_obj = obj('高空轻薄体积雾域 · Volume_Scatter_Domain', vol_me, 'Lighting', (0, 0, 0))
    vol_obj.display_type = 'BOUNDS'
    if hasattr(vol_obj, 'visible_shadow'):
        vol_obj.visible_shadow = False

    # Cycles Mist Pass + Compositor Atmospheric Depth-Mist & Cinematic Fog Glow (`Fog Glow`)
    vl = s.view_layers[0]
    vl.use_pass_mist = True
    s.world.mist_settings.use_mist = True
    s.world.mist_settings.start = 130.0
    s.world.mist_settings.depth = 1550.0
    s.world.mist_settings.falloff = 'QUADRATIC'

    s.use_nodes = True
    c_nt = s.node_tree if hasattr(s, 'node_tree') and s.node_tree else getattr(s, 'compositing_node_group', None)
    if c_nt is not None:
        try:
            rl = next((n for n in c_nt.nodes if n.type == 'R_LAYERS'), None)
            comp_out = next((n for n in c_nt.nodes if n.type in ('COMPOSITE', 'GROUP_OUTPUT')), None)
            if rl and comp_out and 'Mist' in rl.outputs:
                mix_mist = c_nt.nodes.new('CompositorNodeMixRGB')
                mix_mist.blend_type = 'MIX'
                mst_mul = c_nt.nodes.new('CompositorNodeMath')
                mst_mul.operation = 'MULTIPLY'
                anim_season(mst_mul.inputs[1], 'default_value', [0.16, 0.08, 0.14, 0.24], owner=c_nt)
                anim_season(mix_mist.inputs[2], 'default_value', [
                    (0.80, 0.88, 0.96, 1.0),
                    (0.78, 0.87, 0.97, 1.0),
                    (0.95, 0.80, 0.62, 1.0),
                    (0.73, 0.81, 0.92, 1.0),
                ], owner=c_nt)
                c_nt.links.new(rl.outputs['Mist'], mst_mul.inputs[0])
                c_nt.links.new(mst_mul.outputs[0], mix_mist.inputs[0])
                c_nt.links.new(rl.outputs['Image'], mix_mist.inputs[1])

                img_tail = mix_mist.outputs['Image']
                try:
                    glare = c_nt.nodes.new('CompositorNodeGlare')
                    if hasattr(glare, 'glare_type'):
                        glare.glare_type = 'FOG_GLOW'
                    if hasattr(glare, 'quality'):
                        glare.quality = 'MEDIUM'
                    if hasattr(glare, 'threshold'):
                        glare.threshold = 0.88
                    if hasattr(glare, 'size'):
                        glare.size = 7
                    if hasattr(glare, 'mix'):
                        glare.mix = -0.65
                    if 'Threshold' in glare.inputs:
                        glare.inputs['Threshold'].default_value = 0.88
                    if 'Strength' in glare.inputs:
                        glare.inputs['Strength'].default_value = 0.25
                    c_nt.links.new(img_tail, glare.inputs['Image'])
                    img_tail = glare.outputs['Image']
                except Exception as eg:
                    print("Fog Glow node setup note:", eg)

                in_sock = comp_out.inputs.get('Image') or comp_out.inputs[0]
                c_nt.links.new(img_tail, in_sock)
        except Exception as e_comp:
            print("Compositor mist/glare setup note:", e_comp)

    sun = bpy.data.lights.new('太阳 · 滨湖', 'SUN')
    sun.angle = radians(1.15)  # Crisp dappled leaf shadow definition!
    so = obj('太阳 · 东经116.87° 北纬33.91°', sun, 'Lighting', (0, 0, 500))

    SEASON_SUN_COLOR_DAY = [
        (1.00, 0.95, 0.88),  # Spring morning
        (1.00, 0.98, 0.94),  # Summer midday
        (1.00, 0.76, 0.48),  # Autumn Golden Hour warm sunset!
        (0.88, 0.94, 1.00),  # Winter crisp cool light!
    ]
    SEASON_SUN_ENERGY_DAY = [5.8, 8.2, 7.4, 4.8]
    SEASON_SKY_STRENGTH_DAY = [0.105, 0.118, 0.088, 0.118]
    SEASON_AEROSOL = [1.20, 0.90, 1.55, 1.90]
    SEASON_DECL = [8, 22, -12, -22]

    # Keyframe static audit frames 1..12
    for fr, s_idx, t_idx in SEASON_START_FRAMES:
        dec = radians(SEASON_DECL[s_idx]); lat = radians(33.912)
        hour = radians([36, 20, 52, 34][s_idx]) if t_idx == 0 else math.acos((sin(radians(7)) - sin(lat) * sin(dec)) / (cos(lat) * cos(dec)))
        vec = Vector((-cos(dec) * sin(hour), cos(lat) * sin(dec) - sin(lat) * cos(dec) * cos(hour), sin(lat) * sin(dec) + cos(lat) * cos(dec) * cos(hour)))
        so.rotation_euler = (-vec).to_track_quat('-Z', 'Y').to_euler()
        so.keyframe_insert(data_path='rotation_euler', frame=fr)
        sky.sun_elevation = math.asin(vec.z)
        sky.sun_rotation = atan2(-vec.x, vec.y)
        sky.aerosol_density = SEASON_AEROSOL[s_idx]
        sky.keyframe_insert(data_path='sun_elevation', frame=fr)
        sky.keyframe_insert(data_path='sun_rotation', frame=fr)
        sky.keyframe_insert(data_path='aerosol_density', frame=fr)
        bg.inputs['Strength'].default_value = [SEASON_SKY_STRENGTH_DAY[s_idx], 0.21, 0.014][t_idx]
        bg.inputs['Strength'].keyframe_insert(data_path='default_value', frame=fr)
        sun.energy = [SEASON_SUN_ENERGY_DAY[s_idx], 3.9, 0.0][t_idx]
        sun.color = [SEASON_SUN_COLOR_DAY[s_idx], (1.0, 0.49, 0.22), (0.32, 0.42, 1.0)][t_idx]
        sun.keyframe_insert(data_path='energy', frame=fr)
        sun.keyframe_insert(data_path='color', frame=fr)

    # Smooth Dynamic Solar & Nishita Sky Evolution across V6 30s Drone Film (Frames 101..1000 = 900 frames @ 30fps):
    #   Spring Morning (101..280) -> Summer High Noon (310..470) -> Autumn Transition (530..660) ->
    #   Golden-Hour Slanting Amber Sunset on Library & Emblem (675..810) -> Winter Dusk Twilight & Warm Lamps (845..1000)!
    sun.angle = radians(0.86)  # Crisp dappled foliage shadows (`斑驳碎影`)!
    DYNAMIC_SUN_KEYS = [
        # (frame, elev_deg, azim_deg_from_south, sun_energy, sun_rgb, sky_strength, aerosol)
        (101,  22.5, -56.0, 5.4, (1.00, 0.95, 0.86), 0.105, 1.18),  # Spring柔和清新春日晨光
        (235,  37.0, -28.0, 6.9, (1.00, 0.97, 0.92), 0.115, 1.02),  # Spring->Summer平滑重叠过渡
        (335,  59.5,   4.0, 8.6, (1.00, 0.99, 0.95), 0.124, 0.84),  # Summer高角度明亮日光·清晰树影与湖面倒影
        (455,  46.0,  30.0, 7.9, (1.00, 0.94, 0.83), 0.112, 1.04),  # Summer->Autumn平滑重叠过渡
        (565,  27.5,  52.0, 7.5, (1.00, 0.84, 0.60), 0.098, 1.36),  # Autumn二期金秋午后暖光
        (685,  13.8,  66.0, 7.6, (1.00, 0.70, 0.38), 0.082, 1.62),  # Golden Hour重返图书馆·低角度暖琥珀夕阳斜射!
        (765,  10.2,  73.0, 6.4, (1.00, 0.64, 0.33), 0.072, 1.74),  # Golden Hour高潮·玻璃幕墙与立体校徽浓郁暖金反光!
        (850,  11.5,  48.0, 3.8, (0.85, 0.93, 1.00), 0.088, 1.92),  # Autumn->Winter平滑重叠·清冷通透冬日斜光与渐进薄雪
        (1000,  3.4,  58.0, 1.1, (0.74, 0.83, 1.00), 0.032, 2.12),  # Winter冬日黄昏微光与轻雾·路灯与建筑窗户暖光柔和点亮!
    ]
    for fr, el_d, az_d, s_en, s_col, sk_st, aer in DYNAMIC_SUN_KEYS:
        el = radians(el_d); az = radians(az_d)
        # Vector pointing FROM ground TOWARD sun (+Y North, +X East, az=0 is due South -Y, az<0 is East +X, az>0 is West -X)
        sun_dir = Vector((-cos(el) * sin(az), -cos(el) * cos(az), sin(el))).normalized()
        so.rotation_euler = (-sun_dir).to_track_quat('-Z', 'Y').to_euler()
        so.keyframe_insert(data_path='rotation_euler', frame=fr)
        sky.sun_elevation = el
        sky.sun_rotation = atan2(-sun_dir.x, sun_dir.y)
        sky.aerosol_density = aer
        sky.keyframe_insert(data_path='sun_elevation', frame=fr)
        sky.keyframe_insert(data_path='sun_rotation', frame=fr)
        sky.keyframe_insert(data_path='aerosol_density', frame=fr)
        bg.inputs['Strength'].default_value = sk_st
        bg.inputs['Strength'].keyframe_insert(data_path='default_value', frame=fr)
        sun.energy = s_en
        sun.color = s_col
        sun.keyframe_insert(data_path='energy', frame=fr)
        sun.keyframe_insert(data_path='color', frame=fr)

    for id_obj in (so, sun, w_nt):
        apply_smooth_after_100(id_obj)

    # 13. Dedicated Verification Cameras (总览 + ① through ⑦ + ⑧快递站 + 小猫/单车特写) & 1200-Frame Tour Camera!
    def cam(n, eye, focus, lens=32, ortho_scale=None):
        ca = bpy.data.cameras.new(n); ca.clip_end = 22000; ca.clip_start = .15
        if ortho_scale:
            ca.type = 'ORTHO'; ca.ortho_scale = ortho_scale
        else:
            ca.lens = lens
        o = obj(n, ca, 'Cameras', eye)
        o.rotation_euler = (Vector(focus) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        return o

    cam('V00_全校1比1总俯视图', (-55, 130, 1650), (-55, 130, 0), ortho_scale=2120)
    cam('V01_①正大门_门前外广场与双塔校名墙', (24, -296, 11.5), (18, -232, 8.5), 29)
    cam('V01b_①正大门_斜俯瞰与骑车小人起点', (56, -312, 36.0), (14, -232, 7.0), 31)
    cam('V01c_①正大门内侧_橘猫与骑车特写', (-5.2, -217.2, 0.85), (-7.8, -214.0, 0.32), 40)
    cam('V02_②西南门_仅门卫室与闸机无校名', (-505, -288, 7.5), (-511, -252, 2.6), 30)
    cam('V03_③图书馆与西向红砖坡顶行政楼_全貌', (-12, -162, 62.0), (46, -22, 16.0), 28)
    cam('V03b_③行政楼西正立面与礼宾广场特写', (38, -114, 18.5), (94, -105, 11.0), 30)
    cam('V03c_③图书馆大阶梯与三花小猫特写', (-11.6, 28.2, 0.85), (-14.5, 31.2, 0.30), 40)
    cam('V04_④绿思湖折桥_无直桥无南岸亭子俯瞰', (-224, -92, 46.0), (-212, -26, 1.0), 28)
    cam('V04b_④绿思湖折桥与奶牛猫近景', (-208.2, -12.2, 1.35), (-202.5, -8.0, 0.45), 35)
    cam('V05_⑤一期食堂建筑群_澡堂医务室超市全景', (-684, -112, 54.0), (-716, -190, 5.0), 26)
    cam('V05b_⑤超市医务室澡堂立体标签与狸花猫近景', (-704, -142, 10.5), (-742, -184, 5.2), 27)
    cam('V06_⑥二期建筑群_红顶幼儿园二期食堂蓝跑道高层群', (145, 96, 138.0), (325, 335, 16.0), 28)
    cam('V06b_⑥红顶幼儿园与二期食堂近景', (42, 218, 34.0), (96, 268, 7.0), 30)
    cam('V07_⑦西侧山体_无西湖真实山岩山林与围栏', (-735, -275, 58.0), (-915, -45, 32.0), 28)
    cam('V08_⑧快递站菜鸟驿站_斜向海川路与图书馆后山坡', (-202, 148, 34.0), (-142, 196, 5.0), 29)
    cam('V10_⑩图书馆正面仰视与顶部立体校徽特写', (8.0, 2.0, 13.5), (8.0, 55.6, 33.5), 31)
    cam('V10b_⑩图书馆顶部立体校徽近景特写', (8.0, 26.0, 32.0), (8.0, 55.5, 43.5), 50)

    # =========================================================================
    # V6 ANTI-VERTIGO 30-SECOND (900 FRAMES @ 30FPS, SCENE 101..1000) CINEMATIC DRONE FLIGHT
    #   - Single unified C² Clamped Cubic B-Spline + Arc-Length Uniform Reparameterization + Gentle Cosine Ease-In/Out
    #   - Continuous Quaternion B-Spline Orientation (zero roll, strict angular-velocity cap <= 12.5 deg/s, zero whip!)
    # =========================================================================
    SLOW_DRONE_CONTROL_POINTS = [
        # --- SEG 1 (101..280 | 0~6s): South Gate Central Entry -> Straight Mingde Axis to Library ---
        (101,  (5.2, -304.0, 14.2), (6.5,  56.0, 29.0), 26.0),
        (160,  (5.5, -222.0, 16.0), (7.2,  56.0, 31.0), 26.5),
        (225,  (6.8, -124.0, 19.5), (7.8,  56.0, 34.0), 27.5),
        (280,  (7.5,  -42.0, 24.5), (8.0,  56.0, 36.5), 28.5),

        # --- SEG 2 (281..490 | 6~13s): Gentle Climb & Wide Sweeping Arc over Phase-1 Core ---
        (335,  (-58.0,  -68.0, 58.0), (-145.0, -18.0, 12.0), 28.5),
        (415,  (-235.0, -86.0, 88.0), (-415.0,  -5.0, 10.0), 28.0),
        (490,  (-415.0,  -8.0, 96.0), (-575.0,  28.0, 12.0), 28.0),

        # --- SEG 3 (491..670 | 13~19s): Ultra-Smooth Curve across Phase-2 Full District ---
        (555,  (-195.0, 155.0, 94.0), (85.0,  255.0, 18.0), 28.5),
        (615,  (125.0,  235.0, 90.0), (385.0, 315.0, 20.0), 28.5),
        (670,  (315.0,  205.0, 82.0), (475.0, 285.0, 16.0), 29.0),

        # --- SEG 4 (671..820 | 19~24s): Graceful Return & Low Wide-Radius Slow Orbit of Library ---
        (725,  (138.0,   42.0, 48.0), (14.0,  66.0, 31.0), 30.0),
        (775,  (52.0,   -28.0, 30.5), (8.0,   58.0, 35.5), 31.0),
        (820,  (-26.0,  -34.0, 31.5), (8.0,   58.0, 35.0), 30.5),

        # --- SEG 5 (821..1000 | 24~30s): Pull-Back & Climb to Full Campus Panorama Finale ---
        (885,  (-10.0, -168.0,  88.0), (8.0,  68.0, 26.0), 29.0),
        (945,  (4.0,   -335.0, 166.0), (4.0,  82.0, 20.0), 28.0),
        (1000, (8.0,   -475.0, 232.0), (-8.0, 95.0, 16.0), 27.5),
    ]

    def eval_clamped_cubic_bspline(ctrl_vals, u_norm):
        """Evaluates a C² continuous clamped degree-3 B-spline over u_norm in [0.0, 1.0] via Cox-de Boor / De Boor's algorithm."""
        n = len(ctrl_vals) - 1
        p = 3
        u = max(0.0, min(1.0, float(u_norm)))
        if u >= 1.0 - 1e-9:
            return ctrl_vals[-1]
        if u <= 1e-9:
            return ctrl_vals[0]
        m_int = n - p + 1
        knots = [0.0] * (p + 1) + [j / m_int for j in range(1, m_int)] + [1.0] * (p + 1)
        k = p
        for idx in range(p, n + 1):
            if knots[idx] <= u < knots[idx + 1]:
                k = idx
                break
        d = [ctrl_vals[j + k - p] for j in range(p + 1)]
        for r in range(1, p + 1):
            for j in range(p, r - 1, -1):
                denom = knots[j + 1 + k - r] - knots[j + k - p]
                alpha = 0.0 if denom < 1e-9 else (u - knots[j + k - p]) / denom
                d[j] = d[j - 1] * (1.0 - alpha) + d[j] * alpha
        return d[p]

    from mathutils import Quaternion
    ctrl_frames = [pt[0] for pt in SLOW_DRONE_CONTROL_POINTS]
    ctrl_eyes = [Vector(pt[1]) for pt in SLOW_DRONE_CONTROL_POINTS]
    ctrl_tgts = [Vector(pt[2]) for pt in SLOW_DRONE_CONTROL_POINTS]
    ctrl_lens = [float(pt[3]) for pt in SLOW_DRONE_CONTROL_POINTS]
    n_ctrl = len(SLOW_DRONE_CONTROL_POINTS)

    ctrl_qvecs = []
    prev_q = None
    for e_pt, t_pt in zip(ctrl_eyes, ctrl_tgts):
        q = (t_pt - e_pt).normalized().to_track_quat('-Z', 'Y')
        if prev_q is not None and q.dot(prev_q) < 0.0:
            q = Quaternion((-q.w, -q.x, -q.y, -q.z))
        prev_q = q
        ctrl_qvecs.append(Vector((q.w, q.x, q.y, q.z)))

    N_ARC = 2000
    u_grid = [i / N_ARC for i in range(N_ARC + 1)]
    p_grid = [eval_clamped_cubic_bspline(ctrl_eyes, ug) for ug in u_grid]
    cum_len = [0.0]
    for i in range(1, N_ARC + 1):
        cum_len.append(cum_len[-1] + (p_grid[i] - p_grid[i - 1]).length)
    tot_len = max(1e-6, cum_len[-1])

    anchor_u = [i / (n_ctrl - 1) for i in range(n_ctrl)]
    anchor_s = [cum_len[min(N_ARC, int(round(au * N_ARC)))] / tot_len for au in anchor_u]

    def frame_to_smooth_s(fr):
        if fr <= ctrl_frames[0]:
            return 0.0
        if fr >= ctrl_frames[-1]:
            return 1.0
        for i in range(n_ctrl - 1):
            if ctrl_frames[i] <= fr <= ctrl_frames[i + 1]:
                lt = (fr - ctrl_frames[i]) / max(1e-6, ctrl_frames[i + 1] - ctrl_frames[i])
                return anchor_s[i] + lt * (anchor_s[i + 1] - anchor_s[i])
        return 1.0

    raw_s_arr = []
    for idx_f, fr in enumerate(range(101, 1001)):
        tau = idx_f / 899.0
        s_val = frame_to_smooth_s(fr)
        ease_tau = tau * tau * (3.0 - 2.0 * tau)
        raw_s_arr.append(0.86 * s_val + 0.14 * ease_tau)
    smooth_s_arr = list(raw_s_arr)
    for _ in range(3):
        nxt = list(smooth_s_arr)
        for i in range(1, len(smooth_s_arr) - 1):
            w_r = min(i, len(smooth_s_arr) - 1 - i, 18)
            nxt[i] = sum(smooth_s_arr[i - w_r:i + w_r + 1]) / (2 * w_r + 1)
        smooth_s_arr = nxt

    def s_to_bspline_u(s_target):
        target_d = max(0.0, min(tot_len, s_target * tot_len))
        lo, hi = 0, N_ARC
        while lo < hi:
            mid = (lo + hi) // 2
            if cum_len[mid] < target_d:
                lo = mid + 1
            else:
                hi = mid
        if lo == 0:
            return 0.0
        d0, d1 = cum_len[lo - 1], cum_len[lo]
        frac = 0.0 if (d1 - d0) < 1e-9 else (target_d - d0) / (d1 - d0)
        return ((lo - 1) + frac) / N_ARC

    bldg_clearance = []
    for b in D['B']:
        bh = 53.0 if b['id'] == 'BH001' else 49.0 if b['kind'] in ('tower', 'residence') else 26.0
        for bx, by, bw, bd in b['boxes']:
            bldg_clearance.append((bx - bw / 2 - 4, bx + bw / 2 + 4, by - bd / 2 - 4, by + bd / 2 + 4, bh + 5.0))
    bldg_clearance.append((-36.5, -16.5, -238.0, -226.0, 27.0))

    CAM_V6_NAME = '00 慢速无人机四季航拍主相机 · Drone_V6_Cam'
    tour_ca = bpy.data.cameras.new(CAM_V6_NAME)
    tour_ca.clip_start = 0.20; tour_ca.clip_end = 22000
    tour_obj = obj(CAM_V6_NAME, tour_ca, 'Cameras', SLOW_DRONE_CONTROL_POINTS[0][1])
    tour_obj.rotation_mode = 'QUATERNION'

    MAX_OMEGA_RAD_PER_FRAME = radians(12.5) / 30.0
    prev_quat = None
    for idx_f, fr in enumerate(range(101, 1001)):
        u_b = s_to_bspline_u(smooth_s_arr[idx_f])
        p_eye = eval_clamped_cubic_bspline(ctrl_eyes, u_b).copy()
        l_val = float(eval_clamped_cubic_bspline(ctrl_lens, u_b))
        p_eye.z = max(p_eye.z, 13.5)
        for x0, x1, y0, y1, min_h in bldg_clearance:
            if x0 <= p_eye.x <= x1 and y0 <= p_eye.y <= y1:
                p_eye.z = max(p_eye.z, min_h)

        qv = eval_clamped_cubic_bspline(ctrl_qvecs, u_b)
        q_des = Quaternion((qv[0], qv[1], qv[2], qv[3])).normalized()
        fwd_v = q_des @ Vector((0.0, 0.0, -1.0))
        q_des = fwd_v.normalized().to_track_quat('-Z', 'Y')
        if prev_quat is not None:
            if q_des.dot(prev_quat) < 0.0:
                q_des = Quaternion((-q_des.w, -q_des.x, -q_des.y, -q_des.z))
            q_diff = prev_quat.rotation_difference(q_des)
            if q_diff.angle > MAX_OMEGA_RAD_PER_FRAME:
                q_des = prev_quat.slerp(q_des, MAX_OMEGA_RAD_PER_FRAME / q_diff.angle)
                fwd_c = q_des @ Vector((0.0, 0.0, -1.0))
                q_des = fwd_c.normalized().to_track_quat('-Z', 'Y')
                if q_des.dot(prev_quat) < 0.0:
                    q_des = Quaternion((-q_des.w, -q_des.x, -q_des.y, -q_des.z))
        prev_quat = q_des.copy()

        tour_obj.location = p_eye
        tour_obj.rotation_quaternion = q_des
        tour_ca.lens = l_val
        tour_obj.keyframe_insert(data_path='location', frame=fr)
        tour_obj.keyframe_insert(data_path='rotation_quaternion', frame=fr)
        tour_ca.keyframe_insert(data_path='lens', frame=fr)
    apply_smooth_after_100(tour_obj)
    apply_smooth_after_100(tour_ca)

    s.camera = tour_obj
    s.render.fps = 30
    s.frame_start = 101
    s.frame_end = 1000
    s.frame_set(265)
    s.render.resolution_x = 2560
    s.render.resolution_y = 1440
    s.render.resolution_percentage = 100
    s.render.use_persistent_data = True
    s.cycles.samples = 56
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.025
    if hasattr(s.cycles, 'use_animated_seed'):
        s.cycles.use_animated_seed = False
    s.cycles.seed = 2026
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 2
    s.cycles.volume_bounces = 0
    if hasattr(s.cycles, 'volume_step_rate'):
        s.cycles.volume_step_rate = 3.0
    if hasattr(s.cycles, 'volume_preview_step_rate'):
        s.cycles.volume_preview_step_rate = 3.0
    s.cycles.transparent_max_bounces = 8
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 0.05

    # 14. Programmatic Self-Checks (Mandatory QA Assertions!)
    bench_objs = [o.name for o in bpy.data.objects if ('长椅' in o.name or 'bench' in o.name.lower() or '石凳' in o.name)]
    assert len(bench_objs) == 0, f"BENCH VIOLATION: Found bench objects {bench_objs}!"
    lake_objs = [o.name for o in C['Green_Lake'].objects]
    assert not any(('拱桥' in n or '直桥' in n) for n in lake_objs), f"GREEN LAKE STRAIGHT BRIDGE VIOLATION: {lake_objs}"
    sw_texts = [o.data.body for o in C['Southwest_Gate'].objects if o.type == 'FONT']
    assert not any('淮北师范大学' in t for t in sw_texts), f"SW GATE VIOLATION: Found school name text {sw_texts}"

    # Save v5 blend safely (original pre-v5 campus_master.blend already backed up in Backup/pre_v5_20261226_campus_master.blend)
    v5_blend = PROJECT_DIR / 'campus_v5_1to1.blend'
    master_blend = PROJECT_DIR / 'campus_master.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(v5_blend), compress=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(master_blend), compress=True)

    summary = {
        'gpu_backend': chosen_backend,
        'cycles_device': s.cycles.device,
        'total_objects': len(bpy.data.objects),
        'bench_count': len(bench_objs),
        'sw_gate_school_name_texts': len(sw_texts),
        'green_lake_objects': lake_objs,
        'kittens': [c.name for c in built_cats],
        'hero_cyclist': hero_cyclist.name,
        'saved_blend': str(v5_blend),
    }
    print("V5_BUILD_SUCCESS:", json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == '__main__':
    build_complete_v5_scene()
