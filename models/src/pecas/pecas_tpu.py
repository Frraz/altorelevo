"""Peças flexíveis em TPU: capa de celular dobrada, pés antiderrapantes e vedação."""
import math

import bpy
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-20, elevacao=40, folga=1.05, focal=90)
CENA = dict(mesa="concreto", props=("livros",), props_dist=1.3)


def construir():
    pecas = []
    fora = caixa_arredondada("capa", 0.08, 0.16, 0.012, 0.012, 12)
    dentro = caixa_arredondada("capa-d", 0.075, 0.155, 0.02, 0.01, 12)
    dentro.location.z = 0.0015
    booleano(fora, dentro)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.018, 0.058, 0))
    cam = bpy.context.active_object
    cam.scale = (0.03, 0.03, 0.01)
    booleano(fora, cam)
    chanfro(fora, 0.001, 3)
    aplicar_mods(fora)
    suavizar_por_angulo(fora)
    aplicar(fora, filamento("laranja", "tpu"))
    fora.rotation_euler.z = math.radians(-18)
    fora.location = (-0.03, 0.0, 0)
    pecas.append(fora)
    for k in range(4):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.009, depth=0.006, location=(0.07 + (k % 2) * 0.024, -0.04 + (k // 2) * 0.024, 0.003))
        p = bpy.context.active_object
        chanfro(p, 0.0025, 4, 30)
        aplicar_mods(p)
        suavizar_por_angulo(p)
        aplicar(p, filamento("preto", "tpu"))
        pecas.append(p)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0035, major_segments=96, minor_segments=24,
                                     location=(0.07, 0.04, 0.0035))
    anel = bpy.context.active_object
    anel.scale.x = 1.15
    bpy.ops.object.shade_smooth()
    aplicar(anel, filamento("turquesa", "tpu"))
    pecas.append(anel)
    return pecas
