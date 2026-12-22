"""Peças de reposição: par de engrenagens e um botão de fogão com encaixe em D."""
import math

import bpy
from formas import engrenagem
from lib import *

CAMERA = dict(azimute=-24, elevacao=42, folga=1.1, focal=90)
CENA = dict(mesa="concreto", props=("caneca",), props_dist=1.3)


def construir():
    m = 0.0018
    g1 = engrenagem("eng1", 28, m, 0.009, 0.005)
    g2 = engrenagem("eng2", 14, m, 0.012, 0.0035)
    g2.location.x = (28 + 14) * m / 2
    g2.rotation_euler.z = math.pi / 14
    for g, c in ((g1, "preto"), (g2, "laranja")):
        suavizar_por_angulo(g, 20)
        aplicar(g, filamento(c))
    # botão de fogão com recartilhado
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.019, depth=0.018, location=(-0.012, -0.05, 0.009))
    botao = bpy.context.active_object
    for k in range(24):
        a = 2 * math.pi * k / 24
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.012 + 0.0195 * math.cos(a), -0.05 + 0.0195 * math.sin(a), 0.011))
        c = bpy.context.active_object
        c.scale = (0.0022, 0.0022, 0.016)
        c.rotation_euler.z = a + math.pi / 4
        booleano(botao, c)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.012, -0.05 - 0.004, 0.018))
    marca = bpy.context.active_object
    marca.scale = (0.003, 0.016, 0.002)
    booleano(botao, marca)
    chanfro(botao, 0.0008, 3)
    aplicar_mods(botao)
    suavizar_por_angulo(botao)
    aplicar(botao, filamento("cinza"))
    return [g1, g2, botao]
