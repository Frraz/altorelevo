"""
Vetorização profissional do símbolo de referência.

Pipeline:
1. Recorta o símbolo da prancha de identidade.
2. Super-resolução por IA (Real-ESRGAN x4plus-anime, modelo para arte chapada)
   -> bordas limpas, sem artefatos de JPEG.
3. Classifica cada pixel nas 5 classes de cor da marca (espaço Lab), remove os
   halos de transição e aplica os retoques (src/retoques.py) direto no raster.
4. Vetoriza cada classe com potrace (motor do Trace Bitmap do Inkscape).
5. Monta o SVG mestre em camadas com as cores oficiais.

    .venv/bin/python src/vetorizar.py [saida.svg]
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "referencias" / "identidade-visual.jpeg"
POTRACE = str(Path.home() / ".local/bin/potrace")
ESRGAN = Path.home() / ".local/opt/realesrgan"
CACHE = ROOT / "src" / "_cache"

CROP = (458, 2, 345, 334)   # x, y, w, h na prancha
UP = 8                      # 4x IA + 2x Lanczos

# classes: nome -> cor medida na ampliação (k-means)
CLASSES = {
    "bg": "#400212",
    "line": "#2D0206",
    "gold": "#E6AC4E",
    "cream": "#FAEDD7",
    "deep": "#BF823A",
    "shade": "#E8C5A0",
}
FILL = {
    "gold": "url(#gGold)",
    "cream": "url(#gCream)",
    "deep": "url(#gDeep)",
    "shade": "#E3C3A2",
}
ORDER = ["deep", "gold", "shade", "cream"]


def run(*cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        raise RuntimeError(f"{cmd[0]}: {r.stderr}")
    return r.stdout


def upscale() -> np.ndarray:
    """Recorte + Real-ESRGAN (cacheado)."""
    CACHE.mkdir(exist_ok=True)
    src = CACHE / "recorte.png"
    x4 = CACHE / "recorte_x4.png"
    if not x4.exists():
        x, y, w, h = CROP
        run("magick", REF, "-crop", f"{w}x{h}+{x}+{y}", "+repage", src)
        run(ESRGAN / "realesrgan-ncnn-vulkan", "-i", src, "-o", x4,
            "-n", "realesrgan-x4plus-anime", "-s", "4", "-m", ESRGAN / "models", cwd=ESRGAN)
    im = cv2.imread(str(x4))
    h, w = im.shape[:2]
    return cv2.resize(im, (w * UP // 4, h * UP // 4), interpolation=cv2.INTER_LANCZOS4)


def hex2lab(c: str) -> np.ndarray:
    bgr = np.array([[[int(c[5:7], 16), int(c[3:5], 16), int(c[1:3], 16)]]], np.uint8)
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)


def classify(im: np.ndarray) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Silhueta (figura x fundo vinho) + rótulo de cor por pixel."""
    lab = cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 1.5), cv2.COLOR_BGR2LAB).astype(np.float32)
    # figura: luminância acima do meio-termo entre o vinho e a face mais escura
    L = lab[..., 0]
    thr = (hex2lab(CLASSES["bg"])[0] + hex2lab(CLASSES["deep"])[0]) / 2
    fg = np.where(cv2.GaussianBlur(L, (0, 0), 1.2) > thr, 255, 0).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, disk(2))
    names = list(CLASSES)
    d = np.stack([np.linalg.norm(lab - hex2lab(CLASSES[n]), axis=2) for n in names])
    lbl = d.argmin(0)
    return fg, {n: (lbl == i).astype(np.uint8) * 255 for i, n in enumerate(names)}


def disk(r: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def partition(fg: np.ndarray, masks: dict[str, np.ndarray], halo: int) -> dict[str, np.ndarray]:
    """Divide a silhueta entre as 4 cores: sementes limpas de cada classe e
    o resto da figura vai para a semente mais próxima (sem buracos nem
    contornos serrilhados — a silhueta vem só da figura x fundo)."""
    seeds = {}
    for n in ORDER:
        m = masks[n] & fg
        # remove halos/anéis de transição e salpicos
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, disk(halo if n in ("deep", "shade") else 3))
        seeds[n] = m
    lab = np.zeros(fg.shape, np.int32)
    for i, n in enumerate(ORDER, 1):
        lab[seeds[n] > 0] = i
    src = np.where(lab > 0, 0, 1).astype(np.uint8)
    _, near = cv2.distanceTransformWithLabels(src, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(src == 0)            # ordem das sementes = ordem de varredura
    lut = np.concatenate([[0], lab[ys, xs]])
    cls = lut[near]
    return {n: np.where((cls == i) & (fg > 0), 255, 0).astype(np.uint8) for i, n in enumerate(ORDER, 1)}


def tuck(masks: dict[str, np.ndarray], r: int) -> dict[str, np.ndarray]:
    """Cada camada passa um pouco por baixo das de cima (sem costuras)."""
    out = dict(masks)
    for i, n in enumerate(ORDER):
        above = np.zeros_like(masks[n])
        for m in ORDER[i + 1:]:
            above |= masks[m]
        out[n] = masks[n] | (cv2.dilate(masks[n], disk(r)) & above)
    return out


def trace(mask: np.ndarray, tmp: Path, name: str, turd: int, alpha: float, opt: float, smooth: float) -> tuple[str, list[str]]:
    m = mask
    if smooth:
        m = cv2.GaussianBlur(m, (0, 0), smooth)
        m = np.where(m >= 128, 255, 0).astype(np.uint8)
    pbm = tmp / f"{name}.pbm"
    cv2.imwrite(str(pbm), 255 - m)          # potrace: preto = forma
    svg = tmp / f"{name}.svg"
    run(POTRACE, pbm, "-s", "-o", svg, "-t", turd, "-a", alpha, "-O", opt, "--flat")
    txt = svg.read_text()
    tr = re.search(r'<g transform="([^"]+)"', txt).group(1)
    return tr, re.findall(r'\sd="([^"]+)"', txt)


# ----------------------------------------------------------------------------
# Bico extrusor: geometria medida na ampliação x4 (coordenadas x4; o grupo é
# escalado 2x para o mestre). Redesenhado em vetor limpo — é pequeno demais na
# referência para um traçado automático fiel.
# ----------------------------------------------------------------------------
NOZZLE_CLEAR = [(766, 284), (853, 238), (928, 196), (948, 196), (948, 320), (900, 348), (898, 360),
                (870, 419), (863, 421), (863, 466), (848, 466), (848, 421), (838, 419), (815, 360), (766, 322)]


def nozzle_svg() -> str:
    left = "M774,287.5 L853,243 L853,357 L777,318.5 Q774,317 774,314 Z"
    right = "M853,243 L924.5,206.5 Q937,200.5 937,214 L937,310.5 Q937,314 934,315.5 L853,357 Z"
    cone = "M819.5,356 Q853,374 893.5,355 C886,374 875,411 856.5,411 L849.5,411 C831,411 826,374 819.5,356 Z"
    fil = "M852,426 Q852,422.5 856,422.5 Q860,422.5 860,426 L860,472 L852,472 Z"
    return (
        '<g id="bico" transform="scale(2)">'
        '<clipPath id="cpConeL"><rect x="700" y="340" width="153" height="80"/></clipPath>'
        f'<path fill="url(#gNozL)" d="{left}"/>'
        f'<path fill="url(#gNozR)" d="{right}"/>'
        '<path fill="#FBE7BC" opacity=".7" d="M852,243.5 L854.2,242.4 L854.2,356.4 L852,357.2 Z"/>'
        f'<path fill="#E2A64B" d="{cone}"/>'
        f'<path fill="#F5CF86" clip-path="url(#cpConeL)" d="{cone}"/>'
        f'<path fill="url(#gFil)" d="{fil}"/>'
        "</g>")


def gradients(W: float, H: float) -> str:
    return (
        "<defs>"
        f'<linearGradient id="gGold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W:.0f}" y2="{H:.0f}">'
        '<stop offset="0" stop-color="#EFBB5E"/><stop offset=".5" stop-color="#E7AD50"/><stop offset="1" stop-color="#E0A548"/></linearGradient>'
        f'<linearGradient id="gCream" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W:.0f}" y2="{H:.0f}">'
        '<stop offset="0" stop-color="#FEF4E5"/><stop offset="1" stop-color="#FAEAD4"/></linearGradient>'
        f'<linearGradient id="gDeep" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W:.0f}" y2="{H:.0f}">'
        '<stop offset="0" stop-color="#CA8C3D"/><stop offset="1" stop-color="#BD8235"/></linearGradient>'
        # bico (coordenadas x4)
        '<linearGradient id="gNozL" gradientUnits="userSpaceOnUse" x1="800" y1="270" x2="822" y2="318">'
        '<stop offset="0" stop-color="#DDAA62"/><stop offset=".45" stop-color="#EFC583"/><stop offset="1" stop-color="#FADDA6"/></linearGradient>'
        '<linearGradient id="gNozR" gradientUnits="userSpaceOnUse" x1="895" y1="215" x2="905" y2="262">'
        '<stop offset="0" stop-color="#CC9140"/><stop offset="1" stop-color="#E6AC4E"/></linearGradient>'
        '<linearGradient id="gFil" gradientUnits="userSpaceOnUse" x1="0" y1="422" x2="0" y2="472">'
        '<stop offset="0" stop-color="#F9D366"/><stop offset=".7" stop-color="#F8D98A"/><stop offset="1" stop-color="#FBEFD9"/></linearGradient>'
        "</defs>")


def main(out_svg: Path, *, halo=5, tuck_r=3, turd=400, alpha=1.0, opt=0.4, smooth=4.5, retouch=True):
    im = upscale()
    H, W = im.shape[:2]
    fg, raw = classify(im)
    masks = partition(fg, raw, halo)
    # o texto "ALTO RELEVO" da prancha fica fora do símbolo
    for n in masks:
        masks[n][int(H * 0.965):] = 0
    clear = np.zeros((H, W), np.uint8)
    cv2.fillPoly(clear, [np.int32(np.array(NOZZLE_CLEAR) * 2)], 1)
    for n in masks:
        masks[n][clear > 0] = 0
    np.savez_compressed(CACHE / "mascaras.npz", **masks)
    if retouch:
        from retoques import apply
        masks = apply(masks, report=True)
    masks = tuck(masks, tuck_r)
    tmp = Path(tempfile.mkdtemp(prefix="ar-vet-"))
    groups = []
    for n in ORDER:
        tr, ds = trace(masks[n], tmp, n, turd, alpha, opt, smooth)
        groups.append(f'<g id="{n}" transform="{tr}" fill="{FILL[n]}">' + "".join(f'<path d="{d}"/>' for d in ds) + "</g>")
    out_svg.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
        + gradients(W, H) + '<g id="simbolo">' + "".join(groups) + nozzle_svg() + "</g></svg>")
    return masks


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "src" / "simbolo-vetorizado.svg"
    main(out)
    print(out)
