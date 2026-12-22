"""Suporte de headset em forma de arco, com o fone apoiado."""
import math

import bpy
from formas import perfil_extrudado
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-28, elevacao=12, folga=1.08)
CENA = dict(mesa="nogueira", props=("livros", "planta"))


def construir():
    base = caixa_arredondada("base", 0.11, 0.09, 0.01, 0.03, 16)
    # arco com topo a 24,7 cm: cabe na A1 (25,6 cm)
    ZA = 0.19
    # a haste sobe até dentro do arco (o topo do arco fica em ZA + 0,057)
    H = ZA + 0.045 - 0.004
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.012, depth=H, location=(0, 0, H / 2))
    haste = bpy.context.active_object
    booleano(base, haste, "UNION")
    bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.012, major_segments=96, minor_segments=24,
                                     location=(0, 0, ZA))
    arco = bpy.context.active_object
    arco.rotation_euler.x = math.pi / 2
    bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, ZA - 0.03))
    corte = bpy.context.active_object
    corte.scale = (0.2, 0.05, 0.06)
    booleano(arco, corte)
    booleano(base, arco, "UNION")
    chanfro(base, 0.0012, 3)
    aplicar_mods(base)
    suavizar_por_angulo(base)
    aplicar(base, filamento("#2e0911"))
    # fone de ouvido apoiado
    # fone apoiado: a face de dentro da tiara encosta no topo do arco
    ZB = ZA + 0.045 + 0.012 + 0.008 - 0.075 + 0.00005
    ZC = ZB - 0.035  # conchas
    bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.008, major_segments=96, minor_segments=16,
                                     location=(0, 0, ZB))
    banda = bpy.context.active_object
    banda.rotation_euler.x = math.pi / 2
    bpy.ops.object.transform_apply(rotation=True)
    # a tiara termina dentro das conchas
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, ZC + 0.02 - 0.07))
    c2 = bpy.context.active_object
    c2.scale = (0.3, 0.05, 0.14)
    booleano(banda, c2)
    bpy.ops.object.select_all(action="DESELECT")
    banda.select_set(True)
    bpy.ops.object.shade_smooth()
    aplicar(banda, filamento("preto", "tpu"))
    pecas = [base, banda]
    for lado in (1, -1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.036, depth=0.026, location=(lado * 0.076, 0, ZC))
        concha = bpy.context.active_object
        concha.rotation_euler.y = math.pi / 2
        chanfro(concha, 0.008, 5, 30)
        aplicar_mods(concha)
        suavizar_por_angulo(concha)
        aplicar(concha, filamento("preto", "seda"))
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.03, depth=0.012, location=(lado * 0.06, 0, ZC))
        alm = bpy.context.active_object
        alm.rotation_euler.y = math.pi / 2
        chanfro(alm, 0.005, 5, 30)
        aplicar_mods(alm)
        suavizar_por_angulo(alm)
        aplicar(alm, filamento("#3a3a3c", "tpu"))
        pecas += [concha, alm]
    return pecas
