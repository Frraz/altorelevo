"""Dragão articulado (flexi, impresso montado): como sai da mesa da impressora.

Tudo apoiado em z = 0, como foi impresso. Entre duas vértebras há um vão visível e, por
cima dele, a junta de um flexi de verdade: uma lingueta arredondada da vértebra de trás
entra numa fenda da vértebra da frente, e um pino vertical da vértebra da frente passa
pelo furo da lingueta (folga de 0,4 mm em tudo, para girar). Cabeça engatada do mesmo
jeito, asas e patas como placas deitadas, ponta de cauda em flecha. PLA seda multicolor
(o degradê vem do próprio filamento). ~24 cm de comprimento.
"""
import math

import bmesh
import bpy
from formas import degrade, metabolas
from lib import *
from mathutils import Matrix, Vector

CAMERA = dict(azimute=-24, elevacao=50, folga=0.88, focal=70, avanco=0.15)
CENA = dict(mesa="nogueira", props=("planta", "caneca"), props_dist=1.2)
CORES = ["#2fc4b2", "#2b7fd4", "#8a5cd6", "#d04f9a"]
N = 22
FOLGA = 0.0004


def curva(u):
    """Espinha em S no plano da mesa (u de 0 = pescoço a 1 = ponta da cauda)."""
    x = -0.081 + 0.18 * u
    y = 0.03 * math.sin(math.pi * (1.6 * u - 0.15)) * (1 - 0.35 * u)
    return Vector((x, y, 0))


def amostrar(n=400):
    """Tabela de comprimento de arco para distribuir as vértebras sem buracos."""
    pts = [curva(i / n) for i in range(n + 1)]
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + (b - a).length)
    return pts, s


def ponto_em(s_alvo, pts, s):
    for i in range(1, len(s)):
        if s[i] >= s_alvo:
            t = (s_alvo - s[i - 1]) / (s[i] - s[i - 1])
            p = pts[i - 1].lerp(pts[i], t)
            tang = (pts[i] - pts[i - 1]).normalized()
            return p, tang
    return pts[-1], (pts[-1] - pts[-2]).normalized()


def vertebra(nome, comp, larg, alt):
    """Arco de base plana (seção em meia-elipse), afinando para a frente, com crista dorsal."""
    bm = bmesh.new()
    M = 14
    aneis = []
    for j, (x, esc) in enumerate(((-comp / 2, 1.0), (comp / 2, 0.86))):
        anel = [bm.verts.new((x, larg / 2 * esc, 0.0))]
        for i in range(1, M):
            a = math.pi * i / M
            anel.append(bm.verts.new((x, larg / 2 * esc * math.cos(a), alt * esc * math.sin(a) ** 0.8)))
        anel.append(bm.verts.new((x, -larg / 2 * esc, 0.0)))
        aneis.append(anel)
    a0, a1 = aneis
    for i in range(len(a0) - 1):
        bm.faces.new((a0[i], a0[i + 1], a1[i + 1], a1[i]))
    bm.faces.new(list(reversed(a0)))
    bm.faces.new(a1)
    bm.faces.new((a0[-1], a0[0], a1[0], a1[-1]))  # base plana
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_de_bmesh(nome, bm, suave=False)
    suavizar_por_angulo(ob, 40)

    # crista: lâmina triangular inclinada para trás
    bm = bmesh.new()
    e = larg * 0.11
    perfil = [(-comp * 0.45, alt * 0.8), (comp * 0.35, alt * 0.8), (-comp * 0.25, alt * 1.45)]
    v0 = [bm.verts.new((x, -e / 2, z)) for x, z in perfil]
    v1 = [bm.verts.new((x, e / 2, z)) for x, z in perfil]
    bm.faces.new(v0)
    bm.faces.new(list(reversed(v1)))
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((v0[i], v1[i], v1[j], v0[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    crista = mesh_de_bmesh(nome + "-c", bm, suave=False)
    booleano(ob, crista, "UNION")

    return ob


def vao(larg):
    """Vão visível entre duas vértebras (maior no pescoço, menor na cauda)."""
    return 0.0008 + 0.06 * larg


def junta(frente_ob, tras_ob, M_tras, comp_tras, larg_tras, alt_tras, entra):
    """Lingueta da vértebra de trás atravessando o vão até a fenda da da frente, com pino.

    M_tras: matriz da vértebra de trás (+x local aponta para a cabeça).
    entra: quanto a lingueta avança para dentro da peça da frente, a partir do vão.
    """
    wt = larg_tras * 0.42          # largura da lingueta
    ht = alt_tras * 0.42           # altura (impressa deitada, desde a mesa)
    rp = wt * 0.26                 # raio do pino
    x0 = comp_tras / 2 - 0.0015    # nasce 1,5 mm dentro da própria vértebra
    xp = comp_tras / 2 + vao(larg_tras) + entra - wt / 2  # centro da ponta arredondada (e do pino)

    def lingueta(nome, mais):
        bpy.ops.mesh.primitive_cube_add(size=1)
        b = bpy.context.active_object
        b.name = nome
        b.scale = (xp - x0 + mais, wt + 2 * mais, ht + mais)
        b.location = ((x0 + xp) / 2 - mais / 2, 0, (ht + mais) / 2)
        bpy.ops.object.transform_apply(location=True, scale=True)
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=wt / 2 + mais, depth=ht + mais,
                                            location=(xp, 0, (ht + mais) / 2))
        booleano(b, bpy.context.active_object, "UNION")
        b.matrix_world = M_tras
        return b

    # fenda na peça da frente (lingueta + folga, até um pouco acima dela)
    booleano(frente_ob, lingueta("fenda", FOLGA))
    # lingueta na peça de trás, com o furo do pino
    lg = lingueta("lingueta", 0.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rp + FOLGA, depth=ht * 3, location=(xp, 0, ht))
    furo = bpy.context.active_object
    furo.matrix_world = M_tras @ furo.matrix_world
    booleano(lg, furo)
    booleano(tras_ob, lg, "UNION")
    # pino da peça da frente: do chão até o teto da fenda, passando pelo furo
    hp = ht + FOLGA + 0.0004
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rp, depth=hp, location=(xp, 0, hp / 2))
    pino = bpy.context.active_object
    pino.matrix_world = M_tras @ pino.matrix_world
    booleano(frente_ob, pino, "UNION")


def placa(nome, contorno, espessura, lado=1):
    """Placa plana (asa, pata) extrudada a partir de um contorno 2D (x, y)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, lado * y, 0)) for x, y in contorno]
    f = bm.faces.new(vs if lado > 0 else list(reversed(vs)))
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z += espessura
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_de_bmesh(nome, bm, suave=False)


def cabeca():
    cab = metabolas("cabeca", [
        ((0, 0, 0.0095), 0.0145, "ELLIPSOID", (1.25, 0.9, 0.72)),
        ((-0.017, 0, 0.0075), 0.0105, "ELLIPSOID", (1.45, 0.72, 0.6)),  # focinho (para -x)
        ((0.004, 0.0085, 0.017), 0.0055),
        ((0.004, -0.0085, 0.017), 0.0055),
    ], resolucao=0.0007)
    for lado in (1, -1):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.0032, depth=0.02, location=(0.013, lado * 0.0075, 0.019))
        ch = bpy.context.active_object
        ch.rotation_euler = (lado * math.radians(-14), math.radians(68), 0)
        booleano(cab, ch, "UNION")
    # base plana: corta tudo abaixo de 1,2 mm e fecha o furo
    bm = bmesh.new()
    bm.from_mesh(cab.data)
    corte = 0.0012
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, corte),
                           plane_no=(0, 0, 1), clear_inner=True)
    borda = [e for e in bm.edges if e.is_boundary]
    bmesh.ops.holes_fill(bm, edges=borda)
    for v in bm.verts:
        v.co.z -= corte
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cab.data)
    bm.free()
    suavizar_por_angulo(cab, 50)
    return cab


def construir():
    pecas = []
    pts, s = amostrar()
    total = s[-1]
    # passo de cada vértebra proporcional à largura dela (cauda mais curta)
    larguras = [0.024 * (1 - 0.8 * (i / (N - 1)) ** 1.1) + 0.0045 for i in range(N)]
    passos = [0.42 * w + 0.0042 for w in larguras]
    escala = total / sum(passos)
    passos = [p * escala for p in passos]
    acum = 0.0
    quadros = []
    for i in range(N):
        k = i / (N - 1)
        larg, passo = larguras[i], passos[i]
        centro_s = acum + passo / 2
        acum += passo
        comp = passo - vao(larg)
        alt = larg * 0.62
        seg = vertebra(f"seg{i}", comp, larg, alt)
        p, tang = ponto_em(centro_s, pts, s)
        # a frente da vértebra (+x local) aponta para a cabeça (s decrescente)
        ang = math.atan2(-tang.y, -tang.x)
        seg.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, "Z")
        aplicar(seg, filamento(degrade(CORES, k), "seda"))
        seg["corrente"], seg["elo"] = "dragao", i
        pecas.append(seg)
        quadros.append((p, ang, larg, alt, comp))
    # juntas: a vértebra i+1 (de trás) engata na i (da frente)
    for i in range(N - 1):
        p, ang, larg, alt, comp = quadros[i + 1]
        M = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, "Z")
        junta(pecas[i], pecas[i + 1], M, comp, larg, alt, entra=0.3 * quadros[i][4])

    # cabeça, presa à primeira vértebra pelo mesmo tipo de pino
    p0, ang0, larg0, alt0, comp0 = quadros[0]
    frente = Vector((math.cos(ang0), math.sin(ang0), 0))
    cab = cabeca()
    cab.scale = (1.3, 1.3, 1.3)
    bpy.ops.object.select_all(action="DESELECT")
    selecionar(cab)
    bpy.ops.object.transform_apply(scale=True)
    cab.matrix_world = Matrix.Translation(p0 + frente * (comp0 / 2 + vao(larg0) + 0.0145 * 1.25 * 1.3 - 0.004)) @ Matrix.Rotation(ang0 + math.pi, 4, "Z")
    aplicar(cab, filamento(CORES[0], "seda"))
    cab["corrente"], cab["elo"] = "dragao", -1
    junta(cab, pecas[0], Matrix.Translation(p0) @ Matrix.Rotation(ang0, 4, "Z"), comp0, larg0, alt0, entra=0.008)
    pecas.append(cab)
    # olhos pretos embutidos (segunda cor do AMS): meio enterrados na cabeça
    for lado in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0032, segments=24, ring_count=12)
        olho = bpy.context.active_object
        olho.location = cab.matrix_world @ Vector((-0.0078, lado * 0.0137, 0.0163))
        bpy.ops.object.shade_smooth()
        aplicar(olho, filamento("preto", "seda", camadas=False))
        pecas.append(olho)

    # asas: deitadas na mesa, articuladas na 3ª vértebra, com nervuras em relevo
    p3, ang3, larg3 = quadros[3][:3]
    contorno = [(0.012, 0.0), (0.03, 0.035), (0.04, 0.072), (0.022, 0.062), (0.012, 0.079),
                (-0.004, 0.062), (-0.018, 0.071), (-0.026, 0.05), (-0.042, 0.052), (-0.034, 0.026), (-0.018, 0.0)]
    nervuras = [((0.0, 0.004), (0.04, 0.072)), ((0.0, 0.004), (0.012, 0.079)), ((0.0, 0.004), (-0.018, 0.071)),
                ((0.0, 0.004), (-0.042, 0.052))]
    contorno = [(x * 0.82, y * 0.82) for x, y in contorno]
    nervuras = [((a[0] * 0.82, a[1] * 0.82), (b[0] * 0.82, b[1] * 0.82)) for a, b in nervuras]
    for lado in (1, -1):
        base = Matrix.Translation(p3) @ Matrix.Rotation(ang3, 4, "Z") @ Matrix.Translation((0, lado * (larg3 / 2 - 0.002), 0))
        asa = placa(f"asa{lado}", contorno, 0.0016, lado)
        asa.matrix_world = base
        aplicar(asa, filamento(degrade(CORES, 0.3), "seda"))
        pecas.append(asa)
        for j, (a, b) in enumerate(nervuras):
            a, b = Vector((a[0], lado * a[1], 0)), Vector((b[0], lado * b[1], 0))
            d = b - a
            bpy.ops.mesh.primitive_cube_add(size=1)
            nv = bpy.context.active_object
            nv.name = f"nervura{lado}{j}"
            nv.scale = (d.length * 0.96, 0.0018, 0.0012)
            bpy.ops.object.transform_apply(scale=True)
            meio = (a + b) / 2
            nv.matrix_world = base @ Matrix.Translation((meio.x, meio.y, 0.0016 + 0.0006)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, "Z")
            aplicar(nv, filamento(degrade(CORES, 0.22), "seda"))
            pecas.append(nv)

    # patas: placas com três dedos, deitadas, presas às vértebras 4 (frente) e 11 (trás)
    pata = [(-0.004, 0.0), (0.004, 0.0), (0.006, 0.014), (0.012, 0.022), (0.009, 0.025), (0.005, 0.021),
            (0.004, 0.027), (0.0, 0.027), (-0.001, 0.021), (-0.005, 0.025), (-0.008, 0.022), (-0.003, 0.014)]
    for idx, inclina in ((7, 20), (13, -30)):
        p, ang, larg, alt = quadros[idx][:4]
        for lado in (1, -1):
            pt = placa(f"pata{idx}{lado}", pata, 0.0032, lado)
            pt.matrix_world = (Matrix.Translation(p) @ Matrix.Rotation(ang, 4, "Z")
                               @ Matrix.Translation((0, lado * (larg / 2 - 0.0025), 0))
                               @ Matrix.Rotation(math.radians(lado * inclina), 4, "Z"))
            aplicar(pt, filamento(degrade(CORES, idx / (N - 1)), "seda"))
            pecas.append(pt)

    # ponta da cauda em flecha, encaixada na última vértebra
    pn, angn, largn, altn = quadros[-1][:4]
    flecha = placa("flecha", [(0.0, -0.002), (-0.006, -0.008), (-0.019, 0.0), (-0.006, 0.008), (0.0, 0.002), (0.004, 0.0)], 0.0028)
    flecha.matrix_world = Matrix.Translation(pn) @ Matrix.Rotation(angn, 4, "Z") @ Matrix.Translation((-passos[-1] / 2 + 0.002, 0, 0))
    # a flecha é a ponta da última vértebra (mesma peça impressa)
    booleano(pecas[N - 1], flecha, "UNION")
    return pecas
