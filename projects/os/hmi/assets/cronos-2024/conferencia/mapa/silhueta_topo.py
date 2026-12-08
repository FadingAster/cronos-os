# silhueta_topo.py -- <foto> <grade.json> <imagem_ref> <render> : desvio da silhueta superior (foto - modelo) por u
# Usa as máscaras de borda de v6/ajuste_silhueta.py (mesmo método da conferência) na foto e no render.
import sys, json
from pathlib import Path
from runpy import run_path
import bpy
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
foto, gjson, ref, rnd = a[0], a[1], a[2], a[3]
ASSET = Path(__file__).resolve().parents[2]
aj = run_path(str(ASSET / 'v6' / 'ajuste_silhueta.py'))
g = json.load(open(gjson, encoding='utf-8'))
s = g['m_por_px_no_plano']; W, H = g['tamanho_trabalho']; py, pz = g['camera']['cam'][1], g['camera']['cam'][2]
def col_u(u): return W / 2 + (u - 2.182 + py) / s
def z_row(r): return pz - s * (r - H / 2)
cfg = aj['PHOTOS'][foto]
_, lum_f = aj['load_gray'](ref)
_, lum_m = aj['load_gray'](rnd)
mf = aj['car_component'](aj['edge_mask'](lum_f), cfg['wheels'])
mm_ = aj['edge_mask'](lum_m)
mm_ = aj['car_component'](mm_, cfg['wheels'])
out = {}
for u in np.arange(3.30, 4.36, .05):
    c = int(round(col_u(u)))
    rf = np.nonzero(mf[:, c])[0]; rm = np.nonzero(mm_[:, c])[0]
    rf = rf[rf > 20]; rm = rm[rm > 20]
    if len(rf) and len(rm):
        out[f'{u:.2f}'] = [round(z_row(rf[0]), 4), round(z_row(rm[0]), 4), round((z_row(rf[0]) - z_row(rm[0])) * 1000)]
print('TOPO', foto, json.dumps(out))
