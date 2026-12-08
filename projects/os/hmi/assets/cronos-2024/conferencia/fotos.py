"""Fotos padronizadas de um mestre do Cronos, para ver as alterações e comparar com as fotos reais.

Uso, na raiz do repositório:

    tools/blender/blender-4.5.17-windows-x64/blender.exe -b --factory-startup <mestre.blend> \
        --python-exit-code 1 --python projects/os/hmi/assets/cronos-2024/conferencia/fotos.py -- <pasta> [opções]

Use caminhos absolutos. Sem --python-exit-code 1, um erro no script sai com código 0.
Atalho no Windows: conferencia/fotos.ps1 (fotos e painel de antes e depois).

Opções:
    --vistas a,b,c   vistas a renderizar (padrão: todas as de VISTAS). Use --listar para ver os nomes.
    --modo m         estudio (padrão), rasante, zebra, uma lista como estudio,rasante, ou todos.
    --fotos a,b      fotos de perfil para sobrepor (padrão: 826312,viasul,my26); 'nenhuma' desliga.
    --rapido         metade da resolução e 8 amostras, para conferência rápida.
    --amostras n     amostras do Cycles (padrão 32).

Saídas na pasta:
    <vista>-<modo>.png                 render da vista;
    foto-<foto>-modelo.png             modelo renderizado pela câmera reconstruída da foto;
    foto-<foto>-bordas.png             foto real com as bordas do modelo em vermelho;
    foto-<foto>-mistura.png            metade foto, metade modelo;
    fotos.json                         câmeras, modos e arquivos gerados.

O script não salva o .blend. As câmeras e luzes que cria ficam só na memória.
As vistas ortográficas usam escala fixa: o JSON registra os mm por pixel de cada uma.
Rodadas seguintes na mesma pasta, com o mesmo mestre (caminho e SHA-256), acrescentam
entradas ao fotos.json. Com outro mestre, as entradas antigas são descartadas e o script avisa.
Para comparar duas rodadas, use painel.py.
"""

import hashlib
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

# nome: (tipo, olho, alvo, lente ou escala ortográfica, largura, altura)
VISTAS = {
    'perfil-esq': ('orto', (-10, 0, .78), (0, 0, .78), 4.80, 1920, 768),
    'perfil-dir': ('orto', (10, 0, .78), (0, 0, .78), 4.80, 1920, 768),
    'frente': ('orto', (0, 10, .80), (0, 0, .80), 2.20, 1100, 880),
    'traseira': ('orto', (0, -10, .80), (0, 0, .80), 2.20, 1100, 880),
    'topo': ('orto', (0, 0, 10), (0, 0, 0), 4.80, 1920, 960),
    'dianteira-34': ('persp', (-5.4, 8.7, .87), (0, .14, .70), 70, 1440, 900),
    'traseira-34': ('persp', (-6.0, -8.0, .80), (0, -.13, .70), 70, 1440, 900),
    'dianteira-34-dir': ('persp', (5.4, 8.7, .87), (0, .14, .70), 70, 1440, 900),
    'traseira-34-dir': ('persp', (6.0, -8.0, .80), (0, -.13, .70), 70, 1440, 900),
    'roda-dianteira': ('persp', (-3.6, 2.9, .80), (-.75, 1.30, .60), 45, 1440, 900),
    'roda-traseira': ('persp', (-3.6, -3.4, .85), (-.75, -1.25, .65), 45, 1440, 900),
    'roda-dianteira-rasante': ('persp', (-1.6, 5.4, .95), (-.80, 1.3, .62), 50, 1440, 900),
    'roda-traseira-rasante': ('persp', (-1.6, -5.2, .95), (-.80, -1.3, .65), 50, 1440, 900),
    'linha-carater': ('persp', (-2.2, 5.6, 1.05), (-.78, -.6, .88), 40, 1440, 900),
    'tampa-traseira': ('persp', (-2.6, -4.8, 1.55), (-.25, -1.95, .92), 45, 1440, 900),
    'frente-detalhe': ('persp', (-2.3, 4.9, 1.05), (-.25, 1.95, .62), 45, 1440, 900),
    # Lateral E de perto, quase de perfil, para o ombro e o fim da linha de caráter (u 0,6–1,3 e 3,4–4,0).
    'paralama-dianteiro': ('persp', (-3.4, 2.1, 1.10), (-.84, 1.12, .90), 60, 1440, 900),
    'paralama-traseiro': ('persp', (-3.4, -.75, 1.20), (-.84, -1.55, .98), 60, 1440, 900),
}
FOTOS_PADRAO = ('826312', 'viasul', 'my26')


def opcoes():
    a = sys.argv[sys.argv.index('--') + 1:]
    o = {'pasta': Path(a[0]), 'vistas': list(VISTAS), 'modo': 'estudio', 'fotos': list(FOTOS_PADRAO),
         'rapido': False, 'amostras': 32, 'listar': False}
    i = 1
    while i < len(a):
        k = a[i]
        if k == '--vistas':
            o['vistas'] = [v for v in a[i + 1].split(',') if v and v != 'nenhuma']
            i += 2
        elif k == '--modo':
            o['modo'] = a[i + 1]
            i += 2
        elif k == '--fotos':
            o['fotos'] = [] if a[i + 1] == 'nenhuma' else a[i + 1].split(',')
            i += 2
        elif k == '--amostras':
            o['amostras'] = int(a[i + 1])
            i += 2
        elif k == '--rapido':
            o['rapido'] = True
            i += 1
        elif k == '--listar':
            o['listar'] = True
            i += 1
        else:
            raise SystemExit(f'opção desconhecida: {k}')
    return o


def mirar(cam, olho, alvo):
    cam.location = olho
    cam.rotation_euler = (Vector(alvo) - Vector(olho)).to_track_quat('-Z', 'Y').to_euler()


def preparar_render(sc, amostras):
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = amostras
    sc.cycles.use_denoising = True
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.film_transparent = False


def luzes_da_cena():
    return [ob for ob in bpy.context.scene.objects if ob.type == 'LIGHT']


def modo_rasante(sc):
    """Desliga as luzes do estúdio e acende um sol baixo, que realça vincos e relevos."""
    estado = [(ob, ob.hide_render) for ob in luzes_da_cena()]
    for ob, _ in estado:
        ob.hide_render = True
    sol = bpy.data.objects.new('Sol rasante', bpy.data.lights.new('Sol rasante', 'SUN'))
    sol.data.energy = 4.5
    sol.data.angle = math.radians(1.5)
    sol.rotation_euler = (math.radians(82), 0, math.radians(-120))
    sc.collection.objects.link(sol)
    mundo = sc.world
    forca = None
    if mundo and mundo.use_nodes:
        bg = next((n for n in mundo.node_tree.nodes if n.type == 'BACKGROUND'), None)
        if bg:
            forca = (bg, bg.inputs['Strength'].default_value)
            bg.inputs['Strength'].default_value = .08

    def desfazer():
        for ob, h in estado:
            ob.hide_render = h
        bpy.data.objects.remove(sol)
        if forca:
            forca[0].inputs['Strength'].default_value = forca[1]
    return desfazer


def modo_zebra(sc):
    """Faixas horizontais refletidas na pintura: continuidade de superfície e ondulações."""
    estado = [(ob, ob.hide_render) for ob in luzes_da_cena()]
    for ob, _ in estado:
        ob.hide_render = True
    mundo_antes = sc.world
    w = bpy.data.worlds.new('Zebra')
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mat = nt.nodes.new('ShaderNodeMath')
    mat.operation = 'MULTIPLY'
    mat.inputs[1].default_value = 14.0
    sen = nt.nodes.new('ShaderNodeMath')
    sen.operation = 'SINE'
    deg = nt.nodes.new('ShaderNodeMath')
    deg.operation = 'GREATER_THAN'
    deg.inputs[1].default_value = 0.0
    bg = nt.nodes.new('ShaderNodeBackground')
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], mat.inputs[0])
    nt.links.new(mat.outputs[0], sen.inputs[0])
    nt.links.new(sen.outputs[0], deg.inputs[0])
    nt.links.new(deg.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    espelho = bpy.data.materials.new('Zebra · pintura')
    espelho.use_nodes = True
    p = next(n for n in espelho.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (.02, .02, .02, 1)
    p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = .04
    trocas = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        for s in ob.material_slots:
            if s.material and s.material.name.startswith('Pintura'):
                trocas.append((s, s.material))
                s.material = espelho

    def desfazer():
        for s, m in trocas:
            s.material = m
        sc.world = mundo_antes
        for ob, h in estado:
            ob.hide_render = h
    return desfazer


def renderizar(sc, cam, nome, vista, pasta, rapido):
    tipo, olho, alvo, lente, w, h = vista
    cam.data.type = 'ORTHO' if tipo == 'orto' else 'PERSP'
    if tipo == 'orto':
        cam.data.ortho_scale = lente
    else:
        cam.data.lens = lente
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.sensor_width = 36
    cam.data.shift_x = cam.data.shift_y = 0
    cam.data.clip_start, cam.data.clip_end = .05, 200
    mirar(cam, olho, alvo)
    k = .5 if rapido else 1
    sc.render.resolution_x, sc.render.resolution_y = int(w * k), int(h * k)
    sc.render.filepath = str(pasta / f'{nome}.png')
    bpy.ops.render.render(write_still=True)
    info = {'arquivo': f'{nome}.png', 'tipo': tipo, 'olho': olho, 'alvo': alvo,
            'largura_px': sc.render.resolution_x, 'altura_px': sc.render.resolution_y,
            'amostras': sc.cycles.samples}
    if tipo == 'orto':
        info['mm_por_px'] = round(lente * 1000 / sc.render.resolution_x, 3)
    else:
        info['lente_mm'] = lente
    return info


def imagem(path):
    im = bpy.data.images.load(str(path))
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()
    bpy.data.images.remove(im)
    return a


def salvar(a, path):
    h, w = a.shape[:2]
    im = bpy.data.images.new('saida', w, h, alpha=True)
    im.pixels = np.ascontiguousarray(a[::-1]).ravel()
    im.filepath_raw = str(path)
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)


def foto_colorida(aj, arquivo):
    """Mesma redução de tamanho usada por ajuste_silhueta.load_gray, mas em cores."""
    im = bpy.data.images.load(str(arquivo))
    try:
        w, h = im.size
        k = min(1.0, aj['MAX_SIDE'] / max(w, h))
        if k < 1:
            im.scale(int(w * k), int(h * k))
            w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()
    finally:
        bpy.data.images.remove(im)
    a[..., 3] = 1
    return a


def cores_por_material():
    """Cor única e chapada por material, para achar as bordas entre peças no render."""
    rng = np.random.default_rng(7)
    trocas = []
    usados = {}
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        for s in ob.material_slots:
            m = s.material
            if not m or m.name in usados:
                continue
            emis = bpy.data.materials.new('ID ' + m.name)
            emis.use_nodes = True
            nt = emis.node_tree
            for n in list(nt.nodes):
                nt.nodes.remove(n)
            e = nt.nodes.new('ShaderNodeEmission')
            e.inputs['Color'].default_value = (*rng.uniform(.15, 1, 3), 1)
            o = nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(e.outputs[0], o.inputs[0])
            usados[m.name] = emis
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        for s in ob.material_slots:
            if s.material and s.material.name in usados:
                trocas.append((s, s.material))
                s.material = usados[s.material.name]

    def desfazer():
        for s, m in trocas:
            s.material = m
    return desfazer


def bordas(idimg):
    a = idimg
    d = np.zeros(a.shape[:2], bool)
    dif_x = np.abs(a[:, 1:] - a[:, :-1]).sum(2) > .04
    dif_y = np.abs(a[1:] - a[:-1]).sum(2) > .04
    d[:, 1:] |= dif_x
    d[:, :-1] |= dif_x
    d[1:] |= dif_y
    d[:-1] |= dif_y
    return d


def camera_da_foto(sc, cam, aj, nome):
    cfg = aj['PHOTOS'][nome]
    px, lum = aj['load_gray'](cfg['file'])
    mask = aj['car_component'](aj['edge_mask'](lum), cfg['wheels'])
    c = aj['Camera'](cfg, mask)
    h, w = lum.shape
    cam.data.type = 'PERSP'
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.sensor_width = 36
    cam.data.lens = c.f * 36 / w
    cam.data.shift_x = cam.data.shift_y = 0
    cam.data.clip_start, cam.data.clip_end = .05, 200
    cam.location = c.pos
    cam.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    return c, cfg, (w, h)


def main():
    o = opcoes()
    if o['listar']:
        print('VISTAS', ', '.join(VISTAS))
        return
    pasta = o['pasta'].resolve()
    pasta.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    amostras = 8 if o['rapido'] else o['amostras']
    preparar_render(sc, amostras)
    cam = bpy.data.objects.new('Câmera de conferência', bpy.data.cameras.new('Câmera de conferência'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sha = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() if bpy.data.filepath else None
    relatorio = {'mestre': bpy.data.filepath, 'mestre_sha256': sha, 'amostras': amostras, 'rapido': o['rapido'],
                 'vistas': {}, 'fotos': {}}
    modos = ['estudio', 'rasante', 'zebra'] if o['modo'] == 'todos' else o['modo'].split(',')
    for modo in modos:
        if modo not in ('estudio', 'rasante', 'zebra'):
            raise SystemExit(f'modo desconhecido: {modo}')
    for nome in o['vistas']:
        if nome not in VISTAS:
            raise SystemExit(f'vista desconhecida: {nome}. Vistas: {", ".join(VISTAS)}')
    for modo in modos:
        desfazer = {'estudio': lambda s: (lambda: None), 'rasante': modo_rasante, 'zebra': modo_zebra}[modo](sc)
        try:
            for nome in o['vistas']:
                if nome not in VISTAS:
                    raise SystemExit(f'vista desconhecida: {nome}')
                info = renderizar(sc, cam, f'{nome}-{modo}', VISTAS[nome], pasta, o['rapido'])
                relatorio['vistas'][f'{nome}-{modo}'] = info
                print('FOTO_OK', nome, modo)
        finally:
            desfazer()

    if o['fotos']:
        aj = run_path(str(ASSET / 'v6' / 'ajuste_silhueta.py'))
        carro = set(ob.name for ob in sc.objects['Cronos_2024'].children_recursive) | {'Cronos_2024'}
        for ob in sc.objects:  # só o carro aparece sobre a foto; o piso de apresentação sai
            if ob.type == 'MESH' and ob.name not in carro:
                ob.hide_render = True
        for nome in o['fotos']:
            c, cfg, (w, h) = camera_da_foto(sc, cam, aj, nome)
            sc.render.filepath = str(pasta / f'foto-{nome}-modelo.png')
            sc.render.film_transparent = True
            bpy.ops.render.render(write_still=True)
            desfazer = cores_por_material()
            try:
                sc.render.filepath = str(pasta / f'_id-{nome}.png')
                sc.cycles.samples = 1
                sc.cycles.use_denoising = False
                sc.render.filter_size = 0.01
                bpy.ops.render.render(write_still=True)
            finally:
                desfazer()
                sc.cycles.samples = amostras
                sc.cycles.use_denoising = True
                sc.render.filter_size = 1.5
                sc.render.film_transparent = False
            foto = foto_colorida(aj, cfg['file'])
            modelo = imagem(pasta / f'foto-{nome}-modelo.png')
            ids = imagem(pasta / f'_id-{nome}.png')
            (pasta / f'_id-{nome}.png').unlink()
            borda = bordas(ids)
            sobre = foto.copy()
            sobre[borda] = (1, 0, 0, 1)
            salvar(sobre, pasta / f'foto-{nome}-bordas.png')
            alfa = modelo[..., 3:4] * .5
            mistura = foto * (1 - alfa) + np.concatenate([modelo[..., :3], np.ones_like(alfa)], 2) * alfa
            mistura[..., 3] = 1
            salvar(mistura, pasta / f'foto-{nome}-mistura.png')
            relatorio['fotos'][nome] = {'arquivos': [f'foto-{nome}-modelo.png', f'foto-{nome}-bordas.png',
                                                     f'foto-{nome}-mistura.png'],
                                        'amostras': amostras, 'camera': c.info(), 'lente_mm': round(cam.data.lens, 3),
                                        'largura_px': w, 'altura_px': h, 'mm_por_px_no_plano_das_rodas':
                                        round(1000 * (c.D - .73) / c.f, 3)}
            print('FOTO_OK', 'foto', nome)
    destino = pasta / 'fotos.json'
    if destino.exists():
        try:
            antigo = json.loads(destino.read_text(encoding='utf-8'))
        except ValueError:
            antigo = None
        if antigo and (antigo.get('mestre'), antigo.get('mestre_sha256')) == (relatorio['mestre'], sha):
            for chave in ('vistas', 'fotos'):
                relatorio[chave] = {**antigo.get(chave, {}), **relatorio[chave]}
        elif antigo:
            print('AVISO: fotos.json desta pasta era de outro mestre; entradas antigas descartadas:',
                  antigo.get('mestre'), (antigo.get('mestre_sha256') or '')[:16])
    destino.write_text(json.dumps(relatorio, ensure_ascii=False, indent=1), encoding='utf-8')
    print('FOTOS_FIM', pasta)


main()
