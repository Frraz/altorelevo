"""A mesma corujinha da miniatura-crua, pintada à mão com acrílica e verniz nos olhos.

A cor de cada região vem de um atributo por vértice ("pintura"); no material entram as
marcas de quem pinta miniatura: lavado escuro nas reentrâncias (AO), pincel seco claro nas
quinas (pointiness) e tinta fosca, que esconde parte das linhas de camada.
"""
import math

import bpy
from lib import *
from lib import _camadas_e_chanfro
from mathutils import Quaternion, Vector
from miniatura_crua import CAMERA, CENA, ELEMENTOS, corpo_da_coruja, olhos  # noqa: F401

CORES = {
    "corpo": "#7b5434", "cabeca": "#7b5434", "tufo": "#4a2f1c", "asa": "#5b3b22",
    "barriga": "#eadbbd", "rosto": "#e3c79a", "bico": "#e1a23a", "pe": "#d59a3c", "tronco": "#6e4b2c",
}


def _lin(hexc):
    return Vector(srgb(hexc)[:3])


def _regiao(v):
    """Elemento mais próximo em distância normalizada (1 = na superfície do elemento)."""
    melhor, d_min, d_reg = None, 1e9, 0
    for reg, pos, raio, tipo, esc, rot in ELEMENTOS:
        d = v - Vector(pos)
        if rot is not None:
            d = Quaternion(rot).inverted() @ d
        if tipo == "CAPSULE":
            meio = esc[0] * raio
            d.x = max(0.0, abs(d.x) - meio)
            n = d.length / raio
        else:
            n = Vector((d.x / (raio * esc[0]), d.y / (raio * esc[1]), d.z / (raio * esc[2]))).length
        if n < d_min:
            melhor, d_min = reg, n
    return melhor, d_min


def _cor(v):
    reg, n = _regiao(v)
    if reg == "corpo" and v.y < -0.006 and 0.02 < v.z < 0.06 and abs(v.x) < 0.0145:
        reg = "barriga"
    c = _lin(CORES[reg])
    if reg == "barriga":  # penas em "v", fileiras de 4 mm
        t = ((v.z + abs(v.x) * 0.55) / 0.0042) % 1.0
        if t < 0.2:
            c = _lin("#8a6140")
    elif reg == "asa":  # pintinhas claras nas penas
        if math.sin(v.z * 1100) * math.sin(v.y * 900 + v.x * 400) > 0.72:
            c = _lin("#a07a52")
    elif reg == "rosto" and n > 0.82:  # contorno escuro do disco facial
        c = _lin("#5a3a22")
    elif reg == "tronco":  # casca: listras escuras ao longo do galho
        ang = math.atan2(v.z - 0.009, v.y - 0.002)
        if (ang * 7 / math.pi + 0.35 * math.sin(v.x * 260)) % 1.0 < 0.22:
            c = _lin("#4b321f")
    return c


def pintar(ob):
    me = ob.data
    at = me.color_attributes.new("pintura", "FLOAT_COLOR", "POINT")
    mw = ob.matrix_world
    cores = [_cor(mw @ v.co) for v in me.vertices]
    # uma passada de média com os vizinhos: borda de pincel, não de régua
    viz = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        viz[a].append(b)
        viz[b].append(a)
    suaves = []
    for i, c in enumerate(cores):
        s = Vector(c)
        for j in viz[i]:
            s += cores[j] * 0.5
        suaves.append(s / (1 + 0.5 * len(viz[i])))
    for i, c in enumerate(suaves):
        at.data[i].color = (c.x, c.y, c.z, 1.0)


def material_tinta():
    m = bpy.data.materials.new("tinta-acrilica")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.66
    b.inputs["Specular IOR Level"].default_value = 0.32
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "pintura"
    # lavado: escurece onde a luz ambiente não chega
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.004
    nt.links.new(attr.outputs["Color"], ao.inputs["Color"])
    faixa = nt.nodes.new("ShaderNodeMapRange")
    faixa.inputs["From Min"].default_value = 0.35
    faixa.inputs["To Min"].default_value = 0.5
    nt.links.new(ao.outputs["AO"], faixa.inputs["Value"])
    lav = nt.nodes.new("ShaderNodeMix")
    lav.data_type = "RGBA"
    lav.blend_type = "MULTIPLY"
    lav.inputs["Factor"].default_value = 1.0
    nt.links.new(attr.outputs["Color"], lav.inputs["A"])
    nt.links.new(faixa.outputs["Result"], lav.inputs["B"])
    # pincel seco: clareia as quinas
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    quina = nt.nodes.new("ShaderNodeMapRange")
    quina.inputs["From Min"].default_value = 0.53
    quina.inputs["From Max"].default_value = 0.62
    quina.inputs["To Max"].default_value = 0.55
    nt.links.new(geo.outputs["Pointiness"], quina.inputs["Value"])
    seco = nt.nodes.new("ShaderNodeMix")
    seco.data_type = "RGBA"
    seco.blend_type = "SCREEN"
    nt.links.new(quina.outputs["Result"], seco.inputs["Factor"])
    nt.links.new(lav.outputs["Result"], seco.inputs["A"])
    seco.inputs["B"].default_value = (0.55, 0.47, 0.38, 1)
    nt.links.new(seco.outputs["Result"], b.inputs["Base Color"])
    _camadas_e_chanfro(nt, b, forca=0.35)  # primer e tinta enchem parte das linhas
    m.diffuse_color = (0.48, 0.33, 0.2, 1)
    return m


def verniz(hexc):
    m = bpy.data.materials.new(f"verniz-{hexc}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexc)
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.04
    m.diffuse_color = srgb(hexc)
    return m


def construir():
    ob = corpo_da_coruja()
    suavizar_por_angulo(ob, 50)
    pintar(ob)
    aplicar(ob, material_tinta())
    discos, pupilas = olhos()
    for d in discos:
        aplicar(d, verniz("#e9a623"))
    for p in pupilas:
        aplicar(p, verniz("#0d0b0a"))
    return [ob] + discos + pupilas
