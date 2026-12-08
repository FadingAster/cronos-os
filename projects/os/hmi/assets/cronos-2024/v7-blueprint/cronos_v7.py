"""Cronos v7: modelagem por blueprint, só a metade X+, com Mirror em X e clipping ligado.

Uso (Blender 4.5 em segundo plano, a partir desta pasta):
  blender.exe -b --factory-startup --python cronos_v7.py -- --etapa 1

Constrói a cena da etapa pedida, salva cronos-v7.blend e chama conferir.py, que renderiza as
vistas ortográficas de frente, lado e topo e compara com o blueprint (blueprint.json).

Convenção: metros no Blender; Y+ para a frente (como o modelar.py), X+ lado direito, Z+ para cima;
origem no solo, no plano de simetria, no ponto médio do entre-eixos.
"""
import bmesh
import bpy
import json
import math
import os
import sys

from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BP = json.load(open(os.path.join(HERE, "blueprint.json"), encoding="utf-8"))

# Cotas do projeto: ficha Fiat Drive 1.3 MT MY2024 e manual 2023/2024 (README, OS-HMI-3D-03). mm.
FICHA = {
    "entre_eixos": 2521.0,
    "bitola_dianteira": 1463.0,
    "bitola_traseira": 1500.0,
    "pneu": "185/60 R15",
    "pneu_largura": 185.0,
    "pneu_serie": 0.60,
    "aro_pol": 15.0,
    "aro_largura_pol": 6.0,
}
PNEU_DIAMETRO = FICHA["aro_pol"] * 25.4 + 2 * FICHA["pneu_serie"] * FICHA["pneu_largura"]  # 603 mm
RAIO_PNEU = PNEU_DIAMETRO / 2
RAIO_ARO = FICHA["aro_pol"] * 25.4 / 2
Y_EIXO_D = FICHA["entre_eixos"] / 2
Y_EIXO_T = -FICHA["entre_eixos"] / 2

MM = 0.001


def material(name, rgb, rough=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m


def mirror_x(obj):
    """Mirror em X com clipping: a metade X+ é a única geometria editável."""
    mod = obj.modifiers.new("Espelho X", "MIRROR")
    mod.use_axis = (True, False, False)
    mod.use_clip = True
    mod.use_mirror_merge = True
    mod.merge_threshold = 0.0005
    return mod


def mesh_object(name, verts, faces, mat, coll, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    coll.objects.link(ob)
    return ob


def revolve(profile, center, segments=72):
    """Revolve um perfil fechado (a, r) em mm em torno de um eixo paralelo a X que passa por center (mm).
    a é o deslocamento axial (positivo para fora, X+), r a distância radial."""
    cx, cy, cz = center
    verts, faces = [], []
    n = len(profile)
    for s in range(segments):
        phi = 2 * math.pi * s / segments
        c, si = math.cos(phi), math.sin(phi)
        for a, r in profile:
            verts.append(((cx + a) * MM, (cy + r * c) * MM, (cz + r * si) * MM))
    for s in range(segments):
        s2 = (s + 1) % segments
        for i in range(n):
            i2 = (i + 1) % n
            faces.append((s * n + i, s * n + i2, s2 * n + i2, s2 * n + i))
    return verts, faces


def tire_profile():
    """Seção do pneu 185/60 R15: largura nominal 185 mm, flanco de 111 mm, talão a 76 mm (aro 6J)."""
    w2 = FICHA["pneu_largura"] / 2
    R, Rr = RAIO_PNEU, RAIO_ARO
    h = R - Rr
    half = [(76.0, Rr), (w2 - 4.5, Rr + 0.22 * h), (w2, Rr + 0.49 * h), (w2 - 2.5, Rr + 0.73 * h),
            (w2 - 10.5, Rr + 0.91 * h), (w2 - 26.5, R - 1.0), (w2 - 52.5, R)]
    prof = half + [(-a, r) for a, r in reversed(half)]
    # fecha por dentro, sobre o assento do aro
    return prof


def rim_profile():
    """Aro e calota simplificados: disco recuado 18 mm em relação ao talão externo."""
    Rr = RAIO_ARO + 6.0
    return [(58.0, 0.0), (58.0, 150.0), (66.0, Rr - 8.0), (72.0, Rr), (-72.0, Rr), (-72.0, 0.0)]


def build_wheels(coll):
    mat_pneu = material("Pneu", (0.035, 0.035, 0.038), 0.85)
    mat_aro = material("Aro", (0.62, 0.63, 0.65), 0.35)
    objs = []
    for nome, y, bitola in (("dianteira", Y_EIXO_D, FICHA["bitola_dianteira"]),
                            ("traseira", Y_EIXO_T, FICHA["bitola_traseira"])):
        c = (bitola / 2, y, RAIO_PNEU)
        v, f = revolve(tire_profile(), c)
        pneu = mesh_object("Pneu %s X+" % nome, v, f, mat_pneu, coll)
        mirror_x(pneu)
        v, f = revolve(rim_profile(), c, segments=48)
        aro = mesh_object("Aro %s X+" % nome, v, f, mat_aro, coll, smooth=False)
        mirror_x(aro)
        objs += [pneu, aro]
    return objs


# ----------------------------------------------------------------------------- carroceria

def side_polygon():
    """Contorno lateral do blueprint (mm, (Y, Z)), anti-horário visto de X+, sem os pneus desenhados.

    Vem de blueprint.json (centros dos pixels de borda, em ordem). Média móvel de 5 pontos tira o serrilhado
    dos pixels. Nos vãos, o trecho de baixo é o próprio pneu desenhado, que a regra D-02 (a) tira da
    comparação: ele sai e a carroceria passa reta entre as bordas dos pneus; o pneu do modelo aparece por baixo."""
    P = [tuple(p) for p in BP["lado"]["contorno_YZ"]]
    n = len(P)
    P = [(sum(P[(i + k) % n][0] for k in range(-2, 3)) / 5, sum(P[(i + k) % n][1] for k in range(-2, 3)) / 5)
         for i in range(n)]
    for b in BP["rodas_lado"].values():
        out = [b["borda_tras_Y"] < y < b["borda_frente_Y"] and z < b["Z"] for y, z in P]
        k = out.index(False)
        P, out = P[k:] + P[:k], out[k:] + out[:k]  # gira para o trecho removido não cruzar o início
        runs = sum(1 for i in range(1, len(out)) if out[i] and not out[i - 1])
        assert runs == 1, "o pneu desenhado deve ser um trecho contínuo do contorno"
        P = [p for p, o in zip(P, out) if not o]
    area2 = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    return P if area2 > 0 else P[::-1]


def body_mesh(poly, half_width):
    """Extrusão em X do contorno lateral, de x = 0 a half_width: face externa em x = half_width e parede
    em volta. Sem faces em x = 0; o Mirror com merge fecha a malha."""
    n = len(poly)
    verts = [(0.0, y, z) for y, z in poly] + [(half_width, y, z) for y, z in poly]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [list(range(n, 2 * n))]
    return [tuple(x * MM for x in v) for v in verts], faces


def plan_width():
    """Meia largura da vista de topo, sem retrovisores (blueprint.json), em m: (Y crescente, w), com média
    móvel de 5 pontos, como no contorno lateral."""
    d = BP["topo"]
    Y, w = d["Y"][::-1], d["meia_largura"][::-1]
    n = len(w)
    w = [sum(w[min(max(i + k, 0), n - 1)] for k in range(-2, 3)) / 5 for i in range(n)]
    return [y * MM for y in Y], [x * MM for x in w]


def apply_plan_width(me):
    """Etapa 3: a face externa passa a x = w(Y). A malha é cortada em cada estação do topo, e cada vértice
    fora do plano de simetria recebe a meia largura da sua estação, interpolada linearmente em Y."""
    Ys, ws = plan_width()
    bm = bmesh.new()
    bm.from_mesh(me)
    for y in Ys:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7,
                               plane_co=(0.0, y, 0.0), plane_no=(0.0, 1.0, 0.0))
    for v in bm.verts:
        if v.co.x > 1e-7:
            v.co.x = interp(v.co.y, Ys, ws)
    bm.to_mesh(me)
    bm.free()
    me.update()


def interp(x, xs, ys):
    """Interpolação linear com extremos fixos (xs crescente)."""
    import bisect
    i = bisect.bisect_right(xs, x)
    if i == 0:
        return ys[0]
    if i == len(xs):
        return ys[-1]
    t = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[i - 1] + t * (ys[i] - ys[i - 1])


def smooth_closed(P, k=2):
    """Média móvel de 2k+1 pontos num contorno fechado."""
    n = len(P)
    return [tuple(sum(P[(i + j) % n][c] for j in range(-k, k + 1)) / (2 * k + 1) for c in range(2)) for i in range(n)]


def ccw(P):
    """Contorno no sentido anti-horário do seu plano (área com sinal positiva)."""
    a2 = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    return P if a2 > 0 else P[::-1]


def prism_mesh(name, P, plane, lo, hi):
    """Prisma fechado (m): contorno P (mm) no plano dado, extrudado de lo a hi (mm) no terceiro eixo.
    plane: "XZ" (extrusão em Y), "XY" (em Z) ou "YZ" (em X). Normais para fora."""
    axes = {"XZ": (0, 2, 1), "XY": (0, 1, 2), "YZ": (1, 2, 0)}[plane]

    def co(p, t):
        v = [0.0, 0.0, 0.0]
        v[axes[0]], v[axes[1]], v[axes[2]] = p[0] * MM, p[1] * MM, t * MM
        return v
    bm = bmesh.new()
    a = [bm.verts.new(co(p, lo)) for p in P]
    b = [bm.verts.new(co(p, hi)) for p in P]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(P)):
        j = (i + 1) % len(P)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def front_prism():
    """Contorno frontal do blueprint (metade X+ espelhada, sem antena e sem retrovisores), extrudado em Y
    além do comprimento do carro. Malha temporária para a intersecção da etapa 4."""
    P = smooth_closed([tuple(p) for p in BP["frente"]["contorno_XZ_metade_X_mais"]])
    return prism_mesh("tmp prisma frontal", P, "XZ", -2600.0, 2600.0)


def arch_cutters():
    """Etapa 5: recortes das caixas de roda, um em cada lado. Em vista lateral, a elipse do lábio da caixa
    (blueprint, escala por eixo) na metade de cima e um retângulo até abaixo do solo; em X, da face interna do
    pneu do modelo menos 30 mm até fora do carro. A parede em x interno fecha a caixa: a silhueta lateral não muda."""
    bm = bmesh.new()
    for key, bitola in (("dianteira", FICHA["bitola_dianteira"]), ("traseira", FICHA["bitola_traseira"])):
        a = BP["caixas_de_roda_lado"][key]
        P = [(a["Y"] + a["raio_Y"], -100.0)]
        P += [(a["Y"] + a["raio_Y"] * math.cos(t), a["Z"] + a["raio_Z"] * math.sin(t))
              for t in (math.pi * k / 72 for k in range(73))]
        P += [(a["Y"] - a["raio_Y"], -100.0)]
        x_in = bitola / 2 - FICHA["pneu_largura"] / 2 - 30.0
        for lo, hi in ((x_in, 1200.0), (-1200.0, -x_in)):
            tmp = prism_mesh("tmp", ccw(P), "YZ", lo, hi)
            bm.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new("tmp caixas de roda")
    bm.to_mesh(me)
    bm.free()
    return me


def boolean_full(me_half, cutter, operation):
    """Booleana sobre a carroceria inteira, que precisa ser fechada. A metade X+ é espelhada (com normais
    recalculadas: o mirror do bmesh não inverte as faces copiadas), operada contra a malha cutter e cortada de
    novo em x = 0. A metade X- sai e o resultado volta a ser só X+, para o Mirror do objeto."""
    sc = bpy.context.scene
    bm = bmesh.new()
    bm.from_mesh(me_half)
    bmesh.ops.mirror(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], axis="X", merge_dist=0.0005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    full = bpy.data.meshes.new("tmp carroceria inteira")
    bm.to_mesh(full)
    bm.free()
    body = bpy.data.objects.new("tmp carroceria inteira", full)
    cut = bpy.data.objects.new("tmp operando", cutter)
    sc.collection.objects.link(body)
    sc.collection.objects.link(cut)
    mod = body.modifiers.new("Booleana", "BOOLEAN")
    mod.operation = operation
    mod.solver = "MANIFOLD"  # Blender 4.5; exige entradas fechadas e orientadas, conferidas pelo autoteste final
    mod.object = cut
    dg = bpy.context.evaluated_depsgraph_get()
    res = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    for ob in (body, cut):
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)
    bm = bmesh.new()
    bm.from_mesh(res)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7,
                           plane_co=(0.0, 0.0, 0.0), plane_no=(1.0, 0.0, 0.0), clear_inner=True)
    for v in bm.verts:  # vértices do plano de simetria exatamente em x = 0, para o merge do Mirror
        if abs(v.co.x) < 1e-6:
            v.co.x = 0.0
    bm.to_mesh(me_half)
    bm.free()
    bpy.data.meshes.remove(res)
    me_half.update()


# ----------------------------------------------------------------------------- cabine (D-03 (a))
# O casco das etapas 2 a 4 é extrusão lateral ∩ largura do topo ∩ prisma frontal: não tem a curvatura do para-brisa
# e da vigia em planta nem o tumblehome dos vidros laterais. Três lâminas de corte põem no casco as linhas internas
# do desenho (blueprint.json, "cabine"). Cada lâmina é um campo de altura sobre uma grade: a face cortante passa pelas
# linhas do desenho e, onde não há corte, fica fora do carro (LONGE). Só tiram material.

CORTE_RETROVISOR = None    # malha temporária: lado de dentro do vidro lateral, tirado do retrovisor (etapa 5)
LONGE = 1180.0, 2980.0      # mm: face cortante onde não há corte, nas lâminas laterais (X) e nas de para-brisa e
                            # vigia (Y); o plano de trás da lâmina fica 10 mm além (espessura nunca nula)
PASSO_CAB = 10.0, 3.0       # mm: grade das lâminas, na horizontal (X ou Y) e em Z
Z_CAB = 950.0, 1560.0       # mm: faixa de Z das lâminas
ALTURA_MIN_K = 30.0         # mm: altura mínima do vidro na coluna para a inclinação dela valer
ACIMA_TOPO = 150.0          # mm: acima do topo do para-brisa e da vigia, o recuo cai a zero nesta altura
FOLGA_DEGRAU = 6.0          # mm: o corte desce até esta folga abaixo da base do vidro, para a zona não cair no degrau


def slab(bm, us, vs, h, far, axes):
    """Lâmina fechada em bm: face de altura w = h[i][j] sobre a grade (us[i], vs[j]) e plano w = far. axes: índices
    de (u, v, w) em (X, Y, Z). Mm na entrada, m na malha; normais para fora."""
    nu, nv = len(us), len(vs)

    def co(u, v, w):
        p = [0.0, 0.0, 0.0]
        p[axes[0]], p[axes[1]], p[axes[2]] = u * MM, v * MM, w * MM
        return p
    A = [[bm.verts.new(co(us[i], vs[j], h[i][j])) for j in range(nv)] for i in range(nu)]
    B = [[bm.verts.new(co(us[i], vs[j], far)) for j in range(nv)] for i in range(nu)]
    faces = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            faces.append(bm.faces.new((A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1])))
            faces.append(bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j])))
    ring = ([(i, 0) for i in range(nu - 1)] + [(nu - 1, j) for j in range(nv - 1)] +
            [(i, nv - 1) for i in range(nu - 1, 0, -1)] + [(0, j) for j in range(nv - 1, 0, -1)])
    for k in range(len(ring)):
        (i0, j0), (i1, j1) = ring[k], ring[(k + 1) % len(ring)]
        faces.append(bm.faces.new((A[i0][j0], B[i0][j0], B[i1][j1], A[i1][j1])))
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def run_mean(a, k):
    import numpy as np
    a = np.asarray(a, float)
    return np.array([a[max(0, i - k):i + k + 1].mean() for i in range(len(a))])


def run_median(a, k):
    import numpy as np
    a = np.asarray(a, float)
    return np.array([np.median(a[max(0, i - k):i + k + 1]) for i in range(len(a))])


def light_edges(view, name, upper_only=False, station_axis=0):
    """Limites de uma zona calibrada por estação em X+ ou em Y, em milímetros."""
    import numpy as np
    from conferir import bp_to_world

    zone = next(z for z in BP["zonas"] if (z["vista"], z["zona"]) == (view, name))
    rows, cols = np.nonzero(np.load(os.path.join(HERE, zone["mascara"])))
    points = bp_to_world(view, cols, rows)
    axis = 1 - station_axis if view == "topo" else 2
    if view != "lado":
        points = points[points[:, 0] > 0]
    if upper_only:
        points = points[points[:, 2] > 780]
    stations = np.unique(points[:, station_axis])
    slices = (points[points[:, station_axis] == station, axis] for station in stations)
    edges = [(values.min(), values.max()) for values in slices]
    low, high = np.asarray(edges).T
    # Mediana de três pixels e média de três: removem degraus locais da prévia, sem deslocar a faixa inteira.
    return stations, run_mean(run_median(low, 1), 1), run_mean(run_median(high, 1), 1)


def eased(start, end, v):
    import numpy as np
    t = np.clip((v - start) / (end - start), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mirrored_y_cutter(name, xs, zs, rows, far):
    bm = bmesh.new()
    slab(bm, xs.tolist(), zs.tolist(), rows, far, (0, 2, 1))
    slab(bm, (-xs[::-1]).tolist(), zs.tolist(), rows[::-1], far, (0, 2, 1))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def headlamp_cutter():
    """Quina dianteira: a base e o topo do farol na frente separam as bordas em Y no topo."""
    import numpy as np

    xf, bases, tops = light_edges("frente", "farol")
    xp, aft, fore = light_edges("topo", "farol")
    us = np.unique(np.r_[np.arange(385.0, 866.0, 5.0), xf, xp])
    zs = np.arange(540.0, 1111.0, 3.0)
    rows = []
    for x in us:
        zb, zt = np.interp(x, xf, bases), np.interp(x, xf, tops)
        yf, ya = np.interp(x, xp, fore), np.interp(x, xp, aft)
        # A parte interna da lente aparece de frente. A faixa inclinada começa onde aparece em planta.
        ya = yf + (ya - yf) * eased(xp[0] - 12.0, xp[0] + 7.0, x)
        t = np.clip((zs - zb) / (zt - zb), 0.0, 1.0)
        face = yf + (ya - yf) * t - .55 * np.maximum(zs - zt, 0.0)
        # No trecho interno, a aba pintada do capô cobre a espessura da lente vista de cima.
        rim = (1.0 - eased(xp[0] - 5.0, xp[0] + 8.0, x))
        face += 13.0 * rim * eased(zt + 3.0, zt + 12.0, zs) * (1.0 - eased(zt + 28.0, zt + 65.0, zs))
        # A lâmina começa abaixo da borda rasterizada. Se a transição cruzar a lente, ela
        # projeta no topo uma faixa fina que começa no para-choque.
        start = min(zb, np.interp(x - 12.0, xf, bases), np.interp(x + 12.0, xf, bases)) - 10.0
        weight = eased(385.0, xf[0] - 8.0, x) * (1.0 - eased(xp[-1], 865.0, x))
        weight *= eased(start - 55.0, start, zs) * (1.0 - eased(1030.0, 1110.0, zs))
        rows.append((LONGE[1] + (face - LONGE[1]) * weight).tolist())

    return mirrored_y_cutter("tmp lâminas dos faróis", us, zs, rows, LONGE[1] + 10.0)


def taillamp_cutter():
    """Quina traseira: entre a base e o topo da lanterna, o painel gira para a lateral."""
    import numpy as np

    xr, bases, tops = light_edges("traseira", "lanterna", upper_only=True)
    xp, aft, fore = light_edges("topo", "lanterna")
    xs = np.unique(np.r_[np.arange(290.0, 866.0, 5.0), xr, xp])
    zs = np.arange(790.0, 1231.0, 3.0)
    rows = []
    for x in xs:
        zb, zt = np.interp(x, xr, bases), np.interp(x, xr, tops)
        ya, yf = np.interp(x, xp, aft), np.interp(x, xp, fore)
        yf = ya + (yf - ya) * eased(xp[0] - 12.0, xp[0] + 7.0, x)
        t = np.clip((zs - zb) / (zt - zb), 0.0, 1.0)
        face = ya + (yf - ya) * t + .65 * np.maximum(zs - zt, 0.0)
        # A ponta baixa da lente lateral fica à frente da borda medida pela traseira.
        # Recolhe a faixa inferior na quina, mantendo a passagem contínua no alto.
        wrap = eased(618.0, 650.0, x) * (1.0 - eased(685.0, 726.0, x))
        face += 34.0 * wrap * eased(880.0, 905.0, zs) * (1.0 - eased(922.0, 959.0, zs))
        notch = eased(626.0, 640.0, x) * (1.0 - eased(650.0, 670.0, x))
        face += 26.0 * notch * eased(928.0, 944.0, zs) * (1.0 - eased(960.0, 980.0, zs))
        rim = 1.0 - eased(xp[0] - 5.0, xp[0] + 8.0, x)
        face -= 13.0 * rim * eased(zt + 3.0, zt + 12.0, zs) * (1.0 - eased(zt + 28.0, zt + 65.0, zs))
        start = min(zb, np.interp(x - 12.0, xr, bases), np.interp(x + 12.0, xr, bases)) - 10.0
        weight = eased(290.0, xr[0] - 8.0, x) * (1.0 - eased(xp[-1], 865.0, x))
        # A tampa permanece à frente da lente. Retirar o corte no alto deixava uma lâmina
        # de carroceria voltar para trás e encobrir a lanterna em planta.
        weight *= eased(start - 55.0, start, zs)
        rows.append((-LONGE[1] + (face + LONGE[1]) * weight).tolist())

    return mirrored_y_cutter("tmp lâminas das lanternas", xs, zs, rows, -LONGE[1] - 10.0)


def taillamp_side_cutter():
    """Fecha o contorno da quina a partir do perfil da lanterna e da sua largura em planta."""
    import numpy as np

    yl, bases, tops = light_edges("lado", "lanterna", upper_only=True, station_axis=1)
    yp, left, right = light_edges("topo", "lanterna", station_axis=1)
    ys = np.unique(np.r_[np.arange(-2200.0, -1619.0, 5.0), yl, yp])
    zs = np.arange(790.0, 1231.0, 3.0)
    rows = []
    for y in ys:
        zb, zt = np.interp(y, yl, bases), np.interp(y, yl, tops)
        inner, outer = np.interp(y, yp, left), np.interp(y, yp, right)
        t = np.clip((zs - zb) / (zt - zb), 0.0, 1.0)
        face = outer + (inner - outer) * t - .25 * np.maximum(zs - zt, 0.0)
        start = min(zb, np.interp(y - 12.0, yl, bases), np.interp(y + 12.0, yl, bases)) - 10.0
        weight = eased(-2200.0, yl[0] - 8.0, y) * (1.0 - eased(yl[-1] + 8.0, -1620.0, y))
        weight *= eased(start - 45.0, start, zs)
        rows.append((LONGE[0] + (face - LONGE[0]) * weight).tolist())

    bm = bmesh.new()
    slab(bm, ys.tolist(), zs.tolist(), rows, LONGE[0] + 10.0, (1, 2, 0))
    slab(bm, ys.tolist(), zs.tolist(), [[-x for x in row] for row in rows], -LONGE[0] - 10.0, (1, 2, 0))
    mesh = bpy.data.meshes.new("tmp lâminas laterais das lanternas")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def reflector_pockets(me_half):
    """Assentos dos refletores no para-choque, com a pintura acima da lente em planta."""
    import numpy as np
    from mathutils.bvhtree import BVHTree

    zone = next(z for z in BP["zonas"] if (z["vista"], z["zona"]) == ("traseira", "lanterna"))
    outline = min(zone["contornos_mm"], key=lambda contour: max(z for _, z in contour))
    xmin, zmin = np.min(outline, axis=0)
    xmax, zmax = np.max(outline, axis=0)
    xs = np.linspace(xmin - 44.0, xmax + 44.0, 89)
    zs = np.linspace(zmin - 22.0, zmax + 27.0, 40)
    bm = bmesh.new()
    bm.from_mesh(me_half)
    tree = BVHTree.FromBMesh(bm)
    bm.free()

    rows = []
    for x in xs:
        horizontal = eased(xmin - 44.0, xmin - 5.0, x) * (1.0 - eased(xmax + 5.0, xmax + 44.0, x))
        row = []
        for z in zs:
            hit, _, _, _ = tree.ray_cast(Vector((x * MM, -5.0, z * MM)), Vector((0.0, 1.0, 0.0)))
            vertical = eased(zmin - 22.0, zmin - 4.0, z) * (1.0 - eased(zmax + 4.0, zmax + 27.0, z))
            row.append(hit.y / MM + 17.0 * horizontal * vertical - .7 if hit is not None else -LONGE[1])
        rows.append(row)
    return mirrored_y_cutter("tmp assentos dos refletores", xs, zs, rows, -LONGE[1] - 10.0)


def cabin_cutters(me_half):
    """Lâminas da cabine para a carroceria da etapa 5 (malhas temporárias, m) e um relatório dos parâmetros.

    vidro lateral  para cada Y, acima do degrau, x <= c0(Y) + k(Y) Z (tumblehome). Em cada coluna com vidro nas
                   duas vistas, a reta passa pela borda externa no topo com a base no lado e pela borda interna com o
                   topo: k = dX/dZ dessas duas (colunas com menos de ALTURA_MIN_K de vidro recebem k interpolado),
                   mediana móvel de 3; c0 pela borda externa e base, mediana móvel de 3. O canto dianteiro da janela
                   (pé do retrovisor) tem k = -0,85, o resto cerca de -0,3 (V7-08). Interpolados nos vãos e
                   mantidos nas pontas. A face nunca passa da borda externa do vidro no topo (abaixo da base do
                   vidro, até o degrau, fica vertical nela). Degrau (abaixo dele, sem corte): o menor
                   entre a cintura das colunas internas e a base bruta do vidro (só onde há vidro), menos
                   FOLGA_DEGRAU; cada coluna da grade usa o menor degrau a até um passo dela, para os quadriláteros
                   entre colunas não subirem o degrau. Vale de Y da base da vigia à base do para-brisa, na ponta.
    para-brisa     para cada X, y <= F(Z) - dY(X, Z), com F(Z) o Y mais à frente do próprio casco em x = 1 mm (raio)
                   e dY interpolado em Z entre o recuo da base e o do topo do vidro; acima do topo, cai linearmente
                   a zero em ACIMA_TOPO (mantido até o alto, cortava a crista do teto em 1,5 cm, V7-08). Recuo =
                   F(Z do desenho) - Y do desenho (absoluto), nunca negativo; mediana móvel de 3 em X; mantido além
                   da ponta. O entalhe do topo, no centro (caixa do retrovisor interno: Z do topo mais de 10 mm
                   abaixo da mediana de X = 100 a 300 mm), aparece na frente e no topo e usa o próprio recuo.
    vigia          o mesmo pela traseira: y >= B(Z) + dY(X, Z)."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    cab = BP["cabine"]
    dh, dz = PASSO_CAB
    zs = np.arange(Z_CAB[0], Z_CAB[1] + dz / 2, dz)
    bm = bmesh.new()
    bm.from_mesh(me_half)
    tree = BVHTree.FromBMesh(bm)
    bm.free()

    def probe(o, d):
        out = []
        for z in zs:
            hit = tree.ray_cast(Vector((1.0 * MM, o * MM, z * MM)), Vector((0.0, d, 0.0)))[0]
            out.append(np.nan if hit is None else hit.y / MM)
        return np.array(out)
    F, Bk = probe(5000.0, -1.0), probe(-5000.0, 1.0)
    rel = {}

    # --- para-brisa e vigia ---
    bm = bmesh.new()
    for nome, G, sem, s in (("parabrisa", F, LONGE[1], -1.0), ("vigia", Bk, -LONGE[1], 1.0)):
        d = cab[nome]
        o = np.argsort(d["X"])
        X = np.array(d["X"])[o]
        Zb, Zt = np.array(d["Z_base"])[o], np.array(d["Z_topo"])[o]
        ok = ~np.isnan(G)
        Gz = lambda z: np.interp(z, zs[ok], G[ok])
        Db = -s * (Gz(Zb) - np.array(d["Y_base"])[o])   # + = casco além do desenho (à frente no para-brisa)
        Dt = -s * (Gz(Zt) - np.array(d["Y_topo"])[o])
        ref = float(np.median(Zt[(X >= 100) & (X <= 300)]))
        entalhe = (X < 150) & (Zt < ref - 10.0)  # só relatado: o recuo do entalhe é o medido (V7-08, tentativa 3)
        dYb, dYt = np.maximum(run_median(Db, 1), 0), np.maximum(run_median(Dt, 1), 0)
        us = np.arange(-1000.0, 1000.0 + dh / 2, dh)
        h = []
        for u in us:
            ax = abs(u)
            perto = (X >= ax - dh) & (X <= ax + dh)
            zb, zt = np.interp(ax, X, Zb), np.interp(ax, X, Zt)
            zb_min = min(zb, float(Zb[perto].min())) if perto.any() else zb
            yb, yt = np.interp(ax, X, dYb), np.interp(ax, X, dYt)
            k0 = int(np.floor((zb_min - FOLGA_DEGRAU - zs[0]) / dz))
            t = np.clip((zs - zb) / (zt - zb), 0.0, 1.0)
            acima = np.clip(1.0 - (zs - zt) / ACIMA_TOPO, 0.0, 1.0)  # 1 até o topo do vidro, 0 a ACIMA_TOPO dele
            col = G + s * (yb + t * (yt - yb)) * acima
            col[:k0] = sem
            col[np.isnan(col)] = sem
            col = np.minimum(col, sem) if s < 0 else np.maximum(col, sem)
            # subindo em Z, a face cortante nunca volta para fora (frente no para-brisa, trás na vigia): sem isso, o
            # recuo que cai acima do topo fazia o teto avançar sobre o vidro onde o recuo é grande (V7-08)
            col = np.minimum.accumulate(col) if s < 0 else np.maximum.accumulate(col)
            h.append(col.tolist())
        slab(bm, us.tolist(), zs.tolist(), h, sem - 10.0 * s, (0, 2, 1))
        rel[nome] = {"recuo_base_centro_mm": round(float(dYb[0]), 1), "recuo_topo_centro_mm": round(float(dYt[0]), 1),
                     "recuo_base_max_mm": round(float(dYb.max()), 1), "recuo_topo_max_mm": round(float(dYt.max()), 1),
                     "linhas_entalhe": int(entalhe.sum()),
                     "X_mm": X[::10].round(0).tolist(), "recuo_base_mm": dYb[::10].round(1).tolist(),
                     "recuo_topo_mm": dYt[::10].round(1).tolist()}
    me_py = bpy.data.meshes.new("tmp laminas para-brisa e vigia")
    bm.to_mesh(me_py)
    bm.free()

    # --- vidro lateral ---
    L = cab["vidro_lateral"]
    o = np.argsort(L["Y"])
    Yl = np.array(L["Y"])[o]
    p = {k: run_mean(np.array(L[k])[o], 2) for k in ("Z_cintura", "X_cintura", "Z_borda", "X_borda")}
    T = L["todas"]
    o = np.argsort(T["Y"])
    tY, tZb, tXe, tZt, tXi = (np.array(T[k])[o] for k in ("Y", "Z_base", "X_ext", "Z_topo", "X_int"))
    alta = tZt - tZb >= ALTURA_MIN_K
    kl = run_median(np.interp(tY, tY[alta], ((tXi - tXe) / np.maximum(tZt - tZb, 1.0))[alta]), 1)
    c0 = run_median(tXe - kl * tZb, 1)
    # à frente da última coluna com vidro (pé da coluna A e do retrovisor), a reta mediana da porta dianteira (Y de 0
    # a 400 mm), e não a do canto da janela (k = -1,2), que mantida cortava o braço do retrovisor (V7-08)
    y_ext, x_ext = tY.copy(), tXe.copy()  # borda externa do vidro no topo, para o recorte do retrovisor
    porta = (tY >= 0) & (tY <= 400)
    y_vidro = float(tY.max())
    tY = np.append(tY, y_vidro + 2 * dh)
    kl, c0 = np.append(kl, np.median(kl[porta])), np.append(c0, np.median(c0[porta]))
    pb, vg = cab["parabrisa"], cab["vigia"]
    y_frente = pb["Y_base"][int(np.argmax(pb["X"]))]
    y_tras = vg["Y_base"][int(np.argmax(vg["X"]))]
    fino = np.arange(y_tras - 2 * dh, y_frente + 2 * dh, 1.0)
    bruta = np.full(fino.shape, np.inf)
    for y, z in zip(L["base_bruta"]["Y"], L["base_bruta"]["Z"]):
        perto = np.abs(fino - y) <= 3.5
        bruta[perto] = np.minimum(bruta[perto], z)
    degrau = np.minimum(np.interp(fino, Yl, p["Z_cintura"]), bruta) - FOLGA_DEGRAU
    us = np.arange(y_tras, y_frente + dh / 2, dh)
    h = []
    for u in us:
        k0 = int(np.floor((degrau[np.abs(fino - u) <= dh].min() - zs[0]) / dz))
        col = np.minimum(np.interp(u, tY, c0) + np.interp(u, tY, kl) * zs, np.interp(u, y_ext, x_ext))
        col[:k0] = LONGE[0]
        h.append(np.minimum(col, LONGE[0]).tolist())
    bm = bmesh.new()
    slab(bm, us.tolist(), zs.tolist(), h, LONGE[0] + 10.0, (1, 2, 0))
    slab(bm, us.tolist(), zs.tolist(), [[-x for x in c] for c in h], -LONGE[0] - 10.0, (1, 2, 0))
    me_lat = bpy.data.meshes.new("tmp laminas laterais")
    bm.to_mesh(me_lat)
    bm.free()
    # lado de dentro do plano do vidro, acima do degrau (abaixo, 1 mm junto de x = 0): tirado do retrovisor, cuja borda
    # interna (X = 701 mm no topo e na frente) é o limite da extração, não uma linha do desenho, e cobria a ponta da
    # janela dianteira vista de cima depois do tumblehome
    bm = bmesh.new()
    # acima do degrau, tudo até o plano do vidro ou até a borda externa do vidro no topo, o que estiver mais fora: o
    # retrovisor não fica sobre o vidro visto de cima (no desenho, a faixa do vidro aparece inteira junto dele)
    ui = us <= y_vidro + dh  # só onde há vidro: o retrovisor fica inteiro à frente dele
    h_in = [[max(x, float(np.interp(u, y_ext, x_ext))) if x < LONGE[0] else 1.0 for x in c]
            for u, c, f in zip(us, h, ui) if f]
    slab(bm, us[ui].tolist(), zs.tolist(), h_in, 0.0, (1, 2, 0))
    me_in = bpy.data.meshes.new("tmp lado de dentro do vidro")
    bm.to_mesh(me_in)
    bm.free()
    rel["vidro_lateral"] = {"Y_de": round(float(y_tras), 1), "Y_ate": round(float(y_frente), 1),
                            "colunas_c0": int(len(tY)), "Y_mm": tY[::12].round(0).tolist(),
                            "X_em_Z1100_mm": (c0 + kl * 1100.0)[::12].round(0).tolist(),
                            "k_dXdZ": kl[::12].round(3).tolist()}
    return me_lat, me_py, me_in, rel


def build_mirror(coll):
    """Etapa 5: retrovisor X+ como casco dos seus contornos no topo (X, Y), na frente (X, Z) e na lateral (Y, Z),
    extrudados e intersectados, menos o lado de dentro do plano do vidro lateral (CORTE_RETROVISOR, D-03 (a)). Fica
    todo em x > 0; o Mirror do objeto cria o X-."""
    global CORTE_RETROVISOR
    top = ccw(smooth_closed([tuple(p) for p in BP["topo"]["retrovisor_contorno_XY"]]))
    fr = ccw(smooth_closed([tuple(p) for p in BP["frente"]["retrovisor_contorno_XZ"]]))
    lado = ccw(smooth_closed([tuple(p) for p in BP["lado"]["retrovisor_contorno_YZ"]], k=1))
    zs, ys, xs = [p[1] for p in fr], [p[1] for p in top], [p[0] for p in top]
    ob = bpy.data.objects.new("Retrovisor X+", prism_mesh("Retrovisor X+", top, "XY", min(zs) - 5, max(zs) + 5))
    coll.objects.link(ob)
    passos = [("Frente", prism_mesh("tmp", fr, "XZ", min(ys) - 5, max(ys) + 5), "INTERSECT"),
              ("Lado", prism_mesh("tmp", lado, "YZ", min(xs) - 5, max(xs) + 5), "INTERSECT")]
    if CORTE_RETROVISOR is not None:
        passos.append(("Vidro lateral", CORTE_RETROVISOR, "DIFFERENCE"))
    for nome, me_cut, operacao in passos:
        cut = bpy.data.objects.new("tmp", me_cut)
        bpy.context.scene.collection.objects.link(cut)
        mod = ob.modifiers.new(nome, "BOOLEAN")
        mod.operation, mod.solver, mod.object = operacao, "MANIFOLD", cut
        dg = bpy.context.evaluated_depsgraph_get()
        res = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.remove(mod)
        old, ob.data = ob.data, res
        bpy.data.meshes.remove(old)
        tmp = cut.data
        bpy.data.objects.remove(cut, do_unlink=True)
        bpy.data.meshes.remove(tmp)
    CORTE_RETROVISOR = None  # malha removida no laço
    res.name = "Retrovisor X+"
    res.materials.clear()  # As booleanas podem deixar um slot vazio usado por todas as faces.
    res.materials.append(material("Retrovisor", (0.05, 0.05, 0.055), 0.5))
    mirror_x(ob)
    check_closed(ob)
    return ob


def build_antenna(coll):
    """Etapa 5: antena pelo contorno lateral (pico tirado da máscara limpa), com a meia largura da vista frontal."""
    P = ccw(smooth_closed([tuple(p) for p in BP["lado"]["antena_contorno_YZ"]], k=1))
    v, f = body_mesh(P, BP["frente"]["antena_meia_largura"])
    ob = mesh_object("Antena X+", v, f, material("Antena", (0.05, 0.05, 0.055), 0.5), coll, smooth=False)
    mirror_x(ob)
    check_closed(ob)
    return ob


# Zonas de material (etapa 5): cor e rugosidade da apresentação; a conferência usa cores planas próprias.
ZONA_MATERIAL = {"Vidro": ((0.08, 0.10, 0.12), 0.05), "Grade": ((0.03, 0.03, 0.035), 0.6),
                 "Farol": ((0.80, 0.82, 0.85), 0.1), "Lanterna": ((0.60, 0.02, 0.03), 0.25)}
PASSO_ZONA = 15.0   # mm, grade de pontos internos das zonas
AFASTAMENTO = 2.0   # mm, da zona para fora da carroceria, contra o sentido do raio
# vista de origem: (eixos de mundo do plano da vista, origem do raio no terceiro eixo em mm, direção do raio)
RAIO_ZONA = {"frente": ((0, 2), (1, 5000.0), (0.0, -1.0, 0.0)),
             "traseira": ((0, 2), (1, -5000.0), (0.0, 1.0, 0.0)),
             "lado": ((1, 2), (0, 3000.0), (-1.0, 0.0, 0.0))}


def inside_polygon(px, py, C):
    """Regra par-ímpar, vetorizada nos pontos (px, py)."""
    import numpy as np
    x, y = np.array([p[0] for p in C]), np.array([p[1] for p in C])
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    ins = np.zeros(px.shape, bool)
    for a, b, c, d in zip(x, y, x2, y2):
        cruza = (b > py) != (d > py)
        with np.errstate(divide="ignore", invalid="ignore"):
            xi = a + (py - b) * (c - a) / (d - b)
        ins ^= cruza & (px < xi)
    return ins


def fill_polygon(C, step):
    """Triângulos (2D, mm) que preenchem o contorno C: Delaunay restrito às arestas do contorno, com uma grade
    interna de passo step a mais de 0,4 step do contorno. Autoteste: a soma das áreas dá a área do contorno."""
    import numpy as np
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils.kdtree import KDTree
    n = len(C)
    xs, ys = [p[0] for p in C], [p[1] for p in C]
    gx, gy = np.meshgrid(np.arange(min(xs) + step / 2, max(xs), step), np.arange(min(ys) + step / 2, max(ys), step))
    gx, gy = gx.ravel(), gy.ravel()
    ins = inside_polygon(gx, gy, C)
    kd = KDTree(n)
    for i, p in enumerate(C):
        kd.insert((p[0], p[1], 0.0), i)
    kd.balance()
    grid = [(a, b) for a, b, k in zip(gx, gy, ins) if k and kd.find((a, b, 0.0))[2] > 0.4 * step]
    pts = [Vector(p) for p in C] + [Vector(p) for p in grid]
    verts, _, faces, *_ = delaunay_2d_cdt(pts, [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-4)
    area = sum(abs((verts[f[1]] - verts[f[0]]).cross(verts[f[2]] - verts[f[0]])) / 2 for f in faces)
    a_poly = abs(sum(xs[i - 1] * ys[i] - xs[i] * ys[i - 1] for i in range(n))) / 2
    assert abs(area - a_poly) < 0.01 * a_poly + 1.0, "triangulação da zona: %.0f mm2 contra %.0f" % (area, a_poly)
    return [tuple(v) for v in verts], [tuple(f) for f in faces]


FLECHA_ZONA = 0.5   # mm, distância máxima entre o meio de uma aresta da zona e o ponto projetado no mesmo lugar


def glazing_behind_mirror(contour):
    """Fecha o recorte de oclusão da janela dianteira sob a carcaça do retrovisor."""
    mirror = smooth_closed([tuple(p) for p in BP["lado"]["retrovisor_contorno_YZ"]], k=1)
    edges = list(zip(mirror, mirror[1:] + mirror[:1]))
    sill = min(z for _, z in contour)
    result = []
    for y, z in contour:
        # A borda traseira do retrovisor limita o trecho em que o perfil da janela está encoberto.
        hits = [y0 + (y1 - y0) * (z - z0) / (z1 - z0)
                for (y0, z0), (y1, z1) in edges if min(z0, z1) <= z < max(z0, z1)]
        if len(hits) >= 2:
            rear, front = min(hits), max(hits)
            blend = (1.0 - eased(6.0, 18.0, abs(y - rear))) * eased(sill + 1.0, sill + 20.0, z)
            depth = min(48.0, max(0.0, (front - rear) / 2.0 - 5.0))
            y += depth * blend
        result.append((y, z))
    return result


def build_zones(coll, body):
    """Etapa 5: uma malha por zona do blueprint (vidros, grade, faróis, lanternas), projetada na carroceria na
    direção da vista de origem e afastada 2 mm. Cada contorno da metade X+ é triangulado, e cada vértice vira o
    primeiro ponto da carroceria no raio que passa por ele. Nas quinas do casco a corda de um triângulo passa por
    baixo da superfície (até 2,3 mm com passo de 15 mm) e some atrás dela; por isso as arestas cujo meio, ou cujo
    triângulo pelo centro, fica a mais de FLECHA_ZONA do ponto projetado são divididas, até 8 vezes. Triângulos
    com vértice sem acerto saem."""
    import numpy as np
    from conferir import world_to_bp
    from mathutils.bvhtree import BVHTree

    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(body, dg)  # carroceria na origem, sem rotação: coordenadas de objeto = mundo
    lamp_masks = {}
    for z in BP["zonas"]:
        if z["zona"] == "lanterna" and z["vista"] in ("lado", "traseira"):
            mask = np.load(os.path.join(HERE, z["mascara"]))
            p = np.pad(mask, 1)
            lamp_masks[z["vista"]] = mask | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, 1:-1] | p[2:, 1:-1]
    side_mask = lamp_masks["lado"]
    p = np.pad(side_mask, 1)
    lower_wrap = side_mask | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, 1:-1] | p[2:, 1:-1]
    out = []
    for z in BP["zonas"]:
        if "contornos_mm" not in z:
            continue
        (ia, ib), (ic, c0), d = RAIO_ZONA[z["vista"]]
        d = Vector(d)
        other_view = {"lado": "traseira", "traseira": "lado"}.get(z["vista"]) if z["zona"] == "lanterna" else None

        def shows_outside_lens(point):
            """Uma face da lente pode ficar oculta na outra vista pela quina pintada."""
            if other_view == "lado":
                outer = Vector((3.0, point.y, point.z))
                ray = Vector((-1, 0, 0))
            else:
                outer = Vector((point.x, -5.0, point.z))
                ray = Vector((0, 1, 0))
            cover = tree.ray_cast(outer, ray)[0]
            if cover is not None and (point - cover).dot(ray) > .0007:
                return False
            bx, by = world_to_bp(other_view, np.asarray(point) / MM)
            col, row = int(round(bx)), int(round(by))
            mask = lamp_masks[other_view]
            if not (1 <= row < mask.shape[0] - 1 and 1 <= col < mask.shape[1] - 1):
                return True
            if mask[row, col]:
                return False
            if other_view != "lado" or point.z > .965 or not lower_wrap[row, col]:
                return True
            # No pé da quina, o recorte subpixel evita uma borda nova no meio da lente.
            left, top = math.floor(bx), math.floor(by)
            hx, hy = bx - left, by - top
            coverage = ((1 - hx) * (1 - hy) * mask[top, left] + hx * (1 - hy) * mask[top, left + 1]
                        + (1 - hx) * hy * mask[top + 1, left] + hx * hy * mask[top + 1, left + 1])
            return coverage < .24

        def cast(a, b):
            o = [0.0, 0.0, 0.0]
            o[ia], o[ib], o[ic] = a * MM, b * MM, c0 * MM
            hit, normal, _, _ = tree.ray_cast(Vector(o), d)
            if hit is None:
                return None
            # Lateral e traseira usam a mesma superfície da lente, inclusive no encontro.
            if z["zona"] == "lanterna":
                lens = hit + normal * (1.3 * MM)
                if other_view and lens.z > .780 and shows_outside_lens(lens):
                    return None
                return lens
            return hit - d * (AFASTAMENTO * MM)

        bm = bmesh.new()  # malha no plano da vista (mm); a posição 3D fica em proj
        for C in z["contornos_mm"]:
            contour = [tuple(p) for p in C]
            if z["zona"] == "janelas" and max(y for y, _ in contour) > 0:
                contour = glazing_behind_mirror(contour)
            v2, f2 = fill_polygon(smooth_closed(contour, k=1), PASSO_ZONA)
            bv = [bm.verts.new((a, b, 0.0)) for a, b in v2]
            for f in f2:
                bm.faces.new([bv[i] for i in f])
        proj = {}
        for rodada in range(9):
            for v in bm.verts:
                if v not in proj:
                    proj[v] = cast(v.co.x, v.co.y)
            if rodada == 8:
                break
            dividir = set()
            for e in bm.edges:
                p, q = proj[e.verts[0]], proj[e.verts[1]]
                if (e.verts[0].co - e.verts[1].co).length < 1.0:
                    continue
                if p is None or q is None:
                    if other_view and (p is None) != (q is None):
                        dividir.add(e)
                    continue
                m = (e.verts[0].co + e.verts[1].co) / 2
                h = cast(m.x, m.y)
                if h is not None and ((p + q) / 2 - h).length > FLECHA_ZONA * MM:
                    dividir.add(e)
            # um pico da carroceria no meio de um triângulo não aparece nos meios das arestas: confere o centro
            for f in bm.faces:
                ps = [proj[v] for v in f.verts]
                if None in ps or max(e.calc_length() for e in f.edges) < 1.0:
                    continue
                c = f.calc_center_median()
                h = cast(c.x, c.y)
                if h is not None and (sum(ps, Vector()) / len(ps) - h).length > FLECHA_ZONA * MM:
                    dividir.update(f.edges)
            if not dividir:
                break
            bmesh.ops.subdivide_edges(bm, edges=list(dividir), cuts=1, use_grid_fill=False)
            bmesh.ops.triangulate(bm, faces=bm.faces[:])
        verts, idx, faces, perdidos = [], {}, [], 0
        for v in bm.verts:
            if proj[v] is not None:
                idx[v] = len(verts)
                verts.append(tuple(proj[v]))
        for f in bm.faces:
            if any(v not in idx for v in f.verts):
                perdidos += 1
                continue
            tri = [idx[v] for v in f.verts]
            nrm = (Vector(verts[tri[1]]) - Vector(verts[tri[0]])).cross(Vector(verts[tri[2]]) - Vector(verts[tri[0]]))
            faces.append(tuple(tri) if nrm.dot(d) <= 0 else tuple(tri[::-1]))  # normal contra o raio, para fora
        bm.free()
        rgb, rough = ZONA_MATERIAL[z["material"]]
        ob = mesh_object("Zona %s %s X+" % (z["zona"], z["vista"]), verts, faces, material(z["material"], rgb, rough), coll)
        if z["zona"] == "lanterna":
            # A normal da lente acompanha a volta da quina nas duas projeções. Sem isso, as
            # triangulações da chapa aparecem na lente como faces quebradas.
            normals = []
            for v in ob.data.vertices:
                if v.co.z < .780:
                    normals.append(tuple(v.normal))
                    continue
                angle = math.radians(7.0 + 78.0 * eased(-2115.0, -1720.0, v.co.y / MM))
                rise = .10 + 1.3 * (v.co.z - .940)
                normals.append(Vector((math.sin(angle), -math.cos(angle), rise)).normalized())
            ob.data.normals_split_custom_set_from_vertices(normals)
        ob["zona"], ob["vista_origem"] = z["zona"], z["vista"]
        mirror_x(ob)
        print("%s: %d faces, %d rodadas de refino, %d triângulos sem acerto na carroceria" % (
            ob.name, len(faces), rodada, perdidos))
        out.append(ob)
    return out


def build_body(coll, etapa):
    half = 1724.0 / 2  # etapa 2: largura constante da ficha; da etapa 3 em diante, a do topo
    v, f = body_mesh(side_polygon(), half)
    ob = mesh_object("Carroceria X+", v, f, material("Carroceria", (0.80, 0.80, 0.78), 0.4), coll, smooth=False)
    if etapa >= 3:
        apply_plan_width(ob.data)
    if etapa >= 4:
        boolean_full(ob.data, front_prism(), "INTERSECT")
    if etapa >= 5:
        boolean_full(ob.data, arch_cutters(), "DIFFERENCE")
        global CORTE_RETROVISOR
        me_lat, me_py, CORTE_RETROVISOR, rel = cabin_cutters(ob.data)
        boolean_full(ob.data, me_lat, "DIFFERENCE")
        boolean_full(ob.data, me_py, "DIFFERENCE")
        boolean_full(ob.data, headlamp_cutter(), "DIFFERENCE")
        boolean_full(ob.data, taillamp_cutter(), "DIFFERENCE")
        boolean_full(ob.data, taillamp_side_cutter(), "DIFFERENCE")
        boolean_full(ob.data, reflector_pockets(ob.data), "DIFFERENCE")
        ob["cabine"] = json.dumps(rel, ensure_ascii=False)
        print("cabine:", json.dumps({k: {a: b for a, b in v.items() if not isinstance(b, list)} for k, v in rel.items()},
                                    ensure_ascii=False))
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.data.set_sharp_from_angle(angle=math.radians(30))  # sombreamento suave; a geometria não muda
    mirror_x(ob)
    check_closed(ob)
    return ob


def check_closed(ob):
    """Autoteste: com o Mirror aplicado, toda aresta tem exatamente duas faces, percorrida em sentidos opostos
    por elas (orientação consistente), e o volume com sinal é positivo (normais para fora)."""
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    bm.from_mesh(ob.evaluated_get(dg).to_mesh())
    ob.evaluated_get(dg).to_mesh_clear()
    bad = sum(1 for e in bm.edges if len(e.link_loops) != 2)
    flip = sum(1 for e in bm.edges if len(e.link_loops) == 2 and e.link_loops[0].vert == e.link_loops[1].vert)
    vol, n_faces = bm.calc_volume(signed=True), len(bm.faces)
    bm.free()
    assert bad == 0, "%s: %d arestas sem exatamente duas faces" % (ob.name, bad)
    assert flip == 0, "%s: %d arestas com orientação inconsistente" % (ob.name, flip)
    assert vol > 0, "%s: volume com sinal %.4f m3, normais para dentro" % (ob.name, vol)
    print("%s: malha espelhada fechada e orientada, %d faces, volume %.3f m3" % (ob.name, n_faces, vol))


# ----------------------------------------------------------------------------- referências

def _axes_matrix(x_axis, y_axis, z_axis, loc):
    m = Matrix((
        (x_axis[0], y_axis[0], z_axis[0], loc[0]),
        (x_axis[1], y_axis[1], z_axis[1], loc[1]),
        (x_axis[2], y_axis[2], z_axis[2], loc[2]),
        (0, 0, 0, 1)))
    return m


def build_references(coll):
    """Image empties ortográficos, cada vista na escala das cotas oferecidas (escala por eixo)."""
    s = BP["escalas_mm_por_px"]
    sL, sW, sH = s["comprimento"], s["largura"], s["altura"]
    an = BP["ancoras_px"]
    x_fa, yg = an["x_eixo_dianteiro_lado"], an["y_solo"]

    def Y(x):
        return Y_EIXO_D - (x - x_fa) * sL

    out = []
    for vista, ref in BP["imagens_referencia"].items():
        path = os.path.join(HERE, "local", "blueprint", os.path.basename(ref["arquivo"]))
        if not os.path.exists(path):
            print("AVISO: imagem de referência ausente:", path)
            continue
        img = bpy.data.images.load(path, check_existing=True)
        img.filepath = bpy.path.relpath(path) if bpy.data.filepath else path
        x0, y0, x1, y1 = ref["caixa_px"]
        w, h = x1 - x0, y1 - y0
        cx, cy = (x0 + x1 - 1) / 2.0, (y0 + y1 - 1) / 2.0
        if vista == "lado":
            loc = (0.0, Y(cx), (yg - cy) * sH)
            ax = ((0, -1, 0), (0, 0, 1), (-1, 0, 0))
            size, sy = w * sL, sH / sL
            side = "DOUBLE_SIDED"
        elif vista == "topo":
            loc = ((an["y_centro_topo"] - cy) * sW, Y(cx), 0.0)
            ax = ((0, -1, 0), (1, 0, 0), (0, 0, 1))
            size, sy = w * sL, sW / sL
            side = "FRONT"
        elif vista == "frente":
            loc = ((an["x_centro_frente"] - cx) * sW, 0.0, (yg - cy) * sH)
            ax = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))
            size, sy = w * sW, sH / sW
            side = "FRONT"
        elif vista == "traseira":
            loc = ((cx - an["x_centro_traseira"]) * sW, 0.0, (an["y_solo_traseira"] - cy) * sH)
            ax = ((1, 0, 0), (0, 0, 1), (0, -1, 0))
            size, sy = w * sW, sH / sW
            side = "FRONT"
        else:
            continue
        assert w >= h, "o tamanho do image empty assume a largura como maior lado"
        e = bpy.data.objects.new("Blueprint %s" % vista, None)
        e.empty_display_type = "IMAGE"
        e.data = img
        e.empty_display_size = size * MM
        e.empty_image_offset = (-0.5, -0.5)
        e.empty_image_depth = "BACK"
        e.empty_image_side = side
        e.show_empty_image_perspective = False
        e.show_empty_image_orthographic = True
        e.show_empty_image_only_axis_aligned = True
        e.color[3] = 0.6
        e.use_empty_image_alpha = True
        e.matrix_world = _axes_matrix(*ax, [v * MM for v in loc])
        e.scale = (1.0, sy, 1.0)
        e.hide_select = True
        e["escala_mm_por_px"] = [sL if vista in ("lado", "topo") else sW, sH if vista != "topo" else sW]
        coll.objects.link(e)
        out.append(e)
    return out


# ----------------------------------------------------------------------------- cena

def new_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    sc = bpy.context.scene
    sc.name = "Cronos v7 · blueprint e espelho X"
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    root = bpy.data.collections.new("Cronos v7")
    sc.collection.children.link(root)
    refs = bpy.data.collections.new("Blueprint (referência)")
    root.children.link(refs)
    model = bpy.data.collections.new("Modelo X+ (Mirror X)")
    root.children.link(model)
    return sc, root, refs, model


def build(etapa):
    sc, root, refs, model = new_scene()
    build_references(refs)
    rodas = bpy.data.collections.new("Rodas")
    model.children.link(rodas)
    build_wheels(rodas)
    if etapa >= 2:
        carroceria = bpy.data.collections.new("Carroceria")
        model.children.link(carroceria)
        body = build_body(carroceria, etapa)
    if etapa >= 5:
        detalhes = bpy.data.collections.new("Detalhes")
        model.children.link(detalhes)
        build_mirror(detalhes)
        build_antenna(detalhes)
        zonas = bpy.data.collections.new("Zonas de material")
        model.children.link(zonas)
        build_zones(zonas, body)
    sc["etapa"] = etapa
    sc["ficha"] = json.dumps(FICHA, ensure_ascii=False)
    return sc


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    etapa = int(argv[argv.index("--etapa") + 1]) if "--etapa" in argv else 1
    build(etapa)
    out_blend = os.path.join(HERE, "cronos-v7.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
    # caminhos relativos para as imagens locais
    for img in bpy.data.images:
        if img.filepath and not img.filepath.startswith("//"):
            img.filepath = bpy.path.relpath(img.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=out_blend, compress=True)
    print("salvo", out_blend)
    import conferir
    conferir.run(etapa, os.path.join(HERE, "etapa-%d" % etapa), os.path.join(HERE, "local", "etapa-%d" % etapa))


if __name__ == "__main__":
    main()
