"""Cria um clipe original de prova de movimento no Blender, sem assets ou rede."""
from pathlib import Path
from math import radians
import argparse
import sys

import bpy
from mathutils import Vector


def cubo(nome, dimensoes, posicao, cor):
    bpy.ops.mesh.primitive_cube_add(size=1, location=posicao)
    objeto = bpy.context.object
    objeto.name = nome
    objeto.scale = dimensoes
    objeto.color = cor
    return objeto


def produzir(destino):
    destino.mkdir(parents=True, exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cena = bpy.context.scene
    cena.render.engine = "BLENDER_WORKBENCH"
    cena.render.resolution_x = 480
    cena.render.resolution_y = 480
    cena.render.resolution_percentage = 100
    cena.render.image_settings.file_format = "PNG"
    cena.display.shading.color_type = "OBJECT"
    cena.display.shading.show_shadows = True
    cena.display.shading.show_cavity = True
    cubo("Mesa", (9, 8, .16), (0, 0, -.09), (.10, .16, .22, 1))
    corpo = cubo("Peça de inspeção", (1.6, 1.6, 1.15), (0, 0, .58), (.95, .38, .12, 1))
    marcador = cubo("Marca assimétrica", (.52, .10, .34), (.35, -.83, .74), (.30, .69, .86, 1))
    marcador.parent = corpo
    marcador.matrix_parent_inverse = corpo.matrix_world.inverted()
    for quadro, graus in ((1, 0), (13, 42), (25, 95)):
        corpo.rotation_euler.z = radians(graus)
        corpo.keyframe_insert(data_path="rotation_euler", frame=quadro)
    bpy.ops.object.camera_add(location=(4.1, -5.4, 3.8))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((0, 0, .45)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 4.6
    cena.camera = camera
    cena.frame_end = 25
    cena.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(destino / "prova.blend"))
    for quadro in (1, 13, 25):
        cena.frame_set(quadro)
        cena.render.filepath = str(destino / f"quadro-{quadro:02}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destino", type=Path)
    produzir(cli.parse_args(sys.argv[sys.argv.index("--") + 1:]).destino.resolve())
