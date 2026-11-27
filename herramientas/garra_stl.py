# Genera los STL de referencia de la garra robótica (versión Blender práctica) con los mismos pasos y medidas de las
# guías 2 y 3 práctica: base, plato giratorio, eslabón del hombro, eslabón del codo, engrane motriz, engrane seguidor y
# placa de la pinza. Los engranes salen de la extensión Extra Mesh Objects (Gears → Gear), la misma que usan los equipos,
# y la mandíbula se une con Booleana Unión, como en la guía.
# Uso (sin --factory-startup, para que cargue la extensión):
#   blender --background --python garra_stl.py -- <carpeta de salida> [pieza …]
import sys, os, math, bpy, bmesh

salida = sys.argv[sys.argv.index('--') + 1]
os.makedirs(salida, exist_ok=True)
pedidas = sys.argv[sys.argv.index('--') + 2:]

def limpiar():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()


def cubo(w, d, h, x=0, y=0, z=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.scale = (w, d, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o


def cilindro(diam, h, x=0, y=0, z=0, acostado_x=False, lados=48):
    # Como en Blender con Dimensiones X = Y = diam y Z = h; 'acostado_x' = Rotación X = 90 (queda a lo largo de Y)
    bpy.ops.mesh.primitive_cylinder_add(vertices=lados, radius=diam / 2, depth=h, location=(x, y, z),
                                        rotation=(math.radians(90) if acostado_x else 0, 0, 0))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return o


def booleana(base, otro, tipo):
    m = base.modifiers.new('b', 'BOOLEAN')
    m.operation, m.solver, m.object = tipo, 'EXACT', otro
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(otro, do_unlink=True)
    return base


restar = lambda base, *otros: [booleana(base, o, 'DIFFERENCE') for o in otros] and base
unir = lambda base, *otros: [booleana(base, o, 'UNION') for o in otros] and base


# Valores del panel "Add Gear" de la extensión Extra Mesh Objects, como en la Guía 3 práctica y la Guía 4 (corregidas el
# 21 de noviembre): con solo dientes, radio y ancho, la extensión dejaba un aro hueco de 8 mm con dientes de unas décimas.
GEAR = dict(number_of_teeth=12, radius=10, width=2, base=8, dedendum=2, addendum=1.7)
try:
    bpy.ops.preferences.addon_enable(module='bl_ext.blender_org.extra_mesh_objects')
except Exception as e:
    raise SystemExit('Hace falta la extensión Extra Mesh Objects (correr Blender sin --factory-startup): ' + str(e))


def engrane(x=0, giro_z=0):
    # Shift + A → Malla → Gears → Gear con los valores de la guía; Posición X y Rotación Z en el Panel N
    bpy.ops.mesh.primitive_gear(align='WORLD', location=(0, 0, 0), **GEAR)
    o = bpy.context.object
    o.location = (x, 0, 0)
    o.rotation_euler = (0, 0, math.radians(giro_z))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    return o


def se_enciman(a, b):
    # Volumen que comparten dos sólidos (para revisar que los dientes encajen sin encimarse)
    ca = a.copy(); ca.data = a.data.copy(); bpy.context.collection.objects.link(ca)
    cb = b.copy(); cb.data = b.data.copy(); bpy.context.collection.objects.link(cb)
    booleana(ca, cb, 'INTERSECT')
    bm = bmesh.new(); bm.from_mesh(ca.data)
    vol = bm.calc_volume(signed=False) if len(bm.verts) else 0.0
    bm.free(); bpy.data.objects.remove(ca, do_unlink=True)
    return vol


# ---------- Guía 2 práctica ----------
def base():
    caja = cubo(40, 20, 19, 0, 0, 9.5)                                      # 1. caja exterior
    restar(caja, cubo(23.4, 12.8, 17, 0, 0, 11.5))                         # 2-4. hueco del servo (+0,6 mm)
    restar(caja, cilindro(2, 10, 13.75, 0, 14), cilindro(2, 10, -13.75, 0, 14))   # 5. agujeros de los tornillos
    return unir(caja, cilindro(100, 4, 0, 0, -2, lados=128))               # 6-7. plato de apoyo


def plato():
    plato_giro = cilindro(40, 4, lados=96)                                 # 1. plato
    restar(plato_giro, cilindro(2.2, 10))                                  # 2. agujero central
    pared = cubo(40, 4, 30, 0, 0, 17)                                      # 3. pared de soporte
    restar(pared, cubo(23.4, 10, 12.8, 0, 0, 18))                          # 4. ventana del servo
    restar(pared, cilindro(2, 10, 13.75, 0, 18, True), cilindro(2, 10, -13.75, 0, 18, True))   # 5. pestañas
    return unir(pared, plato_giro)                                         # 6. une plato y pared


# ---------- Guía 3 práctica ----------
def eslabon(largo, ancho, x_eje, x_ventana):
    barra = cubo(largo, ancho, 4)
    restar(barra, cilindro(2.2, 10, x_eje))                                # agujero del eje
    restar(barra, cubo(23.4, 12.8, 10, x_ventana))                         # ventana del servo
    restar(barra, cilindro(2, 10, x_ventana - 13.75), cilindro(2, 10, x_ventana + 13.75))   # pestañas
    return barra


hombro = lambda: eslabon(100, 20, -42, 30)
codo = lambda: eslabon(85, 16, -34.5, 22.5)

GIRO_SEGUIDOR = None  # se decide al revisar que los dientes encajen (0° o 15°, paso 3 de la guía)


def giro_seguidor():
    global GIRO_SEGUIDOR
    if GIRO_SEGUIDOR is None:
        motriz = engrane(0)
        encimado = {}
        for g in (0, 15):
            seg = engrane(20.5, g)
            encimado[g] = se_enciman(motriz, seg)
            bpy.data.objects.remove(seg, do_unlink=True)
        bpy.data.objects.remove(motriz, do_unlink=True)
        GIRO_SEGUIDOR = min(encimado, key=encimado.get)
        print(f'Engranes a 20.5 mm: volumen encimado con 0° = {encimado[0]:.2f} mm³, con 15° = {encimado[15]:.2f} mm³ '
              f'→ seguidor con Rotación Z = {GIRO_SEGUIDOR}')
    return GIRO_SEGUIDOR


def engrane_motriz():
    g = unir(engrane(0), cubo(6, 45, 4, 0, -22.5, 0))                     # paso 2, 4 y 5: engrane + mandíbula
    return restar(g, cilindro(2.2, 10))                                    # paso 6: tornillo del brazo del servo


def engrane_seguidor():
    g = unir(engrane(20.5, giro_seguidor()), cubo(6, 45, 4, 20.5, -22.5, 0))   # copia en X = 20.5 y mandíbula reflejada
    return restar(g, cilindro(3.2, 10, 20.5))                              # paso 6: tornillo M3 que hace de eje


def placa():
    # Paso 7: detrás de los engranes y cubriendo los dos centros. Ventana centrada en el cuerpo del servo, con su eje bajo
    # el engrane motriz (el eje del SG90 está a unos 5,9 mm del centro del cuerpo; igual que la imagen 4.3).
    p = cubo(60, 35, 4, 10.25, 9.5, 0)
    restar(p, cubo(23.4, 12.8, 10, -5.9, 0, 0))
    return restar(p, cilindro(3.2, 10, 20.5))


PIEZAS = {'garra_base': base, 'garra_plato': plato, 'garra_hombro': hombro, 'garra_codo': codo,
          'garra_pinza_motriz': engrane_motriz, 'garra_pinza_seguidor': engrane_seguidor, 'garra_pinza_placa': placa}

for nombre, crear in PIEZAS.items():
    if pedidas and nombre not in pedidas:
        continue
    limpiar()
    obj = crear()
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    # Apoyada en Z = 0 y centrada en X e Y, como se pone en la cama
    xs, ys, zs = zip(*[v.co[:] for v in obj.data.vertices])
    obj.location = (-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    bm = bmesh.new(); bm.from_mesh(obj.data)
    cerrado = all(e.is_manifold for e in bm.edges)
    vol = bm.calc_volume(signed=False) / 1000
    bm.free()
    bpy.ops.wm.stl_export(filepath=os.path.join(salida, nombre + '.stl'), export_selected_objects=True,
                          global_scale=1.0, apply_modifiers=True)
    d = obj.dimensions
    print(f'OK {nombre}: {d.x:.1f} x {d.y:.1f} x {d.z:.1f} mm, {vol:.1f} cm³, cerrado: {cerrado}')
