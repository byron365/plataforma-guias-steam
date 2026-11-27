# Render de la garra armada (como en la Guía 8 práctica) con los STL de referencia de garra_stl.py y servos SG90
# dibujados: servo de la base con el plato encima, servo del hombro en la pared del plato, eslabón del hombro de pie,
# servo del codo en su punta, eslabón del codo hacia adelante y la pinza de engranes en su extremo.
# Guarda la imagen y, al lado, un .json con dónde cae cada parte en la imagen (para poner las etiquetas).
# Uso: blender --background --factory-startup --python garra_armada_render.py -- <carpeta de los STL> <archivo .png>
import sys, os, json, math, bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

carpeta, salida = sys.argv[sys.argv.index('--') + 1: sys.argv.index('--') + 3]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
NARANJA, AZUL, BLANCO, METAL = (0.95, 0.55, 0.16), (0.12, 0.42, 0.75), (0.96, 0.96, 0.96), (0.62, 0.64, 0.67)


def rotacion(x_a, y_a, z_a):
    # Matriz que lleva los ejes X, Y, Z de la pieza a las direcciones dadas del mundo
    return Matrix((x_a, y_a, z_a)).transposed().to_4x4()


def colocar(obj, R, T):
    obj.matrix_world = Matrix.Translation(T) @ R @ obj.matrix_world
    return obj


def pieza(nombre, R=Matrix.Identity(4), T=(0, 0, 0), ajuste=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=os.path.join(carpeta, nombre + '.stl'))
    o = bpy.context.selected_objects[0]
    o.location = Vector(ajuste)          # pasa del centro del STL al punto de referencia de la pieza
    bpy.context.view_layer.update()
    o.color = (*NARANJA, 1)
    return colocar(o, R, Vector(T))


def caja(w, d, h, x, y, z, rgb):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.scale = (w, d, h)
    o.color = (*rgb, 1)
    return o


def cilindro(r, h, x, y, z, rgb):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=h, location=(x, y, z))
    o = bpy.context.object
    o.color = (*rgb, 1)
    return o


def servo(R, T):
    # SG90 en sus coordenadas: cuerpo de 22.8 × 12.2 × 22.7 con la base en Z = 0, pestañas a 15.9 mm, eje a 5.9 mm del centro
    partes = [caja(22.8, 12.2, 22.7, 0, 0, 11.35, AZUL), caja(32.5, 12.2, 2.5, 0, 0, 17.15, AZUL),
              cilindro(2.4, 4, 5.9, 0, 24.7, BLANCO), caja(20, 5, 2, 5.9, 0, 27.7, BLANCO), caja(5, 14, 2, 5.9, 0, 27.7, BLANCO)]
    for p in partes:
        bpy.context.view_layer.update()
        colocar(p, R, Vector(T))
    return partes


I = Matrix.Identity(4)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
mX, mY = (-1, 0, 0), (0, -1, 0)
vertical_frente = rotacion(X, Z, mY)      # la pieza de pie, mirando al frente (−Y); su Y local apunta hacia arriba

# Base y servo de la base (eje hacia arriba en X = 5.9)
pieza('garra_base')
servo(I, (0, 0, 7.1))
# Plato giratorio sobre el brazo del servo, con la pared al frente
pieza('garra_plato', T=(5.9, 0, 35.8))
# Servo del hombro en la ventana de la pared, con el eje hacia el frente
servo(vertical_frente, (5.9, 13.9, 55.8))
# Eslabón del hombro de pie: su agujero (X = −42) en el eje del servo
pieza('garra_hombro', rotacion(Z, X, Y), (11.8, -16.8, 97.8), (0, 0, -2))
# Servo del codo en la ventana de la punta del hombro
servo(rotacion(Z, mX, mY), (11.8, -2.9, 127.8))
# Eslabón del codo hacia adelante (acostado): agujero (X = −34.5) en el eje del servo del codo
pieza('garra_codo', vertical_frente, (46.3, -33.6, 133.7), (0, 0, -2))
# Pinza: placa delante del extremo del codo, servo de la pinza detrás y engranes adelante, mandíbulas hacia abajo
O = Vector((67.75, 0, 114.7))           # centro del engrane motriz
pieza('garra_pinza_placa', vertical_frente, O + Vector((10.25, -37.6, 9.5)), (0, 0, -2))
servo(vertical_frente, (61.85, -17.2, 114.7))
for nombre, dx in (('garra_pinza_motriz', 0), ('garra_pinza_seguidor', 20.5)):
    bpy.ops.wm.stl_import(filepath=os.path.join(carpeta, nombre + '.stl'))
    o = bpy.context.selected_objects[0]
    ys = [v.co.y for v in o.data.vertices]
    xs = [v.co.x for v in o.data.vertices]
    # Centro del engrane: la mandíbula está centrada en X y termina 45 mm abajo del centro del engrane
    o.location = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + 45), -2))
    bpy.context.view_layer.update()
    o.color = (*NARANJA, 1)
    colocar(o, vertical_frente, O + Vector((dx, -47.9, 0)))   # delante del brazo del servo
# Tornillo M3 del engrane seguidor
t = cilindro(1.5, 14, 0, 0, 0, METAL)
colocar(t, rotacion(X, Z, mY), O + Vector((20.5, -42, 0)))

# Cámara ortográfica desde adelante a la izquierda y arriba
esc = bpy.context.scene
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
esc.collection.objects.link(cam)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 210
direccion = Vector((-0.9, -1.4, 0.75)).normalized()
centro = Vector((22, -5, 75))
cam.location = centro + direccion * 600
cam.rotation_euler = (-direccion).to_track_quat('-Z', 'Y').to_euler()
cam.data.clip_end = 2000
esc.camera = cam
esc.render.engine = 'BLENDER_WORKBENCH'
esc.display.shading.light = 'STUDIO'
esc.display.shading.color_type = 'OBJECT'
esc.display.shading.show_cavity = True
esc.display.shading.show_object_outline = True
esc.display.shading.show_shadows = False
esc.view_settings.view_transform = 'Standard'
esc.render.film_transparent = True   # el fondo blanco se pone al etiquetar
esc.render.resolution_x, esc.render.resolution_y = 1100, 1100
esc.render.filepath = salida
bpy.ops.render.render(write_still=True)

# Dónde cae cada parte en la imagen (píxeles desde arriba a la izquierda)
puntos = {'Base con plato de apoyo': (30, -30, 2), 'Servo de la base (adentro)': (0, -10, 20),
          'Plato giratorio': (-10, -12, 37.5), 'Servo del hombro': (-1, -10, 55.8),
          'Eslabón del hombro': (11.8, -18.8, 90), 'Servo del codo': (11.8, -20, 127.8),
          'Eslabón del codo': (35, -35.6, 133.7), 'Placa de la pinza': (101, -39.6, 128),
          'Engrane motriz': (62, -49.9, 116), 'Engrane seguidor': (93, -49.9, 116),
          'Mandíbulas': (88.25, -49.9, 85)}
bpy.context.view_layer.update()
res = {}
for nombre, p in puntos.items():
    v = world_to_camera_view(esc, cam, Vector(p))
    res[nombre] = (round(v.x * esc.render.resolution_x), round((1 - v.y) * esc.render.resolution_y))
json.dump(res, open(os.path.splitext(salida)[0] + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('OK', salida, res)
