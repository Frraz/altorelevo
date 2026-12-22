"""Porta-retrato de litofania aceso: pôr do sol na praia, com LED por trás, na base."""
import math

import bpy
from formas import litofania_painel, material_litofania_real, praia
from lib import *

CAMERA = dict(azimute=-14, elevacao=10, folga=1.18, focal=85)
CENA = dict(mesa="carvalho", luz="noite", props=("barro", "livros"), parede="#d6c7b2")


def construir():
    base = caixa_arredondada("base", 0.15, 0.04, 0.02, 0.012, 10)
    chanfro(base, 0.0012, 3)
    aplicar_mods(base)
    suavizar_por_angulo(base)
    aplicar(base, filamento("preto"))
    # o painel entra 3 mm no rasgo da base
    painel = litofania_painel("painel", praia, largura=0.13, altura=0.095)
    painel.location = (0, 0.0, 0.017)
    aplicar(painel, material_litofania_real(intensidade=0.7))
    # fita de LED atrás do painel, virada para ele
    luz = bpy.data.lights.new("led", "AREA")
    luz.shape = "RECTANGLE"
    luz.size, luz.size_y = 0.12, 0.08
    luz.energy = 0.25
    luz.color = (1.0, 0.74, 0.46)
    lo = ligar(bpy.data.objects.new("led", luz))
    lo.location = (0, 0.03, 0.065)
    lo.rotation_euler.x = -math.pi / 2
    lo["da_peca"] = True
    return [base, painel]
