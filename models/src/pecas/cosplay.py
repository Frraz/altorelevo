"""Cosplay: coroa dourada com pontas e pedras, pronta para pintar ou usar como está."""
import math

import bpy
from lib import *

CAMERA = dict(azimute=-20, elevacao=24, folga=1.15)
CENA = dict(mesa="nogueira", props=("livros", "barro"), parede="#d9cfc3")
R, ALT, N = 0.06, 0.07, 8


def construir():
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=R, depth=ALT, location=(0, 0, ALT / 2))
    coroa = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=R - 0.0035, depth=ALT * 2, location=(0, 0, ALT / 2))
    booleano(coroa, bpy.context.active_object)
    for k in range(N):
        a = 2 * math.pi * (k + 0.5) / N
        bpy.ops.mesh.primitive_cube_add(size=0.034, location=(R * math.cos(a), R * math.sin(a), ALT + 0.002))
        c = bpy.context.active_object
        c.rotation_euler = (math.pi / 4, 0, a)
        c.scale.y = 1.0
        booleano(coroa, c)
    # frisos
    for z in (0.008, 0.03):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.0018, major_segments=160, minor_segments=12, location=(0, 0, z))
        booleano(coroa, bpy.context.active_object, "UNION")
    chanfro(coroa, 0.0006, 2)
    aplicar_mods(coroa)
    suavizar_por_angulo(coroa, 30)
    aplicar(coroa, filamento("dourado", "seda"))
    pecas = [coroa]
    for k in range(N):
        a = 2 * math.pi * k / N
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0055, segments=24, ring_count=12,
                                             location=((R + 0.001) * math.cos(a), (R + 0.001) * math.sin(a), 0.019))
        g = bpy.context.active_object
        g.scale = (1, 1, 1.3)
        bpy.ops.object.shade_smooth()
        aplicar(g, filamento(["vermelho", "azul", "verde", "lilas"][k % 4], "petg"))
        pecas.append(g)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, segments=24, ring_count=12,
                                             location=((R + 0.0005) * math.cos(a), (R + 0.0005) * math.sin(a), ALT - 0.004))
        p = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        aplicar(p, filamento("creme", "seda"))
        pecas.append(p)
    return pecas
