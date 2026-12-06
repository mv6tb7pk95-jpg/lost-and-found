"""분실물 보관소 테스트 장면 (3초, 90프레임)

보관소 바닥에 남색 그림자가 누워 있다가 고개를 든다.
카메라는 3초 동안 천천히 밀고 들어간다.

GitHub Actions가 이 스크립트로 장면을 만든 뒤 렌더링합니다.
직접 실행: blender -b --factory-startup -P ep00_test.py -- out.blend
"""
import math
import os
import sys

import bpy

# ---------------------------------------------------------------
# 0. 빈 장면에서 시작
# ---------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 90
scene.render.fps = 30
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920

# 새 키프레임은 직선 보간 (일정한 속도의 카메라 밀기)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"


# ---------------------------------------------------------------
# 1. 재질 도우미
# ---------------------------------------------------------------
def hex_rgb(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> 선형
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]


def material(name, hex_color, roughness=0.8, emission=0.0):
    mat = bpy.data.materials.new(name)
    rgb = hex_rgb(hex_color)
    mat.diffuse_color = (*rgb, 1.0)
    try:
        mat.use_nodes = True
    except AttributeError:
        pass
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        out = nodes.get("Material Output") or nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0:
        ec = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if ec is not None:
            ec.default_value = (*rgb, 1.0)
        es = bsdf.inputs.get("Emission Strength")
        if es is not None:
            es.default_value = emission
    return mat


M_FLOOR = material("floor", "#B8A58C")
M_WALL = material("wall", "#E4D8C4")
M_SHELF = material("shelf", "#8A6A4A")
M_BELL = material("bell", "#D9B44A", roughness=0.3)
M_SHADOW = material("shadow", "#1F2A55", roughness=1.0, emission=0.6)  # 시리즈 시그니처 남색
ITEM_COLORS = ["#C9705A", "#6F8FAF", "#9DB17C", "#E0B04F", "#A07CB0", "#7FA8A0"]


# ---------------------------------------------------------------
# 2. 오브젝트 도우미 (로우폴리 블록형)
# ---------------------------------------------------------------
def box(name, loc, size, mat):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    ob.data.materials.append(mat)
    return ob


# 방: 바닥, 뒷벽, 왼쪽 벽
box("Floor", (0, 0, -0.05), (8, 8, 0.1), M_FLOOR)
box("BackWall", (0, 3, 2), (8, 0.2, 4), M_WALL)
box("LeftWall", (-3, 0, 2), (0.2, 8, 4), M_WALL)

# 선반 3단 + 분실물들
for i, z in enumerate((0.6, 1.4, 2.2)):
    box(f"Shelf{i}", (0.4, 2.6, z), (3.6, 0.6, 0.08), M_SHELF)
    for j in range(5):
        c = ITEM_COLORS[(i * 5 + j) % len(ITEM_COLORS)]
        h = 0.2 + 0.08 * ((i + j) % 3)
        box(f"Item{i}{j}", (-1.0 + j * 0.7, 2.55, z + 0.04 + h / 2),
            (0.35, 0.3, h), material(f"item{i}{j}", c))
box("ShelfSideL", (-1.4, 2.6, 1.3), (0.08, 0.6, 2.6), M_SHELF)
box("ShelfSideR", (2.2, 2.6, 1.3), (0.08, 0.6, 2.6), M_SHELF)

# 보관소의 종 (규칙 소리 "딸랑")
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.12, depth=0.18,
                                location=(1.9, 2.55, 2.36))
bell = bpy.context.active_object
bell.name = "Bell"
bell.data.materials.append(M_BELL)


# ---------------------------------------------------------------
# 3. 그림자 (바닥에 누워 있다가 고개를 듦)
# ---------------------------------------------------------------
SH_Z = 0.006
box("ShadowBody", (0, 0.2, SH_Z), (0.7, 1.4, 0.01), M_SHADOW)
box("ShadowArmL", (-0.5, 0.35, SH_Z), (0.18, 1.0, 0.01), M_SHADOW)
box("ShadowArmR", (0.5, 0.35, SH_Z), (0.18, 1.0, 0.01), M_SHADOW)
box("ShadowLegL", (-0.18, -0.95, SH_Z), (0.22, 0.95, 0.01), M_SHADOW)
box("ShadowLegR", (0.18, -0.95, SH_Z), (0.22, 0.95, 0.01), M_SHADOW)

# 목 위치에 회전축(빈 오브젝트)을 두고 머리를 붙임
bpy.ops.object.empty_add(location=(0, 0.95, SH_Z))
neck = bpy.context.active_object
neck.name = "ShadowNeck"

bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.3, depth=0.01,
                                    location=(0, 1.3, SH_Z))
head = bpy.context.active_object
head.name = "ShadowHead"
head.data.materials.append(M_SHADOW)
head.parent = neck
head.matrix_parent_inverse = neck.matrix_world.inverted()

# 고개 들기: 40프레임까지 가만히 → 70프레임에 약 55도 들어 올림
neck.rotation_euler = (0, 0, 0)
neck.keyframe_insert("rotation_euler", frame=40)
neck.rotation_euler = (math.radians(55), 0, 0)
neck.keyframe_insert("rotation_euler", frame=70)


# ---------------------------------------------------------------
# 4. 조명 (일상 조명: 따뜻한 오후 햇빛)
# ---------------------------------------------------------------
bpy.ops.object.light_add(type="SUN", location=(4, -2, 6))
sun = bpy.context.active_object
sun.data.energy = 3.0
sun.data.color = (1.0, 0.86, 0.70)  # 약 4500K
sun.data.angle = math.radians(8)    # 부드러운 그림자
sun.rotation_euler = (math.radians(50), math.radians(25), math.radians(60))

bpy.ops.object.light_add(type="AREA", location=(-1.5, -2.5, 3.5))
fill = bpy.context.active_object
fill.data.energy = 150
fill.data.size = 4
fill.data.color = (1.0, 0.93, 0.85)
fill.rotation_euler = (math.radians(55), 0, math.radians(-25))

world = bpy.data.worlds.new("World")
scene.world = world
try:
    world.use_nodes = True
except AttributeError:
    pass
bg = world.node_tree.nodes.get("Background")
if bg is not None:
    bg.inputs["Color"].default_value = (*hex_rgb("#F2E6D0"), 1.0)
    bg.inputs["Strength"].default_value = 0.4


# ---------------------------------------------------------------
# 5. 카메라 (35mm, 천천히 밀고 들어가기 약 8%)
# ---------------------------------------------------------------
bpy.ops.object.empty_add(location=(0, 0.6, 0.3))
target = bpy.context.active_object
target.name = "CamTarget"

bpy.ops.object.camera_add(location=(0, -5.2, 3.4))
cam = bpy.context.active_object
cam.name = "Camera"
cam.data.lens = 35
scene.camera = cam
track = cam.constraints.new("TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

start = cam.location.copy()
end = start.lerp(target.location, 0.08)
cam.location = start
cam.keyframe_insert("location", frame=1)
cam.location = end
cam.keyframe_insert("location", frame=90)


# ---------------------------------------------------------------
# 6. 저장
# ---------------------------------------------------------------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = os.path.abspath(argv[0] if argv else "ep00_test.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print(f"[ep00_test] saved {out}")
