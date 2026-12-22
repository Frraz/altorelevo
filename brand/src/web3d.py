"""
Gera web/public/brand/simbolo-3d.svg: o símbolo aprovado com uma cor chapada por
camada (o three.js lê cada camada e extruda com alturas diferentes) e o bico sem
clipPath (o SVGLoader não suporta recorte).

    .venv/bin/python src/web3d.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "src" / "simbolo-vetorizado.svg"
OUT = ROOT.parent / "web" / "public" / "brand" / "simbolo-3d.svg"

# a cor identifica a camada no three.js
FILLS = {"deep": "#bd8235", "gold": "#e6ac50", "shade": "#e3c3a2", "cream": "#faead4"}
NOZ = ["#e9bc72", "#d9a048", None, "#e2a64b", None, "#f6d470"]  # esq, dir, aresta(x), cone, cone esq(x), filamento
CONE_LEFT = "M819.5,356 Q836,365 853,368.5 L853,411 L849.5,411 C831,411 826,374 819.5,356 Z"

src = MASTER.read_text()
w, h = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', src).groups()
parts = []
for name, tr, inner in re.findall(r'<g id="(deep|gold|shade|cream)" transform="([^"]+)" fill="[^"]+">(.*?)</g>', src, re.S):
    parts.append(f'<g id="{name}" transform="{tr}" fill="{FILLS[name]}">{inner}</g>')
bico = re.search(r'<g id="bico" transform="([^"]+)">(.*?)</g>', src, re.S)
ds = re.findall(r'<path [^>]*?d="([^"]+)"', bico.group(2))
noz = [f'<path fill="{c}" d="{d}"/>' for c, d in zip(NOZ, ds) if c]
noz.append(f'<path fill="#f5cf86" d="{CONE_LEFT}"/>')
parts.append(f'<g id="bico" transform="{bico.group(1)}">' + "".join(noz) + "</g>")
OUT.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">' + "".join(parts) + "</svg>")
print(OUT, OUT.stat().st_size // 1024, "KB")
