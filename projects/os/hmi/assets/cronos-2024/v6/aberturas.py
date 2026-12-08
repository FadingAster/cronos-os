"""Cronos MY2024 v6 · etapa 2: aberturas da cabine sobre a casca.

Os contornos vêm da v5 (modelar.py, OS-HMI-3D-09), medidos no perfil oficial MY23 826312, e
usam a mesma parametrização:

- janelas laterais e área preta (colunas B e C, moldura): (u, t), com z = cintura + t·(calha −
  cintura), pelas colunas da tabela CABIN;
- para-brisa e vigia: (u, η), com x = η · meia largura do teto.

Cada contorno vira um prisma de corte: ao longo de X para as laterais e de Z para teto e vidros.
A casca recebe os cortes como booleanos exatos. Vidros e acabamento preto são cópias da casca
intersectadas com os mesmos prismas, deslocadas pela normal: os vidros 5 mm para dentro, a
moldura preta 0,8 mm para fora. Assim cada peça segue a superfície da carroceria.

Roda no Blender depois de casca.build(); não reinicia a cena.
"""

import importlib.util
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('casca_v6', HERE / 'casca.py')
casca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(casca)
L = casca.LENGTH

# v5 outlines (modelar.py make_cabin). t: 0 at the belt, 1 at the roof rail.
SIDE_TRIM = [(1.345, .036), (1.498, .39), (1.749, .881), (2.175, .948), (2.556, .963),
             (2.943, .948), (3.209, .876), (3.310, .704), (3.311, .259), (3.186, .125),
             (2.917, .045)]
SIDE_WINDOWS = {
    'dianteira': [(1.581, .054), (1.666, .28), (1.847, .76), (1.917, .904), (2.154, .920),
                  (2.330, .916), (2.305, .72), (2.253, .063)],
    'traseira': [(2.459, .061), (2.476, .768), (2.489, .928), (2.757, .923), (2.990, .886),
                 (3.147, .816), (3.264, .660), (3.256, .302), (3.161, .147), (2.890, .077)],
}
# Fixed quarter-glass divider inside the rear window (v5: 3.031-3.065 m, 45 mm wide).
DIVIDER = [(3.009, .090), (3.053, .090), (3.087, .865), (3.043, .865)]
# eta: -1..1 across the roof.
GLASS_TOP = {
    'Para-brisa': [(1.11, -.62), (1.19, -.94), (1.45, -.94), (1.780, -.925), (1.824, -.674),
                   (1.813, 0), (1.824, .674), (1.780, .925), (1.45, .94), (1.19, .94),
                   (1.11, .62), (1.085, 0)],
    'Vigia': [(3.125, -.68), (3.158, -.922), (3.380, -.950), (3.744, -.912), (3.821, -.56),
              (3.845, 0), (3.821, .56), (3.744, .912), (3.380, .950), (3.158, .922),
              (3.125, .68), (3.107, 0)],
}
FRAME = .042  # black border of windscreen and backlight, fraction kept by v5 (1 - .958)


def material(name, rgb, rough, alpha=1.0, metal=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Alpha'].default_value = alpha
    mat.diffuse_color = (*rgb, 1)
    if alpha < 1:
        mat.surface_render_method = 'BLENDED'
    return mat


def dark_inside(mat, rgb=(.025, .025, .027)):
    """Back faces render dark, standing in for the cabin until the interior stage."""
    nt = mat.node_tree
    if any(n.label == 'Interior provisório' for n in nt.nodes):
        return mat
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    inner = nt.nodes.new('ShaderNodeBsdfDiffuse')
    inner.inputs['Color'].default_value = (*rgb, 1)
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.label = 'Interior provisório'
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    nt.links.new(bsdf.outputs['BSDF'], mix.inputs[1])
    nt.links.new(inner.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    return mat


def densify(outline, step=.01):
    """Closed polyline resampled so the booleans follow the curved surface."""
    pts = [Vector(p) for p in outline]
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int((b - a).length / step))
        out += [a.lerp(b, k / n) for k in range(n)]
    return out


def side_point(u, t):
    _, rail, _, _, belt = casca.cabin(min(max(u, casca.CABIN_START), casca.CABIN_END))
    return L / 2 - u, belt + t * (rail - belt)


def top_point(u, eta):
    _, _, wtop, _, _ = casca.cabin(min(max(u, casca.CABIN_START), casca.CABIN_END))
    return eta * wtop, L / 2 - u


def shrink(outline, keep):
    c = sum((Vector(p) for p in outline), Vector((0, 0))) / len(outline)
    return [tuple(c.lerp(Vector(p), keep)) for p in outline]


def prism(name, outline, axis, lo, hi):
    """Closed prism through a planar outline. axis 'X': outline in (y, z); 'Z': in (x, y)."""
    pts = densify(outline, .008)
    n = len(pts)
    if axis == 'X':
        verts = [(lo, a, b) for a, b in pts] + [(hi, a, b) for a, b in pts]
    else:
        verts = [(a, b, lo) for a, b in pts] + [(a, b, hi) for a, b in pts]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    # Make normals point outwards whatever the winding.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob.display_type = 'WIRE'
    ob.hide_render = True
    return ob


def join(name, objects):
    """Join cutter prisms into one object (one boolean per group)."""
    ctx = {'active_object': objects[0], 'selected_editable_objects': objects,
           'selected_objects': objects}
    with bpy.context.temp_override(**ctx):
        bpy.ops.object.join()
    objects[0].name = name
    return objects[0]


def remove(name):
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)


def cutters():
    """Return (trim cutter, glass cutter) objects for both sides and the roof glass."""
    for n in list(bpy.data.objects):
        if n.name.startswith('Corte v6 '):
            bpy.data.objects.remove(n, do_unlink=True)
    trim_parts, glass_parts = [], []
    for sign in (-1, 1):
        lo, hi = (-1.2, -.35) if sign < 0 else (.35, 1.2)
        trim_parts.append(prism(f'Corte v6 moldura {sign}',
                                [side_point(u, t) for u, t in SIDE_TRIM], 'X', lo, hi))
        for key, outline in SIDE_WINDOWS.items():
            glass_parts.append(prism(f'Corte v6 janela {key} {sign}',
                                     [side_point(u, t) for u, t in outline], 'X', lo, hi))
    for key, outline in GLASS_TOP.items():
        trim_parts.append(prism(f'Corte v6 moldura {key}',
                                [top_point(u, e) for u, e in outline], 'Z', 1.0, 1.8))
        glass_parts.append(prism(f'Corte v6 vidro {key}',
                                 [top_point(u, e) for u, e in shrink(outline, 1 - FRAME)],
                                 'Z', 1.0, 1.8))
    return join('Corte v6 moldura', trim_parts), join('Corte v6 vidros', glass_parts)


def divider_cutter():
    parts = [prism(f'Corte v6 divisor {s}', [side_point(u, t) for u, t in DIVIDER], 'X',
                   *((-1.2, -.35) if s < 0 else (.35, 1.2))) for s in (-1, 1)]
    return join('Corte v6 divisor', parts)


def piece(name, shell, cutter, offset, mat, extra_diff=None):
    """Copy of the evaluated shell intersected with a cutter, offset along the normals."""
    remove(name)
    me = bpy.data.meshes.new_from_object(shell.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = shell.matrix_world
    me.materials.clear()
    me.materials.append(mat)
    disp = ob.modifiers.new('Afastamento', 'DISPLACE')
    disp.direction = 'NORMAL'
    disp.mid_level = 0
    disp.strength = offset
    cut = ob.modifiers.new('Recorte', 'BOOLEAN')
    cut.operation = 'INTERSECT'
    cut.solver = 'EXACT'
    cut.object = cutter
    if extra_diff is not None:
        d = ob.modifiers.new('Divisor', 'BOOLEAN')
        d.operation = 'DIFFERENCE'
        d.solver = 'EXACT'
        d.object = extra_diff
    for p in me.polygons:
        p.use_smooth = True
    return ob


def build(shell_name='Casca v6'):
    shell = bpy.data.objects[shell_name]
    # Pieces are cut from the shell before its own openings are applied.
    for mod in shell.modifiers:
        if mod.name.startswith('Abertura'):
            shell.modifiers.remove(mod)
    trim_cut, glass_cut = cutters()
    divider = divider_cutter()
    mats = {
        'glass': material('Vidro v6', (.012, .020, .019), .03, alpha=.62),
        'trim': material('Preto piano v6', (.004, .004, .005), .08),
        'paint': material('Branco perolizado v6', (.80, .80, .78), .25),
    }
    dark_inside(mats['paint'])
    dark_inside(mats['trim'])
    shell.data.materials.clear()
    shell.data.materials.append(mats['paint'])
    # The black trim keeps holes where the glass is; the quarter-glass divider is its own
    # piece because it sits inside a glass opening.
    trim = piece('Moldura preta v6', shell, trim_cut, .0008, mats['trim'], extra_diff=glass_cut)
    piece('Divisor do vidro traseiro v6', shell, divider, .0008, mats['trim'])
    glass = piece('Vidros v6', shell, glass_cut, -.005, mats['glass'], extra_diff=divider)
    hole = shell.modifiers.new('Abertura dos vidros', 'BOOLEAN')
    hole.operation = 'DIFFERENCE'
    hole.solver = 'EXACT'
    hole.object = glass_cut
    for ob in (trim_cut, glass_cut, divider):
        ob.hide_viewport = True
    return shell, trim, glass
