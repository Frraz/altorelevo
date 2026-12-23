"""Giro fotográfico da vitrine: a peça sendo impressa e depois girando 360°.

    blender -b -P models/src/girar.py -- <slug> [--giro=144] [--impressao=12] [--tam=800x1000]
                                                [--amostras=24] [--teste] [--so=i|g] [--inclinar=31]

Usa a mesma luz das fotos (cena.cena_mesa), mas o tampo vira "shadow catcher" e o fundo
sai transparente: a sombra de verdade cai sobre o vinho do site. Os quadros saem em
models/giro-src/<slug>/i-NN.png (impressão) e g-NN.png (giro); web/scripts/giro.sh
converte para WebP e escreve o manifest.

--inclinar=N troca o giro por N quadros inclinando de -20° a +20° (placa do logo).

Durante a impressão só aparecem as partes impressas (o celular, a argola, a luz... entram
depois). Cada quadro corta a peça na altura do bico e tampa o corte, como a camada de
cima de uma impressão em andamento. O giro é horário visto de cima: arrastar para a
direita no site traz a frente da peça para a direita.
"""
import importlib
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "pecas"))
import lib  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
slug = args[0]
opts = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
N_GIRO = int(opts.get("giro", 144))
N_IMP = int(opts.get("impressao", 12))
N_INCL = int(opts.get("inclinar", 0))
LARG, ALT = (int(x) for x in opts.get("tam", "800x1000").split("x"))
AMOSTRAS = int(opts.get("amostras", 24))
# --teste: poucos quadros espalhados (confere sombra, enquadramento e tempo antes do lote)
TESTE = "--teste" in args
# --quadros=0,72: só esses quadros do giro (sem impressão)
QUADROS = [int(x) for x in opts["quadros"].split(",")] if "quadros" in opts else None
SO = opts.get("so", "ig")
SAIDA = lib.RAIZ / "models/giro-src" / slug

mod = importlib.import_module(slug.replace("-", "_"))
lib.nova_cena()
pecas = mod.construir()
lib.apoiar_no_chao(pecas)

import cena  # noqa: E402

cena.verificar_peca(pecas, encaixes=getattr(mod, "ENCAIXES", ()))

# ----------------------------------------------------------------- palco ----
conf_cam = dict(getattr(mod, "CAMERA", {}))
conf_cena = dict(getattr(mod, "CENA", {}))
giro_conf = dict(getattr(mod, "GIRO", {}))
for k in ("azimute", "elevacao", "focal", "folga"):
    if k in giro_conf:
        conf_cam[k] = giro_conf.pop(k)
conf_cena.update(giro_conf)
conf_cena["props"] = ()

antes = set(bpy.data.objects)
cam = cena.cena_mesa(pecas, **conf_cam, **conf_cena)
for o in set(bpy.data.objects) - antes:
    if o.name.startswith("mesa"):
        # o "shadow catcher" é liso: com a madeira (normal map) os veios viravam riscos na
        # sombra, e o tampo de 3 m garante que a sombra acabe antes da borda do quadro
        o.is_shadow_catcher = True
        o.scale = (2, 2, 1)
        liso = bpy.data.materials.new("mesa-lisa")
        liso.use_nodes = True
        b = liso.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = lib.srgb("#b9a89a")
        b.inputs["Roughness"].default_value = 0.8
        o.data.materials.clear()
        o.data.materials.append(liso)
    elif o.name.startswith("parede"):
        # sem parede: a oclusão dela virava uma faixa escura no catcher
        bpy.data.objects.remove(o, do_unlink=True)
# janela mais alta e maior: sombra curta e macia, que cabe inteira no quadro
jan = bpy.data.objects.get("janela")
if jan:
    lo_, hi_ = lib.bbox(pecas)
    base = Vector(((lo_.x + hi_.x) / 2, (lo_.y + hi_.y) / 2, 0))
    v = jan.location - base
    plano = Vector((v.x, v.y, 0))
    d = v.length
    elev = math.radians(giro_conf.get("elev_luz", 62))
    jan.location = base + plano.normalized() * d * math.cos(elev) * 0.85 + Vector((0, 0, d * math.sin(elev)))
    jan.data.size *= 1.4
    jan.data.size_y *= 1.4
    jan.rotation_euler = (base - jan.location).to_track_quat("-Z", "Y").to_euler()
# só a janela desenha sombra no catcher: o recorte (baixo, atrás) e o rebatedor faziam
# sombras compridas que saíam do quadro
for nome in ("recorte", "rebatedor"):
    if bpy.data.objects.get(nome):
        bpy.data.objects[nome].data.use_shadow = False
# luz da própria peça (lâmpada) não ilumina o tampo: senão, para o catcher, a cúpula e a
# base "tapam" essa luz e viram um leque de sombra
_receptores = bpy.data.collections.new("recebe-luz-da-peca")
for o in pecas:
    _receptores.objects.link(o)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.get("da_peca"):
        o.light_linking.receiver_collection = _receptores
cam.data.dof.use_dof = False
lib.configurar_render(LARG, ALT, AMOSTRAS, transparente=True)
# 156 quadros por peça na CPU: o mesmo visual com menos custo por quadro. Subsurface
# Burley em vez de random walk (a borda translúcida do PLA tem 1–2 mm, não muda nada),
# menos rebatimentos (o fundo é transparente) e o adaptativo um pouco mais folgado.
_c = bpy.context.scene.cycles
_c.adaptive_threshold = float(opts.get("limiar", 0.03))
_c.max_bounces, _c.diffuse_bounces, _c.glossy_bounces = 8, 3, 3
_c.transmission_bounces = 8
for _m in bpy.data.materials:
    if _m.node_tree:
        for _n in _m.node_tree.nodes:
            if _n.type == "BSDF_PRINCIPLED":
                _n.subsurface_method = "BURLEY"


def enquadrar(cam, objs, folga):
    """Câmera fixa que cabe a peça em qualquer ângulo do giro (cilindro varrido)."""
    deps = bpy.context.evaluated_depsgraph_get()
    # acessórios marcados (ex.: fio da luminária) podem sair do quadro: não entram na conta
    objs = [o for o in objs if not o.get("fora_do_quadro")]
    pts = []
    for o in objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        pts += [o.matrix_world @ v.co for v in list(me.vertices)[:: max(1, len(me.vertices) // 4000)]]
        ev.to_mesh_clear()
    lo, hi = lib.bbox(objs)
    eixo = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    if N_INCL:
        amostras = [p for a in (-20, 0, 20) for p in ((Matrix.Translation(eixo) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Translation(-eixo)) @ q for q in pts)]
    else:
        r = max((Vector((p.x, p.y, 0)) - eixo).length for p in pts)
        zmax = max(p.z for p in pts)
        amostras = [eixo + Vector((r * math.cos(a), r * math.sin(a), z)) for a in [i * math.tau / 48 for i in range(48)] for z in (0, zmax)]
    rot = cam.matrix_world.to_3x3()
    frente, dir_, cima = -rot.col[2], rot.col[0], rot.col[1]
    # sensor_fit AUTO: os 36 mm valem para o lado maior (a altura, no quadro 4:5)
    tan_v = 18 / cam.data.lens
    tan_h = tan_v * LARG / ALT
    alvo = sum(amostras, Vector()) / len(amostras)
    dist = (cam.location - alvo).length
    for _ in range(30):
        loc = alvo - frente * dist
        xs, ys = [], []
        for p in amostras:
            v = p - loc
            z = v.dot(frente)
            xs.append(v.dot(dir_) / z)
            ys.append(v.dot(cima) / z)
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        alvo += (dir_ * cx + cima * cy) * dist
        esc = max((max(xs) - min(xs)) / (2 * tan_h), (max(ys) - min(ys)) / (2 * tan_v)) * folga
        dist *= esc
    cam.location = alvo - frente * dist
    return eixo


eixo = enquadrar(cam, pecas, giro_conf.get("folga_giro", 1.06))
pivo = lib.ligar(bpy.data.objects.new("pivo", None))
pivo.location = eixo
bpy.context.view_layer.update()
for o in pecas:
    mw = o.matrix_world.copy()
    o.parent = pivo
    o.matrix_world = mw
# luzes que fazem parte da peça (lâmpada da luminária) giram junto
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.parent is None and o.get("da_peca"):
        mw = o.matrix_world.copy()
        o.parent = pivo
        o.matrix_world = mw

SAIDA.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
# mantém cena, texturas e BVH carregados entre um quadro e outro (só o giro muda): corta o
# tempo de preparo de cada quadro sem mudar a imagem
s.render.use_persistent_data = True


def render(nome):
    s.render.filepath = str(SAIDA / f"{nome}.png")
    bpy.ops.render.render(write_still=True)
    print("QUADRO", nome, flush=True)


# ------------------------------------------------------------- impressão ----
def cortar(ob, h):
    """Cópia da peça só até a altura h (mundo), com a camada de cima tampada."""
    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    ev.to_mesh_clear()
    bm.transform(ob.matrix_world)
    if not bm.verts or min(v.co.z for v in bm.verts) >= h:
        bm.free()
        return None
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-7, plane_co=(0, 0, h), plane_no=(0, 0, 1), clear_outer=True)
    borda = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    antes_f = set(bm.faces)
    if borda:
        bmesh.ops.holes_fill(bm, edges=borda)
    tampa = [f for f in bm.faces if f not in antes_f]
    for f in tampa:
        f.smooth = False
    # quinas vivas onde o ângulo passa de 30° (o "smooth by angle" não sobrevive ao bmesh)
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle(0) > math.radians(30):
            e.smooth = False
    novo = bpy.data.meshes.new(ob.name + "-corte")
    bm.to_mesh(novo)
    bm.free()
    for m in ob.data.materials:
        novo.materials.append(m)
    copia = lib.ligar(bpy.data.objects.new(ob.name + "-corte", novo))
    return copia


def impressao():
    impressas = [o for o in pecas if cena._impresso(o)]
    outras = [o for o in pecas if not cena._impresso(o)]
    zmax = lib.bbox(impressas)[1].z
    luzes = [o for o in bpy.data.objects if o.type == "LIGHT" and o.get("da_peca")]
    if hasattr(mod, "modo_impressao"):
        mod.modo_impressao(pecas, True)
    for o in outras + luzes:
        o.hide_render = True
    for o in impressas:
        o.hide_render = True
    for k in ((2, 8) if TESTE else range(N_IMP)):
        # começa já com algumas camadas e para pouco antes do fim (o quadro g-00 completa)
        h = zmax * (0.06 + 0.9 * k / max(1, N_IMP - 1))
        h = round(h / lib.CAMADA) * lib.CAMADA + 1e-6
        cortes = [c for c in (cortar(o, h) for o in impressas) if c]
        render(f"i-{k:02d}")
        for c in cortes:
            me = c.data
            bpy.data.objects.remove(c, do_unlink=True)
            bpy.data.meshes.remove(me)
    for o in pecas + luzes:
        o.hide_render = False
    if hasattr(mod, "modo_impressao"):
        mod.modo_impressao(pecas, False)


# ----------------------------------------------------------------- giro ----
def giro():
    if N_INCL:
        for k in range(N_INCL):
            a = -20 + 40 * k / (N_INCL - 1)
            pivo.rotation_euler.z = math.radians(a)
            render(f"g-{k:02d}")
    else:
        for k in (QUADROS or ((0, N_GIRO // 4, N_GIRO // 2, 3 * N_GIRO // 4) if TESTE else range(N_GIRO))):
            pivo.rotation_euler.z = -math.tau * k / N_GIRO
            render(f"g-{k:02d}")
    pivo.rotation_euler.z = 0


if "i" in SO and N_IMP and not N_INCL and not QUADROS:
    impressao()
if "g" in SO:
    giro()
print("GIRO ok", slug)
