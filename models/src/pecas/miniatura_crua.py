"""Corujinha num galho, como sai da impressora: PLA cinza, uma peça só (≈ 9 cm).

Ela e a miniatura-pintada são a mesma malha: servem para mostrar, lado a lado, o que a
pintura à mão acrescenta. A coruja é uma união de metabolas (corpo, cabeça, asas, rosto,
galho...); os olhos são discos esculpidos em relevo sobre o rosto.
"""
import math

import bpy
from formas import metabolas
from lib import *
from mathutils import Matrix, Quaternion, Vector

CAMERA = dict(azimute=-22, elevacao=11, folga=1.3, focal=100)
CENA = dict(mesa="carvalho", props=("livros", "suculenta"), props_dist=1.5)


def _q(eixo, graus):
    return tuple(Quaternion(eixo, math.radians(graus)))


# (região, posição, raio, tipo, escala, rotação)
ELEMENTOS = [
    ("tronco", (0, 0.002, 0.009), 0.0095, "CAPSULE", (3.3, 1, 1), None),
    ("corpo", (0, 0, 0.042), 0.021, "ELLIPSOID", (1, 0.92, 1.25), None),
    ("cabeca", (0, -0.001, 0.074), 0.018, "ELLIPSOID", (1.12, 1, 0.92), None),
    ("tufo", (0.012, 0.002, 0.089), 0.0055, "ELLIPSOID", (0.7, 0.55, 1.5), _q((0, 1, 0), 22)),
    ("tufo", (-0.012, 0.002, 0.089), 0.0055, "ELLIPSOID", (0.7, 0.55, 1.5), _q((0, 1, 0), -22)),
    ("asa", (0.019, 0.003, 0.043), 0.011, "ELLIPSOID", (0.55, 1.0, 1.7), _q((0, 1, 0), 8)),
    ("asa", (-0.019, 0.003, 0.043), 0.011, "ELLIPSOID", (0.55, 1.0, 1.7), _q((0, 1, 0), -8)),
    ("asa", (0, 0.016, 0.024), 0.008, "ELLIPSOID", (1, 0.6, 1.2), None),  # cauda
    ("pe", (0.007, -0.013, 0.0185), 0.0042, "ELLIPSOID", (1.2, 1.4, 0.6), None),
    ("pe", (-0.007, -0.013, 0.0185), 0.0042, "ELLIPSOID", (1.2, 1.4, 0.6), None),
    ("rosto", (0, -0.012, 0.073), 0.014, "ELLIPSOID", (1.15, 0.45, 0.9), None),
    ("bico", (0, -0.0185, 0.068), 0.0035, "ELLIPSOID", (0.7, 1.0, 1.3), None),
]
OLHOS = [(sx * 0.0075, -0.0172, 0.0765) for sx in (1, -1)]


def corpo_da_coruja():
    ob = metabolas("coruja", [e[1:] for e in ELEMENTOS], resolucao=0.0007)
    cortar_abaixo(ob, 0.0022)  # galho com a base plana, para apoiar na mesa de impressão
    return ob


def olhos():
    """Disco do olho (em relevo sobre o rosto) e a pupila, um pouco saltada."""
    discos, pupilas = [], []
    for c in OLHOS:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0058, segments=32, ring_count=16, location=c)
        d = bpy.context.active_object
        d.scale.y = 0.42
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.003, segments=24, ring_count=12,
                                             location=(c[0] * 1.02, c[1] - 0.0021, c[2] + 0.0003))
        p = bpy.context.active_object
        p.scale.y = 0.4
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        discos.append(d)
        pupilas.append(p)
    return discos, pupilas


def construir():
    ob = corpo_da_coruja()
    suavizar_por_angulo(ob, 50)
    discos, pupilas = olhos()
    cinza = filamento("#7e7f7d")  # PLA cinza de verdade (o "cinza" da paleta sai claro demais na foto)
    for o in [ob] + discos + pupilas:
        aplicar(o, cinza)
    return [ob] + discos + pupilas
