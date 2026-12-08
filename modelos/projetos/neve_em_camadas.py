"""Cena original do Snowball. Execute em uma sessão descartável do Blender."""
import math
from pathlib import Path

import bpy
from mathutils import Vector


def material(nome, cor, metal=0.0):
    mat = bpy.data.materials.new(nome)
    mat.diffuse_color = (*cor, 1)
    mat.use_nodes = True
    shader = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*cor, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = 0.32
    return mat


def mirar(obj, alvo):
    obj.rotation_euler = (Vector(alvo) - obj.location).to_track_quat("-Z", "Y").to_euler()


def produzir(destino):
    destino = Path(destino).resolve()
    destino.mkdir(exist_ok=False, parents=True)
    cena = bpy.data.scenes.new("O que cada um deixa na neve")
    bpy.context.window.scene = cena
    cena.render.engine = "CYCLES"
    cena.cycles.samples = 8
    cena.cycles.use_denoising = True
    cena.render.resolution_x, cena.render.resolution_y = 720, 400
    cena.render.resolution_percentage = 100
    cena.render.fps = 24
    cena.frame_end = 48
    cena.world = bpy.data.worlds.new("Noite polar")
    cena.world.color = (0.13, 0.16, 0.23)
    gelo = material("Neve compactada", (0.58, 0.85, 0.96), 0.28)
    cobre = material("Linha de passagem", (0.94, 0.32, 0.06), 0.64)
    piso = material("Ardósia", (0.018, 0.046, 0.085), 0.24)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(piso)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2)
    bola = bpy.context.object
    bola.name = "Núcleo facetado"
    bola.data.materials.append(gelo)
    # Cada aro repousa sobre o percurso até o instante em que se incorpora ao núcleo.
    for i, quadro in enumerate((12, 24, 36)):
        x = -2.2 + (quadro - 1) * 4.4 / 47
        raio = 0.38 + 0.49 * (quadro - 1) / 47
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.035)
        aro = bpy.context.object
        aro.name = f"Contribuição {i + 1}"
        aro.data.materials.append(cobre)
        angulo = (1.1 + i * 0.48, 0.38 * i, 0.6 * i)
        poses = [(1, (x, 0, 0.035), raio, (0, 0, 0)),
                 (quadro - 3, (x, 0, 0.035), raio, (0, 0, 0))]
        for frame in (12, 24, 36, 48):
            if frame >= quadro:
                t = (frame - 1) / 47
                r = 0.38 + 0.49 * t
                poses.append((frame, (-2.2 + 4.4 * t, 0, r), r * 1.02, angulo))
        for frame, pos, tamanho, rotacao in poses:
            aro.location, aro.scale = pos, (tamanho,) * 3
            aro.rotation_euler = rotacao
            for prop in ("location", "scale", "rotation_euler"):
                aro.keyframe_insert(data_path=prop, frame=frame)
    for frame in (1, 12, 24, 36, 48):
        t = (frame - 1) / 47
        raio = 0.38 + 0.49 * t
        bola.location, bola.scale = (-2.2 + 4.4 * t, 0, raio), (raio,) * 3
        bola.rotation_euler.y = t * math.tau
        for prop in ("location", "scale", "rotation_euler"):
            bola.keyframe_insert(data_path=prop, frame=frame)
    for pos, cor, energia, area in (
        ((-3, -4, 5), (0.7, 0.87, 1), 680, 4),
        ((2, 3, 4), (0.38, 0.72, 1), 940, 3),
        ((4, -1, 2.5), (1, 0.62, 0.32), 230, 2),
    ):
        bpy.ops.object.light_add(type="AREA", location=pos)
        luz = bpy.context.object
        luz.data.color, luz.data.energy, luz.data.size = cor, energia, area
        mirar(luz, (0, 0, 0))
    bpy.ops.object.camera_add(location=(2.2, -8, 4))
    cena.camera = bpy.context.object
    mirar(cena.camera, (0.2, 0, 0.58))
    cena.camera.data.type = "ORTHO"
    cena.camera.data.ortho_scale = 6.6
    cena.frame_set(1)
    cena.render.filepath = "//quadros/neve-"
    bpy.ops.wm.save_as_mainfile(filepath=str(destino / "neve.blend"))
    return cena
