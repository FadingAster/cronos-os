"""Mede o casco do Cronos v7 contra as linhas da cabine do blueprint (decisão D-03 (a), primeiro passo).

Uso (Blender em segundo plano, nesta pasta, depois de cronos_v7.py --etapa 5):
  blender.exe -b --factory-startup --python medir_cabine.py

Cada linha da cabine sai de duas vistas do desenho, pelas máscaras das zonas (blueprint.py, local/blueprint):
  vidro lateral   topo dá X da borda interna e externa da faixa; lado dá Z do topo e da base da janela, na mesma
                  coluna (as duas vistas têm a mesma escala e a mesma âncora em Y). Interpretação (HIPÓTESE): a
                  borda interna da faixa no topo é a borda de cima do vidro, e a externa é a linha de cintura.
  para-brisa      frente dá Z da base e do topo em cada X; topo dá Y da base (frente) e do topo em cada X.
  vigia           traseira dá Z da base e do topo em cada X; topo dá Y da base (trás) e do topo em cada X.
O casco é medido por raios na carroceria (com o Mirror) a partir de fora: em X para o vidro lateral, em Y para o
para-brisa e a vigia. Desvio = casco menos desenho, em mm: positivo = casco para fora (mais largo, mais à frente
no para-brisa, mais atrás na vigia). Saída: etapa-5/medicao-cabine.json e .md.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
BP = json.load(open(os.path.join(HERE, "blueprint.json"), encoding="utf-8"))
S, AN = BP["escalas_mm_por_px"], BP["ancoras_px"]
sL, sW, sH = S["comprimento"], S["largura"], S["altura"]
Y_FA = 2521.0 / 2


def mask(vista, zona):
    z = next(z for z in BP["zonas"] if z["vista"] == vista and z["zona"] == zona)
    return np.load(os.path.join(HERE, z["mascara"]))


def Yside(c):
    return Y_FA - (np.asarray(c, float) - AN["x_eixo_dianteiro_lado"]) * sL


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "cronos-v7.blend"))
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(bpy.data.objects["Carroceria X+"], dg)

    def hit(o, d, eixo):
        h = tree.ray_cast(Vector(o) / 1000.0, Vector(d))[0]
        return None if h is None else h[eixo] * 1000.0

    linhas = {}
    # --- vidro lateral: colunas comuns ao topo (metade X+, linhas acima do centro) e ao lado ---
    mt, ml = mask("topo", "janelas"), mask("lado", "janelas")
    yc = AN["y_centro_topo"]
    cint, topo = [], []
    for c in range(mt.shape[1]):
        rt = np.nonzero(mt[:int(yc), c])[0]
        rl = np.nonzero(ml[:, c])[0]
        if rt.size < 2 or rl.size < 2:
            continue
        Y = float(Yside(c))
        x_out, x_in = (yc - rt.min()) * sW, (yc - rt.max()) * sW
        z_t, z_b = (AN["y_solo"] - rl.min()) * sH, (AN["y_solo"] - rl.max()) * sH
        for lista, x_bp, z in ((cint, x_out, z_b), (topo, x_in, z_t)):
            xh = hit((3000.0, Y, z), (-1, 0, 0), 0)
            if xh is not None:
                lista.append({"Y": round(Y, 1), "Z": round(z, 1), "X_desenho": round(x_bp, 1), "X_casco": round(xh, 1),
                              "desvio": round(xh - x_bp, 1)})
    linhas["vidro lateral · linha de cintura (base)"] = cint
    linhas["vidro lateral · borda de cima"] = topo

    # --- para-brisa e vigia: para cada linha X+ do topo, Z da vista frontal ou traseira interpolado em X ---
    for nome, vista, xc, sinal, oy, dy in (("para-brisa", "frente", AN["x_centro_frente"], -1, 5000.0, -1),
                                           ("vigia", "traseira", AN["x_centro_traseira"], 1, -5000.0, 1)):
        mv, mtp = mask(vista, "parabrisa" if nome == "para-brisa" else "vigia"), mask("topo", "parabrisa" if nome == "para-brisa" else "vigia")
        yg = AN["y_solo"] if vista == "frente" else AN["y_solo_traseira"]
        Xs, zb, zt = [], [], []
        for c in range(mv.shape[1]):
            r = np.nonzero(mv[:, c])[0]
            X = sinal * (c - xc) * sW
            if r.size and X >= 0:
                Xs.append(X); zb.append((yg - r.max()) * sH); zt.append((yg - r.min()) * sH)
        o = np.argsort(Xs)
        Xs, zb, zt = np.array(Xs)[o], np.array(zb)[o], np.array(zt)[o]
        base, cima = [], []
        for r in range(int(yc) + 1):
            cs = np.nonzero(mtp[r])[0]
            X = (yc - r) * sW
            if cs.size < 2 or X > Xs.max() or X < 0:
                continue
            Yf, Yb = float(Yside(cs.min())), float(Yside(cs.max()))  # maior e menor Y da zona nesta linha
            # base do para-brisa: Y maior (frente); base da vigia: Y menor (trás)
            y_base, y_cima = (Yf, Yb) if nome == "para-brisa" else (Yb, Yf)
            for lista, y_bp, z in ((base, y_base, np.interp(X, Xs, zb)), (cima, y_cima, np.interp(X, Xs, zt))):
                yh = hit((X, oy, z), (0, dy, 0), 1)
                if yh is not None:
                    d = (yh - y_bp) * (1 if nome == "para-brisa" else -1)
                    lista.append({"X": round(X, 1), "Z": round(float(z), 1), "Y_desenho": round(y_bp, 1),
                                  "Y_casco": round(yh, 1), "desvio": round(d, 1)})
        linhas["%s · base" % nome] = base
        linhas["%s · borda de cima" % nome] = cima

    resumo = {}
    for k, v in linhas.items():
        d = np.array([p["desvio"] for p in v])
        i = int(np.argmax(np.abs(d)))
        resumo[k] = {"estacoes": len(v), "media_mm": round(float(d.mean()), 1), "min_mm": round(float(d.min()), 1),
                     "max_mm": round(float(d.max()), 1), "pior": v[i]}
    out = os.path.join(HERE, "etapa-5")
    with open(os.path.join(out, "medicao-cabine.json"), "w", encoding="utf-8") as f:
        json.dump({"resumo": resumo, "linhas": linhas}, f, indent=1, ensure_ascii=False)
    f_ = lambda x: ("%+.1f" % (x / 10)).replace(".", ",")
    md = ["| Linha | Estações | Média (cm) | Mín. (cm) | Máx. (cm) | Pior ponto |", "|---|---:|---:|---:|---:|---|"]
    for k, r in resumo.items():
        p = r["pior"]
        onde = ", ".join("%s = %s" % (a, ("%.0f" % p[a])) for a in ("X", "Y", "Z") if a in p)
        md.append("| %s | %d | %s | %s | %s | %s |" % (k, r["estacoes"], f_(r["media_mm"]), f_(r["min_mm"]), f_(r["max_mm"]), onde))
    with open(os.path.join(out, "medicao-cabine.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


main()
