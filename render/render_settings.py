"""렌더 직전에 실행되어 시리즈 공통 규격을 적용합니다 (1080x1920, 30fps)."""
import os
import bpy

scene = bpy.context.scene
r = scene.render
r.resolution_x = 1080
r.resolution_y = 1920
r.resolution_percentage = 100
r.fps = 30
r.fps_base = 1.0
r.use_file_extension = True
r.use_overwrite = True
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"

if os.environ.get("ENGINE", "EEVEE").upper() == "CYCLES":
    r.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = int(os.environ.get("CYCLES_SAMPLES") or 64)
    scene.cycles.use_denoising = True
else:
    # Blender 4.2~4.x는 BLENDER_EEVEE_NEXT, 5.0 이상은 BLENDER_EEVEE
    for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            r.engine = name
            break
        except TypeError:
            pass

print(f"[render_settings] {r.engine} {r.resolution_x}x{r.resolution_y} {r.fps}fps")
