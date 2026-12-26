"""
render_v6_drone_final.py - Detached Offline 2560x1440 @ 30fps (30.0s = 900 frames) Cycles RTX 3060 Ti OPTIX Renderer
Strictly enforces:
  - NVIDIA GeForce RTX 3060 Ti `OPTIX` backend ONLY (CPU & Intel iGPU explicitly disabled)
  - Cycles `Persistent Data = True` + `Adaptive Sampling = True` (56 samples in 48..64, threshold 0.025) + `OPTIX` GPU AI Denoiser (`RGB_ALBEDO_NORMAL`)
  - AgX cinematic color management + Compositor Fog Glow & atmospheric mist + Nishita Sky & Volume Scatter
  - Resumable 2560x1440 PNG sequence: scene frames 101..1000 -> `_frames_v6_1440p_png/frame_0001.png .. frame_0900.png`
  - Auto-assembles 2560x1440 @ 30 fps H.264 MP4 to:
      1. <project>/result/campus_drone_v6_final.mp4 (./result/campus_drone_v6_final.mp4 from project dir)
      2. <Binhu_v2>/result/campus_drone_v6_final.mp4
      3. <Binhu_v2>/result/video/campus_drone_v6_final.mp4
"""
from pathlib import Path
import bpy, _cycles, sys, os, time, json, shutil, subprocess, threading, datetime

SCRIPTS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPTS_DIR.parent
RESULT_DIR = PROJECT_DIR.parent
PNG_DIR = SCRIPTS_DIR / '_frames_v6_1440p_png'
PNG_DIR.mkdir(parents=True, exist_ok=True)

PROGRESS_JSON = SCRIPTS_DIR / 'render_v6_progress.json'
BLENDER_EXE = Path(sys.executable).resolve().parents[2] / 'blender.exe'
if not BLENDER_EXE.exists():
    BLENDER_EXE = Path(os.environ.get('BLENDER_EXE', 'blender'))

OUT_MP4_PROJECT_REL = PROJECT_DIR / 'result' / 'campus_drone_v6_final.mp4'
OUT_MP4_RESULT_ROOT = RESULT_DIR / 'campus_drone_v6_final.mp4'
OUT_MP4_VIDEO_DIR   = RESULT_DIR / 'video' / 'campus_drone_v6_final.mp4'
for p in (OUT_MP4_PROJECT_REL, OUT_MP4_RESULT_ROOT, OUT_MP4_VIDEO_DIR):
    p.parent.mkdir(parents=True, exist_ok=True)

s = bpy.context.scene

# 1. Strictly Lock Cycles to NVIDIA GeForce RTX 3060 Ti `OPTIX` ONLY (Disable CPU & Intel iGPU!)
s.render.engine = 'CYCLES'
s.cycles.device = 'GPU'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
if hasattr(prefs, 'refresh_devices'):
    prefs.refresh_devices()
else:
    prefs.get_devices()

found_3060_optix = False
device_snapshot = []
for d in prefs.devices:
    is_target = (d.type == 'OPTIX' and 'RTX 3060 Ti' in d.name and 'Intel' not in d.name)
    d.use = bool(is_target)
    if is_target:
        found_3060_optix = True
    device_snapshot.append((d.type, d.name, bool(d.use)))

assert found_3060_optix, f"RTX 3060 Ti OPTIX device not found! Devices: {device_snapshot}"
enabled_devs = [d for d in prefs.devices if d.use]
assert len(enabled_devs) == 1 and enabled_devs[0].type == 'OPTIX' and 'RTX 3060 Ti' in enabled_devs[0].name, device_snapshot
assert _cycles.set_device_override('OPTIX') is not False

# 2. Enforce 2560x1440 @ 30fps (900 frames = 30.0s) + Persistent Data + Adaptive Sampling + OPTIX GPU Denoiser + AgX
CAM_NAME = '00 慢速无人机四季航拍主相机 · Drone_V6_Cam'
assert CAM_NAME in bpy.data.objects, f"Camera {CAM_NAME} missing from blend file!"
s.camera = bpy.data.objects[CAM_NAME]

FRAME_START = 101
FRAME_END = 1000
TOTAL_FRAMES = FRAME_END - FRAME_START + 1  # 900 frames = 30.0s @ 30fps

s.render.fps = 30
s.render.fps_base = 1.0
s.frame_start = FRAME_START
s.frame_end = FRAME_END
s.render.resolution_x = 2560
s.render.resolution_y = 1440
s.render.resolution_percentage = 100
s.render.use_persistent_data = True
s.render.use_sequencer = False

s.render.image_settings.media_type = 'IMAGE'
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = '8'
s.render.image_settings.compression = 15

s.cycles.samples = 56
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.025
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPTIX'
if hasattr(s.cycles, 'denoising_use_gpu'):
    s.cycles.denoising_use_gpu = True
if hasattr(s.cycles, 'denoising_input_passes'):
    s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
if hasattr(s.cycles, 'use_animated_seed'):
    s.cycles.use_animated_seed = False
s.cycles.seed = 2026

try:
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

smi_init = subprocess.check_output(
    ['nvidia-smi', '--query-gpu=name,driver_version,memory.used,memory.total,utilization.gpu,temperature.gpu', '--format=csv,noheader'],
    timeout=10
).decode().strip()
print(f"V6_OPTIX_LOCKED_OK: pid={os.getpid()} | devices={device_snapshot} | samples={s.cycles.samples} | threshold={s.cycles.adaptive_threshold} | denoiser={s.cycles.denoiser} | view={s.view_settings.view_transform} | smi={smi_init}", flush=True)

# 3. Background GPU Telemetry Sampler
gpu_stats = {'peak_util': 0, 'peak_mem_mib': 0, 'samples_count': 0, 'avg_util_sum': 0, 'temp_max': 0, 'last_util': 0, 'last_mem_mib': 0}
stop_flag = False
def poll_gpu():
    while not stop_flag:
        try:
            out = subprocess.check_output(
                ['nvidia-smi', '--query-gpu=utilization.gpu,memory.used,temperature.gpu', '--format=csv,noheader,nounits'],
                timeout=4
            ).decode().strip().split(',')
            u, m, tp = int(out[0]), int(out[1]), int(out[2])
            gpu_stats['last_util'] = u
            gpu_stats['last_mem_mib'] = m
            gpu_stats['peak_util'] = max(gpu_stats['peak_util'], u)
            gpu_stats['peak_mem_mib'] = max(gpu_stats['peak_mem_mib'], m)
            gpu_stats['temp_max'] = max(gpu_stats['temp_max'], tp)
            gpu_stats['samples_count'] += 1
            gpu_stats['avg_util_sum'] += u
        except Exception:
            pass
        time.sleep(2.0)

threading.Thread(target=poll_gpu, daemon=True).start()

def write_progress(status, done_frames, current_scene_frame, last_sec_per_frame, elapsed_sec, eta_sec, extra=None):
    payload = dict(
        updated_at=datetime.datetime.now().isoformat(timespec='seconds'),
        pid=os.getpid(),
        version='v6_30s_900f',
        status=status,
        done_frames=done_frames,
        total_frames=TOTAL_FRAMES,
        duration_sec=30.0,
        progress_pct=round(100.0 * done_frames / TOTAL_FRAMES, 2),
        current_scene_frame=current_scene_frame,
        last_sec_per_frame=round(last_sec_per_frame, 2),
        elapsed_min=round(elapsed_sec / 60.0, 2),
        eta_min=round(eta_sec / 60.0, 2),
        resolution='2560x1440',
        fps=30,
        samples=s.cycles.samples,
        adaptive_threshold=s.cycles.adaptive_threshold,
        backend='OPTIX',
        denoiser=s.cycles.denoiser,
        color_management=s.view_settings.view_transform,
        png_dir=str(PNG_DIR),
        target_mp4_project=str(OUT_MP4_PROJECT_REL),
        target_mp4_result=str(OUT_MP4_RESULT_ROOT),
        gpu=gpu_stats,
    )
    if extra:
        payload.update(extra)
    tmp_p = PROGRESS_JSON.with_suffix('.tmp')
    tmp_p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding='utf8')
    tmp_p.replace(PROGRESS_JSON)

# 4. Render 900 PNG Frames (Scene 101..1000 -> frame_0001.png .. frame_0900.png)
t_start = time.time()
newly_rendered = 0
render_time_sum = 0.0
done_count = 0

write_progress('rendering_png_sequence', 0, FRAME_START, 0.0, 0.0, 0.0)

for idx, scene_fr in enumerate(range(FRAME_START, FRAME_END + 1), start=1):
    out_png = PNG_DIR / f"frame_{idx:04d}.png"
    if out_png.exists() and out_png.stat().st_size > 50_000:
        done_count += 1
        continue

    s.frame_set(scene_fr)
    s.render.filepath = str(out_png)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0

    done_count += 1
    newly_rendered += 1
    render_time_sum += dt
    avg_spf = render_time_sum / max(1, newly_rendered)
    rem_frames = TOTAL_FRAMES - done_count
    elapsed = time.time() - t_start
    eta = avg_spf * rem_frames

    write_progress('rendering_png_sequence', done_count, scene_fr, dt, elapsed, eta)
    if newly_rendered <= 3 or done_count % 10 == 0 or done_count == TOTAL_FRAMES:
        print(
            f"[V6_RENDER] {done_count}/{TOTAL_FRAMES} ({100.0*done_count/TOTAL_FRAMES:.1f}%) "
            f"scene_f={scene_fr} -> {out_png.name} | {dt:.2f}s/f (avg {avg_spf:.2f}s/f) | "
            f"elapsed={elapsed/60:.1f}m ETA={eta/60:.1f}m | GPU={gpu_stats['last_util']}% {gpu_stats['last_mem_mib']}MiB",
            flush=True
        )

# 5. Encode PNG Sequence -> 2560x1440 @ 30fps H.264 MP4
write_progress('encoding_mp4', TOTAL_FRAMES, FRAME_END, 0.0, time.time() - t_start, 0.2)
encode_helper = SCRIPTS_DIR / '_encode_v5_mp4_helper.py'
print(f"=== Encoding 2560x1440 @ 30fps 30s MP4 via {BLENDER_EXE} ===", flush=True)
subprocess.check_call([
    str(BLENDER_EXE), '-b', '--factory-startup', '--python-exit-code', '1',
    '-P', str(encode_helper), '--',
    str(PNG_DIR), str(OUT_MP4_PROJECT_REL), '2560', '1440', '30', str(TOTAL_FRAMES)
])

shutil.copy2(OUT_MP4_PROJECT_REL, OUT_MP4_RESULT_ROOT)
shutil.copy2(OUT_MP4_PROJECT_REL, OUT_MP4_VIDEO_DIR)

stop_flag = True
total_elapsed = time.time() - t_start
mp4_mb = round(OUT_MP4_PROJECT_REL.stat().st_size / (1024 * 1024), 2)
write_progress(
    'completed', TOTAL_FRAMES, FRAME_END, 0.0, total_elapsed, 0.0,
    extra=dict(
        mp4_size_mb=mp4_mb,
        delivered_paths=[str(OUT_MP4_PROJECT_REL), str(OUT_MP4_RESULT_ROOT), str(OUT_MP4_VIDEO_DIR)],
    )
)
print(f"ALL_DONE_CAMPUS_DRONE_V6_FINAL: {OUT_MP4_PROJECT_REL} & {OUT_MP4_RESULT_ROOT} ({mp4_mb} MB, {total_elapsed/60:.1f} min)", flush=True)
