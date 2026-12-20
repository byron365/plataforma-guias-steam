# Animación 3D del mini invernadero (guías 6, 7 y 8 prácticas) para los videos paso a paso.
# La casa es una caja plástica transparente con tapa (tipo organizador) de unos 40 × 20 × 20 cm, como pidió Bairon:
#   - la ventana (escotilla) de 8 × 6 cm se corta en la tapa, cerca de un lado; la bisagra impresa va en el lado
#     contrario al servo y el servo, en su soporte, bajo la tapa junto al corte (Guía 6);
#   - el Arduino, la protoboard, el relé y el jack con la fuente van POR FUERA de la caja, al lado de la pared derecha;
#   - un agujero en esa pared, cerca de arriba (lejos del agua), deja pasar los cables al interior;
#   - adentro: la maceta con la planta, el depósito con la bomba, la manguera con su clip, el sensor de humedad, el
#     DHT11 en la pared de atrás y la luz en el techo.
# Las piezas impresas tienen las medidas de herramientas/invernadero_stl.py y el circuito sale del diagrama oficial
# (datos_circuito.py --proyecto invernadero): cada cable va al mismo agujero de la protoboard que en la Guía 7.
# Dónde va cada cosa dentro de la caja, el lugar del agujero y el de las placas afuera: propuesta para revisar con el
# docente (las guías hablan de un compartimento seco pegado a la caja).
# Uso: blender --background --factory-startup --python invernadero_3d.py -- <salida> <carpeta de datos> [toma …] [--prueba] [--720]
import sys, os, json, math, bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun_3d import *                                     # noqa: E402,F403

args = sys.argv[sys.argv.index('--') + 1:]
PRUEBA = '--prueba' in args
HD720 = '--720' in args
args = [a for a in args if not a.startswith('--')]
SALIDA, DATOS, TOMAS_PEDIDAS = args[0], args[1], args[2:]

# ---------------- medidas (mm; x a lo largo de la caja, y hacia atrás, z hacia arriba; la mesa en z = 0) ----------------
LARGO, ANCHO, ALTO = 400.0, 200.0, 200.0     # la caja: x 0..400, y −100..100, z 0..200
PARED = 2.0
Z_TAPA = ALTO                                # cara de abajo de la tapa
GROSOR_TAPA = 3.0
VX0, VX1, VY = 240.0, 320.0, 30.0            # el corte de la ventana: 8 × 6 cm, cerca del lado derecho
PIVOTE = Vector((VX0, 0, Z_TAPA + GROSOR_TAPA + 3.5))   # eje de la bisagra (nudillos de Ø7 sobre la tapa)
EJE_SERVO = Vector((316.0, 3.1, 191.0))      # punta del eje del servo (acostado, el eje mirando hacia adelante)
L_PALITO = 66.0                              # del eje a la punta del palito de paleta
AGUJERO = Vector((LARGO, 60.0, 150.0))       # centro del agujero de los cables (pared derecha, cerca de arriba)
R_AGUJERO = 15.0                             # unos 3 cm
MACETA = Vector((200.0, 40.0, 0))
R_MACETA, H_MACETA, Z_TIERRA = 52.0, 95.0, 88.0
DEPOSITO = (20.0, 110.0, -45.0, 45.0, 120.0)  # x0, x1, y0, y1, alto
CLIP = Vector((200.0, ANCHO / 2 - PARED - 8.5, 160.0))
SENSOR_H = Vector((232.0, 18.0, 0))          # sensor de humedad, clavado entre la planta y la orilla
DHT = Vector((300.0, ANCHO / 2 - PARED, 105.0))
LED = Vector((170.0, -10.0, Z_TAPA))
VERDE_TAPA = '#16A34A'
PLASTICO = '#DBEAFE'

Z_ARD, Z_HEADER, Z_BB = 3.6, 12.1, 8.5
COLOR_3D = {'#d62828': '#DC2626', '#2b2b2b': '#1F2937', '#7b2cbf': '#7C3AED', '#00a6a6': '#0D9488',
            '#f77f00': '#F97316', '#7a4a1e': '#78350F', '#f4c430': '#EAB308', '#1d4ed8': '#2563EB', '#2b9348': '#16A34A'}
PUNTOS = {}


# ---------------- el circuito de la Guía 7, puesto sobre la mesa a la derecha de la caja ----------------
class Nodo:
    """El Arduino con su protoboard, como en el diagrama: la parte de arriba del dibujo (el relé y las filas + y −)
    mira hacia atrás y el lado izquierdo (el relé y el jack), hacia la caja."""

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
        """La punta de un cable del diagrama (la última por defecto), a la altura de su placa."""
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


def tendido(nombre, a, b, por, color, hembra_en_a=True, puntera_en_b=True, radio=0.85):
    """Cable suelto: sale de 'a' (el pin de un sensor, con su conector hembra), pasa por 'por' y entra parado en 'b'."""
    a, b = Vector(a), Vector(b)
    camino = [a] + [Vector(p) for p in por] + [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))]
    objs = {nombre: curva(nombre, camino, radio, color)}
    if hembra_en_a:
        d = (camino[1] - a).normalized()
        objs[nombre + '_p0'] = pintar(barra(a - d * 1, a + d * 13, 1.45, 4), '#111827')
    if puntera_en_b:
        objs[nombre + '_p1'] = pintar(caja(2.5, 2.5, 12, b.x, b.y, b.z + 6), '#111827')
    return objs


def resistencia(a, b, bandas, z=Z_BB + 3.6):
    c = (a + b) / 2
    d = (b - a).normalized()
    partes = [pintar(barra(Vector((c.x, c.y, z)) - d * 3.2, Vector((c.x, c.y, z)) + d * 3.2, 1.25), '#E7CFA5')]
    for t, col in zip((-2.0, -1.0, 0.0, 2.0), bandas):
        p = c + d * t
        partes.append(pintar(barra(Vector((p.x, p.y, z)) - d * 0.3, Vector((p.x, p.y, z)) + d * 0.3, 1.33), col))
    for p, s in ((a, -1), (b, 1)):
        q = c + d * 3.2 * s
        partes.append(pintar(barra(Vector((q.x, q.y, z)), Vector((p.x, p.y, z)), 0.25), '#9CA3AF'))
        partes.append(pintar(barra(Vector((p.x, p.y, z)), Vector((p.x, p.y, Z_BB - 1)), 0.25), '#9CA3AF'))
    return juntar(partes, 'r220')


def cable_triple(nombre, puntos, colores=('#78350F', '#DC2626', '#F97316'), sep=1.25, radio=0.62):
    """El cable plano del servo: tres hilos (café, rojo, naranja) por el mismo camino."""
    salida, previa = [], Vector((0, 1, 0))
    for i in range(len(puntos)):
        a = Vector(puntos[max(0, i - 1)])
        b = Vector(puntos[min(len(puntos) - 1, i + 1)])
        t = Vector((b.x - a.x, b.y - a.y, 0))
        if t.length > 1e-3:
            previa = Vector((-t.y, t.x, 0)).normalized()
        salida.append(previa)
    return {f'{nombre}_{k}': curva(f'{nombre}_{k}', [Vector(p) + n * (k - 1) * sep for p, n in zip(puntos, salida)], radio, col)
            for k, col in enumerate(colores)}


# ---------------- piezas ----------------
def hoja_bisagra(y0, x_lado):
    """Hoja de la bisagra (invernadero_stl.py): placa de 30 × 20 × 3 sobre la tapa y nudillo de Ø7 en el borde del corte.
    x_lado = −1: la placa va sobre el techo (a la izquierda del eje); +1: sobre la ventana."""
    xa, xb = sorted((VX0, VX0 + 20 * x_lado))
    z0 = Z_TAPA + GROSOR_TAPA
    placa = caja_de(xa, xb, y0, y0 + 30, z0, z0 + 3)
    nudillo = barra((VX0, y0, PIVOTE.z), (VX0, y0 + 30, PIVOTE.z), 3.5, 32)
    return juntar([pintar(placa, '#15803D'), pintar(nudillo, '#15803D')], 'hoja')


def soporte_servo(matriz):
    """Caja de 32 × 18 × 20 con el hueco del servo y la ranura del cable (invernadero_stl.py), abierta hacia +z local."""
    s = caja(32, 18, 20, 0, 0, 0)
    booleana(s, caja(23.4, 12.8, 18, 0, 0, 2), 'DIFFERENCE')
    booleana(s, caja(6, 6, 14, 14, 0, 4), 'DIFFERENCE')
    return pintar(mover(s, matriz), '#7C3AED')


def servo_sg90(matriz):
    """SG90 en su marco: la punta del eje en el origen, el eje hacia +z y el cuerpo hacia −z (el cable sale en +x)."""
    cuerpo = juntar([pintar(caja(22.5, 11.8, 22.7, 5.35, 0, -29.9 + 11.35), '#1D4ED8'),
                     pintar(caja(31.9, 11.8, 2.5, 5.35, 0, -29.9 + 17.25), '#1D4ED8'),
                     pintar(cil(5.9, -7.2, -3.2, 0, 0, 32), '#1D4ED8')], 'servo')
    eje = pintar(cil(2.3, -3.2, 0, 0, 0, 24), '#F8FAFC')
    return mover(cuerpo, matriz), mover(eje, matriz)


def brazo(matriz, con_palito=True):
    """Brazo del servo (horn de una punta, hacia −x) y, encima, el palito de paleta acostado."""
    partes = [pintar(cil(3.7, 0, 3, 0, 0, 32), '#F8FAFC'), pintar(caja_de(-18, 0, -2.5, 2.5, 0, 3), '#F8FAFC')]
    if con_palito:
        partes.append(pintar(caja_de(-L_PALITO, 8, -5, 5, 3, 5), '#E9C891'))
    o = juntar(partes, 'brazo')
    return mover(o, matriz)


def clip_manguera(matriz):
    c = cil(6.5, -4, 4, 0, 0, 32)
    booleana(c, caja(20, 4, 8, 0, -6.5, 0), 'UNION')
    booleana(c, cil(4.25, -10, 10, 0, 0, 32), 'DIFFERENCE')
    booleana(c, caja(6, 10, 20, 0, 6.5, 0), 'DIFFERENCE')
    return pintar(mover(c, matriz), '#F59E0B')


def cutter():
    """Cutter: el origen es la punta de la hoja; el mango va hacia atrás en x y hacia arriba."""
    hoja = pintar(barra((0, 0, 0), (14, 0, 9), 1.2, 4), '#CBD5E1')
    mango = pintar(barra((14, 0, 9), (95, 0, 60), 6.5, 16), '#FACC15')
    o = juntar([hoja, mango], 'cutter')
    return o


def plumon():
    return juntar([pintar(barra((0, 0, 0), (0, 0, 6), 1.5, 12), '#111827'), pintar(barra((0, 0, 6), (0, 0, 120), 6, 20), '#1F2937'),
                   pintar(barra((0, 0, 100), (0, 0, 122), 6.4, 20), '#2563EB')], 'plumon')


def rect_xy(nombre, x0, x1, y0, y1, z, color='#1E293B', r=0.7):
    return curva(nombre, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)], r, color, recta=True)


def circulo(nombre, centro, radio, z=None, plano='xy', color='#1E293B', r=0.7, n=24):
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        if plano == 'xy':
            pts.append((centro[0] + math.cos(a) * radio, centro[1] + math.sin(a) * radio, z))
        else:                                       # en la pared derecha (plano yz)
            pts.append((centro[0] + 0.6, centro[1] + math.cos(a) * radio, centro[2] + math.sin(a) * radio))
    return curva(nombre, pts, r, color, recta=True)


def cota(nombre, a, b, n, color='#7C3AED'):
    a, b, n = Vector(a), Vector(b), Vector(n)
    return curva(nombre, [a + n, a, b, b + n], 0.7, color, recta=True)


# ---------------- armar todo ----------------
def preparar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = {}
    obj['mesa'] = pintar(caja_de(-300, 900, -420, 320, -5, 0), '#E7D9C1')

    # La caja transparente (piso y cuatro paredes); la pared derecha, entera o con el agujero de los cables
    vidrio = mat_alfa(PLASTICO, 0.2)
    obj['piso'] = pintar(caja_de(0, LARGO, -ANCHO / 2, ANCHO / 2, 0, PARED), vidrio)
    obj['pared_f'] = pintar(caja_de(0, LARGO, -ANCHO / 2, -ANCHO / 2 + PARED, PARED, ALTO), vidrio)
    obj['pared_t'] = pintar(caja_de(0, LARGO, ANCHO / 2 - PARED, ANCHO / 2, PARED, ALTO), vidrio)
    obj['pared_i'] = pintar(caja_de(0, PARED, -ANCHO / 2 + PARED, ANCHO / 2 - PARED, PARED, ALTO), vidrio)
    obj['pared_d'] = pintar(caja_de(LARGO - PARED, LARGO, -ANCHO / 2 + PARED, ANCHO / 2 - PARED, PARED, ALTO), vidrio)
    p = caja_de(LARGO - PARED, LARGO, -ANCHO / 2 + PARED, ANCHO / 2 - PARED, PARED, ALTO)
    hueco = barra((LARGO - 10, AGUJERO.y, AGUJERO.z), (LARGO + 10, AGUJERO.y, AGUJERO.z), R_AGUJERO, 40)
    obj['pared_d_agujero'] = pintar(booleana(p, hueco, 'DIFFERENCE'), vidrio)

    # La tapa verde: entera, o con el corte de la ventana
    def tapa(cortada):
        partes = [caja_de(-4, LARGO + 4, -ANCHO / 2 - 4, ANCHO / 2 + 4, Z_TAPA, Z_TAPA + GROSOR_TAPA)]
        if cortada:
            booleana(partes[0], caja_de(VX0, VX1, -VY, VY, Z_TAPA - 5, Z_TAPA + 10), 'DIFFERENCE')
        for x0, x1, y0, y1 in ((-4, -2, -ANCHO / 2 - 4, ANCHO / 2 + 4), (LARGO + 2, LARGO + 4, -ANCHO / 2 - 4, ANCHO / 2 + 4),
                               (-4, LARGO + 4, -ANCHO / 2 - 4, -ANCHO / 2 - 2), (-4, LARGO + 4, ANCHO / 2 + 2, ANCHO / 2 + 4)):
            partes.append(caja_de(x0, x1, y0, y1, Z_TAPA - 12, Z_TAPA))
        return juntar([pintar(o, VERDE_TAPA) for o in partes], 'tapa_entera' if not cortada else 'tapa')
    obj['tapa_entera'] = con_origen(tapa(False), (LARGO / 2, 0, Z_TAPA))
    obj['tapa'] = con_origen(tapa(True), (LARGO / 2, 0, Z_TAPA))
    # La ventana (el pedazo cortado), con el origen en el eje de la bisagra para abrirla
    obj['ventana'] = con_origen(pintar(caja_de(VX0 + 0.6, VX1 - 0.6, -VY + 0.6, VY - 0.6, Z_TAPA, Z_TAPA + GROSOR_TAPA), VERDE_TAPA), PIVOTE)
    obj['hoja_a'] = con_origen(hoja_bisagra(-VY, -1), PIVOTE)
    obj['hoja_b'] = con_origen(hoja_bisagra(0, 1), PIVOTE)
    obj['palito_bis'] = con_origen(pintar(barra((VX0, -VY - 5, PIVOTE.z), (VX0, VY + 5, PIVOTE.z), 1.5, 12), '#E9D5B5'), PIVOTE)
    for i, (x, y) in enumerate(((VX0 - 10, -VY + 6), (VX0 - 10, -6), (VX0 + 10, 6), (VX0 + 10, VY - 6))):
        obj[f'gota_bis_{i}'] = con_origen(gota_silicona((x, y, Z_TAPA + GROSOR_TAPA + 3.2), 3.5), (x, y, Z_TAPA + GROSOR_TAPA + 3.2))
    # Marcas y medidas del corte
    obj['marca_vent'] = rect_xy('marca_vent', VX0, VX1, -VY, VY, Z_TAPA + GROSOR_TAPA + 0.3)
    obj['cota_8'] = cota('cota_8', (VX0, -VY - 12, Z_TAPA + GROSOR_TAPA + 0.4), (VX1, -VY - 12, Z_TAPA + GROSOR_TAPA + 0.4), (0, 5, 0))
    obj['cota_6'] = cota('cota_6', (VX1 + 12, -VY, Z_TAPA + GROSOR_TAPA + 0.4), (VX1 + 12, VY, Z_TAPA + GROSOR_TAPA + 0.4), (-5, 0, 0))
    obj['cutter'] = cutter()
    obj['plumon'] = plumon()
    obj['regla'] = con_origen(pintar(caja_de(VX0 - 20, VX1 + 30, -VY - 30, -VY - 4, Z_TAPA + GROSOR_TAPA, Z_TAPA + GROSOR_TAPA + 1.6), '#FDE68A'),
                              (VX0, -VY - 17, Z_TAPA + GROSOR_TAPA))
    obj['marca_agujero'] = circulo('marca_agujero', AGUJERO, R_AGUJERO, plano='yz')

    # Marcas de los lugares (en el piso de la caja y en la mesa, afuera)
    obj['marca_maceta'] = circulo('marca_maceta', MACETA, R_MACETA - 4, z=PARED + 0.4)
    x0, x1, y0, y1, _ = DEPOSITO
    obj['marca_deposito'] = rect_xy('marca_deposito', x0, x1, y0, y1, PARED + 0.4)
    obj['marca_afuera'] = rect_xy('marca_afuera', 420, 630, -62, 58, 0.4, color='#334155')

    # El servo: soporte bajo la tapa, junto al corte; el servo acostado con el eje hacia adelante (en 0°, el palito
    # acostado justo debajo de la ventana cerrada) y el cable saliendo por la ranura
    giro = Matrix.Rotation(math.radians(90), 4, 'X')
    M = Matrix.Translation(EJE_SERVO) @ giro
    obj['soporte'] = con_origen(soporte_servo(Matrix.Translation((EJE_SERVO.x + 5.35, 27, EJE_SERVO.z)) @ giro), (EJE_SERVO.x + 5.35, 27, Z_TAPA))
    for i, (dx, dz) in enumerate(((-10, 0), (10, 0))):
        c = (EJE_SERVO.x + 5.35 + dx, 30, Z_TAPA - 0.5)
        obj[f'gota_sop_{i}'] = con_origen(pintar(bola(4, c, (1, 1, 0.45)), '#F8FAFC'), c)
    cuerpo, eje = servo_sg90(M)
    obj['servo'], obj['servo_eje'] = con_origen(cuerpo, EJE_SERVO), con_origen(eje, EJE_SERVO)
    obj['brazo'] = con_origen(brazo(M), EJE_SERVO)
    salida = EJE_SERVO + Vector((16.6, 25.4, 0))
    ruta_servo = [salida, salida + Vector((8, 0, 0)), (352, 32, 196), (382, 50, 197), (394, 58, 186), (394, 60, 158),
                  (AGUJERO.x - 4, AGUJERO.y, AGUJERO.z), (AGUJERO.x + 6, AGUJERO.y, AGUJERO.z - 2), (410, 60, 120), (412, 60, 30),
                  (418, 60, 7), (424, 60, 5)]
    for k, o in cable_triple('sc', ruta_servo).items():
        obj[k] = o
    obj['conector_servo'] = pintar(caja(8, 7.8, 2.6, 428, 60, 4.5), '#111827')

    # El servo sobre la mesa, conectado directo al Arduino para ponerlo en 0° (lo hace el docente)
    Mm = Matrix.Translation((470, -110, 29.9))
    cm, em = servo_sg90(Mm)
    obj['servo_m'], obj['servo_m_eje'] = cm, em
    obj['brazo_m'] = con_origen(brazo(Mm, con_palito=False), (470, -110, 29.9))

    # Adentro: maceta con tierra y planta, depósito con agua y la bomba, manguera y clip, sensores y luz
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=R_MACETA - 8, radius2=R_MACETA, depth=H_MACETA,
                                    location=(MACETA.x, MACETA.y, PARED + H_MACETA / 2))
    obj['maceta'] = pintar(fijar(bpy.context.object), '#C2410C')
    obj['tierra'] = pintar(cil(R_MACETA - 2.5, Z_TIERRA - 4, Z_TIERRA, MACETA.x, MACETA.y, 64), '#5B3A1E')
    hojas = [pintar(barra((MACETA.x, MACETA.y, Z_TIERRA), (MACETA.x, MACETA.y, Z_TIERRA + 60), 2.2, 10), '#15803D')]
    for (dx, dy, dz, r) in ((0, 0, 66, 16), (-14, 8, 48, 12), (13, -6, 40, 11), (8, 12, 58, 10)):
        hojas.append(pintar(bola(r, (MACETA.x + dx, MACETA.y + dy, Z_TIERRA + dz), (1, 1, 0.8)), '#22C55E'))
    obj['planta'] = juntar(hojas, 'planta')
    x0, x1, y0, y1, h = DEPOSITO
    obj['deposito'] = pintar(caja_de(x0, x1, y0, y1, PARED, PARED + h), mat_alfa('#E0F2FE', 0.3))
    obj['agua'] = pintar(caja_de(x0 + 2, x1 - 2, y0 + 2, y1 - 2, PARED + 2, PARED + 80), mat_alfa('#38BDF8', 0.35))
    bc = Vector((58, 0, PARED + 14))
    obj['bomba'] = con_origen(juntar([pintar(caja(42, 26, 24, bc.x, bc.y, bc.z), '#F1F5F9'),
                                      pintar(barra(bc + Vector((21, 0, 0)), bc + Vector((33, 0, 0)), 3.75, 20), '#E2E8F0')], 'bomba'), bc)
    PUNTOS['bomba'] = bc + Vector((0, 0, 14))
    punta_m = Vector((CLIP.x, CLIP.y, Z_TIERRA + 28))
    obj['manguera'] = curva('manguera', [bc + Vector((32, 0, 0)), bc + Vector((44, 0, 8)), (100, 10, 80), (96, 30, 135),
                                         (120, 80, 168), (CLIP.x - 30, CLIP.y, 172), (CLIP.x, CLIP.y, CLIP.z + 8),
                                         (CLIP.x, CLIP.y, CLIP.z - 10), punta_m], 4.0, '#CBD5E1')
    obj['clip'] = con_origen(clip_manguera(Matrix.Translation(CLIP)), CLIP)
    obj['gota_clip'] = con_origen(gota_silicona((CLIP.x, ANCHO / 2 - PARED - 3, CLIP.z), 3.5), (CLIP.x, ANCHO / 2 - PARED - 3, CLIP.z))
    obj['chorro'] = pintar(barra(punta_m, (CLIP.x, CLIP.y - 4, Z_TIERRA), 2.6, 12), '#0EA5E9')
    # Sensor de humedad clavado en la tierra (sin pasar la línea), pines AOUT, VCC y GND arriba
    s = SENSOR_H
    sens = [pintar(caja_de(s.x - 11.5, s.x + 11.5, s.y - 0.8, s.y + 0.8, Z_TIERRA - 55, Z_TIERRA + 45), '#1F2937'),
            pintar(caja_de(s.x - 11.6, s.x + 11.6, s.y - 1.0, s.y + 1.0, Z_TIERRA + 2, Z_TIERRA + 3.2), '#F8FAFC'),
            pintar(caja_de(s.x - 6, s.x + 6, s.y - 2.5, s.y - 0.8, Z_TIERRA + 25, Z_TIERRA + 38), '#334155')]
    PUNTOS['humedad_pines'] = []
    for i in range(3):
        px = s.x - 2.5 + 2.5 * i
        sens.append(pintar(barra((px, s.y, Z_TIERRA + 45), (px, s.y, Z_TIERRA + 51), 0.35, 6), '#D1D5DB'))
        PUNTOS['humedad_pines'].append(Vector((px, s.y, Z_TIERRA + 51)))
    obj['humedad'] = juntar(sens, 'humedad')
    # DHT11 en la pared de atrás, a media altura, con cinta
    d = DHT
    partes = [pintar(caja_de(d.x - 7, d.x + 7, d.y - 1.6, d.y, d.z - 14, d.z + 14), '#166534'),
              pintar(caja_de(d.x - 6, d.x + 6, d.y - 7, d.y - 1.6, d.z - 4, d.z + 11.5), '#60A5FA')]
    for fila in range(5):
        for col in range(3):
            partes.append(pintar(caja(1.8, 0.6, 1.8, d.x - 3 + col * 3, d.y - 7.2, d.z - 1 + fila * 2.7), '#1E40AF'))
    PUNTOS['dht_pines'] = []
    for i in range(3):
        px = d.x - 2.5 + 2.5 * i
        partes.append(pintar(barra((px, d.y - 3, d.z - 14), (px, d.y - 3, d.z - 20), 0.35, 6), '#D1D5DB'))
        PUNTOS['dht_pines'].append(Vector((px, d.y - 3, d.z - 20)))
    obj['dht'] = juntar(partes, 'dht')
    obj['cinta_dht'] = juntar([pintar(caja_de(d.x - 14, d.x - 4, d.y - 2.2, d.y - 0.1, d.z + 8, d.z + 13), mat_alfa('#94A3B8', 0.6)),
                               pintar(caja_de(d.x + 4, d.x + 14, d.y - 2.2, d.y - 0.1, d.z + 8, d.z + 13), mat_alfa('#94A3B8', 0.6))], 'cinta_dht')
    # La luz: LED blanco pegado bajo el techo, apuntando a la planta; las patas dobladas hacia la derecha
    l = LED
    led_mat = mat_propio('led', '#E2E8F0')
    obj['led'] = juntar([pintar(cil(2.5, l.z - 9, l.z - 3.8, l.x, l.y, 32), led_mat), pintar(cil(2.9, l.z - 3.8, l.z - 2.8, l.x, l.y, 32), led_mat),
                         pintar(bola(2.5, (l.x, l.y, l.z - 9)), led_mat)], 'led')
    PUNTOS['led'] = l + Vector((0, 0, -10))
    PUNTOS['led_patas'] = []
    patas = []
    for i, dy in enumerate((-1.27, 1.27)):              # la corta (−) y la larga (+)
        a = Vector((l.x, l.y + dy, l.z - 2.8))
        b = Vector((l.x, l.y + dy, l.z - 1.2))
        c = Vector((l.x + 14, l.y + dy, l.z - 1.2))
        patas += [pintar(barra(a, b, 0.25, 6), '#9CA3AF'), pintar(barra(b, c, 0.25, 6), '#9CA3AF')]
        PUNTOS['led_patas'].append(c)
    obj['led_patas'] = juntar(patas, 'led_patas')
    obj['cinta_led'] = pintar(caja_de(l.x + 2, l.x + 10, l.y - 6, l.y + 6, l.z - 2.2, l.z - 0.05), mat_alfa('#94A3B8', 0.6))

    # Afuera, a la derecha de la caja: el Arduino y la protoboard del diagrama, el relé y el jack con la fuente
    B = Nodo(DATOS, 380.0, 60.0)
    NODO.append(B)
    obj['arduino'] = B.arduino()
    obj['protoboard'] = B.protoboard()
    rx, ry = 76.0, 12.0
    partes = [pintar(B.caja_img(rx, rx + 46, ry, ry + 27.5, 0, 1.6), '#1565C0'),
              pintar(B.caja_img(rx + 4, rx + 28, ry + 1.5, ry + 9, 1.6, 11), '#1E88E5'),
              pintar(B.caja_img(rx + 18, rx + 36, ry + 11, ry + 21, 1.6, 16.5), '#3B82F6')]
    tornillos = {}
    for k, n in enumerate(('NC', 'COM', 'NO')):
        c = B.W((rx + 8 + k * 8, ry + 5.2), 11.4)
        tornillos[n] = c
        partes.append(pintar(cil(2.0, 11, 11.5, c.x, c.y, 20), '#CBD5E1'))
    PUNTOS['rele_pines'] = []
    for px in (114.0, 116.5, 119.1):
        p = B.W((px, 37.5))
        partes.append(pintar(caja(2.5, 2.5, 2.5, p.x, p.y, 2.85), '#111827'))
        partes.append(pintar(barra((p.x, p.y, 1.6), (p.x, p.y, Z_HEADER), 0.35, 8), '#D1D5DB'))
        PUNTOS['rele_pines'].append(Vector((p.x, p.y, Z_HEADER)))
    obj['rele'] = juntar(partes, 'rele')
    PUNTOS['rele'] = B.W((rx + 27, ry + 16), 17)
    PUNTOS['tornillos'] = tornillos
    j = [pintar(B.caja_img(50, 68, 20, 30, 0, 9), '#2B2B2B')]
    jt = {}
    for signo, jx in (('-', 59), ('+', 65)):
        c = B.W((jx, 23), 9.6)
        jt[signo] = c
        j.append(pintar(cil(1.9, 9, 9.6, c.x, c.y, 20), '#CBD5E1'))
    obj['jack'] = juntar(j, 'jack')
    PUNTOS['jack'] = B.W((59, 25), 10)
    PUNTOS['jack_t'] = jt
    boca = B.W((50, 25), 4.5)
    obj['fuente'] = juntar([pintar(barra(boca, boca + Vector((-8, 0, 0)), 3.2, 20), '#111827'),
                            pintar(barra(boca + Vector((-8, 0, 0)), boca + Vector((-12, 0, 0)), 2.0, 12), '#111827')], 'fuente')
    fin = boca + Vector((-12, 0, 0))
    obj['fuente_cable'] = curva('fuente_cable', [fin, fin + Vector((-3, -6, -1.5)), Vector((fin.x - 4, -40, 1.5)),
                                                 Vector((fin.x + 4, -140, 1.5)), Vector((fin.x + 30, -300, 1.5))], 1.6, '#111827')
    PUNTOS['fuente'] = boca + Vector((-6, 0, 6))
    # USB del Arduino: sale hacia adelante
    x, y, w, h = B.c['ard']['caja']
    ub = B.W((x - 1, y + 15.5), Z_ARD + 5.5)
    ua = ub + Vector((-14, 0, 0))
    obj['usb'] = pintar(barra(ub, ua, 6.5, 4), '#374151')
    obj['usb_cable'] = curva('usb_cable', [ua, ua + Vector((-4, -8, -1)), Vector((ua.x - 2, -110, 2)), Vector((ua.x + 10, -320, 2))], 2.2, '#374151')

    # Piezas de la protoboard: el botón (A24, D24, A26, D26) y la resistencia de 220 Ω (C13–C17)
    a24, d26 = B.hoyo('A24'), B.hoyo('D26')
    c = (a24 + d26) / 2
    obj['boton'] = juntar([pintar(caja(6.2, 6.2, 3.4, c.x, c.y, Z_BB + 1.7), '#111827')] +
                          [pintar(barra((p.x, p.y, Z_BB - 1), (p.x, p.y, Z_BB + 0.5), 0.4, 6), '#D1D5DB')
                           for p in (B.hoyo('A24'), B.hoyo('D24'), B.hoyo('A26'), B.hoyo('D26'))], 'boton')
    obj['boton_tapa'] = con_origen(pintar(cil(1.75, Z_BB + 3.4, Z_BB + 5.2, c.x, c.y, 24), '#7C2D12'), (c.x, c.y, Z_BB + 3.4))
    PUNTOS['boton'] = c + Vector((0, 0, 6))
    obj['r220'] = resistencia(B.hoyo('C13'), B.hoyo('C17'), ('#DC2626', '#DC2626', '#7C2D12', '#CA8A04'))

    # ---- los cables ----
    for k, o in B.cables([0, 1, 2, 3, 7, 8, 11, 18]).items():
        obj[k] = o
    cs = B.c['cables_mm']

    def huecos(n, y0=AGUJERO.y, z0=AGUJERO.z):
        return [Vector((0, y0 + (i % 4 - 1.5) * 3.2, z0 + (i // 4 - 1) * 3.2)) for i in range(n)]

    def afuera(k, i, h):
        """Del agujero, por fuera de la pared, hasta la mesa y por detrás de las placas hasta su agujero."""
        b = B.punta(k)
        yb = 70 + i * 1.7
        return [Vector((AGUJERO.x - 4, h.y, h.z)), Vector((AGUJERO.x + 6, h.y, h.z - 1)), Vector((AGUJERO.x + 10, h.y + 3, 120)),
                Vector((AGUJERO.x + 12, yb - 6, 30)), Vector((AGUJERO.x + 30, yb, 10)), Vector((b.x, yb, 10)),
                Vector((b.x, b.y + 14, 20))], b

    # Paso 2: el conector del servo, afuera, con tres cables macho–macho a D9, fila + y fila − de abajo
    for i, k in enumerate((4, 5, 6)):
        a = Vector((432, 60 + (i - 1) * 2.54, 4.5))
        b = B.punta(k)
        por = [a + Vector((6, 0, 1)), Vector((452, 60 + (i - 1) * 3, 6)), Vector((b.x, 62 + i * 2, 8)), Vector((b.x, b.y + 14, 20))]
        for n, o in tendido(f'cable_{k:02d}', a, b, por, COLOR_3D[cs[k]['color']], hembra_en_a=False).items():
            obj[n] = o
    # Paso 4: la luz (pata corta → fila − de arriba; larga → A17), por el techo y la pared derecha
    hs = huecos(13)
    for i, (k, pata) in enumerate(((9, 0), (10, 1))):
        a = PUNTOS['led_patas'][pata]
        h = hs[i]
        dentro = [a + Vector((10, 0, 0)), Vector((240, -8 + i * 2, Z_TAPA - 2)), Vector((380, 52 + i * 2, Z_TAPA - 3)),
                  Vector((394, h.y, 178)), Vector((394, h.y, h.z + 6))]
        fuera, b = afuera(k, i, h)
        for n, o in tendido(f'cable_{k:02d}', a, b, dentro + fuera, COLOR_3D[cs[k]['color']]).items():
            obj[n] = o
    # Paso 5: el sensor de humedad (AOUT → A0, VCC → fila +, GND → fila − de abajo)
    for i, (k, pin) in enumerate(((14, 0), (12, 1), (13, 2))):
        a = PUNTOS['humedad_pines'][pin]
        h = hs[2 + i]
        dentro = [a + Vector((0, 0, 10)), Vector((a.x + 20, 40 + i * 2, 150)), Vector((380, h.y, 150)), Vector((394, h.y, h.z))]
        fuera, b = afuera(k, 2 + i, h)
        for n, o in tendido(f'cable_{k:02d}', a, b, dentro + fuera, COLOR_3D[cs[k]['color']]).items():
            obj[n] = o
    # Paso 6: el DHT11 (S → A8, + → fila +, − → fila − de arriba), por la pared de atrás
    for i, (k, pin) in enumerate(((15, 0), (16, 1), (17, 2))):
        a = PUNTOS['dht_pines'][pin]
        h = hs[5 + i]
        dentro = [a + Vector((0, 0, -8)), Vector((a.x + 14, 93 - i * 1.6, 80)), Vector((380, 92 - i * 1.6, 90)),
                  Vector((392, h.y + 8, 135)), Vector((394, h.y, h.z))]
        fuera, b = afuera(k, 5 + i, h)
        for n, o in tendido(f'cable_{k:02d}', a, b, dentro + fuera, COLOR_3D[cs[k]['color']]).items():
            obj[n] = o
    # Paso 7: el relé (IN → D8, GND → fila −, VCC → fila + de arriba)
    for i, k in enumerate((19, 20, 21)):
        a = PUNTOS['rele_pines'][i]
        b = B.punta(k)
        por = [a + Vector((0, 0, 8)), a + Vector((0, -4, 14)), Vector((a.x + (b.x - a.x) * 0.5, (a.y + b.y) / 2, 22 + i)),
               Vector((b.x, b.y + 8, 22))]
        for n, o in tendido(f'cable_{k:02d}', a, b, por, COLOR_3D[cs[k]['color']]).items():
            obj[n] = o
    # Paso 8: cables atornillados: jack + → COM; NO → bomba + (rojo) y bomba − (negro) → jack −, por el agujero hasta el
    # depósito. Las uniones con los cables de la bomba, torcidas y tapadas con cinta, junto al depósito
    t, jt = PUNTOS['tornillos'], PUNTOS['jack_t']
    obj['c8_0'] = curva('c8_0', [jt['+'], jt['+'] + Vector((0, 0, 9)), t['COM'] + Vector((0, 0, 9)), t['COM']], 0.85, '#DC2626')
    for i, (desde, hilo, col) in enumerate(((t['NO'], 0, '#DC2626'), (jt['-'], 1, '#1F2937'))):
        h = hs[9 + i]
        bomba = PUNTOS['bomba'] + Vector((-4 + 6 * i, 0, -2))
        ruta = [desde, desde + Vector((0, 0, 10)), Vector((desde.x - 6, 66 + i * 2, 14)), Vector((AGUJERO.x + 12, 66 + i * 2, 30)),
                Vector((AGUJERO.x + 10, h.y + 3, 120)), Vector((AGUJERO.x + 6, h.y, h.z - 1)), Vector((AGUJERO.x - 4, h.y, h.z)),
                Vector((380, 90 - i * 2, 176)), Vector((160, 90 - i * 2, 178)), Vector((90, 40 + i * 2, PARED + 130)),
                Vector((bomba.x, 2 * i, PARED + 70)), bomba]
        obj[f'c8_{i + 1}'] = curva(f'c8_{i + 1}', ruta, 0.85, col)
        obj[f'cinta_{i}'] = pintar(barra((152, 90 - i * 2, 178), (166, 90 - i * 2, 178), 1.8, 12), '#334155')
    PUNTOS['cinta'] = Vector((159, 89, 182))

    # Herramientas
    obj['pistola'] = pistola_silicona()
    guardar_casa(obj)
    return obj


NODO = []


# ---------------- grupos ----------------
def grupos(obj):
    g = {}
    pref = lambda *ps: [k for k in obj if k.startswith(ps)]
    g['caja'] = ['piso', 'pared_f', 'pared_t', 'pared_i']
    g['tapa_lista'] = ['tapa', 'ventana', 'hoja_a', 'hoja_b', 'palito_bis']
    g['servo_puesto'] = ['soporte', 'servo', 'servo_eje', 'brazo'] + pref('sc_')
    g['adentro'] = ['maceta', 'tierra', 'planta', 'deposito', 'agua', 'bomba', 'manguera', 'clip', 'humedad', 'dht', 'cinta_dht',
                    'led', 'led_patas', 'cinta_led']
    g['placas'] = ['arduino', 'protoboard', 'rele', 'jack']
    g['paso1'] = pref('cable_00', 'cable_01', 'cable_02', 'cable_03')
    g['paso2'] = pref('cable_04', 'cable_05', 'cable_06') + ['conector_servo']
    g['paso3'] = pref('cable_07', 'cable_08') + ['boton', 'boton_tapa']
    g['paso4'] = pref('cable_09', 'cable_10', 'cable_11') + ['r220']
    g['paso5'] = pref('cable_12', 'cable_13', 'cable_14')
    g['paso6'] = pref('cable_15', 'cable_16', 'cable_17', 'cable_18')
    g['paso7'] = pref('cable_19', 'cable_20', 'cable_21')
    g['paso8'] = pref('c8_', 'cinta_') + ['fuente', 'fuente_cable']
    g['circuito'] = g['placas'] + sum((g[f'paso{i}'] for i in range(1, 9)), [])
    g['todo'] = ['mesa', 'pared_d_agujero'] + g['caja'] + g['tapa_lista'] + g['servo_puesto'] + g['adentro'] + g['circuito']
    return g


# ---------------- animaciones ----------------
def angulo_ventana(theta):
    """Cuánto sube la ventana (grados) cuando el servo está en 'theta': se apoya en el palito."""
    t = math.radians(theta)
    u = Vector((-math.cos(t), math.sin(t)))        # a lo largo del palito, del eje hacia la punta (en x, z)
    n = Vector((math.sin(t), math.cos(t)))         # hacia arriba del palito
    s0 = Vector((EJE_SERVO.x, EJE_SERVO.z))
    pts = [s0 + u * d + n * 5 for d in [i * 2.0 for i in range(-4, int(L_PALITO / 2) + 1)]]
    p = Vector((PIVOTE.x, PIVOTE.z))
    for phi10 in range(0, 860, 5):
        phi = math.radians(phi10 / 10)
        w = Vector((math.cos(phi), math.sin(phi)))
        m = Vector((math.sin(phi), -math.cos(phi)))
        if all(not (0 <= (q - p).dot(w) <= 80) or (q - p).dot(m) >= 6.3 for q in pts):
            return phi10 / 10
    return 86.0


def mover_servo(obj, claves, brazo_n='brazo', con_ventana=True):
    """claves: [(cuadro, grados)]. El brazo gira (y la ventana se apoya en el palito), cuadro por cuadro."""
    claves = sorted(claves)
    b = obj[brazo_n]
    for (f0, a0), (f1, a1) in zip(claves, claves[1:]):
        for f in range(f0, f1 + 1):
            th = a0 + (a1 - a0) * suave((f - f0) / max(1, f1 - f0))
            if brazo_n == 'brazo':
                b.rotation_euler = (0, math.radians(th), 0)
            else:
                b.rotation_euler = (0, 0, math.radians(th))
            b.keyframe_insert('rotation_euler', frame=f)
            if con_ventana:
                abrir(obj, [(f, angulo_ventana(th))])


def abrir(obj, claves):
    for n in ('ventana', 'hoja_b'):
        for f, phi in claves:
            obj[n].rotation_euler = (0, -math.radians(phi), 0)
            obj[n].keyframe_insert('rotation_euler', frame=f)


def color_led(nombre, valores):
    m = bpy.data.materials[nombre]
    nodo = m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for f, h in valores:
        m.diffuse_color = (*srgb(h), 1)
        m.keyframe_insert('diffuse_color', frame=f)
        nodo.default_value = (*srgb(h), 1)
        nodo.keyframe_insert('default_value', frame=f)


def visible_entre(o, f0, f1):
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=1)
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=f0)
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=f1)


def presionar(obj, f, dur=8):
    t = obj['boton_tapa']
    casa = Vector(t['casa'])
    llaves(t, 'location', [(f - 3, casa), (f, casa - Vector((0, 0, 1.2))), (f + dur, casa - Vector((0, 0, 1.2))), (f + dur + 3, casa)])


def recorrer(o, puntos, f0, f1):
    """Mueve 'o' por posiciones absolutas (como un lápiz que sigue una línea)."""
    n = len(puntos) - 1
    for i, p in enumerate(puntos):
        o.location = Vector(p)
        o.keyframe_insert('location', frame=round(f0 + (f1 - f0) * i / n))


# ---------------- tomas ----------------
def toma(nombre, obj, cam):
    reiniciar(obj, cam)
    color_led('led', [(1, '#E2E8F0')])
    G = grupos(obj)

    def ver(*nombres):
        for n in nombres:
            for k in (G[n] if n in G else [n]):
                obj[k].hide_render = False

    etiquetas, efectos, pl = {}, {}, []
    E = lambda texto, punto, f0=1, f1=99999: etiquetas.__setitem__(texto, (tuple(punto), f0, f1))
    lejos = Vector((260, -420, 420))
    seg = 8
    ZT = Z_TAPA + GROSOR_TAPA
    tapa_casa = Vector(obj['tapa']['casa'])
    vista_general = [(1, 9999, (760, -760, 560), (300, 0, 80), (720, -780, 540), (300, 0, 80), 30)]

    if nombre == 'piezas':
        seg = 9
        ver('mesa', 'caja', 'pared_d', 'tapa_entera')
        # Las piezas impresas y lo demás, sobre la mesa delante de la caja
        lugar = {'hoja_a': (-80, -150, -ZT + 0.5), 'hoja_b': (-80, -215, -ZT + 0.5), 'soporte': (-90, -212, -190),
                 'clip': (90, -265, -CLIP.z + 4), 'palito_bis': (-40, -240, -PIVOTE.z + 1.5)}
        for n, p in lugar.items():
            o = obj[n]
            o.hide_render = False
            o.location = Vector(o['casa']) + Vector(p)
        obj['soporte'].rotation_euler = (math.radians(-90), 0, 0)
        obj['palito_bis'].rotation_euler = (0, 0, math.radians(90))
        for n in ('servo_m', 'servo_m_eje', 'brazo_m'):
            obj[n].hide_render = False
            obj[n].location = Vector(obj[n]['casa']) + Vector((-120, -50, 0))
        pl = [(1, 140, (250, -520, 260), (250, -195, 10), (290, -510, 250), (255, -195, 10), 36),
              (141, 270, (180, -400, 140), (220, -200, 5), (210, -395, 135), (230, -200, 5), 42)]
        E('Hojas de la bisagra', (170, -170, 10), 1, 270); E('Soporte del servo', (231, -185, 24), 1, 270)
        E('Clip de la manguera', (290, -176, 14), 1, 270); E('Palito de pincho', (200, -240, 6), 141, 270)
        E('Servo SG90', (350, -160, 34), 1, 140)
    elif nombre == 'caja':
        seg = 8
        ver('mesa', 'caja', 'pared_d', 'tapa_entera')
        pl = [(1, 240, (820, -700, 520), (200, 0, 90), (420, -820, 420), (200, 0, 90), 32)]
        E('Caja transparente', (60, -100, 120), 20); E('Tapa: el techo', (100, -40, 206), 60)
        E('40 cm', (200, -100, 6), 110); E('20 cm de ancho', (400, -10, 6), 130); E('20 cm de alto', (400, -100, 110), 150)
    elif nombre == 'ventana':
        seg = 15
        ver('mesa', 'caja', 'pared_d', 'tapa_entera', 'regla', 'plumon', 'cutter')
        crecer(obj['marca_vent'], 40, 140)
        p = obj['plumon']
        recorrer(p, [(VX0 - 40, -VY - 60, ZT + 60), (VX0, -VY, ZT + 0.3), (VX1, -VY, ZT + 0.3), (VX1, VY, ZT + 0.3), (VX0, VY, ZT + 0.3),
                     (VX0, -VY, ZT + 0.3), (VX0 - 60, -VY - 160, ZT + 120)], 25, 160)
        p.rotation_euler = (math.radians(-20), math.radians(-15), 0)
        tramo(obj['regla'], [(0, -60, 50), (0, 0, 0), (0, 0, 0), (0, -60, 60), (0, -300, 60)], 1, 175)
        for n in ('cota_8', 'cota_6'):
            obj[n].hide_render = False
        crecer(obj['cota_8'], 150, 170); crecer(obj['cota_6'], 165, 185)
        c = obj['cutter']
        recorrer(c, [lejos, (VX0, -VY, ZT), (VX1, -VY, ZT), (VX1, VY, ZT), (VX0, VY, ZT), (VX0, -VY, ZT), lejos], 200, 330)
        c.rotation_euler = (0, 0, math.radians(-30))
        obj['tapa_entera'].keyframe_insert('hide_render', frame=1)
        obj['tapa_entera'].hide_render = True
        obj['tapa_entera'].keyframe_insert('hide_render', frame=335)
        aparece(obj['tapa'], 335)
        aparece(obj['ventana'], 335)
        desaparece(obj['marca_vent'], 335)
        tramo(obj['ventana'], [(0, 0, 0), (0, 0, 0), (0, 0, 60), (-40, -230, 40), (-40, -230, -Z_TAPA + 0.5)], 340, 440)
        pl = [(1, 195, (VX0 - 120, -300, 420), (280, -10, ZT), (VX0 - 100, -280, 400), (280, -10, ZT), 34),
              (196, 335, (420, -260, 380), (280, 0, ZT), (440, -240, 370), (280, 0, ZT), 34),
              (336, 450, (560, -560, 430), (240, -60, 120), (540, -580, 410), (240, -80, 110), 30)]
        E('Cerca de un lado, no en el centro', (280, 0, ZT), 40, 140); E('8 cm', (280, -VY - 12, ZT), 165, 195)
        E('6 cm', (VX1 + 12, 0, ZT), 180, 195); E('El docente corta con el cutter', (VX1, -VY, ZT), 215, 330)
        E('La ventana: guárdenla', (200, -230, 4), 420)
    elif nombre == 'agujero':
        seg = 11
        ver('mesa', 'caja', 'pared_d', 'tapa', 'ventana', 'plumon', 'cutter')
        crecer(obj['marca_agujero'], 30, 110)
        p = obj['plumon']
        pts = [(AGUJERO.x + 30, AGUJERO.y - 50, AGUJERO.z + 80)]
        for i in range(13):
            a = 2 * math.pi * i / 12
            pts.append((AGUJERO.x + 1, AGUJERO.y + math.cos(a) * R_AGUJERO, AGUJERO.z + math.sin(a) * R_AGUJERO))
        pts.append((AGUJERO.x + 120, AGUJERO.y - 60, AGUJERO.z + 100))
        recorrer(p, pts, 20, 120)
        p.rotation_euler = (0, math.radians(-75), 0)
        c = obj['cutter']
        recorrer(c, [Vector((560, -60, 300))] + [Vector(q) for q in pts[1:-1]] + [Vector((560, -60, 300))], 140, 250)
        c.rotation_euler = (0, math.radians(-60), math.radians(180))
        obj['pared_d'].keyframe_insert('hide_render', frame=1)
        obj['pared_d'].hide_render = True
        obj['pared_d'].keyframe_insert('hide_render', frame=255)
        aparece(obj['pared_d_agujero'], 255)
        desaparece(obj['marca_agujero'], 255)
        ver('marca_afuera')
        crecer(obj['marca_afuera'], 260, 320)
        pl = [(1, 130, (720, -120, 300), (AGUJERO.x, AGUJERO.y, AGUJERO.z - 10), (700, -150, 290), (AGUJERO.x, AGUJERO.y, AGUJERO.z - 10), 40),
              (131, 255, (640, -40, 230), (AGUJERO.x, AGUJERO.y, AGUJERO.z), (630, -60, 225), (AGUJERO.x, AGUJERO.y, AGUJERO.z), 44),
              (256, 330, (820, -560, 480), (430, 0, 60), (800, -580, 460), (440, 0, 60), 30)]
        E('Cerca de arriba: lejos del agua', (AGUJERO.x, AGUJERO.y, AGUJERO.z + 20), 30, 130)
        E('Unos 3 cm', (AGUJERO.x, AGUJERO.y - R_AGUJERO, AGUJERO.z), 90, 130)
        E('El docente lo corta', (AGUJERO.x, AGUJERO.y, AGUJERO.z), 150, 255)
        E('Por aquí entran los cables', (AGUJERO.x, AGUJERO.y, AGUJERO.z), 256)
        E('Afuera: Arduino, protoboard, relé y jack', (525, -2, 2), 290)
    elif nombre == 'lugares':
        seg = 11
        ver('mesa', 'caja', 'pared_d_agujero', 'tapa', 'ventana', 'marca_maceta', 'marca_deposito', 'marca_afuera', 'plumon')
        for n in ('tapa', 'ventana'):
            tramo(obj[n], [(0, 0, 0), (0, 0, 120), (0, 340, 160)], 1, 45)
        crecer(obj['marca_maceta'], 60, 130)
        crecer(obj['marca_deposito'], 140, 210)
        p = obj['plumon']
        pts = [lejos]
        for i in range(13):
            a = 2 * math.pi * i / 12
            pts.append((MACETA.x + math.cos(a) * (R_MACETA - 4), MACETA.y + math.sin(a) * (R_MACETA - 4), PARED + 0.4))
        recorrer(p, pts, 50, 130)
        x0, x1, y0, y1, _ = DEPOSITO
        recorrer(p, [pts[-1], (x0, y0, PARED + 0.4), (x1, y0, PARED + 0.4), (x1, y1, PARED + 0.4), (x0, y1, PARED + 0.4), (x0, y0, PARED + 0.4),
                     lejos], 135, 230)
        p.rotation_euler = (math.radians(-20), 0, 0)
        pl = [(1, 240, (300, -560, 560), (200, 0, 0), (260, -560, 540), (200, 0, 0), 32),
              (241, 330, (900, -620, 520), (330, 0, 40), (880, -640, 500), (330, 0, 40), 28)]
        E('Maceta', (MACETA.x, MACETA.y - R_MACETA, 4), 80); E('Depósito de agua', ((x0 + x1) / 2, y0, 4), 160)
        E('Afuera: las placas', (525, -60, 2), 245)
    elif nombre == 'bisagra':
        seg = 14
        ver('mesa', 'caja', 'pared_d_agujero', 'tapa', 'ventana', 'hoja_a', 'hoja_b', 'palito_bis')
        tramo(obj['hoja_a'], [(0, -60, 50), (0, -60, 50), (0, 0, 0)], 1, 60)
        tramo(obj['hoja_b'], [(0, 60, 50), (0, 60, 50), (0, 0, 0)], 1, 75)
        tramo(obj['palito_bis'], [(0, -140, 0), (0, -140, 0), (0, 0, 0)], 1, 150)
        gotas = [obj[f'gota_bis_{i}'] for i in range(4)]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        ver('pistola')
        poner_gotas(obj['pistola'], gotas, 200, 40, lejos)
        pl = [(1, 160, (VX0 - 60, -200, 300), (VX0, 0, ZT), (VX0 - 40, -190, 290), (VX0, 0, ZT), 38),
              (161, 420, (VX0 - 160, -260, 360), (VX0, 0, ZT), (VX0 - 170, -230, 350), (VX0, 0, ZT), 36)]
        E('Dos hojas, nudillos alineados', (VX0, 0, PIVOTE.z + 4), 60, 150); E('Palito de pincho', (VX0, -VY - 5, PIVOTE.z), 110, 170)
        E('Una hoja al techo', (VX0 - 10, -15, ZT + 3), 200, 420); E('La otra a la ventana', (VX0 + 10, 15, ZT + 3), 230, 420)
    elif nombre == 'bisagra_prueba':
        seg = 7
        ver('mesa', 'caja', 'pared_d_agujero', 'tapa', 'ventana', 'hoja_a', 'hoja_b', 'palito_bis')
        for i in range(4):
            obj[f'gota_bis_{i}'].hide_render = False
        abrir(obj, [(20, 0), (70, 75), (120, 75), (170, 0), (210, 0)])
        pl = [(1, 210, (520, -360, 420), (VX0 + 30, 0, ZT + 20), (500, -380, 400), (VX0 + 30, 0, ZT + 20), 34)]
        E('Abre y cierra sin trabarse', (VX0 + 40, 0, ZT + 20), 70, 170)
    elif nombre == 'servo_0':
        seg = 11
        ver('mesa', 'caja', 'pared_d_agujero', *G['tapa_lista'], 'arduino', 'servo_m', 'servo_m_eje', 'brazo_m', 'usb', 'usb_cable')
        B = NODO[0]
        sal = Vector((470 + 16.6, -110, 4.5))
        tri = cable_triple('smc', [sal, sal + Vector((10, 0, 0)), Vector((500, -95, 4)), Vector((505, -85, 4))])
        con = pintar(caja(7.8, 8, 2.6, 505, -81, 4.5), '#111827')
        extra = dict(tri)
        extra['smc_con'] = con
        for i, (k, col) in enumerate((('GND', '#78350F'), ('5V', '#DC2626'), ('D9', '#F97316'))):
            a = Vector((505 + (i - 1) * 2.54, -77, 4.5))
            if k == 'GND':
                b = B.W(B.c['cables_mm'][0]['puntos'][0], Z_HEADER)
            elif k == '5V':
                b = B.W(B.c['cables_mm'][1]['puntos'][0], Z_HEADER)
            else:
                b = B.punta(4)
            por = [a + Vector((0, 6, 1)), Vector((a.x, b.y - 10, 20 + i * 2)) if k != 'D9' else Vector((a.x + 30, -40, 30))]
            for n, o in tendido(f'sm_{k}', a, b, por, col, hembra_en_a=False).items():
                extra[n] = o
        for n, o in extra.items():
            o.hide_render = False
            if n.startswith('sm_') and not n.endswith(('_p0', '_p1')):
                crecer(o, 20 + 25 * ('GND', '5V', 'D9').index(n[3:]), 50 + 25 * ('GND', '5V', 'D9').index(n[3:]))
        aparece(obj['usb'], 150); aparece(obj['usb_cable'], 150)
        mover_servo(obj, [(160, 0), (175, 12), (190, 0)], brazo_n='brazo_m', con_ventana=False)
        pl = [(1, 140, (560, -260, 160), (495, -70, 5), (540, -250, 150), (495, -70, 5), 40),
              (141, 330, (380, -260, 180), (470, -80, 10), (390, -250, 170), (470, -80, 10), 40)]
        E('Café → GND', B.W(B.c['cables_mm'][0]['puntos'][0], Z_HEADER + 4), 40, 140)
        E('Rojo → 5V', B.W(B.c['cables_mm'][1]['puntos'][0], Z_HEADER + 4), 65, 140)
        E('Naranja → pin 9', B.punta(4) + Vector((0, 0, 4)), 90, 140)
        E('USB: lo conecta el docente', obj['usb']['casa'], 150, 200); E('El servo queda en 0°', (470, -110, 34), 200)
        toma.extra = extra
    elif nombre == 'soporte':
        seg = 10
        ver('mesa', 'caja', 'pared_d_agujero', *G['tapa_lista'], 'soporte')
        tramo(obj['soporte'], [(0, -40, -90), (0, -40, -90), (0, 0, 0)], 1, 90)
        gotas = [obj['gota_sop_0'], obj['gota_sop_1']]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        gota(gotas[0], 20, 40); gota(gotas[1], 30, 50)
        pl = [(1, 300, (280, -230, 150), (315, 15, 192), (300, -220, 148), (315, 15, 192), 40)]
        E('Soporte del servo, bajo el techo', (EJE_SERVO.x + 5, 20, 184), 80); E('Junto al corte', (VX1 - 5, -VY, Z_TAPA), 120)
        E('Lado contrario a la bisagra', (VX0, -VY, ZT + 4), 180)
    elif nombre == 'palito':
        seg = 15
        ver('mesa', 'caja', 'pared_d_agujero', *G['tapa_lista'], 'soporte', 'servo', 'servo_eje', 'brazo', 'sc_0', 'sc_1', 'sc_2')
        fuera_ = Vector((0, -70, -40))
        # El brazo (con el palito ya pegado encima) llega al eje del servo, afuera; después el servo entra en el soporte
        tramo(obj['servo'], [fuera_, fuera_, fuera_, Vector()], 1, 300)
        tramo(obj['servo_eje'], [fuera_, fuera_, fuera_, Vector()], 1, 300)
        tramo(obj['brazo'], [fuera_ + Vector((0, -40, 0)), fuera_, fuera_, Vector()], 1, 300)
        for k in ('sc_0', 'sc_1', 'sc_2'):
            crecer(obj[k], 310, 400)
        pl = [(1, 150, (200, -330, 120), (EJE_SERVO.x - 20, -70, 150), (220, -320, 115), (EJE_SERVO.x - 20, -70, 150), 38),
              (151, 300, (240, -330, 150), (EJE_SERVO.x - 20, -20, 185), (250, -320, 145), (EJE_SERVO.x - 20, -20, 185), 38),
              (301, 450, (600, -260, 120), (360, 30, 180), (590, -250, 125), (370, 40, 175), 36)]
        E('Brazo en el eje, en 0°', EJE_SERVO + Vector((0, -70 - 3, -40)), 20, 150)
        E('Palito de paleta, acostado', EJE_SERVO + Vector((-40, -75, -40)), 60, 150)
        E('Eje del lado del corte', EJE_SERVO + Vector((0, -4, 0)), 200, 300)
        E('Justo debajo de la ventana', (VX0 + 30, 0, Z_TAPA - 6), 240, 300)
        E('Cable por la ranura', (EJE_SERVO.x + 22, 30, 191), 320)
    elif nombre == 'final1':
        seg = 8
        ver('mesa', 'caja', 'pared_d_agujero', *G['tapa_lista'], *G['servo_puesto'])
        for i in range(4):
            obj[f'gota_bis_{i}'].hide_render = False
        orbita(cam, 1, 240, Vector((260, 0, 130)), 560, 400, 70, 25, 32, hacia=(260, 0, 140))
        E('Ventana', (280, 0, ZT), 20); E('Bisagra', (VX0, 0, PIVOTE.z + 3), 40); E('Servo y palito', (EJE_SERVO.x, 0, 185), 60)
        E('Agujero de los cables', AGUJERO, 80)

    # ---------------- Parte 2: el circuito ----------------
    elif nombre == 'adentro_afuera':
        seg = 13
        ver('todo')
        for n in G['circuito']:
            if n not in G['placas']:
                obj[n].hide_render = True
        pl = [(1, 200, (220, -720, 420), (200, 0, 90), (180, -700, 400), (200, 0, 90), 30),
              (201, 390, (900, -560, 420), (460, 0, 30), (880, -580, 400), (470, 0, 30), 30)]
        E('Maceta', (MACETA.x, MACETA.y - R_MACETA, 60), 15, 200); E('Depósito con la bomba', (65, -45, 90), 40, 200)
        E('Sensor de humedad', (SENSOR_H.x, SENSOR_H.y, Z_TIERRA + 40), 65, 200); E('DHT11 en la pared', DHT, 90, 200)
        E('Luz en el techo', LED + Vector((0, 0, -10)), 115, 200); E('Servo de la ventana', (EJE_SERVO.x, 10, 185), 140, 200)
        E('Arduino', NODO[0].W((100, 85), 14), 210)
        E('Protoboard', NODO[0].W((195, 85), 10), 240); E('Relé', PUNTOS['rele'], 270); E('Jack', PUNTOS['jack'], 300)
    elif nombre == 'paso1':
        seg = 7
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + G['paso1']
        for i, n in enumerate([k for k in G['paso1'] if not k.endswith(('_p0', '_p1'))]):
            crecer(obj[n], 20 + i * 30, 50 + i * 30)
        pl = [(1, 210, (690, -300, 300), (520, 10, 10), (680, -290, 290), (525, 10, 10), 34)]
        E('5V y GND a las filas de abajo', NODO[0].W((140, 110), 20), 30, 90); E('Filas de abajo con las de arriba', NODO[0].W((231, 84), 20), 100)
    elif nombre == 'servo_cables':
        seg = 13
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + G['paso1'] + G['paso2']
        for k in ('sc_0', 'sc_1', 'sc_2'):
            crecer(obj[k], 10, 150)
        for i, n in enumerate(('cable_04', 'cable_05', 'cable_06')):
            crecer(obj[n], 170 + i * 25, 200 + i * 25)
        pl = [(1, 160, (700, -420, 420), (360, 30, 140), (690, -430, 400), (380, 30, 120), 30),
              (161, 390, (640, -200, 200), (470, 20, 10), (630, -190, 190), (480, 20, 10), 36)]
        E('El cable del servo, por el techo', (360, 45, 197), 20, 100); E('Entra por el agujero', AGUJERO, 60, 160)
        E('Conector del servo', (428, 60, 6), 140, 260)
        E('Naranja → D9', NODO[0].punta(4) + Vector((0, 0, 4)), 200); E('Rojo → fila +', NODO[0].punta(5) + Vector((0, 0, 4)), 230)
        E('Café → fila −', NODO[0].punta(6) + Vector((0, 0, 4)), 260)
    elif nombre == 'boton':
        seg = 6
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + G['paso1'] + G['paso2'] + G['paso3']
        tramo(obj['boton'], [(0, 0, 30), (0, 0, 30), (0, 0, 0)], 1, 40)
        tramo(obj['boton_tapa'], [(0, 0, 30), (0, 0, 30), (0, 0, 0)], 1, 40)
        crecer(obj['cable_07'], 60, 110); crecer(obj['cable_08'], 100, 140)
        pl = [(1, 180, (720, -260, 200), (590, 0, 10), (710, -250, 190), (595, 0, 10), 40)]
        E('Botón: A24, D24, A26 y D26', PUNTOS['boton'], 30, 180); E('D2 → E24', NODO[0].punta(7) + Vector((0, 0, 4)), 100)
    elif nombre == 'luz':
        seg = 12
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + sum((G[f'paso{i}'] for i in range(1, 5)), [])
        crecer(obj['cable_09'], 20, 170); crecer(obj['cable_10'], 35, 185)
        tramo(obj['r220'], [(0, 0, 30), (0, 0, 30), (0, 0, 0)], 1, 230)
        crecer(obj['cable_11'], 250, 300)
        pl = [(1, 120, (120, -210, 150), (LED.x, LED.y, 190), (135, -200, 148), (LED.x, LED.y, 190), 44),
              (121, 200, (700, -420, 420), (330, 20, 150), (690, -430, 400), (340, 20, 130), 30),
              (201, 360, (700, -240, 190), (560, 0, 10), (690, -230, 180), (565, 0, 10), 38)]
        E('LED blanco, apuntando a la planta', LED + Vector((0, 0, -10)), 15, 120)
        E('Pata corta → fila −', NODO[0].punta(9) + Vector((0, 0, 4)), 210); E('Pata larga → A17', NODO[0].punta(10) + Vector((0, 0, 4)), 210)
        E('220 Ω: C13 a C17', NODO[0].hoyo('C15', 14), 230)
        E('D6 → E13', NODO[0].punta(11) + Vector((0, 0, 4)), 290)
    elif nombre == 'humedad_cables':
        seg = 11
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + sum((G[f'paso{i}'] for i in range(1, 6)), [])
        for i, n in enumerate(('cable_14', 'cable_12', 'cable_13')):
            crecer(obj[n], 20 + i * 15, 170 + i * 15)
        pl = [(1, 130, (150, -330, 220), (SENSOR_H.x, SENSOR_H.y, 130), (170, -320, 210), (SENSOR_H.x, SENSOR_H.y, 130), 36),
              (131, 330, (700, -240, 200), (560, 0, 10), (690, -230, 190), (565, 0, 10), 38)]
        E('AOUT, VCC y GND', PUNTOS['humedad_pines'][1], 15, 130)
        E('AOUT → A0', NODO[0].punta(14) + Vector((0, 0, 4)), 180); E('VCC → fila +', NODO[0].punta(12) + Vector((0, 0, 4)), 200)
        E('GND → fila −', NODO[0].punta(13) + Vector((0, 0, 4)), 220)
    elif nombre == 'dht':
        seg = 12
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + sum((G[f'paso{i}'] for i in range(1, 7)), [])
        for n in ('dht', 'cinta_dht'):
            tramo(obj[n], [(0, -90, 0), (0, -90, 0), (0, 0, 0)], 1, 50)
        aparece(obj['cinta_dht'], 60)
        for i, n in enumerate(('cable_15', 'cable_16', 'cable_17')):
            crecer(obj[n], 80 + i * 15, 220 + i * 15)
        crecer(obj['cable_18'], 270, 320)
        pl = [(1, 150, (300, -260, 160), (DHT.x, DHT.y, DHT.z), (320, -250, 150), (DHT.x, DHT.y, DHT.z), 36),
              (151, 360, (700, -240, 200), (555, 0, 10), (690, -230, 190), (560, 0, 10), 38)]
        E('A media altura, lejos del agua', DHT + Vector((0, -6, 16)), 30, 150); E('Cinta', DHT + Vector((-9, -2, 11)), 70, 150)
        E('S → A8', NODO[0].punta(15) + Vector((0, 0, 4)), 200); E('+ → fila +', NODO[0].punta(16) + Vector((0, 0, 4)), 220)
        E('− → fila −', NODO[0].punta(17) + Vector((0, 0, 4)), 240); E('D7 → E8', NODO[0].punta(18) + Vector((0, 0, 4)), 300)
    elif nombre == 'rele':
        seg = 8
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + sum((G[f'paso{i}'] for i in range(1, 8)), [])
        for i, n in enumerate(('cable_19', 'cable_20', 'cable_21')):
            crecer(obj[n], 30 + i * 30, 70 + i * 30)
        pl = [(1, 240, (430, -200, 220), (495, 15, 10), (440, -190, 210), (500, 15, 10), 38)]
        E('IN → D8', NODO[0].punta(19) + Vector((0, 0, 4)), 60); E('GND → fila −', NODO[0].punta(20) + Vector((0, 0, 4)), 90)
        E('VCC → fila +', NODO[0].punta(21) + Vector((0, 0, 4)), 120); E('Relé', PUNTOS['rele'], 1, 60)
    elif nombre == 'bomba':
        seg = 15
        ver('todo')
        for n in G['circuito']:
            obj[n].hide_render = n not in G['placas'] + sum((G[f'paso{i}'] for i in range(1, 9)), [])
        for n in ('fuente', 'fuente_cable'):
            obj[n].hide_render = True
        crecer(obj['c8_0'], 20, 60)
        crecer(obj['c8_1'], 80, 220); crecer(obj['c8_2'], 100, 240)
        for n in ('cinta_0', 'cinta_1'):
            aparece(obj[n], 260)
        aparece(obj['fuente'], 330); aparece(obj['fuente_cable'], 330)
        tramo(obj['fuente'], [(-40, -30, 20), (-40, -30, 20), (0, 0, 0)], 300, 340)
        pl = [(1, 75, (360, -160, 160), (450, 20, 10), (370, -150, 150), (455, 20, 10), 40),
              (76, 250, (700, -500, 460), (250, 40, 120), (680, -520, 440), (240, 40, 120), 30),
              (251, 300, (170, -260, 140), (159, 89, 176), (180, -250, 138), (159, 89, 176), 40),
              (301, 450, (360, -170, 150), (440, 20, 10), (370, -160, 140), (445, 20, 10), 40)]
        E('Jack + → COM', PUNTOS['tornillos']['COM'] + Vector((0, 0, 4)), 30, 75)
        E('NO → cable rojo de la bomba', (300, 90, 178), 120, 250); E('Negro de la bomba → jack −', (240, 88, 176), 150, 250)
        E('Uniones con cinta aislante', PUNTOS['cinta'], 260, 300); E('La fuente de 5 V, en el jack', PUNTOS['fuente'], 345)
    elif nombre == 'agua':
        seg = 14
        ver('todo')
        tramo(obj['bomba'], [(0, -80, 160), (0, -80, 160), (0, 0, 160), (0, 0, 0)], 1, 80)
        for n in ('clip', 'gota_clip'):
            tramo(obj[n], [(0, -80, 0), (0, -80, 0), (0, 0, 0)], 1, 160)
        obj['manguera'].hide_render = False
        crecer(obj['manguera'], 170, 300)
        pl = [(1, 110, (40, -360, 260), (65, 0, 40), (60, -350, 250), (65, 0, 40), 34),
              (111, 300, (140, -320, 150), (170, 60, 140), (160, -310, 148), (180, 60, 135), 34),
              (301, 420, (360, -250, 130), (SENSOR_H.x, SENSOR_H.y, Z_TIERRA + 10), (350, -240, 128), (SENSOR_H.x, SENSOR_H.y, Z_TIERRA + 10), 40)]
        E('Bomba sumergida, acostada', PUNTOS['bomba'], 70, 110); E('Clip en la pared', CLIP + Vector((0, -6, 6)), 140, 300)
        E('La manguera apunta a la tierra', (CLIP.x, CLIP.y, Z_TIERRA + 30), 250, 300)
        E('Sensor sin pasar la línea', (SENSOR_H.x, SENSOR_H.y, Z_TIERRA + 4), 310)
    elif nombre == 'final2':
        seg = 9
        ver('todo')
        orbita(cam, 1, 270, Vector((320, 0, 90)), 900, 520, 75, 30, 30, hacia=(320, 0, 90))
        E('Afuera, lejos del agua', NODO[0].W((110, 60), 20), 30)

    # ---------------- Parte 3: el programa y las pruebas ----------------
    elif nombre == 'usb':
        seg = 6
        ver('todo', 'usb', 'usb_cable')
        obj['fuente'].hide_render = True
        obj['fuente_cable'].hide_render = True
        tramo(obj['usb'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 1, 50)
        tramo(obj['usb_cable'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 1, 50)
        pl = [(1, 180, (300, -260, 180), (440, -20, 10), (310, -250, 170), (445, -20, 10), 38)]
        E('USB a la computadora', obj['usb']['casa'], 30); E('Fuente desenchufada', PUNTOS['jack'], 60)
    elif nombre == 'ventana_boton':
        seg = 13
        ver('todo', 'usb', 'usb_cable')
        obj['fuente'].hide_render = True
        obj['fuente_cable'].hide_render = True
        presionar(obj, 40)
        mover_servo(obj, [(45, 0), (85, 60), (200, 60), (240, 0), (300, 0)])
        presionar(obj, 195)
        pl = [(1, 40, (700, -200, 190), (590, 0, 10), (690, -190, 185), (590, 0, 10), 40),
              (41, 390, (560, -420, 380), (280, 0, 200), (540, -430, 370), (280, 0, 200), 32)]
        E('Botón', PUNTOS['boton'], 1, 40); E('El palito empuja la ventana', (285, 0, 240), 90, 190); E('Otro toque: se cierra', (280, 0, 210), 230)
    elif nombre == 'angulos':
        seg = 13
        ver('todo', 'usb', 'usb_cable')
        obj['fuente'].hide_render = True
        obj['fuente_cable'].hide_render = True
        mover_servo(obj, [(1, 0), (30, 30), (110, 30), (140, 60), (220, 60), (250, 90), (330, 90), (360, 0), (390, 0)])
        pl = [(1, 390, (300, -330, 285), (285, 0, 222), (310, -325, 280), (285, 0, 222), 36)]
        E('30°', (EJE_SERVO.x, -5, 250), 35, 110); E('60°', (EJE_SERVO.x, -5, 265), 145, 220); E('90°', (EJE_SERVO.x, -5, 275), 255, 330)
    elif nombre == 'fuente':
        seg = 6
        ver('todo', 'usb', 'usb_cable')
        tramo(obj['fuente'], [(-40, -30, 20), (-40, -30, 20), (0, 0, 0)], 1, 60)
        pl = [(1, 180, (360, -170, 150), (440, 20, 10), (370, -160, 140), (445, 20, 10), 40)]
        E('Fuente de 5 V', PUNTOS['fuente'], 60)
    elif nombre == 'riego':
        seg = 10
        ver('todo', 'usb', 'usb_cable')
        visible_entre(obj['chorro'], 60, 220)
        for cuadro in range(60, 220):
            efectos.setdefault(cuadro, {})['bomba'] = True
        pl = [(1, 300, (380, -200, 140), (200, 70, 105), (370, -190, 138), (200, 70, 105), 36)]
        E('La bomba riega', (CLIP.x, CLIP.y, Z_TIERRA + 16), 70, 220)
    elif nombre == 'luz_prueba':
        seg = 7
        ver('todo', 'usb', 'usb_cable')
        color_led('led', [(1, '#E2E8F0'), (40, '#E2E8F0'), (41, '#FFFFFF'), (170, '#FFFFFF'), (171, '#E2E8F0')])
        for cuadro in range(41, 171):
            efectos.setdefault(cuadro, {})['led'] = True
        pl = [(1, 210, (120, -330, 140), (190, 20, 150), (140, -320, 135), (190, 20, 150), 34)]
        E('La luz', LED + Vector((0, 0, -10)), 45, 170)
    elif nombre == 'calor':
        seg = 9
        ver('todo', 'usb', 'usb_cable')
        mover_servo(obj, [(60, 0), (100, 60), (270, 60)])
        pl = [(1, 270, (560, -420, 380), (280, 0, 200), (540, -430, 370), (280, 0, 200), 32)]
        E('Con calor, la ventana se abre', (285, 0, 240), 100)
    elif nombre == 'final':
        seg = 10
        ver('todo', 'usb', 'usb_cable')
        mover_servo(obj, [(1, 0), (60, 60), (300, 60)])
        visible_entre(obj['chorro'], 120, 240)
        color_led('led', [(1, '#FFFFFF')])        # la luz prendida (sin brillo encima: queda bajo la tapa)
        orbita(cam, 1, 300, Vector((300, 0, 100)), 900, 540, 80, 20, 30, hacia=(300, 0, 100))
    else:
        raise SystemExit('Toma desconocida: ' + nombre)
    if pl:
        planos(cam, pl)
    return round(seg * FPS), etiquetas, efectos, pl, {'led': PUNTOS['led']}


TOMAS = ['piezas', 'caja', 'ventana', 'agujero', 'lugares', 'bisagra', 'bisagra_prueba', 'servo_0', 'soporte', 'palito', 'final1',
         'adentro_afuera', 'paso1', 'servo_cables', 'boton', 'luz', 'humedad_cables', 'dht', 'rele', 'bomba', 'agua', 'final2',
         'usb', 'ventana_boton', 'angulos', 'fuente', 'riego', 'luz_prueba', 'calor', 'final']

if __name__ == '__main__':
    obj = preparar()
    cam = escena((960, 540) if PRUEBA else (1280, 720) if HD720 else (1920, 1080), mesa_centro=(300, 0))
    bpy.context.scene.world.color = (0.24, 0.255, 0.275)
    for nombre in TOMAS_PEDIDAS or TOMAS:
        toma.extra = {}
        cuadros, etiquetas, efectos, pl, puntos_fx = toma(nombre, obj, cam)
        renderizar(SALIDA, nombre, cuadros, etiquetas, efectos, pl, cam, puntos_fx, prueba=PRUEBA)
        for o in toma.extra.values():                  # los objetos solo de esa toma (los cables del servo en la mesa)
            bpy.data.objects.remove(o, do_unlink=True)
