"""Generate the Cronos exterior in meters, with the nose along Blender +Y."""

import argparse
import json
from bisect import bisect_right
from math import ceil, cos, exp, pi, sin, sqrt
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


LENGTH = 4.364
WIDTH = 1.726
HEIGHT = 1.511
FRONT_AXLE = 0.843
REAR_AXLE = FRONT_AXLE + 2.521
TIRE_RADIUS = (15 * 0.0254) / 2 + 0.185 * 0.60
AXLES = ((FRONT_AXLE, .7315), (REAR_AXLE, .7500))
TAU = 2 * pi
FRONT_OPENINGS = (
    ('Grade principal', [(-.515,.777),(-.365,.803),(0,.804),(.365,.803),(.515,.777),
                        (.445,.649),(.285,.621),(0,.614),(-.285,.621),(-.445,.649)], .086),
    ('Tomada inferior', [(-.975,.394),(-.806,.363),(-.610,.361),(-.508,.396),(.508,.396),
                        (.610,.361),(.806,.363),(.975,.394),(.913,.333),(.683,.267),
                        (0,.243),(-.683,.267),(-.913,.333)], .071),
)
FOG_TRIM = ((.627,.485),(.762,.523),(.915,.549),(.976,.537),(.991,.487),
            (.979,.445),(.923,.427),(.792,.446))
FOG_DEPTH = -.024
FOG_OPENINGS = tuple((f'Moldura sem neblina {label}', [(sign*q,z) for q,z in FOG_TRIM])
                     for sign,label in ((1,'D'),(-1,'E')))
REAR_TRIM_EDGE = ((-1,.443),(-.884,.465),(-.721,.461),(0,.461),(.721,.461),(.884,.465),(1,.443))
REAR_TRIM_WING = ((1,.443),(1.13,.427),(1.265,.389),(1.37,.349),(1.48,.293))

# Longitudinal distance, deck centre, shoulder height, shoulder half-width,
# widest section, sill half-width, lower edge. Interior stations are photo fits.
BODY = (
    (0.000, .812, .799, .740, .759, .670, .246),
    (0.145, .839, .818, .767, .796, .718, .189),
    (0.365, .897, .858, .796, .839, .754, .202),
    (0.650, .953, .909, .827, .857, .760, .219),
    (0.843, .991, .937, .827, .863, .761, .227),
    (1.120, 1.043, .964, .812, .849, .754, .228),
    (1.360, 1.051, .978, .799, .829, .748, .222),
    (1.900, 1.035, .989, .791, .815, .741, .220),
    (2.380, 1.054, 1.006, .796, .822, .748, .221),
    (2.850, 1.081, 1.027, .815, .844, .753, .225),
    (3.364, 1.126, 1.051, .827, .863, .772, .233),
    (3.730, 1.129, 1.054, .810, .848, .762, .253),
    (4.025, 1.118, 1.040, .785, .831, .735, .282),
    (4.215, 1.114, 1.025, .765, .817, .711, .305),
    (LENGTH, 1.107, 1.014, .737, .787, .683, .325),
)

# Roof centre, roof rail, roof half-width, lower glass half-width, belt height.
CABIN = (
    (1.060, 1.037, .989, .669, .676, .988),
    (1.220, 1.147, 1.083, .655, .724, .980),
    (1.455, 1.291, 1.230, .628, .751, .983),
    (1.735, 1.435, 1.360, .598, .756, .994),
    (1.955, 1.482, 1.422, .597, .755, 1.002),
    (2.230, 1.506, 1.452, .603, .756, 1.013),
    (2.470, HEIGHT, 1.461, .607, .758, 1.021),
    (2.718, 1.504, 1.450, .610, .766, 1.031),
    (2.955, 1.483, 1.429, .608, .767, 1.042),
    (3.155, 1.442, 1.377, .610, .769, 1.051),
    (3.341, 1.365, 1.286, .611, .771, 1.061),
    (3.545, 1.250, 1.177, .625, .759, 1.070),
    (3.780, 1.142, 1.082, .633, .700, 1.075),
    (3.865, 1.122, 1.067, .648, .665, 1.066),
)


def mix(a, b, t):
    return a + (b - a) * t


def clamp(value, lo=0.0, hi=1.0):
    return max(lo, min(hi, value))


class Profile:
    """Monotone cubic interpolation for the measured and traced stations."""

    def __init__(self, rows):
        self.rows = rows
        self.positions = tuple(row[0] for row in rows)

    def __call__(self, u):
        index = max(0, min(len(self.rows) - 2, bisect_right(self.positions, u) - 1))
        previous = self.rows[max(0, index - 1)]
        left, right = self.rows[index:index + 2]
        following = self.rows[min(len(self.rows) - 1, index + 2)]
        length = right[0] - left[0]
        t = clamp((u - left[0]) / length)
        a, b, c, d = 2*t**3-3*t*t+1, t**3-2*t*t+t, -2*t**3+3*t*t, t**3-t*t
        values = []
        for p, l, r, n in zip(previous[1:], left[1:], right[1:], following[1:]):
            slope = (r-l)/length
            before = (l-p)/(left[0]-previous[0]) if index else slope
            after = (n-r)/(following[0]-right[0]) if index < len(self.rows)-2 else slope
            left_tangent = 2*before*slope/(before+slope) if before*slope > 0 else 0
            right_tangent = 2*after*slope/(after+slope) if after*slope > 0 else 0
            values.append(a*l + b*length*left_tangent + c*r + d*length*right_tangent)
        return values


body = Profile(BODY)
cabin = Profile(CABIN)
# Setbacks from the extreme planes at the bumper bulges. These are photo fits.
nose = Profile(((.19,.048),(.25,.025),(.32,.030),(.365,.015),(.431,0),(.51,.012),
                (.595,.025),(.69,.039),(.79,.058),(.85,.067)))
tail = Profile(((.23,.078),(.32,.046),(.355,.038),(.41,.015),(.525,0),(.56,.005),(.62,.027),
                (.70,.053),(.82,.058),(.93,.034),(1.015,.025),(1.105,.042),(1.145,.062)))
root = None
collection = None
realtime = False


def xyz(u, x, z):
    return (x, LENGTH/2-u, z)


def body_position(u, x, z, lateral):
    front = exp(-(u/.24)**2)
    rear = exp(-((LENGTH-u)/.23)**2)
    cut = clamp(abs(lateral))
    # The ellipse turns the caps into the flanks at the corners.
    roll = .72*(1-sqrt(max(0,1-cut**2))) + .28*cut**2.7
    front_round = nose(z)[0] + (.169+.018*exp(-((z-.74)/.18)**2))*roll
    rear_round = tail(z)[0] + (.168+.023*exp(-((z-.52)/.22)**2))*roll
    rear_round += .018*exp(-((z-.818)/.075)**4)*exp(-(cut/.29)**6)
    return xyz(u + front*front_round - rear*rear_round, x, z)


def wheel_aperture(axle, front):
    """Outline from sill to sill with an elliptical crown and short lower legs."""
    half_width = .352 if front else .344
    rise = .374 if front else .365
    midpoint = TIRE_RADIUS-.003
    start,end = axle-half_width-.013,axle+half_width+.013
    points = [(start,body(start)[5]),(start+.008,midpoint-.027)]
    points.extend((axle-half_width*cos(pi*i/48),midpoint+rise*sin(pi*i/48)) for i in range(49))
    points.extend([(end-.008,midpoint-.027),(end,body(end)[5])])
    return [Vector((u,(z-body(u)[5])/(body(u)[1]-body(u)[5]))) for u,z in points]


def side_width(u, z):
    _, upper, shoulder, widest, sill, base = body(u)
    t = clamp((z-base)/(upper-base))
    broad = mix(sill, widest, sin(pi * min(t/.92, 1.0) / 2)**.76)
    broad -= (widest-shoulder)*clamp((t-.72)/.28)**1.4
    doors = exp(-((u-2.13)/.97)**6)
    # The upper character line and the concave lower door are in the surface.
    broad -= doors * (.039*exp(-((t-.61)/.19)**2) + .027*exp(-((t-.24)/.11)**2))
    broad += doors * .016*exp(-((t-.85)/.060)**2)
    broad += sum(.012*exp(-((sqrt((u-axle)**2+(z-TIRE_RADIUS)**2)-.376)/.048)**2)
                 * exp(-((u-axle)/.47)**4) for axle, _ in AXLES)
    return min(WIDTH/2, broad)


def side(u, z, sign, offset=0):
    x = side_width(u, z)
    point = body_position(u, sign*(x+offset), z, 1)
    return point


def side_surface(u, t, sign, offset=0):
    _,top,_,_,_,bottom = body(u)
    return side(u,mix(bottom,top,t),sign,offset)


def deck(u, eta, offset=0):
    top, rim, *_ = body(u)
    fraction = abs(eta)
    z = rim+(top-rim)*(1-fraction**3.35)**.72
    # Pressed creases aligned to the headlamp ends.
    crest = mix(.33,.65,clamp((u-.15)/.99))
    z += .011*exp(-((fraction-crest)/.10)**2)*exp(-((u-.61)/.48)**4)
    z += .007*exp(-((fraction-.81)/.105)**2)*exp(-((u-.63)/.44)**4)
    z += .015*exp(-((LENGTH-u-.065)/.102)**2)*(1-fraction**4)
    z += offset
    x = eta*side_width(u, rim)
    return body_position(u, x, z, fraction)


def fascia(q, z, front, offset=0):
    edge = 0 if front else LENGTH
    sign = 1 if front else -1
    if abs(q) <= 1:
        x, y, zz = body_position(edge, q*side_width(edge, z), z, q)
        return (x + offset*q*.55, y+offset*sign, zz)
    u = edge + sign*(abs(q)-1)*.83
    x, y, zz = side(u, z, 1 if q > 0 else -1, offset)
    return (x, y+offset*sign*max(0, 2-abs(q)), zz)


def bumper_limits(q, front):
    edge = 0 if front else LENGTH
    center_floor, curvature = (.207,1.9) if front else (.247,3.1)
    lower = mix(center_floor,body(edge)[5],abs(q)**curvature)
    return lower,deck(edge,q)[2]


def bumper_fraction(q, z, front):
    lower, upper = bumper_limits(q,front)
    return clamp((z-lower)/(upper-lower))


def bumper_surface(q, t, front, offset=0):
    lower,upper = bumper_limits(q,front)
    return fascia(q,mix(lower,upper,t),front,offset)


def roof(u, eta, offset=0):
    top, rail, width, _, _ = cabin(u)
    return xyz(u, width*eta, mix(top, rail, abs(eta)**2.55)+offset)


def sail(u, t, sign, offset=0):
    _, rail, w_top, w_belt, belt = cabin(u)
    width = mix(w_belt, w_top, t) + .015*sin(pi*t)
    return xyz(u, sign*(width+offset), mix(belt, rail, t))


def material(name, rgb, metal=0, rough=.4, coat=0, emission=0, alpha=1):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, alpha)
    mat.use_nodes = True
    inputs = mat.node_tree.nodes['Principled BSDF'].inputs
    inputs['Base Color'].default_value = (*rgb, 1)
    inputs['Metallic'].default_value = metal
    inputs['Roughness'].default_value = rough
    inputs['Alpha'].default_value = alpha
    inputs['Coat Weight'].default_value = coat
    inputs['Coat Roughness'].default_value = .15
    inputs['Emission Color'].default_value = (*rgb, 1)
    inputs['Emission Strength'].default_value = emission
    if alpha < 1:
        mat.surface_render_method = 'BLENDED'
    return mat


def group(name, parent, origin=None):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.parent = parent
    if origin:
        obj.location = origin
    obj.empty_display_size = .10
    return obj


def mesh(name, vertices, faces, mat, parent=None, reverse=False, smooth=True):
    model = bpy.data.meshes.new(name)
    model.from_pydata(vertices, [], [tuple(reversed(f)) for f in faces] if reverse else faces)
    model.update()
    obj = bpy.data.objects.new(name, model)
    collection.objects.link(obj)
    obj.parent = parent or root
    if mat:
        model.materials.append(mat)
    if smooth:
        model.polygons.foreach_set('use_smooth', [True]*len(model.polygons))
    return obj


def grid(name, nu, nv, mapping, mat, reverse=False):
    vertices = [mapping(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]
    faces = [(i*(nv+1)+j, (i+1)*(nv+1)+j, (i+1)*(nv+1)+j+1, i*(nv+1)+j+1)
             for i in range(nu) for j in range(nv)]
    return mesh(name, vertices, faces, mat, reverse=reverse)


def rounded_outline(points, cut=.16, steps=4):
    samples = []
    points = [Vector(p) for p in points]
    for i, corner in enumerate(points):
        start = corner.lerp(points[i-1], cut)
        end = corner.lerp(points[(i+1) % len(points)], cut)
        for j in range(steps+1):
            t = j/steps
            samples.append((1-t)**2*start+2*t*(1-t)*corner+t*t*end)
    return samples


def sampled_outline(points, spacing, cut=.12, steps=5):
    arcs = rounded_outline(points,cut,steps)
    edge = []
    for left,right in zip(arcs,arcs[1:]+arcs[:1]):
        count = max(1,ceil((right-left).length/spacing))
        edge.extend(left.lerp(right,i/count) for i in range(count))
    return edge


def fitted_surface(name, bounds, subdivisions, mapping, base, regions, reverse=False, prepared=False):
    """Triangulate body panels and their inset regions on one continuous surface."""
    u0,u1,v0,v1 = bounds
    nu,nv = subdivisions
    points = [Vector((mix(u0,u1,i/nu),mix(v0,v1,j/nv)))
              for i in range(nu+1) for j in range(nv+1)]
    outlines = []
    for outline, _ in regions:
        boundary = list(outline) if prepared else rounded_outline(outline,cut=.12,steps=5)
        area = sum(a.x*b.y-b.x*a.y for a,b in zip(boundary,boundary[1:]+boundary[:1]))
        if area < 0:
            boundary.reverse()
        outlines.append(list(range(len(points),len(points)+len(boundary))))
        points.extend(boundary)
    coords, _, faces, _, _, origins = delaunay_2d_cdt(points,[],outlines,0,.000001)
    assignment = [max(labels,default=-1)+1 for labels in origins]
    surface = [base]+[mat for _,mat in regions]
    used = sorted({index for face,key in zip(faces,assignment) if surface[key] for index in face})
    remap = {index:new for new,index in enumerate(used)}
    faces = [(tuple(remap[index] for index in face),surface[key])
             for face,key in zip(faces,assignment) if surface[key]]
    obj = mesh(name,[mapping(*coords[i]) for i in used],[face for face,_ in faces],base,reverse=reverse)
    slots = {base.name:0}
    for mat in surface[1:]:
        if mat and mat.name not in slots:
            slots[mat.name] = len(obj.data.materials)
            obj.data.materials.append(mat)
    obj.data.polygons.foreach_set('material_index',[slots[mat.name] for _,mat in faces])
    return obj


def panel(name, outline, mapping, mat, reverse=False, rings=7):
    if realtime:
        rings = max(5,round(rings*.74))
    spacing = .067 if realtime else .044
    edge = sampled_outline(outline,spacing,cut=.16,steps=4)
    center = sum(edge, Vector((0, 0)))/len(edge)
    vertices = [mapping(*center)]
    vertices.extend(mapping(*center.lerp(v, k/rings)) for k in range(1, rings+1) for v in edge)
    count = len(edge)
    faces = [(0, 1+i, 1+(i+1) % count) for i in range(count)]
    for k in range(rings-1):
        a, b = 1+k*count, 1+(k+1)*count
        faces.extend((a+i, b+i, b+(i+1) % count, a+(i+1) % count) for i in range(count))
    return mesh(name, vertices, faces, mat, reverse=reverse)


def line_points(control):
    for i, (a, b) in enumerate(zip(control, control[1:])):
        count = max(2, int((Vector(b)-Vector(a)).length/.018))
        for j in range(count):
            yield Vector(a).lerp(Vector(b), j/count)
    yield Vector(control[-1])


def tubes(name, paths, radius, mat, parent=None, sides=6):
    vertices, faces = [], []
    for path in paths:
        path = [Vector(p) for p in path]
        start = len(vertices)
        for i, point in enumerate(path):
            tangent = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized()
            axis = Vector((0, 0, 1)) if abs(tangent.z) < .92 else Vector((1, 0, 0))
            normal = tangent.cross(axis).normalized()
            binormal = tangent.cross(normal)
            for j in range(sides):
                angle = j*TAU/sides
                vertices.append(point+radius*(cos(angle)*normal+sin(angle)*binormal))
        for i in range(len(path)-1):
            a = start+i*sides
            faces.extend((a+j, a+(j+1) % sides, a+sides+(j+1) % sides, a+sides+j)
                         for j in range(sides))
    return mesh(name, vertices, faces, mat, parent)


def contour(name, control, mapping, mat, radius=.0025, closed=False):
    pts = rounded_outline(control) if closed else list(line_points(control))
    points = [mapping(*p) for p in pts]
    if closed:
        points.append(points[0])
    return tubes(name, [points], radius, mat)


def ellipsoid(name, center, scale, mat, parent=None, segments=40, rings=16):
    if realtime:
        segments = max(12,segments//2)
        rings = max(6,rings//2)
    vertices = [(center[0], center[1], center[2]-scale[2])]
    for row in range(1, rings):
        latitude = -pi/2 + pi*row/rings
        for j in range(segments):
            a = j*TAU/segments
            vertices.append((center[0]+scale[0]*cos(latitude)*cos(a),
                             center[1]+scale[1]*cos(latitude)*sin(a), center[2]+scale[2]*sin(latitude)))
    vertices.append((center[0], center[1], center[2]+scale[2]))
    faces = [(0, 1+(j+1) % segments, 1+j) for j in range(segments)]
    for row in range(rings-2):
        a = 1+row*segments
        faces.extend((a+j, a+(j+1) % segments, a+segments+(j+1) % segments, a+segments+j)
                     for j in range(segments))
    faces.extend((len(vertices)-1, len(vertices)-1-segments+j,
                  len(vertices)-1-segments+(j+1) % segments) for j in range(segments))
    return mesh(name, vertices, faces, mat, parent)


def make_body(m, detail):
    paint, well, rubber = m['paint'], m['well'], m['black']
    opening = [(1.16,-.60),(1.52,-.83),(2.35,-.87),(3.20,-.88),(3.55,-.75),(3.72,-.66),
               (3.72,.66),(3.55,.75),(3.20,.88),(2.35,.87),(1.52,.83),(1.16,.60)]
    fitted_surface('Capô e linha dos ombros',(0,LENGTH,-1,1),(detail,46),
                   deck,paint,[(opening,None)])
    arches = (wheel_aperture(FRONT_AXLE,True),wheel_aperture(REAR_AXLE,False))
    sills = ((0,arches[0][0].x),(arches[0][-1].x,arches[1][0].x),(arches[1][-1].x,LENGTH))
    door_paths = [
        ('Porta dianteira', [(1.308,.969),(1.298,.798),(1.314,.548),(1.341,.266),(1.369,.242),
                             (2.243,.242),(2.280,.269),(2.324,.48),(2.371,.77),(2.404,1.002)]),
        ('Porta traseira', [(2.259,.243),(2.709,.248),(2.858,.269),(2.933,.331),(3.024,.483),
                            (3.198,.727),(3.307,.928),(3.344,1.046)]),
    ]
    door_shapes = [(name,joint_channel(points)) for name,points in door_paths]
    cutouts = [(arc,None) for arc in arches]
    cutouts.extend((left+right[::-1],None) for _,(left,_,right) in door_shapes)
    rear_trim_wing = []
    for q,z in REAR_TRIM_WING:
        u = LENGTH-(q-1)*.83
        _,top,_,_,_,bottom = body(u)
        rear_trim_wing.append(Vector((u,(z-bottom)/(top-bottom))))
    rear_trim_wing.extend((Vector((rear_trim_wing[-1].x-.045,0)),Vector((LENGTH,0))))
    cutouts.append((rear_trim_wing,rubber))
    for sign, label in ((1, 'D'), (-1, 'E')):
        fitted_surface(f'Lateral {label} · portas e para-lamas',(0,LENGTH,0,1),(detail,38),
                       lambda u,t: side_surface(u,t,sign),paint,cutouts,
                       reverse=sign>0,prepared=True)
        for span,(start,end) in enumerate(sills,1):
            def sill(a,b):
                x,y,z = side_surface(mix(start,end,a),0,sign)
                return (mix(x,sign*.565,b),y,z-.010*sin(pi*b))

            grid(f'Retorno inferior {label} {span}', max(12,detail//8), 6,sill,well,reverse=sign<0)
        for arc, axle_label in zip(arches,('dianteira','traseira')):
            wheel_well(arc,sign,f'{axle_label} {label}',paint,well)
        for name, rails in door_shapes:
            recessed_joint(f'{name} · junta {label}',rails,sign,paint,m['seam'])

        def lateral_mark(u, z):
            return side(u, z, sign, .0022)

        for name, outline in [
            ('Emenda do para-choque dianteiro', [(.563,.909),(.514,.828),(.593,.706),(.632,.616)]),
            ('Emenda do para-choque traseiro', [(3.876,1.009),(3.817,.878),(3.699,.730),(3.676,.610)]),
        ]:
            contour(f'{name} · junta {label}', outline, lateral_mark, m['seam'], .00145)

        for u, z, name in ((2.075,.957,'dianteira'), (2.970,.991,'traseira')):
            x, y, _ = lateral_mark(u, z)
            ellipsoid(f'Concha da maçaneta {name} {label}', (x,y,z-.004), (.005,.113,.033),
                      m['seam'], segments=28, rings=8)
            ellipsoid(f'Maçaneta {name} {label}', (x+sign*.009,y,z+.008), (.015,.113,.021),
                      paint, segments=32, rings=12)

        # Mount and smooth painted cap are separate; the indicator can be animated.
        panel(f'Base triangular do retrovisor {label}', [(1.265,.992),(1.406,1.162),(1.480,.999)],
              lambda u,z: sail(u, clamp((z-cabin(u)[4])/(cabin(u)[1]-cabin(u)[4]+.0001)), sign, .012),
              rubber, reverse=sign < 0)
        ellipsoid(f'Haste do retrovisor {label}', xyz(1.427,sign*.802,1.053), (.119,.058,.035), rubber)
        ellipsoid(f'Carcaça do retrovisor {label}', xyz(1.433,sign*.881,1.102), (.109,.097,.052), paint)
        ellipsoid(f'Borda do retrovisor {label}', xyz(1.495,sign*.880,1.089), (.102,.047,.045), rubber)
        ellipsoid(f'Espelho {label}', xyz(1.524,sign*.880,1.093), (.089,.020,.037), m['mirror'])
        contour(f'Repetidor de seta {label}', [(.817,1.077),(.851,1.073),(.900,1.074),(.956,1.084)],
                lambda x,z: xyz(1.341+.056*((x-.881)/.109)**2, x*sign, z), m['indicator'], .004)

        if sign > 0:
            fuel = [(3.525+.091*cos(t*TAU/44), .887+.085*sin(t*TAU/44)) for t in range(45)]
            contour('Tampa circular do tanque', fuel, lateral_mark, m['seam'], .0017)

    grid('Proteção inferior', 96, 12, undertray, well, reverse=True)
    front_cutouts = [(fascia_opening(outline),None) for _,outline,_ in FRONT_OPENINGS]
    front_cutouts.extend((fascia_opening(outline),None) for _,outline in FOG_OPENINGS)
    fitted_surface('Para-choque dianteiro',(-1,1,0,1),(100,53),
                   lambda q,t: bumper_surface(q,t,True),paint,front_cutouts,
                   reverse=True,prepared=True)
    rear_edge = [Vector((q,bumper_fraction(q,z,False))) for q,z in REAR_TRIM_EDGE]
    rear_trim = rear_edge + [Vector((1,0)),Vector((-1,0))]
    fitted_surface('Para-choque traseiro',(-1,1,0,1),(100,52),
                   lambda q,t: bumper_surface(q,t,False),paint,[(rear_trim,rubber)],prepared=True)

    for sign in (1,-1):
        contour(f'Junta lateral do capô {sign}', [(.10,.49),(.36,.76),(.73,.90),(1.02,.85),(1.12,.81)],
                lambda u,t: deck(u, sign*t,.0022), m['seam'], .0018)
    contour('Junta traseira do capô', [(1.12,-.81),(1.085,-.55),(1.065,0),(1.085,.55),(1.12,.81)],
            lambda u,t: deck(u,t,.0021), m['seam'], .0018)


def joint_channel(control):
    control = [Vector(point) for point in control]
    path = [control[0]]
    for before,center,after in zip(control,control[1:],control[2:]):
        start = center.lerp(before,.19)
        end = center.lerp(after,.19)
        for i in range(7):
            t = i/6
            path.append((1-t)**2*start+2*(1-t)*t*center+t*t*end)
    path.append(control[-1])
    path = list(line_points(path))
    rails = ([],[],[])
    for i,point in enumerate(path):
        tangent = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        across = Vector((-tangent.y,tangent.x))*.0026
        for rail,(u,z) in zip(rails,(point+across,point,point-across)):
            _,top,_,_,_,bottom = body(u)
            rail.append(Vector((u,clamp((z-bottom)/(top-bottom)))))
    return rails


def recessed_joint(name, rails, sign, paint, seam):
    left, center, right = rails
    rows = (left,[a.lerp(b,.4) for a,b in zip(left,center)],center,
            [a.lerp(b,.6) for a,b in zip(center,right)],right)
    depths = (0,-.0018,-.003,-.0018,0)
    count = len(center)
    vertices = [side_surface(u,t,sign,depth) for row,depth in zip(rows,depths) for u,t in row]
    faces = [(j*count+i,j*count+i+1,(j+1)*count+i+1,(j+1)*count+i)
             for j in range(len(rows)-1) for i in range(count-1)]
    obj = mesh(name,vertices,faces,paint,reverse=sign<0)
    obj.data.materials.append(seam)
    obj.data.polygons.foreach_set('material_index', [int((count-1)<=i<3*(count-1)) for i in range(len(faces))])


def wheel_well(arc, sign, label, paint, well):
    edge = [side_surface(u,t,sign) for u,t in arc]
    count = len(edge)
    lip = [(x,y,z) for x,y,z in edge]+[(x-sign*.008,y,z+.002) for x,y,z in edge]
    faces = [(i,i+1,count+i+1,count+i) for i in range(count-1)]
    mesh(f'Borda dobrada da caixa de roda {label}',lip,faces,paint,reverse=sign>0)
    layers = 6
    lining = [(mix(x-sign*.008,sign*.542,j/layers),y,z+.002+.024*sin(pi*j/(2*layers)))
              for j in range(layers+1) for x,y,z in edge]
    faces = [(j*count+i,j*count+i+1,(j+1)*count+i+1,(j+1)*count+i)
             for j in range(layers) for i in range(count-1)]
    mesh(f'Revestimento da caixa de roda {label}',lining,faces,well,reverse=sign>0)
    inner = lining[-count:]
    mesh(f'Parede interna da caixa de roda {label}',inner,[tuple(range(count))],well,
         reverse=sign<0,smooth=False)


def undertray(a, b):
    transverse = 2*b-1
    # The center undertray sits between the axles and sweeps up under both bumpers.
    u = mix(.33+.22*transverse**2, 4.11-.25*transverse**2, a)
    x = transverse*mix(.405,.560,sin(pi*a)**.5)
    z = .155+.036*transverse**2+.072*abs(2*a-1)**4
    return xyz(u,x,z)


def make_cabin(m, detail):
    begin, end = CABIN[0][0], CABIN[-1][0]
    paint, trim, glass = m['paint'], m['black'], m['glass']
    side_trim = [(1.345,.036),(1.498,.39),(1.749,.881),(2.175,.948),(2.556,.963),(2.943,.948),
                 (3.209,.876),(3.310,.704),(3.311,.259),(3.186,.125),(2.917,.045)]
    side_windows = [
        [(1.392,.054),(1.471,.28),(1.664,.76),(1.917,.904),
         (2.231,.920),(2.407,.916),(2.382,.72),(2.330,.063)],
        [(2.404,.061),(2.474,.768),(2.489,.928),(2.757,.923),(2.990,.886),
         (3.147,.816),(3.264,.660),(3.256,.302),(3.161,.147),(2.890,.077)],
    ]
    for sign, label in ((1,'D'),(-1,'E')):
        fitted_surface(f'Colunas e moldura {label}',(begin,end,0,1),(detail//3,25),
                       lambda u,t: sail(u,t,sign),paint,
                       [(side_trim,trim)]+[(outline,glass) for outline in side_windows],reverse=sign>0)
        contour(f'Divisor da janela traseira {label}', [(3.031,.090),(3.065,.865)],
                lambda u,t: sail(u,t,sign,.0025), trim, .0045)

    windscreens = [
        ('Para-brisa', [(1.11,-.62),(1.19,-.94),(1.45,-.94),(1.780,-.925),(1.824,-.674),
                       (1.813,0),(1.824,.674),(1.780,.925),(1.45,.94),(1.19,.94),(1.11,.62),(1.085,0)]),
        ('Vigia traseiro', [(3.125,-.68),(3.158,-.922),(3.380,-.950),(3.744,-.912),(3.821,-.56),
                           (3.845,0),(3.821,.56),(3.744,.912),(3.380,.950),(3.158,.922),(3.125,.68),(3.107,0)]),
    ]
    regions = []
    for name, outline in windscreens:
        center = sum((Vector(p) for p in outline),Vector((0,0)))/len(outline)
        inset = [center.lerp(Vector(p),.958) for p in outline]
        regions.extend([(outline,trim),(inset,m['windscreen'] if name=='Para-brisa' else glass)])
    fitted_surface('Teto e travessas',(begin,end,-1,1),(detail//2,48),roof,paint,regions)

    for i in range(8):
        u = 3.23+i*.062
        contour(f'Desembaçador traseiro {i+1}', [(u,-.76),(u,.76)],
                lambda k,t: roof(k,t,.0012), m['heated'], .00045)

    for i, points in enumerate(([(1.182,-.68),(1.164,-.28),(1.218,.14)],
                                [(1.179,.015),(1.157,.396),(1.21,.803)])):
        contour(f'Limpador dianteiro {i+1}', points, lambda u,t: roof(u,t,.009), trim, .0057)

    ellipsoid('Base da antena', xyz(2.958,0,1.482), (.045,.063,.023), trim, segments=24, rings=10)
    tubes('Antena flexível', [[xyz(2.976,0,1.501),xyz(3.016,0,1.571),xyz(3.087,0,1.672)]],
          .0037, trim, sides=9)


def rounded_block(name, position, size, radius, mat, parent, tilt=0):
    x,y,z = (component/2 for component in size)
    vertices = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj = mesh(name,vertices,faces,mat,parent,smooth=False)
    obj.location = position
    obj.rotation_euler.x = tilt
    bevel = obj.modifiers.new('Raio da peça','BEVEL')
    bevel.width = radius
    bevel.segments = 2 if realtime else 4
    bevel.harden_normals = True
    return obj


def make_interior(m):
    parent = group('Habitáculo visível',root)
    trim, fabric, cushion = m['interior'], m['fabric'], m['bolster']

    def block(name,u,x,z,size,radius,mat,tilt=0):
        return rounded_block(name,xyz(u,x,z),size,radius,mat,parent,tilt)

    block('Piso da cabine',2.45,0,.385,(1.40,2.48,.074),.030,trim)
    block('Painel superior',1.37,0,.950,(1.40,.37,.210),.073,trim,.08)
    block('Moldura do porta-luvas e saídas de ar',1.52,0,.871,(1.29,.15,.101),.020,cushion)
    block('Alojamento do quadro',1.51,-.356,1.022,(.386,.205,.116),.041,trim,.15)
    block('Tela central desligada',1.51,0,1.058,(.201,.057,.119),.015,m['display'],-.12)
    block('Console central',1.92,0,.604,(.23,.77,.24),.048,trim)
    block('Coifa da alavanca manual',1.78,0,.742,(.108,.106,.087),.030,trim,.21)
    ellipsoid('Manopla do câmbio',xyz(1.77,0,.809),(.031,.032,.031),cushion,parent,segments=24,rings=12)
    for i,label in [(-1,'E'),(1,'D')]:
        seat_x = i*.338
        block(f'Assento dianteiro {label}',2.14,seat_x,.584,(.49,.54,.189),.072,fabric)
        block(f'Encosto dianteiro {label}',2.34,seat_x,.884,(.45,.195,.59),.084,fabric,.23)
        for rail in (-1,1):
            block(f'Apoio lateral do banco {label} {rail}',2.277,seat_x+rail*.184,.857,
                  (.085,.103,.46),.037,cushion,.22)
        block(f'Encosto de cabeça dianteiro {label}',2.405,seat_x,1.197,(.235,.103,.155),.044,cushion,.19)
        block(f'Forro interno da lateral {label}',2.414,i*.691,.805,(.067,1.85,.34),.025,trim)
    block('Assento traseiro',3.082,0,.623,(1.33,.478,.197),.072,fabric)
    block('Encosto traseiro',3.285,0,.851,(1.31,.165,.465),.071,fabric,.27)
    for i,x in enumerate((-.391,0,.391)):
        block(f'Encosto de cabeça traseiro {i+1}',3.372,x,1.102,(.227,.096,.138),.035,cushion,.23)
    block('Tampão atrás dos bancos',3.58,0,1.052,(1.29,.42,.072),.034,trim)
    block('Terceira luz de freio · caixa',3.648,0,1.108,(.285,.101,.052),.018,trim)
    block('Terceira luz de freio · lente',3.692,0,1.117,(.229,.023,.021),.008,m['tail'])

    wheel_x,wheel_u,wheel_z = -.350,1.727,.953
    steering = [xyz(wheel_u-.047*sin(i*TAU/64),wheel_x+.162*cos(i*TAU/64),wheel_z+.155*sin(i*TAU/64))
                for i in range(65)]
    tubes('Aro do volante',[steering],.016,trim,parent,sides=9)
    for dx,dz in [(-.128,-.013),(.128,-.013),(0,-.133)]:
        tubes('Raio do volante',[[xyz(wheel_u,wheel_x,wheel_z),xyz(wheel_u-.30*dz,wheel_x+dx,wheel_z+dz)]],
              .016,trim,parent,sides=8)
    block('Centro do volante',wheel_u+.025,wheel_x,wheel_z,(.168,.077,.118),.033,trim,-.15)


def text_badge(name, label, center, width, height, mat, front):
    font = bpy.data.curves.new(name, 'FONT')
    font.body = label
    font.align_x = 'CENTER'
    font.align_y = 'CENTER'
    font.extrude = .014
    font.bevel_depth = .006
    font.bevel_resolution = 2
    obj = bpy.data.objects.new(name, font)
    collection.objects.link(obj)
    obj.parent = root
    obj.location = center
    obj.rotation_euler = (pi/2,0,pi if front else 0)
    font.materials.append(mat)
    bpy.context.view_layer.update()
    obj.scale = (width/max(.001,obj.dimensions.x),height/max(.001,obj.dimensions.y),.044)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    badge = bpy.context.object
    badge.data.calc_loop_triangles()
    collapsed = {triangle.polygon_index for triangle in badge.data.loop_triangles
                 if triangle.area <= 1e-12}
    if collapsed:
        topology = bmesh.new()
        try:
            topology.from_mesh(badge.data)
            topology.faces.ensure_lookup_table()
            bmesh.ops.delete(topology,geom=[topology.faces[i] for i in collapsed],context='FACES')
            topology.to_mesh(badge.data)
            badge.data.update()
        finally:
            topology.free()
    badge.select_set(False)


def diamond_mesh(name, polygon, front, mat, step, row_height=.020, depth=.0045, radius=.00145):
    def inside(x, z):
        return sum((a[1]>z)!=(b[1]>z) and x < (b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]
                   for a,b in zip(polygon,polygon[1:]+polygon[:1])) % 2

    lines = []
    bottom = min(p[1] for p in polygon)
    rows = ceil((max(p[1] for p in polygon)-bottom)/row_height)
    columns = ceil(max(abs(p[0]) for p in polygon)/step)
    for row in range(rows):
        z = bottom+row_height*(row+.55)
        for i in range(-columns,columns+1):
            x = (i+.50*(row % 2))*step
            rise = row_height*.45
            pts = [(x-step*.46,z),(x,z+rise),(x+step*.46,z),(x,z-rise)]
            if all(inside(*pt) for pt in pts):
                lines.append([fascia(*pt,front,depth) for pt in pts+[pts[0]]])
    tubes(name,lines,radius,mat,sides=4)


def fascia_opening(outline):
    return sampled_outline([(q,bumper_fraction(q,z,True)) for q,z in outline],.019)


def fascia_recess(name,outline,mat,depth):
    edge = fascia_opening(outline)
    area = sum(a.x*b.y-b.x*a.y for a,b in zip(edge,edge[1:]+edge[:1]))
    if area < 0:
        edge.reverse()
    center = sum(edge,Vector((0,0)))/len(edge)
    count = len(edge)
    bevel = ((1.0,0),(.994,-.004),(.979,-.012),(.962,depth))
    vertices = [bumper_surface(*center.lerp(point,fraction),True,offset)
                for fraction,offset in bevel for point in edge]
    faces = [(j*count+i,(j+1)*count+i,(j+1)*count+(i+1)%count,j*count+(i+1)%count)
             for j in range(len(bevel)-1) for i in range(count)]
    mesh(f'{name} · paredes do rebaixo',vertices,faces,mat)

    rings = 8
    vertices = [bumper_surface(*center,True,depth)]
    vertices.extend(bumper_surface(*center.lerp(point,.962*j/rings),True,depth)
                    for j in range(1,rings+1) for point in edge)
    faces = [(0,1+i,1+(i+1)%count) for i in range(count)]
    for j in range(rings-1):
        a = 1+j*count
        b = a+count
        faces.extend((a+i,b+i,b+(i+1)%count,a+(i+1)%count) for i in range(count))
    mesh(name,vertices,faces,mat,reverse=True)


def headlamp_reflector(name, mapping, center, scale, sign, m):
    radii = (.16,.37,.64,.83,1.0)
    sectors = 24 if realtime else 36
    vertices = []
    for radius in radii:
        for i in range(sectors):
            theta = i*TAU/sectors
            crease = .0012 if i % 2 else 0
            vertices.append(mapping(center[0]+scale[0]*radius*cos(theta),
                                    center[1]+scale[1]*radius*sin(theta),
                                    .013+.009*radius**2+crease))
    faces = [(r*sectors+i, (r+1)*sectors+i, (r+1)*sectors+(i+1)%sectors, r*sectors+(i+1)%sectors)
             for r in range(len(radii)-1) for i in range(sectors)]
    obj = mesh(name,vertices,faces,m['reflector'],reverse=sign>0,smooth=False)
    obj.data.materials.append(m['chrome'])
    for face in obj.data.polygons:
        face.material_index = int(face.index % 4 == 1)
    ellipsoid(f'{name} · lâmpada', mapping(*center,.014), (.010,.004,.007),
              m['lamp'], segments=16, rings=8)


def make_front(m):
    def mapped(q,z,offset=.0034):
        return fascia(q,z,True,offset)

    for name,outline,step in FRONT_OPENINGS:
        fascia_recess(name,outline,m['black'],-.023)
        z_center = sum(z for _,z in outline)/len(outline)
        inset = [(q*.951,mix(z_center,z,.947)) for q,z in outline]
        diamond_mesh(f'{name} · malha em losangos',inset,True,m['grille'],step,depth=-.0195)

    for name,outline in FOG_OPENINGS:
        fascia_recess(name,outline,m['black'],FOG_DEPTH)

    contour('Borda superior da tomada de ar',[(-.954,.396),(-.808,.367),(-.61,.365),(-.50,.399),
             (0,.399),(.50,.399),(.61,.365),(.808,.367),(.954,.396)],
            lambda q,z: mapped(q,z,.0018),m['piano'],.0021)

    for i, z in enumerate((.746,.685)):
        contour(f'Friso cromado superior {i+1}', [(-.433,z+.012),(-.30,z),(0,z-.006),(.30,z),(.433,z+.012)],
                lambda q,v: mapped(q,v,-.009),m['chrome'],.0036)

    for sign, label in [(1,'D'),(-1,'E')]:
        def lamp(q,z,offset=.005):
            return mapped(q*sign,z,offset)

        outline = [(.484,.778),(.689,.799),(.883,.819),(1.10,.851),(1.422,.870),(1.693,.890),
                   (1.574,.842),(1.364,.784),(1.127,.733),(.903,.690),(.754,.692),(.695,.677),(.556,.694)]
        panel(f'Farol {label} · conjunto',outline,lamp,m['lamp'],reverse=sign < 0,rings=15)
        contour(f'Vedação do farol {label}', outline, lambda q,z: lamp(q,z,.007),m['piano'],.003,True)
        panel(f'Farol {label} · câmara interna',[(.535,.763),(.652,.780),(.762,.774),(.783,.733),
              (.704,.709),(.595,.711)],lambda q,z: lamp(q,z,.0105),m['black'],reverse=sign<0)
        panel(f'Farol {label} · indicador âmbar',[(.553,.759),(.61,.767),(.639,.752),(.628,.724),(.576,.731)],
              lambda q,z: lamp(q,z,.012),m['amber'],reverse=sign<0)
        for i in range(5):
            q = .570+i*.011
            contour(f'Farol {label} · prisma âmbar {i+1}',[(q,.735),(q+.010,.755)],
                    lambda a,b: lamp(a,b,.014),m['amber_edge'],.0009)
        headlamp_reflector(f'Farol {label} · refletor interno',lamp,(.704,.745),(.066,.030),sign,m)
        headlamp_reflector(f'Farol {label} · refletor externo',lamp,(.993,.765),(.145,.041),sign,m)
        contour(f'Farol {label} · moldura inferior cromada',[(.780,.709),(.907,.718),(1.055,.732),
                (1.186,.762),(1.328,.802)],lambda q,z: lamp(q,z,.011),m['chrome'],.0016)
        contour(f'Luz de rodagem diurna {label}',[(.754,.792),(.943,.809),(1.125,.831),(1.350,.854),(1.567,.873)],
                lambda q,z: lamp(q,z,.011),m['drl'],.0065)
        lens = [(.515,.775),(.695,.795),(.889,.815),(1.105,.846),(1.422,.866),(1.650,.881),
                (1.545,.838),(1.347,.781),(1.119,.737),(.902,.698),(.756,.699),(.691,.684),(.564,.702)]
        panel(f'Lente externa do farol {label}',lens,lambda q,z: lamp(q,z,.025),
              m['clear_lens'],reverse=sign<0,rings=12)

        plug_q,plug_z = .903,.484
        plug_width,plug_height = .045,.031
        plug = [(plug_q+plug_width*cos(i*TAU/32),plug_z-plug_height*sin(i*TAU/32))
                for i in range(32)]

        def fog_plug(q,z):
            radial = ((q-plug_q)/plug_width)**2+((z-plug_z)/plug_height)**2
            return lamp(q,z,FOG_DEPTH-.002+.013*clamp(1-radial)**.5)

        panel(f'Tampão do farol de neblina {label}',plug,fog_plug,m['well'],reverse=sign<0)

    for i, key in enumerate(('flag_green','plate','tail')):
        q = -.310-i*.014
        contour(f'Detalhe tricolor dianteiro {i+1}',[(q,.643),(q-.004,.663)],
                lambda a,b: mapped(a,b,-.008),m[key],.004)
    text_badge('Emblema FIAT dianteiro','FIAT',mapped(0,.714,-.004),.124,.090,m['chrome'],True)
    make_plate(m,True,.516)


def make_plate(m, front, z):
    def mapping(q,t):
        return fascia(q,t,front,.012)

    sign = 1 if front else -1
    outline = [(-.252,z-.065),(.252,z-.065),(.252,z+.064),(-.252,z+.064)]
    panel(f'Alojamento da placa {sign}',outline,mapping,m['well'],reverse=front)
    outline = [(-.235,z-.054),(.235,z-.054),(.235,z+.052),(-.235,z+.052)]
    panel(f'Placa de apresentação {sign}',outline,lambda q,t: fascia(q,t,front,.015),
          m['plate'],reverse=front)
    outline = [(-.234,z+.029),(.234,z+.029),(.234,z+.049),(-.234,z+.049)]
    panel(f'Faixa da placa {sign}',outline,lambda q,t: fascia(q,t,front,.016),m['plate_band'],reverse=front)
    text_badge(f'Identificação da placa {sign}','CRONOS',fascia(0,z-.012,front,.022),.263,.042,m['well'],front)


def make_rear(m):
    def mapped(q,z,offset=.004):
        return fascia(q,z,False,offset)

    texture = [(-.729,.457),(-.66,.460),(.66,.460),(.729,.457),(.734,.433),(-.734,.433)]
    panel('Faixa texturizada entre os refletores',texture,lambda q,z: mapped(q,z,.004),
          m['well'],reverse=True)
    diamond_mesh('Malha da faixa traseira',texture,False,m['grille'],.039,
                 row_height=.009,depth=.006,radius=.00072)
    seam = [(-.870,1.075),(-.893,.986),(-.881,.827),(-.812,.673),(-.679,.601),
            (-.392,.586),(0,.582),(.392,.586),(.679,.601),(.812,.673),(.881,.827),(.893,.986),(.870,1.075)]
    contour('Junção da tampa do porta-malas',seam,lambda q,z: mapped(q,z,.0038),m['seam'],.00155)

    for sign,label in [(1,'D'),(-1,'E')]:
        def lamp(q,z,offset=.006):
            return mapped(q*sign,z,offset)

        sections = [
            ('Tampa',[(.457,.923),(.524,.960),(.716,.973),(.876,.968),(.872,.887),(.695,.887),(.532,.899)]),
            ('Para-lama',[(.894,.974),(1.010,.983),(1.273,.984),(1.567,.968),(1.693,.946),
                          (1.541,.900),(1.235,.837),(1.095,.826),(.901,.857)]),
        ]
        for name, outline in sections:
            panel(f'Lanterna {label} · {name}',outline,lamp,m['tail'],reverse=sign > 0,rings=11)
            contour(f'Vedação lanterna {name} {label}',outline,lambda q,z: lamp(q,z,.008),
                    m['seam'],.0028,True)
        contour(f'Guia de luz externa {label}',[(.915,.951),(1.205,.954),(1.580,.945),
                (1.387,.900),(1.164,.846),(.926,.876)],lambda q,z: lamp(q,z,.011),m['rear_led'],.0058)
        contour(f'Guia de luz da tampa {label}',[(.481,.926),(.553,.951),(.695,.960),(.853,.951)],
                lambda q,z: lamp(q,z,.011),m['rear_led'],.0046)
        contour(f'Óptica inferior da lanterna na tampa {label}',[(.550,.913),(.677,.909),(.851,.908)],
                lambda q,z: lamp(q,z,.011),m['rear_clear'],.0021)
        panel(f'Inserto óptico da lanterna externa {label}',[(.913,.915),(1.076,.934),(1.347,.935),(1.157,.886),(.914,.892)],
              lambda q,z: lamp(q,z,.012),m['rear_clear'],reverse=sign > 0)
        for i in range(4):
            z = .901 + i*.007
            contour(f'Lanterna {label} · prisma {i+1}',[(.940,z),(1.08,z+.009),(1.21+i*.027,z+.012)],
                    lambda q,t: lamp(q,t,.015),m['optical_line'],.00095)
        panel(f'Refletor traseiro {label}',[(.666,.455),(.904,.469),(1.099,.445),(1.124,.417),(.85,.430),(.729,.435)],
              lambda q,z: lamp(q,z,.005),m['tail'],reverse=sign > 0)

    for i, q in enumerate((-.64,-.25,.25,.64)):
        z = .404 if abs(q)<.4 else .398
        center = mapped(q,z,.002)
        ellipsoid(f'Sensor de estacionamento {i+1}',center,(.010,.004,.010),m['piano'],segments=22,rings=8)

    text_badge('Emblema FIAT traseiro','FIAT',mapped(0,1.001,.013),.101,.077,m['chrome'],False)
    text_badge('Emblema Cronos','CRONOS',mapped(-.602,.709,.014),.226,.030,m['chrome'],False)
    text_badge('Emblema Drive','DRIVE',mapped(.632,.709,.012),.101,.028,m['chrome'],False)
    make_plate(m,False,.822)


def wheel_surface(name, profile, sign, parent, mat, samples, tread=False):
    vertices = []
    for x, radius in profile:
        for i in range(samples):
            angle = i*TAU/samples
            at = radius
            if tread and radius > TIRE_RADIUS-.007:
                angle_shift = 45*x+165*x*abs(x)
                wave = cos(45*angle+angle_shift)*.70+cos(90*angle-angle_shift*1.15)*.30
                at -= .0034*max(0,wave)**2
            vertices.append((x*sign, at*cos(angle), at*sin(angle)))
    faces = []
    for ring in range(len(profile)-1):
        first, second = ring*samples, (ring+1)*samples
        faces.extend((first+j,first+(j+1)%samples,second+(j+1)%samples,second+j)
                     for j in range(samples))
    return mesh(name,vertices,faces,mat,parent,reverse=sign<0)


def wheel_spokes(label, sign, parent, material):
    vertices, faces = [], []
    for pair in range(8):
        for hand in (-1,1):
            points = [(.051,hand*.111),(.081,hand*.143),(.126,hand*.203),(.173,hand*.244),
                      (.183,hand*.223),(.184,hand*.118),(.153,hand*.094),(.106,hand*.034),(.058,hand*.016)]
            angle = pair*TAU/8
            first = len(vertices)
            for depth in (.068,.078):
                for radius, shift in points:
                    a = angle+shift
                    vertices.append((sign*(depth+.010*clamp((radius-.074)/.108)),radius*cos(a),radius*sin(a)))
            n = len(points)
            faces.extend([tuple(first+i for i in reversed(range(n))),tuple(first+n+i for i in range(n))])
            faces.extend((first+i,first+(i+1)%n,first+n+(i+1)%n,first+n+i) for i in range(n))
    obj = mesh(f'Calota {label} · raios duplos',vertices,faces,material,parent,smooth=False)
    bevel = obj.modifiers.new('Raios com arestas polidas','BEVEL')
    bevel.width = .0033
    bevel.segments = 1 if realtime else 2
    bevel.harden_normals = True


def make_wheels(m, detail):
    samples = 140 if detail > 180 else 76
    for i,(axle,track) in enumerate(AXLES):
        for sign,label in ((1,'D'),(-1,'E')):
            name = f'{"Dianteira" if i == 0 else "Traseira"} {label}'
            pivot = group(f'Roda {name}',root,xyz(axle,sign*track,TIRE_RADIUS))
            pivot['tire'] = '185/60 R15'
            pivot['axle'] = 'front' if i == 0 else 'rear'
            tire = [(-.071,.189),(-.083,.207),(-.0925,.236),(-.0925,.261),(-.087,.282),
                    (-.075,.295),(-.063,TIRE_RADIUS),(-.051,TIRE_RADIUS),(-.048,.297),
                    (-.040,.297),(-.037,TIRE_RADIUS),(-.019,TIRE_RADIUS),(-.016,.297),
                    (-.009,.297),(-.006,TIRE_RADIUS),(.006,TIRE_RADIUS),(.009,.297),
                    (.016,.297),(.019,TIRE_RADIUS),(.037,TIRE_RADIUS),(.040,.297),(.048,.297),
                    (.051,TIRE_RADIUS),(.063,TIRE_RADIUS),(.075,.295),(.087,.282),(.0925,.261),
                    (.0925,.237),(.083,.207),(.071,.189),(-.071,.189)]
            wheel_surface(f'Pneu {name}',tire,sign,pivot,m['tire'],samples,True)
            wheel_surface(f'Frisos moldados no pneu {name}',[(.091,.225),(.094,.226),(.094,.229),(.092,.230),
                          (.093,.253),(.094,.255),(.094,.258),(.092,.261)],sign,pivot,m['tire_edge'],samples)

            wheel_surface(f'Aro e talão {name}',[(-.075,.179),(-.074,.193),(.070,.193),(.076,.197),
                          (.081,.197),(.091,.189),(.089,.170),(.079,.169),(.071,.182),(-.075,.179)],
                          sign,pivot,m['rim'],samples)
            wheel_surface(f'Roda de aço {name}',[(.012,.001),(.021,.088),(.034,.135),
                          (.064,.170),(.065,.185),(.059,.184),(.021,.157),(.005,.095),(-.018,.001)],
                          sign,pivot,m['wheel_dark'],samples)
            brake_radius = .1285 if i == 0 else .1015
            wheel_surface(f'{"Disco" if i == 0 else "Tambor"} de freio {name}',
                          [(-.046,.003),(-.046,brake_radius-.008),(-.038,brake_radius),
                           (-.023,brake_radius),(-.018,brake_radius-.006),(-.018,.003)],
                          sign,pivot,m['rim'] if i == 0 else m['wheel_dark'],samples)
            wheel_spokes(name,sign,pivot,m['silver'])
            wheel_surface(f'Cubo da calota {name}',[(.052,.001),(.066,.057),(.079,.066),
                          (.091,.057),(.096,.047),(.102,.033),(.101,.001)],
                          sign,pivot,m['silver'],samples)
            wheel_surface(f'Miolo {name}',[(.102,.001),(.103,.021),(.103,.024),(.098,.028)],
                          sign,pivot,m['piano'],samples)
            for lug in range(4):
                a = (lug+.5)*TAU/4
                y,z = .049*cos(a),.049*sin(a)
                ellipsoid(f'Rebaixo do parafuso {name} {lug+1}',(sign*.097,y,z),(.002,.010,.010),
                          m['wheel_dark'],pivot,segments=16,rings=8)
                ellipsoid(f'Parafuso {name} {lug+1}',(sign*.100,y,z),(.003,.0047,.0047),
                          m['chrome'],pivot,segments=12,rings=6)
            a = 1.9
            tubes(f'Válvula {name}',[[(sign*.081,.177*cos(a),.177*sin(a)),
                    (sign*.097,.169*cos(a),.169*sin(a))]],.004,m['black'],pivot)


def build(detail):
    global collection, root, realtime
    realtime = detail < 180
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'METERS'
    collection = bpy.data.collections.new('Fiat Cronos · MY2024')
    scene.collection.children.link(collection)
    root = group('Cronos_2024',None)
    root['reference_variant'] = 'Fiat Cronos Drive 1.3 MT MY2024 Brasil'
    root['nominal_length_m'] = LENGTH
    root['nominal_body_width_m'] = WIDTH
    root['nominal_height_m'] = HEIGHT
    root['nominal_wheelbase_m'] = REAR_AXLE-FRONT_AXLE
    root['paint_description'] = 'Branco perolado, informado pelo proprietário'

    palette = {
        'paint': material('Pintura · branco perolado',(.770,.751,.714),.17,.246,.62),
        'black': material('Polímero preto acetinado',(.010,.013,.018),0,.46),
        'piano': material('Preto brilho',(.012,.016,.021),.18,.24,.32),
        'well': material('Proteção inferior / fundo escuro',(.011,.014,.017),0,.73),
        'seam': material('Junta de painel',(.067,.077,.089),.18,.56),
        'glass': material('Vidros laterais e traseiro',(.026,.038,.036),.02,.152,.30,alpha=.47),
        'windscreen': material('Para-brisa laminado',(.048,.065,.059),.02,.137,.31,alpha=.30),
        'interior': material('Habitáculo · plástico grafite',(.030,.033,.037),0,.64),
        'fabric': material('Habitáculo · tecido cinza',(.070,.072,.074),0,.86),
        'bolster': material('Habitáculo · reforços em grafite',(.047,.048,.053),0,.76),
        'display': material('Vidro da tela desligada',(.009,.012,.015),.11,.24,.29),
        'heated': material('Filete desembaçador',(.088,.067,.043),.12,.40),
        'tire': material('Borracha dos pneus',(.015,.016,.018),0,.79),
        'tire_edge': material('Borracha frisada da lateral',(.012,.013,.015),0,.66),
        'wheel_dark': material('Estrutura da roda',(.048,.051,.056),.38,.36),
        'rim': material('Aro acetinado',(.38,.400,.44),.7,.29),
        'silver': material('Calotas prata',(.38,.43,.48),.64,.29,.18),
        'chrome': material('Cromo polido',(.53,.56,.59),.91,.195),
        'mirror': material('Espelho fumê',(.26,.35,.40),.82,.11),
        'lamp': material('Óptica fumê dos faróis',(.034,.042,.057),.41,.18,.64),
        'clear_lens': material('Cobertura transparente dos faróis',(.13,.157,.163),.02,.112,.38,alpha=.16),
        'reflector': material('Alumínio dos refletores',(.48,.50,.51),.85,.162,.20),
        'amber': material('Lente âmbar dos indicadores dianteiros',(.49,.163,.026),.36,.23,.44),
        'amber_edge': material('Prisma âmbar',(.71,.27,.040),.19,.27,.18),
        'indicator': material('Lente do repetidor',(.43,.48,.49),.15,.25,.38),
        'drl': material('DRL branco neutro',(.78,.91,1.0),.01,.33,.22,.65),
        'tail': material('Lente rubi das lanternas',(.165,.003,.008),.23,.22,.62),
        'rear_led': material('Guias ópticas vermelhas',(.54,.008,.015),.04,.28,.25,.19),
        'rear_clear': material('Inserto fumê da lanterna',(.235,.140,.124),.59,.225,.55),
        'optical_line': material('Prisma claro da lanterna traseira',(.48,.38,.33),.59,.25,.22),
        'grille': material('Textura da grade',(.028,.031,.035),.18,.48),
        'plate': material('Placa ilustrativa',(.69,.71,.71),.03,.42),
        'plate_band': material('Faixa azul da placa',(.021,.072,.275),.12,.38),
        'flag_green': material('Friso tricolor · verde',(.020,.32,.09),.12,.30),
    }
    coating = palette['paint'].node_tree.nodes['Principled BSDF'].inputs
    coating['Coat Tint'].default_value = (.965,.985,1.0,1.0)
    coating['Coat Roughness'].default_value = .168
    make_body(palette,detail)
    make_cabin(palette, detail)
    make_interior(palette)
    make_front(palette)
    make_rear(palette)
    make_wheels(palette,detail)
    bpy.context.view_layer.update()
    return scene


def camera(scene, lights, name, location, target, lens=54, scale=None):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name,data)
    lights.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    obj.data.lens = lens
    obj.data.clip_end = 300
    if scale:
        obj.data.type = 'ORTHO'
        obj.data.ortho_scale = scale
    scene.camera = obj
    return obj


def make_studio(scene, width, samples):
    studio = bpy.data.collections.new('Estúdio de prévia')
    scene.collection.children.link(studio)
    floor = material('Piso neutro',(.23,.248,.270),0,.63)
    ground = bpy.data.meshes.new('Piso')
    ground.from_pydata([(-200,-200,-.006),(200,-200,-.006),(200,200,-.006),(-200,200,-.006)],[],[(0,1,2,3)])
    stage = bpy.data.objects.new('Piso de apresentação',ground)
    studio.objects.link(stage)
    ground.materials.append(floor)
    for name, origin, size, length, power, color in [
        ('Luz principal',(-3.5,4.2,5.2),5.5,3.3,1700,(.91,.95,1.0)),
        ('Preenchimento lateral',(4.1,1.5,3.4),6.0,2.5,1300,(1.0,.93,.84)),
        ('Contraluz',(-1.7,-4.4,4.6),4.5,2.5,1900,(.86,.93,1)),
        ('Reflexo superior',(1.0,.0,6.6),4.2,6.0,560,(1,1,1)),
    ]:
        light = bpy.data.lights.new(name,'AREA')
        light.energy, light.color = power, color
        light.shape, light.size, light.size_y = 'RECTANGLE', size, length
        obj = bpy.data.objects.new(name,light)
        studio.objects.link(obj)
        obj.location = origin
        obj.rotation_euler = (Vector((0,0,.55))-obj.location).to_track_quat('-Z','Y').to_euler()
    world = bpy.data.worlds.new('Ambiente neutro')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.43,.49,.58,1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .43
    scene.world = world
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = width
    scene.render.resolution_y = round(width*.625)
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    return studio


def prepare_previews(scene, quick):
    studio = make_studio(scene, 720 if quick else 1440, 12 if quick else 28)
    views = []
    for name, origin, target, lens, scale in [
        ('dianteira-34',(-5.65,6.45,2.44),(0,.14,.68),58,None),
        ('traseira-34',(5.35,-6.75,2.58),(0,-.13,.72),58,None),
        ('perfil',(-8,0,1.80),(0,0,.77),54,5.10),
        ('superior',(0,0,10.0),(0,0,0),54,6.10),
        ('dianteira',(0,8,.94),(0,0,.83),54,3.04),
        ('traseira',(0,-8,.94),(0,0,.83),54,3.04),
    ]:
        view = camera(scene,studio,name,origin,target,lens,scale)
        if name=='superior':
            view.rotation_euler = (0,0,-pi/2)
        views.append(name)
    scene.camera = bpy.data.objects['dianteira-34']
    scene.render.filepath = '//renders/dianteira-34.png'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_rotation = scene.camera.rotation_euler.to_quaternion()
                view.view_distance = 5.90
                view.view_location = (0,0,.75)
                area.spaces.active.shading.color_type = 'MATERIAL'
                area.spaces.active.overlay.show_floor = False
                area.spaces.active.overlay.show_axis_x = False
                area.spaces.active.overlay.show_axis_y = False
    studio.hide_viewport = True
    return views


def render_previews(scene, folder, cameras):
    for name in cameras:
        scene.camera = bpy.data.objects[name]
        scene.render.filepath = str(folder / f'{name}.png')
        bpy.ops.render.render(write_still=True)


def export_stats(filepath):
    counts = bpy.context.evaluated_depsgraph_get()
    triangles = 0
    vertices = 0
    for obj in collection.objects:
        if obj.type == 'MESH':
            data = obj.evaluated_get(counts).data
            data.calc_loop_triangles()
            triangles += len(data.loop_triangles)
            vertices += len(data.vertices)
    return {'file':filepath.name, 'bytes':filepath.stat().st_size, 'objects':len(collection.objects),
            'vertices':vertices, 'triangles':triangles}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--preview-only',action='store_true')
    mode.add_argument('--geometry-only',action='store_true')
    mode.add_argument('--render-only',action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    output = args.out.resolve()
    output.mkdir(parents=True,exist_ok=True)
    renders = output / 'renders'
    renders.mkdir(exist_ok=True)
    master = output / 'cronos-2024.blend'
    if args.render_only:
        bpy.ops.wm.open_mainfile(filepath=str(master))
        views = [obj.name for obj in bpy.data.collections['Estúdio de prévia'].objects
                 if obj.type == 'CAMERA']
        render_previews(bpy.context.scene,renders,views)
        return
    scene = build(300)
    views = prepare_previews(scene,args.preview_only)
    if args.preview_only:
        render_previews(scene,renders,views)
        return

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(master), compress=True)
    master_stats = export_stats(master)
    build(126)
    for obj in bpy.context.scene.objects:
        obj.select_set(True)
    asset = output / 'cronos-2024-agl.glb'
    bpy.ops.export_scene.gltf(filepath=str(asset),export_format='GLB',use_selection=True,
                             export_apply=True,export_extras=True,export_yup=True)
    result = [master_stats,export_stats(asset)]
    (output/'geometria.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
    if args.geometry_only:
        return
    bpy.ops.wm.open_mainfile(filepath=str(master))
    render_previews(bpy.context.scene,renders,views)


if __name__ == '__main__':
    main()
