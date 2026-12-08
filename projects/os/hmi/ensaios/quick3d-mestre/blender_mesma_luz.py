"""Renderiza o GLB no Blender com a câmera e a luz da pose dianteira-34-sem-ambiente do ensaio Qt.

Uso: blender -b --factory-startup --python blender_mesma_luz.py -- <arquivo.glb> <saida.png>
Vetores obtidos do próprio Qt (vetores.qml), em coordenadas glTF (Y para cima),
convertidos para o Blender (Z para cima): (x, y, z)_glTF -> (x, -z, y).
"""
import math
import sys

import bpy
from mathutils import Vector

glb, saida = sys.argv[sys.argv.index("--") + 1 :][:2]


def gltf_para_blender(v):
    return Vector((v[0], -v[2], v[1]))


LUZ = gltf_para_blender((0.2867882549762726, -0.8191519975662231, -0.49673181772232056))
CAM_POS = gltf_para_blender((-7.9540300369262695, 3.040984630584717, -7.954029560089111))
CAM_FWD = gltf_para_blender((0.6916548609733582, -0.2079116851091385, 0.6916548013687134))

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=glb)
cena = bpy.context.scene

motores = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
cena.render.engine = next(m for m in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if m in motores)
if hasattr(cena.eevee, "use_raytracing"):
    cena.eevee.use_raytracing = False
cena.render.resolution_x, cena.render.resolution_y = 1280, 720
vistas = [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties["view_transform"].enum_items]
cena.view_settings.view_transform = "Filmic" if "Filmic" in vistas else "Standard"

mundo = bpy.data.worlds.new("preto")
mundo.use_nodes = True
fundo = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
fundo.inputs[1].default_value = 0.0  # sem luz ambiente, como o Qt sem lightProbe
cena.world = mundo

sol = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
sol.data.energy = 3.0
sol.data.use_shadow = False
sol.rotation_euler = LUZ.to_track_quat("-Z", "Y").to_euler()
cena.collection.objects.link(sol)

cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
cam.location = CAM_POS
cam.rotation_euler = CAM_FWD.to_track_quat("-Z", "Y").to_euler()
cam.data.sensor_fit = "VERTICAL"
cam.data.angle_y = math.radians(30)
cam.data.clip_start, cam.data.clip_end = 0.1, 100
cena.collection.objects.link(cam)
cena.camera = cam

cena.render.filepath = saida
bpy.ops.render.render(write_still=True)
print("RENDER_OK", cena.render.engine, cena.view_settings.view_transform, saida)
