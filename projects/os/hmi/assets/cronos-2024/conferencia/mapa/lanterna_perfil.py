# lanterna_perfil.py -- <saida_prefixo> <foto> <grade.json> <imagem_ref> <render1> [render2 ...]
# Contorno lateral da lanterna traseira (pixels vermelhos) na foto e nos renders do modelo pela mesma câmera.
# Converte para (u, z) no plano x da grade. Grava JSON com marcos e um recorte ampliado com os contornos.
import sys, json
import bpy
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
prefixo, foto, gjson, ref = a[0], a[1], a[2], a[3]
renders = a[4:]
g = json.load(open(gjson, encoding='utf-8'))
cam = g['camera']; s = g['m_por_px_no_plano']
W, H = g['tamanho_trabalho']
CX, CY = W / 2, H / 2
py, pz = cam['cam'][1], cam['cam'][2]
HALF = 2.182
def u_col(c): return HALF - (py - s * (c - CX))
def z_row(r): return pz - s * (r - CY)
def col_u(u): return CX + (u - HALF + py) / s
def row_z(z): return CY + (pz - z) / s

def carregar(p):
    im = bpy.data.images.load(p)
    w, h = im.size
    if (w, h) != (W, H):
        im.scale(W, H)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1, :, :3].copy()
    bpy.data.images.remove(im)
    return px

c0, c1 = int(col_u(3.50)), int(col_u(4.45))
r0, r1 = int(row_z(1.16)), int(row_z(.76))

def mascara(px, lim):
    R, G, B = px[..., 0], px[..., 1], px[..., 2]
    m = (R - np.maximum(G, B) > lim) & (R > .12)
    caixa = np.zeros_like(m)
    caixa[r0:r1, c0:c1] = True
    m &= caixa
    # maior componente conexo
    lab = np.zeros(m.shape, int)
    atual = 0
    tam = {}
    for (y, x) in zip(*np.nonzero(m)):
        if lab[y, x]:
            continue
        atual += 1
        pilha = [(y, x)]
        n = 0
        while pilha:
            yy, xx = pilha.pop()
            if lab[yy, xx] or not m[yy, xx]:
                continue
            lab[yy, xx] = atual
            n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if r0 <= ny < r1 and c0 <= nx < c1 and m[ny, nx] and not lab[ny, nx]:
                        pilha.append((ny, nx))
        tam[atual] = n
    if not tam:
        return m & False
    k = max(tam, key=tam.get)
    return lab == k

def contorno(m):
    cols = np.nonzero(m.any(0))[0]
    if not len(cols):
        return None
    topo, base = {}, {}
    for c in cols:
        rr = np.nonzero(m[:, c])[0]
        topo[int(c)], base[int(c)] = int(rr[0]), int(rr[-1])
    cf, ct = int(cols[0]), int(cols[-1])
    rows_f = np.nonzero(m[:, cf])[0]
    res = {'ponta_frente_uz': [round(u_col(cf), 4), round(z_row(rows_f.mean()), 4)],
           'fim_tras_u': round(u_col(ct), 4),
           'topo_max_z': round(z_row(min(topo.values())), 4),
           'base_min_uz': None, 'topo_z_por_u': {}, 'base_z_por_u': {}, 'altura_mm_por_u': {}}
    cb = max(base, key=lambda c: base[c])
    res['base_min_uz'] = [round(u_col(cb), 4), round(z_row(base[cb]), 4)]
    for u in np.arange(3.75, 4.31, .025):
        c = int(round(col_u(u)))
        if c in topo:
            res['topo_z_por_u'][f'{u:.3f}'] = round(z_row(topo[c]), 4)
            res['base_z_por_u'][f'{u:.3f}'] = round(z_row(base[c]), 4)
            res['altura_mm_por_u'][f'{u:.3f}'] = round((base[c] - topo[c]) * s * 1000, 1)
    res['area_m2'] = round(float(m.sum()) * s * s, 5)
    return res, topo, base

saida = {'foto': foto, 'plano_x': g['plano_x'], 'm_por_px': s, 'caixa_u': [3.50, 4.45], 'caixa_z': [.76, 1.16]}
img_ref = carregar(ref)
lim_ref = float(np.percentile((img_ref[..., 0] - np.maximum(img_ref[..., 1], img_ref[..., 2]))[r0:r1, c0:c1], 99) * .35)
lim_ref = max(.06, min(.15, lim_ref))
mref = mascara(img_ref, lim_ref)
cref = contorno(mref)
saida['foto_ref'] = {'arquivo': ref, 'limiar': round(lim_ref, 3), 'contorno': cref[0] if cref else None}
contornos = [('ref', cref, (0, 1, 0))]
cores = [(1, 0, 1), (0, .6, 1), (1, .6, 0), (1, 1, 0)]
for i, rp in enumerate(renders):
    im = carregar(rp)
    mm = mascara(im, .10)
    cc = contorno(mm)
    saida[f'render{i + 1}'] = {'arquivo': rp, 'contorno': cc[0] if cc else None}
    contornos.append((f'render{i + 1}', cc, cores[i % len(cores)]))
# recorte ampliado da foto com os contornos
esc = 3
rec = np.repeat(np.repeat(img_ref[r0:r1, c0:c1], esc, 0), esc, 1).copy()
for nome, cc, cor in contornos:
    if not cc:
        continue
    _, topo, base = cc
    for c in topo:
        for r in (topo[c], base[c]):
            y, x = (r - r0) * esc + esc // 2, (c - c0) * esc + esc // 2
            rec[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = cor
# grade de u a cada 50 mm e z a cada 50 mm
for mm in range(350, 446, 5):
    x = int(round((col_u(mm / 100) - c0) * esc))
    if 0 <= x < rec.shape[1]:
        rec[:, x] = rec[:, x] * .5 + (np.array([1, .9, 0]) if mm % 10 == 0 else np.array([0, .9, 1])) * .5
for mm in range(76, 117, 5):
    y = int(round((row_z(mm / 100) - r0) * esc))
    if 0 <= y < rec.shape[0]:
        rec[y] = rec[y] * .5 + (np.array([1, .9, 0]) if mm % 10 == 0 else np.array([0, .9, 1])) * .5
Hh, Ww = rec.shape[:2]
out = np.ones((Hh, Ww, 4), np.float32)
out[..., :3] = rec
im = bpy.data.images.new('rec', Ww, Hh, alpha=True)
im.pixels[:] = out[::-1].ravel()
im.filepath_raw = f'{prefixo}.png'
im.file_format = 'PNG'
im.save()
json.dump(saida, open(f'{prefixo}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('LANTERNA_OK', foto)
