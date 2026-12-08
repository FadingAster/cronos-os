"""Cronos MY2024 v6 · casca da carroceria em gaiola de quads com subdivisão.

Metros, frente em +Y, piso em Z = 0. A gaiola cobre a metade esquerda (x <= 0) e o
modificador Mirror fecha a outra metade. As seções têm pontos com papel fixo (soleira,
ponto mais largo, ombro, cintura, calha do teto e centro), para que os loops sigam as
linhas do carro. As estações vêm das tabelas calibradas na v5 (arquivada em
tools/blender/cronos-v5-procedural-final).
"""

from bisect import bisect_right
from math import cos, pi, sin

import bpy

LENGTH = 4.364
WIDTH = 1.726
HEIGHT = 1.511
FRONT_AXLE = 0.843
REAR_AXLE = FRONT_AXLE + 2.521
TIRE_RADIUS = (15 * 0.0254) / 2 + 0.185 * 0.60

# u, deck centre z, deck edge z, shoulder half-width, widest, sill half-width, sill z.
BODY = (
    (0.000, .812, .799, .740, .759, .670, .246),
    (0.145, .839, .818, .767, .796, .718, .189),
    (0.365, .897, .858, .796, .839, .754, .202),
    (0.650, .965, .921, .827, .857, .760, .219),
    (0.843, 1.005, .951, .827, .863, .761, .227),
    (1.120, 1.043, .964, .812, .849, .754, .228),
    (1.360, 1.051, .978, .799, .829, .748, .222),
    (1.900, 1.035, .989, .791, .815, .741, .220),
    (2.380, 1.054, 1.006, .796, .822, .748, .221),
    (2.850, 1.081, 1.027, .815, .844, .753, .225),
    (3.364, 1.126, 1.051, .827, .863, .772, .233),
    (3.730, 1.150, 1.075, .810, .848, .762, .253),
    (4.025, 1.142, 1.064, .785, .831, .735, .282),
    (4.215, 1.123, 1.034, .765, .817, .711, .305),
    (LENGTH, 1.107, 1.014, .737, .787, .683, .325),
)
# u, roof centre z, roof rail z, roof half-width, glass half-width at belt, belt z.
CABIN = (
    (1.060, 1.037, .989, .669, .676, .988),
    (1.220, 1.147, 1.083, .655, .724, .980),
    (1.455, 1.291, 1.230, .628, .751, .983),
    (1.735, 1.435, 1.360, .598, .756, .994),
    (1.955, 1.482, 1.422, .597, .755, 1.002),
    (2.230, 1.506, 1.452, .603, .756, 1.013),
    (2.470, HEIGHT, 1.461, .607, .758, 1.021),
    (2.718, 1.504, 1.450, .610, .766, 1.031),
    (2.955, 1.498, 1.444, .608, .767, 1.042),
    (3.155, 1.468, 1.403, .610, .769, 1.051),
    (3.341, 1.415, 1.336, .611, .771, 1.061),
    (3.545, 1.326, 1.253, .625, .759, 1.070),
    (3.780, 1.217, 1.157, .633, .700, 1.075),
    (3.865, 1.178, 1.123, .648, .665, 1.066),
)
# Plan-view rounding of the ends: depth (m) and superellipse exponent, fitted by rays
# against v5 at z = .40-.80 m (mean deviation 17 mm front, 8 mm rear).
NOSE = (.30, 2.2)
TAIL = (.34, 2.4)
# Side-view setback of the extreme centre line from the end plane, by height. Fitted to the
# camera-matched official profile (stellantis-my23-826312, ajuste_silhueta.py); the v5 tables
# are kept in v6/README.md. Both tables are shifted out by 10.5 mm (front) and 12.5 mm (rear)
# so the subdivided shell keeps the 4.364 m length of the data sheet.
NOSE_SETBACK = ((0.19,0.0595),(0.25,0.0395),(0.32,0.0475),(0.365,0.0295),(0.43,-0.0025),
                (0.51,-0.0025),(0.56,0.0345),(0.6,0.0535),(0.72,0.0535),(0.75,0.0745),
                (0.775,0.1065),(0.8,0.1505),(0.83,0.1995),(0.855,0.2575),(0.88,0.2995),
                (1.2,0.5895))
TAIL_SETBACK = ((0.23,0.3075),(0.29,0.1975),(0.32,0.1175),(0.35,0.0875),(0.375,0.0625),(0.4,0.0425),
                (0.43,0.0225),(0.46,0.0075),(0.525,-0.0025),(0.62,-0.0005),(0.68,0.0095),
                (0.72,0.0575),(0.8,0.0825),(0.88,0.1175),(0.92,0.1275),(0.96,0.1025),(1.02,0.0995),
                (1.1,0.1075),(1.125,0.1125),(1.4,0.2875))
# Points inserted between consecutive role points of a section.
SECTION_DENSITY = (1, 2, 1, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2)


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def mix(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


class Profile:
    """Monotone cubic interpolation of a station table."""

    def __init__(self, rows):
        self.rows = rows
        self.u = [r[0] for r in rows]

    def __call__(self, u):
        rows, n = self.rows, len(self.rows)
        i = max(0, min(n - 2, bisect_right(self.u, u) - 1))
        p, l, r, q = rows[max(0, i - 1)], rows[i], rows[i + 1], rows[min(n - 1, i + 2)]
        h = r[0] - l[0]
        t = clamp((u - l[0]) / h)
        a, b, c, d = 2*t**3-3*t*t+1, t**3-2*t*t+t, -2*t**3+3*t*t, t**3-t*t
        out = []
        for vp, vl, vr, vq in zip(p[1:], l[1:], r[1:], q[1:]):
            s = (vr - vl) / h
            before = (vl - vp) / (l[0] - p[0]) if i else s
            after = (vq - vr) / (q[0] - r[0]) if i < n - 2 else s
            m0 = 2*before*s/(before+s) if before*s > 0 else 0
            m1 = 2*after*s/(after+s) if after*s > 0 else 0
            out.append(a*vl + b*h*m0 + c*vr + d*h*m1)
        return out


body = Profile(BODY)
cabin = Profile(CABIN)
nose_setback = Profile(NOSE_SETBACK)
tail_setback = Profile(TAIL_SETBACK)


def catmull(points, density):
    """Centripetal Catmull-Rom through the role points, keeping them as vertices."""
    def knot(a, b):
        return max(1e-6, ((b[0]-a[0])**2 + (b[1]-a[1])**2) ** .25)

    ext = [(2*points[0][0]-points[1][0], 2*points[0][1]-points[1][1])] + list(points) + \
          [(2*points[-1][0]-points[-2][0], 2*points[-1][1]-points[-2][1])]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i-1], ext[i], ext[i+1], ext[i+2]
        t1 = knot(p0, p1)
        t2 = t1 + knot(p1, p2)
        t3 = t2 + knot(p2, p3)
        n = density[i-1] + 1
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            pt = []
            for d in range(2):
                a1 = (t1-t)/t1*p0[d] + t/t1*p1[d]
                a2 = (t2-t)/(t2-t1)*p1[d] + (t-t1)/(t2-t1)*p2[d]
                a3 = (t3-t)/(t3-t2)*p2[d] + (t-t2)/(t3-t2)*p3[d]
                b1 = (t2-t)/t2*a1 + t/t2*a2
                b2 = (t3-t)/(t3-t1)*a2 + (t-t1)/(t3-t1)*a3
                pt.append((t2-t)/(t2-t1)*b1 + (t-t1)/(t2-t1)*b2)
            out.append(tuple(pt))
    out.append(points[-1])
    return out
CABIN_START, CABIN_END = CABIN[0][0], CABIN[-1][0]


def cabin_weight(u):
    """1 under the greenhouse, fading where the glass meets hood and deck."""
    return smooth((u - CABIN_START + .02) / .10) * smooth((CABIN_END + .02 - u) / .10)


def section(u):
    """Half cross-section (x <= 0 side) as fixed-role points from floor to roof centre."""
    top, rim, shoulder, widest, sill, base = body(u)
    floor = base + .018
    pts = [
        (0.0, floor),                                   # 0 floor centre
        (sill * .62, floor),                            # 1 floor
        (sill - .018, base + .004),                     # 2 rocker underside
        (sill, base + .045),                            # 3 rocker
        (mix(sill, widest, .55), base + .20*(rim-base)),  # 4 lower door
        (widest, base + .50*(rim-base)),                # 5 widest
        (mix(widest, shoulder, .55), base + .75*(rim-base)),  # 6 upper door
        (shoulder, base + .90*(rim-base)),              # 7 shoulder line
        (shoulder - .012, rim),                         # 8 deck edge / belt line
    ]
    w = cabin_weight(u)
    # Deck curve from the edge to the centre, for hood and boot lid.
    edge = shoulder - .012
    fr = (.80, .58, .36, .16, 0.0)
    deck = [(edge * f * 1.0, rim + (top - rim) * (1 - f**3.35)**.72) for f in fr]
    if w > 0:
        ctop, rail, wtop, wbelt, belt = cabin(clamp(u, CABIN_START, CABIN_END))
        green = [
            (wbelt, belt),
            (mix(wbelt, wtop, .5) + .012, mix(belt, rail, .52)),
            (wtop, rail),
            (wtop * .55, mix(rail, ctop, .78)),
            (0.0, ctop),
        ]
        upper = [(mix(dx, gx, w), mix(dz, gz, w)) for (dx, dz), (gx, gz) in zip(deck, green)]
    else:
        upper = deck
    raw = pts + upper
    # The spline breaks at the character lines, so each run is smooth on its own.
    breaks = sorted({0, len(raw) - 1} | {ROLE_ORDER.index(r) for r in CREASES})
    dense = []
    for a, b in zip(breaks, breaks[1:]):
        run = catmull(raw[a:b + 1], SECTION_DENSITY[a:b])
        dense.extend(run if not dense else run[1:])
    return dense


ROLE_ORDER = ('floor', 'floor_out', 'rocker_under', 'rocker', 'lower_door', 'widest',
              'upper_door', 'shoulder', 'belt', 'green_low', 'green_mid', 'rail', 'roof', 'top')
# Subdivision crease of the longitudinal loop through each character line.
CREASES = {'rocker_under': .55, 'shoulder': .35, 'belt': .85, 'rail': .75}


def role_index(role):
    """Vertex index in the dense section of a role point (see section())."""
    i = ROLE_ORDER.index(role)
    return i + sum(SECTION_DENSITY[:i])


def end_rings(depth, exponent, count, front):
    """Superellipse parameters from the end station to the extreme centre line."""
    rings = []
    for k in range(1, count + 1):
        th = (pi / 2) * k / count
        sx = cos(th) ** (2 / exponent) if k < count else 0.0
        back = sin(th) ** (2 / exponent)
        rings.append((sx, back))
    return rings


def smoothed(profile, z, sigma):
    """Gaussian average of a setback table around height z (sigma in metres)."""
    if sigma <= 0:
        return profile(z)[0]
    taps = [-2, -1.5, -1, -.5, 0, .5, 1, 1.5, 2]
    weights = [2.718281828 ** (-t * t / 2) for t in taps]
    return sum(w * profile(z + t * sigma)[0] for w, t in zip(weights, taps)) / sum(weights)


# Height smoothing of the setback tables (m). 0 reproduces the raw tables.
SETBACK_SIGMA = .02


def build_cage(stations=72, end_count=12, nose=None, tail=None, sigma=None):
    nose_d, nose_n = nose or NOSE
    tail_d, tail_n = tail or TAIL
    sigma = SETBACK_SIGMA if sigma is None else sigma
    mids = [nose_d + (LENGTH - nose_d - tail_d) * i / (stations - 1) for i in range(stations)]
    rings = []  # list of lists of (x, y, z)
    # Each longitudinal line of a cap keeps one setback, taken at the height of its point in
    # the end section. Evaluating the table ring by ring made the height of a line drift
    # across table breakpoints and rippled the caps (zebra check, OS-HMI-3D-12).
    nose_sb = [smoothed(nose_setback, z, sigma) for _, z in section(0.0)]
    tail_sb = [smoothed(tail_setback, z, sigma) for _, z in section(LENGTH)]
    # Front cap: from the extreme centre line towards the first full section.
    for sx, back in reversed(end_rings(nose_d, nose_n, end_count, True)):
        ring = []
        for (x, z), sb in zip(section(nose_d * (1 - back)), nose_sb):
            u = nose_d - (nose_d - sb) * back
            ring.append((-x * sx, LENGTH/2 - u, z))
        rings.append(ring)
    for u in mids:
        rings.append([(-x, LENGTH/2 - u, z) for x, z in section(u)])
    for sx, back in end_rings(tail_d, tail_n, end_count, False):
        ring = []
        for (x, z), sb in zip(section(LENGTH - tail_d * (1 - back)), tail_sb):
            u = LENGTH - tail_d + (tail_d - sb) * back
            ring.append((-x * sx, LENGTH/2 - u, z))
        rings.append(ring)
    m = len(rings[0])
    verts = [v for ring in rings for v in ring]
    faces = []
    for i in range(len(rings) - 1):
        for j in range(m - 1):
            a, b = i*m + j, i*m + j + 1
            faces.append((a, (i+1)*m + j, (i+1)*m + j + 1, b))
    return verts, faces, m, len(rings)


def make_shell(name='Casca v6', level=1, **cage):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    verts, faces, m, n = build_cage(**cage)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    crease = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
    lookup = {tuple(sorted(e.vertices)): e.index for e in me.edges}
    for role, value in CREASES.items():
        j = role_index(role)
        for i in range(n - 1):
            key = tuple(sorted((i*m + j, (i+1)*m + j)))
            if key in lookup:
                crease.data[lookup[key]].value = value
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    mir = ob.modifiers.new('Espelho', 'MIRROR')
    mir.use_clip = True
    mir.use_mirror_merge = True
    mir.merge_threshold = 1e-4
    sub = ob.modifiers.new('Subdivisão', 'SUBSURF')
    sub.levels = level
    sub.render_levels = level + 1
    ob['v6_rings'] = n
    ob['v6_ring_points'] = m
    return ob


# Wheel openings: centre height, half-length and rise (v5 photo fits, front and rear).
ARCHES = ((FRONT_AXLE, .365, .374), (REAR_AXLE, .357, .365))


def make_arch_cutter(name='Cortes das caixas de roda v6', segments=96):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    verts, faces = [], []
    for axle, half, rise in ARCHES:
        base = len(verts)
        cz = TIRE_RADIUS - .003
        ring = [(LENGTH/2 - axle - half*cos(TAU*k/segments), cz + rise*sin(TAU*k/segments))
                for k in range(segments)]
        for x in (-1.2, 1.2):
            verts.extend((x, y, z) for y, z in ring)
        faces.append(tuple(base + k for k in range(segments)))
        faces.append(tuple(base + segments + k for k in reversed(range(segments))))
        for k in range(segments):
            a, b = base + k, base + (k + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.display_type = 'WIRE'
    ob.hide_render = True
    return ob


TAU = 2 * pi


def build(**cage):
    shell = make_shell(**cage)
    cutter = make_arch_cutter()
    cut = shell.modifiers.new('Caixas de roda', 'BOOLEAN')
    cut.operation = 'DIFFERENCE'
    cut.solver = 'EXACT'
    cut.object = cutter
    return shell


if __name__ == '__main__':
    build()
