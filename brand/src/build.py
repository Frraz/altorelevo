"""
Alto Relevo — build completo da marca a partir do símbolo vetorizado
(src/simbolo-vetorizado.svg, gerado por src/vetorizar.py).

Gera: assinaturas (símbolo, círculo, vertical, horizontal, nome) em todas as
versões de cor; PDF, EPS e PNG; favicons; ícones de app; imagens Open Graph;
folha de apresentação. Texto em Montserrat convertido em curvas (Inkscape).

    .venv/bin/python src/build.py [--quick]
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "src" / "simbolo-vetorizado.svg"
SVG, EXP, FAV = ROOT / "svg", ROOT / "export", ROOT / "favicon"
TMP = Path(tempfile.mkdtemp(prefix="ar-brand-"))

WINE, WINE_DEEP, WINE_MID = "#350C17", "#24070F", "#4A1424"
GOLD, GOLD_DEEP, CREAM = "#E2AF54", "#A9762B", "#F5EEDC"



def fmt(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def inkscape(*args: str) -> str:
    r = subprocess.run(["inkscape", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout


# ----------------------------------------------------------------------------
# Símbolo e variações de cor
# ----------------------------------------------------------------------------
_master = MASTER.read_text()
GROUPS = re.findall(r'<g id="(deep|gold|shade|cream)" transform="([^"]+)" fill="[^"]+">(.*?)</g>', _master, re.S)
_bico = re.search(r'<g id="bico" transform="([^"]+)">(.*?)</g>', _master, re.S)
BICO_TR = _bico.group(1)
BICO_CLIP = re.search(r'<clipPath id="cpConeL">(.*?)</clipPath>', _bico.group(2)).group(1)
BICO_D = re.findall(r'<path [^>]*?d="([^"]+)"', _bico.group(2))
MW, MH = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', _master).groups())

# paleta: classe -> cor (ou gradiente)
# bico: [face esq, face dir, aresta, cone, cone esq, filamento]
PALETTES = {
    "cor": {
        "deep": "url(#{p}Deep)", "gold": "url(#{p}Gold)", "shade": "#E3C3A2", "cream": "url(#{p}Cream)",
        "bico": ["url(#{p}NozL)", "url(#{p}NozR)", "#FBE7BC", "#E2A64B", "#F5CF86", "url(#{p}Fil)"],
    },
    "clara": {
        "deep": "#CDB996", "gold": "#E9DBC2", "shade": "#DED0B6", "cream": "#F7F1E4",
        "bico": ["#F5EEDC", "#E2D2B5", "#FFFFFF", "#D9C6A6", "#F1E6D0", "#F5EEDC"],
    },
    "escura": {
        "deep": "#B57C35", "gold": "url(#{p}Gold)", "shade": "#3F0C19", "cream": "#5C1325",
        "bico": ["url(#{p}NozL)", "url(#{p}NozR)", "#FBE7BC", "#C68E3A", "#E8BC6C", "#A9762B"],
    },
}


def gradients(p: str) -> str:
    W, H = MW, MH
    return (
        f'<linearGradient id="{p}Gold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W:.0f}" y2="{H:.0f}">'
        '<stop offset="0" stop-color="#EFBB5E"/><stop offset=".5" stop-color="#E7AD50"/><stop offset="1" stop-color="#E0A548"/></linearGradient>'
        f'<linearGradient id="{p}Cream" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W:.0f}" y2="{H:.0f}">'
        '<stop offset="0" stop-color="#FEF4E5"/><stop offset="1" stop-color="#FAEAD4"/></linearGradient>'
        f'<linearGradient id="{p}Deep" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W:.0f}" y2="{H:.0f}">'
        '<stop offset="0" stop-color="#CA8C3D"/><stop offset="1" stop-color="#BD8235"/></linearGradient>'
        f'<linearGradient id="{p}NozL" gradientUnits="userSpaceOnUse" x1="800" y1="270" x2="822" y2="318">'
        '<stop offset="0" stop-color="#DDAA62"/><stop offset=".45" stop-color="#EFC583"/><stop offset="1" stop-color="#FADDA6"/></linearGradient>'
        f'<linearGradient id="{p}NozR" gradientUnits="userSpaceOnUse" x1="895" y1="215" x2="905" y2="262">'
        '<stop offset="0" stop-color="#CC9140"/><stop offset="1" stop-color="#E6AC4E"/></linearGradient>'
        f'<linearGradient id="{p}Fil" gradientUnits="userSpaceOnUse" x1="0" y1="422" x2="0" y2="472">'
        '<stop offset="0" stop-color="#F9D366"/><stop offset=".7" stop-color="#F8D98A"/><stop offset="1" stop-color="#FBEFD9"/></linearGradient>')


def symbol(variant: str = "cor", mono: str | None = None, prefix: str = "ar") -> tuple[str, str]:
    """(defs, corpo) do símbolo nas unidades do mestre."""
    pal = PALETTES[variant]
    body = []
    for name, tr, inner in GROUPS:
        fill = mono or pal[name].format(p=prefix)
        body.append(f'<g transform="{tr}" fill="{fill}">{inner}</g>')
    noz = [f'<clipPath id="{prefix}ConeL">{BICO_CLIP}</clipPath>']
    for i, d in enumerate(BICO_D):
        if i == 2 and mono:
            continue
        fill = mono or pal["bico"][i].format(p=prefix)
        extra = ' opacity=".7"' if i == 2 else ""
        if i == 4:
            extra = f' clip-path="url(#{prefix}ConeL)"'
        noz.append(f'<path fill="{fill}"{extra} d="{d}"/>')
    body.append(f'<g transform="{BICO_TR}">' + "".join(noz) + "</g>")
    defs = "" if mono else gradients(prefix)
    return defs, "".join(body)


def _query_bbox() -> tuple[float, float, float, float]:
    out = subprocess.run(["inkscape", str(MASTER), "--query-id=simbolo", "--query-all"],
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("simbolo,"):
            return tuple(float(v) for v in line.split(",")[1:5])
    raise RuntimeError("bbox do símbolo não encontrada")


BB = _query_bbox()


def place(target_h: float, x: float, y: float) -> tuple[str, float]:
    """transform que põe o símbolo com altura target_h em (x, y); retorna (transform, largura)."""
    bx, by, bw, bh = BB
    k = target_h / bh
    return f"translate({fmt(x)},{fmt(y)}) scale({fmt(k)}) translate({fmt(-bx)},{fmt(-by)})", bw * k


def wrap(w: float, h: float, inner: str, defs: str = "", title: str = "Alto Relevo") -> str:
    d = f"<defs>{defs}</defs>" if defs else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}" width="{fmt(w)}" '
            f'height="{fmt(h)}"><title>{title}</title>{d}{inner}</svg>')


# ----------------------------------------------------------------------------
# Texto -> curvas
# ----------------------------------------------------------------------------
_text_cache: dict = {}


def text_paths(text: str, weight: int, size: float, spacing: float, fill: str):
    key = (text, weight, size, round(spacing, 4), fill)
    if key in _text_cache:
        return _text_cache[key]
    src, out = TMP / "t.svg", TMP / "t_out.svg"
    esc = text.replace("&", "&amp;")
    src.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="6000" height="400" viewBox="0 0 6000 400">'
        f'<text id="t" x="10" y="300" font-family="Montserrat" font-weight="{weight}" font-size="{size}" '
        f'letter-spacing="{spacing}" fill="{fill}">{esc}</text></svg>')
    inkscape(str(src), "--export-text-to-path", "--export-plain-svg", f"--export-filename={out}")
    svg = out.read_text()
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', svg)
    line = inkscape(str(out), "--query-all").splitlines()[1]
    bbox = tuple(float(v) for v in line.split(",")[1:5])
    res = (f'<g fill="{fill}">' + "".join(f'<path d="{d}"/>' for d in paths) + "</g>", bbox)
    _text_cache[key] = res
    return res


def text_at_width(text: str, weight: int, target_w: float, spacing_em: float, fill: str):
    """Texto com espaçamento spacing_em, escalado para a largura alvo. -> (g, bbox, escala)."""
    g, bb = text_paths(text, weight, 100, 100 * spacing_em, fill)
    return g, bb, target_w / bb[2]


def put(g: str, bb, k: float, x: float, y: float) -> str:
    return (f'<g transform="translate({fmt(x)},{fmt(y)}) scale({fmt(k)}) '
            f'translate({fmt(-bb[0])},{fmt(-bb[1])})">{g}</g>')


# ----------------------------------------------------------------------------
# Assinaturas
# ----------------------------------------------------------------------------
# versão: (variante do símbolo, mono, cor do nome, cor da tagline, fundo de prévia)
VERSIONS = {
    "cor-sobre-vinho": ("cor", None, GOLD, CREAM, WINE),
    "clara-sobre-vinho": ("clara", None, CREAM, "#E6D6BC", WINE),
    "escura-sobre-creme": ("escura", None, "#5C1325", "#5C1325", CREAM),
    "mono-dourado": ("cor", GOLD, GOLD, GOLD, WINE),
    "mono-vinho": ("cor", WINE, WINE, WINE, CREAM),
    "mono-preto": ("cor", "#000000", "#000000", "#000000", "#FFFFFF"),
    "mono-branco": ("cor", "#FFFFFF", "#FFFFFF", "#FFFFFF", "#000000"),
}
S_H = 1000.0  # altura de referência do símbolo


def lockups(vname: str) -> dict[str, str]:
    variant, mono, c_name, c_tag, bg = VERSIONS[vname]
    pre = "ar" + re.sub(r"[^a-z]", "", vname)[:10]
    defs, sym = symbol(variant, mono, pre)
    _, sym_w = place(S_H, 0, 0)
    out: dict[str, str] = {}
    pad = S_H * 0.08

    # símbolo
    tr, _ = place(S_H, pad, pad)
    out["simbolo"] = wrap(sym_w + 2 * pad, S_H + 2 * pad, f'<g transform="{tr}">{sym}</g>', defs)

    # vertical (proporções da prancha de referência)
    name_w = sym_w * 1.65
    ng, nbb, nk = text_at_width("ALTO RELEVO", 800, name_w, 0.0, c_name)
    tg, tbb, tk = text_at_width("MODELAGEM & IMPRESSÃO 3D", 600, name_w * 0.875, 0.01, c_tag)
    W = name_w + 2 * pad
    tr, _ = place(S_H, (W - sym_w) / 2, pad)
    y_name = pad + S_H + S_H * 0.095
    y_tag = y_name + nbb[3] * nk + S_H * 0.065
    H = y_tag + tbb[3] * tk + pad
    inner = (f'<g transform="{tr}">{sym}</g>' + put(ng, nbb, nk, pad, y_name)
             + put(tg, tbb, tk, pad + (name_w - tbb[2] * tk) / 2, y_tag))
    out["vertical"] = wrap(W, H, inner, defs)

    # horizontal (cabeçalho do site, assinaturas de e-mail)
    cap = S_H * 0.26
    ng2, nbb2 = text_paths("ALTO RELEVO", 800, 100, 0, c_name)
    nk2 = cap / nbb2[3]
    nw2 = nbb2[2] * nk2
    tg2, tbb2, tk2 = text_at_width("MODELAGEM & IMPRESSÃO 3D", 600, nw2, 0.08, c_tag)
    gap = S_H * 0.12
    block_h = cap + cap * 0.34 + tbb2[3] * tk2
    x_t = pad + sym_w + gap
    y_t = pad + (S_H - block_h) / 2
    tr, _ = place(S_H, pad, pad)
    inner = (f'<g transform="{tr}">{sym}</g>' + put(ng2, nbb2, nk2, x_t, y_t)
             + put(tg2, tbb2, tk2, x_t, y_t + cap * 1.34))
    out["horizontal"] = wrap(x_t + nw2 + pad, S_H + 2 * pad, inner, defs)

    # nome sozinho
    out["nome"] = wrap(nbb2[2] + 40, nbb2[3] + 40, put(ng2, nbb2, 1, 20, 20))

    # círculo (avatar / selo), como na prancha
    if not mono:
        R = S_H * 0.78
        ring = GOLD if variant != "escura" else GOLD_DEEP
        fill_c = WINE if variant != "escura" else CREAM
        sh = R * 1.18
        _, sw = place(sh, 0, 0)
        tr, _ = place(sh, R - sw / 2, R - sh / 2)
        circ = (f'<circle cx="{fmt(R)}" cy="{fmt(R)}" r="{fmt(R - 4)}" fill="{fill_c}"/>'
                f'<circle cx="{fmt(R)}" cy="{fmt(R)}" r="{fmt(R - 18)}" fill="none" stroke="{ring}" '
                f'stroke-opacity=".55" stroke-width="5"/>')
        out["circulo"] = wrap(2 * R, 2 * R, circ + f'<g transform="{tr}">{sym}</g>', defs)
    return out


def export_formats(svg_path: Path, base: Path):
    base.parent.mkdir(parents=True, exist_ok=True)
    inkscape(str(svg_path), "--export-type=pdf", f"--export-filename={base}.pdf")
    inkscape(str(svg_path), "--export-type=eps", f"--export-filename={base}.eps")
    for w in (512, 1024, 2048):
        inkscape(str(svg_path), "--export-type=png", f"--export-filename={base}-{w}px.png", "-w", str(w))


# ----------------------------------------------------------------------------
# Favicons e ícones de app
# ----------------------------------------------------------------------------
def build_favicons():
    defs, sym = symbol("cor", None, "fav")

    def icon(size: int, frac: float, radius: float, name: str) -> Path:
        h = size * frac
        _, w = place(h, 0, 0)
        tr, _ = place(h, (size - w) / 2, (size - h) / 2)
        g = (f'<radialGradient id="bgG" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="{WINE_MID}"/>'
             f'<stop offset="1" stop-color="{WINE_DEEP}"/></radialGradient>')
        bg = f'<rect width="{size}" height="{size}" rx="{radius}" fill="url(#bgG)"/>'
        f = FAV / f"{name}.svg"
        f.write_text(wrap(size, size, bg + f'<g transform="{tr}">{sym}</g>', defs + g))
        inkscape(str(f), "--export-type=png", f"--export-filename={FAV / name}.png", "-w", str(size))
        return f

    icon(64, 0.94, 12, "icon")
    pngs = []
    for size in (16, 32, 48):
        o = FAV / f"favicon-{size}.png"
        inkscape(str(FAV / "icon.svg"), "--export-type=png", f"--export-filename={o}", "-w", str(size))
        pngs.append(str(o))
    subprocess.run(["magick", *pngs, str(FAV / "favicon.ico")], check=True)
    icon(180, 0.80, 0, "apple-touch-icon")
    icon(192, 0.80, 0, "icon-192")
    icon(512, 0.80, 0, "icon-512")
    icon(512, 0.60, 0, "icon-maskable-512")


# ----------------------------------------------------------------------------
# Open Graph 1200x630
# ----------------------------------------------------------------------------
OG = {
    "og-home": ("Ideias que ganham forma.", "Modelagem e impressão 3D sob medida"),
    "og-catalogo": ("Catálogo de ideias", "O que dá para imprimir em 3D, do seu jeito"),
    "og-empresas": ("Impressão 3D para empresas", "Brindes, displays, protótipos e maquetes"),
}


def build_og():
    W, H = 1200, 630
    defs, sym = symbol("cor", None, "og")
    for name, (title, sub) in OG.items():
        sh = 470
        tr, sw = place(sh, 90, (H - sh) / 2)
        tx = 90 + sw + 70
        maxw = W - tx - 80
        ng, nbb = text_paths("ALTO RELEVO", 800, 100, 0, GOLD)
        nk = 34 / nbb[3]
        tg, tbb = text_paths(title, 700, 100, 0, CREAM)
        tk = min(48 / tbb[3], maxw / tbb[2])
        sg, sbb = text_paths(sub, 500, 100, 0, "#D9C7A8")
        sk = min(22 / sbb[3], maxw / sbb[2])
        grad = (f'<radialGradient id="ogBg" cx=".22" cy=".4" r=".95"><stop offset="0" stop-color="{WINE_MID}"/>'
                f'<stop offset="1" stop-color="{WINE_DEEP}"/></radialGradient>')
        y0 = 210
        inner = (f'<rect width="{W}" height="{H}" fill="url(#ogBg)"/>'
                 f'<g transform="{tr}">{sym}</g>'
                 + put(ng, nbb, nk, tx, y0)
                 + f'<rect x="{tx}" y="{y0 + 34 + 30}" width="64" height="3" fill="{GOLD}"/>'
                 + put(tg, tbb, tk, tx, y0 + 34 + 64)
                 + put(sg, sbb, sk, tx, y0 + 34 + 64 + tbb[3] * tk + 28))
        f = FAV / f"{name}.svg"
        f.write_text(wrap(W, H, inner, defs + grad))
        inkscape(str(f), "--export-type=png", f"--export-filename={FAV / name}.png", "-w", str(W))


def build_sheet(previews):
    tiles = []
    for f, bg in previews:
        png = TMP / f"{f.stem}.png"
        inkscape(str(f), "--export-type=png", f"--export-filename={png}", "-h", "600",
                 f"--export-background={bg}", "--export-background-opacity=1")
        tile = TMP / f"tile-{f.stem}.png"
        subprocess.run(["magick", str(png), "-resize", "640x300>", "-background", bg, "-gravity", "center",
                        "-extent", "720x340", str(tile)], check=True)
        tiles.append(str(tile))
    subprocess.run(["magick", "montage", *tiles, "-tile", "3x", "-geometry", "+0+0",
                    str(EXP / "folha-de-assinaturas.png")], check=True)


def main(quick=False):
    for d in (SVG, EXP, FAV):
        d.mkdir(parents=True, exist_ok=True)
    previews = []
    for vname, (_, _, _, _, bg) in VERSIONS.items():
        for kind, svg in lockups(vname).items():
            f = SVG / f"alto-relevo-{kind}-{vname}.svg"
            f.write_text(svg)
            if not quick:
                export_formats(f, EXP / vname / f.stem)
            first = "circulo" if vname == "cor-sobre-vinho" else "simbolo"
            if kind in (first, "vertical", "horizontal"):
                previews.append((f, bg))
    build_favicons()
    build_og()
    build_sheet(previews)


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
    shutil.rmtree(TMP, ignore_errors=True)
    print("ok")
