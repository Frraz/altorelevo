"""Acessórios pet: comedouro elevado com duas tigelas e plaquinha de osso com o nome."""
import math

import bpy
from formas import extrudar
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-26, elevacao=26, folga=1.05)
CENA = dict(mesa="concreto", props=("planta",))


def construir():
    suporte = caixa_arredondada("suporte", 0.2, 0.1, 0.05, 0.02, 12)
    for x in (-0.05, 0.05):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.036, depth=0.08, location=(x, 0, 0.05))
        booleano(suporte, bpy.context.active_object)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.0))
    vao = bpy.context.active_object
    vao.scale = (0.15, 0.2, 0.05)
    booleano(suporte, vao)
    chanfro(suporte, 0.0015, 3)
    aplicar_mods(suporte)
    suavizar_por_angulo(suporte)
    aplicar(suporte, filamento("turquesa"))
    pecas = [suporte]
    # tigelas de inox: o corpo passa pelo furo (r 36 mm) com folga e a aba apoia no tampo
    for x in (-0.05, 0.05):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, segments=96, ring_count=48, location=(x, 0, 0.05))
        tig = bpy.context.active_object
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 0.08))
        top = bpy.context.active_object
        top.scale = (0.1, 0.1, 0.06)
        booleano(tig, top)
        s = tig.modifiers.new("e", "SOLIDIFY")
        s.thickness = 0.002
        aplicar_mods(tig)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0376, minor_radius=0.0022, major_segments=96, minor_segments=16,
                                         location=(x, 0, 0.05 + 0.0022 + 0.00005))
        aba = bpy.context.active_object
        selecionar(tig, aba, ativo=tig)
        bpy.ops.object.join()
        bpy.ops.object.shade_smooth()
        aplicar(tig, filamento("cinza", "metal"))
        pecas.append(tig)
    # plaquinha de osso com nome
    import bmesh
    bm = bmesh.new()
    pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        pts.append((0.022 * math.cos(t), 0.008 * math.sin(t)))
    osso = mesh_de_bmesh("osso", bm, suave=False)
    bpy.data.objects.remove(osso, do_unlink=True)
    osso = caixa_arredondada("osso", 0.046, 0.016, 0.004, 0.004, 4)
    for x in (-0.024, 0.024):
        for y in (-0.006, 0.006):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0075, depth=0.004, location=(x, y, 0.002))
            booleano(osso, bpy.context.active_object, "UNION")
    chanfro(osso, 0.0008, 3)
    aplicar_mods(osso)
    suavizar_por_angulo(osso)
    aplicar(osso, filamento("dourado"))
    nome, = textos_alinhados("Luna", [("nome", 0.0, 0.0038, 0.001)], 0.03, peso="ExtraBold")
    aplicar(nome, filamento("#2e0911"))
    M = Matrix.Translation((0.03, -0.085, 0)) @ Matrix.Rotation(math.radians(-12), 4, "Z")
    for o in (osso, nome):
        o.matrix_world = M @ o.matrix_world
    return pecas + [osso, nome]
