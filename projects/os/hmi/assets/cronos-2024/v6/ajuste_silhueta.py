"""Compara a silhueta lateral da casca v6 com fotos de perfil, com câmera reconstruída.

Para cada foto, informe os centros das rodas, medidos à mão em recortes ampliados com grade.
Daí sai a câmera:

- escala no plano das rodas: entre-eixos de 2,521 m (ficha);
- escala no plano central: as pontas da carroceria, extraídas das bordas da foto, para 4,364 m;
- distância D, pela razão entre as duas escalas, com o plano do cubo a 0,73 m do centro
  (hipótese: valor da v5; o efeito sobre D é proporcional);
- foco, em px: D vezes a escala no plano central;
- centro óptico no meio da imagem (hipótese, para foto não recortada), com Y e Z da câmera
  obtidos das colunas e linhas dos centros das rodas;
- sem guinada nem rolagem (hipótese, para foto de perfil).

As bordas saem do gradiente da luminância suavizada, com limiar 0,03. Para cada coluna é
registrada a primeira borda de cima para baixo; para cada linha, a primeira e a última borda.

Roda no Blender, com a casca construída. Para cada foto, grava ajuste-<foto>.json com as
diferenças em mm e ajuste-<foto>.png com as bordas da foto em azul e o modelo em vermelho.
"""

import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
REF = HERE.parent / 'referencias'
LENGTH, WHEELBASE, FRONT_AXLE = 4.364, 2.521, .843
TIRE_RADIUS = (15 * 0.0254) / 2 + 0.185 * 0.60
HUB_PLANE = .73
MAX_SIDE = 1600

# Wheel centres in pixels (front, rear), measured on gridded crops at the working size.
PHOTOS = {
    '826312': dict(file=REF / 'oficial' / 'stellantis-my23-826312.jpg',
                   wheels=((298.3, 536.7), (885.3, 534.0)),
                   note='Perfil esquerdo oficial MY23, estúdio. Usada no ajuste.'),
    'viasul': dict(file=REF / 'viasul-perfil.webp',
                   wheels=((234.5, 424.5), (715.5, 424.3)),
                   note='Perfil esquerdo de estúdio, provável oficial, republicado pela Viasul. '
                        'Conferência independente.'),
    'my26': dict(file=REF / 'oficial' / 'fiat-site-my26-fiat-cronos-lateral.webp',
                 wheels=((469.0, 558.5), (1108.0, 556.5)),
                 note='Perfil esquerdo oficial MY2026. Frente diferente do MY24; usar para teto, '
                      'colunas e traseira.'),
}


def load_gray(path):
    img = bpy.data.images.load(str(path))
    try:
        w, h = img.size
        k = min(1.0, MAX_SIDE / max(w, h))
        if k < 1:
            img.scale(int(w * k), int(h * k))
            w, h = img.size
        px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1, :, :3].copy()
    finally:
        bpy.data.images.remove(img)
    return px, px @ np.array([.2126, .7152, .0722], dtype=np.float32)


def edge_mask(lum, threshold=.03):
    k = np.array([1, 4, 6, 4, 1], dtype=np.float32)
    k /= k.sum()
    sm = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, lum)
    sm = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, sm)
    gy = np.zeros_like(sm)
    gx = np.zeros_like(sm)
    gy[1:-1] = sm[2:] - sm[:-2]
    gx[:, 1:-1] = sm[:, 2:] - sm[:, :-2]
    m = np.hypot(gx, gy) > threshold
    m[:12] = m[-12:] = False
    m[:, :15] = m[:, -15:] = False
    return m


def car_component(mask, seeds, grow=2):
    """Edge pixels connected to the car (flood fill over the mask dilated by `grow` px).

    Background noise and vignette edges form separate islands and are dropped.
    """
    h, w = mask.shape
    dil = mask.copy()
    for dy in range(-grow, grow + 1):
        for dx in range(-grow, grow + 1):
            dil[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] |=                 mask[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    seen = np.zeros_like(dil)
    stack = []
    for c, r in seeds:
        ys, xs = np.nonzero(dil[int(r) - 40:int(r) + 40, int(c) - 40:int(c) + 40])
        stack += [(int(r) - 40 + y, int(c) - 40 + x) for y, x in zip(ys, xs)]
    while stack:
        y, x = stack.pop()
        if seen[y, x] or not dil[y, x]:
            continue
        seen[y, x] = True
        for ny in (y - 1, y, y + 1):
            for nx in (x - 1, x, x + 1):
                if 0 <= ny < h and 0 <= nx < w and dil[ny, nx] and not seen[ny, nx]:
                    stack.append((ny, nx))
    return mask & seen


def photo_ends(mask, row):
    e = np.nonzero(mask[row])[0]
    return (int(e[0]), int(e[-1])) if len(e) else (None, None)


class Camera:
    def __init__(self, cfg, mask):
        h, w = mask.shape
        (c1, r1), (c2, r2) = cfg['wheels']
        px_wheel = (c2 - c1) / WHEELBASE
        rad = TIRE_RADIUS * px_wheel
        ground = int(round((r1 + r2) / 2 + rad))
        # Bumper band, z = .30 to .95 m at the wheel plane.
        rows = range(int((r1 + r2) / 2 - .65 * px_wheel), int((r1 + r2) / 2))
        ends = [photo_ends(mask, r) for r in rows]
        self.front_col = float(min(f for f, _ in ends if f is not None))
        self.rear_col = float(max(r for _, r in ends if r is not None))
        px_centre = (self.rear_col - self.front_col) / LENGTH
        q = px_wheel / px_centre
        self.D = q * HUB_PLANE / (q - 1)
        self.f = self.D * px_centre
        self.CX, self.CY = w / 2, h / 2
        depth = self.D - HUB_PLANE
        ys = [LENGTH / 2 - FRONT_AXLE, LENGTH / 2 - FRONT_AXLE - WHEELBASE]
        cam_y = float(np.mean([y + (c - self.CX) * depth / self.f for y, c in zip(ys, (c1, c2))]))
        cam_z = float(np.mean([TIRE_RADIUS + (r - self.CY) * depth / self.f for r in (r1, r2)]))
        self.pos = Vector((-self.D, cam_y, cam_z))
        self.ground = ground

    def ray(self, col, row):
        return Vector((self.f, -(col - self.CX), -(row - self.CY))).normalized()

    def mm_per_px(self):
        return 1000 * self.D / self.f

    def u_of_col(self, col):
        return LENGTH / 2 - (self.pos.y - (col - self.CX) * self.D / self.f)

    def info(self):
        return {'D_m': round(self.D, 2), 'focal_px': round(self.f),
                'cam': [round(v, 3) for v in self.pos], 'front_col': self.front_col,
                'rear_col': self.rear_col, 'ground_row': self.ground}


def first_hit(probe, start, stop, step=2.0):
    """Scan from outside the car inwards, then refine the first hit to 1/4 px."""
    sign = 1 if stop > start else -1
    prev, cur = start, start
    while (cur - stop) * sign < 0:
        if probe(cur):
            lo, hi = prev, cur
            while abs(hi - lo) > 0.25:
                mid = (lo + hi) / 2
                if probe(mid):
                    hi = mid
                else:
                    lo = mid
            return hi
        prev, cur = cur, cur + sign * step
    return None


def compare(name, objects=('Casca v6',)):
    cfg = PHOTOS[name]
    px, lum = load_gray(cfg['file'])
    mask = car_component(edge_mask(lum), cfg['wheels'])
    cam = Camera(cfg, mask)
    h, w = mask.shape
    scene = bpy.context.scene
    hidden = {ob.name: ob.hide_viewport for ob in scene.objects}
    for ob in scene.objects:
        ob.hide_viewport = ob.name not in objects
    dg = bpy.context.evaluated_depsgraph_get()
    hit = lambda c, r: scene.ray_cast(dg, cam.pos, cam.ray(c, r))[0]
    row_of = lambda z: cam.CY - (z - cam.pos.z) * cam.f / cam.D
    try:
        step = max(4, int(w / 120))
        roof_row = max(12, int(row_of(1.62)))
        tops = []
        for col in range(int(cam.front_col) + step, int(cam.rear_col) - step // 2, step):
            e = np.nonzero(mask[roof_row:cam.ground, col])[0]
            p = int(e[0]) + roof_row if len(e) else None
            tops.append((col, p, first_hit(lambda r: hit(col, r), float(roof_row), float(cam.ground))))
        ends = []
        for row in range(int(row_of(1.15)), cam.ground - step, step):
            pf, pr = photo_ends(mask, row)
            mf = first_hit(lambda c: hit(c, row), 20.0, w / 2)
            mr = first_hit(lambda c: hit(c, row), w - 20.0, w / 2)
            ends.append((row, pf, mf, pr, mr))
    finally:
        for ob in scene.objects:
            ob.hide_viewport = hidden[ob.name]
    mm = cam.mm_per_px()
    z_of = lambda r: round(cam.pos.z - (r - cam.CY) * cam.D / cam.f, 3)
    d = lambda a, b: None if a is None or b is None else round((a - b) * mm)
    report = {
        'photo': str(cfg['file'].relative_to(HERE.parent)).replace('\\', '/'),
        'note': cfg['note'], 'camera': cam.info(),
        # top: positive = model above the photo; front/rear: positive = model beyond the photo.
        'top': [{'col': c, 'u_m': round(cam.u_of_col(c), 3), 'delta_mm': d(p, m)} for c, p, m in tops],
        'front': [{'row': r, 'z_m': z_of(r), 'delta_mm': d(pf, mf)} for r, pf, mf, _, _ in ends],
        'rear': [{'row': r, 'z_m': z_of(r), 'delta_mm': d(mr, pr)} for r, _, _, pr, mr in ends],
    }
    return report, px, tops, ends


def overlay(px, tops, ends, out):
    h, w = px.shape[:2]
    img = np.concatenate([px, np.ones((h, w, 1), np.float32)], axis=2)

    def dot(col, row, rgb):
        if col is None or row is None:
            return
        c, r = int(round(col)), int(round(row))
        img[max(0, r - 1):r + 2, max(0, c - 1):c + 2] = (*rgb, 1)

    for c, p, m in tops:
        dot(c, p, (0, .3, 1))
        dot(c, m, (1, 0, 0))
    for r, pf, mf, pr, mr in ends:
        for v in (pf, pr):
            dot(v, r, (0, .3, 1))
        for v in (mf, mr):
            dot(v, r, (1, 0, 0))
    res = bpy.data.images.new('ajuste', w, h)
    res.pixels = img[::-1].ravel()
    res.filepath_raw = str(out)
    res.file_format = 'PNG'
    res.save()
    bpy.data.images.remove(res)


def summary(report, u_range=(.05, 4.25), skip=()):
    """Mean and max absolute deviation (mm) for top, front and rear."""
    def stats(values):
        v = [abs(x) for x in values if x is not None]
        return {'mean': round(sum(v) / len(v)) if v else None, 'max': max(v) if v else None,
                'n': len(v)}
    top = [t['delta_mm'] for t in report['top']
           if u_range[0] < t['u_m'] < u_range[1] and not any(a < t['u_m'] < b for a, b in skip)]
    zr = lambda e: .28 < e['z_m'] < 1.10
    return {'top': stats(top), 'front': stats([e['delta_mm'] for e in report['front'] if zr(e)]),
            'rear': stats([e['delta_mm'] for e in report['rear'] if zr(e)])}


def run(names=tuple(PHOTOS), objects=('Casca v6',), folder=HERE, prefix='ajuste'):
    """Measure the given objects; also used for the v5 (folder medicao-v5, OS-HMI-3D-14)."""
    out = {}
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    for name in names:
        report, px, tops, ends = compare(name, objects)
        # The antenna base sits around u = 3.0 m.
        report['summary'] = summary(report, skip=((2.9, 3.15),))
        (folder / f'{prefix}-{name}.json').write_text(
            json.dumps(report, indent=1, ensure_ascii=False), encoding='utf-8')
        overlay(px, tops, ends, folder / f'{prefix}-{name}.png')
        out[name] = report
    return out
