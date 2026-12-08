"""Confere as medições de um mestre (medir.py) contra as travas e contra a revisão anterior.

Uso, na raiz do repositório, com o Python do Blender portátil (que já tem numpy):

    tools/blender/blender-4.5.17-windows-x64/4.5/python/bin/python.exe \
        projects/os/hmi/assets/cronos-2024/conferencia/comparar.py \
        --novo <novo.json> [--base <base.json>] [--pedidos P-12,P-13] [--relatorio <saida.md>]

- `--novo`: medição do mestre a conferir.
- `--base`: medição do mestre de partida. Sem ela, só as travas e os alvos são conferidos.
- `--pedidos`: pedidos que a revisão declara ter feito. Eles liberam as zonas de `zonas.json`
  e tornam obrigatórios os alvos de `alvos.json` marcados com esses pedidos.
- `--relatorio`: grava o relatório em Markdown. O relatório também sai no terminal.

Código de saída: 0 quando passa, 1 quando alguma trava, alvo obrigatório ou zona falha,
2 para erro de uso. Uma mudança fora das zonas dos pedidos declarados é falha, mesmo que
pareça melhora: abra um pedido para ela antes.
"""

import argparse
import json
import math
import sys
from fnmatch import fnmatch
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
HALF_MM = 2182.0

# Tolerâncias de regressão, em mm, salvo indicação. Ficam acima do ruído de amostragem.
TOL = {
    'cotas': .5, 'cotas_graus': .1, 'pecas': 1.0, 'meia_largura': 1.0, 'perfil_lateral': 1.0,
    'topo': 1.0, 'pontas': 1.0, 'fundo': 1.0, 'arcos': 2.1, 'janelas_perfil': 3.5,
    'linha_carater': 3.0, 'linha_carater_queda': 1.0, 'juntas_u_por_z': 2.0,
}
# Acima disto, um raio de topo, pontas ou fundo trocou de superfície (raio rasante ou peça que
# apareceu ou sumiu) e a linha de caráter trocou de feição. O Δ deixa de ser uma distância.
SALTO_MM = {'topo': 50.0, 'pontas': 50.0, 'fundo': 50.0, 'linha_carater': 40.0}


def carregar(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


# ----------------------------------------------------------------------------- métricas

def peca(med, nome):
    p = med['pecas'].get(nome)
    if p is None:
        raise KeyError(f'peça ausente: {nome}')
    return p


def valor_peca(med, nome, campo):
    p = peca(med, nome)
    (x0, y0, z0), (x1, y1, z1) = p['min'], p['max']
    return {
        'centro_u': HALF_MM - (y0 + y1) / 2, 'comprimento_u': y1 - y0,
        'min_u': HALF_MM - y1, 'max_u': HALF_MM - y0,
        'centro_z': (z0 + z1) / 2, 'min_z': z0, 'max_z': z1, 'altura': z1 - z0,
        'meia_largura_max': max(abs(x0), abs(x1)),
    }[campo]


def junta(med, nome, z, perto):
    grupos = med['juntas_u_por_z'].get(nome, {}).get(z)
    if not grupos:
        raise KeyError(f'junta sem vértices: {nome} em z = {z}')
    return min(grupos, key=lambda u: abs(u - perto))


def estacao(lista, u):
    return min(range(len(lista)), key=lambda i: abs(lista[i] - u))


def carater(med, u, coluna):
    pts = [p for p in med['linha_carater']['pontos'] if p[1] is not None]
    p = min(pts, key=lambda p: abs(p[0] - u))
    return p[coluna]


def arco(med, eixo, ang):
    for a, r, _ in med['arcos']['angulos_e_raio_e_meia_largura'][eixo]:
        if a == ang:
            return r
    raise KeyError(f'arco {eixo} sem ângulo {ang}')


def fundo(med, x, u):
    f = med['fundo']
    lin = f['linhas'][x]
    i = min(range(len(lin)), key=lambda i: abs(HALF_MM / 1000 - (f['y_inicio'] - f['passo'] * i) - u))
    if lin[i] is None:
        raise KeyError(f'fundo sem ponto em x = {x}, u = {u}')
    return lin[i][0]


def meia(med, u, z):
    g = med['meia_largura']
    i = estacao([HALF_MM / 1000 - y for y in g['y']], u)
    k = estacao(g['z'], z)
    return g['valor'][i][k]


def silhueta_planta(med):
    """Meia-largura da silhueta em planta (máximo em z) por estação u, em mm."""
    g = med['meia_largura']
    return [(HALF_MM / 1000 - y, max((v for v in lin if v is not None), default=None))
            for y, lin in zip(g['y'], g['valor'])]


def cintura(med):
    """Cintura em planta: queda da silhueta mais estreita das portas (u 1,40 a 2,80) em relação
    à silhueta mais larga do carro, em porcentagem (critério de 1,5 a 3% da OS-HMI-3D-30)."""
    s = [(u, v) for u, v in silhueta_planta(med) if v is not None]
    larga = max(v for _, v in s)
    portas = min(v for u, v in s if 1.40 <= u <= 2.80)
    return round((larga - portas) / larga * 100, 2)


def silhueta(med, u):
    lista = silhueta_planta(med)
    i = estacao([x for x, _ in lista], u)
    return lista[i][1]


def janela(med, u):
    """Altura em que a pintura da porta termina e começa a vedação ou o vidro (linha da janela)."""
    lista = med['janelas_perfil']
    i = estacao([x for x, _ in lista], u)
    trechos = lista[i][1]
    if not trechos or trechos[0][0] != 'pintura':
        raise KeyError(f'sem pintura no início do perfil em u = {u}')
    return trechos[0][2]


def perfil(med, u):
    """Forma da lateral numa estação: linha de caráter, queda, ombro acima e convexidades."""
    P = med['perfil_lateral']
    i = estacao(P['u'], u)
    vals = P['meia_largura'][i]
    z = np.array([P['z_inicio'] + P['passo'] * k for k in range(len(vals))])
    ok = np.array([v is not None for v in vals])
    if ok.sum() < 60:
        raise KeyError(f'perfil lateral sem pontos em u = {u}')
    idx = np.flatnonzero(ok)
    # trecho contínuo mais longo
    cortes = np.flatnonzero(np.diff(idx) > 1)
    trechos = np.split(idx, cortes + 1)
    t = max(trechos, key=len)
    zz = z[t]
    w = np.array([vals[k] for k in t]) / 1000
    ker = np.array([1, 4, 6, 4, 1], float) / 16
    ws = np.convolve(np.pad(w, 2, mode='edge'), ker, 'valid')
    d1 = np.gradient(ws, P['passo'])
    d2 = np.gradient(d1, P['passo'])
    topo = zz[-1]
    faixa = (zz >= .74) & (zz <= min(1.06, topo - .01))
    if faixa.sum() < 8:
        raise KeyError(f'perfil lateral sem a faixa da linha de caráter em u = {u}')
    j = int(np.flatnonzero(faixa)[np.argmin(d2[faixa])])
    zl = zz[j]

    def media(a, b, arr):
        s = (zz >= zl + a) & (zz <= zl + b)
        return float(arr[s].mean()) if s.any() else float('nan')

    acima = (zz >= zl + .030) & (zz <= topo - .015)
    rasa = (zz >= zl + .010) & (zz <= topo - .015)
    abaixo = (zz >= zl - .20) & (zz <= zl - .010)
    return {
        'z_linha': round(zl * 1000, 1),
        'curvatura_linha': round(float(d2[j]), 1),
        'queda_40': round((np.interp(zl - .02, zz, ws) - np.interp(zl + .02, zz, ws)) * 1000, 2),
        'inclinacao_acima': round(media(.010, .035, d1), 3),
        'inclinacao_minima_acima': round(float(d1[rasa].max()), 3) if rasa.any() else None,
        'segunda_convexidade': round(float(max(0, -d2[acima].min())), 1) if acima.any() else 0.0,
        'topo_da_peca': round(topo * 1000, 1),
        'largura_abaixo': round(float(ws[abaixo].max()) * 1000, 1) if abaixo.any() else None,
    }


def valor(med, chave):
    """Lê uma métrica. Formatos aceitos estão em conferencia/README.md."""
    if chave.startswith('cotas.'):
        return med['cotas'][chave[6:]]
    if chave == 'simetria':
        return med['simetria']['maior_diferenca_mm']
    if chave == 'cintura_planta_pct':
        return cintura(med)
    partes = chave.split('|')
    tipo = partes[0]
    if tipo == 'peca':
        return valor_peca(med, partes[1], partes[2])
    if tipo == 'junta':
        return junta(med, partes[1], partes[2], float(partes[3]))
    if tipo == 'carater':
        return carater(med, float(partes[1]), 1)
    if tipo == 'carater_queda':
        return carater(med, float(partes[1]), 2)
    if tipo == 'arco':
        return arco(med, partes[1], int(partes[2]))
    if tipo == 'fundo':
        return fundo(med, partes[1], float(partes[2]))
    if tipo == 'meia':
        return meia(med, float(partes[1]), float(partes[2]))
    if tipo == 'perfil':
        return perfil(med, float(partes[1]))[partes[2]]
    if tipo == 'silhueta':
        return silhueta(med, float(partes[1]))
    if tipo == 'janela':
        return janela(med, float(partes[1]))
    if tipo == 'lisura':
        return med['lisura'][partes[1]][partes[2]][0]
    raise KeyError(f'chave desconhecida: {chave}')


# ----------------------------------------------------------------------------- travas e alvos

def dentro(v, a):
    """Distância até a faixa permitida: 0 dentro dela."""
    d = 0.0
    if 'alvo' in a:
        d = max(d, abs(v - a['alvo']) - a.get('tol', 0))
    if 'min' in a:
        d = max(d, a['min'] - v)
    if 'max' in a:
        d = max(d, v - a['max'])
    return d


def conferir_alvo(a, med, pedidos):
    """Devolve (valor mostrado, situação, falha obrigatória, detalhe)."""
    obrigatorio = a['estado'] == 'TRAVADO' or (a['estado'] == 'PENDENTE' and a.get('pedido') in pedidos)
    if 'serie' in a:
        piores, n_fora = None, 0
        for pt in a['pontos']:
            regra = {**{k: a[k] for k in ('tol',) if k in a}, **pt}
            try:
                v = valor(med, a['serie'].format(u=pt['u']))
            except (KeyError, IndexError, ValueError):
                v = None
            d = math.inf if v is None else dentro(v, regra)
            if d > 0:
                n_fora += 1
            if piores is None or d > piores[0]:
                piores = (d, pt['u'], v, regra)
        d, u, v, regra = piores
        detalhe = f'pior ponto u = {u}: {fmt(v)} para {faixa_txt(regra)}'
        if n_fora:
            return v, f'FORA em {n_fora} de {len(a["pontos"])}; {detalhe}', obrigatorio, detalhe
        return v, f'ok nos {len(a["pontos"])} pontos', False, detalhe
    try:
        v = valor(med, a['chave'])
    except (KeyError, IndexError, ValueError) as e:
        return None, f'sem valor ({e})', obrigatorio, ''
    if v is None:
        return None, 'sem valor', obrigatorio, ''
    ok = dentro(v, a) <= 0
    return v, ('ok' if ok else 'FORA'), (obrigatorio and not ok), ''


def faixa_txt(a):
    if 'serie' in a:
        return 'série (ver alvos.json)'
    if 'alvo' in a:
        return f"{a['alvo']} ± {a.get('tol', 0)}"
    lo, hi = a.get('min'), a.get('max')
    if lo is not None and hi is not None:
        return f'{lo} a {hi}'
    return f'≥ {lo}' if lo is not None else f'≤ {hi}'


# ----------------------------------------------------------------------------- regressão

def item(secao, onde, base, novo, u=None, z=None, peca_nome=None, locais=None):
    """Uma diferença. `locais` lista os pontos (u, z) que precisam estar dentro de alguma zona;
    sem ela, vale (u, z)."""
    numerico = isinstance(base, (int, float)) and isinstance(novo, (int, float))
    delta = novo - base if numerico else math.inf
    it = {'secao': secao, 'onde': onde, 'base': base, 'novo': novo, 'delta': delta,
          'u': u, 'z': z, 'peca': peca_nome, 'locais': locais or [(u, z)], 'salto': False}
    lim = SALTO_MM.get(secao)
    if lim is not None and numerico and abs(delta) > lim:
        it['salto'] = True
    return it


def mais_perto(vb, vn, origem_alta):
    """Ponto de impacto mais próximo da origem do raio: é onde a geometria mudou. Quando o raio
    passa a ir mais longe, a superfície do impacto antigo sumiu; quando para antes, surgiu uma
    superfície no impacto novo."""
    vals = [v for v in (vb, vn) if v is not None]
    return max(vals) if origem_alta else min(vals)


def diferencas(b, n):
    out = []
    # cotas
    for k, vb in b['cotas'].items():
        vn = n['cotas'].get(k)
        if isinstance(vb, (int, float)) and isinstance(vn, (int, float)):
            tol = TOL['cotas_graus'] if k.endswith('_graus') else TOL['cotas']
            if abs(vn - vb) > tol:
                out.append(item('cotas', k, vb, vn))
        elif vb != vn:
            out.append(item('cotas', k, vb, vn))
    # peças
    for nome in sorted(set(b['pecas']) | set(n['pecas'])):
        pb, pn = b['pecas'].get(nome), n['pecas'].get(nome)
        if pb is None or pn is None:
            out.append(item('pecas', 'nova' if pb is None else 'removida', None if pb is None else 'presente',
                            None if pn is None else 'presente', peca_nome=nome))
            continue
        vb = pb['min'] + pb['max'] + (pb['centroide'] or [])
        vn = pn['min'] + pn['max'] + (pn['centroide'] or [])
        d = max((abs(x - y) for x, y in zip(vb, vn)), default=0)
        if d > TOL['pecas'] or len(vb) != len(vn):
            out.append(item('pecas', 'caixa ou centroide', 0, d, peca_nome=nome))
    # meia-largura
    g, h = b['meia_largura'], n['meia_largura']
    for i, y in enumerate(g['y']):
        for k, z in enumerate(g['z']):
            vb, vn = g['valor'][i][k], h['valor'][i][k]
            if vb is None and vn is None:
                continue
            if vb is None or vn is None or abs(vn - vb) > TOL['meia_largura']:
                out.append(item('meia_largura', f'u {HALF_MM / 1000 - y:.3f}, z {z:.3f}', vb, vn,
                                u=HALF_MM / 1000 - y, z=z))
    # perfil lateral fino
    if 'perfil_lateral' in b and 'perfil_lateral' in n:
        P, Q = b['perfil_lateral'], n['perfil_lateral']
        for i, u in enumerate(P['u']):
            for k, (vb, vn) in enumerate(zip(P['meia_largura'][i], Q['meia_largura'][i])):
                z = P['z_inicio'] + P['passo'] * k
                if vb is None and vn is None:
                    continue
                if vb is None or vn is None or abs(vn - vb) > TOL['perfil_lateral']:
                    out.append(item('perfil_lateral', f'u {u:.2f}, z {z:.4f}', vb, vn, u=u, z=z))
    # topo
    for x, lin in b['topo']['linhas'].items():
        for i, (pb, pn) in enumerate(zip(lin, n['topo']['linhas'][x])):
            u = HALF_MM / 1000 - (b['topo']['y_inicio'] - b['topo']['passo'] * i)
            vb, vn = (pb or [None])[0], (pn or [None])[0]
            if vb is None and vn is None:
                continue
            if vb is None or vn is None or abs(vn - vb) > TOL['topo']:
                zz = mais_perto(vb, vn, True) / 1000
                out.append(item('topo', f'x {x}, u {u:.2f}', vb, vn, u=u, z=zz))
    # pontas
    for x, d in b['pontas']['linhas'].items():
        for lado in ('frente', 'traseira'):
            for k, (pb, pn) in enumerate(zip(d[lado], n['pontas']['linhas'][x][lado])):
                z = b['pontas']['z_inicio'] + b['pontas']['passo'] * k
                vb, vn = (pb or [None])[0], (pn or [None])[0]
                if vb is None and vn is None:
                    continue
                if vb is None or vn is None or abs(vn - vb) > TOL['pontas']:
                    yy = mais_perto(vb, vn, lado == 'frente') / 1000
                    out.append(item('pontas', f'{lado}, x {x}, z {z:.2f}', vb, vn,
                                    u=HALF_MM / 1000 - yy, z=z))
    # fundo
    for x, lin in b['fundo']['linhas'].items():
        for i, (pb, pn) in enumerate(zip(lin, n['fundo']['linhas'][x])):
            u = HALF_MM / 1000 - (b['fundo']['y_inicio'] - b['fundo']['passo'] * i)
            vb, vn = (pb or [None])[0], (pn or [None])[0]
            if vb is None and vn is None:
                continue
            if vb is None or vn is None or abs(vn - vb) > TOL['fundo']:
                zz = mais_perto(vb, vn, False) / 1000
                out.append(item('fundo', f'x {x}, u {u:.2f}', vb, vn, u=u, z=zz))
    # arcos
    eixos = {'dianteira': (b['cotas']['eixo_dianteiro_u'] / 1000, b['cotas']['centro_roda_z'] / 1000),
             'traseira': (b['cotas']['eixo_traseiro_u'] / 1000, b['cotas']['centro_roda_traseira_z'] / 1000)}
    for eixo, lin in b['arcos']['angulos_e_raio_e_meia_largura'].items():
        for (a, rb, _), (_, rn, _) in zip(lin, n['arcos']['angulos_e_raio_e_meia_largura'][eixo]):
            if rb is None and rn is None:
                continue
            if rb is None or rn is None or abs(rn - rb) > TOL['arcos']:
                r = (rb or rn) / 1000
                uc, zc = eixos[eixo]
                out.append(item('arcos', f'{eixo}, {a}°', rb, rn,
                                u=uc - r * math.sin(math.radians(a)), z=zc + r * math.cos(math.radians(a))))
    # janelas no perfil
    for (u, tb), (_, tn) in zip(b['janelas_perfil'], n['janelas_perfil']):
        cb = [t[0] for t in tb]
        cn = [t[0] for t in tn]
        if cb != cn:
            out.append(item('janelas_perfil', f'u {u:.2f}, sequência de faixas', '/'.join(cb), '/'.join(cn),
                            u=u, z=1.0))
            continue
        for x, y in zip(tb, tn):
            if abs(x[1] - y[1]) > TOL['janelas_perfil']:
                out.append(item('janelas_perfil', f'u {u:.2f}, início de {x[0]}', x[1], y[1], u=u, z=x[1] / 1000))
    # linha de caráter
    for pb, pn in zip(b['linha_carater']['pontos'], n['linha_carater']['pontos']):
        u = pb[0]
        if pb[1] is None and pn[1] is None:
            continue
        if pb[1] is None or pn[1] is None or abs(pn[1] - pb[1]) > TOL['linha_carater']:
            locais = [(u, v / 1000) for v in (pb[1], pn[1]) if v is not None]
            out.append(item('linha_carater', f'u {u:.2f}, altura', pb[1], pn[1], u=u,
                            z=locais[0][1], locais=locais))
        elif abs(pn[2] - pb[2]) > TOL['linha_carater_queda']:
            out.append(item('linha_carater', f'u {u:.2f}, queda em 40 mm', pb[2], pn[2], u=u, z=pb[1] / 1000))
    # juntas
    for nome, por_z in b['juntas_u_por_z'].items():
        for z, gb in por_z.items():
            gn = n['juntas_u_por_z'].get(nome, {}).get(z)
            if gn is None or len(gb) != len(gn):
                out.append(item('juntas_u_por_z', f'{nome}, z {z}, grupos', str(gb), str(gn),
                                u=gb[0] / 1000 if gb else None, z=float(z), peca_nome=nome))
                continue
            for ub, un in zip(gb, gn):
                if abs(un - ub) > TOL['juntas_u_por_z']:
                    out.append(item('juntas_u_por_z', f'{nome}, z {z}', ub, un, u=ub / 1000, z=float(z),
                                    peca_nome=nome))
    return out


def cobre(r, it, u, z):
    if it['secao'] == 'pecas':
        if 'delta_max' in r and not abs(it['delta']) <= r['delta_max']:
            return False
        return any(fnmatch(it['peca'], p) for p in r.get('pecas', ()))
    if it['secao'] == 'cotas':
        return it['onde'] in r.get('cotas', ())
    secoes = r.get('secoes')
    if not secoes or ('*' not in secoes and it['secao'] not in secoes):
        return False
    if 'u' in r and (u is None or not r['u'][0] <= u <= r['u'][1]):
        return False
    if 'z' in r and (z is None or not r['z'][0] <= z <= r['z'][1]):
        return False
    if 'delta_max' in r and not abs(it['delta']) <= r['delta_max']:
        return False
    return True


def permitido(it, regras):
    """Cada local da diferença precisa estar coberto por alguma regra dos pedidos declarados."""
    return all(any(cobre(r, it, u, z) for r in regras) for u, z in it['locais'])


# ----------------------------------------------------------------------------- relatório

def fmt(v):
    if v is None:
        return '—'
    if isinstance(v, float):
        if math.isinf(v):
            return '∞'
        return f'{v:.1f}' if abs(v) >= 1 or v == 0 else f'{v:.3f}'
    return str(v)


def fmt_delta(d):
    if d['salto']:
        return f"salto ({fmt(d['delta'])}): mudou em u {d['u']:.2f}, z {d['z']:.2f}"
    if not math.isfinite(d['delta']):
        return 'apareceu' if d['base'] is None else 'sumiu' if d['novo'] is None else '≠'
    return fmt(d['delta'])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--novo', required=True)
    ap.add_argument('--base')
    ap.add_argument('--pedidos', default='')
    ap.add_argument('--alvos', default=str(AQUI / 'alvos.json'))
    ap.add_argument('--zonas', default=str(AQUI / 'zonas.json'))
    ap.add_argument('--relatorio')
    ap.add_argument('--limite', type=int, default=12, help='itens listados por seção')
    o = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    novo = carregar(o.novo)
    base = carregar(o.base) if o.base else None
    alvos = carregar(o.alvos)
    zonas = carregar(o.zonas)
    pedidos = [p.strip() for p in o.pedidos.split(',') if p.strip()]
    desconhecidos = [p for p in pedidos if p not in zonas['pedidos']]
    if desconhecidos:
        print('Pedidos sem zona definida em zonas.json:', ', '.join(desconhecidos))
        return 2

    def origem(m):
        sha = m.get('arquivo_sha256')
        return f'`{m.get("arquivo")}` (formato {m.get("formato")}' + (f', SHA-256 {sha[:16]}…)' if sha else ')')

    linhas = ['# Conferência de travas e regressão', '', f'- Novo: {origem(novo)}']
    if base:
        linhas.append(f'- Base: {origem(base)}')
    linhas.append(f'- Pedidos declarados: {", ".join(pedidos) or "nenhum"}')
    linhas.append('')
    falhas = 0

    # 1. Travas e alvos
    for estado, titulo in (('TRAVADO', 'Travas (não podem mudar)'),
                           ('PENDENTE', 'Alvos dos pedidos'),
                           ('INFORMATIVO', 'Referências informativas')):
        lista = [a for a in alvos['alvos'] if a['estado'] == estado]
        if not lista:
            continue
        linhas += [f'## {titulo}', '', '| Id | Pedido | Medida | Faixa | Valor | Situação |',
                   '| --- | --- | --- | --- | ---: | --- |']
        for a in lista:
            v, sit, falha, _ = conferir_alvo(a, novo, pedidos)
            if falha:
                falhas += 1
                sit = f'**FALHA** ({sit})'
            elif estado == 'PENDENTE' and sit.startswith('FORA'):
                sit = 'pendente: ' + sit
            linhas.append(f"| {a['id']} | {a.get('pedido', '—')} | {a['descricao']} | {faixa_txt(a)} "
                          f"| {fmt(v)} | {sit} |")
        linhas.append('')

    # Onde ficam as dobras e os sulcos (seção lisura do novo mestre)
    if 'lisura' in novo:
        l = novo['lisura']
        linhas += ['## Lisura da lateral E', '',
                   f"Desvio em relação à corda de ±{l['meia_corda_mm']['u']:.0f} mm em u e ±{l['meia_corda_mm']['z']:.0f} mm "
                   f"em z. Grupos com |desvio| acima de {l['limiar_grupo_mm']} mm; no eixo z, só concavidades. "
                   'Positivo é convexo.', '']
        grupos = [(e, g) for e in ('u', 'z') for g in l[e]['grupos']]
        if grupos:
            linhas += ['| Eixo | u (m) | z (m) | Pontos | Pior desvio (mm) em u, z |', '| --- | --- | --- | ---: | --- |']
            for e, g in grupos[:o.limite]:
                d, u, z = g['pior']
                linhas.append(f"| {e} | {g['u'][0]:.3f}–{g['u'][1]:.3f} | {g['z'][0]:.2f}–{g['z'][1]:.2f} | {g['n']} "
                              f"| {d:+.2f} em {u:.3f}, {z:.2f} |")
            if len(grupos) > o.limite:
                linhas.append(f'| … mais {len(grupos) - o.limite} | | | | |')
        else:
            linhas.append('Nenhum grupo acima do limiar.')
        linhas.append('')

    # 2. Regressão por zona
    if base:
        if base.get('formato') != novo.get('formato'):
            linhas += [f'> Formatos diferentes ({base.get("formato")} e {novo.get("formato")}). '
                       'Seções ausentes em um dos lados não foram comparadas.', '']
        regras = [r for p in pedidos for r in zonas['pedidos'][p]['regras']]
        difs = diferencas(base, novo)
        marca = [permitido(d, regras) for d in difs]
        fora = [d for d, ok in zip(difs, marca) if not ok]
        dentro = [d for d, ok in zip(difs, marca) if ok]
        linhas += ['## Regressão contra a base', '',
                   f'{len(difs)} diferenças acima da tolerância: {len(dentro)} dentro das zonas '
                   f'dos pedidos declarados e {len(fora)} fora delas.', '']
        secoes = sorted({d['secao'] for d in difs})
        if secoes:
            linhas += ['| Seção | Dentro das zonas | Fora das zonas | Maior variação fora (mm) |',
                       '| --- | ---: | ---: | ---: |']
            for s in secoes:
                fs = [d for d in fora if d['secao'] == s]
                ds = [d for d in dentro if d['secao'] == s]
                finitos = [abs(d['delta']) for d in fs if not d['salto'] and math.isfinite(d['delta'])]
                maior = fmt(max(finitos)) if finitos else ('—' if not fs else '')
                extras = [f'{n} {t}' for n, t in ((sum(d['salto'] for d in fs), 'salto(s)'),
                                                  (sum(not d['salto'] and not math.isfinite(d['delta'])
                                                       for d in fs), 'sem valor ou texto')) if n]
                if extras:
                    maior = ', '.join(([maior] if maior not in ('', '—') else []) + extras)
                linhas.append(f'| {s} | {len(ds)} | {len(fs)} | {maior} |')
            linhas.append('')
        if fora:
            falhas += len(fora)
            linhas += ['### Mudanças fora das zonas (corrigir ou abrir pedido)', '']
            for s in secoes:
                fs = sorted((d for d in fora if d['secao'] == s),
                            key=lambda d: (not d['salto'], -abs(d['delta']) if math.isfinite(d['delta']) else 0))
                if not fs:
                    continue
                linhas += [f'**{s}** ({len(fs)})', '', '| Onde | Peça | Base | Novo | Δ |',
                           '| --- | --- | ---: | ---: | ---: |']
                for d in fs[:o.limite]:
                    linhas.append(f"| {d['onde']} | {d['peca'] or ''} | {fmt(d['base'])} | {fmt(d['novo'])} "
                                  f"| {fmt_delta(d)} |")
                if len(fs) > o.limite:
                    linhas.append(f'| … mais {len(fs) - o.limite} | | | | |')
                linhas.append('')

    linhas += ['## Resultado', '',
               'PASSOU' if not falhas else f'FALHOU: {falhas} item(ns). Veja as tabelas acima.', '']
    texto = '\n'.join(linhas)
    print(texto)
    if o.relatorio:
        Path(o.relatorio).parent.mkdir(parents=True, exist_ok=True)
        Path(o.relatorio).write_text(texto, encoding='utf-8')
    return 1 if falhas else 0


if __name__ == '__main__':
    sys.exit(main())
