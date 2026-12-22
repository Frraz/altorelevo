"""Display de PDV: degraus com a marca no topo e produtos expostos."""
import math

import bpy
from formas import degrade
from lib import *

CAMERA = dict(azimute=-28, elevacao=18, folga=1.1)
CENA = dict(mesa="concreto", props=("barro", "caneca"))


def construir():
    pecas = []
    disp = caixa_arredondada("degrau1", 0.2, 0.12, 0.02, 0.006, 6)
    for k, (prof, alt) in enumerate(((0.08, 0.045), (0.04, 0.07))):
        d = caixa_arredondada(f"d{k}", 0.2, prof, alt, 0.006, 6)
        d.location.y = (0.12 - prof) / 2
        booleano(disp, d, "UNION")
    # testeira com a marca
    test = caixa_arredondada("testeira", 0.2, 0.006, 0.075, 0.004, 4)
    test.location = (0, 0.057, 0.07)
    booleano(disp, test, "UNION")
    chanfro(disp, 0.0012, 3)
    aplicar_mods(disp)
    suavizar_por_angulo(disp)
    aplicar(disp, filamento("branco"))
    pecas.append(disp)
    marca, = textos_alinhados("Sua marca", [("marca", 0.0, 0.0, 0.0018)], 0.13, peso="ExtraBold")
    marca.matrix_world = __import__("mathutils").Matrix.Translation((0, 0.054, 0.128)) @ \
        __import__("mathutils").Matrix.Rotation(math.radians(90), 4, "X") @ marca.matrix_world
    aplicar(marca, filamento("vinho"))
    pecas.append(marca)
    # produtos: frascos nas três alturas
    cores = ["#d24a5c", "#e8a84a", "#2e0911", "#d24a5c", "#e8a84a"]
    for fila, (y, z) in enumerate(((-0.04, 0.02), (0.0, 0.045), (0.04, 0.07))):
        for i in range(5 - fila if fila < 2 else 4):
            x = (i - ((4 - fila) if fila < 2 else 3) / 2) * 0.04
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.009, depth=0.034, location=(x, y, z + 0.017))
            f = bpy.context.active_object
            chanfro(f, 0.002, 4, 30)
            aplicar_mods(f)
            suavizar_por_angulo(f)
            aplicar(f, filamento(cores[(i + fila) % 5], "seda"))
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0055, depth=0.012, location=(x, y, z + 0.04 + 0.00005))
            t = bpy.context.active_object  # tampa apoiada no topo do frasco
            bpy.ops.object.shade_smooth()
            aplicar(t, filamento("dourado", "metal"))
            pecas += [f, t]
    return pecas
