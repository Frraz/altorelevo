"""Topo de bolo dourado com nome e idade, espetado num bolo."""
import math

import bpy
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-16, elevacao=12, folga=0.86)
ENCAIXES = [("bolo", "contorno")]  # as hastes do topo ficam espetadas no bolo
CENA = dict(mesa="carvalho", props=("barro", "caneca"), parede="#cdbca8")


def construir():
    contorno, letras = textos_alinhados("Bia\n15 anos", [
        ("contorno", 0.1, 0.0, 0.003),
        ("letras", 0.0, 0.0028, 0.0016),
    ], 0.13, peso="ExtraBold", fechar=0.13, entrelinha=-1 / 3)
    for ob, c, t in ((contorno, "dourado", "pla"), (letras, "vinho", "pla")):  # vinho sobre dourado: lê de longe
        chanfro(ob, 0.0004, 2)
        aplicar_mods(ob)
        suavizar_por_angulo(ob, 30)
        aplicar(ob, filamento(c, t))
    lo, hi = bbox([contorno])
    hastes = []
    for x in (lo.x + 0.03, hi.x - 0.03):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, lo.y - 0.03, 0.0015))
        h = bpy.context.active_object
        h.scale = (0.005, 0.07, 0.003)
        bpy.ops.object.transform_apply(scale=True)
        booleano(contorno, h, "UNION")
    pecas = [contorno, letras]
    em_pe = Matrix.Translation((0, 0, 0.11)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, -lo.y, 0))
    for o in pecas:
        o.matrix_world = em_pe @ o.matrix_world
    # bolo (cenário): cobertura com bolinhas de chantilly em cima e embaixo, sobre um disco dourado
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.1, depth=0.085, location=(0, 0.004, 0.0445))
    bolo = bpy.context.active_object
    bolo.name = "bolo"
    chanfro(bolo, 0.006, 6, 30)
    aplicar_mods(bolo)
    suavizar_por_angulo(bolo)
    m = bpy.data.materials.new("bolo-cobertura")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#efcbd1")
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Subsurface Weight"].default_value = 0.3
    b.inputs["Subsurface Scale"].default_value = 0.003
    ru = nt.nodes.new("ShaderNodeTexNoise")
    ru.inputs["Scale"].default_value = 160.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(ru.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    aplicar(bolo, m)
    pecas.append(bolo)
    for z, r, n in ((0.087, 0.093, 54), (0.0055, 0.1, 60)):
        for k in range(n):
            a = math.tau * k / n
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0055, segments=16, ring_count=8,
                                                 location=(r * math.cos(a), 0.004 + r * math.sin(a), z))
            g = bpy.context.active_object
            g.scale.z = 0.8
            bpy.ops.object.shade_smooth()
            aplicar(g, m)
            pecas.append(g)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.118, depth=0.002, location=(0, 0.004, 0.001))
    disco = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    mp = bpy.data.materials.new("papel-disco")
    mp.use_nodes = True
    bp = mp.node_tree.nodes["Principled BSDF"]
    bp.inputs["Base Color"].default_value = srgb("#c9a35a")
    bp.inputs["Metallic"].default_value = 0.8
    bp.inputs["Roughness"].default_value = 0.35
    aplicar(disco, mp)
    pecas.append(disco)
    return pecas


def pecas_web(pecas):
    return pecas[:2]
