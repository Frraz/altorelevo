"""Suporte de celular de mesa em PLA, com um celular apoiado de verdade.

Perfil lateral exato, extrudado na largura: base de 6 mm, lábio frontal de 11 mm,
encosto inclinado 28° com reforço traseiro e passagem para o cabo. O celular é posto
pela geometria: costas no plano do encosto, desliza até a quina tocar o piso do vão;
o lábio é desenhado para encostar na frente do aparelho.
"""
import math
import subprocess

import bmesh
import bpy
from lib import *
from lib import FONTES, RAIZ
from mathutils import Matrix, Vector

CAMERA = dict(azimute=-32, elevacao=14, folga=1.12, focal=85)
CENA = dict(mesa="carvalho", props=("livros", "suculenta"))

ANG = math.radians(28)  # inclinação do encosto (a partir da vertical)
LARG = 0.076  # largura do suporte (x)
TB = 0.006  # espessura da base
TS = 0.007  # espessura do encosto
LS = 0.112  # comprimento do encosto
T_CEL, H_CEL, W_CEL = 0.0085, 0.152, 0.0715  # celular: espessura, altura, largura
LIP_H = 0.011  # altura do lábio acima do piso do vão
LIP_E = 0.006  # espessura do lábio

D = Vector((0, math.sin(ANG), math.cos(ANG)))  # sobe pelo encosto (para trás, +y)
N = Vector((0, -math.cos(ANG), math.sin(ANG)))  # normal da face do encosto, para a frente
M = -N  # para dentro do encosto


def prisma(nome, pontos_yz, x0, x1):
    """Extruda um polígono do plano YZ entre x0 e x1."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in pontos_yz]
    b = [bm.verts.new((x1, y, z)) for y, z in pontos_yz]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(pontos_yz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_de_bmesh(nome, bm, suave=False)


def caixa(nome, lx, ly, lz, centro):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centro)
    ob = bpy.context.active_object
    ob.name = nome
    ob.scale = (lx, ly, lz)
    bpy.ops.object.transform_apply(scale=True)
    return ob


TELA_PNG = RAIZ / "models/assets/tex/tela-celular.png"


def gerar_tela():
    """Tela de bloqueio (10 px/mm): papel de parede em manchas desfocadas, data, hora,
    câmera frontal, barra inferior, cantos arredondados e a borda preta do painel."""
    if TELA_PNG.exists():
        return
    TELA_PNG.parent.mkdir(parents=True, exist_ok=True)
    w, h = 703, 1508
    fonte = str(FONTES / "Montserrat-SemiBold.ttf")
    fonte_fina = str(FONTES / "Montserrat-Medium.ttf")
    subprocess.run([
        "magick", "-size", f"{w}x{h}", "xc:#10172a",
        "(", "-size", f"{w}x{h}", "xc:none",
        "-fill", "#e9844a", "-draw", "circle 540,1180 540,1560",
        "-fill", "#b8437a", "-draw", "circle 110,860 110,1200",
        "-fill", "#2c7190", "-draw", "circle 620,330 620,640",
        "-fill", "#f4c07a", "-draw", "circle 230,1430 230,1640",
        "-fill", "#5a3d8f", "-draw", "circle 150,240 150,470",
        "-blur", "0x150", ")", "-composite",
        "-attenuate", "0.12", "+noise", "Gaussian",
        "-gravity", "north", "-fill", "#fbf3e8",
        "-font", fonte_fina, "-pointsize", "34", "-annotate", "+0+205", "terça-feira, 22 de dezembro",
        "-font", fonte, "-pointsize", "200", "-annotate", "+0+245", "10:42",
        "-gravity", "northwest",
        "-fill", "#ffffffd0", "-draw", "roundrectangle 256,1462 446,1472 5,5",
        "-fill", "#050505", "-draw", "circle 351,58 351,76",
        "(", "-size", f"{w}x{h}", "xc:black", "-fill", "white", "-draw", f"roundrectangle 13,13 {w - 14},{h - 14} 82,82", ")",
        "-compose", "multiply", "-composite",
        str(TELA_PNG),
    ], check=True)


def _mat(nome, cor_hex, rough, metal=0.0, coat=0.0, coat_rough=0.05):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb(cor_hex)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = coat_rough
    return m


def _cilindro(nome, r, z0, z1, x, y, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    ob = bpy.context.active_object
    ob.name = nome
    chanfro(ob, min(0.00025, (z1 - z0) / 3), 3, 40)
    aplicar_mods(ob)
    aplicar(ob, mat)
    return ob


def celular():
    """Aparelho realista: moldura de alumínio, vidro na frente e atrás, módulo de câmera
    com duas lentes e flash, botões laterais e tela de bloqueio acesa.

    Montado deitado (frente para +z, z = 0 nas costas) e depois posto de pé com a frente
    para -y, as costas em y = 0 e a base em z = 0, como o resto do arquivo espera."""
    gerar_tela()
    R = 0.0095  # raio dos cantos em planta
    T = T_CEL
    metal = _mat("celular-aluminio", "#55585f", 0.24, metal=1.0)
    vidro_tras = _mat("celular-vidro-fosco", "#2f3644", 0.38, coat=1.0, coat_rough=0.3)
    vidro_cam = _mat("celular-vidro-camera", "#262c38", 0.08, coat=1.0, coat_rough=0.02)
    lente = _mat("celular-lente", "#04060a", 0.03, coat=1.0, coat_rough=0.0)
    lente.node_tree.nodes["Principled BSDF"].inputs["Coat Tint"].default_value = srgb("#9fb3ff")
    flash = _mat("celular-flash", "#ece4d2", 0.35)

    corpo = caixa_arredondada("celular", W_CEL, H_CEL, T, R, 20)
    b = corpo.modifiers.new("borda", "BEVEL")
    b.width = 0.0011
    b.segments = 5
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(30)
    aplicar_mods(corpo)
    aplicar(corpo, metal)

    def placa(nome, lx, ly, lz, r, z0, mat, x=0.0, y=0.0):
        ob = caixa_arredondada(nome, lx, ly, lz, r, 20)
        ob.location = (x, y, z0)
        bpy.ops.object.transform_apply(location=True)
        chanfro(ob, min(0.0003, lz / 3), 3, 30)
        aplicar_mods(ob)
        aplicar(ob, mat)
        return ob

    # costas de vidro fosco (0,05 mm além do alumínio) e o módulo da câmera
    partes = [corpo, placa("vidro-tras", W_CEL - 0.0012, H_CEL - 0.0012, 0.0005, R - 0.0006, -0.00005, vidro_tras)]
    cx, cy, lado = W_CEL / 2 - 0.0035 - 0.0145, H_CEL / 2 - 0.0035 - 0.0145, 0.029
    z_mod = -0.00005 - 0.0012
    partes.append(placa("modulo-camera", lado, lado, 0.0012, 0.0065, z_mod, vidro_cam, cx, cy))
    for dx, dy in ((-0.0068, 0.0068), (0.0068, -0.0068)):
        partes.append(_cilindro("anel-lente", 0.0056, z_mod - 0.0011, z_mod + 0.0001, cx + dx, cy + dy, metal))
        partes.append(_cilindro("lente", 0.0043, z_mod - 0.0013, z_mod - 0.0009, cx + dx, cy + dy, lente))
    partes.append(_cilindro("flash", 0.0019, z_mod - 0.0002, z_mod + 0.0001, cx + 0.0068, cy + 0.0068, flash))
    # botões: liga/desliga à direita, volume à esquerda (vistos de frente)
    for x, y, comp in ((W_CEL / 2, 0.022, 0.018), (-W_CEL / 2, 0.036, 0.011), (-W_CEL / 2, 0.021, 0.011)):
        bt = caixa("botao", 0.0012, comp, 0.0026, (x + math.copysign(0.0002, x), y, T / 2))
        chanfro(bt, 0.0004, 3, 40)
        aplicar_mods(bt)
        aplicar(bt, metal)
        partes.append(bt)
    selecionar(*partes, ativo=corpo)
    bpy.ops.object.join()
    corpo = bpy.context.active_object
    corpo.name = "celular"
    suavizar_por_angulo(corpo, 30)

    # vidro da frente com a tela: a imagem já traz a borda preta e os cantos do painel
    tela = placa("tela", W_CEL - 0.0012, H_CEL - 0.0012, 0.0005, R - 0.0006, T - 0.00045, bpy.data.materials.new("tela"))
    suavizar_por_angulo(tela, 30)
    mt = tela.data.materials[0]
    mt.use_nodes = True
    nt = mt.node_tree
    bt = nt.nodes["Principled BSDF"]
    bt.inputs["Base Color"].default_value = (0.003, 0.003, 0.004, 1)
    bt.inputs["Roughness"].default_value = 0.02
    bt.inputs["Specular IOR Level"].default_value = 0.4
    coord = nt.nodes.new("ShaderNodeTexCoord")
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(TELA_PNG), check_existing=True)
    img.extension = "CLIP"
    # depois de posto de pé (transformação aplicada): x = largura, z = altura
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    junta = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], junta.inputs["X"])
    nt.links.new(sep.outputs["Z"], junta.inputs["Y"])
    nt.links.new(junta.outputs[0], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], bt.inputs["Emission Color"])
    bt.inputs["Emission Strength"].default_value = 1.1

    # de pé: frente para -y, costas em y = 0, base em z = 0
    pe = Matrix.Translation((0, 0, H_CEL / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    for o in (corpo, tela):
        o.matrix_world = pe @ o.matrix_world
        o["nao_impresso"] = True
    selecionar(corpo, tela, ativo=corpo)
    bpy.ops.object.transform_apply(location=True, rotation=True)
    return [corpo, tela]


def construir():
    C = Vector((0, 0.0, TB))  # onde a face do encosto encontra o piso do vão

    # lábio: a face interna encosta na frente do celular na altura do topo do lábio
    s = (LIP_H - math.sin(ANG) * T_CEL) / math.cos(ANG)
    frente_cel = C + N * T_CEL + D * s
    y_lip = frente_cel.y - 0.0002
    y_frente = y_lip - LIP_E
    y_tras = 0.072

    base = prisma("base", [(y_frente, 0), (y_tras, 0), (y_tras, TB), (y_frente, TB)], -LARG / 2, LARG / 2)
    labio = prisma("labio", [(y_frente, 0), (y_lip, 0), (y_lip, TB + LIP_H), (y_frente + 0.0015, TB + LIP_H)], -LARG / 2, LARG / 2)
    topo = C + D * LS
    pe_f = C - D * (TB / D.z)  # a face do encosto continua até o chão, dentro da base
    pe_t = C + M * TS - D * (TB / D.z)
    encosto = prisma("encosto", [
        (pe_f.y, 0.0), (pe_t.y, 0.0),
        ((C + M * TS + D * LS).y, (C + M * TS + D * LS).z), (topo.y, topo.z),
    ], -LARG / 2, LARG / 2)
    b1 = C + M * TS + D * 0.055
    b2 = C + M * TS + D * 0.068
    reforco = prisma("reforco", [(b1.y - 0.001, b1.z), (b2.y, b2.z), (y_tras - 0.004, TB - 0.001), (y_tras - 0.016, TB - 0.001)],
                     -0.012, 0.012)
    for o in (labio, encosto, reforco):
        booleano(base, o, "UNION")
    # passagem do cabo: rasgo no lábio e na base, no centro
    rasgo = caixa("rasgo", 0.014, 0.05, 0.05, (0, y_frente + 0.01, TB + LIP_H / 2 + 0.003))
    booleano(base, rasgo)
    suavizar_por_angulo(base, 35)
    aplicar(base, filamento("turquesa"))

    # celular: costas no plano do encosto (0,1 mm à frente, sem faces coincidentes)
    partes = celular()
    giro = Matrix.Rotation(-ANG, 4, "X")
    M0 = Matrix.Translation(C + N * 0.0001) @ giro
    for o in partes:
        o.matrix_world = M0 @ o.matrix_world
    bpy.context.view_layer.update()
    # desliza encosto abaixo até tocar o piso do vão (busca pelo primeiro contato real, malha contra malha)
    from mathutils.bvhtree import BVHTree
    from lib import _verts_mundo

    def arvore(objs):
        bpy.context.view_layer.update()
        vs, ps = _verts_mundo(objs)
        return BVHTree.FromPolygons(vs, ps)

    arv_base = arvore([base])
    inicio = [o.matrix_world.copy() for o in partes]

    def em(d):  # d > 0: desce ao longo do encosto
        for o, m in zip(partes, inicio):
            o.matrix_world = Matrix.Translation(-D * d) @ Matrix.Translation(D * 0.01) @ m
        return bool(arvore(partes).overlap(arv_base))

    assert not em(0.0)
    lo, hi = 0.0, 0.03
    assert em(hi)
    for _ in range(26):
        m = (lo + hi) / 2
        if em(m):
            hi = m
        else:
            lo = m
    em(lo - 0.00003)
    return [base] + partes
