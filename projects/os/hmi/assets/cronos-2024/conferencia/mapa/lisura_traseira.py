# lisura_traseira.py -- <saida.json> <prefixo_png>
# Mede a lisura da tampa do porta-malas, da face traseira e do quarto traseiro esquerdo com a lanterna.
# Para cada região: grade de raios paralelos, profundidade t ao longo do raio e desvio em relação à corda
# entre os pontos a +-h, nos dois eixos da grade, só quando os três pontos acertam o mesmo objeto.
# Desvio positivo = ponto mais fundo que a corda = côncavo (sulco). Negativo = convexo (calombo).
# Não salva o .blend.
import bpy, sys, json, math
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
saida, prefixo = a[0], a[1]
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene

c20, s20 = math.cos(math.radians(20)), math.sin(math.radians(20))
REGIOES = {
    # nome: (direção do raio, eixo a, eixo b, origem do canto (a0,b0), extensão (na, nb), passo, k)
    'tampa': (Vector((0, 0, -1)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-.84, -2.10, 3.0)), (.84 * 2, .55), .005, 4),
    'traseira': (Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((-.88, -5.0, .50)), (.88 * 2, .65), .005, 4),
    'quarto-E': (Vector((c20, s20, 0)), Vector((-s20, c20, 0)), Vector((0, 0, 1)), None, (1.10, .45), .004, 4),
}
p0 = Vector((-.80, -1.75, .70)) - 4 * Vector((c20, s20, 0)) + (-.60) * Vector((-s20, c20, 0))
REGIOES['quarto-E'] = REGIOES['quarto-E'][:3] + (p0,) + REGIOES['quarto-E'][4:]

INTERESSE = ['Capô e linha dos ombros', 'Para-choque traseiro', 'Lateral E · portas e para-lamas',
             'Lanterna E · Para-lama', 'Lanterna E · Tampa', 'Lanterna D · Tampa', 'Lanterna D · Para-lama']

res = {}
for nome, (d, ea, eb, orig, (la, lb), passo, k) in REGIOES.items():
    na, nb = int(round(la / passo)) + 1, int(round(lb / passo)) + 1
    t = np.full((nb, na), np.nan)
    ob_id = np.full((nb, na), -1, int)
    hit = np.zeros((nb, na, 3))
    nomes = []
    for j in range(nb):
        for i in range(na):
            o = orig + ea * (i * passo) + eb * (j * passo)
            ok, loc, nor, idx, ob, mw = sc.ray_cast(dg, o, d)
            if ok:
                n = ob.original.name if ob.original else ob.name
                if n not in nomes:
                    nomes.append(n)
                ob_id[j, i] = nomes.index(n)
                t[j, i] = (loc - o).dot(d)
                hit[j, i] = loc
    # desvios
    dev = {}
    for eixo in ('a', 'b'):
        D = np.full((nb, na), np.nan)
        if eixo == 'a':
            m = t[:, k:-k] - (t[:, :-2 * k] + t[:, 2 * k:]) / 2
            mesmo = (ob_id[:, k:-k] == ob_id[:, :-2 * k]) & (ob_id[:, k:-k] == ob_id[:, 2 * k:]) & (ob_id[:, k:-k] >= 0)
            D[:, k:-k] = np.where(mesmo, m, np.nan)
        else:
            m = t[k:-k, :] - (t[:-2 * k, :] + t[2 * k:, :]) / 2
            mesmo = (ob_id[k:-k, :] == ob_id[:-2 * k, :]) & (ob_id[k:-k, :] == ob_id[2 * k:, :]) & (ob_id[k:-k, :] >= 0)
            D[k:-k, :] = np.where(mesmo, m, np.nan)
        dev[eixo] = D * 1000
    r = {'passo_mm': passo * 1000, 'meia_corda_mm': k * passo * 1000, 'objetos': {}}
    for n in INTERESSE:
        if n not in nomes:
            continue
        sel = ob_id == nomes.index(n)
        if sel.sum() < 50:
            continue
        o = {'pontos': int(sel.sum())}
        for eixo in ('a', 'b'):
            D = np.where(sel, dev[eixo], np.nan)
            if np.all(np.isnan(D)):
                continue
            jm, im = np.unravel_index(np.nanargmax(D), D.shape)
            jn, inn = np.unravel_index(np.nanargmin(D), D.shape)
            o[eixo] = {'sulco_max': [round(float(D[jm, im]), 2)] + [round(float(v), 3) for v in hit[jm, im]],
                       'calombo_max': [round(float(D[jn, inn]), 2)] + [round(float(v), 3) for v in hit[jn, inn]],
                       'n_sulco_1mm': int(np.nansum(D > 1)), 'n_sulco_2mm': int(np.nansum(D > 2)),
                       'n_calombo_1mm': int(np.nansum(D < -1)), 'n_calombo_2mm': int(np.nansum(D < -2))}
        r['objetos'][n] = o
    res[nome] = r
    # mapa: desvio de maior módulo entre os dois eixos, escala +-3 mm; vermelho = sulco, azul = calombo
    A, B = dev['a'], dev['b']
    M = np.where(np.nan_to_num(np.abs(A), nan=-1) >= np.nan_to_num(np.abs(B), nan=-1), A, B)
    v = np.clip(np.nan_to_num(M, nan=0) / 3.0, -1, 1)
    img = np.ones((nb, na, 4), np.float32)
    img[..., 0] = np.where(v > 0, 1, 1 + v)
    img[..., 1] = 1 - np.abs(v)
    img[..., 2] = np.where(v < 0, 1, 1 - v)
    vazio = ob_id < 0
    img[vazio, :3] = .25
    semdev = np.isnan(M) & ~vazio
    img[semdev, :3] = .55
    s = 2
    img = np.repeat(np.repeat(img, s, 0), s, 1)
    # A imagem do Blender começa na linha de baixo: b cresce para cima (na tampa, a frente fica em cima).
    if nome == 'quarto-E':
        img = img[:, ::-1]  # como visto de fora, pela esquerda: a frente do carro fica à esquerda
    H, W = img.shape[:2]
    im = bpy.data.images.new(nome, W, H, alpha=True)
    im.pixels[:] = img.ravel()
    im.filepath_raw = f'{prefixo}-{nome}.png'
    im.file_format = 'PNG'
    im.save()
    np.save(f'{prefixo}-{nome}-t.npy', t)
    np.save(f'{prefixo}-{nome}-id.npy', ob_id)
    r['nomes'] = nomes

with open(saida, 'w', encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print('LISURA_MALA_OK')
