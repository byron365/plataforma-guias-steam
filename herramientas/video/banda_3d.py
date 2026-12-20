# Animación 3D de la banda clasificadora (guías 7, 8 y 9 prácticas) para los videos paso a paso.
# Las piezas impresas salen de herramientas/banda_stl.py y van donde las pone herramientas/verificar_banda_stl.py
# (las mismas medidas de la Guía 7): rodillo libre a 7 cm del borde, rodillo del motor 40 cm después, túnel a 31 cm,
# puente de salida, servo bajo el agujero del puente y la canaleta con los tres contenedores (30°, 90° y 150°).
# Los dos circuitos salen de los diagramas oficiales (datos_circuito.py --proyecto banda / clasificador): cada pieza
# y cada cable van en el mismo agujero que en los dibujos de la Guía 8.
# Dónde va cada placa sobre la base (las guías no lo dicen; propuesta para revisar con el docente):
#   nodo banda (B) del lado del motor, con el jack de la fuente; nodo clasificador (C) y la pantalla del otro lado;
#   los cables del bus I2C rodean el inicio de la banda (no pasan por encima de ella).
# Uso: blender --background --factory-startup --python banda_3d.py -- <salida> <carpeta de datos> [toma …] [--prueba] [--720]
#   <carpeta de datos>: con las subcarpetas banda/ y clasificador/ de datos_circuito.py y las pantallas lcd_*.png
#   (texturas_banda.py).
import sys, os, json, math, bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun_3d import *                                     # noqa: E402,F403

args = sys.argv[sys.argv.index('--') + 1:]
PRUEBA = '--prueba' in args
HD720 = '--720' in args
args = [a for a in args if not a.startswith('--')]
SALIDA, DATOS, TOMAS_PEDIDAS = args[0], args[1], args[2:]
GENERADOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'banda_stl.py')

# ---------------- medidas (mm; x a lo largo de la banda, y de lado, z hacia arriba; la base arriba en z = 0) ----------------
XI, XF, ZE = 70.0, 470.0, 55.0        # eje del rodillo libre (7 cm del borde), eje del rodillo del motor (40 cm después)
R_BANDA = 15.5                         # radio de la línea media de la banda (rodillo de 15 + medio grosor)
Z_BANDA = ZE + R_BANDA + 0.6           # cara de arriba de la banda: ahí se apoyan las piezas
XT = XI + 310.0                        # centro del túnel (31 cm del rodillo libre)
X_EJE = XF + 34.0                      # eje del servo: centro del agujero del puente
Z_CANALETA = 32.45                     # cara de abajo de la canaleta (sobre el brazo)
CARA_MOTOR = -54.5
ANG = {'r': 30, 'v': 90, 'a': 150}     # ángulos de la canaleta (R, V, A), como en el programa
COLOR_PIEZA = {'r': '#DC2626', 'v': '#16A34A', 'a': '#2563EB'}


def direccion(grados):
    """Hacia dónde apunta la rampa de la canaleta con el servo en 'grados' (90° = siguiendo la banda)."""
    a = math.radians(grados)
    return Vector((math.sin(a), -math.cos(a), 0))


CONT = {k: Vector((X_EJE, 0, 0)) + direccion(g) * 45 for k, g in ANG.items()}   # bajo la punta de la canaleta

# ---------------- piezas impresas (las funciones de banda_stl.py) ----------------
_texto = open(GENERADOR, encoding='utf-8').read()
_espacio = {'__name__': 'piezas', 'sys': sys}
exec(_texto[:_texto.index('PIEZAS = {')], _espacio)


def impresa(nombre, matriz=Matrix()):
    o = fijar(_espacio[nombre]())
    return mover(o, matriz)


def motor_tt():
    """Motor TT contra su soporte, eje en (XF, z 55) entrando al rodillo, cuerpo hacia el inicio (como la Guía 7)."""
    y0, y1 = CARA_MOTOR, CARA_MOTOR + 19
    caja_eng = pintar(caja(48.2, 19, 22.44, XF - 10.1, (y0 + y1) / 2, ZE), '#FACC15')
    lata = pintar(caja(22, 22.4, 20.38, XF - 45.2, (y0 + y1) / 2, ZE), '#CBD5E1')
    eje = pintar(barra((XF, y1, ZE), (XF, y1 + 9.3, ZE), 2.7, 16), '#F8FAFC')
    partes = [caja_eng, lata, eje]
    for dz in (-4, 4):                                 # las dos lengüetas donde van los cables
        partes.append(pintar(caja(1.5, 3, 4, XF - 57, (y0 + y1) / 2, ZE + dz), '#D4D4D8'))
    return juntar(partes, 'motor')


def servo_sg90():
    xb = X_EJE + 5.35
    fondo = 0.1
    cuerpo = juntar([pintar(caja(22.5, 11.8, 22.7, xb, 0, fondo + 11.35), '#1D4ED8'),
                     pintar(caja(31.9, 11.8, 2.5, xb, 0, 16 + 1.25), '#1D4ED8'),
                     pintar(cil(5.9, fondo + 22.7, fondo + 26.7, X_EJE, 0, 32), '#1D4ED8')], 'servo')
    eje = pintar(cil(2.3, fondo + 26.7, fondo + 29.9, X_EJE, 0, 24), '#F8FAFC')
    return cuerpo, eje


def brazo_servo():
    abajo = Z_CANALETA - 5.2
    return juntar([pintar(cil(3.7, abajo, Z_CANALETA, X_EJE, 0, 32), '#F8FAFC'),
                   pintar(caja(5, 32, 2.6, X_EJE, 0, Z_CANALETA - 1.3), '#F8FAFC')], 'brazo')


def banda_cinta():
    """La banda cerrada en lazo alrededor de los dos rodillos: una cinta de 60 mm de ancho."""
    cu = bpy.data.curves.new('banda', 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'NONE'
    cu.extrude = 30
    cu.bevel_depth = 0.6
    cu.bevel_resolution = 1
    sp = cu.splines.new('POLY')
    pts = []
    for k in range(25):                                  # vuelta en el rodillo del motor (de arriba hacia abajo)
        a = math.pi / 2 - math.pi * k / 24
        pts.append((XF + R_BANDA * math.cos(a), ZE + R_BANDA * math.sin(a)))
    for k in range(25):                                  # vuelta en el rodillo libre (de abajo hacia arriba)
        a = -math.pi / 2 - math.pi * k / 24
        pts.append((XI + R_BANDA * math.cos(a), ZE + R_BANDA * math.sin(a)))
    sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts):
        p.co = (x, z, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new('banda', cu)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat('#1F2937'))
    return o


def cota(nombre, a, b, color='#7C3AED'):
    """Línea de medida con dos topes (para '72 mm', '31 cm', …)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    n = Vector((-d.y, d.x, 0)) * 5 if abs(d.z) < 0.9 else Vector((5, 0, 0))
    return curva(nombre, [a + n, a, b, b + n], 0.7, color, recta=True)


def contenedor(centro, color):
    v = cil(21, 0, 27, centro.x, centro.y)
    booleana(v, cil(19.5, 1.5, 40, centro.x, centro.y), 'DIFFERENCE')
    return pintar(v, mat_alfa(color, 0.45))


def pieza_color(clave, centro):
    return pintar(caja(16, 16, 16, centro[0], centro[1], centro[2] + 8), COLOR_PIEZA[clave])


# ---------------- los dos nodos: el diagrama de la Guía 8 puesto sobre la base ----------------
Z_ARD, Z_HEADER, Z_BB = 3.6, 12.1, 8.5
COLOR_3D = {'#d62828': '#DC2626', '#2b2b2b': '#1F2937', '#7b2cbf': '#7C3AED', '#00a6a6': '#0D9488', '#c0392b': '#DC2626',
            '#f77f00': '#F97316', '#7a4a1e': '#78350F', '#f4c430': '#EAB308', '#1d4ed8': '#2563EB',
            '#e9c46a': '#EAB308', '#2b9348': '#16A34A', '#4cc9f0': '#38BDF8'}


class Nodo:
    """Un Arduino con su protoboard. girado=False: el dibujo se lee desde el lado −y (nodo banda); girado=True: desde
    el lado +y (nodo clasificador). En los dos, la parte de arriba del dibujo (las filas de la fuente) mira a la banda."""

    def __init__(self, carpeta, x0, y0, girado, prefijo):
        self.dir = carpeta
        self.c = json.load(open(os.path.join(carpeta, 'circuito.json')))
        self.x0, self.y0, self.girado, self.p = x0, y0, girado, prefijo

    def W(self, p, z=0.0):
        return Vector((self.x0 - p[0], self.y0 + p[1], z)) if self.girado else Vector((self.x0 + p[0], self.y0 - p[1], z))

    def caja_img(self, ix0, ix1, iy0, iy1, z0, z1):
        a, b = self.W((ix0, iy0)), self.W((ix1, iy1))
        return caja_de(min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), z0, z1)

    def tapa(self, x, y, w, h, z, ruta):
        bpy.ops.mesh.primitive_plane_add(size=1, location=self.W((x + w / 2, y + h / 2), z))
        t = bpy.context.object
        t.scale = (w, h, 1)
        bpy.ops.object.transform_apply(location=True, scale=True)
        if self.girado:
            for uv in t.data.uv_layers.active.data:
                uv.uv = (1 - uv.uv[0], 1 - uv.uv[1])
        return pintar(t, mat_imagen(ruta))

    def hoyo(self, nombre, z=Z_BB):
        return self.W(self.c['bb']['pines'][nombre + 'pin'], z)

    def pin(self, p, z=Z_HEADER):
        return self.W(p, z)

    def en_placa(self, p):
        """¿La punta (x, y) del diagrama cae en un agujero de la protoboard o en un pin del Arduino? Devuelve su z."""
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
        return juntar(partes, self.p + 'arduino')

    def protoboard(self):
        x, y, w, h = self.c['bb']['caja']
        cuerpo = pintar(self.caja_img(x, x + w, y, y + h, 0, Z_BB), '#E2E8F0')
        tapa = self.tapa(x, y, w, h, Z_BB + 0.02, os.path.join(self.dir, 'textura_protoboard.png'))
        return juntar([cuerpo, tapa], self.p + 'protoboard')

    def usb(self):
        """Cable USB enchufado (para la Guía 9): sale del conector hacia el borde de la base."""
        x, y, w, h = self.c['ard']['caja']
        boca = self.W((x - 1, y + 15.5), Z_ARD + 5.5)
        afuera = self.W((x - 22, y + 15.5), Z_ARD + 5.5)
        lado = 1 if self.girado else -1                    # el cable sale hacia el borde de la base más cercano
        sale = (afuera - boca).normalized()
        enchufe = pintar(barra(boca, afuera, 6.5, 4), '#374151')
        cable = curva(self.p + 'usb_cable', [afuera, afuera + sale * 4 + Vector((0, lado * 15, -1)),
                                             Vector((afuera.x + sale.x * 6, lado * 150, 3))], 2.2, '#374151')
        return enchufe, cable

    def cables(self, indices, alto_extra=0.0, limitar=(40, 117)):
        """Cables entre agujeros y pines por el camino del diagrama, un poco arriba de la placa."""
        objs = {}
        for k in indices:
            c = self.c['cables_mm'][k]
            pts = [(px, min(max(py, limitar[0]), limitar[1])) for px, py in c['puntos']]
            pts[0], pts[-1] = c['puntos'][0], c['puntos'][-1]
            za = self.en_placa(pts[0]) or 10.0
            zb = self.en_placa(pts[-1]) or 10.0
            a, b = self.W(pts[0], za), self.W(pts[-1], zb)
            alto = max(za, zb) + 14.5 + (k % 3) * 1.6 + alto_extra
            if len(pts) == 2:
                camino = [a + Vector((0, 0, 12)), a + Vector((0, 0, 18)), b + Vector((0, 0, 18)), b + Vector((0, 0, 12))]
            else:
                camino = [a + Vector((0, 0, 12)), a + Vector((0, 0, 16))] + [self.W(p, alto) for p in pts[1:-1]]
                camino += [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))]
            if self.en_placa(pts[0]) is None:                 # punta atornillada (jack): baja hasta el tornillo
                camino[0] = a + Vector((0, 0, 0.5))
            col = COLOR_3D.get(c['color'].lower(), c['color'])
            nombre = f'{self.p}cable_{k:02d}'
            objs[nombre] = curva(nombre, camino, 0.85, col)
            for j, (p, z) in enumerate(((a, za), (b, zb))):
                if self.en_placa(pts[j * (len(pts) - 1)]) is not None:
                    objs[f'{nombre}_p{j}'] = pintar(caja(2.5, 2.5, 12, p.x, p.y, p.z + 6), '#111827')
        return objs


def tendido(nombre, a, b, por, color, hembra_en_a=True, puntera_en_b=True, radio=0.85):
    """Cable suelto: sale de 'a' (el pin de un sensor, con su conector hembra), pasa por los puntos 'por' y entra
    parado en el agujero o pin 'b'."""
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
    partes = [pintar(barra(c - d * 3.2 + Vector((0, 0, z - c.z)), c + d * 3.2 + Vector((0, 0, z - c.z)), 1.25), '#E7CFA5')]
    for t, col in zip((-2.0, -1.0, 0.0, 2.0), bandas):
        p = c + d * t
        partes.append(pintar(barra(Vector((p.x, p.y, z)) - d * 0.3, Vector((p.x, p.y, z)) + d * 0.3, 1.33), col))
    for p, s in ((a, -1), (b, 1)):
        q = c + d * 3.2 * s
        partes.append(pintar(barra(Vector((q.x, q.y, z)), Vector((p.x, p.y, z)), 0.25), '#9CA3AF'))
        partes.append(pintar(barra(Vector((p.x, p.y, z)), Vector((p.x, p.y, Z_BB - 1)), 0.25), '#9CA3AF'))
    return juntar(partes, 'resistencia')


ROJO_ROJO_CAFE = ('#DC2626', '#DC2626', '#7C2D12', '#CA8A04')
CAFE_NEGRO_NARANJA = ('#7C2D12', '#111827', '#F97316', '#CA8A04')


# ---------------- armar todo ----------------
PUNTOS = {}


def preparar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = {}
    # Base de MDF o cartón grueso (60 × 22 cm), la línea central y las marcas
    obj['tabla'] = pintar(caja_de(0, 600, -110, 110, -5, 0), '#D6B88A')
    obj['linea'] = curva('linea', [(6, 0, 0.3), (594, 0, 0.3)], 0.45, '#334155')
    for n, x in (('marca_ini', XI), ('marca_fin', XF)):
        obj[n] = curva(n, [(x, -14, 0.3), (x, 14, 0.3)], 0.6, '#334155')
    obj['regla'] = pintar(caja_de(0, 300, -38, -12, 0, 1.6), '#FDE68A')
    obj['cota_7'] = cota('cota_7', (0, 22, 0.4), (XI, 22, 0.4))
    obj['cota_40'] = cota('cota_40', (XI, 22, 0.4), (XF, 22, 0.4))

    # Rodillo libre entre dos soportes (caras de adentro a 72 mm), con su palito y una gota en cada soporte
    obj['sop_ini_a'] = con_origen(pintar(impresa('soporte_rodillo', Matrix.Translation((XI, -38, 0))), '#FBBF24'), (XI, -38, 0))
    obj['sop_ini_b'] = con_origen(pintar(impresa('soporte_rodillo', Matrix.Translation((XI, 38, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')),
                                         '#FBBF24'), (XI, 38, 0))
    obj['rod_libre'] = con_origen(pintar(impresa('rodillo_libre', Matrix.Translation((XI, -35, ZE)) @ Matrix.Rotation(math.radians(-90), 4, 'X')),
                                         '#F97316'), (XI, 0, ZE))
    obj['palito_ini'] = pintar(barra((XI, -42, ZE), (XI, 42, ZE), 1.5, 12), '#E9D5B5')
    for k, y in enumerate((-40.8, 40.8)):
        obj[f'gota_ini_{k}'] = gota_silicona((XI, y, ZE), 3.2)
    obj['cota_72'] = cota('cota_72', (XI - 22, -36, ZE + 18), (XI - 22, 36, ZE + 18))

    # El final: motor con su soporte, rodillo del motor y tercer soporte (caras a 5,5 y 3,6 cm de la línea)
    xa = XF - 22.55
    obj['sop_motor'] = con_origen(pintar(impresa('soporte_motor', Matrix.Translation((xa, CARA_MOTOR - 1.5, 0))), '#FBBF24'), (xa, -56, 0))
    obj['motor'] = con_origen(motor_tt(), (XF, -45, ZE))
    for k, dz in enumerate((-8.8, 8.8)):
        obj[f'tornillo_{k}'] = juntar([pintar(cil(2.8, 0, 2, 0, 0, 24), '#94A3B8'), pintar(cil(1.5, -27, 0, 0, 0, 16), '#94A3B8')], f'tornillo_{k}')
        t = obj[f'tornillo_{k}']
        t.rotation_euler = (math.radians(90), 0, 0)
        t.location = (xa, -58.5, ZE + dz)
        bpy.ops.object.select_all(action='DESELECT')
        t.select_set(True)
        bpy.context.view_layer.objects.active = t
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        obj[f'tuerca_{k}'] = pintar(cil(3.2, -1.3, 1.3, 0, 0, 6), '#64748B')
        tu = obj[f'tuerca_{k}']
        tu.rotation_euler = (math.radians(90), 0, 0)
        bpy.ops.object.select_all(action='DESELECT')
        tu.select_set(True)
        bpy.context.view_layer.objects.active = tu
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
        tu.location = (xa, -34.2, ZE + dz)
    obj['rod_motor'] = con_origen(pintar(impresa('rodillo_motor', Matrix.Translation((XF, -35, ZE)) @ Matrix.Rotation(math.radians(-90), 4, 'X')),
                                         '#F97316'), (XF, 0, ZE))
    obj['palito_fin'] = pintar(barra((XF, 28, ZE), (XF, 42, ZE), 1.5, 12), '#E9D5B5')
    obj['sop_fin'] = con_origen(pintar(impresa('soporte_rodillo', Matrix.Translation((XF, 38, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')),
                                       '#FBBF24'), (XF, 38, 0))
    obj['cota_55'] = cota('cota_55', (XF + 25, 0, 2), (XF + 25, CARA_MOTOR, 2))
    obj['cota_36'] = cota('cota_36', (XF + 25, 0, 2), (XF + 25, 36, 2), '#0EA5E9')
    for k, (x, y) in enumerate(((xa - 9, -69), (xa + 9, -69), (XF - 9, 51), (XF + 9, 51))):
        obj[f'gota_fin_{k}'] = gota_silicona((x, y, 4), 3.6)

    # La banda y unas rayas de tiza para ver que avanza
    obj['banda'] = banda_cinta()
    for k in range(8):
        obj[f'raya_{k}'] = pintar(caja(3, 54, 0.4, XI + 25 + k * 50, 0, Z_BANDA + 0.2), '#F8FAFC')

    # Túnel, sensor IR (por fuera de la pared del lado del motor) y TCS34725 (en el techo)
    obj['tunel'] = con_origen(pintar(impresa('tunel', Matrix.Translation((XT, 0, 0))), '#22C55E'), (XT, 0, 0))
    obj['cota_31'] = cota('cota_31', (XI, -88, 0.4), (XT, -88, 0.4))
    xir = XT - 15
    ir = [pintar(caja(14, 1.6, 34, xir, -44.6, 69), '#1D4ED8'),
          pintar(cil(2.5, 0, 6, 0, 0, 20), '#F8FAFC'), pintar(cil(2.5, 0, 6, 0, 0, 20), '#111827'),
          pintar(caja(6, 4, 6, xir, -47.2, 64), '#2563EB')]
    for k, dx in enumerate((-3.5, 3.5)):
        led = ir[1 + k]
        led.rotation_euler = (math.radians(-90), 0, 0)
        led.location = (xir + dx, -43.8, 80)
        fijar(led)
    for k in range(3):                                    # los tres pines abajo: OUT, GND, VCC
        ir.append(pintar(caja(0.7, 0.7, 7, xir - 2.54 + k * 2.54, -44.6, 49), '#D1D5DB'))
    obj['ir'] = juntar(ir, 'ir')
    obj['ir_led'] = pintar(barra((xir + 4, -45.3, 60), (xir + 4, -46.6, 60), 1.1, 16), mat_propio('ir_led', '#14532D'))
    PUNTOS['ir'] = Vector((xir, -46, 72))
    PUNTOS['ir_pines'] = [Vector((xir - 2.54 + k * 2.54, -44.6, 45.6)) for k in range(3)]
    for k, dx in enumerate((-5.5, 5.5)):
        obj[f'gota_ir_{k}'] = gota_silicona((xir + dx, -44.8, 62), 2.4)
    tcs = [pintar(caja(20.4, 20.4, 1.6, XT, 0, 101.3), '#1E3A8A'), pintar(caja(4, 4, 1.2, XT, 0, 102.6), '#111827')]
    for k in range(7):                                    # LED, INT, SDA, SCL, 3V3, GND, VIN
        tcs.append(pintar(caja(0.7, 0.7, 6, XT - 7.62 + k * 2.54, 8.9, 105), '#D1D5DB'))
    obj['tcs'] = juntar(tcs, 'tcs')
    obj['tcs_led'] = pintar(cil(1.6, 98.3, 100.5, XT + 5, -5, 16), mat_propio('tcs_led', '#FEF3C7'))
    PUNTOS['tcs'] = Vector((XT, 0, 103))
    PUNTOS['tcs_pines'] = {n: Vector((XT - 7.62 + k * 2.54, 8.9, 108)) for k, n in
                           enumerate(('LED', 'INT', 'SDA', 'SCL', '3V3', 'GND', 'VIN'))}
    for k, (dx, dy) in enumerate(((-9, -9), (9, -9), (9, 7), (-9, 7))):
        obj[f'gota_tcs_{k}'] = gota_silicona((XT + dx, dy, 100.4), 2.0)

    # Puente de salida, soporte del servo con el servo, brazo y canaleta
    obj['puente'] = con_origen(pintar(impresa('puente_salida', Matrix.Translation((XF + 36, 0, 0))), '#A78BFA'), (XF + 36, 0, 0))
    obj['sop_servo'] = con_origen(pintar(impresa('soporte_servo', Matrix.Translation((X_EJE + 5.35, 0, 0))), '#FBBF24'), (X_EJE, 0, 0))
    cuerpo, eje = servo_sg90()
    obj['servo'] = con_origen(cuerpo, (X_EJE, 0, 0))
    obj['servo_eje'] = con_origen(eje, (X_EJE, 0, 0))
    obj['brazo'] = con_origen(brazo_servo(), (X_EJE, 0, Z_CANALETA))
    can = impresa('canaleta', Matrix.Translation((X_EJE, 0, Z_CANALETA)))
    obj['canaleta'] = con_origen(pintar(can, '#38BDF8'), (X_EJE, 0, Z_CANALETA))
    obj['canaleta'].rotation_euler = (0, 0, math.radians(90 - 180))
    for k, (dx, dy) in enumerate(((-5, 12), (5, 12), (0, -12))):
        obj[f'gota_sop_servo_{k}'] = gota_silicona((X_EJE + 5.35 + dx * 2.5, dy * 1.05, 0), 3.0)
    for k, dy in enumerate((-9, 9)):
        obj[f'gota_brazo_{k}'] = gota_silicona((X_EJE, dy, Z_CANALETA + 0.2), 2.2)
    obj['eje_guia'] = curva('eje_guia', [(X_EJE, 0, 30), (X_EJE, 0, 100)], 0.5, '#7C3AED')
    PUNTOS['agujero'] = Vector((X_EJE, 0, 69))

    # Cable del servo: sale por abajo del soporte, pasa por debajo de la banda y llega a su conector, al lado del nodo C
    xs = X_EJE + 5.35 + 14
    camino = [(xs, 0, 3), (xs + 4, -6, 1.4), (xs - 4, -14, 1.4), (XF - 20, -14, 1.4), (XT + 40, 14, 1.4), (XT - 40, 18, 1.4),
              (346, 34, 1.4), (338, 36.5, 1.4)]
    for k, h in enumerate(cable_triple_b('servo_cable', camino)):
        obj[f'servo_cable_{k}'] = h
    obj['servo_con'] = pintar(caja(8, 7.8, 2.6, 330, 36.5, 1.4), '#111827')

    # Contenedores y piezas de color
    for k, col in (('r', '#FCA5A5'), ('v', '#86EFAC'), ('a', '#93C5FD')):
        obj[f'cont_{k}'] = contenedor(CONT[k], col)
    for k in 'rva':
        obj[f'pz_{k}'] = con_origen(pieza_color(k, (0, 0, 0)), (0, 0, 0))
        for j in range(3):                                # las que ya cayeron (para la toma final)
            c = CONT[k] + Vector(((-6, -4, 1.5), (6, 4, 1.5), (0, 0, 17.6))[j])
            p = pieza_color(k, (c.x, c.y, c.z))
            mover(p, Matrix.Translation(c) @ Matrix.Rotation(math.radians(25 * j), 4, 'Z') @ Matrix.Translation(-c))
            obj[f'caidas_{k}_{j}'] = p

    # ---- Nodo banda (B): lado del motor ----
    B = Nodo(os.path.join(DATOS, 'banda'), 75.0, 9.0, False, 'b_')
    Cn = Nodo(os.path.join(DATOS, 'clasificador'), 345.0, -9.0, True, 'c_')
    NODOS['B'], NODOS['C'] = B, Cn
    obj['b_arduino'] = B.arduino()
    obj['b_protoboard'] = B.protoboard()
    # Jack hembra con bornera (tornillos − y + en (253, 53) y (259, 53) del dibujo); la fuente entra por el lado de afuera
    j = [pintar(B.caja_img(246, 266, 47.5, 60, 0, 9), '#2B2B2B')]
    for px in (253, 259):
        c = B.W((px, 53), 9.0)
        j.append(pintar(cil(1.9, 9, 9.7, c.x, c.y, 20), '#CBD5E1'))
    obj['jack'] = juntar(j, 'jack')
    PUNTOS['jack'] = B.W((256, 53), 10)
    PUNTOS['jack_tornillos'] = [B.W((253, 53), 9.8), B.W((259, 53), 9.8)]
    boca = B.W((256, 60), 4.5)
    obj['fuente'] = juntar([pintar(barra(boca, boca + Vector((0, -14, 0)), 3.2, 20), '#111827'),
                            pintar(barra(boca + Vector((0, -14, 0)), boca + Vector((0, -20, 0)), 2.0, 12), '#111827')], 'fuente')
    fin = boca + Vector((0, -20, 0))
    obj['fuente_cable'] = curva('fuente_cable', [fin, fin + Vector((2, -8, -1)), Vector((fin.x + 6, -100, 1.5)), Vector((fin.x + 10, -112, -2)),
                                                 Vector((fin.x + 14, -200, -4))], 1.6, '#111827')
    PUNTOS['fuente'] = boca + Vector((0, -10, 6))
    for k, v in B.cables(range(13)).items():              # pasos 1 a 8 del nodo banda
        obj[k] = v
    # Paso 9: el sensor IR (OUT → D2, GND → fila − de arriba, VCC → fila + de arriba), por el costado del túnel
    cs = B.c['cables_mm']
    for k, (idx, col) in enumerate(((13, '#38BDF8'), (14, '#1F2937'), (15, '#DC2626'))):
        a = PUNTOS['ir_pines'][k]
        destino = cs[idx]['puntos'][-1]
        zb = B.en_placa(destino)
        b = B.W(destino, zb)
        d = k * 1.6                                       # por fuera de la pared del túnel y por delante del jack
        por = [a + Vector((0, 0, -5)), Vector((a.x, -48 - d, 6)), Vector((352 - d, -48 - d, 2.5)), Vector((350 - d, -35 + d, 2.5)),
               Vector((b.x + 6, -35 + d, 2.5)), Vector((b.x + 1, b.y + 6, 16))]
        for n, o in tendido(f'b_cable_{idx:02d}', a, b, por, col).items():
            obj[n] = o
    PUNTOS['b_d2'] = B.W(cs[13]['puntos'][-1], Z_HEADER)

    # Piezas del nodo banda: TIP41C (A7, A8, A9), 220 Ω (C3–C7), 10 kΩ (D7–D11), LED (A15 corta, A16 larga),
    # 220 Ω (D16–D20) y la perilla (F22, F24, F26)
    a7, a8, a9 = B.hoyo('A7'), B.hoyo('A8'), B.hoyo('A9')
    c = a8 + Vector((0, 2.5, 0))
    tip = [pintar(caja(10, 4.5, 9, c.x, c.y, Z_BB + 7.5), '#111827'), pintar(caja(10, 1.3, 7, c.x, c.y + 2.6, Z_BB + 14), '#CBD5E1')]
    for p in (a7, a8, a9):
        tip.append(pintar(barra((p.x, p.y, Z_BB - 1), (p.x, c.y, Z_BB + 3.2), 0.4, 6), '#D1D5DB'))
    obj['tip'] = juntar(tip, 'tip')
    PUNTOS['tip'] = c + Vector((0, 0, 14))
    obj['r220_base'] = resistencia(B.hoyo('C3'), B.hoyo('C7'), ROJO_ROJO_CAFE)
    obj['r10k'] = resistencia(B.hoyo('D7'), B.hoyo('D11'), CAFE_NEGRO_NARANJA, z=Z_BB + 2.6)
    a15, a16 = B.hoyo('A15'), B.hoyo('A16')
    c = (a15 + a16) / 2 + Vector((0, 3, 0))
    base = Z_BB + 8
    led_mat = mat_propio('led', '#7F1D1D')
    obj['led'] = juntar([pintar(cil(2.5, base, base + 5.2, c.x, c.y, 32), led_mat), pintar(cil(2.9, base, base + 1, c.x, c.y, 32), led_mat),
                         pintar(bola(2.5, (c.x, c.y, base + 5.2)), led_mat)], 'led')
    obj['led_patas'] = juntar([pintar(barra(a15 + Vector((0, 0, -1)), Vector((c.x - 0.9, c.y, base)), 0.25), '#9CA3AF'),
                               pintar(barra(a16 + Vector((0, 0, -1)), Vector((c.x + 0.9, c.y, base)), 0.25), '#9CA3AF')], 'led_patas')
    PUNTOS['led'] = Vector((c.x, c.y, base + 5))
    obj['r220_led'] = resistencia(B.hoyo('D16'), B.hoyo('D20'), ROJO_ROJO_CAFE)
    f22, f24, f26 = B.hoyo('F22'), B.hoyo('F24'), B.hoyo('F26')
    c = f24 + Vector((0, 4, 0))
    obj['pot'] = juntar([pintar(caja(11, 10, 6, c.x, c.y, Z_BB + 3), '#1D4ED8')] +
                        [pintar(barra((p.x, p.y, Z_BB - 1), (p.x, p.y, Z_BB + 1), 0.4, 6), '#D1D5DB') for p in (f22, f24, f26)], 'pot')
    obj['pot_perilla'] = con_origen(juntar([pintar(cil(3.2, Z_BB + 6, Z_BB + 13, c.x, c.y, 32), '#F8FAFC'),
                                            pintar(caja(1, 5.5, 0.6, c.x, c.y + 0.5, Z_BB + 13.2), '#111827')], 'perilla'), (c.x, c.y, 0))
    PUNTOS['perilla'] = Vector((c.x, c.y, Z_BB + 13))
    # Guía 9: el motor en lugar del LED (cables a W16 y D15), el diodo (W15 franja, A15) y el capacitor (X25 −, W26 +)
    w15, d15, w16 = B.hoyo('W15'), B.hoyo('D15'), B.hoyo('W16')
    mot = Vector((XF - 57, -45, ZE))
    for k, (b, col, dz) in enumerate(((w16, '#DC2626', 4), (d15, '#1F2937', -4))):
        a = mot + Vector((0, 0, dz))
        por = [a + Vector((-5, 0, 0)), Vector((a.x - 8, -50 - k * 2, 30)), Vector((a.x - 14, -53 - k * 2, 3)),
               Vector((b.x + 20, -53 - k * 2, 3)), Vector((b.x + 4, b.y + 1, 18))]
        for n, o in tendido(f'm_cable_{k}', a, b, por, col, hembra_en_a=False).items():
            obj[n] = o
    a = B.hoyo('A15')
    c = (w15 + a) / 2
    obj['diodo'] = juntar([pintar(barra((w15.x, w15.y, Z_BB + 4), (a.x, a.y, Z_BB + 4), 0.35, 6), '#9CA3AF'),
                           pintar(barra(c + Vector((0, 2.6, 4 - c.z + Z_BB)), c + Vector((0, -2.6, 4 - c.z + Z_BB)), 1.4, 16), '#111827'),
                           pintar(barra(c + Vector((0, 2.6, 4 - c.z + Z_BB)), c + Vector((0, 1.7, 4 - c.z + Z_BB)), 1.45, 16), '#E5E7EB'),
                           pintar(barra((w15.x, w15.y, Z_BB + 4), (w15.x, w15.y, Z_BB - 1), 0.35, 6), '#9CA3AF'),
                           pintar(barra((a.x, a.y, Z_BB + 4), (a.x, a.y, Z_BB - 1), 0.35, 6), '#9CA3AF')], 'diodo')
    x25, w26 = B.hoyo('X25'), B.hoyo('W26')
    c = (x25 + w26) / 2 + Vector((0, 6, 0))
    obj['capacitor'] = juntar([pintar(cil(4, Z_BB + 5, Z_BB + 17, c.x, c.y, 32), '#1E3A8A'),
                               pintar(caja(1.6, 2, 11.6, c.x - 3.2, c.y, Z_BB + 11), '#CBD5E1'),
                               pintar(barra((x25.x, x25.y, Z_BB - 1), (c.x - 1.3, c.y, Z_BB + 5), 0.3, 6), '#9CA3AF'),
                               pintar(barra((w26.x, w26.y, Z_BB - 1), (c.x + 1.3, c.y, Z_BB + 5), 0.3, 6), '#9CA3AF')], 'capacitor')

    # ---- Nodo clasificador (C): del otro lado ----
    obj['c_arduino'] = Cn.arduino()
    obj['c_protoboard'] = Cn.protoboard()
    cc = Cn.c['cables_mm']
    for k, v in Cn.cables([0, 1, 2, 3, 4, 5, 15]).items():   # paso 1, paso 2 y el cable de J26 del botón
        obj[k] = v
    # D7 → A24 (en el dibujo pasa por arriba de todo; aquí, un arco por encima de la protoboard)
    a, b = Cn.W(cc[14]['puntos'][0], Z_HEADER), Cn.W(cc[14]['puntos'][-1], Z_BB)
    camino = [a + Vector((0, 0, 12)), a + Vector((0, 0, 24)), Vector(((a.x + b.x) / 2, (a.y + b.y) / 2 - 8, 30)), b + Vector((0, 0, 22)), b + Vector((0, 0, 12))]
    obj['c_cable_14'] = curva('c_cable_14', camino, 0.85, '#0D9488')
    obj['c_cable_14_p0'] = pintar(caja(2.5, 2.5, 12, a.x, a.y, a.z + 6), '#111827')
    obj['c_cable_14_p1'] = pintar(caja(2.5, 2.5, 12, b.x, b.y, b.z + 6), '#111827')
    # Botón de paro (E24, F24, E26, F26)
    ps = [Cn.hoyo(n) for n in ('E24', 'F24', 'E26', 'F26')]
    c = sum(ps, Vector()) / 4
    obj['boton'] = pintar(caja(6, 6, 3.5, c.x, c.y, Z_BB + 1.75), '#1F2937')
    obj['boton_tapa'] = pintar(cil(1.8, Z_BB + 3.5, Z_BB + 5.2, c.x, c.y, 24), '#DC2626')
    PUNTOS['boton'] = Vector((c.x, c.y, Z_BB + 5.2))
    # Paso 3: el TCS34725 (VIN → fila +, GND → fila −, SCL → F17, SDA → F18): suben por el techo y bajan por la pared
    for k, (idx, n, col) in enumerate(((6, 'VIN', '#DC2626'), (7, 'GND', '#1F2937'), (8, 'SCL', '#EAB308'), (9, 'SDA', '#16A34A'))):
        a = PUNTOS['tcs_pines'][n]
        b = Cn.W(cc[idx]['puntos'][-1], Z_BB)
        dx = (k - 1.5) * 1.8
        por = [a + Vector((0, 0, 4)), Vector((a.x, 30, 112)), Vector((XT - 20 + dx * 3, 46, 96)), Vector((XT - 24 + dx * 3, 46.5, 3)),
               Vector((b.x + 8, 46.5 + k * 1.2, 3)), Vector((b.x, b.y - 4, 18 + k))]
        for nm, o in tendido(f'c_cable_{idx:02d}', a, b, por, col).items():
            obj[nm] = o
    # La pantalla LCD (plana, entre el Arduino C y el túnel), con sus pantallas: apagada, R:0…, R:1… y R:3 V:3 A:3
    xl, yl = 362.0, 80.0
    lcd = [pintar(caja(80, 36, 1.6, xl, yl, 10.8), '#15803D'), pintar(caja(71, 24, 6, xl, yl, 14.6), '#111827'),
           pintar(caja(42, 19, 9, xl + 5, yl, 5), '#1E3A8A')]
    for k in range(4):                                     # GND, VCC, SDA, SCL hacia el Arduino (lado −x)
        lcd.append(pintar(caja(7, 0.7, 0.7, xl - 43.5, yl - 3.81 + k * 2.54, 7), '#D1D5DB'))
    obj['lcd'] = juntar(lcd, 'lcd')
    PUNTOS['lcd'] = Vector((xl, yl, 18))
    for k, nombre in enumerate(('apagada', '0_0_0', '1_0_0', '1_1_0', '1_1_1', '3_3_3')):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(xl, yl, 17.65))
        t = bpy.context.object
        t.scale = (64, 15, 1)
        t.rotation_euler.z = math.pi                       # se lee desde el lado del nodo C (y > 0)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        obj[f'pantalla_{k}'] = pintar(t, mat_imagen(os.path.join(DATOS, f'lcd_{nombre}.png')))
    PANTALLAS.extend(['apagada', '0_0_0', '1_0_0', '1_1_0', '1_1_1', '3_3_3'])
    # Paso 4: pantalla → SDA y SCL de arriba del Arduino C; VCC → fila + de abajo, GND → fila − de abajo
    for k, (idx, col) in enumerate(((10, '#1F2937'), (11, '#DC2626'), (12, '#16A34A'), (13, '#EAB308'))):
        a = Vector((xl - 47, yl - 3.81 + k * 2.54, 7))
        destino = cc[idx]['puntos'][-1]
        zb = Cn.en_placa(destino)
        b = Cn.W(destino, zb)
        por = [a + Vector((-6, 0, 1)), Vector((a.x - 12, a.y + 4 + k * 1.5, 22)), Vector((b.x - 2, min(b.y + 16, 108), 24 + k * 1.5)),
               Vector((b.x, b.y + 3, 20))]
        for nm, o in tendido(f'c_cable_{idx:02d}', a, b, por, col).items():
            obj[nm] = o
    # Paso 6: el servo (rojo → fila + de la fuente y café → fila − de la fuente en la protoboard B; naranja → D6 de C)
    con = Vector((325.5, 36.5, 2.7))                       # punta del conector del servo (lado −x)
    w28, x28 = B.hoyo('W28'), B.hoyo('X28')
    d6 = Cn.W(cc[18]['puntos'][-1], Z_HEADER)
    PUNTOS['servo_con'] = con
    for idx, b, col, dx, por in (
            (16, w28, '#DC2626', 0.0, [Vector((318, 20, 2)), Vector((310, 0, 2)), Vector((w28.x + 6, -34, 2)), Vector((w28.x + 1, w28.y + 3, 18))]),
            (17, x28, '#78350F', -2.54, [Vector((317, 18, 2.5)), Vector((308, 0, 2.5)), Vector((x28.x + 8, -36, 2.5)), Vector((x28.x + 1, x28.y + 3, 20))]),
            (18, d6, '#F97316', 2.54, [Vector((318, 45, 8)), Vector((d6.x + 30, 50, 8)), Vector((d6.x + 4, d6.y - 4, 22))])):
        a = con + Vector((0, dx, 0))
        for nm, o in tendido(f'c_cable_{idx:02d}', a, b, por, col, hembra_en_a=False).items():
            obj[nm] = o
    # Paso 7: unir los nodos (G17 → A5 de B, H18 → A4 de B, fila − de arriba de C → fila − de la fuente de B),
    # por delante del rodillo libre
    a5, a4 = B.W(cc[4]['puntos'][0], Z_HEADER), B.W(cc[5]['puntos'][0], Z_HEADER)
    x3 = B.hoyo('X3')
    for k, (idx, b, col) in enumerate(((19, a5, '#EAB308'), (20, a4, '#16A34A'), (21, x3, '#1F2937'))):
        a = Cn.W(cc[idx]['puntos'][0], Z_BB)
        dx = k * 3.0
        if idx == 21:                                     # GND: por delante de la protoboard C, hasta la fila − de la fuente
            por = [a + Vector((0, 0, 24)), Vector((a.x - 8, 44, 6)), Vector((30 - dx, 44, 3)), Vector((30 - dx, -108 + dx, 3)),
                   Vector((221, -108 + dx, 3)), Vector((221, -60, 8)), Vector((b.x - 3, b.y - 6, 18))]
        else:                                             # SCL y SDA: por detrás de la protoboard C, hasta A5 y A4 de B
            por = [a + Vector((0, 0, 20)), Vector((a.x, 104 + k * 1.5, 14)), Vector((95, 106 + k * 1.5, 3)), Vector((30 - dx, 106 + k * 1.5, 3)),
                   Vector((30 - dx, -108 + dx, 3)), Vector((b.x - 6, -108 + dx, 3)), Vector((b.x, b.y - 4, 18))]
        nm = f'c_cable_{idx:02d}'
        obj[nm] = curva(nm, [a + Vector((0, 0, 12))] + por + [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))], 0.85, col)
        obj[nm + '_p0'] = pintar(caja(2.5, 2.5, 12, a.x, a.y, a.z + 6), '#111827')
        obj[nm + '_p1'] = pintar(caja(2.5, 2.5, 12, b.x, b.y, b.z + 6), '#111827')
    # Guía 7: los tres cables macho–macho del servo directo al Arduino C (café → GND, rojo → 5V, naranja → 6)
    gnd_c, v5_c = Cn.W((113.0, 112.8), Z_HEADER), Cn.W((110.4, 112.8), Z_HEADER)
    for k, (b, col, dx) in enumerate(((gnd_c, '#78350F', -2.54), (v5_c, '#DC2626', 0.0), (d6, '#F97316', 2.54))):
        a = con + Vector((0, dx, 0))
        if k < 2:                                          # por el lado del USB, por arriba, hasta los pines de abajo
            por = [Vector((318, 45 + k * 2, 8)), Vector((292 + k * 2, 60, 22)), Vector((292 + k * 2, 112, 16)), Vector((b.x + 3, 112, 12)),
                   Vector((b.x + 1, b.y + 5, 20))]
        else:
            por = [Vector((318, 45, 8)), Vector((d6.x + 30, 50, 8)), Vector((d6.x + 4, d6.y - 4, 22))]
        for nm, o in tendido(f'sj_{k}', a, b, por, col, hembra_en_a=False).items():
            obj[nm] = o
    # USB de los dos Arduino
    for n, nodo in (('b', B), ('c', Cn)):
        e, cab = nodo.usb()
        obj[f'usb_{n}'] = e
        obj[f'usb_{n}_cable'] = cab

    pistola = pistola_silicona()
    obj['pistola'] = pistola
    obj['destornillador'] = destornillador()
    guardar_casa(obj)
    return obj


NODOS = {}
PANTALLAS = []


def cable_triple_b(nombre, puntos, colores=('#78350F', '#DC2626', '#F97316'), sep=1.25, radio=0.62):
    """El cable plano del servo: tres hilos (café, rojo, naranja) por el mismo camino."""
    salida, previa = [], Vector((0, 1, 0))
    for i in range(len(puntos)):
        a = Vector(puntos[max(0, i - 1)])
        b = Vector(puntos[min(len(puntos) - 1, i + 1)])
        t = Vector((b.x - a.x, b.y - a.y, 0))
        if t.length > 1e-3:
            previa = Vector((-t.y, t.x, 0)).normalized()
        salida.append(previa)
    return [curva(f'{nombre}_{k}', [Vector(p) + n * (k - 1) * sep for p, n in zip(puntos, salida)], radio, col)
            for k, col in enumerate(colores)]


# ---------------- grupos de objetos ----------------
def grupos(obj):
    g = {}
    pref = lambda *ps: [k for k in obj if k.startswith(ps)]
    g['inicio'] = ['sop_ini_a', 'sop_ini_b', 'rod_libre', 'palito_ini', *pref('gota_ini_')]
    g['final'] = ['sop_motor', 'motor', 'tornillo_0', 'tornillo_1', 'tuerca_0', 'tuerca_1', 'rod_motor', 'palito_fin', 'sop_fin',
                  *pref('gota_fin_')]
    g['cinta'] = ['banda']
    g['tunel'] = ['tunel', 'ir', 'ir_led', 'tcs', 'tcs_led', *pref('gota_ir_', 'gota_tcs_')]
    g['salida'] = ['puente', 'sop_servo', 'servo', 'servo_eje', *pref('gota_sop_servo_'), *pref('servo_cable_'), 'servo_con']
    g['canaleta'] = ['brazo', 'canaleta', *pref('gota_brazo_')]
    g['mecanica'] = ['tabla', 'linea', 'marca_ini', 'marca_fin'] + g['inicio'] + g['final'] + g['cinta'] + g['tunel'] + g['salida'] + g['canaleta']
    g['contenedores'] = ['cont_r', 'cont_v', 'cont_a']
    g['placas'] = ['b_arduino', 'b_protoboard', 'jack', 'c_arduino', 'c_protoboard', 'lcd']
    g['b_led'] = ['led', 'led_patas', 'r220_led', *pref('b_cable_09')]
    g['b_piezas'] = ['tip', 'r220_base', 'r10k', 'pot', 'pot_perilla', 'led', 'led_patas', 'r220_led']
    g['b_cables'] = pref('b_cable_')
    g['nodo_b'] = ['b_arduino', 'b_protoboard', 'jack', 'fuente', 'fuente_cable'] + g['b_piezas'] + g['b_cables']
    g['motor_circ'] = pref('m_cable_') + ['diodo', 'capacitor']
    g['c_cables'] = pref('c_cable_')
    g['nodo_c'] = ['c_arduino', 'c_protoboard', 'boton', 'boton_tapa', 'lcd', 'pantalla_0'] + g['c_cables']
    return g


# ---------------- la banda en marcha ----------------
def mover_banda(obj, f0, f1, vel, rayas=True):
    """Avanza la banda de f0 a f1; vel(f) = mm por cuadro. Mueve las rayas de tiza y devuelve la posición (mm
    recorridos) en cada cuadro, para mover las piezas encima."""
    recorrido, s = {}, 0.0
    for f in range(f0, f1 + 1):
        recorrido[f] = s
        s += vel(f)
    if rayas:
        largo = XF - XI - 6
        for k in range(8):
            r = obj[f'raya_{k}']
            x0 = r['casa'][0] - XI - 3
            for f in range(f0, f1 + 1):
                x = (x0 + recorrido[f]) % (largo + 50)
                visible = x <= largo
                r.location = Vector(r['casa']) + Vector((x - x0, 0, 0 if visible else -40))
                r.keyframe_insert('location', frame=f)
    return recorrido


def color_led(nombre, valores):
    m = bpy.data.materials[nombre]
    nodo = m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for f, h in valores:
        c = (*srgb(h), 1)
        m.diffuse_color = c
        m.keyframe_insert('diffuse_color', frame=f)
        nodo.default_value = c
        nodo.keyframe_insert('default_value', frame=f)


def pantalla_en(obj, cambios, cuadros):
    """cambios: [(cuadro, nombre de la pantalla)] → cada pantalla visible en su tramo."""
    cambios = sorted(cambios)
    for k, nombre in enumerate(PANTALLAS):
        o = obj[f'pantalla_{k}']
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=1)
    for i, (f, nombre) in enumerate(cambios):
        f1 = cambios[i + 1][0] if i + 1 < len(cambios) else cuadros + 5
        o = obj[f'pantalla_{PANTALLAS.index(nombre)}']
        o.hide_render = False
        o.keyframe_insert('hide_render', frame=max(1, f))
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=f1)


def girar_canaleta(obj, valores):
    """valores: [(cuadro, grados del servo)]; el brazo y la canaleta giran juntos."""
    for f, g in valores:
        for n in ('canaleta', 'brazo'):
            obj[n].rotation_euler = (0, 0, math.radians(g - 180))
            obj[n].keyframe_insert('rotation_euler', frame=f)


def viaje_pieza(obj, clave, f_puesta, recorrido, x_puesta=110.0, y_puesta=0.0, destino_extra=Vector()):
    """La pieza va sobre la banda hasta el final, pasa al puente, cae por el agujero a la canaleta y resbala hasta su
    contenedor. Devuelve los cuadros en que pasa por el sensor de color y en que cae al contenedor."""
    p = obj[f'pz_{clave}']
    aparece(p, max(2, f_puesta - 10))
    claves, f_sensor, f_fin_banda = [], None, None
    s0 = recorrido[f_puesta]
    p.location = (x_puesta, y_puesta, Z_BANDA + 40)
    p.keyframe_insert('location', frame=max(1, f_puesta - 10))
    for f in sorted(recorrido):
        if f < f_puesta:
            continue
        x = x_puesta + recorrido[f] - s0
        if f_sensor is None and x >= XT:
            f_sensor = f
        if x >= XF + 12:
            f_fin_banda = f
            break
        claves.append((f, Vector((x, y_puesta, Z_BANDA))))
    if f_fin_banda is None:
        raise SystemExit('la pieza no llega al final')
    for f, v in claves[::2]:
        p.location = v
        p.keyframe_insert('location', frame=f)
    g = ANG[clave]
    d = direccion(g)
    pasos = [(f_fin_banda, Vector((XF + 12, y_puesta, Z_BANDA - 0.8))), (f_fin_banda + 7, Vector((X_EJE, 0, 69.2))),
             (f_fin_banda + 13, Vector((X_EJE, 0, Z_CANALETA + 25.5))), (f_fin_banda + 23, Vector((X_EJE, 0, Z_CANALETA + 3)) + d * 44),
             (f_fin_banda + 31, CONT[clave] + Vector((0, 0, 1.6)) + destino_extra)]
    for f, v in pasos:
        p.location = v
        p.keyframe_insert('location', frame=f)
    return f_sensor, f_fin_banda + 31, f_fin_banda


# ---------------- las tomas ----------------
VISTA = ((330, -620, 420), (300, 0, 40))


def toma(nombre, obj, cam):
    reiniciar(obj, cam)
    color_led('led', [(1, '#7F1D1D')])
    color_led('ir_led', [(1, '#14532D')])
    color_led('tcs_led', [(1, '#FEF3C7')])
    G = grupos(obj)

    def ver(*nombres):
        for n in nombres:
            for k in (G[n] if n in G else [n]):
                obj[k].hide_render = False

    etiquetas, efectos, pl = {}, {}, []
    E = lambda texto, punto, f0=1, f1=99999: etiquetas.__setitem__(texto, (tuple(punto), f0, f1))
    lejos = Vector((620, -420, 380))
    seg = 8

    if nombre == 'piezas':
        seg = 9
        ver('tabla')
        lugar = {'rod_libre': (120, -55, 15), 'rod_motor': (120, 25, 15), 'sop_ini_a': (215, -75, 0), 'sop_ini_b': (215, -5, 0),
                 'sop_fin': (215, 65, 0), 'sop_motor': (295, -70, 0), 'sop_servo': (300, 20, 0), 'tunel': (390, -20, 0),
                 'puente': (480, -55, 0), 'canaleta': (500, 50, 0)}
        for n, p in lugar.items():
            o = obj[n]
            o.hide_render = False
            o.location = Vector(p)
            if n.startswith('rod'):
                o.location = Vector(p) + Vector((0, 0, 0))
                o.rotation_euler = (0, 0, math.radians(90))
            if n == 'sop_ini_b' or n == 'sop_fin':
                o.rotation_euler = (0, 0, 0)
            if n == 'canaleta':
                o.location = Vector(p)
                o.rotation_euler = (0, 0, math.radians(-150))
        pl = [(1, 140, (300, -520, 380), (300, 0, 0), (330, -500, 360), (300, 0, 0), 32),
              (141, 270, (150, -260, 170), (170, -10, 15), (175, -250, 165), (180, -10, 15), 38)]
        E('Rodillos', (120, -15, 32), 1, 140); E('Soportes del rodillo', (215, -5, 66), 1, 140)
        E('Soporte del motor', (295, -70, 70), 1, 140); E('Soporte del servo', (300, 20, 17))
        E('Túnel', (390, -20, 100), 1, 140); E('Puente de salida', (480, -55, 70), 1, 140); E('Canaleta', (500, 50, 30), 1, 140)
        E('Rodillo', (120, 25, 32), 141); E('El palito entra apretado', (215, -5, 55), 141)
    elif nombre == 'linea':
        seg = 10
        ver('tabla', 'regla', 'linea', 'marca_ini', 'marca_fin', 'cota_7', 'cota_40')
        tramo(obj['regla'], [(-60, -40, 30), (0, 0, 0), (0, 0, 0), (300, 0, 0), (300, 0, 0)], 1, 180)
        crecer(obj['linea'], 30, 150)
        aparece(obj['marca_ini'], 170); crecer(obj['cota_7'], 170, 195)
        aparece(obj['marca_fin'], 215); crecer(obj['cota_40'], 215, 255)
        pl = [(1, 160, (300, -560, 420), (300, 0, 0), (300, -540, 400), (300, 0, 0), 30),
              (161, 300, (150, -330, 280), (220, 10, 0), (260, -330, 280), (300, 10, 0), 30)]
        E('Línea central', (420, 0, 0), 120, 160); E('Inicio: a 7 cm del borde', (XI, 0, 0), 175)
        E('Final: 40 cm después del inicio', (XF, 0, 0), 225)
    elif nombre == 'rodillo_libre':
        seg = 11
        ver('tabla', 'linea', 'marca_ini', 'marca_fin', 'sop_ini_a', 'sop_ini_b', 'rod_libre', 'palito_ini', 'cota_72')
        tramo(obj['sop_ini_a'], [(0, -40, 90), (0, -40, 0), (0, 0, 0)], 10, 55)
        tramo(obj['sop_ini_b'], [(0, 40, 90), (0, 40, 0), (0, 0, 0)], 25, 70)
        tramo(obj['rod_libre'], [(0, 0, 110), (0, 0, 110), (0, 0, 0)], 1, 115)
        tramo(obj['palito_ini'], [(0, -160, 0), (0, -160, 0), (0, 0, 0)], 1, 175)
        crecer(obj['cota_72'], 185, 215)
        gotas = [obj['gota_ini_0'], obj['gota_ini_1']]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        ver('pistola')
        poner_gotas(obj['pistola'], gotas, 240, 34, Vector((XI - 140, -260, 230)))
        pl = [(1, 120, (XI + 190, -250, 190), (XI, 0, 45), (XI + 170, -240, 175), (XI, 0, 45), 34),
              (121, 230, (XI - 160, -110, 140), (XI, 0, 55), (XI - 165, -95, 135), (XI, 0, 55), 40),
              (231, 330, (XI + 120, -170, 150), (XI, -10, 50), (XI + 110, -165, 145), (XI, -10, 50), 40)]
        E('Soporte', (XI, -38, 65), 30, 230); E('Rodillo libre', (XI, 0, 70), 90, 230); E('Palito de pincho', (XI, -40, ZE), 150, 230)
        E('72 mm entre las caras de adentro', (XI - 22, 0, ZE + 18), 195, 230); E('Silicona', (XI, -41, ZE), 260)
    elif nombre == 'motor':
        seg = 13
        ver('tabla', 'linea', 'marca_ini', 'marca_fin', *G['inicio'], 'sop_motor', 'motor', 'tornillo_0', 'tornillo_1',
            'tuerca_0', 'tuerca_1', 'rod_motor', 'palito_fin', 'sop_fin', 'cota_55', 'cota_36')
        arriba = Vector((0, -60, 70))
        for n in ('sop_motor',):
            tramo(obj[n], [arriba, arriba], 1, 10)
        tramo(obj['motor'], [arriba + Vector((0, 50, 0)), arriba + Vector((0, 50, 0)), arriba], 1, 50)
        for k in range(2):
            tramo(obj[f'tornillo_{k}'], [arriba + Vector((0, -30, 0)), arriba + Vector((0, -30, 0)), arriba], 1, 90 + k * 15)
            tramo(obj[f'tuerca_{k}'], [arriba + Vector((0, 25, 0)), arriba + Vector((0, 25, 0)), arriba], 1, 120 + k * 15)
        for n in ('sop_motor', 'motor', 'tornillo_0', 'tornillo_1', 'tuerca_0', 'tuerca_1'):
            tramo(obj[n], [arriba, arriba, Vector()], 150, 205)
        tramo(obj['rod_motor'], [(0, 120, 0), (0, 120, 0), (0, 0, 0)], 1, 245)
        tramo(obj['palito_fin'], [(0, 140, 0), (0, 140, 0), (0, 0, 0)], 1, 270)
        tramo(obj['sop_fin'], [(0, 60, 80), (0, 60, 80), (0, 0, 0)], 1, 300)
        crecer(obj['cota_55'], 320, 345); crecer(obj['cota_36'], 335, 360)
        pl = [(1, 150, (XF - 40, -260, 150), (XF - 25, -110, 115), (XF - 55, -250, 145), (XF - 25, -110, 115), 34),
              (151, 230, (XF - 260, -280, 230), (XF - 30, -20, 40), (XF - 250, -270, 220), (XF - 30, -20, 40), 34),
              (231, 310, (XF + 70, 220, 160), (XF, 0, 50), (XF + 60, 210, 150), (XF, 0, 50), 36),
              (311, 390, (XF + 260, -40, 330), (XF + 10, -5, 20), (XF + 250, -35, 320), (XF + 10, -5, 20), 30)]
        E('Motor TT', (XF - 30, -110, 125), 30, 150); E('Tornillos', (XF - 22, -118, 135), 100, 150); E('Soporte del motor', (XF - 22, -125, 70), 20, 100)
        E('El cuerpo del motor va hacia el inicio', (XF - 40, -45, 55), 160, 230)
        E('Rodillo del motor', (XF, 10, 72), 235, 310); E('Tercer soporte', (XF, 40, 66), 280, 310)
        E('5,5 cm', (XF + 25, -27, 2), 330); E('3,6 cm', (XF + 25, 18, 2), 345)
    elif nombre == 'banda':
        seg = 10
        ver('tabla', 'linea', 'marca_ini', 'marca_fin', *G['inicio'], *G['final'], 'banda')
        for n in G['final']:
            if not n.startswith('gota'):
                tramo(obj[n], [(-14, 0, 0), (-14, 0, 0), (0, 0, 0)], 1, 130)
        s = (XF - 14 - XI) / (XF - XI) + 0.0       # la banda floja: más corta hasta que corren el motor
        llaves(obj['banda'], 'scale', [(1, (s, 1, 1)), (90, (s, 1, 1)), (130, (1, 1, 1))])
        llaves(obj['banda'], 'location', [(1, (XI * (1 - s), 0, 0)), (90, (XI * (1 - s), 0, 0)), (130, (0, 0, 0))])
        aparece(obj['banda'], 25)
        gotas = [obj[f'gota_fin_{k}'] for k in range(4)]
        for g in gotas:
            g.scale = (0.01, 0.01, 0.01)
        ver('pistola')
        poner_gotas(obj['pistola'], gotas, 160, 30, Vector((XF + 160, -300, 260)))
        pl = [(1, 140, (270, -520, 330), (270, 0, 40), (275, -500, 320), (270, 0, 40), 28),
              (141, 300, (XF + 150, -230, 180), (XF - 10, -10, 20), (XF + 140, -220, 175), (XF - 10, -10, 20), 34)]
        E('Banda en lazo', (270, -30, 71), 30, 100); E('Corran el motor: la banda queda tensa', (XF - 20, -50, 60), 95, 140)
        E('Silicona en los pies', (XF - 9, 51, 4), 200)
    elif nombre == 'revisa':
        seg = 7
        ver(*G['mecanica'])
        for n in G['tunel'] + G['salida'] + G['canaleta']:
            obj[n].hide_render = True
        ver(*[f'raya_{k}' for k in range(8)])
        mover_banda(obj, 1, seg * FPS, lambda f: 0 if f < 30 else 2.2)
        llaves(obj['rod_libre'], 'rotation_euler', [(30, (0, 0, 0)), (seg * FPS, (0, -(seg * FPS - 30) * 2.2 / 15.5, 0))])
        pl = [(1, seg * FPS, (XI - 90, -260, 200), (200, 0, 60), (XI - 70, -250, 190), (220, 0, 60), 32)]
        E('Giren el rodillo libre con la mano', (XI, -30, 70), 20)
    elif nombre == 'tunel':
        seg = 13
        ver(*G['mecanica'])
        for n in G['salida'] + G['canaleta'] + ['ir_led', 'tcs_led']:
            obj[n].hide_render = True
        for n in ('tunel', 'ir', 'tcs') + tuple(k for k in G['tunel'] if k.startswith('gota')):
            obj[n].hide_render = False
        aparece(obj['cota_31'], 50); crecer(obj['cota_31'], 50, 90)
        tramo(obj['tunel'], [(0, 0, 200), (0, 0, 200), (0, 0, 0)], 1, 60)
        tramo(obj['ir'], [(0, -90, 0), (0, -90, 0), (0, 0, 0)], 1, 150)
        tramo(obj['tcs'], [(0, 0, 70), (0, 0, 70), (0, 0, 0)], 1, 270)
        gotas_ir = [obj['gota_ir_0'], obj['gota_ir_1']]
        gotas_tcs = [obj[f'gota_tcs_{k}'] for k in range(4)]
        for g in gotas_ir + gotas_tcs:
            g.scale = (0.01, 0.01, 0.01)
        for g in gotas_ir:
            gota(g, 105, 120)
        for k, g in enumerate(gotas_tcs):
            gota(g, 200 + k * 8, 212 + k * 8)
        pl = [(1, 100, (XT - 40, -480, 300), (XT - 80, 0, 50), (XT - 30, -460, 290), (XT - 80, 0, 50), 28),
              (101, 200, (XT - 120, -230, 120), (XT - 15, -44, 75), (XT - 110, -220, 115), (XT - 15, -44, 75), 38),
              (201, 300, (XT + 120, 150, 260), (XT, 0, 100), (XT + 110, 140, 250), (XT, 0, 100), 40),
              (301, 390, (XT + 240, -260, 260), (XT, 0, 60), (XT + 230, -250, 250), (XT, 0, 60), 34)]
        E('31 cm del rodillo libre', ((XI + XT) / 2, -88, 0), 60, 100); E('Túnel', (XT, 0, 100), 40, 100)
        E('Sensor IR', PUNTOS['ir'], 130, 200); E('Ventana del IR', (XT - 15, -42, 82), 101, 125)
        E('Sensor de color TCS34725', PUNTOS['tcs'], 230, 300); E('Silicona en las esquinas', (XT + 9, 7, 100.4), 205, 300)
        E('IR: del lado del motor', PUNTOS['ir'], 301); E('Sensor de color', PUNTOS['tcs'], 301)
    elif nombre == 'puente':
        seg = 8
        ver(*G['mecanica'])
        for n in G['salida'] + G['canaleta'] + ['ir_led', 'tcs_led']:
            obj[n].hide_render = True
        obj['puente'].hide_render = False
        tramo(obj['puente'], [(0, 0, 150), (0, 0, 150), (0, 0, 0)], 1, 80)
        pl = [(1, 110, (XF + 220, -300, 230), (XF + 30, 0, 60), (XF + 210, -290, 220), (XF + 30, 0, 60), 32),
              (111, 240, (XF + 130, -250, 190), (XF + 10, 0, 55), (XF + 120, -240, 180), (XF + 10, 0, 55), 38)]
        E('Puente de salida', (XF + 36, -40, 69), 60, 110); E('Patas del lado de la banda', (XF + 25, -53.5, 30), 85, 110)
        E('La placa queda a 3 mm del final de la banda', (XF + 17.5, 0, 70), 120)
    elif nombre == 'servo':
        seg = 10
        ver(*G['mecanica'])
        for n in G['canaleta'] + ['ir_led', 'tcs_led'] + [k for k in G['salida'] if k.startswith(('servo_cable', 'servo_con'))]:
            obj[n].hide_render = True
        tramo(obj['servo'], [(-70, -110, 60), (-70, -110, 60), (-70, -110, 0)], 1, 80)
        tramo(obj['servo_eje'], [(-70, -110, 60), (-70, -110, 60), (-70, -110, 0)], 1, 80)
        tramo(obj['sop_servo'], [(-70, -110, 0), (-70, -110, 0)], 1, 2)
        for n in ('servo', 'servo_eje', 'sop_servo'):
            tramo(obj[n], [(-70, -110, 0) if n == 'sop_servo' else (-70, -110, 0), (-70, -110, 0), (0, 0, 0)], 110, 170)
        gotas = [obj[f'gota_sop_servo_{k}'] for k in range(3)]
        for g in gotas:
            g.scale = (0.01, 0.01, 0.01)
        ver('pistola')
        poner_gotas(obj['pistola'], gotas, 185, 26, Vector((X_EJE + 160, -250, 240)))
        aparece(obj['eje_guia'], 150)
        crecer(obj['eje_guia'], 150, 175)
        pl = [(1, 105, (X_EJE + 40, -320, 160), (X_EJE - 60, -110, 15), (X_EJE + 30, -310, 155), (X_EJE - 60, -110, 15), 38),
              (106, 180, (X_EJE + 200, -10, 40), (X_EJE, 0, 40), (X_EJE + 190, -10, 42), (X_EJE, 0, 40), 34),
              (181, 300, (X_EJE + 150, -210, 140), (X_EJE + 5, 0, 15), (X_EJE + 140, -200, 135), (X_EJE + 5, 0, 15), 40)]
        E('Servo parado, eje hacia arriba', (X_EJE - 70, -110, 32), 20, 105)
        E('El eje, justo debajo del agujero del puente', (X_EJE, 0, 60), 150, 180); E('Silicona', (X_EJE + 5.35, 12.6, 1), 200)
    elif nombre == 'servo_90':
        seg = 9
        ver(*G['mecanica'], 'c_arduino', 'servo_cable_0', 'servo_cable_1', 'servo_cable_2', 'servo_con')
        for n in G['canaleta'] + ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        for k in range(3):
            ver(f'sj_{k}', f'sj_{k}_p1')
            crecer(obj[f'sj_{k}'], 30 + k * 40, 70 + k * 40)
            aparece(obj[f'sj_{k}_p1'], 70 + k * 40)
        ver('usb_c', 'usb_c_cable')
        tramo(obj['usb_c'], [(40, 0, 0), (40, 0, 0), (0, 0, 0)], 1, 180)
        aparece(obj['usb_c_cable'], 150); tramo(obj['usb_c_cable'], [(40, 0, 0), (40, 0, 0), (0, 0, 0)], 1, 180)
        llaves(obj['servo_eje'], 'rotation_euler', [(200, (0, 0, 0)), (215, (0, 0, math.radians(40)))])
        pl = [(1, 160, (250, 330, 260), (260, 60, 10), (255, 320, 255), (262, 60, 10), 32),
              (161, 270, (X_EJE + 120, -150, 110), (X_EJE, 0, 25), (X_EJE + 115, -145, 105), (X_EJE, 0, 25), 45)]
        E('Café → GND', NODOS['C'].W((113.0, 112.8), Z_HEADER), 70, 160)
        E('Rojo → 5V', NODOS['C'].W((110.4, 112.8), Z_HEADER) + Vector((-2, 0, 0)), 110, 160)
        E('Naranja → pin 6', NODOS['C'].W((120.6, 64.5), Z_HEADER), 150, 160)
        E('Cable USB', (NODOS['C'].W((50, 77), 8)), 165, 175)
        E('El servo gira un poquito y se queda en 90°', (X_EJE, 0, 30), 200)
    elif nombre == 'canaleta':
        seg = 11
        ver(*G['mecanica'])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        tramo(obj['brazo'], [(0, 0, 60), (0, 0, 60), (0, 0, 0)], 1, 60)
        gotas = [obj['gota_brazo_0'], obj['gota_brazo_1']]
        for g in gotas:
            gota(g, 80 + gotas.index(g) * 15, 92 + gotas.index(g) * 15)
            g.scale = (0.01, 0.01, 0.01)
            g.keyframe_insert('scale', frame=1)
        tramo(obj['canaleta'], [(0, 0, 90), (0, 0, 90), (0, 0, 0)], 1, 170)
        pl = [(1, 120, (X_EJE + 90, -140, 120), (X_EJE, 0, 35), (X_EJE + 85, -135, 115), (X_EJE, 0, 35), 45),
              (121, 330, (X_EJE + 210, -200, 190), (X_EJE + 10, 0, 40), (X_EJE + 200, -190, 180), (X_EJE + 10, 0, 40), 36)]
        E('Brazo del servo', (X_EJE, 0, Z_CANALETA), 30, 75); E('Silicona', (X_EJE, 9, Z_CANALETA), 85, 120)
        E('Lado alto sobre el eje', (X_EJE - 2, 0, Z_CANALETA + 26), 180); E('Rampa hacia adelante', (X_EJE + 42, 0, Z_CANALETA + 4), 200)
    elif nombre == 'contenedores':
        seg = 13
        ver(*G['mecanica'], *G['contenedores'])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        tramo(obj['cont_v'], [(60, 0, 80), (60, 0, 80), (0, 0, 0)], 1, 60)
        girar_canaleta(obj, [(80, 90), (120, 30), (140, 30), (250, 30), (280, 150), (300, 150), (360, 150), (380, 90)])
        tramo(obj['cont_r'], [(30, -60, 80), (30, -60, 80), (0, 0, 0)], 1, 180)
        tramo(obj['cont_a'], [(30, 60, 80), (30, 60, 80), (0, 0, 0)], 1, 330)
        pl = [(1, seg * FPS, (X_EJE + 280, -260, 280), (X_EJE + 15, 0, 20), (X_EJE + 260, -230, 270), (X_EJE + 15, 0, 20), 32)]
        E('Contenedor del medio (90°)', CONT['v'] + Vector((0, 0, 27)), 50, 120)
        E('30°', CONT['r'] + Vector((0, 0, 27)), 160, 270); E('150°', CONT['a'] + Vector((0, 0, 27)), 310)
        E('90°', CONT['v'] + Vector((0, 0, 27)), 270)
    elif nombre == 'final1':
        seg = 9
        ver(*G['mecanica'], *G['contenedores'])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        orbita(cam, 1, seg * FPS, (300, 0, 0), 650, 360, -115, -60, 30, hacia=(300, 0, 45))
        E('Rodillo libre', (XI, 20, 72)); E('Banda', (200, 0, Z_BANDA)); E('Túnel', (XT, -30, 100))
        E('Motor TT', (XF - 45, -45, 70)); E('Puente', (XF + 36, 40, 70)); E('Canaleta', (X_EJE + 30, 0, 50))
        E('Contenedores', CONT['a'] + Vector((0, 0, 27)))
    # ---------------- Parte 2: los circuitos ----------------
    elif nombre == 'nodos':
        seg = 12
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], 'pantalla_0')
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        for n, f in (('b_arduino', 30), ('b_protoboard', 60), ('jack', 90), ('c_arduino', 160), ('c_protoboard', 190), ('lcd', 220)):
            lado = -1 if n in ('b_arduino', 'b_protoboard', 'jack') else 1
            tramo(obj[n], [(0, lado * 120, 120), (0, lado * 120, 120), (0, 0, 20), (0, 0, 0)], 1, f + 30)
        tramo(obj['pantalla_0'], [(0, 120, 120), (0, 120, 120), (0, 0, 20), (0, 0, 0)], 1, 250)
        pl = [(1, 140, (260, -560, 330), (240, -60, 0), (270, -540, 320), (240, -60, 0), 30),
              (141, 360, (230, 540, 330), (230, 60, 0), (220, 520, 320), (230, 60, 0), 30)]
        E('Nodo banda (B)', NODOS['B'].W((100, 70), 6), 60, 140); E('Protoboard B', NODOS['B'].W((195, 85), 10), 95, 140)
        E('Jack de la fuente', PUNTOS['jack'], 120, 140)
        E('Nodo clasificador (C)', NODOS['C'].W((100, 70), 6), 190); E('Protoboard C', NODOS['C'].W((195, 85), 10), 220)
        E('Pantalla', PUNTOS['lcd'], 250)
    elif nombre == 'jack':
        seg = 10
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], 'pantalla_0', 'fuente', 'fuente_cable', 'destornillador',
            'b_cable_02', 'b_cable_02_p1', 'b_cable_03', 'b_cable_03_p1')
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        t0, t1 = PUNTOS['jack_tornillos']
        d = obj['destornillador']
        llaves(d, 'location', [(1, t0 + Vector((20, -60, 80))), (25, t0 + Vector((0, 0, 1))), (60, t0 + Vector((0, 0, 1))),
                               (75, t1 + Vector((0, 0, 1))), (115, t1 + Vector((0, 0, 1))), (135, t1 + Vector((40, -60, 90)))])
        llaves(d, 'rotation_euler', [(25, (0, 0, 0)), (60, (0, 0, math.radians(-540))), (75, (0, 0, math.radians(-540))),
                                     (115, (0, 0, math.radians(-1080)))])
        crecer(obj['b_cable_02'], 20, 50); aparece(obj['b_cable_02_p1'], 50)
        crecer(obj['b_cable_03'], 80, 110); aparece(obj['b_cable_03_p1'], 110)
        tramo(obj['fuente'], [(0, -40, 0), (0, -40, 0), (0, 0, 0)], 1, 190)
        tramo(obj['fuente_cable'], [(0, -40, 0), (0, -40, 0), (0, 0, 0)], 1, 190)
        pl = [(1, 140, PUNTOS['jack'] + Vector((70, -110, 90)), PUNTOS['jack'], PUNTOS['jack'] + Vector((60, -100, 85)), PUNTOS['jack'], 45),
              (141, 300, PUNTOS['jack'] + Vector((150, -190, 140)), PUNTOS['jack'] + Vector((-30, -10, 0)),
               PUNTOS['jack'] + Vector((140, -180, 130)), PUNTOS['jack'] + Vector((-30, -10, 0)), 40)]
        E('+ del jack → fila + de arriba', t1, 60, 140); E('− del jack → fila − de arriba', t0, 25, 60)
        E('Fuente de 5 V (desenchufada)', PUNTOS['fuente'], 170)
    elif nombre == 'ir':
        seg = 10
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], 'pantalla_0', 'fuente', 'fuente_cable', *G['nodo_b'])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        for k, idx in enumerate((13, 14, 15)):
            n = f'b_cable_{idx:02d}'
            crecer(obj[n], 20 + k * 50, 70 + k * 50)
            aparece(obj[n + '_p1'], 70 + k * 50)
        pl = [(1, 170, (XT - 100, -330, 170), (290, -60, 30), (XT - 110, -320, 165), (280, -60, 30), 30),
              (171, 300, (XT + 40, -230, 120), (XT - 15, -46, 55), (XT + 30, -225, 115), (XT - 15, -46, 55), 40)]
        E('Sensor IR', PUNTOS['ir'], 1, 60); E('OUT → D2', PUNTOS['b_d2'], 70, 170)
        E('GND → fila − de arriba', NODOS['B'].hoyo('X1'), 115, 170); E('VCC → fila + de arriba', NODOS['B'].hoyo('W2'), 165, 300)
        E('Cables macho–hembra', PUNTOS['ir_pines'][1], 180)
    elif nombre == 'nodo_b':
        seg = 9
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], 'pantalla_0', *G['nodo_b'])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        centro = NODOS['B'].W((180, 85), 0)
        orbita(cam, 1, seg * FPS, (centro.x, centro.y, 0), 300, 260, 120, 60, 36, hacia=(centro.x, centro.y, 5))
        E('TIP41C', PUNTOS['tip']); E('LED de prueba', PUNTOS['led']); E('Perilla', PUNTOS['perilla']); E('Jack', PUNTOS['jack'])
    elif nombre == 'tcs':
        seg = 10
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], 'pantalla_0', *G['nodo_b'],
            *[k for k in G['nodo_c'] if not k.startswith('c_cable_')], *[k for k in G['c_cables'] if k[8:10] in ('00', '01', '02', '03', '04', '05')])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        for k, idx in enumerate((6, 7, 8, 9)):
            n = f'c_cable_{idx:02d}'
            ver(n, n + '_p0', n + '_p1')
            crecer(obj[n], 20 + k * 40, 70 + k * 40)
            aparece(obj[n + '_p1'], 70 + k * 40)
        pl = [(1, 120, (XT + 60, 230, 230), (XT - 10, 20, 90), (XT + 50, 225, 225), (XT - 10, 20, 90), 32),
              (121, 300, (150, 330, 220), (190, 60, 10), (160, 320, 215), (190, 60, 10), 32)]
        E('Sensor de color', PUNTOS['tcs'], 1, 120)
        for idx, t in ((6, 'VIN → fila +'), (7, 'GND → fila −'), (8, 'SCL → F17'), (9, 'SDA → F18')):
            E(t, NODOS['C'].W(NODOS['C'].c['cables_mm'][idx]['puntos'][-1], Z_BB), 140)
    elif nombre == 'lcd':
        seg = 9
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], 'pantalla_0', *G['nodo_b'],
            *[k for k in G['nodo_c'] if not k.startswith('c_cable_')], *[k for k in G['c_cables'] if k[8:10] in ('00', '01', '02', '03', '04', '05', '06', '07', '08', '09')])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        for k, idx in enumerate((10, 11, 12, 13)):
            n = f'c_cable_{idx:02d}'
            ver(n, n + '_p0', n + '_p1')
            crecer(obj[n], 20 + k * 35, 65 + k * 35)
            aparece(obj[n + '_p1'], 65 + k * 35)
        pl = [(1, seg * FPS, (300, 330, 230), (280, 75, 10), (290, 320, 225), (275, 75, 10), 34)]
        E('Pantalla', PUNTOS['lcd'], 1, 60); E('SDA y SCL de arriba (junto a AREF)', NODOS['C'].W((92.4, 64.5), Z_HEADER), 110)
        E('VCC y GND → filas de abajo', NODOS['C'].W((173.6, 106.5), Z_BB), 60)
    elif nombre in ('servo_cables', 'bus', 'circuitos'):
        hechos = ('00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15')
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], 'pantalla_0', *G['nodo_b'],
            *[k for k in G['nodo_c'] if not k.startswith('c_cable_')], *[k for k in G['c_cables'] if k[8:10] in hechos])
        for n in ['ir_led', 'tcs_led', 'eje_guia']:
            obj[n].hide_render = True
        if nombre == 'servo_cables':
            seg = 10
            for k, idx in enumerate((16, 17, 18)):
                n = f'c_cable_{idx:02d}'
                ver(n, n + '_p1')
                crecer(obj[n], 30 + k * 45, 80 + k * 45)
                aparece(obj[n + '_p1'], 80 + k * 45)
            pl = [(1, 110, (X_EJE + 160, 150, 200), (X_EJE - 60, 0, 10), (X_EJE + 150, 140, 195), (X_EJE - 60, 0, 10), 32),
                  (111, 300, (340, -330, 520), (330, 10, 0), (330, -320, 510), (325, 10, 0), 30)]
            E('Cable del servo', (XF, -14, 3), 1, 100); E('Conector del servo', PUNTOS['servo_con'], 20, 110)
            E('Rojo → fila + de la fuente (B)', NODOS['B'].hoyo('W28'), 80); E('Café → fila − de la fuente (B)', NODOS['B'].hoyo('X28') + Vector((0, -6, 0)), 125)
            E('Naranja → D6 (C)', NODOS['C'].W((120.6, 64.5), Z_HEADER), 170)
        elif nombre == 'bus':
            seg = 10
            ver('c_cable_16', 'c_cable_16_p1', 'c_cable_17', 'c_cable_17_p1', 'c_cable_18', 'c_cable_18_p1')
            for k, idx in enumerate((19, 20, 21)):
                n = f'c_cable_{idx:02d}'
                ver(n, n + '_p0', n + '_p1')
                crecer(obj[n], 30 + k * 50, 90 + k * 50)
                aparece(obj[n + '_p1'], 90 + k * 50)
            pl = [(1, seg * FPS, (-200, 0, 420), (110, 0, 0), (-190, -10, 410), (115, 0, 0), 30)]
            E('G17 (SCL) → A5 de la banda', NODOS['B'].W((135.8, 112.8), Z_HEADER), 90)
            E('H18 (SDA) → A4 de la banda', NODOS['B'].W((133.3, 112.8), Z_HEADER) + Vector((0, 8, 0)), 140)
            E('GND común', NODOS['B'].hoyo('X3'), 190)
            E('Por delante del rodillo libre', (30, 0, 3), 60)
        else:
            seg = 10
            ver(*G['c_cables'])
            orbita(cam, 1, seg * FPS, (290, 0, 0), 640, 400, -110, -40, 30, hacia=(280, 0, 30))
            E('Nodo banda (B)', NODOS['B'].W((100, 70), 6)); E('Nodo clasificador (C)', NODOS['C'].W((100, 70), 6))
            E('Pantalla', PUNTOS['lcd'])
    # ---------------- Parte 3: programas y pruebas ----------------
    elif nombre in ('usb_b', 'led_prueba', 'motor_conectado', 'motor_gira', 'prueba', 'paro', 'final'):
        ver(*G['mecanica'], *G['contenedores'], *G['placas'], *G['nodo_b'], *G['nodo_c'], 'servo_cable_0', 'servo_cable_1', 'servo_cable_2')
        for n in ['ir_led', 'tcs_led', 'eje_guia', 'pantalla_0']:
            obj[n].hide_render = True
        ver('ir_led', 'tcs_led')
        motor_circ = nombre in ('motor_gira', 'prueba', 'paro', 'final')
        if motor_circ:
            ver(*G['motor_circ'])
            for n in G['b_led']:
                obj[n].hide_render = True
        if nombre == 'usb_b':
            seg = 6
            ver('usb_b', 'usb_b_cable')
            tramo(obj['usb_b'], [(-40, 0, 0), (-40, 0, 0), (0, 0, 0)], 1, 70)
            tramo(obj['usb_b_cable'], [(-40, 0, 0), (-40, 0, 0), (0, 0, 0)], 1, 70)
            pantalla_en(obj, [(1, 'apagada')], seg * FPS)
            p = NODOS['B'].W((70, 77), 8)
            pl = [(1, seg * FPS, p + Vector((-150, -200, 160)), p + Vector((40, 0, 0)), p + Vector((-140, -190, 155)), p + Vector((40, 0, 0)), 38)]
            E('Solo el Arduino de la banda (B)', NODOS['B'].W((100, 85), 6), 60); E('Fuente desenchufada', PUNTOS['fuente'], 60)
        elif nombre == 'led_prueba':
            seg = 11
            ver('usb_b', 'usb_b_cable')
            pantalla_en(obj, [(1, 'apagada')], seg * FPS)
            giros = [(1, 0), (60, 0), (110, 135), (170, 135), (220, 270), (280, 270)]
            llaves(obj['pot_perilla'], 'rotation_euler', [(f, (0, 0, math.radians(-g))) for f, g in giros])
            color_led('led', [(60, '#7F1D1D'), (110, '#E04848'), (170, '#E04848'), (220, '#FF7A7A'), (330, '#FF7A7A')])
            for f in range(150, seg * FPS + 1):
                efectos.setdefault(f, {})['led'] = True
            p = PUNTOS['led']
            pl = [(1, 50, (PUNTOS['fuente'] + Vector((60, -160, 140))), PUNTOS['fuente'], (PUNTOS['fuente'] + Vector((55, -150, 135))), PUNTOS['fuente'], 40),
                  (51, seg * FPS, p + Vector((40, -150, 120)), (p + PUNTOS['perilla']) / 2, p + Vector((35, -145, 115)), (p + PUNTOS['perilla']) / 2, 45)]
            E('Enchufen la fuente', PUNTOS['fuente'], 1, 50); E('Giren la perilla', PUNTOS['perilla'], 60); E('LED', p, 100)
        elif nombre == 'motor_conectado':
            seg = 12
            ver(*G['b_led'])
            for n in G['b_led']:
                desaparece(obj[n], 40)
            pantalla_en(obj, [(1, 'apagada')], seg * FPS)
            for k in range(2):
                n = f'm_cable_{k}'
                ver(n, n + '_p1')
                crecer(obj[n], 60 + k * 50, 110 + k * 50)
                aparece(obj[n + '_p1'], 110 + k * 50)
            ver('diodo', 'capacitor')
            tramo(obj['diodo'], [(0, 0, 50), (0, 0, 50), (0, 0, 0)], 1, 230)
            tramo(obj['capacitor'], [(0, 0, 50), (0, 0, 50), (0, 0, 0)], 1, 300)
            b = NODOS['B'].W((200, 70), 10)
            pl = [(1, 50, b + Vector((40, -170, 140)), b, b + Vector((35, -165, 135)), b, 45),
                  (51, 170, (XF - 120, -330, 210), (360, -60, 30), (XF - 130, -320, 205), (360, -60, 30), 32),
                  (171, seg * FPS, b + Vector((60, -170, 150)), b + Vector((10, 8, 0)), b + Vector((55, -165, 145)), b + Vector((10, 8, 0)), 45)]
            E('Quiten el LED, su 220 Ω y el cable de A20', PUNTOS['led'], 1, 50)
            E('Motor → fila + de arriba', NODOS['B'].hoyo('W16'), 100, 170); E('Motor → D15', NODOS['B'].hoyo('D15'), 150, 170)
            E('Diodo: franja hacia +5 V', NODOS['B'].hoyo('W15'), 210, 270); E('Capacitor: pata larga en la fila +', NODOS['B'].hoyo('W26'), 280)
        elif nombre == 'motor_gira':
            seg = 9
            ver('usb_b', 'usb_b_cable')
            pantalla_en(obj, [(1, 'apagada')], seg * FPS)
            giros = [(1, 0), (40, 0), (80, 70), (140, 70), (180, 140), (240, 140), (270, 270)]
            llaves(obj['pot_perilla'], 'rotation_euler', [(f, (0, 0, math.radians(-g))) for f, g in giros])
            vel = lambda f: 0 if f < 80 else (1.2 if f < 180 else 3.0)
            mover_banda(obj, 1, seg * FPS, vel)
            pl = [(1, 90, PUNTOS['perilla'] + Vector((60, -160, 140)), PUNTOS['perilla'], PUNTOS['perilla'] + Vector((55, -150, 135)), PUNTOS['perilla'], 45),
                  (91, seg * FPS, (260, -520, 330), (300, 0, 50), (270, -500, 320), (300, 0, 50), 30)]
            E('Perilla', PUNTOS['perilla'], 1, 90); E('La banda avanza', (250, 0, Z_BANDA), 100)
        elif nombre in ('prueba', 'paro'):
            ver('usb_b', 'usb_b_cable', 'usb_c', 'usb_c_cable', 'pz_r', 'pz_v', 'pz_a')
            if nombre == 'prueba':
                seg = 18
                n = seg * FPS
                rec = mover_banda(obj, 1, n, lambda f: 3.4)
                fs, fcae = {}, {}
                cambios = [(1, '0_0_0')]
                girar_canaleta(obj, [(1, 90)])
                previo = 90
                cuentas = {'r': 0, 'v': 0, 'a': 0}
                for clave, f_puesta in (('r', 10), ('v', 130), ('a', 250)):
                    s, c, fb = viaje_pieza(obj, clave, f_puesta, rec)
                    fs[clave], fcae[clave] = s, c
                    cuentas[clave] += 1
                    cambios.append((s + 5, f"{cuentas['r']}_{cuentas['v']}_{cuentas['a']}"))
                    girar_canaleta(obj, [(s + 10, previo), (s + 20, ANG[clave])])
                    previo = ANG[clave]
                    color_led('tcs_led', [(s - 8, '#FEF3C7'), (s - 4, '#FFFFFF'), (s + 8, '#FFFFFF'), (s + 12, '#FEF3C7')])
                    x_ir = XT - 15
                    f_ir = s - int((XT - x_ir) / 3.4)
                    color_led('ir_led', [(f_ir - 4, '#14532D'), (f_ir - 2, '#4ADE80'), (f_ir + 6, '#4ADE80'), (f_ir + 8, '#14532D')])
                pantalla_en(obj, cambios, n)
                pl = [(1, 90, (190, -330, 200), (230, 0, 70), (210, -320, 195), (260, 0, 70), 34),
                      (91, 150, (XT - 60, -200, 170), (XT, 0, 80), (XT - 50, -195, 165), (XT + 10, 0, 80), 40),
                      (151, 250, (X_EJE + 170, -190, 170), (X_EJE + 5, 0, 40), (X_EJE + 165, -185, 165), (X_EJE + 5, 0, 40), 36),
                      (251, 330, PUNTOS['lcd'] + Vector((40, 150, 160)), PUNTOS['lcd'], PUNTOS['lcd'] + Vector((38, 145, 155)), PUNTOS['lcd'], 42),
                      (331, n, (X_EJE + 230, 220, 240), (X_EJE + 5, 0, 40), (X_EJE + 220, 210, 230), (X_EJE + 5, 0, 40), 34)]
                E('Pieza roja', (200, 0, Z_BANDA + 20), 30, 90); E('Sensor IR', PUNTOS['ir'], 91, 150); E('Sensor de color', PUNTOS['tcs'], 91, 150)
                E('La canaleta gira a 30°', (X_EJE + 30, -20, 45), 151, 250)
                E('Pantalla: conteo', PUNTOS['lcd'], 251, 330)
                E('Rojo (30°)', CONT['r'] + Vector((0, 0, 27)), 331); E('Verde (90°)', CONT['v'] + Vector((0, 0, 27)), 331)
                E('Azul (150°)', CONT['a'] + Vector((0, 0, 27)), 331)
            else:
                seg = 9
                n = seg * FPS
                vel = lambda f: 3.4 if (f < 70 or f > 190) else 0.0
                mover_banda(obj, 1, n, vel)
                girar_canaleta(obj, [(1, 150)])
                for k in 'rva':
                    obj[f'pz_{k}'].hide_render = True
                for k in 'rva':
                    for j in range(1):
                        obj[f'caidas_{k}_{j}'].hide_render = False
                pantalla_en(obj, [(1, '1_1_1')], n)
                t = obj['boton_tapa']
                casa = Vector(t['casa'])
                for f in (60, 180):
                    llaves(t, 'location', [(f - 4, casa), (f - 2, casa - Vector((0, 0, 1.2))), (f + 5, casa - Vector((0, 0, 1.2))), (f + 8, casa)])
                pl = [(1, 120, PUNTOS['boton'] + Vector((-30, 160, 150)), PUNTOS['boton'], PUNTOS['boton'] + Vector((-28, 155, 145)), PUNTOS['boton'], 45),
                      (121, n, (230, -480, 300), (250, 0, 50), (240, -470, 295), (250, 0, 50), 30)]
                E('Botón de paro', PUNTOS['boton'], 20, 120); E('La banda se detiene', (250, 0, Z_BANDA), 121, 185)
                E('Otro toque: avanza de nuevo', (250, 0, Z_BANDA), 195)
        else:
            seg = 10
            ver('usb_b', 'usb_b_cable', 'usb_c', 'usb_c_cable')
            for k in 'rva':
                for j in range(3):
                    obj[f'caidas_{k}_{j}'].hide_render = False
            pantalla_en(obj, [(1, '3_3_3')], seg * FPS)
            orbita(cam, 1, seg * FPS, (300, 0, 0), 640, 380, -120, -55, 30, hacia=(300, 0, 40))
            E('Banda clasificadora', (250, 0, Z_BANDA)); E('Pantalla', PUNTOS['lcd'])
    else:
        raise SystemExit('Toma desconocida: ' + nombre)
    if pl:
        planos(cam, pl)
    efecto_puntos = {'led': PUNTOS['led']}
    return round(seg * FPS), etiquetas, efectos, pl, efecto_puntos


TOMAS = ['piezas', 'linea', 'rodillo_libre', 'motor', 'banda', 'revisa', 'tunel', 'puente', 'servo', 'servo_90', 'canaleta',
         'contenedores', 'final1', 'nodos', 'jack', 'ir', 'nodo_b', 'tcs', 'lcd', 'servo_cables', 'bus', 'circuitos',
         'usb_b', 'led_prueba', 'motor_conectado', 'motor_gira', 'prueba', 'paro', 'final']

if __name__ == '__main__':
    obj = preparar()
    cam = escena((960, 540) if PRUEBA else (1280, 720) if HD720 else (1920, 1080), mesa_centro=(300, 0))
    bpy.context.scene.world.color = (0.24, 0.255, 0.275)  # el fondo, del mismo gris que la mesa a lo lejos
    for nombre in TOMAS_PEDIDAS or TOMAS:
        cuadros, etiquetas, efectos, pl, puntos_fx = toma(nombre, obj, cam)
        renderizar(SALIDA, nombre, cuadros, etiquetas, efectos, pl, cam, puntos_fx, prueba=PRUEBA)
