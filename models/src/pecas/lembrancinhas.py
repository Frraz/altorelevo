"""Lembrancinhas: corações com as iniciais dos noivos, em tons pastel."""
import math
import random

import bpy
from formas import coracao, extrudar
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-6, elevacao=55, folga=1.0, focal=90)
CENA = dict(mesa="carvalho", props=("caneca", "suculenta"), props_dist=1.1)
CORES = ["rosa", "creme", "lilas", "#f3b6a5", "branco", "#bfe0d2", "rosa", "creme", "lilas"]


def construir():
    random.seed(4)
    letras_base, = textos_alinhados("M&J", [("ini", 0.0, 0.0, 0.0012)], 0.026, peso="Bold")
    pecas = []
    k = 0
    for j in range(3):
        for i in range(3):
            h = coracao(f"coracao{k}", 0.042)
            extrudar(h, 0.004)
            chanfro(h, 0.0009, 3)
            aplicar_mods(h)
            suavizar_por_angulo(h, 30)
            aplicar(h, filamento(CORES[k]))
            ini = letras_base.copy()
            ini.data = letras_base.data.copy()
            bpy.context.collection.objects.link(ini)
            aplicar(ini, filamento("vinho"))
            M = Matrix.Translation(((i - 1) * 0.052 + random.uniform(-0.004, 0.004),
                                    (j - 1) * 0.05 + random.uniform(-0.004, 0.004), 0)) @ \
                Matrix.Rotation(math.radians(random.uniform(-16, 16)), 4, "Z")
            h.matrix_world = M @ h.matrix_world
            ini.matrix_world = M @ Matrix.Translation((0, 0.002, 0.0038)) @ ini.matrix_world
            pecas += [h, ini]
            k += 1
    bpy.data.objects.remove(letras_base, do_unlink=True)
    return pecas
