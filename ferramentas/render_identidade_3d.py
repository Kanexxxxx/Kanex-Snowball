#!/usr/bin/env python3
"""Renderizador 3D cinematográfico da identidade visual Kanex Snowball (Blender 5.2.2 LTS — Pass 2 refinado).

Aplica diretamente as skills do próprio Snowball:
- scenario-blender-lighting-rendering (regra dos terços, separação de valor, AgX, key grande + rim motivado + contraste quente/frio)
- scenario-blender-animation (arcos limpos, 24 fps, loop perfeito de 72 quadros, ritmo sereno)
- rossark-motion-skill (movimento intencional com espaço negativo generoso)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector


def limpar_cena() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def configurar_render(scene: bpy.types.Scene, largura: int, altura: int, samples: int = 32) -> None:
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = largura
    scene.render.resolution_y = altura
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.fps = 24
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples
    if hasattr(scene.eevee, "use_shadows"):
        scene.eevee.use_shadows = True
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = True

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    scene.view_settings.exposure = 0.2


def criar_mundo_estudio(scene: bpy.types.Scene, cor=(0.011, 0.016, 0.025, 1.0), forca=0.10) -> None:
    world = bpy.data.worlds.new("MundoEstudio")
    scene.world = world
    nt = world.node_tree
    if nt is None:
        world.use_nodes = True
        nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = cor
    bg.inputs["Strength"].default_value = forca
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def criar_material_pbr(
    nome: str,
    cor=(0.8, 0.8, 0.8, 1.0),
    metallic=0.0,
    roughness=0.35,
    emission=None,
    emission_strength=0.0,
    transmission=0.0,
    coat=0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(nome)
    nt = mat.node_tree
    if nt is None:
        mat.use_nodes = True
        nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = cor
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if transmission > 0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def adicionar_luz_area(nome: str, loc, alvo, energia: float, tamanho: float, cor=(1.0, 1.0, 1.0)) -> bpy.types.Object:
    ldata = bpy.data.lights.new(nome, type="AREA")
    ldata.energy = energia
    ldata.size = tamanho
    ldata.color = cor
    lobj = bpy.data.objects.new(nome, ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = Vector(loc)
    lobj.rotation_euler = (Vector(alvo) - lobj.location).to_track_quat("-Z", "Y").to_euler()
    return lobj


def adicionar_camera(loc, alvo, lente=50.0, fstop=5.6) -> bpy.types.Object:
    cdata = bpy.data.cameras.new("CameraPrincipal")
    cdata.lens = lente
    cdata.dof.use_dof = True
    cdata.dof.focus_distance = (Vector(alvo) - Vector(loc)).length
    cdata.dof.aperture_fstop = fstop
    cobj = bpy.data.objects.new("CameraPrincipal", cdata)
    bpy.context.collection.objects.link(cobj)
    cobj.location = Vector(loc)
    cobj.rotation_euler = (Vector(alvo) - cobj.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cobj
    return cobj


def criar_chao_galeria(z=-1.65) -> bpy.types.Object:
    bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, z))
    chao = bpy.context.active_object
    chao.name = "ChaoGaleria"
    mat = criar_material_pbr("ArdosiaGaleria", cor=(0.016, 0.022, 0.032, 1.0), metallic=0.04, roughness=0.38, coat=0.25)
    chao.data.materials.append(mat)
    return chao


def renderizar_hero_animado(saida: Path) -> None:
    """Hero 3:1 (regra dos terços): escultura Snowball no terço direito, espaço editorial limpo à esquerda."""
    limpar_cena()
    scene = bpy.context.scene
    criar_mundo_estudio(scene, cor=(0.010, 0.015, 0.023, 1.0), forca=0.10)
    criar_chao_galeria(z=-1.55)

    mat_alabastro = criar_material_pbr("AlabastroSuave", cor=(0.86, 0.91, 0.96, 1.0), metallic=0.02, roughness=0.22, coat=0.55)
    mat_gelo = criar_material_pbr("GeloTranslucido", cor=(0.45, 0.74, 0.88, 1.0), metallic=0.04, roughness=0.16, transmission=0.45, coat=0.75)
    mat_latao = criar_material_pbr("LataoEscovado", cor=(0.88, 0.66, 0.34, 1.0), metallic=0.90, roughness=0.24)
    mat_ardosia = criar_material_pbr("CeramicaEscura", cor=(0.08, 0.11, 0.16, 1.0), metallic=0.12, roughness=0.30, coat=0.35)
    mat_nucleo = criar_material_pbr(
        "CoracaoAmbar", cor=(1.0, 0.78, 0.42, 1.0), roughness=0.15,
        emission=(1.0, 0.72, 0.34, 1.0), emission_strength=4.8,
    )

    # Sujeito posicionado no terço direito (x=+1.85) para compor com tipografia limpa à esquerda
    centro = Vector((1.85, 0.0, 0.08))

    # Núcleo quente interno (semente luminosa visível através da treliça escultural)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.44, location=centro)
    nucleo = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    nucleo.data.materials.append(mat_nucleo)

    # Camada 1: treliça geodésica delicada em alabastro deixando a luz interior respirar
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.78, location=centro)
    trelica = bpy.context.active_object
    wf = trelica.modifiers.new("Wireframe", "WIREFRAME")
    wf.thickness = 0.036
    wf.use_even_offset = True
    trelica.data.materials.append(mat_alabastro)

    # Camada 2: anel escultural inclinado em latão acetinado (inteiro dentro do quadro!)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.12, minor_radius=0.022, major_segments=96, minor_segments=16, location=centro)
    anel = bpy.context.active_object
    anel.data.materials.append(mat_latao)

    # 12 fragmentos táteis convergindo em órbita limpa ao redor da escultura (todos dentro do quadro!)
    materiais_frag = [mat_alabastro, mat_gelo, mat_latao, mat_ardosia]
    fragmentos = []
    for i in range(12):
        ang0 = (i / 12.0) * math.tau
        raio_base = 0.98 + (i % 3) * 0.24
        elev = -0.42 + (i % 4) * 0.28
        if i % 3 == 0:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.095 + (i % 2) * 0.025)
            bpy.ops.object.shade_smooth()
        elif i % 3 == 1:
            bpy.ops.mesh.primitive_cube_add(size=0.145)
            bpy.context.active_object.modifiers.new("Bevel", "BEVEL").width = 0.028
        else:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.105)
        obj = bpy.context.active_object
        obj.data.materials.append(materiais_frag[i % len(materiais_frag)])
        fragmentos.append((obj, ang0, raio_base, elev, 1 if i % 2 == 0 else -1))

    # Iluminação 3 pontos motivada concentrada no sujeito (deixando terço esquerdo calmo e escuro para leitura)
    adicionar_luz_area("KeyGlacial", (-2.5, -4.5, 4.0), centro, energia=480.0, tamanho=3.5, cor=(0.84, 0.93, 1.0))
    adicionar_luz_area("RimRecorte", (4.8, 3.4, 2.8), centro, energia=340.0, tamanho=1.6, cor=(0.78, 0.94, 1.0))
    adicionar_luz_area("BounceAmbar", (3.6, -3.5, -0.4), centro, energia=120.0, tamanho=2.2, cor=(1.0, 0.80, 0.54))

    # Câmera recuada para garantir margem superior/inferior generosa no formato 3:1
    cam = adicionar_camera((0.0, -8.8, 0.85), (0.0, 0.0, 0.05), lente=46.0, fstop=5.6)

    total_frames = 72
    frames_dir = saida / "hero_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    def posicionar_quadro(f: int) -> None:
        t = (f - 1) / float(total_frames)
        theta = t * math.tau
        resp = 1.0 + 0.04 * math.sin(theta)
        trelica.rotation_euler = Euler((0.22 * math.sin(theta), 0.16 * math.cos(theta), theta * 0.5))
        trelica.scale = Vector((resp, resp, resp))
        nucleo.scale = Vector((1.0 + 0.06 * math.sin(theta), 1.0 + 0.06 * math.sin(theta), 1.0 + 0.06 * math.sin(theta)))
        anel.rotation_euler = Euler((math.radians(66) + 0.10 * math.sin(theta), math.radians(-22) + 0.08 * math.cos(theta), theta))
        cam.location = Vector((0.22 * math.sin(theta), -8.8 + 0.14 * math.cos(theta), 0.85 + 0.06 * math.sin(theta)))
        cam.rotation_euler = (Vector((0.0, 0.0, 0.05)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        for idx, (obj, ang0, r_base, elev, sentido) in enumerate(fragmentos):
            a = ang0 + sentido * theta
            r = r_base - 0.12 * math.sin(theta + idx * 0.7)
            z = centro.z + elev + 0.10 * math.sin(theta * 2.0 + idx * 0.8)
            obj.location = Vector((centro.x + math.cos(a) * r, centro.y + math.sin(a) * r, z))
            obj.rotation_euler = Euler((a * 0.6, theta + idx, a * 0.35))

    configurar_render(scene, 1280, 426, samples=44)
    posicionar_quadro(18)
    scene.render.filepath = str(saida / "hero-snowball-poster-raw.png")
    bpy.ops.render.render(write_still=True)

    configurar_render(scene, 960, 320, samples=22)
    for f in range(1, total_frames + 1):
        posicionar_quadro(f)
        scene.render.filepath = str(frames_dir / f"frame_{f:04d}.png")
        bpy.ops.render.render(write_still=True)


def renderizar_cena_mundo_3d(saida: Path) -> None:
    """Ilustração 1: Ideia virando ambiente 3D — maquete completa bem enquadrada com folga."""
    limpar_cena()
    scene = bpy.context.scene
    configurar_render(scene, 840, 520, samples=40)
    criar_mundo_estudio(scene, cor=(0.012, 0.018, 0.028, 1.0), forca=0.09)
    criar_chao_galeria(z=-1.05)

    mat_pedra = criar_material_pbr("PedraClara", cor=(0.82, 0.85, 0.89, 1.0), roughness=0.34, coat=0.18)
    mat_ardosia = criar_material_pbr("PlintoEscuro", cor=(0.06, 0.085, 0.125, 1.0), roughness=0.32, coat=0.3)
    mat_wire = criar_material_pbr("MalhaBlueprint", cor=(0.35, 0.80, 0.98, 1.0), roughness=0.2, emission=(0.24, 0.72, 0.96, 1.0), emission_strength=2.0)
    mat_ouro = criar_material_pbr("SolMaquete", cor=(1.0, 0.78, 0.44, 1.0), roughness=0.15, emission=(1.0, 0.72, 0.34, 1.0), emission_strength=4.2)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.88))
    plinto = bpy.context.active_object
    plinto.scale = Vector((3.8, 2.5, 0.24))
    plinto.modifiers.new("Bevel", "BEVEL").width = 0.03
    plinto.data.materials.append(mat_ardosia)

    # Lado esquerdo: volumes em malha wireframe (ideia em esboço)
    for (x, y, h) in [(-1.22, 0.25, 0.95), (-0.72, -0.35, 0.62), (-1.32, -0.45, 0.42)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, -0.76 + h / 2))
        b = bpy.context.active_object
        b.scale = Vector((0.48, 0.48, h))
        b.modifiers.new("Wire", "WIREFRAME").thickness = 0.022
        b.data.materials.append(mat_wire)

    # Lado direito: arquitetura iluminada e acabada + sol quente dentro do quadro
    for (x, y, sx, sy, h) in [(0.35, 0.22, 0.72, 0.72, 1.22), (1.12, -0.14, 0.64, 0.88, 0.86), (0.55, -0.52, 0.60, 0.42, 0.52)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, -0.76 + h / 2))
        b = bpy.context.active_object
        b.scale = Vector((sx, sy, h))
        b.modifiers.new("Bevel", "BEVEL").width = 0.03
        b.data.materials.append(mat_pedra)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.22, location=(0.42, -0.05, 0.82))
    bpy.ops.object.shade_smooth()
    bpy.context.active_object.data.materials.append(mat_ouro)

    adicionar_luz_area("SolQuente", (4.0, -3.5, 4.0), (0.1, 0.0, 0.0), energia=440.0, tamanho=2.6, cor=(1.0, 0.84, 0.66))
    adicionar_luz_area("FillFrio", (-4.4, -2.5, 2.8), (-0.4, 0.0, 0.0), energia=190.0, tamanho=3.4, cor=(0.74, 0.89, 1.0))
    adicionar_camera((0.0, -6.5, 2.35), (0.0, 0.0, -0.05), lente=50.0, fstop=5.6)

    scene.render.filepath = str(saida / "cena-mundo-3d.png")
    bpy.ops.render.render(write_still=True)


def renderizar_cena_interface(saida: Path) -> None:
    """Ilustração 2: Interface editorial surgindo em camadas físicas com folga e linhas de conteúdo."""
    limpar_cena()
    scene = bpy.context.scene
    configurar_render(scene, 840, 520, samples=40)
    criar_mundo_estudio(scene, cor=(0.011, 0.016, 0.025, 1.0), forca=0.09)
    criar_chao_galeria(z=-1.35)

    mat_painel = criar_material_pbr("VidroEscuro", cor=(0.055, 0.082, 0.122, 1.0), metallic=0.1, roughness=0.18, coat=0.75)
    mat_card = criar_material_pbr("AlabastroUI", cor=(0.84, 0.89, 0.94, 1.0), roughness=0.24, coat=0.45)
    mat_linha = criar_material_pbr("LinhaTextoUI", cor=(0.24, 0.34, 0.46, 1.0), roughness=0.4)
    mat_acento = criar_material_pbr("AcentoCiano", cor=(0.24, 0.72, 0.94, 1.0), roughness=0.22, emission=(0.22, 0.68, 0.92, 1.0), emission_strength=1.5)
    mat_ambar = criar_material_pbr("AcentoAmbar", cor=(0.96, 0.72, 0.32, 1.0), roughness=0.2, emission=(0.96, 0.70, 0.30, 1.0), emission_strength=2.2)

    rot_ui = Euler((math.radians(-5), 0.0, math.radians(-14)))

    # Quadro base completo dentro do viewport
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.35, 0.0))
    base = bpy.context.active_object
    base.scale = Vector((3.3, 0.08, 2.05))
    base.rotation_euler = rot_ui
    base.modifiers.new("Bevel", "BEVEL").width = 0.04
    base.data.materials.append(mat_painel)

    # Elementos UI em camadas emergindo em profundidade
    camadas = [
        ((-1.02, -0.05, 0.74), (0.64, 0.05, 0.13), mat_ambar),
        ((-0.72, -0.10, 0.20), (1.22, 0.06, 0.62), mat_card),
        ((0.70, -0.22, 0.20), (1.24, 0.06, 0.62), mat_card),
        ((-0.38, -0.28, -0.52), (1.92, 0.06, 0.54), mat_card),
        ((0.94, -0.36, -0.52), (0.64, 0.06, 0.54), mat_acento),
        # Linhas sutis de conteúdo editorial sobre os cards
        ((-0.82, -0.16, 0.34), (0.72, 0.02, 0.06), mat_linha),
        ((-0.76, -0.16, 0.18), (0.86, 0.02, 0.045), mat_linha),
        ((0.60, -0.28, 0.34), (0.78, 0.02, 0.06), mat_linha),
        ((-0.52, -0.34, -0.44), (1.25, 0.02, 0.055), mat_linha),
    ]
    for loc, sc, mat in camadas:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        p = bpy.context.active_object
        p.scale = Vector(sc)
        p.rotation_euler = rot_ui
        p.modifiers.new("Bevel", "BEVEL").width = 0.015
        p.data.materials.append(mat)

    adicionar_luz_area("KeyUI", (-4.2, -4.8, 3.6), (0, 0, 0), energia=440.0, tamanho=3.8, cor=(0.86, 0.94, 1.0))
    adicionar_luz_area("RimUI", (4.0, 2.4, 2.6), (0, 0, 0), energia=250.0, tamanho=2.2, cor=(1.0, 0.86, 0.68))
    adicionar_camera((0.25, -6.4, 0.75), (0.0, 0.0, 0.0), lente=52.0, fstop=5.6)

    scene.render.filepath = str(saida / "cena-interface.png")
    bpy.ops.render.render(write_still=True)


def renderizar_cena_convergencia(saida: Path) -> None:
    """Ilustração 3: Conhecimentos convergindo — gaiola geodésica com coração âmbar e 3 anéis inteiros no quadro."""
    limpar_cena()
    scene = bpy.context.scene
    configurar_render(scene, 840, 520, samples=40)
    criar_mundo_estudio(scene, cor=(0.011, 0.016, 0.024, 1.0), forca=0.09)
    criar_chao_galeria(z=-1.65)

    mat_core = criar_material_pbr("TrelicaAlabastro", cor=(0.88, 0.92, 0.97, 1.0), roughness=0.20, coat=0.6)
    mat_latao = criar_material_pbr("LataoConv", cor=(0.88, 0.66, 0.34, 1.0), metallic=0.90, roughness=0.24)
    mat_gelo = criar_material_pbr("GeloConv", cor=(0.44, 0.74, 0.92, 1.0), roughness=0.18, transmission=0.38, coat=0.7)
    mat_verde = criar_material_pbr("EsmeraldaFosca", cor=(0.24, 0.70, 0.56, 1.0), roughness=0.26, coat=0.45)
    mat_luz = criar_material_pbr("LuzCentral", cor=(1.0, 0.78, 0.42, 1.0), emission=(1.0, 0.74, 0.36, 1.0), emission_strength=4.5)

    # Coração quente protegido pela treliça geodésica (sem corte feio na superfície!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.34, location=(0, 0, 0.05))
    bpy.ops.object.shade_smooth()
    bpy.context.active_object.data.materials.append(mat_luz)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.64, location=(0, 0, 0.05))
    cage = bpy.context.active_object
    cage.modifiers.new("Wire", "WIREFRAME").thickness = 0.032
    cage.data.materials.append(mat_core)

    for rot, mat, r in [
        ((math.radians(64), math.radians(24), 0), mat_latao, 1.18),
        ((math.radians(-58), math.radians(32), math.radians(35)), mat_gelo, 1.32),
        ((math.radians(20), math.radians(-65), math.radians(18)), mat_verde, 1.02),
    ]:
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.026, major_segments=96, minor_segments=16, location=(0, 0, 0.05))
        toro = bpy.context.active_object
        toro.rotation_euler = Euler(rot)
        toro.data.materials.append(mat)

    solidos = [
        ((-1.08, -0.28, 0.42), mat_latao),
        ((1.16, -0.18, 0.46), mat_gelo),
        ((0.40, -0.92, -0.40), mat_verde),
        ((-0.78, 0.64, -0.32), mat_core),
        ((0.86, 0.68, -0.22), mat_latao),
    ]
    for idx, (loc, mat) in enumerate(solidos):
        if idx % 2 == 0:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.14, location=loc)
            bpy.ops.object.shade_smooth()
        else:
            bpy.ops.mesh.primitive_cube_add(size=0.22, location=loc)
            bpy.context.active_object.modifiers.new("Bevel", "BEVEL").width = 0.035
            bpy.context.active_object.rotation_euler = Euler((0.4 * idx, 0.7 * idx, 0.3))
        bpy.context.active_object.data.materials.append(mat)

    adicionar_luz_area("KeyConv", (-4.6, -4.0, 3.8), (0, 0, 0.05), energia=460.0, tamanho=3.6, cor=(0.84, 0.93, 1.0))
    adicionar_luz_area("RimConv", (4.2, 3.0, 2.8), (0, 0, 0.05), energia=300.0, tamanho=1.8, cor=(1.0, 0.82, 0.58))
    adicionar_camera((0.0, -7.2, 1.05), (0.0, 0.0, 0.05), lente=50.0, fstop=5.6)

    scene.render.filepath = str(saida / "cena-convergencia.png")
    bpy.ops.render.render(write_still=True)


def main() -> None:
    argv = sys.argv
    out_arg = argv[argv.index("--") + 1] if "--" in argv and len(argv) > argv.index("--") + 1 else "out_3d"
    saida = Path(out_arg).resolve()
    saida.mkdir(parents=True, exist_ok=True)
    renderizar_hero_animado(saida)
    renderizar_cena_mundo_3d(saida)
    renderizar_cena_interface(saida)
    renderizar_cena_convergencia(saida)
    print(f"RENDER_3D_PASS2_OK={saida}")


if __name__ == "__main__":
    main()
