# Render animasi stick figure 3 detik (72 gambar, 720x1280, 24 FPS).
# Pakai: python render.py            -> semua gambar
#        python render.py 1 36 72    -> gambar tertentu saja
import math
import os
import sys
import time

import bpy
from mathutils import Vector

FPS, TOTAL = 24, 72
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "frames")

STEP, STEP_FRAMES, WALK_FRAMES = 0.7, 12, 48
START_X = -3 * STEP          # berjalan 3 langkah penuh, berhenti di x = 0
THIGH = SHIN = 0.62
UPPER = LOWER = 0.48

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, rgb, rough=0.8):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Roughness"].default_value = rough
    return mat


WHITE = material("putih", (0.82, 0.82, 0.80))
RED = material("merah", (0.65, 0.012, 0.012))
YELLOW = material("kuning", (0.95, 0.55, 0.01))
FLOOR = material("lantai", (0.012, 0.012, 0.012), 1.0)
FLOOR.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.05


def finish(mat):
    obj = bpy.context.object
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def ball(radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, segments=32, ring_count=16)
    return finish(mat)


def stick(radius, mat):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=1, vertices=20)
    obj = finish(mat)
    obj.rotation_mode = "QUATERNION"
    return obj


class Limb:
    """Dua ruas dengan tiga sendi bulat."""

    def __init__(self, radius):
        self.bones = [stick(radius, WHITE), stick(radius, WHITE)]
        self.joints = [ball(radius * 1.08, WHITE) for _ in range(3)]

    def place(self, a, b, c):
        for bone, p, q in zip(self.bones, (a, b), (b, c)):
            d = q - p
            bone.location = (p + q) / 2
            bone.scale = (1, 1, d.length)
            bone.rotation_quaternion = d.to_track_quat("Z", "Y")
        for joint, p in zip(self.joints, (a, b, c)):
            joint.location = p


def knee(hip, foot):
    """Posisi lutut (IK dua ruas pada bidang XZ), menekuk ke depan."""
    d = foot - hip
    length = min(d.length, THIGH + SHIN - 1e-4)
    u = d.normalized()
    side = Vector((-u.z, 0, u.x))        # tegak lurus, mengarah ke depan
    half = length / 2
    return hip + u * half + side * math.sqrt(max(THIGH**2 - half**2, 0))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# Urutan langkah: (kaki, posisi_awal, posisi_akhir)
STEPS = [(0, 0, 1), (1, 0, 2), (0, 1, 3), (1, 2, 3)]


def feet_at(frame):
    feet = [[START_X, 0.0], [START_X, 0.0]]
    for i, (foot, a, b) in enumerate(STEPS):
        t = (frame - 1 - i * STEP_FRAMES) / STEP_FRAMES
        if t <= 0:
            break
        t = min(t, 1.0)
        feet[foot][0] = START_X + STEP * (a + (b - a) * smooth(t))
        feet[foot][1] = 0.2 * math.sin(math.pi * t)
    return feet


body = ball(1, WHITE)        # badan bentuk kacang
head = ball(0.36, WHITE)     # tanpa wajah
bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.075)
scarf = finish(RED)
tail = stick(0.06, RED)
legs = [Limb(0.085), Limb(0.085)]
arms = [Limb(0.07), Limb(0.07)]

bpy.ops.mesh.primitive_plane_add(size=60)
finish(FLOOR)
bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.025, location=(0, 0, 0.02))
finish(YELLOW)               # tanda tujuan


def pose(frame):
    feet = feet_at(frame)
    walking = frame <= WALK_FRAMES
    x = (feet[0][0] + feet[1][0]) / 2
    bob = 0.04 * abs(math.sin(math.pi * (frame - 1) / STEP_FRAMES)) if walking else 0
    hip = Vector((x, 0, 1.25 + bob))
    chest = hip + Vector((0.05 if walking else 0, 0, 0.82))

    body.location = hip + Vector((0.02, 0, 0.42))
    body.scale = (0.29, 0.25, 0.52)
    scarf.location = chest + Vector((0, 0, 0.09))
    wave = smooth((frame - 49) / 10)
    head.location = chest + Vector((0.02 + 0.05 * wave, 0, 0.47))

    flutter = 0.05 * math.sin(frame * 0.7)
    a = scarf.location + Vector((-0.18, -0.12, 0))
    b = a + Vector((-0.42 if walking else -0.2, 0, -0.2 + flutter))
    tail.location = (a + b) / 2
    tail.scale = (1, 1, (b - a).length)
    tail.rotation_quaternion = (b - a).to_track_quat("Z", "Y")

    for i, side in enumerate((-1, 1)):        # -1 dekat kamera
        y = Vector((0, side * 0.14, 0))
        h = hip + y
        f = Vector((feet[i][0], side * 0.14, 0.09 + feet[i][1]))
        legs[i].place(h, knee(h, f), f)

        shoulder = chest + Vector((0, side * 0.27, -0.1))
        swing = 0.0
        if walking:
            swing = 0.55 * (feet[1 - i][0] - feet[i][0]) / STEP
        upper, lower = swing, swing + 0.25     # sudut dari arah bawah
        if i == 0:                             # lambaian tangan
            shake = 0.4 * math.sin((frame - 55) * 0.75) if frame > 55 else 0
            upper = upper * (1 - wave) + 1.9 * wave
            lower = lower * (1 - wave) + (2.8 + shake) * wave
        elbow = shoulder + Vector((math.sin(upper), side * 0.1, -math.cos(upper))) * UPPER
        hand = elbow + Vector((math.sin(lower), side * 0.03, -math.cos(lower))) * LOWER
        arms[i].place(shoulder, elbow, hand)


def sun(name, energy, color, rotation, angle=0.05):
    light = bpy.data.lights.new(name, "SUN")
    light.energy, light.color, light.angle = energy, color, angle
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.rotation_euler = rotation


sun("utama", 2.6, (1.0, 0.93, 0.82), (math.radians(45), math.radians(-35), 0))
sun("tepi", 3.0, (0.35, 0.55, 1.0), (math.radians(-60), math.radians(40), 0))

world = bpy.data.worlds.new("gelap")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.004, 0.006, 1)
scene.world = world

camera = bpy.data.cameras.new("kamera")
camera.lens = 70
cam = bpy.data.objects.new("kamera", camera)
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.fps = FPS
scene.render.image_settings.file_format = "PNG"

frames = [int(a) for a in sys.argv[1:]] or range(1, TOTAL + 1)
os.makedirs(OUT, exist_ok=True)
start = time.time()
for frame in frames:
    pose(frame)
    push = smooth((frame - 1) / (TOTAL - 1))     # kamera maju pelan
    pos = Vector((0, -11.0 + 1.6 * push, 2.9))
    cam.location = pos
    cam.rotation_euler = (Vector((0, 0, 1.35)) - pos).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"f_{frame:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"SELESAI {frame} total {time.time() - start:.0f} detik", flush=True)
