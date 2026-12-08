# camera_traseira34.py <saida.json> -- resolve a câmera da foto oficial MY26 de traseira 3/4 (tamanho de trabalho 2880 x 1620)
# por Gauss-Newton (passo amortecido fixo), com pontos que não vêm do modelo: centros das rodas (ficha, plano do cubo 0,73 m, raio 0,3015)
# e pontos do perfil MY26 (câmera de ajuste_silhueta, plano x = 0). Grava o JSON indicado.
# LIMITAÇÃO (OS-HMI-3D-40): resíduo de cerca de 15 px em 2880 px, dominado pelo topo da vigia, e o ajuste
# não fecha quando se acrescentam pontos da lanterna ou dos pneus (imagem do site provavelmente recortada, centro
# óptico fora do meio). Serve só para comparação visual de forma, não para medir em mm.
import json, sys
import numpy as np
W, H = 2880, 1620
CX, CY = W / 2, H / 2
HALF = 2.182
R_PNEU = .3015
pts = [  # nome, X (x, y, z), pixel (col, row), peso
    ('cubo dianteiro E', (-.73, HALF - .843, R_PNEU), (796, 959), 1.0),
    ('cubo traseiro E', (-.73, HALF - 3.364, R_PNEU), (1258, 1062), 1.0),
    ('pé da antena', (0, HALF - 3.020, 1.535), (1585, 404), 1.0),
    ('topo da vigia no eixo', (0, HALF - 3.305, 1.448), (1713, 447), .5),
    ('aba da tampa no eixo', (0, HALF - 4.209, 1.139), (1912, 625), 1.0),
]
X = np.array([p[1] for p in pts], float)
uv = np.array([p[2] for p in pts], float)
wt = np.repeat(np.array([p[3] for p in pts]), 2)

def rot(r):
    th = np.linalg.norm(r)
    if th < 1e-12:
        return np.eye(3)
    k = r / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K

def olhar(c, alvo):
    f = np.array(alvo, float) - c; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    Rm = np.array([r, u, -f])  # linhas: eixos x, y, z da câmera no mundo
    # vetor de rotação a partir da matriz
    ang = np.arccos(np.clip((np.trace(Rm) - 1) / 2, -1, 1))
    if ang < 1e-9:
        return np.zeros(3)
    v = np.array([Rm[2, 1] - Rm[1, 2], Rm[0, 2] - Rm[2, 0], Rm[1, 0] - Rm[0, 1]]) / (2 * np.sin(ang))
    return v * ang

def proj(p, X):
    c, r, f = p[:3], p[3:6], p[6]
    Rm = rot(r)
    Xc = (X - c) @ Rm.T
    return np.stack([CX + f * Xc[:, 0] / -Xc[:, 2], CY - f * Xc[:, 1] / -Xc[:, 2]], 1)

def resid(p):
    return ((proj(p, X) - uv).ravel()) * wt

c0 = np.array([-4.5, -7.0, 1.7])
p = np.concatenate([c0, olhar(c0, (0, -.6, .75)), [4000.0]])
for it in range(200):
    r0 = resid(p)
    J = np.zeros((len(r0), 7))
    for k in range(7):
        d = np.zeros(7); d[k] = 1e-6 * max(1, abs(p[k]))
        J[:, k] = (resid(p + d) - r0) / d[k]
    lam = 1e-3
    step = np.linalg.solve(J.T @ J + lam * np.diag(np.diag(J.T @ J)), -J.T @ r0)
    p = p + step
    if np.linalg.norm(step) < 1e-9:
        break
res = proj(p, X) - uv
print('iterações', it, 'resíduo rms px', round(float(np.sqrt((res ** 2).mean())), 2))
for (n, *_), e in zip(pts, res):
    print(f'  {n:24s} erro px {e[0]:+6.2f} {e[1]:+6.2f}')
Rm = rot(p[3:6])
print('câmera', np.round(p[:3], 3), 'foco px', round(p[6], 1), 'lente 36mm', round(p[6] * 36 / W, 2))
print('direção de visada', np.round(-Rm[2], 3))
json.dump({'tamanho': [W, H], 'posicao': p[:3].tolist(), 'rotvec': p[3:6].tolist(), 'foco_px': p[6],
           'R_linhas': Rm.tolist(), 'pontos': [[n, list(x), list(u), w] for n, x, u, w in pts],
           'erro_px': res.tolist()}, open(sys.argv[1], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
