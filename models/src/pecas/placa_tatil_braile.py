"""Placa tátil: texto em relevo e a mesma palavra em braile, para porta de sala."""
import bpy
from lib import *

CAMERA = dict(azimute=-12, elevacao=40, folga=1.05, focal=90)
CENA = dict(mesa="carvalho", props=("barro",), props_dist=1.3)

# células braile (pontos 1-6): número, 1 ; espaço ; s a l a
BRAILE = [[3, 4, 5, 6], [1], [], [2, 3, 4], [1], [1, 2, 3], [1]]
POS = {1: (0, 2), 2: (0, 1), 3: (0, 0), 4: (1, 2), 5: (1, 1), 6: (1, 0)}


def construir():
    placa = caixa_arredondada("placa", 0.15, 0.09, 0.004, 0.008, 10)
    chanfro(placa, 0.0008, 3)
    aplicar_mods(placa)
    suavizar_por_angulo(placa)
    aplicar(placa, filamento("#2b2d33"))
    txt, = textos_alinhados("Sala 1", [("texto", 0.0, 0.0038, 0.0012)], 0.09, peso="Bold")
    txt.location.y = 0.016
    aplicar(txt, filamento("branco"))
    pontos = []
    ordem = [[3, 4, 5, 6], [1], [], [2, 3, 4], [1], [1, 2, 3], [1]]  # ⠼⠁ ⠎⠁⠇⠁
    x0 = -0.045
    for c, cel in enumerate(ordem):
        for p in cel:
            dx, dy = POS[p]
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0009, segments=20, ring_count=10,
                                                 location=(x0 + c * 0.0064 + dx * 0.0025, -0.03 + dy * 0.0025, 0.004))
            o = bpy.context.active_object
            bpy.ops.object.shade_smooth()
            pontos.append(o)
    selecionar(*pontos)
    bpy.ops.object.join()
    br = bpy.context.active_object
    aplicar(br, filamento("branco"))
    # seta indicando a porta
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.008, depth=0.0012, location=(0.055, -0.026, 0.0044))
    seta = bpy.context.active_object
    seta.rotation_euler.z = 0
    aplicar(seta, filamento("amarelo"))
    return [placa, txt, br, seta]
