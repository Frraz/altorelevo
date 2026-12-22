"""Chaveiros com nome em duas cores (troca de filamento no AMS), como saem da impressora.

Medidas reais: base de 3 mm contornando as letras, nome 1,2 mm em relevo, aba com furo de
6 mm. Argola partida de aço (espiral de duas voltas, 25 mm) enfiada no furo; o conjunto é
pousado na mesa como cairia (argola e ponta do chaveiro na mesa, a aba apoiada no fio).
"""
import math

import bmesh
import bpy
from lib import *
from lib import _verts_mundo
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

CAMERA = dict(azimute=-10, elevacao=40, folga=1.0, focal=100, avanco=0.12)
CENA = dict(mesa="carvalho", props=("caneca", "suculenta"), props_dist=1.05)

ESP_BASE = 0.003
RELEVO = 0.0012
R_ARGOLA = 0.0122  # raio médio da argola partida (Ø 25 mm)
FIO = 0.00065  # raio do fio da argola
AZ = -90  # direção em que a argola sai do furo (-90: para fora, alinhada com o chaveiro)


def argola_partida(nome):
    """Espiral de duas voltas no plano XY local, centrada na origem (o fio sobe por volta)."""
    cu = bpy.data.curves.new(nome, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = FIO
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    n = 160
    sp.points.add(n - 1)
    for i in range(n):
        a = 4 * math.pi * i / (n - 1)
        z = (2 * FIO) * (a / (2 * math.pi)) * 0.9 - 1.8 * FIO
        sp.points[i].co = (R_ARGOLA * math.cos(a), R_ARGOLA * math.sin(a), z, 1)
    ob = ligar(bpy.data.objects.new(nome, cu))
    selecionar(ob)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    aplicar(ob, filamento("cinza", "metal"))
    return ob


# ------------------------------------------------- argola passando pelo furo ----
def _arvore(objs):
    vs, ps = _verts_mundo(objs)
    return vs, BVHTree.FromPolygons(vs, ps)


def _cortam(a, b):
    bpy.context.view_layer.update()
    return bool(_arvore(a)[1].overlap(_arvore(b)[1]))


def _mover(objs, M):
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()


def _encostar(moveis, fixos, M_passo, limite, mesa=False, folga=0.00003):
    """Aplica M_passo repetidamente (busca binária na fração) até quase encostar."""
    lo, hi = 0.0, 1.0
    base = [o.matrix_world.copy() for o in moveis]

    def em(f):
        for o, m in zip(moveis, base):
            o.matrix_world = M_passo(f * limite) @ m
        bpy.context.view_layer.update()
        return _cortam(moveis, fixos) or (mesa and min(v.z for v in _verts_mundo(moveis)[0]) < 0)

    if not em(1.0):
        em(0.0)
        return False
    for _ in range(22):
        f = (lo + hi) / 2
        if em(f):
            hi = f
        else:
            lo = f
    em(max(0.0, lo - folga / limite))
    return True


def pousar_conjunto(objs, centro_massa):
    """Gira o conjunto até ele se apoiar, estável, numa face do casco convexo
    (o centro de massa cai dentro da face) e põe essa face na mesa."""
    bpy.context.view_layer.update()
    vs, _ = _verts_mundo(objs)
    bm = bmesh.new()
    for v in vs:
        bm.verts.new(v)
    casco = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    faces = [f for f in casco["geom"] if isinstance(f, bmesh.types.BMFace)]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    melhor = None
    for f in faces:
        rot = f.normal.rotation_difference(Vector((0, 0, -1))).to_matrix()
        if (rot @ Vector((0, 0, 1))).z < 0.8:  # o nome continua virado para cima
            continue
        q = [rot @ v.co for v in f.verts]
        c = rot @ centro_massa
        # ponto dentro do polígono (convexo) no plano xy
        sinais = [(q[(i + 1) % len(q)].x - q[i].x) * (c.y - q[i].y) - (q[(i + 1) % len(q)].y - q[i].y) * (c.x - q[i].x)
                  for i in range(len(q))]
        if not (all(s >= 0 for s in sinais) or all(s <= 0 for s in sinais)):
            continue
        altura = c.z - q[0].z
        if melhor is None or altura < melhor[0]:
            melhor = (altura, rot.to_4x4())
    bm.free()
    assert melhor, "conjunto sem face estável"
    _mover(objs, melhor[1])
    vs, _ = _verts_mundo(objs)
    _mover(objs, Matrix.Translation((0, 0, -min(v.z for v in vs))))


def enfiar_argola(argola, pecas, furo, alfa, azimute=0.0):
    """Põe a argola (espiral no plano XY local) passando pelo furo: o fio cruza o centro do
    furo fazendo o ângulo alfa com o plano da peça, e a argola fica do lado de fora (-x)."""
    rz = Matrix.Rotation(azimute, 3, "Z")
    e1 = rz @ Vector((0, 1, 0))
    e2 = rz @ Vector((-math.cos(alfa), 0, -math.sin(alfa)))
    n = e1.cross(e2)
    R = Matrix((e1, e2, n)).transposed().to_4x4()
    argola.matrix_world = Matrix.Translation(furo - R_ARGOLA * e1) @ R @ Matrix.Translation((0, 0, 0.9 * FIO))
    bpy.context.view_layer.update()
    return not _cortam([argola], pecas)


def chaveiro(nome, cor_base, cor_letra, largura):
    base, letras = textos_alinhados(nome, [
        (f"base-{nome}", 0.14, 0.0, ESP_BASE),
        (f"letras-{nome}", 0.0, ESP_BASE - 0.0002, RELEVO + 0.0002),
    ], largura)
    lo, hi = bbox([base])
    meio_y = (lo.y + hi.y) / 2
    alt = hi.y - lo.y
    # aba da argola à esquerda, na espessura da base, com furo de 6 mm
    aba_x = lo.x - 0.0045
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.0068, depth=ESP_BASE, location=(aba_x, meio_y, ESP_BASE / 2))
    booleano(base, bpy.context.active_object, "UNION")
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.003, depth=0.02, location=(aba_x, meio_y, 0))
    booleano(base, bpy.context.active_object)
    for ob, c in ((base, cor_base), (letras, cor_letra)):
        suavizar_por_angulo(ob, 30)
        aplicar(ob, filamento(c))
    # argola enfiada no furo; o conjunto (peça + argola) é pousado na mesa como cairia:
    # a ponta do chaveiro e o arco de baixo da argola na mesa, a aba apoiada no fio
    argola = argola_partida(f"argola-{nome}")
    furo = Vector((aba_x, meio_y, ESP_BASE / 2))
    for alfa in range(12, 72, 3):
        if enfiar_argola(argola, [base], furo, math.radians(alfa), math.radians(AZ)):
            break
    else:
        raise AssertionError(f"argola não passa pelo furo de {nome}")
    # a aba desce até encostar no fio (o peso do chaveiro fica na argola)
    _encostar([argola], [base], lambda d: Matrix.Translation((0, 0, d)), 0.003)
    lo2, hi2 = bbox([base])
    cm = Vector(((lo2.x + hi2.x) / 2, meio_y, ESP_BASE / 2))
    pecas = [base, letras, argola]
    M_antes = base.matrix_world.copy()
    pousar_conjunto(pecas, cm)
    # a argola tomba (girando sobre o ponto na mesa e o furo) até deitar na peça ou na mesa
    vs = _verts_mundo([argola])[0]
    P = min(vs, key=lambda v: v.z)
    Hw = base.matrix_world @ M_antes.inverted() @ furo
    eixo = (Hw - P).normalized()
    C = argola.matrix_world.translation.copy()
    lado = 1 if (Matrix.Translation(P) @ Matrix.Rotation(0.01, 4, eixo) @ Matrix.Translation(-P) @ C).z < C.z else -1
    _encostar([argola], [base, letras], lambda d: Matrix.Translation(P) @ Matrix.Rotation(lado * d, 4, eixo) @ Matrix.Translation(-P), 1.4, mesa=True, folga=0.003)
    return pecas


def mover(objs, dx, dy, rz):
    M = Matrix.Translation((dx, dy, 0)) @ Matrix.Rotation(rz, 4, "Z")
    for o in objs:
        o.matrix_world = M @ o.matrix_world


def construir():
    a = chaveiro("Laura", "#d18f22", "vinho", 0.06)
    b = chaveiro("Davi", "azul", "branco", 0.048)
    c = chaveiro("Bia", "rosa", "branco", 0.04)
    mover(a, 0.006, 0.03, math.radians(-7))
    mover(b, 0.012, -0.006, math.radians(9))
    mover(c, 0.022, -0.05, math.radians(-12))
    return a + b + c
