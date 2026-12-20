# Animación 3D del dispensador sencillo (guías 7, 8 y 9 prácticas) para los videos paso a paso.
# Arma el mecanismo como herramientas/verificar_dispensador_stl.py (mismas medidas y posiciones), sobre una base de
# cartón o tabla, con el Arduino y la protoboard al lado de la torre. El circuito sale del diagrama oficial
# (datos_circuito.py): cada componente y cada cable van en el mismo agujero que en los dibujos de la Guía 8.
# Cada toma tiene varios planos (cortes de cámara) y se renderiza en <salida>/<toma>/0001.png …, con
# <salida>/<toma>.json: puntos de las etiquetas en cada cuadro y si el LED está prendido o suena el buzzer.
# Uso: blender --background --factory-startup --python dispensador_3d.py -- <salida> <carpeta de datos_circuito> [toma …] [--prueba] [--720] [--doble]
#   --doble: el dispensador doble (cereal y líquido): suma la torre del líquido, el recipiente con la bomba, la manguera,
#   el vaso, el segundo botón, el módulo relé y el jack con la fuente (datos de 'datos_circuito.py --doble').
import sys, os, json, math, re, random, bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index('--') + 1:]
PRUEBA = '--prueba' in args
HD720 = '--720' in args              # 1280×720: más liviano para la memoria; se ve bien en el video
DOBLE = '--doble' in args
args = [a for a in args if a not in ('--prueba', '--720', '--doble')]
SALIDA, DATOS, TOMAS_PEDIDAS = args[0], args[1], args[2:]
# El generador de las piezas está en herramientas/, una carpeta arriba de esta
GENERADOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dispensador_stl.py')
CIRCUITO = json.load(open(os.path.join(DATOS, 'circuito.json')))
FPS = 30
# Del diagrama (mm, y hacia abajo) al mundo: girado 180° para que, mirando desde el frente, se lea como el dibujo
# (Arduino a la izquierda, protoboard a la derecha, junto a la torre). Sin el giro quedaría en espejo.
OX, OY = 304.4, 8.0
Z_ARD = 3.6                 # arriba de la placa del Arduino
Z_HEADER = 12.1             # arriba de sus conectores negros
Z_BB = 8.5                  # arriba de la protoboard


def W(p, z=0.0):
    return Vector((OX - p[0], p[1] + OY, z))


def caja_img(ix0, ix1, iy0, iy1, z0, z1):
    """Caja dada en mm del diagrama."""
    return caja_de(OX - ix1, OX - ix0, iy0 + OY, iy1 + OY, z0, z1)


def tapa_imagen(x, y, w, h, z, ruta):
    """Plano con la imagen de Fritzing, puesto sobre la caja (x, y, w, h) del diagrama."""
    c = W((x + w / 2, y + h / 2), z)
    bpy.ops.mesh.primitive_plane_add(size=1, location=c)
    t = bpy.context.object
    t.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=True, scale=True)
    for uv in t.data.uv_layers.active.data:            # girada 180°: la izquierda del dibujo, hacia +x
        uv.uv = (1 - uv.uv[0], 1 - uv.uv[1])
    return pintar(t, mat_imagen(ruta))


# ---------------- materiales (Workbench en modo textura: color plano o imagen) ----------------
_mats = {}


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
    """Material solo para un objeto (para animar su color, como el LED)."""
    m = mat(h).copy()
    m.name = nombre
    return m


def mat_imagen(ruta):
    m = bpy.data.materials.new(os.path.basename(ruta))
    m.use_nodes = True
    nt = m.node_tree
    im = nt.nodes.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(ruta)
    nt.links.new(im.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes.active = im
    return m


def mat_alfa(h, alfa):
    """Material transparente (recipiente, agua, vaso): Workbench lo mezcla con lo de atrás."""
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


def pintar(o, h_o_mat):
    o.data.materials.clear()
    o.data.materials.append(h_o_mat if isinstance(h_o_mat, bpy.types.Material) else mat(h_o_mat))
    return o


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


# ---------------- geometría básica ----------------
def leer_piezas(ruta):
    texto = open(ruta, encoding='utf-8').read()
    bloque = re.search(r'PIEZAS = \{.*?\n\}', texto, re.S).group(0)
    datos = {}
    exec(bloque, {}, datos)
    return datos['PIEZAS']


def forma(f):
    if f[0] == 'c':
        _, w, d, h, x, y, z, hueco = f
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
        bpy.context.object.scale = (w, d, h)
    elif f[0] == 'y':
        _, r, h, x, y, z, hueco = f
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h, location=(x, y, z))
    else:
        _, rs, ri, h, x, y, z, hueco = f
        bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=ri, radius2=rs, depth=h, location=(x, y, z))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o, bool(hueco)


def booleana(base, otro, tipo):
    m = base.modifiers.new('b', 'BOOLEAN')
    m.operation, m.solver, m.object = tipo, 'EXACT', otro
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(otro, do_unlink=True)
    return base


def pieza(formas):
    objs = [forma(f) for f in formas]
    base = [o for o, h in objs if not h][0]
    for o, h in objs:
        if o is not base and not h:
            booleana(base, o, 'UNION')
    for o, h in objs:
        if h:
            booleana(base, o, 'DIFFERENCE')
    return base


def mover(o, matriz):
    o.data.transform(matriz)
    o.data.update()
    return o


def caja(w, d, h, x, y, z):
    return forma(('c', w, d, h, x, y, z, 0))[0]


def caja_de(x0, x1, y0, y1, z0, z1):
    return caja(x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def cil(r, z0, z1, x, y, vertices=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def barra(p0, p1, r, vertices=16):
    """Cilindro de p0 a p1 (patas, ejes, varillas)."""
    p0, p1 = Vector(p0), Vector(p1)
    v = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=r, depth=v.length, location=(p0 + p1) / 2)
    o = bpy.context.object
    o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def bola(r, centro, escala=(1, 1, 1), segmentos=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segmentos, ring_count=max(6, segmentos // 2), radius=r, location=centro)
    o = bpy.context.object
    o.scale = escala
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


def curva(nombre, puntos, radio, color, tapas=True):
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
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_factor_mapping_end = 'SPLINE'
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat(color) if isinstance(color, str) else color)
    return o


def con_origen(o, punto):
    mover(o, Matrix.Translation((-punto[0], -punto[1], -punto[2])))
    o.location = punto
    return o


def hijo(o, padre):
    bpy.context.view_layer.update()
    o.parent = padre
    o.matrix_parent_inverse = padre.matrix_world.inverted()


# ---------------- el mecanismo (igual que verificar_dispensador_stl.py) ----------------
EJE = (-22.0, 55.0)
TAB = 80.4
FONDO = TAB - 15.9
ARRIBA_PALETA = 99.2


def servo():
    x1 = EJE[0] + 5.9
    x0 = x1 - 22.5
    cx = (x0 + x1) / 2
    cuerpo = unir([caja(22.5, 11.8, 22.7, cx, 55, FONDO + 11.35), caja(31.9, 11.8, 2.5, cx, 55, TAB + 1.25),
                   cil(5.9, FONDO + 22.7, FONDO + 26.7, *EJE), caja(8.8, 5, 4, EJE[0] - 4.4, 55, FONDO + 24.7)])
    eje = cil(2.3, FONDO + 26.7, FONDO + 29.9, *EJE)
    return cuerpo, eje, x0


def brazo():
    abajo = FONDO + 29.9 - 2.75
    centro = cil(3.7, abajo, abajo + 5.2, *EJE)
    largo = caja(18.1, 5, 2.6, EJE[0] + 9.05, 55, abajo + 5.2 - 0.9 - 1.3)
    return unir([centro, largo])


def compuerta(formas):
    o = pieza(formas)
    mover(o, Matrix.Translation((EJE[0] + 22, 55, ARRIBA_PALETA - 1.5)) @ Matrix.Scale(-1, 4, (0, 0, 1)) @ Matrix.Scale(-1, 4, (0, 1, 0)))
    return o


def botella():
    z0 = 152
    partes = [cil(13.5, z0, z0 + 22, 0, 55), cil(15.5, z0 + 14, z0 + 17, 0, 55)]
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=13.5, radius2=32, depth=32, location=(0, 55, z0 + 22 + 16))
    hombro = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    partes += [hombro, cil(32, z0 + 54, z0 + 175, 0, 55)]
    b = unir(partes)
    booleana(b, cil(30.5, z0 + 56, z0 + 180, 0, 55), 'DIFFERENCE')
    booleana(b, cil(11, z0 - 1, z0 + 40, 0, 55), 'DIFFERENCE')
    return b


def plato():
    p = cil(36, 4, 22, 0, 62)
    booleana(p, cil(32, 7, 30, 0, 62), 'DIFFERENCE')
    return p


def tornillo():
    cabeza = cil(2.6, ARRIBA_PALETA, ARRIBA_PALETA + 1.6, *EJE, vertices=32)
    cuerpo = cil(1.0, ARRIBA_PALETA - 6, ARRIBA_PALETA, *EJE, vertices=24)
    return unir([cabeza, cuerpo])


def normales_xy(puntos):
    """Para tender tres hilos paralelos: dirección hacia el costado (en el plano de la mesa) en cada punto."""
    salida, previa = [], Vector((0, 1, 0))
    for i in range(len(puntos)):
        a = Vector(puntos[max(0, i - 1)])
        b = Vector(puntos[min(len(puntos) - 1, i + 1)])
        t = Vector((b.x - a.x, b.y - a.y, 0))
        if t.length > 1e-3:
            previa = Vector((-t.y, t.x, 0)).normalized()
        salida.append(previa)
    return salida


def cable_triple(nombre, puntos, colores=('#78350F', '#DC2626', '#F97316'), sep=1.25, radio=0.62):
    """El cable plano del servo: tres hilos (café, rojo, naranja) por el mismo camino."""
    ns = normales_xy(puntos)
    hilos = []
    for k, col in enumerate(colores):
        d = (k - 1) * sep
        hilos.append(curva(f'{nombre}_{k}', [Vector(p) + n * d for p, n in zip(puntos, ns)], radio, col))
    return hilos


def conector_hembra(centro, eje_x=True):
    """Conector negro de 3 del servo (2,54 mm entre pines)."""
    x, y, z = centro
    return caja(8, 7.8, 2.6, x, y, z) if eje_x else caja(7.8, 8, 2.6, x, y, z)


# ---------------- electrónica ----------------
def arduino():
    x, y, w, h = CIRCUITO['ard']['caja']
    partes = [pintar(caja_img(x + 6.35, x + w, y, y + h, 2.0, Z_ARD), '#0F5E7A')]
    for (fx, fy) in ((10, 3), (w - 3, 3), (w - 3, h - 3), (10, h - 3)):
        c = W((x + fx, y + fy))
        partes.append(pintar(cil(1.8, 0, 2.0, c.x, c.y, 16), '#1F2937'))
    # Cara de arriba: el dibujo de Fritzing (con el texto de los pines)
    partes.append(tapa_imagen(x, y, w, h, Z_ARD + 0.02, os.path.join(DATOS, 'textura_arduino.png')))
    # Conectores negros (headers): por grupos de pines seguidos
    filas = {}
    for k, (px, py) in CIRCUITO['ard']['pines'].items():
        filas.setdefault(round(py, 1), []).append(px)
    for py, xs in filas.items():
        if len(xs) < 6:
            continue
        xs.sort()
        grupo = [xs[0]]
        for xx in xs[1:] + [None]:
            if xx is not None and xx - grupo[-1] < 3.2:
                grupo.append(xx)
                continue
            partes.append(pintar(caja_img(grupo[0] - 1.35, grupo[-1] + 1.35, py - 1.3, py + 1.3, Z_ARD, Z_HEADER), '#111827'))
            if xx is not None:
                grupo = [xx]
    # USB y conector de corriente (del lado izquierdo, como en el dibujo)
    partes.append(pintar(caja_img(x, x + 16, y + 9.5, y + 21.5, Z_ARD, Z_ARD + 11), '#CBD5E1'))
    partes.append(pintar(caja_img(x + 4.7, x + 17.8, y + 41, y + 50, Z_ARD, Z_ARD + 11), '#0F172A'))
    return juntar(partes, 'arduino')


def protoboard():
    x, y, w, h = CIRCUITO['bb']['caja']
    cuerpo = pintar(caja_img(x, x + w, y, y + h, 0, Z_BB), '#E2E8F0')
    tapa = tapa_imagen(x, y, w, h, Z_BB + 0.02, os.path.join(DATOS, 'textura_protoboard.png'))
    return juntar([cuerpo, tapa], 'protoboard')


def hoyo(nombre, z=Z_BB):
    return W(CIRCUITO['bb']['pines'][nombre + 'pin'], z)


def pin_ard(numero, z=Z_HEADER):
    return W(CIRCUITO['ard']['pines'][f'connector{numero}pin'], z)


D9, V5, GND = 52, 87, 88


def componentes():
    o = {}
    # LED: pata corta en la fila − de arriba (X8), pata larga en A9; las patas dobladas hacia el LED
    a, b = hoyo('X8'), hoyo('A9')
    c = (a + b) / 2
    base = c.z + 9
    led_mat = mat_propio('led', '#B91C1C')
    cuerpo = [pintar(cil(2.5, base, base + 5.2, c.x, c.y, 32), led_mat), pintar(cil(2.9, base, base + 1, c.x, c.y, 32), led_mat)]
    cuerpo.append(pintar(bola(2.5, (c.x, c.y, base + 5.2)), led_mat))
    o['led'] = juntar(cuerpo, 'led')
    o['led_punto'] = Vector((c.x, c.y, base + 5))
    patas = [barra(a + Vector((0, 0, -1)), Vector((c.x - 0.9, c.y, base)), 0.25), barra(b + Vector((0, 0, -1)), Vector((c.x + 0.9, c.y, base)), 0.25)]
    o['led_patas'] = juntar([pintar(p, '#9CA3AF') for p in patas], 'led_patas')
    # Resistencia de 220 Ω de C9 a C13 (rojo, rojo, café, dorado)
    a, b = hoyo('C9'), hoyo('C13')
    zc = Z_BB + 3.6
    c = (a + b) / 2
    partes = [pintar(barra((c.x - 3.2, c.y, zc), (c.x + 3.2, c.y, zc), 1.25), '#E7CFA5')]
    for dx, col in ((-2.0, '#DC2626'), (-1.0, '#DC2626'), (0.0, '#7C2D12'), (2.0, '#CA8A04')):
        partes.append(pintar(barra((c.x + dx - 0.3, c.y, zc), (c.x + dx + 0.3, c.y, zc), 1.33), col))
    for p in (a, b):
        lado = -1 if p.x < c.x else 1
        partes.append(pintar(barra((c.x + lado * 3.2, c.y, zc), (p.x, p.y, zc), 0.25), '#9CA3AF'))
        partes.append(pintar(barra((p.x, p.y, zc), (p.x, p.y, Z_BB - 1), 0.25), '#9CA3AF'))
    o['resistencia'] = juntar(partes, 'resistencia')
    # Buzzer: + en C2 y − en C5
    a, b = hoyo('C2'), hoyo('C5')
    c = (a + b) / 2
    zb = Z_BB
    o['buzzer'] = juntar([pintar(cil(6, zb, zb + 9.5, c.x, c.y, 48), '#111827'),
                          pintar(cil(1.0, zb + 9.5, zb + 9.6, c.x, c.y, 16), '#4B5563')], 'buzzer')
    o['buzzer_punto'] = Vector((c.x, c.y, zb + 9.5))
    # Botones: patas en A, D (columna r) y A, D (columna r + 2). Sencillo: A17…D19. Doble: C en A20…D22 y L en A15…D17
    for clave, r in BOTONES.items():
        ps = [hoyo(n) for n in (f'A{r}', f'D{r}', f'A{r + 2}', f'D{r + 2}')]
        c = sum(ps, Vector()) / 4
        o[clave] = pintar(caja(6, 6, 3.5, c.x, c.y, Z_BB + 1.75), '#1F2937')
        o[clave + '_tapa'] = pintar(cil(1.8, Z_BB + 3.5, Z_BB + 5.2, c.x, c.y, 24), '#475569')
        o[clave + '_punto'] = Vector((c.x, c.y, Z_BB + 5.2))
    return o


BOTONES = {'boton': 20, 'boton_l': 15} if DOBLE else {'boton': 17}
PASO_SERVO = 6 if DOBLE else 5


COLOR_3D = {'#d62828': '#DC2626', '#2b2b2b': '#1F2937', '#7b2cbf': '#7C3AED', '#00a6a6': '#0D9488',
            '#f77f00': '#F97316', '#7a4a1e': '#78350F', '#f4c430': '#EAB308', '#1d4ed8': '#2563EB'}


def punta_alta(p):
    """(x, y) de una punta del diagrama → punto 3D arriba de su agujero o de su pin, y la altura de ese agujero."""
    q = Vector((p[0], p[1]))
    for k, v in CIRCUITO['bb']['pines'].items():
        if (Vector(v) - q).length < 0.6:
            return W(p, Z_BB), Z_BB
    return W(p, Z_HEADER), Z_HEADER


def puntera(p, color='#111827', vertical=True, hacia=None):
    """Funda de plástico de la punta macho de un cable (2,5 × 2,5 × 12 mm), parada sobre su agujero."""
    if vertical:
        return pintar(caja(2.5, 2.5, 12, p.x, p.y, p.z + 6), color)
    d = Vector(hacia).normalized()
    return pintar(barra(p, p + d * 12, 1.4, 4), color)


def cables_del_circuito():
    """Los cables a la protoboard y al Arduino, por el mismo camino del diagrama, un poco arriba de la placa (los del
    servo y los atornillados del relé y el jack se tienden aparte)."""
    objs = []
    for k, c in enumerate(CIRCUITO['cables_mm']):
        if c['paso'] in (PASO_SERVO, 8 if DOBLE else None):
            continue
        pts = c['puntos']
        a, za = punta_alta(pts[0])
        b, zb = punta_alta(pts[-1])
        alto = max(za, zb) + 12 + 2.5 + (k % 3) * 1.6
        camino = [a + Vector((0, 0, 12)), a + Vector((0, 0, 16))]
        camino += [W(p, alto) for p in pts[1:-1]]
        camino += [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))]
        if len(pts) == 2:                                    # cable corto: un arco
            camino = [a + Vector((0, 0, 12)), a + Vector((0, 0, 18)), b + Vector((0, 0, 18)), b + Vector((0, 0, 12))]
        col = COLOR_3D.get(c['color'].lower(), c['color'])
        objs.append(curva(f'cable_{k}', camino, 0.85, col))
        objs += [puntera(a), puntera(b)]
    return objs


def ruta_arco(a, dir_a, b_top, alto=16):
    """Camino de un cable suelto: sale de 'a' en la dirección dir_a, sube y baja vertical sobre 'b_top'."""
    a = Vector(a)
    d = Vector(dir_a).normalized()
    return [a, a + d * 5 + Vector((0, 0, 2)), (a + b_top) / 2 + Vector((0, 0, alto)), b_top + Vector((0, 0, 6)), b_top]


# ---------------- herramientas ----------------
def pistola_silicona():
    """Pistola de silicona: el origen es la punta de la boquilla (apunta hacia abajo; el cuerpo, hacia atrás en x)."""
    partes = []
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.9, radius2=3.4, depth=12, location=(0, 0, 6))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    partes.append(pintar(bpy.context.object, '#9CA3AF'))
    partes.append(pintar(caja(11, 11, 9, -2, 0, 16), '#64748B'))
    partes.append(pintar(barra((2, 0, 30), (-88, 0, 30), 14, 32), '#2563EB'))
    partes.append(pintar(barra((-88, 0, 30), (-140, 0, 30), 5.5, 20), '#E2E8F0'))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-64, 0, 2))
    asa = bpy.context.object
    asa.scale = (20, 22, 55)
    asa.rotation_euler = (0, math.radians(-14), 0)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    partes.append(pintar(asa, '#1E3A8A'))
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


# ---------------- dispensador doble: lado del líquido, relé, jack y bomba ----------------
LIQ_X = -95.0                   # la torre del líquido, al lado de la del cereal (del lado contrario al Arduino)
REC = (-192.0, 62.0)            # centro del recipiente con agua
HOYO_MANGUERA = (LIQ_X, 70.0)   # agujero del brazo de la torre del líquido
VASO = (LIQ_X, 70.0)


def lado_liquido(obj, P):
    t = pieza(P['torre_liquido'])
    mover(t, Matrix.Translation((LIQ_X, 0, 0)))
    obj['torre_liq'] = con_origen(pintar(t, '#10B981'), (LIQ_X, 55, 0))
    for k, (dx, y) in enumerate(((-20, 15), (20, 15), (20, 95), (-20, 95))):
        g = pintar(bola(6, (LIQ_X + dx, y, 0), (1, 1, 0.45)), '#F8FAFC')
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        obj[f'gota_liq_{k}'] = g
    # Recipiente transparente con agua hasta la mitad
    rx, ry = REC
    r = cil(40, 0, 62, rx, ry)
    booleana(r, cil(38, 2.5, 70, rx, ry), 'DIFFERENCE')
    obj['recipiente'] = con_origen(pintar(r, mat_alfa('#CBD5E1', 0.35)), (rx, ry, 0))
    obj['agua_rec'] = con_origen(pintar(cil(37.8, 2.5, 31, rx, ry), mat_alfa('#38BDF8', 0.45)), (rx, ry, 2.5))
    # Mini bomba acostada en el fondo, con la salida hacia la torre
    cuerpo = pintar(barra((rx - 13, ry, 10), (rx + 9, ry, 10), 7.5, 32), '#F8FAFC')
    salida = pintar(barra((rx + 9, ry, 10), (rx + 16, ry, 10), 3.7, 20), '#E5E7EB')
    obj['bomba'] = con_origen(juntar([cuerpo, salida], 'bomba'), (rx, ry, 10))
    # Manguera: de la salida de la bomba, sube por dentro del recipiente, pasa por arriba y entra en el agujero del brazo
    hx, hy = HOYO_MANGUERA
    obj['manguera'] = curva('manguera', [(rx + 16, ry, 10), (rx + 24, ry, 14), (rx + 30, ry + 2, 50), (rx + 34, ry + 4, 82),
                                         (rx + 52, ry + 6, 128), (hx - 20, hy, 138), (hx, hy, 124), (hx, hy, 112),
                                         (hx, hy, 103)], 4.0, '#BAE6FD')
    # Vaso transparente en el pie de la torre del líquido, con el agua que va subiendo, y el chorro de la manguera
    vx, vy = VASO
    v = cil(22, 4, 64, vx, vy)
    booleana(v, cil(20.5, 6, 70, vx, vy), 'DIFFERENCE')
    obj['vaso'] = con_origen(pintar(v, mat_alfa('#E0F2FE', 0.35)), (vx, vy, 0))
    obj['agua_vaso'] = con_origen(pintar(cil(20.3, 6, 36, vx, vy), mat_alfa('#38BDF8', 0.6)), (vx, vy, 6))
    obj['chorro'] = pintar(cil(1.7, 6, 103, vx, vy, 16), mat_alfa('#38BDF8', 0.75))
    PUNTOS['vaso'] = Vector((vx + 18, vy, 40))


def rele_jack_y_bomba(obj):
    """Módulo relé y jack hembra detrás del Arduino (como en el dibujo del paso 7 y 8), la fuente puesta en el jack y
    los cables atornillados: jack + → COM, NO → cable rojo de la bomba y cable negro de la bomba → jack −."""
    x, y = 76.0, 12.0                                   # esquina del módulo en el diagrama (diagramas_armado.py)
    partes = [pintar(caja_img(x, x + 46, y, y + 27.5, 0, 1.6), '#1565C0'),
              pintar(caja_img(x + 4, x + 28, y + 1.5, y + 9, 1.6, 11), '#1E88E5'),
              pintar(caja_img(x + 18, x + 36, y + 11, y + 21, 1.6, 16.5), '#3B82F6')]
    tornillos = {}
    for k, n in enumerate(('NC', 'COM', 'NO')):
        c = W((x + 8 + k * 8, y + 5.2), 11.4)
        tornillos[n] = c
        partes.append(pintar(cil(2.0, 11, 11.5, c.x, c.y, 20), '#CBD5E1'))
    pines = [c for c in CIRCUITO['cables_mm'] if c['paso'] == 7]
    for c in pines:
        p = W(c['puntos'][0])
        partes.append(pintar(caja(2.5, 2.5, 2.5, p.x, p.y, 2.85), '#111827'))
        partes.append(pintar(barra((p.x, p.y, 1.6), (p.x, p.y, Z_HEADER), 0.35, 8), '#D1D5DB'))
    obj['rele'] = juntar(partes, 'rele')
    PUNTOS['rele'] = W((x + 27, y + 16), 17)
    # Jack hembra (bornera de 2 tornillos) con la boca hacia +x
    j = [pintar(caja_img(50, 68, 20, 30, 0, 9), '#2B2B2B')]
    jt = {}
    for signo, jx in (('-', 59), ('+', 65)):
        c = W((jx, 23), 9.6)
        jt[signo] = c
        j.append(pintar(cil(1.9, 9, 9.6, c.x, c.y, 20), '#CBD5E1'))
    obj['jack'] = juntar(j, 'jack')
    PUNTOS['jack'] = W((59, 25), 10)
    boca = W((50, 25), 4.5)
    obj['fuente'] = juntar([pintar(barra(boca, boca + Vector((14, 0, 0)), 3.2, 20), '#111827'),
                            pintar(barra(boca + Vector((14, 0, 0)), boca + Vector((20, 0, 0)), 2.0, 12), '#111827')], 'fuente')
    fin = boca + Vector((20, 0, 0))
    obj['fuente_cable'] = curva('fuente_cable', [fin, fin + Vector((8, -2, -1)), (fin.x + 10, 0, 1.5), (fin.x + 8, -32, 0),
                                                 (fin.x + 4, -60, -3.5), (fin.x, -170, -3.5)], 1.6, '#111827')
    PUNTOS['fuente'] = boca + Vector((10, 0, 6))
    # Cables atornillados (paso 8)
    rx, ry = REC
    bomba_mas, bomba_menos = Vector((rx - 5, ry - 2, 17.5)), Vector((rx + 1, ry - 2, 17.5))

    def largo(desde, hasta, dy):
        return [desde, desde + Vector((0, 0, 8)), Vector((desde.x - 6, -25 + dy, 6)), Vector((desde.x - 30, -25 + dy, 1.2)),
                Vector((LIQ_X, -25 + dy, 1.2)), Vector((rx + 20, -25 + dy, 1.2)), Vector((rx + dy * 2, ry - 44, 3)),
                Vector((rx + dy * 2, ry - 40, 66)), Vector((rx + dy * 2, ry - 30, 70)), hasta + Vector((0, -6, 14)), hasta]

    cables = [('#DC2626', [jt['+'], jt['+'] + Vector((0, 0, 9)), tornillos['COM'] + Vector((0, 0, 9)), tornillos['COM']]),
              ('#DC2626', largo(tornillos['NO'], bomba_mas, 0)),
              ('#1F2937', largo(jt['-'], bomba_menos, 3))]
    for i, (col, ruta) in enumerate(cables):
        obj[f'c8_{i}'] = curva(f'c8_{i}', [Vector(p) for p in ruta], 0.85, col)
    # Uniones torcidas y tapadas con cinta aislante, entre la torre del líquido y el recipiente
    for i, dy in enumerate((0, 3)):
        obj[f'cinta_{i}'] = pintar(barra((-150, -25 + dy, 1.4), (-138, -25 + dy, 1.4), 1.7, 12), '#334155')
    PUNTOS['cinta'] = Vector((-144, -24, 4))
    PUNTOS['bomba'] = Vector((rx, ry, 14))


def visible_entre(o, f0, f1):
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=1)
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=f0)
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=f1)


def servir_liquido(obj, f, efectos, lleno_antes=0.0):
    """Como el programa final: aviso grave, LED prendido y bomba 2 s; el agua cae por la manguera y sube en el vaso."""
    t = obj['boton_l_tapa']
    casa = Vector(t['casa'])
    llaves(t, 'location', [(f - 4, casa), (f - 2, casa - Vector((0, 0, 1.2))), (f + 6, casa - Vector((0, 0, 1.2))), (f + 9, casa)])
    m = bpy.data.materials['led']
    nodo = m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for cuadro, h in ((f - 1, '#B91C1C'), (f, '#FF5A5A'), (f + 59, '#FF5A5A'), (f + 60, '#B91C1C')):
        m.diffuse_color = (*srgb(h), 1)
        m.keyframe_insert('diffuse_color', frame=cuadro)
        nodo.default_value = (*srgb(h), 1)
        nodo.keyframe_insert('default_value', frame=cuadro)
    for cuadro in range(f, f + 60):
        efectos.setdefault(cuadro, {})['led'] = True
    for cuadro in range(f, f + 9):
        efectos.setdefault(cuadro, {})['bip'] = True
    visible_entre(obj['chorro'], f + 4, f + 63)
    a = obj['agua_vaso']
    a.hide_render = False
    llaves(a, 'scale', [(f + 8, (1, 1, max(0.03, lleno_antes))), (f + 64, (1, 1, min(1.0, lleno_antes + 0.5)))])


# ---------------- escena ----------------
def preparar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    P = leer_piezas(GENERADOR)
    obj = {}
    obj['torre'] = pintar(pieza(P['torre_cereal']), '#F59E0B')
    emb = pieza(P['embudo'])
    mover(emb, Matrix.Translation((0, 55, 125)))
    obj['embudo'] = pintar(emb, '#9CA3AF')
    cuerpo, eje, x0 = servo()
    obj['servo'] = pintar(cuerpo, '#1D4ED8')
    obj['servo_eje'] = pintar(eje, '#F8FAFC')
    obj['brazo'] = pintar(brazo(), '#F8FAFC')
    obj['compuerta'] = pintar(compuerta(P['compuerta']), '#FACC15')
    obj['tornillo'] = pintar(tornillo(), '#94A3B8')
    obj['botella'] = pintar(botella(), '#93C5FD')
    obj['plato'] = pintar(plato(), '#DC2626')
    for n in ('servo', 'servo_eje', 'brazo', 'compuerta', 'tornillo'):
        con_origen(obj[n], (EJE[0], EJE[1], 0))
    for n in ('torre', 'embudo', 'botella', 'plato'):
        con_origen(obj[n], (0, 55, 0))

    # Base: cartón grueso o tabla, con 4 gotas de silicona donde va el pie de la torre
    obj['tabla'] = pintar(caja_de(-250 if DOBLE else -80, 292, -35, 152, -5, 0), '#D6B88A')
    for k, (x, y) in enumerate(((-38, 15), (38, 15), (38, 95), (-38, 95))):
        g = pintar(bola(7, (x, y, 0), (1, 1, 0.45)), '#F8FAFC')
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        obj[f'gota_base_{k}'] = g

    # Cable del servo, ya montado: baja por el costado, pasa por detrás de la torre y llega a su conector
    camino = [(x0, 55, FONDO + 4.5), (x0 - 4.5, 55, FONDO + 3), (-44.5, 55, 40), (-44.5, 52, 9), (-44.5, 30, 5.6),
              (-46, 10, 5.4), (-56, 4, 2.2), (-58, -10, 1.4), (-40, -16, 1.4), (20, -16, 1.4), (48, -16, 1.4)]
    hilos = cable_triple('cable_servo', camino)
    con = pintar(conector_hembra((52, -16, 1.4)), '#111827')
    for i, h in enumerate(hilos + [con]):
        nombre = f'cable_servo_{i}' if i < 3 else 'cable_servo_conector'
        obj[nombre] = h
        hijo(h, obj['servo'])
    # Brazo pegado: dos gotas de silicona a los lados del brazo, en el borde del encastre (van con el brazo)
    for k, dy in enumerate((-3.0, 3.0)):
        g = pintar(bola(1.7, (-8.5, 55 + dy, 93.6), (1.6, 1, 0.9)), '#F8FAFC')
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        obj[f'gota_brazo_{k}'] = g
        hijo(g, obj['brazo'])

    # Electrónica
    obj['arduino'] = arduino()
    obj['protoboard'] = protoboard()
    comp = componentes()
    for k in ('led', 'led_patas', 'resistencia', 'buzzer', *BOTONES, *(b + '_tapa' for b in BOTONES)):
        obj[k] = comp[k]
    PUNTOS.update({'led': comp['led_punto'], 'buzzer': comp['buzzer_punto']})
    PUNTOS.update({b: comp[b + '_punto'] for b in BOTONES})
    for i, c in enumerate(cables_del_circuito()):
        obj[f'circ_{i}'] = c

    # Los tres cables del servo a la placa: naranja → D9, rojo → fila + de abajo (Z4), café → fila − de abajo (Y5)
    salida = {'#78350F': Vector((56, -17.25, 1.4)), '#DC2626': Vector((56, -16, 1.4)), '#F97316': Vector((56, -14.75, 1.4))}
    z4, y5, d9 = hoyo('Z4') + Vector((0, 0, 12)), hoyo('Y5') + Vector((0, 0, 12)), pin_ard(D9) + Vector((0, 0, 12))
    hueco = (OX - CIRCUITO['bb']['caja'][0] + OX - CIRCUITO['ard']['caja'][0] - CIRCUITO['ard']['caja'][2]) / 2   # entre la protoboard y el Arduino
    alto_d9 = 28 if DOBLE else 10                 # en el doble pasa por encima del módulo relé
    rutas = {'#F97316': [salida['#F97316'] + Vector((12, 0, 0)), Vector((100, -12, 4)), Vector((d9.x - 6, 20, alto_d9)),
                         Vector((d9.x, 58, 22 + alto_d9 - 10)), d9 + Vector((0, 0, 5)), d9],
             '#DC2626': [salida['#DC2626'] + Vector((12, 0, 0)), Vector((hueco - 8, -16, 3)), Vector((hueco - 0.8, -6, 5)),
                         Vector((hueco - 0.8, 60, 9)), Vector((hueco - 0.8, 126, 10)), Vector((z4.x, 127, 18)), z4 + Vector((0, 0, 4)), z4],
             '#78350F': [salida['#78350F'] + Vector((12, 0, 0)), Vector((hueco - 6, -18, 3)), Vector((hueco + 0.8, -6, 5)),
                         Vector((hueco + 0.8, 60, 9)), Vector((hueco + 0.8, 129, 10)), Vector((y5.x, 128, 19)), y5 + Vector((0, 0, 4)), y5]}
    for i, (col, ruta) in enumerate(rutas.items()):
        obj[f'salto_{i}'] = curva(f'salto_{i}', ruta, 0.85, col)
        obj[f'salto_{i}_a'] = puntera(salida[col], vertical=False, hacia=(1, 0, 0))
        obj[f'salto_{i}_b'] = puntera(ruta[-1] - Vector((0, 0, 12)))

    # Servo suelto sobre la base (para dejarlo en 0°): su cable corto, el conector y tres cables al Arduino
    # (el servo se para girado 180° con su eje en SERVO_SUELTO: su cable sale hacia +x, hacia el Arduino)
    sal = Vector((SERVO_SUELTO[0] + (EJE[0] - x0), SERVO_SUELTO[1], 4.5))
    camino = [sal, sal + Vector((4.5, 0, -2)), sal + Vector((11, 0, -3.1)), sal + Vector((15, 0, -3.1))]
    for i, h in enumerate(cable_triple('suelto_hilos', camino, colores=('#F97316', '#DC2626', '#78350F'))):
        obj[f'suelto_hilo_{i}'] = h
    cx, cy = sal.x + 19, sal.y
    obj['suelto_conector'] = pintar(conector_hembra((cx, cy, 1.4)), '#111827')
    bocas = {'#F97316': Vector((cx + 4, cy - 1.25, 1.4)), '#DC2626': Vector((cx + 4, cy, 1.4)), '#78350F': Vector((cx + 4, cy + 1.25, 1.4))}
    destinos = {'#F97316': pin_ard(D9), '#DC2626': pin_ard(V5), '#78350F': pin_ard(GND)}
    for i, col in enumerate(('#F97316', '#DC2626', '#78350F')):
        a = bocas[col] + Vector((12, 0, 0))
        b = destinos[col] + Vector((0, 0, 12))
        alto = 30 if col == '#F97316' else 12
        obj[f'suelto_salto_{i}'] = curva(f'suelto_salto_{i}', ruta_arco(a, (1, 0, 0.3), b, alto), 0.85, col)
        obj[f'suelto_salto_{i}_a'] = puntera(bocas[col], vertical=False, hacia=(1, 0, 0))
        obj[f'suelto_salto_{i}_b'] = puntera(destinos[col])
    PUNTOS['suelto_d9'], PUNTOS['suelto_5v'], PUNTOS['suelto_gnd'] = pin_ard(D9, 24), pin_ard(V5, 24), pin_ard(GND, 24)
    PUNTOS['servo_suelto'] = Vector((SERVO_SUELTO[0] + 5, SERVO_SUELTO[1], 24))

    # USB: la ficha en el Arduino y el cable que sale por detrás
    xa = OX - CIRCUITO['ard']['caja'][0]                  # borde del Arduino del lado del USB (hacia +x)
    yu = CIRCUITO['ard']['caja'][1] + OY + 15.5
    obj['usb_ficha'] = juntar([pintar(caja_de(xa + 1, xa + 21, yu - 6, yu + 6, Z_ARD + 0.5, Z_ARD + 10.5), '#1F2937'),
                               pintar(caja_de(xa - 6, xa + 1, yu - 4.5, yu + 4.5, Z_ARD + 1.5, Z_ARD + 9.5), '#CBD5E1')], 'usb_ficha')
    obj['usb_cable'] = curva('usb_cable', [(xa + 21, yu, Z_ARD + 5.5), (xa + 32, yu - 4, 6), (xa + 34, 40, 2.4),
                                           (xa + 30, -20, 2.4), (xa + 28, -38, 0), (xa + 26, -60, -3.5), (xa + 20, -170, -3.5)], 2.2, '#475569')
    PUNTOS['usb'] = Vector((xa + 12, yu, Z_ARD + 11))

    if DOBLE:
        lado_liquido(obj, P)
        rele_jack_y_bomba(obj)

    # Herramientas
    obj['pistola'] = pistola_silicona()
    obj['destornillador'] = destornillador()

    # Comida: croquetas que caen de la salida al plato (dos porciones)
    rnd = random.Random(7)
    for k in range(64):
        c = pintar(bola(3.4, (0, 0, 0), (1, 1, 0.62), 12), '#92400E' if k % 3 else '#B45309')
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        c.rotation_euler = (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 6.3))
        r = 24 * math.sqrt(rnd.random())
        a = rnd.uniform(0, 2 * math.pi)
        alto = 9.6 + max(0.0, 9 - r * 0.42) * (0.35 + 0.65 * k / 64) + rnd.uniform(0, 1.2)
        c['fin'] = (r * math.cos(a), 62 + r * math.sin(a), alto)
        c['inicio'] = (rnd.uniform(-5, 5), 55 + rnd.uniform(-5, 5), 97)
        c.location = c['fin']
        obj[f'croqueta_{k}'] = c

    for o in obj.values():
        if o.type == 'MESH' and not o.name.startswith(('pistola', 'croqueta', 'gota')):
            for p in o.data.polygons:
                p.use_smooth = False
        o['casa'] = tuple(o.location)
        o['giro'] = tuple(o.rotation_euler)

    # Mesa
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 55, -5.01))
    pintar(bpy.context.object, '#F1F5F9')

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
    esc.render.resolution_x, esc.render.resolution_y = (960, 540) if PRUEBA else (1280, 720) if HD720 else (1920, 1080)
    esc.render.fps = FPS
    esc.render.image_settings.file_format = 'PNG'
    bpy.ops.object.camera_add(location=(0, 0, 0))
    cam = bpy.context.object
    cam.data.lens = 50
    cam.data.clip_start, cam.data.clip_end = 1, 8000
    esc.camera = cam
    bpy.ops.object.empty_add(location=(0, 55, 90))
    objetivo = bpy.context.object
    objetivo.name = 'objetivo'
    c = cam.constraints.new('TRACK_TO')
    c.target, c.track_axis, c.up_axis = objetivo, 'TRACK_NEGATIVE_Z', 'UP_Y'
    return obj, cam


PUNTOS = {}
SERVO_SUELTO = (100.0, 142.0)       # dónde se para el servo para dejarlo en 0° (delante de la protoboard)
ARD_C = W((CIRCUITO['ard']['caja'][0] + CIRCUITO['ard']['caja'][2] / 2, CIRCUITO['ard']['caja'][1] + CIRCUITO['ard']['caja'][3] / 2), 5)
BB_C = W((CIRCUITO['bb']['caja'][0] + CIRCUITO['bb']['caja'][2] / 2, CIRCUITO['bb']['caja'][1] + CIRCUITO['bb']['caja'][3] / 2), 9)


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
    """Un cable que se va tendiendo de una punta a la otra."""
    o.data.bevel_factor_end = 0.0
    o.data.keyframe_insert('bevel_factor_end', frame=f0)
    o.data.bevel_factor_end = 1.0
    o.data.keyframe_insert('bevel_factor_end', frame=f1)


def gota(o, f0, f1):
    llaves(o, 'scale', [(f0, (0.01, 0.01, 0.01)), (f1, (1, 1, 1))])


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


def servir(obj, f, croquetas, efectos):
    """Como el programa final: suena el buzzer 0,3 s, se prende el LED y la compuerta se abre 1 s (70°)."""
    for n in ('brazo', 'compuerta', 'tornillo'):
        llaves(obj[n], 'rotation_euler', [(f, (0, 0, 0)), (f + 4, (0, 0, math.radians(70))),
                                          (f + 32, (0, 0, math.radians(70))), (f + 36, (0, 0, 0))])
    llaves(obj['boton_tapa'], 'location', [(f - 4, obj['boton_tapa']['casa']),
                                           (f - 2, Vector(obj['boton_tapa']['casa']) - Vector((0, 0, 1.2))),
                                           (f + 6, Vector(obj['boton_tapa']['casa']) - Vector((0, 0, 1.2))),
                                           (f + 9, obj['boton_tapa']['casa'])])
    m = bpy.data.materials['led']
    nodo = m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for cuadro, h in ((f - 1, '#B91C1C'), (f, '#FF5A5A'), (f + 33, '#FF5A5A'), (f + 34, '#B91C1C')):
        m.diffuse_color = (*srgb(h), 1)
        m.keyframe_insert('diffuse_color', frame=cuadro)
        nodo.default_value = (*srgb(h), 1)
        nodo.keyframe_insert('default_value', frame=cuadro)
    for cuadro in range(f, f + 34):
        efectos.setdefault(cuadro, {})['led'] = True
    for cuadro in range(f, f + 9):
        efectos.setdefault(cuadro, {})['bip'] = True
    # Croquetas: salen mientras la compuerta está abierta y caen al plato
    for i, c in enumerate(croquetas):
        fs = f + 3 + i * 1.1
        fe = fs + 9
        ini, fin = Vector(c['inicio']), Vector(c['fin'])
        aparece(c, int(fs))
        for cuadro in range(int(fs), int(fe) + 2):
            s = min(1.0, max(0.0, (cuadro - fs) / (fe - fs)))
            p = ini.lerp(fin, s)
            p.z = ini.z + (fin.z - ini.z) * s * s
            c.location = p
            c.keyframe_insert('location', frame=cuadro)


VISTA = ((-150, 300, 175), (-8, 55, 95))
CERCA = ((-95, 175, 120), (-15, 55, 95))
MECANISMO = ['torre', 'servo', 'servo_eje', 'cable_servo_0', 'cable_servo_1', 'cable_servo_2', 'cable_servo_conector',
             'embudo', 'brazo', 'compuerta', 'gota_brazo_0', 'gota_brazo_1', 'tornillo', 'botella', 'plato']
MESA = ['tabla', 'gota_base_0', 'gota_base_1', 'gota_base_2', 'gota_base_3', 'arduino', 'protoboard']


def toma(nombre, obj, cam):
    """Configura la toma: qué se ve, cómo se mueve y los planos de cámara. Devuelve (cuadros, etiquetas, efectos, planos)."""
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
    m = bpy.data.materials['led']
    m.diffuse_color = (*srgb('#B91C1C'), 1)
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#B91C1C'), 1)
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    bpy.data.objects['objetivo'].animation_data_clear()

    def ver(*nombres):
        for n in nombres:
            for k in ([n] if n in obj else [k for k in obj if k.startswith(n)]):
                obj[k].hide_render = False

    circuito = [k for k in obj if k.startswith(('circ_', 'salto_', 'c8_', 'cinta_'))] + ['led', 'led_patas', 'resistencia', 'buzzer']
    circuito += [*BOTONES, *(b + '_tapa' for b in BOTONES)] + (['rele', 'jack', 'fuente', 'fuente_cable'] if DOBLE else [])
    liquido = ['torre_liq', 'gota_liq', 'recipiente', 'agua_rec', 'bomba', 'manguera', 'vaso'] if DOBLE else []
    croquetas = [obj[f'croqueta_{k}'] for k in range(64)]
    etiquetas, efectos, pl = {}, {}, []
    E = lambda texto, punto, f0=1, f1=99999: etiquetas.__setitem__(texto, (tuple(punto), f0, f1))

    if nombre == 'piezas':
        seg = 6
        ver('torre', 'embudo', 'compuerta')
        for n, d in (('torre', (-70, 0, 0)), ('embudo', (75, 0, -100)), ('compuerta', (150, 40, -94))):
            obj[n].location = Vector(obj[n]['casa']) + Vector(d) - Vector((0, 0, 5))
        pl = [(1, 100, (60, 440, 250), (30, 55, 55), (25, 455, 260), (30, 55, 55), 40),
              (101, 180, (230, 260, 60), (100, 70, 10), (215, 250, 70), (100, 70, 10), 45)]
        E('Torre', (-70, 5, 115)); E('Embudo', (75, 55, 35)); E('Compuerta', (147, 95, 0))
        if DOBLE:
            seg = 7
            ver('torre_liq')
            obj['torre_liq'].location = Vector(obj['torre_liq']['casa']) + Vector((-95, 0, -5))
            pl = [(1, 110, (-10, 520, 270), (-15, 55, 50), (-40, 530, 280), (-15, 55, 50), 36),
                  (111, 210, (230, 260, 60), (100, 70, 10), (215, 250, 70), (100, 70, 10), 45)]
            E('Torre del cereal', (-70, 5, 115)); E('Torre del líquido', (-190, 5, 90), 1, 110)
            del etiquetas['Torre']
    elif nombre == 'base':
        seg = 9
        ver('tabla', 'gota_base', 'torre', 'pistola')
        gotas = [obj[f'gota_base_{k}'] for k in range(4)]
        p = obj['pistola']
        lejos = Vector((420, 520, 380))
        sobre = [Vector(g['casa']) + Vector((0, 0, 3)) for g in gotas]
        tiempos = [(15, 40), (55, 75), (90, 110), (125, 145)]
        claves = [(1, lejos)]
        for (fa, fb), s in zip(tiempos, sobre):
            claves += [(fa, s + Vector((0, 0, 14))), (fa + 6, s), (fb, s), (fb + 6, s + Vector((0, 0, 14)))]
            gota(gotas[tiempos.index((fa, fb))], fa + 6, fb)
        claves += [(185, lejos)]
        llaves(p, 'location', claves)
        p.rotation_euler = (0, math.radians(38), math.radians(-35))
        aparece(obj['torre'], 190)
        tramo(obj['torre'], [(0, 0, 140), (0, 0, 140), (0, 0, 0)], 190, 240)
        pl = [(1, 70, (240, 430, 260), (0, 60, 0), (225, 420, 250), (0, 60, 0), 34),
              (71, 160, (95, 215, 55), (38, 95, 4), (80, 210, 50), (30, 95, 4), 48),
              (161, 270, (-280, 400, 230), (0, 55, 45), (-260, 390, 220), (0, 55, 45), 34)]
        E('Base: tabla o cartón grueso', (200, 20, 0), 1, 70)
        E('Silicona', (38, 95, 2), 100, 160)
        E('Pie de la torre', (40, 110, 4), 230, 270)
    elif nombre == 'componentes':
        seg = 7
        ver('tabla', 'gota_base', 'torre', 'arduino', 'protoboard')
        tramo(obj['arduino'], [(0, 160, 70), (0, 0, 25), (0, 0, 0)], 15, 70)
        tramo(obj['protoboard'], [(0, 160, 70), (0, 0, 25), (0, 0, 0)], 60, 115)
        pl = [(1, 130, (170, 450, 330), (115, 75, 0), (160, 440, 320), (115, 75, 0), 33),
              (131, 210, (200, 300, 100), (150, 95, 5), (188, 295, 95), (148, 95, 5), 38)]
        E('Arduino UNO', ARD_C, 75); E('Protoboard', BB_C, 120); E('Torre', (-30, 5, 130), 1, 130)
    elif nombre == 'servo_cero':
        seg = 9
        ver('tabla', 'gota_base', 'torre', 'arduino', 'protoboard', 'servo', 'servo_eje', 'suelto_', 'usb_')
        for n in ('servo', 'servo_eje'):
            obj[n].location = (SERVO_SUELTO[0], SERVO_SUELTO[1], -FONDO)
            obj[n].rotation_euler = (0, 0, math.pi)
        for n in ('cable_servo_0', 'cable_servo_1', 'cable_servo_2', 'cable_servo_conector'):
            obj[n].hide_render = True
        for i, (fa, fb) in enumerate(((20, 60), (70, 110), (120, 160))):
            crecer(obj[f'suelto_salto_{i}'], fa, fb)
            aparece(obj[f'suelto_salto_{i}_b'], fb)
        for n in ('usb_ficha', 'usb_cable'):
            aparece(obj[n], 175)
        tramo(obj['usb_ficha'], [(-25, 0, 0), (0, 0, 0)], 175, 195)
        tramo(obj['usb_cable'], [(-25, 0, 0), (0, 0, 0)], 175, 195)
        pl = [(1, 112, (110, 265, 125), (165, 105, 8), (118, 260, 120), (168, 102, 8), 36),
              (113, 168, (245, 225, 80), (188, 116, 12), (240, 220, 80), (188, 116, 12), 40),
              (169, 270, (260, 350, 215), (160, 95, 5), (250, 340, 205), (160, 95, 5), 33)]
        E('D9', PUNTOS['suelto_d9'], 60, 112); E('5V', PUNTOS['suelto_5v'], 110, 168); E('GND', PUNTOS['suelto_gnd'], 160, 168)
        E('Servo', PUNTOS['servo_suelto'], 169); E('Cable USB', PUNTOS['usb'], 195)
    elif nombre == 'servo':
        seg = 10
        ver('tabla', 'gota_base', 'torre', 'arduino', 'protoboard', 'servo', 'servo_eje', 'cable_servo_')
        for n in ('servo', 'servo_eje'):
            tramo(obj[n], [(0, 110, 22), (0, 0, 22), (0, 0, 0)], 20, 150)
        for n in ('cable_servo_0', 'cable_servo_1', 'cable_servo_2', 'cable_servo_conector'):
            aparece(obj[n], 150)                  # el cable se ve cuando el servo ya está en su lugar
        pl = [(1, 100, (-230, 330, 230), (-20, 55, 75), (-215, 320, 220), (-20, 55, 78), 38),
              (101, 170, CERCA[0], CERCA[1], (-88, 165, 116), (-15, 55, 92), 45),
              (171, 230, (-135, 145, 72), (-27, 55, 78), (-128, 150, 70), (-27, 55, 78), 50),
              (231, 300, (170, -260, 170), (0, 0, 15), (150, -265, 160), (0, 0, 15), 34)]
        E('Servo', (-33, 55, 82), 101, 170); E('Repisa del servo', (-40, 64, 79), 101, 170)
        E('Pestañas sobre la repisa', (-43, 55, 81.5), 171, 230); E('Cable del servo', (10, -16, 2), 231)
    elif nombre == 'embudo':
        seg = 6
        ver(*MESA, 'torre', 'servo', 'servo_eje', 'cable_servo_', 'embudo')
        tramo(obj['embudo'], [(0, 0, 90), (0, 0, 0)], 15, 100)
        pl = [(1, 110, VISTA[0], VISTA[1], (-140, 290, 170), VISTA[1], 42),
              (111, 180, (70, 170, 240), (0, 55, 150), (60, 160, 235), (0, 55, 150), 45)]
        E('Embudo', (30, 55, 140), 100); E('Tapa del embudo', (-30, 30, 152), 111)
    elif nombre == 'brazo':
        seg = 6
        ver(*MESA, 'torre', 'servo', 'servo_eje', 'cable_servo_', 'embudo', 'brazo', 'compuerta')
        aparte = (0, 95, 30)
        obj['compuerta'].location = Vector(obj['compuerta']['casa']) + Vector(aparte)
        tramo(obj['brazo'], [(0, 95, 2), (0, 95, 30)], 20, 110)
        pl = [(1, 115, (-95, 225, 150), (-15, 150, 122), (-88, 218, 145), (-15, 150, 122), 55),
              (116, 180, (40, 215, 105), (-14, 150, 122), (36, 210, 106), (-14, 150, 122), 60)]
        E('Compuerta, boca abajo', (0, 150, 132), 1, 115); E('Brazo de un lado', (-12, 147, 121))
    elif nombre == 'pegar':
        seg = 7
        ver(*MESA, 'torre', 'servo', 'servo_eje', 'cable_servo_', 'embudo', 'brazo', 'compuerta', 'gota_brazo', 'pistola')
        for n in ('brazo', 'compuerta'):              # volteada sobre la mesa, con el brazo hacia arriba
            obj[n].rotation_euler = (math.pi, 0, 0)
            obj[n].location = Vector(obj[n]['casa']) + Vector((0, 150, ARRIBA_PALETA - 5))
        bpy.context.view_layer.update()
        gotas = [obj['gota_brazo_0'], obj['gota_brazo_1']]
        donde = [g.matrix_world.translation.copy() for g in gotas]
        for g, (fa, fb) in zip(gotas, ((48, 66), (120, 138))):
            gota(g, fa, fb)
        p = obj['pistola']
        lejos = Vector((120, 330, 150))
        llaves(p, 'location', [(1, lejos), (30, donde[0] + Vector((0, 0, 12))), (44, donde[0] + Vector((0, 0, 2.5))),
                               (66, donde[0] + Vector((0, 0, 2.5))), (80, donde[0] + Vector((0, 0, 16))),
                               (104, donde[1] + Vector((0, 0, 16))), (116, donde[1] + Vector((0, 0, 2.5))),
                               (138, donde[1] + Vector((0, 0, 2.5))), (150, donde[1] + Vector((0, 0, 14))), (190, lejos)])
        p.rotation_euler = (0, math.radians(40), math.radians(125))
        pl = [(1, 95, (-110, 330, 110), (-12, 205, 2), (-100, 320, 105), (-12, 205, 2), 46),
              (96, 210, (50, 270, 75), (-10, 205, 3), (44, 262, 72), (-10, 205, 3), 52)]
        E('Silicona a los lados del brazo', tuple(donde[0]), 60, 95)
        E('Silicona', tuple(donde[1]), 135)
    elif nombre == 'compuerta':
        seg = 7
        ver(*MESA, 'torre', 'servo', 'servo_eje', 'cable_servo_', 'embudo', 'brazo', 'compuerta', 'gota_brazo')
        for n in ('brazo', 'compuerta'):
            tramo(obj[n], [(0, 95, 30), (0, 30, 6), (0, 0, 3), (0, 0, 0)], 15, 125)
        pl = [(1, 125, CERCA[0], CERCA[1], (-90, 170, 118), CERCA[1], 45),
              (126, 210, (-25, 165, 62), (-8, 55, 97), (-30, 162, 64), (-8, 55, 97), 44)]
        E('Salida del embudo', (0, 55, 101), 120); E('Compuerta tapando la salida', (-5, 70, 99), 120)
    elif nombre == 'tornillo':
        seg = 6
        ver(*MESA, 'torre', 'servo', 'servo_eje', 'cable_servo_', 'embudo', 'brazo', 'compuerta', 'gota_brazo', 'tornillo', 'destornillador')
        t, dz = obj['tornillo'], obj['destornillador']
        tramo(t, [(0, 0, 25), (0, 0, 0)], 15, 110)
        llaves(t, 'rotation_euler', [(15, (0, 0, 0)), (110, (0, 0, math.radians(-1080)))])
        cabeza = Vector((EJE[0], EJE[1], ARRIBA_PALETA + 1.6))
        dz['casa'] = tuple(cabeza)
        tramo(dz, [(0, 0, 25), (0, 0, 0)], 15, 110)
        llaves(dz, 'rotation_euler', [(15, (0, 0, 0)), (110, (0, 0, math.radians(-1080)))])
        llaves(dz, 'location', [(118, cabeza), (150, cabeza + Vector((0, 0, 140)))])
        pl = [(1, 100, (-70, 130, 135), (-20, 55, 98), (-74, 128, 138), (-20, 55, 99), 52),
              (101, 180, (40, 140, 150), (-22, 55, 100), (32, 136, 146), (-22, 55, 100), 58)]
        E('Tornillo pequeño', (-22, 55, 101), 120)
    elif nombre == 'botella':
        seg = 6.5
        ver(*MESA, *MECANISMO)
        obj['plato'].hide_render = True
        tramo(obj['botella'], [(0, 0, 160), (0, 0, 0)], 15, 120)
        pl = [(1, 120, (-300, 560, 330), (0, 55, 175), (-290, 545, 320), (0, 55, 175), 40),
              (121, 195, (-115, 210, 205), (0, 55, 160), (-108, 205, 200), (0, 55, 160), 48)]
        E('Botella boca abajo', (35, 55, 260), 1, 120); E('Cuello en el embudo', (14, 60, 162), 121)
    elif nombre == 'plato':
        seg = 5
        ver(*MESA, *MECANISMO)
        tramo(obj['plato'], [(0, 140, 0), (0, 0, 0)], 15, 85)
        pl = [(1, 90, VISTA[0], VISTA[1], (-140, 292, 168), VISTA[1], 42),
              (91, 150, (-70, 215, 45), (0, 62, 15), (-64, 210, 44), (0, 62, 15), 44)]
        E('Plato', (35, 62, 15), 60)
    elif nombre == 'liquido':
        seg = 17
        ver(*MESA, *MECANISMO, *liquido, 'pistola', 'plato')
        p = obj['pistola']
        gotas = [obj[f'gota_liq_{k}'] for k in range(4)]
        lejos = Vector((-420, 520, 380))
        claves = [(1, lejos)]
        for k, g in enumerate(gotas):
            fa = 20 + k * 24
            s0 = Vector(g['casa']) + Vector((0, 0, 3))
            claves += [(fa, s0 + Vector((0, 0, 14))), (fa + 5, s0), (fa + 14, s0), (fa + 19, s0 + Vector((0, 0, 14)))]
            gota(g, fa + 5, fa + 14)
        claves += [(130, lejos)]
        llaves(p, 'location', claves)
        p.rotation_euler = (0, math.radians(38), math.radians(-35))
        aparece(obj['torre_liq'], 120)
        tramo(obj['torre_liq'], [(0, 0, 150), (0, 0, 150), (0, 0, 0)], 120, 165)
        aparece(obj['recipiente'], 170)
        tramo(obj['recipiente'], [(-120, 0, 0), (0, 0, 0)], 170, 200)
        aparece(obj['agua_rec'], 205)
        llaves(obj['agua_rec'], 'scale', [(205, (1, 1, 0.03)), (245, (1, 1, 1))])
        aparece(obj['bomba'], 250)
        tramo(obj['bomba'], [(0, 0, 110), (0, 0, 40), (0, 0, 0)], 250, 300)
        crecer(obj['manguera'], 310, 390)
        aparece(obj['vaso'], 400)
        tramo(obj['vaso'], [(0, 160, 0), (0, 0, 0)], 400, 440)
        aparece(obj['plato'], 445)
        tramo(obj['plato'], [(0, 150, 0), (0, 0, 0)], 445, 485)
        pl = [(1, 120, (-280, 330, 230), (-95, 55, 10), (-262, 320, 222), (-95, 55, 10), 40),
              (121, 170, (-330, 420, 290), (-110, 55, 50), (-320, 410, 280), (-110, 55, 50), 34),
              (171, 305, (-275, 215, 205), (-192, 62, 18), (-268, 208, 200), (-192, 62, 18), 40),
              (306, 395, (-40, 330, 230), (-145, 60, 75), (-50, 320, 225), (-140, 60, 75), 32),
              (396, 510, (-15, 300, 125), (-50, 66, 30), (-25, 292, 120), (-50, 66, 30), 36)]
        E('Silicona', tuple(Vector(gotas[2]['casa']) + Vector((0, 0, 2))), 40, 120)
        E('Torre del líquido', (LIQ_X - 20, 5, 100), 150, 170)
        E('Recipiente con agua', (REC[0] - 30, REC[1] + 25, 45), 205, 305)
        E('Bomba sumergida', PUNTOS['bomba'], 290, 305)
        E('Manguera', (HOYO_MANGUERA[0] - 30, HOYO_MANGUERA[1], 136), 375, 395)
        E('Vaso', PUNTOS['vaso'], 440); E('Plato', (25, 70, 18), 485)
    elif nombre == 'armado':
        seg = 8
        ver(*MESA, *MECANISMO, *liquido, 'plato')
        if DOBLE:
            orbita(cam, 1, seg * FPS, (20, 55, 0), 640, 360, -118, -58, 27, hacia=(10, 55, 80))
            E('Torre del líquido', (LIQ_X, 8, 110)); E('Vaso', PUNTOS['vaso']); E('Recipiente', (REC[0], REC[1] + 30, 55))
        else:
            orbita(cam, 1, seg * FPS, (95, 55, 0), 540, 330, -122, -55, 27, hacia=(95, 55, 85))
        E('Botella', (0, 55, 260)); E('Embudo', (30, 55, 140)); E('Compuerta', (-5, 70, 98)); E('Servo', (-33, 50, 75))
        E('Plato', (25, 70, 18)); E('Arduino UNO', ARD_C); E('Protoboard', BB_C)
    elif nombre == 'circuito':
        seg = 8
        ver(*MESA, *MECANISMO, *circuito)
        ver(*liquido, 'plato')
        orbita(cam, 1, 150, (150, 92, 0), 340, 240, -118, -62, 32, hacia=(135, 75, 15))
        pl = [(151, 240, (150, 225, 235), (150, 92, 5), (146, 218, 228), (150, 92, 5), 36)]
        E('LED', PUNTOS['led']); E('Buzzer', PUNTOS['buzzer'])
        E('Resistencia 220 Ω', tuple(hoyo('C11') + Vector((0, 0, 5))), 151)
        if DOBLE:
            seg = 13
            E('Botón C', PUNTOS['boton'], 151); E('Botón L', PUNTOS['boton_l'], 151)
            pl += [(241, 320, (300, 210, 150), (225, 30, 6), (292, 200, 146), (222, 30, 6), 40),
                   (321, 390, (-20, 120, 260), (-150, 0, 20), (-30, 110, 250), (-160, 10, 20), 30)]
            E('Módulo relé', PUNTOS['rele'], 241, 320); E('Jack y fuente 5 V', PUNTOS['jack'], 241, 320)
            E('Cables de la bomba', PUNTOS['cinta'], 321); E('Bomba', PUNTOS['bomba'], 321)
        else:
            E('Botón', PUNTOS['boton'])
            E('Cables del servo', (100, -16, 4), 1, 150)
    elif nombre in ('probar', 'final'):
        seg = 10 if nombre == 'probar' else 8
        ver(*MESA, *MECANISMO, *circuito, *liquido, 'usb_')
        if DOBLE and nombre == 'probar':
            seg = 12
            for c in croquetas:
                c.hide_render = True
            servir(obj, 32, croquetas[:30], efectos)
            servir_liquido(obj, 150, efectos)
            pl = [(1, 110, (-70, 255, 100), (0, 60, 64), (-74, 250, 98), (0, 60, 63), 28),
                  (111, 160, (200, 300, 150), (130, 80, 10), (195, 296, 148), (130, 80, 10), 34),
                  (161, 265, (-30, 230, 115), (LIQ_X, 70, 55), (-36, 226, 112), (LIQ_X, 70, 52), 36),
                  (266, 360, (-40, 330, 175), (-50, 66, 35), (-50, 322, 170), (-50, 66, 35), 33)]
            E('Compuerta', (-5, 70, 98), 1, 110); E('Botón L', PUNTOS['boton_l'], 111, 160); E('LED', PUNTOS['led'], 111, 160)
            E('Agua al vaso', PUNTOS['vaso'], 175, 265); E('Comida', (5, 62, 18), 266); E('Agua', PUNTOS['vaso'], 266)
        elif DOBLE:
            for c in croquetas[:60]:
                c.hide_render = False
            obj['agua_vaso'].hide_render = False
            obj['agua_vaso'].scale = (1, 1, 0.5)
            orbita(cam, 1, seg * FPS, (20, 60, 0), 600, 320, -122, -56, 27, hacia=(10, 60, 65))
        elif nombre == 'probar':
            for c in croquetas:
                c.hide_render = True
            servir(obj, 32, croquetas[:30], efectos)
            servir(obj, 128, croquetas[30:60], efectos)
            pl = [(1, 95, (260, 410, 240), (85, 80, 35), (252, 400, 232), (85, 80, 35), 30),
                  (96, 200, (-70, 255, 100), (0, 60, 64), (-74, 250, 98), (0, 60, 63), 28),
                  (201, 300, (115, 255, 120), (25, 70, 18), (105, 250, 112), (25, 70, 16), 40)]
            E('Botón', PUNTOS['boton'], 1, 95); E('LED', PUNTOS['led'], 1, 95); E('Compuerta', (-5, 70, 98), 96, 200)
            E('Comida', (5, 62, 18), 201)
        else:
            for c in croquetas[:60]:
                c.hide_render = False
            orbita(cam, 1, seg * FPS, (95, 60, 0), 470, 280, -125, -58, 27, hacia=(95, 60, 70))
    else:
        raise SystemExit('Toma desconocida: ' + nombre)
    if pl:
        planos(cam, pl)
    return round(seg * FPS), etiquetas, efectos, pl


TOMAS = ['piezas', 'base', 'componentes', 'servo_cero', 'servo', 'embudo', 'brazo', 'pegar', 'compuerta', 'tornillo',
         'botella', 'liquido' if DOBLE else 'plato', 'armado', 'circuito', 'probar', 'final']

obj, cam = preparar()
esc = bpy.context.scene
for nombre in TOMAS_PEDIDAS or TOMAS:
    cuadros, etiquetas, efectos, pl = toma(nombre, obj, cam)
    esc.frame_start = 1
    esc.frame_end = cuadros
    carpeta = os.path.join(SALIDA, nombre)
    os.makedirs(carpeta, exist_ok=True)
    if PRUEBA:
        pasos = sorted({(a + b) // 2 for a, b, *_ in pl} | {1, cuadros // 2, cuadros})
    else:
        pasos = range(1, cuadros + 1)
    for f in pasos:
        esc.frame_set(f)
        esc.render.filepath = os.path.join(carpeta, f'{f:04d}.png')
        bpy.ops.render.render(write_still=True)
    # Etiquetas: posición en pantalla (0–1, desde arriba a la izquierda) de cada punto, solo en su tramo y si se ve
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
        if e:
            for clave in ('led', 'buzzer'):
                c = world_to_camera_view(esc, cam, PUNTOS[clave])
                e['_' + clave] = (round(c.x, 4), round(1 - c.y, 4))
        fx[f] = e
    json.dump({'cuadros': cuadros, 'fps': FPS, 'puntos': puntos, 'efectos': fx,
               'cortes': [a for a, *_ in pl]}, open(os.path.join(SALIDA, nombre + '.json'), 'w'))
    print('TOMA', nombre, cuadros, 'cuadros')
