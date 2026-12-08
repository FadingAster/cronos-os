# grade_perfil.py -- <pasta saida> <foto> <plano_x> [recortes: nome:u0:u1:z0:z1:escala ...]
# Sobrepõe à foto de perfil (câmera de v6/ajuste_silhueta.py) uma grade em coordenadas do carro no plano x dado:
# u a cada 10 mm (cinza claro), 50 mm (ciano) e 100 mm (amarelo, com rótulo); z a cada 10 mm, 50 mm e 100 mm.
# Grava a foto inteira com grade, os recortes ampliados e um JSON com a conversão linear pixel -> (u, z).
# A conversão é exata para pontos no plano x; fora dele o erro cresce com a distância ao plano.
import sys, json, math
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
saida, foto, xp = Path(a[0]), a[1], float(a[2])
recortes = [r.split(':') for r in a[3:]]
saida.mkdir(parents=True, exist_ok=True)
ASSET = Path(__file__).resolve().parents[2]
aj = run_path(str(ASSET / 'v6' / 'ajuste_silhueta.py'))
cfg = aj['PHOTOS'][foto]
px_gray, lum = aj['load_gray'](cfg['file'])
mask = aj['car_component'](aj['edge_mask'](lum), cfg['wheels'])
c = aj['Camera'](cfg, mask)
# foto colorida no mesmo tamanho de trabalho
img = bpy.data.images.load(str(cfg['file']))
w0, h0 = img.size
k = min(1.0, aj['MAX_SIDE'] / max(w0, h0))
if k < 1:
    img.scale(int(w0 * k), int(h0 * k))
w, h = img.size
cor = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()  # linha 0 = topo
cor[..., 3] = 1
HALF = 2.182
s = (xp - c.pos.x) / c.f          # metros por pixel no plano
# u(col) = HALF - (pos.y - s*(col-CX));  z(row) = pos.z - s*(row-CY)
def u_col(col): return HALF - (c.pos.y - s * (col - c.CX))
def z_row(row): return c.pos.z - s * (row - c.CY)
def col_u(u): return c.CX + (u - HALF + c.pos.y) / s
def row_z(z): return c.CY + (c.pos.z - z) / s

FONTE = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111',
         '4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001001001001',
         '8': '111101111101111', '9': '111101111001111', '.': '000000000000010', '-': '000000111000000',
         'u': '000101101101111', 'z': '000111001010111', '=': '000111000111000'}

def texto(im, x, y, t, esc, rgb):
    for ch in t:
        g = FONTE.get(ch)
        if g:
            for i, b in enumerate(g):
                if b == '1':
                    r, cc = divmod(i, 3)
                    im[y + r * esc:y + (r + 1) * esc, x + cc * esc:x + (cc + 1) * esc, :3] = rgb
        x += 4 * esc

def grade(im, col0, row0, esc, u0, u1, z0, z1):
    """Desenha a grade num recorte ampliado (col0,row0 = canto do recorte na foto de trabalho)."""
    H, W = im.shape[:2]
    def X(u): return int(round((col_u(u) - col0) * esc))
    def Y(z): return int(round((row_z(z) - row0) * esc))
    for mm in range(int(math.floor(min(u0, u1) * 100)), int(math.ceil(max(u0, u1) * 100)) + 1):
        x = X(mm / 100)
        if 0 <= x < W:
            if mm % 10 == 0:
                im[:, x, :3] = im[:, x, :3] * .3 + np.array([1, .9, 0]) * .7
            elif mm % 5 == 0:
                im[:, x, :3] = im[:, x, :3] * .5 + np.array([0, .9, 1]) * .5
            else:
                im[:, x, :3] = im[:, x, :3] * .8 + .2
    for mm in range(int(math.floor(z0 * 100)), int(math.ceil(z1 * 100)) + 1):
        y = Y(mm / 100)
        if 0 <= y < H:
            if mm % 10 == 0:
                im[y, :, :3] = im[y, :, :3] * .3 + np.array([1, .9, 0]) * .7
            elif mm % 5 == 0:
                im[y, :, :3] = im[y, :, :3] * .5 + np.array([0, .9, 1]) * .5
            else:
                im[y, :, :3] = im[y, :, :3] * .8 + .2
    e = max(2, esc)
    for mm in range(int(math.floor(min(u0, u1) * 10)), int(math.ceil(max(u0, u1) * 10)) + 1):
        x = X(mm / 10)
        if 2 <= x < W - 60:
            im[2:2 + 7 * e, x + 2:x + 2 + 17 * e, :3] = .05
            texto(im, x + 3, 3, f'u{mm / 10:.1f}', e, (1, .9, 0))
    for mm in range(int(math.floor(z0 * 10)), int(math.ceil(z1 * 10)) + 1):
        y = Y(mm / 10)
        if 2 <= y < H - 8 * e:
            im[y + 2:y + 2 + 7 * e, 2:2 + 17 * e, :3] = .05
            texto(im, 3, y + 3, f'z{mm / 10:.1f}', e, (1, .9, 0))

def salvar(arr, nome):
    H, W = arr.shape[:2]
    im = bpy.data.images.new(nome, W, H, alpha=True)
    im.pixels[:] = arr[::-1].ravel()
    im.filepath_raw = str(saida / nome)
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)

info = {'foto': foto, 'arquivo': str(cfg['file']), 'tamanho_trabalho': [w, h], 'plano_x': xp,
        'camera': c.info(), 'm_por_px_no_plano': s,
        'conversao': {'u': f'{HALF} - ({c.pos.y:.6f} - {s:.8f}*(col - {c.CX}))',
                      'z': f'{c.pos.z:.6f} - {s:.8f}*(row - {c.CY})'},
        'recortes': {}}
inteira = cor.copy()
grade(inteira, 0, 0, 1, u_col(0), u_col(w - 1), z_row(h - 1), z_row(0))
salvar(inteira, f'{foto}-grade.png')
for nome, u0, u1, z0, z1, esc in recortes:
    u0, u1, z0, z1, esc = float(u0), float(u1), float(z0), float(z1), int(esc)
    cA, cB = sorted((col_u(u0), col_u(u1)))
    rA, rB = sorted((row_z(z1), row_z(z0)))
    cA, cB, rA, rB = max(0, int(cA)), min(w, int(math.ceil(cB))), max(0, int(rA)), min(h, int(math.ceil(rB)))
    rec = np.repeat(np.repeat(cor[rA:rB, cA:cB], esc, 0), esc, 1).copy()
    grade(rec, cA, rA, esc, u0, u1, z0, z1)
    salvar(rec, f'{foto}-{nome}.png')
    info['recortes'][nome] = {'col0': cA, 'row0': rA, 'escala': esc, 'u': [u0, u1], 'z': [z0, z1]}
json.dump(info, open(saida / f'{foto}-grade.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('GRADE_OK', foto, 'm/px', round(s, 5))
