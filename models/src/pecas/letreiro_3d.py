"""Letreiro de prateleira: nome em relevo dourado sobre contorno creme, encaixado numa base.

Como se imprime de verdade: o contorno sai deitado (5 mm), as letras sobem 3 mm por cima
(troca de filamento no AMS) e uma aba na parte de baixo entra no rasgo da base, que é
impressa à parte. Nada coplanar: as letras começam 0,1 mm dentro do contorno.
"""
import math

import bpy
from lib import *
from mathutils import Matrix, Vector

CAMERA = dict(azimute=-24, elevacao=13, folga=1.12, focal=85)
CENA = dict(mesa="carvalho", props=("livros", "suculenta"))

LARGURA = 0.22
ESP = 0.005          # contorno
RELEVO = 0.003       # letras acima do contorno
BASE_H = 0.010
RASGO = 0.006        # profundidade do rasgo na base
FOLGA = 0.0002       # de cada lado da aba


def construir():
    contorno, letras = textos_alinhados("Ana\n& Leo", [
        ("contorno", 0.07, 0.0, ESP),
        ("letras", 0.0, ESP - 0.0001, RELEVO + 0.0001),
    ], LARGURA, peso="Bold", fechar=0.093, entrelinha=-1 / 3)

    # aba de encaixe embaixo do contorno (no plano do texto: y para cima, z = espessura)
    lo, hi = bbox([contorno])
    larg_aba = (hi.x - lo.x) * 0.62
    sobe, desce = 0.006, 0.0075 + RASGO
    bpy.ops.mesh.primitive_cube_add(size=1)
    aba = bpy.context.active_object
    aba.scale = (larg_aba, sobe + desce, ESP)
    aba.location = (0, lo.y + (sobe - desce) / 2, ESP / 2)
    bpy.ops.object.transform_apply(location=True, scale=True)
    booleano(contorno, aba, "UNION")

    for ob, c, t in ((contorno, "creme", "pla"), (letras, "dourado", "seda")):
        chanfro(ob, 0.0006, 3)
        aplicar_mods(ob)
        suavizar_por_angulo(ob, 30)
        aplicar(ob, filamento(c, t))
        # em pé: o texto passa a olhar para -y (para a câmera)
        ob.matrix_world = Matrix.Rotation(math.radians(90), 4, "X") @ ob.matrix_world

    # a aba desce até o fundo do rasgo
    z_aba = lo.y - desce
    for ob in (contorno, letras):
        ob.matrix_world = Matrix.Translation((0, 0, BASE_H - RASGO - z_aba)) @ ob.matrix_world

    # base com rasgo, impressa à parte
    base = caixa_arredondada("base", larg_aba + 0.04, 0.048, BASE_H, 0.007)
    base.location.y = -ESP / 2
    bpy.ops.mesh.primitive_cube_add(size=1)
    rasgo = bpy.context.active_object
    rasgo.scale = (larg_aba + 2 * FOLGA, ESP + 2 * FOLGA, RASGO + 0.001)
    rasgo.location = (0, -ESP / 2, BASE_H - RASGO + (RASGO + 0.001) / 2)
    bpy.ops.object.transform_apply(location=True, scale=True)
    selecionar(base)
    bpy.ops.object.transform_apply(location=True)
    booleano(base, rasgo)
    chanfro(base, 0.0008, 3)
    aplicar_mods(base)
    suavizar_por_angulo(base, 30)
    aplicar(base, filamento("creme", "pla"))
    return [base, contorno, letras]
