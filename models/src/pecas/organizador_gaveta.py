"""Organizadores modulares de gaveta: caixinhas encaixadas, com lápis e clipes."""
import math
import random

import bpy
from lib import *

CAMERA = dict(azimute=-18, elevacao=52, folga=1.0, focal=90)
CENA = dict(mesa="carvalho", props=("caneca", "suculenta"), props_dist=1.1)


def caixinha(nome, lx, ly, lz, cor):
    fora = caixa_arredondada(nome, lx, ly, lz, 0.005, 8)
    dentro = caixa_arredondada(nome + "-d", lx - 0.003, ly - 0.003, lz, 0.0035, 8)
    dentro.location.z = 0.0015
    booleano(fora, dentro)
    chanfro(fora, 0.0006, 2)
    aplicar_mods(fora)
    suavizar_por_angulo(fora)
    return aplicar(fora, filamento(cor))


def lapis(x, y, rz, cor):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0035, depth=0.088)
    c = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.0035, depth=0.012, location=(0, 0, 0.05))
    ponta = bpy.context.active_object
    for o, m in ((c, filamento(cor)), (ponta, filamento("#e9c99a"))):
        aplicar(o, m)
        o.matrix_world = __import__("mathutils").Matrix.Translation((x, y, 0.0045)) @ \
            __import__("mathutils").Matrix.Rotation(rz, 4, "Z") @ __import__("mathutils").Matrix.Rotation(math.pi / 2, 4, "Y") @ o.matrix_world
    return [c, ponta]


def construir():
    random.seed(3)
    pecas = []
    grade = [((-0.055, 0.03), (0.11, 0.06), "turquesa"), ((0.06, 0.03), (0.11, 0.06), "branco"),
             ((-0.083, -0.035), (0.054, 0.066), "amarelo"), ((-0.027, -0.035), (0.054, 0.066), "branco"),
             ((0.06, -0.035), (0.11, 0.066), "turquesa")]
    for k, ((x, y), (lx, ly), cor) in enumerate(grade):
        c = caixinha(f"cx{k}", lx - 0.002, ly - 0.002, 0.026, cor)
        c.location = (x, y, 0)
        pecas.append(c)
    for k in range(4):
        pecas += lapis(-0.055 + random.uniform(-0.002, 0.002), 0.03 + (k - 1.5) * 0.011, math.radians(random.uniform(-3, 3)),
                       ["vermelho", "azul", "amarelo", "verde"][k])
    for k in range(7):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.006, minor_radius=0.0008, major_segments=32, minor_segments=8,
                                         location=(-0.083 + random.uniform(-0.012, 0.012), -0.035 + random.uniform(-0.02, 0.02), 0.002 + k * 0.0012))
        t = bpy.context.active_object
        t.scale.x = 1.8
        t.rotation_euler.z = random.uniform(0, math.pi)
        bpy.ops.object.shade_smooth()
        aplicar(t, filamento("cinza", "metal"))
        pecas.append(t)
    caixas = [o for o in pecas if o.name.startswith("cx")]
    clipes = [o for o in pecas if o.name.startswith("Torus")]
    assentar([[c] for c in clipes], apoios=caixas)
    return pecas
