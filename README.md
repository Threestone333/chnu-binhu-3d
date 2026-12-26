# 淮北师范大学滨湖校区 · 1:1 三维数字孪生与四季航拍工程

> 基于 Blender 5.3 + Cycles RTX 3060 Ti `OPTIX` 离线渲染与 Three.js 轻量化 WebGL 实时引擎打造的**淮北师范大学滨湖校区（CHU Binhu Campus）1:1 精度三维数字孪生项目**。

[![在线逛校园](https://img.shields.io/badge/🌐_在线逛校园-GitHub_Pages-f59e0b?style=for-the-badge)](https://threestone333.github.io/chnu-binhu-3d/web/)
[![2K 航拍成片](https://img.shields.io/badge/🎬_2K_电影级航拍-GitHub_Releases-ea580c?style=for-the-badge)](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v1.0)

---

## 🌐 在线 3D 校园漫游小游戏（无需安装，浏览器即开即玩）

- **在线三维校园入口**：👉 **[https://threestone333.github.io/chnu-binhu-3d/web/](https://threestone333.github.io/chnu-binhu-3d/web/)**
- **核心交互特性**：
  - 基于 Draco 压缩与全套 PBR 材质贴图导出的轻量化校园模型（`web/assets/campus_light.glb`，约 23.15 MiB / 24.27 MB），本地化打包 Three.js `r179` 依赖，支持 `ACESFilmicToneMapping`、`PCFSoftShadowMap`（`2048×2048` 太阳阴影）及 `PMREM` 玻璃/湖面反射。
  - **完整导出逐项核对**：源 `.blend` 的 345 个可见几何对象（265 个网格 + 80 个 3D 立体字）按名称逐一存在于 GLB 中；80 个立体字已转为网格。GLB 共 385 个节点：365 个场景根节点（345 个源对象 + 20 个几何节点植被实例模板）加上 20 个 GPU 实例化枝叶子节点；20 个 `EXT_mesh_gpu_instancing` 批次承载 14,606 个树干/树冠实例（7,303 株树），不是删减后的白模。
  - **三种游览模式一键切换**：
    - `🛸 自由视角（Orbit）`：鼠标拖拽环绕、滚轮缩放、点击地面平滑跳转。
    - `🚶 步行游览（Walk）`：`WASD` / 方向键贴地漫步（带地面高度贴合）、鼠标拖拽环顾四周。
    - `🚲 骑车游览（Bike）`：生成校园自行车模型（带车轮转动与左右转弯压弯倾斜感），快速沿明德广场、绿思湖和二期道路环校骑行。
  - **校园小猫咪互动彩蛋**：明德广场、图书馆阶梯旁、绿思湖日新亭旁、宿舍小水房附近分布 4 只风格化小猫咪，点击触发跳跃与气泡对话；支持底部「🐱 找小猫」一键寻猫。
  - **点击建筑弹出介绍卡片**：点击任意建筑高亮反馈并弹出半透明毛玻璃介绍卡片（含「骑车去这里」/「传送到门口」），覆盖正大门、图书馆、明德中央广场、行政楼、绿思湖与日新亭、一期田径场与篮球场、1-9栋宿舍与小水房、西南教学楼群、二期红顶幼儿园与高层公寓。
  - **实时四季光影切换**：右上角一键切换 **🌸 春·晨光 / ☀️ 夏·晴朗 / 🍂 秋·夕阳 / ❄️ 冬·微雾**。

---

## 📸 四季实景渲染效果一览

| 🌸 春日 · 正大门 H 型双塔与立体校徽 | ☀️ 夏日 · 绿思湖折桥与六角红顶日新亭 |
| :---: | :---: |
| ![春日正大门](docs/images/01_south_gate_spring.jpg) | ![夏日绿思湖](docs/images/02_green_lake_summer.jpg) |

| 🍂 秋日 · 黄金时刻暖色夕阳与湖光倒影 | ❄️ 冬日 · 黄昏覆雪与行政楼/图书馆远景 |
| :---: | :---: |
| ![秋日黄金时刻](docs/images/03_library_sunset_autumn.jpg) | ![冬日黄昏覆雪](docs/images/04_campus_dusk_winter.jpg) |

<details>
<summary>🏛️ 查看更多：图书馆与西向红砖四坡顶行政楼全景</summary>

![图书馆与行政楼](docs/images/05_library_and_admin.jpg)

</details>

### 🖥️ 浏览器 WebGL 实机截图（同一正大门机位）

| 🌸 春 · 晨光 | 🍂 秋 · 黄金夕阳 |
| :---: | :---: |
| ![浏览器春景](docs/images/06_browser_spring_gate.jpg) | ![浏览器秋景](docs/images/07_browser_autumn_gate.jpg) |

> 以上两张由 Three.js 网页在 Chrome 1440×900 下真实渲染并截取（非 Blender 离线图）。

---

## 🏛️ 1:1 实景还原亮点清单

本项目以实测校园路网与建筑体块为基准，对滨湖校区标志性细节进行逐项 1:1 校验与还原：

- **① 正大门（南主入口）**：精准还原**左侧 H 型双塔门楼**与 `1024×1024` 高清立体校徽、右侧花岗岩校名墙，以及门前外广场与内部对称交汇路网。
- **② 图书馆与行政楼核心区**：BH001 图书馆七开间壁柱立面、南主入口四柱对联雨棚与 38 级花岗岩大阶梯、明德广场与西向红砖四坡顶行政楼。
- **③ 绿思湖景区**：严格还原**九曲折桥与六角红顶日新亭**（无多余直桥与南岸亭），搭配湖岸植物群落与实时水面反射。
- **④ 全校 101 条单连通道路与围栏**：完整贯通全校 101 条主干道与支路网络（含斜向海川路与最外围完整校园围栏）。
- **⑤ 一期生活区细节**：7-8-9 号宿舍楼通道与对面**小水房**、一期食堂及澡堂/医务室/超市清晰 3D 立体标识、菜鸟驿站与图书馆后山坡。
- **⑥ 二期建筑群与地形校验**：红顶幼儿园、合院二期食堂、蓝色跑道与平顶高层公寓群；西侧真实山体与裸岩山林（无虚假西湖）。
- **⑦ 严格实景约束**：**全校彻底零长椅**；**西南门仅保留门卫室与闸机（无校名）**。

---

## 🎬 离线 2K 电影级航拍渲染参数

本项目离线航拍成片采用 Blender 5.3.1 + Cycles GPU 管线渲染：

| 参数项 | 配置详情 |
| :--- | :--- |
| **渲染引擎与硬件** | Cycles · NVIDIA GeForce **RTX 3060 Ti (`OPTIX`)** 独占加速 |
| **分辨率与帧率** | **2560 × 1440 (2K QHD)** @ **30 fps**（600 帧，20.0 秒） |
| **采样与降噪** | `Persistent Data` + `Adaptive Sampling`（56 samples，阈值 `0.028`）+ `OPTIX` GPU AI Denoiser (`RGB_ALBEDO_NORMAL`) |
| **无人机运镜** | **$C^2$ 连续 Clamped Cubic B-Spline** 慢速航拍轨迹（正大门中轴穿行 → 明德广场/行政楼 → 绿思湖折桥/日新亭 → 宿舍与小水房 → 图书馆 165° 大弧环绕高潮 → 二期建筑群与冬日黄昏全景） |
| **四季光影过渡** | 连续 Bézier 曲线插值太阳仰角/方位角、大气色温与四季专属植被/积雪图层 |

---

## 📦 附件下载（GitHub Releases）

由于 2K 高清航拍视频与完整 Blender 工程体积较大，已统一托管于 **[GitHub Releases `v1.0`](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v1.0)**：

- 🎬 **2K 电影级四季航拍成片**：[`campus_drone_final.mp4`](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v1.0)（2560×1440 @ 30fps H.264）
- 🧱 **完整 Blender 1:1 工程文件**：[`campus_v5_1to1.blend.zip`](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v1.0)（含完整建模与四季材质节点）

---

## 📁 仓库目录结构

```text
chnu-binhu-3d/
├── index.html                    # 根入口自动跳转至 ./web/
├── README.md                     # 项目说明文档
├── docs/
│   ├── images/                   # 四季实景渲染图 + 浏览器实机截图
│   │   ├── 01_south_gate_spring.jpg
│   │   ├── 02_green_lake_summer.jpg
│   │   ├── 03_library_sunset_autumn.jpg
│   │   ├── 04_campus_dusk_winter.jpg
│   │   ├── 05_library_and_admin.jpg
│   │   ├── 06_browser_spring_gate.jpg
│   │   └── 07_browser_autumn_gate.jpg
│   └── qa/                       # 浏览器真机自检报告与像素审计
│       ├── browser-qa-report.json
│       └── pixel_audit.json
├── web/
│   ├── index.html                # Three.js 轻量化交互单页应用
│   └── assets/
│       └── campus_light.glb      # Draco 压缩网页端三维校园模型
└── scripts/
    ├── geo_v5.py                 # 1:1 校园地形、道路与建筑坐标定义
    ├── scene_parts_v5.py         # 核心建筑与地标部件参数化建模
    ├── build_v5_mcp.py           # 主场景组装、四季光影与 B-Spline 运镜脚本
    ├── render_v5_drone_final.py  # RTX 3060 Ti OPTIX 2K 离线渲染脚本
    └── export_web_glb_v5.py      # 轻量化 Draco GLB 网页端导出脚本
```

---

## 🛠️ 本地运行网页端

```bash
git clone https://github.com/Threestone333/chnu-binhu-3d.git
cd chnu-binhu-3d
python -m http.server 8080
# 浏览器打开 http://localhost:8080/web/
```

---

## ✅ 浏览器真机自检（2026-12-26）

- **环境**：Google Chrome（headless）、1440×900、本地 HTTP 静态服务；真实 WebGL2 / ACES / 2048² 太阳阴影渲染，不是 `file://` 截图或仅静态检查。
- **51 / 51 项通过**：模型节点计数、四季光影与植被层、10 个地标卡片、9 个真实建筑射线点击（明德广场为可行走地面，卡片由广场标签验证）、3 种模式切换、步行 WASD/Shift/环视、骑行加速/转向压弯、4 只猫寻猫 tour 与真实点击；控制台 0 error、页面 JS 0 error、请求失败 0、45 个 HTTP 响应全部 200。
- **37 张过程截图**均通过像素完整性检测（1440×900、非空屏）；同一机位中央场景春/夏/秋/冬差异显著，秋季画面 R−B 明显偏暖。
- **自检中定位并修复**：地标关键词误匹配（点击一栋楼却弹正大门卡片）、猫咪 tour 时走出画面且气泡不跟身、冬季 GPU 实例化阔叶树冠未隐藏（修复后春/夏/秋各 7 个阔叶树冠批次可见，冬季 0）。
- **证据文件**：[浏览器真机自检 JSON](docs/qa/browser-qa-report.json) · [截图像素审计 JSON](docs/qa/pixel_audit.json)
