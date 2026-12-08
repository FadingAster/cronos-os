"""Compara a face traseira de uma foto de traseira reta com o render ortográfico do modelo, usando a placa como régua.

Uso (Blender, sem abrir mestre):

    blender -b --factory-startup --python traseira_placa.py -- <foto> <render_traseira.png> <saida_prefixo> \
        <placa_esq> <placa_dir> <placa_topo> <placa_base> <giro_graus> [placa_mm=400x130] [centro_placa_modelo_z=0.821]

- `render_traseira.png` é a vista `traseira` de conferencia/fotos.py: ortográfica, 2 mm/px, centro em x = 0 e
  z = 0,80 m, 1100 x 880 px (ou metade, com --rapido; a escala é lida do tamanho).
- Os cantos da placa são lidos à mão na foto (conferencia/recortar.py). A escala sai da largura da placa
  (padrão Mercosul, 400 mm). O giro corrige a rolagem da foto (graus, positivo no sentido anti-horário).
- A foto é levada ao quadro do render por semelhança: centro da placa da foto -> centro da placa do modelo.
  As diferenças saem, portanto, relativas à placa.
- Saídas: <prefixo>-mistura.png (metade foto, metade modelo), <prefixo>-bordas.png (foto com as bordas do modelo
  em vermelho e grade em mm do carro: x a cada 50 mm, z a cada 50 mm, rótulos a cada 100 mm) e
  <prefixo>-lanternas.json (contornos vermelhos das lanternas, em x e z do carro, na foto e no modelo).

Limitações: a foto tem perspectiva. Pontos fora do plano da placa saem com erro proporcional à distância ao plano
(cerca de 2 a 3 % a 0,1 m, para câmera a 3,5–4 m). Use só para a face da tampa e as partes internas das lanternas.
"""
import sys
import json
import math
import bpy
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
foto, rnd, pref = a[0], a[1], a[2]
pe, pd, pt, pb, giro = map(float, a[3:8])
pw, ph = (map(float, a[8].split('x')) if len(a) > 8 else (400.0, 130.0))
zc_modelo = float(a[9]) if len(a) > 9 else .821


def carregar(p):
    im = bpy.data.images.load(p)
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3].copy()
    bpy.data.images.remove(im)
    return px


F = carregar(foto)
M = carregar(rnd)
Hm, Wm = M.shape[:2]
mm_px_modelo = 2.0 * 1100 / Wm
def col_x(x): return Wm / 2 + x * 1000 / mm_px_modelo
def row_z(z): return Hm / 2 - (z - .80) * 1000 / mm_px_modelo
def x_col(c): return (c - Wm / 2) * mm_px_modelo / 1000
def z_row(r): return .80 - (r - Hm / 2) * mm_px_modelo / 1000

mm_px_foto = pw / (pd - pe)
k = mm_px_foto / mm_px_modelo           # px do modelo por px da foto
cf = np.array([(pe + pd) / 2, (pt + pb) / 2])
cm = np.array([col_x(0), row_z(zc_modelo)])
g = math.radians(giro)
# para cada pixel do quadro do modelo, o pixel correspondente na foto (inversa da semelhança)
yy, xx = np.mgrid[0:Hm, 0:Wm].astype(np.float32)
dx, dy = (xx - cm[0]) / k, (yy - cm[1]) / k
fx = cf[0] + dx * math.cos(g) + dy * math.sin(g)
fy = cf[1] - dx * math.sin(g) + dy * math.cos(g)
Hf, Wf = F.shape[:2]
ok = (fx >= 0) & (fx < Wf - 1) & (fy >= 0) & (fy < Hf - 1)
fx0, fy0 = np.clip(fx.astype(int), 0, Wf - 2), np.clip(fy.astype(int), 0, Hf - 2)
ax, ay = (fx - fx0)[..., None], (fy - fy0)[..., None]
Fw = (F[fy0, fx0] * (1 - ax) * (1 - ay) + F[fy0, fx0 + 1] * ax * (1 - ay)
      + F[fy0 + 1, fx0] * (1 - ax) * ay + F[fy0 + 1, fx0 + 1] * ax * ay)
Fw[~ok] = .5


def salvar(arr, nome):
    H, W = arr.shape[:2]
    out = np.ones((H, W, 4), np.float32)
    out[..., :3] = np.clip(arr, 0, 1)
    im = bpy.data.images.new(nome, W, H, alpha=True)
    im.pixels[:] = out[::-1].ravel()
    im.filepath_raw = nome
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


FONTE = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111',
         '4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001001001001',
         '8': '111101111101111', '9': '111101111001111', '-': '000000111000000', '.': '000000000000010'}


def texto(im, x, y, t, e, rgb):
    for ch in t:
        gl = FONTE.get(ch)
        if gl:
            for i, b in enumerate(gl):
                if b == '1':
                    r, c = divmod(i, 3)
                    im[y + r * e:y + (r + 1) * e, x + c * e:x + (c + 1) * e] = rgb
        x += 4 * e


def grade(im):
    for mm in range(-900, 901, 50):
        c = int(round(col_x(mm / 1000)))
        if 0 <= c < Wm:
            im[:, c] = im[:, c] * .5 + (np.array([1, .9, 0]) if mm % 100 == 0 else np.array([0, .9, 1])) * .5
            if mm % 100 == 0 and c < Wm - 30:
                texto(im, c + 2, 2, f'{mm / 1000:.1f}', 2, (1, .9, 0))
    for mm in range(300, 1501, 50):
        r = int(round(row_z(mm / 1000)))
        if 0 <= r < Hm:
            im[r] = im[r] * .5 + (np.array([1, .9, 0]) if mm % 100 == 0 else np.array([0, .9, 1])) * .5
            if mm % 100 == 0 and r < Hm - 12:
                texto(im, 2, r + 2, f'{mm / 1000:.1f}', 2, (1, .9, 0))


mistura = Fw.copy()
mistura[:, Wm // 2:] = M[:, Wm // 2:]
grade(mistura)
salvar(mistura, f'{pref}-mistura.png')
L = M @ np.array([.2126, .7152, .0722], dtype=np.float32)
gx = np.zeros_like(L); gy = np.zeros_like(L)
gx[:, 1:-1] = L[:, 2:] - L[:, :-2]; gy[1:-1] = L[2:] - L[:-2]
borda = np.hypot(gx, gy) > .08
b = Fw.copy()
b[borda] = (1, 0, 0)
grade(b)
salvar(b, f'{pref}-bordas.png')


def lanternas(px, zmin=.80, zmax=1.10):
    R, G, B = px[..., 0], px[..., 1], px[..., 2]
    m = (R - np.maximum(G, B) > .12) & (R > .15)
    r0, r1 = int(row_z(zmax)), int(row_z(zmin))
    m[:r0] = False; m[r1:] = False
    res = {}
    for lado, (c0, c1) in {'E': (0, Wm // 2), 'D': (Wm // 2, Wm)}.items():
        mm_ = m[:, c0:c1]
        cols = np.nonzero(mm_.any(0))[0]
        if not len(cols):
            continue
        pts = {}
        for c in cols[::2]:
            rr = np.nonzero(mm_[:, c])[0]
            pts[round(x_col(c0 + c), 3)] = [round(z_row(rr[0]), 4), round(z_row(rr[-1]), 4)]
        xs = sorted(pts)
        res[lado] = {'x_interno': xs[-1] if lado == 'E' else xs[0], 'x_externo': xs[0] if lado == 'E' else xs[-1],
                     'topo_base_por_x': pts}
    return res


json.dump({'foto': foto, 'render': rnd, 'mm_por_px_foto': mm_px_foto, 'placa_mm': [pw, ph],
           'centro_placa_modelo_z': zc_modelo, 'giro_graus': giro,
           'foto_lanternas': lanternas(np.where(ok[..., None], Fw, 0)), 'modelo_lanternas': lanternas(M)},
          open(f'{pref}-lanternas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('TRASEIRA_PLACA_OK', pref, 'mm/px foto', round(mm_px_foto, 3))
