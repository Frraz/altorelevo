"""Vaso paramétrico: seção em pétalas que gira com a altura. PLA seda dourado."""
import math

import bmesh
from lib import *

CAMERA = dict(azimute=-20, elevacao=18, folga=1.25)
CENA = dict(mesa="nogueira", props=("livros", "caneca"), parede="#e6dccd")

ALTURA = 0.19
PETALAS = 7
GIRO = math.radians(150)  # quanto a seção gira da base ao topo


def raio_base(t):
    # perfil: base firme, barriga aos 35 %, pescoço aos 85 %, boca levemente aberta
    pontos = [(0, 0.034), (0.12, 0.044), (0.35, 0.056), (0.62, 0.047), (0.85, 0.032), (1.0, 0.036)]
    for (t0, r0), (t1, r1) in zip(pontos, pontos[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            u = u * u * (3 - 2 * u)
            return r0 + (r1 - r0) * u
    return pontos[-1][1]


def construir():
    anel, voltas = 192, 160
    bm = bmesh.new()
    linhas = []
    for j in range(voltas + 1):
        t = j / voltas
        z = t * ALTURA
        r0 = raio_base(t)
        fase = GIRO * t
        linha = []
        for i in range(anel):
            a = 2 * math.pi * i / anel
            onda = 0.5 + 0.5 * math.cos(PETALAS * (a + fase))
            r = r0 * (0.86 + 0.2 * onda ** 1.4)
            linha.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        linhas.append(linha)
    for j in range(voltas):
        for i in range(anel):
            a, b = linhas[j][i], linhas[j][(i + 1) % anel]
            c, d = linhas[j + 1][(i + 1) % anel], linhas[j + 1][i]
            bm.faces.new((a, b, c, d))
    centro = bm.verts.new((0, 0, 0))
    for i in range(anel):
        bm.faces.new((linhas[0][(i + 1) % anel], linhas[0][i], centro))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    vaso = mesh_de_bmesh("vaso", bm)
    s = vaso.modifiers.new("parede", "SOLIDIFY")
    s.thickness = 0.0024
    s.offset = -1
    s.use_even_offset = True
    aplicar_mods(vaso)
    aplicar(vaso, filamento("dourado", "seda"))
    return [vaso]
