"""Biblioteca comum das peças da Alto Relevo no Blender.

Unidades: metros (uma peça de 12 cm mede 0.12). Toda peça fica apoiada em z = 0.
Uso típico, dentro de uma peça:  from lib import *
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

RAIZ = Path(__file__).resolve().parents[2]
WEB = False  # True quando exportando o GLB do site: malhas mais leves
FONTES = Path.home() / ".local/share/fonts/montserrat"

# ---------------------------------------------------------------- cores ----
# Filamentos que existem no mercado, nomeados como no carretel.
FILAMENTO = {
    "vinho": "#4a1020",
    "dourado": "#dba140",
    "dourado_escuro": "#a9762b",
    "creme": "#f2e6cf",
    "branco": "#f4f1ea",
    "preto": "#1d1a1b",
    "cinza": "#8f8c88",
    "azul": "#1f4f8a",
    "azul_claro": "#5aa6d6",
    "verde": "#3f7d3a",
    "verde_claro": "#8fbf5a",
    "terra": "#a8743f",
    "laranja": "#e8742c",
    "vermelho": "#c23a2e",
    "rosa": "#e58aa6",
    "lilas": "#9b7cc8",
    "amarelo": "#f2c230",
    "turquesa": "#2aa7a0",
}


def srgb(hexstr: str) -> tuple[float, float, float, float]:
    """Hex sRGB -> RGBA linear (o Blender trabalha em linear)."""
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def cor(nome_ou_hex: str):
    return srgb(FILAMENTO.get(nome_ou_hex, nome_ou_hex))


# ------------------------------------------------------------- materiais ----
_cache: dict[str, bpy.types.Material] = {}


CAMADA = 0.00016  # altura de camada real (m): 0,16 mm


def _camadas_e_chanfro(nt, b, camada=CAMADA, raio_chanfro=0.00045, forca=1.0):
    """Normal da peça impressa: quinas arredondadas (nó Bevel, sem mexer na malha) +
    linhas de camada reais (cristas arredondadas a cada 0,16 mm no Z do objeto)."""
    n = nt.nodes
    coord = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs[0])
    # fase dentro da camada (0..1) -> perfil de crista arredondada: sqrt(1 - (2f-1)^2)
    div = n.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.inputs[1].default_value = camada
    nt.links.new(sep.outputs["Z"], div.inputs[0])
    fr = n.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(div.outputs[0], fr.inputs[0])
    m2 = n.new("ShaderNodeMath"); m2.operation = "MULTIPLY_ADD"; m2.inputs[1].default_value = 2.0; m2.inputs[2].default_value = -1.0
    nt.links.new(fr.outputs[0], m2.inputs[0])
    sq = n.new("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 2.0
    nt.links.new(m2.outputs[0], sq.inputs[0])
    um = n.new("ShaderNodeMath"); um.operation = "SUBTRACT"; um.inputs[0].default_value = 1.0
    nt.links.new(sq.outputs[0], um.inputs[1])
    raiz = n.new("ShaderNodeMath"); raiz.operation = "SQRT"
    nt.links.new(um.outputs[0], raiz.inputs[0])
    bev = n.new("ShaderNodeBevel"); bev.samples = 8; bev.inputs["Radius"].default_value = raio_chanfro
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = forca
    bump.inputs["Distance"].default_value = camada * 0.18
    nt.links.new(raiz.outputs[0], bump.inputs["Height"])
    nt.links.new(bev.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if "Coat Normal" in b.inputs:
        nt.links.new(bev.outputs["Normal"], b.inputs["Coat Normal"])
    # pequena variação de brilho na superfície (o bico nunca deposita igual)
    ru = n.new("ShaderNodeTexNoise"); ru.inputs["Scale"].default_value = 180.0
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = b.inputs["Roughness"].default_value - 0.05
    mr.inputs["To Max"].default_value = b.inputs["Roughness"].default_value + 0.05
    nt.links.new(coord.outputs["Object"], ru.inputs["Vector"])
    nt.links.new(ru.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])


def filamento(cor_nome: str, tipo: str = "pla", camadas: bool = True) -> bpy.types.Material:
    """Material de peça impressa em FDM, com camadas de 0,16 mm e quinas arredondadas.

    tipo: pla (fosco acetinado), seda (brilho sedoso), petg (translúcido),
          tpu (borracha), metal (argola de chaveiro, parafuso; sem camadas).
    """
    chave = f"{tipo}:{cor_nome}:{camadas}"
    if chave in _cache:
        return _cache[chave]
    m = bpy.data.materials.new(f"{tipo}-{cor_nome}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    c = cor(cor_nome)
    b.inputs["Base Color"].default_value = c
    b.inputs["IOR"].default_value = 1.5
    if tipo == "pla":
        b.inputs["Roughness"].default_value = 0.4
        b.inputs["Specular IOR Level"].default_value = 0.5
        # PLA deixa passar um pouco de luz nas bordas finas
        b.inputs["Subsurface Weight"].default_value = 0.08
        b.inputs["Subsurface Radius"].default_value = (0.002, 0.0015, 0.001)
        b.inputs["Subsurface Scale"].default_value = 1.0
    elif tipo == "seda":
        # PLA seda: quase metálico, brilho longo ao longo das camadas
        b.inputs["Roughness"].default_value = 0.2
        b.inputs["Metallic"].default_value = 0.35
        b.inputs["Specular IOR Level"].default_value = 1.0
        b.inputs["Anisotropic"].default_value = 0.6
        b.inputs["Coat Weight"].default_value = 0.3
        b.inputs["Coat Roughness"].default_value = 0.1
        b.inputs["Specular Tint"].default_value = c
    elif tipo == "petg":
        b.inputs["Roughness"].default_value = 0.14
        b.inputs["Transmission Weight"].default_value = 0.8
        b.inputs["IOR"].default_value = 1.57
    elif tipo == "tpu":
        b.inputs["Roughness"].default_value = 0.6
        b.inputs["Specular IOR Level"].default_value = 0.3
    elif tipo == "metal":
        b.inputs["Metallic"].default_value = 1.0
        b.inputs["Roughness"].default_value = 0.24
    if camadas and tipo != "metal":
        _camadas_e_chanfro(nt, b, forca=0.6 if tipo == "tpu" else 1.0)
    m.diffuse_color = c  # usado no export GLB / viewport
    _cache[chave] = m
    return m


def emissivo(cor_nome: str, forca: float = 6.0) -> bpy.types.Material:
    m = bpy.data.materials.new(f"luz-{cor_nome}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = cor(cor_nome)
    e.inputs["Strength"].default_value = forca
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def aplicar(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------- cena ----
def nova_cena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _cache.clear()
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    return s


def ligar(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def mesh_de_bmesh(nome: str, bm: bmesh.types.BMesh, suave=True):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    if suave:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    return ligar(ob)


def selecionar(*objs, ativo=None):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ativo or objs[0]


def aplicar_mods(obj):
    selecionar(obj)
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    return obj


def chanfro(obj, largura=0.0008, segmentos=3, angulo=40):
    """Arredonda as quinas como numa peça impressa de verdade (nada fica cortante)."""
    m = obj.modifiers.new("chanfro", "BEVEL")
    m.width = largura
    m.segments = segmentos
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angulo)
    m.harden_normals = False
    return m


def suavizar_por_angulo(obj, angulo=35):
    """Smooth by angle (Blender 4.1+): suaviza curvas e mantém quinas vivas."""
    selecionar(obj)
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angulo))
    except Exception:
        bpy.ops.object.shade_smooth()
    return obj


def texto(conteudo: str, tamanho: float, altura: float, peso="ExtraBold", nome="texto", alinhar="CENTER"):
    """Texto Montserrat extrudado, convertido em malha. Base em z = 0."""
    cu = bpy.data.curves.new(nome, "FONT")
    cu.body = conteudo
    cu.font = bpy.data.fonts.load(str(FONTES / f"Montserrat-{peso}.ttf"), check_existing=True)
    cu.size = tamanho
    cu.extrude = altura / 2
    cu.align_x = alinhar
    cu.align_y = "CENTER"
    cu.resolution_u = 6
    ob = ligar(bpy.data.objects.new(nome, cu))
    ob.location.z = altura / 2
    selecionar(ob)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = bpy.context.active_object
    me.name = nome
    return me


def booleano(alvo, ferramenta, op="DIFFERENCE", apagar=True):
    m = alvo.modifiers.new("bool", "BOOLEAN")
    m.operation = op
    m.object = ferramenta
    m.solver = "EXACT"
    aplicar_mods(alvo)
    if apagar:
        bpy.data.objects.remove(ferramenta, do_unlink=True)
    return alvo


def caixa_arredondada(nome, lx, ly, lz, raio, segmentos=8):
    """Bloco com cantos arredondados em planta (como uma placa impressa)."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = nome
    ob.scale = (lx, ly, lz)
    bpy.ops.object.transform_apply(scale=True)
    ob.location.z = lz / 2
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    verticais = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized().z) > 0.99]
    bmesh.ops.bevel(bm, geom=verticais, offset=raio, segments=segmentos, affect="EDGES", profile=0.5)
    bm.to_mesh(ob.data)
    bm.free()
    bpy.ops.object.transform_apply(location=True)
    return ob


def z_minimo(objs):
    """Menor z real (vértices, já com modificadores) — o bound_box de peça girada mente."""
    deps = bpy.context.evaluated_depsgraph_get()
    zs = []
    for o in objs:
        if o.type != "MESH":
            zs += [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
            continue
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        mw = o.matrix_world
        if me.vertices:
            zs.append(min((mw @ v.co).z for v in me.vertices))
        ev.to_mesh_clear()
    return min(zs)


def apoiar_no_chao(objs):
    bpy.context.view_layer.update()
    zmin = z_minimo(objs)
    for o in objs:
        o.location.z -= zmin


def bbox(objs):
    """Caixa envolvente real (vértices avaliados): o bound_box guardado pode estar velho."""
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        if o.type == "MESH":
            ev = o.evaluated_get(deps)
            me = ev.to_mesh()
            mw = o.matrix_world
            pts += [mw @ v.co for v in me.vertices]
            ev.to_mesh_clear()
        else:
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    if not pts:
        pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


# -------------------------------------------------------------- estúdio ----
FUNDO = "#2e0a15"  # vinho da marca, um tom acima do fundo do site


def estudio(objs, azimute=-32, elevacao=22, focal=85, folga=1.18, alvo_z=None, fundo=FUNDO):
    """Fundo infinito vinho, 3 softboxes quentes e câmera enquadrando as peças em 4:5."""
    s = bpy.context.scene
    lo, hi = bbox(objs)
    centro = (lo + hi) / 2
    tam = hi - lo
    raio = max(tam.length / 2, 0.02)
    escala = max(raio / 0.08, 0.6)  # estúdio cresce com a peça

    # fundo: chão + curva + parede (cove), uma malha só. No espaço local a câmera
    # olha para +y; o chão vem da frente e a parede sobe atrás da peça.
    bm = bmesh.new()
    R = 0.3 * escala
    pts = [(-1.6 * escala, 0.0), (0.0, 0.0)]
    for i in range(1, 13):
        a = math.radians(90 * i / 12)
        pts.append((R * math.sin(a), R - R * math.cos(a)))
    pts.append((R, 1.6 * escala))
    largura = 4.0 * escala
    linhas = []
    for y, z in pts:
        linhas.append((bm.verts.new((-largura / 2, y, z)), bm.verts.new((largura / 2, y, z))))
    for (a0, b0), (a1, b1) in zip(linhas, linhas[1:]):
        bm.faces.new((a0, b0, b1, a1))
    fundo_ob = mesh_de_bmesh("fundo", bm)
    az = math.radians(azimute)
    fundo_ob.rotation_euler.z = az
    atras = Vector((-math.sin(az), math.cos(az), 0))
    fundo_ob.location = Vector((centro.x, centro.y, 0)) + atras * (raio * 1.5)
    mf = bpy.data.materials.new("fundo")
    mf.use_nodes = True
    bf = mf.node_tree.nodes["Principled BSDF"]
    bf.inputs["Base Color"].default_value = srgb(fundo)
    bf.inputs["Roughness"].default_value = 0.8
    bf.inputs["Specular IOR Level"].default_value = 0.2
    aplicar(fundo_ob, mf)

    # câmera
    cam_d = bpy.data.cameras.new("camera")
    cam_d.lens = focal
    cam_d.sensor_width = 36
    cam = ligar(bpy.data.objects.new("camera", cam_d))
    alvo = Vector((centro.x, centro.y, alvo_z if alvo_z is not None else centro.z))
    az, el = math.radians(azimute), math.radians(elevacao)
    direcao = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    # distância para caber: usa a menor abertura (horizontal no 4:5)
    # sensor_fit AUTO: os 36 mm ficam no lado maior (vertical); a abertura menor é a horizontal
    fov = 2 * math.atan((36 * 0.8 / 2) / focal)
    dist = raio * folga / math.sin(fov / 2)
    cam.location = alvo + direcao * dist
    cam.rotation_euler = (alvo - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_d.clip_start = dist * 0.05
    cam_d.clip_end = dist * 20
    cam_d.dof.use_dof = True
    cam_d.dof.focus_distance = dist
    cam_d.dof.aperture_fstop = 11
    s.camera = cam

    # luzes (softboxes): principal acima-esquerda, recorte atrás-direita, preenchimento
    def softbox(nome, pos, energia, tamanho, cor_hex):
        ld = bpy.data.lights.new(nome, "AREA")
        ld.shape = "RECTANGLE"
        ld.size = tamanho * escala
        ld.size_y = tamanho * escala * 0.7
        ld.energy = energia * escala**2
        ld.color = srgb(cor_hex)[:3]
        lo_ = ligar(bpy.data.objects.new(nome, ld))
        lo_.location = alvo + Vector(pos) * escala
        lo_.rotation_euler = (alvo - lo_.location).to_track_quat("-Z", "Y").to_euler()
        return lo_

    rot = Matrix.Rotation(az, 3, "Z")
    softbox("principal", rot @ Vector((-0.32, -0.3, 0.38)), 9, 0.45, "#fff8ee")
    softbox("recorte", rot @ Vector((0.34, 0.28, 0.3)), 7, 0.3, "#ffe6c4")
    softbox("preenchimento", rot @ Vector((0.4, -0.35, 0.08)), 2.5, 0.5, "#f3eef0")

    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = srgb("#2a0911")
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
    s.world = w
    return cam


# ---------------------------------------------------------------- saída ----
VISTA = "AgX"  # "AgX" (fotográfico) ou "Khronos PBR Neutral" (cor fiel)
CONTRASTE = "Punchy"


def configurar_render(largura=1280, altura=1600, amostras=128, transparente=False):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = amostras
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.015
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 10
    s.cycles.diffuse_bounces = 4
    s.cycles.glossy_bounces = 4
    s.cycles.transmission_bounces = 10
    s.cycles.sample_clamp_indirect = 8.0
    s.cycles.use_light_tree = True
    s.render.threads_mode = "AUTO"
    s.render.resolution_x = largura
    s.render.resolution_y = altura
    s.render.resolution_percentage = 100
    s.render.film_transparent = transparente
    s.view_settings.view_transform = VISTA
    if VISTA == "AgX":
        try:
            s.view_settings.look = f"AgX - {CONTRASTE}"
        except TypeError:
            pass
    print("VIEW", s.view_settings.view_transform, s.view_settings.look)
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA" if transparente else "RGB"
    s.render.image_settings.color_depth = "8"


def renderizar(caminho: Path, **kw):
    configurar_render(**kw)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(caminho)
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {caminho}")


def exportar_glb(objs, caminho: Path):
    """GLB só com as peças (sem estúdio). Modificadores aplicados."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    selecionar(*objs)
    bpy.ops.export_scene.gltf(
        filepath=str(caminho),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_normals=True,
        export_texcoords=False,
        export_materials="EXPORT",
        # a litofania guarda a luminosidade no atributo de cor "brilho" (vira COLOR_0)
        export_vertex_color="NAME",
        export_vertex_color_name="brilho",
        export_all_vertex_colors=False,
        export_active_vertex_color_when_no_material=False,
        export_cameras=False,
        export_lights=False,
    )
    print(f"GLB {caminho}")


# ------------------------------------------------- contornos 2D -> malha ----
import subprocess
import tempfile

_TMP = Path(tempfile.gettempdir()) / "alto-relevo-svg"


def _svg_para_curvas(svg: Path, nome: str):
    antes = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=str(svg))
    novos = [o for o in bpy.data.objects if o not in antes and o.type == "CURVE"]
    selecionar(*novos)
    if len(novos) > 1:
        bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = nome
    return ob


def textos_alinhados(conteudo: str, camadas: list[tuple[str, float, float, float]], largura: float,
                     peso="ExtraBold", entre_letras=-8, fechar=0.0, entrelinha=-1 / 6):
    """Gera várias camadas 2D do mesmo texto, alinhadas entre si, e extruda cada uma.

    camadas: [(nome, dilatacao_relativa, z_base, espessura)], dilatação em fração da
    altura da letra (0 = letra exata; 0.12 = contorno engordado, como base de chaveiro).
    largura: largura final (m) da camada mais larga.
    entrelinha: espaço entre linhas, em fração do corpo da letra (negativo aproxima).
    fechar: nas camadas dilatadas, fecha vãos menores que isso (fração da altura da letra),
    para o contorno de duas linhas virar uma peça só sem engordar o desenho.
    """
    _TMP.mkdir(exist_ok=True)
    fonte = FONTES / f"Montserrat-{peso}.ttf"
    pt = 240
    objs = []
    for nome, dil, _, _ in camadas:
        raio = max(0, round(dil * pt * 0.72))
        pbm = _TMP / f"{nome}.pbm"
        svg = _TMP / f"{nome}.svg"
        cmd = ["magick", "-background", "white", "-fill", "black", "-font", str(fonte),
               "-pointsize", str(pt), "-kerning", str(entre_letras), "-gravity", "center", "-interline-spacing", str(round(entrelinha * pt)), f"label:{conteudo}",
               "-bordercolor", "white", "-border", "100"]
        if raio:
            cmd += ["-morphology", "Erode", f"Disk:{raio}"]  # fundo branco: erodir o branco engorda a letra
            if fechar:
                # fechamento do preto (erode e depois dilata o branco): junta as linhas sem engordar
                r = round(fechar * pt * 0.72)
                cmd += ["-morphology", "Erode", f"Disk:{r}", "-morphology", "Dilate", f"Disk:{r}"]
        cmd += ["-threshold", "50%", str(pbm)]
        subprocess.run(cmd, check=True)
        subprocess.run(["potrace", "-s", "--turdsize", "20", "--alphamax", "1.1", "-o", str(svg), str(pbm)], check=True)
        objs.append(_svg_para_curvas(svg, nome))
    return _extrudar_camadas(objs, camadas, largura)


def mascaras_em_relevo(pbms: list[Path], camadas: list[tuple[str, float, float, float]], largura: float):
    """Como textos_alinhados, mas a partir de máscaras PBM do mesmo tamanho (preto = cheio)."""
    _TMP.mkdir(exist_ok=True)
    objs = []
    for pbm, (nome, _, _, _) in zip(pbms, camadas):
        svg = _TMP / f"{nome}.svg"
        subprocess.run(["potrace", "-s", "--turdsize", "30", "--alphamax", "1.0", "--opttolerance", "0.4",
                        "-o", str(svg), str(pbm)], check=True)
        objs.append(_svg_para_curvas(svg, nome))
    return _extrudar_camadas(objs, camadas, largura)


def _extrudar_camadas(objs, camadas, largura):
    # escala/posição comuns, a partir da camada mais larga
    lo, hi = bbox(objs)
    s = largura / (hi.x - lo.x)
    c = (lo + hi) / 2
    malhas = []
    for ob, (nome, _, z0, esp) in zip(objs, camadas):
        ob.data.dimensions = "2D"
        ob.data.fill_mode = "BOTH"
        for sp in ob.data.splines:
            sp.resolution_u = 8
        selecionar(ob)
        bpy.ops.object.convert(target="MESH")  # placa plana preenchida
        me = bpy.context.active_object
        me.matrix_world = Matrix.Translation((-c.x * s, -c.y * s, 0)) @ Matrix.Diagonal((s, s, s, 1)) @ me.matrix_world
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bm = bmesh.new()
        bm.from_mesh(me.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        for f in bm.faces:
            if f.normal.z < 0:
                f.normal_flip()
        ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        for v in ext["geom"]:
            if isinstance(v, bmesh.types.BMVert):
                v.co.z += esp
        for v in bm.verts:
            v.co.z += z0
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me.data)
        bm.free()
        me.name = nome
        malhas.append(me)
    return malhas


# --------------------------------------------------------------- gravidade ----
def _verts_mundo(objs):
    deps = bpy.context.evaluated_depsgraph_get()
    vs, polys = [], []
    for o in objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        n0 = len(vs)
        vs += [o.matrix_world @ v.co for v in me.vertices]
        polys += [tuple(n0 + i for i in p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
    return vs, polys


def pousar_na_face(ob):
    """Gira o objeto para que ele se apoie numa face do casco convexo (dado não fica na quina)."""
    from mathutils import Vector as V
    bpy.context.view_layer.update()
    vs, _ = _verts_mundo([ob])
    bm = bmesh.new()
    for v in vs:
        bm.verts.new(v)
    casco = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    faces = [f for f in casco["geom"] if isinstance(f, bmesh.types.BMFace)]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    f = min(faces, key=lambda f: f.normal.z)
    rot = f.normal.rotation_difference(V((0, 0, -1))).to_matrix().to_4x4()
    centro = sum(vs, V()) / len(vs)
    bm.free()
    ob.matrix_world = Matrix.Translation(centro) @ rot @ Matrix.Translation(-centro) @ ob.matrix_world


def assentar(grupos, apoios=(), sobra=0.00005):
    """Deixa cair cada grupo (lista de objetos que se movem juntos) até encostar na mesa
    (z = 0) ou no que já está embaixo. Os grupos caem na ordem dada."""
    from mathutils import Vector as V
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    postos = []  # (verts, bvh)
    for a in apoios:
        vs, ps = _verts_mundo([a])
        postos.append((vs, BVHTree.FromPolygons(vs, ps)))
    topo = max((v.z for vs, _ in postos for v in vs), default=0.0)
    baixo = V((0, 0, -1))
    for g in grupos:
        vs, ps = _verts_mundo(g)
        # sobe acima de tudo (sem sair do lugar em x/y) e depois cai
        sobe = topo + 0.01 - min(v.z for v in vs)
        vs = [v + V((0, 0, sobe)) for v in vs]
        queda = min(v.z for v in vs)  # até a mesa
        arvore_g = BVHTree.FromPolygons(vs, ps)
        for pvs, parv in postos:
            for v in vs:
                hit = parv.ray_cast(v, baixo)
                if hit[0] is not None:
                    queda = min(queda, v.z - hit[0].z)
            for v in pvs:  # quinas do apoio que batem na face de baixo do grupo
                hit = arvore_g.ray_cast(v, V((0, 0, 1)))
                if hit[0] is not None:
                    queda = min(queda, hit[0].z - v.z)
        dz = sobe - queda + sobra
        for o in g:
            o.matrix_world = Matrix.Translation((0, 0, dz)) @ o.matrix_world
        bpy.context.view_layer.update()
        vs = [v + V((0, 0, dz - sobe)) for v in vs]
        postos.append((vs, BVHTree.FromPolygons(vs, ps)))
        topo = max(topo, max(v.z for v in vs))


def cortar_abaixo(ob, z):
    """Corta a malha num plano horizontal (z do mundo), apaga o que fica embaixo e tampa."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(ob.matrix_world)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7,
                               plane_co=Vector((0, 0, z)), plane_no=Vector((0, 0, 1)), clear_inner=True)
    borda = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if borda:
        novas = bmesh.ops.holes_fill(bm, edges=borda)["faces"]
        for f in novas:
            f.smooth = False
    bm.transform(ob.matrix_world.inverted())
    bm.to_mesh(me)
    bm.free()
