"""
_encode_v5_mp4_helper.py - Lossless-Color AgX-Preserving PNG Sequence -> 2560x1440 @ 30fps H.264 MP4 Encoder
Runs inside headless Blender 5.3 Video Sequencer (`--factory-startup`).
"""
import bpy, sys
from pathlib import Path

args = sys.argv[sys.argv.index('--') + 1:]
png_dir = Path(args[0])
out_mp4 = Path(args[1])
res_x = int(args[2])
res_y = int(args[3])
fps = int(args[4])
expected_count = int(args[5])

out_mp4.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.fps = fps
s.render.fps_base = 1.0
s.frame_start = 1
s.frame_end = expected_count
s.render.resolution_x = res_x
s.render.resolution_y = res_y
s.render.resolution_percentage = 100

# PNG frames already have AgX view transform baked in; use Standard/None so colors are preserved 1:1!
s.view_settings.view_transform = 'Standard'
s.view_settings.look = 'None'
s.view_settings.exposure = 0.0
s.view_settings.gamma = 1.0

if not s.sequence_editor:
    s.sequence_editor_create()
seq = s.sequence_editor

files = sorted(png_dir.glob('frame_*.png'))
assert len(files) == expected_count, f"Expected {expected_count} PNG frames in {png_dir}, found {len(files)}"

strips_api = seq.strips if hasattr(seq, 'strips') else seq.sequences
new_img_kwargs = dict(name='CampusDroneFinal', filepath=str(files[0]), channel=1, frame_start=1)
if 'fit_method' in strips_api.bl_rna.functions['new_image'].parameters:
    new_img_kwargs['fit_method'] = 'FIT'
strip = strips_api.new_image(**new_img_kwargs)
for f in files[1:]:
    strip.elements.append(f.name)
strip.frame_final_duration = expected_count

s.render.use_sequencer = True
s.render.image_settings.media_type = 'VIDEO'
s.render.ffmpeg.format = 'MPEG4'
s.render.ffmpeg.codec = 'H264'
s.render.ffmpeg.constant_rate_factor = 'HIGH'
s.render.ffmpeg.ffmpeg_preset = 'GOOD'
s.render.ffmpeg.gopsize = 15
s.render.ffmpeg.audio_codec = 'NONE'
s.render.filepath = str(out_mp4)

bpy.ops.render.render(animation=True)
assert out_mp4.exists() and out_mp4.stat().st_size > 100_000, f"MP4 output invalid: {out_mp4}"
print(f"ENCODED_MP4_SUCCESS: {out_mp4} ({out_mp4.stat().st_size / (1024 * 1024):.2f} MB)", flush=True)
