"""Brindes com a marca: porta-cartões com o logo na frente e chaveiros redondos."""
import math

import bpy
from formas import logo_relevo
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-22, elevacao=30, folga=1.05)
CENA = dict(mesa="carvalho", props=("caneca", "livros"))


def construir():
    pecas = []
    # porta-cartões: bloco com rasgo inclinado
    corpo = caixa_arredondada("porta", 0.1, 0.05, 0.032, 0.006, 6)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.004, 0.03))
    rasgo = bpy.context.active_object
    rasgo.scale = (0.092, 0.006, 0.04)
    rasgo.rotation_euler.x = math.radians(-14)
    booleano(corpo, rasgo)
    chanfro(corpo, 0.0012, 3)
    aplicar_mods(corpo)
    suavizar_por_angulo(corpo)
    aplicar(corpo, filamento("#2e0911"))
    pecas.append(corpo)
    # cartões de papel encostados na parede de trás do rasgo, escorregados até o fundo
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from lib import _verts_mundo

    def arvore(objs):
        bpy.context.view_layer.update()
        vs, ps = _verts_mundo(objs)
        return BVHTree.FromPolygons(vs, ps)

    inc = Matrix.Rotation(math.radians(-14), 4, "X")
    n = inc.to_3x3() @ Vector((0, 1, 0))  # normal do rasgo (para trás)
    sobe = inc.to_3x3() @ Vector((0, 0, 1))  # ao longo do rasgo
    centro = Vector((0, 0.004, 0.03))
    papel = bpy.data.materials.new("papel-cartao")
    papel.use_nodes = True
    bp = papel.node_tree.nodes["Principled BSDF"]
    bp.inputs["Base Color"].default_value = srgb("#f3efe6")
    bp.inputs["Roughness"].default_value = 0.7
    arv_corpo = arvore([corpo])
    for k in range(3):
        bpy.ops.mesh.primitive_cube_add(size=1)
        c = bpy.context.active_object
        c.name = f"cartao{k}"
        c.scale = (0.088, 0.0004, 0.052)
        bpy.ops.object.transform_apply(scale=True)
        aplicar(c, papel)
        # costas a 0,05 mm da parede de trás (ou do cartão de trás)
        afast = 0.003 - 0.0002 - 0.00005 - k * 0.00045
        alto = centro + n * afast + sobe * 0.03
        lo, hi = 0.0, 0.03

        def em(d):
            c.matrix_world = Matrix.Translation(alto - sobe * d) @ inc
            return bool(arvore([c]).overlap(arv_corpo))

        assert not em(0.0) and em(hi)
        for _ in range(24):
            m = (lo + hi) / 2
            if em(m):
                hi = m
            else:
                lo = m
        em(lo - 0.00003)
        pecas.append(c)
    # logo na face frontal
    for me in logo_relevo(0.024, 0.0, 0.0005):
        me.matrix_world = Matrix.Translation((0, -0.025, 0.016)) @ Matrix.Rotation(math.radians(90), 4, "X") @ me.matrix_world
        pecas.append(me)
    # chaveiros redondos com o logo
    for k, (x, y, rz) in enumerate(((-0.08, -0.065, 10), (-0.02, -0.082, -12), (0.045, -0.07, 4))):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.024, depth=0.004, location=(0, 0, 0.002))
        d = bpy.context.active_object
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0025, depth=0.02, location=(0, 0.019, 0.002))
        booleano(d, bpy.context.active_object)
        chanfro(d, 0.0006, 3)
        aplicar_mods(d)
        suavizar_por_angulo(d)
        aplicar(d, filamento(["#2e0911", "creme", "dourado"][k]))
        M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rz), 4, "Z")
        d.matrix_world = M @ d.matrix_world
        pecas.append(d)
        for me in logo_relevo(0.032, 0.004, 0.0004):
            me.matrix_world = M @ Matrix.Translation((0, -0.002, 0)) @ me.matrix_world
            pecas.append(me)
    return pecas
