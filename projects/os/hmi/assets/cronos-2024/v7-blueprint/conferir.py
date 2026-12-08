"""Renderiza as vistas ortográficas (frente, lado, topo) do Cronos v7 e compara com o blueprint.

Chamado por cronos_v7.py ao fim de cada etapa. Saídas:
  etapa-N/render-<vista>.png      render do modelo (fundo transparente)
  etapa-N/contorno-<vista>.png    render com o contorno do blueprint (vermelho) e as áreas excluídas (cinza)
  etapa-N/relatorio.json e .md    medidas e diferenças em cm
  local/etapa-N/rodas-<vista>.png render só das rodas, para as medidas da etapa 1
  local/etapa-N/sobreposicao-<vista>.png   render sobre a imagem do blueprint (contém pixels de terceiros)

Tolerância: 2 cm em cada item do escopo. Rodas pela regra (a) da decisão D-02: centros contra as setas da
cota de 2.521 mm; bordas dos pneus desenhados só como informação. Silhuetas: distância entre contornos,
nos dois sentidos, sem as áreas dos pneus na vista lateral.
"""
import bpy
import json
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import imgutil

BP = json.load(open(os.path.join(HERE, "blueprint.json"), encoding="utf-8"))
TOL_MM = 20.0
MM_PX = 2.0  # resolução dos renders
MARGEM_PNEU = 10.0  # mm em volta dos pneus desenhados e do modelo, fora da comparação de silhueta (D-02)
ESCOPO = {"lado": 2, "topo": 3, "frente": 4}  # etapa a partir da qual a silhueta da vista conta para aprovação
Y_FA = 2521.0 / 2

# Vistas: direita da tela R, cima da tela U, centro C (m), largura e altura (m).
VIEWS = {
    "lado": {"R": (0, -1, 0), "U": (0, 0, 1), "C": (0, -0.07, 0.80), "size": (4.8, 1.8)},
    "frente": {"R": (-1, 0, 0), "U": (0, 0, 1), "C": (0, 0, 0.80), "size": (2.2, 1.8)},
    "topo": {"R": (0, -1, 0), "U": (1, 0, 0), "C": (0, -0.07, 0.0), "size": (4.8, 2.2)},
}
# Vista traseira: só para as zonas de material da etapa 5 (vigia e lanternas são desenhadas de frente nela).
VIEW_TRASEIRA = {"R": (1, 0, 0), "U": (0, 0, 1), "C": (0, 0, 0.80), "size": (2.2, 1.8)}
# Coordenadas de mundo (índices de X, Y, Z) que formam o plano de cada vista: (horizontal, vertical).
PLANO = {"lado": (1, 2), "frente": (0, 2), "topo": (1, 0), "traseira": (0, 2)}
# Cores planas de cada zona no render de conferência das zonas; o resto do modelo sai preto e só oculta.
ZONA_COR = {"parabrisa": (1, 0, 0), "janelas": (0, 1, 0), "vigia": (0, 0, 1), "farol": (1, 1, 0),
            "grade": (0, 1, 1), "lanterna": (1, 0, 1)}


def setup_render(sc):
    try:
        sc.render.engine = "BLENDER_WORKBENCH"
    except TypeError as e:
        print("motor:", e)
        raise
    sc.render.film_transparent = True
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_cavity = False
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    aa = [i.identifier for i in bpy.types.SceneDisplay.bl_rna.properties["render_aa"].enum_items]
    sc.display.render_aa = "8" if "8" in aa else aa[-1]
    sc.render.resolution_percentage = 100


def camera_for(sc, name, v):
    R, U = Vector(v["R"]), Vector(v["U"])
    Z = R.cross(U)
    C = Vector(v["C"])
    cam = bpy.data.cameras.get(name) or bpy.data.cameras.new(name)
    cam.type = "ORTHO"
    cam.ortho_scale = v["size"][0]
    cam.sensor_fit = "HORIZONTAL"
    cam.clip_start, cam.clip_end = 0.1, 40.0
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, cam)
    if ob.name not in sc.collection.objects:
        sc.collection.objects.link(ob)
    loc = C + Z * 15.0
    ob.matrix_world = Matrix(((R.x, U.x, Z.x, loc.x), (R.y, U.y, Z.y, loc.y), (R.z, U.z, Z.z, loc.z), (0, 0, 0, 1)))
    return ob


def render_view(sc, name, v, path):
    sc.camera = camera_for(sc, "Câmera %s" % name, v)
    sc.render.resolution_x = int(round(v["size"][0] * 1000 / MM_PX))
    sc.render.resolution_y = int(round(v["size"][1] * 1000 / MM_PX))
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return imgutil.load(path)


def pixel_world(v, shape):
    """Coordenadas de mundo (mm) do centro de cada pixel do render: matriz (H, W, 3)."""
    H, W = shape
    R, U, C = np.array(v["R"], float), np.array(v["U"], float), np.array(v["C"], float) * 1000
    w, h = v["size"][0] * 1000, v["size"][1] * 1000
    u = ((np.arange(W) + 0.5) / W - 0.5) * w
    t = (0.5 - (np.arange(H) + 0.5) / H) * h
    return C[None, None, :] + u[None, :, None] * R[None, None, :] + t[:, None, None] * U[None, None, :]


def world_pixel(v, shape, Pw):
    """Inverso de pixel_world: mundo (mm, (..., 3)) -> (coluna, linha) do render."""
    H, W = shape
    R, U, C = np.array(v["R"], float), np.array(v["U"], float), np.array(v["C"], float) * 1000
    d = Pw - C
    u, t = d @ R, d @ U
    return (u / (v["size"][0] * 1000) + 0.5) * W - 0.5, (0.5 - t / (v["size"][1] * 1000)) * H - 0.5


def world_to_bp(vista, P):
    """Mundo (mm) -> pixel do blueprint (x, y), pela escala por eixo."""
    s, an = BP["escalas_mm_por_px"], BP["ancoras_px"]
    sL, sW, sH = s["comprimento"], s["largura"], s["altura"]
    X, Yw, Z = P[..., 0], P[..., 1], P[..., 2]
    if vista == "lado":
        return an["x_eixo_dianteiro_lado"] - (Yw - Y_FA) / sL, an["y_solo"] - Z / sH
    if vista == "frente":
        return an["x_centro_frente"] - X / sW, an["y_solo"] - Z / sH
    if vista == "topo":
        return an["x_eixo_dianteiro_lado"] - (Yw - Y_FA) / sL, an["y_centro_topo"] - X / sW
    if vista == "traseira":
        return an["x_centro_traseira"] + X / sW, an["y_solo_traseira"] - Z / sH
    raise KeyError(vista)


def bp_to_world(vista, x, y):
    """Pixel do blueprint -> ponto de mundo (mm, (..., 3)) sobre o plano da vista."""
    s, an = BP["escalas_mm_por_px"], BP["ancoras_px"]
    sL, sW, sH = s["comprimento"], s["largura"], s["altura"]
    P = np.zeros(np.shape(x) + (3,))
    if vista == "lado":
        P[..., 1], P[..., 2] = Y_FA - (x - an["x_eixo_dianteiro_lado"]) * sL, (an["y_solo"] - y) * sH
    elif vista == "frente":
        P[..., 0], P[..., 2] = (an["x_centro_frente"] - x) * sW, (an["y_solo"] - y) * sH
    elif vista == "topo":
        P[..., 1], P[..., 0] = Y_FA - (x - an["x_eixo_dianteiro_lado"]) * sL, (an["y_centro_topo"] - y) * sW
    elif vista == "traseira":
        P[..., 0], P[..., 2] = (x - an["x_centro_traseira"]) * sW, (an["y_solo_traseira"] - y) * sH
    else:
        raise KeyError(vista)
    return P


def bp_mask(vista, etapa):
    """Máscara do blueprint (gerada por blueprint.py). Até a etapa 4, a limpa: sem antena e sem retrovisores.
    Na etapa 5, a completa, com eles; na lateral, ainda sem a tinta de cota abaixo do solo."""
    d = os.path.join(HERE, "local", "blueprint")
    nome = os.path.join(d, "mascara-%s-%s.npy" % (vista, "completa" if etapa >= 5 else "limpa"))
    return np.load(nome if os.path.exists(nome) else os.path.join(d, "mascara-%s.npy" % vista))


def sample(img, x, y):
    h, w = img.shape[:2]
    xi = np.clip(np.round(x).astype(int), 0, w - 1)
    yi = np.clip(np.round(y).astype(int), 0, h - 1)
    inside = (x >= -0.5) & (x < w - 0.5) & (y >= -0.5) & (y < h - 0.5)
    return img[yi, xi], inside


def outline(m):
    e = m.copy()
    e[1:, :] &= m[:-1, :]; e[:-1, :] &= m[1:, :]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]
    return m & ~e


def thick(m, r=1):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


# ----------------------------------------------------------------------------- medidas

def components(m):
    from collections import deque
    h, w = m.shape
    lab = np.zeros((h, w), np.int32)
    comps, cur = [], 0
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        cur += 1
        q = deque([(y0, x0)]); lab[y0, x0] = cur; n = 0
        while q:
            y, x = q.popleft(); n += 1
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = cur; q.append((yy, xx))
        comps.append((cur, n))
    return lab, comps


def circle_fit(x, y):
    A = np.column_stack([x, y, np.ones_like(x)])
    D, E, F = np.linalg.lstsq(A, -(x * x + y * y), rcond=None)[0]
    cx, cy = -D / 2, -E / 2
    return cx, cy, math.sqrt(cx * cx + cy * cy - F)


def wheels_side(alpha, P):
    """Círculos dos pneus no render lateral só das rodas (mm): ajuste à borda da silhueta de cada roda."""
    m = alpha > 0.5
    lab, comps = components(m)
    comps = sorted([c for c in comps if c[1] > 2000], key=lambda c: -c[1])[:2]
    out = []
    for cid, _ in comps:
        b = outline(lab == cid)
        ys, xs = np.nonzero(b)
        Yw, Zw = P[ys, xs, 1], P[ys, xs, 2]
        cy_, cz_, r = circle_fit(Yw, Zw)
        out.append({"Y": cy_, "Z": cz_, "r": r})
    out.sort(key=lambda d: -d["Y"])  # dianteira primeiro (Y maior)
    return out


def tires_front(alpha, P, z_lo, z_hi):
    m = alpha > 0.5
    Z = P[:, 0, 2]
    rows = np.nonzero((Z >= z_lo) & (Z <= z_hi))[0]
    res = {"X+": {"externa": [], "interna": []}, "X-": {"externa": [], "interna": []}}
    for r in rows:
        X = P[r, :, 0]
        on = m[r]
        for side, sel in (("X+", X > 0), ("X-", X < 0)):
            xs = np.abs(X[on & sel])
            if xs.size:
                res[side]["externa"].append(xs.max() + MM_PX / 2)
                res[side]["interna"].append(xs.min() - MM_PX / 2)
    return {k: {kk: float(np.median(vv)) for kk, vv in v.items()} for k, v in res.items()}


def extents(alpha, P, axis_a, axis_b):
    m = alpha > 0.5
    ys, xs = np.nonzero(m)
    A, B = P[ys, xs, axis_a], P[ys, xs, axis_b]
    return float(A.min()), float(A.max()), float(B.min()), float(B.max())


def row(vista, item, bp, mod, escopo=True, nota="", situacao="", d_mm=None):
    """Uma linha da tabela. d_mm entra direto quando não há par blueprint/modelo (desvio de contorno)."""
    if d_mm is None and bp is not None and mod is not None:
        d_mm = float(mod - bp)
    d = None if d_mm is None else float(d_mm) / 10.0
    ok = None if d is None else bool(abs(d) <= TOL_MM / 10.0)
    bp = None if bp is None else float(bp); mod = None if mod is None else float(mod)
    return {"vista": vista, "item": item, "blueprint_mm": None if bp is None else round(bp, 1),
            "modelo_mm": None if mod is None else round(mod, 1), "diferenca_cm": None if d is None else round(d, 2),
            "escopo": escopo, "ok": ok, "nota": nota, "situacao": situacao}


def compare_stage1(rodas, P):
    """Rodas pela regra (a) da D-02, medidas nos renders só das rodas."""
    rows = []
    bw = BP["rodas_lado"]
    an, s = BP["ancoras_px"], BP["escalas_mm_por_px"]
    seta = {"dianteira": Y_FA,
            "traseira": Y_FA - (an["x_eixo_traseiro_lado"] - an["x_eixo_dianteiro_lado"]) * s["comprimento"]}
    info = dict(escopo=False, situacao="informativo", nota="pneu desenhado; erro do desenho, D-02")
    ws = wheels_side(rodas["lado"][..., 3], P["lado"])
    for key, mw in zip(("dianteira", "traseira"), ws):
        b = bw[key]
        rows += [
            row("lado", "roda %s · centro Y" % key, seta[key], mw["Y"], nota="seta da cota de 2.521 mm"),
            row("lado", "roda %s · centro Z" % key, b["Z"], mw["Z"]),
            row("lado", "roda %s · centro Y do pneu desenhado" % key, b["Y"], mw["Y"], **info),
            row("lado", "roda %s · borda dianteira Y" % key, b["borda_frente_Y"], mw["Y"] + mw["r"], **info),
            row("lado", "roda %s · borda traseira Y" % key, b["borda_tras_Y"], mw["Y"] - mw["r"], **info),
            row("lado", "roda %s · topo do pneu Z" % key, b["topo_Z"], mw["Z"] + mw["r"], **info),
            row("lado", "roda %s · base do pneu Z" % key, b["base_Z"], mw["Z"] - mw["r"], **info),
        ]
    rows.append(row("lado", "entre-eixos", seta["dianteira"] - seta["traseira"], ws[0]["Y"] - ws[1]["Y"],
                    nota="setas da cota de 2.521 mm"))
    rows.append(row("lado", "entre-eixos pelos centros dos pneus desenhados", bw["dianteira"]["Y"] - bw["traseira"]["Y"],
                    ws[0]["Y"] - ws[1]["Y"], **info))
    sH = s["altura"]
    yg = an["y_solo"]
    z_lo, z_hi = (yg - 326) * sH, (yg - 305) * sH
    tf = tires_front(rodas["frente"][..., 3], P["frente"], z_lo, z_hi)
    bf = BP["pneus_frente"]
    for side in ("X+", "X-"):
        rows += [
            row("frente", "pneus %s · face externa (pneu traseiro)" % side, bf[side]["externa"], tf[side]["externa"]),
            row("frente", "pneus %s · face interna (pneu dianteiro)" % side, bf[side]["interna"], tf[side]["interna"]),
        ]
    return rows, {"lado": ws, "frente": tf}


def excluded(vista, P, rodas):
    """Pontos (mundo, mm) fora da comparação de silhueta (D-02 (a)): os pneus desenhados e os do modelo, com
    margem. Na lateral, elipses e círculos; na frente, os retângulos dos pneus, do solo ao topo do pneu."""
    ex = np.zeros(P.shape[:-1], bool)
    if vista == "lado":
        Yw, Zw = P[..., 1], P[..., 2]
        for b in BP["rodas_lado"].values():
            ex |= ((Yw - b["Y"]) / (b["raio_Y"] + MARGEM_PNEU)) ** 2 + ((Zw - b["Z"]) / (b["raio_Z"] + MARGEM_PNEU)) ** 2 <= 1
        for w in rodas["lado"]:
            ex |= (Yw - w["Y"]) ** 2 + (Zw - w["Z"]) ** 2 <= (w["r"] + MARGEM_PNEU) ** 2
    elif vista == "frente":
        X, Zw = np.abs(P[..., 0]), P[..., 2]
        faces = [v for t in (BP["pneus_frente"], rodas["frente"]) for k in ("X+", "X-") for v in (t[k]["interna"], t[k]["externa"])]
        topo = max([b["topo_Z"] for b in BP["rodas_lado"].values()] + [w["Z"] + w["r"] for w in rodas["lado"]])
        ex |= (X >= min(faces) - MARGEM_PNEU) & (X <= max(faces) + MARGEM_PNEU) & (Zw <= topo + MARGEM_PNEU)
        # a caixa da vista frontal no desenho corta a antena na linha de cima: acima dela não há referência
        y0 = BP["imagens_referencia"]["frente"]["caixa_px"][1]
        ex |= Zw >= (BP["ancoras_px"]["y_solo"] - y0) * BP["escalas_mm_por_px"]["altura"] - MARGEM_PNEU
    return ex


def nearest(src, dst):
    """Distância (mm) e índice do ponto mais próximo de dst para cada ponto de src (pontos 2D)."""
    kd = KDTree(len(dst))
    for i, (a, b) in enumerate(dst):
        kd.insert((a, b, 0.0), i)
    kd.balance()
    res = [kd.find((a, b, 0.0)) for a, b in src]
    return np.array([r[2] for r in res]), np.array([r[1] for r in res])


def compare_contour(vista, alpha, P, rodas, etapa):
    """Desvio entre o contorno do blueprint e o do modelo, nos dois sentidos, com sinal (+ = modelo maior)."""
    return contour_stats(vista, VIEWS[vista], alpha > 0.5, P, bp_mask(vista, etapa), lambda Q: ~excluded(vista, Q, rodas))


def contour_stats(vista, v, m_mod, P, m_bp, keep_fn=None):
    """Núcleo de compare_contour para duas máscaras quaisquer (silhueta ou zona): pontos de contorno de cada uma
    contra o contorno da outra, no plano da vista. keep_fn tira pontos de mundo da comparação (pneus, D-02)."""
    ia, ib = PLANO[vista]
    keep_fn = keep_fn or (lambda Q: np.ones(Q.shape[:-1], bool))
    ys, xs = np.nonzero(outline(m_mod))
    Pm = P[ys, xs]
    yb, xb = np.nonzero(outline(m_bp))
    Pb = bp_to_world(vista, xb.astype(float), yb.astype(float))
    A_m, A_b = Pm[:, [ia, ib]], Pb[:, [ia, ib]]
    res = {}
    # blueprint -> modelo: ponto do blueprint dentro do modelo = modelo maior (+)
    keep = keep_fn(Pb)
    d, _ = nearest(A_b[keep], A_m)
    c, r = world_pixel(v, m_mod.shape, Pb[keep])
    inside, ok = sample(m_mod, c, r)
    res["blueprint_para_modelo"] = (np.where(inside & ok, d, -d), A_b[keep])
    # modelo -> blueprint: ponto do modelo fora do blueprint = modelo maior (+)
    keep = keep_fn(Pm)
    d, _ = nearest(A_m[keep], A_b)
    bx, by = world_to_bp(vista, Pm[keep])
    inside, ok = sample(m_bp, bx, by)
    res["modelo_para_blueprint"] = (np.where(inside & ok, -d, d), A_m[keep])
    out = {}
    for k, (ds, pts) in res.items():
        i = int(np.argmax(np.abs(ds)))
        out[k] = {"pontos": int(ds.size), "max_mm": float(ds[i]), "p95_mm": float(np.percentile(np.abs(ds), 95)),
                  "media_mm": float(np.abs(ds).mean()), "local_mm": [round(float(pts[i, 0])), round(float(pts[i, 1]))]}
    return out


def contour_rows(vista, stats, etapa):
    nomes = {"lado": ("Y", "Z"), "frente": ("X", "Z"), "topo": ("Y", "X")}[vista]
    em = etapa >= ESCOPO[vista]
    rows = []
    for k, rotulo in (("blueprint_para_modelo", "do blueprint ao modelo"), ("modelo_para_blueprint", "do modelo ao blueprint")):
        s = stats[k]
        nota = ("em %s=%d, %s=%d mm; p95 %.1f mm, média %.1f mm, %d pontos" % (
            nomes[0], s["local_mm"][0], nomes[1], s["local_mm"][1], s["p95_mm"], s["media_mm"], s["pontos"])).replace(".", ",")
        if not em:
            nota += "; silhueta da etapa %d" % ESCOPO[vista]
        rows.append(row(vista, "silhueta · maior desvio %s" % rotulo, None, None, escopo=em, nota=nota, d_mm=s["max_mm"]))
    return rows


def side_dimensions(alpha, P, etapa):
    """Medidas gerais da lateral: modelo (render completo) contra o perfil do blueprint (centros dos pixels externos).
    A altura sem antena só vale até a etapa 4; na 5 o render tem antena (ver detail_dimensions)."""
    d = BP["lado"]
    y0, y1, z0, z1 = extents(alpha, P, 1, 2)
    rows = [
        row("lado", "frente do carro Y", max(d["Y"]), y1),
        row("lado", "traseira do carro Y", min(d["Y"]), y0),
        row("lado", "comprimento", max(d["Y"]) - min(d["Y"]), y1 - y0, nota="ficha: 4.364 mm"),
    ]
    if etapa < 5:
        rows.append(row("lado", "altura", max(d["z_topo"]), z1, nota="ficha: 1.516 mm; sem antena"))
    return rows


def top_dimensions(alpha, P):
    """Largura máxima sem retrovisores: modelo (render de topo) contra a meia largura do blueprint."""
    _, _, x0, x1 = extents(alpha, P, 1, 0)
    return [row("topo", "largura máxima sem retrovisores", 2 * max(BP["topo"]["meia_largura"]), x1 - x0,
                nota="cota: 1.724 mm; ficha: 1.726 mm; o pico do desenho fica em Y = -18 mm")]


def front_dimensions(alpha, P):
    """Largura e altura na vista frontal: modelo contra a máscara frontal limpa (sem antena e retrovisores)."""
    m = bp_mask("frente", 4)
    ys, xs = np.nonzero(m)
    s = BP["escalas_mm_por_px"]
    x0, x1, _, z1 = extents(alpha, P, 0, 2)
    return [
        row("frente", "largura máxima sem retrovisores", (xs.max() - xs.min()) * s["largura"], x1 - x0,
            nota="cota: 1.724 mm; ficha: 1.726 mm"),
        row("frente", "altura sem antena", (BP["ancoras_px"]["y_solo"] - ys.min()) * s["altura"], z1,
            nota="ficha: 1.511 mm"),
    ]


def detail_dimensions(renders, P):
    """Etapa 5: medidas com retrovisores e antena, contra as máscaras completas."""
    s, an = BP["escalas_mm_por_px"], BP["ancoras_px"]
    rows = []
    ys, _ = np.nonzero(bp_mask("lado", 5))
    rows.append(row("lado", "altura com antena", (an["y_solo"] - ys.min()) * s["altura"],
                    extents(renders["lado"][..., 3], P["lado"], 1, 2)[3]))
    ys, _ = np.nonzero(bp_mask("topo", 5))
    _, _, x0, x1 = extents(renders["topo"][..., 3], P["topo"], 1, 0)
    rows.append(row("topo", "largura com retrovisores", (ys.max() - ys.min()) * s["largura"], x1 - x0))
    _, xs = np.nonzero(bp_mask("frente", 5))
    x0, x1, _, _ = extents(renders["frente"][..., 3], P["frente"], 0, 2)
    rows.append(row("frente", "largura com retrovisores", (xs.max() - xs.min()) * s["largura"], x1 - x0))
    return rows


def zone_pass(sc, outdir):
    """Etapa 5: zonas de material. Um render por vista, com luz plana e cor de objeto: cada zona na sua cor
    (ZONA_COR), o resto do modelo preto, só para ocultar. Cada zona do blueprint (blueprint.json, "zonas") é
    comparada, na vista em que foi desenhada, com os pixels da sua cor: distância entre contornos nos dois
    sentidos, como nas silhuetas. Inclui as zonas vistas de outra vista que não a de origem (topo)."""
    shading = sc.display.shading
    antes = (shading.light, shading.color_type, sc.display.render_aa)
    # sem antisserrilhado: cada pixel tem a cor de um só objeto, no centro do pixel. Com 8 amostras, um pixel de
    # borda entre farol, grade e fundo deu (0,37; 0,51; 0,35) e passou por vidro (V7-08)
    shading.light, shading.color_type, sc.display.render_aa = "FLAT", "OBJECT", "OFF"
    cores = {}
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            cores[ob.name] = tuple(ob.color)
            ob.color = (*ZONA_COR[ob["zona"]], 1.0) if "zona" in ob else (0.0, 0.0, 0.0, 1.0)
    rows = []
    try:
        for vista in ("frente", "lado", "topo", "traseira"):
            zonas = [z for z in BP["zonas"] if z["vista"] == vista]
            v = VIEWS.get(vista, VIEW_TRASEIRA)
            img = render_view(sc, "zonas %s" % vista, v, os.path.join(outdir, "zonas-render-%s.png" % vista))
            P = pixel_world(v, img.shape[:2])
            out = np.ones(img.shape, np.float32)
            out[img[..., 3] > 0.5, :3] = 0.82
            bx, by = world_to_bp(vista, P)
            for z in zonas:
                cor = np.array(ZONA_COR[z["zona"]], np.float32)
                m_mod = (img[..., 3] > 0.5) & (np.abs(img[..., :3] - cor).max(-1) < 0.5)
                m_bp = np.load(os.path.join(HERE, z["mascara"]))
                out[m_mod, :3] = 0.5 + 0.5 * cor
                msk, inside = sample(m_bp, bx, by)
                out[thick(outline(msk & inside), 1), :3] = (0.85, 0.1, 0.1)
                origem = "projetada desta vista" if "contornos_mm" in z else "projetada de outra vista"
                if not m_mod.any():
                    rows.append(row(vista, "zona %s · ausente no modelo" % z["zona"], None, None, nota=origem, d_mm=1e4))
                    continue
                st = contour_stats(vista, v, m_mod, P, m_bp)
                nomes = {"lado": ("Y", "Z"), "topo": ("Y", "X")}.get(vista, ("X", "Z"))
                for k, rotulo in (("blueprint_para_modelo", "do blueprint ao modelo"),
                                  ("modelo_para_blueprint", "do modelo ao blueprint")):
                    s = st[k]
                    nota = ("%s; em %s=%d, %s=%d mm; p95 %.1f mm, %d pontos" % (
                        origem, nomes[0], s["local_mm"][0], nomes[1], s["local_mm"][1], s["p95_mm"], s["pontos"])).replace(".", ",")
                    rows.append(row(vista, "zona %s (%s) · maior desvio %s" % (z["zona"], z["material"], rotulo),
                                    None, None, nota=nota, d_mm=s["max_mm"]))
            imgutil.save(os.path.join(outdir, "contorno-zonas-%s.png" % vista), out)
    finally:
        shading.light, shading.color_type, sc.display.render_aa = antes
        for ob in bpy.data.objects:
            if ob.name in cores:
                ob.color = cores[ob.name]
    return rows


# ----------------------------------------------------------------------------- imagens

def overlays(vista, rgba, P, rodas, etapa, outdir, localdir):
    bp_img = imgutil.load(os.path.join(HERE, "..", "referencias", "blueprints", BP["fonte"]["arquivo"]))
    bx, by = world_to_bp(vista, P)
    col, inside = sample(bp_img, bx, by)
    msk, _ = sample(bp_mask(vista, etapa), bx, by)
    msk = msk & inside
    a = rgba[..., 3:4]
    model = rgba[..., 3] > 0.5
    # repositório: render do modelo + contorno derivado do blueprint (sem pixels de terceiros)
    out = np.ones(rgba.shape, np.float32)
    out[..., :3] = rgba[..., :3] * a + (1 - a) * 1.0
    out[excluded(vista, P, rodas), :3] *= 0.82
    out[thick(outline(msk), 1), :3] = (0.85, 0.1, 0.1)
    imgutil.save(os.path.join(outdir, "contorno-%s.png" % vista), out)
    # local: render semitransparente sobre a imagem do blueprint
    loc = np.ones(rgba.shape, np.float32)
    loc[..., :3] = np.where(inside[..., None], col[..., :3], 1.0)
    tint = np.array([1.0, 0.45, 0.0], np.float32)
    loc[model, :3] = loc[model, :3] * 0.45 + tint * 0.55
    loc[thick(outline(model), 0), :3] = (0.0, 0.2, 0.9)
    imgutil.save(os.path.join(localdir, "sobreposicao-%s.png" % vista), loc)


def markdown(rows):
    lines = ["| Vista | Item | Blueprint (mm) | Modelo (mm) | Diferença (cm) | Situação |", "|---|---|---:|---:|---:|---|"]
    f = lambda v: "—" if v is None else ("%.1f" % v).replace(".", ",")
    g = lambda v: "—" if v is None else ("%+.1f" % v).replace(".", ",")
    for r in rows:
        if not r["escopo"]:
            st = r["situacao"] or "fora do escopo"
        else:
            st = "ok" if r["ok"] else "**ACIMA DE 2 cm**"
        item = r["item"] + (" (%s)" % r["nota"] if r["nota"] else "")
        lines.append("| %s | %s | %s | %s | %s | %s |" % (r["vista"], item, f(r["blueprint_mm"]), f(r["modelo_mm"]),
                                                       g(r["diferenca_cm"]), st))
    return "\n".join(lines)


def set_wheels_only(on):
    """Esconde do render tudo o que não está na coleção Rodas (ou mostra de novo)."""
    rodas = bpy.data.collections.get("Rodas")
    keep = set(rodas.all_objects) if rodas else set()
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob not in keep:
            ob.hide_render = on


def run(etapa, outdir, localdir):
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(localdir, exist_ok=True)
    sc = bpy.context.scene
    setup_render(sc)
    # 1) só as rodas: medidas da etapa 1, que valem em todas as etapas
    set_wheels_only(True)
    rodas, P = {}, {}
    for name in ("lado", "frente"):
        rodas[name] = render_view(sc, name, VIEWS[name], os.path.join(localdir, "rodas-%s.png" % name))
        P[name] = pixel_world(VIEWS[name], rodas[name].shape[:2])
    set_wheels_only(False)
    rows, rodas_mod = compare_stage1(rodas, P)
    # 2) modelo completo: renders das três vistas e silhuetas
    renders = {}
    for name, v in VIEWS.items():
        renders[name] = render_view(sc, name, v, os.path.join(outdir, "render-%s.png" % name))
        P[name] = pixel_world(v, renders[name].shape[:2])
        overlays(name, renders[name], P[name], rodas_mod, etapa, outdir, localdir)
    if etapa >= 2:
        rows += side_dimensions(renders["lado"][..., 3], P["lado"], etapa)
    # medidas sem retrovisores e sem antena: só até a etapa 4, antes de o modelo ganhar esses detalhes
    if 3 <= etapa < 5:
        rows += top_dimensions(renders["topo"][..., 3], P["topo"])
    if 4 <= etapa < 5:
        rows += front_dimensions(renders["frente"][..., 3], P["frente"])
    if etapa >= 5:
        rows += detail_dimensions(renders, P)
    if etapa >= 2:
        for name in ("lado", "topo", "frente"):
            rows += contour_rows(name, compare_contour(name, renders[name][..., 3], P[name], rodas_mod, etapa), etapa)
    if etapa >= 5 and "zonas" in BP:
        rows += zone_pass(sc, outdir)
    in_scope = [r for r in rows if r["escopo"] and r["diferenca_cm"] is not None]
    worst = max(in_scope, key=lambda r: abs(r["diferenca_cm"]))
    passed = all(r["ok"] for r in in_scope)
    rep = {"etapa": etapa, "tolerancia_cm": TOL_MM / 10, "aprovada": bool(passed),
           "maior_diferenca": {"item": worst["item"], "vista": worst["vista"], "cm": worst["diferenca_cm"]},
           "resolucao_render_mm_por_px": MM_PX, "regra_rodas": "D-02 (a)", "itens": rows}
    with open(os.path.join(outdir, "relatorio.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, ensure_ascii=False)
    md = markdown(rows)
    with open(os.path.join(outdir, "relatorio.md"), "w", encoding="utf-8") as f:
        f.write(md + "\n")
    print(md)
    print("ETAPA %d: %s; maior diferença %.2f cm (%s, %s)" % (etapa, "APROVADA" if passed else "REPROVADA",
                                                              worst["diferenca_cm"], worst["vista"], worst["item"]))
    return rep
