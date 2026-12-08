"""Antes e depois de duas rodadas de fotos.py: imagens lado a lado e mapa do que mudou.

Uso, na raiz do repositório:

    tools/blender/blender-4.5.17-windows-x64/blender.exe -b --factory-startup \
        --python-exit-code 1 --python projects/os/hmi/assets/cronos-2024/conferencia/painel.py -- \
        <pasta_antes> <pasta_depois> <pasta_saida> [--limiar 0.06]

- <pasta_antes> e <pasta_depois> são pastas geradas por fotos.py, cada uma com o seu fotos.json.
  Rode as duas com as mesmas opções (vistas, modo, --rapido), senão os tamanhos não batem.
- Compara as vistas e os renders `foto-<foto>-modelo.png` que existem nas duas pastas.
- `--limiar`: diferença mínima de cor (0 a 1, no maior canal, média 3 x 3) para contar como
  mudança. O padrão 0,06 fica acima do ruído do Cycles com denoising em 8 a 32 amostras.

Saídas na pasta de saída:
    <nome>-antes-depois.png   antes à esquerda, depois à direita;
    <nome>-mudancas.png       depois em cinza claro, com os pixels que mudaram em magenta;
    painel.md e painel.json   fração de pixels alterados e trechos das mudanças. Nas vistas
                              ortográficas de perfil, os trechos saem em u e z (metros); nas
                              demais, em pixels.

O script só lê as imagens das duas pastas. Não abre nem altera o .blend.
"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

HALF = 2.182
SEPARADOR = 6


def opcoes():
    a = sys.argv[sys.argv.index('--') + 1:]
    if len(a) < 3:
        raise SystemExit('uso: painel.py -- <pasta_antes> <pasta_depois> <pasta_saida> [--limiar 0.06]')
    o = {'antes': Path(a[0]).resolve(), 'depois': Path(a[1]).resolve(), 'saida': Path(a[2]).resolve(),
         'limiar': .06}
    i = 3
    while i < len(a):
        if a[i] == '--limiar':
            o['limiar'] = float(a[i + 1])
            i += 2
        else:
            raise SystemExit(f'opção desconhecida: {a[i]}')
    return o


def ler_json(pasta):
    p = pasta / 'fotos.json'
    if not p.exists():
        raise SystemExit(f'sem fotos.json em {pasta}: gere a pasta com fotos.py')
    return json.loads(p.read_text(encoding='utf-8'))


def imagem(path):
    im = bpy.data.images.load(str(path))
    try:
        w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()  # linha 0 no topo
    finally:
        bpy.data.images.remove(im)
    return a


def salvar(a, path):
    h, w = a.shape[:2]
    im = bpy.data.images.new('painel', w, h, alpha=True)
    im.pixels = np.ascontiguousarray(a[::-1]).ravel()
    im.filepath_raw = str(path)
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def media_3x3(d):
    p = np.pad(d, 1, mode='edge')
    h, w = d.shape
    return sum(p[i:i + h, j:j + w] for i in range(3) for j in range(3)) / 9


def trechos(ativo, folga=4, minimo=3):
    """Trechos contínuos de índices ativos, unindo buracos de até `folga` posições."""
    idx = np.flatnonzero(ativo)
    if not idx.size:
        return []
    out = [[idx[0], idx[0]]]
    for k in idx[1:]:
        if k - out[-1][1] <= folga + 1:
            out[-1][1] = k
        else:
            out.append([k, k])
    return [(int(a), int(b)) for a, b in out if b - a + 1 >= minimo]


def para_modelo(info):
    """Conversão de pixel para (u, z) nas vistas ortográficas de perfil; None nas demais."""
    if info.get('tipo') != 'orto' or 'mm_por_px' not in info:
        return None
    olho, alvo = info['olho'], info['alvo']
    if abs(olho[1] - alvo[1]) > 1e-6 or abs(olho[0]) < 1:
        return None  # só perfil: câmera sobre o eixo x, olhando para o centro
    s = info['mm_por_px'] / 1000
    w, h = info['largura_px'], info['altura_px']
    sinal = 1 if olho[0] < 0 else -1  # lado esquerdo: a frente (+y) fica à esquerda da imagem
    zc = alvo[2]

    def u(col):
        return HALF + sinal * (col + .5 - w / 2) * s

    def z(lin):
        return zc + (h / 2 - (lin + .5)) * s
    return u, z


def comparar(nome, a, b, limiar, info):
    d = np.abs(a[..., :3] - b[..., :3]).max(2)
    m = media_3x3(d) > limiar
    frac = float(m.mean())
    lado = np.concatenate([a, np.tile(np.array([.12, .12, .12, 1], np.float32), (a.shape[0], SEPARADOR, 1)), b], 1)
    lado[..., 3] = 1
    cinza = (b[..., :3] @ np.array([.2126, .7152, .0722], np.float32)) * .55 + .35
    mud = np.dstack([cinza, cinza, cinza, np.ones_like(cinza)])
    mud[m] = (1, 0, 1, 1)
    res = {'imagem': nome, 'pixels_alterados_pct': round(frac * 100, 3), 'trechos': []}
    conv = para_modelo(info) if info else None
    for c0, c1 in trechos(m.sum(0) >= 3):
        linhas = np.flatnonzero(m[:, c0:c1 + 1].any(1))
        r0, r1 = int(linhas.min()), int(linhas.max())
        t = {'px': [c0, r0, c1, r1], 'pixels': int(m[r0:r1 + 1, c0:c1 + 1].sum())}
        if conv:
            fu, fz = conv
            ua, ub = sorted((fu(c0), fu(c1)))
            t['u'] = [round(ua, 3), round(ub, 3)]
            t['z'] = [round(fz(r1), 3), round(fz(r0), 3)]
        res['trechos'].append(t)
    return lado, mud, res


def main():
    o = opcoes()
    ja, jd = ler_json(o['antes']), ler_json(o['depois'])
    o['saida'].mkdir(parents=True, exist_ok=True)
    nomes = {}
    for chave, info in jd.get('vistas', {}).items():
        if chave in ja.get('vistas', {}):
            nomes[info['arquivo']] = info
    for foto in jd.get('fotos', {}):
        if foto in ja.get('fotos', {}):
            nomes[f'foto-{foto}-modelo.png'] = None
    if not nomes:
        raise SystemExit('nenhuma imagem em comum entre as duas pastas')
    relatorio = {'antes': {'pasta': str(o['antes']), 'mestre': ja.get('mestre'), 'sha256': ja.get('mestre_sha256')},
                 'depois': {'pasta': str(o['depois']), 'mestre': jd.get('mestre'), 'sha256': jd.get('mestre_sha256')},
                 'limiar': o['limiar'], 'imagens': []}
    for arquivo, info in sorted(nomes.items()):
        pa, pd = o['antes'] / arquivo, o['depois'] / arquivo
        if not pa.exists() or not pd.exists():
            relatorio['imagens'].append({'imagem': arquivo, 'erro': 'arquivo ausente em uma das pastas'})
            continue
        a, b = imagem(pa), imagem(pd)
        if a.shape != b.shape:
            relatorio['imagens'].append({'imagem': arquivo, 'erro': f'tamanhos diferentes {a.shape[:2]} e {b.shape[:2]}'})
            continue
        lado, mud, res = comparar(arquivo, a, b, o['limiar'], info)
        base = arquivo[:-4]
        salvar(lado, o['saida'] / f'{base}-antes-depois.png')
        salvar(mud, o['saida'] / f'{base}-mudancas.png')
        res['arquivos'] = [f'{base}-antes-depois.png', f'{base}-mudancas.png']
        relatorio['imagens'].append(res)
        print('PAINEL_OK', arquivo, f"{res['pixels_alterados_pct']}%")
    (o['saida'] / 'painel.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=1), encoding='utf-8')
    md = ['# Antes e depois', '',
          f"- Antes: `{relatorio['antes']['mestre']}` (SHA-256 {str(relatorio['antes']['sha256'])[:16]}…)",
          f"- Depois: `{relatorio['depois']['mestre']}` (SHA-256 {str(relatorio['depois']['sha256'])[:16]}…)",
          f"- Limiar de cor: {o['limiar']} (média 3 x 3, maior canal)", '',
          '| Imagem | Pixels alterados | Trechos das mudanças |', '| --- | ---: | --- |']
    for r in relatorio['imagens']:
        if 'erro' in r:
            md.append(f"| {r['imagem']} | — | {r['erro']} |")
            continue
        partes = []
        for t in r['trechos'][:8]:
            if 'u' in t:
                partes.append(f"u {t['u'][0]:.2f}–{t['u'][1]:.2f} m, z {t['z'][0]:.2f}–{t['z'][1]:.2f} m")
            else:
                partes.append(f"px x {t['px'][0]}–{t['px'][2]}, y {t['px'][1]}–{t['px'][3]}")
        if len(r['trechos']) > 8:
            partes.append(f"mais {len(r['trechos']) - 8}")
        md.append(f"| [{r['imagem']}]({r['arquivos'][0]}) ([mudanças]({r['arquivos'][1]})) "
                  f"| {r['pixels_alterados_pct']:.2f}% | {'; '.join(partes) or 'nenhum'} |")
    md += ['', 'Magenta marca a diferença de cor, não a direção da mudança. Confira cada trecho no par '
           'antes e depois e nas medidas de comparar.py.', '']
    (o['saida'] / 'painel.md').write_text('\n'.join(md), encoding='utf-8')
    print('PAINEL_FIM', o['saida'])


main()
