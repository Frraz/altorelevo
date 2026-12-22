"""Baixa assets CC0 do Poly Haven (HDRIs, texturas e modelos) para models/assets."""
import json, os, sys, urllib.request

UA = {"User-Agent": "alto-relevo-asset-fetch/1.0"}


def req(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA))


def files(a):
    return json.load(req(f"https://api.polyhaven.com/files/{a}"))


def get(url, path):
    if os.path.exists(path):
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with req(url) as r, open(path, "wb") as f:
        f.write(r.read())
    print("ok", path, os.path.getsize(path) // 1024, "KB")


def hdri(h, res="2k"):
    get(files(h)["hdri"][res]["hdr"]["url"], f"hdri/{h}_{res}.hdr")


def textura(t, res="2k"):
    f = files(t)
    for k, name in [("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor")]:
        if k in f:
            get(f[k][res]["jpg"]["url"], f"tex/{t}/{name}.jpg")


def modelo(m, res="1k"):
    """Modelo em .gltf com as texturas (o 'include' traz bin e imagens)."""
    g = files(m)["gltf"][res]["gltf"]
    get(g["url"], f"modelos/{m}/{m}.gltf")
    for rel, info in g.get("include", {}).items():
        get(info["url"], f"modelos/{m}/{rel}")


if __name__ == "__main__":
    for h in ["lythwood_room", "studio_small_09", "photo_studio_loft_hall"]:
        hdri(h)
    for t in ["oak_veneer_01", "natural_walnut_veneer", "concrete_floor_02", "painted_plaster_wall"]:
        textura(t)
    for m in ["potted_plant_02", "cheiridopsis_succulent", "ceramic_vase_03", "planter_pot_clay"]:
        modelo(m)
