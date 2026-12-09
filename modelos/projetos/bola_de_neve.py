"""Abertura do Kanex Snowball: uma bola pequena rola, junta neve e deixa um rastro.

Cena original (geometria, materiais e luz feitos aqui, sem ativos de terceiros).
Roda no Blender 5.x sem interface:

    blender -b --factory-startup --python-exit-code 2 \
        --python modelos/projetos/bola_de_neve.py -- PastaDeSaida [--previa]

Grava PastaDeSaida/bola_de_neve.blend e os quadros PNG em PastaDeSaida/quadros/.
--previa renderiza só os quadros 1, 60 e 120 em resolução menor, para conferir
enquadramento, contato com o chão e leitura do giro antes da sequência inteira.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

FPS = 24
QUADROS = 150  # 6,25 s: rola, cresce e para perto da câmera
RAIO_INICIAL = 0.12
RAIO_FINAL = 0.62

FUNDO = (0.010, 0.014, 0.024)  # #06090f do portal, em linear aproximado
OURO = (1.0, 0.58, 0.22)       # luz quente, eco do dourado #d6b272 depois do AgX


def args():
    depois = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not depois:
        raise SystemExit("Informe a pasta de saída depois de --")
    return Path(depois[0]).resolve(), "--previa" in depois


def suave(t):
    return t * t * (3 - 2 * t)


def caminho(t):
    """Trajetória da esquerda para a direita, com uma curva leve em S."""
    x = -7.0 + 12.0 * t
    y = 0.9 * math.sin(t * math.pi * 1.6) - 0.4 * t
    return Vector((x, y, 0.0))


def raio(t):
    # Cresce mais devagar no começo: cada passada acrescenta uma camada.
    return RAIO_INICIAL + (RAIO_FINAL - RAIO_INICIAL) * (t ** 1.35)


def progresso(quadro):
    """Avanço ao longo do caminho: arranca, rola e assenta no fim."""
    u = min(max((quadro - 1) / (QUADROS - 22), 0.0), 1.0)
    return 1 - (1 - u) ** 2.2 if u < 1 else 1.0


def no_tipo(arvore, tipo):
    return next(n for n in arvore.nodes if n.type == tipo)


def material_neve(nome, rugosidade=0.55, sss=0.25, escala_ruido=14.0, relevo=0.35):
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    arv = mat.node_tree
    bsdf = no_tipo(arv, "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.90, 0.97, 1)
    bsdf.inputs["Roughness"].default_value = rugosidade
    for nome_entrada in ("Subsurface Weight", "Subsurface"):
        if nome_entrada in bsdf.inputs:
            bsdf.inputs[nome_entrada].default_value = sss
            break
    if "Subsurface Radius" in bsdf.inputs:
        bsdf.inputs["Subsurface Radius"].default_value = (0.9, 1.0, 1.2)
    coord = arv.nodes.new("ShaderNodeTexCoord")
    ruido = arv.nodes.new("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = escala_ruido
    ruido.inputs["Detail"].default_value = 8.0
    arv.links.new(coord.outputs["Object"], ruido.inputs["Vector"])
    bump = arv.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = relevo
    arv.links.new(ruido.outputs["Fac"], bump.inputs["Height"])
    arv.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat, arv, bsdf, coord


def material_bola():
    mat, arv, bsdf, coord = material_neve("Bola de neve", rugosidade=0.45, sss=0.3, escala_ruido=6.0, relevo=0.45)
    # Torrões: manchas um pouco mais frias e mais claras que tornam o giro legível.
    manchas = arv.nodes.new("ShaderNodeTexNoise")
    manchas.inputs["Scale"].default_value = 2.5
    manchas.inputs["Detail"].default_value = 4.0
    arv.links.new(coord.outputs["Object"], manchas.inputs["Vector"])
    rampa = arv.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].position = 0.35
    rampa.color_ramp.elements[0].color = (0.62, 0.70, 0.84, 1)
    rampa.color_ramp.elements[1].position = 0.65
    rampa.color_ramp.elements[1].color = (0.93, 0.95, 0.99, 1)
    arv.links.new(manchas.outputs["Fac"], rampa.inputs["Fac"])
    arv.links.new(rampa.outputs["Color"], bsdf.inputs["Base Color"])
    # Pontos dourados: o que outras pessoas deixaram e a bola recolheu no caminho.
    pontos = arv.nodes.new("ShaderNodeTexVoronoi")
    pontos.inputs["Scale"].default_value = 7.0
    arv.links.new(coord.outputs["Object"], pontos.inputs["Vector"])
    corte = arv.nodes.new("ShaderNodeMath")
    corte.operation = "LESS_THAN"
    corte.inputs[1].default_value = 0.06
    arv.links.new(pontos.outputs["Distance"], corte.inputs[0])
    forca = arv.nodes.new("ShaderNodeMath")
    forca.operation = "MULTIPLY"
    forca.inputs[1].default_value = 14.0
    arv.links.new(corte.outputs[0], forca.inputs[0])
    emissao = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    bsdf.inputs[emissao].default_value = (*OURO, 1)
    arv.links.new(forca.outputs[0], bsdf.inputs["Emission Strength"])
    return mat


def material_rastro(brilho):
    """Sulco (brilho=0): neve compactada, mais escura. Fio (brilho>0): o rastro dourado que fica."""
    mat = bpy.data.materials.new("Fio dourado" if brilho else "Sulco")
    mat.use_nodes = True
    bsdf = no_tipo(mat.node_tree, "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.72, 0.40, 1) if brilho else (0.16, 0.22, 0.36, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    emissao = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    bsdf.inputs[emissao].default_value = (*OURO, 1)
    bsdf.inputs["Emission Strength"].default_value = brilho
    return mat


def curva_rastro(cena, nome, largura, altura, material):
    """Curva que se revela atrás da bola; largura proporcional ao raio de cada momento."""
    curva = bpy.data.curves.new(nome, "CURVE")
    curva.dimensions = "3D"
    curva.bevel_depth = 1.0
    curva.bevel_resolution = 4
    curva.bevel_factor_mapping_end = "SPLINE"
    curva.use_fill_caps = False
    amostras = 200
    spline = curva.splines.new("POLY")
    spline.points.add(amostras - 1)
    for i in range(amostras):
        t = i / (amostras - 1)
        p = caminho(t)
        spline.points[i].co = (p.x, p.y, 0, 1)
        spline.points[i].radius = largura(t)
    obj = bpy.data.objects.new(nome, curva)
    obj.scale = (1, 1, 0.03)
    obj.location.z = altura
    cena.collection.objects.link(obj)
    obj.data.materials.append(material)
    return curva


def linear(obj):
    """Queda constante; cobre ações clássicas e as em camadas do Blender 4.4+."""
    acao = obj.animation_data.action
    curvas = list(getattr(acao, "fcurves", []) or [])
    for camada in getattr(acao, "layers", []):
        for faixa in camada.strips:
            for canal in getattr(faixa, "channelbags", []):
                curvas += list(canal.fcurves)
    for fc in curvas:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def neve_caindo(cena):
    """Duas camadas de flocos em velocidades diferentes; semente fixa para repetir o resultado."""
    import random
    acaso = random.Random(2026)
    mat = bpy.data.materials.new("Floco")
    mat.use_nodes = True
    bsdf = no_tipo(mat.node_tree, "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.9, 0.94, 1.0, 1)
    emissao = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
    bsdf.inputs[emissao].default_value = (0.8, 0.88, 1.0, 1)
    bsdf.inputs["Emission Strength"].default_value = 0.6
    for camada, (qtd, queda, deriva) in enumerate(((700, 3.0, 0.8), (500, 5.0, 1.4))):
        malha = bpy.data.meshes.new(f"Flocos {camada}")
        verts, faces = [], []
        for _ in range(qtd):
            cx, cy, cz = acaso.uniform(-12, 12), acaso.uniform(-9, 6), acaso.uniform(0, 7 + queda)
            t = acaso.uniform(0.008, 0.02)
            base = len(verts)
            verts += [(cx - t, cy, cz), (cx + t, cy, cz), (cx, cy - t, cz), (cx, cy + t, cz), (cx, cy, cz - t), (cx, cy, cz + t)]
            faces += [(base, base + 2, base + 5), (base + 2, base + 1, base + 5), (base + 1, base + 3, base + 5), (base + 3, base, base + 5),
                      (base + 2, base, base + 4), (base + 1, base + 2, base + 4), (base + 3, base + 1, base + 4), (base, base + 3, base + 4)]
        malha.from_pydata(verts, [], faces)
        obj = bpy.data.objects.new(f"Neve caindo {camada}", malha)
        cena.collection.objects.link(obj)
        obj.data.materials.append(mat)
        obj.location = (0, 0, 0)
        obj.keyframe_insert("location", frame=1)
        obj.location = (deriva, 0, -queda)
        obj.keyframe_insert("location", frame=QUADROS)
        linear(obj)


def montar(destino):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cena = bpy.context.scene
    cena.name = "Kanex Snowball"
    cena.render.fps = FPS
    cena.frame_start, cena.frame_end = 1, QUADROS
    try:
        cena.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        cena.render.engine = "BLENDER_EEVEE"
    cena.render.resolution_x, cena.render.resolution_y = 1280, 720
    for transformacao in ("AgX", "Filmic"):
        try:
            cena.view_settings.view_transform = transformacao
            break
        except TypeError:
            continue
    cena.view_settings.look = "None"
    cena.view_settings.exposure = -0.7
    cena.render.use_motion_blur = True
    ee = cena.eevee
    for attr, valor in (("taa_render_samples", 64), ("use_raytracing", True), ("use_shadows", True),
                        ("volumetric_tile_size", "4")):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, valor)
            except (TypeError, ValueError):
                pass

    mundo = bpy.data.worlds.new("Noite")
    cena.world = mundo
    mundo.use_nodes = True
    fundo = no_tipo(mundo.node_tree, "BACKGROUND")
    fundo.inputs["Color"].default_value = (*FUNDO, 1)
    fundo.inputs["Strength"].default_value = 1.0

    # Céu em degradê: azul profundo perto do horizonte, quase preto no alto (sem névoa
    # volumétrica, que no Eevee absorve a luz da lua inteira).
    arv_m = mundo.node_tree
    coord_m = arv_m.nodes.new("ShaderNodeTexCoord")
    sep = arv_m.nodes.new("ShaderNodeSeparateXYZ")
    arv_m.links.new(coord_m.outputs["Generated"], sep.inputs[0])
    ceu = arv_m.nodes.new("ShaderNodeValToRGB")
    ceu.color_ramp.elements[0].position = 0.5
    ceu.color_ramp.elements[0].color = (0.035, 0.055, 0.11, 1)
    ceu.color_ramp.elements[1].position = 0.75
    ceu.color_ramp.elements[1].color = (*FUNDO, 1)
    arv_m.links.new(sep.outputs["Z"], ceu.inputs["Fac"])
    arv_m.links.new(ceu.outputs["Color"], fundo.inputs["Color"])

    # Chão de neve com ondulações suaves.
    bpy.ops.mesh.primitive_plane_add(size=140, location=(0, 0, 0))
    chao = bpy.context.object
    chao.name = "Chao de neve"
    mod = chao.modifiers.new("Malha", "SUBSURF")
    mod.subdivision_type = "SIMPLE"
    mod.levels = mod.render_levels = 7
    tex = bpy.data.textures.new("Dunas", "CLOUDS")
    tex.noise_scale = 3.5
    desloc = chao.modifiers.new("Dunas", "DISPLACE")
    desloc.texture = tex
    desloc.strength = 0.05
    desloc.mid_level = 0.5
    mat_chao, _, bsdf_chao, _ = material_neve("Neve do chao", rugosidade=0.7, escala_ruido=30.0, relevo=0.25)
    bsdf_chao.inputs["Base Color"].default_value = (0.55, 0.64, 0.82, 1)
    chao.data.materials.append(mat_chao)
    bpy.ops.object.shade_smooth()

    # Amostras do caminho: a bola, o rastro e a câmera usam as mesmas.
    quadros = list(range(1, QUADROS + 1))
    ts = [progresso(f) for f in quadros]

    # Rastro: um sulco largo e, dentro dele, um fio dourado fino.
    sulco = curva_rastro(cena, "Sulco", lambda t: max(raio(t) * 0.6, 0.08), 0.03, material_rastro(0.0))
    fio = curva_rastro(cena, "Fio dourado", lambda t: 0.018 + raio(t) * 0.04, 0.045, material_rastro(2.6))
    # Rastros mais antigos, de quem passou antes, chegam do fundo e se juntam ao caminho.
    for i, (encontro, origem) in enumerate(((0.38, Vector((-9.0, 14.0, 0))), (0.62, Vector((6.0, 16.0, 0))))):
        destino_p = caminho(encontro)
        meio = Vector((origem.x * 0.4 + destino_p.x * 0.6, destino_p.y + 3.0, 0))
        dado = bpy.data.curves.new(f"Rastro antigo {i}", "CURVE")
        dado.dimensions = "3D"
        dado.bevel_depth = 0.03
        sp = dado.splines.new("POLY")
        sp.points.add(59)
        for j in range(60):
            u = j / 59
            q = (1 - u) ** 2 * origem + 2 * (1 - u) * u * meio + u * u * destino_p
            sp.points[j].co = (q.x, q.y, 0, 1)
        obj = bpy.data.objects.new(f"Rastro antigo {i}", dado)
        obj.scale = (1, 1, 0.03)
        obj.location.z = 0.03
        cena.collection.objects.link(obj)
        obj.data.materials.append(material_rastro(0.9))

    # A bola.
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0)
    bola = bpy.context.object
    bola.name = "Bola de neve"
    bpy.ops.object.shade_smooth()
    tex_b = bpy.data.textures.new("Torroes", "CLOUDS")
    tex_b.noise_scale = 0.5
    desloc_b = bola.modifiers.new("Torroes", "DISPLACE")
    desloc_b.texture = tex_b
    desloc_b.strength = 0.035
    desloc_b.texture_coords = "LOCAL"
    bola.data.materials.append(material_bola())
    bola.rotation_mode = "QUATERNION"

    giro = Quaternion()
    anterior = caminho(ts[0])
    for f, t in zip(quadros, ts):
        p = caminho(t)
        r = raio(t)
        passo = p - anterior
        dist = passo.length
        if dist > 1e-6:
            eixo = Vector((0, 0, 1)).cross(passo.normalized())
            giro = Quaternion(eixo, dist / r) @ giro
        anterior = p
        bola.location = (p.x, p.y, r * 0.93)  # afunda um pouco na neve fofa
        bola.scale = (r, r, r)
        bola.rotation_quaternion = giro
        bola.keyframe_insert("location", frame=f)
        bola.keyframe_insert("scale", frame=f)
        bola.keyframe_insert("rotation_quaternion", frame=f)
        for curva in (sulco, fio):
            curva.bevel_factor_end = max(t - 0.004, 0.0)
            curva.keyframe_insert("bevel_factor_end", frame=f)
    # Um quadro-chave por quadro: a interpolação padrão já segue o caminho calculado.

    # Luz: contraluz dourada atrás da bola, preenchimento frio e um recorte.
    def luz(nome, tipo, energia, cor, loc, tamanho=None):
        dado = bpy.data.lights.new(nome, tipo)
        dado.energy = energia
        dado.color = cor
        if tamanho is not None:
            dado.size = tamanho
        obj = bpy.data.objects.new(nome, dado)
        obj.location = loc
        cena.collection.objects.link(obj)
        return obj

    contraluz = luz("Contraluz dourada", "AREA", 450, OURO, (3.5, 13.0, 3.2), tamanho=1.5)
    contraluz.data.spread = math.radians(40)
    preench = luz("Preenchimento frio", "AREA", 60, (0.45, 0.60, 1.0), (-4.0, -8.0, 4.0), tamanho=8.0)
    sol = luz("Lua", "SUN", 0.9, (0.62, 0.74, 1.0), (0, 0, 10))
    sol.data.angle = math.radians(2.0)
    sol.rotation_euler = (math.radians(64), 0, math.radians(35))

    # Câmera baixa que acompanha a bola com atraso e termina perto dela.
    cam_dado = bpy.data.cameras.new("Camera")
    cam_dado.lens = 38
    cam_dado.dof.use_dof = True
    cam_dado.dof.aperture_fstop = 2.2
    cam = bpy.data.objects.new("Camera", cam_dado)
    cena.collection.objects.link(cam)
    cena.camera = cam
    alvo = bpy.data.objects.new("Alvo", None)
    cena.collection.objects.link(alvo)
    cam_dado.dof.focus_object = alvo
    for f, t in zip(quadros, ts):
        p = caminho(t)
        r = raio(t)
        foco = Vector((p.x, p.y, r * 0.9))
        lerp = suave(t)
        cam.location = Vector((p.x - 0.6, -5.2 - 3.0 * r, 0.9 + 1.2 * r))
        mira = Vector((p.x - 1.1 - 0.8 * lerp, p.y * 0.5, 0.25 + 0.6 * r))
        cam.rotation_euler = (mira - cam.location).to_track_quat("-Z", "Y").to_euler()
        alvo.location = foco
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        alvo.keyframe_insert("location", frame=f)
    # Contraluz segue a bola de longe para manter o halo.
    for f, t in zip(quadros, ts):
        p = caminho(t)
        contraluz.location = (p.x + 1.5, p.y + 6.0, 2.2)
        contraluz.rotation_euler = (Vector((p.x, p.y, 0.4)) - contraluz.location).to_track_quat("-Z", "Y").to_euler()
        contraluz.keyframe_insert("location", frame=f)
        contraluz.keyframe_insert("rotation_euler", frame=f)
    preench.rotation_euler = (Vector((0, 2, 0)) - preench.location).to_track_quat("-Z", "Y").to_euler()

    neve_caindo(cena)

    destino.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(destino / "bola_de_neve.blend"))
    return cena


def renderizar(cena, destino, previa):
    pasta = destino / "quadros"
    pasta.mkdir(exist_ok=True)
    cena.render.image_settings.file_format = "PNG"
    if previa:
        cena.render.resolution_percentage = 50
        for f in (1, 60, 120):
            cena.frame_set(f)
            cena.render.filepath = str(pasta / f"previa_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        cena.render.resolution_percentage = 100
        cena.render.filepath = str(pasta / "q_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    saida, so_previa = args()
    renderizar(montar(saida), saida, so_previa)
