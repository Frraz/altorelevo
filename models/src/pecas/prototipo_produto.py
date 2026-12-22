"""Protótipo de produto: caixa de controle em duas metades, tampa ao lado, mostrando o interior."""
import math

import bpy
from lib import *
from mathutils import Matrix

CAMERA = dict(azimute=-30, elevacao=34, folga=1.08)
CENA = dict(mesa="concreto", props=("caneca", "livros"))


def casco(nome, lx, ly, lz, parede, raio):
    fora = caixa_arredondada(nome, lx, ly, lz, raio, 10)
    dentro = caixa_arredondada(nome + "-d", lx - 2 * parede, ly - 2 * parede, lz, raio - parede, 10)
    dentro.location.z = parede
    booleano(fora, dentro)
    return fora


def construir():
    base = casco("base", 0.11, 0.07, 0.03, 0.0025, 0.012)
    for x, y in ((-0.045, -0.025), (0.045, -0.025), (-0.045, 0.025), (0.045, 0.025)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0035, depth=0.024, location=(x, y, 0.012))
        torre = bpy.context.active_object
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0014, depth=0.03, location=(x, y, 0.016))
        booleano(torre, bpy.context.active_object)
        booleano(base, torre, "UNION")
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.055, 0, 0.018))
    usb = bpy.context.active_object
    usb.scale = (0.01, 0.012, 0.005)
    booleano(base, usb)
    chanfro(base, 0.0008, 3)
    aplicar_mods(base)
    suavizar_por_angulo(base)
    aplicar(base, filamento("cinza"))
    # placa eletrônica (cenário)
    # apoiada no topo das 4 torres de parafuso (z = 24 mm)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.024 + 0.0008 + 0.00005))
    pcb = bpy.context.active_object
    pcb.scale = (0.095, 0.058, 0.0016)
    aplicar(pcb, filamento("#1f5e3a", "seda"))
    # tampa ao lado, virada para cima, com tela e botões
    tampa = casco("tampa", 0.11, 0.07, 0.012, 0.0025, 0.012)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.015, 0, 0.0))
    janela = bpy.context.active_object
    janela.scale = (0.05, 0.034, 0.01)
    booleano(tampa, janela)
    for x in (0.03, 0.045):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0055, depth=0.01, location=(x, 0, 0))
        booleano(tampa, bpy.context.active_object)
    chanfro(tampa, 0.0008, 3)
    aplicar_mods(tampa)
    suavizar_por_angulo(tampa)
    aplicar(tampa, filamento("laranja"))
    tampa.matrix_world = Matrix.Translation((0.02, -0.09, 0.012)) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Rotation(math.radians(8), 4, "Z")
    botoes = []
    for x in (0.03, 0.045):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0048, depth=0.006,
                                            location=(0.02 + x, -0.09 + x * 0.14, 0.003))
        bt = bpy.context.active_object
        chanfro(bt, 0.001, 3, 30)
        aplicar_mods(bt)
        suavizar_por_angulo(bt)
        aplicar(bt, filamento("preto", "tpu"))
        botoes.append(bt)
    return [base, pcb, tampa] + botoes
