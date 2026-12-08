"""Calibra o blueprint the-blueprints.com do Cronos Drive Plus (2023) e extrai as silhuetas.

Uso (Blender em segundo plano):
  blender.exe -b --factory-startup --python blueprint.py -- <imagem.jpg> <pasta_saida>

Saídas: blueprint.json (escalas, âncoras e perfis em mm) e máscaras PNG derivadas.
A imagem do blueprint pertence a terceiros e fica fora do controle de versão.
"""
import sys, os, json
from collections import deque
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imgutil

INK_LUM = 0.80   # a marca d'água sobre fundo branco tem luminância mínima 0,827
INK_SAT = 0.25   # lanternas e faróis vermelhos

# Caixas das vistas na imagem de 1280 x 906 px (x0, y0, x1, y1), excluindo as linhas de cota.
BOXES = {
    "lado": (85, 25, 866, 334),
    "frente": (880, 60, 1234, 340),
    "topo": (95, 448, 872, 812),
    "traseira": (880, 448, 1234, 760),
}


def flood_background(ink):
    """Marca o fundo conectado à borda da caixa (vizinhança 4) sem atravessar tinta."""
    h, w = ink.shape
    bg = np.zeros_like(ink, dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not ink[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if not ink[y, x] and not bg[y, x]:
                bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= yy < h and 0 <= xx < w and not bg[yy, xx] and not ink[yy, xx]:
                bg[yy, xx] = True; q.append((yy, xx))
    return bg


def erode(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out &= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def dilate(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def largest_component(m):
    h, w = m.shape
    lab = np.zeros((h, w), dtype=np.int32)
    best, best_n, cur = 0, 0, 0
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        cur += 1
        n = 0
        q = deque([(y0, x0)]); lab[y0, x0] = cur
        while q:
            y, x = q.popleft(); n += 1
            for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = cur; q.append((yy, xx))
        if n > best_n:
            best, best_n = cur, n
    return lab == best


def dimension_h(L, y0, y1, x0, x1):
    """Linha de cota horizontal: devolve (linha, x_ini, x_fim) das pontas das setas em px,
    com subpixel pela travessia de meia intensidade."""
    best = None
    for y in range(y0, y1):
        n = int((L[y, x0:x1] < INK_LUM).sum())
        if best is None or n > best[1]:
            best = (y, n)
    y = best[0]
    # perfil mínimo nas linhas da seta (+-3 px) para capturar as pontas
    prof = L[y - 3:y + 4, x0:x1].min(axis=0)
    dark = np.nonzero(prof < 0.55)[0]
    i0, i1 = dark.min(), dark.max()
    def cross(i, step):
        # caminha para fora até a intensidade passar de 0.5*(1+min)
        lo = prof[i]
        thr = 0.5 * (1.0 + lo)
        j = i
        while 0 < j < len(prof) - 1 and prof[j + step] < thr:
            j += step
        a, b = prof[j], prof[j + step]
        t = (thr - a) / (b - a) if b != a else 0.5
        return j + step * t
    return y, x0 + cross(i0, -1), x0 + cross(i1, +1)


def dimension_v(L, x0, x1, y_lo, y_hi):
    best = None
    for x in range(x0, x1):
        n = int((L[y_lo:y_hi, x] < INK_LUM).sum())
        if best is None or n > best[1]:
            best = (x, n)
    x = best[0]
    prof = L[y_lo:y_hi, x - 3:x + 4].min(axis=1)
    # maior corrida contínua de cinza (linha de cota), para ignorar ícones acima
    g = prof < INK_LUM
    runs, s = [], None
    for i, v in enumerate(g):
        if v and s is None: s = i
        if not v and s is not None: runs.append((s, i - 1)); s = None
    if s is not None: runs.append((s, len(g) - 1))
    s, e = max(runs, key=lambda r: r[1] - r[0])
    def cross(i, step):
        thr = 0.5 * (1.0 + prof[i])
        j = i
        while 0 < j < len(prof) - 1 and prof[j + step] < thr:
            j += step
        a, b = prof[j], prof[j + step]
        t = (thr - a) / (b - a) if b != a else 0.5
        return j + step * t
    return x, y_lo + cross(s, -1), y_lo + cross(e, +1)


def components(m, min_area=1):
    """Rotula componentes conectados (vizinhança 8). Devolve lista de (máscara_bool, bbox, área)."""
    h, w = m.shape
    lab = np.zeros((h, w), dtype=np.int32)
    comps, cur = [], 0
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        cur += 1
        pts = []
        q = deque([(y0, x0)]); lab[y0, x0] = cur
        while q:
            y, x = q.popleft(); pts.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = cur; q.append((yy, xx))
        if len(pts) >= min_area:
            ys = [p[0] for p in pts]; xs = [p[1] for p in pts]
            comps.append((cur, (min(xs), min(ys), max(xs), max(ys)), len(pts)))
    return lab, comps


def silhouette(a, L, sat, box, open_r=1, thr=INK_LUM, close_r=0):
    x0, y0, x1, y1 = box
    ink = (L[y0:y1, x0:x1] < thr) | (sat[y0:y1, x0:x1] > INK_SAT)
    if close_r:
        ink = erode(dilate(ink, close_r), close_r) | ink
    bg = flood_background(ink)
    sil = ~bg
    # abertura remove traços de 1-2 px (antena, linhas de chamada), depois maior componente
    if open_r:
        sil = dilate(erode(sil, open_r), open_r) & sil
    sil = largest_component(sil)
    full = np.zeros(L.shape, dtype=bool)
    full[y0:y1, x0:x1] = sil
    return full




def circle_fit(pts):
    """Ajuste algébrico de círculo (Kasa) com rejeição iterativa de pontos a mais de 1,2 px."""
    p = np.asarray(pts, dtype=np.float64)
    keep = np.ones(len(p), dtype=bool)
    for _ in range(6):
        x, y = p[keep, 0], p[keep, 1]
        A = np.column_stack([x, y, np.ones_like(x)])
        b = -(x * x + y * y)
        D, E, F = np.linalg.lstsq(A, b, rcond=None)[0]
        cx, cy = -D / 2, -E / 2
        r = np.sqrt(cx * cx + cy * cy - F)
        res = np.abs(np.hypot(p[:, 0] - cx, p[:, 1] - cy) - r)
        new = res < 1.2
        if new.sum() < 10 or (new == keep).all():
            keep = new if new.sum() >= 10 else keep
            break
        keep = new
    res = np.hypot(p[keep, 0] - cx, p[keep, 1] - cy) - r
    return float(cx), float(cy), float(r), int(keep.sum()), float(np.sqrt(np.mean(res ** 2)))


def subpixel_edge(prof, i_in, step):
    """Travessia de meia intensidade entre o pixel interno i_in e o fundo, no sentido step."""
    lo = prof[i_in]
    thr = 0.5 * (lo + 1.0)
    j = i_in
    while 0 <= j + step < len(prof) and prof[j + step] < thr:
        j += step
    if not (0 <= j + step < len(prof)):
        return float(j)
    a, b = prof[j], prof[j + step]
    t = (thr - a) / (b - a) if b != a else 0.5
    return j + step * t


def tire_side(L, sat, x_guess, y_ground):
    """Pneu na vista lateral: pontos da borda inferior (fronteira com o fundo branco) e ajuste de círculo."""
    x0, x1, y0, y1 = int(x_guess - 80), int(x_guess + 80), 180, int(y_ground) + 3
    sub = L[y0:y1, x0:x1]
    tire = (sub > 0.30) & (sub < 0.50) & (sat[y0:y1, x0:x1] < 0.12)
    pts = []
    # linhas abaixo do centro provável: extremos esquerdo e direito do pneu
    for yy in range(int(y_ground - 34), int(y_ground) + 1):
        row = tire[yy - y0]
        xs = np.nonzero(row)[0]
        if xs.size < 4:
            continue
        prof = sub[yy - y0]
        pts.append((x0 + subpixel_edge(prof, xs.min(), -1), yy))
        pts.append((x0 + subpixel_edge(prof, xs.max(), +1), yy))
    # colunas: extremo inferior
    for xx in range(x0, x1):
        col = tire[:, xx - x0]
        ys = np.nonzero(col)[0]
        if ys.size < 4 or y0 + ys.max() < y_ground - 30:
            continue
        prof = sub[:, xx - x0]
        pts.append((xx, y0 + subpixel_edge(prof, ys.max(), +1)))
    return circle_fit(pts)


def tires_front(L, x_ranges, rows):
    out = []
    for xa, xb in x_ranges:
        lefts, rights = [], []
        for yy in rows:
            prof = L[yy, xa:xb]
            xs = np.nonzero(prof < 0.6)[0]
            if xs.size < 5:
                continue
            lefts.append(xa + subpixel_edge(prof, xs.min(), -1))
            rights.append(xa + subpixel_edge(prof, xs.max(), +1))
        out.append((float(np.median(lefts)), float(np.median(rights)), len(lefts)))
    return out


def bilinear(img, x, y):
    h, w = img.shape
    x0 = np.clip(np.floor(x).astype(int), 0, w - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, h - 2)
    fx, fy = x - x0, y - y0
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy)
            + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)


def arch_side(L, cx, cy, r):
    """Lábio da caixa de roda no perfil. Em raios a partir do centro do pneu desenhado, pela metade de cima,
    a primeira passagem para claro (L > 0,75 por 1 px seguido) depois do pneu e da caixa escura. Círculo
    ajustado com rejeição (circle_fit). Devolve o ajuste e o número de raios com passagem."""
    pts = []
    rs = np.arange(0.97 * r, r + 45, 0.25)
    for phi in np.radians(np.arange(4, 177, 2)):
        xs, ys = cx + rs * np.cos(phi), cy - rs * np.sin(phi)
        run = np.convolve((bilinear(L, xs, ys) > 0.75).astype(int), np.ones(5, int), "valid") == 5
        if run.any() and np.argmax(run) > 0:
            k = int(np.argmax(run))
            pts.append((xs[k], ys[k]))
    return circle_fit(pts), len(pts)


def trace_outer(m):
    """Contorno externo ordenado (Moore, vizinhança de 8) pelos centros dos pixels de borda: lista de (linha, coluna)."""
    H, W = m.shape
    ys, xs = np.nonzero(m)
    k = np.lexsort((xs, ys))[0]
    start = cur = (int(ys[k]), int(xs[k]))
    dirs = [(0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1)]  # O, NO, N, NE, L, SE, S, SO
    back, path = 0, [start]  # a oeste do primeiro pixel (ordem de varredura) só há fundo
    while True:
        for j in range(1, 9):
            d = (back + j) % 8
            ny, nx = cur[0] + dirs[d][0], cur[1] + dirs[d][1]
            if 0 <= ny < H and 0 <= nx < W and m[ny, nx]:
                py, px = cur[0] + dirs[(d - 1) % 8][0], cur[1] + dirs[(d - 1) % 8][1]
                back = dirs.index((py - ny, px - nx))
                cur = (ny, nx)
                break
        else:
            break  # pixel isolado
        if cur == start:
            break
        path.append(cur)
    return path


# ----------------------------------------------------------------------------- zonas de material (etapa 5)
# A marca d'água escurece o fundo branco no máximo até L = 0,827 e clareia ou dessatura a tinta que cruza. Por
# isso nenhum critério usa a faixa de cinza claro: tinta é L < 0,60, escuro é L < 0,30 e vermelho é saturação
# alta com R dominante. Nas vistas simétricas (frente, traseira, topo), a imagem é combinada com o próprio
# espelho (L mínima, saturação e excesso de vermelho máximos): o carro é simétrico; a marca d'água, em diagonal,
# não, e a tinta que ela clareia de um lado volta pelo outro. Sementes em px da imagem, no X+, escolhidas no
# mapa de células de cada vista (componentes de não tinta).
ZONA_TINTA = 0.60
ZONA_ESCURO = 0.30
ZONAS = [
    # vista, zona, material, método, sementes (x, y), projetada no modelo
    ("frente", "parabrisa", "Vidro", "celula", [(1040, 120)], True),
    ("frente", "grade", "Grade", "escuro", [(1000, 214), (1000, 270)], True),
    ("frente", "farol", "Farol", "farol", [(934, 209)], True),
    ("lado", "janelas", "Vidro", "celula", [(419, 122), (543, 114), (634, 116)], True),
    ("lado", "lanterna", "Lanterna", "vermelho", [], True),
    ("traseira", "vigia", "Vidro", "celula", [(1040, 520)], True),
    ("traseira", "lanterna", "Lanterna", "vermelho", [], True),
    ("topo", "parabrisa", "Vidro", "celula", [(330, 628)], False),
    ("topo", "vigia", "Vidro", "celula", [(720, 628)], False),
    ("topo", "janelas", "Vidro", "celula", [(486, 509), (536, 514), (657, 515)], False),
    ("topo", "lanterna", "Lanterna", "vermelho", [], False),
    ("topo", "farol", "Farol", "farol", [(150, 518)], False),
]
# caixa local do farol X+ por vista. Frente: as bordas passam pela carroceria, pelo para-choque e pela grade. Topo
# (pedido do proprietário, 08/12/2026): faixa hachurada do farol no canto dianteiro, de X = 488 a 772 mm; a borda
# direita corta as linhas finas do capô, que a abertura de raio 1 tira.
FAROL_CAIXA = {"frente": (905, 165, 1000, 226), "topo": (118, 482, 213, 556)}


def closing(m, r):
    return erode(dilate(m, r), r) | m


def opening(m, r):
    return dilate(erode(m, r), r) & m


def flood_seeds(free, seeds):
    """Região 4-conexa de free que contém as sementes (x, y)."""
    h, w = free.shape
    reg = np.zeros_like(free)
    q = deque()
    for x, y in seeds:
        assert free[y, x], "semente (%d, %d) fora da região livre" % (x, y)
        if not reg[y, x]:
            reg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for yy, xx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= yy < h and 0 <= xx < w and free[yy, xx] and not reg[yy, xx]:
                reg[yy, xx] = True; q.append((yy, xx))
    return reg


def fill_holes(m):
    ys, xs = np.nonzero(m)
    y0, y1 = max(ys.min() - 1, 0), min(ys.max() + 2, m.shape[0])
    x0, x1 = max(xs.min() - 1, 0), min(xs.max() + 2, m.shape[1])
    out = m.copy()
    out[y0:y1, x0:x1] |= ~flood_background(m[y0:y1, x0:x1])
    return out


def mirror_index(vista, an, shape):
    """Índices do espelho no eixo de simetria da vista: (eixo da matriz, índice de origem), ou None (lateral)."""
    if vista == "lado":
        return None
    eixo, c2 = {"frente": (1, 2 * an["x_centro_frente"]), "traseira": (1, 2 * an["x_centro_traseira"]),
                "topo": (0, 2 * an["y_centro_topo"])}[vista]
    return eixo, np.clip(int(round(c2)) - np.arange(shape[eixo]), 0, shape[eixo] - 1)


def mirrored(img, mi):
    eixo, src = mi
    return img[:, src] if eixo == 1 else img[src, :]


def zone_masks(a, L, an):
    """Máscaras das zonas de material (imagem inteira, as duas metades nas vistas simétricas)."""
    sat = a[..., :3].max(-1) - a[..., :3].min(-1)
    redx = a[..., 0] - a[..., 1]
    out = {}
    for vista, zona, mat, metodo, sementes, _ in ZONAS:
        x0, y0, x1, y1 = BOXES[vista]
        inbox = np.zeros(L.shape, bool); inbox[y0:y1, x0:x1] = True
        mi = mirror_index(vista, an, L.shape)
        Ls, Ss, Rs = (L, sat, redx) if mi is None else (
            np.minimum(L, mirrored(L, mi)), np.maximum(sat, mirrored(sat, mi)), np.maximum(redx, mirrored(redx, mi)))
        if metodo == "celula":
            reg = flood_seeds(~closing(Ls < ZONA_TINTA, 1) & inbox, sementes)
            ys, xs = np.nonzero(reg)
            assert xs.min() > x0 and xs.max() < x1 - 1 and ys.min() > y0 and ys.max() < y1 - 1, \
                "%s/%s vazou até a borda da vista" % (vista, zona)
        elif metodo == "escuro":
            reg = flood_seeds(opening(closing(Ls < ZONA_ESCURO, 2), 2) & inbox, sementes)
        elif metodo == "farol":
            fx0, fy0, fx1, fy1 = FAROL_CAIXA[vista]
            ink = closing(Ls < ZONA_TINTA, 1)
            cand = np.zeros(L.shape, bool)
            cand[fy0:fy1, fx0:fx1] = ~flood_background(ink[fy0:fy1, fx0:fx1])
            if (vista, "grade") in out:
                cand &= ~dilate(out[(vista, "grade")], 1)
            reg = flood_seeds(opening(cand, 1), sementes)
        elif metodo == "vermelho":
            red = closing((Ss > 0.30) & (Rs > 0.15) & inbox, 1)
            lab, comps = components(red, min_area=6)
            reg = np.isin(lab, [c[0] for c in comps])
        reg = fill_holes(reg)
        if mi is not None:
            reg |= mirrored(reg, mi)
        out[(vista, zona)] = reg
    return out


def zone_contours(reg, vista, an, conv):
    """Contornos (mm, no plano da vista) dos componentes da metade X+ da zona, para projetar no modelo. Na frente e
    na traseira a zona é cortada no eixo de simetria e os pontos da coluna do corte vão para X = 0 (Mirror)."""
    half = reg.copy()
    cols = np.arange(reg.shape[1])[None, :]
    if vista == "frente":
        corte = int(np.floor(an["x_centro_frente"])); half &= cols <= corte
    elif vista == "traseira":
        corte = int(np.ceil(an["x_centro_traseira"])); half &= cols >= corte
    lab, comps = components(half, min_area=9)
    out = []
    for cid, (bx0, by0, bx1, by1), n in comps:
        # traçado na máscara ampliada 2x: partes de 1 px de largura viram faixas de 2 px e o polígono pelos
        # centros não degenera (a abertura de 1 px usada antes apagava a ponta do refletor lateral, V7-07).
        # Contato só pela diagonal vira contato pela aresta, para o traçado não passar duas vezes no mesmo ponto.
        sub = lab[by0 - 1:by1 + 2, bx0 - 1:bx1 + 2] == cid
        up = np.repeat(np.repeat(sub, 2, 0), 2, 1)
        d1 = up[:-1, :-1] & up[1:, 1:] & ~up[:-1, 1:] & ~up[1:, :-1]
        d2 = up[:-1, 1:] & up[1:, :-1] & ~up[:-1, :-1] & ~up[1:, 1:]
        up[:-1, 1:] |= d1
        up[:-1, :-1] |= d2
        p = np.array(trace_outer(up), dtype=np.float64)
        area = 0.5 * abs(np.dot(p[:, 1], np.roll(p[:, 0], -1)) - np.dot(p[:, 0], np.roll(p[:, 1], -1)))
        assert abs(area - (up.sum() - len(p) / 2 - 1)) < 0.01 * up.sum() + 3, "contorno da zona incompleto"
        rr = by0 - 1 + (p[:, 0] + 0.5) / 2 - 0.5  # centro do pixel ampliado em px da imagem
        cc = bx0 - 1 + (p[:, 1] + 0.5) / 2 - 0.5
        a_, b_ = conv(cc, rr)
        if vista == "frente":
            a_ = np.where(cc >= corte, 0.0, a_)
        elif vista == "traseira":
            a_ = np.where(cc <= corte, 0.0, a_)
        out.append(np.round(np.column_stack([a_, b_]), 1).tolist())
    return out


def cabin_lines(zm, an, Yside, Zof, sW):
    """Linhas da cabine (D-03): cada uma sai de duas vistas, pelas máscaras das zonas, em mm.

    vidro lateral: na mesma coluna (topo e lado têm a mesma âncora e escala em Y), o topo dá X da borda externa da
      faixa (cintura) e da interna (borda de cima do vidro), e o lado dá Z da base e do topo da janela. Que a borda
      interna do topo seja a de cima do vidro é interpretação (HIPÓTESE). Só colunas internas: janela com pelo
      menos 85% da sua altura máxima no lado e faixa com pelo menos 60% da sua largura máxima no topo. Ficam fora o
      pé do retrovisor, as pontas afiladas e os vãos das colunas. "base_bruta": base de toda coluna com vidro no
      lado; "todas": borda externa (topo) e base (lado) de toda coluna com vidro nas duas vistas.
    para-brisa e vigia: em cada linha X+ do topo, Y da base e do topo do vidro; Z da base e do topo vem da frente
      (ou traseira) na mesma X, interpolado. Todas as linhas com 2 px ou mais, até a ponta (V7-08: o filtro de 60%
      da largura deixava a ponta do vidro sem recuo)."""
    out = {}
    mt, ml = zm[("topo", "janelas")], zm[("lado", "janelas")]
    yc = an["y_centro_topo"]
    labl, _ = components(ml, min_area=50)
    labt, _ = components(mt & (np.arange(mt.shape[0])[:, None] < yc), min_area=20)
    amostras = []
    for c in range(ml.shape[1]):
        rl, rt = np.nonzero(ml[:, c])[0], np.nonzero(labt[:, c])[0]
        if rl.size < 2 or rt.size < 2:
            continue
        quebra = np.nonzero(np.diff(rl) > 1)[0]  # base do trecho de cima, se a coluna tiver vão (pé do retrovisor)
        amostras.append((c, labl[rl[0], c], labt[rt[0], c], rl.min(), rl.max(), rt.min(), rt.max(),
                         rl[quebra[0]] if quebra.size else rl.max()))
    hmax, wmax = {}, {}
    for c, jl, jt, r0, r1, t0, t1, _ in amostras:
        hmax[jl] = max(hmax.get(jl, 0), r1 - r0 + 1)
        wmax[jt] = max(wmax.get(jt, 0), t1 - t0 + 1)
    lat = {"Y": [], "Z_cintura": [], "X_cintura": [], "Z_borda": [], "X_borda": []}
    for c, jl, jt, r0, r1, t0, t1, _ in amostras:
        if r1 - r0 + 1 < 0.85 * hmax[jl] or t1 - t0 + 1 < 0.6 * wmax[jt]:
            continue
        for k, v in (("Y", Yside(c)), ("Z_cintura", Zof(r1)), ("X_cintura", (yc - t0) * sW),
                     ("Z_borda", Zof(r0)), ("X_borda", (yc - t1) * sW)):
            lat[k].append(round(float(v), 1))
    cs = np.nonzero(ml.any(axis=0))[0]  # base de todas as colunas com vidro no lado, sem filtro (degrau do corte)
    lat["base_bruta"] = {"Y": np.round(Yside(cs), 1).tolist(),
                         "Z": [round(float(Zof(np.nonzero(ml[:, c])[0].max())), 1) for c in cs]}
    # todas as colunas com vidro nas duas vistas, sem filtro: bordas externa e interna no topo (X), base e topo no
    # lado (Z). A base é a do trecho de vidro que chega ao topo: em Y = 463 a 469 mm o lado tem um vão sob o pé do
    # retrovisor (vidro de Z = 1004 a 1032 e acima de 1135 mm), e a borda externa do topo continua a do trecho de cima
    lat["todas"] = {"Y": [round(float(Yside(a[0])), 1) for a in amostras],
                    "Z_base": [round(float(Zof(a[7])), 1) for a in amostras],
                    "X_ext": [round(float((yc - a[5]) * sW), 1) for a in amostras],
                    "Z_topo": [round(float(Zof(a[3])), 1) for a in amostras],
                    "X_int": [round(float((yc - a[6]) * sW), 1) for a in amostras]}
    out["vidro_lateral"] = lat
    for nome, vista, zona in (("parabrisa", "frente", "parabrisa"), ("vigia", "traseira", "vigia")):
        mv, mtp = zm[(vista, zona)], zm[("topo", zona)]
        if vista == "frente":
            X = lambda c: (an["x_centro_frente"] - c) * sW
            Zr = lambda r: Zof(r)
        else:
            X = lambda c: (c - an["x_centro_traseira"]) * sW
            Zr = lambda r: Zof(r, an["y_solo_traseira"])
        xs, zb, zt = [], [], []
        for c in range(mv.shape[1]):
            r = np.nonzero(mv[:, c])[0]
            if r.size and X(c) >= 0:
                xs.append(float(X(c))); zb.append(float(Zr(r.max()))); zt.append(float(Zr(r.min())))
        o = np.argsort(xs)
        xs, zb, zt = np.array(xs)[o], np.array(zb)[o], np.array(zt)[o]
        linhas = []
        for r in range(int(np.floor(yc)) + 1):
            cs = np.nonzero(mtp[r])[0]
            if cs.size >= 2 and 0 <= (yc - r) * sW <= xs.max():
                linhas.append(((yc - r) * sW, cs.min(), cs.max()))
        z = {"X": [], "Y_base": [], "Y_topo": [], "Z_base": [], "Z_topo": []}
        for x, a, b in linhas:
            yf, yb = float(Yside(a)), float(Yside(b))  # maior e menor Y da zona nesta linha
            for k, v in (("X", x), ("Y_base", yf if nome == "parabrisa" else yb), ("Y_topo", yb if nome == "parabrisa" else yf),
                         ("Z_base", np.interp(x, xs, zb)), ("Z_topo", np.interp(x, xs, zt))):
                z[k].append(round(float(v), 1))
        out[nome] = z
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, out_local, out_json = [os.path.abspath(p) for p in argv[:3]]
    os.makedirs(out_local, exist_ok=True)
    a = imgutil.load(src)
    L = imgutil.luminance(a)
    sat = a[..., :3].max(-1) - a[..., :3].min(-1)
    import hashlib
    sha = hashlib.sha256(open(src, "rb").read()).hexdigest()

    dims = {
        "comprimento_4364": dimension_h(L, 350, 366, 80, 880),
        "entre_eixos_2521": dimension_h(L, 335, 345, 200, 740),
        "largura_1724": dimension_h(L, 342, 352, 890, 1230),
        "altura_1516": dimension_v(L, 1236, 1248, 40, 345),
    }
    cotas = {}
    for k, v in dims.items():
        n = float(v[2] - v[1])
        mm = float(k.split("_")[-1])
        cotas[k] = {"linha_ou_coluna": int(v[0]), "ini_px": round(float(v[1]), 2), "fim_px": round(float(v[2]), 2),
                    "comprimento_px": round(n, 2), "mm_por_px": round(mm / n, 4)}
    sL = 4364.0 / (dims["comprimento_4364"][2] - dims["comprimento_4364"][1])
    sW = 1724.0 / (dims["largura_1724"][2] - dims["largura_1724"][1])
    sH = 1516.0 / (dims["altura_1516"][2] - dims["altura_1516"][1])
    x_fa, x_ra = dims["entre_eixos_2521"][1], dims["entre_eixos_2521"][2]
    y_ground = dims["altura_1516"][2]
    Y_FA = 2521.0 / 2

    def Yside(x):
        return Y_FA - (np.asarray(x, dtype=np.float64) - x_fa) * sL

    def Zof(y, yg=y_ground):
        return (yg - np.asarray(y, dtype=np.float64)) * sH

    masks = {}
    for name, box in BOXES.items():
        masks[name] = silhouette(a, L, sat, box, thr=INK_LUM, close_r=2)
        np.save(os.path.join(out_local, "mascara-%s.npy" % name), masks[name])

    res = {
        "fonte": {"arquivo": os.path.basename(src), "sha256": sha,
                  "origem": "https://www.the-blueprints.com/modules/vectordrawings/preview-wm/fiat_cronos_drive_plus_2024.jpg",
                  "pagina": "https://the-blueprints.com/vectordrawings/show/28390/fiat_cronos_drive_plus",
                  "observacao": "Prévia pública com marca d'água; imagem fora do controle de versão."},
        "convencao": "mm; Y+ para a frente, X+ lado direito do carro, Z+ para cima; origem no solo, no plano de simetria, "
                     "no ponto médio do entre-eixos. Contornos pelos centros dos pixels externos da máscara.",
        "cotas_px": cotas,
        "escalas_mm_por_px": {"comprimento": round(sL, 5), "largura": round(sW, 5), "altura": round(sH, 5)},
        "ancoras_px": {"x_eixo_dianteiro_lado": round(x_fa, 2), "x_eixo_traseiro_lado": round(x_ra, 2),
                       "y_solo": round(y_ground, 2)},
    }

    # --- vista lateral ---
    m = masks["lado"]
    cols = np.nonzero(m.any(axis=0))[0]
    top = np.array([np.nonzero(m[:, c])[0].min() for c in cols]).astype(np.float64)
    bot = np.array([np.nonzero(m[:, c])[0].max() for c in cols])
    # antena: pico estreito (até 10 colunas) acima da mediana local; substitui pela mediana
    med = np.array([np.median(top[max(0, i - 12):i + 13]) for i in range(len(top))])
    spike = top < med - 3
    antenna_cols = []
    clean = m.copy()  # máscara sem a antena, usada na comparação de contornos
    i = 0
    while i < len(top):
        if spike[i]:
            j = i
            while j + 1 < len(top) and spike[j + 1]:
                j += 1
            if j - i + 1 <= 10:
                top[i:j + 1] = med[i:j + 1]
                for k in range(i, j + 1):
                    antenna_cols.append(int(cols[k]))
                    clean[:int(round(top[k])), cols[k]] = False
            i = j + 1
        else:
            i += 1
    # abaixo do solo só há tinta de cota (a seta de 2.521 mm encosta na base dos pneus); nada do carro
    clean[int(np.floor(y_ground + 0.5)) + 1:, :] = False
    np.save(os.path.join(out_local, "mascara-lado-limpa.npy"), clean)
    completa = m.copy()  # com antena, para a etapa 5; sem a tinta de cota abaixo do solo
    completa[int(np.floor(y_ground + 0.5)) + 1:, :] = False
    np.save(os.path.join(out_local, "mascara-lado-completa.npy"), completa)
    ant = np.array(trace_outer(largest_component(completa & ~clean)), dtype=np.float64)
    path = np.array(trace_outer(clean), dtype=np.float64)
    # autoteste (teorema de Pick): polígono pelos centros dos pixels de borda tem área = pixels - borda/2 - 1
    area = 0.5 * abs(np.dot(path[:, 1], np.roll(path[:, 0], -1)) - np.dot(path[:, 0], np.roll(path[:, 1], -1)))
    assert abs(area - (clean.sum() - len(path) / 2 - 1)) < 0.005 * clean.sum(), "contorno lateral incompleto"
    res["lado"] = {"Y": np.round(Yside(cols), 1).tolist(), "z_topo": np.round(Zof(top), 1).tolist(),
                   "z_base": np.round(Zof(bot), 1).tolist(), "colunas_antena_px": antenna_cols,
                   "contorno_YZ": np.round(np.column_stack([Yside(path[:, 1]), Zof(path[:, 0])]), 1).tolist(),
                   "antena_contorno_YZ": np.round(np.column_stack([Yside(ant[:, 1]), Zof(ant[:, 0])]), 1).tolist()}
    wheels = {}
    for key, xg in (("dianteira", x_fa), ("traseira", x_ra)):
        cx, cy, r, n, rms = tire_side(L, sat, xg, y_ground)
        wheels[key] = {"centro_px": [round(cx, 2), round(cy, 2)], "raio_px": round(r, 2), "pontos": n, "rms_px": round(rms, 3),
                       "Y": round(float(Yside(cx)), 1), "Z": round(float(Zof(cy)), 1),
                       "raio_Y": round(r * sL, 1), "raio_Z": round(r * sH, 1),
                       "borda_frente_Y": round(float(Yside(cx - r)), 1), "borda_tras_Y": round(float(Yside(cx + r)), 1),
                       "topo_Z": round(float(Zof(cy - r)), 1), "base_Z": round(float(Zof(cy + r)), 1)}
    res["rodas_lado"] = wheels
    arches = {}
    for key, w in wheels.items():
        (ax, ay, ar, n, rms), raios = arch_side(L, w["centro_px"][0], w["centro_px"][1], w["raio_px"])
        arches[key] = {"centro_px": [round(ax, 2), round(ay, 2)], "raio_px": round(ar, 2), "raios_com_borda": raios,
                       "pontos_no_ajuste": n, "rms_px": round(rms, 3), "Y": round(float(Yside(ax)), 1),
                       "Z": round(float(Zof(ay)), 1), "raio_Y": round(ar * sL, 1), "raio_Z": round(ar * sH, 1)}
    res["caixas_de_roda_lado"] = arches

    # --- vista frontal ---
    def drop_antenna(m, rows):
        # linhas do alto com menos de 12 px de largura pertencem à antena
        k = 0
        while k < len(rows) and np.ptp(np.nonzero(m[rows[k]])[0]) < 12:
            k += 1
        return rows[k:], [int(r) for r in rows[:k]]

    m = masks["frente"]
    rows, ant_front = drop_antenna(m, np.nonzero(m.any(axis=1))[0])
    res["ancoras_px"]["linhas_antena_frente"] = ant_front
    left = np.array([np.nonzero(m[r])[0].min() for r in rows])
    right = np.array([np.nonzero(m[r])[0].max() for r in rows])
    half = (right - left) / 2.0
    body_rows = (half < 147) & (Zof(rows) > 400)
    x_c = float(np.median(((left + right) / 2.0)[body_rows]))
    res["ancoras_px"]["x_centro_frente"] = round(x_c, 2)
    res["ancoras_px"]["x_centro_cota_1724"] = round((dims["largura_1724"][1] + dims["largura_1724"][2]) / 2, 2)
    res["frente"] = {"Z": np.round(Zof(rows), 1).tolist(),
                     "x_mais": np.round((x_c - left) * sW, 1).tolist(),     # metade esquerda da imagem = lado direito (X+)
                     "x_menos": np.round((right - x_c) * sW, 1).tolist()}
    # máscara frontal limpa: sem as linhas da antena e sem os retrovisores. Retrovisor = trecho em volta do
    # pico mais largo que tudo o que a carroceria atinge fora de ±40 linhas dele (o ombro da carroceria,
    # logo abaixo do retrovisor, passa da mediana; por isso não serve o critério da vista de topo)
    clean = m.copy()
    clean[ant_front, :] = False
    ret = {}
    for name, h in (("x_mais", x_c - left), ("x_menos", right - x_c)):
        h = h.astype(np.float64)
        pk = int(np.argmax(h))
        T = float(np.r_[h[:max(0, pk - 40)], h[pk + 41:]].max())
        assert h[pk] - T > 15, "retrovisor não encontrado na vista frontal"
        i, j = pk, pk
        while h[i] > T:
            i -= 1
        while h[j] > T:
            j += 1
        for kk in range(i + 1, j):
            hh = np.interp(kk, [i, j], [h[i], h[j]])
            if name == "x_mais":  # metade esquerda da imagem
                clean[rows[kk], :int(round(x_c - hh))] = False
            else:
                clean[rows[kk], int(round(x_c + hh)) + 1:] = False
        ret[name] = [round(float(Zof(rows[i])), 1), round(float(Zof(rows[j])), 1)]
    np.save(os.path.join(out_local, "mascara-frente-limpa.npy"), clean)
    # contorno frontal do modelo: metade X+ do desenho (esquerda da imagem), espelhada no eixo x_c
    W_img = clean.shape[1]
    c = np.arange(W_img)
    src = np.where(c > x_c, int(round(2 * x_c)) - c, c)
    sym = clean[:, np.clip(src, 0, W_img - 1)] & (src >= 0) & (src < W_img)
    path = np.array(trace_outer(sym), dtype=np.float64)
    area = 0.5 * abs(np.dot(path[:, 1], np.roll(path[:, 0], -1)) - np.dot(path[:, 0], np.roll(path[:, 1], -1)))
    assert abs(area - (sym.sum() - len(path) / 2 - 1)) < 0.005 * sym.sum(), "contorno frontal incompleto"
    res["frente"]["retrovisor_ancoras_Z"] = ret
    # região do retrovisor X+: a máscara entre as âncoras, de X = 700 mm para fora (esquerda da imagem). Inclui a
    # parte escondida atrás da carroceria, para o retrovisor do modelo encostar nela, e mantém a folga de fundo
    zr = Zof(np.arange(m.shape[0]))[:, None]
    xr = (x_c - np.arange(m.shape[1]))[None, :] * sW
    lo, hi = sorted(ret["x_mais"])
    reg = m & (xr >= 700) & (zr > lo) & (zr < hi)
    rp = np.array(trace_outer(largest_component(reg)), dtype=np.float64)
    res["frente"]["retrovisor_contorno_XZ"] = np.round(np.column_stack([(x_c - rp[:, 1]) * sW, Zof(rp[:, 0])]), 1).tolist()
    res["frente"]["antena_meia_largura"] = round(float(np.median([np.ptp(np.nonzero(m[r])[0]) + 1 for r in ant_front])) * sW / 2, 1)
    res["frente"]["contorno_XZ_metade_X_mais"] = np.round(
        np.column_stack([(x_c - path[:, 1]) * sW, Zof(path[:, 0])]), 1).tolist()
    tf = tires_front(L, [(895, 1000), (1110, 1220)], range(305, 327))
    res["pneus_frente"] = {
        "X+": {"externa": round((x_c - tf[0][0]) * sW, 1), "interna": round((x_c - tf[0][1]) * sW, 1), "linhas": tf[0][2]},
        "X-": {"externa": round((tf[1][1] - x_c) * sW, 1), "interna": round((tf[1][0] - x_c) * sW, 1), "linhas": tf[1][2]},
        "px": [[round(v, 2) for v in t[:2]] for t in tf]}

    # --- vista traseira ---
    m = masks["traseira"]
    rows_t, ant_rear = drop_antenna(m, np.nonzero(m.any(axis=1))[0])
    res["ancoras_px"]["linhas_antena_traseira"] = ant_rear
    lt = np.array([np.nonzero(m[r])[0].min() for r in rows_t])
    rt = np.array([np.nonzero(m[r])[0].max() for r in rows_t])
    yg_t = float(rows_t.max())
    xc_t = float(np.median(((lt + rt) / 2.0)[((rt - lt) / 2.0 < 147)]))
    res["ancoras_px"]["y_solo_traseira"] = yg_t
    res["ancoras_px"]["x_centro_traseira"] = round(xc_t, 2)
    res["traseira"] = {"Z": np.round(Zof(rows_t, yg_t), 1).tolist(),
                       "x_menos": np.round((xc_t - lt) * sW, 1).tolist(),   # vista de trás: esquerda da imagem = lado esquerdo (X-)
                       "x_mais": np.round((rt - xc_t) * sW, 1).tolist()}

    # --- vista de topo ---
    m = masks["topo"]
    cols_t = np.nonzero(m.any(axis=0))[0]
    up = np.array([np.nonzero(m[:, c])[0].min() for c in cols_t])
    dn = np.array([np.nonzero(m[:, c])[0].max() for c in cols_t])
    hw = (dn - up) / 2.0
    core = (hw < 147) & (hw > 120)
    y_c = float(np.median(((up + dn) / 2.0)[core]))
    res["ancoras_px"]["y_centro_topo"] = round(y_c, 2)
    # retrovisores: a meia largura passa do corpo em volta do pico; a borda é interpolada entre as colunas
    # vizinhas que voltam ao nível do corpo (mediana de ±60 colunas em volta do pico)
    clean = m.copy()
    hw_clean, ret = {}, {}
    for name, h in (("x_mais", y_c - up), ("x_menos", dn - y_c)):
        h = h.astype(np.float64)
        pk = int(np.argmax(h))
        base = float(np.median(h[max(0, pk - 60):pk + 61]))
        assert h[pk] - base > 15, "retrovisor não encontrado na vista de topo"
        i, j = pk, pk
        while h[i] > base:
            i -= 1
        while h[j] > base:
            j += 1
        k = np.arange(i + 1, j)
        h[k] = np.interp(k, [i, j], [h[i], h[j]])
        for kk in k:
            if name == "x_mais":  # metade de cima da imagem
                clean[:int(round(y_c - h[kk])), cols_t[kk]] = False
            else:
                clean[int(round(y_c + h[kk])) + 1:, cols_t[kk]] = False
        hw_clean[name] = h
        ret[name] = [round(float(Yside(cols_t[i])), 1), round(float(Yside(cols_t[j])), 1)]
    np.save(os.path.join(out_local, "mascara-topo-limpa.npy"), clean)
    res["topo"] = {"Y": np.round(Yside(cols_t), 1).tolist(),
                   "x_mais": np.round((y_c - up) * sW, 1).tolist(),     # metade superior = lado direito (X+)
                   "x_menos": np.round((dn - y_c) * sW, 1).tolist(),
                   "retrovisor_ancoras_Y": ret,
                   "meia_largura": np.round((hw_clean["x_mais"] + hw_clean["x_menos"]) / 2 * sW, 1).tolist()}
    # região do retrovisor X+ (metade de cima): a máscara entre as âncoras, de X = 700 mm para fora, como na frente
    xr = (y_c - np.arange(m.shape[0]))[:, None] * sW
    yr = Yside(np.arange(m.shape[1]))[None, :]
    lo, hi = sorted(ret["x_mais"])
    reg = m & (xr >= 700) & (yr > lo) & (yr < hi)
    rp = np.array(trace_outer(largest_component(reg)), dtype=np.float64)
    res["topo"]["retrovisor_contorno_XY"] = np.round(np.column_stack([(y_c - rp[:, 0]) * sW, Yside(rp[:, 1])]), 1).tolist()
    # retrovisor X+ na lateral: a tinta (fechada em 1 px, furos preenchidos) na caixa das âncoras do topo (Y) e da
    # frente (Z). Pega também o pé do retrovisor e a moldura escura da janela dentro da caixa, que não são vidro.
    # Sem ele, o retrovisor do modelo era quase um retângulo na lateral e cobria o canto da janela (V7-07).
    y_lo, y_hi = sorted(res["topo"]["retrovisor_ancoras_Y"]["x_mais"])
    z_lo, z_hi = sorted(res["frente"]["retrovisor_ancoras_Z"]["x_mais"])
    yr = Yside(np.arange(L.shape[1]))[None, :]
    zr = Zof(np.arange(L.shape[0]))[:, None]
    caixa = (yr >= y_lo) & (yr <= y_hi) & (zr >= z_lo) & (zr <= z_hi)
    reg = fill_holes(largest_component(closing(L < ZONA_TINTA, 1) & caixa))
    rp = np.array(trace_outer(reg), dtype=np.float64)
    res["lado"]["retrovisor_contorno_YZ"] = np.round(np.column_stack([Yside(rp[:, 1]), Zof(rp[:, 0])]), 1).tolist()
    res["lado"]["retrovisor_area_px"] = int(reg.sum())

    # --- zonas de material (etapa 5): máscaras locais e contornos da metade X+ para projetar ---
    an = res["ancoras_px"]
    conv = {"frente": lambda c, r: ((an["x_centro_frente"] - c) * sW, Zof(r)),
            "traseira": lambda c, r: ((c - an["x_centro_traseira"]) * sW, Zof(r, an["y_solo_traseira"])),
            "lado": lambda c, r: (Yside(c), Zof(r))}
    zm = zone_masks(a, L, an)
    res["zonas"] = []
    cores = {"Vidro": (0.1, 0.4, 1.0), "Grade": (0.0, 0.8, 0.2), "Farol": (1.0, 0.8, 0.0), "Lanterna": (1.0, 0.0, 0.8)}
    vis = {v: a[..., :3].copy() for v in BOXES}
    for vista, zona, mat, metodo, sementes, projetar in ZONAS:
        reg = zm[(vista, zona)]
        nome = os.path.join(out_local, "zona-%s-%s.npy" % (vista, zona))
        np.save(nome, reg)
        z = {"vista": vista, "zona": zona, "material": mat, "metodo": metodo, "sementes_px": sementes,
             "area_px": int(reg.sum()), "mascara": os.path.relpath(nome, os.path.dirname(out_json)).replace(os.sep, "/")}
        if projetar:
            z["contornos_mm"] = zone_contours(reg, vista, an, conv[vista])
        res["zonas"].append(z)
        vis[vista][reg] = vis[vista][reg] * 0.35 + np.array(cores[mat]) * 0.65
        vis[vista][dilate(reg, 1) & ~reg] = (0.0, 0.0, 0.0)
        print("zona %s/%s: %d px%s" % (vista, zona, reg.sum(), "" if not projetar else
                                         ", %d contornos na metade X+" % len(z["contornos_mm"])))
    for vista, (x0, y0, x1, y1) in BOXES.items():  # conferência visual (pixels do blueprint: pasta local)
        imgutil.save(os.path.join(out_local, "zonas-%s.png" % vista), vis[vista][y0:y1, x0:x1], scale=3)
    res["cabine"] = cabin_lines(zm, an, Yside, Zof, sW)

    # --- imagens de referência para o Blender (contêm pixels do blueprint: pasta local) ---
    refs = {}
    for name, (x0, y0, x1, y1) in BOXES.items():
        path = os.path.join(out_local, "ref-%s.png" % name)
        imgutil.save(path, a[y0:y1, x0:x1])
        refs[name] = {"arquivo": os.path.relpath(path, os.path.dirname(out_json)).replace(os.sep, "/"),
                      "caixa_px": [x0, y0, x1, y1]}
    res["imagens_referencia"] = refs

    # --- resumo de consistência ---
    side_len = float(Yside(cols.min()) - Yside(cols.max()))
    top_len = float(Yside(cols_t.min()) - Yside(cols_t.max()))
    res["consistencia"] = {
        "comprimento_lado_mm": round(side_len, 1), "comprimento_topo_mm": round(top_len, 1),
        "altura_lado_mm": round(float(Zof(top.min())), 1), "altura_frente_mm": round(float(Zof(rows.min())), 1),
        "altura_traseira_mm": round(float(Zof(rows_t.min(), yg_t)), 1),
        "largura_topo_sem_retrovisor_mm": round(float((hw[core].max()) * 2 * sW), 1),
        "largura_frente_sem_retrovisor_mm": round(float(half[body_rows].max() * 2 * sW), 1),
        "balanco_dianteiro_mm": round(float(Yside(cols.min()) - Y_FA), 1),
        "balanco_traseiro_mm": round(float(-Y_FA - Yside(cols.max())), 1),
        "escala_unica_largura_mm": round(float(dims["largura_1724"][2] - dims["largura_1724"][1]) * sL, 1),
        "escala_unica_altura_mm": round(float(dims["altura_1516"][2] - dims["altura_1516"][1]) * sL, 1),
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    summary = {k: v for k, v in res.items() if k not in ("lado", "frente", "topo", "traseira", "zonas", "cabine")}
    print(json.dumps(summary, indent=1, ensure_ascii=False))


main()
