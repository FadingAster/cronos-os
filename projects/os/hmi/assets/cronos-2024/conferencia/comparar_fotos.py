"""Compara bordas do modelo com as fotos de perfil, em milímetros, pela câmera reconstruída.

Uso, na raiz do repositório, depois de gerar as fotos do mestre com fotos.py --fotos:

    tools/blender/blender-4.5.17-windows-x64/blender.exe -b --factory-startup <mestre.blend> \
        --python projects/os/hmi/assets/cronos-2024/conferencia/comparar_fotos.py -- \
        <pasta das fotos do mestre> <saida.json> [fotos=826312,viasul,my26]

Método:
- A câmera de cada foto vem de v6/ajuste_silhueta.py (centros das rodas, entre-eixos e
  comprimento da ficha). A foto e o render do modelo pela mesma câmera ficam no mesmo
  sistema de pixels.
- Cada borda é procurada ao longo de segmentos definidos em coordenadas do modelo (u, z e o
  plano lateral x), projetados nas duas imagens. Em cada segmento, a posição da borda é a
  maior variação de luminância com o sentido esperado, com resolução de 0,25 px.
- Diferença = foto - modelo, convertida para mm no plano da borda. Positivo quer dizer:
  na varredura para baixo, a borda da foto está mais baixa; para fora do arco, mais longe
  do centro da roda; para trás, mais para trás.
- O topo, a frente e a traseira usam também ajuste_silhueta.compare com as peças da
  carroceria, sem placa, antena, retrovisores e rodas.

Limitações: a câmera supõe centro óptico no meio da foto e plano do cubo a 0,73 m.
O desvio de altura comum entre fotos e ficha (OS-HMI-3D-12) aparece em todas as bordas
horizontais. Por isso o relatório traz a mediana de cada borda e a diferença entre bordas.
"""

import json
import math
import sys
from pathlib import Path
from runpy import run_path

import bpy
import numpy as np
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
ASSET = AQUI.parent
HALF = 2.182
FA, RA, TR = .843, .843 + 2.521, (15 * .0254) / 2 + .185 * .60


ESCUROS = {'Vidros laterais e traseiro', 'Para-brisa laminado', 'Polímero preto acetinado', 'Preto brilho',
           'Borracha de vedação', 'Junta de painel'}


def classe_lateral(sc, dg, u, z):
    o, d = Vector((-3, HALF - u, z)), Vector((1, 0, 0))
    for _ in range(40):
        ok, loc, n, i, ob, mw = sc.ray_cast(dg, o, d)
        if not ok or loc.x > 0:
            return None
        if ob.name.startswith(('Maçaneta', 'Concha', 'Retrovisor', 'Carcaça', 'Haste', 'Borda do retro',
                               'Espelho', 'Base triangular', 'Repetidor', 'Alojamento do rep')):
            o = loc + d * 1e-3
            continue
        ev = ob.evaluated_get(dg)
        mat = ob.material_slots[ev.data.polygons[i].material_index].material if ob.material_slots else None
        return 'escuro' if mat and mat.name in ESCUROS else 'claro'
    return None


def janelas_do_modelo():
    """Para cada u, a base e o topo da faixa escura das janelas (vidro e moldura), por raios laterais."""
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    base, topo = {}, {}
    for u in np.arange(1.40, 3.46, .04):
        u = round(float(u), 2)
        zs = np.arange(.88, 1.52, .002)
        cl = [classe_lateral(sc, dg, u, z) for z in zs]
        idx = [k for k, c in enumerate(cl) if c == 'escuro']
        if not idx:
            continue
        # A faixa das janelas é o maior trecho escuro contínuo acima de 0,95 m.
        trechos, atual = [], [idx[0]]
        for k in idx[1:]:
            if k - atual[-1] > 3:
                trechos.append(atual)
                atual = []
            atual.append(k)
        trechos.append(atual)
        trechos = [t for t in trechos if zs[t[-1]] > .95]
        if not trechos:
            continue
        t = max(trechos, key=len)
        base[u], topo[u] = float(zs[t[0]]), float(zs[t[-1]])
    return base, topo


def juntas_do_modelo():
    """u das juntas verticais das portas e emendas, por altura, a partir dos vértices das peças."""
    sc = bpy.context.scene
    res = {}
    for nome in ('Porta dianteira · junta E', 'Porta traseira · junta E'):
        ob = sc.objects.get(nome)
        if ob is None:
            continue
        v = np.array([ob.matrix_world @ p.co for p in ob.data.vertices])
        for z0 in (.45, .60, .75, .90):
            sel = np.sort(HALF - v[np.abs(v[:, 2] - z0) < .004][:, 1])
            if not len(sel):
                continue
            grupos, atual = [], [sel[0]]
            for x in sel[1:]:
                if x - atual[-1] > .03:
                    grupos.append(atual)
                    atual = []
                atual.append(x)
            grupos.append(atual)
            for k, g in enumerate(grupos):
                res.setdefault(f'{nome} · {"frente" if k == 0 else "trás"}', []).append((z0, float(np.median(g))))
    return res


def bordas_definidas(base, topo, juntas):
    """(nome, lista de segmentos (p0, p1, sentido ou 0 para vale), descrição); p = (u, z, x) do modelo."""
    f = []
    f.append(('linha_de_cintura', [((u, z + .045, -.80), (u, z - .045, -.80), +1) for u, z in sorted(base.items())],
              'base da faixa escura das janelas (vidro e moldura) contra a pintura; varredura para baixo, ±45 mm'))
    f.append(('topo_das_janelas', [((u, z - .04, -.70), (u, z + .04, -.70), +1) for u, z in sorted(topo.items())],
              'topo da moldura preta contra o teto; varredura para cima, ±40 mm'))
    for nome, pts in juntas.items():
        f.append((f'junta: {nome}', [((u - .10, z, -.83), (u + .10, z, -.83), 0) for z, u in pts],
                  'linha escura da junta; varredura para trás, ±100 mm; diferença positiva = foto mais para trás'))
    carater = []
    for u in np.arange(.60, 3.84, .04):
        if 1.94 <= u <= 2.22 or 2.84 <= u <= 3.12:  # maçanetas
            continue
        if u < 1.30:
            z0, z1 = .97, .78
        elif u < 3.00:
            z0, z1 = 1.00, .80
        else:
            z0, z1 = 1.06, .86
        carater.append(((u, z0, -.85), (u, z1, -.85), -1))
    f.append(('linha_de_carater', carater,
              'transição claro em cima / escuro embaixo mais forte na janela de altura; varredura para baixo'))
    f.append(('soleira', [((u, .40, -.84), (u, .10, -.84), +1) for u in np.arange(1.30, 2.92, .04)],
              'borda inferior da soleira contra o piso; varredura para baixo'))
    for nome, eixo in (('arco_dianteiro', FA), ('arco_traseiro', RA)):
        segs = []
        for a in range(-80, 81, 10):
            ar = math.radians(a)
            p0 = (eixo + .32 * math.sin(ar), TR + .32 * math.cos(ar), -.80)
            p1 = (eixo + .50 * math.sin(ar), TR + .50 * math.cos(ar), -.80)
            segs.append((p0, p1, +1))
        f.append((nome, segs, 'borda da caixa de roda; varredura do centro para fora; ângulo positivo para trás'))
    f.append(('para_choque_dianteiro_baixo', [((u, .45, -.55), (u, .10, -.55), +1) for u in np.arange(.06, .40, .02)],
              'borda inferior do para-choque dianteiro; varredura para baixo'))
    f.append(('para_choque_traseiro_baixo', [((u, .50, -.55), (u, .10, -.55), +1) for u in np.arange(3.95, 4.33, .02)],
              'borda inferior do para-choque traseiro; varredura para baixo'))
    return f


def luminancia(a):
    return a[..., :3] @ np.array([.2126, .7152, .0722], np.float32)


def suavizar(l):
    k = np.array([1, 4, 6, 4, 1], np.float32)
    k /= k.sum()
    l = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, l)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, l)


def amostrar(l, cols, rows):
    h, w = l.shape
    c = np.clip(cols, 0, w - 1.001)
    r = np.clip(rows, 0, h - 1.001)
    c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int)
    fc, fr = c - c0, r - r0
    return (l[r0, c0] * (1 - fc) * (1 - fr) + l[r0, c0 + 1] * fc * (1 - fr)
            + l[r0 + 1, c0] * (1 - fc) * fr + l[r0 + 1, c0 + 1] * fc * fr)


def borda(l, a, b, sentido, passo=.25):
    """Posição (px ao longo de a->b) da maior variação com o sentido pedido, e o contraste.

    Com sentido 0, procura o vale mais escuro em relação à média local (linha de junta)."""
    comp = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(8, int(comp / passo))
    t = np.linspace(0, 1, n)
    v = amostrar(l, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    if sentido == 0:
        janela = max(3, int(6 / passo))
        media = np.convolve(np.pad(v, janela, mode='edge'), np.ones(2 * janela + 1) / (2 * janela + 1), 'valid')
        g = media - v
        i = int(np.argmax(g[janela:-janela])) + janela
        return i / (n - 1) * comp, float(g[i]), comp
    g = np.gradient(v) * sentido
    i = int(np.argmax(g[2:-2])) + 2
    return i / (n - 1) * comp, float(g[i] / passo), comp


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    pasta, saida = Path(args[0]), Path(args[1])
    fotos = args[2].split('=')[1].split(',') if len(args) > 2 else ['826312', 'viasul', 'my26']
    aj = run_path(str(ASSET / 'v6' / 'ajuste_silhueta.py'))
    corpo = ('Capô e linha dos ombros', 'Lateral E · portas e para-lamas', 'Para-choque dianteiro',
             'Para-choque traseiro', 'Teto e travessas', 'Colunas e moldura E')
    res = {'mestre': bpy.data.filepath, 'fotos': {}}
    base, topo = janelas_do_modelo()
    juntas = juntas_do_modelo()
    res['modelo'] = {'base_das_janelas_z': base, 'topo_das_janelas_z': topo, 'juntas_u': juntas}
    for nome in fotos:
        cfg = aj['PHOTOS'][nome]
        px, lum = aj['load_gray'](cfg['file'])
        mask = aj['car_component'](aj['edge_mask'](lum), cfg['wheels'])
        cam = aj['Camera'](cfg, mask)
        img = bpy.data.images.load(str(pasta / f'foto-{nome}-modelo.png'))
        w, h = img.size
        m = np.array(img.pixels[:], np.float32).reshape(h, w, 4)[::-1]
        bpy.data.images.remove(img)
        m = m[..., :3] * m[..., 3:4] + (1 - m[..., 3:4])  # modelo sobre fundo branco
        lp = suavizar(lum.astype(np.float32))
        lm = suavizar(luminancia(m).astype(np.float32))

        def proj(p):
            d = Vector((p[2], HALF - p[0], p[1])) - cam.pos
            return cam.CX - d.y * cam.f / d.x, cam.CY - d.z * cam.f / d.x, (d.x / cam.f) * 1000

        rel = {'camera': cam.info(), 'bordas': {}}
        for fnome, segs, desc in bordas_definidas(base, topo, juntas):
            pts = []
            for p0, p1, s in segs:
                a, b = proj(p0), proj(p1)
                if not (5 < a[0] < w - 5 and 5 < b[0] < w - 5 and 5 < a[1] < h - 5 and 5 < b[1] < h - 5):
                    continue
                tp, cp, comp = borda(lp, a, b, s)
                tm, cm, _ = borda(lm, a, b, s)
                mm_px = (a[2] + b[2]) / 2
                comp_m = math.dist(p0, p1)
                ponto = p0[0] + (p1[0] - p0[0]) * tm / comp, p0[1] + (p1[1] - p0[1]) * tm / comp
                na_foto = p0[0] + (p1[0] - p0[0]) * tp / comp, p0[1] + (p1[1] - p0[1]) * tp / comp
                pts.append({'u': round(float(ponto[0]), 3), 'z': round(float(ponto[1]), 3),
                            'u_foto': round(float(na_foto[0]), 3), 'z_foto': round(float(na_foto[1]), 3),
                            'foto_menos_modelo_mm': round((tp - tm) * comp_m * 1000 / comp, 1),
                            'contraste_foto': round(cp, 3), 'contraste_modelo': round(cm, 3),
                            'mm_por_px': round(mm_px, 2)})
            boas = [q['foto_menos_modelo_mm'] for q in pts if q['contraste_foto'] > .01 and q['contraste_modelo'] > .01]
            resumo = None
            if boas:
                v = np.array(boas)
                resumo = {'n': len(v), 'mediana': round(float(np.median(v)), 1),
                          'p25': round(float(np.percentile(v, 25)), 1), 'p75': round(float(np.percentile(v, 75)), 1)}
            rel['bordas'][fnome] = {'descricao': desc, 'resumo': resumo, 'pontos': pts}
        rep, _, _, _ = aj['compare'](nome, objects=corpo)
        rep['summary'] = aj['summary'](rep, skip=((2.9, 3.15),))
        rel['silhueta'] = {'resumo': rep['summary'], 'topo': rep['top'], 'frente': rep['front'], 'traseira': rep['rear']}
        res['fotos'][nome] = rel
        print('FOTO', nome, cam.info())
        for k, v in rel['bordas'].items():
            print(f'  {k:28s} {v["resumo"]}')
        print('  silhueta', rep['summary'])
    saida.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('COMPARAR_FOTOS_OK', saida)


main()
