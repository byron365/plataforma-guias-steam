# Funciones comunes de las animaciones 3D de los videos (Blender, motor Workbench): materiales, formas básicas,
# cables, herramientas (pistola de silicona y destornillador), cámara, animación y el render de cada toma con su .json
# de etiquetas. Las usan banda_3d.py (y las que vengan); dispensador_3d.py tiene su propia copia de estas funciones.
import os, json, math, bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

FPS = 30


# ---------------- materiales (Workbench en modo textura: color plano, imagen o transparente) ----------------
_mats = {}


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def mat(h):
    if h not in _mats:
        m = bpy.data.materials.new(h)
        c = srgb(h)
        m.diffuse_color = (*c, 1)
        m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1)
        _mats[h] = m
    return _mats[h]


def mat_propio(nombre, h):
    """Material solo para un objeto (para animar su color, como un LED)."""
    m = mat(h).copy()
    m.name = nombre
    return m


def mat_alfa(h, alfa):
    """Material transparente: Workbench lo mezcla con lo de atrás."""
    clave = f'{h}@{alfa}'
    if clave not in _mats:
        m = bpy.data.materials.new(clave)
        c = srgb(h)
        m.diffuse_color = (*c, alfa)
        m.use_nodes = True
        bsdf = m.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Base Color'].default_value = (*c, 1)
        bsdf.inputs['Alpha'].default_value = alfa
        m.surface_render_method = 'BLENDED'
        _mats[clave] = m
    return _mats[clave]


def mat_imagen(ruta):
    m = bpy.data.materials.new(os.path.basename(ruta))
    m.use_nodes = True
    nt = m.node_tree
    im = nt.nodes.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(ruta)
    nt.links.new(im.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes.active = im
    return m


def pintar(o, h_o_mat):
    o.data.materials.clear()
    o.data.materials.append(h_o_mat if isinstance(h_o_mat, bpy.types.Material) else mat(h_o_mat))
    return o


# ---------------- formas básicas ----------------
def fijar(o):
    """Aplica posición, giro y escala a la malla (el objeto queda en el origen)."""
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def booleana(base, otro, tipo):
    m = base.modifiers.new('b', 'BOOLEAN')
    m.operation, m.solver, m.object = tipo, 'EXACT', otro
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(otro, do_unlink=True)
    return base


def mover(o, matriz):
    o.data.transform(matriz)
    o.data.update()
    return o


def caja(w, d, h, x, y, z):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.scale = (w, d, h)
    return fijar(o)


def caja_de(x0, x1, y0, y1, z0, z1):
    return caja(x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def cil(r, z0, z1, x, y, vertices=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    return fijar(bpy.context.object)


def barra(p0, p1, r, vertices=16):
    """Cilindro de p0 a p1 (patas, ejes, palitos)."""
    p0, p1 = Vector(p0), Vector(p1)
    v = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=r, depth=v.length, location=(p0 + p1) / 2)
    o = bpy.context.object
    o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    return fijar(o)


def bola(r, centro, escala=(1, 1, 1), segmentos=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segmentos, ring_count=max(6, segmentos // 2), radius=r, location=centro)
    o = bpy.context.object
    o.scale = escala
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o


def unir(objs):
    for o in objs[1:]:
        booleana(objs[0], o, 'UNION')
    return objs[0]


def juntar(objs, nombre):
    """Junta mallas en un solo objeto (cada una conserva su material)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = nombre
    return o


def curva(nombre, puntos, radio, color, tapas=True, recta=False):
    """Un cable (curva suave) o, con recta=True, una línea quebrada de tramos rectos (las líneas de medida)."""
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radio
    cu.bevel_resolution = 3
    cu.use_fill_caps = tapas
    cu.resolution_u = 16
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(puntos) - 1)
    for bp, p in zip(sp.bezier_points, puntos):
        bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = 'VECTOR' if recta else 'AUTO'
    cu.bevel_factor_mapping_end = 'SPLINE'
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat(color) if isinstance(color, str) else color)
    return o


def con_origen(o, punto):
    """Deja la malla donde está, pero con el origen del objeto en 'punto' (para girarla o moverla desde ahí)."""
    mover(o, Matrix.Translation((-punto[0], -punto[1], -punto[2])))
    o.location = punto
    return o


def hijo(o, padre):
    bpy.context.view_layer.update()
    o.parent = padre
    o.matrix_parent_inverse = padre.matrix_world.inverted()


def gota_silicona(centro, r=6):
    g = pintar(bola(r, centro, (1, 1, 0.45)), '#F8FAFC')
    return g


# ---------------- herramientas ----------------
def pistola_silicona():
    """Pistola de silicona: el origen es la punta de la boquilla (apunta hacia abajo; el cuerpo, hacia atrás en x)."""
    partes = []
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.9, radius2=3.4, depth=12, location=(0, 0, 6))
    partes.append(pintar(fijar(bpy.context.object), '#9CA3AF'))
    partes.append(pintar(caja(11, 11, 9, -2, 0, 16), '#64748B'))
    partes.append(pintar(barra((2, 0, 30), (-88, 0, 30), 14, 32), '#2563EB'))
    partes.append(pintar(barra((-88, 0, 30), (-140, 0, 30), 5.5, 20), '#E2E8F0'))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-64, 0, 2))
    asa = bpy.context.object
    asa.scale = (20, 22, 55)
    asa.rotation_euler = (0, math.radians(-14), 0)
    partes.append(pintar(fijar(asa), '#1E3A8A'))
    partes.append(pintar(caja(7, 9, 18, -40, 0, 9), '#94A3B8'))
    o = juntar(partes, 'pistola')
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def destornillador():
    """Destornillador pequeño: el origen es la punta; el mango, hacia arriba."""
    partes = [pintar(cil(1.4, 0, 45, 0, 0, 16), '#CBD5E1'), pintar(cil(7.5, 45, 50, 0, 0, 32), '#111827'),
              pintar(cil(7, 50, 105, 0, 0, 32), '#DC2626'), pintar(cil(5.5, 105, 109, 0, 0, 32), '#111827')]
    return juntar(partes, 'destornillador')


# ---------------- escena ----------------
def escena(resolucion, mesa_centro=(0, 0), mesa_color='#F1F5F9'):
    """Workbench con sombras, cavidades y contorno; la mesa, la cámara y el 'objetivo' al que mira."""
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(mesa_centro[0], mesa_centro[1], -5.01))
    pintar(bpy.context.object, mesa_color)
    esc = bpy.context.scene
    esc.render.engine = 'BLENDER_WORKBENCH'
    sh = esc.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'TEXTURE'
    sh.show_shadows = True
    sh.shadow_intensity = 0.35
    sh.show_cavity = True
    sh.cavity_type = 'BOTH'
    sh.cavity_ridge_factor, sh.cavity_valley_factor = 0.6, 0.8
    sh.show_object_outline = True
    sh.object_outline_color = srgb('#334155')
    esc.display.light_direction = (-0.45, 0.35, 0.82)
    esc.display.shadow_shift = 0.1
    esc.display.render_aa = '16'
    mundo = bpy.data.worlds.new('mundo')
    esc.world = mundo
    mundo.color = srgb('#EEF2F7')
    esc.view_settings.view_transform = 'Standard'
    esc.view_settings.look = 'None'
    esc.view_settings.exposure = 0.55
    esc.render.resolution_x, esc.render.resolution_y = resolucion
    esc.render.fps = FPS
    esc.render.image_settings.file_format = 'PNG'
    bpy.ops.object.camera_add(location=(0, 0, 0))
    cam = bpy.context.object
    cam.data.lens = 50
    cam.data.clip_start, cam.data.clip_end = 1, 9000
    esc.camera = cam
    bpy.ops.object.empty_add(location=(0, 0, 50))
    objetivo = bpy.context.object
    objetivo.name = 'objetivo'
    c = cam.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = objetivo, 'TRACK_NEGATIVE_Z', 'UP_Y'
    return cam


def guardar_casa(obj):
    """Recuerda dónde está cada objeto (las tomas lo mueven desde ahí) y le quita el suavizado a las piezas."""
    for o in obj.values():
        if o.type == 'MESH' and not o.name.startswith(('pistola', 'gota')):
            for p in o.data.polygons:
                p.use_smooth = False
        o['casa'] = tuple(o.location)
        o['giro'] = tuple(o.rotation_euler)


def reiniciar(obj, cam):
    """Antes de cada toma: todo en su lugar, sin animaciones y escondido."""
    for o in obj.values():
        o.animation_data_clear()
        if o.type == 'CURVE':
            o.data.animation_data_clear()
            o.data.bevel_factor_end = 1.0
        o.location = Vector(o['casa'])
        o.rotation_euler = o['giro']
        o.scale = (1, 1, 1)
        o.hide_render = True
    for m in bpy.data.materials:
        m.animation_data_clear()
        if m.node_tree:
            m.node_tree.animation_data_clear()
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    bpy.data.objects['objetivo'].animation_data_clear()


# ---------------- animación ----------------
def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def tramo(o, puntos, f0, f1):
    """Mueve 'o' por posiciones relativas a su lugar (offsets), de f0 a f1."""
    casa = Vector(o['casa'])
    n = len(puntos) - 1
    for i, p in enumerate(puntos):
        o.location = casa + Vector(p)
        o.keyframe_insert('location', frame=round(f0 + (f1 - f0) * i / n))


def llaves(o, ruta, valores):
    """valores: [(cuadro, valor)] para la propiedad 'ruta' (location, rotation_euler, scale…)."""
    for f, v in valores:
        setattr(o, ruta, v)
        o.keyframe_insert(ruta, frame=f)


def aparece(o, desde):
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=1)
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=desde)


def desaparece(o, desde):
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=1)
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=desde)


def crecer(o, f0, f1):
    """Un cable o una línea que se va tendiendo de una punta a la otra."""
    o.data.bevel_factor_end = 0.0
    o.data.keyframe_insert('bevel_factor_end', frame=f0)
    o.data.bevel_factor_end = 1.0
    o.data.keyframe_insert('bevel_factor_end', frame=f1)


def gota(o, f0, f1):
    llaves(o, 'scale', [(f0, (0.01, 0.01, 0.01)), (f1, (1, 1, 1))])


def poner_gotas(pistola, gotas, f0, cada, lejos, giro=(0, math.radians(38), math.radians(-35))):
    """La pistola de silicona va a cada gota y la deja; vuelve a 'lejos'. Devuelve el cuadro en que termina."""
    claves = [(1, lejos)]
    f = f0
    for g in gotas:
        s0 = Vector(g['casa']) + Vector((0, 0, 3))
        claves += [(f, s0 + Vector((0, 0, 14))), (f + 5, s0), (f + cada - 8, s0), (f + cada - 3, s0 + Vector((0, 0, 14)))]
        gota(g, f + 5, f + cada - 8)
        f += cada
    claves += [(f + 25, lejos)]
    llaves(pistola, 'location', claves)
    pistola.rotation_euler = giro
    return f + 25


def planos(cam, lista):
    """Cortes de cámara: cada plano (f0, f1, desde, hacia, [desde2, hacia2], lente) con un movimiento suave dentro."""
    objetivo = bpy.data.objects['objetivo']
    for pl in lista:
        f0, f1, desde, hacia = pl[:4]
        desde2 = pl[4] if len(pl) > 5 else desde
        hacia2 = pl[5] if len(pl) > 5 else hacia
        lente = pl[-1]
        for f in range(f0, f1 + 1):
            s = suave((f - f0) / max(1, f1 - f0))
            cam.location = Vector(desde).lerp(Vector(desde2), s)
            objetivo.location = Vector(hacia).lerp(Vector(hacia2), s)
            cam.data.lens = lente
            cam.keyframe_insert('location', frame=f)
            objetivo.keyframe_insert('location', frame=f)
            cam.data.keyframe_insert('lens', frame=f)


def orbita(cam, f0, f1, centro, radio, z, a0, a1, lente, hacia=None):
    objetivo = bpy.data.objects['objetivo']
    for f in range(f0, f1 + 1):
        a = math.radians(a0 + (a1 - a0) * (f - f0) / max(1, f1 - f0))
        cam.location = (centro[0] + math.cos(a) * radio, centro[1] - math.sin(a) * radio, z)
        objetivo.location = hacia or centro
        cam.data.lens = lente
        cam.keyframe_insert('location', frame=f)
        objetivo.keyframe_insert('location', frame=f)
        cam.data.keyframe_insert('lens', frame=f)


def renderizar(salida, nombre, cuadros, etiquetas, efectos, pl, cam, puntos_efecto, prueba=False):
    """Renderiza la toma en <salida>/<nombre>/0001.png… y guarda <salida>/<nombre>.json con la posición en pantalla
    (0–1, desde arriba a la izquierda) de cada etiqueta en su tramo, solo si se ve, y los efectos de cada cuadro."""
    esc = bpy.context.scene
    esc.frame_start, esc.frame_end = 1, cuadros
    carpeta = os.path.join(salida, nombre)
    os.makedirs(carpeta, exist_ok=True)
    if prueba:
        for f in sorted({(a + b) // 2 for a, b, *_ in pl} | {1, cuadros // 2, cuadros}):
            esc.frame_set(f)
            esc.render.filepath = os.path.join(carpeta, f'{f:04d}.png')
            bpy.ops.render.render(write_still=True)
    else:
        # Toda la toma como animación, de una vez: cuadro por cuadro, Blender va guardando memoria que no suelta
        esc.render.image_settings.file_format = 'PNG'
        esc.render.filepath = os.path.join(carpeta, '####')
        bpy.ops.render.render(animation=True)
    puntos, fx = {}, {}
    for f in range(1, cuadros + 1):
        esc.frame_set(f)
        visibles = {}
        for t, (p, f0, f1) in etiquetas.items():
            if f0 <= f <= f1:
                c = world_to_camera_view(esc, cam, Vector(p))
                if c.z > 0 and 0.03 < c.x < 0.97 and 0.03 < c.y < 0.97:
                    visibles[t] = (round(c.x, 4), round(1 - c.y, 4))
        puntos[f] = visibles
        e = dict(efectos.get(f, {}))
        for clave, p in puntos_efecto.items():
            if e:
                c = world_to_camera_view(esc, cam, Vector(p))
                e['_' + clave] = (round(c.x, 4), round(1 - c.y, 4))
        fx[f] = e
    json.dump({'cuadros': cuadros, 'fps': FPS, 'puntos': puntos, 'efectos': fx, 'cortes': [a for a, *_ in pl]},
              open(os.path.join(salida, nombre + '.json'), 'w'))
    print('TOMA', nombre, cuadros, 'cuadros')
