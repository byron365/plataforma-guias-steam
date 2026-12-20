# Animación 3D del mini fútbol (guías 7, 8 y 9 prácticas) para los videos paso a paso.
#   - La cancha (Guía 7): base de 60 × 40 cm forrada con cartulina verde, el rectángulo de 52,5 × 34 cm centrado, la línea
#     y el círculo central (radio 4,6 cm), las dos áreas (20,2 × 8,3 cm), las bandas de 3 cm con un hueco de 10 cm en
#     cada lado corto y las dos porterías en sus huecos, con la ventana del sensor hacia la cancha y el pie por fuera de
#     la base. La portería roja a la izquierda y la azul a la derecha (como en el diagrama de la Guía 8).
#   - El marcador (Guía 8): los sensores FC-51 acostados en el pie de cada portería, la pantalla y el buzzer por detrás
#     del soporte; el soporte va sobre la mesa, al lado de atrás de la cancha, mirando hacia los jugadores, y el Arduino
#     con la protoboard detrás de él. Los cables de los sensores van pegados con cinta por el borde de la base.
#   - Las pruebas (Guía 9): calibrar el tornillo azul con el LED del sensor, el silbato, los goles y la pantalla.
# Las piezas impresas salen de herramientas/futbol_stl.py (las mismas funciones que hacen los STL) y el circuito, del
# diagrama oficial (datos_circuito.py --proyecto futbol): cada cable va al mismo agujero que en la Guía 8. Las pantallas
# de la OLED las dibuja texturas_futbol.py con lo que escribe el programa del marcador.
# Dónde va el soporte del marcador y las placas: propuesta para revisar con el docente (la guía dice "a un lado de la
# cancha, mirando hacia los jugadores").
# Uso: blender --background --factory-startup --python futbol_3d.py -- <salida> <carpeta de datos> [toma …] [--prueba] [--720]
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

# ---------------- medidas (mm; x a lo largo de la cancha, y hacia atrás, z hacia arriba; la mesa en z = 0) ----------------
ZB = 5.0                                   # grosor de la base (cartón grueso o MDF) con la cartulina
BX, BY = 300.0, 200.0                      # la base: 60 × 40 cm
CX, CY = 262.5, 170.0                      # la cancha: 52,5 × 34 cm
R_CIRCULO = 46.0                           # 9,15 m ÷ 200
AREA_LARGO, AREA_FONDO = 202.0, 83.0       # 40,3 m y 16,5 m ÷ 200
H_BANDA, HUECO = 30.0, 100.0
SOP = Vector((0.0, 240.0, 0.0))            # el soporte del marcador, sobre la mesa detrás de la cancha
R_PELOTA = 20.0
VERDE = '#1FA34A'
BLANCO = '#F8FAFC'
LAPIZ = '#1E293B'
ROJO_P, AZUL_P = '#DC2626', '#2563EB'      # el color de cada portería

Z_ARD, Z_HEADER, Z_BB = 3.6, 12.1, 8.5
COLOR_3D = {'#d62828': '#DC2626', '#2b2b2b': '#1F2937', '#7b2cbf': '#7C3AED', '#00a6a6': '#0D9488',
            '#f77f00': '#F97316', '#7a4a1e': '#78350F', '#f4c430': '#EAB308', '#1d4ed8': '#2563EB', '#2b9348': '#16A34A',
            '#e9c46a': '#EAB308'}
PUNTOS = {}
NODO = []


def piezas_impresas():
    """porteria() y soporte_marcador() de futbol_stl.py, sin exportar nada."""
    texto = open(os.path.join(os.path.dirname(AQUI), 'futbol_stl.py'), encoding='utf-8').read()
    texto = texto[:texto.index('for nombre, crear in')]
    espacio = {'__name__': 'piezas'}
    exec(texto, espacio)
    return espacio


# Cada portería: la boca en el hueco de la banda (x = ∓262,5) y el fondo hacia afuera. En futbol_stl.py la boca está en
# y = 0, el fondo en y = 40 y el pie llega a y = 71,5.
M_PORT = {'r': Matrix.Translation((-CX, 0, ZB)) @ Matrix.Rotation(math.radians(90), 4, 'Z'),
          'a': Matrix.Translation((CX, 0, ZB)) @ Matrix.Rotation(math.radians(-90), 4, 'Z')}
# El panel del soporte: nace centrado, gira −15° en X (se inclina hacia atrás) y sube 27,5 (futbol_stl.py)
M_PANEL = Matrix.Translation(SOP) @ Matrix.Translation((0, 0, 27.5)) @ Matrix.Rotation(math.radians(-15), 4, 'X')


def en_porteria(lado, p):
    return M_PORT[lado] @ Vector(p)


def en_panel(p):
    return M_PANEL @ Vector(p)


# ---------------- el circuito de la Guía 8, sobre la mesa detrás del soporte ----------------
class Nodo:
    """El Arduino con su protoboard, como en el diagrama: la parte de arriba del dibujo (las filas + y − de arriba y los
    pines digitales) mira hacia atrás y la de abajo (A4, A5 y las filas de abajo), hacia el soporte de la pantalla."""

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


def tendido(nombre, a, b, por, color, radio=0.85):
    """Cable macho–hembra: sale de 'a' (el pin de una pieza, con su conector hembra), pasa por 'por' y entra parado en
    'b' (un agujero de la protoboard o un pin del Arduino)."""
    a, b = Vector(a), Vector(b)
    camino = [a] + [Vector(p) for p in por] + [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))]
    objs = {nombre: curva(nombre, camino, radio, color)}
    d = (camino[1] - a).normalized()
    objs[nombre + '_p0'] = pintar(barra(a - d * 1, a + d * 13, 1.45, 4), '#111827')
    objs[nombre + '_p1'] = pintar(caja(2.5, 2.5, 12, b.x, b.y, b.z + 6), '#111827')
    return objs


# ---------------- piezas ----------------
def sensor_fc51(lado, led_mat):
    """FC-51 acostado en el pie de la portería, con los ojitos en la ventana del fondo (medidas de
    verificar_futbol_stl.py: la placa de 14,2 × 31,3 apoyada en Z 18,4 y contra el tope, la punta de los ojitos en
    Y 39,5, su eje en Z 23). Los pines OUT, GND y VCC salen por la punta de afuera."""
    M = M_PORT[lado]
    partes = [pintar(caja_de(-7.1, 7.1, 47.2, 78.5, 18.4, 20.0), '#1E3A8A'),
              pintar(barra((-3, 39.5, 23), (-3, 47.2, 23), 2.5, 20), '#E5E7EB'),     # emisor (transparente)
              pintar(barra((3, 39.5, 23), (3, 47.2, 23), 2.5, 20), '#1F2937'),       # receptor (negro)
              pintar(caja_de(-6.2, -1.2, 54, 60, 20, 21.4), '#111827'),               # el chip
              pintar(caja_de(0.4, 6.8, 57.5, 64.5, 20, 24.5), '#2563EB'),             # el potenciómetro azul
              pintar(caja_de(2.2, 4.4, 70, 72, 20, 20.9), '#991B1B'),                 # LED de encendido
              pintar(caja_de(-4.2, 4.2, 76.5, 79.0, 20, 22.6), '#111827')]            # los pines
    pines = []
    for x in (-2.54, 0, 2.54):                                                       # OUT, GND, VCC
        partes.append(pintar(barra((x, 76.5, 21.3), (x, 84.5, 21.3), 0.32, 8), '#D4AF37'))
        pines.append(M @ Vector((x, 84.5, 21.3)))
    cuerpo = mover(juntar(partes, f'sensor_{lado}'), M)
    led = mover(pintar(caja_de(-4.4, -2.2, 70, 72, 20, 21.2), led_mat), M)            # LED de obstáculo (verde)
    t = juntar([pintar(cil(1.8, 24.5, 25.3, 3.6, 61, 24), '#F8FAFC'), pintar(caja_de(2.9, 4.3, 59.6, 62.4, 25.3, 25.6), '#64748B')],
               f'tornillo_{lado}')
    tornillo = mover(t, M)
    centro = M @ Vector((0, 62, 20))
    return (con_origen(cuerpo, centro), con_origen(led, centro), con_origen(tornillo, M @ Vector((3.6, 61, 25))),
            pines, M @ Vector((-3.3, 71, 21.2)), M @ Vector((3.6, 61, 25.6)))


def pantalla_oled():
    """La OLED de 0,96" por detrás del panel (verificar_futbol_stl.py): el vidrio tapa la ventana de 23 × 14, la placa
    azul detrás y el conector de 4 pines arriba, con los pines hacia atrás."""
    partes = [pintar(caja_de(-13.35, 13.35, 2.0, 3.45, 8 - 9.63, 8 + 9.63), '#0B0F19'),
              pintar(caja_de(-13.65, 13.65, 3.45, 5.05, 8.23 - 13.9, 8.23 + 13.9), '#1D4ED8'),
              pintar(caja_de(-5.1, 5.1, 5.05, 7.6, 19.1, 21.6), '#111827')]
    pines = []
    for x in (-3.81, -1.27, 1.27, 3.81):                                          # GND, VCC, SCL, SDA
        partes.append(pintar(barra((x, 5.05, 20.35), (x, 11.5, 20.35), 0.32, 8), '#D4AF37'))
        pines.append(en_panel((x, 11.5, 20.35)))
    return mover(juntar(partes, 'oled'), M_PANEL), pines


def buzzer_activo():
    partes = [pintar(barra((0, 2.0, -14), (0, 10.5, -14), 6.0, 32), '#111827'),
              pintar(caja_de(-4.6, -3.0, 10.5, 10.6, -12.6, -11.0), '#F8FAFC')]   # la marca +
    patas = []
    for x in (-3.8, 3.8):                                                          # + y −
        partes.append(pintar(barra((x, 10.5, -14), (x, 15.5, -14), 0.32, 8), '#D1D5DB'))
        patas.append(en_panel((x, 15.5, -14)))
    return mover(juntar(partes, 'buzzer'), M_PANEL), patas


def pantallas(dir_datos):
    """Un plano por cada imagen de la pantalla, justo detrás del vidrio (la zona que se ilumina: 21,7 × 10,85)."""
    objs = {}
    for ruta in sorted(os.listdir(dir_datos)):
        if not (ruta.startswith('oled_') and ruta.endswith('.png')):
            continue
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
        p = bpy.context.object
        p.scale = (21.7, 10.85, 1)
        p.rotation_euler = (math.radians(90), 0, 0)
        fijar(p)
        mover(p, Matrix.Translation((0, 1.95, 8)))
        mover(p, M_PANEL)
        pintar(p, mat_imagen(os.path.join(dir_datos, ruta)))
        objs['pant_' + ruta[5:-4]] = p
    return objs


def plumon():
    return juntar([pintar(barra((0, 0, 0), (0, 0, 6), 1.5, 12), '#111827'), pintar(barra((0, 0, 6), (0, 0, 120), 6, 20), '#1F2937'),
                   pintar(barra((0, 0, 100), (0, 0, 122), 6.4, 20), '#2563EB')], 'plumon')


def linea(nombre, puntos, color, r=1.1):
    return curva(nombre, [Vector((x, y, ZB + 0.35)) for x, y in puntos], r, color, recta=True)


def circulo_pts(cx, cy, radio, n=40):
    return [(cx + math.cos(2 * math.pi * i / n) * radio, cy + math.sin(2 * math.pi * i / n) * radio) for i in range(n + 1)]


def rect_pts(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def area_pts(s):
    """Área grande del lado s (−1 izquierda, +1 derecha): sale de la línea de fondo, entra 8,3 cm y vuelve."""
    x0, x1 = s * CX, s * (CX - AREA_FONDO)
    return [(x0, -AREA_LARGO / 2), (x1, -AREA_LARGO / 2), (x1, AREA_LARGO / 2), (x0, AREA_LARGO / 2)]


# ---------------- armar todo ----------------
def preparar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = {}
    obj['mesa'] = pintar(caja_de(-700, 700, -520, 560, -5, 0), '#E7D9C1')
    F = piezas_impresas()

    # La base de cartón y la cartulina verde (el origen en la orilla izquierda, para "forrarla" de izquierda a derecha)
    obj['base'] = pintar(caja_de(-BX, BX, -BY, BY, 0, ZB - 0.4), '#C8A27A')
    obj['cartulina'] = con_origen(pintar(caja_de(-BX, BX, -BY, BY, ZB - 0.4, ZB), VERDE), (-BX, 0, ZB))

    # Las líneas: primero a lápiz (gris) y después repasadas en blanco
    trazos = {'rect': rect_pts(-CX, CX, -CY, CY), 'centro': [(0, -CY), (0, CY)], 'circulo': circulo_pts(0, 0, R_CIRCULO),
              'area_r': area_pts(-1), 'area_a': area_pts(1)}
    for n, pts in trazos.items():
        obj[f'lapiz_{n}'] = linea(f'lapiz_{n}', pts, LAPIZ, 1.1)
        obj[f'linea_{n}'] = linea(f'linea_{n}', pts, BLANCO, 1.4)
    PUNTOS['trazos'] = trazos
    obj['plumon'] = plumon()

    # Las bandas: tiras de 3 cm paradas sobre la línea del borde; hueco de 10 cm en el centro de cada lado corto
    bandas = {'banda_f': (-CX - 3, CX + 3, -CY - 3, -CY), 'banda_t': (-CX - 3, CX + 3, CY, CY + 3)}
    for s, n in ((-1, 'i'), (1, 'd')):
        x0, x1 = sorted((s * CX, s * (CX + 3)))
        bandas[f'banda_{n}1'] = (x0, x1, -CY, -HUECO / 2 - 3)
        bandas[f'banda_{n}2'] = (x0, x1, HUECO / 2 + 3, CY)
    for n, (x0, x1, y0, y1) in bandas.items():
        obj[n] = pintar(caja_de(x0, x1, y0, y1, ZB, ZB + H_BANDA), '#D6B98C')
    gotas_banda = [(-CX - 1.5, -110), (-CX - 1.5, 110), (CX + 1.5, -110), (CX + 1.5, 110), (-150, -CY - 1.5), (150, -CY - 1.5),
                   (-150, CY + 1.5), (150, CY + 1.5)]
    for i, (x, y) in enumerate(gotas_banda):
        c = (x, y, ZB + 1.5)
        obj[f'gota_banda_{i}'] = gota_silicona(c, 4)        # la gota ya tiene su origen en el centro

    # Las porterías (futbol_stl.py), con su sensor, su LED de obstáculo y su tornillo azul
    for lado, color in (('r', ROJO_P), ('a', AZUL_P)):
        p = fijar(F['porteria']())
        obj[f'port_{lado}'] = con_origen(pintar(mover(p, M_PORT[lado]), color), en_porteria(lado, (0, 0, 0)))
        cuerpo, led, tornillo, pines, p_led, p_torn = sensor_fc51(lado, mat_propio(f'led_{lado}', '#14532D'))
        obj[f'sens_{lado}'], obj[f'led_{lado}'], obj[f'torn_{lado}'] = cuerpo, led, tornillo
        PUNTOS[f'pines_{lado}'], PUNTOS[f'led_{lado}'], PUNTOS[f'torn_{lado}'] = pines, p_led, p_torn
        PUNTOS[f'ventana_{lado}'] = en_porteria(lado, (0, 38.5, 25))
        PUNTOS[f'pie_{lado}'] = en_porteria(lado, (0, 60, 18.4))
        PUNTOS[f'adentro_{lado}'] = en_porteria(lado, (0, 18.5, 3 + R_PELOTA))
        PUNTOS[f'boca_{lado}'] = en_porteria(lado, (0, 0, 30))
        g = en_porteria(lado, (-4.5, 66, 20.3))
        obj[f'gota_sens_{lado}'] = gota_silicona(g, 2.6)
        for i, x in enumerate((-30, 30)):
            c = en_porteria(lado, (x, 20, 3.2))
            obj[f'gota_port_{lado}{i}'] = gota_silicona(c, 3.5)

    # La pelota de ping pong (4 cm)
    obj['pelota'] = pintar(bola(R_PELOTA, (0, 0, ZB + R_PELOTA), segmentos=32), '#FB923C')

    # El soporte del marcador (futbol_stl.py), la pantalla con sus imágenes y el buzzer, con su cinta doble cara
    s = fijar(F['soporte_marcador']())
    obj['soporte'] = con_origen(pintar(mover(s, Matrix.Translation(SOP)), '#E2E8F0'), SOP)
    oled, PUNTOS['oled_pines'] = pantalla_oled()
    obj['oled'] = con_origen(oled, en_panel((0, 4, 8)))
    for n, o in pantallas(DATOS).items():
        obj[n] = o
    bz, PUNTOS['buzzer_patas'] = buzzer_activo()
    obj['buzzer'] = con_origen(bz, en_panel((0, 6, -14)))
    PUNTOS['buzzer'] = en_panel((0, -2, -14))
    PUNTOS['pantalla'] = en_panel((0, -2, 8))
    PUNTOS['ventana_sop'] = en_panel((0, -2, 16))
    obj['cinta_oled'] = mover(juntar([pintar(caja_de(-12, -6, 2.05, 3.4, 18.2, 22.5), mat_alfa('#94A3B8', 0.6)),
                                      pintar(caja_de(6, 12, 2.05, 3.4, 18.2, 22.5), mat_alfa('#94A3B8', 0.6))], 'cinta_oled'), M_PANEL)

    # Afuera, detrás del soporte: el Arduino y la protoboard del diagrama
    B = Nodo(DATOS, -150.0, 410.0)
    NODO.append(B)
    obj['arduino'] = B.arduino()
    obj['protoboard'] = B.protoboard()
    x, y, w, h = B.c['ard']['caja']
    ub = B.W((x - 1, y + 15.5), Z_ARD + 5.5)
    ua = ub + Vector((-14, 0, 0))
    obj['usb'] = pintar(barra(ub, ua, 6.5, 4), '#374151')
    # El cable USB pasa por encima de los cables de los sensores (que van por la mesa) y sale hacia atrás
    obj['usb_cable'] = curva('usb_cable', [ua, ua + Vector((-6, 2, -1)), Vector((-125, ub.y + 12, 9)), Vector((-160, 385, 3)),
                                           Vector((-240, 540, 3))], 2.2, '#374151')
    PUNTOS['on'] = B.W((x + 66, y + 33), Z_ARD + 2)

    # Botón de inicio sobre la canaleta (patas en E6, F6, E8 y F8)
    c = (B.hoyo('E6') + B.hoyo('F8')) / 2
    obj['boton'] = juntar([pintar(caja(6.2, 6.2, 3.4, c.x, c.y, Z_BB + 1.7), '#111827')] +
                          [pintar(barra((p.x, p.y, Z_BB - 1), (p.x, p.y, Z_BB + 0.5), 0.4, 6), '#D1D5DB')
                           for p in (B.hoyo('E6'), B.hoyo('F6'), B.hoyo('E8'), B.hoyo('F8'))], 'boton')
    obj['boton_tapa'] = con_origen(pintar(cil(1.75, Z_BB + 3.4, Z_BB + 5.2, c.x, c.y, 24), '#7C2D12'), (c.x, c.y, Z_BB + 3.4))
    PUNTOS['boton'] = c + Vector((0, 0, 6))

    # ---- los cables ----
    for k, o in B.cables([0, 1, 2, 3, 10, 11]).items():
        obj[k] = o
    cs = B.c['cables_mm']
    # Pasos 2 y 3: los sensores (OUT, GND y VCC) por el borde de la base, sobre la mesa, hasta la protoboard
    for lado, s, ks in (('r', -1, (4, 5, 6)), ('a', 1, (7, 8, 9))):
        for i, k in enumerate(ks):
            a = PUNTOS[f'pines_{lado}'][i]
            b = B.punta(k)
            d = i * 2.4
            x_borde = s * (BX + 6 + d)
            x_sube = s * (125 + d)
            y_atras = 366 + d
            por = [a + Vector((s * 12, 0, 0)), Vector((s * 362, a.y, 8)), Vector((s * 352, 40 + d, 1.6)), Vector((x_borde, 72 + d, 1.6)),
                   Vector((x_borde, 196, 1.6)), Vector((s * 290, BY + 6 + d, 1.6)), Vector((x_sube + s * 10, BY + 6 + d, 1.6)),
                   Vector((x_sube, BY + 16 + d, 1.6)), Vector((x_sube, y_atras - 10, 1.6)), Vector((x_sube - s * 10, y_atras, 3)),
                   Vector((b.x, y_atras, 6)), Vector((b.x, b.y + 10, 20))]
            for n, o in tendido(f'cable_{k:02d}', a, b, por, COLOR_3D[cs[k]['color']]).items():
                obj[n] = o
        # La cinta con el nombre de la portería, en los tres cables junto al sensor; tiras de cinta por el borde
        e = PUNTOS[f'pines_{lado}'][1] + Vector((s * 20, 0, 0))
        obj[f'etq_{lado}'] = pintar(caja(4, 12, 4, e.x, e.y, e.z), ROJO_P if lado == 'r' else AZUL_P)
        PUNTOS[f'etq_{lado}'] = e
        tiras = [(s * (BX + 8), 130, 0), (s * (BX + 8), 190, 0), (s * 230, BY + 8, 90), (s * 170, BY + 8, 90)]
        for j, (tx, ty, giro) in enumerate(tiras):
            w, h = (22, 14) if giro else (14, 22)
            obj[f'cinta_{lado}{j}'] = pintar(caja(w, h, 0.5, tx, ty, 2.6), mat_alfa('#CBD5E1', 0.75))
    # Paso 5: el buzzer (+ → D5 y − → fila − de arriba), por encima del Arduino
    for i, k in enumerate((12, 13)):
        a = PUNTOS['buzzer_patas'][i]
        b = B.punta(k)
        por = [a + Vector((0, 12, 0)), Vector((a.x, 285, 30 + i * 2)), Vector((b.x, b.y - 20, 30 + i * 2)), Vector((b.x, b.y, 28))]
        for n, o in tendido(f'cable_{k:02d}', a, b, por, COLOR_3D[cs[k]['color']]).items():
            obj[n] = o
    # Paso 6: la pantalla (GND y VCC a las filas de abajo, SCL → A5 y SDA → A4)
    for k, i in ((14, 0), (15, 1), (16, 2), (17, 3)):
        a = PUNTOS['oled_pines'][i]
        b = B.punta(k)
        por = [a + Vector((0, 12, 0)), Vector((a.x, a.y + 22, a.z - 4)), Vector(((a.x + b.x) / 2, b.y - 12, 24 + i * 1.5)),
               Vector((b.x, b.y - 2, 24))]
        for n, o in tendido(f'cable_{k:02d}', a, b, por, COLOR_3D[cs[k]['color']]).items():
            obj[n] = o

    # Herramientas
    obj['pistola'] = pistola_silicona()
    obj['destornillador'] = destornillador()
    guardar_casa(obj)
    return obj


# ---------------- grupos ----------------
def grupos(obj):
    g = {}
    pref = lambda *ps: [k for k in obj if k.startswith(ps)]
    g['lineas'] = pref('linea_')
    g['lapiz'] = pref('lapiz_')
    g['bandas'] = pref('banda_')
    g['cancha'] = ['base', 'cartulina'] + g['lineas'] + g['bandas']
    g['porterias'] = ['port_r', 'port_a']
    g['sensores'] = ['sens_r', 'led_r', 'torn_r', 'sens_a', 'led_a', 'torn_a', 'gota_sens_r', 'gota_sens_a']
    g['marcador'] = ['soporte', 'oled', 'buzzer', 'cinta_oled', 'pant_apagada']
    g['placas'] = ['arduino', 'protoboard']
    g['paso1'] = pref('cable_00', 'cable_01', 'cable_02', 'cable_03')
    g['paso2'] = pref('cable_04', 'cable_05', 'cable_06', 'cinta_r') + ['etq_r']
    g['paso3'] = pref('cable_07', 'cable_08', 'cable_09', 'cinta_a') + ['etq_a']
    g['paso4'] = pref('cable_10', 'cable_11') + ['boton', 'boton_tapa']
    g['paso5'] = pref('cable_12', 'cable_13')
    g['paso6'] = pref('cable_14', 'cable_15', 'cable_16', 'cable_17')
    g['circuito'] = g['placas'] + sum((g[f'paso{i}'] for i in range(1, 7)), [])
    g['p1'] = ['mesa'] + g['cancha'] + g['porterias'] + pref('gota_banda', 'gota_port') + ['soporte']
    g['todo'] = g['p1'] + g['sensores'] + g['marcador'] + g['circuito'] + ['pelota']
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


def led_sensor(lado, valores, efectos):
    """valores: [(cuadro, prendido)]. El LED verde del sensor (detecta = prendido), con su brillo en el video."""
    color_led(f'led_{lado}', [(f, '#4ADE80' if on else '#14532D') for f, on in valores])
    valores = sorted(valores) + [(100000, False)]
    for (f0, on), (f1, _) in zip(valores, valores[1:]):
        if on:
            for f in range(f0, min(f1, 3000)):
                efectos.setdefault(f, {})['led'] = True


def mostrar(obj, estados):
    """La pantalla: [(cuadro, imagen)] (imagen: 'apagada', '0_0_120', 'gol_ROJO'…)."""
    planos_ = [k for k in obj if k.startswith('pant_')]
    for k in planos_:
        o = obj[k]
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=1)
    for f, n in sorted(estados):
        for k in planos_:
            o = obj[k]
            o.hide_render = k != 'pant_' + n
            o.keyframe_insert('hide_render', frame=f)


def presionar(obj, f, dur=8):
    t = obj['boton_tapa']
    casa = Vector(t['casa'])
    llaves(t, 'location', [(f - 3, casa), (f, casa - Vector((0, 0, 1.2))), (f + dur, casa - Vector((0, 0, 1.2))), (f + dur + 3, casa)])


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


def trazar(obj, nombre, f0, f1, lapiz=True):
    """Una línea que se va dibujando con el plumón encima."""
    o = obj[nombre]
    o.hide_render = False
    crecer(o, f0, f1)
    if lapiz:
        recorrer(obj['plumon'], [(x, y, ZB + 0.4) for x, y in PUNTOS['trazos'][nombre.split('_', 1)[1]]], f0, f1)


def crecer_hasta(o, f0, f1, desde, hasta):
    o.data.bevel_factor_end = desde
    o.data.keyframe_insert('bevel_factor_end', frame=f0)
    o.data.bevel_factor_end = hasta
    o.data.keyframe_insert('bevel_factor_end', frame=f1)


def rodar(o, puntos, f0, f1):
    """La pelota rodando por puntos (x, y) sobre la cancha (o z dado)."""
    pts = [Vector((p[0], p[1], p[2] if len(p) > 2 else ZB + R_PELOTA)) for p in puntos]
    recorrer(o, pts, f0, f1)


def bips(efectos, tramos):
    for f0, f1 in tramos:
        for f in range(f0, f1):
            efectos.setdefault(f, {})['bip'] = True


# ---------------- tomas ----------------
def toma(nombre, obj, cam):
    reiniciar(obj, cam)
    color_led('led_r', [(1, '#14532D')])
    color_led('led_a', [(1, '#14532D')])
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
            o = obj[n]
            o.hide_render = False
            o.location = Vector(o['casa']) + Vector(d)

    def puntas(ks):
        """Los cables macho–hembra ya puestos en su pieza, que todavía no llegan a la protoboard."""
        for k in ks:
            n = f'cable_{k:02d}'
            ver(n, n + '_p0')
            obj[n + '_p1'].hide_render = True
            f = 0.07 if k < 10 else 0.1
            crecer_hasta(obj[n], 1, 2, f, f)

    etiquetas, efectos, pl = {}, {}, []
    E = lambda texto, punto, f0=1, f1=99999: etiquetas.__setitem__(texto, (tuple(punto), f0, f1))
    lejos = Vector((-900, -100, 700))       # donde descansan las herramientas: fuera de cuadro
    seg = 8
    vista_cancha = (0, -700, 560)

    # ---------------- Parte 1: la cancha ----------------
    if nombre == 'piezas':
        seg = 10
        ver('mesa')
        d_r, d_a = Vector((122, 40, -ZB)), Vector((-122, 40, -ZB))
        mover_a(['port_r'], d_r); mover_a(['port_a'], d_a)
        mover_a(['sens_r', 'led_r', 'torn_r'], (250, -150, -ZB - 18.4))
        mover_a(['sens_a', 'led_a', 'torn_a'], (-250, -150, -ZB - 18.4))
        mover_a(['soporte'], (0, -200, 0))
        mover_a(['oled'], (-60, -340, -20))
        mover_a(['buzzer'], (70, -330, 6))
        mover_a(['pelota'], (0, -90, -ZB))
        pl = [(1, 150, (0, -430, 290), (0, -25, 15), (30, -415, 275), (0, -30, 15), 32),
              (151, 300, (0, -360, 180), (0, -120, 10), (-30, -350, 170), (0, -120, 10), 38)]
        E('Portería', Vector(obj['port_r']['casa']) + d_r + Vector((-20, 0, 52)), 20, 300)
        E('Portería ', Vector(obj['port_a']['casa']) + d_a + Vector((20, 0, 52)), 30, 300)
        E('Soporte del marcador', SOP + Vector((0, -200, 50)), 45, 300)
        E('Pelota', (0, -90, 40), 60, 300)
        E('Sensor infrarrojo', PUNTOS['pines_r'][1] + Vector((250, -150, -ZB - 18.4)), 160, 300)
        E('Pantalla OLED', PUNTOS['pantalla'] + Vector((-60, -340, -12)), 180, 300)
        E('Buzzer', PUNTOS['buzzer'] + Vector((70, -330, 10)), 200, 300)
    elif nombre == 'prueba_sensor':
        seg = 9
        ver('mesa')
        d = Vector((CX, 0, -ZB))
        mover_a(['port_r'], d)
        for n in ('sens_r', 'led_r', 'torn_r'):
            o = obj[n]
            o.hide_render = False
            tramo(o, [d + Vector((-45, 0, 40)), d + Vector((-45, 0, 40)), d + Vector((-12, 0, 0)), d], 1, 140)
        pl = [(1, 150, (-230, -170, 140), (-55, 0, 20), (-215, -180, 130), (-55, 0, 20), 40),
              (151, 270, (95, -50, 45), (-38, 0, 23), (88, -56, 43), (-38, 0, 23), 48)]
        E('El sensor, acostado en el pie', PUNTOS['pie_r'] + d + Vector((0, 0, 8)), 50, 150)
        E('Todavía sin pegar', PUNTOS['pines_r'][1] + d + Vector((0, 0, 4)), 100, 150)
        E('Los ojitos se asoman por la ventana', PUNTOS['ventana_r'] + d, 170, 270)
    elif nombre == 'prueba_pelota':
        seg = 6
        ver('mesa')
        d = Vector((CX, 0, -ZB))
        mover_a(['port_r', 'sens_r', 'led_r', 'torn_r'], d)
        obj['pelota'].hide_render = False
        dentro = PUNTOS['adentro_r'] + d
        rodar(obj['pelota'], [(140, -40, R_PELOTA), (60, -12, R_PELOTA), (dentro.x, dentro.y, dentro.z)], 20, 110)
        pl = [(1, 180, (170, -190, 120), (-10, 0, 25), (160, -200, 115), (-15, 0, 25), 38)]
        E('La pelota entra entre los postes', PUNTOS['boca_r'] + d + Vector((0, 0, 14)), 70)
    elif nombre == 'prueba_marcador':
        seg = 10
        ver('mesa')
        d = -SOP
        mover_a(['soporte'], d)
        for n, desde in (('oled', (0, 70, 20)), ('pant_apagada', (0, 70, 20)), ('buzzer', (0, 70, -10))):
            o = obj[n]
            o.hide_render = False
            t0 = 20 if n != 'buzzer' else 90
            tramo(o, [d + Vector(desde), d + Vector(desde), d], t0, t0 + 60)
        pl = [(1, 170, (140, 190, 130), (0, 10, 25), (125, 200, 125), (0, 10, 25), 36),
              (171, 300, (70, -190, 80), (0, -5, 30), (55, -200, 78), (0, -5, 30), 40)]
        E('La pantalla, por detrás de la ventana', PUNTOS['pantalla'] + d + Vector((0, 8, 12)), 60, 170)
        E('El buzzer, detrás de su agujero', PUNTOS['buzzer'] + d + Vector((0, 10, 0)), 130, 170)
        E('El vidrio tapa la ventana', PUNTOS['pantalla'] + d, 190, 300)
        E('El buzzer entra justo', PUNTOS['buzzer'] + d, 230, 300)
    elif nombre == 'base':
        seg = 7
        ver('mesa', 'base', 'cartulina')
        tramo(obj['base'], [(0, 0, 80), (0, 0, 80), (0, 0, 0)], 1, 60)
        llaves(obj['cartulina'], 'scale', [(1, (0.002, 1, 1)), (90, (0.002, 1, 1)), (170, (1, 1, 1))])
        pl = [(1, 210, (0, -720, 560), (0, 0, 0), (-40, -700, 540), (0, 0, 0), 32)]
        E('Base de 60 × 40 cm', (0, -BY, ZB), 40, 210)
        E('Cartulina verde, sin burbujas', (60, 40, ZB), 150, 210)
    elif nombre == 'lineas':
        seg = 14
        ver('mesa', 'base', 'cartulina', 'plumon')
        trazar(obj, 'lapiz_rect', 30, 170)
        trazar(obj, 'lapiz_centro', 190, 230)
        trazar(obj, 'lapiz_circulo', 260, 360)
        recorrer(obj['plumon'], [lejos, (-CX, -CY, ZB + 0.4)], 1, 29)
        llaves(obj['plumon'], 'location', [(375, Vector((0, R_CIRCULO, ZB + 0.4))), (410, lejos)])
        obj['plumon'].rotation_euler = (math.radians(-18), 0, 0)
        pl = [(1, 250, (0, -640, 600), (0, 0, 0), (0, -620, 580), (0, 0, 0), 30),
              (251, 420, (70, -340, 390), (0, 0, 0), (50, -330, 380), (0, 0, 0), 32)]
        E('52,5 × 34 cm', (0, -CY, ZB), 120, 250)
        E('Sobran 3,75 cm a cada lado del largo', (-CX - 18, -60, ZB), 140, 250)
        E('y 3 cm a cada lado del ancho', (120, -CY - 15, ZB), 160, 250)
        E('Línea central', (0, CY - 30, ZB), 210, 260)
        E('Círculo central: el radio de su tabla', (R_CIRCULO * 0.7, -R_CIRCULO * 0.7, ZB), 330)
    elif nombre == 'areas':
        seg = 11
        ver('mesa', 'base', 'cartulina', 'plumon', 'lapiz_rect', 'lapiz_centro', 'lapiz_circulo')
        recorrer(obj['plumon'], [lejos, (-CX, -AREA_LARGO / 2, ZB + 0.4)], 1, 19)
        trazar(obj, 'lapiz_area_r', 20, 100)
        recorrer(obj['plumon'], [(-CX, AREA_LARGO / 2, ZB + 0.4), (CX, -AREA_LARGO / 2, ZB + 60), (CX, -AREA_LARGO / 2, ZB + 0.4)], 101, 125)
        trazar(obj, 'lapiz_area_a', 126, 200)
        llaves(obj['plumon'], 'location', [(201, Vector((CX, AREA_LARGO / 2, ZB + 0.4))), (230, lejos)])
        obj['plumon'].rotation_euler = (math.radians(-18), 0, 0)
        for n in G['lineas']:
            o = obj[n]
            o.hide_render = False
            crecer(o, 235 + 6 * G['lineas'].index(n), 290 + 6 * G['lineas'].index(n))
        pl = [(1, 110, (-330, -330, 300), (-215, 0, 0), (-320, -320, 290), (-215, 0, 0), 34),
              (111, 220, (330, -330, 300), (215, 0, 0), (320, -320, 290), (215, 0, 0), 34),
              (221, 330, (0, -640, 600), (0, 0, 0), (0, -620, 580), (0, 0, 0), 30)]
        E('Largo del área: a lo ancho', (-CX + AREA_FONDO, 0, ZB), 50, 110)
        E('Fondo del área: hacia adentro', (-CX + AREA_FONDO / 2, -AREA_LARGO / 2, ZB), 70, 110)
        E('Centrada en su lado', (CX - AREA_FONDO, 0, ZB), 160, 220)
        E('Repasen con marcador o cinta blanca', (0, -CY, ZB), 250)
    elif nombre == 'bandas':
        seg = 12
        ver('mesa', 'base', 'cartulina', 'lineas', 'bandas', 'pistola')
        for i, n in enumerate(G['bandas']):
            tramo(obj[n], [(0, 0, 90), (0, 0, 90), (0, 0, 0)], 1, 40 + i * 15)
        gotas = [obj[f'gota_banda_{i}'] for i in range(8)]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        poner_gotas(obj['pistola'], gotas[:2], 170, 40, lejos)
        pl = [(1, 140, (0, -700, 560), (0, 0, 0), (-20, -690, 540), (0, 0, 0), 30),
              (141, 360, (-110, -70, 140), (-CX, 0, 12), (-105, -80, 135), (-CX, 0, 12), 36)]
        E('Tiras de 3 cm, paradas sobre la línea', (0, -CY - 1.5, ZB + H_BANDA), 60, 140)
        E('Hueco de 10 cm', (-CX, 0, ZB + 15), 150, 360)
        E('Pegamento caliente', (-CX - 1.5, -110, ZB + 8), 190, 300)
    elif nombre == 'porterias':
        seg = 12
        ver('mesa', 'base', 'cartulina', 'lineas', 'bandas', 'pistola')
        for k, (lado, s) in enumerate((('r', -1), ('a', 1))):
            o = obj[f'port_{lado}']
            o.hide_render = False
            tramo(o, [(s * 120, 0, 60), (s * 120, 0, 60), (s * 8, 0, 8), (0, 0, 0)], 1 + k * 30, 110 + k * 30)
        gotas = [obj[f'gota_port_r{i}'] for i in range(2)]
        for g in gotas:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        obj['port_r'].hide_render = False
        poner_gotas(obj['pistola'], gotas, 160, 40, lejos)
        pl = [(1, 260, (-90, -330, 220), (-282, 0, 20), (-100, -320, 210), (-282, 0, 20), 36),
              (261, 360, (0, -700, 520), (0, 0, 0), (0, -690, 500), (0, 0, 0), 30)]
        E('La boca, en el hueco', PUNTOS['boca_r'] + Vector((0, -40, 0)), 40, 160)
        E('La ventana mira a la cancha', PUNTOS['ventana_r'], 80, 160)
        E('El fondo, hacia afuera', en_porteria('r', (48, 40, 50)), 120, 160)
        E('Un punto de pegamento', Vector(obj['gota_port_r0']['casa']), 180, 260)
    elif nombre == 'pie':
        seg = 7
        ver('p1')
        pl = [(1, 210, (-500, -190, 150), (-318, 0, 12), (-490, -210, 140), (-318, 0, 12), 40)]
        E('El pie del sensor, por fuera de la base', PUNTOS['pie_r'], 30)
        E('Aquí se acuesta el sensor (Parte 2)', PUNTOS['pie_r'] + Vector((-8, 0, 18)), 110)
    elif nombre == 'soporte':
        seg = 7
        ver('p1')
        tramo(obj['soporte'], [(-120, -140, 90), (-120, -140, 90), (0, 0, 0)], 1, 80)
        pl = [(1, 210, (160, -40, 210), (0, 225, 20), (145, -50, 200), (0, 230, 20), 36)]
        E('Soporte del marcador, junto a la cancha', SOP + Vector((0, 0, 52)), 70, 140)
        E('Mirando hacia los jugadores', PUNTOS['ventana_sop'], 140)
    elif nombre == 'final1':
        seg = 8
        ver('p1')
        orbita(cam, 1, 240, Vector((0, 20, 0)), 780, 520, 115, 65, 30, hacia=(0, 30, 0))
        E('Portería roja', PUNTOS['boca_r'] + Vector((-20, 0, 25)), 20)
        E('Portería azul', PUNTOS['boca_a'] + Vector((20, 0, 25)), 40)
        E('Soporte del marcador', SOP + Vector((0, 0, 52)), 60)

    # ---------------- Parte 2: el marcador ----------------
    elif nombre == 'sensor_montar':
        seg = 16
        ver('p1', 'pistola')
        for n in ('sens_r', 'led_r', 'torn_r'):
            o = obj[n]
            o.hide_render = False
            tramo(o, [(-40, 0, 50), (-40, 0, 50), (-16, 0, 0), (-16, 0, 0), (0, 0, 0)], 1, 130)
        g = obj['gota_sens_r']
        g.hide_render = False
        g.scale = (0.01, 0.01, 0.01)
        poner_gotas(obj['pistola'], [g], 150, 45, lejos)
        for k in (4, 5, 6):
            c = obj[f'cable_{k:02d}']
            c.hide_render = False
            crecer_hasta(c, 250, 320, 0.0, 0.07)
            aparece(obj[f'cable_{k:02d}_p0'], 250 + (k - 4) * 15)
        aparece(obj['etq_r'], 370)
        pl = [(1, 140, (-440, -170, 150), (-322, 0, 24), (-430, -175, 145), (-322, 0, 24), 42),
              (141, 250, (-400, -110, 140), (-325, 0, 22), (-395, -115, 138), (-325, 0, 22), 46),
              (251, 480, (-470, -140, 120), (-352, 0, 20), (-465, -150, 115), (-352, 0, 20), 42)]
        E('Ojitos hacia la ventana', PUNTOS['ventana_r'] + Vector((-6, 0, -2)), 40, 140)
        E('Hasta el tope', en_porteria('r', (0, 46, 20)), 100, 140)
        E('Una gota en la placa', Vector(g['casa']), 190, 250)
        E('No en los ojitos ni en el tornillo azul', PUNTOS['torn_r'], 205, 250)
        E('La punta hembra en el sensor', PUNTOS['pines_r'][1], 280, 360)
        E('Cinta: "rojo"', PUNTOS['etq_r'], 380)
    elif nombre == 'sensor_azul':
        seg = 7
        ver('p1', 'sens_a', 'led_a', 'torn_a', 'gota_sens_a', 'etq_a')
        for k in (7, 8, 9):
            ver(f'cable_{k:02d}', f'cable_{k:02d}_p0')
            crecer_hasta(obj[f'cable_{k:02d}'], 1, 2, 0.07, 0.07)
        pl = [(1, 210, (450, -170, 150), (330, 0, 24), (440, -180, 145), (330, 0, 24), 40)]
        E('La portería azul, igual', PUNTOS['ventana_a'] + Vector((0, 0, 22)), 20)
        E('Cinta: "azul"', PUNTOS['etq_a'], 80)
    elif nombre == 'marcador_montar':
        seg = 13
        ver('p1')
        for n, desde, t0 in (('oled', (0, 70, 25), 10), ('pant_apagada', (0, 70, 25), 10), ('buzzer', (0, 70, -10), 110)):
            o = obj[n]
            o.hide_render = False
            tramo(o, [desde, desde, (0, 0, 0)], t0, t0 + 60)
        aparece(obj['cinta_oled'], 80)
        for i, k in enumerate((17, 16, 15, 14, 12, 13)):
            c = obj[f'cable_{k:02d}']
            c.hide_render = False
            crecer_hasta(c, 200 + i * 12, 250 + i * 12, 0.0, 0.1)
            aparece(obj[f'cable_{k:02d}_p0'], 200 + i * 12)
        pl = [(1, 190, (140, 420, 150), (0, 250, 30), (125, 410, 145), (0, 250, 30), 38),
              (191, 390, (150, 385, 130), (0, 258, 24), (140, 380, 126), (0, 258, 24), 40)]
        E('La pantalla, detrás de la ventana', PUNTOS['pantalla'] + Vector((0, 10, 6)), 50, 190)
        E('Cinta doble cara, solo en la placa', en_panel((-9, 3, 20)), 90, 190)
        E('El buzzer, detrás de su agujero', PUNTOS['buzzer'] + Vector((0, 12, 0)), 140, 190)
        E('La punta hembra en cada pin', PUNTOS['oled_pines'][1], 230, 390)
        E('Marquen la pata +', PUNTOS['buzzer_patas'][0], 300, 390)
    elif nombre == 'paso1':
        seg = 8
        ver('p1', 'marcador', 'sensores', 'placas', 'etq_r', 'etq_a')
        puntas((4, 5, 6, 7, 8, 9, 12, 13, 14, 15, 16, 17))
        for n in G['placas']:
            tramo(obj[n], [(0, 60, 60), (0, 60, 60), (0, 0, 0)], 1, 50)
        for i, n in enumerate([k for k in G['paso1'] if not k.endswith(('_p0', '_p1'))]):
            o = obj[n]
            o.hide_render = False
            crecer(o, 70 + i * 35, 100 + i * 35)
            for j in (0, 1):
                aparece(obj[f'{n}_p{j}'], 70 + i * 35 + j * 30)
        pl = [(1, 240, (20, 185, 235), (0, 322, 8), (35, 190, 228), (5, 322, 8), 36)]
        E('Arduino y protoboard, detrás del marcador', B.W((100, 85), 14), 20, 80)
        E('5V y GND a las filas de abajo', B.W((140, 112), 20), 90, 240)
        E('Las filas de abajo con las de arriba', B.W((231, 84), 20), 150, 240)
    elif nombre in ('paso2', 'paso3'):
        lado, s, ks, pin_out = ('r', -1, (4, 5, 6), 'D4') if nombre == 'paso2' else ('a', 1, (7, 8, 9), 'D3')
        seg = 14
        ver('p1', 'marcador', 'sensores', 'placas', 'paso1', f'etq_{lado}')
        if lado == 'a':
            ver('paso2')
        puntas(((7, 8, 9) if lado == 'r' else ()) + (12, 13, 14, 15, 16, 17))
        for i, k in enumerate(ks):
            n = f'cable_{k:02d}'
            ver(n, n + '_p0')
            crecer_hasta(obj[n], 20 + i * 6, 300 + i * 6, 0.07, 1.0)
            aparece(obj[n + '_p1'], 300 + i * 6)
        for j in range(4):
            aparece(obj[f'cinta_{lado}{j}'], (95, 140, 205, 225)[j])
        pl = [(1, 150, (s * 560, -150, 330), (s * 320, 90, 0), (s * 550, -130, 320), (s * 320, 110, 0), 32),
              (151, 280, (s * 300, 40, 330), (s * 190, 270, 0), (s * 270, 60, 320), (s * 140, 300, 0), 32),
              (281, 420, (s * 10 + 40, 170, 250), (10, 335, 10), (s * 10 + 50, 180, 240), (10, 335, 10), 38)]
        E('Por el borde de la base', (s * (BX + 8), 100, 4), 40, 150)
        E('Con cinta', (s * (BX + 8), 130, 4), 100, 150)
        E('Por detrás, hasta la protoboard', (s * 180, BY + 8, 4), 170, 280)
        E(f'OUT → {pin_out}', B.punta(ks[0]) + Vector((0, 0, 4)), 300)
        E('GND → fila −', B.punta(ks[1]) + Vector((0, 0, 4)), 320, 365)
        E('VCC → fila +', B.punta(ks[2]) + Vector((0, 0, 4)), 365)
    elif nombre == 'paso4':
        seg = 7
        ver('todo')
        ocultar('pelota')
        ocultar('paso4', 'paso5', 'paso6')
        puntas((12, 13, 14, 15, 16, 17))
        ver('boton', 'boton_tapa')
        tramo(obj['boton'], [(0, 0, 30), (0, 0, 30), (0, 0, 0)], 1, 40)
        tramo(obj['boton_tapa'], [(0, 0, 30), (0, 0, 30), (0, 0, 0)], 1, 40)
        for i, n in enumerate(('cable_10', 'cable_11')):
            ver(n)
            crecer(obj[n], 60 + i * 50, 100 + i * 50)
            aparece(obj[n + '_p0'], 60 + i * 50)
            aparece(obj[n + '_p1'], 100 + i * 50)
        pl = [(1, 210, (90, 200, 230), (30, 325, 10), (100, 205, 222), (35, 325, 10), 40)]
        E('Botón sobre la canaleta: E6, F6, E8 y F8', PUNTOS['boton'], 30, 210)
        E('D2 → A6', B.punta(10) + Vector((0, 0, 4)), 100)
        E('J8 → fila −', B.punta(11, 0) + Vector((0, 0, 4)), 150)
    elif nombre in ('paso5', 'paso6'):
        seg = 7 if nombre == 'paso5' else 9
        ver('todo')
        ocultar('pelota')
        nuevos = (12, 13) if nombre == 'paso5' else (14, 15, 16, 17)
        if nombre == 'paso5':
            ocultar('paso6')
            puntas((14, 15, 16, 17))
        for i, k in enumerate(nuevos):
            n = f'cable_{k:02d}'
            obj[n + '_p1'].hide_render = True
            crecer_hasta(obj[n], 20 + i * 30, 90 + i * 30, 0.1, 1.0)
            aparece(obj[n + '_p1'], 90 + i * 30)
        if nombre == 'paso5':
            pl = [(1, 210, (150, 160, 200), (-5, 300, 20), (160, 165, 195), (0, 305, 20), 36)]
            E('+ → D5', B.punta(12) + Vector((0, 0, 4)), 90); E('− → fila − de arriba', B.punta(13) + Vector((0, 0, 4)), 125)
        else:
            pl = [(1, 270, (120, 170, 190), (0, 285, 20), (130, 175, 185), (5, 290, 20), 38)]
            E('GND → fila − de abajo', B.punta(14) + Vector((0, 0, 4)), 75, 125); E('VCC → fila + de abajo', B.punta(15) + Vector((0, 0, 4)), 125)
            E('SCL → A5', B.punta(16) + Vector((0, 0, 4)), 155, 195); E('SDA → A4', B.punta(17) + Vector((0, 0, 4)), 195)
    elif nombre == 'final2':
        seg = 9
        ver('todo')
        ocultar('pelota')
        orbita(cam, 1, 270, Vector((0, 80, 0)), 820, 560, 120, 60, 30, hacia=(0, 90, 0))
        E('Sensores en las porterías', PUNTOS['pie_r'] + Vector((0, 0, 20)), 30)
        E('Cables por el borde', (BX + 8, 150, 4), 70)
        E('Pantalla y buzzer en el soporte', SOP + Vector((0, 0, 52)), 110)

    # ---------------- Parte 3: los programas y las pruebas ----------------
    elif nombre == 'usb':
        seg = 6
        ver('todo', 'usb', 'usb_cable')
        ocultar('pelota')
        tramo(obj['usb'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 1, 50)
        tramo(obj['usb_cable'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 1, 50)
        mostrar(obj, [(1, 'apagada')])
        pl = [(1, 180, (-300, 190, 200), (-100, 330, 10), (-290, 195, 195), (-95, 330, 10), 38)]
        E('USB a la computadora', obj['usb']['casa'], 30)
        E('Se enciende la luz ON', PUNTOS['on'], 80)
    elif nombre == 'calibrar':
        seg = 22
        ver('todo', 'usb', 'usb_cable', 'destornillador')
        mostrar(obj, [(1, '0_0_120')])
        t = PUNTOS['torn_r']
        dz = obj['destornillador']
        recorrer(dz, [t + Vector((-60, -40, 140)), t + Vector((0, 0, 12)), t], 1, 50)
        llaves(dz, 'location', [(600, Vector(t)), (640, t + Vector((-60, -40, 140)))])
        giro = [(50, 0), (130, 200), (220, 200), (250, 155), (270, 155), (290, 110), (600, 110)]
        for f, a in giro:
            for o in (obj['torn_r'], dz):
                o.rotation_euler = (0, 0, math.radians(a))
                o.keyframe_insert('rotation_euler', frame=f)
        led_sensor('r', [(1, True), (120, False), (292, True), (372, False), (520, True)], efectos)
        p = obj['pelota']
        p.hide_render = False
        dentro = PUNTOS['adentro_r']
        rodar(p, [(-150, -90), (-200, -30), (dentro.x, dentro.y, dentro.z)], 150, 215)
        rodar(p, [(dentro.x, dentro.y, dentro.z), (-215, -20), (-205, -90)], 345, 380)
        rodar(p, [(-205, -90), (-212, 0), (-212, 90)], 390, 460)
        rodar(p, [(-212, 90), (-200, 20), (dentro.x, dentro.y, dentro.z)], 470, 515)
        pl = [(1, 140, (-420, -150, 140), (-322, 0, 26), (-415, -155, 138), (-322, 0, 26), 46),
              (141, 660, (-240, -250, 280), (-288, 0, 15), (-230, -255, 275), (-288, 0, 15), 34)]
        E('Tornillo azul', t, 20, 60)
        E('A la izquierda: sin pelota, el LED se apaga', PUNTOS['led_r'], 70, 140)
        E('Pelota adentro', PUNTOS['boca_r'], 170, 230)
        E('Poco a poco a la derecha', PUNTOS['torn_r'], 230, 295)
        E('Adentro: detecta', PUNTOS['led_r'], 300, 345)
        E('Pasando por fuera: no detecta', (-212, -60, ZB + 45), 395, 465)
        E('Adentro otra vez: detecta', PUNTOS['led_r'], 525)
    elif nombre == 'gol_azul':
        seg = 13
        ver('todo', 'usb', 'usb_cable')
        presionar(obj, 40)
        bips(efectos, [(42, 62), (205, 232)])
        mostrar(obj, [(1, '0_0_120'), (42, '0_0_120'), (75, '0_0_119'), (105, '0_0_118'), (135, '0_0_117'), (200, 'gol_ROJO'),
                      (262, '0_1_112'), (330, '0_1_111')])
        led_sensor('a', [(1, False), (182, True), (240, False)], efectos)
        p = obj['pelota']
        dentro = PUNTOS['adentro_a']
        rodar(p, [(60, -60), (190, -20), (dentro.x, dentro.y, dentro.z)], 100, 182)
        pl = [(1, 95, (60, 120, 200), (10, 290, 20), (65, 125, 196), (12, 290, 20), 34),
              (96, 196, (340, -250, 190), (262, 0, 20), (335, -255, 185), (265, 0, 20), 36),
              (197, 390, (0, 160, 72), (0, 246, 32), (0, 165, 70), (0, 246, 32), 50)]
        E('Botón de inicio: suena el silbato', PUNTOS['boton'], 30, 95)
        E('Gol en la portería azul…', PUNTOS['boca_a'] + Vector((0, 0, 20)), 140, 196)
        E('…suma al ROJO', PUNTOS['pantalla'] + Vector((0, -4, 12)), 210, 262)
        E('AZUL 0 – 1 ROJO', PUNTOS['pantalla'] + Vector((0, -4, -9)), 280)
    elif nombre == 'gol_roja':
        seg = 11
        ver('todo', 'usb', 'usb_cable')
        bips(efectos, [(120, 147)])
        mostrar(obj, [(1, '0_1_112'), (120, 'gol_AZUL'), (182, '1_1_97'), (220, '1_1_96'), (255, '1_1_95'), (290, '1_1_94')])
        led_sensor('r', [(1, False), (102, True), (160, False)], efectos)
        p = obj['pelota']
        dentro = PUNTOS['adentro_r']
        rodar(p, [(-40, 40), (-190, 15), (dentro.x, dentro.y, dentro.z)], 20, 102)
        pl = [(1, 112, (-340, -250, 190), (-262, 0, 20), (-335, -255, 185), (-265, 0, 20), 36),
              (113, 330, (0, 160, 72), (0, 246, 32), (0, 165, 70), (0, 246, 32), 50)]
        E('Gol en la portería roja…', PUNTOS['boca_r'] + Vector((0, 0, 20)), 50, 112)
        E('…suma al AZUL', PUNTOS['pantalla'] + Vector((0, -4, 12)), 130, 182)
        E('El tiempo baja', PUNTOS['pantalla'] + Vector((0, -4, -10)), 215)
    elif nombre == 'final':
        seg = 10
        ver('todo', 'usb', 'usb_cable')
        mostrar(obj, [(1, '1_1_97'), (100, '1_1_96'), (200, '1_1_95')])
        orbita(cam, 1, 300, Vector((0, 60, 0)), 800, 520, 60, 120, 30, hacia=(0, 70, 0))
    else:
        raise SystemExit('Toma desconocida: ' + nombre)
    if pl:
        planos(cam, pl)
    return round(seg * FPS), etiquetas, efectos, pl, {'led': PUNTOS['led_r'] if nombre in ('calibrar', 'gol_roja') else PUNTOS['led_a'],
                                                      'buzzer': PUNTOS['buzzer']}


TOMAS = ['piezas', 'prueba_sensor', 'prueba_pelota', 'prueba_marcador', 'base', 'lineas', 'areas', 'bandas', 'porterias', 'pie',
         'soporte', 'final1',
         'sensor_montar', 'sensor_azul', 'marcador_montar', 'paso1', 'paso2', 'paso3', 'paso4', 'paso5', 'paso6', 'final2',
         'usb', 'calibrar', 'gol_azul', 'gol_roja', 'final']

if __name__ == '__main__':
    obj = preparar()
    cam = escena((960, 540) if PRUEBA else (1280, 720) if HD720 else (1920, 1080), mesa_centro=(0, 100))
    bpy.context.scene.world.color = (0.24, 0.255, 0.275)
    for nombre in TOMAS_PEDIDAS or TOMAS:
        cuadros, etiquetas, efectos, pl, puntos_fx = toma(nombre, obj, cam)
        renderizar(SALIDA, nombre, cuadros, etiquetas, efectos, pl, cam, puntos_fx, prueba=PRUEBA)
