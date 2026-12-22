"""Modelo didático: dupla hélice de DNA com bases coloridas, numa base."""
import math

import bpy
from lib import *

CAMERA = dict(azimute=-18, elevacao=10, folga=1.12)
CENA = dict(mesa="carvalho", props=("livros", "barro"))


def construir():
    pecas = []
    base = caixa_arredondada("base", 0.08, 0.08, 0.01, 0.03, 16)
    aplicar(base, filamento("#2e0911"))
    pecas.append(base)
    n, altura, raio, voltas = 26, 0.2, 0.026, 1.6
    pares = [("vermelho", "azul"), ("amarelo", "verde")]
    fitas = []
    for lado in (0, 1):
        pts = []
        for i in range(n):
            t = i / (n - 1)
            a = 2 * math.pi * voltas * t + lado * math.pi
            pts.append((raio * math.cos(a), raio * math.sin(a), 0.02 + altura * t))
        for i, p in enumerate(pts):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0055, segments=24, ring_count=12, location=p)
            s = bpy.context.active_object
            bpy.ops.object.shade_smooth()
            aplicar(s, filamento("branco"))
            pecas.append(s)
        fitas.append(pts)
        cu = bpy.data.curves.new(f"fita{lado}", "CURVE")
        cu.dimensions = "3D"
        sp = cu.splines.new("NURBS")
        sp.points.add(len(pts) - 1)
        for k, p in enumerate(pts):
            sp.points[k].co = (*p, 1)
        sp.use_endpoint_u = True
        sp.order_u = 4
        cu.bevel_depth = 0.0028
        cu.bevel_resolution = 4
        ob = ligar(bpy.data.objects.new(f"fita{lado}", cu))
        selecionar(ob)
        bpy.ops.object.convert(target="MESH")
        f = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        aplicar(f, filamento("creme"))
        pecas.append(f)
    for i in range(n):
        a, b = fitas[0][i], fitas[1][i]
        par = pares[i % 2]
        for k, cor in enumerate(par):
            p0 = [a[j] + (b[j] - a[j]) * (k * 0.5) for j in range(3)]
            p1 = [a[j] + (b[j] - a[j]) * (k * 0.5 + 0.5) for j in range(3)]
            mid = [(p0[j] + p1[j]) / 2 for j in range(3)]
            d = [p1[j] - p0[j] for j in range(3)]
            comp = math.sqrt(sum(x * x for x in d))
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0022, depth=comp, location=mid)
            c = bpy.context.active_object
            from mathutils import Vector
            c.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
            bpy.ops.object.shade_smooth()
            aplicar(c, filamento(cor))
            pecas.append(c)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.003, depth=0.02, location=(0, 0, 0.015))
    pino = bpy.context.active_object
    aplicar(pino, filamento("cinza"))
    pecas.append(pino)
    return pecas
