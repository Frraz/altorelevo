"""Formas reutilizáveis entre as peças: SVG em camadas, metabolas, litofania, engrenagens."""
from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

from lib import aplicar, aplicar_mods, bbox, filamento, ligar, mesh_de_bmesh, selecionar


# ------------------------------------------------------------ cores ----
def misturar(h1: str, h2: str, t: float) -> str:
    a = [int(h1.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def degrade(cores: list[str], t: float) -> str:
    t = min(1.0, max(0.0, t)) * (len(cores) - 1)
    i = min(int(t), len(cores) - 2)
    return misturar(cores[i], cores[i + 1], t - i)


# ------------------------------------------------- malha plana -> sólido ----
def extrudar(me_ob, espessura: float, z0: float = 0.0):
    """Extruda para cima (+z) uma malha plana preenchida, apoiando em z0."""
    bm = bmesh.new()
    bm.from_mesh(me_ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z += espessura
    for v in bm.verts:
        v.co.z += z0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me_ob.data)
    bm.free()
    return me_ob


def svg_camadas(svg: Path, largura: float, resolucao=6):
    """Importa um SVG e devolve {cor_hex: malha plana}, centrado na origem, com a largura dada."""
    antes = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=str(svg))
    novos = [o for o in bpy.data.objects if o not in antes and o.type == "CURVE"]
    lo, hi = bbox(novos)
    s = largura / (hi.x - lo.x)
    c = (lo + hi) / 2
    grupos: dict[str, list] = {}
    for ob in novos:
        ob.data.dimensions = "2D"
        ob.data.fill_mode = "BOTH"
        for sp in ob.data.splines:
            sp.resolution_u = resolucao
        mat = ob.data.materials[0] if ob.data.materials else None
        if mat is not None:
            r, g, b, _ = mat.diffuse_color
            lin = lambda x: (x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)
            hexc = "#" + "".join(f"{round(max(0, min(1, lin(v))) * 255):02x}" for v in (r, g, b))
        else:
            hexc = "#000000"
        selecionar(ob)
        bpy.ops.object.convert(target="MESH")
        me = bpy.context.active_object
        me.matrix_world = Matrix.Translation((-c.x * s, -c.y * s, 0)) @ Matrix.Diagonal((s, s, s, 1)) @ me.matrix_world
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        grupos.setdefault(hexc, []).append(me)
    out = {}
    for hexc, obs in grupos.items():
        selecionar(*obs)
        if len(obs) > 1:
            bpy.ops.object.join()
        out[hexc] = bpy.context.active_object
        out[hexc].data.materials.clear()
    return out


# ------------------------------------------------------------ orgânico ----
def metabolas(nome: str, elementos, resolucao=0.0025, suavizar=2):
    """elementos: [(posição, raio, tipo, escala, rotação)] -> malha lisa.

    O raio é o raio visível de uma bola isolada. Em ELLIPSOID a escala multiplica o raio
    por eixo; em CAPSULE escala[0] é o meio-comprimento em múltiplos do raio.
    O Blender limita a resolução de metabolas a 5 mm, então a peça é gerada 10x maior
    e reduzida depois.
    """
    K = 10.0
    LIMIAR = 0.6
    ajuste = 1.0 / math.sqrt(1 - LIMIAR)  # raio de influência que dá o raio visível pedido
    mb = bpy.data.metaballs.new(nome)
    mb.resolution = max(0.005, resolucao * K)
    mb.render_resolution = mb.resolution
    mb.threshold = LIMIAR
    for el in elementos:
        pos, raio = Vector(el[0]) * K, el[1] * K * ajuste
        tipo = el[2] if len(el) > 2 else "BALL"
        e = mb.elements.new(type=tipo)
        e.co = pos
        e.radius = raio
        esc = el[3] if len(el) > 3 and el[3] is not None else (1, 1, 1)
        if tipo == "CAPSULE":
            e.size_x = esc[0] * el[1] * K
        elif tipo == "ELLIPSOID":
            e.size_x, e.size_y, e.size_z = esc
        if len(el) > 4 and el[4] is not None:
            e.rotation = el[4]
    ob = ligar(bpy.data.objects.new(nome, mb))
    selecionar(ob)
    bpy.ops.object.convert(target="MESH")
    me = bpy.context.active_object
    me.name = nome
    me.scale = (1 / K, 1 / K, 1 / K)
    bpy.ops.object.transform_apply(scale=True)
    if suavizar:
        m = me.modifiers.new("liso", "SMOOTH")
        m.iterations = suavizar
        m.factor = 0.6
        aplicar_mods(me)
    for p in me.data.polygons:
        p.use_smooth = True
    return me


def low_poly(ob, proporcao=0.04):
    """Facetado: decimação + sombreamento plano (escultura low poly)."""
    m = ob.modifiers.new("facetas", "DECIMATE")
    m.ratio = proporcao
    aplicar_mods(ob)
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


# ----------------------------------------------------------- litofania ----
def litofania_cilindro(nome, imagem, raio=0.045, altura=0.12, esp_min=0.0008, esp_max=0.0032,
                       n_ang=360, n_alt=240):
    """Cilindro de litofania: parede mais grossa onde a imagem é escura (fica mais escura na luz)."""
    bm = bmesh.new()
    brilhos = {}
    fora, dentro = [], []
    for j in range(n_alt + 1):
        z = altura * j / n_alt
        lf, ld = [], []
        for i in range(n_ang):
            a = 2 * math.pi * i / n_ang
            u = i / n_ang
            v = j / n_alt
            borda = 0.0035 < z < altura - 0.0035
            brilho = imagem(u, v) if borda else 0.0
            e = esp_max - (esp_max - esp_min) * brilho
            vf = bm.verts.new(((raio + e) * math.cos(a), (raio + e) * math.sin(a), z))
            vd = bm.verts.new((raio * math.cos(a), raio * math.sin(a), z))
            brilhos[vf] = brilhos[vd] = brilho if borda else 0.0
            lf.append(vf)
            ld.append(vd)
        fora.append(lf)
        dentro.append(ld)
    for j in range(n_alt):
        for i in range(n_ang):
            k = (i + 1) % n_ang
            bm.faces.new((fora[j][i], fora[j][k], fora[j + 1][k], fora[j + 1][i]))
            bm.faces.new((dentro[j][k], dentro[j][i], dentro[j + 1][i], dentro[j + 1][k]))
    for j in (0, n_alt):
        for i in range(n_ang):
            k = (i + 1) % n_ang
            f = (fora[j][i], dentro[j][i], dentro[j][k], fora[j][k])
            bm.faces.new(f if j == 0 else tuple(reversed(f)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    camada = bm.loops.layers.color.new("brilho")
    for face in bm.faces:
        for loop in face.loops:
            b = brilhos.get(loop.vert, 0.0)
            loop[camada] = (b, b, b, 1.0)
    return mesh_de_bmesh(nome, bm)


def material_litofania(acesa=True, cor_luz=(1.0, 0.62, 0.3)):
    """Litofania: plástico branco; acesa, cada ponto brilha conforme a espessura da parede
    (atributo "brilho": 1 = parede fina, deixa passar luz; 0 = grossa, fica escura)."""
    m = bpy.data.materials.new("litofania")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.3, 0.2, 0.14, 1) if acesa else (0.86, 0.84, 0.8, 1)
    b.inputs["Roughness"].default_value = 0.6
    if acesa:
        attr = nt.nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "brilho"
        curva = nt.nodes.new("ShaderNodeMath")
        curva.operation = "POWER"
        curva.inputs[1].default_value = 1.8
        nt.links.new(attr.outputs["Color"], curva.inputs[0])
        forca = nt.nodes.new("ShaderNodeMath")
        forca.operation = "MULTIPLY"
        forca.inputs[1].default_value = 5.0
        nt.links.new(curva.outputs[0], forca.inputs[0])
        b.inputs["Emission Color"].default_value = (*cor_luz, 1)
        nt.links.new(forca.outputs[0], b.inputs["Emission Strength"])
    return m


def paisagem(u, v):
    """Imagem procedural para litofania: céu claro, lua, serras em camadas e pássaros."""
    from mathutils import noise

    x = u * 6.0
    ceu = 0.75 + 0.25 * v
    lua_d = math.hypot((u - 0.8) * 6.0, (v - 0.72) * 2.2)
    if lua_d < 0.16:
        ceu = 1.0
    elif lua_d < 0.22:
        ceu = max(ceu, 0.95)
    serra1 = 0.48 + 0.12 * noise.fractal(Vector((x * 0.9, 0.3, 0)), 0.8, 2.0, 4)
    serra2 = 0.32 + 0.09 * noise.fractal(Vector((x * 1.6, 2.1, 0)), 0.7, 2.0, 4)
    chao = 0.16 + 0.03 * noise.noise(Vector((x * 3, 5, 0)))
    if v < chao:
        return 0.05
    if v < serra2:
        return 0.28
    if v < serra1:
        return 0.55
    # pássaros: pequenos "v" escuros
    for bx, by in ((0.66, 0.8), (0.7, 0.84), (0.75, 0.79)):
        dx, dy = (u - bx) * 6.0, (v - by) * 2.2
        if abs(dx) < 0.07 and abs(dy - abs(dx) * 0.6) < 0.012:
            return 0.2
    return ceu


# ----------------------------------------------------------- mecânica ----
def engrenagem(nome, dentes=24, modulo=0.0015, espessura=0.008, furo=0.004, plano_d=None):
    """Engrenagem de dentes retos (perfil aproximado de evolvente) com furo e chaveta opcional."""
    rp = dentes * modulo / 2
    ra = rp + modulo
    rf = rp - 1.25 * modulo
    bm = bmesh.new()
    pts = []
    for t in range(dentes):
        base = 2 * math.pi * t / dentes
        passo = 2 * math.pi / dentes
        for f, r in ((0.0, rf), (0.12, rf), (0.22, rp), (0.3, ra), (0.45, ra), (0.53, rp), (0.63, rf)):
            a = base + f * passo
            pts.append((r * math.cos(a), r * math.sin(a)))
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    bm.faces.new(vs)
    ob = mesh_de_bmesh(nome, bm, suave=False)
    extrudar(ob, espessura)
    if furo:
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=furo, depth=espessura * 3, location=(0, 0, espessura / 2))
        from lib import booleano

        booleano(ob, bpy.context.active_object)
    return ob


def coracao(nome, largura=0.03, n=96):
    bm = bmesh.new()
    vs = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        vs.append(bm.verts.new((x * largura / 34, y * largura / 34, 0)))
    bm.faces.new(vs)
    return mesh_de_bmesh(nome, bm, suave=False)


def perfil_extrudado(nome, pontos2d, largura, eixo="X"):
    """Polígono no plano YZ (perfil lateral) extrudado ao longo de X com a largura dada."""
    bm = bmesh.new()
    vs = [bm.verts.new((0, y, z)) for y, z in pontos2d]
    f = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    ob = mesh_de_bmesh(nome, bm, suave=False)
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.x += largura
    for v in bm.verts:
        v.co.x -= largura / 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return ob


def litofania_painel(nome, imagem, largura=0.13, altura=0.095, raio_arco=0.22,
                     esp_min=0.0006, esp_max=0.0032, nx=300, nz=220):
    """Painel de litofania levemente curvo (porta-retrato). Mesmo atributo "brilho"."""
    bm = bmesh.new()
    brilhos = {}
    frente, tras = [], []
    ang_total = largura / raio_arco
    for j in range(nz + 1):
        z = altura * j / nz
        lf, lt = [], []
        for i in range(nx + 1):
            a = -ang_total / 2 + ang_total * i / nx
            u, v = i / nx, j / nz
            borda = 0.004 < z < altura - 0.004 and 0.02 < u < 0.98
            b = imagem(u, v) if borda else 0.0
            e = esp_max - (esp_max - esp_min) * b
            # costas planas no arco; a frente avança conforme a espessura
            ct = Vector((raio_arco * math.sin(a), raio_arco * math.cos(a) - raio_arco, z))
            nrm = Vector((math.sin(a), math.cos(a), 0))
            vt = bm.verts.new(ct)
            vf = bm.verts.new(ct - nrm * e)
            brilhos[vt] = brilhos[vf] = b
            lf.append(vf)
            lt.append(vt)
        frente.append(lf)
        tras.append(lt)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((frente[j][i], frente[j][i + 1], frente[j + 1][i + 1], frente[j + 1][i]))
            bm.faces.new((tras[j][i + 1], tras[j][i], tras[j + 1][i], tras[j + 1][i + 1]))
    for j in range(nz):
        for i in (0, nx):
            bm.faces.new((frente[j][i], frente[j + 1][i], tras[j + 1][i], tras[j][i]))
    for j in (0, nz):
        for i in range(nx):
            bm.faces.new((frente[j][i], tras[j][i], tras[j][i + 1], frente[j][i + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    camada = bm.loops.layers.color.new("brilho")
    for face in bm.faces:
        for loop in face.loops:
            b = brilhos.get(loop.vert, 0.0)
            loop[camada] = (b, b, b, 1.0)
    return mesh_de_bmesh(nome, bm)


def praia(u, v):
    """Pôr do sol no rio com uma palmeira (para litofania)."""
    from mathutils import noise

    sol = math.hypot((u - 0.62) * 1.4, (v - 0.42) * 1.0)
    ceu = 0.62 + 0.38 * max(0.0, 1.0 - sol * 2.2)
    agua = 0.3
    if v < 0.3:
        reflexo = abs(u - 0.62) < 0.05 + 0.03 * noise.noise(Vector((u * 30, v * 60, 0)))
        return 0.75 if reflexo and (int(v * 60) % 2 == 0) else agua
    if sol < 0.11:
        return 1.0
    # margem com mata baixa
    mata = 0.3 + 0.05 * noise.fractal(Vector((u * 9, 1.2, 0)), 0.7, 2.0, 4)
    if v < mata:
        return 0.12
    # palmeira à esquerda: tronco curvo e folhas
    tx = 0.2 + 0.06 * (v - 0.3)
    if 0.3 < v < 0.78 and abs(u - tx) < 0.012:
        return 0.08
    cx, cy = 0.2 + 0.06 * 0.48, 0.79
    for k in range(7):
        ang = math.pi * (0.05 + 0.9 * k / 6)
        for s in range(40):
            r = s / 40 * 0.2
            px = cx + math.cos(ang) * r * 0.75
            py = cy + math.sin(ang) * r * 0.6 - (r ** 2) * 2.2
            if math.hypot(u - px, (v - py) * 0.9) < 0.012 * (1 - s / 48):
                return 0.08
    return ceu


# Símbolo da marca como sai da A1 com o AMS Lite: as 9 cores do SVG viram 3 filamentos, em
# degraus do mais escuro ao mais claro (o 4º filamento é a base). Cada degrau é um contorno
# limpo (máscara + potrace) que começa um pouco dentro do de baixo: nada coplanar.
LOGO_GRUPOS = {
    "#bd8235": 0, "#d9a048": 0,
    "#e2a64b": 1, "#e6ac50": 1, "#e9bc72": 1, "#f5cf86": 1, "#f6d470": 1,
    "#e3c3a2": 2, "#faead4": 2,
}
LOGO_FILAMENTOS = ("dourado_escuro", "dourado", "creme")
_logo_pbms: list = []


def _logo_mascaras():
    """PBMs acumuladas (geradas uma vez): degrau k = pixels do grupo k ou mais claro."""
    import subprocess

    import numpy as np
    from lib import _TMP, RAIZ
    if _logo_pbms:
        return _logo_pbms
    _TMP.mkdir(exist_ok=True)
    png = _TMP / "simbolo.png"
    subprocess.run(["inkscape", str(RAIZ / "web/public/brand/simbolo-3d.svg"), "--export-type=png",
                    f"--export-filename={png}", "--export-width=2000", "--export-background-opacity=0"],
                   check=True, capture_output=True)
    img = bpy.data.images.load(str(png))
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]  # linha 0 = topo
    bpy.data.images.remove(img)
    paleta = np.array([[int(k[i:i + 2], 16) / 255 for i in (1, 3, 5)] for k in LOGO_GRUPOS])
    grupo = np.array(list(LOGO_GRUPOS.values()))
    rgb = px[..., :3]  # PNG de 8 bits: Image.pixels devolve os valores sRGB guardados
    classe = grupo[((rgb[..., None, :] - paleta[None, None]) ** 2).sum(-1).argmin(-1)]
    cheio = px[..., 3] > 0.5
    for k in range(3):
        pbm = _TMP / f"logo-{k}.pbm"
        with open(pbm, "wb") as f:
            f.write(f"P4\n{w} {h}\n".encode())
            f.write(np.packbits(cheio & (classe >= k), axis=1).tobytes())
        _logo_pbms.append(pbm)
    return _logo_pbms


def logo_relevo(largura: float, z0: float, degrau: float = 0.0006):
    """Símbolo da Alto Relevo em relevo sobre o plano z0: 3 malhas (degraus de cor)."""
    from lib import chanfro, mascaras_em_relevo, suavizar_por_angulo
    camadas = [(f"logo-{LOGO_FILAMENTOS[k]}", 0, z0 + k * degrau - 0.00005, degrau + 0.00005) for k in range(3)]
    relevo = mascaras_em_relevo(_logo_mascaras(), camadas, largura)
    for me, fil in zip(relevo, LOGO_FILAMENTOS):
        if largura > 0.05:
            chanfro(me, 0.00018, 2)
            aplicar_mods(me)
        suavizar_por_angulo(me, 30)
        aplicar(me, filamento(fil, "pla"))
    return relevo


def rio_amazonico(u, v):
    """Imagem da litofania (1 = claro/fino, 0 = escuro/grosso): fim de tarde num rio do Pará.

    Sol grande baixo, canoa com remador, açaizeiros em silhueta, mata na outra margem,
    reflexo do sol na água e três pássaros. A cena principal fica em u ≈ 0,58–0,88
    (o lado virado para a câmera); o resto da volta é céu, mata e água.
    """
    def suave(a, b, x):
        t = max(0.0, min(1.0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)

    W = 2 * math.pi * 0.045 / 0.13  # circunferência / altura: mesma escala em u e v
    U = (u % 1.0) * W
    from mathutils import noise
    # céu: mais claro perto do sol
    sx, sy = 0.70 * W, 0.58
    d_sol = math.hypot(U - sx, (v - sy) * 1.0)
    ceu = 0.38 + 0.12 * v + 0.45 * max(0.0, 1 - d_sol / 0.55) ** 1.6
    if d_sol < 0.11:
        ceu = 1.0
    # nuvens suaves
    nuv = noise.fractal(Vector((U * 2.0, v * 4.0, 1.3)), 0.6, 2.0, 3)
    ceu -= 0.08 * suave(0.1, 0.5, nuv) * suave(0.55, 0.8, v)
    val = min(1.0, ceu)
    # mata na outra margem
    mata = 0.33 + 0.03 * noise.fractal(Vector((U * 6.0, 0.5, 0)), 0.7, 2.0, 4)
    if v < mata:
        val = 0.14
    # rio (abaixo de 0,3) com reflexo do sol em faixas
    if v < 0.3:
        agua = 0.3 + 0.1 * v / 0.3
        brilho = max(0.0, 1 - abs(U - sx) / (0.1 + (0.3 - v) * 0.5))
        ondas = 0.5 + 0.5 * math.sin(v * 260 + noise.noise(Vector((U * 9, v * 40, 2))) * 3)
        val = agua + 0.65 * brilho * ondas
        if v < 0.05:
            val = 0.1  # margem de cá
    # canoa com remador
    cx, cy = 0.675 * W, 0.15
    dx = U - cx
    if cy - 0.035 < v < cy + 0.008 and abs(dx) < 0.17 * (1 - max(0, (cy - v) / 0.035) * 0.4):
        val = 0.06
    if abs(dx + 0.03) < 0.018 and cy + 0.005 < v < cy + 0.075:  # tronco do remador
        val = 0.06
    if math.hypot(dx + 0.03, v - (cy + 0.09)) < 0.017:  # cabeça
        val = 0.06
    if abs((U - cx - 0.05) - (v - cy) * 0.5) < 0.006 and cy - 0.05 < v < cy + 0.09:  # remo
        val = 0.06
    # açaizeiros: troncos finos curvados e folhas em leque
    for px, alt, curv in ((0.78 * W, 0.86, 0.12), (0.8 * W, 0.72, -0.08), (0.83 * W, 0.8, 0.1), (0.52 * W, 0.78, -0.1), (0.55 * W, 0.66, 0.08)):
        tronco_x = px + curv * 0.4 * ((v - 0.05) / alt) ** 2
        if 0.05 < v < alt and abs(U - tronco_x) < 0.007 + 0.003 * (1 - v / alt):
            val = 0.05
        topo_x = px + curv * 0.4
        for k in range(9):
            a = math.pi * (0.1 + 0.8 * k / 8)
            fx, fy = math.cos(a), math.sin(a) * 0.55 - 0.35
            # folha: segmento curvo do topo para fora
            for s in (0.2, 0.4, 0.6, 0.8, 1.0):
                qx = topo_x + fx * 0.13 * s
                qy = alt + (fy * 0.13 * s - 0.06 * s * s)
                if math.hypot(U - qx, v - qy) < 0.008 * (1.1 - s * 0.6):
                    val = 0.05
    # pássaros: "v" largos
    for bx, by, tam in ((0.64, 0.84, 0.04), (0.67, 0.9, 0.032), (0.705, 0.82, 0.028)):
        dx, dy = U - bx * W, v - by
        if abs(dx) < tam and abs(dy - (abs(dx) * 0.55 - 0.02 * math.sin(abs(dx) / tam * math.pi)) * 0.6) < 0.0045:
            val = 0.1
    return max(0.0, min(1.0, val))


def material_litofania_real(cor_luz=(1.0, 0.62, 0.32), intensidade=0.8):
    """Litofania física: PLA branco translúcido. A luz de dentro atravessa mais onde a
    parede é fina, e a imagem aparece sozinha (sem truque de emissão)."""
    m = bpy.data.materials.new("litofania")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.8, 0.77, 0.72, 1)
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Subsurface Weight"].default_value = 1.0
    b.subsurface_method = "RANDOM_WALK"
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.85, 0.7)
    b.inputs["Subsurface Scale"].default_value = 0.0005
    b.inputs["Specular IOR Level"].default_value = 0.4
    # contraste da imagem acesa: onde a parede é fina (brilho ~1) a luz atravessa forte
    nt = m.node_tree
    attr = nt.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "brilho"
    pot = nt.nodes.new("ShaderNodeMath")
    pot.operation = "POWER"
    pot.inputs[1].default_value = 2.2
    nt.links.new(attr.outputs["Color"], pot.inputs[0])
    forca = nt.nodes.new("ShaderNodeMath")
    forca.operation = "MULTIPLY"
    forca.name = "forca_luz"  # zerado enquanto a peça está sendo impressa (girar.py)
    forca.inputs[1].default_value = intensidade
    nt.links.new(pot.outputs[0], forca.inputs[0])
    nt.links.new(forca.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*cor_luz, 1)
    return m
