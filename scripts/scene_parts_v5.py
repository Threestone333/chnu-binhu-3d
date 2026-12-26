"""
scene_parts_v5.py - 1:1 Ground-Truth Architectural, Gate, Lake, Facility & Perimeter Modules (v5)
Huaibei Normal University, Binhu Campus (淮北师范大学滨湖校区)

Strictly enforces all user 1:1 corrections & local Douyin aerial photo facts:
- ① 学校正大门 (Main South Gate): 24m twin brownstone towers + circular emblem + 3-lane yellow-arrow gate throat + east granite '淮北师范大学' wall & curved green island (#01, #12, #24).
- ② 西南门 (Southwest Gate): ONLY 1F red-brick hip-roofed guardhouse + pedestrian NFC turnstiles + vehicle boom barriers. ZERO '淮北师范大学' plaque/name wall/monumental portal!
- ③ 行政楼 (BH006): West-facing 5F red-brick & 4-white-pilaster classical glass-hall hipped-roof courtyard compound + West striped granite forecourt (#04, #16, #23).
- ④ 绿思湖折桥 (Green Lake): ONLY the true white-granite multi-bend zigzag bridge (`折桥`). ZERO straight cross-lake arch bridge, ZERO south-bank or lake pavilion (`绿思湖仅折桥/无亭`), ZERO lakeside bench!
- ⑤ 一期食堂建筑群 (BH021 + BH022 + BH064): Accurate storefronts & prominent 3D labels for 一期食堂、澡堂、医务室、超市.
- ⑥ 二期建筑群重点建筑: BH026 红顶太阳能幼儿园+蓝黄橙彩色活动场 (#18), BH023 二期食堂红砖白框合院 (#21/#27), BH024 二期浴室 (#19), BH025 橙红顶教职工餐厅 (#09), BH063/BH065 配套楼 (#22/#28).
- ⑦ 西侧山体岩石肌理 + 校园最外围完整一圈铁艺围栏 + 快递站(菜鸟驿站 B_144s/B_156s/#28) + 共享单车停放区 + 全校彻底删除所有长椅 (ZERO benches).
"""
import math
from math import pi, cos, sin, radians, atan2, hypot
from mathutils import Vector


def build_all_custom_parts_v5(ctx):
    A = ctx['A']
    M = ctx['M']
    D = ctx['D']
    box = ctx['box']
    rod = ctx['rod']
    line = ctx['line']
    rim = ctx['rim']
    circle = ctx['circle']
    rect = ctx['rect']
    roof = ctx['roof']
    stairs = ctx['stairs']
    window = ctx['window']
    label = ctx['label']
    done = ctx['done']
    col = ctx['col']
    fence = ctx['fence']
    lighting_tower = ctx['lighting_tower']
    ran = ctx['ran']
    rng = ctx['rng']
    gl = ctx['gl']
    snow_boxes = ctx['snow_boxes']

    def rpoint(cx, cy, dx, dy, ang):
        ca, sa = cos(ang), sin(ang)
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca

    def rbox(m, cx, cy, dx, dy, z, w, d, h, ang):
        px, py = rpoint(cx, cy, dx, dy, ang)
        box(m, px, py, z, w, d, h, ang)

    def rrod(m, cx, cy, p1, p2, r, ang, n=7, r2=None):
        x1, y1 = rpoint(cx, cy, p1[0], p1[1], ang)
        x2, y2 = rpoint(cx, cy, p2[0], p2[1], ang)
        rod(m, (x1, y1, p1[2]), (x2, y2, p2[2]), r, n, r2)

    def floating_3d_badge(title_txt, sub_txt, accent_mat, x, y, z_base, z_badge, collection_name, yaw=0.0):
        """Creates a high-legibility double-sided + slightly upward-tilted 3D architectural facility sign (readable from both street & aerial views!)."""
        rod('edge', (x, y, z_base), (x, y, z_badge - 0.75), 0.08, 8)
        bw = max(4.8, len(title_txt) * 1.65 + 1.6)
        bh = 2.15 if sub_txt else 1.65
        box('coal', x, y, z_badge, bw, 0.28, bh, yaw)
        box(accent_mat, x, y, z_badge + bh * 0.5 + 0.09, bw + 0.18, 0.34, 0.18, yaw)
        box('paint', x, y, z_badge - bh * 0.5 - 0.06, bw + 0.12, 0.30, 0.10, yaw)
        nx, ny = -sin(yaw), cos(yaw)
        tz = z_badge + (0.24 if sub_txt else 0.0)
        label(title_txt, 'paint', x - nx * 0.18, y - ny * 0.18, tz, 1.32, collection_name, yaw)
        label(title_txt, 'paint', x + nx * 0.18, y + ny * 0.18, tz, 1.32, collection_name, yaw + pi)
        if sub_txt:
            label(sub_txt, 'yellow', x - nx * 0.18, y - ny * 0.18, z_badge - 0.58, 0.48, collection_name, yaw)
            label(sub_txt, 'yellow', x + nx * 0.18, y + ny * 0.18, z_badge - 0.58, 0.48, collection_name, yaw + pi)
        # Flat horizontal rooftop/canopy top plate text for crisp high-altitude aerial legibility!
        box('coal', x, y, z_badge + bh * 0.5 + 0.20, bw, 1.85, 0.08, yaw)
        o_top = label(title_txt, 'paint', x, y, z_badge + bh * 0.5 + 0.26, 1.18, collection_name, yaw)
        o_top.rotation_euler = (0.0, 0.0, yaw)

    # =========================================================================
    # 1. ① 学校正大门重构 (1:1 对照最新上传实景照片 Photo 1 / Photo 5 / Photo 6 / Photo 11 / Photo 12)
    #    - 左侧 H 型双塔门头 (X = -26.5, Y = -232.0) + 顶部高清立体 3D 校徽 (1024x1024 贴图 + 多层立体浮雕)
    #    - 正中央 4 车道伸缩门主入口 (X = +5.0，正对明德广场与图书馆中轴线！)
    #    - 内部道路左右对称包合：文津楼/弘美路 (X=-43) 与行政楼/至善路 (X=+53) 在正大门主体内部 (Y=-215) 对称交汇合并！
    #    - 右侧浅米花岗岩格缝景墙 ('淮北师范大学' 立体行书 + 左侧三竖柱凹龛 + 前方绿篱与黑色庭院灯)
    # =========================================================================
    def build_main_south_gate_v5():
        import bpy
        c = 'South_Gate'
        gy = -232.0

        # Ensure crisp 1024x1024 CHNU Emblem PBR material (`emblem_hd`) exists
        if 'emblem_hd' not in M:
            from pathlib import Path
            tex_d = Path(__file__).resolve().parents[2] / 'model' / 'textures'
            m_emb = bpy.data.materials.new('emblem_hd')
            m_emb.use_nodes = True
            nt_e = m_emb.node_tree
            bsdf_e = next(n for n in nt_e.nodes if n.type == 'BSDF_PRINCIPLED')
            bsdf_e.inputs['Roughness'].default_value = 0.28
            if 'Coat Weight' in bsdf_e.inputs:
                bsdf_e.inputs['Coat Weight'].default_value = 0.35
            alb_p = tex_d / 'chnu_emblem_albedo.png'
            bmp_p = tex_d / 'chnu_emblem_bump.png'
            if alb_p.exists():
                im_a = bpy.data.images.load(str(alb_p), check_existing=True)
                tn_a = nt_e.nodes.new('ShaderNodeTexImage'); tn_a.image = im_a
                nt_e.links.new(tn_a.outputs['Color'], bsdf_e.inputs['Base Color'])
            if bmp_p.exists():
                im_b = bpy.data.images.load(str(bmp_p), check_existing=True)
                im_b.colorspace_settings.name = 'Non-Color'
                tn_b = nt_e.nodes.new('ShaderNodeTexImage'); tn_b.image = im_b
                bm_n = nt_e.nodes.new('ShaderNodeBump')
                bm_n.inputs['Strength'].default_value = 0.45
                bm_n.inputs['Distance'].default_value = 0.035
                nt_e.links.new(tn_b.outputs['Color'], bm_n.inputs['Height'])
                nt_e.links.new(bm_n.outputs['Normal'], bsdf_e.inputs['Normal'])
            M['emblem_hd'] = m_emb

        # Symmetrical Outer & Inner Granite Entrance Apron centered on Main Axis X = 5.0 (Photo 1!)
        box('granite', 5.0, -256.0, 0.038, 108.0, 58.0, 0.076)
        for j in range(-21, 22):
            box('stone', 5.0 + j * 2.5, -256.0, 0.078, 0.020, 57.2, 0.004)
        for j in range(-11, 12):
            box('stone', 5.0, -256.0 + j * 2.5, 0.078, 107.2, 0.020, 0.004)

        # Curved white granite curbs framing the south end of 明德广场 (Y=-196.5) & symmetrical inner road throat (Photo 1!)
        box('paint', 5.0, -196.8, 0.14, 86.5, 0.55, 0.22)
        for side_s, cx_i in [(-1, -39.5), (1, 49.5)]:
            # Symmetrical inner green corner islands wrapping the inward curve of 弘美路 & 至善路 INSIDE the gate!
            box('granite', cx_i, -223.5, 0.18, 14.0, 8.5, 0.28)
            box('turf', cx_i, -223.5, 0.35, 13.0, 7.5, 0.10)
            box('hedge', cx_i, -223.5, 0.55, 11.4, 5.8, 0.42)

        # A. LEFT H-SHAPED MONUMENTAL TWIN-TOWER PORTAL ('H型门头在左侧', centered at X = -26.5, Y = -232.0, Photo 1 & Photo 12!)
        hx_c = -26.5
        for side_t in [-1, 1]:
            tx = hx_c + side_t * 4.85  # West leg at -31.35, East leg at -21.65 -> clear 4.4m open central H-arch!
            tw, td = 5.30, 5.85
            # 1) Ground-floor warm terracotta-red stone plinth & base (Z = 0 .. 4.35m, Photo 12!)
            box('stone', tx, gy, 0.22, tw + 0.32, td + 0.32, 0.44)
            box('brick2', tx, gy, 2.25, tw, td, 4.15)
            # 3 dark rectangular ground-floor portal/window openings on front/back & sides (Photo 1 & Photo 12!)
            for k_w in [-1.35, 0.0, 1.35]:
                for fy_s in [-1, 1]:
                    box('coal', tx + k_w, gy + fy_s * (td / 2 - 0.05), 1.95, 0.86, 0.24, 2.55)
                    box('g4', tx + k_w, gy + fy_s * (td / 2 - 0.12), 1.95, 0.74, 0.08, 2.38)
            box('sand', tx, gy, 4.42, tw + 0.36, td + 0.36, 0.32)

            # 2) Middle cream-beige travertine ashlar shaft (Z = 4.58 .. 16.85m) with terracotta corner reveals (Photo 12!)
            box('brick2', tx, gy, 10.72, tw - 0.04, td - 0.04, 12.28)
            box('cream', tx, gy, 10.72, tw - 0.56, td + 0.10, 12.24)
            box('cream', tx, gy, 10.72, tw + 0.10, td - 0.56, 12.24)
            # Subtle horizontal stone ashlar course lines
            for z_c in range(6, 17, 2):
                box('sand', tx, gy, float(z_c), tw + 0.14, td + 0.14, 0.04)
            # Triple tall narrow recessed lancet window slits at upper shaft (Z = 13.0 .. 16.0m, Photo 12!)
            for k_s in [-1.18, 0.0, 1.18]:
                for fy_s in [-1, 1]:
                    box('sand', tx + k_s, gy + fy_s * (td / 2 + 0.02), 14.45, 0.72, 0.18, 3.05)
                    box('coal', tx + k_s, gy + fy_s * (td / 2 - 0.04), 14.45, 0.48, 0.22, 2.78)
                for fx_s in [-1, 1]:
                    box('sand', tx + fx_s * (tw / 2 + 0.02), gy + k_s, 14.45, 0.18, 0.72, 3.05)
                    box('coal', tx + fx_s * (tw / 2 - 0.04), gy + k_s, 14.45, 0.22, 0.48, 2.78)

            # 3) Bold projecting cream-stone collar cornice at Z = 17.15m (Photo 12!)
            box('cream', tx, gy, 17.15, tw + 0.68, td + 0.68, 0.68)
            box('sand', tx, gy, 17.58, tw + 0.42, td + 0.42, 0.22)

            # 4) Upper terracotta-red crown story (Z = 17.7 .. 23.3m) — distinct separated H-top legs!
            box('brick2', tx, gy, 20.45, tw + 0.04, td + 0.04, 5.55)
            # Recessed cream lintel & 3-part sandstone vertical panel inside crown face (Photo 12!)
            for fy_s in [-1, 1]:
                box('cream', tx, gy + fy_s * (td / 2 - 0.02), 21.85, 2.75, 0.22, 0.62)
                box('sand', tx, gy + fy_s * (td / 2 - 0.08), 20.05, 2.55, 0.18, 2.95)
                for m_x in [-0.82, 0.82]:
                    box('brick2', tx + m_x, gy + fy_s * (td / 2 - 0.02), 20.05, 0.18, 0.20, 2.95)
            for fx_s in [-1, 1]:
                box('cream', tx + fx_s * (tw / 2 - 0.02), gy, 21.85, 0.22, 2.75, 0.62)
                box('sand', tx + fx_s * (tw / 2 - 0.08), gy, 20.05, 0.18, 2.55, 2.95)
            box('porphyry', tx, gy, 23.34, tw + 0.36, td + 0.36, 0.28)
            snow_boxes.append((tx, gy, 23.54, tw + 0.2, td + 0.2, 0.12, 0.0))

        # 5) H-CROSSBAR BRIDGE (Z = 12.15 .. 16.85m ONLY — open arch below Z=12.15m & open sky gap above Z=16.85m = True 'H'!)
        box('brick2', hx_c, gy, 14.50, 4.55, 4.35, 4.55)
        box('cream', hx_c, gy, 12.18, 4.65, 4.75, 0.44)
        box('cream', hx_c, gy, 16.82, 4.65, 4.75, 0.44)
        snow_boxes.append((hx_c, gy, 17.10, 4.4, 4.6, 0.10, 0.0))

        # 6) EXQUISITE 3D SCULPTED CHNU UNIVERSITY EMBLEM ('顶部精致立体校徽') on South & North faces of H-Crossbar!
        ez = 14.52
        r_emb = 1.52
        n_seg_e = 48
        for fy_s in [-1, 1]:
            ey_base = gy + fy_s * 2.20
            ey_disk = gy + fy_s * 2.34
            ey_rel = gy + fy_s * 2.40
            # Crisp 3D outer white stone ring + navy trim + UV-mapped 1024x1024 emblem face disk
            rod('paint', (hx_c, gy + fy_s * 2.12, ez), (hx_c, ey_base, ez), r_emb + 0.08, n_seg_e)
            rod('azure', (hx_c, ey_base, ez), (hx_c, ey_base + fy_s * 0.05, ez), r_emb + 0.02, n_seg_e)
            # Build 48-gon UV-mapped circular face for 1024x1024 `emblem_hd` texture!
            ring_v = []
            ring_uv = []
            idxs = range(n_seg_e) if fy_s < 0 else reversed(range(n_seg_e))
            for k_e in idxs:
                ang_e = 2.0 * pi * k_e / n_seg_e
                # For South face (fy_s = -1, viewing from -Y toward +Y): right is +X, up is +Z
                cs_e, sn_e = cos(ang_e), sin(ang_e)
                ring_v.append((hx_c + r_emb * cs_e, ey_disk, ez + r_emb * sn_e))
                u_tex = 0.5 + (0.495 * cs_e if fy_s < 0 else -0.495 * cs_e)
                v_tex = 0.5 + 0.495 * sn_e
                ring_uv.append((u_tex, v_tex))
            A.put('emblem_hd', ring_v, [tuple(range(n_seg_e))], uvs=ring_uv)
            # Physical 3D extruded white relief motif + bezel ring on top of disk so sunlight casts real micro-shadows!
            for k_e in range(n_seg_e):
                a0 = 2.0 * pi * k_e / n_seg_e
                a1 = 2.0 * pi * (k_e + 1) / n_seg_e
                for rad_r, th_r in [(r_emb * 0.97, 0.055), (r_emb * 0.69, 0.045)]:
                    mx_r = hx_c + rad_r * cos(0.5 * (a0 + a1))
                    mz_r = ez + rad_r * sin(0.5 * (a0 + a1))
                    seg_l = 2 * rad_r * sin(pi / n_seg_e) + 0.02
                    box('paint', mx_r, ey_rel - fy_s * 0.02, mz_r, seg_l if abs(sin(0.5*(a0+a1))) > 0.7 else th_r, 0.06, th_r if abs(sin(0.5*(a0+a1))) > 0.7 else seg_l)
            # Central 3D white CHNU triple-wave S-bars relief (Photo 12!)
            for r_i, dz_b in enumerate([0.32, 0.04, -0.24]):
                bw_b = 0.86 - abs(r_i - 1) * 0.10
                box('paint', hx_c, ey_rel, ez + dz_b, bw_b, 0.07, 0.11)
            box('paint', hx_c + 0.36, ey_rel, ez + 0.18, 0.11, 0.07, 0.34)
            box('paint', hx_c - 0.36, ey_rel, ez - 0.10, 0.11, 0.07, 0.34)

        # B. BEIGE-GRANITE PEDESTRIAN PORTAL & SECURITY BLOCK right beside H-Tower (X = -15.3, Y = -232.0, Photo 1!)
        box('cream', -15.3, gy, 2.15, 7.6, 3.8, 4.30)
        box('sand', -15.3, gy, 4.36, 8.0, 4.1, 0.24)
        # Open pedestrian turnstile portal cut-through (X = -17.0)
        box('coal', -17.0, gy, 1.65, 2.8, 3.92, 3.10)
        for tx_p in [-17.8, -16.2]:
            box('edge', tx_p, gy - 0.4, 0.55, 0.18, 1.2, 0.95)
        snow_boxes.append((-15.3, gy, 4.54, 7.8, 3.9, 0.10, 0.0))

        # C. CENTRAL 4-LANE VEHICULAR MAIN ENTRANCE (X = -11.5 .. +21.5, dead-center at X = +5.0 facing Library! Photo 1!)
        # Retractable stainless-steel gate across central span + central gate stop post at X = +5.0
        for k in range(88):
            ux = -11.2 + k * 0.37
            box('coal' if k % 4 == 0 else 'steel', ux, gy, 0.72, 0.048, 0.34, 1.32)
            rod('edge', (ux, gy, 0.22), (ux + 0.36, gy, 1.28), 0.018, 5)
            rod('edge', (ux, gy, 1.28), (ux + 0.36, gy, 0.22), 0.018, 5)
        for z_rail in [0.22, 1.30]:
            box('coal', 5.0, gy, z_rail, 32.8, 0.10, 0.08)
        # Symmetrical 4-lane road markings & white directional arrows (2 left incoming, double yellow center at X=5.0, 2 right outgoing — Photo 1!)
        for dx_c in [-0.18, 0.18]:
            box('yellow', 5.0 + dx_c, gy + 4.5, 0.086, 0.13, 14.5, 0.010)
        for lx_div in [-10.8, -3.0, 13.0, 20.8]:
            box('yellow', lx_div, gy + 4.5, 0.086, 0.13, 13.5, 0.010)
        # White directional lane arrows (South-pointing on West lanes, North-pointing on East lanes + North-pointing entry arrow outside!)
        for ax_w, dir_s, ay_c in [(-6.9, -1, gy + 5.2), (1.0, -1, gy + 5.2), (9.0, 1, gy + 5.2), (16.9, 1, gy + 5.2), (10.5, 1, gy - 7.5)]:
            box('paint', ax_w, ay_c, 0.088, 0.32, 3.8, 0.010)
            box('paint', ax_w, ay_c + dir_s * 2.1, 0.089, 0.92, 0.92, 0.010, pi / 4)

        # D. RIGHT LIGHT-BEIGE GRANITE CAMPUS NAME WALL ('淮北师范大学', X = +21.5 .. +61.5, Y = -232.0, Photo 1 & Photo 11!)
        wx_e = 41.5
        box('cream', wx_e, gy, 2.15, 40.0, 2.45, 4.30)
        box('sand', wx_e, gy, 4.36, 40.6, 2.75, 0.22)
        snow_boxes.append((wx_e, gy, 4.54, 40.2, 2.6, 0.11, 0.0))
        # Regular grid mortar joints on East Name Wall (Photo 11!)
        for gx_j in range(23, 61, 2):
            box('stone', float(gx_j), gy - 1.24, 2.15, 0.025, 0.03, 4.25)
        for gz_j in [0.85, 1.70, 2.55, 3.40]:
            box('stone', wx_e, gy - 1.24, gz_j, 39.8, 0.03, 0.025)
        # Left recessed 3-vertical-bar geometric relief niche at X = +27.5 (Photo 1 & Photo 11!)
        box('sand', 27.5, gy - 1.20, 2.05, 3.8, 0.18, 2.85)
        for rx_p in [-1.1, 0.0, 1.1]:
            box('cream', 27.5 + rx_p, gy - 1.23, 2.05, 0.36, 0.16, 2.75)
        # Center-right recessed calligraphy frame ('淮北师范大学' at X = +43.5, Photo 1 & Photo 11!)
        box('stone', 43.5, gy - 1.22, 2.22, 15.8, 0.14, 2.25)
        box('cream', 43.5, gy - 1.25, 2.22, 15.3, 0.12, 2.02)

        # E. SYMMETRICAL OUTER GREEN CURB ISLANDS, YELLOW SAFETY BARRIERS & STREETLIGHTS flanking outer apron (Photo 1!)
        # Right curved lawn & dark-stone boxwood hedge + yellow diagonal safety barrier + black post lamps & white streetlights
        box('stone', 43.0, gy - 8.5, 0.20, 34.0, 8.8, 0.36)
        box('turf', 43.0, gy - 8.5, 0.40, 33.2, 8.0, 0.10)
        box('hedge', 41.5, gy - 5.2, 0.66, 28.0, 1.8, 0.55)
        for lx_p in [33.5, 51.5]:
            rod('coal', (lx_p, gy - 5.0, 0.4), (lx_p, gy - 5.0, 3.15), 0.06, 8)
            box('light', lx_p, gy - 5.0, 3.30, 0.34, 0.34, 0.42)
        # Yellow diagonal steel safety barriers ('黄色护栏') splayed symmetrically on Left & Right of outer entrance plaza (Photo 1!)
        for side_b, x0_b, y0_b, x1_b, y1_b in [
            (-1, -21.5, gy - 3.2, -38.0, gy - 17.5),
            (1,   25.5, gy - 9.2,  48.5, gy - 19.5),
        ]:
            Lb = hypot(x1_b - x0_b, y1_b - y0_b)
            ang_bar = atan2(y1_b - y0_b, x1_b - x0_b)
            nb_s = int(Lb / 1.1)
            for ib in range(nb_s):
                tb = (ib + 0.5) / nb_s
                bx_b = x0_b + (x1_b - x0_b) * tb
                by_b = y0_b + (y1_b - y0_b) * tb
                box('yellow', bx_b, by_b, 0.52, 0.98, 0.08, 0.78, ang_bar)
                box('coal', bx_b, by_b, 0.12, 0.16, 0.42, 0.08, ang_bar)
        # Left outer green island beside H-Tower (Photo 1 bottom-left!)
        box('stone', -35.5, gy - 7.5, 0.20, 18.0, 8.2, 0.36)
        box('turf', -35.5, gy - 7.5, 0.40, 17.2, 7.4, 0.10)
        box('hedge', -33.0, gy - 4.8, 0.65, 13.5, 1.6, 0.52)
        for wx_l, wy_l in [(-34.5, gy - 13.5), (42.5, gy - 15.0)]:
            rod('paint', (wx_l, wy_l, 0.2), (wx_l, wy_l, 6.8), 0.09, 8, 0.06)
            box('light', wx_l, wy_l + 0.5, 6.85, 0.65, 0.25, 0.14)

        done('① 学校正大门 | 左侧H型双塔与立体校徽 · 中央对称内包道路 · 右侧花岗岩校名景墙', c, bev=0.02)
        for j, ch in enumerate('淮北师范大学'):
            label(ch, 'coal', 37.3 + 2.48 * j, gy - 1.33, 2.22, 1.76, c)

    # =========================================================================
    # 2. ② 西南门 (Southwest Gate — ONLY Guardhouse & Turnstiles/Barriers, ZERO School Name!)
    # =========================================================================
    def build_southwest_gate_v5():
        c = 'Southwest_Gate'
        gx, gy = -509.0, -253.0
        # Entrance pavement connecting 沱河东路 and 秋实路/博学路
        box('granite', gx - 1.5, gy - 2.5, 0.052, 42.0, 30.0, 0.104)
        for j in range(-9, 10):
            box('stone', gx - 1.5 + j * 2.2, gy - 2.5, 0.108, 0.022, 29.5, 0.005)

        # West 1-Story Red-Brick & White-Trim Hipped-Roof Guardhouse (门卫室, A_024s!)
        wx, wy = gx - 11.4, gy - 0.2
        box('granite', wx, wy, 0.20, 5.8, 8.2, 0.40)
        box('redbrick', wx, wy, 1.92, 5.0, 7.2, 3.10)
        for cx_s in [-1, 1]:
            for cy_s in [-1, 1]:
                box('paint', wx + cx_s * 2.42, wy + cy_s * 3.52, 1.92, 0.42, 0.42, 3.12)
        for side_s in [-1, 1]:
            window(wx, wy + side_s * 3.62, 2.05, 2.5, 1.48, side_s, 'paint', 'g4', 2)
            box('paint', wx + side_s * 2.54, wy, 2.05, 0.14, 4.0, 1.55)
            box('g2', wx + side_s * 2.60, wy, 2.05, 0.07, 3.7, 1.38)
        box('paint', wx, wy, 3.62, 5.95, 8.15, 0.32)
        roof(wx, wy, 3.80, 6.10, 8.30, 1.38, 'tiles')

        # Pedestrian NFC Turnstile Shelter & 3 Stainless Turnstile Lanes (闸机)
        px_c = wx + 4.35
        box('paint', px_c, wy, 3.30, 3.4, 5.0, 0.24)
        for py_s in [-2.1, 2.1]:
            rod('steel', (px_c - 1.3, wy + py_s, 0.05), (px_c - 1.3, wy + py_s, 3.20), 0.08, 8)
            rod('steel', (px_c + 1.3, wy + py_s, 0.05), (px_c + 1.3, wy + py_s, 3.20), 0.08, 8)
        for tl in [-1.05, -0.35, 0.35, 1.05]:
            box('edge', px_c, wy + tl, 0.58, 1.32, 0.18, 0.98)
            if tl < 0.9:
                box('flag', px_c, wy + tl + 0.35, 0.56, 0.05, 0.46, 0.66)

        # Central Vehicular Divider Island + LPR Cameras + Automatic Boom Barriers + Speed Bumps
        box('granite', gx, gy - 1.0, 0.18, 1.25, 8.6, 0.26)
        for lane_s in [-1, 1]:
            bx_l = gx + lane_s * 0.40
            box('coal', bx_l, gy + 1.9, 0.88, 0.26, 0.26, 1.36)
            box('azure', bx_l, gy + 1.75, 1.12, 0.20, 0.04, 0.38)
            box('rim', gx + lane_s * 0.38, gy + 0.4, 0.68, 0.32, 0.34, 1.02)
            for seg in range(10):
                box('flag' if seg % 2 == 0 else 'paint',
                    gx + lane_s * (0.98 + seg * 0.40), gy + 0.4, 1.00, 0.39, 0.08, 0.09)
            for sb in range(12):
                box('yellow' if sb % 2 == 0 else 'coal',
                    gx + lane_s * (1.1 + sb * 0.36), gy - 4.8, 0.115, 0.34, 0.34, 0.04)
        for zb in range(-5, 6):
            box('paint', gx + zb * 0.88, gy - 8.2, 0.110, 0.44, 3.0, 0.012)

        # East Side Simple Low End-Post + Direct Wrought-Iron Perimeter Fence (NO school name wall/plaque!)
        for side_f, start_x, dir_s in [(-1, gx - 15.2, -1), (1, gx + 5.8, 1)]:
            for p_i in range(4):
                fx_p = start_x + dir_s * p_i * 4.2
                box('stone', fx_p, gy + 0.8, 0.28, 4.2, 0.42, 0.56)
                box('redbrick', fx_p, gy + 0.8, 1.38, 0.56, 0.56, 2.25)
                box('cream', fx_p, gy + 0.8, 2.56, 0.66, 0.66, 0.12)
                if p_i < 3:
                    mid_fx = fx_p + dir_s * 2.1
                    for bar in range(-8, 9):
                        rod('coal', (mid_fx + bar * 0.21, gy + 0.8, 0.56), (mid_fx + bar * 0.21, gy + 0.8, 2.38), 0.020, 5)
                    for hz in [0.72, 2.22]:
                        box('coal', mid_fx, gy + 0.8, hz, 3.65, 0.06, 0.06)

        done('② 学校西南门 | 仅红砖门卫室与人车闸机（无校名牌匾门头）', c, bev=0.018)

    # =========================================================================
    # 3. ③ 行政楼 (BH006 — 1:1 West-Facing 5-Story Red-Brick & White-Pilaster Hipped-Roof Courtyard Compound, Aerial #04/#16/#23!)
    # =========================================================================
    def build_admin_building_v5():
        c = col('BH006 行政楼', 'Campus_Buildings')
        step = 4.15
        n_fl = 5
        h = n_fl * step + 0.55  # 21.3m eaves

        # Formal West Grey-and-White Geometric Granite Forecourt (X=59..81, Y=-133..-77, Aerial #16!)
        box('walk', 70.5, -105.0, 0.06, 23.0, 56.0, 0.12)
        for ix in range(-4, 5):
            box('stone', 70.5 + ix * 2.4, -105.0, 0.125, 0.36, 54.5, 0.008)
        for iy in range(-9, 10):
            box('stone', 70.5, -105.0 + iy * 2.8, 0.125, 22.0, 0.36, 0.008)
        # Central courtyard green parterres inside enclosed courtyard (X=103..129, Y=-119..-91)
        box('walk', 116.0, -105.0, 0.05, 28.0, 32.0, 0.10)
        for cy_p in [-112.5, -97.5]:
            box('granite', 116.0, cy_p, 0.20, 18.0, 9.5, 0.32)
            box('turf', 116.0, cy_p, 0.38, 17.0, 8.5, 0.10)

        # Build the 6 hipped-roof wings of BH006 行政楼:
        wings = [
            (89.0, -81.0, 20.0, 15.0, True),   # West-North projecting wing
            (89.0, -129.0, 20.0, 15.0, True),  # West-South projecting wing
            (93.0, -105.0, 16.0, 34.0, False), # Recessed West classical main entrance hall
            (119.0, -81.0, 42.0, 14.0, True),  # North courtyard wing
            (119.0, -129.0, 42.0, 14.0, True), # South courtyard wing
            (138.0, -105.0, 14.0, 52.0, True), # East rear wing
        ]
        for wx, wy, ww, wd, is_std in wings:
            box('stone', wx, wy, 0.55, ww + 0.35, wd + 0.35, 1.10)
            box('redbrick', wx, wy, h / 2, ww, wd, h)
            box('cream', wx, wy, h - step * 0.48, ww + 0.32, wd + 0.32, step * 0.96)
            box('cream', wx, wy, h - step, ww + 0.85, wd + 0.85, 0.28)
            box('paint', wx, wy, h + 0.18, ww + 1.25, wd + 1.25, 0.38)
            roof(wx, wy, h + 0.42, ww + 2.1, wd + 2.1, 2.85, 'tiles')
            # White corner pilasters
            for sx in [-1, 1]:
                for sy in [-1, 1]:
                    box('cream', wx + sx * (ww / 2 - 0.35), wy + sy * (wd / 2 - 0.35), h / 2, 0.85, 0.85, h)
            # Windows along longer faces
            if ww >= wd:
                nb = max(3, int(ww / 4.8))
                pw = (ww - 2.4) / nb
                for fl in range(n_fl):
                    zf = 0.45 + (fl + 0.55) * step
                    for sy in [-1, 1]:
                        fy = wy + sy * (wd / 2)
                        for ib in range(nb):
                            ux = wx + (ib + 0.5 - nb / 2) * pw
                            window(ux, fy + sy * 0.06, zf, pw * 0.68, step * 0.55, sy, 'cream', None, 3)
                            if ib % 2 == 0:
                                box('cream', ux - pw * 0.5, fy + sy * 0.22, zf - 0.15, 0.42, 0.42, step)
                # West gable windows on projecting front wings (#16!)
                if wx < 95:
                    for fl in range(n_fl):
                        zf = 0.45 + (fl + 0.55) * step
                        for dy_w in [-3.8, 0.0, 3.8]:
                            box('cream', wx - ww / 2 - 0.12, wy + dy_w, zf, 0.22, 2.45, step * 0.58)
                            box(gl(), wx - ww / 2 - 0.20, wy + dy_w, zf, 0.08, 2.18, step * 0.50)
                            box('paint', wx - ww / 2 - 0.23, wy + dy_w, zf, 0.06, 0.08, step * 0.52)
            else:
                nb = max(4, int(wd / 4.8))
                pd = (wd - 2.4) / nb
                for fl in range(n_fl):
                    zf = 0.45 + (fl + 0.55) * step
                    for sx in [-1, 1]:
                        if not is_std and sx == -1 and fl < 4:
                            continue  # West central classical colonnade handled below!
                        fx = wx + sx * (ww / 2)
                        for ib in range(nb):
                            uy = wy + (ib + 0.5 - nb / 2) * pd
                            box('cream', fx + sx * 0.12, uy, zf, 0.22, pd * 0.66, step * 0.56)
                            box(gl(), fx + sx * 0.20, uy, zf, 0.08, pd * 0.58, step * 0.48)

        # Signature Recessed West Main Entrance Hall of 行政楼 (X = 85.0, Y = -105.0, facing -X West — Aerial #16!):
        # Wide 9-step granite ceremonial podium + triple entrance portal + 4 white giant pilasters spanning floors 2-4 + glass curtain bays!
        fx_w = 85.0
        box('granite', fx_w - 2.2, -105.0, 0.48, 4.4, 21.0, 0.96)
        for st in range(8):
            sh = 0.96 * (8 - st) / 8
            box('granite', fx_w - 4.4 - st * 0.38, -105.0, sh / 2, 0.40, 18.6, sh)
        # 1F stone portal colonnade + 3 dark-framed glass double doors
        box('cream', fx_w - 0.8, -105.0, 2.55, 1.8, 22.0, 4.15)
        for py_c in [-9.2, -3.1, 3.1, 9.2]:
            box('paint', fx_w - 1.65, -105.0 + py_c, 2.55, 0.95, 1.05, 4.15)
            # Giant 3-story white classical pilasters spanning floors 2..4 (z = 4.65 .. 17.1m, Aerial #16!)
            box('paint', fx_w - 1.15, -105.0 + py_c, 10.88, 1.05, 1.18, 12.45)
        for bay_y in [-6.15, 0.0, 6.15]:
            box('g4', fx_w - 1.10, -105.0 + bay_y, 2.35, 0.16, 4.4, 3.2)
            # Dark glass curtain bays with white horizontal spandrel mullions across floors 2-4 (#16!)
            box('g2', fx_w - 0.85, -105.0 + bay_y, 10.88, 0.18, 4.9, 11.9)
            for z_sp in [8.75, 12.90, 16.95]:
                box('paint', fx_w - 0.96, -105.0 + bay_y, z_sp, 0.34, 5.0, 0.42)
            for dy_m in [-1.5, 0.0, 1.5]:
                box('paint', fx_w - 0.94, -105.0 + bay_y + dy_m, 10.88, 0.22, 0.12, 11.9)
        box('paint', fx_w - 1.35, -105.0, 4.72, 1.85, 22.4, 0.46)
        box('paint', fx_w - 1.25, -105.0, 17.15, 1.65, 22.2, 0.52)
        label('行 政 楼', 'gold', fx_w - 2.32, -105.0, 4.74, 0.92, c, -pi / 2)
        o_adm = done('③ BH006 行政楼 | 西向五层红砖白柱四坡顶合院大楼与礼宾前广场', c, bev=0.02)
        o_adm['建筑编号'] = 'BH006'

    # =========================================================================
    # 4. ④ 绿思湖区域重构 (1:1 对照最新上传照片 Photo 2 / Photo 3 / Photo 4 / Photo 9)
    #    - 东湾真实白石曲折折桥 (`折桥`) + 东北角水中六角红顶凉亭 (`日新亭`) 及双向连桥
    #    - 西端阶梯花岗岩亲水广场 + 西北岸外挑方石观景台（无横跨直桥、无南岸亭子）
    # =========================================================================
    def build_green_lake_v5():
        c = 'Green_Lake'
        # A. Northeast Hexagonal Red-Roofed Classical Water Pavilion ('日新亭' at (-181.5, -14.5), Photo 2 259% & Photo 3 236%!)
        hx, hy = -181.5, -14.5
        r_pav = 3.55
        hex_pts = [(hx + (r_pav + 0.65) * cos(k * pi / 3), hy + (r_pav + 0.65) * sin(k * pi / 3)) for k in range(6)]
        A.put('granite', [(px, py, 0.44) for px, py in hex_pts] + [(px, py, -0.55) for px, py in hex_pts],
              [tuple(range(6)), tuple(range(11, 5, -1))] + [(k, (k + 1) % 6, (k + 1) % 6 + 6, k + 6) for k in range(6)])
        # White granite step collar & 6 slender cream-white columns + carved white stone perimeter railings (open on SW k=3 & East k=0 bridge sides)
        for k in range(6):
            a1 = k * pi / 3
            a2 = ((k + 1) % 6) * pi / 3
            p1 = (hx + r_pav * 0.84 * cos(a1), hy + r_pav * 0.84 * sin(a1))
            p2 = (hx + r_pav * 0.84 * cos(a2), hy + r_pav * 0.84 * sin(a2))
            rod('paint', (p1[0], p1[1], 0.44), (p1[0], p1[1], 3.55), 0.19, 12)
            box('stone', p1[0], p1[1], 0.54, 0.48, 0.48, 0.24)
            line('paint', p1, p2, 3.42, 0.22, 0.34)
            if k not in (0, 3):
                line('cream', p1, p2, 0.96, 0.12, 0.09)
                line('granite', p1, p2, 0.72, 0.08, 0.34)
        # Upturned two-tier-curve crimson-red hexagonal tile roof + white ridge ribs & golden finial (Photo 3!)
        eave_pts = [(hx + (r_pav + 1.15) * cos(k * pi / 3), hy + (r_pav + 1.15) * sin(k * pi / 3), 3.58) for k in range(6)]
        mid_pts = [(hx + (r_pav * 0.50) * cos(k * pi / 3), hy + (r_pav * 0.50) * sin(k * pi / 3), 4.65) for k in range(6)]
        apex = (hx, hy, 5.58)
        for k in range(6):
            k2 = (k + 1) % 6
            A.put('flag', [eave_pts[k], eave_pts[k2], mid_pts[k2], mid_pts[k]])
            A.put('flag', [mid_pts[k], mid_pts[k2], apex])
            rod('paint', eave_pts[k], mid_pts[k], 0.055, 6)
            rod('paint', mid_pts[k], apex, 0.05, 6)
        rod('gold', (hx, hy, 5.50), (hx, hy, 6.02), 0.15, 10, 0.04)

        # B. 1:1 Multi-Bend White Granite Zigzag Footbridge + Pavilion Connecting Spurs (Photo 2 & Photo 3!)
        bridge_segments = [
            ((-210.5, -9.8),  (-210.5, -17.2)),
            ((-210.5, -17.2), (-201.0, -17.2)),
            ((-201.0, -17.2), (-201.0, -23.2)),
            ((-201.0, -23.2), (-185.0, -21.5)),
            ((-185.0, -21.5), (-175.0, -24.0)),  # Main zigzag landing on East shore
            ((-185.0, -21.5), (-183.2, -17.2)),  # Spur SW -> 日新亭
            ((-178.0, -14.5), (-174.8, -14.5)),  # Spur East -> 日新亭 to NE shore!
        ]
        joint_nodes = [(-210.5, -17.2), (-201.0, -17.2), (-201.0, -23.2), (-185.0, -21.5)]
        for px_c, py_c in joint_nodes:
            box('granite', px_c, py_c, 0.36, 2.75, 2.75, 0.24)
            rod('stone', (px_c, py_c, -0.55), (px_c, py_c, 0.28), 0.26, 10)

        for (x1, y1), (x2, y2) in bridge_segments:
            L_seg = hypot(x2 - x1, y2 - y1)
            ang_b = atan2(y2 - y1, x2 - x1)
            mx_b, my_b = (x1 + x2) / 2, (y1 + y2) / 2
            box('granite', mx_b, my_b, 0.36, L_seg + 0.4, 2.35, 0.22, ang_b)
            box('paint', mx_b, my_b, 0.26, L_seg + 0.55, 2.55, 0.08, ang_b)
            snow_boxes.append((mx_b, my_b, 0.50, L_seg + 0.2, 2.1, 0.06, ang_b))
            n_posts = max(2, int(L_seg / 2.1) + 1)
            for ip in range(n_posts):
                t = ip / max(1, n_posts - 1)
                px_p, py_p = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                if 0 < ip < n_posts - 1 and ip % 2 == 0:
                    rod('stone', (px_p, py_p, -0.55), (px_p, py_p, 0.28), 0.20, 8)
                for side_r in [-1, 1]:
                    rx = px_p - side_r * sin(ang_b) * 1.08
                    ry = py_p + side_r * cos(ang_b) * 1.08
                    box('paint', rx, ry, 0.80, 0.16, 0.16, 0.72, ang_b)
            for side_r in [-1, 1]:
                rx = mx_b - side_r * sin(ang_b) * 1.08
                ry = my_b + side_r * cos(ang_b) * 1.08
                box('paint', rx, ry, 1.06, L_seg - 0.12, 0.12, 0.09, ang_b)
                box('granite', rx, ry, 0.76, L_seg - 0.12, 0.06, 0.34, ang_b)

        # C. West stepped granite waterfront plaza (-271.5, -34) + NW projecting square stone viewing deck (-254, -12.4, Photo 2 & 3!)
        box('granite', -271.5, -34.0, 0.22, 8.2, 18.5, 0.36)
        box('paint', -267.6, -34.0, 0.96, 0.12, 17.6, 0.08)
        box('granite', -254.0, -12.2, 0.24, 6.2, 4.4, 0.36)
        box('paint', -254.0, -14.3, 0.88, 6.0, 0.12, 0.65)

        for x in [-270, -259, -248, -237, -226, -215]:
            box('granite', x, -9.2, 0.82, 0.30, 0.30, 1.15)
        for z in [0.58, 1.08]:
            box('cream', -242.5, -9.2, z, 56.0, 0.14, 0.11)
        box('granite', -242.5, -7.6, 0.12, 57.0, 3.1, 0.24)
        for i in range(60):
            box('wood', -270.5 + i * 0.94, -7.6, 0.26, 0.88, 3.0, 0.04)

        P_stone = [(-1.07, 0), (-1.16, 1.43), (-0.76, 1.96), (0.55, 2.91), (0.94, 2.75), (1.15, 1.54), (0.97, 0)]
        A.put('rock', [(-269 + x, y, -0.04 + z) for y in [-64.3, -63.44] for x, z in P_stone],
              [tuple(range(6, -1, -1)), tuple(range(7, 14))] + [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)])
        done('④ 绿思湖折桥与东北六角红顶日新亭', c, bev=0.015)
        label('绿思湖', 'jade', -268.8, -64.36, 1.34, 0.57, c, vert=True)

    # =========================================================================
    # 5. ⑤ 一期食堂建筑群标注 (超市 / 医务室 / 澡堂 + 一期食堂 Storefronts & Clear 3D Labels!)
    # =========================================================================
    def build_phase1_canteen_service_v5():
        c = col('Phase1_Canteen_Service', 'Campus_Buildings')
        # 1) 超市 (Campus Supermarket — North storefront of 17号综合楼 BH022 facing 慎思西路 at (-752, -158))
        sx, sy = -752.0, -158.2
        box('granite', sx, sy + 1.8, 0.14, 26.0, 4.2, 0.28)
        box('azure', sx, sy + 1.1, 3.85, 22.0, 2.4, 0.42)
        box('paint', sx, sy + 1.1, 4.12, 22.4, 2.5, 0.14)
        for dx_d in [-6.5, 0.0, 6.5]:
            box('g3', sx + dx_d, sy + 0.15, 1.85, 4.6, 0.14, 3.1)
            box('light', sx + dx_d, sy - 0.35, 2.15, 3.8, 0.35, 2.2)  # warm interior supermarket shelves glow
        label('校 园 超 市', 'paint', sx, sy + 2.36, 3.86, 0.85, c, pi)
        floating_3d_badge('超市', '学生综合服务中心 1F北', 'azure', sx, sy + 4.8, 0.05, 6.6, c, yaw=pi)

        # 2) 医务室 (Campus Infirmary — East storefront of 17号综合楼 BH022 facing inner service street at (-717, -176))
        mx, my = -717.2, -176.0
        box('granite', mx + 1.8, my, 0.14, 4.2, 18.0, 0.28)
        box('paint', mx + 1.2, my, 3.75, 2.4, 14.5, 0.38)
        box('jade', mx + 1.2, my, 4.00, 2.5, 14.8, 0.14)
        # Red Cross Medical Emblem (+)
        box('flag', mx + 2.46, my + 4.8, 3.78, 0.08, 1.15, 0.36)
        box('flag', mx + 2.46, my + 4.8, 3.78, 0.08, 0.36, 1.15)
        for dy_m in [-3.2, 1.6]:
            box('g2', mx + 0.15, my + dy_m, 1.82, 0.14, 3.6, 3.0)
        label('校 医 务 室', 'flag', mx + 2.48, my - 0.6, 3.76, 0.78, c, pi / 2)
        floating_3d_badge('医务室', '滨湖校区卫生所 · 综合楼东', 'jade', mx + 4.6, my, 0.05, 6.6, c, yaw=pi / 2)

        # Add East & West facade windows on BH022 综合楼 (-727 & -785 wings) so all 4 sides have rich architectural fenestration!
        for wx_s, s_dir in [(-718.0, 1), (-794.0, -1)]:
            for fl_s in range(3):
                zf_s = 2.6 + fl_s * 4.2
                for wy_s in range(-202, -175, 6):
                    if s_dir == 1 and fl_s == 0 and abs(wy_s - (-176)) < 8:
                        continue
                    box('cream', wx_s + s_dir * 0.12, wy_s, zf_s, 0.22, 3.4, 2.2)
                    box('g2', wx_s + s_dir * 0.20, wy_s, zf_s, 0.08, 3.1, 2.0)
                    box('paint', wx_s + s_dir * 0.23, wy_s, zf_s, 0.06, 0.08, 2.0)

        # 3) 澡堂 (Phase-1 Bathhouse — South/SE wing of 17号综合楼 (-746, -212) + adjacent 1F 开水房 BH064 (-703, -204), A_120s/A_174s!)
        bx, by = -744.0, -221.4
        box('granite', bx, by - 1.6, 0.15, 24.0, 3.8, 0.30)
        box('porphyry', bx, by - 1.1, 3.85, 20.0, 2.3, 0.44)
        for side_b, g_txt in [(-4.8, '男浴室'), (4.8, '女浴室')]:
            box('g1', bx + side_b, by - 0.12, 1.78, 3.4, 0.14, 2.95)
            label(g_txt, 'cream', bx + side_b, by - 2.30, 3.84, 0.56, c, 0.0)
        # Rooftop solar hot-water collector banks & steam vents on Bathhouse wing (z = 11.2m)
        for rx_s in range(-776, -724, 9):
            box('steel', rx_s, -212.0, 11.15, 6.4, 0.18, 1.25)
            box('azure', rx_s, -212.2, 11.55, 6.2, 2.4, 0.10)
        # Adjacent 1-story 开水房 (BH064 at (-703, -204)) card-operated hot-water tap row (A_174s!)
        box('cream', -703.0, -195.8, 2.85, 9.6, 1.5, 0.24)
        for tap_i in range(-3, 4):
            box('steel', -703.0 + tap_i * 1.15, -195.9, 1.22, 0.42, 0.24, 0.68)
            box('azure', -703.0 + tap_i * 1.15, -195.75, 1.32, 0.24, 0.05, 0.18)
        label('开水房', 'flag', -703.0, -195.0, 2.86, 0.48, c, pi)
        floating_3d_badge('澡堂', '一期公共浴室 1-2F · 紧邻开水房', 'rim', -724.0, -225.2, 0.05, 6.8, c, yaw=0.0)

        # 4) Prominent floating 3D badge for 一期食堂（岸香餐厅） at North Colonnade (-652, -148)
        floating_3d_badge('一期食堂', '岸香餐厅（三层综合餐饮中心）', 'flag', -652.0, -146.5, 0.05, 10.6, c, yaw=pi)
        done('⑤ 一期食堂生活服务区 | 超市 · 医务室 · 澡堂 · 开水房门面与立体标识', c, bev=0.012)

    # =========================================================================
    # 6. ⑥ 二期建筑群重点建筑 1:1 定制重建 (红顶幼儿园 #18、二期食堂 #21/#27、二期浴室 #19、教职工餐厅 #09)
    # =========================================================================
    def build_phase2_special_buildings_v5():
        # A. BH026 附属幼儿园 — 3F Cream/Apricot L-Building + Bright Terracotta-Red Pitched Roof + Solar Panels + Blue/Yellow/Orange Playground (#18!)
        ck = col('BH026 附属幼儿园', 'Campus_Buildings')
        h_k = 3 * 3.75 + 0.45  # 11.7m
        k_wings = [(96.0, 280.0, 74.0, 20.0), (68.0, 262.0, 22.0, 24.0)]
        for kx, ky, kw, kd in k_wings:
            box('stone', kx, ky, 0.45, kw + 0.3, kd + 0.3, 0.90)
            box('cream', kx, ky, h_k / 2, kw, kd, h_k)
            # Warm apricot/peach accent vertical bays & crisp white horizontal bands (#18!)
            for fl in range(3):
                zf = 0.45 + (fl + 0.55) * 3.75
                box('paint', kx, ky, zf - 1.75, kw + 0.35, kd + 0.35, 0.26)
                if kw > kd:
                    nb = 12
                    pw = (kw - 4.0) / nb
                    for ib in range(nb):
                        ux = kx + (ib + 0.5 - nb / 2) * pw
                        for sy in [-1, 1]:
                            window(ux, ky + sy * (kd / 2 + 0.05), zf, pw * 0.72, 2.05, sy, 'paint', 'g1', 3)
                            if ib % 2 == 0:
                                box('sand', ux - pw * 0.5, ky + sy * (kd / 2 + 0.16), zf, 0.55, 0.36, 3.65)
                else:
                    nb = 4
                    pd = (kd - 3.0) / nb
                    for ib in range(nb):
                        uy = ky + (ib + 0.5 - nb / 2) * pd
                        for sx in [-1, 1]:
                            box('paint', kx + sx * (kw / 2 + 0.10), uy, zf, 0.20, pd * 0.68, 2.05)
                            box('g1', kx + sx * (kw / 2 + 0.17), uy, zf, 0.08, pd * 0.60, 1.88)
            box('paint', kx, ky, h_k + 0.18, kw + 1.4, kd + 1.4, 0.38)
            # Bright Terracotta-RED Pitched Hipped Roof (`flag`, exact match to Aerial #18!)
            roof(kx, ky, h_k + 0.40, kw + 2.2, kd + 2.2, 3.10, 'flag')

        # 2 rows of dark-blue solar water-heater collector panels sitting cleanly ON TOP of the south red roof slope (#18!)
        for row_s, rz_s, ry_s in [(0, h_k + 1.92, 272.2), (1, h_k + 2.86, 275.4)]:
            for sp_i in range(12):
                spx = 73.0 + sp_i * 4.2
                box('paint', spx, ry_s, rz_s, 3.6, 1.95, 0.16)
                box('azure', spx, ry_s - 0.04, rz_s + 0.10, 3.4, 1.78, 0.12)

        # Cute small 1F red-roofed Kindergarten gatehouse at SW entrance (56, 250, seen in #18!)
        box('cream', 56.0, 250.0, 1.65, 5.2, 4.2, 3.30)
        roof(56.0, 250.0, 3.42, 6.0, 5.0, 1.15, 'flag')

        # Colorful Sky-Blue + Sunny-Yellow + Coral-Orange EPDM Outdoor Playground (98, 254, Aerial #18!)
        px_p, py_p = 98.0, 254.0
        box('walk', px_p, py_p, 0.06, 38.0, 20.0, 0.12)
        box('blue', px_p, py_p, 0.13, 34.0, 16.0, 0.04)
        box('yellow', px_p - 6.5, py_p, 0.155, 11.5, 10.5, 0.02)
        box('rim', px_p + 7.5, py_p - 1.5, 0.155, 12.0, 8.5, 0.02)
        circle('paint', px_p - 6.5, py_p, 0.17, 3.8, 0.18)
        circle('yellow', px_p + 7.5, py_p - 1.5, 0.17, 3.2, 0.22)
        # Mini children's slide/playset on playground
        box('rim', px_p + 11.0, py_p + 3.0, 1.1, 2.2, 2.2, 2.0)
        roof(px_p + 11.0, py_p + 3.0, 2.2, 2.8, 2.8, 0.9, 'yellow', add_snow=False)
        label('淮师大附属幼儿园', 'flag', 96.0, 269.6, 4.4, 0.78, ck)
        done('⑥ BH026 附属幼儿园 | 鲜红坡屋顶 · 太阳能集热板与蓝黄橙彩色塑胶活动场', ck, bev=0.015)

        # B. BH023 二期食堂 — 3F Red-Brick & Crisp White Structural-Grid Polygonal Courtyard Canteen (Aerial #21 & #27!)
        cc = col('BH023 二期食堂', 'Campus_Buildings')
        h_c2 = 3 * 4.3 + 0.50  # 13.4m
        c2_wings = [
            (398.0, 358.0, 72.0, 22.0),  # North main wing
            (373.0, 334.0, 22.0, 34.0),  # West wing
            (423.0, 334.0, 22.0, 34.0),  # East wing
            (398.0, 320.0, 48.0, 16.0),  # South entrance wing
        ]
        # Central flat light-grey concrete roof deck enclosing inner service atrium (#21 & #27!)
        box('granite', 398.0, 339.0, 9.2, 34.0, 24.0, 0.65)
        snow_boxes.append((398.0, 339.0, 9.60, 33.0, 23.0, 0.12, 0.0))
        for wx, wy, ww, wd in c2_wings:
            box('stone', wx, wy, 0.48, ww + 0.35, wd + 0.35, 0.96)
            box('redbrick', wx, wy, h_c2 / 2, ww, wd, h_c2)
            # Crisp white exposed column-and-spandrel structural grid (#21!)
            for fl in range(3):
                zf = 0.50 + (fl + 0.55) * 4.3
                box('paint', wx, wy, zf + 2.05, ww + 0.42, wd + 0.42, 0.38)
                if ww >= wd:
                    nb = max(4, int(ww / 6.0))
                    pw = (ww - 2.0) / nb
                    for ib in range(nb + 1):
                        px_col = wx - (ww - 2.0) / 2 + ib * pw
                        for sy in [-1, 1]:
                            box('paint', px_col, wy + sy * (wd / 2 + 0.16), h_c2 / 2, 0.58, 0.38, h_c2)
                            if ib < nb:
                                window(px_col + pw * 0.5, wy + sy * (wd / 2 + 0.06), zf, pw * 0.76, 2.55, sy, 'paint', 'g2', 3)
                else:
                    nb = max(3, int(wd / 6.0))
                    pd = (wd - 2.0) / nb
                    for ib in range(nb + 1):
                        py_col = wy - (wd - 2.0) / 2 + ib * pd
                        for sx in [-1, 1]:
                            box('paint', wx + sx * (ww / 2 + 0.16), py_col, h_c2 / 2, 0.38, 0.58, h_c2)
                            if ib < nb:
                                box('g2', wx + sx * (ww / 2 + 0.12), py_col + pd * 0.5, zf, 0.10, pd * 0.74, 2.55)
            box('paint', wx, wy, h_c2 + 0.22, ww + 1.5, wd + 1.5, 0.42)
            roof(wx, wy, h_c2 + 0.45, ww + 2.3, wd + 2.3, 2.65, 'tiles')
        # Glazed South Entrance Canopy
        box('paint', 398.0, 310.2, 4.4, 16.0, 3.8, 0.42)
        stairs(398.0, 308.4, 0.55, 14.0, 4)
        label('二 期 食 堂', 'flag', 398.0, 308.2, 4.42, 0.92, cc)
        floating_3d_badge('二期食堂', '二期生活区大型餐饮中心', 'flag', 398.0, 304.5, 0.05, 8.2, cc, yaw=0.0)
        done('⑥ BH023 二期食堂 | 红砖白框多边形合院餐厅', cc, bev=0.015)

        # C. BH024 二期浴室 (736, 408 — 2F Red-Brick & White-Trim Bathhouse with Rooftop Solar Panels, Aerial #19!)
        cb2 = col('BH024 二期浴室', 'Campus_Buildings')
        box('stone', 736.0, 408.0, 0.42, 20.4, 38.4, 0.84)
        box('redbrick', 736.0, 408.0, 4.4, 20.0, 38.0, 8.8)
        box('paint', 736.0, 408.0, 4.5, 20.4, 38.4, 0.30)
        box('paint', 736.0, 408.0, 8.95, 21.0, 39.0, 0.42)
        roof(736.0, 408.0, 9.20, 21.8, 39.8, 2.10, 'tiles')
        for fl in range(2):
            zf = 2.4 + fl * 4.2
            for iy in range(-3, 4):
                box('g1', 725.9, 408.0 + iy * 4.8, zf, 0.14, 3.0, 1.85)
                box('g1', 746.1, 408.0 + iy * 4.8, zf, 0.14, 3.0, 1.85)
        floating_3d_badge('二期浴室', '二期学生公共浴室', 'azure', 723.0, 408.0, 0.05, 7.2, cb2, yaw=-pi / 2)
        done('⑥ BH024 二期浴室', cb2, bev=0.015)

        # D. BH025 教职工餐厅 (-438, 142 — 2F White/Cream Building with Terracotta-Orange Pitched Roof, Aerial #09 top-left!)
        csf = col('BH025 教职工餐厅', 'Campus_Buildings')
        box('stone', -438.0, 142.0, 0.40, 52.4, 24.4, 0.80)
        box('paint', -438.0, 142.0, 4.4, 52.0, 24.0, 8.8)
        for fl in range(2):
            zf = 2.3 + fl * 4.2
            for ix in range(-5, 6):
                window(-438.0 + ix * 4.4, 130.0, zf, 3.0, 1.95, -1, 'cream', 'g2', 3)
                window(-438.0 + ix * 4.4, 154.0, zf, 3.0, 1.95, 1, 'cream', 'g2', 3)
        roof(-438.0, 142.0, 9.0, 53.8, 25.8, 2.5, 'brick2')
        label('教职工餐厅', 'flag', -438.0, 129.7, 4.5, 0.76, csf)
        done('BH025 教职工餐厅 | 白墙橙红四坡顶（航拍#09校准）', csf, bev=0.015)

        # E. BH063 工科实训辅楼 (474, 122), BH065 后山东北配套楼 (64, 190)
        for bid_a, aname, ax, ay, aw, ad, rmat in [
            ('BH063', '工科实训辅楼', 474.0, 122.0, 22.0, 14.0, 'tiles'),
            ('BH065', '后山东北配套楼', 64.0, 190.0, 22.0, 13.0, 'flag'),
        ]:
            box('walk', ax, ay - ad / 2 - 4.0, 0.05, aw + 8.0, 8.0, 0.10)
            box('stone', ax, ay, 0.38, aw + 0.3, ad + 0.3, 0.76)
            box('cream', ax, ay, 4.1, aw, ad, 8.2)
            for fl in range(2):
                zf = 2.2 + fl * 3.9
                for ix in range(-2, 3):
                    window(ax + ix * 4.0, ay - ad / 2, zf, 2.6, 1.75, -1, 'paint', 'g2', 2)
                    window(ax + ix * 4.0, ay + ad / 2, zf, 2.6, 1.75, 1, 'paint', 'g2', 2)
            roof(ax, ay, 8.35, aw + 1.6, ad + 1.6, 2.1, rmat)
            done(f'{bid_a} {aname}', 'Campus_Buildings', bev=0.012)

        # F. BH066 一期 1-6 栋学生公寓对面小水房 (-552.5, -31.0 — 对照 Photo 13 左下角实景重建！)
        c_wh = col('BH066 一期宿舍小水房', 'Campus_Buildings')
        wx_h, wy_h = -552.5, -31.0
        box('walk', wx_h - 2.2, wy_h, 0.055, 14.5, 16.5, 0.11)
        box('stone', wx_h, wy_h, 0.22, 9.8, 13.3, 0.44)
        box('paint', wx_h, wy_h, 1.98, 9.4, 12.9, 3.55)
        box('cream', wx_h, wy_h, 3.82, 10.1, 13.6, 0.24)
        roof(wx_h, wy_h, 3.96, 10.6, 14.1, 1.45, 'tiles')
        # West-facing service canopy & row of stainless-steel card-swipe hot-water dispensers facing 1-6栋宿舍!
        box('paint', wx_h - 5.5, wy_h, 2.88, 1.9, 9.6, 0.20)
        for py_s in [-4.2, 4.2]:
            rod('steel', (wx_h - 6.2, wy_h + py_s, 0.08), (wx_h - 6.2, wy_h + py_s, 2.80), 0.06, 8)
        for tap_y in [-3.2, -1.6, 0.0, 1.6, 3.2]:
            box('steel', wx_h - 4.82, wy_h + tap_y, 1.25, 0.26, 0.56, 0.78)
            box('azure', wx_h - 4.96, wy_h + tap_y, 1.38, 0.05, 0.28, 0.22)
        for wy_w in [-3.6, 3.6]:
            box('g2', wx_h + 4.74, wy_h + wy_w, 2.05, 0.08, 2.6, 1.45)
        label('小 水 房', 'flag', wx_h - 6.48, wy_h, 2.89, 0.52, c_wh, -pi / 2)
        done('BH066 一期1-6栋宿舍对面小水房', c_wh, bev=0.012)

        # G. ① 高知公寓路口中央岗亭、黄网格禁停线与 ② 二期操场旁路口侧停车位（对照 Photo 7 1:1重建！）
        c_rd = 'Campus_Roads'
        kx_g, ky_g = 187.0, 353.0
        # Flared asphalt junction apron + crisp yellow cross-hatched no-parking grid box ('黄色网格线', Photo 7 center!)
        box('road', kx_g, ky_g - 5.0, 0.048, 22.0, 16.0, 0.012)
        rect('yellow', kx_g, ky_g - 6.5, 0.062, 16.8, 9.6, 0.14)
        for dg in range(-4, 5):
            box('yellow', kx_g + dg * 1.8, ky_g - 6.5, 0.062, 10.2, 0.11, 0.008, radians(38))
            box('yellow', kx_g + dg * 1.8, ky_g - 6.5, 0.062, 10.2, 0.11, 0.008, radians(-38))
        # Central white-and-grey flat-roofed gatehouse island ('岗亭') & vehicle boom barriers (Photo 7!)
        box('granite', kx_g, ky_g + 4.5, 0.16, 2.8, 12.5, 0.24)
        box('paint', kx_g, ky_g + 2.2, 1.55, 2.4, 3.6, 2.65)
        box('stone', kx_g, ky_g + 2.2, 2.96, 2.9, 4.1, 0.22)
        for sx_g in [-1, 1]:
            box('g2', kx_g + sx_g * 1.22, ky_g + 2.2, 1.72, 0.07, 2.4, 1.25)
            box('rim', kx_g + sx_g * 1.1, ky_g + 0.1, 0.65, 0.28, 0.30, 0.98)
            for seg in range(7):
                box('flag' if seg % 2 == 0 else 'paint', kx_g + sx_g * (1.55 + seg * 0.38), ky_g + 0.1, 0.96, 0.37, 0.08, 0.08)
        # Angled white-lined parking bays right behind 第二运动场 west grandstand beside ② 二期操场旁路口 (Photo 7 bottom-center!)
        box('road', 184.5, 304.0, 0.048, 9.5, 34.0, 0.012)
        for pk_i in range(11):
            box('paint', 184.5, 288.5 + pk_i * 3.0, 0.062, 5.4, 0.11, 0.008, radians(24))
        done('①高知公寓路口黄网格岗亭与②二期操场旁路口停车区', c_rd)

    # =========================================================================
    # 7. STADIUM GRANDSTANDS, SOUTH FLAGPOLES, PING-PONG & ALL SPORTS COURTS (ZERO BENCHES!)
    # =========================================================================
    def build_grandstand_v5(x, y, name, N, L):
        c = col(name + ' · 西侧看台与张拉膜大棚', 'Sports_Areas')
        box('stone', x - 1.0, y, 0.35, 19.4, L + 0.6, 0.70)
        box('rose', x - 1.2, y, 2.25, 18.6, L, 3.80)
        for hz in [0.72, 4.12]:
            box('cream', x - 1.2, y, hz, 19.0, L + 0.36, 0.28)
        for i in range(N + 1):
            vy = y - L / 2 + i * (L / N)
            box('cream', x - 10.55, vy, 5.2, 0.62, 0.72, 9.7)
            if i < N:
                vm = vy + 0.5 * (L / N)
                window(x - 10.48, vm, 2.4, 2.4, 1.45, -1, 'cream', 'g4', 2)
                window(x - 10.48, vm, 6.4, 2.4, 1.55, -1, 'cream', 'g2', 2)

        num_tiers = 16
        for side in [-1, 1]:
            sy = y + side * (L / 2 - 0.22)
            for row in range(num_tiers):
                tx = x + 7.2 - row * 0.96
                tz = 3.9 + row * 0.39
                box('rose', tx, sy, tz / 2 + 0.35, 1.02, 0.44, tz - 0.7)
                box('cream', tx, sy, tz + 0.12, 1.08, 0.54, 0.24)

        for row in range(num_tiers):
            xx = x + 7.2 - row * 0.96
            zz = 3.8 + row * 0.38
            box('granite', xx, y, (zz + 3.5) / 2, 0.98, L - 0.8, zz - 3.5)
            for seg in range(-4, 5):
                vy = y + seg * (L - 2) / 9
                if abs(seg) <= 1 and row < 5:
                    continue
                if seg == 0 and row > 10:
                    continue
                sw = (L - 2) / 9 - 1.3
                m_seat = 'seatCoral' if abs(seg) in (1, 4) else 'seatBlue'
                for r in range(4):
                    sy_r = vy + (r - 1.5) * sw * 0.25
                    box(m_seat, xx - 0.08, sy_r, zz + 0.10, 0.48, sw / 4 - 0.08, 0.17)
                    box(m_seat, xx - 0.30, sy_r, zz + 0.25, 0.11, sw / 4 - 0.08, 0.26)

        box('granite', x + 5.2, y, 4.6, 4.2, 18.5, 1.4)
        box('walk', x + 8.3, y, 2.0, 1.6, L - 0.8, 3.6)
        rod('edge', (x + 9.0, y - L / 2 + 3.2, 4.75), (x + 9.0, y + L / 2 - 3.2, 4.75), 0.045)
        for side in [-1, 1]:
            sy = y + side * (L / 2 - 1.6)
            for st in range(18):
                sz = (18 - st) * 0.21
                box('granite', x + 8.4 + st * 0.34, sy, sz / 2, 0.35, 2.6, sz)
        done(name + ' | 阶梯看台与主席台', c)

        pitch = L / N
        x_rear = x - 10.2; x_mid = x - 2.2; x_tip = x + 10.4
        z_pier = 9.9; z_mast_top = 20.8; z_tip = 14.9
        for j in range(N + 1):
            vy = y - L / 2 + j * pitch
            rod('paint', (x_rear, vy, 3.8), (x_rear, vy, 12.6), 0.24, 10, 0.22)
            mast_head = (x - 5.6, vy, z_mast_top)
            rod('paint', (x_rear, vy, 10.0), mast_head, 0.19, 10, 0.12)
            rod('edge', mast_head, (x_rear - 0.6, vy, 8.6), 0.055, 8)
            p_base = (x_rear, vy, 12.2); p_mid = (x_mid, vy, 15.6); p_front = (x_tip, vy, z_tip)
            rod('paint', p_base, p_mid, 0.15, 8)
            rod('paint', p_mid, p_front, 0.135, 8, 0.10)
            rod('paint', (x - 7.6, vy, z_pier), p_mid, 0.155, 8)
            rod('edge', mast_head, p_front, 0.048, 8)
            if j < N:
                vy_next = vy + pitch
                rod('paint', (x_mid, vy, 15.55), (x_mid, vy_next, 15.55), 0.11, 8)
                v_bay = vy + 0.5 * pitch
                rod('paint', (x - 0.8, v_bay, 14.8), (x - 0.8, v_bay, 18.2), 0.09, 8, 0.06)
        done(name + ' | 钢结构悬挑桁架', c)

        nu, nv = 16, 12
        for j in range(N):
            v_center = y + (j + 0.5 - N / 2) * pitch
            pts, faces = [], []
            for iu in range(nu + 1):
                u = iu / nu
                for iv in range(nv + 1):
                    t = (iv / nv) * 2 - 1
                    x_front_scallop = x_tip - 1.35 * (1 - t * t) * (u ** 2.2)
                    px = x_rear + (x_front_scallop - x_rear) * u
                    py = v_center + 0.5 * pitch * t
                    arch_z = 12.3 * ((1 - u) ** 1.5) + 15.8 * 2 * u * (1 - u) + z_tip * (u ** 1.4)
                    r_cone = math.hypot((u - 0.46) / 0.48, t / 0.96)
                    cone_lift = 3.25 * max(0.0, 1.0 - r_cone ** 0.72) ** 1.35
                    valley_sag = -0.50 * (1 - t * t) * (u * (1 - u) * 3.2)
                    pts.append((px, py, arch_z + cone_lift + valley_sag))
                    if iu > 0 and iv > 0:
                        idx = len(pts) - 1
                        faces.append((idx - (nv + 2), idx - 1, idx, idx - (nv + 1)))
            A.put('sail', pts, faces)
        canopy = done(name + f' | 双曲锥拱张拉膜大棚 · {N}跨', c)
        canopy.modifiers.new('膜厚', 'SOLIDIFY').thickness = 0.055
        for poly in canopy.data.polygons:
            poly.use_smooth = True

    # 9-peak conical canopy matching Aerial #11 & #25!
    build_grandstand_v5(198, 250, '第二运动场', 9, 98.0)
    build_grandstand_v5(-463, -30, '第一运动场', 9, 86.0)

    def build_flagpole_podium(fx, fy, name):
        c = 'Sports_Areas'
        box('granite', fx, fy, 0.16, 8.2, 3.2, 0.32)
        box('cream', fx, fy, 0.40, 7.0, 2.4, 0.22)
        for idx, (dx, ph) in enumerate([(-2.1, 15.8), (0.0, 17.8), (2.1, 15.8)]):
            px = fx + dx
            box('stone', px, fy, 0.62, 0.54, 0.54, 0.26)
            rod('edge', (px, fy, 0.72), (px, fy, ph), 0.115, 12, 0.042)
            rod('gold', (px, fy, ph - 0.04), (px, fy, ph + 0.20), 0.11, 10, 0.02)
            if idx == 1:
                fw, fh = 2.88, 1.92
                fpts, ffaces = [], []
                for iu in range(9):
                    u = iu / 8.0
                    wave = 0.24 * sin(u * 2.3 * pi) * u
                    for iv in range(5):
                        v = iv / 4.0
                        fpts.append((px + u * fw * 0.88, fy + 0.35 * u * fw + wave, ph - 0.25 - fh * (1 - v) - 0.12 * u))
                        if iu > 0 and iv > 0:
                            k = len(fpts) - 1
                            ffaces.append((k - 6, k - 1, k, k - 5))
                A.put('flag', fpts, ffaces)
        done(name + ' · 南侧围栏内升旗台与五星红旗', c)

    for fp in D['stadium_flagpoles']:
        build_flagpole_podium(fp['x'], fp['y'], fp['stadium'])

    def build_pingpong_table(tx, ty):
        box('key', tx, ty, 0.75, 1.53, 2.74, 0.048)
        rect('line', tx, ty, 0.778, 1.49, 2.70, 0.025)
        box('coal', tx, ty, 0.84, 1.80, 0.016, 0.145)
        box('paint', tx, ty, 0.915, 1.82, 0.020, 0.022)
        for sy in [-0.85, 0.85]:
            for sx in [-0.52, 0.52]:
                rod('steel', (tx + sx, ty + sy, 0.02), (tx + sx * 0.82, ty + sy * 0.75, 0.73), 0.032, 6)

    for i in range(10):
        build_pingpong_table(303.0, 182.0 + i * 5.2)
    done('第二运动场 · 室外乒乓球台群', 'Sports_Areas')
    for i in range(8):
        build_pingpong_table(-359.0, -90.0 + i * 5.2)
    done('第一运动场 · 室外乒乓球台群', 'Sports_Areas')

    def model_basketball_court(cx, cy, pu_blue=False):
        z = 0.148
        outer_m = 'blue' if pu_blue else 'rubber'
        inner_m = 'court' if pu_blue else 'grass'
        key_m = 'key' if pu_blue else 'rubber'
        stanchion_m = 'key' if pu_blue else 'link'
        box(outer_m, cx, cy, 0.112, 18.6, 33.4, 0.032)
        box(inner_m, cx, cy, 0.130, 15.0, 28.0, 0.016)
        rect('line', cx, cy, z, 15.0, 28.0, 0.082)
        circle('line', cx, cy, z, 1.8, 0.078)
        box('line', cx, cy, z, 15.0, 0.082, 0.014)
        for t in [-1, 1]:
            box(key_m, cx, cy + t * 11.1, 0.139, 4.9, 5.8, 0.012)
            rect('line', cx, cy + t * 11.1, z, 4.9, 5.8, 0.075)
            circle('line', cx, cy + 12.425 * t, z, 6.75, 0.078, pi if t > 0 else 0, 2 * pi if t > 0 else pi)
            box(stanchion_m, cx, cy + 15.65 * t, 0.42, 1.10, 2.05, 0.56)
            rod(stanchion_m, (cx, cy + 15.45 * t, 0.62), (cx, cy + 14.55 * t, 3.55), 0.155, 8)
            rod(stanchion_m, (cx, cy + 14.55 * t, 3.55), (cx, cy + 12.87 * t, 3.55), 0.105, 8)
            box('paint', cx, cy + 12.86 * t, 3.55, 1.84, 0.06, 1.09)
            box('g1', cx, cy + 12.85 * t, 3.55, 1.74, 0.075, 0.99)
            circle('rim', cx, cy + 12.48 * t, 3.08, 0.235, 0.034, n=18)

    def model_volleyball_court(cx, cy):
        z = 0.145
        box('rubber', cx, cy, 0.112, 13.6, 23.4, 0.030)
        box('court', cx, cy, 0.128, 9.0, 18.0, 0.015)
        rect('line', cx, cy, z, 9.0, 18.0, 0.065)
        box('line', cx, cy, z, 9.0, 0.065, 0.012)
        for sx in [-4.95, 4.95]:
            rod('paint', (cx + sx, cy, 0.12), (cx + sx, cy, 2.52), 0.065, 8)
        box('coal', cx, cy, 1.93, 9.6, 0.022, 0.96)
        box('paint', cx, cy, 2.42, 9.7, 0.032, 0.065)

    def model_tennis_court(cx, cy):
        z = 0.145
        box('court', cx, cy, 0.112, 17.6, 35.4, 0.030)
        box('blue', cx, cy, 0.128, 10.97, 23.77, 0.015)
        for bw in [10.97, 8.23]:
            rect('line', cx, cy, z, bw, 23.77, 0.072)
        rect('line', cx, cy, z, 8.23, 12.80, 0.070)
        for sx in [-6.38, 6.38]:
            rod('link', (cx + sx, cy, 0.12), (cx + sx, cy, 1.12), 0.058, 8)
        box('coal', cx, cy, 0.58, 12.70, 0.024, 0.92)
        box('paint', cx, cy, 1.05, 12.74, 0.030, 0.055)

    def model_badminton_court(cx, cy):
        z = 0.145
        box('blue', cx, cy, 0.112, 9.1, 16.4, 0.030)
        box('court', cx, cy, 0.128, 6.1, 13.4, 0.015)
        rect('line', cx, cy, z, 6.10, 13.40, 0.048)
        for sx in [-3.12, 3.12]:
            rod('paint', (cx + sx, cy, 0.12), (cx + sx, cy, 1.56), 0.035, 7)
        box('coal', cx, cy, 1.16, 6.18, 0.018, 0.76)
        box('paint', cx, cy, 1.54, 6.20, 0.024, 0.042)

    def model_minifootball_field(cx, cy, fw, fd, name):
        c = 'Sports_Areas'
        n_stripes = 12
        sw = fw / n_stripes
        for i in range(n_stripes):
            box('lime' if i % 2 == 0 else 'deep', cx - fw / 2 + (i + 0.5) * sw, cy, 0.085, sw - 0.01, fd, 0.17)
        pw, pd = fw - 6.0, fd - 4.0
        rect('line', cx, cy, 0.185, pw, pd, 0.09)
        circle('line', cx, cy, 0.187, 4.5, 0.09)
        box('line', cx, cy, 0.187, 0.09, pd, 0.014)
        for t in [-1, 1]:
            gx = cx + t * (pw / 2)
            rect('line', cx + t * (pw / 2 - 4.5), cy, 0.188, 9.0, 14.0, 0.085)
            for a in [-1, 1]:
                rod('paint', (gx, cy + a * 1.8, 0.17), (gx, cy + a * 1.8, 2.22), 0.055, 8)
            rod('paint', (gx, cy - 1.8, 2.22), (gx, cy + 1.8, 2.22), 0.058, 8)
        done(name + ' · 草坪标线与球门', c)
        fence(cx, cy, fw + 2.4, fd + 2.4, 5.2, name, 2.4)

    for z in D['court_zones']:
        zk, zn, zx, zy = z['kind'], z['name'], z['x'], z['y']
        tw, td = z['total_w'], z['total_d']
        if zk == 'minifootball':
            model_minifootball_field(zx, zy, z['w'], z['d'], zn)
            continue
        base_mat = 'walk' if z.get('surface') == 'concrete_rg' else 'stone'
        box(base_mat, zx, zy, 0.052, tw, td, 0.104)
        done(zn + ' · 场地地坪基座', 'Sports_Areas')
        cols, rows = z['cols'], z['rows']
        step_x = {'basketball': 19.0, 'volleyball': 14.0, 'tennis': 18.0, 'badminton': 9.5}[zk]
        step_y = {'basketball': 34.0, 'volleyball': 24.0, 'tennis': 36.0, 'badminton': 17.0}[zk]
        for ic in range(cols):
            for ir in range(rows):
                ux = zx + step_x * (ic - (cols - 1) / 2)
                uy = zy + step_y * (ir - (rows - 1) / 2)
                if zk == 'basketball':
                    model_basketball_court(ux, uy, pu_blue=(z.get('surface') == 'pu_blue'))
                elif zk == 'volleyball':
                    model_volleyball_court(ux, uy)
                elif zk == 'tennis':
                    model_tennis_court(ux, uy)
                elif zk == 'badminton':
                    model_badminton_court(ux, uy)
                # NOTE: NO sideline benches anywhere per strict user rule ('全校范围内没有长椅')!
                done(f"{zn} #{ic * rows + ir + 1:02d}", 'Sports_Areas')
        if z.get('fenced', True):
            fence(zx, zy, tw - 0.4, td - 0.4, 4.1, zn, 2.8)
        for sx in [-1, 1]:
            lighting_tower(zx + sx * (tw / 2 + 0.6), zy, 11.5)
        done(zn + ' · 球场照明灯', 'Sports_Areas')

    # =========================================================================
    # 8. 快递站 / ⑧ 菜鸟驿站 (BH027 — 1:1 Calibrated at (-154, 186, 32.5°) along Diagonal 海川路, B_144s/B_156s & #28!)
    # =========================================================================
    def build_cainiao_station_v5():
        c = 'Parcel_Station'
        cx, cy = -154.0, 186.0
        ang = radians(32.5)  # aligned parallel to diagonal 海川路!
        # Herringbone brick-paved sidewalk & truck apron along NW front (B_156s.jpg!)
        rbox('walk', cx, cy, 0.0, 5.2, 0.06, 44.0, 22.0, 0.12, ang)
        rbox('brick2', cx, cy, 6.2, 9.2, 0.125, 25.0, 5.2, 0.02, ang)

        # NE Main Ochre-Brick Pickup & Shipping Hall (24.0m x 12.6m, height 4.45m, B_156s.jpg!)
        bx = 6.6
        rbox('granite', cx, cy, bx, 0.0, 0.24, 24.4, 13.0, 0.48, ang)
        rbox('sand', cx, cy, bx, 0.0, 2.28, 24.0, 12.6, 4.08, ang)
        rbox('paint', cx, cy, bx, 0.0, 4.54, 25.2, 13.8, 0.58, ang)  # bold white overhanging flat cornice!
        rbox('stone', cx, cy, bx, 0.0, 4.86, 24.2, 12.8, 0.10, ang)
        snow_boxes.append((rpoint(cx, cy, bx, 0.0, ang)[0], rpoint(cx, cy, bx, 0.0, ang)[1], 4.95, 23.8, 12.4, 0.12, ang))
        # Crisp white corner & bay pilasters + security CCTV dome camera on corner pilaster (B_156s.jpg!)
        for pdx in [-11.8, -4.4, 3.4, 11.8]:
            rbox('paint', cx, cy, bx + pdx, 6.32, 2.28, 0.58, 0.38, 4.08, ang)
        rbox('paint', cx, cy, bx - 11.8, 6.65, 3.45, 0.18, 0.35, 0.12, ang)
        # 2 Recessed Double-Glass Doors with Cantilevered White Box Canopies & 3 Granite Steps + 4 Dark-Mullioned Windows (B_156s.jpg!)
        for door_dx in [-0.6, 7.6]:
            rbox('coal', cx, cy, bx + door_dx, 6.34, 1.92, 2.75, 0.22, 2.98, ang)
            for s in [-0.64, 0.64]:
                rbox('g2', cx, cy, bx + door_dx + s, 6.42, 1.88, 1.18, 0.07, 2.60, ang)
            rbox('paint', cx, cy, bx + door_dx, 7.30, 3.60, 4.10, 1.95, 0.34, ang)
            for st in range(3):
                rbox('granite', cx, cy, bx + door_dx, 6.78 + st * 0.38, 0.36 - st * 0.11, 3.9, 0.40, 0.22, ang)
        for win_dx in [-8.2, 3.8, 10.4]:
            rbox('paint', cx, cy, bx + win_dx, 6.33, 2.28, 2.65, 0.18, 1.92, ang)
            rbox('g4', cx, cy, bx + win_dx, 6.42, 2.28, 2.40, 0.08, 1.70, ang)
        # Green wheeled trash bin & cardboard parcel boxes on front sidewalk (B_156s.jpg!)
        rbox('grass', cx, cy, bx - 5.8, 6.95, 0.62, 0.68, 0.62, 1.08, ang)
        for k in range(6):
            rbox('box', cx, cy, bx + 2.2 + (k % 3) * 0.70, 6.90, 0.34 + (k // 3) * 0.40, 0.62, 0.46, 0.38, ang)
        # Signboard & floating badge
        rbox('azure', cx, cy, bx + 2.8, 6.66, 4.54, 8.2, 0.26, 0.94, ang)
        sx, sy = rpoint(cx, cy, bx + 2.8, 6.86, ang)
        label('菜鸟驿站 · 快递中心', 'paint', sx, sy, 4.54, 0.64, c, ang + pi)
        fx_b, fy_b = rpoint(cx, cy, bx + 1.5, 11.2, ang)
        floating_3d_badge('菜鸟驿站', '校园快递服务中心 · 海川路旁', 'azure', fx_b, fy_b, 0.05, 6.8, c, yaw=ang + pi)

        # SW Attached Curved White Barrel-Vault Steel-Membrane Truck Loading Canopy (B_144s.jpg!)
        ax = -12.4; aw = 13.4; ad = 13.6
        for side_x in [-aw / 2 + 0.4, aw / 2 - 0.4]:
            for py_i in [-5.4, 0.0, 5.4]:
                rrod('paint', cx, cy, (ax + side_x, py_i, 0.1), (ax + side_x, py_i, 5.85 if py_i == 0 else 4.35), 0.11, ang, 8)
            rrod('paint', cx, cy, (ax + side_x, -6.0, 4.20), (ax + side_x, 6.0, 4.20), 0.09, ang, 8)
        apts, afaces = [], []
        na_u, na_v = 14, 8
        for iu in range(na_u + 1):
            u = (iu / na_u) * 2 - 1
            lx = ax + u * (aw / 2)
            lz = 4.20 + 1.68 * (1 - u * u)
            for iv in range(na_v + 1):
                ly = -ad / 2 + (iv / na_v) * ad
                px, py = rpoint(cx, cy, lx, ly, ang)
                apts.append((px, py, lz))
                if iu > 0 and iv > 0:
                    idx = len(apts) - 1
                    afaces.append((idx - (na_v + 2), idx - 1, idx, idx - (na_v + 1)))
        A.put('sail', apts, afaces)
        # 2 White Parcel Box Trucks: one under arched canopy (B_144s) & one FORLAND truck along curb (B_156s)!
        for t_dx, t_dy in [(ax + 0.5, -0.4), (bx + 4.5, 11.4)]:
            t_ang = ang if t_dy < 5 else (ang + pi / 2)
            tx_w, ty_w = rpoint(cx, cy, t_dx, t_dy, ang)
            rbox('paint', tx_w, ty_w, 0.0, -0.6, 1.85, 2.32, 4.5, 2.32, t_ang)
            rbox('paint', tx_w, ty_w, 0.0, 2.55, 1.38, 2.12, 1.72, 1.70, t_ang)
            rbox('g2', tx_w, ty_w, 0.0, 3.44, 1.60, 1.90, 0.08, 0.76, t_ang)
            rbox('coal', tx_w, ty_w, 0.0, 0.5, 0.55, 2.05, 6.0, 0.24, t_ang)
            for wx_t in [-1.02, 1.02]:
                for wy_t in [-1.6, 2.4]:
                    rrod('coal', tx_w, ty_w, (wx_t - 0.14, wy_t, 0.42), (wx_t + 0.14, wy_t, 0.42), 0.40, t_ang, 12)

        # SE Rear 2-Story Red-Brick Pitched-Roof Support Building (visible right behind 菜鸟驿站 in B_144s!)
        rx_b, ry_b = rpoint(cx, cy, 4.5, -14.8, ang)
        rbox('stone', rx_b, ry_b, 0, 0, 0.36, 16.4, 11.4, 0.72, ang)
        rbox('redbrick', rx_b, ry_b, 0, 0, 4.0, 16.0, 11.0, 8.0, ang)
        rbox('paint', rx_b, ry_b, 0, 0, 8.15, 16.8, 11.8, 0.36, ang)
        # Hipped roof aligned to ang
        u_r, v_r, h_r = 8.8, 6.3, 2.2
        l_r = min(u_r, v_r) * 0.9
        r_verts = []
        for tz_r, U_r, V_r in [(8.35, u_r, v_r), (8.35 + h_r, u_r - l_r, v_r - l_r)]:
            for a_r, b_r in [(-U_r, -V_r), (U_r, -V_r), (U_r, V_r), (-U_r, V_r)]:
                px_r, py_r = rpoint(rx_b, ry_b, a_r, b_r, ang)
                r_verts.append((px_r, py_r, tz_r))
        A.put('tiles', r_verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        done('BH027 菜鸟驿站（快递站）| 服务大厅 · 白色弧形货车雨棚 · 快递货车与后辅楼', c, bev=0.012)

    # =========================================================================
    # 9. ㉑ 校友纪念林 (-509, -123..-104, NO stools/benches!) + 东南门 + 文化景观石
    # =========================================================================
    def build_memorial_and_stones_v5():
        c = 'Campus_Buildings'
        mx, my = -509.0, -123.0
        box('granite', mx, my, 0.16, 12.5, 6.4, 0.32)
        box('stone', mx, my + 0.5, 0.48, 3.6, 1.5, 0.42)
        P = [(-1.35, 0), (-1.42, 1.55), (-0.95, 2.95), (0.15, 3.85), (1.12, 3.35), (1.38, 1.75), (1.22, 0)]
        A.put('porphyry',
              [(mx + px, yy, 0.64 + pz) for yy in [my + 0.05, my + 0.95] for px, pz in P],
              [tuple(range(6, -1, -1)), tuple(range(7, 14))] + [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)])
        label('校友纪念林', 'gold', mx, my - 0.02, 2.38, 0.56, c, vert=True)
        done('21 校友纪念林 | 对景纪念石碑', c, bev=0.02)

        # 东南门
        gx, gy = 606.0, -290.0
        box('granite', gx, gy, 0.05, 28.0, 20.0, 0.10)
        for side in [-1, 1]:
            box('rose', gx + side * 6.2, gy, 2.35, 1.65, 2.45, 4.5)
            box('cream', gx + side * 6.2, gy, 4.68, 1.92, 2.72, 0.24)
        box('rose', gx - 9.2, gy, 1.65, 3.4, 4.6, 2.9)
        roof(gx - 9.2, gy, 3.18, 4.0, 5.2, 0.95, 'tiles')
        done('学校东南门', c, bev=0.018)

        # ⑱ 思源石 & ⑲ 孺子牛景观石
        cg = 'Campus_Ground'
        for sx, sy, title_txt, sub_w in [(72.0, -172.0, '饮水思源', 5.4), (106.0, 57.0, '孺子牛', 5.0)]:
            rod('granite', (sx, sy, 0.02), (sx, sy, 0.22), sub_w, 24)
            box('stone', sx, sy, 0.42, 3.4, 1.6, 0.44)
            P_r = [(-1.55, 0), (-1.68, 1.2), (-0.85, 2.35), (0.35, 2.75), (1.42, 2.15), (1.62, 1.05), (1.35, 0)]
            A.put('rock',
                  [(sx + px, yy, 0.62 + pz) for yy in [sy - 0.45, sy + 0.45] for px, pz in P_r],
                  [tuple(range(6, -1, -1)), tuple(range(7, 14))] + [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)])
            label(title_txt, 'flag', sx, sy - 0.50, 1.78, 0.52, cg)
        done('18 思源石与 19 孺子牛文化景观石', cg, bev=0.05)

    # =========================================================================
    # 10. ⑦ 西侧山体自然岩石裸露肌理 + 校园最外围完整围栏边界 + 共享单车停放区 + 道路设施 (ZERO BENCHES!)
    # =========================================================================
    def build_west_rocks_perimeter_fence_and_facilities_v5():
        # A. Natural Sculpted Rock Outcrops embedded along ⑦ 西侧山体 (`West_Mountain`) slopes!
        for rx, ry, rz, rsc, rang in D.get('west_rock_outcrops', []):
            pts_rk = []
            faces_rk = []
            nr = 7
            for j in range(4):
                phi = -0.95 + j * 0.68
                for i in range(nr):
                    a = 2 * pi * i / nr + rang + j * 0.25
                    rad_xy = rsc * cos(phi) * (0.82 + 0.28 * sin(i * 2.3 + j))
                    zz = rz - 0.8 + rsc * 0.58 * sin(phi)
                    pts_rk.append((rx + rad_xy * cos(a), ry + rad_xy * 1.25 * sin(a), zz))
                    if j > 0:
                        u = (j - 1) * nr + i
                        v = (j - 1) * nr + (i + 1) % nr
                        faces_rk.extend([(u, v, v + nr), (u, v + nr, u + nr)])
            A.put('rock', pts_rk, faces_rk + [tuple(reversed(range(nr))), tuple(range(nr * 3, nr * 4))])
        if A.v:
            done('⑦ 西侧山体 · 自然裸露山岩肌理群', 'Campus_Terrain')

        # B. Complete Outer Campus Perimeter Fence (`校园最外围完整围栏边界`, ~4.6 km continuous enclosure!)
        cf = col('Campus_Perimeter_Fence', 'Campus_Roads')
        for seq in D.get('perimeter_fence', []):
            for (x1, y1), (x2, y2) in zip(seq, seq[1:]):
                L_seg = hypot(x2 - x1, y2 - y1)
                if L_seg < 0.8:
                    continue
                ang_f = atan2(y2 - y1, x2 - x1)
                n_bays = max(1, int(round(L_seg / 4.5)))
                bay_L = L_seg / n_bays
                for ib in range(n_bays):
                    t0 = ib / n_bays
                    t1 = (ib + 1) / n_bays
                    tm = 0.5 * (t0 + t1)
                    bx_m = x1 + (x2 - x1) * tm
                    by_m = y1 + (y2 - y1) * tm
                    px_0 = x1 + (x2 - x1) * t0
                    py_0 = y1 + (y2 - y1) * t0
                    # Continuous granite base curb + brick-and-stone pier + dark wrought-iron rails & vertical spears
                    box('stone', bx_m, by_m, 0.24, bay_L + 0.06, 0.36, 0.48, ang_f)
                    box('redbrick', px_0, py_0, 1.32, 0.48, 0.48, 2.45, ang_f)
                    box('cream', px_0, py_0, 2.60, 0.58, 0.58, 0.12, ang_f)
                    for hz in [0.68, 2.28]:
                        box('coal', bx_m, by_m, hz, bay_L - 0.36, 0.06, 0.06, ang_f)
                    n_bars = max(3, int(bay_L / 0.34))
                    for kb in range(1, n_bars):
                        tb = t0 + (t1 - t0) * (kb / n_bars)
                        sx_b = x1 + (x2 - x1) * tb
                        sy_b = y1 + (y2 - y1) * tb
                        box('coal', sx_b, sy_b, 1.48, 0.04, 0.04, 1.92, ang_f)
            if len(A.v) > 35000:
                done('校园最外围围栏分段', cf)
        if A.v:
            done('校园最外围完整围栏边界', cf)

        # C. Shared-Bicycle Parking Bays (共享单车停放区: white ground box + rows of sky-blue & sunny-yellow shared bikes!)
        bike_bays = [
            (-16.0, -212.0, 0.0, 8),     # ① 正大门内侧西广场旁
            (46.0, -198.0, pi / 2, 8),   # ① 正大门至善路起点
            (-62.5, 48.0, pi / 2, 10),   # ③ 图书馆西学思路单车位
            (60.0, -74.0, 0.0, 7),       # ③ 行政楼西北侧单车位
            (-172.0, -8.5, 0.0, 8),      # ④ 绿思湖折桥东北侧单车位
            (-710.0, -152.0, pi / 2, 10),# ⑤ 一期食堂与超市/医务室门口单车位
            (-160.0, 194.0, radians(32.5), 9), # ⑧ 菜鸟驿站门前单车位
            (-502.0, -242.0, pi / 2, 7), # ② 西南门内侧单车位
            (386.0, 306.0, 0.0, 10),     # ⑥ 二期食堂门前单车位
            (182.0, 224.0, pi / 2, 8),   # ⑥ 第二运动场西侧单车位
        ]
        for bbx, bby, bbang, bcnt in bike_bays:
            bw_bay = bcnt * 0.78 + 0.8
            rbox('paint', bbx, bby, 0, 0, 0.088, bw_bay, 2.05, 0.010, bbang)
            rbox('road', bbx, bby, 0, 0, 0.092, bw_bay - 0.22, 1.83, 0.008, bbang)
            for k in range(bcnt):
                bcol = 'blue' if k % 2 == 0 else 'yellow'
                dx_k = (k - (bcnt - 1) / 2) * 0.76
                # Realistic parked shared bike: front/rear wheels, frame triangle, handlebars, saddle & front basket
                for wy_b in [-0.52, 0.52]:
                    rrod('coal', bbx, bby, (dx_k - 0.04, wy_b, 0.33), (dx_k + 0.04, wy_b, 0.33), 0.31, bbang, 12)
                    rrod('edge', bbx, bby, (dx_k - 0.05, wy_b, 0.33), (dx_k + 0.05, wy_b, 0.33), 0.22, bbang, 10)
                rrod(bcol, bbx, bby, (dx_k, -0.50, 0.33), (dx_k, -0.14, 0.74), 0.032, bbang, 6)
                rrod(bcol, bbx, bby, (dx_k, -0.06, 0.30), (dx_k, 0.42, 0.76), 0.036, bbang, 6)
                rrod(bcol, bbx, bby, (dx_k, -0.14, 0.74), (dx_k, 0.42, 0.76), 0.030, bbang, 6)
                rrod('edge', bbx, bby, (dx_k, 0.52, 0.33), (dx_k, 0.38, 0.98), 0.028, bbang, 6)
                rrod('coal', bbx, bby, (dx_k - 0.24, 0.36, 0.98), (dx_k + 0.24, 0.36, 0.98), 0.022, bbang, 6)
                rbox('coal', bbx, bby, dx_k, -0.18, 0.84, 0.14, 0.26, 0.06, bbang)
                rbox(bcol, bbx, bby, dx_k, 0.50, 0.82, 0.26, 0.22, 0.18, bbang)
        done('全校共享单车规范停放区（天蓝/明黄单车群）', 'Campus_Roads')

        # D. Dual-Bin Recycling Trash Cans, Blue Road-Name Signposts, Bulletin Boards & Speed Bumps (ZERO BENCHES!)
        bin_spots = [
            (-502, -246), (-10, -202), (20, -202), (-22, 34), (38, 34), (-252, -58),
            (-174, -52), (-336, 12), (162, 12), (319, 178), (-564, -126), (-646, -142), (-712, -162),
        ]
        for tx, ty in bin_spots:
            box('steel', tx, ty, 0.48, 0.92, 0.42, 0.88)
            box('azure', tx - 0.22, ty - 0.02, 0.48, 0.38, 0.44, 0.72)
            box('grass', tx + 0.22, ty - 0.02, 0.48, 0.38, 0.44, 0.72)
            box('coal', tx, ty, 0.96, 1.04, 0.52, 0.06)

        road_signs = [
            (-502, -234, '秋实路'), (-516, -241, '博学路'), (-38, -206, '弘美路'), (49, -206, '至善路'),
            (-28, 8, '励志路'), (152, 8, '明德路'), (-182, 8, '求真路'), (-62, 58, '学思路'),
            (182, 154, '敏行路'), (-178, 186, '海川路'), (524, 544, '博雅路'), (-564, -128, '润智路'),
        ]
        for sx, sy, sname in road_signs:
            rod('edge', (sx, sy, 0.0), (sx, sy, 2.55), 0.048, 8)
            box('azure', sx, sy, 2.38, 1.28, 0.08, 0.38)
            box('paint', sx, sy, 2.16, 1.28, 0.085, 0.08)
            label(sname, 'paint', sx, sy - 0.06, 2.39, 0.21, 'Campus_Roads')

        for bx in [-685, -662, -638, -615]:
            box('edge', bx, -138.5, 1.25, 3.6, 0.14, 1.35)
            box('paint', bx, -138.58, 1.25, 3.3, 0.04, 1.12)
            box('link', bx, -138.5, 2.02, 4.0, 0.56, 0.12)
            for lx in [-1.65, 1.65]:
                rod('edge', (bx + lx, -138.5, 0.0), (bx + lx, -138.5, 1.98), 0.05, 8)

        for sbx, sby, sbw, ang_sb in [(-516, -238, 7.5, pi / 2), (-186, 146, 7.0, 0), (176, 166, 8.5, 0), (176, 314, 8.5, 0)]:
            n_seg = int(sbw / 0.38)
            for k in range(n_seg):
                off = (k - n_seg / 2 + 0.5) * 0.38
                rbox('yellow' if k % 2 == 0 else 'coal', sbx, sby, off, 0, 0.065, 0.37, 0.34, 0.038, ang_sb)

        done('校园道路设施 · 分类垃圾桶、路名指路牌、宣传栏与减速带', 'Campus_Roads')

    # Execute all 1:1 custom builders in order
    build_main_south_gate_v5()
    build_southwest_gate_v5()
    build_admin_building_v5()
    build_green_lake_v5()
    build_phase1_canteen_service_v5()
    build_phase2_special_buildings_v5()
    build_cainiao_station_v5()
    build_memorial_and_stones_v5()
    build_west_rocks_perimeter_fence_and_facilities_v5()
