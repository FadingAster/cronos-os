# junta_traseira.py -- <grade.json> <foto> <render1> [render2 ...]
# Junta entre o para-choque traseiro e o para-lama (linha fina escura), vista de perfil.
# Para cada z, procura em u de 3,55 a 3,98 o pixel mais escuro em relação à média local de +-5 px,
# perto da posição esperada (interpolada entre os extremos lidos na foto 826312). Converte para u no plano da grade.
import sys, json
import bpy
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
g = json.load(open(a[0], encoding='utf-8'))
imgs = a[1:]
s = g['m_por_px_no_plano']; W, H = g['tamanho_trabalho']; py, pz = g['camera']['cam'][1], g['camera']['cam'][2]
def col_u(u): return W / 2 + (u - 2.182 + py) / s
def u_col(c): return 2.182 - (py - s * (c - W / 2))
def row_z(z): return H / 2 + (pz - z) / s
def lum(p):
    im = bpy.data.images.load(p)
    if tuple(im.size) != (W, H):
        im.scale(W, H)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)[::-1, :, :3]
    bpy.data.images.remove(im)
    return px @ np.array([.2126, .7152, .0722], dtype=np.float32)
res = {}
for p in imgs:
    L = lum(p)
    linha = {}
    for z in np.arange(.62, .951, .02):
        r = int(round(row_z(z)))
        esperado = 3.62 + (z - .61) / (.94 - .61) * (3.90 - 3.62)
        c0, c1 = int(col_u(esperado - .09)), int(col_u(esperado + .09))
        v = L[r - 1:r + 2, c0 - 6:c1 + 6].mean(0)
        k = np.ones(11) / 11
        loc = np.convolve(v, k, 'same')
        d = (v - loc)[6:-6]
        i = int(np.argmin(d))
        if d[i] < -.015:
            linha[f'{z:.2f}'] = round(u_col(c0 + i), 4)
    res[p] = linha
nomes = list(res)
print('JUNTA z | ' + ' | '.join(n.split('/')[-1][:24] for n in nomes))
for z in [f'{z:.2f}' for z in np.arange(.62, .951, .02)]:
    print(z, ' | '.join(str(res[n].get(z, '-')) for n in nomes))
