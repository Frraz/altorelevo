"""Ganchos numa régua aparafusada na parede, sobre um aparador, com chaves e um crachá pendurados."""
import math

import bmesh
import bpy
from formas import perfil_extrudado
from lib import *
from lib import _verts_mundo
from mathutils import Matrix, Vector

CAMERA = dict(azimute=-30, elevacao=8, folga=0.58, alvo_z=0.165)
CENA = dict(mesa="carvalho", props=())


def gancho(nome, x, cor):
    pts = [(0, 0), (0.004, 0), (0.004, 0.005), (0.028, 0.012), (0.032, 0.026), (0.026, 0.028),
           (0.024, 0.017), (0.004, 0.012), (0.004, 0.03), (0, 0.03)]
    g = perfil_extrudado(nome, [(y * 1.5, z * 1.5) for y, z in pts], 0.016)
    chanfro(g, 0.001, 3)
    aplicar_mods(g)
    suavizar_por_angulo(g)
    aplicar(g, filamento(cor))
    g.location = (x, 0, 0)
    return g


def _arvore(objs):
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    vs, ps = _verts_mundo(objs)
    return BVHTree.FromPolygons(vs, ps)


def _subir_ate_encostar(ob, fixos, sentido=1.0, limite=0.03, folga=0.00004):
    """Move o objeto em z (sentido +1 sobe, -1 desce) até encostar nos fixos."""
    base = ob.matrix_world.copy()
    fixo = _arvore(fixos)

    def corta(d):
        ob.matrix_world = Matrix.Translation((0, 0, sentido * d)) @ base
        return bool(_arvore([ob]).overlap(fixo))

    assert not corta(0.0), f"{ob.name} já começa cortando"
    lo, hi = 0.0, limite
    assert corta(hi), f"{ob.name} não encosta"
    for _ in range(24):
        m = (lo + hi) / 2
        if corta(m):
            hi = m
        else:
            lo = m
    corta(max(0.0, lo - folga))


def _metal(nome, cor, rug):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(cor)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rug
    return m


def construir():
    Z = 0.2  # altura da régua na parede, acima do aparador
    regua = caixa_arredondada("regua", 0.2, 0.012, 0.04, 0.004, 4)
    aplicar(regua, filamento("creme"))
    pecas = [regua]
    ganchos = []
    for k, x in enumerate((-0.06, 0.0, 0.06)):
        g = gancho(f"g{k}", x, ["dourado", "#2e0911", "dourado"][k])
        g.matrix_world = Matrix.Translation((x, -0.006, 0.004)) @ Matrix.Rotation(math.pi, 4, "Z")
        ganchos.append(g)
    pecas += ganchos
    for o in pecas:
        o.matrix_world = Matrix.Translation((0, 0, Z)) @ o.matrix_world
    bpy.context.view_layer.update()
    # parafusos nas pontas da régua (cabeça abaulada encostada na frente)
    aco = _metal("metal-parafuso", "#b9b7b2", 0.32)
    for x in (-0.09, 0.09):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.0042, location=(0, 0, 0))
        cab = bpy.context.active_object
        cab.scale.z = 0.38
        bpy.ops.object.transform_apply(scale=True)
        bm = bmesh.new()
        bm.from_mesh(cab.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-6], context="VERTS")
        bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
        bm.to_mesh(cab.data)
        bm.free()
        # fenda Phillips
        for ang in (0, 90):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.0016), rotation=(0, 0, math.radians(ang)))
            fenda = bpy.context.active_object
            fenda.scale = (0.0045, 0.0008, 0.0012)
            booleano(cab, fenda)
        cab.matrix_world = Matrix.Translation((x, -0.006 - 0.00005, Z + 0.02)) @ Matrix.Rotation(math.pi / 2, 4, "X")
        bpy.ops.object.select_all(action="DESELECT")
        cab.select_set(True)
        bpy.context.view_layer.objects.active = cab
        bpy.ops.object.shade_smooth()
        aplicar(cab, aco)
        pecas.append(cab)
    bpy.context.view_layer.update()
    # braço de cada gancho: onde a argola e a alça pousam (meio do assento, em y)
    def assento(g):
        """(y, z do meio do braço) no ponto do assento, medido com raios de cima e de baixo."""
        vs = _verts_mundo([g])[0]
        y = min(v.y for v in vs) * 0.62 + max(v.y for v in vs) * 0.38
        x = g.matrix_world.translation.x
        arv = _arvore([g])
        topo = arv.ray_cast(Vector((x, y, Z + 0.2)), Vector((0, 0, -1)))[0]
        baixo = arv.ray_cast(Vector((x, y, Z - 0.2)), Vector((0, 0, 1)))[0]
        return y, (topo.z + baixo.z) / 2

    # argola de chaves no primeiro gancho: entra pelo braço e pousa nas quinas de cima
    y0, z0 = assento(ganchos[0])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.014, minor_radius=0.0012, major_segments=96, minor_segments=12,
                                     location=(-0.06, y0, z0 - 0.002), rotation=(math.pi / 2, 0, 0))
    argola = bpy.context.active_object
    argola.name = "argola"
    bpy.ops.object.shade_smooth()
    aplicar(argola, filamento("cinza", "metal"))
    _subir_ate_encostar(argola, [ganchos[0]], sentido=-1.0, limite=0.008)
    pecas.append(argola)
    # duas chaves penduradas pelo furo no arame de baixo da argola (plano da chave cruzando o arame)
    bpy.context.view_layer.update()
    fundo = argola.matrix_world.translation.z - 0.014
    for k, dx in enumerate((-0.0013, 0.0013)):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ch = bpy.context.active_object
        ch.scale = (0.002, 0.008, 0.045)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.01, depth=0.002, location=(0, 0, 0.026), rotation=(0, math.pi / 2, 0))
        booleano(ch, bpy.context.active_object, "UNION")
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.003, depth=0.01, location=(0, 0, 0.0315), rotation=(0, math.pi / 2, 0))
        booleano(ch, bpy.context.active_object)
        chanfro(ch, 0.0003, 2, 30)
        aplicar_mods(ch)
        ch.name = f"chave{k}"
        giro = math.radians((-14, 11)[k])  # cada chave virada um pouco em torno do próprio arame
        ch.matrix_world = Matrix.Translation((-0.06 + dx, y0, fundo)) @ Matrix.Rotation(giro, 4, "X") @ Matrix.Translation((0, 0, -0.0315))
        aplicar(ch, _metal(f"metal-chave{k}", ("#c9a24f", "#a9aaa8")[k], (0.26, 0.3)[k]))
        _subir_ate_encostar(ch, [argola], sentido=-1.0, limite=0.003)
        pecas.append(ch)
    # cordão de crachá no último gancho: fita chata (6 mm x 0,8 mm) em laço oval
    y2, z2 = assento(ganchos[2])
    bpy.ops.curve.primitive_bezier_circle_add(radius=0.026, location=(0, 0, 0))
    cordao = bpy.context.active_object
    cordao.name = "cordao"
    cordao.data.resolution_u = 32
    cordao.data.extrude = 0.003
    cordao.scale = (1.0, 1.7, 1.0)
    bpy.ops.object.convert(target="MESH")
    cordao = bpy.context.active_object
    bpy.ops.object.transform_apply(scale=True)
    sol = cordao.modifiers.new("espessura", "SOLIDIFY")
    sol.thickness = 0.0008
    sol.offset = 0.0
    aplicar_mods(cordao)
    bpy.ops.object.shade_smooth()
    cordao.matrix_world = Matrix.Translation((0.06, y2, z2 - 0.026 * 1.7 + 0.01)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    tecido = bpy.data.materials.new("tecido-cordao")
    tecido.use_nodes = True
    nt = tecido.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#5a1626")
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Sheen Weight"].default_value = 0.6
    trama = nt.nodes.new("ShaderNodeTexWave")
    trama.inputs["Scale"].default_value = 900.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.2
    nt.links.new(trama.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    aplicar(cordao, tecido)
    cordao["nao_impresso"] = True
    _subir_ate_encostar(cordao, [ganchos[2]], sentido=-1.0, limite=0.012)
    pecas.append(cordao)
    # cartão (PVC branco, 54 x 86 mm) com rasgo no alto; a fita passa pelo rasgo
    bpy.context.view_layer.update()
    fundo_c = min(v.z for v in _verts_mundo([cordao])[0])
    cartao = caixa_arredondada("cartao", 0.054, 0.086, 0.0008, 0.003, 4)
    bpy.ops.object.transform_apply(location=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.036, 0.0004))
    rasgo = bpy.context.active_object
    rasgo.scale = (0.016, 0.0035, 0.01)
    booleano(cartao, rasgo)
    # arestas do rasgo subdivididas: o contato da fita com a borda do rasgo aparece na checagem
    bm = bmesh.new()
    bm.from_mesh(cartao.data)
    longas = [e for e in bm.edges if e.calc_length() > 0.01 and all(abs(v.co.y - 0.036) < 0.003 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm, edges=longas, cuts=60)
    bm.to_mesh(cartao.data)
    bm.free()
    papel = bpy.data.materials.new("papel-cracha")
    papel.use_nodes = True
    bp = papel.node_tree.nodes["Principled BSDF"]
    bp.inputs["Base Color"].default_value = srgb("#f4f1ea")
    bp.inputs["Roughness"].default_value = 0.35
    aplicar(cartao, papel)
    # x local (comprimento do rasgo) -> y; y local (altura do cartão) -> z; espessura -> x
    em_pe = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4()
    cartao.matrix_world = Matrix.Translation((0.06, y2, fundo_c + 0.0004)) @ Matrix.Rotation(math.radians(48), 4, "Z") @ \
        em_pe @ Matrix.Translation((0, -0.036, -0.0004))
    _subir_ate_encostar(cartao, [cordao], sentido=-1.0, limite=0.003)
    pecas.append(cartao)
    # parede onde a régua está aparafusada: só para a checagem (na foto vira a parede da cena)
    bpy.context.view_layer.update()
    lo, hi = bbox([regua])
    parede = caixa_arredondada("parede-fixacao", 0.3, 0.01, Z + 0.1, 0.001, 1)
    parede.location = (0, hi.y + 0.005 + 0.00005, 0)
    parede["nao_impresso"] = True
    aplicar(parede, filamento("#efe6da", camadas=False))
    return pecas + [parede]


def depois_da_cena(pecas):
    """A parede da cena encosta atrás da régua (a régua está aparafusada nela)."""
    bpy.context.view_layer.update()
    fix = bpy.data.objects["parede-fixacao"]
    fix.hide_render = True
    lo, hi = bbox([bpy.data.objects["regua"]])
    y_parede = hi.y + 0.00005
    for o in bpy.data.objects:
        if o.name.startswith("parede") and o is not fix and o.type == "MESH":
            o.rotation_euler = (math.pi / 2, 0, 0)
            o.location = (0, y_parede, 1.25)
        # luzes que ficariam atrás da parede passam para a frente, espelhadas
        if o.type == "LIGHT" and o.location.y > y_parede:
            o.location.y = y_parede - (o.location.y - y_parede)
            alvo = Vector((0, -0.03, 0.1))
            o.rotation_euler = (alvo - o.location).to_track_quat("-Z", "Y").to_euler()


def pecas_web(pecas):
    return pecas[:4]
