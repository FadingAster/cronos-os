"""Mede um mestre do Cronos MY2024 por inteiro, para conferência e travas de regressão.

Uso, na raiz do repositório:

    tools/blender/blender-4.5.17-windows-x64/blender.exe -b --factory-startup <mestre.blend> \
        --python-exit-code 1 --python projects/os/hmi/assets/cronos-2024/conferencia/medir.py -- <saida.json>

Use caminho absoluto na saída. Sem --python-exit-code 1, um erro no script sai com código 0.
Atalho no Windows: conferencia/conferir.ps1 (medição, comparação, fotos e painel).

O script só lê a geometria. Não altera nem salva o .blend.

Eixos do modelo:
- x é lateral, e o lado esquerdo do carro (motorista) é x negativo;
- y é longitudinal, com a frente em +y;
- z é a altura sobre o piso;
- u = 2,182 - y é a distância a partir da ponta dianteira.

Valores no JSON em milímetros, arredondados a 0,1 mm, salvo indicação. As seções estão
descritas em conferencia/README.md. Alterar a grade de amostragem ou acrescentar seções muda a
versão do formato (FORMATO). Com formatos diferentes, o comparador avisa no relatório e só compara
as seções presentes nos dois lados.
"""

import hashlib
import json
import math
import sys
from fnmatch import fnmatch
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

FORMATO = 3  # 2: seção perfil_lateral e simetria sem peças assimétricas; 3: seção lisura
# Grade da lisura (seção 9): u e z em metros; meias cordas em número de passos.
LISURA = {'u': (.55, 3.95), 'z': (.60, 1.08), 'passo_u': .005, 'passo_z': .01,
          'meia_corda_u': 5, 'meia_corda_z': 2, 'limiar_grupo': 2.0, 'max_grupos': 20}
HALF = 2.182

# Peças que não fazem parte da pele externa da carroceria.
FORA_DA_PELE = (
    'Base triangular do retrovisor*', 'Haste do retrovisor*', 'Carcaça do retrovisor*',
    'Borda do retrovisor*', 'Espelho *', 'Alojamento do repetidor*', 'Repetidor de seta*',
    'Base da antena', 'Antena flexível', 'Alojamento da placa*', 'Placa de apresentação*',
    'Faixa da placa*', 'Identificação da placa*', 'Maçaneta *', 'Concha da maçaneta*',
    'Parede interna*', 'Revestimento da caixa*', 'Desembaçador*', 'Limpador*',
)
PLACA = ('Alojamento da placa*', 'Placa de apresentação*', 'Faixa da placa*', 'Identificação da placa*')
RETROVISOR = FORA_DA_PELE[:7]
ANTENA = ('Base da antena', 'Antena flexível')
CARROCERIA = (  # mesmo conjunto do validar.py
    'Capô e linha dos ombros', 'Lateral D · portas e para-lamas', 'Lateral E · portas e para-lamas',
    'Para-choque dianteiro', 'Para-choque traseiro', 'Teto e travessas',
)
VIDRO = {'Vidros laterais e traseiro', 'Para-brisa laminado'}
PRETO = {'Polímero preto acetinado', 'Preto brilho', 'Borracha de vedação', 'Junta de painel',
         'Polímero preto da carcaça do retrovisor'}
PINTURA = 'Pintura · branco perolado'
# Peças que existem num lado só ou fora do centro; ficam fora da conferência de simetria.
ASSIMETRICAS = ('Emblema*', 'Tampa circular do tanque')
LATERAL_E = 'Lateral E · portas e para-lamas'


def casa(nome, padroes):
    return any(fnmatch(nome, p) for p in padroes)


def mm(v):
    return None if v is None else round(v * 1000, 1)


class Malha:
    """Árvore de busca em coordenadas do mundo, com o material de cada polígono."""

    def __init__(self, ob, dg):
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        n = len(me.vertices)
        co = np.empty(n * 3, np.float64)
        me.vertices.foreach_get('co', co)
        co = co.reshape(n, 3)
        mw = np.array(ob.matrix_world)
        self.v = co @ mw[:3, :3].T + mw[:3, 3]
        polys = [tuple(p.vertices) for p in me.polygons]
        self.polys = polys
        self.mat_idx = [p.material_index for p in me.polygons]
        self.areas = [p.area for p in me.polygons]
        slots = [s.material.name if s.material else '' for s in ob.material_slots]
        self.mats = slots or ['']
        self.nome = ob.name
        self.npolys = len(polys)
        self.bvh = BVHTree.FromPolygons([tuple(p) for p in self.v], polys, all_triangles=False) if polys else None
        self.lo = self.v.min(0) if n else np.zeros(3)
        self.hi = self.v.max(0) if n else np.zeros(3)
        ev.to_mesh_clear()

    def material(self, i):
        k = self.mat_idx[i] if 0 <= i < len(self.mat_idx) else 0
        return self.mats[k] if k < len(self.mats) else ''

    def cruza(self, o, d, m=1e-4):
        """Teste de lajes entre o raio e a caixa envolvente."""
        t0, t1 = -1e9, 1e9
        for a in range(3):
            if abs(d[a]) < 1e-12:
                if o[a] < self.lo[a] - m or o[a] > self.hi[a] + m:
                    return False
            else:
                ta = (self.lo[a] - m - o[a]) / d[a]
                tb = (self.hi[a] + m - o[a]) / d[a]
                t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
        return t1 >= max(t0, 0)


class Cena:
    def __init__(self):
        self.dg = bpy.context.evaluated_depsgraph_get()
        sc = bpy.context.scene
        self.raiz = sc.objects['Cronos_2024']
        self.malhas = {}
        self.grupo_de = {}
        for ob in self.raiz.children_recursive:
            if ob.type != 'MESH':
                continue
            anc = [a.name for a in self.ancestrais(ob)]
            if 'Habitáculo visível' in anc:
                g = 'habitaculo'
            elif any(a.startswith('Roda ') for a in anc):
                g = 'roda'
            elif casa(ob.name, FORA_DA_PELE):
                g = 'acessorio'
            else:
                g = 'pele'
            self.malhas[ob.name] = Malha(ob, self.dg)
            self.grupo_de[ob.name] = g
        self.grupos = {g: [m for n, m in self.malhas.items() if self.grupo_de[n] == g]
                       for g in ('pele', 'roda', 'acessorio', 'habitaculo')}

    @staticmethod
    def ancestrais(ob):
        while ob.parent:
            ob = ob.parent
            yield ob

    def lancar(self, o, d, malhas, maxd=20.0):
        o, d = Vector(o), Vector(d).normalized()
        melhor = None
        for m in malhas:
            if m.bvh is None or not m.cruza(o, d):
                continue
            loc, nor, idx, dist = m.bvh.ray_cast(o, d, maxd)
            if loc is not None and (melhor is None or dist < melhor[3]):
                melhor = (loc, nor, (m, idx), dist)
        if melhor is None:
            return None
        loc, nor, (m, idx), dist = melhor
        return loc, nor, m.nome, m.material(idx)


def extensao(malhas):
    lo = np.min([m.lo for m in malhas], 0)
    hi = np.max([m.hi for m in malhas], 0)
    return lo, hi


def impressao(m):
    """Resumo da peça: caixa, centroide e hash dos vértices arredondados a 0,1 mm."""
    q = np.round(m.v * 10000).astype(np.int64)
    h = hashlib.sha1(q.tobytes()).hexdigest()[:16]
    return {
        'grupo': None, 'vertices': int(len(m.v)), 'poligonos': m.npolys,
        'materiais': sorted(set(m.mats)),
        'min': [mm(x) for x in m.lo], 'max': [mm(x) for x in m.hi],
        'centroide': [mm(x) for x in m.v.mean(0)] if len(m.v) else None,
        'hash': h,
    }


def angulo_rampa(pontos, centro, raio, sentido):
    """Ângulo de entrada (sentido +1, frente) ou saída (-1, traseira), em graus."""
    yc, zc = centro
    melhor = 90.0
    for y, z in pontos:
        dy = (y - yc) * sentido
        if dy <= raio * .2:
            continue
        dz = z - zc
        rho = math.hypot(dy, dz)
        if rho <= raio:
            continue
        beta = math.atan2(dz, dy) + math.asin(raio / rho)
        melhor = min(melhor, math.degrees(beta))
    return round(melhor, 2)


def lisura(c, pele):
    """Desvio de cada ponto da pintura da lateral E em relação à corda entre os vizinhos.

    Uma grade de raios horizontais, de -x para +x, cobre a lateral E (ver LISURA). O desvio de
    um ponto é a meia-largura dele menos a média das meias-larguras nas pontas da corda: ±25 mm
    em u (eixo 'u', mesma altura) ou ±20 mm em z (eixo 'z', mesma estação). Positivo é convexo
    (o ponto passa da corda), negativo é côncavo. Só entram cordas cujos pontos, inclusive os
    intermediários, acertam a mesma peça da lateral E, na pintura, com |n_x| >= 0,5. Juntas,
    bordas dos arcos, lanternas e outras peças ficam fora. A linha de caráter aparece como
    convexidade no eixo z; por isso o eixo z só agrupa as concavidades.
    """
    L = LISURA
    lado = [m for m in pele if m.lo[0] < -.5]
    nu = int(round((L['u'][1] - L['u'][0]) / L['passo_u'])) + 1
    nz = int(round((L['z'][1] - L['z'][0]) / L['passo_z'])) + 1
    grade = []
    for j in range(nz):
        z = L['z'][0] + j * L['passo_z']
        linha = []
        for i in range(nu):
            h = c.lancar((-3, HALF - (L['u'][0] + i * L['passo_u']), z), (1, 0, 0), lado)
            ok = (h is not None and h[2].startswith('Lateral E') and h[3] == PINTURA and abs(h[1].x) >= .5)
            linha.append((-h[0].x * 1000, h[2]) if ok else None)
        grade.append(linha)

    def desvios(k, ao_longo_de_u):
        pts = []
        for j in range(nz):
            for i in range(nu):
                b = grade[j][i]
                if b is None:
                    continue
                if ao_longo_de_u:
                    if i < k or i + k >= nu:
                        continue
                    corda = [grade[j][i + t] for t in range(-k, k + 1)]
                else:
                    if j < k or j + k >= nz:
                        continue
                    corda = [grade[j + t][i] for t in range(-k, k + 1)]
                if any(p is None or p[1] != b[1] for p in corda):
                    continue
                pts.append((round(b[0] - (corda[0][0] + corda[-1][0]) / 2, 2),
                            round(L['u'][0] + i * L['passo_u'], 3), round(L['z'][0] + j * L['passo_z'], 2)))
        return pts

    def agrupar(pts):
        sel = sorted(pts, key=lambda t: (t[1], t[2]))
        grupos = []
        for d, u, z in sel:
            for g in grupos:
                if u - g['u'][1] <= .03 and g['z'][0] - .03 <= z <= g['z'][1] + .03:
                    g['u'][1] = max(g['u'][1], u)
                    g['z'] = [min(g['z'][0], z), max(g['z'][1], z)]
                    g['n'] += 1
                    if abs(d) > abs(g['pior'][0]):
                        g['pior'] = [d, u, z]
                    break
            else:
                grupos.append({'u': [u, u], 'z': [z, z], 'n': 1, 'pior': [d, u, z]})
        grupos = [g for g in grupos if g['n'] >= 2]
        return sorted(grupos, key=lambda g: -abs(g['pior'][0]))[:L['max_grupos']]

    res = {'grade': {k: L[k] for k in ('u', 'z', 'passo_u', 'passo_z')},
           'meia_corda_mm': {'u': L['meia_corda_u'] * L['passo_u'] * 1000, 'z': L['meia_corda_z'] * L['passo_z'] * 1000},
           'limiar_grupo_mm': L['limiar_grupo']}
    for eixo, k, ao_longo in (('u', L['meia_corda_u'], True), ('z', L['meia_corda_z'], False)):
        pts = desvios(k, ao_longo)
        lim = L['limiar_grupo']
        relevantes = [p for p in pts if (abs(p[0]) > lim if eixo == 'u' else p[0] < -lim)]
        res[eixo] = {'n': len(pts),
                     'convexo': list(max(pts)) if pts else None,
                     'concavo': list(min(pts)) if pts else None,
                     'grupos': agrupar(relevantes)}
    return res


def main():
    saida = Path(sys.argv[sys.argv.index('--') + 1])
    c = Cena()
    pele, rodas = c.grupos['pele'], c.grupos['roda']
    todas = [m for g in ('pele', 'roda', 'acessorio') for m in c.grupos[g]]
    sc = bpy.context.scene
    res = {'formato': FORMATO, 'arquivo': bpy.data.filepath,
           'arquivo_sha256': hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()}

    # 1. Peças
    pecas = {}
    for nome, m in c.malhas.items():
        p = impressao(m)
        p['grupo'] = c.grupo_de[nome]
        pecas[nome] = p
    res['pecas'] = pecas
    area = {}
    for m in c.malhas.values():
        for i, a in enumerate(m.areas):
            k = m.material(i)
            area[k] = area.get(k, 0) + a
    res['area_por_material_m2'] = {k: round(v, 4) for k, v in sorted(area.items())}

    # 2. Cotas gerais
    corpo = [c.malhas[n] for n in CARROCERIA]
    lo, hi = extensao(corpo)
    rodas_emp = {ob.name: ob.matrix_world.translation.copy() for ob in c.raiz.children if ob.name.startswith('Roda ')}
    fe, fd = rodas_emp['Roda Dianteira E'], rodas_emp['Roda Dianteira D']
    te, td = rodas_emp['Roda Traseira E'], rodas_emp['Roda Traseira D']
    pneus = [c.malhas[n] for n in c.malhas if n.startswith('Pneu ')]
    plo, phi = extensao(pneus)
    pe = c.malhas['Pneu Dianteira E']
    sem_placa = [m for m in todas if not casa(m.nome, PLACA + ANTENA)]
    sem_retro = [m for m in sem_placa if not casa(m.nome, RETROVISOR)]
    lo_sp, hi_sp = extensao(sem_placa)
    lo_sr, hi_sr = extensao(sem_retro)
    lo_t, hi_t = extensao(todas)
    nao_roda = [m for m in todas if m not in rodas]
    lo_nr, _ = extensao(nao_roda)
    entre = [m for m in nao_roda if m.hi[1] > te.y and m.lo[1] < fe.y]
    vao_entre = min(float(m.v[(m.v[:, 1] < fe.y - .35) & (m.v[:, 1] > te.y + .35)][:, 2].min())
                    for m in entre if ((m.v[:, 1] < fe.y - .35) & (m.v[:, 1] > te.y + .35)).any())
    pts_f = [(v[1], v[2]) for m in nao_roda for v in m.v[(m.v[:, 1] > fe.y) & (m.v[:, 2] < .7)][::3]]
    pts_t = [(v[1], v[2]) for m in nao_roda for v in m.v[(m.v[:, 1] < te.y) & (m.v[:, 2] < .7)][::3]]
    raio = (pe.hi[2] - pe.lo[2]) / 2
    res['cotas'] = {
        'comprimento_carroceria': mm(hi[1] - lo[1]),
        'comprimento_sem_placa': mm(hi_sp[1] - lo_sp[1]),
        'comprimento_com_placa': mm(hi_t[1] - lo_t[1]),
        'ponta_dianteira_y': mm(hi[1]), 'ponta_traseira_y': mm(lo[1]),
        'peca_mais_a_frente_sem_placa': max(sem_placa, key=lambda m: m.hi[1]).nome,
        'peca_mais_atras_sem_placa': min(sem_placa, key=lambda m: m.lo[1]).nome,
        'largura_carroceria': mm(hi[0] - lo[0]),
        'largura_sem_retrovisores': mm(hi_sr[0] - lo_sr[0]),
        'peca_mais_larga_sem_retrovisores': max(sem_retro, key=lambda m: m.hi[0]).nome,
        'largura_retrovisores': mm(hi_t[0] - lo_t[0]),
        'altura': mm(c.malhas['Teto e travessas'].hi[2] - plo[2]),
        'altura_maxima_sem_antena': mm(max(m.hi[2] for m in sem_placa) - plo[2]),
        'altura_com_antena': mm(hi_t[2] - plo[2]),
        'piso_dos_pneus_z': mm(plo[2]),
        'entre_eixos': mm(fe.y - te.y),
        'entre_eixos_d': mm(fd.y - td.y),
        'bitola_dianteira': mm(abs(fe.x - fd.x)),
        'bitola_traseira': mm(abs(te.x - td.x)),
        'balanco_dianteiro': mm(hi[1] - fe.y),
        'balanco_traseiro': mm(te.y - lo[1]),
        'eixo_dianteiro_u': mm(HALF - fe.y), 'eixo_traseiro_u': mm(HALF - te.y),
        'centro_roda_z': mm(fe.z), 'centro_roda_traseira_z': mm(te.z),
        'pneu_diametro': mm(pe.hi[2] - pe.lo[2]),
        'pneu_largura': mm(pe.hi[0] - pe.lo[0]),
        'pneu_externo_dianteiro_x': mm(-pe.lo[0]),
        'pneu_externo_traseiro_x': mm(-c.malhas['Pneu Traseira E'].lo[0]),
        'aro_diametro': mm(c.malhas['Aro e talão Dianteira E'].hi[2] - c.malhas['Aro e talão Dianteira E'].lo[2]),
        'vao_livre_minimo': mm(lo_nr[2]),
        'vao_livre_entre_eixos': mm(vao_entre),
        'angulo_entrada_graus': angulo_rampa(pts_f, (fe.y, fe.z), raio, 1),
        'angulo_saida_graus': angulo_rampa(pts_t, (te.y, te.z), raio, -1),
    }

    # 3. Meia-largura do lado esquerdo, grade de 25 mm
    ys = [round(2.20 - .025 * i, 3) for i in range(177)]
    zs = [round(.20 + .025 * k, 3) for k in range(41)]
    nomes = sorted(c.malhas)
    cod = {n: i for i, n in enumerate(nomes)}
    grade, quem = [], []
    for y in ys:
        lin, lq = [], []
        for z in zs:
            h = c.lancar((-3, y, z), (1, 0, 0), pele)
            ok = h is not None and h[0].x < 0
            lin.append(mm(-h[0].x) if ok else None)
            lq.append(cod[h[2]] if ok else -1)
        grade.append(lin)
        quem.append(lq)
    res['nomes'] = nomes
    res['meia_largura'] = {'y': ys, 'z': zs, 'valor': grade, 'peca': quem}

    # Simetria: lado direito na mesma grade, de 4 em 4 pontos, sem as peças assimétricas
    assim = 0.0
    pior = None
    simetricas = [m for m in pele if not casa(m.nome, ASSIMETRICAS)]
    for i in range(0, len(ys), 4):
        for k in range(0, len(zs), 2):
            h = c.lancar((3, ys[i], zs[k]), (-1, 0, 0), simetricas)
            e = c.lancar((-3, ys[i], zs[k]), (1, 0, 0), simetricas)
            if h is None or e is None or h[0].x <= 0 or e[0].x >= 0:
                continue
            d = abs(h[0].x + e[0].x) * 1000
            if d > assim:
                assim, pior = d, (ys[i], zs[k])
    res['simetria'] = {'maior_diferenca_mm': round(assim, 2), 'onde_y_z': pior,
                       'sem': list(ASSIMETRICAS)}

    # 4. Topo, pontas e fundo
    topo = {}
    for x in (0, -.25, -.50, -.65, -.75, -.80):
        lin = []
        for i in range(221):
            y = 2.20 - .02 * i
            h = c.lancar((x, y, 3), (0, 0, -1), pele)
            lin.append([mm(h[0].z), cod[h[2]]] if h else None)
        topo[str(x)] = lin
    res['topo'] = {'y_inicio': 2.20, 'passo': .02, 'linhas': topo}
    pontas = {}
    for x in (0, -.30, -.60, -.75, -.82):
        fr, tr = [], []
        for k in range(57):
            z = .14 + .02 * k
            h = c.lancar((x, 5, z), (0, -1, 0), pele)
            fr.append([mm(h[0].y), cod[h[2]]] if h else None)
            h = c.lancar((x, -5, z), (0, 1, 0), pele)
            tr.append([mm(h[0].y), cod[h[2]]] if h else None)
        pontas[str(x)] = {'frente': fr, 'traseira': tr}
    res['pontas'] = {'z_inicio': .14, 'passo': .02, 'linhas': pontas}
    fundo = {}
    for x in (0, -.40, -.70, -.80):
        lin = []
        for i in range(89):
            y = 2.20 - .05 * i
            h = c.lancar((x, y, -1), (0, 0, 1), pele)
            lin.append([mm(h[0].z), cod[h[2]]] if h else None)
        fundo[str(x)] = lin
    res['fundo'] = {'y_inicio': 2.20, 'passo': .05, 'linhas': fundo}

    # 5. Contorno das caixas de roda: raio da borda da chapa por ângulo, a partir do centro da roda
    liners = [m for m in c.grupos['acessorio'] if casa(m.nome, ('Revestimento da caixa*', 'Parede interna*'))]
    alvo = pele + rodas + liners
    arcos = {}
    for nome, ctr in (('dianteira', fe), ('traseira', te)):
        lin = []
        for a in range(-90, 91, 5):
            ar = math.radians(a)
            borda = None
            for j in range(166):
                r = .30 + .002 * j
                y, z = ctr.y + r * math.sin(ar), ctr.z + r * math.cos(ar)
                if z < .02:
                    break
                h = c.lancar((-3, y, z), (1, 0, 0), alvo)
                if h and c.grupo_de[h[2]] == 'pele' and h[3] == PINTURA:
                    borda = (r, -h[0].x)
                    break
            lin.append([a, mm(borda[0]) if borda else None, mm(borda[1]) if borda else None])
        arcos[nome] = lin
    res['arcos'] = {'angulos_e_raio_e_meia_largura': arcos,
                    'nota': 'ângulo 0 = vertical; positivo para a frente (+y)'}

    # 6. Janelas no perfil: classes de material ao longo de z, por estação
    def classe(h):
        if h is None:
            return 'nada'
        if h[3] in VIDRO:
            return 'vidro'
        if h[3] in PRETO:
            return 'preto'
        if h[3] == PINTURA:
            return 'pintura'
        return 'outro'

    janelas = []
    for i in range(154):
        u = .90 + .02 * i
        y = HALF - u
        trechos = []
        for k in range(224):
            z = .85 + .003 * k
            cl = classe(c.lancar((-3, y, z), (1, 0, 0), pele))
            if trechos and trechos[-1][0] == cl:
                trechos[-1][2] = mm(z)
            else:
                trechos.append([cl, mm(z), mm(z)])
        janelas.append([round(u, 3), trechos])
    res['janelas_perfil'] = janelas
    centro = {}
    for x in (0, -.30):
        trechos = []
        for i in range(701):
            y = 1.40 - .005 * i
            h = c.lancar((x, y, 3), (0, 0, -1), pele)
            cl = classe(h)
            if trechos and trechos[-1][0] == cl:
                trechos[-1][2] = mm(HALF - y)
            else:
                trechos.append([cl, mm(HALF - y), mm(HALF - y)])
        centro[str(x)] = trechos
    res['vidros_em_planta_u'] = centro

    # 7. Linha de caráter: maior convexidade da lateral esquerda entre z = 0,74 e 1,04
    lateral = [c.malhas[LATERAL_E]]
    zl = np.array([.70 + .0025 * k for k in range(153)])
    carater = []
    for i in range(176):
        u = .40 + .02 * i
        y = HALF - u
        w = np.array([np.nan if (h := c.lancar((-3, y, z), (1, 0, 0), lateral)) is None or h[0].x > 0
                      else -h[0].x for z in zl])
        ok = np.isfinite(w)
        if ok.sum() < 60:
            carater.append([round(u, 3), None, None, None])
            continue
        w = np.interp(zl, zl[ok], w[ok])
        ker = np.array([1, 4, 6, 4, 1], float) / 16
        ws = np.convolve(np.pad(w, 2, mode='edge'), ker, 'valid')
        d2 = np.gradient(np.gradient(ws, .0025), .0025)
        faixa = (zl >= .74) & (zl <= 1.04)
        j = int(np.flatnonzero(faixa)[np.argmin(d2[faixa])])
        zc = zl[j]
        a = np.interp(zc - .02, zl, ws)
        b = np.interp(zc + .02, zl, ws)
        carater.append([round(u, 3), mm(zc), round((a - b) * 1000, 2), round(float(d2[j]), 1)])
    res['linha_carater'] = {'colunas': ['u_m', 'z_mm', 'queda_40mm_mm', 'curvatura_1_por_m'],
                            'pontos': carater}

    # 7b. Perfil vertical fino da lateral esquerda, para forma da linha de caráter e do ombro
    zp = [round(.60 + .0025 * k, 4) for k in range(221)]
    estacoes = [round(.50 + .10 * i, 2) for i in range(35)]
    perfis = []
    for u in estacoes:
        y = HALF - u
        lin = []
        for z in zp:
            h = c.lancar((-3, y, z), (1, 0, 0), lateral)
            lin.append(mm(-h[0].x) if h is not None and h[0].x < 0 else None)
        perfis.append(lin)
    res['perfil_lateral'] = {'peca': LATERAL_E, 'u': estacoes, 'z_inicio': .60, 'passo': .0025,
                             'meia_largura': perfis}

    # 8. Juntas: posição u onde cada junta cruza os planos horizontais z = 0,30 a 1,05
    juntas = {}
    for nome in ('Porta dianteira · junta E', 'Porta traseira · junta E',
                 'Emenda do para-choque dianteiro · junta E', 'Emenda do para-choque traseiro · junta E'):
        m = c.malhas.get(nome)
        if m is None:
            continue
        arestas = {tuple(sorted((p[i], p[(i + 1) % len(p)]))) for p in m.polys for i in range(len(p))}
        a = np.array(sorted(arestas))
        za, zb = m.v[a[:, 0], 2], m.v[a[:, 1], 2]
        por_z = {}
        for z0 in [round(.30 + .05 * k, 2) for k in range(16)]:
            cruza = (np.minimum(za, zb) <= z0) & (np.maximum(za, zb) > z0)
            if not cruza.any():
                continue
            t = (z0 - za[cruza]) / (zb[cruza] - za[cruza])
            ya = m.v[a[cruza, 0], 1] + t * (m.v[a[cruza, 1], 1] - m.v[a[cruza, 0], 1])
            us = np.sort(HALF - ya)
            grupos, atual = [], [us[0]]
            for v in us[1:]:
                if v - atual[-1] > .025:
                    grupos.append(atual)
                    atual = []
                atual.append(v)
            grupos.append(atual)
            por_z[f'{z0:.2f}'] = [mm(float(np.median(g))) for g in grupos]
        juntas[nome] = por_z
    res['juntas_u_por_z'] = juntas

    # 9. Lisura da pintura da lateral E (dobras, sulcos e calombos)
    res['lisura'] = lisura(c, pele)

    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('MEDIR_OK', saida)
    for k, v in res['cotas'].items():
        print(f'  {k}: {v}')
    print('  simetria:', res['simetria'])
    for eixo in ('u', 'z'):
        l = res['lisura'][eixo]
        print(f'  lisura {eixo}: convexo {l["convexo"]}, côncavo {l["concavo"]}, {len(l["grupos"])} grupo(s)')


main()
