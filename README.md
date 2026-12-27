<div align="center">

[![Opening front view of CHNU Binhu Campus — H-shaped gate towers, Mingde Plaza, and the library](docs/images/hero_front.jpg)](https://threestone333.github.io/chnu-binhu-3d/web/)

# CHNU Binhu 3D

**淮北师范大学滨湖校区三维重建项目**

A Realistic 3D Reconstruction of CHNU Binhu Campus — An Open-source 3D Campus Visualization Project.

[![Stars](https://img.shields.io/github/stars/Threestone333/chnu-binhu-3d?style=flat-square&label=Stars&labelColor=202a3a&color=4c6ef5)](https://github.com/Threestone333/chnu-binhu-3d) [![Forks](https://img.shields.io/github/forks/Threestone333/chnu-binhu-3d?style=flat-square&label=Forks&labelColor=202a3a&color=5c7cfa)](https://github.com/Threestone333/chnu-binhu-3d/forks) [![Issues](https://img.shields.io/github/issues/Threestone333/chnu-binhu-3d?style=flat-square&label=Issues&labelColor=202a3a&color=3b5bdb)](https://github.com/Threestone333/chnu-binhu-3d/issues) [![Last Commit](https://img.shields.io/github/last-commit/Threestone333/chnu-binhu-3d?style=flat-square&label=Last%20Commit&labelColor=202a3a&color=4c6ef5)](https://github.com/Threestone333/chnu-binhu-3d/commits/main)

![Blender](https://img.shields.io/badge/Blender-3D%20pipeline-E87D0D?style=flat-square&labelColor=202a3a) ![Three.js](https://img.shields.io/badge/Three.js-real--time%20web-000000?style=flat-square&labelColor=202a3a) ![WebGL](https://img.shields.io/badge/WebGL-browser%203D-8b1a1a?style=flat-square&labelColor=202a3a) ![glTF and GLB](https://img.shields.io/badge/glTF%2FGLB-Draco%20assets-2b8a3e?style=flat-square&labelColor=202a3a)

[Explore the 3D campus](https://threestone333.github.io/chnu-binhu-3d/web/) · [Watch the v2.0 film](https://threestone333.github.io/chnu-binhu-3d/web/#promo) · [Download v2.0](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v2.0)

</div>

## About

**English** — CHNU Binhu 3D is an independent visual reconstruction of Huaibei Normal University's Binhu Campus. Using Blender for 3D modeling and offline rendering, and Three.js for the browser experience, it brings together the campus architecture, roads, landscape, and spatial layout. The packed Blender project and the four-season film are published for reference, learning, and further development.

**中文** — 本项目使用 Blender 与 Three.js，对淮北师范大学滨湖校区的建筑、道路、景观及空间布局进行三维视觉还原。仓库公开工程、模型、示范网页与宣传片，供学习、参考和二次开发；成果为基于公开资料与参考图的近似重现，并非测绘级模型。

## Showcase

### A. Cinematic Campus Showcase · 四季宣传片

[![Winter night at the library across Mingde Plaza — click to watch the film](web/assets/promo_v7_poster.jpg)](https://threestone333.github.io/chnu-binhu-3d/web/#promo)

*Winter night at the library — the closing front view and the web player poster. Click the image to watch the film.*

The **v2.0** master is a 30-second, 2560×1440 four-season film at 30 fps (900 frames). It moves from the south gate on a spring morning through the summer athletics ground and autumn canopy, then closes on the snow-covered Mingde Plaza and the illuminated library facade.

**中文简介** — v2.0 为 30 秒、2560×1440、30 fps 的四季宣传片：从春日校门出发，掠过夏日田径场与秋日金色林带，最后在冬夜暖灯映照的明德广场与图书馆主立面前收束。

| v2.0 Release asset | Format | Size |
| --- | --- | --- |
| [**campus_drone_v7_promo_2k.mp4**](https://github.com/Threestone333/chnu-binhu-3d/releases/download/v2.0/campus_drone_v7_promo_2k.mp4) | 2K master · H.264 MP4 · 2560×1440 · 30 fps | ~132.9 MiB |
| [**campus_cloud_packed.blend**](https://github.com/Threestone333/chnu-binhu-3d/releases/download/v2.0/campus_cloud_packed.blend) | Blender complete project · textures and fonts packed | ~41.0 MiB |

All textures and fonts are embedded in `campus_cloud_packed.blend`: download it and open it directly in Blender, with no external texture or font files to relink. The project is also available from the [v2.0 Release page](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v2.0).

工程文件已内嵌全部贴图与字体，下载后用 Blender 直接打开即可使用，无需另行寻找外部素材。

**Four seasons · 四季**

| Spring · morning on the central axis | Summer · campus athletics |
| :---: | :---: |
| ![Spring morning — Mingde Plaza leading to the library](docs/images/season_spring_plaza.jpg) | ![Summer — the red-track athletics ground and surrounding teaching buildings](docs/images/season_summer_stadium.jpg) |
| **春 · 晨光入校** — 明德广场中轴线正对图书馆主楼 | **夏 · 活力校园** — 环绕红色田径场与周边教学区 |

| Autumn · golden canopy | Winter · snow over Mingde Plaza |
| :---: | :---: |
| ![Autumn — golden-orange trees around the library grounds](docs/images/season_autumn_golden_trees.jpg) | ![Winter — snow-covered Mingde Plaza facing the library](docs/images/season_winter_snow.jpg) |
| **秋 · 金色林带** — 层叠的金橙色树冠环绕图书馆周边 | **冬 · 雪后晴日** — 雪覆明德广场，正对图书馆主立面 |

### B. 3D Campus Visualization

Selected renders from the repository — from the aerial campus view to the library, teaching quarters, athletics ground, and Green Lake.

以下为仓库中的真实渲染画面：校园鸟瞰、图书馆与明德广场、绿思湖，以及主要教学区与田径场。

| Campus overview · summer | Library, Mingde Plaza & administration building |
| :---: | :---: |
| ![Aerial view across teaching and residential buildings, with the athletics ground at left](docs/images/aerial_summer_campus.jpg) | ![Front view of the library, administration building, and Mingde Plaza](docs/images/05_library_and_admin.jpg) |
| **Campus overview** — teaching and residential quarters, with the athletics ground at left. | **Library & Mingde Plaza** — the library at the head of the central plaza. |

| Green Lake & zigzag bridge · summer | South gate approach · spring |
| :---: | :---: |
| ![Green Lake and its zigzag bridge amid trees and teaching buildings](docs/images/02_green_lake_summer.jpg) | ![Spring view across Mingde Plaza toward the library](docs/images/01_south_gate_spring.jpg) |
| **Green Lake** — the lake, zigzag bridge, and waterfront planting. | **Central axis in spring** — the approach through the campus foreground. |

### C. Interactive Web Experience

[![Screenshot of the interactive 3D campus in the browser](docs/images/06_browser_spring_gate.jpg)](https://threestone333.github.io/chnu-binhu-3d/web/)

**[Open the live 3D campus →](https://threestone333.github.io/chnu-binhu-3d/web/)**

Explore the campus directly in a WebGL-capable browser. Current capabilities include:

可直接在支持 WebGL 的浏览器中漫游校园，当前可用功能如下：

- **Free-orbit view**, **first-person walking**, and **campus cycling**
- **Building picking** with landmark information cards
- **Four-season switching** — spring morning, clear summer, autumn sunset, and snowy winter
- Locally hosted Three.js modules and a Draco-compressed campus model

网页版目前仍在打磨阶段，实际观感、性能与交互细节会与离线宣传片有所差异。

## Features

| 3D Modeling | Real-time Visualization | Interactive Experience |
| --- | --- | --- |
| Blender-built campus scene | Three.js + WebGL in the browser | Free-orbit view |
| Buildings, roads, plazas, lakes, and planting | Draco-compressed campus GLB | First-person walking |
| Four-season lighting and material look | Seasonal lighting presets | Campus cycling |
| Offline animation and cinematic rendering | Locally bundled runtime libraries | Building picking & four-season switching |

**中文概览** — 建模侧覆盖建筑、道路、广场、湖泊、绿化、四季光照与离线动画；实时侧使用 Three.js、WebGL、Draco 压缩模型和本地依赖；交互侧提供自由视角、第一人称漫游、自行车骑行、建筑拾取与四季切换。

## Technology Stack

```text
Blender → GLB / glTF (Draco) → Three.js → WebGL → Browser
```

Blender handles modeling and offline rendering. The web campus is exported to glTF/GLB, compressed with Draco, loaded through Three.js, and rendered in the browser with WebGL. The page uses locally bundled libraries from `web/libs/`.

**中文说明** — Blender 负责建模、材质与离线渲染；网页模型经 glTF/GLB 导出与 Draco 几何压缩后，由 Three.js 和 WebGL 在浏览器中实时呈现。

## Project Structure

```text
chnu-binhu-3d/
├── .gitignore
├── index.html
├── README.md
├── docs/
│   ├── images/
│   │   ├── 01_south_gate_spring.jpg
│   │   ├── 02_green_lake_summer.jpg
│   │   ├── 03_library_sunset_autumn.jpg
│   │   ├── 04_campus_dusk_winter.jpg
│   │   ├── 05_library_and_admin.jpg
│   │   ├── 06_browser_spring_gate.jpg
│   │   ├── 07_browser_autumn_gate.jpg
│   │   ├── aerial_summer_campus.jpg
│   │   ├── hero_front.jpg
│   │   ├── season_autumn_golden_trees.jpg
│   │   ├── season_spring_plaza.jpg
│   │   ├── season_summer_stadium.jpg
│   │   ├── season_winter_snow.jpg
│   │   └── social_preview.jpg
│   └── qa/
│       ├── browser-qa-report.json
│       └── pixel_audit.json
├── scripts/                             # Blender modeling, export & render scripts
│   ├── _encode_v5_mp4_helper.py
│   ├── build_v5_mcp.py
│   ├── cats_and_cyclist_v5.py
│   ├── export_web_glb_v5.py
│   ├── geo_v5.py
│   ├── render_v4_verification_and_export.py
│   ├── render_v5_drone_final.py
│   ├── render_v6_drone_final.py
│   └── scene_parts_v5.py
└── web/
    ├── favicon.svg
    ├── index.html
    ├── campus_drone_v7_promo_web.mp4
    ├── assets/
    │   ├── campus_light.glb
    │   └── promo_v7_poster.jpg
    └── libs/
        ├── BufferGeometryUtils.js
        ├── DRACOLoader.js
        ├── GLTFLoader.js
        ├── OrbitControls.js
        ├── RoomEnvironment.js
        ├── three.core.min.js
        ├── three.module.min.js
        └── draco/
            ├── draco_decoder.js
            ├── draco_decoder.wasm
            └── draco_wasm_wrapper.js
```

## Quick Start

### Visitors · 普通用户

- **Explore online · 在线体验：** [threestone333.github.io/chnu-binhu-3d/web/](https://threestone333.github.io/chnu-binhu-3d/web/)
- **Watch the film · 观看宣传片：** use the [web player](https://threestone333.github.io/chnu-binhu-3d/web/#promo), or download the [2K master direct from v2.0](https://github.com/Threestone333/chnu-binhu-3d/releases/download/v2.0/campus_drone_v7_promo_2k.mp4).
- **Open the source project in Blender · 下载 Blender 工程：** download [campus_cloud_packed.blend](https://github.com/Threestone333/chnu-binhu-3d/releases/download/v2.0/campus_cloud_packed.blend) from the [v2.0 Release](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v2.0). All textures and fonts are embedded, so the file can be opened directly in Blender.

### Developers · 开发者

```bash
git clone https://github.com/Threestone333/chnu-binhu-3d.git
cd chnu-binhu-3d
python -m http.server 8080
```

Open [http://localhost:8080/web/](http://localhost:8080/web/) in a WebGL-capable browser. Serve the folder through a local HTTP server rather than opening `web/index.html` directly from disk, so that the browser can load the local modules and model assets.

在仓库根目录启动本地 HTTP 服务后访问 `http://localhost:8080/web/`；不要直接双击 `web/index.html`，否则浏览器可能无法加载本地模块与模型资源。

## 3D Assets & Reusability

工程、模型与视频均可从本仓库或 v2.0 Release 获取；请先阅读下方分项授权状态，再决定使用方式。

| Asset | How to obtain | Use and compatibility |
| --- | --- | --- |
| **Packed Blender project** — `campus_cloud_packed.blend` | [v2.0 Release](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v2.0) · ~41.0 MiB | Open directly in Blender for editing and rendering. Textures and fonts are packed inside the file. |
| **Web-optimized model** — `campus_light.glb` | Included in this repository at [`web/assets/campus_light.glb`](web/assets/campus_light.glb) | glTF 2.0 binary with Draco geometry compression. Import it into Blender or another glTF 2.0-compatible application; the web page loads it with Three.js GLTFLoader / DRACOLoader. |
| **2K cinematic film** — `campus_drone_v7_promo_2k.mp4` | [v2.0 Release](https://github.com/Threestone333/chnu-binhu-3d/releases/tag/v2.0) · ~132.9 MiB | 2560×1440, 30 fps, 30-second H.264 MP4 for playback and review. |

### Licensing · 授权说明

No `LICENSE` file has been published. The repository is publicly viewable, but that does not by itself grant reuse or commercial rights. Licensing is separated by material:

| Material | Current status |
| --- | --- |
| **Source code** — `scripts/`, `web/index.html`, page styles, and project logic | License not yet finalized. **待确认（未授予商业使用许可）**. |
| **3D models** — `campus_cloud_packed.blend`, `web/assets/campus_light.glb` | License not yet finalized. **待确认（未授予商业使用许可）**. |
| **Video and rendered images** — the v2.0 master, screenshots, posters, and render stills | License not yet finalized. **待确认（未授予商业使用许可）**. |
| **Texture and font assets** — including those embedded in the `.blend` and encoded in the GLB | Original asset terms not separately documented. **待确认（未授予商业使用许可）**. |
| **Third-party libraries** — `web/libs/` | Retain their upstream licenses: Three.js and its bundled addons are MIT; the Draco decoder is Apache-2.0 (Google Draco). See the notices in those files and the upstream projects. |

Blender is a separate open-source application used as a tool and is not bundled in this repository. Please obtain explicit permission before reusing, redistributing, or commercially using project-specific assets.

## Accuracy & Limitations

This is an approximate visual reconstruction based on public information and reference imagery. Building proportions, signage, interiors, vegetation, lighting, and small details may differ from the real campus. It is not a surveying-grade or authoritative dataset and should not be used for engineering measurement. Further refinement is planned.

本项目是基于公开资料与参考图的近似视觉还原，并非测绘级模型，不应作为工程测量、校园资产登记或权威地理数据的依据。建筑比例、标识、内部空间、植被与光影等细节仍有待进一步优化。

This is an independent project and is not an official publication of Huaibei Normal University. 本项目为独立开发，不代表学校官方。

## Roadmap

- [ ] Improve page loading performance and compatibility with low-spec devices · 优化网页加载性能与低配设备兼容性
- [ ] Refine building details and facade accuracy · 补充建筑细节与立面还原精度
- [ ] Add secondary-development documentation · 完善二次开发文档
- [ ] Confirm and publish code and asset licensing terms · 完善代码与素材授权说明

## Contributing

Feedback and contributions are welcome.

- Open an [Issue](https://github.com/Threestone333/chnu-binhu-3d/issues) if a building is restored inaccurately, a web feature is not working, or the documentation could be clearer.
- Submit a [Pull Request](https://github.com/Threestone333/chnu-binhu-3d/pulls) for improvements. For visual changes, include a short description and screenshots.
- Keep large binary additions out of Git history; use Releases for distributable media.

欢迎提交 Issue 或 Pull Request，反馈建筑还原问题、报告网页体验问题，或帮助改进文档与实现。

## License & Credits

**License.** No project-wide license has been published yet. All original material categories listed under [3D Assets & Reusability](#3d-assets--reusability) remain **待确认（未授予商业使用许可）** until explicit terms are published. Third-party components retain their own licenses.

**Credits.** [Blender](https://docs.blender.org/) for 3D modeling and offline rendering; [Three.js](https://threejs.org/) for real-time browser 3D; [Google Draco](https://github.com/google/draco) for geometry compression; [Shields.io](https://shields.io/) for repository badges. This project is not affiliated with or endorsed by these projects or Huaibei Normal University.

**Author.** [Threestone333](https://github.com/Threestone333) · [chnu-binhu-3d](https://github.com/Threestone333/chnu-binhu-3d)
