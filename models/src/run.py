"""Executa uma peça no Blender.

blender -b -P models/src/run.py -- <slug> [--foto] [--previa] [--checar] [--glb] [--blend]
  --foto    render final 1600x2000 em web/catalogo-originais/<slug>.png
  --previa  render rápido 480x600 em models/previas/<slug>.png
  --checar  só confere a peça (nada flutuando, cabe na A1) e sai
  --glb     exporta models/glb-bruto/<slug>.glb (otimizar depois)
Opções: --vista=khronos, --amostras=N, --tam=LxA e --saida=caminho (prévia)
"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "pecas"))
import lib  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
slug = args[0]
opts = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
if opts.get("vista") == "khronos":
    lib.VISTA = "Khronos PBR Neutral"
mod = importlib.import_module(slug.replace("-", "_"))

lib.WEB = "--glb" in args and "--foto" not in args and "--previa" not in args
lib.nova_cena()
pecas = mod.construir()
lib.apoiar_no_chao(pecas)

import cena  # noqa: E402

cena.verificar_peca(pecas, encaixes=getattr(mod, "ENCAIXES", ()))
if "--checar" in args:
    sys.exit(0)

if "--glb" in args:
    lib.exportar_glb(getattr(mod, "pecas_web", lambda p: p)(pecas), lib.RAIZ / f"models/glb-bruto/{slug}.glb")

if "--foto" in args or "--previa" in args:
    cena.cena_mesa(pecas, **getattr(mod, "CAMERA", {}), **getattr(mod, "CENA", {}))
    if hasattr(mod, "depois_da_cena"):
        mod.depois_da_cena(pecas)
    amostras = int(opts["amostras"]) if "amostras" in opts else None
    if "--foto" in args:
        lib.renderizar(lib.RAIZ / f"web/catalogo-originais/{slug}.png", **({"amostras": amostras} if amostras else {}))
    else:
        lx, ly = (int(v) for v in opts.get("tam", "480x600").split("x"))
        destino = opts.get("saida", f"models/previas/{slug}.png")
        lib.renderizar(lib.RAIZ / destino, largura=lx, altura=ly, amostras=amostras or 48)

if "--blend" in args:
    import bpy
    bpy.ops.wm.save_as_mainfile(filepath=str(lib.RAIZ / f"models/blend/{slug}.blend"))
