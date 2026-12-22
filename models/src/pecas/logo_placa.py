"""Placa do logo Alto Relevo, como sai da A1 com o AMS Lite: 4 filamentos.

Base vinho (4 mm) e o símbolo em três degraus de cor, do mais escuro ao mais claro:
dourado escuro 0,6 mm, dourado 1,2 mm e creme 1,8 mm acima da base. Cada degrau é um
contorno limpo (máscara + potrace) e começa 0,05 mm dentro do de baixo: nenhuma face
coplanar, que era o que fazia a sombra e o reflexo "piscarem". Apoiada num cavalete.
"""
import math

import bpy
from cena import _material_pbr
from formas import logo_relevo
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-16, elevacao=11, folga=1.1, focal=85, avanco=0.1)
CENA = dict(mesa="nogueira", props=("suculenta", "caneca"), parede="#e6dccd")

LADO = 0.13
ESP = 0.004
LARG_LOGO = 0.1
DEGRAU = 0.0006
INCL = math.radians(14)  # inclinação do cavalete


def _placa():
    placa = caixa_arredondada("placa", LADO, LADO, ESP, 0.012, 12)
    chanfro(placa, 0.0008, 3)
    aplicar_mods(placa)
    suavizar_por_angulo(placa)
    aplicar(placa, filamento("#2e0911"))
    relevo = logo_relevo(LARG_LOGO, ESP, DEGRAU)
    return [placa] + relevo


def _ripa(nome, dims, centro, rot=Matrix.Identity(4)):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = nome
    ob.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    chanfro(ob, 0.0006, 2)
    aplicar_mods(ob)
    ob.matrix_world = Matrix.Translation(centro) @ rot
    return ob


def _cavalete(mat):
    """Cavalete de mesa em madeira (não impresso). Plano das pernas inclinado para trás."""
    R = Matrix.Rotation(-INCL, 4, "X")  # local z sobe pela inclinação, local y vai para trás
    partes = []
    comp, x0, x1 = 0.20, 0.05, 0.012
    phi = math.atan2(x0 - x1, comp)
    for s in (-1, 1):
        giro = Matrix.Rotation(-s * phi, 4, "Y")  # pés abertos embaixo, juntos no alto (A)
        local = Matrix.Translation((s * x0, 0.003, 0)) @ giro @ Matrix.Translation((0, 0, comp / 2))
        ob = _ripa(f"cavalete-perna{s}", (0.012, 0.006, comp), (0, 0, 0))
        ob.matrix_world = R @ local
        partes.append(ob)
    # aparador onde a placa apoia
    ap = _ripa("cavalete-aparador", (0.15, 0.014, 0.007), (0, 0, 0))
    ap.matrix_world = R @ Matrix.Translation((0, -0.007, 0.03))
    partes.append(ap)
    # perna de trás, do topo até a mesa
    topo = R @ Matrix.Translation((0, 0.006, comp * 0.92)).to_translation()
    pe = topo.copy()
    pe.y += 0.085
    pe.z = 0
    v = topo - pe
    ob = _ripa("cavalete-tras", (0.012, 0.006, v.length), (0, 0, 0))
    ob.matrix_world = Matrix.Translation((pe + topo) / 2) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
    partes.append(ob)
    for p in partes:
        aplicar(p, mat)
        p["nao_impresso"] = True
    return partes, R


def construir():
    placa = _placa()
    mat = _material_pbr("madeira-cavalete", "natural_walnut_veneer", 0.35, cor_mult="#8a6244")
    cav, R = _cavalete(mat)
    # placa de pé: a espessura vira -y local (para a câmera), o topo da placa sobe
    base_z = 0.03 + 0.0035  # topo do aparador
    # 0,05 mm à frente das pernas e acima do aparador: encosta, não entra
    M = R @ Matrix.Translation((0, -0.00005, base_z + 0.00005 + LADO / 2)) @ Matrix.Rotation(math.radians(90), 4, "X")
    for ob in placa:
        ob.matrix_world = M @ ob.matrix_world
    tudo = cav + placa
    apoiar_no_chao(tudo)
    # pés do cavalete cortados rente à mesa (apoiam numa face, não numa quina)
    corte = 0.002
    for ob in cav:
        if ob.name.startswith(("cavalete-perna", "cavalete-tras")):
            cortar_abaixo(ob, corte)
    for ob in tudo:
        ob.location.z -= corte
    return tudo
