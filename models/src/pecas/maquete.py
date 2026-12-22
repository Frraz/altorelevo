"""Maquete arquitetônica: casa térrea com telhado, janelas, árvores e caminho."""
import math
import random

import bpy
from lib import *

CAMERA = dict(azimute=-36, elevacao=32, folga=1.0)
CENA = dict(mesa="concreto", props=("livros", "caneca"))


def frente(x):
    return 0.002 if x > 0.0225 else -0.0125


def construir():
    random.seed(7)
    pecas = []
    terreno = caixa_arredondada("terreno", 0.2, 0.15, 0.006, 0.004, 4)
    aplicar(terreno, filamento("#7aa35a"))
    pecas.append(terreno)
    casa = caixa_arredondada("casa", 0.09, 0.055, 0.038, 0.001, 2)
    casa.location = (-0.02, 0.015, 0.006)
    anexo = caixa_arredondada("anexo", 0.045, 0.04, 0.03, 0.001, 2)
    anexo.location = (0.045, 0.022, 0.006)
    booleano(casa, anexo, "UNION")
    # janelas e porta recortadas
    # frente da casa em y = -0,0125 e do anexo (recuado) em y = 0,002; vãos com 2,5 mm de fundo
    for x, z, w, h in ((-0.05, 0.022, 0.016, 0.014), (-0.02, 0.022, 0.016, 0.014), (0.012, 0.016, 0.012, 0.026), (0.05, 0.02, 0.018, 0.012)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, frente(x) - 0.0005, z + 0.006))
        j = bpy.context.active_object
        j.scale = (w, 0.006, h)
        booleano(casa, j)
    aplicar(casa, filamento("branco"))
    pecas.append(casa)
    # vidros escuros recuados
    for x, z, w, h in ((-0.05, 0.022, 0.016, 0.014), (-0.02, 0.022, 0.016, 0.014), (0.05, 0.02, 0.018, 0.012)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, frente(x) + 0.002, z + 0.006))
        v = bpy.context.active_object
        v.scale = (w, 0.001, h)
        aplicar(v, filamento("#26343f", "seda"))
        pecas.append(v)
    # telhado de duas águas
    import bmesh
    bm = bmesh.new()
    L, P, H = 0.1, 0.07, 0.022
    vs = [bm.verts.new(p) for p in ((-L / 2, -P / 2, 0), (L / 2, -P / 2, 0), (L / 2, 0, H), (-L / 2, 0, H),
                                     (-L / 2, P / 2, 0), (L / 2, P / 2, 0))]
    for f in ((0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2), (0, 4, 5, 1)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tel = mesh_de_bmesh("telhado", bm, suave=False)
    tel.location = (-0.02, 0.015, 0.044)
    aplicar(tel, filamento("#b4532a"))
    pecas.append(tel)
    # caminho
    cam = caixa_arredondada("caminho", 0.014, 0.05, 0.0012, 0.002, 2)
    cam.location = (0.012, -0.045, 0.006)
    aplicar(cam, filamento("creme"))
    pecas.append(cam)
    # árvores low poly
    for x, y, s in ((0.075, -0.045, 1.0), (-0.075, -0.05, 0.8), (0.08, 0.055, 0.9), (-0.085, 0.05, 1.1)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0022 * s, depth=0.016 * s, location=(x, y, 0.006 + 0.008 * s))
        tr = bpy.context.active_object
        aplicar(tr, filamento("#6b4a2b"))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.013 * s, location=(x, y, 0.006 + 0.024 * s))
        co = bpy.context.active_object
        aplicar(co, filamento(random.choice(["#3f7d3a", "#4f8f3f", "#356b32"])))
        pecas += [tr, co]
    return pecas
