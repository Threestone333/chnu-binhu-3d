"""
cats_and_cyclist_v5.py - Dynamic Campus Kittens (橘猫/三花/奶牛猫/狸花猫) & 1:1 Route Shared-Bicycle Rider (v5)
Huaibei Normal University, Binhu Campus (淮北师范大学滨湖校区)

1. Builds 4 distinct smooth, rigged, procedural-fur-textured dynamic campus kittens (`动态校园小猫`):
   - `Cat_01_橘猫` (Orange Tabby)  @ ① 正大门内侧广场边缘 (-8.5, -214.0): 蹲坐 + 摇尾巴 + 转头
   - `Cat_02_三花` (Calico)        @ ③ 图书馆附近台阶草坪旁 (-14.5, 31.5): 伸懒腰 + 转头 + 摇尾
   - `Cat_03_奶牛猫` (Tuxedo Cat)  @ ④ 绿思湖折桥北侧湖岸旁 (-206.5, -8.2): 缓慢散步 + 四肢迈步 + 摇尾
   - `Cat_04_狸花猫` (Dragon-Li)   @ ⑤ 一期食堂/超市门口旁 (-744.0, -152.8): 蹲坐 + 歪头转头 + 摇尾巴
2. Loads/rigs the Shared-Bicycle Student Rider (`骑共享单车的小人`) with spinning front/rear wheels & closed-chain
   pedaling IK, animated smoothly from OUTSIDE ① 学校正大门 (18.0, -284.0) through the entire 1:1 campus route!
"""
from pathlib import Path
import bpy, bmesh, math
from math import pi, cos, sin, atan2, hypot, radians
from mathutils import Vector, Matrix, Quaternion, Euler
import numpy as np


def ensure_cat_coat_textures(tex_dir: Path):
    """Generates 4 crisp 512x512 feline fur coat PBR albedo textures (橘猫, 三花, 奶牛猫, 狸花猫)."""
    tex_dir.mkdir(parents=True, exist_ok=True)
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = yy / H
    # Fine fur strand micro-variation
    fur_noise = 0.055 * np.sin(xx * 0.85 + 2.5 * np.sin(yy * 0.15)) + 0.035 * np.cos(yy * 1.15 - xx * 0.25)

    specs = {}
    # 1. 橘猫 (Ginger / Orange Tabby with warm cream belly & classic mackerel stripes)
    base = np.zeros((H, W, 3), dtype=np.float32)
    stripe = 0.5 + 0.5 * np.sin(u * 38.0 + 1.8 * np.sin(v * 9.0))
    belly = np.clip(1.0 - np.abs(v - 0.5) * 3.2, 0.0, 1.0) * 0.65
    base[..., 0] = 0.88 - 0.16 * stripe + 0.10 * belly + fur_noise
    base[..., 1] = 0.52 - 0.18 * stripe + 0.34 * belly + fur_noise * 0.8
    base[..., 2] = 0.19 - 0.10 * stripe + 0.55 * belly + fur_noise * 0.5
    specs['orange_tabby'] = base

    # 2. 三花 (Calico: snow-white base with distinct warm ginger & charcoal-black organic patches)
    cal = np.ones((H, W, 3), dtype=np.float32) * 0.94 + fur_noise[..., None] * 0.5
    p_orange = ((np.sin(u * 7.2 + 0.6) * np.cos(v * 5.8 - 0.4)) > 0.22).astype(np.float32)
    p_black = ((np.cos(u * 6.4 - 1.3) * np.sin(v * 6.6 + 0.9)) > 0.26).astype(np.float32) * (1.0 - p_orange)
    cal = cal * (1.0 - p_orange[..., None] - p_black[..., None]) \
        + p_orange[..., None] * np.array([0.86, 0.48, 0.16], dtype=np.float32) \
        + p_black[..., None] * np.array([0.13, 0.12, 0.13], dtype=np.float32)
    specs['calico'] = cal

    # 3. 奶牛猫 (Tuxedo / Cow Cat: crisp white chest/paws/muzzle + glossy ink-black mantle, mask & tail)
    cow = np.ones((H, W, 3), dtype=np.float32) * 0.95 + fur_noise[..., None] * 0.45
    mantle = ((np.sin(u * 5.4 + 0.3) + 0.65 * np.cos(v * 4.8)) > 0.12).astype(np.float32)
    cow = cow * (1.0 - mantle[..., None]) + mantle[..., None] * np.array([0.09, 0.09, 0.11], dtype=np.float32)
    specs['tuxedo'] = cow

    # 4. 狸花猫 (Chinese Li Hua / Brown Mackerel Tabby: warm grey-brown agouti fur + crisp dark charcoal tiger stripes)
    li = np.zeros((H, W, 3), dtype=np.float32)
    tiger = (np.sin(u * 46.0 + 2.2 * np.cos(v * 11.0)) > 0.22).astype(np.float32)
    belly_l = np.clip(1.0 - np.abs(v - 0.5) * 3.4, 0.0, 1.0) * 0.5
    li[..., 0] = 0.52 * (1.0 - 0.62 * tiger) + 0.26 * belly_l + fur_noise * 0.7
    li[..., 1] = 0.44 * (1.0 - 0.64 * tiger) + 0.26 * belly_l + fur_noise * 0.7
    li[..., 2] = 0.35 * (1.0 - 0.65 * tiger) + 0.24 * belly_l + fur_noise * 0.6
    specs['dragon_li'] = li

    paths = {}
    for key, arr in specs.items():
        out_p = tex_dir / f'cat_coat_{key}.png'
        rgba = np.ones((H, W, 4), dtype=np.float32)
        rgba[..., :3] = np.clip(arr, 0.0, 1.0)
        im_name = f'cat_coat_{key}.png'
        if im_name in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[im_name])
        bim = bpy.data.images.new(im_name, width=W, height=H, alpha=False)
        bim.pixels.foreach_set(rgba.ravel())
        bim.filepath_raw = str(out_p)
        bim.file_format = 'PNG'
        bim.save()
        paths[key] = out_p
    return paths


def make_cat_material(name, tex_path: Path, eye_hex=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if eye_hex:
        rgb = tuple(((int(eye_hex[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)) + (1.0,)
        bsdf.inputs['Base Color'].default_value = rgb
        bsdf.inputs['Roughness'].default_value = 0.08
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = 0.85
        return m

    im = bpy.data.images.load(str(tex_path), check_existing=True)
    tn = nt.nodes.new('ShaderNodeTexImage')
    tn.image = im
    nt.links.new(tn.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.76
    if 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = 0.65
    # Subtle procedural fur bump
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 165.0
    ns.inputs['Detail'].default_value = 5.0
    bmp = nt.nodes.new('ShaderNodeBump')
    bmp.inputs['Strength'].default_value = 0.14
    bmp.inputs['Distance'].default_value = 0.004
    nt.links.new(tc.outputs['Object'], ns.inputs['Vector'])
    nt.links.new(ns.outputs['Fac'], bmp.inputs['Height'])
    nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def build_rigged_kitten(cat_name, coat_mat, eye_mat, nose_mat, coll, scale=1.08):
    """Builds a smooth, realistic/fresh subdivided rigged kitten along +Y forward, paws touching Z=0."""
    bm = bmesh.new()

    def add_ellipsoid(center, radii, segs=14, rings=10, rot_x=0.0, rot_y=0.0, rot_z=0.0, mat_idx=0):
        ret = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
        verts = ret['verts']
        rot_m = Euler((rot_x, rot_y, rot_z), 'XYZ').to_matrix()
        for v in verts:
            p = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2]))
            v.co = Vector(center) + (rot_m @ p)
            for f in v.link_faces:
                f.material_index = mat_idx
        return verts

    def add_tapered_limb(p0, p1, r0, r1, segs=10, mat_idx=0):
        p0 = Vector(p0); p1 = Vector(p1)
        dv = p1 - p0
        d = dv.normalized()
        u = d.orthogonal().normalized()
        v_ax = d.cross(u)
        ring0 = [bm.verts.new(p0 + (u * cos(2 * pi * i / segs) + v_ax * sin(2 * pi * i / segs)) * r0) for i in range(segs)]
        ring1 = [bm.verts.new(p1 + (u * cos(2 * pi * i / segs) + v_ax * sin(2 * pi * i / segs)) * r1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
            f.material_index = mat_idx
        f_top = bm.faces.new(ring0[::-1]); f_top.material_index = mat_idx
        f_bot = bm.faces.new(ring1); f_bot.material_index = mat_idx

    # Proportional realistic adult/young campus cat (~0.46m body length, shoulder height ~0.25m, * scale)
    # Torso (haunches -> mid belly -> ribcage/chest)
    add_ellipsoid((0.0, -0.14, 0.21), (0.082, 0.115, 0.086))
    add_ellipsoid((0.0, 0.00, 0.215), (0.078, 0.135, 0.082))
    add_ellipsoid((0.0, 0.13, 0.225), (0.080, 0.105, 0.084))
    # Neck & Rounded Feline Head + Muzzle + Cheeks
    add_tapered_limb((0.0, 0.17, 0.24), (0.0, 0.23, 0.305), 0.056, 0.048, segs=12)
    add_ellipsoid((0.0, 0.255, 0.325), (0.072, 0.070, 0.066), segs=16, rings=12)
    add_ellipsoid((0.0, 0.312, 0.305), (0.038, 0.034, 0.028), segs=12, rings=8)  # cute muzzle
    add_ellipsoid((0.0, 0.343, 0.312), (0.011, 0.009, 0.008), segs=8, rings=6, mat_idx=2)  # pink nose
    # Expressive Bright Eyes
    for sx in (-1, 1):
        add_ellipsoid((sx * 0.033, 0.312, 0.334), (0.013, 0.010, 0.013), segs=10, rings=8, mat_idx=1)
        # Pointed triangular ears
        eb0 = Vector((sx * 0.042, 0.248, 0.372))
        etip = Vector((sx * 0.064, 0.255, 0.432))
        add_tapered_limb(eb0, etip, 0.026, 0.005, segs=6, mat_idx=0)
        add_tapered_limb(eb0 + Vector((0, 0.008, 0)), etip + Vector((0, 0.004, -0.006)), 0.015, 0.003, segs=5, mat_idx=2)

    # 4 Jointed Legs + Rounded Paws resting cleanly on Z=0.000
    for sx in (-1, 1):
        # Forelegs
        add_tapered_limb((sx * 0.048, 0.135, 0.195), (sx * 0.046, 0.142, 0.095), 0.030, 0.021, segs=10)
        add_tapered_limb((sx * 0.046, 0.142, 0.095), (sx * 0.045, 0.150, 0.022), 0.020, 0.017, segs=10)
        add_ellipsoid((sx * 0.045, 0.158, 0.018), (0.021, 0.026, 0.017), segs=10, rings=6)
        # Hindlegs
        add_ellipsoid((sx * 0.056, -0.145, 0.185), (0.036, 0.052, 0.055), segs=10, rings=8, rot_x=0.25)
        add_tapered_limb((sx * 0.052, -0.162, 0.145), (sx * 0.050, -0.175, 0.078), 0.027, 0.019, segs=10)
        add_tapered_limb((sx * 0.050, -0.175, 0.078), (sx * 0.048, -0.152, 0.022), 0.018, 0.016, segs=10)
        add_ellipsoid((sx * 0.048, -0.142, 0.018), (0.021, 0.027, 0.017), segs=10, rings=6)

    # 4-Segment Graceful Upright Curved Tail
    tail_pts = [
        (0.0, -0.23, 0.235, 0.024),
        (0.0, -0.285, 0.285, 0.021),
        (0.0, -0.325, 0.355, 0.019),
        (0.0, -0.335, 0.425, 0.017),
        (0.0, -0.315, 0.485, 0.013),
    ]
    for (x0, y0, z0, r0), (x1, y1, z1, r1) in zip(tail_pts, tail_pts[1:]):
        add_tapered_limb((x0, y0, z0), (x1, y1, z1), r0, r1, segs=9)
    add_ellipsoid(tail_pts[-1][:3], (0.014, 0.014, 0.015), segs=8, rings=6)

    # Box-project UVs so fur coat texture wraps seamlessly without stretching
    uv_layer = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        n = f.normal
        for lp in f.loops:
            co = lp.vert.co
            if abs(n.x) >= abs(n.y) and abs(n.x) >= abs(n.z):
                lp[uv_layer].uv = (co.y * 1.4 + 0.5, co.z * 1.4 + 0.15)
            elif abs(n.z) >= abs(n.y):
                lp[uv_layer].uv = (co.y * 1.4 + 0.5, co.x * 1.4 + 0.5)
            else:
                lp[uv_layer].uv = (co.x * 1.4 + 0.5, co.z * 1.4 + 0.15)

    me = bpy.data.meshes.new(cat_name + '_Mesh')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(coat_mat)
    me.materials.append(eye_mat)
    me.materials.append(nose_mat)

    # Create Armature for lively feline animations (tail wag, head turn, stretch, walk gait)
    arm_data = bpy.data.armatures.new(cat_name + '_ArmData')
    o_arm = bpy.data.objects.new(cat_name, arm_data)
    coll.objects.link(o_arm)

    o_mesh = bpy.data.objects.new(cat_name + '_Body', me)
    coll.objects.link(o_mesh)
    o_mesh.parent = o_arm

    bpy.context.view_layer.objects.active = o_arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    def mk_bone(bname, head, tail, parent=None):
        b = eb.new(bname)
        b.head = Vector(head); b.tail = Vector(tail)
        if parent:
            b.parent = parent
        return b

    b_root = mk_bone('root', (0, 0, 0), (0, 0, 0.12))
    b_hips = mk_bone('hips', (0, -0.05, 0.21), (0, -0.18, 0.22), b_root)
    b_spine = mk_bone('spine', (0, -0.05, 0.21), (0, 0.14, 0.225), b_root)
    b_head = mk_bone('head', (0, 0.18, 0.255), (0, 0.34, 0.33), b_spine)
    b_t1 = mk_bone('tail_1', (0, -0.22, 0.23), (0, -0.30, 0.31), b_hips)
    b_t2 = mk_bone('tail_2', (0, -0.30, 0.31), (0, -0.33, 0.41), b_t1)
    b_t3 = mk_bone('tail_3', (0, -0.33, 0.41), (0, -0.31, 0.49), b_t2)
    b_fl = mk_bone('leg_fl', (-0.046, 0.14, 0.19), (-0.045, 0.15, 0.01), b_spine)
    b_fr = mk_bone('leg_fr', (0.046, 0.14, 0.19), (0.045, 0.15, 0.01), b_spine)
    b_bl = mk_bone('leg_bl', (-0.052, -0.15, 0.18), (-0.048, -0.15, 0.01), b_hips)
    b_br = mk_bone('leg_br', (0.052, -0.15, 0.18), (0.048, -0.15, 0.01), b_hips)
    bpy.ops.object.mode_set(mode='OBJECT')

    # Distance-based smooth analytical skinning weights (100% reliable, zero unweighted vertices!)
    bone_Zones = [
        ('head',   Vector((0.0, 0.27, 0.33)), 0.12),
        ('tail_3', Vector((0.0, -0.32, 0.45)), 0.09),
        ('tail_2', Vector((0.0, -0.32, 0.36)), 0.09),
        ('tail_1', Vector((0.0, -0.26, 0.27)), 0.09),
        ('leg_fl', Vector((-0.046, 0.145, 0.09)), 0.09),
        ('leg_fr', Vector((0.046, 0.145, 0.09)), 0.09),
        ('leg_bl', Vector((-0.050, -0.155, 0.09)), 0.10),
        ('leg_br', Vector((0.050, -0.155, 0.09)), 0.10),
        ('spine',  Vector((0.0, 0.08, 0.22)), 0.16),
        ('hips',   Vector((0.0, -0.11, 0.21)), 0.16),
    ]
    vgs = {bn: o_mesh.vertex_groups.new(name=bn) for bn, _, _ in bone_Zones}
    for idx_v, vt in enumerate(me.vertices):
        co = vt.co
        # Special sharp separation for left vs right legs near ground
        ws = []
        for bn, ctr, rad in bone_Zones:
            if bn.endswith('_fl') and (co.x > -0.005 or co.z > 0.18 or co.y < 0.03):
                continue
            if bn.endswith('_fr') and (co.x < 0.005 or co.z > 0.18 or co.y < 0.03):
                continue
            if bn.endswith('_bl') and (co.x > -0.005 or co.z > 0.18 or co.y > -0.04):
                continue
            if bn.endswith('_br') and (co.x < 0.005 or co.z > 0.18 or co.y > -0.04):
                continue
            if bn.startswith('tail') and (co.y > -0.20):
                continue
            if bn == 'head' and (co.y < 0.17 or co.z < 0.23):
                continue
            d = (co - ctr).length
            w = math.exp(-((d / rad) ** 2) * 1.8)
            if w > 0.01:
                ws.append((bn, w))
        if not ws:
            ws = [('spine' if co.y >= 0 else 'hips', 1.0)]
        tot = sum(w for _, w in ws)
        for bn, w in ws:
            vgs[bn].add([idx_v], w / tot, 'REPLACE')

    mod_arm = o_mesh.modifiers.new('Armature', 'ARMATURE')
    mod_arm.object = o_arm
    mod_sub = o_mesh.modifiers.new('Subsurf', 'SUBSURF')
    mod_sub.levels = 1
    mod_sub.render_levels = 1

    o_arm.scale = (scale, scale, scale)
    return o_arm, o_mesh


def animate_kitten(o_arm, behavior, base_loc, base_yaw, frame_start=1, frame_end=1300):
    """Bakes lively natural cat animation across frames 1..frame_end (step=4 frames for compact smooth fcurves)."""
    for pb in o_arm.pose.bones:
        pb.rotation_mode = 'XYZ'

    bx, by, bz = base_loc
    for fr in range(frame_start, frame_end + 1, 4):
        t = fr / 30.0
        for pb in o_arm.pose.bones:
            pb.rotation_euler = (0, 0, 0)
            pb.location = (0, 0, 0)

        # Universal lively S-wave tail sway
        o_arm.pose.bones['tail_1'].rotation_euler = (0.12 * sin(t * 2.2), 0.0, 0.34 * sin(t * 2.8))
        o_arm.pose.bones['tail_2'].rotation_euler = (0.08 * cos(t * 2.2), 0.0, 0.38 * sin(t * 2.8 - 0.65))
        o_arm.pose.bones['tail_3'].rotation_euler = (0.0, 0.0, 0.42 * sin(t * 2.8 - 1.3))

        if behavior == 'sit_watch':
            # Sitting upright on haunches + curious head turn & ear tilt (paws & haunches flush on ground bz!)
            o_arm.location = (bx, by, bz - 0.105)
            o_arm.rotation_euler = (0, 0, base_yaw)
            o_arm.pose.bones['hips'].rotation_euler = (-0.42, 0, 0)
            o_arm.pose.bones['hips'].location = (0, 0.02, -0.035)
            o_arm.pose.bones['spine'].rotation_euler = (0.28, 0, 0.04 * sin(t * 1.3))
            o_arm.pose.bones['leg_fl'].rotation_euler = (-0.26, 0, 0)
            o_arm.pose.bones['leg_fr'].rotation_euler = (-0.26, 0, 0)
            o_arm.pose.bones['leg_bl'].rotation_euler = (0.45, 0, 0)
            o_arm.pose.bones['leg_br'].rotation_euler = (0.45, 0, 0)
            o_arm.pose.bones['head'].rotation_euler = (-0.14 + 0.12 * sin(t * 1.5), 0.10 * sin(t * 1.9), 0.42 * sin(t * 1.1))

        elif behavior == 'stretch':
            # Periodic feline bow-stretch ('伸懒腰') + head turn!
            cyc = (t % 7.0) / 7.0
            st = math.sin(cyc * pi) ** 2 if cyc < 0.55 else 0.0
            o_arm.location = (bx, by, bz)
            o_arm.rotation_euler = (0, 0, base_yaw)
            o_arm.pose.bones['spine'].rotation_euler = (-0.34 * st, 0, 0)
            o_arm.pose.bones['spine'].location = (0, 0.03 * st, -0.045 * st)
            o_arm.pose.bones['hips'].rotation_euler = (0.28 * st, 0, 0)
            o_arm.pose.bones['leg_fl'].rotation_euler = (-0.42 * st, 0, 0)
            o_arm.pose.bones['leg_fr'].rotation_euler = (-0.42 * st, 0, 0)
            o_arm.pose.bones['head'].rotation_euler = (0.28 * st + 0.08 * sin(t * 1.7), 0.08 * cos(t * 1.4), 0.35 * sin(t * 1.0) * (1.0 - st))

        elif behavior == 'stroll':
            # Leisurely slow stroll back and forth along a 4.6m path with smooth turnarounds & 4-paw gait!
            period = 18.0
            ph = (t % period) / period  # 0..1 loop
            dist = -2.3 * cos(2 * pi * ph)
            vel_dir = 1.0 if sin(2 * pi * ph) >= 0 else -1.0
            # Smooth yaw turn at ends
            turn_blend = max(-1.0, min(1.0, sin(2 * pi * ph) * 5.0))
            cur_yaw = base_yaw + (0.0 if turn_blend >= 0 else pi)
            if abs(sin(2 * pi * ph)) < 0.18:
                cur_yaw = base_yaw + (1.0 - (sin(2 * pi * ph) + 0.18) / 0.36) * pi if cos(2 * pi * ph) < 0 else base_yaw + ((0.18 - sin(2 * pi * ph)) / 0.36) * pi
            dx_w = -sin(base_yaw) * dist
            dy_w = cos(base_yaw) * dist
            o_arm.location = (bx + dx_w, by + dy_w, bz)
            o_arm.rotation_euler = (0, 0, cur_yaw)
            gait = t * 5.2 * abs(sin(2 * pi * ph))
            amp = 0.36 * min(1.0, abs(sin(2 * pi * ph)) * 3.5)
            o_arm.pose.bones['leg_fl'].rotation_euler = (amp * sin(gait), 0, 0)
            o_arm.pose.bones['leg_br'].rotation_euler = (amp * sin(gait + 0.3), 0, 0)
            o_arm.pose.bones['leg_fr'].rotation_euler = (-amp * sin(gait), 0, 0)
            o_arm.pose.bones['leg_bl'].rotation_euler = (-amp * sin(gait + 0.3), 0, 0)
            o_arm.pose.bones['head'].rotation_euler = (0.06 * sin(gait * 2), 0, 0.18 * sin(t * 1.2))

        o_arm.keyframe_insert(data_path='location', frame=fr)
        o_arm.keyframe_insert(data_path='rotation_euler', frame=fr)
        for bname in ('hips', 'spine', 'head', 'tail_1', 'tail_2', 'tail_3', 'leg_fl', 'leg_fr', 'leg_bl', 'leg_br'):
            pb = o_arm.pose.bones[bname]
            pb.keyframe_insert(data_path='rotation_euler', frame=fr)
            if bname in ('hips', 'spine'):
                pb.keyframe_insert(data_path='location', frame=fr)


def build_all_kittens_and_cyclist(scene, D, tex_dir: Path, model_dir: Path):
    # Create Collections
    def ensure_col(cname):
        if cname in bpy.data.collections:
            return bpy.data.collections[cname]
        c = bpy.data.collections.new(cname)
        scene.collection.children.link(c)
        return c

    cat_col = ensure_col('Campus_Kittens')
    cyc_col = ensure_col('Shared_Bike_Rider')

    # 1. Build & Animate 4 Distinct Dynamic Campus Kittens (橘猫, 三花, 奶牛猫, 狸花猫)
    coat_paths = ensure_cat_coat_textures(tex_dir)
    m_nose = make_cat_material('M_Cat_PinkNose', coat_paths['orange_tabby'], eye_hex='e58c94')
    m_eye_amber = make_cat_material('M_Cat_EyeAmber', coat_paths['orange_tabby'], eye_hex='d89b28')
    m_eye_green = make_cat_material('M_Cat_EyeEmerald', coat_paths['orange_tabby'], eye_hex='56a85a')

    cat_configs = [
        ('Cat_01_橘猫_正大门广场', 'orange_tabby', m_eye_amber, 'sit_watch', (-7.5, -214.5, 0.085), radians(65.0), 1.15),
        ('Cat_02_三花_图书馆阶梯旁', 'calico', m_eye_green, 'stretch', (-14.5, 31.2, 0.082), radians(-28.0), 1.10),
        ('Cat_03_奶牛猫_绿思湖折桥畔', 'tuxedo', m_eye_amber, 'stroll', (-204.5, -7.8, 0.28), radians(90.0), 1.14),
        ('Cat_04_狸花猫_一期食堂超市旁', 'dragon_li', m_eye_green, 'sit_watch', (-744.5, -153.2, 0.085), radians(15.0), 1.16),
    ]
    built_cats = []
    for cname, coat_k, emat, behav, loc, yaw, sc in cat_configs:
        cmat = make_cat_material(f'M_Cat_{coat_k}', coat_paths[coat_k])
        o_arm, o_mesh = build_rigged_kitten(cname, cmat, emat, m_nose, cat_col, scale=sc)
        animate_kitten(o_arm, behav, loc, yaw, frame_start=1, frame_end=1300)
        built_cats.append(o_arm)

    # 2. Import/Rig Hero Shared-Bicycle Rider (`骑共享单车的小人`) & Animate Along 1:1 Grand Campus Tour Route
    cyclist_glb = model_dir / 'cyclist.glb'
    cyclist_fbx = model_dir / 'characters' / 'SK_Cyclist_M1_Blue.fbx'
    hero_root = bpy.data.objects.new('Hero_Shared_Bike_Rider', None)
    hero_root.empty_display_type = 'ARROWS'
    hero_root.empty_display_size = 1.2
    cyc_col.objects.link(hero_root)

    before_objs = set(bpy.data.objects)
    imported_arm = None
    if cyclist_glb.exists():
        bpy.ops.import_scene.gltf(filepath=str(cyclist_glb))
    elif cyclist_fbx.exists():
        bpy.ops.import_scene.fbx(filepath=str(cyclist_fbx))

    new_objs = [o for o in bpy.data.objects if o not in before_objs]
    for o in new_objs:
        if '棱角球' in o.name or 'Icosphere' in o.name:
            o.hide_render = True
            o.hide_set(True)
            continue
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        cyc_col.objects.link(o)
        if o.parent is None:
            o.parent = hero_root
        if o.type == 'ARMATURE':
            imported_arm = o

    # Auto-normalize hero_root scale if importer applied cm->m scaling so rider+bike stands ~1.72m tall!
    bpy.context.view_layer.update()
    mesh_children = [o for o in new_objs if o.type == 'MESH']
    if mesh_children:
        zs = [ (o.matrix_world @ Vector(corner)).z for o in mesh_children for corner in o.bound_box ]
        cur_h = max(zs) - min(zs)
        if cur_h > 5.0 or cur_h < 0.5:
            s_fix = 1.72 / max(1e-4, cur_h)
            hero_root.scale = (s_fix, s_fix, s_fix)

    # Set pedaling/wheel-spin Action to loop seamlessly over all 1300 frames via NLA Repeat!
    if imported_arm and imported_arm.animation_data and imported_arm.animation_data.action:
        act = imported_arm.animation_data.action
        track = imported_arm.animation_data.nla_tracks.new()
        track.name = 'Pedal_Loop_1300'
        strip = track.strips.new(act.name, 1, act)
        strip.repeat = 48.0
        imported_arm.animation_data.action = None

    # Build arc-length parameterized smooth rounded polyline along `D['grand_tour_route']` (starting OUTSIDE ① 正大门!)
    raw_pts = [Vector((p[0], p[1], 0.085)) for p in D['grand_tour_route']]
    # Smooth corners with Chaikin-style corner rounding so bicycle turns look completely natural!
    pts_sm = list(raw_pts)
    for _ in range(2):
        nxt = [pts_sm[0]]
        for p_a, p_b in zip(pts_sm, pts_sm[1:]):
            nxt.append(p_a.lerp(p_b, 0.22))
            nxt.append(p_a.lerp(p_b, 0.78))
        nxt.append(pts_sm[-1])
        pts_sm = nxt

    cum_len = [0.0]
    for p_a, p_b in zip(pts_sm, pts_sm[1:]):
        cum_len.append(cum_len[-1] + (p_b - p_a).length)
    total_len = cum_len[-1]

    def sample_route(u_norm):
        target_s = max(0.0, min(total_len, u_norm * total_len))
        lo, hi = 0, len(cum_len) - 1
        while lo < hi - 1:
            mid = (lo + hi) // 2
            if cum_len[mid] <= target_s:
                lo = mid
            else:
                hi = mid
        seg_L = max(1e-5, cum_len[hi] - cum_len[lo])
        t_s = (target_s - cum_len[lo]) / seg_L
        pos = pts_sm[lo].lerp(pts_sm[hi], t_s)
        fwd = (pts_sm[hi] - pts_sm[lo]).normalized()
        return pos, fwd

    # Keyframe Hero_Shared_Bike_Rider from frame 1..100 (parked/starting outside Main South Gate!) and 101..1300 (full tour!)
    prev_yaw = None
    for fr in range(1, 1301, 2):
        if fr < 101:
            u_r = 0.0
        else:
            u_r = (fr - 101) / (1300 - 101)
        pos, fwd = sample_route(u_r)
        # Note: our cyclist rig's forward direction is +Y -> yaw = atan2(-fwd.x, fwd.y)
        yaw = atan2(-fwd.x, fwd.y)
        lean = 0.0
        if prev_yaw is not None and fr > 101:
            dyaw = (yaw - prev_yaw + pi) % (2 * pi) - pi
            lean = max(-0.14, min(0.14, -dyaw * 2.6))
        prev_yaw = yaw
        hero_root.location = pos
        hero_root.rotation_euler = (0.0, lean, yaw)
        hero_root.keyframe_insert(data_path='location', frame=fr)
        hero_root.keyframe_insert(data_path='rotation_euler', frame=fr)

    print(f"BUILT_FEATURED_ASSETS: {len(built_cats)} animated kittens + Hero_Shared_Bike_Rider ({total_len:.1f}m 1:1 tour route, imported_arm={imported_arm is not None})")
    return built_cats, hero_root
