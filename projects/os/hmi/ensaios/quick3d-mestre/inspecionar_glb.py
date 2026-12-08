"""Inventário estático de um GLB (glTF 2.0 binário), só com a biblioteca padrão.

Uso: python3 -I inspecionar_glb.py <arquivo.glb> <saida.json>
Lê o chunk JSON, os acessores de POSITION e índices (para contar triângulos)
e calcula o AABB de cada malha no espaço local do nó e no espaço do mundo.
"""
import json
import math
import struct
import sys
from collections import Counter

COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def ler_glb(caminho):
    dados = open(caminho, "rb").read()
    magic, versao, total = struct.unpack_from("<4sII", dados, 0)
    assert magic == b"glTF" and versao == 2 and total == len(dados), (magic, versao, total, len(dados))
    pos, js, binario = 12, None, None
    while pos < total:
        tam, tipo = struct.unpack_from("<I4s", dados, pos)
        bloco = dados[pos + 8 : pos + 8 + tam]
        if tipo == b"JSON":
            js = json.loads(bloco)
        elif tipo == b"BIN\x00":
            binario = bloco
        pos += 8 + tam
    return js, binario


def acessor(js, binario, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    fmt, tam = COMP[a["componentType"]]
    n = NCOMP[a["type"]]
    passo = bv.get("byteStride") or tam * n
    base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return [struct.unpack_from("<" + fmt * n, binario, base + k * passo) for k in range(a["count"])]


def mat_trs(no):
    if "matrix" in no:
        m = no["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = no.get("translation", [0, 0, 0])
    x, y, z, w = no.get("rotation", [0, 0, 0, 1])
    s = no.get("scale", [1, 1, 1])
    r = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]
    return [[r[i][0] * s[0], r[i][1] * s[1], r[i][2] * s[2], t[i]] for i in range(3)] + [[0, 0, 0, 1]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def aplica(m, p):
    return tuple(m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3))


def main():
    js, binario = ler_glb(sys.argv[1])
    nos = js["nodes"]
    pai = {}
    for i, no in enumerate(nos):
        for f in no.get("children", []):
            pai[f] = i
    mundo = {}

    def matriz_mundo(i):
        if i not in mundo:
            m = mat_trs(nos[i])
            mundo[i] = mul(matriz_mundo(pai[i]), m) if i in pai else m
        return mundo[i]

    tri_total, vert_total = 0, 0
    malhas = []
    for i, no in enumerate(nos):
        if "mesh" not in no:
            continue
        mesh = js["meshes"][no["mesh"]]
        lmin, lmax = [math.inf] * 3, [-math.inf] * 3
        wmin, wmax = [math.inf] * 3, [-math.inf] * 3
        tri = vert = 0
        mats = []
        M = matriz_mundo(i)
        for prim in mesh["primitives"]:
            pts = acessor(js, binario, prim["attributes"]["POSITION"])
            vert += len(pts)
            if "indices" in prim:
                tri += js["accessors"][prim["indices"]]["count"] // 3
            else:
                tri += len(pts) // 3
            mats.append(prim.get("material"))
            for p in pts:
                for k in range(3):
                    lmin[k] = min(lmin[k], p[k]); lmax[k] = max(lmax[k], p[k])
                w = aplica(M, p)
                for k in range(3):
                    wmin[k] = min(wmin[k], w[k]); wmax[k] = max(wmax[k], w[k])
        tri_total += tri
        vert_total += vert
        malhas.append({
            "no": no.get("name"), "indice": i, "pai": nos[pai[i]].get("name") if i in pai else None,
            "triangulos": tri, "vertices": vert, "primitivas": len(mesh["primitives"]),
            "materiais": [js["materials"][m]["name"] if m is not None else None for m in mats],
            "aabb_local": [lmin, lmax], "aabb_mundo": [wmin, wmax],
            "origem_mundo": [M[0][3], M[1][3], M[2][3]],
        })

    gmin = [min(m["aabb_mundo"][0][k] for m in malhas) for k in range(3)]
    gmax = [max(m["aabb_mundo"][1][k] for m in malhas) for k in range(3)]
    materiais = []
    for m in js.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        materiais.append({
            "nome": m.get("name"), "base": pbr.get("baseColorFactor"), "metal": pbr.get("metallicFactor"),
            "rugosidade": pbr.get("roughnessFactor"), "alphaMode": m.get("alphaMode", "OPAQUE"),
            "doubleSided": m.get("doubleSided", False), "emissivo": m.get("emissiveFactor"),
            "texturas": [k for k in m if k.endswith("Texture")] + [k for k in pbr if k.endswith("Texture")],
            "extensoes": sorted(m.get("extensions", {}).keys()),
        })
    rodas = [m for m in malhas if "roda" in (m["no"] or "").lower() or "wheel" in (m["no"] or "").lower()
             or "pneu" in (m["no"] or "").lower()]
    raizes = [nos[i].get("name") for i in js["scenes"][js.get("scene", 0)]["nodes"]]
    saida = {
        "asset": js.get("asset"), "extensionsUsed": js.get("extensionsUsed", []),
        "extensionsRequired": js.get("extensionsRequired", []),
        "contagens": {k: len(js.get(k, [])) for k in ("nodes", "meshes", "materials", "textures", "images",
                                                      "animations", "cameras", "skins")},
        "triangulos": tri_total, "vertices": vert_total, "raizes_cena": raizes,
        "aabb_mundo_total": [gmin, gmax],
        "dimensoes_mundo": [gmax[k] - gmin[k] for k in range(3)],
        "materiais": materiais, "malhas": malhas,
        "nos_sem_malha": [{"nome": n.get("name"), "indice": i, "pai": nos[pai[i]].get("name") if i in pai else None,
                           "filhos": len(n.get("children", [])),
                           "translation": n.get("translation"), "rotation": n.get("rotation")}
                          for i, n in enumerate(nos) if "mesh" not in n],
        "maiores_malhas": sorted(((m["triangulos"], m["no"]) for m in malhas), reverse=True)[:12],
        "materiais_por_uso": Counter(x for m in malhas for x in m["materiais"]).most_common(),
        "candidatas_roda": [m["no"] for m in rodas],
    }
    json.dump(saida, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
    resumo = {k: saida[k] for k in ("asset", "extensionsUsed", "extensionsRequired", "contagens", "triangulos",
                                    "vertices", "raizes_cena", "dimensoes_mundo", "maiores_malhas")}
    print(json.dumps(resumo, indent=1, ensure_ascii=False))


main()
