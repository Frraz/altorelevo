"""Suporte de celular de mesa em PLA, com um celular apoiado de verdade.

Perfil lateral exato, extrudado na largura: base de 6 mm, lábio frontal de 11 mm,
encosto inclinado 28° com reforço traseiro e passagem para o cabo. O celular é posto
pela geometria: costas no plano do encosto, desliza até a quina tocar o piso do vão;
o lábio é desenhado para encostar na frente do aparelho.
"""
import math

import bmesh
import bpy
from lib import *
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


def celular():
    """Aparelho genérico: corpo de alumínio grafite com cantos arredondados e tela acesa."""
    corpo = caixa("celular", W_CEL, T_CEL, H_CEL, (0, -T_CEL / 2, H_CEL / 2))
    b = corpo.modifiers.new("cantos", "BEVEL")
    b.width = 0.0034
    b.segments = 6
    aplicar_mods(corpo)
    suavizar_por_angulo(corpo, 40)
    mc = bpy.data.materials.new("metal-grafite")
    mc.use_nodes = True
    p = mc.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb("#2c2d31")
    p.inputs["Metallic"].default_value = 0.9
    p.inputs["Roughness"].default_value = 0.32
    aplicar(corpo, mc)

    # tela: placa de vidro com papel de parede em degradê, levemente à frente do corpo
    tela = caixa_arredondada("tela", W_CEL - 0.0028, H_CEL - 0.0028, 0.0003, 0.0045, 8)
    tela.matrix_world = Matrix.Translation((0, -T_CEL - 0.00005, H_CEL / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, 0))
    bpy.ops.object.transform_apply(location=True, rotation=True)
    mt = bpy.data.materials.new("tela")
    mt.use_nodes = True
    nt = mt.node_tree
    bt = nt.nodes["Principled BSDF"]
    bt.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1)
    bt.inputs["Roughness"].default_value = 0.06
    bt.inputs["Specular IOR Level"].default_value = 0.35  # vidro com antirreflexo: o papel de parede aparece
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb("#1d2f5a")
    ramp.color_ramp.elements.new(0.55).color = srgb("#b4507a")
    ramp.color_ramp.elements[-1].color = srgb("#f3b66a")
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])  # transformações já aplicadas: Z = altura da tela
    nt.links.new(ramp.outputs[0], bt.inputs["Emission Color"])
    bt.inputs["Emission Strength"].default_value = 1.3
    aplicar(tela, mt)

    # relógio da tela de bloqueio
    hora = texto("10:42", 0.014, 0.0001, peso="SemiBold", nome="hora")
    hora.matrix_world = Matrix.Translation((0, -T_CEL - 0.0004, H_CEL * 0.76)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    bpy.ops.object.transform_apply(location=True, rotation=True)
    mh = emissivo("#fdf6ea", 2.2)
    mh.name = "tela-hora"
    aplicar(hora, mh)
    selecionar(corpo, tela, hora, ativo=corpo)
    for o in (corpo, tela, hora):
        o["nao_impresso"] = True
    return [corpo, tela, hora]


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
