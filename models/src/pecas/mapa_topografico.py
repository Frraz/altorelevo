"""Mapa topográfico em 4 cores: a cor muda pela altura da camada, como no AMS."""
import math

import bmesh
import bpy
from lib import *
from mathutils import Vector, noise

CAMERA = dict(azimute=-28, elevacao=34, folga=1.08)
CENA = dict(mesa="nogueira", props=("livros", "caneca"))

LADO = 0.15
BASE = 0.006
MAR = 0.0085
FAIXAS = [  # (até a altura, filamento): a cor troca pela altura da camada
    (MAR + 0.0002, "azul"),
    (0.0125, "verde"),
    (0.0205, "terra"),
    (1.0, "branco"),
]
N = 260


def suave(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def altura(x, y):
    p = Vector((x * 11 + 5.3, y * 11 - 2.9, 0.7))
    # costa recortada: gradiente do canto do mar ao interior + ruído de baixa frequência
    n = noise.fractal(Vector((x * 7 + 1.7, y * 7 + 8.2, 2.1)), 0.75, 2.0, 5)
    c = 0.8 * (x + y) / LADO + 0.9 * n
    terra = suave(-0.32, -0.2, c)
    planicie = 0.0042 * suave(-0.25, 0.55, c) + 0.0010 * noise.fractal(p * 2.0, 0.8, 2.0, 4)
    serra = noise.ridged_multi_fractal(p * 0.9, 1.0, 2.1, 6, 1.0, 2.0) / 2.0
    serra = max(0.0, serra - 0.05) ** 1.25
    montanha = 0.04 * serra * suave(0.0, 0.75, c)
    z = MAR - 0.002 + (0.0026 + planicie + montanha) * terra
    return max(MAR, z)


def construir():
    import lib
    N = 150 if lib.WEB else globals()["N"]
    bm = bmesh.new()
    grade = []
    for j in range(N + 1):
        linha = []
        for i in range(N + 1):
            x = -LADO / 2 + LADO * i / N
            y = -LADO / 2 + LADO * j / N
            linha.append(bm.verts.new((x, y, altura(x, y))))
        grade.append(linha)
    for j in range(N):
        for i in range(N):
            bm.faces.new((grade[j][i], grade[j][i + 1], grade[j + 1][i + 1], grade[j + 1][i]))
    # laterais e fundo
    borda = [grade[0][i] for i in range(N + 1)] + [grade[j][N] for j in range(1, N + 1)] \
        + [grade[N][i] for i in range(N - 1, -1, -1)] + [grade[j][0] for j in range(N - 1, 0, -1)]
    baixo = [bm.verts.new((v.co.x, v.co.y, 0.0)) for v in borda]
    for k in range(len(borda)):
        a, b = borda[k], borda[(k + 1) % len(borda)]
        c, d = baixo[(k + 1) % len(borda)], baixo[k]
        bm.faces.new((b, a, d, c))
    bm.faces.new(list(reversed(baixo)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # corta a malha nas alturas de troca de cor, para a divisa ficar reta como na impressão
    for z, _ in FAIXAS[:-1]:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    mats = [filamento(c) for _, c in FAIXAS]
    for f in bm.faces:
        zc = f.calc_center_median().z
        for k, (z, _) in enumerate(FAIXAS):
            if zc <= z:
                f.material_index = k
                break
    me = bpy.data.meshes.new("mapa")
    bm.to_mesh(me)
    bm.free()
    ob = ligar(bpy.data.objects.new("mapa", me))
    for m in mats:
        ob.data.materials.append(m)
    suavizar_por_angulo(ob, 50)
    return [ob]
