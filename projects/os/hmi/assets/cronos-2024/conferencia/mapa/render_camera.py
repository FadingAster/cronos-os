# render_camera.py -- <camera.json> <saida.png> <largura> [amostras]
# Renderiza o mestre aberto com a câmera do JSON (posição, matriz R em linhas, foco em px no tamanho do JSON),
# com a luz do estúdio da cena. Não salva o .blend.
import sys, json
import bpy
import numpy as np
from mathutils import Matrix
a = sys.argv[sys.argv.index('--') + 1:]
cj, saida, larg = json.load(open(a[0], encoding='utf-8')), a[1], int(a[2])
amostras = int(a[3]) if len(a) > 3 else 24
W, H = cj['tamanho']
sc = bpy.context.scene
cam = bpy.data.objects.new('Câmera da foto', bpy.data.cameras.new('Câmera da foto'))
sc.collection.objects.link(cam)
R = np.array(cj['R_linhas'])  # linhas: x, y, z da câmera no mundo
M = Matrix([[R[0, 0], R[1, 0], R[2, 0], cj['posicao'][0]],
            [R[0, 1], R[1, 1], R[2, 1], cj['posicao'][1]],
            [R[0, 2], R[1, 2], R[2, 2], cj['posicao'][2]],
            [0, 0, 0, 1]])
cam.matrix_world = M
cam.data.sensor_fit = 'HORIZONTAL'
cam.data.sensor_width = 36
cam.data.lens = cj['foco_px'] * 36 / W
cam.data.clip_start, cam.data.clip_end = .05, 200
sc.camera = cam
sc.render.engine = 'CYCLES'
sc.cycles.samples = amostras
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = larg, int(round(larg * H / W))
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = saida
bpy.ops.render.render(write_still=True)
print('RENDER_CAM_OK', saida)
