"""Luminária de litofania: cúpula de PLA branco cuja espessura forma a imagem.

Apagada, parece só uma superfície branca ondulada; acesa, a lâmpada de dentro revela
um fim de tarde num rio do Pará. A imagem é física: luz atravessando paredes de
0,6 a 3 mm de PLA (subsurface random walk), sem emissão falsa.
"""
import math

import bpy
from formas import litofania_cilindro, material_litofania_real, rio_amazonico
from lib import *
from mathutils import Vector

CAMERA = dict(azimute=-12, elevacao=9, folga=1.0, focal=85)
CENA = dict(mesa="nogueira", luz="noite", props=("livros", "suculenta"), parede="#d9cbb8")


def imagem_suave(u, v):
    """Média 2x2 da imagem, para as bordas não ficarem serrilhadas na parede."""
    du, dv = 0.25 / 720, 0.25 / 400
    return sum(rio_amazonico(u + a * du, v + b * dv) for a in (-1, 1) for b in (-1, 1)) / 4


def construir():
    base = caixa_arredondada("base", 0.104, 0.104, 0.018, 0.05, 24)
    aplicar(base, filamento("preto"))
    chanfro(base, 0.0012, 3)
    aplicar_mods(base)
    suavizar_por_angulo(base)
    cup = litofania_cilindro("cupula", imagem_suave, raio=0.045, altura=0.13, esp_min=0.0006,
                             esp_max=0.003, n_ang=720, n_alt=400)
    cup.location.z = 0.0175
    aplicar(cup, material_litofania_real())

    # cabo saindo de trás da base (não impresso)
    cu = bpy.data.curves.new("cabo", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0019
    cu.bevel_resolution = 4
    sp = cu.splines.new("BEZIER")
    pts = [(0.0, 0.05, 0.0019), (0.02, 0.11, 0.0019), (-0.03, 0.2, 0.0019), (0.05, 0.32, 0.0019)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cabo = ligar(bpy.data.objects.new("cabo", cu))
    selecionar(cabo)
    bpy.ops.object.convert(target="MESH")
    cabo = bpy.context.active_object
    cabo["nao_impresso"] = True
    cabo["fora_do_quadro"] = True  # no giro o fio sai pela borda, como em foto de produto
    mc = bpy.data.materials.new("cabo")
    mc.use_nodes = True
    mc.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = cor("preto")
    mc.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
    aplicar(cabo, mc)
    bpy.ops.object.shade_smooth()

    # lâmpada: bulbo morno no centro da cúpula
    luz = bpy.data.lights.new("lampada", "POINT")
    luz.energy = 0.16
    luz.color = (1.0, 0.74, 0.46)
    luz.shadow_soft_size = 0.014
    lo = ligar(bpy.data.objects.new("lampada", luz))
    lo.location = (0, 0, 0.075)
    lo["da_peca"] = True  # gira junto no giro fotográfico
    return [base, cup, cabo]


GIRO = dict(luz="penumbra", folga_giro=1.5)  # cilindro: sem folga a cúpula encosta na borda
ENCAIXES = [("cabo", "base")]  # o cabo entra pelo furo de trás da base


def modo_impressao(pecas, imprimindo):
    """Enquanto imprime a lâmpada está apagada; acende quando a cúpula fica pronta."""
    for o in pecas:
        for m in o.data.materials if o.type == "MESH" else []:
            if m and m.use_nodes and "forca_luz" in m.node_tree.nodes:
                no = m.node_tree.nodes["forca_luz"]
                if "acesa" not in no:
                    no["acesa"] = no.inputs[1].default_value
                no.inputs[1].default_value = 0.0 if imprimindo else no["acesa"]
