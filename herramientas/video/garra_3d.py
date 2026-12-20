# Animación 3D de la garra robótica (guías 8, 9 y 10 de la versión Blender práctica) para los videos paso a paso.
#   - El armado (Guía 8): centrar los servos con el Arduino (B, H y C en 90°, P en 60°), el servo B en la base, el plato
#     con su brazo (horn) debajo y la pared al frente, el servo H en la pared, el eslabón del hombro de pie, el servo C
#     en su punta, el eslabón del codo hacia adelante (el brazo queda como una L) y la pinza: el servo P en la placa,
#     el engrane motriz en su eje con las mandíbulas medio abiertas, el seguidor con el tornillo M3 y la tuerca, y la
#     placa unida al extremo del codo.
#   - El circuito (Guía 9): los 9 pasos del diagrama oficial (datos_circuito.py --proyecto garra), cada cable al mismo
#     agujero o pin; los cables de los servos bajan por el brazo hasta su conector, delante de la base.
#   - El programa (Guía 10): el USB, la fuente de 5 V en el jack hembra y cada perilla moviendo su articulación.
# Las piezas impresas son los STL de referencia (STL\Garra robotica - STL para imprimir, de garra_stl.py) puestos como en
# garra_armada_render.py. Las articulaciones giran con objetos vacíos (base → hombro → codo → engranes) y los cables de
# los servos se doblan con ganchos (Hook) en los tramos que van pegados al brazo.
# Dónde van el Arduino y la protoboard: propuesta para revisar con el docente (las guías no lo dicen): sobre la mesa,
# delante de la garra, con las filas de arriba de la protoboard (las de la fuente y los servos) hacia la garra.
# Uso: blender --background --factory-startup --python garra_3d.py -- <salida> <carpeta de datos> [toma …] [--prueba] [--720]
import sys, os, json, math, bpy, bmesh
from mathutils import Vector, Matrix

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from comun_3d import *                                     # noqa: E402,F403

args = sys.argv[sys.argv.index('--') + 1:]
PRUEBA = '--prueba' in args
HD720 = '--720' in args
args = [a for a in args if not a.startswith('--')]
SALIDA, DATOS, TOMAS_PEDIDAS = args[0], args[1], args[2:]
STL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(AQUI))), 'STL', 'Garra robotica - STL para imprimir')

# ---------------- medidas (mm; x hacia donde apunta el codo, y hacia atrás, z hacia arriba; la mesa en z = 0) -----------
Z_ARD, Z_HEADER, Z_BB = 3.6, 12.1, 8.5
COLOR_3D = {'#d62828': '#DC2626', '#2b2b2b': '#1F2937', '#7b2cbf': '#7C3AED', '#00a6a6': '#0D9488',
            '#f77f00': '#F97316', '#7a4a1e': '#78350F', '#1d4ed8': '#2563EB', '#2b9348': '#16A34A', '#e9c46a': '#EAB308'}
NARANJA = '#E8913A'
AZUL = '#1D4ED8'
BLANCO = '#F8FAFC'
METAL = '#94A3B8'
CAFE, ROJO, NAR = '#78350F', '#DC2626', '#F97316'
PUNTOS = {}
NODO = []
O_P = Vector((67.75, -47.9, 114.7))           # centro del engrane motriz
EJES = {'base': Vector((5.9, 0, 30)), 'hombro': Vector((11.8, -12.8, 55.8)), 'codo': Vector((11.8, -29.6, 133.7)),
        'motriz': O_P, 'seguidor': O_P + Vector((20.5, 0, 0))}
P_FUERA = Vector((70, -90, -55))              # la pinza mientras se arma, delante del brazo y más abajo


def rotacion(x_a, y_a, z_a):
    """Matriz que lleva los ejes X, Y, Z de la pieza a las direcciones dadas del mundo."""
    return Matrix((x_a, y_a, z_a)).transposed().to_4x4()


I4 = Matrix.Identity(4)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
mX, mY = (-1, 0, 0), (0, -1, 0)
VF = rotacion(X, Z, mY)                        # de pie mirando al frente: Y de la pieza hacia arriba, Z hacia −Y
R_HOMBRO = rotacion(Z, X, Y)
R_CODO_SERVO = rotacion(Z, mX, mY)
SERVOS = {'B': (I4, Vector((0, 0, 7.1))), 'H': (VF, Vector((5.9, 13.9, 55.8))),
          'C': (R_CODO_SERVO, Vector((11.8, -2.9, 127.8))), 'P': (VF, Vector((61.85, -17.2, 114.7)))}


def colocar(o, R, T):
    return mover(o, Matrix.Translation(Vector(T)) @ R)


def en_servo(n, p):
    R, T = SERVOS[n]
    return Vector(T) + (R.to_3x3() @ Vector(p))


def centro(o):
    xs, ys, zs = zip(*[v.co[:] for v in o.data.vertices])
    return Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2))


def stl(nombre, R=I4, T=(0, 0, 0), ajuste=(0, 0, 0), color=NARANJA, engrane=False):
    bpy.ops.wm.stl_import(filepath=os.path.join(STL, nombre + '.stl'))
    o = bpy.context.selected_objects[0]
    # El STL trae cada triángulo suelto: se unen los vértices repetidos para que la malla quede cerrada (si no, las
    # sombras del Workbench se escapan y dibujan manchas en la mesa)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    abiertos = sum(1 for e in bm.edges if not e.is_manifold)
    bm.to_mesh(o.data)
    bm.free()
    print('STL', nombre, 'aristas abiertas:', abiertos)
    if engrane:
        ys = [v.co.y for v in o.data.vertices]
        xs = [v.co.x for v in o.data.vertices]
        o.location = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + 45), -2))
    else:
        o.location = Vector(ajuste)
    fijar(o)
    colocar(o, R, T)
    o.name = nombre
    pintar(o, color)
    return con_origen(o, Vector(T) if engrane else centro(o))


# ---------------- piezas ----------------
def servo_local(nombre, cinta=None):
    """SG90 en sus coordenadas: cuerpo de 22,8 × 12,2 × 22,7 con la base en z = 0, pestañas a 15,9 mm y el eje a 5,9 mm
    del centro. El eje (blanco) termina en z = 26,7."""
    partes = [pintar(caja_de(-11.4, 11.4, -6.1, 6.1, 0, 22.7), AZUL),
              pintar(caja_de(-16.25, 16.25, -6.1, 6.1, 15.9, 18.4), AZUL),
              pintar(cil(6.0, 22.7, 24.4, 5.9, 0, 32), AZUL),
              pintar(cil(2.4, 24.4, 26.7, 5.9, 0, 24), BLANCO),
              pintar(caja_de(-8, 3, -6.15, 6.15, 5, 13), '#E2E8F0')]                  # la etiqueta
    for xx in (-13.75, 13.75):
        partes.append(pintar(cil(1.0, 18.41, 18.5, xx, 0, 12), '#0B1F4D'))           # agujeros de las pestañas
    if cinta:
        partes.append(pintar(caja_de(-11.5, -6.5, -6.3, 6.3, 2, 9), '#FDE68A'))     # la cinta de la etiqueta
    return juntar(partes, nombre)


def horn_local(nombre):
    """Brazo en cruz del servo, en el eje (z de 26,7 a 28,7)."""
    partes = [pintar(caja_de(5.9 - 10, 5.9 + 10, -2.5, 2.5, 26.7, 28.7), BLANCO),
              pintar(caja_de(5.9 - 2.5, 5.9 + 2.5, -7, 7, 26.7, 28.7), BLANCO),
              pintar(cil(3.4, 26.7, 28.9, 5.9, 0, 24), BLANCO)]
    return juntar(partes, nombre)


def tornillo(cabeza, hacia, largo=8, r=1.0, rc=2.1, nombre='tornillo'):
    """Tornillo con la cabeza en 'cabeza' y la punta hacia 'hacia' (dirección)."""
    c, d = Vector(cabeza), Vector(hacia).normalized()
    partes = [pintar(barra(c - d * 1.4, c, rc, 16), '#64748B'), pintar(barra(c, c + d * largo, r, 10), METAL)]
    o = juntar(partes, nombre)
    return con_origen(o, c)


def tuerca(centro_, eje, nombre):
    c, d = Vector(centro_), Vector(eje).normalized()
    o = pintar(barra(c - d * 1.2, c + d * 1.2, 3.1, 6), '#64748B')
    o.name = nombre
    return con_origen(o, c)


def perilla_3d(nombre, cx_cy, k):
    """Potenciómetro de 10 kΩ de la protoboard: cuerpo azul con la perilla negra arriba (su marca blanca indica hacia
    dónde está girado) y 3 patas en la fila F."""
    x, y = cx_cy
    cuerpo = juntar([pintar(caja_de(x - 7, x + 7, y, y + 12.5, Z_BB, Z_BB + 6), '#1E88E5'),
                     pintar(cil(3.6, Z_BB + 6, Z_BB + 8, x, y + 8.8, 24), '#94A3B8')], nombre)
    perilla = juntar([pintar(cil(4.6, Z_BB + 8, Z_BB + 15, x, y + 8.8, 32), '#374151'),
                      pintar(caja_de(x - 0.5, x + 0.5, y + 8.8, y + 13, Z_BB + 15, Z_BB + 15.2), BLANCO)], nombre + '_perilla')
    return cuerpo, con_origen(perilla, (x, y + 8.8, Z_BB + 8))


# ---------------- el circuito de la Guía 9, sobre la mesa delante de la garra ----------------
class Nodo:
    """El Arduino con su protoboard, como en el diagrama: la parte de arriba del dibujo (las filas de la fuente y los
    pines digitales) mira hacia la garra y la de abajo (5V, GND, las perillas), hacia quien la maneja."""

    def __init__(self, carpeta, x0, y0):
        self.dir = carpeta
        self.c = json.load(open(os.path.join(carpeta, 'circuito.json')))
        self.x0, self.y0 = x0, y0

    def W(self, p, z=0.0):
        return Vector((self.x0 + p[0], self.y0 - p[1], z))

    def caja_img(self, ix0, ix1, iy0, iy1, z0, z1):
        a, b = self.W((ix0, iy0)), self.W((ix1, iy1))
        return caja_de(min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), z0, z1)

    def tapa(self, x, y, w, h, z, ruta):
        bpy.ops.mesh.primitive_plane_add(size=1, location=self.W((x + w / 2, y + h / 2), z))
        t = bpy.context.object
        t.scale = (w, h, 1)
        bpy.ops.object.transform_apply(location=True, scale=True)
        return pintar(t, mat_imagen(ruta))

    def hoyo(self, nombre, z=Z_BB):
        return self.W(self.c['bb']['pines'][nombre + 'pin'], z)

    def en_placa(self, p):
        q = Vector(p)
        if any((Vector(v) - q).length < 0.6 for v in self.c['bb']['pines'].values()):
            return Z_BB
        if any((Vector(v) - q).length < 0.6 for v in self.c['ard']['pines'].values()):
            return Z_HEADER
        return None

    def arduino(self):
        x, y, w, h = self.c['ard']['caja']
        partes = [pintar(self.caja_img(x + 6.35, x + w, y, y + h, 2.0, Z_ARD), '#0F5E7A')]
        partes.append(self.tapa(x, y, w, h, Z_ARD + 0.02, os.path.join(self.dir, 'textura_arduino.png')))
        filas = {}
        for k, (px, py) in self.c['ard']['pines'].items():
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
                partes.append(pintar(self.caja_img(grupo[0] - 1.35, grupo[-1] + 1.35, py - 1.3, py + 1.3, Z_ARD, Z_HEADER), '#111827'))
                if xx is not None:
                    grupo = [xx]
        partes.append(pintar(self.caja_img(x, x + 16, y + 9.5, y + 21.5, Z_ARD, Z_ARD + 11), '#CBD5E1'))
        partes.append(pintar(self.caja_img(x + 4.7, x + 17.8, y + 41, y + 50, Z_ARD, Z_ARD + 11), '#0F172A'))
        return juntar(partes, 'arduino')

    def protoboard(self):
        x, y, w, h = self.c['bb']['caja']
        cuerpo = pintar(self.caja_img(x, x + w, y, y + h, 0, Z_BB), '#E2E8F0')
        tapa = self.tapa(x, y, w, h, Z_BB + 0.02, os.path.join(self.dir, 'textura_protoboard.png'))
        return juntar([cuerpo, tapa], 'protoboard')


def tendido(nombre, a, b, por, color, inicio='parado', radio=0.85):
    """Cable macho–macho: entra parado en 'b' (un agujero o un pin). inicio: 'parado' (también entra parado en 'a'),
    'conector' (la punta va acostada dentro del conector del servo, hacia −y) o 'pelado' (punta de cobre en un tornillo)."""
    a, b = Vector(a), Vector(b)
    if inicio == 'conector':
        ini = [a, a + Vector((0, -10, 0)), a + Vector((0, -14, 6))]
    else:
        ini = [a + Vector((0, 0, 12)), a + Vector((0, 0, 16))]
    camino = ini + [Vector(p) for p in por] + [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))]
    objs = {nombre: curva(nombre, camino, radio, color)}
    if inicio == 'conector':
        objs[nombre + '_p0'] = pintar(caja(2.5, 12, 2.5, a.x, a.y - 5, a.z), '#111827')
    elif inicio == 'pelado':
        objs[nombre + '_p0'] = pintar(barra(a + Vector((0, 0, 3)), a + Vector((0, 0, 12)), 0.6, 8), '#C2410C')
    else:
        objs[nombre + '_p0'] = pintar(caja(2.5, 2.5, 12, a.x, a.y, a.z + 6), '#111827')
    objs[nombre + '_p1'] = pintar(caja(2.5, 2.5, 12, b.x, b.y, b.z + 6), '#111827')
    return objs


def enganchar(cu, grupos_):
    """Ganchos (Hook) de la curva: [(objeto vacío, [índices de sus puntos])] para que esos tramos sigan al brazo."""
    bpy.context.view_layer.update()
    for piv, idx in grupos_:
        if not idx:
            continue
        m = cu.modifiers.new('g_' + piv.name, 'HOOK')
        m.object = piv
        m.vertex_indices_set([3 * i + j for i in idx for j in range(3)])
        m.matrix_inverse = piv.matrix_world.inverted()


# ---------------- armar todo ----------------
def preparar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = {}
    obj['mesa'] = pintar(caja_de(-2500, 2500, -2000, 3000, -5, 0), '#E7D9C1')

    # Las articulaciones: vacíos encadenados base → hombro → codo → engranes
    piv = {}
    for n, p in EJES.items():
        e = bpy.data.objects.new('piv_' + n, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = p
        piv[n] = obj['piv_' + n] = e
    bpy.context.view_layer.update()
    for hijo_, padre in (('hombro', 'base'), ('codo', 'hombro'), ('motriz', 'codo'), ('seguidor', 'codo')):
        hijo(piv[hijo_], piv[padre])

    # Las piezas impresas, como en garra_armada_render.py
    obj['base'] = stl('garra_base')
    obj['plato'] = stl('garra_plato', T=(5.9, 0, 35.8))
    obj['hombro'] = stl('garra_hombro', R_HOMBRO, (11.8, -16.8, 97.8), (0, 0, -2))
    obj['codo'] = stl('garra_codo', VF, (46.3, -33.6, 133.7), (0, 0, -2))
    obj['placa'] = stl('garra_pinza_placa', VF, O_P + Vector((10.25, 10.3, 9.5)), (0, 0, -2))
    obj['motriz'] = stl('garra_pinza_motriz', VF, O_P, engrane=True)
    obj['seguidor'] = stl('garra_pinza_seguidor', VF, O_P + Vector((20.5, 0, 0)), engrane=True)

    # Los servos montados, sus brazos (horns) y tornillos
    for n in 'BHCP':
        R, T = SERVOS[n]
        s = colocar(servo_local(f'servo_{n}'), R, T)
        obj[f'servo_{n}'] = con_origen(s, en_servo(n, (0, 0, 11)))
        h = colocar(horn_local(f'horn_{n}'), R, T)
        obj[f'horn_{n}'] = con_origen(h, en_servo(n, (5.9, 0, 27.7)))
        eje = (R.to_3x3() @ Vector((0, 0, 1))).normalized()
        for i, xx in enumerate((-13.75, 13.75)):
            if n == 'P':                                      # las pestañas quedan detrás de la placa: desde adelante
                c = en_servo(n, (xx, 0, 22.45))
            else:
                c = en_servo(n, (xx, 0, 18.5))
            obj[f'tpest_{n}{i}'] = tornillo(c, -eje, 7, 0.9, 2.0, f'tpest_{n}{i}')
        PUNTOS[f'eje_{n}'] = en_servo(n, (5.9, 0, 27))
        PUNTOS[f'servo_{n}'] = en_servo(n, (0, 0, 11))
        PUNTOS[f'pest_{n}'] = en_servo(n, (13.75, 0, 18.5))
    # Tornillos centrales (en el eje, del lado de afuera de cada pieza)
    obj['tcen_B'] = tornillo((5.9, 0, 41.2), (0, 0, -1), 6, 0.9, 2.2, 'tcen_B')
    obj['tcen_H'] = tornillo((11.8, -20.2, 55.8), (0, 1, 0), 6, 0.9, 2.2, 'tcen_H')
    obj['tcen_C'] = tornillo((11.8, -37.0, 133.7), (0, 1, 0), 6, 0.9, 2.2, 'tcen_C')
    obj['tcen_P'] = tornillo(O_P + Vector((0, -3.4, 0)), (0, 1, 0), 6, 0.9, 2.2, 'tcen_P')
    # El tornillo M3 del seguidor (de adelante hacia atrás) y su tuerca detrás de la placa
    obj['m3'] = tornillo(EJES['seguidor'] + Vector((0, -2.6, 0)), (0, 1, 0), 16, 1.5, 2.8, 'm3')
    obj['tuerca'] = tuerca(EJES['seguidor'] + Vector((0, 13.5, 0)), (0, 1, 0), 'tuerca')
    # Los dos tornillos que unen la placa al codo (desde adelante)
    for i, xx in enumerate((58, 80)):
        obj[f'tplaca{i}'] = tornillo((xx, -41.0, 133.7), (0, 1, 0), 9, 0.9, 2.0, f'tplaca{i}')
    # Cada pieza cuelga de la articulación que la mueve
    for padre, hijos in (('base', ('plato', 'horn_B', 'tcen_B', 'servo_H', 'tpest_H0', 'tpest_H1')),
                         ('hombro', ('horn_H', 'hombro', 'tcen_H', 'servo_C', 'tpest_C0', 'tpest_C1')),
                         ('codo', ('horn_C', 'codo', 'tcen_C', 'placa', 'servo_P', 'tpest_P0', 'tpest_P1', 'm3', 'tuerca',
                                   'tplaca0', 'tplaca1')),
                         ('motriz', ('motriz', 'horn_P', 'tcen_P')), ('seguidor', ('seguidor',))):
        for k in hijos:
            hijo(obj[k], piv[padre])
    PUNTOS['plato'] = Vector((-10, -16, 37.8))
    PUNTOS['pared'] = Vector((-12, -2.5, 62))
    PUNTOS['hombro'] = Vector((11.8, -18.8, 92))
    PUNTOS['codo'] = Vector((50, -35.6, 137))
    PUNTOS['placa'] = Vector((100, -39.6, 136))
    PUNTOS['motriz'] = O_P + Vector((-6, -2.5, 4))
    PUNTOS['seguidor'] = EJES['seguidor'] + Vector((6, -2.5, 4))
    PUNTOS['m3'] = EJES['seguidor'] + Vector((0, -4.5, 0))
    PUNTOS['mandibulas'] = O_P + Vector((10.25, -2, -38))
    PUNTOS['base'] = Vector((-30, -30, 8))

    # Para la Parte 1: los 4 servos sueltos (con su cinta B, H, C y P), sus brazos sueltos y la lija
    for i, n in enumerate('BHCP'):
        x0, y0 = -40 + i * 34, -190
        s = servo_local(f'suelto_{n}', cinta=True)
        mover(s, Matrix.Translation((x0, y0, 0)))
        obj[f'suelto_{n}'] = con_origen(s, (x0, y0, 11))
        mk = pintar(caja_de(x0 + 5.9 - 0.7, x0 + 5.9 + 0.7, y0 - 0.5, y0 + 4.5, 26.6, 27.5), '#DC2626')
        mk.name = f'marca_{n}'
        obj[f'marca_{n}'] = con_origen(mk, (x0 + 5.9, y0, 26.7))
        PUNTOS[f'suelto_{n}'] = Vector((x0, y0, 24))
        PUNTOS[f'cinta_{n}'] = Vector((x0 - 9, y0 - 6.3, 6))
        PUNTOS[f'marca_{n}'] = Vector((x0 + 5.9, y0, 27))
        # su cable con el conector, hacia adelante
        for j, col in enumerate((CAFE, ROJO, NAR)):
            dy = (j - 1) * 1.15
            pts = [Vector((x0 - 11.4, y0 + dy, 4)), Vector((x0 - 15, y0 + dy, 1)), Vector((x0 - 16 + dy, y0 - 15, 0.8)),
                   Vector((x0 - 16 + dy, y0 - 40, 0.8))]
            obj[f'scable_s{n}{j}'] = curva(f'scable_s{n}{j}', pts, 0.55, col)
        c = Vector((x0 - 16, y0 - 46, 1.4))
        obj[f'sconector_s{n}'] = pintar(caja(7.6, 8, 2.8, c.x, c.y, c.z), '#111827')
        PUNTOS[f'sconector_s{n}'] = c
    for i in range(4):
        h = horn_local(f'horn_suelto{i}')
        mover(h, Matrix.Translation((100 + i * 24 - 5.9, -200, -26.7)))
        obj[f'horn_suelto{i}'] = h
    obj['lija'] = con_origen(pintar(caja_de(-20, 20, -12, 12, 0, 0.8), '#D6C29A'), (0, 0, 0))

    # Afuera, delante de la garra: el Arduino y la protoboard del diagrama
    B = Nodo(DATOS, -195.0, -53.0)
    NODO.append(B)
    obj['arduino'] = B.arduino()
    obj['protoboard'] = B.protoboard()
    x, y, w, h = B.c['ard']['caja']
    ub = B.W((x - 1, y + 15.5), Z_ARD + 5.5)
    ua = ub + Vector((-14, 0, 0))
    obj['usb'] = pintar(barra(ub, ua, 6.5, 4), '#374151')
    obj['usb_cable'] = curva('usb_cable', [ua, ua + Vector((-8, 4, -2)), Vector((ua.x - 30, ub.y + 40, 3)),
                                           Vector((ua.x - 160, ub.y + 160, 3))], 2.2, '#374151')
    PUNTOS['on'] = B.W((x + 66, y + 33), Z_ARD + 2)
    PUNTOS['usb'] = ub
    cs = B.c['cables_mm']
    col = lambda k: COLOR_3D[cs[k]['color']]

    def punta(k, cual):
        p = cs[k]['puntos'][cual]
        return B.W(p, B.en_placa(p) or 10.0)

    # El jack hembra (bornera arriba) y la fuente de 5 V, a la derecha
    tm, tp = B.W((229, 45), 9.5), B.W((235, 45), 9.5)
    jack = [pintar(B.caja_img(220, 238, 42, 52, 0, 9), '#1F2937'),
            pintar(B.caja_img(219, 221, 44, 50, 1.5, 7.5), '#0F172A')]
    for t in (tm, tp):
        jack.append(pintar(cil(1.9, 9, 9.6, t.x, t.y, 20), '#CBD5E1'))
        jack.append(pintar(caja_de(t.x - 0.25, t.x + 0.25, t.y - 1.4, t.y + 1.4, 9.6, 9.7), '#475569'))
    obj['jack'] = juntar(jack, 'jack')
    boca = B.W((219, 47), 4.5)
    PUNTOS['jack'] = B.W((229, 47), 10)
    PUNTOS['tornillo_m'] = tm
    PUNTOS['tornillo_p'] = tp
    plug = boca + Vector((-14, 0, 0))
    obj['plug'] = juntar([pintar(barra(boca + Vector((-1, 0, 0)), plug, 4, 16), '#111827'),
                          pintar(barra(boca + Vector((-1, 0, 0)), boca + Vector((3, 0, 0)), 1.6, 12), '#CBD5E1')], 'plug')
    obj['plug'] = con_origen(obj['plug'], boca)
    el = Vector((170, -20, 0))
    obj['fuente'] = pintar(caja_de(el.x - 22, el.x + 22, el.y - 30, el.y + 30, 0, 26), '#1F2937')
    obj['fuente_cable'] = curva('fuente_cable', [plug, plug + Vector((-8, 0, -2)), plug + Vector((-14, 20, -3.5)),
                                                 Vector((60, -40, 1.8)), Vector((el.x - 22, el.y, 12))], 1.8, '#1F2937')
    # Las puntas de los cables siguen al enchufe cuando se mueve
    enganchar(obj['fuente_cable'], [(obj['plug'], [0, 1, 2])])
    enganchar(obj['usb_cable'], [(obj['usb'], [0, 1])])
    PUNTOS['fuente'] = el + Vector((0, 0, 26))
    PUNTOS['plug'] = plug

    # Los cables del diagrama entre la protoboard, el Arduino y el jack
    def jumper(k, inicio='parado'):
        a, b = punta(k, 0), punta(k, -1)
        pts = cs[k]['puntos']
        alto = max(a.z, b.z) + 13 + (k % 3) * 1.6
        por = [B.W(p, alto) for p in pts[1:-1]]
        for nn, o in tendido(f'cable_{k:02d}', a, b, por, col(k), inicio).items():
            obj[nn] = o

    for k in (0, 1, 4, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30):
        jumper(k)
    for k in (2, 3):
        jumper(k, 'pelado')

    # Los conectores de los servos (25 mm detrás del lugar del dibujo, entre la base y la protoboard) y sus 3 cables
    # macho–macho: café → fila − de arriba, rojo → fila + de arriba, naranja → su pin
    CON = {}
    for n, ks in (('P', (5, 6, 7)), ('C', (8, 9, 10)), ('H', (11, 12, 13)), ('B', (14, 15, 16))):
        xs = [cs[k]['puntos'][0][0] for k in ks]
        c = B.W((sum(xs) / 3, 47), 1.6) + Vector((0, 25, 0))
        CON[n] = c
        obj[f'conector_{n}'] = pintar(caja(8, 6, 3.2, c.x, c.y, c.z), '#111827')
        PUNTOS[f'conector_{n}'] = c + Vector((0, 0, 2))
        for k, xx in zip(ks, xs):
            a = Vector((B.W((xx, 0)).x, c.y - 3, c.z))
            b = punta(k, -1)
            pts = cs[k]['puntos']
            alto = 14 + (k % 3) * 1.6
            por = [B.W(p, alto) + Vector((0, 25 if i == 0 else 0, 0)) for i, p in enumerate(pts[1:-1])]
            if b.z > 11:                                     # al Arduino (pines de arriba): por arriba de la protoboard
                por = [Vector((a.x, a.y - 18, 16 + (k % 3) * 1.6))] + [Vector((q.x, q.y, 18 + (k % 4) * 1.4)) for q in por[1:]]
            for nn, o in tendido(f'cable_{k:02d}', a, b, por, col(k), 'conector').items():
                obj[nn] = o

    # Los cables de cada servo: salen del cuerpo, bajan pegados al brazo (los tramos del brazo se doblan con él) y
    # llegan por la mesa a su conector
    def cable_servo(n, ruta, ganchos):
        """ruta: puntos del centro del cable; ganchos: {pivote: [índices]}."""
        for j, colr in enumerate((CAFE, ROJO, NAR)):
            d = (j - 1) * 1.15
            pts = [Vector(p) + Vector((d, 0, 0)) for p in ruta]
            c = CON[n]
            pts += [Vector((c.x + d, c.y + 14, 0.9)), Vector((c.x + d, c.y + 4, c.z))]
            nombre = f'scable_{n}{j}'
            o = curva(nombre, pts, 0.55, colr)
            enganchar(o, [(piv[k], idx) for k, idx in ganchos.items()])
            obj[nombre] = o

    sal = lambda n: en_servo(n, (-11.4, 0, 4))
    cable_servo('B', [sal('B'), (-12.4, 0, 20), (-12.6, 0, 25), (-21, 0, 25), (-23, -2, 12), (-24, -8, 4.6), (-20, -40, 4.6),
                      (-16, -51, 3), (-14, -58, 0.9)], {})
    cable_servo('H', [sal('H'), (-8, 10, 47), (-9, 12, 40.6), (-18, 14, 40.6), (-22.5, 16, 34), (-25, 16, 25.5),
                      (-27, 6, 22), (-28, -6, 4.6), (-24, -40, 4.6), (-20, -51, 3), (-17, -58, 0.9)],
                {'base': [0, 1, 2, 3, 4]})
    cable_servo('C', [sal('C'), (11.8, -10, 112), (2, -14, 110), (0.0, -16.8, 100), (0.0, -16.8, 70), (-3, -14, 58),
                      (-10, -6, 47), (-14, 4, 40.8), (-21, 10, 40.8), (-25.5, 12, 34), (-28, 12, 25.5), (-30, 4, 22),
                      (-31, -6, 4.6), (-28, -40, 4.6), (-24, -51, 3), (-21, -58, 0.9)],
                {'hombro': [0, 1, 2, 3, 4], 'base': [5, 6, 7, 8]})
    cable_servo('P', [sal('P'), (47, -24, 118), (46, -30, 143.5), (30, -33.6, 143.5), (14, -33.6, 143.5), (0, -26, 132),
                      (-2.5, -17, 122), (-2.5, -17, 100), (-2.5, -17, 70), (-5, -14, 58), (-12, -6, 47), (-16, 4, 40.8),
                      (-23, 8, 40.8), (-27.5, 10, 34), (-31, 10, 25.5), (-33, 2, 22), (-34, -6, 4.6), (-31, -40, 4.6),
                      (-28, -51, 3), (-25, -58, 0.9)],
                {'codo': [0, 1, 2, 3, 4], 'hombro': [5, 6, 7, 8, 9], 'base': [10, 11, 12, 13]})

    # Las perillas (patas en la fila F) y el pulsador sobre la canaleta
    for k, (n, col0) in enumerate((('P', 4), ('C', 10), ('H', 16), ('B', 22))):
        f = B.hoyo(f'F{col0 + 2}')
        cuerpo, perilla = perilla_3d(f'pot_{n}', (f.x, f.y + 2.5), k)
        patas = [pintar(barra(B.hoyo(f'F{c}') + Vector((0, 0, -1)), B.hoyo(f'F{c}') + Vector((0, 0, 1.5)), 0.45, 6), '#CBD5E1')
                 for c in (col0, col0 + 2, col0 + 4)]
        obj[f'pot_{n}'] = juntar([cuerpo] + patas, f'pot_{n}')
        obj[f'pot_{n}_perilla'] = perilla
        PUNTOS[f'pot_{n}'] = Vector((f.x, f.y + 11.3, Z_BB + 16))
    c = (B.hoyo('E27') + B.hoyo('F29')) / 2
    obj['boton'] = juntar([pintar(caja(6.2, 6.2, 3.4, c.x, c.y, Z_BB + 1.7), '#111827'),
                           pintar(cil(1.75, Z_BB + 3.4, Z_BB + 5.2, c.x, c.y, 24), '#7C2D12')] +
                          [pintar(barra((p.x, p.y, Z_BB - 1), (p.x, p.y, Z_BB + 0.5), 0.4, 6), '#D1D5DB')
                           for p in (B.hoyo('E27'), B.hoyo('F27'), B.hoyo('E29'), B.hoyo('F29'))], 'boton')
    PUNTOS['boton'] = c + Vector((0, 0, 6))
    for nn in ('W', 'X', 'Y', 'Z'):
        PUNTOS[f'fila_{nn}'] = B.hoyo(f'{nn}15')

    # Para centrar (Guía 8): el servo B suelto con 3 cables macho–macho al Arduino (café → GND, rojo → 5V, naranja → 9)
    cb = PUNTOS['sconector_sB']
    for j, (pin, colr) in enumerate((((113.0, 112.8), '#1F2937'), ((110.4, 112.8), ROJO), ((111.5, 64.5), NAR))):
        a = cb + Vector(((j - 1) * 2.54, -4, 0))
        b = B.W(pin, Z_HEADER)
        if pin[1] < 100:                                   # el pin 9, en el otro lado del Arduino: por encima de la placa
            por = [Vector((a.x, a.y - 14, 18)), Vector((b.x + 2, a.y - 20, 26)), Vector((b.x, b.y - 14, 26))]
        else:
            por = [Vector((a.x, a.y - 14, 10)), Vector((b.x, b.y + 22, 14))]
        for nn, o in tendido(f'cen_{j}', a, b, por, colr, 'conector').items():
            obj[nn] = o
    PUNTOS['gnd_5v'] = B.W((111.7, 112.8), Z_HEADER + 4)
    PUNTOS['pin9'] = B.W((111.5, 64.5), Z_HEADER + 4)

    obj['destornillador'] = destornillador()
    guardar_casa(obj)
    return obj


# ---------------- grupos ----------------
def grupos(obj):
    g = {}
    pref = lambda *ps: [k for k in obj if k.startswith(ps)]
    g['pinza'] = ['placa', 'servo_P', 'tpest_P0', 'tpest_P1', 'horn_P', 'motriz', 'tcen_P', 'seguidor', 'm3', 'tuerca']
    g['brazo'] = (['base', 'servo_B', 'tpest_B0', 'tpest_B1', 'horn_B', 'plato', 'tcen_B', 'servo_H', 'tpest_H0', 'tpest_H1',
                   'horn_H', 'hombro', 'tcen_H', 'servo_C', 'tpest_C0', 'tpest_C1', 'horn_C', 'codo', 'tcen_C'])
    g['garra'] = g['brazo'] + g['pinza'] + ['tplaca0', 'tplaca1']
    g['scables'] = pref('scable_B', 'scable_H', 'scable_C', 'scable_P')
    g['conectores'] = pref('conector_')
    g['sueltos'] = pref('suelto_', 'marca_')
    g['placas'] = ['arduino', 'protoboard']
    cab = lambda *ks: pref(*[f'cable_{k:02d}' for k in ks])
    g['paso1'] = cab(0, 1)
    g['paso2'] = cab(2, 3) + ['jack']
    g['paso3'] = cab(4)
    g['paso4'] = cab(14, 15, 16)
    g['paso5'] = cab(11, 12, 13)
    g['paso6'] = cab(8, 9, 10)
    g['paso7'] = cab(5, 6, 7)
    g['paso8'] = cab(*range(17, 29)) + pref('pot_')
    g['paso9'] = cab(29, 30) + ['boton']
    g['circuito'] = g['placas'] + sum((g[f'paso{i}'] for i in range(1, 10)), [])
    g['todo'] = ['mesa'] + g['garra'] + g['scables'] + g['conectores'] + g['circuito']
    return g


# ---------------- animaciones ----------------
def articular(obj, claves):
    """claves: [(cuadro, {'B': ángulo, 'H': …, 'C': …, 'P': …})] con los ángulos de los servos (90° es la garra en L
    y 60° la pinza a medio abrir). La base gira en z; el hombro y el codo, en y (más grados: hacia adelante y abajo);
    los engranes en espejo."""
    for f, a in claves:
        if 'B' in a:
            llaves(obj['piv_base'], 'rotation_euler', [(f, (0, 0, math.radians(a['B'] - 90)))])
        if 'H' in a:
            llaves(obj['piv_hombro'], 'rotation_euler', [(f, (0, math.radians(a['H'] - 90), 0))])
        if 'C' in a:
            llaves(obj['piv_codo'], 'rotation_euler', [(f, (0, math.radians(a['C'] - 90), 0))])
        if 'P' in a:
            g = math.radians(a['P'] - 60)
            llaves(obj['piv_motriz'], 'rotation_euler', [(f, (0, g, 0))])
            llaves(obj['piv_seguidor'], 'rotation_euler', [(f, (0, -g, 0))])


def crecer_hasta(o, f0, f1, desde, hasta):
    o.data.bevel_factor_end = desde
    o.data.keyframe_insert('bevel_factor_end', frame=f0)
    o.data.bevel_factor_end = hasta
    o.data.keyframe_insert('bevel_factor_end', frame=f1)


# ---------------- tomas ----------------
def toma(nombre, obj, cam):
    reiniciar(obj, cam)
    G = grupos(obj)
    B = NODO[0]

    def nombres(*ns):
        return [k for n in ns for k in (G[n] if n in G else [n])]

    def ver(*ns):
        for k in nombres(*ns):
            obj[k].hide_render = False

    def mover_a(ns, d):
        """Deja las piezas corridas 'd' durante toda la toma."""
        for k in nombres(*ns):
            o = obj[k]
            o.hide_render = False
            o.location = Vector(o['casa']) + Vector(d)

    def ruta(k, claves):
        """claves: [(cuadro, desplazamiento desde su lugar)]."""
        o = obj[k]
        o.hide_render = False
        llaves(o, 'location', [(f, Vector(o['casa']) + Vector(d)) for f, d in claves])

    def llega(ns, desde, f0, f1, base=(0, 0, 0)):
        """Las piezas esperan corridas 'desde' y llegan a su lugar (más 'base') entre f0 y f1."""
        b = Vector(base)
        for k in nombres(*ns):
            ruta(k, [(1, b + Vector(desde)), (f0, b + Vector(desde)), (f1, b)])

    def eje_tornillo(k):
        vs = [v.co for v in obj[k].data.vertices]
        return max(vs, key=lambda v: v.length).normalized()

    def atornillar(ks, f0, cada=40, dist=10, base=(0, 0, 0)):
        """Cada tornillo aparece afuera y entra por su eje."""
        b = Vector(base)
        for i, k in enumerate(ks):
            a = f0 + i * cada
            aparece(obj[k], a)
            d = -eje_tornillo(k) * dist
            ruta(k, [(1, b + d), (a, b + d), (a + cada - 8, b)])

    def con_destornillador(ks, f0, cada=40):
        """El destornillador baja a cada tornillo vertical y gira (vuelta y media por tornillo)."""
        dz = obj['destornillador']
        dz.hide_render = False
        lejos = Vector((-250, -200, 320))
        claves, giros = [(1, lejos)], [(1, (0, 0, 0))]
        for i, k in enumerate(ks):
            c = Vector(obj[k].matrix_world.translation) + Vector((0, 0, 1.4))
            a = f0 + i * cada
            claves += [(a - 6, c + Vector((0, 0, 40))), (a + 2, c + Vector((0, 0, 10))), (a + cada - 8, c)]
            giros += [(a + 2, (0, 0, math.radians(540 * i))), (a + cada - 8, (0, 0, math.radians(540 * (i + 1))))]
        f = f0 + len(ks) * cada
        claves += [(f + 20, lejos)]
        llaves(dz, 'location', claves)
        llaves(dz, 'rotation_euler', giros)

    def conectar(ks, f0, cada, dur):
        for i, k in enumerate(ks):
            n = f'cable_{k:02d}'
            ver(n, n + '_p0', n + '_p1')
            a = f0 + i * cada
            crecer(obj[n], a, a + dur)
            aparece(obj[n + '_p0'], a)
            aparece(obj[n + '_p1'], a + dur)

    def hasta_paso(n):
        ver('mesa', 'garra', 'scables', 'conectores', 'placas')
        for i in range(1, n):
            ver(f'paso{i}')

    def led_on(desde, hasta):
        for f in range(desde, hasta + 1):
            efectos[f] = {'led_v': True}

    etiquetas, efectos, pl = {}, {}, []
    E = lambda texto, punto, f0=1, f1=99999: etiquetas.__setitem__(texto, (tuple(punto), f0, f1))
    seg = 8
    fx = {'led_v': PUNTOS['on']}
    D = P_FUERA
    PINZA = ['placa', 'servo_P', 'tpest_P0', 'tpest_P1', 'm3', 'tuerca', 'piv_motriz', 'piv_seguidor']

    # ---------------- Parte 1: el armado (Guía 8) ----------------
    if nombre == 'piezas':
        seg = 12
        ver('mesa', 'sueltos', 'lija', 'arduino')
        for k in obj:
            if k.startswith(('horn_suelto', 'scable_s', 'sconector_s')):
                obj[k].hide_render = False
        mover_a(['base'], (-150, 120, 0))
        mover_a(['plato'], (-70, 120, -35.8))
        acostado = (math.radians(90), 0, 0)
        for k, p in (('hombro', (40, 140, 2)), ('codo', (140, 125, 2)), ('placa', (150, 45, 2)),
                     ('motriz', (60, 40, 2)), ('seguidor', (92, 40, 2)), ('tuerca', (160, -25, 1.2))):
            o = obj[k]
            o.hide_render = False
            o.rotation_euler = acostado
            o.location = Vector(p)
        o = obj['m3']
        o.hide_render = False
        o.location = Vector((140, -35, 2.8))
        obj['lija'].hide_render = False
        obj['lija'].location = Vector((200, 55, 0))
        pl = [(1, 180, (-10, -230, 330), (20, 60, 0), (0, -215, 315), (20, 60, 0), 30),
              (181, 360, (20, -400, 200), (10, -180, 0), (15, -390, 190), (10, -180, 0), 34)]
        E('Base', Vector((-150, 120, 25)), 15, 180)
        E('Plato giratorio', Vector((-70, 120, 34)), 25, 180)
        E('Eslabón del hombro', Vector((40, 140, 5)), 35, 180)
        E('Eslabón del codo', Vector((140, 125, 5)), 45, 180)
        E('Placa de la pinza', Vector((150, 45, 5)), 55, 180)
        E('Engrane motriz', Vector((60, 40, 5)), 65, 180)
        E('Engrane seguidor', Vector((92, 40, 5)), 75, 180)
        E('Tornillo M3 y tuerca', Vector((150, -30, 4)), 85, 180)
        E('Lija fina', Vector((200, 55, 2)), 95, 180)
        E('4 servos SG90 o MG90S', PUNTOS['suelto_H'] + Vector((17, 0, 0)), 195, 360)
        E('Brazos (horns) y tornillos', Vector((136, -200, 3)), 210, 360)
        E('Arduino UNO', PUNTOS['on'], 225, 360)
    elif nombre == 'centrar':
        seg = 16
        ver('mesa', 'arduino', 'sueltos', 'usb', 'usb_cable')
        for k in obj:
            if k.startswith(('cen_', 'scable_s', 'sconector_s')):
                obj[k].hide_render = False
        ruta('usb', [(1, (-40, 0, 0)), (35, (-40, 0, 0)), (70, (0, 0, 0))])
        led_on(75, seg * FPS)
        # El eje del servo conectado gira hasta el centro; los otros se centran igual, cambiando el servo
        for n, f0, a0, a1 in (('B', 85, -50, 0), ('H', 200, 40, 0), ('C', 260, -35, 0), ('P', 330, 45, -30)):
            llaves(obj[f'marca_{n}'], 'rotation_euler', [(1, (0, 0, math.radians(a0))), (f0, (0, 0, math.radians(a0))),
                                                         (f0 + 15, (0, 0, math.radians(a1)))])
        pl = [(1, 160, (-40, -400, 230), (-60, -180, 10), (-50, -390, 220), (-60, -180, 10), 36),
              (161, 480, (30, -360, 200), (10, -200, 15), (25, -355, 195), (10, -200, 15), 36)]
        E('Café → GND · rojo → 5V', PUNTOS['gnd_5v'], 20, 160)
        E('Naranja → pin 9', PUNTOS['pin9'], 35, 160)
        E('El docente conecta el USB', PUNTOS['usb'], 50, 110)
        E('El eje gira y se queda en 90°', PUNTOS['marca_B'], 100, 160)
        for n, f0, t in (('B', 175, 'B · base · 90°'), ('H', 215, 'H · hombro · 90°'), ('C', 275, 'C · codo · 90°'),
                         ('P', 345, 'P · pinza · 60°')):
            E(t, PUNTOS[f'cinta_{n}'], f0)
    elif nombre == 'servo_base':
        seg = 10
        ver('mesa', 'base')
        llega(['servo_B'], (0, 0, 70), 15, 60)
        atornillar(['tpest_B0', 'tpest_B1'], 90, 45)
        con_destornillador(['tpest_B0', 'tpest_B1'], 92, 45)
        pl = [(1, 300, (-150, -210, 170), (0, 0, 18), (-140, -220, 160), (0, 0, 18), 40)]
        E('Servo B, con el eje hacia arriba', PUNTOS['eje_B'], 40, 140)
        E('Cables por el hueco', Vector((-14, 0, 12)), 60, 140)
        E('Pestañas sobre los dos agujeros chicos', PUNTOS['pest_B'], 95, 300)
    elif nombre == 'plato':
        seg = 11
        ver('mesa', 'base', 'servo_B', 'tpest_B0', 'tpest_B1')
        alto = Vector((0, 0, 90))
        ruta('plato', [(1, alto), (60, alto), (120, (0, 0, 0))])
        ruta('horn_B', [(1, alto + Vector((-90, 0, 0))), (15, alto + Vector((-90, 0, 0))), (50, alto), (60, alto),
                        (120, (0, 0, 0))])
        atornillar(['tcen_B'], 140, 40)
        con_destornillador(['tcen_B'], 142, 40)
        pl = [(1, 330, (-180, -240, 210), (5, 0, 60), (-170, -250, 200), (5, 0, 45), 36)]
        E('Brazo (horn) debajo del plato, centrado', Vector(obj['horn_B']['casa']) + alto + Vector((-8, 0, -2)), 20, 60)
        E('El plato en el eje del servo', PUNTOS['plato'], 125, 330)
        E('Pared al frente', PUNTOS['pared'], 150, 330)
        E('Tornillo central, sin apretar de más', Vector(obj['tcen_B']['casa']) + Vector((0, 0, 2)), 180, 330)
    elif nombre in ('servo_hombro', 'hombro', 'servo_codo', 'codo'):
        ver('mesa', 'base', 'servo_B', 'tpest_B0', 'tpest_B1', 'horn_B', 'plato', 'tcen_B')
        if nombre == 'servo_hombro':
            seg = 9
            llega(['servo_H'], (0, 70, 0), 15, 65)
            atornillar(['tpest_H0', 'tpest_H1'], 90, 40)
            pl = [(1, 270, (-210, -180, 150), (10, 0, 55), (-200, -190, 145), (10, 0, 55), 40)]
            E('Servo H en la ventana de la pared', PUNTOS['servo_H'] + Vector((0, 0, 8)), 30, 150)
            E('Eje hacia afuera', PUNTOS['eje_H'], 70, 270)
            E('Pestañas atornilladas', PUNTOS['pest_H'], 120, 270)
        else:
            ver('servo_H', 'tpest_H0', 'tpest_H1')
        if nombre in ('hombro', 'codo'):
            pieza, horn, tc = ('hombro', 'horn_H', 'tcen_H') if nombre == 'hombro' else ('codo', 'horn_C', 'tcen_C')
            if nombre == 'codo':
                ver('horn_H', 'hombro', 'tcen_H', 'servo_C', 'tpest_C0', 'tpest_C1')
            seg = 10
            fuera = Vector((0, -70, 0))
            ruta(pieza, [(1, fuera), (60, fuera), (110, (0, 0, 0))])
            ruta(horn, [(1, fuera * 1.6), (15, fuera * 1.6), (50, fuera), (60, fuera), (110, (0, 0, 0))])
            atornillar([tc], 125, 40)
            punto_horn = Vector(obj[horn]['casa']) + fuera
            if nombre == 'hombro':
                pl = [(1, 300, (-210, -270, 180), (10, -20, 80), (-200, -280, 175), (10, -20, 80), 36)]
                E('Brazo en el agujero redondo del extremo', punto_horn, 25, 70)
                E('El eslabón apunta hacia arriba', PUNTOS['hombro'] + Vector((0, 0, 20)), 115, 300)
            else:
                pl = [(1, 300, (-150, -320, 260), (40, -20, 120), (-140, -330, 255), (40, -20, 120), 34)]
                E('Brazo en el agujero del extremo', punto_horn, 25, 70)
                E('Apuntando al frente (acostado)', PUNTOS['codo'] + Vector((20, 0, 0)), 115, 300)
            E('Tornillo central', Vector(obj[tc]['casa']), 150, 300)
        if nombre == 'servo_codo':
            seg = 9
            ver('horn_H', 'hombro', 'tcen_H')
            llega(['servo_C'], (0, 70, 0), 15, 65)
            atornillar(['tpest_C0', 'tpest_C1'], 90, 40)
            pl = [(1, 270, (-240, -270, 210), (11, -15, 100), (-230, -280, 205), (11, -15, 100), 34)]
            E('Servo C en la ventana de la otra punta', PUNTOS['servo_C'] + Vector((-8, 0, 0)), 35, 270)
            E('Pestañas atornilladas', PUNTOS['pest_C'], 120, 270)
    elif nombre == 'revisar_L':
        seg = 10
        ver('mesa', 'brazo')
        orbita(cam, 1, 300, Vector((20, 0, 0)), 340, 200, 135, 50, 34, hacia=(25, -10, 75))
        E('El eslabón del hombro, de pie', PUNTOS['hombro'], 20)
        E('El del codo, hacia adelante', PUNTOS['codo'], 40)
        E('El brazo forma una L', Vector((40, -30, 150)), 90)
    elif nombre == 'engranes':
        seg = 8
        acostado = math.radians(90)
        lejos = Vector((-150, -60, 60))
        for k, p in (('motriz', (-11.5, 0, 2)), ('seguidor', (9.0, 0, 2))):
            o = obj[k]
            o.hide_render = False
            o.location = Vector(p)
            llaves(o, 'rotation_euler', [(1, (acostado, 0, 0)), (155, (acostado, 0, 0))])
        llaves(obj['motriz'], 'rotation_euler', [(230, (acostado, 0, math.radians(30)))])
        llaves(obj['seguidor'], 'rotation_euler', [(230, (acostado, 0, math.radians(-30)))])
        lj = obj['lija']
        lj.hide_render = False
        lj.rotation_euler = (0, math.radians(10), 0)
        claves = [(1, lejos), (30, Vector((-11, -6, 6)))]
        for i in range(6):
            claves += [(32 + i * 14, Vector((-15, -6, 6))), (39 + i * 14, Vector((-7, -6, 6)))]
        claves += [(125, Vector((-11, -6, 6))), (150, lejos)]
        llaves(lj, 'location', claves)
        ver('mesa')
        pl = [(1, 240, (-60, -160, 120), (0, 0, 2), (-55, -165, 115), (0, 0, 2), 42)]
        E('Si hace falta, lijen un poco los dientes', Vector((-11, 8, 4)), 35, 140)
        E('Deben girar suave juntos', Vector((0, 12, 4)), 160, 240)
    elif nombre in ('servo_pinza', 'motriz', 'seguidor'):
        # La pinza se arma aparte, delante del brazo y más abajo (D)
        ver('mesa', 'brazo')
        mover_a(['placa', 'piv_motriz', 'piv_seguidor'], D)
        if nombre == 'servo_pinza':
            seg = 9
            llega(['servo_P'], (0, 70, 0), 15, 65, D)
            atornillar(['tpest_P0', 'tpest_P1'], 90, 40, base=D)
            pl = [(1, 270, (30, -340, 150), (145, -130, 60), (40, -350, 145), (145, -130, 60), 40)]
            E('Servo P en la ventana de la placa', PUNTOS['servo_P'] + D, 35, 270)
            E('Pestañas atornilladas', PUNTOS['pest_P'] + D + Vector((0, -4, 0)), 120, 270)
        else:
            mover_a(['servo_P', 'tpest_P0', 'tpest_P1'], D)
        if nombre == 'motriz':
            seg = 10
            fuera = Vector((0, -70, 0))
            ruta('motriz', [(1, fuera), (60, fuera), (110, (0, 0, 0))])
            ruta('horn_P', [(1, fuera * 1.6), (15, fuera * 1.6), (50, fuera), (60, fuera), (110, (0, 0, 0))])
            atornillar(['tcen_P'], 125, 40)
            pl = [(1, 300, (50, -350, 130), (148, -130, 55), (60, -360, 125), (148, -130, 55), 40)]
            E('Brazo debajo del agujero central', Vector(obj['horn_P']['casa']) + D + fuera, 25, 70)
            E('Mandíbulas medio abiertas', PUNTOS['mandibulas'] + D + Vector((-10, 0, 0)), 115, 300)
            E('Tornillo central', PUNTOS['motriz'] + D, 150, 300)
        if nombre == 'seguidor':
            seg = 12
            ver('motriz', 'horn_P', 'tcen_P')
            ruta('seguidor', [(1, (0, -60, 0)), (15, (0, -60, 0)), (55, (0, 0, 0))])
            atornillar(['m3'], 60, 45, dist=25, base=D)
            ruta('tuerca', [(1, D + Vector((0, 30, 0))), (105, D + Vector((0, 30, 0))), (140, D)])
            aparece(obj['tuerca'], 105)
            # Antes de apretar se gira para que su mandíbula quede en espejo con la otra; después gira libre
            pv = obj['piv_seguidor']
            llaves(pv, 'rotation_euler', [(1, (0, math.radians(-25), 0)), (150, (0, math.radians(-25), 0)), (195, (0, 0, 0)),
                                          (240, (0, 0, 0)), (265, (0, math.radians(-12), 0)), (290, (0, 0, 0))])
            pl = [(1, 360, (70, -350, 120), (158, -130, 50), (80, -360, 115), (158, -130, 50), 40)]
            E('Tornillo M3 por el engrane y la placa', PUNTOS['m3'] + D, 70, 160)
            E('Tuerca del otro lado de la placa', Vector(obj['tuerca']['casa']) + D, 110, 200)
            E('Mandíbula en espejo con la otra', PUNTOS['mandibulas'] + D + Vector((12, 0, 0)), 200, 360)
            E('Debe girar libre', PUNTOS['seguidor'] + D, 250, 360)
    elif nombre == 'unir_pinza':
        seg = 10
        ver('mesa', 'brazo', 'pinza')
        for k in PINZA:
            ruta(k, [(1, D), (20, D), (110, (0, 0, 0))])
        atornillar(['tplaca0', 'tplaca1'], 130, 40)
        pl = [(1, 300, (-160, -330, 240), (50, -30, 110), (-150, -340, 235), (50, -30, 110), 36)]
        E('La placa, en el extremo del codo', PUNTOS['placa'], 100, 300)
        E('Con los tornillos que indique el docente', Vector(obj['tplaca0']['casa']), 150, 300)
    elif nombre == 'final1':
        seg = 12
        ver('mesa', 'garra')
        orbita(cam, 1, 360, Vector((30, 0, 0)), 370, 230, 120, 480, 36, hacia=(30, -10, 80))
        E('La garra armada', Vector((40, -30, 160)), 30, 330)
    # ---------------- Parte 2: el circuito (Guía 9) ----------------
    elif nombre == 'mesa':
        seg = 9
        ver('mesa', 'garra', 'scables', 'conectores', 'placas', 'fuente', 'fuente_cable', 'plug', 'usb_cable', 'usb')
        mover_a(['plug'], (-30, 40, -3))
        mover_a(['usb'], (-40, 0, 0))
        pl = [(1, 270, (-150, -470, 380), (0, -80, 30), (-130, -450, 360), (0, -80, 30), 32)]
        E('Arduino', PUNTOS['on'], 20)
        E('Protoboard', PUNTOS['fila_Z'], 35)
        E('Los conectores de los servos', PUNTOS['conector_C'], 60)
        E('Fuente de 5 V (desenchufada)', PUNTOS['fuente'], 85)
        E('USB desconectado', PUNTOS['usb'] + Vector((-40, 0, 0)), 110)
    elif nombre.startswith('paso'):
        n = int(nombre[4:])
        hasta_paso(n)
        cerca = {1: ((-130, -340, 180), (-65, -130, 8)), 2: ((160, -270, 180), (20, -100, 8)),
                 3: ((-70, -310, 160), (-34, -100, 8)), 4: ((120, -260, 180), (5, -100, 8)),
                 5: ((100, -260, 180), (-5, -100, 8)), 6: ((80, -260, 180), (-15, -100, 8)), 7: ((60, -260, 180), (-30, -100, 8)),
                 8: ((-40, -340, 210), (-5, -140, 8)), 9: ((130, -310, 180), (10, -125, 8))}
        cam_a, mira = cerca[n]
        orden = {1: (0, 1), 2: (2, 3), 3: (4,), 4: (14, 15, 16), 5: (11, 12, 13), 6: (8, 9, 10), 7: (5, 6, 7),
                 8: tuple(range(17, 29)), 9: (29, 30)}[n]
        f0 = 30
        if n >= 2:
            ver('fuente', 'fuente_cable', 'plug')
            mover_a(['plug'], (-30, 40, -3))
        if n == 2:
            llega(['jack'], (0, 0, 50), 1, 30)
            f0 = 50
            E('Jack hembra: tornillos − y +', PUNTOS['jack'], 30, 120)
        if n == 8:
            for k in ('P', 'C', 'H', 'B'):
                llega([f'pot_{k}', f'pot_{k}_perilla'], (0, 0, 40), 1, 30)
            f0 = 45
        if n == 9:
            llega(['boton'], (0, 0, 40), 1, 30)
            f0 = 45
        cada = 18 if n == 8 else 40
        dur = 16 if n == 8 else 32
        conectar(orden, f0, cada, dur)
        seg = max(8, (f0 + cada * len(orden) + 40) / FPS)
        f1 = round(seg * FPS)
        pl = [(1, f1, cam_a, mira, Vector(cam_a) + Vector((10, -10, -5)), mira, 34)]
        if n == 3:
            E('Fila − de arriba → fila − de abajo', B.hoyo('X1') + Vector((0, 0, 10)), 60)
            E('Las filas + no se unen', PUNTOS['fila_W'], 100)
        if n in (4, 5, 6, 7):
            s = {4: 'B', 5: 'H', 6: 'C', 7: 'P'}[n]
            E(f'Conector del servo {s}', PUNTOS[f'conector_{s}'], 20)
        if n == 8:
            for k, nn in (('P', 'Pinza'), ('C', 'Codo'), ('H', 'Hombro'), ('B', 'Base')):
                E(nn, PUNTOS[f'pot_{k}'], 35)
        if n == 9:
            E('Pulsador sobre la canaleta', PUNTOS['boton'], 35)
    elif nombre == 'final2':
        seg = 11
        ver('todo', 'fuente', 'fuente_cable', 'plug')
        mover_a(['plug'], (-30, 40, -3))
        orbita(cam, 1, 330, Vector((0, -60, 0)), 430, 320, 140, 60, 32, hacia=(0, -60, 40))
        E('El circuito completo', PUNTOS['fila_Z'], 30, 300)
        E('USB y fuente, todavía desconectados', PUNTOS['fuente'], 120, 300)
    # ---------------- Parte 3: el programa (Guía 10) ----------------
    elif nombre in ('usb', 'fuente', 'perillas', 'final'):
        ver('todo', 'fuente', 'fuente_cable', 'plug', 'usb', 'usb_cable')
        if nombre == 'usb':
            seg = 7
            mover_a(['plug'], (-30, 40, -3))
            ruta('usb', [(1, (-40, 0, 0)), (20, (-40, 0, 0)), (60, (0, 0, 0))])
            led_on(70, seg * FPS)
            pl = [(1, 210, (-310, -340, 210), (-90, -140, 10), (-300, -345, 205), (-90, -140, 10), 38)]
            E('La fuente, desenchufada', PUNTOS['fuente'], 1, 60)
            E('USB a la computadora', PUNTOS['usb'], 40)
            E('Se enciende la luz ON', PUNTOS['on'], 80)
        elif nombre == 'fuente':
            seg = 7
            led_on(1, seg * FPS)
            ruta('plug', [(1, (-30, 40, -3)), (20, (-30, 40, -3)), (60, (-20, 0, 0)), (90, (0, 0, 0))])
            pl = [(1, 210, (250, -280, 230), (60, -60, 10), (240, -285, 225), (60, -60, 10), 30)]
            E('Enchufen la fuente de 5 V', PUNTOS['fuente'], 15, 100)
            E('En su jack hembra', PUNTOS['jack'], 60)
        elif nombre == 'perillas':
            # Una perilla a la vez, despacio: base, hombro, codo y pinza
            seg = 26
            led_on(1, round(seg * FPS))
            orden = [('B', 'Perilla de la base', 90, 140, 1), ('H', 'Perilla del hombro', 90, 115, 190),
                     ('C', 'Perilla del codo', 90, 120, 380), ('P', 'Perilla de la pinza', 60, 85, 570)]
            claves = [(1, {'B': 90, 'H': 90, 'C': 90, 'P': 60})]
            for n, txt, a0, a1, f0 in orden:
                giro = lambda a, a0=a0: (0, 0, math.radians(-(a - a0) * 1.5))
                llaves(obj[f'pot_{n}_perilla'], 'rotation_euler', [(f0 + 10, giro(a0)), (f0 + 60, giro(a1)),
                                                                   (f0 + 100, giro(a1)), (f0 + 150, giro(a0))])
                claves += [(f0 + 10, {n: a0}), (f0 + 60, {n: a1}), (f0 + 100, {n: a1}), (f0 + 150, {n: a0})]
                pl.append((f0, f0 + 189, (-150, -400, 300), (10, -70, 55), (-140, -405, 295), (10, -70, 55), 31))
                E(txt, PUNTOS[f'pot_{n}'], f0 + 5, f0 + 160)
            articular(obj, claves)
            pl[-1] = (pl[-1][0], round(seg * FPS)) + pl[-1][2:]
        else:
            seg = 11
            led_on(1, round(seg * FPS))
            articular(obj, [(1, {'B': 90, 'H': 90, 'C': 90, 'P': 60}), (70, {'B': 130, 'P': 85}),
                            (140, {'H': 110, 'C': 110}), (200, {'P': 35}), (260, {'B': 70, 'H': 90, 'C': 90}),
                            (320, {'B': 90, 'P': 60})])
            orbita(cam, 1, 330, Vector((0, -40, 0)), 450, 300, 130, 60, 32, hacia=(10, -50, 60))
            E('Cada perilla mueve su articulación', Vector((40, -30, 150)), 30, 300)
    else:
        raise SystemExit('Toma desconocida: ' + nombre)
    if pl:
        planos(cam, pl)
    return round(seg * FPS), etiquetas, efectos, pl, fx


def pref_obj(obj, p):
    return [k for k in obj if k.startswith(p)]


TOMAS = ['piezas', 'centrar', 'servo_base', 'plato', 'servo_hombro', 'hombro', 'servo_codo', 'codo', 'revisar_L', 'engranes',
         'servo_pinza', 'motriz', 'seguidor', 'unir_pinza', 'final1',
         'mesa', 'paso1', 'paso2', 'paso3', 'paso4', 'paso5', 'paso6', 'paso7', 'paso8', 'paso9', 'final2',
         'usb', 'fuente', 'perillas', 'final']

if __name__ == '__main__':
    obj = preparar()
    cam = escena((960, 540) if PRUEBA else (1280, 720) if HD720 else (1920, 1080), mesa_centro=(0, 0))
    bpy.context.scene.world.color = (0.24, 0.255, 0.275)
    for nombre in TOMAS_PEDIDAS or TOMAS:
        cuadros, etiquetas, efectos, pl, puntos_fx = toma(nombre, obj, cam)
        renderizar(SALIDA, nombre, cuadros, etiquetas, efectos, pl, cam, puntos_fx, prueba=PRUEBA)
