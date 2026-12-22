"""
Retoques sobre as máscaras de cor (antes de vetorizar).

Padroniza as "tampas" de sombra — a face lateral visível onde uma fita passa
por baixo de outra: todas ficam com a MESMA profundidade e com a divisa
sombra/luz reta. Só a linha divisória se move; o contorno externo da fita
continua o da referência.
"""
from __future__ import annotations

import cv2
import numpy as np

DEPTH = 64.0  # profundidade das tampas (unidades do mestre, 2760 px de largura)

# tampa: (classe, ponto dentro dela, divisa curva?)
CAPS = {
    "d2": ("deep", (795, 889), True),
    "d4": ("deep", (2102, 1212), False),
    "d6": ("deep", (1620, 1325), False),
    "d8": ("deep", (1389, 1712), False),
    "d11": ("deep", (1619, 2065), False),
    "d13": ("deep", (1332, 2181), False),
    "s16": ("shade", (2266, 1172), False),
    "s17": ("shade", (1249, 1283), False),
    "s18": ("shade", (1789, 1329), False),
    "s19": ("shade", (863, 1383), False),
    "s20": ("shade", (2121, 1781), False),
    "s21": ("shade", (1227, 1788), False),
    "s22": ("shade", (643, 1895), False),
    "s23": ("shade", (1788, 1968), False),
}
LAYER = {"deep": 0, "gold": 1, "shade": 2, "cream": 3}

# tampas lado a lado na mesma ponta de fita (faixa creme + faixa dourada):
# a divisa é UMA reta atravessando as duas
PAIRS = [("d4", "s16")]  # o laço do D: fita plana com duas faixas


def disk(r: int) -> np.ndarray:
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def component_at(mask: np.ndarray, pt) -> np.ndarray:
    num, lab = cv2.connectedComponents(mask)
    x, y = pt
    i = lab[y, x]
    if i == 0:  # ponto caiu fora: pega o componente mais próximo
        ys, xs = np.nonzero(lab)
        j = np.argmin((xs - x) ** 2 + (ys - y) ** 2)
        i = lab[ys[j], xs[j]]
    return lab == i


def divide_points(cap: np.ndarray, face: np.ndarray) -> np.ndarray:
    near = cv2.dilate((face & ~cap).astype(np.uint8), disk(4)) > 0
    return np.argwhere(cap & near)[:, ::-1].astype(np.float32)


def parent_face(cap: np.ndarray, masks) -> tuple[str, np.ndarray]:
    best = None
    ring = cv2.dilate(cap.astype(np.uint8), disk(6)) > 0
    for n in ("gold", "cream"):
        m = masks[n] > 0
        num, lab = cv2.connectedComponents((m & ~cap).astype(np.uint8))
        ids, cnt = np.unique(lab[ring & (lab > 0)], return_counts=True)
        for i, c in zip(ids, cnt):
            if best is None or c > best[0]:
                best = (c, n, lab == i)
    return best[1], best[2]


def cap_divide(masks, cls, pt):
    cap = component_at((masks[cls] > 0).astype(np.uint8), pt)
    fname, face = parent_face(cap, masks)
    return cap, fname, face, divide_points(cap, face)


def normalize(masks, cls, pt, curved, depth=DEPTH, direction=None):
    cap, fname, face, pts = cap_divide(masks, cls, pt)
    vx, vy, x0, y0 = cv2.fitLine(pts, cv2.DIST_L2, 0, .01, .01).ravel()
    if direction is not None:
        vx, vy = direction
        x0, y0 = pts.mean(0)
    t = (pts[:, 0] - x0) * vx + (pts[:, 1] - y0) * vy
    L = float(t.max() - t.min())
    n = np.array([-vy, vx])
    cy, cx = np.argwhere(cap).mean(0)
    if n @ (np.array([cx, cy]) - [x0, y0]) < 0:
        n = -n
    H, W = cap.shape
    yy, xx = np.mgrid[0:H, 0:W]
    s = (xx - x0) * n[0] + (yy - y0) * n[1]   # >0 = lado da tampa
    local = cv2.dilate(cap.astype(np.uint8), disk(int(depth) + 40)) > 0
    ribbon = (cap | face) & local & (s > -depth - 30)

    if curved:
        # varre a tampa para longe da face e desloca a divisa curva
        beyond = np.zeros_like(cap)
        c8 = cap.astype(np.uint8)
        for k in range(0, 400, 3):
            M = np.float32([[1, 0, n[0] * k], [0, 1, n[1] * k]])
            beyond |= cv2.warpAffine(c8, M, (W, H)) > 0

        def make(off):
            M = np.float32([[1, 0, n[0] * off], [0, 1, n[1] * off]])
            return ribbon & (cv2.warpAffine(beyond.astype(np.uint8), M, (W, H)) > 0)
    else:
        def make(off):
            return ribbon & (s > off)

    lo, hi = -depth - 25, 300.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if make(mid).sum() / L > depth:
            lo = mid
        else:
            hi = mid
    new = make((lo + hi) / 2)

    # aplica: a face ocupa o que deixou de ser tampa e perde o que virou tampa
    masks[fname] = np.where(ribbon & ~new, 255, np.where(new, 0, masks[fname])).astype(np.uint8)
    old = masks[cls].copy()
    old[cap] = 0
    capm = new.astype(np.uint8) * 255
    if LAYER[cls] < LAYER[fname]:  # tampa por baixo: estende sob a face (sem costura)
        capm = np.where(cv2.dilate(capm, disk(3)) & (masks[fname] > 0), 255, capm).astype(np.uint8)
    masks[cls] = old | capm
    return cap.sum() / L, new.sum() / L


def apply(masks: dict[str, np.ndarray], report=False) -> dict[str, np.ndarray]:
    masks = {k: v.copy() for k, v in masks.items()}
    dirs = {}
    for a, b in PAIRS:
        pts = np.vstack([cap_divide(masks, *CAPS[k][:2])[3] for k in (a, b)])
        vx, vy, _, _ = cv2.fitLine(pts, cv2.DIST_L2, 0, .01, .01).ravel()
        dirs[a] = dirs[b] = (vx, vy)
    for name, (cls, pt, curved) in CAPS.items():
        a, b = normalize(masks, cls, pt, curved, direction=dirs.get(name))
        if report:
            print(f"{name}: {a:.0f} -> {b:.0f}")
    return masks
