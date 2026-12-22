"""Escultura low poly: gato sentado, facetado, em PLA seda dourado."""
import math

import bpy
from formas import low_poly, metabolas
from lib import *

CAMERA = dict(azimute=40, elevacao=14, folga=1.2)
CENA = dict(mesa="nogueira", props=("livros", "suculenta"), parede="#e4d8c6")


def construir():
    gato = metabolas("gato", [
        ((0, 0, 0.04), 0.036, "ELLIPSOID", (1.0, 0.85, 1.25)),
        ((0.012, 0, 0.068), 0.026, "ELLIPSOID", (1.0, 0.85, 1.1)),
        ((0.018, 0, 0.112), 0.024, "ELLIPSOID", (1.0, 1.05, 0.92)),
        ((0.036, 0, 0.104), 0.011, "ELLIPSOID", (1.0, 1.1, 0.8)),
        ((0.03, 0.012, 0.03), 0.01, "CAPSULE", (1.6, 1, 1), (0.7071, 0, 0.7071, 0)),
        ((0.03, -0.012, 0.03), 0.01, "CAPSULE", (1.6, 1, 1), (0.7071, 0, 0.7071, 0)),
        ((0.03, 0.014, 0.006), 0.009, "ELLIPSOID", (1.5, 1, 0.6)),
        ((0.03, -0.014, 0.006), 0.009, "ELLIPSOID", (1.5, 1, 0.6)),
        ((-0.024, 0.02, 0.012), 0.016, "ELLIPSOID", (1.4, 1, 0.8)),
        ((-0.024, -0.02, 0.012), 0.016, "ELLIPSOID", (1.4, 1, 0.8)),
    ] + [((-0.03 + 0.045 * math.sin(a), 0.045 * math.cos(a) - 0.004, 0.006), 0.0075)
         for a in [math.radians(x) for x in range(-30, 100, 12)]], resolucao=0.0018)
    for lado in (1, -1):
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.011, depth=0.022, location=(0.014, lado * 0.014, 0.137))
        o = bpy.context.active_object
        o.rotation_euler = (lado * math.radians(-14), math.radians(-6), math.radians(45))
        booleano(gato, o, "UNION")
    low_poly(gato, 0.025)
    aplicar(gato, filamento("dourado", "seda"))
    return [gato]
