"""Recorta e amplia imagens com grade de pixels, para medir à mão fotos e renders.

Uso:

    blender -b --factory-startup --python recortar.py -- <origem> <destino> x0 y0 x1 y1 escala [grade]

- Coordenadas em pixels da imagem de origem, com origem no canto superior esquerdo.
- `grade` é o passo da grade fina em pixels da origem. O padrão é 10, e 0 desliga a grade.
  As linhas fortes ficam a cada 5 passos e caem nos múltiplos de 5 x grade, contados na
  imagem inteira. Por exemplo, com grade 10, as linhas fortes ficam em x = 300, 350 etc.
- Grupos de 7 ou 8 argumentos podem se repetir. Cada grupo começa pelo caminho da origem.
- `--max-lado N`, antes dos grupos, reduz cada origem para que o lado maior tenha N pixels
  antes de recortar. Use `--max-lado 1200` para trabalhar nas coordenadas das fotos de
  `v6/ajuste_silhueta.py` e de `fotos.py` (a mesma redução de `load_gray`).
"""

import sys

import bpy
import numpy as np


def grupos(args):
    i = 0
    while i < len(args):
        g = args[i:i + 8]
        if len(g) == 8 and not g[7].replace('.', '').isdigit():
            g = g[:7]
        yield g
        i += len(g)


def recortar(src, dst, x0, y0, x1, y1, escala, grade=10, max_lado=0):
    im = bpy.data.images.load(src)
    w, h = im.size
    if max_lado and max(w, h) > max_lado:
        k = max_lado / max(w, h)
        im.scale(int(w * k), int(h * k))
        w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]  # linha 0 no topo
    bpy.data.images.remove(im)
    c = a[y0:y1, x0:x1].copy()
    k = int(escala)
    c = np.repeat(np.repeat(c, k, 0), k, 1)
    if grade:
        for gx in range((x0 // grade + 1) * grade, x1, grade):
            forte = gx % (5 * grade) == 0
            col = (gx - x0) * k
            cor = np.array([1, .15, .1, 1]) if forte else np.array([0, .9, 1, 1])
            alfa = .85 if forte else .35
            c[:, col] = c[:, col] * (1 - alfa) + cor * alfa
        for gy in range((y0 // grade + 1) * grade, y1, grade):
            forte = gy % (5 * grade) == 0
            lin = (gy - y0) * k
            cor = np.array([1, .15, .1, 1]) if forte else np.array([0, .9, 1, 1])
            alfa = .85 if forte else .35
            c[lin, :] = c[lin, :] * (1 - alfa) + cor * alfa
    c[..., 3] = 1
    hh, ww = c.shape[:2]
    out = bpy.data.images.new('recorte', ww, hh, alpha=True)
    out.pixels = c[::-1].ravel()
    out.filepath_raw = dst
    out.file_format = 'PNG'
    out.save()
    bpy.data.images.remove(out)
    print('RECORTE_OK', dst, f'origem ({x0},{y0}) a ({x1},{y1}), escala {k}, grade {grade}')


args = sys.argv[sys.argv.index('--') + 1:]
max_lado = 0
if args and args[0] == '--max-lado':
    max_lado, args = int(args[1]), args[2:]
for g in grupos(args):
    src, dst, x0, y0, x1, y1, s = g[:7]
    grade = int(g[7]) if len(g) > 7 else 10
    recortar(src, dst, int(x0), int(y0), int(x1), int(y1), float(s), grade, max_lado)
