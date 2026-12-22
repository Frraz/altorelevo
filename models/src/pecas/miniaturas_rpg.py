"""RPG: torre de dados com ameias, dados e um herói em miniatura na base hexagonal."""
import math

import bpy
from formas import metabolas
from lib import *

CAMERA = dict(azimute=-30, elevacao=20, folga=1.1)
CENA = dict(mesa="nogueira", props=("livros", "caneca"), parede="#d8ccbb")


def construir():
    pecas = []
    # torre de dados
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.04, depth=0.13, location=(0.02, 0.02, 0.065))
    torre = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.033, depth=0.13, location=(0.02, 0.02, 0.075))
    booleano(torre, bpy.context.active_object)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.02 + 0.04 * math.cos(a), 0.02 + 0.04 * math.sin(a), 0.128))
        c = bpy.context.active_object
        c.scale = (0.02, 0.02, 0.012)
        c.rotation_euler.z = a
        booleano(torre, c)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.02, -0.02, 0.018))
    saida = bpy.context.active_object
    saida.scale = (0.036, 0.03, 0.03)
    booleano(torre, saida)
    for z in (0.045, 0.085):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.02, -0.02, z))
        jan = bpy.context.active_object
        jan.scale = (0.008, 0.03, 0.016)
        booleano(torre, jan)
    chanfro(torre, 0.0008, 2)
    aplicar_mods(torre)
    suavizar_por_angulo(torre, 30)
    aplicar(torre, filamento("cinza"))
    pecas.append(torre)
    # dados
    for k, (x, y, cor) in enumerate(((-0.02, -0.05, "vermelho"), (0.01, -0.062, "lilas"), (0.045, -0.055, "dourado"))):
        if k == 1:
            bpy.ops.mesh.primitive_cube_add(size=0.016, location=(x, y, 0.008))
        else:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.011, location=(x, y, 0.0095))
        d = bpy.context.active_object
        d.rotation_euler = (0.4 * k, 0.3, 0.7 * k)
        chanfro(d, 0.0008, 2, 20)
        aplicar_mods(d)
        pousar_na_face(d)  # dado parado numa face, nunca equilibrado na quina
        aplicar(d, filamento(cor, "seda"))
        pecas.append(d)
    # herói com capuz na base hexagonal
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.014, depth=0.004, location=(-0.05, -0.015, 0.002))
    base = bpy.context.active_object
    chanfro(base, 0.0006, 2)
    aplicar_mods(base)
    aplicar(base, filamento("preto"))
    heroi = metabolas("heroi", [
        ((-0.05, -0.015, 0.012), 0.009, "ELLIPSOID", (1, 1, 1.5)),
        ((-0.05, -0.015, 0.026), 0.008, "ELLIPSOID", (1, 0.9, 1.2)),
        ((-0.05, -0.015, 0.036), 0.0062),
        ((-0.049, -0.016, 0.040), 0.0055, "ELLIPSOID", (1, 1, 1.3)),
    ], resolucao=0.0006)
    aplicar(heroi, filamento("verde"))
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0011, depth=0.047, location=(-0.0405, -0.019, 0.0255))
    cajado = bpy.context.active_object
    cajado.rotation_euler.x = math.radians(-8)
    aplicar(cajado, filamento("terra"))
    torre, dados = pecas[0], pecas[1:]
    assentar([[torre], [base, heroi, cajado]] + [[d] for d in dados])
    return pecas + [base, heroi, cajado]
