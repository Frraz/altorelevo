"""Cena fotográfica "lifestyle": a peça sobre uma mesa de verdade, perto de uma janela.

- tampo com textura PBR (carvalho, nogueira ou concreto) e parede ao fundo, fora de foco;
- luz de janela: HDRI de interior + área grande e quente de um lado, rebatedor do outro;
- props reais (CC0, Poly Haven) atrás da peça, para dar escala sem esconder nada;
- câmera 4:5 com profundidade de campo calculada para a peça inteira ficar nítida.

Tudo em escala real (metros). Assets em models/assets (ver models/LICENSES.md).
"""
from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import lib
from lib import aplicar, bbox, ligar, mesh_de_bmesh, srgb

ASSETS = lib.RAIZ / "models/assets"

MESAS = {
    "carvalho": ("oak_veneer_01", 0.9, None),
    "nogueira": ("natural_walnut_veneer", 0.9, "#a9805c"),  # a textura vem clara: tinge de nogueira
    # o concreto do Poly Haven parecia carpete na foto: bancada de carvalho lavado em cinza
    "concreto": ("oak_veneer_01", 0.9, "#a59e97"),
}

# props: (arquivo gltf ou gerador, altura real aproximada em m)
PROPS = {
    "suculenta": "cheiridopsis_succulent",
    "planta": "potted_plant_02",
    "vaso": "ceramic_vase_03",
    "barro": "planter_pot_clay",
}


# ------------------------------------------------------------ materiais ----
def _material_pbr(nome: str, pasta: str, escala_m: float, cor_mult=None):
    """Material com diffuse/rough/normal do Poly Haven, mapeado em metros reais."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapa = nt.nodes.new("ShaderNodeMapping")
    s = 1 / escala_m
    mapa.inputs["Scale"].default_value = (s, s, s)
    nt.links.new(coord.outputs["Object"], mapa.inputs["Vector"])

    def img(arquivo, cor_srgb):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(ASSETS / "tex" / pasta / arquivo), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if cor_srgb else "Non-Color"
        nt.links.new(mapa.outputs["Vector"], t.inputs["Vector"])
        return t

    d = img("diff.jpg", True)
    if cor_mult:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = srgb(cor_mult)
        nt.links.new(d.outputs["Color"], mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    else:
        nt.links.new(d.outputs["Color"], b.inputs["Base Color"])
    r = img("rough.jpg", False)
    nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(img("nor.jpg", False).outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    return m


def _plano(nome, lx, ly):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= lx
        v.co.y *= ly
    return mesh_de_bmesh(nome, bm)


# ----------------------------------------------------------------- props ----
def _importar_prop(chave: str, filtro: str | None = None):
    pasta = PROPS[chave]
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ASSETS / "modelos" / pasta / f"{pasta}.gltf"))
    novos = [o for o in bpy.data.objects if o not in antes]
    if filtro:
        for o in [o for o in novos if o.type == "MESH" and filtro not in o.name]:
            bpy.data.objects.remove(o, do_unlink=True)
        novos = [o for o in bpy.data.objects if o not in antes]
    malhas = [o for o in novos if o.type == "MESH"]
    lib.selecionar(*malhas)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in novos:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    lib.selecionar(*malhas)
    if len(malhas) > 1:
        bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = f"prop-{chave}"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    lo, hi = bbox([ob])
    # base no chão, centro em (0,0)
    c = (lo + hi) / 2
    ob.data.transform(Matrix.Translation((-c.x, -c.y, -lo.z)))
    ob["prop"] = True
    return ob


def _livros(cores=("#6b4f3a", "#c9b79c", "#3d4a3f")):
    """Pilha de livros de capa dura (modelados): três blocos com miolo de papel."""
    objs = []
    z = 0.0
    rnd = random.Random(7)
    for i, cc in enumerate(cores):
        lx, ly, lz = 0.24 - i * 0.02, 0.17 - i * 0.012, 0.028 + 0.006 * (i % 2)
        capa = lib.caixa_arredondada(f"livro{i}", lx, ly, lz, 0.002, 3)
        capa.location.z = z
        capa.rotation_euler.z = math.radians(rnd.uniform(-8, 8))
        mc = bpy.data.materials.new(f"capa{i}")
        mc.use_nodes = True
        bc = mc.node_tree.nodes["Principled BSDF"]
        bc.inputs["Base Color"].default_value = srgb(cc)
        bc.inputs["Roughness"].default_value = 0.75
        aplicar(capa, mc)
        objs.append(capa)
        z += lz
    lib.selecionar(*objs)
    bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = "prop-livros"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob["prop"] = True
    return ob


def _caneca(cor_hex="#d6cbb6"):
    """Caneca de cerâmica artesanal (9 cm): levemente cônica, esmalte acetinado pintalgado."""
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=0.038, radius2=0.042, depth=0.09, location=(0, 0, 0.045))
    corpo = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=0.0335, radius2=0.0378, depth=0.09, location=(0, 0, 0.0515))
    lib.booleano(corpo, bpy.context.active_object)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.0062, major_segments=64, minor_segments=16,
                                     location=(0.046, 0, 0.05), rotation=(math.pi / 2, 0, 0))
    alca = bpy.context.active_object
    alca.scale = (0.85, 1.25, 1)
    lib.booleano(corpo, alca, "UNION")
    m = corpo.modifiers.new("b", "BEVEL")
    m.width = 0.0016
    m.segments = 4
    m.limit_method = "ANGLE"
    lib.aplicar_mods(corpo)
    lib.suavizar_por_angulo(corpo, 50)
    mc = bpy.data.materials.new("ceramica-caneca")
    mc.use_nodes = True
    nt = mc.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Coat Weight"].default_value = 0.25
    coord = nt.nodes.new("ShaderNodeTexCoord")
    ruido = nt.nodes.new("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = 900.0
    ruido.inputs["Detail"].default_value = 1.0
    nt.links.new(coord.outputs["Object"], ruido.inputs["Vector"])
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.interpolation = "CONSTANT"
    rampa.color_ramp.elements[0].color = srgb(cor_hex)
    rampa.color_ramp.elements[1].position = 0.7
    rampa.color_ramp.elements[1].color = srgb("#5b4a3a")
    nt.links.new(ruido.outputs["Fac"], rampa.inputs["Fac"])
    nt.links.new(rampa.outputs["Color"], b.inputs["Base Color"])
    mc.diffuse_color = srgb(cor_hex)
    aplicar(corpo, mc)
    corpo.name = "prop-caneca"
    corpo["prop"] = True
    return corpo


def _suculenta_no_vaso():
    """Uma suculenta (variante c) plantada no vaso de barro."""
    vaso = _importar_prop("barro")
    planta = _importar_prop("suculenta", filtro="succulent_c")
    vlo, vhi = bbox([vaso])
    plo, phi = bbox([planta])
    larg_v = vhi.x - vlo.x
    k = larg_v * 1.15 / max(phi.x - plo.x, phi.y - plo.y)
    planta.data.transform(Matrix.Diagonal((k, k, k, 1)))
    planta.location.z = (vhi.z - vlo.z) * 0.86
    lib.selecionar(vaso, planta)
    bpy.ops.object.join()
    ob = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.name = "prop-suculenta"
    ob["prop"] = True
    return ob


def criar_prop(chave: str):
    if chave == "suculenta":
        return _suculenta_no_vaso()
    if chave == "livros":
        return _livros()
    if chave == "caneca":
        return _caneca()
    p = _importar_prop(chave)
    if chave in ALTURA_PROP:  # alguns modelos vêm em escala de móvel
        lo, hi = bbox([p])
        k = ALTURA_PROP[chave] / (hi.z - lo.z)
        p.data.transform(Matrix.Diagonal((k, k, k, 1)))
    return p


ALTURA_PROP = {"vaso": 0.16, "barro": 0.11}


# ----------------------------------------------------------------- cena ----
def cena_mesa(objs, azimute=-30, elevacao=24, focal=85, folga=1.18, alvo_z=None, mesa="carvalho",
              props=("suculenta", "livros"), hdri="lythwood_room", luz="dia", parede="#e9dfd2",
              janela=-1, avanco=0.0, props_dist=1.7, **_ignorados):
    """Monta a cena e a câmera em volta das peças (já apoiadas em z = 0)."""
    s = bpy.context.scene
    lo, hi = bbox(objs)
    centro = (lo + hi) / 2
    raio = max((hi - lo).length / 2, 0.02)

    az, el = math.radians(azimute), math.radians(elevacao)
    frente = Vector((math.sin(az), -math.cos(az), 0))  # da peça para a câmera (no plano)
    atras = -frente
    lado = Vector((frente.y * -1, frente.x, 0))  # perpendicular, à direita de quem olha

    # câmera: distância para caber a esfera da peça no lado menor (horizontal do 4:5)
    cam_d = bpy.data.cameras.new("camera")
    cam_d.lens = focal
    cam_d.sensor_width = 36
    cam = ligar(bpy.data.objects.new("camera", cam_d))
    alvo = Vector((centro.x, centro.y, alvo_z if alvo_z is not None else centro.z))
    alvo += frente * (raio * avanco)  # compensa a perspectiva (a metade de perto parece maior)
    direcao = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    fov = 2 * math.atan((36 * 0.8 / 2) / focal)
    dist = raio * folga / math.sin(fov / 2)
    cam.location = alvo + direcao * dist
    cam.rotation_euler = (alvo - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_d.clip_start = 0.01
    cam_d.clip_end = 30
    # profundidade de campo: nítida na profundidade da peça, fundo desfocado.
    # DOF ≈ 2·N·c·d²/f²  ->  N = DOF·f²/(2·c·d²), com c = 0,03 mm
    f = focal / 1000
    profundidade = raio * 1.5
    n = profundidade * f * f / (2 * 0.00003 * dist * dist)
    cam_d.dof.use_dof = True
    cam_d.dof.focus_object = None
    cam_d.dof.focus_distance = dist
    cam_d.dof.aperture_fstop = max(2.8, min(16.0, n))
    cam_d.dof.aperture_blades = 7
    s.camera = cam

    # mesa: tampo grande (a câmera nunca vê a borda) e parede ao fundo
    tampo = _plano("mesa", 3.0, 3.0)
    tampo.location = (centro.x, centro.y, -0.0002)
    tampo.rotation_euler.z = az + math.radians(4)
    pasta, escala, tinta = MESAS[mesa]
    aplicar(tampo, _material_pbr("mesa", pasta, escala, cor_mult=tinta))
    d_parede = max(0.5, raio * 7)
    parede_ob = _plano("parede", 4.0, 2.5)
    parede_ob.rotation_euler = (math.pi / 2, 0, az)
    parede_ob.location = Vector((centro.x, centro.y, 1.25)) + atras * d_parede
    aplicar(parede_ob, _material_pbr("parede", "painted_plaster_wall", 1.2, cor_mult=parede))

    # props atrás da peça, um de cada lado, sem encostar (e fora da linha de visão)
    rnd = random.Random(hash(tuple(props)) & 0xFFFF)
    for i, chave in enumerate(props):
        p = criar_prop(chave)
        plo, phi = bbox([p])
        r_prop = max(phi.x - plo.x, phi.y - plo.y) / 2
        sinal = -1 if i % 2 == 0 else 1
        ang = math.radians(rnd.uniform(18, 34)) * sinal
        dirp = (atras * math.cos(ang) + lado * math.sin(ang)).normalized()
        afast = raio * props_dist + r_prop + 0.04 + 0.08 * (i // 2)
        pos = Vector((centro.x, centro.y, 0)) + dirp * afast
        p.location = (pos.x, pos.y, 0)
        p.rotation_euler.z = rnd.uniform(0, math.tau)

    # luz: HDRI de interior + janela (área grande e quente) + rebatedor
    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(ASSETS / "hdri" / f"{hdri}_2k.hdr"), check_existing=True)
    mapa = nt.nodes.new("ShaderNodeMapping")
    mapa.inputs["Rotation"].default_value = (0, 0, az + math.radians(110))
    coord = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(coord.outputs["Generated"], mapa.inputs["Vector"])
    nt.links.new(mapa.outputs["Vector"], env.inputs["Vector"])
    bg = nt.nodes["Background"]
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = {"dia": 0.3, "penumbra": 0.1}.get(luz, 0.025)
    s.world = w

    def area(nome, pos, energia, tam, cor_hex, alvo_luz=alvo):
        ld = bpy.data.lights.new(nome, "AREA")
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = tam
        ld.energy = energia
        ld.color = srgb(cor_hex)[:3]
        ob = ligar(bpy.data.objects.new(nome, ld))
        ob.location = pos
        ob.rotation_euler = (alvo_luz - ob.location).to_track_quat("-Z", "Y").to_euler()
        return ob

    k = max(raio / 0.08, 0.5)  # janela mais longe para peças maiores
    base = Vector((centro.x, centro.y, 0))
    jan = base + (lado * janela * 1.3 + atras * 0.5) * k + Vector((0, 0, 0.9 * k))
    fator = {"dia": 1.0, "penumbra": 0.3}.get(luz, 0.05)
    area("janela", jan, 420 * k * k * fator, (1.2 * k, 1.6 * k), "#fff1df")
    reb = base + (-lado * janela * 1.0 + frente * 0.6) * k + Vector((0, 0, 0.35 * k))
    area("rebatedor", reb, 12 * k * k * fator, (0.8 * k, 0.8 * k), "#fbf6ee")
    # recorte: luz estreita atrás, do lado oposto da janela, desenha o contorno e o brilho
    rec = base + (-lado * janela * 0.7 + atras * 0.9) * k + Vector((0, 0, 0.5 * k))
    area("recorte", rec, 70 * k * k * fator, (0.25 * k, 0.6 * k), "#ffe9cf")
    return cam


# -------------------------------------------------------------- checagem ----
NAO_IMPRESSO = ("metal", "tela", "luz", "celular", "vidro", "ceramica", "capa", "bolo", "papel")


def _impresso(o):
    if o.get("prop") or o.type != "MESH":
        return False
    mats = [m.name for m in o.data.materials if m]
    return not any(any(m.startswith(p) for p in NAO_IMPRESSO) for m in mats) and not o.get("nao_impresso")


def _encostam(a, b, tol):
    """Encostam se um vértice de uma fica a menos de tol da outra, ou dentro dela (encaixada)."""
    (va, ta), (vb, tb) = a, b
    for vs, arvore in ((va, tb), (vb, ta)):
        for v in vs:
            loc, normal, _, d = arvore.find_nearest(v, 0.05)
            if loc is None:
                continue
            if d < tol or (v - loc).dot(normal) < 0:
                return True
    return False


def _ilhas(verts, polys):
    """Separa a malha em partes soltas (faces ligadas por vértices) -> [(verts, polys)]."""
    pai = list(range(len(verts)))

    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i

    for p in polys:
        r0 = raiz(p[0])
        for i in p[1:]:
            ri = raiz(i)
            if ri != r0:
                pai[ri] = r0
    grupos = {}
    for p in polys:
        grupos.setdefault(raiz(p[0]), []).append(p)
    saida = []
    for ps in grupos.values():
        usados = sorted({i for p in ps for i in p})
        novo = {i: k for k, i in enumerate(usados)}
        saida.append(([verts[i] for i in usados], [tuple(novo[i] for i in p) for p in ps]))
    return saida


def _casco(verts):
    bm = bmesh.new()
    for v in verts:
        bm.verts.new(v)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    for g in r["geom_interior"] + r["geom_unused"]:
        if isinstance(g, bmesh.types.BMVert) and g.is_valid:
            bm.verts.remove(g)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    arv = BVHTree.FromBMesh(bm)
    bm.free()
    return arv


def _dentro(arvore, v):
    loc, normal, _, _ = arvore.find_nearest(v)
    return loc is not None and (v - loc).dot(normal) < -1e-5


def verificar_peca(objs, tol=0.00015, limite=0.256, encaixes=()):
    """Falha (AssertionError) se a peça não faz sentido físico:

    - parte flutuando: cada ILHA de cada malha (parte solta dentro do mesmo objeto, como uma
      linha de texto que não encosta na outra) precisa tocar a mesa ou uma parte apoiada
      (a menos de tol, ou encaixada dentro dela);
    - atravessamento: um objeto não impresso (argola, chave, celular...) não pode cortar uma
      peça impressa, salvo os pares em `encaixes` [(prefixo_a, prefixo_b)];
    - corrente: objetos com a propriedade "corrente" (elos de uma peça articulada, na ordem
      de "elo") precisam estar engatados no vizinho: parte de um entra no casco do outro;
    - tamanho: cada peça impressa cabe na A1 (limite).
    """
    deps = bpy.context.evaluated_depsgraph_get()
    malhas = [o for o in objs if o.type == "MESH"]
    por_obj, partes = {}, {}
    for o in malhas:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        mw = o.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        por_obj[o.name] = (verts, polys, BVHTree.FromPolygons(verts, polys, epsilon=0.0))
        ilhas = _ilhas(verts, polys)
        for k, (vs, ps) in enumerate(ilhas):
            nome = o.name if len(ilhas) == 1 else f"{o.name}[ilha {k + 1}/{len(ilhas)}]"
            partes[nome] = (vs, BVHTree.FromPolygons(vs, ps, epsilon=0.0))

    problemas = []
    apoiado = {n for n, (vs, _) in partes.items() if vs and min(v.z for v in vs) < tol}
    mudou = True
    while mudou:
        mudou = False
        for n in partes:
            if n in apoiado:
                continue
            if any(_encostam(partes[n], partes[m], tol) for m in list(apoiado)):
                apoiado.add(n)
                mudou = True
    soltas = sorted(set(partes) - apoiado)
    if soltas:
        problemas.append(f"partes flutuando: {', '.join(soltas[:12])}{' ...' if len(soltas) > 12 else ''}")

    def liberado(a, b):
        return any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in encaixes)

    for n in malhas:
        if _impresso(n) or n.get("prop"):
            continue
        for p in malhas:
            if not _impresso(p) or liberado(n.name, p.name):
                continue
            if por_obj[n.name][2].overlap(por_obj[p.name][2]):
                problemas.append(f"{n.name} atravessa {p.name}")

    correntes = {}
    for o in malhas:
        if o.get("corrente"):
            correntes.setdefault(o["corrente"], []).append(o)
    for nome, elos in correntes.items():
        elos.sort(key=lambda o: o["elo"])
        for a, b in zip(elos, elos[1:]):
            va, vb = por_obj[a.name][0], por_obj[b.name][0]
            ca, cb = _casco(va), _casco(vb)
            engate = sum(_dentro(cb, v) for v in va[:: max(1, len(va) // 1500)]) + \
                sum(_dentro(ca, v) for v in vb[:: max(1, len(vb) // 1500)])
            if engate < 3:
                problemas.append(f"corrente {nome}: {a.name} não engata em {b.name}")

    for o in malhas:
        if _impresso(o):
            vs = por_obj[o.name][0]
            dims = [max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)]
            if max(dims) > limite:
                problemas.append(f"{o.name} mede {max(dims) * 100:.1f} cm (> {limite * 100:.1f} cm)")
    lo, hi = bbox(malhas)
    tam = hi - lo
    print(f"MEDIDAS {tam.x * 100:.1f} x {tam.y * 100:.1f} x {tam.z * 100:.1f} cm")
    if problemas:
        raise AssertionError("; ".join(problemas))
    print("CHECAGEM ok")
