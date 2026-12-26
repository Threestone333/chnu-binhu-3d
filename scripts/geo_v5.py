"""
geo_v5.py - 1:1 Ground-Truth Geographic, Topographic, Road, Perimeter Fence & Botanical Engine (v5)
Huaibei Normal University, Binhu Campus (淮北师范大学滨湖校区)

v5 Mandatory 1:1 Calibrations from Local 28 Douyin Aerial Photos + Official Campus Map:
1. Green Lake (绿思湖): Preserves calibrated shoreline (-276..-175, -63..-10), ZERO west-side fake lakes
   anywhere on campus (asserts zero water with X < -300).
2. West Mountain (西侧山体 `West_Mountain`): Fills the previously flat due-West flank (X=-1280..-795, Y=-325..+240)
   with natural multi-ridge mountain terrain (+58m..+96m), rock outcrops, and mountain forest merging seamlessly
   into `Dormitory_Phase1_Mountain` behind Phase-1 Dorms.
3. Administration Building (BH006 行政楼): Calibrated to West-facing 5-story red-brick & white-pilaster
   hipped-roof courtyard compound east of 至善路 (X=79..146, Y=-136..-74) with formal West granite forecourt.
4. Phase-1 Canteen Service Complex (BH021 岸香餐厅 + BH022 综合楼 + 水房): Calibrated footprints & anchor
   points for 一期食堂、澡堂、医务室、超市.
5. Phase-2 Cluster (BH026 红顶幼儿园 + 彩色活动场, BH023 二期食堂合院, BH063 工科楼北辅楼, BH016-19 & BH059-62 高层公寓).
6. Complete 1:1 connected road network + complete continuous outer campus perimeter fence path (`perimeter_fence`).
"""
from pathlib import Path
import os, json, math, struct, random, xml.etree.ElementTree as ET
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate as shp_rotate
from shapely import constrained_delaunay_triangles as triang, union_all as union, prepare

ROOT = Path(__file__).resolve().parent
RESULT_DIR = ROOT.parent.parent
os.chdir(ROOT)
random.seed(42)

B, R, G, W, POI = json.load(open("data.json", encoding="utf8"))

def XY(x, y):
    return (round((x - 820) * 2, 2), round((500 - y) * 2, 2))

def rect(x, y, w, h, ang_deg=0):
    g = box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    return shp_rotate(g, ang_deg, origin=(x, y)) if ang_deg else g

def pol(a):
    return [XY(x, y) for x, y in zip(a[::2], a[1::2])]

def coords(p):
    if p.is_empty:
        return []
    return [list(t.exterior.coords)[:-1] for t in triang(p).geoms if t.area > .001]

def linepaths(g):
    if g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [list(g.coords)]
    if not hasattr(g, "geoms"):
        return []
    return sum([linepaths(t) for t in g.geoms], [])

LON0, LAT0 = 116.87319745777256, 33.912035906493365
def local(lon, lat):
    dx = (lon - LON0) * 92445
    dy = (lat - LAT0) * 110882
    return (round(8 + dx + .00124 * dy, 2), round(100 + dy - .00124 * dx, 2))

def ll(x, y):
    return [
        round(LON0 + ((x - 8) - .00124 * (y - 100)) / 92445, 7),
        round(LAT0 + ((y - 100) + .00124 * (x - 8)) / 110882, 7),
    ]

e = ET.parse("osm")
D_osm = {a.get("id"): local(float(a.get("lon")), float(a.get("lat"))) for a in e.findall("node")}
osm = {int(w.get("id")): [D_osm[n.get("ref")] for n in w.findall("nd")] for w in e.findall("way")}
bound = osm[957623083]

camp = Polygon(bound).union(Polygon([
    (-808, -245), (-805, 30), (-693, 55), (-616, 100), (-398, 185), (-260, 245),
    (-250, 342), (-193, 355), (-150, 398), (-25, 541), (19, 609), (530, 593),
    (772, 589), (758, 454), (735, 350), (664, 303), (631, 161), (659, 80),
    (641, -66), (683, -195), (715, -300), (141, -277), (120, 115), (-250, 132),
    (-460, 20), (-719, 14)
]).buffer(0)).buffer(0)

# Phase-2 East High-Rise Dormitories + Phase-2 Utility/Lab Annex (verified in Aerial #13, #19, #22, #27)
existing_ids = {b["id"] for b in B}
extra_buildings = [
    ("BH059", "二期学生公寓14", "tower", [(604, 498, 68, 22)], 12, 40.4, "北门东侧高层学生公寓北西栋"),
    ("BH060", "二期学生公寓15", "tower", [(684, 498, 68, 22)], 12, 40.4, "北门东侧高层学生公寓北东栋"),
    ("BH061", "二期学生公寓16", "tower", [(604, 408, 68, 22)], 12, 40.4, "北门东侧高层学生公寓南西栋"),
    ("BH062", "二期学生公寓17", "tower", [(684, 408, 68, 22)], 12, 40.4, "北门东侧高层学生公寓南东栋"),
    ("BH063", "工科实训辅楼",   "service", [(474, 122, 22, 14)], 2, 9.2, "工科楼东北侧二层灰白坡顶配套实训辅楼（航拍#08/#22核实）"),
    ("BH064", "一期开水房",     "service", [(-703, -204, 12, 16)], 1, 4.8, "一期澡堂东侧紧邻单层刷卡水房（实景视频A_174s核实）"),
    ("BH065", "后山东北配套楼", "service", [(64, 190, 22, 13)], 2, 8.6, "图书馆东北侧、幼儿园南侧二层红顶配套楼（航拍#28核实）"),
    ("BH066", "一期宿舍小水房", "service", [(-552.5, -31.0, 9.5, 13.0)], 1, 4.6, "1-6栋学生公寓对面、润智路东侧单层白墙灰坡顶小水房（最新实景航拍Photo13核实）"),
]
for bid, bname, bkind, bboxes, bfl, bh_m, bloc in extra_buildings:
    if bid not in existing_ids:
        cx, cy, bw, bd = bboxes[0]
        B.append({
            "id": bid, "name": bname, "aliases": [bname], "use": "校园建筑",
            "zone": "滨湖校区", "lonlat": ll(cx, cy), "eastNorth": [cx, cy],
            "xy": [820 + cx / 2, 500 - cy / 2],
            "pieces": [[820 + cx / 2, 500 - cy / 2, bw / 2, bd / 2]],
            "kind": bkind, "floors": bfl, "heightM": bh_m,
            "sources": ["本地航拍照片与学校官方平面图"], "grade": "A 实景航拍核实",
            "定位": bloc, "_direct_boxes": bboxes,
        })

houses = []
blocks = []
for b in B:
    if "_direct_boxes" in b:
        p = list(b.pop("_direct_boxes"))
    else:
        p = []
        for i, (x, y, w, d) in enumerate(b["pieces"]):
            X, Y = XY(x, y)
            w *= 2; d *= 2
            if b["id"] == "BH004" and i == 8:
                d = 16
            if b["id"] == "BH023" and i == 1:
                d = 38
            p.append((X, Y, w, d))

    if b["id"] == "BH001":  # ⑤ 图书馆
        p = [(8, 69, 70, 26), (-41, 86.6, 19.5, 58.8), (57, 86.6, 19.5, 58.8),
             (-29, 70.5, 4.5, 23), (45, 70.5, 4.5, 23), (8, 99, 78, 34), (8, 129, 76, 26)]
        b["official_name"] = "淮北师范大学图书馆"
    elif b["id"] == "BH002":
        b["official_name"] = "特教楼（文汇楼）"; b["name"] = "特教楼"
    elif b["id"] == "BH003":
        b["official_name"] = "文源楼"
    elif b["id"] == "BH004":
        p = [(-119, -93, 78, 18), (-119, -139, 78, 18), (-157, -202, 82, 18),
             (-150, -116, 10, 28), (-88, -116, 10, 28), (-150, -170.5, 10, 45)]
        b["official_name"] = "文津楼"
    elif b["id"] == "BH005":
        p = [(400, 128, 104, 20), (400, 36, 104, 20), (442, 82, 20, 72),
             (390, 82, 84, 18), (358, 59.5, 10, 27), (358, 104.5, 10, 27)]
        b["official_name"] = "工科楼（博雅楼）"; b["name"] = "工科楼"
    elif b["id"] == "BH006":  # ⑥ 行政楼 — West-facing 5-story red-brick & white-pilaster hipped-roof courtyard compound (Aerial #04, #16, #23!)
        p = [
            (89, -81, 20, 15),   # West-North projecting wing
            (89, -129, 20, 15),  # West-South projecting wing
            (93, -105, 16, 34),  # Recessed West classical main entrance hall
            (119, -81, 42, 14),  # North courtyard wing
            (119, -129, 42, 14), # South courtyard wing
            (138, -105, 14, 52), # East rear wing enclosing courtyard
        ]
        b["official_name"] = "行政楼"
        b["eastNorth"] = [112, -105]
    elif b["id"] == "BH021":  # ⑯ 一期食堂（岸香餐厅）
        p = [(-652, -184, 80, 54), (-616, -185, 16, 64), (-653, -213, 82, 16)]
        b["official_name"] = "一期食堂（岸香餐厅）"
        b["name"] = "岸香餐厅"
        b["floors"] = 3
        b["eastNorth"] = [-650, -186]
    elif b["id"] == "BH022":  # ⑰ 一期综合楼（超市 / 医务室 / 澡堂）
        p = [(-756, -168, 76, 18), (-756, -212, 76, 18), (-785, -190, 18, 28), (-727, -190, 18, 28)]
        b["official_name"] = "学生综合服务中心（澡堂·医务室·超市）"
        b["name"] = "综合楼"
        b["floors"] = 3
        b["eastNorth"] = [-756, -190]
    elif b["id"] == "BH023":  # ① 二期食堂 (Aerial #21 & #27 polygonal courtyard canteen!)
        p = [(398, 358, 72, 24), (374, 332, 24, 34), (422, 332, 24, 34), (398, 320, 48, 16)]
        b["official_name"] = "二期食堂"
        b["floors"] = 3
        b["eastNorth"] = [398, 342]
    elif b["id"] == "BH024":  # ② 二期浴室 (Aerial #19 east of dorms!)
        p = [(736, 408, 20, 38)]
        b["eastNorth"] = [736, 408]
    elif b["id"] == "BH025":  # ⑭ 教职工餐厅
        p = [(-438, 142, 52, 24)]
        b["eastNorth"] = [-438, 142]
    elif b["id"] == "BH026":  # ④ 幼儿园 (Aerial #18 red-roofed L-building!)
        p = [(96, 280, 74, 20), (68, 262, 22, 24)]
        b["official_name"] = "附属幼儿园"
        b["floors"] = 3
        b["eastNorth"] = [92, 272]
    elif b["id"] == "BH027":  # ⑧ 菜鸟驿站（快递站 — 航拍#09/#28 + 实景B_144s/B_156s 1:1校准）
        p = [(-154, 186, 38, 14), (-142, 169, 16, 11)]
        b["official_name"] = "菜鸟驿站（快递站）"
        b["name"] = "菜鸟驿站"
        b["angle_deg"] = 32.5
        b["eastNorth"] = [-154, 186]
    elif b["id"] in ("BH007", "BH008", "BH009"):
        # 1、2、3栋学生公寓（留出与4、5、6栋之间的中央通道 X=-672）
        p = [(-726, p[0][1], 68, 21)]
        b["eastNorth"] = [-726, p[0][1]]
    elif b["id"] in ("BH010", "BH011", "BH012"):
        # 4、5、6栋学生公寓（东临润智路 X=-568，对面即 BH066 小水房！）
        p = [(-618, p[0][1], 68, 21)]
        b["eastNorth"] = [-618, p[0][1]]
    elif b["id"] == "BH013":  # 7栋学生公寓（与8、9栋之间留出南北连通道路 X=-552！）
        p = [(-600, 76, 68, 20)]; b["eastNorth"] = [-600, 76]
    elif b["id"] == "BH020":  # 15号青年教师公寓
        p = [(-600, 32, 68, 18)]; b["eastNorth"] = [-600, 32]
    elif b["id"] == "BH014":  # 8栋学生公寓
        p = [(-504, 52, 68, 20)]; b["eastNorth"] = [-504, 52]
    elif b["id"] == "BH015":  # 9栋学生公寓
        p = [(-504, 102, 68, 20)]; b["eastNorth"] = [-504, 102]
    elif b["id"] in ("BH030", "BH042", "BH048"):
        # 留出高知公寓大门主入口南北大道走廊 (X = 185..203，零碰撞，对照最新航拍 Photo 7！)
        wx_adj = 152 if b["id"] == "BH048" else (160 if b["id"] == "BH042" else 164)
        p = [(wx_adj, p[0][1], 42, 16)]
        b["eastNorth"] = [wx_adj, p[0][1]]
    elif b["id"] in ("BH018", "BH019"):
        if b["id"] == "BH018":
            p = [(394, 434, 70, 20)]; b["eastNorth"] = [394, 434]
        else:
            p = [(476, 434, 70, 20)]; b["eastNorth"] = [476, 434]

    b["pieces"] = [[820 + x / 2, 500 - y / 2, w / 2, h / 2] for x, y, w, h in p]
    b["lonlat"] = ll(b["eastNorth"][0], b["eastNorth"][1])
    b["boxes"] = p
    ang = b.get("angle_deg", 0)
    g = union([rect(*v, ang_deg=ang) for v in p])
    houses.append(g)
    blocks.append(g.buffer(1.6, join_style=2))

clash = [(B[a]["id"], B[b]["id"], round(houses[a].intersection(houses[b]).area, 2))
         for a in range(len(B)) for b in range(a) if houses[a].intersection(houses[b]).area > 0.5]
print("Building footprint overlaps:", clash)
assert not clash, f"Unexpected building overlaps: {clash}"

# =============================================================================
# WATER BODIES: STRICTLY ONLY 绿思湖 (central-west) & 荷风园 (Phase-2 east)
# ZERO water on the West side of campus!
# =============================================================================
L_raw = [Polygon(pol(w["points"])) for w in W]
L_green_lake = Polygon([
    (-271, -10), (-175, -10), (-175, -47), (-252, -47), (-267, -63), (-276, -57), (-271, -10)
])
# Filter L_raw[1:] to strictly eastern water only (X > 300), guaranteeing ZERO west water!
L_east = [pg for pg in L_raw[1:] if pg.bounds[0] > 300]
L = [L_green_lake] + L_east
assert all(pg.bounds[0] > -290 for pg in L), "West-side water detected!"
print(f"Verified Water Bodies: {len(L)} (L[0]=绿思湖 bounds={L[0].bounds}, L[1]=东侧荷风园 bounds={L[1].bounds}; ZERO west water)")

# Sports Fields & South-Side Interior Flagpole Positions
fields = [(-402, -30, "第一运动场"), (260, 250, "第二运动场")]
stadium_flagpoles = [
    dict(stadium="第一运动场", x=-402.0, y=-116.5, facing_deg=90.0, fence_south_y=-123.9),
    dict(stadium="第二运动场", x=260.0, y=163.5, facing_deg=90.0, fence_south_y=156.1),
]

court_zones = [
    dict(id="P1_BB_1", name="一期篮球场·西区", kind="basketball", x=-352, y=152, cols=2, rows=1, surface="concrete_rg", fenced=True),
    dict(id="P1_BB_2", name="一期篮球场·中区", kind="basketball", x=-304, y=182, cols=2, rows=1, surface="concrete_rg", fenced=True),
    dict(id="P1_BB_3", name="一期篮球场·东区", kind="basketball", x=-250, y=210, cols=3, rows=1, surface="concrete_rg", fenced=True),
    dict(id="P1_VB", name="一期排球场", kind="volleyball", x=-518, y=-8, cols=3, rows=1, surface="rg", fenced=True),
    dict(id="P1_TN", name="一期网球场", kind="tennis", x=-518, y=-54, cols=2, rows=1, surface="blue_green", fenced=True),
    dict(id="P2_MF", name="二期五人制小足球场", kind="minifootball", x=368, y=180, w=58, d=36, surface="turf", fenced=True),
    dict(id="P2_BB", name="二期新建篮球场", kind="basketball", x=368, y=240, cols=3, rows=1, surface="pu_blue", fenced=True),
    dict(id="P2_BD", name="二期新建羽毛球场", kind="badminton", x=368, y=292, cols=4, rows=1, surface="pu_green", fenced=True),
]

def zone_dims(z):
    if z["kind"] == "minifootball":
        return z["w"] + 4, z["d"] + 4
    elif z["kind"] == "basketball":
        return z["cols"] * 19 + 4, z["rows"] * 34 + 4
    elif z["kind"] == "volleyball":
        return z["cols"] * 14 + 4, z["rows"] * 24 + 4
    elif z["kind"] == "tennis":
        return z["cols"] * 18 + 4, z["rows"] * 36 + 4
    elif z["kind"] == "badminton":
        return z["cols"] * 9.5 + 4, z["rows"] * 17 + 4

sport = [rect(x, y, 100, 188) for x, y, n in fields]
for z in court_zones:
    zw, zd = zone_dims(z)
    z["total_w"], z["total_d"] = zw, zd
    sport.append(rect(z["x"], z["y"], zw, zd))
sport += [rect(-463, -30, 21, 90), rect(198, 250, 22, 108)]
# Kindergarten south colorful EPDM playground (Aerial #18!)
kinder_play = rect(98, 254, 36, 18)
sport.append(kinder_play)

sport_clashes = [(i, j, round(g.intersection(h).area, 2))
                 for i, g in enumerate(sport) for j, h in enumerate(houses + sport[:i]) if g.intersection(h).area > .2]
print("Sports overlaps:", sport_clashes)
assert not sport_clashes, f"Unexpected sports overlaps: {sport_clashes}"

obstacles = union(blocks + sport + [w.buffer(1) for w in L])
roads = []
def road(name, pt, width=8):
    seg = LineString(pt).difference((union(houses) if name == "OSM 1218029223" else obstacles).buffer(width / 2 + .25))
    for seq in linepaths(seg):
        if LineString(seq).length > 3:
            roads.append([name, seq, width])

# Outer city arterials (沱河东路 south, 创新大道 north)
for n in [343792939, 343792943, 1218029223, 1218029226, 1218029227, 1483845265, 1483845231, 1218029228, 475607966, 475607968, 1218029666]:
    road("OSM " + str(n), osm[n], 8.5 if n == 1218029223 else 11.8)

# Core OSM internal roads with 1:1 calibrated geometry
for n in [577094715, 577094716, 577094717, 577094722, 577094727, 577094730]:
    pt = osm[n]
    if n == 577094730:
        pt = [(-600, -134), (-600, -238)]
    if n == 577094716:  # 笃行路/敦行路
        pt = [(-203.5, 152), (-185.5, 152), (-67.5, 152), (-28, 155), (45, 155), (68, 152), (166, 148)]
    if n == 577094715:
        pt = pt[:18] + [(-24, -238), (-68, -246), (-210, -246), (-238, -238)] + pt[20:]
        pt = pt[:3] + [(-645, 17), (-635, 9), (-554, 9), (-544, 21), (-472, 21), (-458, 73),
                       (-432, 79), (-402, 86), (-333, 120), (-252, 166), (-203.5, 189), (-185.5, 194)] + pt[12:]
        pt = pt[:-4] + [(-803, -234), (-805, -140)] + pt[-3:]
    road("OSM " + str(n), pt, 5.5 if n in (577094722, 577094727) else 8)

named_roads = [
    # ① 学校正大门内部左右对称包合道路（从文津楼方向弘美路 X=-43 与行政楼方向至善路 X=+53 对称向内弯曲，在正大门主体内部 Y=-215 处交汇合并，经中央 X=5 出入！）
    ("南门西线·弘美路(文津楼方向至正大门内部对称交汇)", [(-43, 4), (-43, -69), (-43, -194), (-38, -207), (-22, -214), (5, -215)], 10.0),
    ("南门东线·至善路(行政楼方向至正大门内部对称交汇)", [(53, 4), (53, -194), (48, -207), (32, -214), (5, -215)], 10.0),
    ("南大门内部横向包合汇流道", [(-28, -214), (5, -215), (38, -214)], 11.5),
    ("南大门正中央主出入口大道", [(5, -213), (5, -232), (5, -298)], 18.0),
    ("博学路东段", [(34, -215), (64, -233), (160, -242), (500, -273), (606, -290)], 9),
    ("东南门出入口", [(606, -272), (606, -347)], 10),
    ("励志路", [(-334, -1), (-290, -1.4), (-203.5, -1.4), (-185.5, -1.8), (-67.5, 4), (0, 4), (500, 4)], 7.5),
    ("学思路(图书馆西至文源楼东)", [(-67.5, 4), (-67.5, 152)], 7.5),
    ("学思路·文源楼东庭院接驳", [(-82, 66), (-67.5, 66)], 5.0),
    ("学思路·图书馆西门接驳", [(-67.5, 86), (-53, 86)], 5.0),
    ("求真路西幅", [(-203.5, -1.4), (-203.5, 152), (-203.5, 190)], 6.0),
    ("求真路东幅", [(-185.5, -1.8), (-185.5, 152), (-185.5, 194)], 6.0),

    # ③ 快递站旁十字/四岔路口 (-185.5, 194) + 一期篮球场两侧环绕道路（Photo 9 1:1校准！）
    ("海川路·快递站至二期操场旁路口主干道", [(-185.5, 194), (-148, 214), (-92, 248), (-32, 288), (32, 324), (82, 336), (176, 336)], 8.5),
    ("快递站旁路口·西北通往家属区入口道路", [(-185.5, 194), (-218, 232), (-238, 268), (-238, 340), (-148, 341)], 7.0),
    ("家属区西南三栋外环道路(Photo9左缘)", [(-218, 232), (-296, 248), (-296, 334), (-238, 340)], 5.8),
    ("快递站旁路口·东南接笃行路通道", [(-185.5, 194), (-170, 174), (-154, 154), (-67.5, 152)], 6.2),
    ("菜鸟驿站门前装卸广场接驳", [(-185.5, 194), (-162, 198), (-142, 210)], 6.5),
    ("一期篮球场西北侧道路(海川路球场段)", [(-458, 73), (-416, 118), (-381, 178), (-330, 208), (-285, 234.5), (-213, 234.5), (-196, 212), (-185.5, 194)], 6.8),
    ("一期篮球场东南侧补建道路(紧邻篮球场与特教楼北)", [(-398, 114), (-333, 120), (-278, 154), (-214, 184), (-185.5, 194)], 6.2),
    ("一期篮球场西端横向连接道", [(-381, 178), (-379, 128), (-356, 117)], 5.5),
    ("一期篮球场中段横向连接道", [(-328, 208), (-328, 158), (-306, 137)], 4.6),

    ("慎思西路(一期南段)", [(-803, -134), (-706, -134), (-672, -134), (-600, -134), (-568, -134), (-509, -134), (-333, -134)], 8.0),
    ("慎思西路中段(绿思湖南至弘美路)", [(-333, -97), (-249, -97), (-248.5, -69), (-168, -69), (-43, -69)], 7.5),
    ("文津楼西侧道路", [(-168, -69), (-168, -178), (-206, -188), (-206, -238)], 6.5),
    ("文津楼西花海边界通道", [(-249, -97), (-249, -238)], 4.8),
    ("慎思东路", [(53, -42), (154, -42), (158, -48), (500, -48)], 8),
    ("润辉路(第一运动场东)", [(-333, -238), (-333, -134), (-332, -97), (-333, 120)], 6.5),
    ("敏行路东段", [(166, 148), (185, 150), (640, 150)], 10),

    # ① 高知公寓路口 (188, 360) + ② 二期操场旁路口 (176, 336)（对照最新航拍 Photo 7 1:1重建！）
    ("明德路(贯通行政楼东至二期操场旁路口)", [(158, -242), (158, 132), (166, 148), (174, 168), (176, 250), (176, 336)], 10.0),
    ("二期操场旁路口至高知公寓门前干道", [(176, 336), (188, 348), (218, 355), (316, 355), (368, 355), (412, 312)], 9.0),
    ("高知公寓路口主出入口及内部纵干道", [(176, 336), (188, 348), (186, 386), (186, 444), (186, 502), (186, 558)], 7.5),
    ("高知公寓内部横支路1", [(-110, 392), (186, 392), (328, 392)], 5.5),
    ("高知公寓内部横支路2", [(-60, 444), (186, 444), (345, 444)], 5.5),
    ("高知公寓内部横支路3", [(-20, 558), (186, 558), (355, 558)], 5.5),
    ("二期操场西看台北入口与侧停车接驳道(Photo7)", [(176, 336), (194, 315), (176, 315)], 6.5),

    ("明理路(工科楼西)", [(324, 4), (324, 150)], 8),
    ("海川路东段", [(500, -273), (500, 150), (606, 150)], 8),
    ("海川路东北段", [(640, 150), (702, 353), (758, 465), (758, 560)], 8),
    ("秋实路·西南门进门直道", [(-509, -127), (-509, -134), (-509, -238), (-509, -288)], 9.5),
    ("博学路西段(西南门至南门)", [(-803, -237), (-706, -237), (-600, -238), (-509, -238), (-333, -238), (-206, -238), (-38, -207)], 8.5),

    # 7、8、9 三栋宿舍楼之间补建道路并与南边主干道连通 + 1-6栋宿舍道路与球场旁道路（对照 Photo 13！）
    ("润智路(1-6栋宿舍东主干道·对望小水房)", [(-568, 17), (-568, -31), (-568, -134)], 7.0),
    ("7-8-9栋宿舍中央南北连通道路(直通南边海川路与润智路)", [(-552, 114), (-552, 77), (-552, 52), (-552, 17), (-568, 17)], 6.5),
    ("8栋与9栋宿舍之间东西道路", [(-552, 77), (-462, 77)], 6.0),
    ("7栋与青年教师公寓之间东西道路", [(-642, 54), (-552, 54)], 5.8),
    ("7栋北侧与西侧环接道路", [(-552, 102), (-642, 102), (-642, 17)], 5.5),
    ("8-9栋东侧连接南边主干道与球场道路", [(-462, 108), (-462, 77), (-462, 21)], 6.0),
    ("1-6栋宿舍中央南北通道(连通慎思西路与海川路)", [(-672, 12), (-672, -134)], 6.0),
    ("1-6栋宿舍楼间横向支路北", [(-766, -41), (-672, -41), (-568, -41)], 5.2),
    ("1-6栋宿舍楼间横向支路南", [(-766, -89), (-672, -89), (-568, -89)], 5.2),
    ("一期排网球场西侧与小水房北接驳道(Photo13)", [(-568, -18), (-545, -18), (-545, 17)], 5.2),

    ("一期生活服务街(食堂与超市医务室澡堂之间)", [(-706, -134), (-706, -184), (-706, -237)], 6.5),
    ("博雅路·北门主入口", [(530, 623), (530, 547), (538, 495), (538, 366), (447, 336), (412, 312)], 12),
    ("正阳北路", [(361, 550), (530, 547), (758, 547)], 8),
    ("正阳中路", [(361, 464), (538, 464), (758, 464)], 7),
    ("正阳南路", [(538, 366), (725, 366)], 6.5),
    ("二期东支路", [(644, 547), (644, 366)], 5.5),
    ("正阳西路", [(361, 464), (330, 455), (297, 443), (295, 502)], 5),
    ("场东弧路(二期篮球场东侧道路)", [(421, 150), (427, 183), (429, 225), (424, 275), (412, 312)], 7.2),
    ("二期篮球场西侧与北侧道路", [(316, 150), (316, 315), (412, 312)], 6.0),
    ("二期篮球场南侧横向连接道", [(316, 210), (428, 210)], 5.5),
    ("二期篮球场与羽毛球场间连接道", [(316, 266), (425, 266)], 5.2),
    ("北区西侧连接线", [(316, 355), (345, 382), (361, 396), (361, 464)], 6),
    ("幼儿园东侧通道", [(176, 296), (138, 296), (138, 250), (176, 250)], 5.5),
    ("后山东北配套楼接驳路", [(176, 190), (80, 190)], 5.0),
    ("家属区南路(后山北缘)", [(-148, 341), (82, 336), (176, 336)], 5.8),
    ("公寓环路", [(-148, 341), (-168, 376), (-123, 440), (-80, 465), (-80, 502), (348, 502)], 5.5),
    ("运动场东门", [(-352, -30), (-333, -30)], 4.5),
    ("文津东侧接驳", [(-78, -116), (-43, -116)], 5),
    ("工科楼西侧接驳", [(324, 82), (345, 82)], 5),
    ("二期看台北侧", [(176, 316), (208, 316)], 5),
    ("一期看台与球场通道", [(-472, 21), (-482, 10), (-482, -82), (-460, -86)], 5.0),
    ("图书馆东侧停车场通道", [(158, 114), (121, 114), (121, 150)], 5),
    ("行政楼北侧通道", [(53, -66), (158, -66)], 5.5),
    ("行政楼南侧礼宾环路", [(53, -148), (148, -148), (158, -148)], 6),
    ("行政楼南停车环线", [(88, -148), (88, -186), (138, -186), (138, -148)], 5.5),
]
for name, pt, w in named_roads:
    road(name, pt, w)

pave = union([LineString(pt).buffer(w / 2, quad_segs=4) for name, pt, w in roads])
geoms = [g for g in getattr(pave, "geoms", [pave]) if g.area >= 250]
pave = union(geoms)
comps = sorted([round(p.area) for p in getattr(pave, "geoms", [pave])], reverse=True)
print("Roads count:", len(roads), "Connected components:", comps[:5])
assert len(comps) == 1, f"Road network disconnected! Components: {comps}"

# =============================================================================
# COMPLETE CONTINUOUS OUTER CAMPUS PERIMETER FENCE (最外围完整围栏边界)
# Follows true outer campus perimeter while leaving clean openings ONLY at the 4 Gates
# and staying slightly inside outer city arterials (沱河东路 / 创新大道).
# =============================================================================
outer_fence_poly = Polygon([
    (-808, -248), (-526, -252), (-492, -252), (-38, -232), (56, -232),
    (160, -252), (590, -290), (622, -292), (710, -296), (682, -195),
    (642, -66), (658, 80), (632, 161), (664, 303), (735, 350),
    (764, 454), (770, 582), (556, 582), (504, 582), (19, 604),
    (-25, 540), (-150, 398), (-193, 355), (-250, 342), (-260, 245),
    (-398, 185), (-616, 100), (-693, 55), (-806, 30), (-808, -248)
])
gate_cutouts = union([
    rect(12, -232, 104, 28),    # ① 南大门 left H-portal (-35) + central gate (+5) + east name wall (+62)
    rect(-509, -252, 34, 22),   # ② 西南门 guardhouse & turnstile/road span
    rect(530, 580, 54, 22),     # 北门 portal span
    rect(606, -291, 30, 22),    # 东南门 portal span
    pave.buffer(0.8),           # Never block a paved road throat crossing boundary
])
perimeter_fence_lines = linepaths(outer_fence_poly.boundary.difference(gate_cutouts))
perimeter_fence_lines = [seq for seq in perimeter_fence_lines if LineString(seq).length >= 3.5]
total_fence_len = sum(LineString(seq).length for seq in perimeter_fence_lines)
print(f"Complete Outer Perimeter Fence: {len(perimeter_fence_lines)} segments, total length = {total_fence_len:.1f} m")

# Plazas & Forecourts
main = rect(5, -100, 93, 251).union(rect(8, 27, 149, 48)).union(rect(6, 43, 45, 20))
binhu_hall_plaza = rect(8, 148, 84, 11)
admin_west_plaza = rect(69, -105, 24, 54)  # Formal West Forecourt of 行政楼 (Aerial #16!)
canteen_north_plaza = rect(-698, -146, 182, 18)
service_inner_plaza = rect(-708, -186, 22, 68)  # Pedestrian plaza connecting 超市, 医务室, 澡堂, 开水房 & 岸香餐厅!
parcel_apron = rect(-158, 196, 48, 18, ang_deg=32.5)
memorial_south_plaza = rect(-509, -124, 24, 12)
fore = union([main, binhu_hall_plaza, admin_west_plaza, canteen_north_plaza, service_inner_plaza, parcel_apron, memorial_south_plaza] +
             [rect(x, y - d / 2 - 3, min(w + 8, 96), 7) for b in B[1:] if not b.get("angle_deg") for x, y, w, d in b["boxes"] if w > d * 1.6])

def smooth(p):
    for _ in range(3):
        p = p[:1] + [(x * (1 - t) + a * t, y * (1 - t) + b * t) for (x, y), (a, b) in zip(p, p[1:]) for t in (.25, .75)] + p[-1:]
    return LineString(p)

trails = []
def trail(p, w=2.55):
    trails.append(smooth(p).buffer(w / 2))

for p in [
    [(54, -41), (80, -36), (101, -8), (130, -5), (158, 4)],
    [(54, 3), (83, -5), (94, -25), (132, -35), (158, -42)],
    [(158, 4), (118, 26), (90, 31), (72, 56), (80, 86), (114, 98), (155, 84)],
    [(54, 3), (93, 18), (137, 38), (132, 64), (108, 75), (70, 65)],
    [(120, 108), (115, 83), (139, 63), (148, 34), (123, 15), (82, 0)],
    [(89, 65), (114, 57), (125, 28), (153, 23)],
    [(158, -48), (184, -41), (231, 0), (262, -9), (287, -42), (325, -49)],
    [(182, 4), (201, -24), (236, -37), (257, -27), (277, 3)],
    [(235, -36), (221, -50)],
    [(324, 4), (344, -26), (387, -43), (423, -37), (480, 4)],
    [(325, -48), (370, -38), (391, -5), (432, -9), (470, -47), (496, -25), (467, 2)],
    [(403, -42), (385, -24), (390, 0)],
    [(454, -23), (432, -47)],
    # 绿思湖环湖自然步道 (NO south-bank pavilion pad!)
    [(-268, -62), (-238, -62), (-198, -58), (-175, -48)],
    [(-186, -56), (-152, -44), (-125, -32), (-98, -42), (-68, -68)],
    [(-166, -28), (-138, -18), (-112, -26), (-86, -14)],
    [(-331, -97), (-298, -72), (-268, -62)],
    [(-330, -15), (-299, -33), (-283, -88), (-249, -97)],
    # ㉑ 校友纪念林步道网
    [(-509, -124), (-509, -104), (-509, -82)],
    [(-556, -104), (-509, -104), (-482, -104)],
    [(448, 335), (468, 301), (524, 303), (582, 278), (592, 229), (539, 186), (547, 150)],
    [(420, 218), (451, 185), (526, 182), (576, 225), (590, 260), (572, 355)],
    [(54, -148), (66, -166), (72, -172), (88, -172)],
]:
    trail(p)

for w in L:
    trails.append(w.buffer(5.5).boundary.buffer(1.35))
for x, y, r in [(106, 57, 6.5), (72, -172, 5.5), (-509, -104, 7.5), (237, -36, 5), (386, -23, 5), (94, -24, 4)]:
    trails.append(Point(x, y).buffer(r))
for x, y, w, h in [(118, 122, 61, 45), (113, -168, 56, 34), (-67, -116, 26, 34), (343, 82, 21, 109), (181, -22, 22, 42), (322, -22, 20, 42)]:
    trails.append(rect(x, y, w, h))
for b in B[1:5]:
    for x, y, w, h in b["boxes"]:
        if w > 50:
            trails.append(rect(x, y, w + 5, h + 9))

garden = union(trails).difference(union([pave.buffer(2.2), *blocks, *sport, *L, main, binhu_hall_plaza, admin_west_plaza, canteen_north_plaza, service_inner_plaza, parcel_apron]))
paths = union([garden, pave.buffer(2.35, quad_segs=3), fore, union(houses).buffer(1.6, join_style=2)]).difference(union(L + sport))

flower_sea_rect = (-320, -228, -254, -104)

# =============================================================================
# FOUR REAL TOPOGRAPHIC LANDFORMS:
#   1. `West_Mountain`             (NEW v5: Due-West mountain ridge X=-1280..-798, Y=-325..+245, peak +84m!)
#   2. `Dormitory_Phase1_Mountain` (NW GLO-30 DEM mountain behind Phase-1 Dorms, peak +114m)
#   3. `Library_Rear_Hill`         (Natural hillside behind Library, peak +13.6m, zero fake roads)
#   4. `Campus_East_Hill`          (SE rolling hillock + East GLO-30 ridge)
# =============================================================================
glb_bytes = open("base.glb", "rb").read()
jlen = struct.unpack("<I", glb_bytes[12:16])[0]
gltf_dem = json.loads(glb_bytes[20:20 + jlen])
bin_start = 20 + jlen + 8
m_dem = gltf_dem["meshes"][6]
acc_dem = gltf_dem["accessors"][m_dem["primitives"][0]["attributes"]["POSITION"]]
bv_dem = gltf_dem["bufferViews"][acc_dem["bufferView"]]
off_dem = bin_start + bv_dem.get("byteOffset", 0) + acc_dem.get("byteOffset", 0)
dem_arr = np.frombuffer(glb_bytes, "<f4", acc_dem["count"] * 3, off_dem).reshape(-1, 3)
DEM_X = dem_arr[:, 0]
DEM_Y = -dem_arr[:, 2]
DEM_Z = np.maximum(0.0, dem_arr[:, 1] + 0.45)

flat_footprint = union([pave.buffer(3.2), paths.buffer(1.6), union(houses).buffer(5.0), union(sport).buffer(4.2), union(L).buffer(3.0)])
prepare(flat_footprint)

def fbm2(x, y):
    return (0.55 * math.sin(x * 0.043 + 0.7) * math.cos(y * 0.039 - 0.4) +
            0.28 * math.sin(x * 0.097 - 1.2 + y * 0.061) +
            0.17 * math.cos(x * 0.173 + y * 0.151 + 2.1))

def sample_glo30_idw(x, y, radius=135.0):
    dx = DEM_X - x; dy = DEM_Y - y
    d2 = dx * dx + dy * dy
    mask = d2 < (radius * radius)
    if not np.any(mask):
        return float(DEM_Z[int(np.argmin(d2))])
    w = 1.0 / (d2[mask] + 64.0)
    return float(np.sum(DEM_Z[mask] * w) / np.sum(w))

def eval_west_mountain(x, y):
    """Realistic West Mountain (`西侧山体`) hugging the west campus perimeter X <= -810 across Y = -320..+245!"""
    if not (-1280 <= x <= -796 and -325 <= y <= 255):
        return 0.0
    # Foothill toe line stays cleanly west of campus outer fence (-808) & Phase-1 dorms
    x_toe = -812.0 if y <= 32.0 else (-812.0 + (y - 32.0) * 0.42)
    if x >= x_toe:
        return 0.0
    dist_w = x_toe - x
    ramp = min(1.0, dist_w / 54.0)
    ramp_s = ramp * ramp * (3.0 - 2.0 * ramp)
    south_fade = min(1.0, max(0.0, (y - (-325.0)) / 48.0))
    north_fade = min(1.0, max(0.0, (255.0 - y) / 65.0)) if y > 190.0 else 1.0
    # Multi-peak rocky mountain ridge (peaks +62m .. +88m along X=-980..-1180)
    ridge1 = 68.0 * math.exp(-(((x + 1020.0) / 175.0) ** 2 + ((y + 55.0) / 195.0) ** 2))
    ridge2 = 54.0 * math.exp(-(((x + 960.0) / 145.0) ** 2 + ((y - 110.0) / 155.0) ** 2))
    ridge3 = 46.0 * math.exp(-(((x + 1060.0) / 165.0) ** 2 + ((y + 205.0) / 130.0) ** 2))
    foothill = 36.0 * min(1.0, dist_w / 145.0) ** 1.18
    crag = (4.2 + 0.08 * foothill) * fbm2(x * 0.78, y * 0.78) + 2.1 * abs(math.sin(x * 0.065 - y * 0.052))
    dem_h = sample_glo30_idw(x, y)
    h = (max(dem_h, ridge1 + 0.55 * ridge2 + 0.48 * ridge3, foothill) + crag) * ramp_s * (south_fade ** 1.2) * north_fade
    return max(0.0, h)

def eval_library_rear_hill(x, y):
    if not (-136 <= x <= 160 and 158.5 <= y <= 318):
        return 0.0
    # Respect true diagonal 海川路 along NW edge: y_haichuan(x) ≈ 302 + 0.65 * x (staying >= 10m SE of road centerline!)
    y_nw_max = min(315.0, 296.0 + 0.65 * x)
    if y >= y_nw_max:
        return 0.0
    fy_s = min(1.0, max(0.0, (y - 158.5) / 24.0))
    fy_n = min(1.0, max(0.0, (y_nw_max - y) / 26.0))
    fx_w = min(1.0, max(0.0, (x - (-132.0)) / 28.0))
    fx_e = min(1.0, max(0.0, (158.0 - x) / 26.0))
    # Carve out Kindergarten (BH026 around x=52..136, y=240..300) and NE annex (BH065 at x=48..82, y=178..204)
    if x > 42 and y > 234:
        fk = min(1.0, max(0.0, min((x - 42) / 18.0, (y - 234) / 18.0)))
        fx_e *= (1.0 - 0.98 * fk)
    if 44 <= x <= 88 and 174 <= y <= 208:
        return 0.0
    env = (fy_s ** 1.35) * (fy_n ** 1.35) * (fx_w ** 1.25) * (fx_e ** 1.25)
    if env <= 1e-4:
        return 0.0
    g1 = 13.4 * math.exp(-(((x - 2.0) / 68.0) ** 2 + ((y - 222.0) / 42.0) ** 2))
    g2 = 9.2 * math.exp(-(((x + 62.0) / 48.0) ** 2 + ((y - 202.0) / 30.0) ** 2))
    g3 = 8.4 * math.exp(-(((x - 98.0) / 42.0) ** 2 + ((y - 226.0) / 34.0) ** 2))
    return max(0.0, (g1 + 0.55 * g2 + 0.52 * g3 + 1.35 * fbm2(x, y)) * env)

def eval_dorm_phase1_mountain(x, y):
    if not (-1240 <= x <= -155 and 55 <= y <= 880):
        return 0.0
    if x < -620:
        y_foot = 88.0 + (x + 800.0) * 0.14
    elif x < -420:
        y_foot = 113.0 + (x + 620.0) * 0.26
    elif x < -230:
        y_foot = 165.0 + (x + 420.0) * 0.42
    else:
        y_foot = 245.0 + (x + 230.0) * 1.45
    if y <= y_foot:
        return 0.0
    ramp = min(1.0, (y - y_foot) / 68.0)
    ramp_s = ramp * ramp * (3.0 - 2.0 * ramp)
    east_fade = min(1.0, max(0.0, (-155.0 - x) / 65.0))
    dem_h = sample_glo30_idw(x, y)
    foothill_rise = 46.0 * min(1.0, max(0.0, (y - y_foot) / 170.0)) ** 1.22 * min(1.0, max(0.0, (-205.0 - x) / 180.0))
    ridge_detail = (3.8 + 0.045 * max(dem_h, foothill_rise)) * fbm2(x * 0.65, y * 0.65)
    return max(0.0, (max(dem_h, foothill_rise) + ridge_detail) * ramp_s * east_fade)

def eval_west_and_nw_combined(x, y):
    return max(eval_west_mountain(x, y), eval_dorm_phase1_mountain(x, y))

def eval_campus_east_hill(x, y):
    h_se = 0.0
    if 172.0 <= x <= 493.0 and -262.0 <= y <= -54.0:
        y_south = -234.0 - 0.105 * max(0.0, x - 160.0)
        if y > y_south:
            fx0 = min(1.0, max(0.0, (x - 172.0) / 34.0))
            fx1 = min(1.0, max(0.0, (493.0 - x) / 30.0))
            fy1 = min(1.0, max(0.0, (-54.0 - y) / 28.0))
            fy0 = min(1.0, max(0.0, (y - y_south) / 28.0))
            env = (fx0 ** 1.3) * (fx1 ** 1.2) * (fy1 ** 1.3) * (fy0 ** 1.3)
            m1 = 10.6 * math.exp(-(((x - 356.0) / 108.0) ** 2 + ((y + 150.0) / 64.0) ** 2))
            m2 = 7.2 * math.exp(-(((x - 246.0) / 76.0) ** 2 + ((y + 144.0) / 56.0) ** 2))
            h_se = max(0.0, (m1 + 0.55 * m2 + 1.25 * fbm2(x * 0.9, y * 0.9)) * env)

    h_east = 0.0
    if x >= 510.0 and -340.0 <= y <= 560.0:
        if y > 135.0:
            x_foot = 772.0 if y > 340.0 else (665.0 + (y - 135.0) * 0.52)
        else:
            x_foot = 512.0 + max(0.0, (-270.0 - y)) * 0.35
        if x > x_foot:
            ramp = min(1.0, (x - x_foot) / 65.0)
            ramp_s = ramp * ramp * (3.0 - 2.0 * ramp)
            dem_h = sample_glo30_idw(x, y)
            foothill = 22.0 * min(1.0, (x - x_foot) / 160.0) ** 1.2
            h_east = max(0.0, (max(dem_h, foothill) + 2.6 * fbm2(x * 0.7, y * 0.7)) * ramp_s)
    return max(h_se, h_east)

def build_hill_grid(x0, x1, y0, y1, nx, ny, fn_h, min_active=0.12, zero_on_flat=True):
    xs = np.linspace(x0, x1, nx + 1)
    ys = np.linspace(y0, y1, ny + 1)
    Z = np.zeros((nx + 1, ny + 1), dtype=np.float32)
    for i, xv in enumerate(xs):
        for j, yv in enumerate(ys):
            hv = fn_h(float(xv), float(yv))
            if hv > 0.01 and zero_on_flat and flat_footprint.contains(Point(float(xv), float(yv))):
                hv = 0.0
            Z[i, j] = hv
    Z_s = Z.copy()
    Z_s[1:-1, 1:-1] = (4 * Z[1:-1, 1:-1] + Z[:-2, 1:-1] + Z[2:, 1:-1] + Z[1:-1, :-2] + Z[1:-1, 2:]) / 8.0
    if zero_on_flat:
        Z_s[Z == 0.0] = 0.0

    v_map = {}; verts = []; faces = []
    def vid(i, j):
        key = (i, j)
        if key not in v_map:
            v_map[key] = len(verts)
            zv = float(Z_s[i, j])
            verts.append([round(float(xs[i]), 2), round(float(ys[j]), 2), round(zv if zv > 0.04 else -0.06, 3)])
        return v_map[key]

    for i in range(nx):
        for j in range(ny):
            if max(Z_s[i, j], Z_s[i + 1, j], Z_s[i + 1, j + 1], Z_s[i, j + 1]) < min_active:
                continue
            a, b, c, d = vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)
            faces.append([a, b, c]); faces.append([a, c, d])
    return dict(verts=verts, faces=faces, max_z=round(float(Z_s.max()), 2), bounds=[x0, y0, x1, y1])

hill_west = build_hill_grid(-1260, -794, -320, 230, 68, 76, eval_west_mountain, min_active=0.18, zero_on_flat=True)
hill_library = build_hill_grid(-138, 162, 157, 290, 68, 36, eval_library_rear_hill, min_active=0.06, zero_on_flat=True)
hill_dorm_p1 = build_hill_grid(-1220, -155, 82, 850, 128, 96, eval_west_and_nw_combined, min_active=0.25, zero_on_flat=True)
hill_east_se = build_hill_grid(170, 495, -264, -52, 64, 44, eval_campus_east_hill, min_active=0.06, zero_on_flat=True)
hill_east_outer = build_hill_grid(508, 1080, -320, 540, 72, 86, eval_campus_east_hill, min_active=0.25, zero_on_flat=True)

print(f"West_Mountain: verts={len(hill_west['verts'])}, faces={len(hill_west['faces'])}, peak={hill_west['max_z']}m")
print(f"Dormitory_Phase1_Mountain: verts={len(hill_dorm_p1['verts'])}, faces={len(hill_dorm_p1['faces'])}, peak={hill_dorm_p1['max_z']}m")
print(f"Library_Rear_Hill: verts={len(hill_library['verts'])}, faces={len(hill_library['faces'])}, peak={hill_library['max_z']}m")

def get_terrain_z(x, y):
    return max(0.0, eval_west_mountain(x, y), eval_library_rear_hill(x, y), eval_dorm_phase1_mountain(x, y), eval_campus_east_hill(x, y))

# Natural West Mountain Rock Outcrops (for authentic rocky slope texture on ⑦ 西侧山体!)
west_rock_outcrops = []
for _ in range(95):
    rx = random.uniform(-1120, -818)
    ry = random.uniform(-260, 420)
    rz = get_terrain_z(rx, ry)
    if 4.5 <= rz <= 68.0:
        west_rock_outcrops.append([round(rx, 2), round(ry, 2), round(rz, 2), round(random.uniform(2.8, 8.5), 2), round(random.uniform(0, 6.28), 2)])

# =============================================================================
# BOTANICAL SCATTER (including dense West Mountain forest!)
# =============================================================================
skip = union([
    paths.buffer(1.3), main.buffer(3), binhu_hall_plaza.buffer(2),
    rect(18, -255, 114, 92),
    rect(-509, -254, 58, 58),
    rect(530, 582, 78, 49),
    rect(606, -290, 42, 36),
    parcel_apron.buffer(4.5),
    memorial_south_plaza.buffer(3),
    rect(-509, -185, 18, 120),
    obstacles.buffer(2.5),
    union(sport).buffer(6.0),
    rect(-402, 82, 92, 26),
    rect(260, 355, 108, 18),
    rect(6, 43, 104, 25),
    box(*flower_sea_rect),
])
area = camp.buffer(-2).difference(skip)
prepare(area)

plants = defaultdict(list)
grid = defaultdict(list)

def add_plant(x, y, k, rad, scale, allow_outside=False):
    if not allow_outside and not area.contains(Point(x, y)):
        return False
    if allow_outside and flat_footprint.contains(Point(x, y)):
        return False
    ix = int(x // 8); iy = int(y // 8)
    for i in range(ix - 1, ix + 2):
        for j in range(iy - 1, iy + 2):
            if any((x - u) ** 2 + (y - v) ** 2 < (rad + r) ** 2 for u, v, r in grid[i, j]):
                return False
    grid[ix, iy].append((x, y, rad))
    zg = round(get_terrain_z(x, y), 2)
    plants[k].append([round(x, 2), round(y, 2), round(scale, 3), zg])
    return True

# 1. Gate Pear Orchards (`pear`)
for ox0, ox1 in [(-592, -518), (-499, -356)]:
    for ox in range(ox0, ox1, 8):
        for oy in range(-228, -142, 8):
            add_plant(ox + random.uniform(-.45, .45), oy + random.uniform(-.45, .45), "pear", 2.4, random.uniform(.86, 1.16))
for ox0, ox1, oy0, oy1 in [(-108, -48, -230, -192), (62, 146, -232, -194)]:
    for ox in range(ox0, ox1, 7):
        for oy in range(oy0, oy1, 7):
            add_plant(ox + random.uniform(-.6, .6), oy + random.uniform(-.6, .6), "pear", 2.3, random.uniform(.90, 1.22))

# 2. Green Lake Purple-Leaf Plums (`purple_plum`) & Weeping Willows (`willow`)
plum_ring = L_green_lake.buffer(6.8).exterior
for t in range(0, int(plum_ring.length), 8):
    p = plum_ring.interpolate(t)
    add_plant(p.x + random.uniform(-.8, .8), p.y + random.uniform(-.8, .8), "purple_plum", 2.2, random.uniform(.88, 1.22))
for gx in range(-274, -124, 7):
    for gy in range(-92, -4, 7):
        if L_green_lake.buffer(2.0).contains(Point(gx, gy)):
            continue
        if random.random() < 0.68:
            add_plant(gx + random.uniform(-1.1, 1.1), gy + random.uniform(-1.1, 1.1), "purple_plum", 2.2, random.uniform(.85, 1.24))

for l in L:
    ring = l.buffer(2.3).exterior
    for t in range(0, int(ring.length), 12):
        p = ring.interpolate(t)
        if not obstacles.contains(p) and not pave.contains(p):
            ix, iy = int(p.x // 8), int(p.y // 8)
            grid[ix, iy].append((p.x, p.y, 2.4))
            plants["willow"].append([round(p.x, 2), round(p.y, 2), round(random.uniform(.92, 1.26), 3), 0.0])

# 3. Memorial Grove & Metasequoia Groves
for mx in range(-556, -478, 6):
    for my in range(-127, -75, 6):
        if abs(mx - (-509)) < 7.5 and my < -102:
            continue
        sp = random.choice(["purple_plum", "poplar", "plane2", "pine", "pear"])
        add_plant(mx + random.uniform(-.7, .7), my + random.uniform(-.7, .7), sp, 2.2, random.uniform(.92, 1.26))
for mx in range(-322, -276, 7):
    for my in range(-82, -12, 7):
        add_plant(mx + random.uniform(-.5, .5), my + random.uniform(-.5, .5), "metasequoia", 2.2, random.uniform(.94, 1.28))
for mx in range(82, 148, 8):
    for my in range(14, 52, 8):
        add_plant(mx + random.uniform(-.6, .6), my + random.uniform(-.6, .6), "metasequoia", 2.3, random.uniform(.90, 1.24))

# 4. Symmetrical formal trees flanking 行政楼 West Forecourt (Aerial #16!)
for ax in [64, 71, 78]:
    for ay in [-132, -78]:
        plants["plane2"].append([float(ax), float(ay), 0.92, 0.0])

# 5. West Mountain (`西侧山体`) + NW Dorm Mountain + Library Hill + East Hill vegetation!
for _ in range(2200):
    wx = random.uniform(-1220, -808)
    wy = random.uniform(-305, 240)
    wz = eval_west_mountain(wx, wy)
    if wz > 1.2:
        sp = random.choices(["pine", "plane2", "plane", "bush"], weights=[44, 24, 16, 16])[0]
        add_plant(wx, wy, sp, 2.1 if sp == "bush" else 4.2, random.uniform(.88, 1.52), allow_outside=True)

for _ in range(520):
    hx = random.uniform(-130, 152); hy = random.uniform(162, 280)
    if eval_library_rear_hill(hx, hy) > 0.65:
        sp = random.choices(["pine", "plane2", "plane", "purple_plum", "bush"], weights=[26, 24, 18, 10, 22])[0]
        add_plant(hx, hy, sp, 1.6 if sp == "bush" else 2.9, random.uniform(.78, 1.25))

for _ in range(3400):
    mx = random.uniform(-1120, -175); my = random.uniform(92, 760)
    if eval_dorm_phase1_mountain(mx, my) > 1.8:
        sp = random.choices(["pine", "plane2", "plane", "bush"], weights=[42, 26, 18, 14])[0]
        add_plant(mx, my, sp, 2.2 if sp == "bush" else 4.4, random.uniform(.88, 1.55), allow_outside=True)

for _ in range(620):
    ex = random.uniform(178, 488); ey = random.uniform(-254, -58)
    if eval_campus_east_hill(ex, ey) > 0.45:
        sp = random.choices(["pine", "plane2", "bush", "poplar"], weights=[25, 25, 36, 14])[0]
        add_plant(ex, ey, sp, 1.8 if sp == "bush" else 3.6, random.uniform(.75, 1.22))

for _ in range(1600):
    ex = random.uniform(515, 1020); ey = random.uniform(-300, 520)
    if eval_campus_east_hill(ex, ey) > 2.0:
        sp = random.choices(["pine", "plane2", "plane", "bush"], weights=[38, 28, 20, 14])[0]
        add_plant(ex, ey, sp, 2.4 if sp == "bush" else 4.6, random.uniform(.85, 1.48), allow_outside=True)

# 6. Avenue Street Trees & Streetlamps
lamps = []
for name, pt, w in roads:
    if name.startswith("OSM") and w > 10:
        continue
    line = LineString(pt)
    for side in [-1, 1]:
        for m in range(6, int(line.length), 10):
            a = line.interpolate(m); b = line.interpolate(min(line.length, m + .1))
            vx = (b.x - a.x) * 10; vy = (b.y - a.y) * 10
            norm = math.hypot(vx, vy)
            if norm < 1e-4:
                continue
            vx /= norm; vy /= norm
            x = a.x - side * vy * (w / 2 + 4.25)
            y = a.y + side * vx * (w / 2 + 4.25)
            if "秋实" in name or "南门" in name:
                species = "pear" if m % 20 == 6 else "plane"
            elif "慎思西" in name or "励志" in name:
                species = "purple_plum" if m % 30 == 6 else random.choice(["plane", "plane2"])
            else:
                species = random.choice(["plane", "plane", "plane2", "poplar"])
            add_plant(x + random.uniform(-.35, .35), y + random.uniform(-.35, .35), species, 2.8, random.uniform(.80, 1.22))
            lx, ly = x + vy * 1.8, y - vx * 1.8
            if m % 30 == 6 and side == 1 and not obstacles.contains(Point(lx, ly)) and not pave.contains(Point(lx, ly)):
                lamps.append([round(lx, 2), round(ly, 2), round(get_terrain_z(lx, ly), 2)])

for qy in range(12, 182, 11):
    sp = "purple_plum" if qy % 22 == 12 else "pine"
    plants[sp].append([-194.5, float(qy), round(random.uniform(0.84, 1.05), 3), 0.0])

for y in range(-182, -10, 22):
    for x in [-33, 43]:
        for v in [-4, 4]:
            plants["plane2"].append([x, float(y + v), round(random.uniform(0.85, 0.98), 3), 0.0])

for i in range(4200):
    x = random.uniform(-800, 750); y = random.uniform(-258, 585)
    if (170 < x < 495 and -265 < y < -50) or (-138 < x < 162 and 158 < y < 288) or (175 < x < 315 and 12 < y < 145):
        continue
    if i < 2200:
        add_plant(x, y, random.choice(["plane2", "pine", "plane", "poplar"]), random.uniform(3.4, 5.2), random.uniform(.68, 1.28))
    else:
        add_plant(x, y, random.choice(["bush", "bush", "azalea"]), 1.0, random.uniform(.65, 1.40))

print("Campus & Mountain Plants Total:", sum(len(v) for v in plants.values()))

base_ground = camp.buffer(2).difference(union(L))
buffer_ground = rect(0, 120, 2460, 1760).difference(camp.buffer(2))

# =============================================================================
# SHARED-BICYCLE 1:1 GRAND CAMPUS TOUR ROUTE (Starts OUTSIDE Main South Gate!)
# =============================================================================
grand_tour_route = [
    [18.0, -284.0],   # Outside Main South Gate on entrance plaza!
    [18.0, -232.0],   # Passing through ① 学校正大门 vehicular portal!
    [22.0, -214.0],   # Inside South Gate plaza (past 橘猫 at plaza edge!)
    [52.0, -188.0],   # Turning onto 至善路 north
    [53.0, -108.0],   # Passing ③ 行政楼 West Forecourt!
    [53.0, -12.0],    # Approaching 图书馆前广场
    [12.0, 18.0],     # In front of ③ 淮北师范大学图书馆 grand staircase (past 三花猫!)
    [-42.0, 6.0],     # Turning west onto 励志路
    [-172.0, -4.0],   # Approaching ④ 绿思湖折桥 north-east entrance (past 奶牛猫!)
    [-202.0, -4.0],   # Along 绿思湖 north-east road
    [-203.0, -68.0],  # South along 求真路/慎思西路
    [-333.0, -97.0],  # Turning onto 慎思西路 west past 第一运动场
    [-333.0, -134.0],
    [-509.0, -134.0], # Passing 校友纪念林 / 秋实路 intersection
    [-648.0, -134.0], # Passing ⑤ 一期食堂（岸香餐厅） north colonnade!
    [-706.0, -134.0], # Turning south into 一期生活服务街（超市 / 医务室 / 澡堂 + 狸花猫 & ⑦ 西侧山体背景！）
    [-706.0, -210.0],
    [-706.0, -237.0], # Onto 博学路西段 heading east toward ② 西南门
    [-509.0, -238.0], # Turning south at ② 西南门 throat!
    [-509.0, -264.0], # Showcasing ② 西南门（仅门卫室与闸机，无校名牌匾）
    [-509.0, -134.0], # Heading north up 秋实路 straight vista
    [-333.0, -134.0],
    [-333.0, 118.0],  # North along 润辉路 / 海川路 past 3 basketball parcels & 菜鸟驿站
    [-185.5, 152.0],  # East along 笃行路 south of Library_Rear_Hill
    [68.0, 152.0],
    [168.0, 150.0],   # Entering ⑥ 二期建筑群（红顶幼儿园、第二运动场、工科楼、二期食堂、高层公寓）
    [176.0, 276.0],   # Passing 红顶幼儿园 & 第二运动场西看台
    [203.0, 355.0],
    [358.0, 388.0],   # Approaching 二期食堂 & 二期高层公寓群
    [455.0, 340.0],
]

out_geo = dict(
    B=B,
    L=[list(l.exterior.coords) for l in L],
    bound=bound,
    osm=osm,
    outline=linepaths(camp.boundary),
    perimeter_fence=perimeter_fence_lines,
    roads=roads,
    fields=fields,
    stadium_flagpoles=stadium_flagpoles,
    court_zones=court_zones,
    kinder_play=[98, 254, 36, 18],
    asphalt=coords(pave),
    garden=coords(garden),
    sidewalk=coords(paths.difference(pave).difference(garden)),
    base=coords(base_ground),
    skirt=coords(buffer_ground),
    hills=dict(
        West_Mountain=hill_west,
        Library_Rear_Hill=hill_library,
        Dormitory_Phase1_Mountain=hill_dorm_p1,
        Campus_East_Hill_Inner=hill_east_se,
        Campus_East_Hill_Outer=hill_east_outer,
    ),
    west_rock_outcrops=west_rock_outcrops,
    plants=plants,
    lamps=lamps,
    flower_sea=flower_sea_rect,
    grand_tour_route=grand_tour_route,
    collisions=clash,
    components=comps,
)
json.dump(out_geo, open("geo_v5.json", "w", encoding="utf8"), ensure_ascii=False)
print("Saved geo_v5.json successfully!")
