"""Measure the saved assets and check the standalone GLB with Blender's importer."""

import json
from math import cos, isclose, isfinite, pi, sin
from pathlib import Path
import struct
import sys

import bpy


FOLDER = Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else Path(__file__).resolve().parent
PAINT = 'Pintura · branco perolado'
TRIM = 'Polímero preto acetinado'
BODY_PARTS = {
    'Capô e linha dos ombros', 'Lateral D · portas e para-lamas',
    'Lateral E · portas e para-lamas', 'Para-choque dianteiro',
    'Para-choque traseiro', 'Teto e travessas',
}


def extents(objects):
    lo = [float('inf')]*3
    hi = [float('-inf')]*3
    for obj in objects:
        if obj.type != 'MESH':
            continue
        for vertex in obj.data.vertices:
            point = obj.matrix_world @ vertex.co
            for axis, value in enumerate(point):
                lo[axis] = min(lo[axis],value)
                hi[axis] = max(hi[axis],value)
    return lo, hi


def measurements(label):
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    root = objects['Cronos_2024']
    wheels = [child for child in root.children if child.get('axle')]
    assert len(wheels) == 4, label
    front = [obj.matrix_world.translation for obj in wheels if obj['axle'] == 'front']
    rear = [obj.matrix_world.translation for obj in wheels if obj['axle'] == 'rear']
    assert len(front) == len(rear) == 2, label
    assert BODY_PARTS <= {obj.name for obj in root.children}, label
    minimum, maximum = extents(objects[name] for name in BODY_PARTS)
    ground, _ = extents(child for wheel in wheels for child in wheel.children if child.name.startswith('Pneu '))
    observed = {
        'length_mm': (maximum[1]-minimum[1])*1000,
        'body_width_mm': (maximum[0]-minimum[0])*1000,
        'roof_height_mm': (maximum[2]-ground[2])*1000,
        'wheelbase_mm': (front[0].y-rear[0].y)*1000,
        'front_track_mm': abs(front[0].x-front[1].x)*1000,
        'rear_track_mm': abs(rear[0].x-rear[1].x)*1000,
        'tire_ground_z_mm': ground[2]*1000,
    }
    target = {
        'length_mm': (4364, 4), 'body_width_mm': (1726, 4), 'roof_height_mm': (1511, 4),
        'wheelbase_mm': (2521, .05), 'front_track_mm': (1463, .05), 'rear_track_mm': (1500, .05),
        'tire_ground_z_mm': (0, 4),
    }
    for key, (expected, tolerance) in target.items():
        assert isclose(observed[key], expected, rel_tol=0, abs_tol=tolerance), (label, key, observed[key])

    names = {obj.name for obj in root.children}
    assert sum(name.startswith('Sensor de estacionamento ') for name in names) == 4
    assert sum(name.startswith('Luz de rodagem diurna ') for name in names) == 2
    assert sum(name.startswith('Repetidor de seta ') for name in names) == 2
    assert root['paint_description'].startswith('Branco perolado')
    assert objects['Capô e linha dos ombros'].data.materials[0].name == PAINT
    assert 'Malha da faixa traseira' in names
    assert sum(name.endswith('· refletor externo') for name in names) == 2
    assert sum(name.startswith('Lente externa do farol ') for name in names) == 2
    canopy = objects['Teto e travessas'].data.materials
    assert {'Para-brisa laminado','Vidros laterais e traseiro'} <= {mat.name for mat in canopy}
    cabin = objects['Habitáculo visível']
    assert {'Assento dianteiro E','Aro do volante','Terceira luz de freio · lente'} <= {
        obj.name for obj in cabin.children
    }
    assert all(any(child.name.startswith('Frisos moldados no pneu ') for child in wheel.children)
               for wheel in wheels)
    return {key: round(value,2) for key,value in observed.items()}


def read_glb(filepath):
    with filepath.open('rb') as file:
        signature, version, total = struct.unpack('<4sII',file.read(12))
        assert (signature,version,total) == (b'glTF',2,filepath.stat().st_size)
        length, chunk = struct.unpack('<I4s',file.read(8))
        assert chunk == b'JSON'
        data = json.loads(file.read(length))
    assert all('uri' not in entry for entry in data['buffers'])
    assert all('uri' not in entry for entry in data.get('images', []))
    assert not data.get('cameras')
    paint = next(material for material in data['materials'] if material['name'] == PAINT)
    pbr = paint['pbrMetallicRoughness']
    assert min(pbr['baseColorFactor'][:3]) > .65
    assert pbr['metallicFactor'] < .25
    coat = paint['extensions']['KHR_materials_clearcoat']['clearcoatFactor']
    assert coat > .5
    glazing = {}
    for name in ('Para-brisa laminado','Vidros laterais e traseiro','Cobertura transparente dos faróis'):
        layer = next(material for material in data['materials'] if material['name'] == name)
        assert layer['alphaMode'] == 'BLEND', name
        alpha = layer['pbrMetallicRoughness']['baseColorFactor'][3]
        assert 0 < alpha < .65, (name,alpha)
        glazing[name] = round(alpha,2)
    return {
        'meshes': len(data['meshes']),
        'materials': len(data['materials']),
        'paint_clearcoat': round(coat,2),
        'glazing_alpha': glazing,
        'triangles': sum(data['accessors'][primitive['indices']]['count']//3
                         for mesh in data['meshes'] for primitive in mesh['primitives']),
    }


def geometry_checks():
    parts = bpy.context.scene.objects
    bumper = parts['Para-choque dianteiro']
    front_recesses = {}
    openings = {'Grade principal': (0,3,.714), 'Tomada inferior': (0,3,.314)}
    for label in ('D','E'):
        lo,hi = extents([parts[f'Tampão do farol de neblina {label}']])
        openings[f'Moldura sem neblina {label}'] = ((lo[0]+hi[0])/2,3,(lo[2]+hi[2])/2)
    forward = (0,-1,0)
    for name,origin in openings.items():
        assert not bumper.ray_cast(origin,forward)[0], name
        hit,point,normal,_ = parts[name].ray_cast(origin,forward)
        assert hit and point.y < 2.16 and normal.y > .5, (name,point,normal)
        assert f'{name} · paredes do rebaixo' in parts
        front_recesses[name] = {'opening': True, 'backing_y_mm': round(point.y*1000,2),
                               'backing_normal_y': round(normal.y,3)}

    hit,_,normal,index = bumper.ray_cast((0,3,.218),(0,-1,0))
    assert hit and normal.y > 0 and bumper.data.materials[bumper.data.polygons[index].material_index].name == PAINT
    assert not bumper.ray_cast((0,3,.200),(0,-1,0))[0]

    rays = 0
    gap_to_backing = {}
    for sign,label in ((1,'D'),(-1,'E')):
        plug = parts[f'Tampão do farol de neblina {label}']
        recess = f'Moldura sem neblina {label}'
        hit,point,normal,_ = plug.ray_cast(openings[recess],forward)
        gap = point.y*1000-front_recesses[recess]['backing_y_mm']
        assert hit and 8 < gap < 17 and normal.y > .5, (label,point,normal)
        gap_to_backing[label] = round(gap,2)

        flank = parts[f'Lateral {label} · portas e para-lamas']
        # This point is within the black trim on the revised and archived body profiles.
        material_at_ray(flank,(sign*1.15,-1.87,.355),(-sign,0,0),TRIM)
        for axle in ('Dianteira','Traseira'):
            wheel = parts[f'Roda {axle} {label}'].matrix_world.translation
            for radial,expected in ((.319,False),(.408,True)):
                for step in range(5):
                    theta = pi*step/4
                    origin = (sign*1.15,wheel.y+radial*cos(theta),wheel.z+radial*sin(theta))
                    hit = flank.ray_cast(origin,(-sign,0,0))[0]
                    assert hit == expected, (label,axle,radial,step,hit)
                    rays += 1
            assert f'Borda dobrada da caixa de roda {axle.lower()} {label}' in parts
            tub = parts[f'Parede interna da caixa de roda {axle.lower()} {label}']
            hit,point,_,_ = tub.ray_cast((sign*1.15,wheel.y,wheel.z+.15),(-sign,0,0))
            assert hit and isclose(point.x,sign*.542,abs_tol=.001), (label,axle,point)
        for door in ('Porta dianteira','Porta traseira'):
            materials = parts[f'{door} · junta {label}'].data.materials
            assert {PAINT,'Junta de painel'} <= {mat.name for mat in materials}

    rear = parts['Para-choque traseiro']
    bumper_hit,low,_,_ = rear.ray_cast((0,-3,.525),(0,1,0))
    plate_hit,high,_,_ = rear.ray_cast((0,-3,.818),(0,1,0))
    assert bumper_hit and plate_hit and high.y-low.y > .055, (low,high)
    material_at_ray(rear,(0,-3,.525),(0,1,0),PAINT)
    trim_rays = ((0,.264),(.47,.304),(-.47,.304),(.65,.369),(-.65,.369))
    for x,z in trim_rays:
        material_at_ray(rear,(x,-3,z),(0,1,0),TRIM)
    return {'front_recesses': front_recesses, 'wheel_aperture_rays': rays,
            'fog_plug_above_backing_mm': gap_to_backing, 'rear_trim_rays': len(trim_rays)+2,
            'rear_recess_depth_mm': round((high.y-low.y)*1000,2)}


def material_at_ray(obj, origin, direction, name):
    hit,point,normal,index = obj.ray_cast(origin,direction)
    assert hit and sum(a*b for a,b in zip(normal,direction)) < 0, (obj.name,origin,point,normal)
    material = obj.data.materials[obj.data.polygons[index].material_index]
    assert material.name == name, (obj.name,origin,material.name,name)


def mesh_integrity():
    root = bpy.context.scene.objects['Cronos_2024']
    meshes = [obj.data for obj in root.children_recursive if obj.type == 'MESH']
    triangles = 0
    for mesh in meshes:
        assert all(isfinite(value) for vertex in mesh.vertices for value in vertex.co), mesh.name
        mesh.calc_loop_triangles()
        assert all(triangle.area > 1e-12 for triangle in mesh.loop_triangles), mesh.name
        triangles += len(mesh.loop_triangles)
    return {'meshes': len(meshes), 'triangles': triangles, 'degenerate_triangles': 0}


bpy.ops.wm.open_mainfile(filepath=str(FOLDER/'cronos-2024.blend'))
result = {'blend': measurements('BLEND')}
result['blend_geometry'] = geometry_checks()
result['blend_integrity'] = mesh_integrity()
asset = FOLDER/'cronos-2024-agl.glb'
result['glb_header'] = read_glb(asset)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(asset))
result['glb_reimport'] = measurements('GLB reimportado')
result['glb_geometry'] = geometry_checks()
result['glb_integrity'] = mesh_integrity()
print(json.dumps(result,ensure_ascii=False,indent=2))
