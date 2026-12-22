"""Placas de sinalização: recepção e saída, com seta e pictograma em relevo."""
import math

import bpy
from formas import extrudar
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-20, elevacao=16, folga=1.1)
CENA = dict(mesa="carvalho", props=("barro", "livros"))


def seta(nome, tam, z0, esp):
    import bmesh
    bm = bmesh.new()
    pts = [(-tam, -tam * 0.18), (tam * 0.25, -tam * 0.18), (tam * 0.25, -tam * 0.45), (tam, 0),
           (tam * 0.25, tam * 0.45), (tam * 0.25, tam * 0.18), (-tam, tam * 0.18)]
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])
    ob = mesh_de_bmesh(nome, bm, suave=False)
    extrudar(ob, esp, z0)
    return ob


def placa(nome, texto_, cor_fundo, cor_frente, largura, com_seta=True):
    p = caixa_arredondada(nome, largura, 0.075, 0.004, 0.008, 10)
    chanfro(p, 0.0008, 3)
    aplicar_mods(p)
    suavizar_por_angulo(p)
    aplicar(p, filamento(cor_fundo))
    t, = textos_alinhados(texto_, [(f"t-{nome}", 0.0, 0.0038, 0.0012)], largura * 0.5, peso="Bold")
    aplicar(t, filamento(cor_frente))
    if not com_seta:
        return [p, t]
    t.matrix_world = Matrix.Translation((-largura * 0.12, 0, 0)) @ t.matrix_world
    s = seta(f"s-{nome}", 0.016, 0.0038, 0.0012)
    s.location.x = largura * 0.33
    aplicar(s, filamento(cor_frente))
    return [p, t, s]


def construir():
    a = placa("recepcao", "Recepção", "#2b2d33", "branco", 0.2)
    b = placa("saida", "Saída", "#1f7a4a", "branco", 0.14, com_seta=False)
    pecas = []
    for grupo, (x, y, inc, rz) in ((a, (-0.07, 0.03, 74, 8)), (b, (0.09, -0.03, 78, -10))):
        lo, hi = bbox(grupo)
        M = Matrix.Translation((x, y, 0.0375 + 0.003)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(inc), 4, "X")
        for o in grupo:
            o.matrix_world = M @ o.matrix_world
        pecas += grupo
        pecas.append(pe_de_mesa(grupo[0], (x, y), rz, hi.x - lo.x))
    return pecas


def pe_de_mesa(placa_ob, xy, rz, largura):
    """Base impressa à parte, com rasgo inclinado do formato exato da placa (encaixe justo)."""
    base = caixa_arredondada(f"pe-{placa_ob.name}", largura * 0.62, 0.036, 0.012, 0.008, 8)
    base.matrix_world = Matrix.Translation((xy[0], xy[1] + 0.006, 0)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
    molde = placa_ob.copy()
    molde.data = placa_ob.data.copy()
    bpy.context.collection.objects.link(molde)
    booleano(base, molde)
    chanfro(base, 0.0008, 3)
    aplicar_mods(base)
    suavizar_por_angulo(base)
    aplicar(base, placa_ob.data.materials[0])
    return base
