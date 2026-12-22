"""Insert de board game: caixa com divisórias, fichas coloridas e cartas."""
import math
import random

import bpy
from lib import *

CAMERA = dict(azimute=-16, elevacao=50, folga=0.98, focal=90)
CENA = dict(mesa="nogueira", props=("caneca",), props_dist=1.1)


def bandeja(nome, lx, ly, lz, cor):
    fora = caixa_arredondada(nome, lx, ly, lz, 0.004, 6)
    dentro = caixa_arredondada(nome + "-d", lx - 0.003, ly - 0.003, lz, 0.0025, 6)
    dentro.location.z = 0.0015
    booleano(fora, dentro)
    chanfro(fora, 0.0005, 2)
    aplicar_mods(fora)
    suavizar_por_angulo(fora)
    return aplicar(fora, filamento(cor))


def construir():
    random.seed(11)
    pecas = []
    caixa = bandeja("caixa", 0.21, 0.15, 0.03, "#2e0911")
    pecas.append(caixa)
    slots = [((-0.06, 0.035), (0.08, 0.07)), ((0.025, 0.035), (0.085, 0.07)),
             ((-0.06, -0.037), (0.08, 0.068)), ((0.025, -0.037), (0.085, 0.068)), ((0.085, 0.0), (0.03, 0.14))]
    cores_fichas = [["vermelho", "azul", "amarelo", "verde"], ["branco"], ["dourado"], ["lilas", "turquesa"], ["creme"]]
    for k, ((x, y), (lx, ly)) in enumerate(slots):
        b = bandeja(f"b{k}", lx - 0.004, ly - 0.004, 0.022, "creme" if k % 2 else "dourado")
        b.location = (x, y, 0.0015)
        pecas.append(b)
        if k in (0, 3):
            for n in range(14):
                bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0062, depth=0.003,
                                                    location=(x + random.uniform(-lx / 2 + 0.01, lx / 2 - 0.01),
                                                              y + random.uniform(-ly / 2 + 0.01, ly / 2 - 0.01), 0.005 + n * 0.0006))
                f = bpy.context.active_object
                chanfro(f, 0.0006, 2, 30)
                aplicar_mods(f)
                suavizar_por_angulo(f)
                aplicar(f, filamento(random.choice(cores_fichas[k])))
                pecas.append(f)
        if k == 1:
            for n in range(6):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.005 + n * 0.0011))
                c = bpy.context.active_object
                c.scale = (0.063, 0.044, 0.0008)
                c.rotation_euler.z = math.radians(random.uniform(-3, 3))
                aplicar(c, filamento(["#c9473c", "branco"][n % 2]))
                pecas.append(c)
        if k == 2:
            for n in range(6):
                bpy.ops.mesh.primitive_cube_add(size=1, location=(x + (n % 3 - 1) * 0.022, y + (n // 3 - 0.5) * 0.026, 0.0115))
                m = bpy.context.active_object
                m.scale = (0.012, 0.012, 0.012)
                chanfro(m, 0.0015, 3, 30)
                aplicar_mods(m)
                aplicar(m, filamento(["vermelho", "azul", "verde", "amarelo", "lilas", "laranja"][n], "seda"))
                pecas.append(m)
    # tudo o que é solto cai dentro das bandejas, uma peça por vez (fichas empilham de verdade)
    fixos = pecas[:1] + [o for o in pecas if o.name.startswith("b") and o.name[1:].isdigit()]
    soltos = [o for o in pecas if o not in fixos]
    assentar([[o] for o in fixos[1:]], apoios=fixos[:1])
    assentar([[o] for o in sorted(soltos, key=lambda o: o.matrix_world.translation.z)], apoios=fixos)
    return pecas
