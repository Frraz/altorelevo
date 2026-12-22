"""Miniatura de pet: cachorro sentado em duas cores, sobre base com o nome."""
import math

import bpy
from formas import metabolas
from lib import *

CAMERA = dict(azimute=38, elevacao=16, folga=1.18)
CENA = dict(mesa="nogueira", props=("planta", "caneca"))


def construir():
    corpo = metabolas("corpo", [
        ((0, 0, 0.034), 0.03, "ELLIPSOID", (1.05, 0.9, 1.3)),
        ((0.014, 0, 0.058), 0.022),
        ((0.02, 0, 0.096), 0.022, "ELLIPSOID", (1.05, 0.95, 0.95)),
        ((0.026, 0.0215, 0.09), 0.012, "ELLIPSOID", (0.5, 0.45, 1.2)),
        ((0.026, -0.0215, 0.09), 0.012, "ELLIPSOID", (0.5, 0.45, 1.2)),
        ((0.026, 0.011, 0.02), 0.009, "CAPSULE", (2.0, 1, 1), (0.7071, 0, 0.7071, 0)),
        ((0.026, -0.011, 0.02), 0.009, "CAPSULE", (2.0, 1, 1), (0.7071, 0, 0.7071, 0)),
        ((-0.02, 0.018, 0.012), 0.014, "ELLIPSOID", (1.4, 0.9, 0.8)),
        ((-0.02, -0.018, 0.012), 0.014, "ELLIPSOID", (1.4, 0.9, 0.8)),
        ((-0.032, 0, 0.03), 0.006, "CAPSULE", (2.2, 1, 1), (0.92, 0, -0.38, 0)),
    ], resolucao=0.0013)
    aplicar(corpo, filamento("#c98a4b"))
    claro = metabolas("focinho", [
        ((0.04, 0, 0.088), 0.012, "ELLIPSOID", (1.2, 0.95, 0.78)),
        ((0.027, 0, 0.05), 0.016, "ELLIPSOID", (0.6, 0.9, 1.4)),
        ((0.032, 0.011, 0.007), 0.008, "ELLIPSOID", (1.4, 1, 0.7)),
        ((0.032, -0.011, 0.007), 0.008, "ELLIPSOID", (1.4, 1, 0.7)),
    ], resolucao=0.0012)
    aplicar(claro, filamento("branco"))
    pecas = [corpo, claro]
    for pos, r in (((0.052, 0, 0.092), 0.0045), ((0.036, 0.009, 0.104), 0.0028), ((0.036, -0.009, 0.104), 0.0028)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=12, location=pos)
        o = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        aplicar(o, filamento("preto", "seda"))
        pecas.append(o)
    base = caixa_arredondada("base", 0.1, 0.075, 0.008, 0.03, 16)
    base.location = (0.006, 0, -0.008)
    chanfro(base, 0.001, 3)
    aplicar_mods(base)
    suavizar_por_angulo(base)
    aplicar(base, filamento("vinho"))
    nome, = textos_alinhados("Thor", [("nome", 0.0, 0.0, 0.0012)], 0.032)
    nome.rotation_euler.z = math.radians(90)
    nome.location = (0.045, 0, -0.0002)
    nome.rotation_euler.x = 0
    aplicar(nome, filamento("dourado"))
    pecas += [base, nome]
    return pecas
