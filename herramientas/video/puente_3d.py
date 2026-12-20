# Animación 3D del puente levadizo (guías 7, 8 y 9 prácticas) para los videos paso a paso.
#   - El armado (Guía 7): la base de 50 × 30 cm con el río de 16,4 cm dibujado a lápiz, las orillas A (derecha) y B
#     (izquierda) con el borde de la ranura sobre la línea, los servos acostados en su cajón, el brazo de un solo lado
#     apuntando al río, las hojas cerradas con un libro debajo de la punta, las torres (semáforo en la A, buzzer en la
#     B) y el soporte del sensor delante de la orilla A.
#   - El circuito (Guía 8): los cables de cada torre salen por atrás; los de la orilla B (buzzer y servo izquierdo)
#     cruzan el río por el borde de atrás de la base, pegados con cinta.
#   - Las pruebas (Guía 9): el verde, el barco frente al sensor, amarillo con la alarma, rojo, las hojas en espejo
#     (0° → 75° con el programa de la Guía 6) y otra vez el verde.
# Las piezas impresas salen de herramientas/puente_stl.py (las mismas formas que hacen los STL), el servo y el sensor
# de herramientas/verificar_puente_stl.py y el circuito del diagrama oficial (datos_circuito.py --proyecto puente):
# cada cable va al mismo agujero que en la Guía 8.
# Dónde van el Arduino y la protoboard: propuesta para revisar con el docente (las guías no lo dicen). Van sobre la mesa,
# a la derecha de la base, junto a la orilla A: en la base no caben al lado de la orilla.
# Uso: blender --background --factory-startup --python puente_3d.py -- <salida> <carpeta de datos> [toma …] [--prueba] [--720]
import sys, os, json, math, bpy
from mathutils import Vector, Matrix

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from comun_3d import *                                     # noqa: E402,F403

args = sys.argv[sys.argv.index('--') + 1:]
PRUEBA = '--prueba' in args
HD720 = '--720' in args
args = [a for a in args if not a.startswith('--')]
SALIDA, DATOS, TOMAS_PEDIDAS = args[0], args[1], args[2:]

# ---------------- medidas (mm; x a lo largo de la base, y hacia atrás, z hacia arriba; la mesa en z = 0) ----------------
ZB = 5.0                                   # grosor de la base (MDF delgado o cartón grueso)
BX, BY = 250.0, 150.0                      # la base: 50 × 30 cm
RIO = 82.0                                 # medio río: 8,2 cm a cada lado del centro
OX = RIO + 30                              # centro de cada orilla (60 de ancho, el borde de la ranura sobre la línea)
EJE_X, EJE_Z = -16.85, 23.4                # eje del servo en la orilla A (verificar_puente_stl.py)
PIVOTE = {s: Vector((s * (OX + EJE_X), 0, ZB + EJE_Z)) for s in (1, -1)}
TORRE = {1: Vector((OX - 11, 29.7, ZB + 30)), -1: Vector((-(OX - 11), 29.7, ZB + 30))}
SOP = Vector((RIO, -68.0, ZB))             # soporte del sensor: la placa sobre la línea, tocando el frente de la orilla A
ANGULO_ARRIBA = 75                         # el programa de la Guía 6
GRIS_ORILLA, NARANJA_HOJA, GRIS_TORRE, VERDE_SOP = '#9CA3AF', '#C2783C', '#E5E7EB', '#22A04B'
LAPIZ = '#334155'

Z_ARD, Z_HEADER, Z_BB = 3.6, 12.1, 8.5
COLOR_3D = {'#d62828': '#DC2626', '#2b2b2b': '#1F2937', '#7b2cbf': '#7C3AED', '#00a6a6': '#0D9488',
            '#f77f00': '#F97316', '#7a4a1e': '#78350F', '#f4c430': '#EAB308', '#1d4ed8': '#2563EB', '#2b9348': '#16A34A',
            '#4cc9f0': '#38BDF8', '#e9c46a': '#EAB308'}
LED_ON = {'r': '#FF3B3B', 'a': '#FFD21F', 'v': '#3DFF6E'}
LED_OFF = {'r': '#7F1D1D', 'a': '#854D0E', 'v': '#14532D'}
PUNTOS = {}
NODO = []


def piezas_impresas():
    """PIEZAS y crear() de puente_stl.py, sin exportar nada."""
    texto = open(os.path.join(os.path.dirname(AQUI), 'puente_stl.py'), encoding='utf-8').read()
    texto = texto[:texto.index('for nombre, (pieza, espejo) in')]
    espacio = {'__name__': 'piezas'}
    exec(texto, espacio)
    return espacio


def impresa(F, pieza, espejo, nombre):
    """Como puente_stl.py: une los sólidos y resta los huecos (el espejo es Escala X −1 en Tinkercad)."""
    formas = [F['crear'](f, espejo) for f in F['PIEZAS'][pieza]]
    solidos = [o for o, h in formas if not h]
    huecos = [o for o, h in formas if h]
    base = solidos[0]
    for o in solidos[1:]:
        booleana(base, o, 'UNION')
    for o in huecos:
        booleana(base, o, 'DIFFERENCE')
    base.name = nombre
    return fijar(base)


def en_orilla(s, p):
    """Un punto de la orilla A (s = 1) o, en espejo, de la orilla B (s = −1), en el mundo."""
    return Vector((s * (OX + p[0]), p[1], ZB + p[2]))


def cx(s, x0, x1, y0, y1, z0, z1):
    """caja_de en coordenadas de la orilla A, llevada a la orilla del lado s."""
    a, b = en_orilla(s, (x0, y0, z0)), en_orilla(s, (x1, y1, z1))
    return caja_de(min(a.x, b.x), max(a.x, b.x), a.y, b.y, a.z, b.z)


def bx(s, p0, p1, r, v=16):
    return barra(en_orilla(s, p0), en_orilla(s, p1), r, v)


# ---------------- el circuito de la Guía 8, sobre la mesa a la derecha de la base ----------------
class Nodo:
    """El Arduino con su protoboard, como en el diagrama: la parte de arriba del dibujo (las filas + y − de arriba y los
    pines digitales) mira hacia atrás y la de abajo (5V, GND y las filas de abajo), hacia adelante."""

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

    def punta(self, k, cual=-1):
        p = self.c['cables_mm'][k]['puntos'][cual]
        return self.W(p, self.en_placa(p) or 10.0)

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

    def cables(self, indices):
        """Cables entre agujeros y pines por el camino del diagrama, un poco arriba de la placa."""
        objs = {}
        for k in indices:
            c = self.c['cables_mm'][k]
            pts = [(px, min(max(py, 40), 117)) for px, py in c['puntos']]
            pts[0], pts[-1] = c['puntos'][0], c['puntos'][-1]
            za, zb = self.en_placa(pts[0]), self.en_placa(pts[-1])
            a, b = self.W(pts[0], za), self.W(pts[-1], zb)
            alto = max(za, zb) + 14.5 + (k % 3) * 1.6
            if len(pts) == 2:
                camino = [a + Vector((0, 0, 12)), a + Vector((0, 0, 18)), b + Vector((0, 0, 18)), b + Vector((0, 0, 12))]
            else:
                camino = [a + Vector((0, 0, 12)), a + Vector((0, 0, 16))] + [self.W(p, alto) for p in pts[1:-1]]
                camino += [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))]
            nombre = f'cable_{k:02d}'
            objs[nombre] = curva(nombre, camino, 0.85, COLOR_3D.get(c['color'].lower(), c['color']))
            for j, p in enumerate((a, b)):
                objs[f'{nombre}_p{j}'] = pintar(caja(2.5, 2.5, 12, p.x, p.y, p.z + 6), '#111827')
        return objs


def largo(puntos):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(puntos, puntos[1:]))


def tendido(nombre, a, b, por, color, corte=None, radio=0.85):
    """Cable con conector en 'a' (la punta hembra en la pata de una pieza, o la punta macho en el conector del servo):
    pasa por 'por' y entra parado en 'b' (un agujero de la protoboard o un pin del Arduino). corte: cuántos puntos de
    'por' forman la punta que ya viene puesta (la fracción del cable se guarda en PUNTOS['frac'])."""
    a, b = Vector(a), Vector(b)
    camino = [a] + [Vector(p) for p in por] + [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))]
    objs = {nombre: curva(nombre, camino, radio, color)}
    d = (camino[1] - a).normalized()
    objs[nombre + '_p0'] = pintar(barra(a - d * 1, a + d * 13, 1.45, 4), '#111827')
    objs[nombre + '_p1'] = pintar(caja(2.5, 2.5, 12, b.x, b.y, b.z + 6), '#111827')
    if corte:
        PUNTOS.setdefault('frac', {})[nombre] = largo(camino[:corte + 1]) / largo(camino)
    return objs


# ---------------- piezas ----------------
def servo(s, nombre):
    """SG90 acostado en el cajón de la orilla (verificar_puente_stl.py): las pestañas contra el escalón, la parte del eje en
    la ventana y el eje (blanco) asomando en la ranura."""
    zc = EJE_Z
    partes = [pintar(cx(s, -22.75, -0.25, 15.7, 38.4, zc - 5.9, zc + 5.9), '#1D4ED8'),
              pintar(cx(s, -27.45, 4.45, 20.0, 22.5, zc - 5.9, zc + 5.9), '#1D4ED8'),
              pintar(bx(s, (EJE_X, 11.7, zc), (EJE_X, 15.7, zc), 5.9, 32), '#1D4ED8'),
              pintar(cx(s, EJE_X, EJE_X + 8.8, 11.7, 15.7, zc - 2.5, zc + 2.5), '#1D4ED8'),
              pintar(cx(s, -20, -4, 24, 36, zc + 5.9, zc + 6.0), '#F8FAFC'),              # la etiqueta
              pintar(bx(s, (EJE_X, 8.5, zc), (EJE_X, 11.7, zc), 2.3, 24), '#F8FAFC')]      # el eje
    return juntar(partes, nombre)


def cable_servo(s, nombre):
    """El cable de 3 hilos sale del servo, va por el canal y sale por atrás de la orilla hasta su conector, en la base."""
    objs = {}
    for i, col in enumerate(('#78350F', '#DC2626', '#F97316')):         # café, rojo, naranja
        dx = (i - 1) * 1.15
        pts = [en_orilla(s, (-0.5, 33.9, EJE_Z + dx)), en_orilla(s, (3.95, 33.9, EJE_Z + dx)),
               en_orilla(s, (5.5 + dx, 38, EJE_Z)), en_orilla(s, (5.5 + dx, 46, EJE_Z)),
               en_orilla(s, (5.5 + dx, 52, 6)), en_orilla(s, (5.5 + dx, 56, 1.0)), en_orilla(s, (5.5 + dx, 62, 1.0))]
        objs[f'{nombre}_{i}'] = curva(f'{nombre}_{i}', pts, 0.55, col)
    c = en_orilla(s, (5.5, 66, 1.3))
    objs[nombre + '_conector'] = pintar(caja(7.6, 8, 2.6, c.x, c.y, c.z + 0.3), '#111827')
    PUNTOS[f'conector_{s}'] = en_orilla(s, (5.5, 70, 1.6))
    return objs


def brazo(s, nombre):
    """El brazo de un solo lado, acostado y apuntando al río, con su tornillo en el centro."""
    zc = EJE_Z
    partes = [pintar(bx(s, (EJE_X, 7.0, zc), (EJE_X, 11.4, zc), 3.4, 24), '#F8FAFC'),
              pintar(cx(s, EJE_X - 17, EJE_X, 7.0, 8.6, zc - 2.4, zc + 2.4), '#F8FAFC')]
    b = juntar(partes, nombre)
    t = pintar(bx(s, (EJE_X, 6.4, zc), (EJE_X, 7.0, zc), 1.7, 12), '#64748B')
    return con_origen(b, PIVOTE[s]), con_origen(t, PIVOTE[s])


def led(color, z, mat_lente):
    """LED de 5 mm metido por dentro de la torre del semáforo: la lente asoma por su agujero (x = 17 a 19 de la torre) y
    las patas van hacia adentro (la larga, la +, en y = +1,27)."""
    T = TORRE[1]
    p = lambda x, y, zz: T + Vector((x, y, zz))
    lente = [pintar(barra(p(14.5, 0, z), p(21.2, 0, z), 2.5, 20), mat_lente), pintar(barra(p(13.6, 0, z), p(14.5, 0, z), 2.9, 20), mat_lente),
             pintar(fijar(bola(2.5, p(21.2, 0, z), segmentos=16)), mat_lente)]
    patas = [pintar(barra(p(13.6, 1.27, z), p(6.0, 1.27, z), 0.25, 6), '#CBD5E1'),
             pintar(barra(p(13.6, -1.27, z), p(7.5, -1.27, z), 0.25, 6), '#CBD5E1')]
    o = juntar(lente + patas, f'led_{color}')
    PUNTOS[f'led_{color}'] = p(23, 0, z)
    PUNTOS[f'patas_{color}'] = (p(6.0, 1.27, z), p(7.5, -1.27, z))      # larga, corta
    return con_origen(o, p(14, 0, z))


def buzzer():
    """Buzzer metido por dentro en el agujero del techo de la torre del buzzer (orilla B); las patas hacia abajo."""
    T = TORRE[-1]
    partes = [pintar(cil(6.0, T.z + 36.5, T.z + 45, T.x, T.y, 32), '#111827'),
              pintar(cil(1.2, T.z + 45, T.z + 45.1, T.x, T.y, 16), '#374151')]
    patas = []
    for x in (-3.8, 3.8):                                                    # + y −
        partes.append(pintar(barra(T + Vector((x, 0, 36.5)), T + Vector((x, 0, 31.5)), 0.3, 6), '#D1D5DB'))
        patas.append(T + Vector((x, 0, 31.5)))
    PUNTOS['patas_bz'] = patas
    PUNTOS['buzzer'] = T + Vector((0, 0, 47))
    return con_origen(juntar(partes, 'buzzer'), T + Vector((0, 0, 40)))


def hcsr04():
    """HC-SR04 metido por detrás del soporte (verificar_puente_stl.py): la placa pegada a la cara de atrás, los ojos por
    sus agujeros y los pines hacia arriba (Vcc, Trig, Echo y GND)."""
    S = SOP
    q = lambda x, y, z: S + Vector((x, y, z))
    partes = [pintar(caja_de(S.x + 2, S.x + 3.6, S.y - 22.5, S.y + 22.5, S.z + 3.5, S.z + 23.5), '#1E3A8A')]
    for y in (13, -13):
        partes.append(pintar(barra(q(-10, y, 15), q(2, y, 15), 8, 32), '#CBD5E1'))
        partes.append(pintar(barra(q(-10.1, y, 15), q(-9, y, 15), 6, 24), '#475569'))
    partes.append(pintar(caja_de(S.x + 3.6, S.x + 6, S.y - 5.75, S.y + 5.75, S.z + 5, S.z + 9.7), '#E2E8F0'))
    partes.append(pintar(caja_de(S.x + 2.2, S.x + 4.8, S.y - 5.2, S.y + 5.2, S.z + 23.5, S.z + 26), '#111827'))
    pines = []
    for y in (3.81, 1.27, -1.27, -3.81):                                     # Vcc, Trig, Echo, GND
        partes.append(pintar(barra(q(3.5, y, 26), q(3.5, y, 30), 0.32, 6), '#D4AF37'))
        pines.append(q(3.5, y, 30))
    PUNTOS['pines_hc'] = pines
    PUNTOS['ojos'] = q(-10, 13, 15)
    return con_origen(juntar(partes, 'hc'), q(3, 0, 13))


def lapiz():
    return juntar([pintar(barra((0, 0, 0), (0, 0, 8), 1.6, 12), LAPIZ), pintar(barra((0, 0, 8), (0, 0, 150), 3.6, 6), '#F59E0B'),
                   pintar(barra((0, 0, 150), (0, 0, 162), 3.7, 16), '#F472B6')], 'lapiz')


def regla():
    partes = [pintar(caja(320, 28, 1.6, 0, 0, 0.8), '#FDE68A')]
    for i in range(31):
        lg = 9 if i % 5 == 0 else 5
        partes.append(pintar(caja(0.7, lg, 0.2, -150 + i * 10, 14 - lg / 2, 1.7), '#1F2937'))
    return juntar(partes, 'regla')


def libro(x0):
    """Un libro (o una caja) que sostiene la punta de la hoja mientras se enfría la silicona."""
    top = ZB + 26
    partes = [pintar(caja_de(x0 - 25, x0 + 25, -62, 16, ZB, ZB + 2.5), '#7C3AED'),
              pintar(caja_de(x0 - 25, x0 + 25, -62, 16, top - 2.5, top), '#7C3AED'),
              pintar(caja_de(x0 - 25, x0 - 22.5, -62, 16, ZB, top), '#7C3AED'),
              pintar(caja_de(x0 - 22.5, x0 + 24, -61, 15, ZB + 2.5, top - 2.5), '#F8FAFC')]
    return juntar(partes, 'libro')


def linea(nombre, puntos, color=LAPIZ, r=0.9):
    return curva(nombre, [Vector((x, y, ZB + 0.3)) for x, y in puntos], r, color, recta=True)


def rect_pts(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


# ---------------- armar todo ----------------
def preparar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = {}
    obj['mesa'] = pintar(caja_de(-800, 800, -560, 560, -5, 0), '#E7D9C1')
    F = piezas_impresas()

    # La base y el río (16,4 cm): las marcas a lápiz del centro y de los 8,2 cm, y las dos líneas
    obj['base'] = pintar(caja_de(-BX, BX, -BY, BY, 0, ZB), '#C8A27A')
    obj['rio'] = pintar(caja_de(-RIO + 1, RIO - 1, -BY, BY, ZB, ZB + 0.15), mat_alfa('#60A5FA', 0.35))
    trazos = {'centro_f': [(0, -BY), (0, -BY + 12)], 'marca_d': [(RIO, -BY), (RIO, -BY + 12)],
              'marca_i': [(-RIO, -BY), (-RIO, -BY + 12)], 'rio_d': [(RIO, -BY), (RIO, BY)], 'rio_i': [(-RIO, -BY), (-RIO, BY)],
              'contorno_A': rect_pts(RIO, RIO + 60, -44, 44), 'contorno_B': rect_pts(-RIO - 60, -RIO, -44, 44)}
    for n, pts in trazos.items():
        obj[f'lin_{n}'] = linea(f'lin_{n}', pts)
    PUNTOS['trazos'] = trazos
    obj['lapiz'] = lapiz()
    obj['regla'] = regla()

    # Las orillas (puente_stl.py): A a la derecha del río y B, en espejo, a la izquierda
    for s, n in ((1, 'A'), (-1, 'B')):
        o = impresa(F, 'orilla', s < 0, f'orilla_{n}')
        mover(o, Matrix.Translation((s * OX, 0, ZB)))
        obj[f'orilla_{n}'] = con_origen(pintar(o, GRIS_ORILLA), (s * OX, 0, ZB))
        for i, (x, y) in enumerate(((OX + 31, -30), (OX + 31, 30))):
            obj[f'gota_orilla_{n}{i}'] = gota_silicona((s * x, y, ZB + 1.6), 3.5)
        # El servo, su cable con el conector, el brazo y la hoja
        obj[f'servo_{n}'] = con_origen(servo(s, f'servo_{n}'), en_orilla(s, (-11.5, 27, EJE_Z)))
        for k, c in cable_servo(s, f'scable_{n}').items():
            obj[k] = c
        for i, x in enumerate((-27, 4)):
            obj[f'gota_pest_{n}{i}'] = gota_silicona(en_orilla(s, (x, 21.25, EJE_Z + 6.2)), 2.6)
        obj[f'brazo_{n}'], obj[f'tornillo_{n}'] = brazo(s, f'brazo_{n}')
        h = impresa(F, 'hoja', s < 0, f'hoja_{n}')
        mover(h, Matrix.Translation((s * 42, -16, ZB + 22)))
        obj[f'hoja_{n}'] = con_origen(pintar(h, NARANJA_HOJA), PIVOTE[s])
        # El soporte de impresión, debajo de la oreja (con la hoja impresa boca abajo, la parte de la oreja que sale del
        # tablero queda en el aire): un bloque que se quita
        sp = pintar(cx(s, -30, -12, 3, 7, 30, 36), mat_alfa('#F8FAFC', 0.85))
        obj[f'soporte_imp_{n}'] = con_origen(sp, PIVOTE[s])
        obj[f'gota_brazo_{n}'] = gota_silicona(en_orilla(s, (-27, 7.2, 26.5)), 2.4)
        PUNTOS[f'eje_{n}'] = en_orilla(s, (EJE_X, 8.5, EJE_Z))
        PUNTOS[f'ventana_{n}'] = en_orilla(s, (-11.5, 17.5, 30))
        PUNTOS[f'ranura_{n}'] = en_orilla(s, (-30, 9, 30))
        PUNTOS[f'camino_{n}'] = en_orilla(s, (5, -25, 30))
        PUNTOS[f'cajon_{n}'] = en_orilla(s, (-11.5, 30, 30))
        PUNTOS[f'canal_{n}'] = en_orilla(s, (5.5, 44, 24))
        PUNTOS[f'pestana_{n}'] = en_orilla(s, (-27, 21.25, 29.3))
        PUNTOS[f'oreja_{n}'] = en_orilla(s, (-40, 5, 30))
        PUNTOS[f'punta_{n}'] = Vector((s * 10, -16, ZB + 30))
        PUNTOS[f'brazo_{n}'] = en_orilla(s, (EJE_X - 12, 7.8, EJE_Z + 2.4))
    obj['libro'] = libro(18)

    # Las torres: el semáforo en la A (los LEDs hacia afuera) y el buzzer en la B, justo detrás de la ranura
    for s, n, pieza in ((1, 'S', 'torre_semaforo'), (-1, 'Z', 'torre_buzzer')):
        t = impresa(F, pieza, False, f'torre_{n}')
        mover(t, Matrix.Translation(TORRE[s]))
        obj[f'torre_{n}'] = con_origen(pintar(t, GRIS_TORRE), TORRE[s])
        v = impresa(F, pieza, False, f'torre_{n}_v')
        mover(v, Matrix.Translation(TORRE[s]))
        obj[f'torre_{n}_v'] = con_origen(pintar(v, mat_alfa('#CBD5E1', 0.35)), TORRE[s])
    for c, z in (('r', 34), ('a', 26), ('v', 18)):
        obj[f'led_{c}'] = led(c, z, mat_propio(f'mled_{c}', LED_OFF[c]))
    obj['buzzer'] = buzzer()
    # Cinta en las patas largas y en la + del buzzer
    for c in 'rav':
        p = PUNTOS[f'patas_{c}'][0]
        obj[f'cinta_pata_{c}'] = pintar(caja(4, 1.2, 3.4, p.x + 3.5, p.y + 0.4, p.z), '#F8FAFC')
    p = PUNTOS['patas_bz'][0]
    obj['cinta_bz'] = pintar(caja(1.2, 3.4, 4, p.x, p.y, p.z + 2), '#F8FAFC')

    # El soporte del sensor (la placa sobre la línea del río, el pie hacia afuera) y el sensor
    sp = impresa(F, 'soporte_sensor', False, 'soporte_s')
    mover(sp, Matrix.Translation(SOP))
    obj['soporte_s'] = con_origen(pintar(sp, VERDE_SOP), SOP)
    obj['hc'] = hcsr04()
    for i, (x, y, z) in enumerate(((12, -20, 3.2), (12, 20, 3.2))):
        obj[f'gota_sop{i}'] = gota_silicona(SOP + Vector((x, y, z)), 3.2)
    for i, (y, z) in enumerate(((-21, 5.5), (21, 5.5), (-21, 21.5), (21, 21.5))):
        obj[f'gota_hc{i}'] = gota_silicona(SOP + Vector((4.2, y, z)), 1.8)
    PUNTOS['placa_sop'] = SOP + Vector((0, 0, 28))
    PUNTOS['pie_sop'] = SOP + Vector((16, -10, 3))
    PUNTOS['hc'] = SOP + Vector((3.6, -12, 20))

    # El barco: una caja pequeña
    obj['barco'] = pintar(caja_de(-25, 25, -35, 35, ZB, ZB + 38), '#F59E0B')
    obj['barco'] = con_origen(obj['barco'], (0, 0, ZB))

    # Afuera, a la derecha de la base: el Arduino y la protoboard del diagrama
    B = Nodo(DATOS, 219.0, 128.5)
    NODO.append(B)
    obj['arduino'] = B.arduino()
    obj['protoboard'] = B.protoboard()
    x, y, w, h = B.c['ard']['caja']
    ub = B.W((x - 1, y + 15.5), Z_ARD + 5.5)
    ua = ub + Vector((-14, 0, 0))
    obj['usb'] = pintar(barra(ub, ua, 6.5, 4), '#374151')
    obj['usb_cable'] = curva('usb_cable', [ua, ua + Vector((-8, 4, -2)), Vector((ua.x - 10, 200, 3)), Vector((ua.x, 420, 3))], 2.2, '#374151')
    PUNTOS['on'] = B.W((x + 66, y + 33), Z_ARD + 2)
    PUNTOS['usb'] = ub
    jb = B.W((x - 1, y + 45.5), Z_ARD + 5.5)
    ja = jb + Vector((-16, 0, 0))
    el = Vector((330, -185, 0))
    elim = [pintar(barra(jb, ja, 4, 16), '#111827'),
            pintar(caja_de(el.x - 24, el.x + 24, el.y - 18, el.y + 18, 0, 30), '#1F2937')]
    obj['eliminador'] = juntar(elim, 'eliminador')
    obj['elim_cable'] = curva('elim_cable', [ja, ja + Vector((-8, 0, -3)), Vector((ja.x - 12, -40, 2)), Vector((el.x - 30, el.y + 30, 2)),
                                             Vector((el.x - 24, el.y, 12))], 1.8, '#1F2937')
    PUNTOS['jack'] = jb
    PUNTOS['elim'] = el + Vector((0, 0, 30))

    # Resistencias de 220 Ω (C12–C16, C17–C21, C22–C26) y el botón (B2, E2, B4, E4)
    for i, (a, b) in enumerate((('C12', 'C16'), ('C17', 'C21'), ('C22', 'C26'))):
        pa, pb = B.hoyo(a), B.hoyo(b)
        m = (pa + pb) / 2
        partes = [pintar(barra(m + Vector((-3.2, 0, 3.2)), m + Vector((3.2, 0, 3.2)), 1.25, 16), '#E9D5A8')]
        for j, col in enumerate(('#DC2626', '#DC2626', '#78350F', '#D4AF37')):
            xx = -2.2 + j * 1.3
            partes.append(pintar(barra(m + Vector((xx, 0, 3.2)), m + Vector((xx + 0.5, 0, 3.2)), 1.32, 16), col))
        for p, sgn in ((pa, 1), (pb, -1)):
            partes.append(pintar(barra(p + Vector((0, 0, -1)), p + Vector((0, 0, 3.2)), 0.3, 6), '#CBD5E1'))
            partes.append(pintar(barra(p + Vector((0, 0, 3.2)), m + Vector((-sgn * 3.2, 0, 3.2)), 0.3, 6), '#CBD5E1'))
        obj[f'res_{i + 1}'] = juntar(partes, f'res_{i + 1}')
        PUNTOS[f'res_{i + 1}'] = m + Vector((0, 0, 4.5))
    c = (B.hoyo('B2') + B.hoyo('E4')) / 2
    obj['boton'] = juntar([pintar(caja(6.2, 6.2, 3.4, c.x, c.y, Z_BB + 1.7), '#111827')] +
                          [pintar(barra((p.x, p.y, Z_BB - 1), (p.x, p.y, Z_BB + 0.5), 0.4, 6), '#D1D5DB')
                           for p in (B.hoyo('B2'), B.hoyo('E2'), B.hoyo('B4'), B.hoyo('E4'))], 'boton')
    obj['boton_tapa'] = con_origen(pintar(cil(1.75, Z_BB + 3.4, Z_BB + 5.2, c.x, c.y, 24), '#7C2D12'), (c.x, c.y, Z_BB + 3.4))
    PUNTOS['boton'] = c + Vector((0, 0, 6))

    # ---- los cables ----
    for k, o in B.cables([0, 1, 2, 3, 6, 9, 12, 15, 16, 17]).items():
        obj[k] = o
    cs = B.c['cables_mm']
    col = lambda k: COLOR_3D[cs[k]['color']]
    # Pasos 2 a 4: cada LED con 2 cables macho–hembra (pata corta → fila −, pata larga → fila A); salen por atrás de la
    # torre, bajan por atrás de la orilla A y van por la base y la mesa, por detrás de la protoboard.
    T = TORRE[1]
    for i, (c, k_corta, k_larga) in enumerate((('r', 4, 5), ('a', 7, 8), ('v', 10, 11))):
        larga, corta = PUNTOS[f'patas_{c}']
        for j, (a, k) in enumerate(((corta, k_corta), (larga, k_larga))):
            n = i * 2 + j
            xo = -4.5 + n * 1.8
            d = n * 2.2
            b = B.punta(k)
            por = [a + Vector((-14, 0, 0)), T + Vector((xo, 6, 7)), T + Vector((xo, 13.5, 4)), T + Vector((xo, 16.5, 4)),
                   Vector((T.x + xo, 47.5, ZB + 1.6)), Vector((T.x + xo, 84 + d, ZB + 1.3)), Vector((244, 84 + d, ZB + 1.3)),
                   Vector((257, 84 + d, 1.4)), Vector((b.x, 84 + d, 2)), Vector((b.x, b.y + 12, 18))]
            for nn, o in tendido(f'cable_{k:02d}', a, b, por, col(k), corte=4).items():
                obj[nn] = o
    # Paso 5: el buzzer (+ → A8, − → fila −): baja por atrás de la orilla B y cruza el río por el borde de atrás
    Tz = TORRE[-1]
    for i, k in enumerate((13, 14)):
        a = PUNTOS['patas_bz'][i]
        xo = -1.5 + i * 3
        d = i * 2.2
        b = B.punta(k)
        por = [a + Vector((0, 0, -14)), Tz + Vector((xo, 6, 7)), Tz + Vector((xo, 13.5, 4)), Tz + Vector((xo, 16.5, 4)),
               Vector((Tz.x + xo, 47.5, ZB + 1.6)), Vector((Tz.x + xo, 136 + d, ZB + 1.3)), Vector((244, 136 + d, ZB + 1.3)),
               Vector((257, 136 + d, 1.4)), Vector((b.x, 100 + d, 2)), Vector((b.x, b.y + 12, 18))]
        for nn, o in tendido(f'cable_{k:02d}', a, b, por, col(k), corte=4).items():
            obj[nn] = o
    # Paso 7: el sensor (Vcc → fila +, Trig → D7, Echo → D8, GND → fila −), por el pie y por la base, hasta la mesa
    for i, k in enumerate((21, 18, 19, 20)):
        a = PUNTOS['pines_hc'][i]
        d = i * 2.4
        b = B.punta(k)
        por = [a + Vector((0, 0, 14)), a + Vector((7, 0, 20)), Vector((SOP.x + 26, a.y, ZB + 1.6)), Vector((150, -60 + d, ZB + 1.3)),
               Vector((244, -60 + d, ZB + 1.3)), Vector((257, -60 + d, 1.4)), Vector((b.x - 4, -20 + d, 2)), Vector((b.x, 4, 26)),
               Vector((b.x, b.y - 8, 26))]
        for nn, o in tendido(f'cable_{k:02d}', a, b, por, col(k)).items():
            obj[nn] = o
    # Pasos 8 y 9: cada servo, de su conector (detrás de su orilla) a la protoboard y al Arduino
    for s, ks, y_paso in ((-1, (25, 26, 27), 124), (1, (24, 23, 22), 108)):
        cn = PUNTOS[f'conector_{s}']
        for i, k in enumerate(ks):
            a = cn + Vector(((i - 1) * 2.54, 0, 0))
            d = i * 2.2
            b = B.punta(k)
            arriba = b.y > 50                                             # D9 y D10, en los pines de arriba del Arduino
            fin = [Vector((b.x, 95 + d, 2)), Vector((b.x, b.y + 12, 20))] if arriba else \
                  [Vector((b.x, 95 + d, 2)), Vector((b.x, 80, 26)), Vector((b.x, b.y + 4, 26))]
            por = [a + Vector((0, 12, 0)), Vector((a.x, y_paso + d, ZB + 1.3)), Vector((244, y_paso + d, ZB + 1.3)),
                   Vector((257, y_paso + d, 1.4))] + fin
            for nn, o in tendido(f'cable_{k:02d}', a, b, por, col(k)).items():
                obj[nn] = o
    # La cinta que pega los cables a la base: por el borde de atrás (cruzando el río) y por adelante (el sensor)
    for j, x in enumerate((-160, -40, 40, 160)):
        obj[f'cinta_atras{j}'] = pintar(caja(14, 26, 0.5, x, 137, ZB + 2.6), mat_alfa('#CBD5E1', 0.75))
    for j, x in enumerate((160, 225)):
        obj[f'cinta_frente{j}'] = pintar(caja(14, 16, 0.5, x, -56, ZB + 2.6), mat_alfa('#CBD5E1', 0.75))
    for j, x in enumerate((180, 230)):
        obj[f'cinta_derecha{j}'] = pintar(caja(14, 34, 0.5, x, 100, ZB + 2.6), mat_alfa('#CBD5E1', 0.75))

    # Para centrar los servos (Guía 7): los dos servos sueltos sobre la mesa, con sus cables a D9/D10 y a las filas
    for n, cxy, ks in (('I', (300, -95), (25, 26, 27)), ('D', (380, -95), (24, 23, 22))):
        x0, y0 = cxy
        partes = [pintar(caja_de(x0 - 11.25, x0 + 11.25, y0 - 5.9, y0 + 5.9, 0, 22.7), '#1D4ED8'),
                  pintar(caja_de(x0 - 15.95, x0 + 15.95, y0 - 5.9, y0 + 5.9, 15.9, 18.4), '#1D4ED8'),
                  pintar(cil(5.9, 22.7, 26.7, x0 - 5.35, y0, 32), '#1D4ED8')]
        obj[f'cen_servo_{n}'] = juntar(partes, f'cen_servo_{n}')
        obj[f'cen_eje_{n}'] = con_origen(juntar([pintar(cil(2.3, 26.7, 29.9, x0 - 5.35, y0, 24), '#F8FAFC'),
                                                 pintar(caja_de(x0 - 5.6, x0 - 5.1, y0 - 2.3, y0, 29.9, 30.0), '#64748B')], f'cen_eje_{n}'),
                                         (x0 - 5.35, y0, 26.7))
        for i, colr in enumerate(('#78350F', '#DC2626', '#F97316')):
            pts = [Vector((x0 + 11.25, y0 + (i - 1) * 1.15, 4.5)), Vector((x0 + 16, y0 + (i - 1) * 1.15, 1.2)),
                   Vector((x0 + 16 + (i - 1) * 1.15, y0 + 20, 1.2)), Vector((x0 + 16 + (i - 1) * 1.15, y0 + 32, 1.2))]
            obj[f'cen_scable_{n}{i}'] = curva(f'cen_scable_{n}{i}', pts, 0.55, colr)
        cn = Vector((x0 + 16, y0 + 36, 1.3))
        obj[f'cen_conector_{n}'] = pintar(caja(7.6, 8, 2.6, cn.x, cn.y, cn.z + 0.3), '#111827')
        obj[f'cen_cinta_{n}'] = pintar(caja(5, 8, 3.8, x0 + 16, y0 + 12, 1.6), '#F8FAFC')
        PUNTOS[f'cen_cinta_{n}'] = Vector((x0 + 16, y0 + 12, 3.5))
        PUNTOS[f'cen_eje_{n}'] = Vector((x0 - 5.35, y0, 30))
        for i, k in enumerate(ks):
            a = cn + Vector(((i - 1) * 2.54, 4, 0.3))
            b = B.punta(k)
            arriba = b.y > 50
            fin = [Vector((b.x, 4, 22)), Vector((b.x, b.y - 8, 24))] if arriba else [Vector((b.x, b.y - 14, 14))]
            por = [a + Vector((0, 10, 0)), Vector((a.x, -35 + i * 2, 2)), Vector((b.x, -25 + i * 2, 2))] + fin
            for nn, o in tendido(f'cen_{k:02d}', a, b, por, col(k)).items():
                obj[nn] = o
            PUNTOS[f'cen_{k:02d}'] = b

    # Herramientas
    obj['pistola'] = pistola_silicona()
    obj['destornillador'] = destornillador()
    guardar_casa(obj)
    return obj


# ---------------- grupos ----------------
def grupos(obj):
    g = {}
    pref = lambda *ps: [k for k in obj if k.startswith(ps)]
    g['rio_lineas'] = ['lin_centro_f', 'lin_marca_d', 'lin_marca_i', 'lin_rio_d', 'lin_rio_i', 'rio']
    g['base'] = ['base'] + g['rio_lineas']
    g['orillas'] = ['orilla_A', 'orilla_B', 'lin_contorno_A', 'lin_contorno_B'] + pref('gota_orilla')
    for n in 'AB':
        g[f'servo{n}'] = [f'servo_{n}'] + pref(f'scable_{n}') + [f'gota_pest_{n}0', f'gota_pest_{n}1']
        g[f'hoja{n}'] = [f'brazo_{n}', f'tornillo_{n}', f'hoja_{n}']
    g['torreS'] = ['torre_S', 'led_r', 'led_a', 'led_v', 'cinta_pata_r', 'cinta_pata_a', 'cinta_pata_v']
    g['torreZ'] = ['torre_Z', 'buzzer', 'cinta_bz']
    g['puntasS'] = [f'cable_{k:02d}' for k in (4, 5, 7, 8, 10, 11)] + [f'cable_{k:02d}_p0' for k in (4, 5, 7, 8, 10, 11)]
    g['puntasZ'] = ['cable_13', 'cable_14', 'cable_13_p0', 'cable_14_p0']
    g['sensor'] = ['soporte_s', 'hc'] + pref('gota_sop', 'gota_hc')
    g['puente'] = (g['orillas'] + g['servoA'] + g['servoB'] + g['hojaA'] + g['hojaB'] + g['torreS'] + g['torreZ'] +
                   g['sensor'])
    g['p1'] = ['mesa'] + g['base'] + g['puente']
    g['placas'] = ['arduino', 'protoboard']
    cab = lambda *ks: pref(*[f'cable_{k:02d}' for k in ks])
    g['paso1'] = cab(0, 1, 2, 3)
    g['paso2'] = cab(4, 5, 6) + ['res_1']
    g['paso3'] = cab(7, 8, 9) + ['res_2']
    g['paso4'] = cab(10, 11, 12) + ['res_3']
    g['paso5'] = cab(13, 14, 15) + pref('cinta_atras')
    g['paso6'] = cab(16, 17) + ['boton', 'boton_tapa']
    g['paso7'] = cab(18, 19, 20, 21) + pref('cinta_frente')
    g['paso8'] = cab(25, 26, 27)
    g['paso9'] = cab(22, 23, 24) + pref('cinta_derecha')
    g['paso10'] = ['eliminador', 'elim_cable']
    g['circuito'] = g['placas'] + sum((g[f'paso{i}'] for i in range(1, 11)), [])
    g['todo'] = g['p1'] + g['circuito']
    g['centrar'] = g['placas'] + cab(0, 1) + pref('cen_')
    return g


# ---------------- animaciones ----------------
def color_led(nombre, valores):
    m = bpy.data.materials[nombre]
    nodo = m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for f, h in valores:
        m.diffuse_color = (*srgb(h), 1)
        m.keyframe_insert('diffuse_color', frame=f)
        nodo.default_value = (*srgb(h), 1)
        nodo.keyframe_insert('default_value', frame=f)


def semaforo(estados, efectos, hasta):
    """estados: [(cuadro, color prendido: 'v', 'a', 'r' o None)]. Prende ese LED (con su brillo en el video) y apaga los
    otros."""
    estados = sorted(estados)
    for c in 'rav':
        color_led(f'mled_{c}', [(f, LED_ON[c] if e == c else LED_OFF[c]) for f, e in estados])
    for (f0, e), (f1, _) in zip(estados, estados[1:] + [(hasta + 1, None)]):
        if e:
            for f in range(f0, f1):
                efectos.setdefault(f, {})[f'led_{e}'] = True


def bips(efectos, tramos):
    for f0, f1 in tramos:
        for f in range(f0, f1):
            efectos.setdefault(f, {})['bip'] = True


def recorrer(o, puntos, f0, f1):
    """Mueve 'o' por posiciones absolutas (como un lápiz que sigue una línea), a velocidad pareja."""
    pts = [Vector(p) for p in puntos]
    largos = [0.0]
    for a, b in zip(pts, pts[1:]):
        largos.append(largos[-1] + (b - a).length)
    total = largos[-1] or 1
    for p, l in zip(pts, largos):
        o.location = p
        o.keyframe_insert('location', frame=round(f0 + (f1 - f0) * l / total))


def crecer_hasta(o, f0, f1, desde, hasta):
    o.data.bevel_factor_end = desde
    o.data.keyframe_insert('bevel_factor_end', frame=f0)
    o.data.bevel_factor_end = hasta
    o.data.keyframe_insert('bevel_factor_end', frame=f1)


def hojas(obj, claves):
    """claves: [(cuadro, ángulo)]: las dos hojas en espejo (izq.write(a) y der.write(180 − a)); la A gira +a en Y y la B, −a."""
    for n, s in (('A', 1), ('B', -1)):
        for k in (f'hoja_{n}', f'brazo_{n}', f'tornillo_{n}'):
            llaves(obj[k], 'rotation_euler', [(f, (0, s * math.radians(a), 0)) for f, a in claves])


def mover_puente(obj, f0, desde, hasta, ms=25):
    """moverPuente(): un grado cada VELOCIDAD ms."""
    f1 = f0 + round(abs(hasta - desde) * ms / 1000 * FPS)
    hojas(obj, [(f0, desde), (f1, hasta)])
    return f1


# ---------------- tomas ----------------
def toma(nombre, obj, cam):
    reiniciar(obj, cam)
    for c in 'rav':
        color_led(f'mled_{c}', [(1, LED_OFF[c])])
    G = grupos(obj)
    B = NODO[0]

    def ver(*nombres):
        for n in nombres:
            for k in (G[n] if n in G else [n]):
                obj[k].hide_render = False

    def ocultar(*nombres):
        for n in nombres:
            for k in (G[n] if n in G else [n]):
                obj[k].hide_render = True

    def mover_a(nombres, d):
        """Pone los objetos en otro lugar (sin animación): su lugar + d."""
        for n in nombres:
            for k in (G[n] if n in G else [n]):
                o = obj[k]
                o.hide_render = False
                o.location = Vector(o['casa']) + Vector(d)

    def tramo_g(nombres, puntos, f0, f1):
        for n in nombres:
            for k in (G[n] if n in G else [n]):
                obj[k].hide_render = False
                tramo(obj[k], puntos, f0, f1)

    def puntas(ks, crecen=None):
        """Los cables macho–hembra ya puestos en su pieza, que todavía no llegan a la protoboard."""
        for k in ks:
            n = f'cable_{k:02d}'
            ver(n, n + '_p0')
            obj[n + '_p1'].hide_render = True
            f = PUNTOS['frac'][n]
            if crecen:
                crecer_hasta(obj[n], crecen[0], crecen[1], 0.0, f)
            else:
                crecer_hasta(obj[n], 1, 2, f, f)

    def tender(ks, f0, cada, dur, desde_punta=True):
        """Cada cable se tiende hasta su agujero (desde la punta que ya estaba puesta o desde cero)."""
        for i, k in enumerate(ks):
            n = f'cable_{k:02d}'
            ver(n, n + '_p0')
            obj[n + '_p1'].hide_render = True
            ini = PUNTOS['frac'].get(n, 0.0) if desde_punta else 0.0
            a = f0 + i * cada
            crecer_hasta(obj[n], a, a + dur, ini, 1.0)
            if not desde_punta or n not in PUNTOS['frac']:
                aparece(obj[n + '_p0'], a)
            aparece(obj[n + '_p1'], a + dur)

    etiquetas, efectos, pl = {}, {}, []
    E = lambda texto, punto, f0=1, f1=99999: etiquetas.__setitem__(texto, (tuple(punto), f0, f1))
    lejos = Vector((-700, -500, 600))      # donde descansan las herramientas: fuera de cuadro
    seg = 8
    hasta_fx = 0

    # ---------------- Parte 1: el armado ----------------
    if nombre == 'piezas':
        seg = 10
        ver('mesa')
        mover_a(['orilla_A'], (78, 70, -ZB))
        mover_a(['orilla_B'], (-78, 70, -ZB))
        for n, d in (('A', (40, -110, -ZB - 22)), ('B', (-40, -110, -ZB - 22))):
            mover_a([f'hoja_{n}'], d)
        mover_a(['torre_S'], (-61, 10, -ZB - 30))
        mover_a(['torre_Z'], (61, 10, -ZB - 30))
        mover_a(['soporte_s'], (-82, -50, -ZB))
        mover_a(['cen_servo_I', 'cen_eje_I'], (-130, 10, 0))
        mover_a(['cen_servo_D', 'cen_eje_D'], (-130, 60, 0))
        for i, c in enumerate('rav'):
            p = Vector(obj[f'led_{c}']['casa'])
            mover_a([f'led_{c}'], Vector((-210 + i * 18, -40, 3)) - p)
        mover_a(['buzzer'], Vector((-150, -40, 8.6)) - Vector(obj['buzzer']['casa']))
        mover_a(['hc'], Vector((240, -110, 9.5)) - Vector(obj['hc']['casa']))
        pl = [(1, 150, (0, -560, 430), (0, -40, 0), (20, -540, 410), (0, -40, 0), 30),
              (151, 300, (80, -420, 260), (60, -80, 0), (60, -410, 250), (60, -80, 0), 32)]
        E('Orilla A', Vector(obj['orilla_A']['casa']) + Vector((78, 70, 25)), 15, 300)
        E('Orilla B', Vector(obj['orilla_B']['casa']) + Vector((-78, 70, 25)), 25, 300)
        E('Hoja A', Vector((82, -126, 8)), 35, 300)
        E('Hoja B', Vector((-82, -126, 8)), 45, 300)
        E('Torre del semáforo', TORRE[1] + Vector((-61, 10, 15)), 55, 300)
        E('Torre del buzzer', TORRE[-1] + Vector((61, 10, 15)), 65, 300)
        E('Soporte del sensor', SOP + Vector((-82, -50, 25)), 75, 300)
        E('Servos', (250, -40, 25), 160, 300)
        E('LEDs', (-192, -40, 6), 175, 300)
        E('Buzzer', (-150, -40, 12), 185, 300)
        E('Sensor HC-SR04', (240, -110, 30), 195, 300)
    elif nombre == 'soportes':
        seg = 7
        ver('mesa')
        # Boca abajo, como sale de la impresora: los rieles en la mesa y la oreja arriba, con su soporte debajo
        L = Vector((-30, -40, 12.6))
        for k in ('hoja_A', 'soporte_imp_A'):
            o = obj[k]
            o.hide_render = False
            o.rotation_euler = (math.pi, 0, 0)
            o.location = L
        sp = obj['soporte_imp_A']
        llaves(sp, 'location', [(90, L), (140, L + Vector((0, -40, 40)))])
        desaparece(sp, 150)
        oreja = L + Vector((-4.15, -5, -2.6))
        pl = [(1, 210, (90, -200, 120), (-50, -30, 8), (80, -205, 115), (-50, -30, 8), 38)]
        E('La hoja, como sale de la impresora', L + Vector((-50, 10, 0)), 10, 80)
        E('Soporte de impresión, debajo de la oreja', oreja + Vector((0, 0, -7)), 40, 140)
        E('Quítenlo con cuidado', oreja + Vector((0, -20, 12)), 150, 210)
    elif nombre == 'prueba_servo':
        seg = 9
        ver('mesa')
        d = Vector((0, 0, -ZB))
        mover_a(['orilla_A'], d)
        for k in ['servo_A'] + [k for k in G['servoA'] if k.startswith('scable')]:
            obj[k].hide_render = False
            tramo(obj[k], [d + Vector((0, 0, 50)), d + Vector((0, 0, 50)), d + Vector((0, 0, 4)), d, d, d + Vector((0, 0, 50))], 20, 250)
        pl = [(1, 270, (250, -110, 210), (100, 20, 15), (240, -120, 200), (100, 20, 15), 40)]
        E('Acostado en el cajón', PUNTOS['cajon_A'] + d, 60, 200)
        E('Sin pegar, sin forzar', PUNTOS['ventana_A'] + d + Vector((0, 0, 6)), 110, 230)
    elif nombre == 'rio':
        seg = 13
        ver('mesa', 'base', 'lapiz', 'regla')
        tramo(obj['base'], [(0, 0, 80), (0, 0, 80), (0, 0, 0)], 1, 40)
        lp, rg = obj['lapiz'], obj['regla']
        lp.rotation_euler = (math.radians(-18), 0, 0)
        llaves(rg, 'location', [(1, lejos), (50, Vector((0, -BY - 14, 0))), (80, Vector((0, -BY + 14, ZB)))])
        for n, f0, f1 in (('centro_f', 92, 110), ('marca_d', 140, 156), ('marca_i', 170, 186), ('rio_d', 240, 290), ('rio_i', 315, 360)):
            o = obj[f'lin_{n}']
            o.hide_render = False
            crecer(o, f0, f1)
        T = PUNTOS['trazos']
        z = ZB + 0.4
        recorrer(lp, [lejos, (0, -BY, z)], 1, 90)
        recorrer(lp, [(0, -BY, z), (0, -BY + 12, z)], 92, 110)
        recorrer(lp, [(0, -BY + 12, z + 20), (RIO, -BY, z)], 112, 138)
        recorrer(lp, [(RIO, -BY, z), (RIO, -BY + 12, z)], 140, 156)
        recorrer(lp, [(RIO, -BY + 12, z + 20), (-RIO, -BY, z)], 158, 168)
        recorrer(lp, [(-RIO, -BY, z), (-RIO, -BY + 12, z)], 170, 186)
        llaves(rg, 'rotation_euler', [(200, (0, 0, 0)), (230, (0, 0, math.radians(90)))])
        llaves(rg, 'location', [(200, Vector((0, -BY + 14, ZB))), (230, Vector((RIO + 15, 0, ZB))), (300, Vector((RIO + 15, 0, ZB))),
                                (310, Vector((-RIO - 15, 0, ZB))), (370, Vector((-RIO - 15, 0, ZB))), (390, lejos)])
        recorrer(lp, [(-RIO, -BY + 12, z + 20), (RIO, -BY, z)], 200, 238)
        recorrer(lp, [(RIO, -BY, z), (RIO, BY, z)], 240, 290)
        recorrer(lp, [(RIO, BY, z + 20), (-RIO, -BY, z)], 292, 313)
        recorrer(lp, [(-RIO, -BY, z), (-RIO, BY, z), lejos], 315, 390)
        aparece(obj['rio'], 362)
        pl = [(1, 85, (0, -620, 520), (0, 0, 0), (0, -600, 500), (0, 0, 0), 30),
              (86, 200, (0, -360, 170), (0, -BY, 0), (10, -350, 165), (0, -BY, 0), 30),
              (201, 390, (0, -620, 520), (0, 0, 0), (0, -600, 500), (0, 0, 0), 30)]
        E('Base de 50 × 30 cm', (0, -BY, ZB), 25, 85)
        E('Centro: 25 cm', (0, -BY + 6, ZB), 100, 200)
        E('8,2 cm', (RIO / 2, -BY + 20, ZB), 150, 200)
        E('8,2 cm ', (-RIO / 2, -BY + 20, ZB), 180, 200)
        E('De adelante hacia atrás', (RIO, 60, ZB), 260, 360)
        E('Río: 16,4 cm', (0, 0, ZB), 365)
    elif nombre == 'orillas':
        seg = 12
        ver('mesa', 'base', 'orilla_A', 'orilla_B')
        tramo(obj['orilla_A'], [(60, 0, 80), (60, 0, 80), (0, 0, 0)], 20, 80)
        tramo(obj['orilla_B'], [(-60, 0, 80), (-60, 0, 80), (0, 0, 0)], 60, 120)
        lp = obj['lapiz']
        lp.hide_render = False
        lp.rotation_euler = (math.radians(-18), 0, 0)
        z = ZB + 0.4
        recorrer(lp, [lejos, PUNTOS['trazos']['contorno_A'][0] + (z,)], 1, 200)
        recorrer(lp, [p + (z,) for p in PUNTOS['trazos']['contorno_A']], 200, 262)
        llaves(lp, 'location', [(264, Vector(PUNTOS['trazos']['contorno_A'][0] + (z,))), (290, lejos)])
        o = obj['lin_contorno_A']
        o.hide_render = False
        crecer(o, 200, 262)
        o = obj['lin_contorno_B']
        o.hide_render = False
        crecer(o, 262, 285)
        gotas = [obj[f'gota_orilla_A{i}'] for i in range(2)]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        poner_gotas(obj['pistola'], gotas, 290, 30, Vector((260, 420, 300)))   # llega por detrás, no frente a la cámara
        obj['pistola'].hide_render = False
        pl = [(1, 195, (60, -520, 380), (0, 0, 15), (40, -500, 365), (0, 0, 15), 30),
              (196, 360, (330, -230, 260), (110, 0, 10), (320, -240, 250), (110, 0, 10), 32)]
        E('Orilla A, a la derecha', Vector((OX + 20, -20, ZB + 30)), 60, 195)
        E('Orilla B, a la izquierda', Vector((-OX - 20, -20, ZB + 30)), 100, 195)
        E('El borde de la ranura, sobre la línea', PUNTOS['ranura_A'], 125, 195)
        E('Camino adelante', PUNTOS['camino_A'], 200, 280)
        E('Cajón del servo atrás', PUNTOS['cajon_A'], 215, 280)
        E('Silicona', Vector(obj['gota_orilla_A0']['casa']), 300)
    elif nombre == 'centrar':
        seg = 24
        ver('mesa', 'base', 'orillas', 'placas', 'cen_servo_I', 'cen_servo_D', 'cen_eje_I', 'cen_eje_D')
        ver(*[k for k in obj if k.startswith(('cen_scable', 'cen_conector'))])
        for i, n in enumerate(('cable_00', 'cable_01')):
            ver(n)
            crecer(obj[n], 10 + i * 20, 40 + i * 20)
            aparece(obj[n + '_p0'], 10 + i * 20)
            aparece(obj[n + '_p1'], 40 + i * 20)
        orden = [(27, 70), (22, 100), (26, 250), (23, 270), (25, 290), (24, 310)]
        for k, f0 in orden:
            n = f'cen_{k:02d}'
            ver(n)
            crecer(obj[n], f0, f0 + 50)
            aparece(obj[n + '_p0'], f0)
            aparece(obj[n + '_p1'], f0 + 50)
        for n in 'ID':
            aparece(obj[f'cen_cinta_{n}'], 340)
        tramo(obj['usb'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 400, 430)
        tramo(obj['usb_cable'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 400, 430)
        tramo(obj['usb'], [(0, 0, 0), (0, 0, 0), (-30, 0, 0)], 575, 605)
        tramo(obj['usb_cable'], [(0, 0, 0), (0, 0, 0), (-30, 0, 0)], 575, 605)
        obj['usb'].hide_render = obj['usb_cable'].hide_render = False
        desaparece(obj['usb'], 606)
        desaparece(obj['usb_cable'], 606)
        aparece(obj['usb'], 400)
        aparece(obj['usb_cable'], 400)
        for n, a in (('I', -25), ('D', 30)):
            llaves(obj[f'cen_eje_{n}'], 'rotation_euler', [(440, (0, 0, 0)), (470, (0, 0, math.radians(a)))])
        pl = [(1, 240, (250, -330, 300), (360, -20, 5), (260, -320, 290), (360, -15, 5), 34),
              (241, 400, (330, -260, 230), (380, 0, 5), (340, -255, 225), (380, 5, 5), 36),
              (401, 720, (160, -260, 260), (330, -10, 10), (170, -255, 255), (330, -10, 10), 34)]
        E('Solo los dos servos', (340, -95, 30), 20, 200)
        E('I: naranja → D9', PUNTOS['cen_27'] + Vector((0, 0, 4)), 120, 240)
        E('D: naranja → D10', PUNTOS['cen_22'] + Vector((0, 0, 4)), 150, 240)
        E('Rojos → fila +', PUNTOS['cen_26'] + Vector((0, 0, 4)), 300, 400)
        E('Cafés → fila −', PUNTOS['cen_25'] + Vector((0, 0, 4)), 330, 400)
        E('Cinta I', PUNTOS['cen_cinta_I'], 345, 400)
        E('Cinta D', PUNTOS['cen_cinta_D'], 355, 400)
        E('El docente conecta el USB y sube el programa', PUNTOS['usb'], 420, 560)
        E('Los servos se quedan en su posición', PUNTOS['cen_eje_D'], 470, 570)
        E('No giren los ejes con la mano', PUNTOS['cen_eje_I'], 610)
    elif nombre == 'servo_A':
        seg = 10
        ver('mesa', 'base', 'orillas')
        for k in ['servo_A'] + [k for k in G['servoA'] if k.startswith('scable')]:
            obj[k].hide_render = False
            tramo(obj[k], [(0, 0, 50), (0, 0, 50), (0, 0, 4), (0, 0, 0)], 20, 100)
        gotas = [obj['gota_pest_A0'], obj['gota_pest_A1']]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        obj['pistola'].hide_render = False
        poner_gotas(obj['pistola'], gotas, 205, 35, lejos)
        pl = [(1, 300, (230, -80, 250), (102, 18, 22), (220, -90, 240), (102, 18, 22), 40)]
        E('Acostado en el cajón', PUNTOS['cajon_A'] + Vector((0, 4, 0)), 50, 200)
        E('El eje, en la ventana', PUNTOS['eje_A'], 100, 200)
        E('El cable sale por atrás', PUNTOS['canal_A'], 140, 200)
        E('Una gota en cada pestaña', PUNTOS['pestana_A'], 215)
    elif nombre == 'brazo_A':
        seg = 8
        ver('mesa', 'base', 'orillas', 'servoA')
        for k in ('brazo_A', 'tornillo_A'):
            obj[k].hide_render = False
            tramo(obj[k], [(0, -40, 10), (0, -40, 10), (0, -6, 0), (0, 0, 0)], 20, 80)
        pl = [(1, 240, (40, -150, 150), (95, 8, 26), (45, -145, 145), (95, 8, 26), 42)]
        E('Un solo lado, apuntando al río', PUNTOS['brazo_A'], 45, 130)
        E('Sin girar el eje', PUNTOS['eje_A'] + Vector((0, 0, 5)), 70, 130)
        E('El tornillo del centro', PUNTOS['eje_A'] + Vector((0, -2, 3)), 140)
    elif nombre == 'hoja_A':
        seg = 12
        ver('mesa', 'base', 'orillas', 'servoA', 'brazo_A', 'tornillo_A')
        obj['hoja_A'].hide_render = False
        tramo(obj['hoja_A'], [(-40, -30, 70), (-40, -30, 70), (0, 0, 6), (0, 0, 0)], 15, 100)
        lb = obj['libro']
        lb.hide_render = False
        tramo(lb, [(-120, -80, 0), (-120, -80, 0), (0, 0, 0)], 110, 150)
        g = obj['gota_brazo_A']
        g.hide_render = False
        g.scale = (0.01, 0.01, 0.01)
        obj['pistola'].hide_render = False
        poner_gotas(obj['pistola'], [g], 190, 45, lejos)
        pl = [(1, 170, (-80, -260, 200), (50, -10, 25), (-70, -250, 190), (50, -10, 25), 34),
              (171, 360, (20, -110, 150), (85, 6, 26), (25, -105, 145), (85, 6, 26), 42)]
        E('Cerrada', PUNTOS['punta_A'] + Vector((25, 0, 0)), 60, 170)
        E('La oreja, en la ranura, pegada al brazo', PUNTOS['oreja_A'], 80, 170)
        E('Plana, a la altura del camino', PUNTOS['camino_A'], 100, 170)
        E('Un libro sostiene la punta', Vector((18, -60, ZB + 20)), 140, 170)
        E('Silicona entre el brazo y la oreja', Vector(g['casa']), 210, 290)
        E('Nada en el eje ni en la ventana', PUNTOS['eje_A'] + Vector((0, 0, 4)), 290)
    elif nombre == 'hoja_B':
        seg = 9
        ver('mesa', 'base', 'orillas', 'servoA', 'hojaA', 'gota_brazo_A')
        for k in ['servo_B'] + [k for k in G['servoB'] if k.startswith('scable')]:
            obj[k].hide_render = False
            tramo(obj[k], [(0, 0, 50), (0, 0, 50), (0, 0, 0)], 10, 60)
        for k in ('gota_pest_B0', 'gota_pest_B1'):
            aparece(obj[k], 70)
        for k in ('brazo_B', 'tornillo_B'):
            obj[k].hide_render = False
            tramo(obj[k], [(0, -40, 10), (0, -40, 10), (0, 0, 0)], 80, 120)
        obj['hoja_B'].hide_render = False
        tramo(obj['hoja_B'], [(40, -30, 70), (40, -30, 70), (0, 0, 6), (0, 0, 0)], 130, 200)
        lb = obj['libro']
        lb.hide_render = False
        tramo(lb, [(-36, -100, 0), (-36, -100, 0), (-36, 0, 0)], 110, 135)
        aparece(obj['gota_brazo_B'], 215)
        pl = [(1, 270, (-260, -250, 240), (-60, 10, 20), (-250, -260, 230), (-60, 10, 20), 34)]
        E('Servo I', PUNTOS['cajon_B'], 30, 120)
        E('Hoja B', PUNTOS['punta_B'] + Vector((-25, 0, 0)), 180)
    elif nombre in ('leds', 'cables_torres'):
        seg = 12 if nombre == 'leds' else 10
        ver('mesa')
        dS = Vector((150, -230, 0)) - Vector((TORRE[1].x, TORRE[1].y, TORRE[1].z))
        dZ = Vector((60, -230, 0)) - Vector((TORRE[-1].x, TORRE[-1].y, TORRE[-1].z))
        mover_a(['torre_S_v', 'led_r', 'led_a', 'led_v'], dS)
        mover_a(['torre_Z_v', 'buzzer'], dZ)
        if nombre == 'leds':
            for i, c in enumerate('rav'):
                o = obj[f'led_{c}']
                f0 = 30 + i * 55
                aparece(o, f0)
                tramo(o, [dS + Vector((-10, 0, 0)), dS + Vector((-10, 0, 0)), dS], f0, f0 + 45)
            aparece(obj['buzzer'], 230)
            tramo(obj['buzzer'], [dZ + Vector((0, 0, -14)), dZ + Vector((0, 0, -14)), dZ], 230, 285)
            pl = [(1, 215, (290, -380, 140), (150, -230, 30), (280, -390, 135), (150, -230, 30), 36),
                  (216, 360, (-30, -400, 170), (60, -230, 30), (-20, -405, 165), (60, -230, 30), 36)]
            E('Por dentro', Vector((150, -230, 8)), 20, 120)
            E('Rojo arriba', PUNTOS['led_r'] + dS, 75, 215)
            E('Amarillo en medio', PUNTOS['led_a'] + dS, 130, 215)
            E('Verde abajo', PUNTOS['led_v'] + dS, 185, 215)
            E('Buzzer en el agujero del techo', PUNTOS['buzzer'] + dZ, 285)
        else:
            mover_a(['cinta_pata_r', 'cinta_pata_a', 'cinta_pata_v'], dS)
            mover_a(['cinta_bz'], dZ)
            for k in ('cinta_pata_r', 'cinta_pata_a', 'cinta_pata_v'):
                aparece(obj[k], 150)
            aparece(obj['cinta_bz'], 250)
            for i, k in enumerate((4, 5, 7, 8, 10, 11)):
                n = f'cable_{k:02d}'
                mover_a([n, n + '_p0'], dS)
                aparece(obj[n + '_p0'], 20 + i * 18)
                crecer_hasta(obj[n], 20 + i * 18, 60 + i * 18, 0.0, PUNTOS['frac'][n])
            for i, k in enumerate((13, 14)):
                n = f'cable_{k:02d}'
                mover_a([n, n + '_p0'], dZ)
                aparece(obj[n + '_p0'], 180 + i * 20)
                crecer_hasta(obj[n], 180 + i * 20, 220 + i * 20, 0.0, PUNTOS['frac'][n])
            pl = [(1, 165, (290, -380, 140), (150, -225, 25), (280, -385, 135), (150, -225, 25), 34),
                  (166, 300, (-60, -420, 150), (60, -225, 30), (-55, -425, 145), (60, -225, 30), 34)]
            E('La punta hembra en cada pata', PUNTOS['patas_r'][1] + dS, 40, 150)
            E('Cinta en la pata larga', PUNTOS['patas_a'][0] + dS, 155, 300)
            E('Salen por la salida de atrás', TORRE[1] + dS + Vector((0, 15, 4)), 100, 165)
            E('Cinta en la + del buzzer', PUNTOS['patas_bz'][0] + dZ, 255)
    elif nombre == 'torres':
        seg = 9
        ver('mesa', 'base', 'orillas', 'servoA', 'servoB', 'hojaA', 'hojaB', 'gota_brazo_A', 'gota_brazo_B')
        dS = Vector((150, -230, 0)) - TORRE[1]
        dZ = Vector((60, -230, 0)) - TORRE[-1]
        puntas((4, 5, 7, 8, 10, 11, 13, 14))
        tramo_g(['torreS', 'puntasS'], [dS, dS, dS * 0.5 + Vector((0, 0, 80)), Vector((0, 0, 8)), Vector((0, 0, 0))], 20, 110)
        tramo_g(['torreZ', 'puntasZ'], [dZ, dZ, dZ * 0.5 + Vector((0, 0, 80)), Vector((0, 0, 8)), Vector((0, 0, 0))], 60, 150)
        pl = [(1, 270, (200, -480, 330), (0, 0, 30), (180, -470, 320), (0, 0, 30), 32)]
        E('Semáforo en la A, con los LEDs hacia afuera', PUNTOS['led_a'], 110, 270)
        E('Buzzer en la B', PUNTOS['buzzer'], 150, 270)
        E('Detrás de la ranura, sin taparla', PUNTOS['ranura_A'] + Vector((10, 0, 0)), 170, 270)
        E('Todavía no las peguen', TORRE[-1] + Vector((0, 0, 30)), 210, 270)
    elif nombre == 'sensor':
        seg = 12
        ver('p1')
        ocultar('sensor')
        puntas((4, 5, 7, 8, 10, 11, 13, 14))
        obj['soporte_s'].hide_render = False
        tramo(obj['soporte_s'], [(40, -40, 70), (40, -40, 70), (0, 0, 6), (0, 0, 0)], 15, 80)
        gotas = [obj['gota_sop0'], obj['gota_sop1']]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        obj['pistola'].hide_render = False
        f = poner_gotas(obj['pistola'], gotas, 95, 30, lejos)
        obj['hc'].hide_render = False
        tramo(obj['hc'], [(45, 0, 20), (45, 0, 20), (14, 0, 0), (0, 0, 0)], 165, 235)
        gotas = [obj[f'gota_hc{i}'] for i in range(4)]
        for i, g in enumerate(gotas):
            aparece(g, 250 + i * 12)
            gota(g, 250 + i * 12, 262 + i * 12)
        pl = [(1, 160, (250, -270, 190), (90, -60, 15), (240, -280, 180), (90, -60, 15), 36),
              (161, 360, (230, -150, 120), (88, -68, 18), (225, -155, 118), (88, -68, 18), 38)]
        E('La placa, sobre la línea del río', PUNTOS['placa_sop'], 50, 160)
        E('Tocando el frente de la orilla A', PUNTOS['camino_A'] + Vector((0, -19, 0)), 70, 160)
        E('El pie, hacia afuera', PUNTOS['pie_sop'], 90, 160)
        E('El sensor, por detrás', PUNTOS['hc'], 180, 250)
        E('Pines hacia arriba', PUNTOS['pines_hc'][1], 220)
        E('Una gota en las esquinas', SOP + Vector((4.2, 21, 21.5)), 265)
    elif nombre == 'final1':
        seg = 8
        ver('p1')
        puntas((4, 5, 7, 8, 10, 11, 13, 14))
        orbita(cam, 1, 240, Vector((0, 0, 0)), 560, 380, 120, 60, 30, hacia=(0, 0, 25))
        E('Orilla A', PUNTOS['camino_A'], 20)
        E('Orilla B', PUNTOS['camino_B'], 35)
        E('Hojas cerradas', Vector((0, -16, ZB + 30)), 50)
        E('Soporte del sensor', PUNTOS['placa_sop'], 65)

    # ---------------- Parte 2: el circuito ----------------
    elif nombre == 'paso1':
        seg = 8
        ver('p1', 'placas')
        puntas((4, 5, 7, 8, 10, 11, 13, 14))
        for n in G['placas']:
            tramo(obj[n], [(0, -60, 60), (0, -60, 60), (0, 0, 0)], 1, 50)
        for i, n in enumerate([k for k in G['paso1'] if not k.endswith(('_p0', '_p1'))]):
            o = obj[n]
            o.hide_render = False
            crecer(o, 70 + i * 35, 100 + i * 35)
            for j in (0, 1):
                aparece(obj[f'{n}_p{j}'], 70 + i * 35 + j * 30)
        pl = [(1, 240, (230, -230, 280), (350, 40, 5), (245, -225, 270), (360, 40, 5), 34)]
        E('Sobre la mesa, al lado de la orilla A', B.W((110, 90), 14), 20, 90)
        E('5V y GND a las filas de abajo', B.W((140, 110), 20), 90, 240)
        E('Las filas de abajo con las de arriba', B.W((232, 84), 20), 150, 240)
    elif nombre in ('paso2', 'paso34'):
        seg = 13 if nombre == 'paso2' else 10
        ver('p1', 'placas', 'paso1')
        nuevos = [(4, 5, 6, 1)] if nombre == 'paso2' else [(7, 8, 9, 2), (10, 11, 12, 3)]
        if nombre == 'paso34':
            ver('paso2')
            puntas((13, 14))
        else:
            puntas((7, 8, 10, 11, 13, 14))
        for i, (kc, kl, kp, r) in enumerate(nuevos):
            f0 = 20 + i * 140
            largo_ = 190 if nombre == 'paso2' else 100
            tender((kc, kl), f0, 12, largo_)
            aparece(obj[f'res_{r}'], f0 + largo_ + 20)
            tramo(obj[f'res_{r}'], [(0, 0, 25), (0, 0, 25), (0, 0, 0)], f0 + largo_ + 20, f0 + largo_ + 40)
            tender((kp,), f0 + largo_ + 50, 0, 40, desde_punta=False)
        if nombre == 'paso2':
            pl = [(1, 200, (200, -260, 330), (230, 60, 0), (220, -250, 320), (250, 65, 0), 28),
                  (201, 390, (430, -60, 200), (405, 55, 8), (425, -55, 195), (405, 55, 8), 40)]
            E('Salen por atrás de la torre', TORRE[1] + Vector((0, 16, 4)), 40, 130)
            E('Por la base, por detrás de la protoboard', (240, 87, ZB + 2), 110, 200)
            E('Pata corta → fila −', B.punta(4) + Vector((0, 0, 4)), 215, 390)
            E('Pata larga → A16', B.punta(5) + Vector((0, 0, 4)), 235, 390)
            E('Resistencia de C12 a C16', PUNTOS['res_1'], 250, 390)
            E('E12 → D4', B.punta(6, 0) + Vector((0, 0, 4)), 300, 390)
        else:
            pl = [(1, 300, (440, -60, 210), (415, 55, 8), (450, -55, 205), (425, 55, 8), 38)]
            E('Amarillo: A21, C17–C21 y E17 → D3', PUNTOS['res_2'], 100, 160)
            E('Verde: A26, C22–C26 y E22 → D2', PUNTOS['res_3'], 240)
    elif nombre == 'paso5':
        seg = 13
        ver('p1', 'placas', 'paso1', 'paso2', 'paso3', 'paso4')
        tender((13, 14), 20, 15, 250)
        for j in range(4):
            aparece(obj[f'cinta_atras{j}'], (110, 140, 170, 200)[j])
        tender((15,), 330, 0, 40, desde_punta=False)
        pl = [(1, 240, (-100, -560, 520), (40, 60, 0), (-80, -540, 500), (60, 60, 0), 28),
              (241, 390, (420, -60, 210), (395, 55, 8), (415, -55, 205), (395, 55, 8), 40)]
        E('Bajan por atrás de la orilla B', TORRE[-1] + Vector((0, 18, -10)), 30, 120)
        E('Cruzan el río por el borde de atrás', (0, 140, ZB + 2), 90, 240)
        E('Pegados planos con cinta', (40, 137, ZB + 3), 150, 240)
        E('+ → A8', B.punta(13) + Vector((0, 0, 4)), 280, 390)
        E('− → fila −', B.punta(14) + Vector((0, 0, 4)), 300, 390)
        E('E8 → D5', B.punta(15, 0) + Vector((0, 0, 4)), 360)
    elif nombre == 'paso6':
        seg = 7
        ver('p1', 'placas', 'paso1', 'paso2', 'paso3', 'paso4', 'paso5')
        ver('boton', 'boton_tapa')
        tramo(obj['boton'], [(0, 0, 30), (0, 0, 30), (0, 0, 0)], 1, 40)
        tramo(obj['boton_tapa'], [(0, 0, 30), (0, 0, 30), (0, 0, 0)], 1, 40)
        tender((16,), 60, 0, 40, desde_punta=False)
        tender((17,), 110, 0, 40, desde_punta=False)
        pl = [(1, 210, (330, -60, 190), (375, 55, 8), (335, -55, 185), (378, 55, 8), 40)]
        E('Botón en B2, E2, B4 y E4', PUNTOS['boton'], 30, 210)
        E('A2 → D6', B.punta(16) + Vector((0, 0, 4)), 100)
        E('A4 → fila −', B.punta(17, 0) + Vector((0, 0, 4)), 150)
    elif nombre == 'paso7':
        seg = 11
        ver('p1', 'placas', *[f'paso{i}' for i in range(1, 7)])
        tender((21, 18, 19, 20), 20, 15, 200, desde_punta=False)
        for j in range(2):
            aparece(obj[f'cinta_frente{j}'], (150, 180)[j])
        pl = [(1, 150, (230, -330, 220), (160, -50, 10), (240, -320, 210), (180, -40, 10), 30),
              (151, 330, (320, -120, 190), (355, 50, 10), (325, -115, 185), (355, 52, 10), 38)]
        E('Del sensor, por la base', (150, -60, ZB + 2), 40, 150)
        E('Vcc → fila +', B.punta(21) + Vector((0, 0, 4)), 230)
        E('Trig → D7', B.punta(18) + Vector((0, 0, 4)), 250)
        E('Echo → D8', B.punta(19) + Vector((0, 0, 4)), 270)
        E('GND → fila −', B.punta(20) + Vector((0, 0, 4)), 290)
    elif nombre in ('paso8', 'paso9'):
        seg = 12 if nombre == 'paso8' else 9
        ver('p1', 'placas', *[f'paso{i}' for i in range(1, 8)])
        ks = (27, 26, 25) if nombre == 'paso8' else (22, 23, 24)
        if nombre == 'paso9':
            ver('paso8')
        tender(ks, 20, 15, 210 if nombre == 'paso8' else 150, desde_punta=False)
        if nombre == 'paso8':
            pl = [(1, 210, (-260, -330, 330), (-60, 110, 0), (-240, -320, 320), (40, 110, 0), 30),
                  (211, 360, (330, -110, 210), (365, 45, 8), (335, -105, 205), (365, 45, 8), 38)]
            E('Servo izquierdo (cinta I)', PUNTOS['conector_-1'] + Vector((0, 0, 3)), 20, 120)
            E('Cruzan el río por atrás', (0, 126, ZB + 2), 90, 210)
            E('Naranja → D9', B.punta(27) + Vector((0, 0, 4)), 250)
            E('Rojo → fila + de abajo', B.punta(26) + Vector((0, 0, 4)), 270)
            E('Café → fila − de abajo', B.punta(25) + Vector((0, 0, 4)), 290)
        else:
            for j in range(2):
                aparece(obj[f'cinta_derecha{j}'], (110, 130)[j])
            pl = [(1, 120, (330, -150, 260), (190, 80, 0), (320, -150, 250), (200, 80, 0), 32),
                  (121, 270, (330, -110, 210), (365, 45, 8), (335, -105, 205), (365, 45, 8), 38)]
            E('Servo derecho (cinta D)', PUNTOS['conector_1'] + Vector((0, 0, 3)), 20, 120)
            E('Naranja → D10', B.punta(22) + Vector((0, 0, 4)), 170)
            E('Rojo → fila + de abajo', B.punta(23) + Vector((0, 0, 4)), 190)
            E('Café → fila − de abajo', B.punta(24) + Vector((0, 0, 4)), 210)
    elif nombre == 'paso10':
        seg = 6
        ver('p1', 'placas', *[f'paso{i}' for i in range(1, 10)])
        ver('eliminador', 'elim_cable')
        tramo(obj['eliminador'], [(-25, 0, 0), (-25, 0, 0), (0, 0, 0)], 20, 60)
        tramo(obj['elim_cable'], [(-25, 0, 0), (-25, 0, 0), (0, 0, 0)], 20, 60)
        pl = [(1, 180, (180, -250, 160), (290, -20, 8), (185, -245, 155), (290, -20, 8), 36)]
        E('Eliminador de 9 V en el jack', PUNTOS['jack'], 40, 180)
        E('Sin enchufarlo a la pared', PUNTOS['elim'], 90, 180)
    elif nombre == 'final2':
        seg = 9
        ver('todo')
        orbita(cam, 1, 270, Vector((100, 0, 0)), 680, 460, 120, 60, 30, hacia=(100, 0, 20))
        E('Semáforo y buzzer en sus torres', PUNTOS['led_a'], 30)
        E('Cables de la orilla B por el borde de atrás', (0, 140, ZB + 2), 70)
        E('Todo el circuito conectado', B.W((150, 80), 14), 110)

    # ---------------- Parte 3: el programa y las pruebas ----------------
    elif nombre == 'usb':
        seg = 6
        ver('todo', 'usb', 'usb_cable')
        tramo(obj['usb'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 1, 50)
        tramo(obj['usb_cable'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 1, 50)
        pl = [(1, 180, (180, -150, 190), (300, 40, 8), (185, -145, 185), (305, 40, 8), 36)]
        E('USB a la computadora', PUNTOS['usb'], 30)
        E('Se enciende la luz ON', PUNTOS['on'], 80)
    elif nombre == 'subir':
        seg = 10
        ver('todo', 'usb', 'usb_cable')
        hasta_fx = 300
        semaforo([(1, None), (60, 'v')], efectos, 300)
        pl = [(1, 170, (300, -60, 110), (118, 30, 60), (290, -65, 108), (118, 30, 60), 40),
              (171, 300, (260, -330, 230), (170, 0, 20), (250, -335, 225), (170, 0, 20), 30)]
        E('Se enciende el verde', PUNTOS['led_v'], 70, 170)
        E('Las hojas, planas', PUNTOS['punta_A'] + Vector((20, 0, 0)), 110, 170)
        E('Enchufen el eliminador a la pared', PUNTOS['elim'], 200)
    elif nombre == 'barco':
        seg = 15
        ver('todo', 'usb', 'usb_cable', 'barco')
        hasta_fx = 450
        f_up = 125
        f_arriba = mover_puente(obj, f_up, 0, ANGULO_ARRIBA)
        f_baja = f_arriba + 4 * FPS
        f_verde = mover_puente(obj, f_baja, ANGULO_ARRIBA, 0)
        semaforo([(1, 'v'), (60, 'a'), (120, 'r'), (f_verde, 'v')], efectos, 450)
        bips(efectos, [(60, 105)])
        b = obj['barco']
        llaves(b, 'location', [(1, Vector((0, -175, ZB))), (60, Vector((0, -98, ZB))), (f_arriba + 5, Vector((0, -98, ZB))),
                               (f_arriba + 95, Vector((0, 95, ZB)))])
        pl = [(1, 130, (330, -330, 260), (60, -40, 30), (320, -335, 255), (60, -40, 30), 32),
              (131, 310, (0, -470, 210), (0, -10, 50), (0, -460, 210), (0, -10, 50), 30),
              (311, 450, (320, -210, 170), (100, 20, 45), (315, -215, 168), (100, 20, 45), 34)]
        E('El barco llega al sensor', PUNTOS['ojos'], 30, 75)
        E('Amarillo y alarma', PUNTOS['led_a'], 65, 125)
        E('Rojo: alto a los carros', PUNTOS['led_r'], 125, 160)
        E('Las hojas suben en espejo', Vector((0, -16, ZB + 80)), 150, 230)
        E('El barco pasa', Vector((0, 10, ZB + 40)), 230, 300)
        E('Bajan hasta quedar planas', Vector((0, -16, ZB + 40)), f_baja + 10, f_verde + 10)
        E('Vuelve el verde', PUNTOS['led_v'], f_verde + 5)
    elif nombre == 'final':
        seg = 10
        ver('todo', 'usb', 'usb_cable', 'barco')
        hasta_fx = 300
        b = obj['barco']
        b.location = Vector((0, 95, ZB))
        semaforo([(1, 'v')], efectos, 300)
        orbita(cam, 1, 300, Vector((60, 0, 0)), 640, 420, 60, 120, 30, hacia=(60, 0, 25))
    else:
        raise SystemExit('Toma desconocida: ' + nombre)
    if pl:
        planos(cam, pl)
    fx = {'led_v': PUNTOS['led_v'], 'led_a': PUNTOS['led_a'], 'led_r': PUNTOS['led_r'], 'buzzer': PUNTOS['buzzer']}
    return round(seg * FPS), etiquetas, efectos, pl, fx


TOMAS = ['piezas', 'soportes', 'prueba_servo', 'rio', 'orillas', 'centrar', 'servo_A', 'brazo_A', 'hoja_A', 'hoja_B', 'leds',
         'cables_torres', 'torres', 'sensor', 'final1',
         'paso1', 'paso2', 'paso34', 'paso5', 'paso6', 'paso7', 'paso8', 'paso9', 'paso10', 'final2',
         'usb', 'subir', 'barco', 'final']

if __name__ == '__main__':
    obj = preparar()
    cam = escena((960, 540) if PRUEBA else (1280, 720) if HD720 else (1920, 1080), mesa_centro=(0, 0))
    bpy.context.scene.world.color = (0.24, 0.255, 0.275)
    for nombre in TOMAS_PEDIDAS or TOMAS:
        cuadros, etiquetas, efectos, pl, puntos_fx = toma(nombre, obj, cam)
        renderizar(SALIDA, nombre, cuadros, etiquetas, efectos, pl, cam, puntos_fx, prueba=PRUEBA)
