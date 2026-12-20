# Animación 3D del robot con app y telemetría (versión Práctica con app: guías 8, 9 y 10) para los videos paso a paso.
#   - El armado (Guía 8): el chasis volteado, los motores TT por fuera de sus orejas con el eje hacia el frente, las
#     ruedas, la rueda loca, el HC-SR04 en su soporte en el borde del frente, los postes con sus palitos de pincho, la pila
#     de 9 V entre los postes y la bandeja con el portabaterías en su cerco, el Arduino atrás a la izquierda, el L298N
#     atrás a la derecha, la protoboard de 400 puntos delante del L298N (sale por el borde derecho) y los dos
#     interruptores en un borde.
#   - El circuito (Guía 9): las dos fuentes, el GND común, el L298N con los motores (sin los puentes de ENA y ENB), el
#     5V y el GND en las filas + y − de la protoboard, el sensor, el divisor de la batería y el HC-05. Cada cable va al
#     mismo pin o agujero que en los diagramas (datos_circuito.py --proyecto robot-video); el camino de cada uno sobre
#     el robot es propio.
# Cambios que pidió el docente solo para los videos (las guías 8 y 9 siguen como estaban): sin fusible, la protoboard de
# 400 puntos que compraron (con sus filas + y −) en lugar de la pequeña, y el HC-05 sin el divisor de 1 kΩ y 2 kΩ.
#   - Los programas (Guía 10): el USB, el robot sobre una caja con las ruedas en el aire y la prueba de motores
#     (adelante, atrás, giro y pausa).
#   - La app (Guía 11): el LED del HC-05 (rápido: esperando; lento: conectado), el robot sobre la caja movido con los
#     botones de la app y el robot manejando en el piso hacia una caja. Lo que hace cada botón y cuándo está en
#     robot_app_guion.py (lo usa también componer.py para dibujar la app en el celular).
# Las piezas impresas salen de herramientas/robot_stl.py (las mismas funciones que hacen los STL) y los motores, ruedas,
# sensor y lugares de la bandeja de herramientas/verificar_robot_stl.py.
# Propuestas para revisar con el docente (las guías no lo dicen): los dos interruptores en el borde izquierdo de la
# bandeja (la Guía 8 dice "en un borde"); la protoboard de 400 puntos girada, a lo largo del borde derecho, con las
# filas + y − hacia afuera (no cabe entera en la bandeja: sale unos 36 mm); el L298N 3,5 mm más atrás para que quepa
# delante de él; y el HC-05 con cinta doble faz entre el paso de los cables y la protoboard, con sus pines hacia el
# paso de los cables.
# Uso: blender --background --factory-startup --python robot_3d.py -- <salida> <carpeta de datos> [toma …] [--prueba] [--720]
import sys, os, json, math, bpy
from mathutils import Vector, Matrix

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from comun_3d import *                                     # noqa: E402,F403
import robot_app_guion as GUION                            # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
PRUEBA = '--prueba' in args
HD720 = '--720' in args
args = [a for a in args if not a.startswith('--')]
SALIDA, DATOS, TOMAS_PEDIDAS = args[0], args[1], args[2:]
C = json.load(open(os.path.join(DATOS, 'circuito.json')))

# ---------------- medidas (mm; x hacia la derecha del robot, y hacia el frente, z hacia arriba; el piso en z = 0) -------
ALTO_TT, RADIO_RUEDA = 22.44, 32.5
ABAJO_PLACA = ALTO_TT / 2 + RADIO_RUEDA            # cara de abajo de la placa del chasis (verificar_robot_stl.py)
ARRIBA = ABAJO_PLACA + 4                           # cara de arriba del chasis
BAND = ARRIBA + 40                                 # postes de 40 mm: cara de abajo de la bandeja
H = BAND + 3                                       # cara de arriba de la bandeja: ahí se apoya todo
ZE = ABAJO_PLACA - ALTO_TT / 2                     # altura del eje de los motores
YE = -20 + 22.55                                   # el eje, 22,55 mm delante de los agujeros del TT
POSTES = [(x, y) for x in (-48, 48) for y in (-68, 68)]
GRIS_PIEZA = '#CBD5E1'
Z_ARD = H - 1.0                                    # el Arduino (dibujo a 2 mm de la mesa) sobre cinta doble faz
Z_BB = H + 0.5                                     # la protoboard de 400 puntos
BB_X0, BB_Y0 = 42.5, -24.0                         # su borde de adentro (fila W) y su borde de atrás (columna 1)
DY_L = -3.5                                        # el L298N, 3,5 mm más atrás que antes: así cabe la protoboard
HA = Z_ARD + 12.1                                  # arriba de los pines del Arduino
HB = Z_BB + 8.5                                    # arriba de la protoboard
COLOR_3D = {'#d62828': '#DC2626', '#2b2b2b': '#1F2937', '#7b2cbf': '#7C3AED', '#00a6a6': '#0D9488',
            '#f77f00': '#F97316', '#1d4ed8': '#2563EB', '#2b9348': '#16A34A', '#4cc9f0': '#38BDF8', '#e9c46a': '#EAB308',
            '#c0392b': '#DC2626', '#f4a261': '#FB923C', '#e76f51': '#E11D48'}
PUNTOS = {'frac': {}}


def piezas_impresas():
    """Las funciones de robot_stl.py (chasis, poste, bandeja, soporte_sensor), sin exportar nada."""
    texto = open(os.path.join(os.path.dirname(AQUI), 'robot_stl.py'), encoding='utf-8').read()
    texto = texto[:texto.index('PIEZAS = {')]
    espacio = {'__name__': 'piezas'}
    exec(texto, espacio)
    return espacio


# ---------------- el Arduino y la protoboard pequeña sobre la bandeja ----------------
# El Arduino: atrás a la izquierda, acostado a lo largo, con el jack y el USB hacia el borde izquierdo; los pines digitales
# hacia el frente y los de 5V, GND y A0 hacia atrás. La protoboard de 400 puntos: girada, a lo largo del borde derecho,
# con la columna 1 atrás (hacia el Arduino, como en el diagrama), las filas W y X (+ y −) hacia adentro y las filas Y y Z
# (− y +, las que se usan) hacia afuera.
def W_ard(p, z):
    return Vector((p[0] - 136.35, 107.4 - p[1], z))


def W_bb(p, z):
    x0, y0 = C['bb']['caja'][:2]
    return Vector((BB_X0 + (p[1] - y0), BB_Y0 + (p[0] - x0), z))


PIN_D = {2: 63, 3: 64, 4: 65, 5: 66, 6: 67, 7: 68, 8: 51, 9: 52, 10: 53, 11: 54}


def ard(nombre):
    """Punta de un pin del Arduino: 'D5', '5V', 'GND' (abajo), 'GNDd' (el de los digitales) o 'A0'."""
    otros = {'5V': 87, 'GND': 89, 'A0': 0, 'GNDd': 57}
    con = otros[nombre] if nombre in otros else PIN_D[int(nombre[1:])]
    return W_ard(C['ard']['pines'][f'connector{con}pin'], HA)


def bb(nombre):
    return W_bb(C['bb']['pines'][nombre + 'pin'], HB)


def tapa_img(caja_xy, z, ruta, W):
    x, y, w, h = caja_xy
    a, b = W((x, y), z), W((x + w, y + h), z)
    bpy.ops.mesh.primitive_plane_add(size=1, location=((a.x + b.x) / 2, (a.y + b.y) / 2, z))
    t = bpy.context.object
    t.scale = (abs(b.x - a.x), abs(b.y - a.y), 1)
    t.rotation_euler = (0, 0, math.pi)          # el dibujo queda con su arriba hacia el frente (y crece hacia abajo)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # x del dibujo crece hacia +x del mundo: con el giro de 180° hay que reflejar en x
    mover(t, Matrix.Translation(((a.x + b.x) / 2, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)) @
          Matrix.Translation((-(a.x + b.x) / 2, 0, 0)))
    return pintar(t, mat_imagen(ruta))


def tapa_uv(caja_xy, z, ruta, W, nombre):
    """Lámina con la imagen de un dibujo pegada con sus esquinas donde las pone W (sirve aunque W lo gire)."""
    x, y, w, h = caja_xy
    esquinas = [((x, y + h), (0, 0)), ((x + w, y + h), (1, 0)), ((x + w, y), (1, 1)), ((x, y), (0, 1))]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(W(q, z)) for q, _ in esquinas], [], [(0, 1, 2, 3)])
    me.update()
    uv = me.uv_layers.new(name='UVMap')
    for i, (_, st) in enumerate(esquinas):
        uv.data[i].uv = st
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    return pintar(o, mat_imagen(ruta))


def caja_w(W, ix0, ix1, iy0, iy1, z0, z1):
    a, b = W((ix0, iy0), 0), W((ix1, iy1), 0)
    return caja_de(min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), z0, z1)


def arduino():
    x, y, w, h = C['ard']['caja']
    dz = Z_ARD - 2.0
    partes = [pintar(caja_w(W_ard, x + 6.35, x + w, y, y + h, dz + 2.0, dz + 3.6), '#0F5E7A'),
              tapa_img((x, y, w, h), dz + 3.62, os.path.join(DATOS, 'textura_arduino.png'), W_ard)]
    filas = {}
    for k, (px, py) in C['ard']['pines'].items():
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
            partes.append(pintar(caja_w(W_ard, grupo[0] - 1.35, grupo[-1] + 1.35, py - 1.3, py + 1.3, dz + 3.6, dz + 12.1),
                                 '#111827'))
            if xx is not None:
                grupo = [xx]
    partes.append(pintar(caja_w(W_ard, x, x + 16, y + 9.5, y + 21.5, dz + 3.6, dz + 14.6), '#CBD5E1'))     # USB
    partes.append(pintar(caja_w(W_ard, x + 4.7, x + 17.8, y + 41, y + 50, dz + 3.6, dz + 14.6), '#0F172A'))  # jack
    PUNTOS['usb'] = W_ard((x, y + 15.5), dz + 9.1)
    PUNTOS['jack'] = W_ard((x + 4.7, y + 45.5), dz + 9.1)
    PUNTOS['on'] = W_ard((x + 66, y + 16.6), dz + 3.8)
    return juntar(partes, 'arduino')


def protoboard():
    x, y, w, h = C['bb']['caja']
    cuerpo = pintar(caja_w(W_bb, x, x + w, y, y + h, Z_BB, HB), '#E2E8F0')
    return juntar([cuerpo, tapa_uv((x, y, w, h), HB + 0.02, os.path.join(DATOS, 'textura_protoboard.png'), W_bb,
                                   'tapa_protoboard')], 'protoboard')


# ---------------- el L298N (atrás a la derecha): bornes de los motores a los lados, los de 12V, GND y 5V y los pines
# ENA…ENB hacia el frente, el disipador atrás ----------------
LZ = H + 3                                          # la placa roja sobre sus separadores
L298 = {'12V': Vector((19.7, -21, LZ + 6.4)), 'GND': Vector((25.0, -21, LZ + 6.4)), '5V': Vector((30.3, -21, LZ + 6.4)),
        'OUT1': Vector((15, -49.5, LZ + 6.4)), 'OUT2': Vector((15, -43.5, LZ + 6.4)),
        'OUT3': Vector((58, -49.5, LZ + 6.4)), 'OUT4': Vector((58, -43.5, LZ + 6.4))}
for i, n in enumerate(('ENA', 'IN1', 'IN2', 'IN3', 'IN4', 'ENB')):
    L298[n] = Vector((37.5 + i * 2.54, -23.5, LZ + 1.6 + 8.5))
for n in L298:
    L298[n].y += DY_L


def l298n():
    partes = [pintar(caja_de(15, 58, -64, -21, LZ, LZ + 1.6), '#B91C1C')]
    for x in (17, 56):
        for y in (-62, -23):
            partes.append(pintar(cil(1.6, H, LZ, x, y, 12), '#94A3B8'))
    partes.append(pintar(caja_de(24, 49, -64, -50, LZ + 1.6, LZ + 26), '#111827'))                 # disipador
    for i in range(6):
        partes.append(pintar(caja_de(24.5 + i * 4.3, 26.0 + i * 4.3, -64.5, -49.5, LZ + 26, LZ + 27.5), '#1F2937'))
    partes.append(pintar(caja_de(29, 43, -46, -37, LZ + 1.6, LZ + 4.2), '#0F172A'))                 # chip
    for (x0, x1, y0, y1) in ((15, 22, -52.5, -40.5), (51, 58, -52.5, -40.5), (17, 33, -28, -21)):  # bornes azules
        partes.append(pintar(caja_de(x0, x1, y0, y1, LZ + 1.6, LZ + 11.6), '#2563EB'))
    for n in ('12V', 'GND', '5V'):
        p = L298[n]
        partes.append(pintar(cil(1.6, LZ + 11.6, LZ + 12.2, p.x, -24.5, 16), '#CBD5E1'))
    for n in ('OUT1', 'OUT2', 'OUT3', 'OUT4'):
        p = L298[n]
        partes.append(pintar(cil(1.6, LZ + 11.6, LZ + 12.2, p.x + (3.5 if p.x < 30 else -3.5), p.y, 16), '#CBD5E1'))
    partes.append(pintar(caja_de(36.2, 51.5, -27.3, -22.2, LZ + 1.6, LZ + 4.1), '#111827'))         # base de los pines
    for i in range(6):
        for y in (-23.5, -26.0):
            partes.append(pintar(caja_de(37.2 + i * 2.54, 37.8 + i * 2.54, y - 0.3, y + 0.3, LZ + 4.1, LZ + 10.1), '#E5C07B'))
    partes.append(pintar(caja_de(34, 37, -33, -29, LZ + 1.6, LZ + 7), '#111827'))                  # puente de 5V
    PUNTOS['l298n'] = Vector((36, -43 + DY_L, LZ + 28))
    PUNTOS['puente5v'] = Vector((35.5, -31 + DY_L, LZ + 7))
    return mover(juntar(partes, 'l298n'), Matrix.Translation((0, DY_L, 0)))


def puente_pin(x, nombre):
    """El puente (jumper) negro de ENA o ENB: une el pin con el de atrás."""
    return pintar(caja_de(x - 1.3, x + 1.3, -27.3 + DY_L, -22.2 + DY_L, LZ + 5.5, LZ + 11.5), '#111827')


# ---------------- motores, ruedas y piezas compradas ----------------
def motor(s):
    """TT con la cara lisa contra la oreja, el eje hacia afuera y hacia el frente (verificar_robot_stl.py)."""
    x0, x1 = 41.2, 60.2
    xc = s * (x0 + x1) / 2
    partes = [pintar(caja(19, 48.2, ALTO_TT, xc, YE + 14 - 24.1, ZE), '#FACC15'),
              pintar(caja(22.4, 22, 20.38, xc, YE - 45.2, ZE), '#D1D5DB'),
              pintar(barra((s * (x0 - 9.3), YE, ZE), (s * (x1 + 8.7), YE, ZE), 2.7, 16), '#F8FAFC')]
    for dz in (6, -6):
        partes.append(pintar(caja(3, 1.2, 2.5, xc, YE - 56.4, ZE + dz), '#B45309'))
    # Los dos agujeros de los tornillos (Ø3, a lo ancho de la caja de engranes, 17,6 mm uno del otro)
    for z in (ABAJO_PLACA - 2.42, ABAJO_PLACA - 2.42 - 17.6):
        partes.append(pintar(barra((s * (x0 - 0.3), -20, z), (s * (x1 + 0.3), -20, z), 1.6, 16), '#1F2937'))
    return juntar(partes, f'motor_{"D" if s > 0 else "I"}')


def rueda(s):
    xc = s * 75.7
    partes = [pintar(barra((xc - 13, YE, ZE), (xc + 13, YE, ZE), RADIO_RUEDA, 48), '#111827'),
              pintar(barra((xc - 13.3, YE, ZE), (xc + 13.3, YE, ZE), 21, 40), '#FACC15')]
    for k in range(3):                      # rayos claros para que se vea girar
        a = k * math.pi / 3
        d = Vector((0, math.cos(a), math.sin(a))) * 20
        partes.append(pintar(barra(Vector((xc + s * 13.5, YE, ZE)) - d, Vector((xc + s * 13.5, YE, ZE)) + d, 2.2, 8),
                             '#F8FAFC'))
    o = juntar(partes, f'rueda_{"D" if s > 0 else "I"}')
    return con_origen(o, (xc, YE, ZE))


def tornillos(s):
    partes = []
    for z in (ABAJO_PLACA - 2.42, ABAJO_PLACA - 2.42 - 17.6):
        partes.append(pintar(barra((s * 61.5, -20, z), (s * 34, -20, z), 1.45, 12), '#9CA3AF'))
        partes.append(pintar(barra((s * 61.5, -20, z), (s * 63.5, -20, z), 2.8, 16), '#6B7280'))
    return juntar(partes, f'tornillos_{"D" if s > 0 else "I"}')


def tuercas(s):
    partes = [pintar(barra((s * 38.2, -20, z), (s * 35.8, -20, z), 3.1, 6), '#6B7280')
              for z in (ABAJO_PLACA - 2.42, ABAJO_PLACA - 2.42 - 17.6)]
    return juntar(partes, f'tuercas_{"D" if s > 0 else "I"}')


def tuerca_sola(s, z, nombre):
    """Una tuerca suelta (con su origen en el centro) para la toma de cómo se enrosca."""
    o = pintar(barra((s * 38.2, -20, z), (s * 35.8, -20, z), 3.1, 6), '#6B7280')
    o.name = nombre
    return con_origen(o, (s * 37, -20, z))


def rueda_loca():
    fondo = ARRIBA - 4 - 24
    partes = [pintar(cil(10, fondo - 9, fondo, 0, 60, 32), '#64748B'), pintar(bola(7.5, (0, 60, 7.5)), '#E5E7EB')]
    return juntar(partes, 'rueda_loca')


def hcsr04():
    """Metido desde atrás con los pines hacia arriba: placa detrás del panel y los ojos hacia adelante."""
    zc, yp = ARRIBA + 15, 77
    abajo = zc - 11.5
    partes = [pintar(caja(45, 1.6, 20, 0, yp - 0.8, abajo + 10), '#1D4ED8')]
    for x in (-13, 13):
        partes.append(pintar(barra((x, yp, zc), (x, yp + 12, zc), 8, 32), '#D1D5DB'))
        partes.append(pintar(barra((x, yp + 11.9, zc), (x, yp + 12.1, zc), 5.5, 32), '#1F2937'))
    partes.append(pintar(caja(11.5, 3.5, 4.7, 0, yp + 1.75, abajo + 3.85), '#F8FAFC'))
    for i in range(4):
        x = -3.81 + i * 2.54
        partes.append(pintar(caja(0.64, 0.64, 7, x, yp - 2, abajo + 20 + 2.5), '#E5C07B'))
    PUNTOS['ojos'] = Vector((0, yp + 12, zc + 9))
    return juntar(partes, 'hc')


SENSOR = {n: Vector((-3.81 + i * 2.54, 75.0, ARRIBA + 3.5 + 20 + 6)) for i, n in enumerate(('GND', 'Echo', 'Trig', 'VCC'))}


def portabaterias():
    partes = [pintar(caja_de(-38.5, 38.5, 24.5, 65.5, H, H + 20), '#111827')]
    for y in (35, 55):
        partes.append(pintar(barra((-33, y, H + 10.5), (33, y, H + 10.5), 9.2, 32), '#0D9488'))
        partes.append(pintar(barra((33, y, H + 10.5), (34.5, y, H + 10.5), 4, 16), '#E5E7EB'))
    return juntar(partes, 'portabaterias')


def pila9v():
    partes = [pintar(caja_de(-13.25, 13.25, 5.75, 38, ARRIBA + 0.6, ARRIBA + 18.1), '#1F2937'),
              pintar(caja_de(-13.25, 13.25, 38, 54.25, ARRIBA + 0.6, ARRIBA + 18.1), '#B45309'),
              pintar(caja_de(-10, 10, 54.25, 59, ARRIBA + 4, ARRIBA + 14), '#111827')]
    return juntar(partes, 'pila9v')


def interruptor(nombre, x, y):
    partes = [pintar(caja_de(x - 4.7, x + 4.7, y - 4.8, y + 4.8, H, H + 6), '#111827')]
    for dy in (-3.2, 0, 3.2):
        partes.append(pintar(caja_de(x - 0.8, x + 0.8, y + dy - 0.3, y + dy + 0.3, H + 6, H + 6.2), '#E5C07B'))
    cuerpo = juntar(partes, nombre)
    palanca = pintar(barra((x, y, H + 6), (x, y, H + 13), 1.1, 12), '#E5E7EB')
    palanca.name = nombre + '_palanca'
    con_origen(palanca, (x, y, H + 6))
    return cuerpo, palanca


def hc05():
    """HC-05 con cinta doble faz delante del Arduino, entre el paso de los cables y la protoboard; los pines hacia el
    paso de los cables (−x)."""
    partes = [pintar(caja_de(4, 41.3, -10.5, 5, H + 1, H + 2.6), '#1D4ED8'),
              pintar(caja_de(12, 38, -9, 3.5, H + 2.6, H + 4.2), '#0F766E'),
              pintar(caja_de(2, 4, -11.2, 5.7, H + 1.5, H + 4.5), '#111827')]
    for i in range(6):
        y = -9.1 + i * 2.54
        partes.append(pintar(caja_de(-2, 4, y - 0.32, y + 0.32, H + 2.7, H + 3.34), '#E5C07B'))
    partes.append(pintar(caja_de(34.5, 37, 0.8, 2.8, H + 2.6, H + 3.3), '#FCA5A5'))      # su LED rojo
    PUNTOS['hc05'] = Vector((22, -2.75, H + 5))
    PUNTOS['led_bt'] = Vector((35.75, 1.8, H + 3.4))
    return juntar(partes, 'hc05')


HC05 = {n: Vector((-2.0, -9.1 + i * 2.54, H + 3.0)) for i, n in enumerate(('STATE', 'RXD', 'TXD', 'GND', 'VCC', 'EN'))}


def resistencia(nombre, h0, h1, bandas):
    """Resistencia en la protoboard pequeña, de un agujero a otro, con las patas metidas."""
    a, b = bb(h0), bb(h1)
    zc = HB + 3
    partes = [pintar(barra(a + Vector((0, 0, -3)), a + Vector((0, 0, 3)), 0.3, 8), '#9CA3AF'),
              pintar(barra(b + Vector((0, 0, -3)), b + Vector((0, 0, 3)), 0.3, 8), '#9CA3AF'),
              pintar(barra(Vector((a.x, a.y, zc)), Vector((b.x, b.y, zc)), 0.3, 8), '#9CA3AF')]
    m = (a + b) / 2
    d = (b - a).normalized()
    partes.append(pintar(barra(Vector((m.x, m.y, zc)) - d * 3.2, Vector((m.x, m.y, zc)) + d * 3.2, 1.25, 16), '#E8D3A8'))
    for i, col in enumerate(bandas):
        c = Vector((m.x, m.y, zc)) + d * (-2.2 + i * 1.3)
        partes.append(pintar(barra(c - d * 0.35, c + d * 0.35, 1.32, 16), col))
    return juntar(partes, nombre)


def caja_carton():
    partes = [pintar(caja_de(-34, 34, -40, 40, 0, 60), '#C8A27A'), pintar(caja_de(-34.2, 34.2, -2, 2, 59, 60.3), '#A16207')]
    return juntar(partes, 'caja')


# ---------------- cables ----------------
def largo(puntos):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(puntos, puntos[1:]))


def punta(tipo, p, d):
    """Lo que va en la punta de un cable: 'pelado' (cobre, para atornillar), 'pin' (negro y parado, en un agujero o en un
    pin del Arduino), 'hembra' (negro, siguiendo el cable, en un pin de un módulo)."""
    if tipo == 'pelado':
        return pintar(barra(p, p + d * 6, 0.7, 8), '#D97706')
    if tipo == 'pin':
        return pintar(caja(2.5, 2.5, 12, p.x, p.y, p.z + 6), '#111827')
    if tipo == 'hembra':
        return pintar(barra(p - d * 0.5, p + d * 12, 1.45, 4), '#111827')
    return None


def cable3d(k, a, por, b, tipos, color=None, cortes=()):
    """Cable k del diagrama: de 'a' por 'por' hasta 'b'. tipos = (punta en a, punta en b). Una punta 'pin' entra parada
    (el cable baja desde 16 mm arriba). cortes: índices de 'por' hasta donde llega el cable en cada etapa (fracciones)."""
    a, b = Vector(a), Vector(b)
    ta, tb = tipos
    ini = [a + Vector((0, 0, 12)), a + Vector((0, 0, 16))] if ta == 'pin' else [a]
    fin = [b + Vector((0, 0, 16)), b + Vector((0, 0, 12))] if tb == 'pin' else [b]
    camino = ini + [Vector(p) for p in por] + fin
    nombre = f'cable_{k:02d}'
    col = color or COLOR_3D.get(C['cables_mm'][k]['color'].lower(), C['cables_mm'][k]['color'])
    objs = {nombre: curva(nombre, camino, 0.85, col)}
    da = (camino[1] - camino[0]).normalized()
    db = (camino[-2] - camino[-1]).normalized()
    for j, (t, p, d) in enumerate(((ta, a, da), (tb, b, db))):
        o = punta(t, p, d)
        if o is not None:
            objs[f'{nombre}_p{j}'] = o
    for c in cortes:
        PUNTOS['frac'].setdefault(nombre, []).append(largo(camino[:len(ini) + c + 1]) / largo(camino))
    return objs


def cables_motor():
    objs = {}
    for k, s, sale_x, borne in ((13, -1, -22, 'OUT1'), (14, -1, -20, 'OUT2'), (15, 1, -16, 'OUT3'), (16, 1, -14, 'OUT4')):
        rojo = k in (13, 15)
        xc = s * 50.7
        zt = ZE + (6 if rojo else -6)
        a = Vector((xc, YE - 57.2, zt))
        b = L298[borne]
        dx = 1.5 if rojo else -1.5
        por = [(xc, YE - 62, zt), (s * 30, -52, 38), (s * 8 + dx, -12, 40), (s * 6 + dx, -10, ARRIBA + 7),      # 3: chasis
               (s * 4 + sale_x / 2, -2, 70), (sale_x, 4, BAND - 4), (sale_x, 4, H + 7)]                     # 6: bandeja
        if s < 0:
            por += [(-6, -30, H + 30), (6, b.y, LZ + 14), (10, b.y, b.z)]
        else:
            por += [(8, -12, H + 32), (64, -30, H + 24), (64, b.y, LZ + 14), (63, b.y, b.z)]
        objs.update(cable3d(k, a, por, b, (None, 'pelado'), color='#DC2626' if rojo else '#1F2937', cortes=(3, 6)))
    return objs


def cables_circuito():
    o = {}
    sw_m, sw_p = Vector((-51, 28, H)), Vector((-51, 5, H))
    # Paso 1: batería 2S → interruptor → 12V; − → GND del L298N (sin fusible)
    o.update(cable3d(0, (-38.5, 50, H + 6), [(-44, 50, H + 9), (-51, 42, H + 9)], sw_m + Vector((0, 4.8, 3)),
                     ('pelado', 'pelado')))
    o.update(cable3d(1, sw_m + Vector((0, -4.8, 3)), [(-51, 18, H + 8), (-38, 17, H + 22), (5, 14, H + 26),
                                                      (19.7, -10, H + 20), (19.7, -15 + DY_L, L298['12V'].z)],
                     L298['12V'], ('pelado', 'pelado')))
    o.update(cable3d(2, (-38.5, 40, H + 6), [(-44, 40, H + 9), (-44, 19, H + 18), (2, 16, H + 24), (25, -10, H + 20),
                                             (25, -15 + DY_L, L298['GND'].z)], L298['GND'], ('pelado', 'pelado')))
    # Paso 2: GND común
    g = L298['GND'] + Vector((1.2, 0, -1.5))
    o.update(cable3d(3, g, [(26.2, -15 + DY_L, g.z + 2), (22, -14 + DY_L, H + 26), (-30, -10, HA + 20)], ard('GNDd'), ('pelado', 'pin')))
    # Paso 3: pila de 9 V → interruptor → plug en el jack (sus cables suben por el paso de la bandeja)
    jack = PUNTOS['jack']
    plug = Vector((jack.x - 13, jack.y, jack.z))
    PUNTOS['plug'] = plug
    o.update(cable3d(4, (3, 59, ARRIBA + 9), [(4, 64, ARRIBA + 14), (0, 50, 72), (-12, 8, 82),                     # 2: chasis
                                             (-12, 8, BAND - 3), (-12, 8, H + 6),                                    # 4: bandeja
                                             (-35, 12, H + 9), (-51, 13, H + 6)], sw_p + Vector((0, 4.8, 3)),
                     (None, 'pelado'), cortes=(2, 4)))
    o.update(cable3d(5, sw_p + Vector((0, -4.8, 3)), [(-51, -3, H + 6), (-70, -8, H + 9), (-74, -40, jack.z + 4)],
                     plug + Vector((-6, 0, 0.8)), ('pelado', None)))
    o.update(cable3d(6, (-3, 59, ARRIBA + 9), [(-4, 64, ARRIBA + 14), (-3, 50, 72), (-15, 6, 82),
                                              (-15, 6, BAND - 3), (-15, 6, H + 6),
                                              (-38, 7, H + 9), (-72, -4, H + 9), (-77, -40, jack.z + 2)],
                     plug + Vector((-6, 0, -0.8)), (None, None), cortes=(2, 4)))
    # Pasos 4 y 5: señales del L298N al Arduino (hembra en el pin del L298N, macho en el Arduino)
    for k, pin, dpin in ((7, 'ENA', 'D5'), (8, 'IN1', 'D7'), (9, 'IN2', 'D8'), (10, 'ENB', 'D6'), (11, 'IN3', 'D4'),
                         (12, 'IN4', 'D9')):
        a, b = L298[pin], ard(dpin)
        alto = H + 30 + (k - 7) * 1.4
        o.update(cable3d(k, a, [a + Vector((0, 0, 16)), (a.x, -21 + DY_L, alto), (b.x + 8, -15, alto),
                                (b.x, b.y, HA + 22)], b, ('pin', 'pin')))
    # Paso 6: GND y 5V del Arduino a las filas − (Y2) y + (Z3) de la protoboard (por encima del L298N)
    o.update(cable3d(17, ard('GND'), [(-16.85, -72, HA + 20), (20, -78, H + 40), (72, -44, H + 32), (88, -16, HB + 22)],
                     bb('Y2'), ('pin', 'pin')))
    o.update(cable3d(18, ard('5V'), [(-21.95, -74, HA + 22), (22, -80, H + 42), (76, -46, H + 34), (92, -14, HB + 24)],
                     bb('Z3'), ('pin', 'pin')))
    # Paso 7: el sensor (hembra en sus pines, debajo de la bandeja) sube por el costado derecho, delante de la protoboard
    for k, pin, dest, n in ((20, 'Trig', ard('D2'), 0), (19, 'Echo', ard('D3'), 1), (21, 'VCC', bb('Z26'), 2),
                            (22, 'GND', bb('Y23'), 3)):
        a = SENSOR[pin]
        dx = (n - 1.5) * 1.8
        por = [a + Vector((0, 0, 10)), (a.x + 6, 73, ARRIBA + 34), (63 + dx * 0.3, 72, ARRIBA + 34),
               (66, 70 - n * 1.5, H + 8)]
        if dest.z == HA:
            por += [(64, 62 - n * 1.5, H + 22), (40, 18 - n, H + 34), (dest.x + 6, -6, HA + 24)]
        else:
            por += [(70 + n * 3, 66, H + 16), (dest.x - 4, dest.y + 6, HB + 18)]
        o.update(cable3d(k, a, por, dest, ('pin', 'pin')))
    # Paso 8: divisor de la batería (J5 → fila −, A0 → J9, J13 → salida del interruptor de los motores)
    o.update(cable3d(23, bb('J5'), [bb('J5') + Vector((2, 0, 20)), bb('Y5') + Vector((-2, 0, 20))], bb('Y5'), ('pin', 'pin')))
    o.update(cable3d(24, ard('A0'), [(-9.25, -72, HA + 18), (22, -82, H + 44), (78, -48, H + 36), (80, 0, HB + 24)],
                     bb('J9'), ('pin', 'pin')))
    o.update(cable3d(25, sw_m + Vector((0, -4.8, 2)), [(-51, 19, H + 7), (-40, 18, H + 20), (10, 14, H + 28),
                                                       (62, 16, HB + 24)], bb('J13'), ('pelado', 'pin')))
    # Paso 9: HC-05 sin divisor (hembra en sus pines): RXD → D11, TXD → D10, VCC → fila +, GND → fila −
    for k, pin, dest in ((26, 'RXD', ard('D11')), (27, 'TXD', ard('D10')), (28, 'VCC', bb('Z27')), (29, 'GND', bb('Y29'))):
        a = HC05[pin]
        por = [a + Vector((-10, 0, 0)), a + Vector((-14, 0, 6))]
        if dest.z == HA:
            por += [(dest.x + 3, dest.y + 8, HA + 20)]
        else:
            por += [(10, a.y, H + 24), (60, 30, HB + 26), (dest.x - 6, dest.y - 4, HB + 20)]
        o.update(cable3d(k, a, por, dest, ('hembra', 'pin')))
    return o


# ---------------- armar todo ----------------
def preparar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = {}
    obj['mesa'] = pintar(caja_de(-900, 900, -600, 600, -5, 0), '#EFE6D6')
    F = piezas_impresas()

    # Chasis: se imprime con las orejas y la columna hacia arriba; armado, volteado (girado media vuelta en Y)
    ch = pintar(fijar(F['chasis']()), GRIS_PIEZA)
    ch.name = 'chasis'
    ch.rotation_euler = (0, math.pi, 0)
    ch.location = (0, 0, ARRIBA)
    obj['chasis'] = ch
    for s in (-1, 1):
        n = 'D' if s > 0 else 'I'
        obj[f'motor_{n}'] = motor(s)
        obj[f'rueda_{n}'] = rueda(s)
        obj[f'tornillos_{n}'] = tornillos(s)
        obj[f'tuercas_{n}'] = tuercas(s)
    for i, z in enumerate((ABAJO_PLACA - 2.42, ABAJO_PLACA - 2.42 - 17.6)):
        obj[f'tuerca_sola{i}'] = tuerca_sola(-1, z, f'tuerca_sola{i}')
    obj['rueda_loca'] = rueda_loca()
    obj['gota_loca'] = gota_silicona(Vector((0, 60, ARRIBA - 28)), 4.5)
    sop = pintar(fijar(F['soporte_sensor']()), '#7C3AED')
    sop.name = 'soporte'
    mover(sop, Matrix.Translation((0, 72.5, ARRIBA)))
    obj['soporte'] = sop
    obj['hc'] = hcsr04()
    for i, (x, y) in enumerate(((-20, 69), (20, 69))):
        obj[f'gota_sop{i}'] = gota_silicona(Vector((x, y, ARRIBA + 1)), 3.5)
    for i, (x, y) in enumerate(POSTES):
        p = pintar(fijar(F['poste']()), '#94A3B8')
        mover(p, Matrix.Translation((x, y, ARRIBA)))
        p.name = f'poste_{i}'
        obj[p.name] = p
        obj[f'gota_poste{i}'] = gota_silicona(Vector((x, y + 6, ARRIBA + 1)), 3)
        obj[f'palito_{i}'] = pintar(barra((x, y, ABAJO_PLACA + 0.5), (x, y, H + 0.6), 1.4, 12), '#E9C46A')
        obj[f'palito_sob{i}'] = pintar(barra((x, y, H + 0.6), (x, y, H + 22), 1.4, 12), '#E9C46A')
        obj[f'gota_palito{i}'] = gota_silicona(Vector((x, y, H + 1.2)), 3.2)
    obj['pila9v'] = pila9v()
    obj['cinta_pila'] = pintar(caja_de(-12, 12, 10, 50, ARRIBA, ARRIBA + 0.6), '#F8FAFC')

    ban = pintar(fijar(F['bandeja']()), GRIS_PIEZA)
    ban.name = 'bandeja'
    mover(ban, Matrix.Translation((0, 0, BAND)))
    obj['bandeja'] = ban
    obj['portabaterias'] = portabaterias()
    obj['arduino'] = arduino()
    obj['l298n'] = l298n()
    obj['puente_ENA'] = puente_pin(L298['ENA'].x, 'ENA')
    obj['puente_ENB'] = puente_pin(L298['ENB'].x, 'ENB')
    obj['protoboard'] = protoboard()
    for n, (x, y) in (('sw_m', (-51, 28)), ('sw_p', (-51, 5))):
        obj[n], obj[n + '_palanca'] = interruptor(n, x, y)
    obj['hc05'] = hc05()
    obj['cinta_hc05'] = pintar(caja_de(5, 40, -10, 4.5, H, H + 1), '#F8FAFC')
    for k, (h0, h1, bandas) in {'res_10k_a': ('H9', 'H13', ('#7C2D12', '#111827', '#F97316')),
                                'res_10k_b': ('I5', 'I9', ('#7C2D12', '#111827', '#F97316'))}.items():
        obj[k] = resistencia(k, h0, h1, bandas)
    obj.update(cables_motor())
    obj.update(cables_circuito())
    # El plug de la pila en el jack y el USB
    plug = PUNTOS['plug']
    obj['plug'] = juntar([pintar(barra(plug + Vector((-7, 0, 0)), plug + Vector((5, 0, 0)), 4, 24), '#1F2937'),
                          pintar(barra(plug + Vector((5, 0, 0)), plug + Vector((12.5, 0, 0)), 2.7, 24), '#9CA3AF')], 'plug')
    u = PUNTOS['usb']
    obj['usb'] = pintar(caja_de(u.x - 22, u.x + 2, u.y - 6, u.y + 6, u.z - 5.5, u.z + 5.5), '#334155')
    obj['usb_cable'] = curva('usb_cable', [u + Vector((-22, 0, 0)), u + Vector((-60, 0, -4)), u + Vector((-140, 20, -60)),
                                           Vector((u.x - 260, u.y + 60, 0))], 2.2, '#111827')
    obj['caja'] = caja_carton()
    obj['pistola'] = pistola_silicona()
    obj['destornillador'] = destornillador()
    guardar_casa(obj)
    return obj


# ---------------- grupos ----------------
def grupos(obj):
    g = {}
    pref = lambda *ps: [k for k in obj if k.startswith(ps)]
    cab = lambda *ks: [n for k in ks for n in (f'cable_{k:02d}', f'cable_{k:02d}_p0', f'cable_{k:02d}_p1') if n in obj]
    g['motores'] = pref('motor_', 'tornillos_', 'tuercas_')
    g['ruedas'] = ['rueda_I', 'rueda_D']
    g['sensor'] = ['soporte', 'hc']
    g['postes'] = pref('poste_') + pref('palito_')
    g['abajo'] = (['chasis', 'rueda_loca'] + g['motores'] + g['ruedas'] + g['sensor'] + pref('poste_', 'palito_', 'gota_')
                  + ['pila9v', 'cinta_pila'])
    g['abajo'] = [k for k in g['abajo'] if k != 'gota_palito0' and not k.startswith(('gota_palito', 'palito_sob'))]
    g['band'] = ['bandeja', 'portabaterias', 'arduino', 'l298n', 'puente_ENA', 'puente_ENB', 'protoboard',
                 'sw_m', 'sw_m_palanca', 'sw_p', 'sw_p_palanca']
    g['robot'] = g['abajo'] + g['band'] + pref('gota_palito')
    for n in range(1, 10):
        ks = [k for k, c in enumerate(C['cables_mm']) if c['paso'] == n]
        g[f'paso{n}'] = cab(*ks)
    g['paso3'] += ['plug']
    g['paso8'] += ['res_10k_a', 'res_10k_b']
    g['paso9'] += ['hc05', 'cinta_hc05']
    g['circuito'] = sum((g[f'paso{n}'] for n in range(1, 10)), [])
    g['todo'] = g['robot'] + g['circuito']
    return g


# ---------------- animaciones ----------------
def crecer_hasta(o, f0, f1, desde, hasta):
    o.data.bevel_factor_end = desde
    o.data.keyframe_insert('bevel_factor_end', frame=f0)
    o.data.bevel_factor_end = hasta
    o.data.keyframe_insert('bevel_factor_end', frame=f1)


def girar_ruedas(obj, tramos, f_fin):
    """tramos: [(f0, f1, vueltas por segundo izquierda, derecha)]. Adelante: la parte de abajo de la rueda va hacia atrás
    (giro negativo en X). Un cuadro clave por cuadro: el giro va parejo."""
    ang = {'I': 0.0, 'D': 0.0}
    for f in range(1, f_fin + 1):
        for n, i in (('I', 2), ('D', 3)):
            vel = 0.0
            for t in tramos:
                if t[0] <= f < t[1]:
                    vel = t[i]
            ang[n] -= vel * 2 * math.pi / FPS
            o = obj[f'rueda_{n}']
            o.rotation_euler = (ang[n], 0, 0)
            o.keyframe_insert('rotation_euler', frame=f)


def hijo(o, padre):
    """Cuelga o de padre sin moverlo (el padre empieza en el origen, sin giro)."""
    o.parent = padre
    o.matrix_parent_inverse = padre.matrix_world.inverted()


def palanca(obj, n, f, encendido=True):
    o = obj[n + '_palanca']
    llaves(o, 'rotation_euler', [(f, (math.radians(-25 if encendido else 25), 0, 0)), (f + 4, (math.radians(25 if encendido else -25), 0, 0))])


# ---------------- tomas ----------------
def toma(nombre, obj, cam):
    reiniciar(obj, cam)
    G = grupos(obj)
    for n in ('sw_m', 'sw_p'):
        obj[n + '_palanca'].rotation_euler = (math.radians(-25), 0, 0)      # apagados

    def nombres(*ns):
        return [k for n in ns for k in (G[n] if n in G else [n])]

    def ver(*ns):
        for k in nombres(*ns):
            obj[k].hide_render = False

    def mover_a(ns, d):
        for k in nombres(*ns):
            o = obj[k]
            o.hide_render = False
            o.location = Vector(o['casa']) + Vector(d)

    def tramo_g(ns, puntos, f0, f1):
        for k in nombres(*ns):
            obj[k].hide_render = False
            tramo(obj[k], puntos, f0, f1)

    def hasta_etapa(ks, etapa):
        """Cables que ya venían puestos hasta su corte 'etapa' (1: arriba del chasis, 2: arriba de la bandeja)."""
        for k in ks:
            n = f'cable_{k:02d}'
            obj[n].hide_render = False
            f = PUNTOS['frac'][n][etapa - 1]
            crecer_hasta(obj[n], 1, 2, f, f)

    def tender(ks, f0, cada, dur, desde=None):
        """Cada cable se tiende hasta su punta (desde su corte 'desde' si ya venía puesto, o desde cero)."""
        for i, k in enumerate(ks):
            n = f'cable_{k:02d}'
            obj[n].hide_render = False
            a = f0 + i * cada
            ini = PUNTOS['frac'][n][desde - 1] if desde else 0.0
            crecer_hasta(obj[n], a, a + dur, ini, 1.0)
            if not desde and n + '_p0' in obj:
                aparece(obj[n + '_p0'], a)
            if n + '_p1' in obj:
                aparece(obj[n + '_p1'], a + dur)

    def aparecer_cayendo(ns, f0, f1, alto=40):
        for k in nombres(*ns):
            obj[k].hide_render = False
            aparece(obj[k], f0)
            tramo(obj[k], [(0, 0, alto), (0, 0, alto), (0, 0, 0)], f0, f1)

    def gotas(ns, f0, cada, lejos=Vector((-500, -400, 500))):
        gs = [obj[k] for k in ns]
        for g in gs:
            g.hide_render = False
            g.scale = (0.01, 0.01, 0.01)
        obj['pistola'].hide_render = False
        return poner_gotas(obj['pistola'], gs, f0, cada, lejos)

    etiquetas, efectos, pl = {}, {}, []
    E = lambda texto, punto, f0=1, f1=99999: etiquetas.__setitem__(texto, (tuple(punto), f0, f1))
    seg = 8
    fx = {'led_v': PUNTOS['on']}

    # Vistas que se repiten
    V_ATRAS = ((-170, -330, 330), (-5, -25, H))          # la bandeja desde atrás a la izquierda
    V_IZQ = ((-330, 60, 250), (-45, 25, H))              # el borde izquierdo: los interruptores
    V_DER = ((330, -150, 270), (30, -25, H))             # el L298N y la protoboard desde la derecha
    V_FRENTE = ((230, 330, 230), (0, 20, 60))

    # ---------------- Parte 1: el armado (Guía 8) ----------------
    if nombre == 'piezas':
        seg = 11
        ver('mesa')
        ch = obj['chasis']
        ch.hide_render = False
        ch.rotation_euler = (0, 0, 0)
        ch.location = (-200, 120, 0)
        mover_a(['bandeja'], (-200, -110, -BAND))
        for i in range(4):
            mover_a([f'poste_{i}'], (-POSTES[i][0] + -40 + i * 18, -POSTES[i][1] - 230, -ARRIBA))
        mover_a(['soporte'], (-40, 150 - 72.5, -ARRIBA))
        mover_a(['motor_I', 'tornillos_I', 'tuercas_I'], (60, 160, -ZE + 11.2))
        mover_a(['motor_D', 'tornillos_D', 'tuercas_D'], (-30, 160, -ZE + 11.2))
        mover_a(['rueda_I'], (75.7 + 50, 60, 0))
        mover_a(['rueda_D'], (-75.7 + 160, 60, 0))
        mover_a(['rueda_loca'], (40, -30, -(ARRIBA - 4 - 24) + 16.5))
        mover_a(['hc'], (-40, 150 - 72.5 - 40, -ARRIBA + 5))
        mover_a(['portabaterias'], (0, -45 - 60, -H))
        mover_a(['pila9v'], (115, -60, -ARRIBA))
        mover_a(['arduino'], (230, 30, -Z_ARD + 1))
        mover_a(['l298n'], (170, 150, -LZ + 3))
        mover_a(['protoboard'], (190, 100, -Z_BB))
        mover_a(['sw_m', 'sw_m_palanca'], (330, -80, -H))
        mover_a(['sw_p', 'sw_p_palanca'], (330, -80 + 23, -H))
        for i in range(4):
            mover_a([f'palito_{i}'], (0, 0, 0))
            o = obj[f'palito_{i}']
            o.location = (60 - POSTES[i][0] + i * 6, -230 - POSTES[i][1], -ABAJO_PLACA + 1.4)
            o.rotation_euler = (0, 0, 0)
        pl = [(1, 150, (-110, -430, 420), (-110, -20, 0), (-90, -420, 400), (-100, -20, 0), 32),
              (151, 330, (200, -380, 420), (200, 40, 0), (190, -360, 400), (200, 40, 0), 32)]
        E('Chasis', (-200, 120, 28), 15, 150)
        E('Bandeja', (-200, -110, 8), 25, 150)
        E('4 postes', (-15, -300, 40), 35, 150)
        E('Soporte del sensor', (-40, 150, 26), 45, 150)
        E('Motores TT con ruedas', (40, 160, 22), 160, 330)
        E('Rueda loca', (40, 30, 18), 170, 330)
        E('HC-SR04', (-40, 115, 25), 55, 150)
        E('Portabaterías (2S)', (0, -60, 20), 180, 330)
        E('Pila de 9 V', (115, -30, 18), 190, 330)
        E('Arduino UNO', (210, -10, 14), 200, 330)
        E('L298N', (205, 110, 28), 210, 330)
        E('Protoboard de 400 puntos', (259, 119, 9), 220, 330)
        E('2 interruptores', (330, -5, 8), 230, 330)
    elif nombre == 'revisar':
        seg = 16
        ver('mesa')
        # 1) el portabaterías en el cerco de la bandeja
        mover_a(['bandeja'], (-180, 0, -BAND))
        mover_a(['portabaterias'], (-180, 0, -BAND))
        tramo(obj['portabaterias'], [(-180, -70, -BAND), (-180, 0, -BAND + 30), (-180, 0, -BAND), (-180, 0, -BAND),
                                     (-180, -70, -BAND)], 10, 110)
        # 2) el HC-SR04 en su soporte
        mover_a(['soporte'], (40, -60, -ARRIBA))
        mover_a(['hc'], (40, -60, -ARRIBA))
        tramo(obj['hc'], [(40, -95, -ARRIBA), (40, -95, -ARRIBA), (40, -60, -ARRIBA), (40, -60, -ARRIBA),
                          (40, -95, -ARRIBA)], 130, 220)
        # 3) un palito por un poste y por el agujero del chasis
        ch = obj['chasis']
        ch.hide_render = False
        ch.rotation_euler = (0, 0, 0)
        ch.location = (240, 0, 0)
        mover_a(['poste_2'], (240, 0, 4 - ARRIBA))                    # parado sobre su agujero (48, −68)
        mover_a(['palito_2'], (240, 0, 60 - ABAJO_PLACA))
        tramo(obj['palito_2'], [(240, 0, 60 - ABAJO_PLACA), (240, 0, 60 - ABAJO_PLACA), (240, 0, -ABAJO_PLACA)], 250, 310)
        # 4) los tornillos por la ranura de la oreja y por los agujeros del motor
        mover_a(['motor_D', 'tornillos_D'], (0, 0, 0))
        obj['motor_D'].location = Vector((-60, -230, -ZE + 11.2)) + Vector((-50.7, 0, 0)) * 0
        obj['tornillos_D'].location = obj['motor_D'].location
        tramo(obj['tornillos_D'], [Vector((-60, -230, -ZE + 11.2)) - Vector(obj['tornillos_D']['casa']) + Vector((30, 0, 0))] * 0 +
              [(-60 + 30, -230, -ZE + 11.2), (-60 + 30, -230, -ZE + 11.2), (-60, -230, -ZE + 11.2), (-60, -230, -ZE + 11.2),
               (-60 + 30, -230, -ZE + 11.2)], 340, 460)
        pl = [(1, 120, (-180, -280, 260), (-180, 20, 10), (-170, -270, 250), (-180, 20, 10), 55),
              (121, 230, (120, -170, 140), (40, 10, 20), (115, -165, 135), (40, 10, 20), 60),
              (231, 330, (420, -300, 200), (288, -68, 45), (410, -290, 195), (288, -68, 40), 50),
              (331, 480, (90, -430, 170), (-10, -240, 12), (85, -420, 165), (-10, -240, 12), 45)]
        E('El portabaterías entra en el cerco', (-180, 45, 25), 40, 120)
        E('Los ojos asoman por los agujeros', (40, 20, 30), 160, 230)
        E('El palito pasa por el poste y el chasis', (288, -68, 48), 260, 330)
        E('Los tornillos pasan por los agujeros del motor', (-10, -250, 20), 370, 480)
        E('Sin pegar nada', (-180, -40, 25), 5, 60)
    elif nombre == 'voltear':
        seg = 7
        ver('mesa')
        ch = obj['chasis']
        ch.hide_render = False
        llaves(ch, 'rotation_euler', [(15, (0, 0, 0)), (110, (0, math.pi, 0))])
        llaves(ch, 'location', [(15, Vector((0, 0, 0))), (60, Vector((0, 0, 70))), (110, Vector((0, 0, ARRIBA)))])
        pl = [(1, 210, (260, -240, 170), (0, 0, 30), (250, -255, 165), (0, 0, 35), 50)]
        E('Orejas y columna hacia arriba', (40, -20, 30), 1, 25)
        E('Orejas y columna abajo', (41, -20, 25), 120)
        E('Columna (rueda loca)', (0, 60, 22), 140)
    elif nombre == 'motores':
        seg = 18
        ver('mesa', 'chasis')
        for s, n, f0 in ((-1, 'I', 20), (1, 'D', 250)):
            tramo_g([f'motor_{n}'], [(s * 60, 0, 0), (s * 60, 0, 0), (0, 0, 0)], f0, f0 + 50)
            tramo_g([f'tornillos_{n}'], [(s * 70, 0, 0), (s * 70, 0, 0), (0, 0, 0)], f0 + 70, f0 + 110)
            tramo_g([f'tuercas_{n}'], [(-s * 25, 0, 0), (-s * 25, 0, 0), (0, 0, 0)], f0 + 120, f0 + 150)
            for o in (f'motor_{n}', f'tornillos_{n}', f'tuercas_{n}'):
                aparece(obj[o], f0 if o.startswith('motor') else f0 + 70 if o.startswith('torn') else f0 + 120)
        for k, f0 in ((13, 180), (14, 185), (15, 410), (16, 415)):
            n = f'cable_{k:02d}'
            obj[n].hide_render = False
            aparece(obj[n], f0)
            crecer_hasta(obj[n], f0, f0 + 50, 0.0, PUNTOS['frac'][n][0])
        pl = [(1, 230, (-250, -150, 85), (-50, -15, 30), (-240, -165, 90), (-50, -10, 30), 45),
              (231, 470, (250, -150, 85), (50, -15, 30), (240, -165, 90), (50, -10, 30), 45),
              (471, 540, (230, -300, 170), (0, -10, 35), (220, -295, 175), (0, -10, 35), 50)]
        E('Por fuera de la oreja', (-50, -20, 45), 40, 130)
        E('El eje hacia afuera', (-62, YE, ZE), 50, 130)
        E('Tornillos por el motor y la ranura', (-62, -20, 30), 95, 170)
        E('Tuercas por dentro', (-37, -20, 24), 140, 200)
        E('Los cables suben por el paso de los cables', (0, -10, ARRIBA + 8), 190, 240)
        E('Los dos en el mismo sentido: eje hacia el frente', (45, YE + 10, ZE + 12), 300, 470)
        E('Hacia el frente (rueda loca)', (0, 60, 30), 480)
    elif nombre == 'tuercas':
        seg = 10
        ver('mesa', 'chasis', 'motor_I', 'tornillos_I')
        for i, f0 in ((0, 20), (1, 160)):
            o = obj[f'tuerca_sola{i}']
            o.hide_render = False
            aparece(o, f0)
            c = Vector(o['casa'])
            # llega a la punta del tornillo y se enrosca: 4 vueltas mientras avanza hasta la oreja
            llaves(o, 'location', [(f0, c + Vector((14, 0, 0))), (f0 + 30, c + Vector((4, 0, 0))), (f0 + 120, c)])
            llaves(o, 'rotation_euler', [(f0 + 30, (0, 0, 0)), (f0 + 120, (-4 * 2 * math.pi, 0, 0))])
        pl = [(1, 150, (35, -110, 16), (-37, -20, 38), (32, -107, 18), (-37, -20, 37), 40),
              (151, 300, (35, -110, 10), (-37, -20, 27), (32, -107, 12), (-37, -20, 26), 40)]
        E('Tornillo', (-33, -20, ABAJO_PLACA - 2.42), 5, 50)
        E('Giren la tuerca hasta que apriete', (-37, -20, ABAJO_PLACA - 2.42 + 4), 60, 150)
        E('Y la de abajo', (-37, -20, ABAJO_PLACA - 20 - 4), 170, 300)
    elif nombre == 'completo360':
        seg = 14
        ver('mesa', 'todo', 'plug')
        hasta_etapa((4, 6, 13, 14, 15, 16), 2)
        for k in ('puente_ENA', 'puente_ENB'):
            obj[k].hide_render = True
        orbita(cam, 1, 420, Vector((0, 0, 0)), 340, 220, -90, 270, 44, hacia=(0, 0, 55))
    elif nombre == 'ruedas':
        seg = 7
        ver('mesa', 'chasis', 'motores', 'cable_13', 'cable_14', 'cable_15', 'cable_16')
        hasta_etapa((13, 14, 15, 16), 1)
        for s, n, f0 in ((-1, 'I', 20), (1, 'D', 90)):
            tramo_g([f'rueda_{n}'], [(s * 50, 0, 0), (s * 50, 0, 0), (0, 0, 0)], f0, f0 + 45)
            aparece(obj[f'rueda_{n}'], f0)
        pl = [(1, 210, (230, 280, 170), (0, 0, 35), (220, 290, 165), (0, 0, 35), 48)]
        E('A presión, hasta el fondo', (-80, YE, ZE + 30), 60, 210)
    elif nombre == 'rueda_loca':
        seg = 7
        ver('mesa', 'chasis', 'motores', 'ruedas', 'cable_13', 'cable_14', 'cable_15', 'cable_16')
        hasta_etapa((13, 14, 15, 16), 1)
        g = obj['gota_loca']
        g.hide_render = False
        gota(g, 20, 45)
        tramo_g(['rueda_loca'], [(0, 0, -35), (0, 0, -35), (0, 0, 0)], 60, 110)
        aparece(obj['rueda_loca'], 60)
        pl = [(1, 210, (140, 220, 70), (0, 60, 18), (130, 230, 75), (0, 60, 18), 50)]
        E('En la punta de la columna, en el frente', (0, 60, 10), 70)
    elif nombre == 'sensor':
        seg = 14
        ver('mesa', 'abajo')
        for k in ('pila9v', 'cinta_pila') + tuple(f'poste_{i}' for i in range(4)) + tuple(f'palito_{i}' for i in range(4)):
            obj[k].hide_render = True
        for k in [x for x in obj if x.startswith('gota_')]:
            obj[k].hide_render = True
        obj['gota_loca'].hide_render = False
        hasta_etapa((13, 14, 15, 16), 1)
        S = Vector((0, 130, -ARRIBA))
        mover_a(['soporte'], S)
        llaves(obj['soporte'], 'location', [(150, S), (230, Vector((0, 0, 0)))])
        llaves(obj['hc'], 'location', [(1, S + Vector((0, -40, 0))), (30, S + Vector((0, -40, 0))), (100, S), (150, S),
                                       (230, Vector((0, 0, 0)))])
        obj['hc'].hide_render = False
        gotas(['gota_sop0', 'gota_sop1'], 260, 40)
        pl = [(1, 150, (170, 90, 110), (0, 190, 15), (160, 100, 105), (0, 190, 15), 45),
              (151, 420, (200, 300, 190), (0, 50, 50), (190, 290, 180), (0, 55, 50), 50)]
        E('Desde atrás', (0, 85, 30), 20, 100)
        E('Pines hacia arriba', (0, 115, 35), 90, 150)
        E('Los ojos asoman por los agujeros', (0, 152, 15), 110, 150)
        E('Sobre el chasis, en el borde del frente', (0, 72, ARRIBA + 3), 240, 330)
        E('Mirando hacia adelante', PUNTOS['ojos'], 250, 420)
        E('Silicona', (20, 69, ARRIBA + 2), 300)
    elif nombre == 'postes':
        seg = 11
        ver('mesa', 'abajo')
        for k in ('pila9v', 'cinta_pila'):
            obj[k].hide_render = True
        for k in [x for x in obj if x.startswith('gota_')]:
            obj[k].hide_render = True
        for k in ('gota_loca', 'gota_sop0', 'gota_sop1'):
            obj[k].hide_render = False
        hasta_etapa((13, 14, 15, 16), 1)
        for i in range(4):
            f0 = 20 + i * 55
            g = obj[f'gota_poste{i}']
            g.hide_render = False
            gota(g, f0, f0 + 15)
            for k in (f'poste_{i}', f'palito_{i}', f'palito_sob{i}'):
                aparecer_cayendo([k], f0 + 15, f0 + 50, 60)
        pl = [(1, 330, (300, -300, 280), (0, 0, 70), (290, -320, 270), (0, 0, 70), 48)]
        E('Sobre los agujeros del chasis', (48, -68, ARRIBA + 42), 40, 200)
        E('Un palito adentro de cada poste', (-48, 68, H + 22), 150)
    elif nombre == 'pila':
        seg = 8
        ver('mesa', 'abajo', 'palito_sob0', 'palito_sob1', 'palito_sob2', 'palito_sob3')
        for k in [x for x in obj if x.startswith('gota_palito')]:
            obj[k].hide_render = True
        hasta_etapa((13, 14, 15, 16), 1)
        aparecer_cayendo(['cinta_pila'], 15, 35, 20)
        aparecer_cayendo(['pila9v'], 50, 90, 70)
        for k, f0 in ((4, 110), (6, 115)):
            n = f'cable_{k:02d}'
            obj[n].hide_render = False
            aparece(obj[n], f0)
            crecer_hasta(obj[n], f0, f0 + 50, 0.0, PUNTOS['frac'][n][0])
        pl = [(1, 240, (200, 240, 200), (0, 30, 55), (190, 250, 195), (0, 30, 55), 48)]
        E('Cinta doble faz', (0, 30, ARRIBA + 1), 25, 80)
        E('Pila de 9 V entre los postes', (0, 25, ARRIBA + 18), 90)
        E('Su cable sube por el paso de los cables', (0, 50, 72), 150)
    elif nombre == 'horizontal':
        seg = 7
        ver('mesa', 'abajo', 'palito_sob0', 'palito_sob1', 'palito_sob2', 'palito_sob3')
        for k in [x for x in obj if x.startswith('gota_palito')]:
            obj[k].hide_render = True
        hasta_etapa((4, 6, 13, 14, 15, 16), 1)
        pl = [(1, 210, (520, 60, 30), (0, 10, 30), (515, 40, 30), (0, 10, 30), 55)]
        E('Dos ruedas', (88, YE, 10), 30)
        E('Rueda loca', (0, 60, 5), 50)
        E('Horizontal', (0, 20, ARRIBA + 1), 80)
    elif nombre == 'bandeja':
        seg = 19
        ver('mesa')
        D = Vector((290, 0, -BAND))
        mover_a(['bandeja'], D)
        cosas = [('portabaterias', 30), ('arduino', 130), ('l298n', 220), ('protoboard', 300),
                 ('sw_m', 410), ('sw_p', 440)]
        for k, f0 in cosas:
            ks = [k, k + '_palanca'] if k.startswith('sw') else [k] + (['puente_ENA', 'puente_ENB'] if k == 'l298n' else [])
            for kk in ks:
                o = obj[kk]
                o.hide_render = False
                aparece(o, f0)
                llaves(o, 'location', [(f0, Vector(o['casa']) + D + Vector((0, 0, 50))), (f0 + 35, Vector(o['casa']) + D)])
        c = Vector((290, 0, 3))
        pl = [(1, 120, (290, 280, 260), (290, 30, 0), (300, 270, 255), (290, 30, 0), 50),
              (121, 370, (420, -280, 260), (300, -30, 0), (410, -290, 250), (305, -25, 0), 50),
              (371, 570, (110, 200, 230), (280, 20, 0), (120, 190, 225), (280, 20, 0), 38)]
        E('Portabaterías en su cerco, adelante', c + Vector((0, 45, 25)), 60, 370)
        E('Arduino atrás a la izquierda', c + Vector((-25, -37, 15)), 160, 370)
        E('Jack hacia el borde', c + Vector((-62, -56, 12)), 175, 370)
        E('L298N atrás a la derecha', c + Vector((36, -50, 30)), 250, 370)
        E('Protoboard delante del L298N (sale por la derecha)', c + Vector((70, 15, 10)), 330, 370)
        E('El paso de los cables, libre', c + Vector((-20, 5, 2)), 340, 370)
        E('Los dos interruptores en un borde', c + Vector((-51, 16, 9)), 400)
        E('Cinta doble faz o silicona en las esquinas', c + Vector((30, -20, 10)), 470)
    elif nombre == 'bandeja_postes':
        seg = 11
        ver('mesa', 'abajo', 'palito_sob0', 'palito_sob1', 'palito_sob2', 'palito_sob3')
        for k in [x for x in obj if x.startswith('gota_palito')]:
            obj[k].hide_render = True
        hasta_etapa((4, 6, 13, 14, 15, 16), 1)
        D = Vector((290, 0, -BAND))
        tramo_g(['band'], [D, D + Vector((0, 0, 120 + BAND)), Vector((0, 0, 60)), Vector((0, 0, 0))], 10, 120)
        for k, f0 in ((4, 120), (6, 120), (13, 125), (14, 125), (15, 125), (16, 125)):
            n = f'cable_{k:02d}'
            fr = PUNTOS['frac'][n]
            crecer_hasta(obj[n], f0, f0 + 30, fr[0], fr[1])
        for i in range(4):
            desaparece(obj[f'palito_sob{i}'], 170 + i * 15)
            g = obj[f'gota_palito{i}']
            g.hide_render = False
            gota(g, 230 + i * 12, 240 + i * 12)
        pl = [(1, 160, (480, -330, 330), (150, 0, 60), (460, -320, 320), (140, 0, 70), 32),
              (161, 330, (240, -240, 230), (0, 0, H), (230, -250, 225), (0, 0, H), 50)]
        E('Los palitos entran en sus agujeros', (48, -68, H + 15), 100, 165)
        E('Corten lo que sobre', (-48, 68, H + 10), 170, 230)
        E('Una gota de silicona arriba', (48, 68, H + 2), 240)
    elif nombre == 'final1':
        seg = 9
        ver('mesa', 'robot')
        hasta_etapa((4, 6, 13, 14, 15, 16), 2)
        orbita(cam, 1, 270, Vector((0, 0, 0)), 380, 230, -60, 30, 40, hacia=(0, 0, 60))
        E('Bandeja con todo en su lugar', (0, 0, H + 20), 30, 150)
        E('Sensor en su soporte', PUNTOS['ojos'], 60, 200)
        E('Sobre sus ruedas', (76, YE, 10), 150)

    # ---------------- Parte 2: el circuito (Guía 9) ----------------
    elif nombre.startswith('paso') or nombre == 'final2':
        ver('mesa', 'robot')
        hasta_etapa((4, 6, 13, 14, 15, 16), 2)
        n = 10 if nombre == 'final2' else int(nombre[4:])
        for m in range(1, n):
            ver(f'paso{m}')
        if n > 4:
            obj['puente_ENA'].hide_render = obj['puente_ENB'].hide_render = True
        if n > 3:
            obj['plug'].hide_render = False
        if n == 1:
            seg = 13
            tender((0,), 40, 0, 60)
            tender((1,), 150, 0, 90)
            tender((2,), 260, 0, 90)
            pl = [(1, 140, (-260, 150, 230), (-40, 35, H), (-255, 140, 225), (-40, 33, H), 55),
                  (141, 390, (-60, 230, 330), (10, -10, H), (-50, 225, 325), (15, -15, H), 50)]
            E('+ → interruptor', (-51, 28, H + 8), 90, 160)
            E('→ 12V del L298N', L298['12V'] + Vector((0, 2, 4)), 220, 390)
            E('− → GND del L298N', L298['GND'] + Vector((0, 2, 4)), 330, 390)
            E('5V: libre', L298['5V'] + Vector((0, 2, 4)), 240, 390)
            E('El puente de 5V se queda puesto', PUNTOS['puente5v'], 350, 390)
        elif n == 2:
            seg = 7
            tender((3,), 30, 0, 80)
            pl = [(1, 210, (-10, 220, 320), (-5, -20, H), (0, 215, 315), (-5, -20, H), 55)]
            E('GND del L298N', L298['GND'] + Vector((1, 2, 4)), 20)
            E('GND del Arduino', ard('GNDd'), 110)
        elif n == 3:
            seg = 11
            tramo(obj['plug'], [(-30, 0, 0), (-30, 0, 0), (0, 0, 0)], 150, 200)
            aparece(obj['plug'], 150)
            tender((4,), 20, 0, 60, desde=2)
            tender((5,), 90, 0, 60)
            tender((6,), 100, 0, 60, desde=2)
            pl = [(1, 330, (-330, -60, 200), (-50, -20, H), (-320, -50, 195), (-55, -25, H), 50)]
            E('Pila: + → interruptor', (-51, 5, H + 8), 40, 200)
            E('→ plug en el jack', PUNTOS['plug'], 160)
        elif n in (4, 5):
            seg = 15
            if n == 4:
                for k in ('puente_ENA', 'puente_ENB'):
                    o = obj[k]
                    llaves(o, 'location', [(20, Vector(o['casa'])), (50, Vector(o['casa']) + Vector((0, 0, 25))),
                                           (70, Vector(o['casa']) + Vector((0, -60, 60)))])
                    desaparece(o, 71)
            else:
                obj['puente_ENA'].hide_render = obj['puente_ENB'].hide_render = True
            ks = (7, 8, 9) if n == 4 else (10, 11, 12)
            km = (13, 14) if n == 4 else (15, 16)
            f0 = 90 if n == 4 else 30
            tender(ks, f0, 40, 60)
            tender(km, f0 + 170, 30, 60, desde=2)
            pl = [(1, f0 + 160, (40, 200, 300), (15, -20, H + 8), (30, 195, 295), (15, -18, H + 8), 55),
                  (f0 + 161, seg * FPS, V_DER[0] if n == 5 else (-200, -260, 260), (36, -46, H) if n == 5 else (5, -45, H),
                   (V_DER[0][0] - 10, V_DER[0][1], V_DER[0][2]) if n == 5 else (-190, -270, 255),
                   (36, -46, H) if n == 5 else (5, -45, H), 50)]
            if n == 4:
                E('Quiten los puentes de ENA y ENB', L298['ENA'] + Vector((6, 0, 4)), 1, 80)
                E('ENA → D5', ard('D5'), 140, 330)
                E('IN1 → D7', ard('D7'), 180, 330)
                E('IN2 → D8', ard('D8'), 220, 330)
                E('Motor izquierdo: OUT1 y OUT2', L298['OUT1'], 300)
            else:
                E('ENB → D6', ard('D6'), 80, 260)
                E('IN3 → D4', ard('D4'), 120, 260)
                E('IN4 → D9', ard('D9'), 160, 260)
                E('Motor derecho: OUT3 y OUT4', L298['OUT3'], 240)
        elif n == 6:
            seg = 9
            tender((17,), 30, 0, 80)
            tender((18,), 130, 0, 80)
            pl = [(1, 270, (300, -250, 300), (45, -20, H), (290, -260, 295), (50, -15, H), 50)]
            E('GND → fila −', bb('Y2'), 110)
            E('5V → fila +', bb('Z3'), 210)
        elif n == 7:
            seg = 14
            tender((19, 20, 21, 22), 30, 25, 150)
            pl = [(1, 200, (300, 230, 150), (50, 55, 85), (295, 220, 160), (50, 45, 90), 50),
                  (201, 420, (200, -250, 330), (20, -5, H), (190, -260, 325), (20, -5, H), 50)]
            E('Suben por el costado', (66, 70, H - 10), 60, 200)
            E('Echo → D3', ard('D3'), 230)
            E('Trig → D2', ard('D2'), 260)
            E('VCC → fila +', bb('Z26'), 290)
            E('GND → fila −', bb('Y23'), 320)
        elif n == 8:
            seg = 12
            aparecer_cayendo(['res_10k_a'], 20, 50, 20)
            aparecer_cayendo(['res_10k_b'], 60, 90, 20)
            tender((23,), 110, 0, 30)
            tender((24,), 160, 0, 70)
            tender((25,), 240, 0, 90)
            pl = [(1, 150, (210, 110, 200), (80, 3, HB), (205, 100, 195), (80, 3, HB), 55),
                  (151, 360, (-200, -260, 330), (10, -10, H), (-190, -270, 325), (10, -10, H), 48)]
            E('10 kΩ de H9 a H13', bb('H11'), 30, 360)
            E('10 kΩ de I5 a I9', bb('I7'), 70, 360)
            E('J5 → fila −', bb('Y5'), 135, 360)
            E('A0 → J9', bb('J9'), 230)
            E('J13 → salida del interruptor', (-51, 23, H + 8), 330)
        elif n == 9:
            seg = 13
            aparecer_cayendo(['cinta_hc05'], 10, 25, 10)
            aparecer_cayendo(['hc05'], 25, 55, 30)
            tender((26, 27, 28, 29), 90, 45, 70)
            pl = [(1, 120, (90, -110, 230), (15, -3, H), (85, -115, 225), (15, -3, H), 48),
                  (121, 390, (200, -230, 300), (25, -5, H), (190, -240, 295), (25, -5, H), 50)]
            E('HC-05 (propuesta: cinta doble faz)', PUNTOS['hc05'], 40, 120)
            E('RXD → D11', ard('D11'), 160)
            E('TXD → D10', ard('D10'), 205)
            E('VCC → fila +', bb('Z27'), 250)
            E('GND → fila −', bb('Y29'), 295)
        else:
            seg = 10
            ver('paso9')
            orbita(cam, 1, 300, Vector((0, 0, 0)), 380, 300, -110, -20, 46, hacia=(0, -5, H))
            E('Las dos baterías desconectadas', (0, 45, H + 22), 30, 300)

    # ---------------- Parte 3: los programas (Guía 10) ----------------
    elif nombre in ('usb', 'caja', 'prueba_motores', 'final'):
        ver('mesa', 'robot', 'circuito')
        hasta_etapa((4, 6, 13, 14, 15, 16), 2)
        for k in ('puente_ENA', 'puente_ENB'):
            obj[k].hide_render = True
        if nombre == 'usb':
            seg = 7
            for k in ('usb', 'usb_cable'):
                tramo_g([k], [(-40, 0, 0), (-40, 0, 0), (0, 0, 0)], 20, 60)
            for f in range(70, seg * FPS + 1):
                efectos[f] = {'led_v': True}
            pl = [(1, 210, (-300, 20, 210), (-50, -25, H - 10), (-290, 10, 205), (-50, -25, H - 10), 40)]
            E('Las dos baterías apagadas', (-51, 16, H + 10), 1, 60)
            E('USB a la computadora', PUNTOS['usb'], 40)
            E('Se enciende la luz ON', PUNTOS['on'], 80)
        else:
            alto = Vector((0, 0, 60 - ABAJO_PLACA + 0.3))
            fx = {'led_v': PUNTOS['on'] + alto}                 # la luz ON, con el robot sobre la caja
            ver('caja', 'usb', 'usb_cable')
            for k in nombres('todo', 'usb', 'usb_cable') + ['gota_palito0', 'gota_palito1', 'gota_palito2', 'gota_palito3']:
                if k in ('mesa', 'caja'):
                    continue
                o = obj[k]
                if nombre == 'caja':
                    tramo(o, [(0, 0, 0), (0, 0, 0), alto + Vector((0, 0, 60)), alto], 30, 120)
                elif nombre == 'prueba_motores':
                    o.location = Vector(o['casa']) + alto
            if nombre == 'final':
                obj['caja'].hide_render = True
                obj['usb'].hide_render = obj['usb_cable'].hide_render = True
            elif nombre == 'caja':
                tramo(obj['caja'], [(260, 0, 0), (260, 0, 0), (0, 0, 0)], 1, 25)
                aparece(obj['caja'], 1)
            for f in range(1, seg * FPS + 1):
                if nombre != 'final':
                    efectos[f] = {'led_v': True}
            if nombre == 'caja':
                seg = 6
                efectos.clear()
                for f in range(125, seg * FPS + 1):             # mientras sube, sin brillo
                    efectos[f] = {'led_v': True}
                pl = [(1, 180, (330, 300, 200), (0, 0, 80), (320, 290, 195), (0, 0, 85), 34)]
                E('Ruedas en el aire', (76, YE, ZE + 10), 130)
                E('Una caja', (0, -40, 30), 30)
            elif nombre == 'prueba_motores':
                seg = 15
                for f in range(1, seg * FPS + 1):
                    efectos[f] = {'led_v': True}
                palanca(obj, 'sw_m', 40)
                palanca(obj, 'sw_p', 55)
                v = 1.3
                t0 = 75
                tramos = []
                for vez in range(2):
                    b = t0 + vez * 180
                    tramos += [(b, b + 45, v, v), (b + 45, b + 90, -v, -v), (b + 90, b + 120, v, -v)]
                girar_ruedas(obj, tramos, seg * FPS)
                pl = [(1, 70, (-300, 120, 210), (-50, 20, H + alto.z), (-295, 110, 205), (-50, 20, H + alto.z), 40),
                      (71, 450, (380, 220, 170), (0, 0, 60), (370, 230, 175), (0, 0, 60), 45)]
                E('Enciendan las dos baterías', Vector((-51, 16, H + 10)) + alto, 20, 70)
                for vez in range(2):
                    b = t0 + vez * 180
                    E('Adelante' + ' ' * vez, Vector((76, YE + 30, ZE + 40)) + alto, b, b + 45)
                    E('Atrás' + ' ' * vez, Vector((76, YE + 30, ZE + 40)) + alto, b + 45, b + 90)
                    E('Giro' + ' ' * vez, Vector((76, YE + 30, ZE + 40)) + alto, b + 90, b + 120)
                    E('Pausa' + ' ' * vez, Vector((76, YE + 30, ZE + 40)) + alto, b + 120, b + 180)
            else:
                seg = 9
                orbita(cam, 1, 270, Vector((0, 0, 0)), 400, 240, 20, 110, 46, hacia=(0, 0, 60))
                E('Listo para manejar con la app', (0, 0, H + 25), 30)
    # ---------------- Parte 4: la app (Guía 11) ----------------
    elif nombre in ('bt', 'app_caja', 'manejar'):
        ver('mesa', 'todo', 'plug')
        hasta_etapa((4, 6, 13, 14, 15, 16), 2)
        for k in ('puente_ENA', 'puente_ENB'):
            obj[k].hide_render = True
        if nombre == 'bt':
            # Encienden los dos interruptores: la luz ON del Arduino y el LED del HC-05, que parpadea rápido mientras
            # espera (hasta el segundo 7) y lento cuando la app se conecta.
            seg = 14
            palanca(obj, 'sw_m', 30)
            palanca(obj, 'sw_p', 45)
            fx = {'led_v': PUNTOS['on'], 'led_r': PUNTOS['led_bt']}
            for f in range(1, seg * FPS + 1):
                if f < 50:
                    continue
                rapido = (f - 50) % 8 < 4
                lento = (f - 210) % 60 < 15
                efectos[f] = {'led_v': True, 'led_r': rapido if f < 210 else lento}
            pl = [(1, 210, (20, -125, 320), (0, 0, H), (18, -120, 315), (2, 0, H), 40),
                  (211, seg * FPS, (18, -120, 315), (2, 0, H), (20, -125, 320), (0, 0, H), 40)]
            E('Enciendan los dos interruptores', (-51, 16, H + 12), 15, 75)
            E('LED del HC-05: parpadea rápido', PUNTOS['led_bt'], 70, 205)
            E('Conectado: parpadea lento', PUNTOS['led_bt'], 225)
        else:
            for n in ('sw_m', 'sw_p'):
                obj[n + '_palanca'].rotation_euler = (math.radians(25), 0, 0)      # encendidos
            guion = GUION.CAJA if nombre == 'app_caja' else GUION.MANEJAR
            seg = GUION.SEG_CAJA if nombre == 'app_caja' else GUION.SEG_MANEJAR
            tray = GUION.trayecto(guion, seg)
            if nombre == 'app_caja':
                # Sobre la caja, como en la prueba de motores: solo giran las ruedas
                alto = Vector((0, 0, 60 - ABAJO_PLACA + 0.3))
                ver('caja')
                for k in nombres('todo') + ['plug'] + [f'gota_palito{i}' for i in range(4)]:
                    if k not in ('mesa', 'caja'):
                        obj[k].location = Vector(obj[k]['casa']) + alto
                fx = {'led_v': PUNTOS['on'] + alto}
                for f in range(1, seg * FPS + 1):
                    efectos[f] = {'led_v': True}
                pl = [(1, seg * FPS, (380, 220, 170), (0, 0, 60), (370, 230, 175), (0, 0, 60), 45)]
            else:
                # En el piso: todo el robot cuelga de un objeto vacío que avanza y gira; la caja hace de obstáculo
                ver('caja')
                obj['caja'].location = Vector(obj['caja']['casa']) + Vector((0, GUION.Y_CARA_CAJA + 40, 0))
                mov = bpy.data.objects.new('robot_mov', None)
                bpy.context.scene.collection.objects.link(mov)
                for k in set(nombres('todo') + [f'gota_palito{i}' for i in range(4)]):
                    if k not in ('mesa', 'caja'):
                        hijo(obj[k], mov)
                for f in range(1, seg * FPS + 1):
                    y, ang, _, _ = tray[f - 1]
                    mov.location = (0, y, 0)
                    mov.rotation_euler = (0, 0, math.radians(ang))
                    mov.keyframe_insert('location', frame=f)
                    mov.keyframe_insert('rotation_euler', frame=f)
                pl = [(1, seg * FPS, (720, -20, 430), (0, 40, 30), (720, -20, 430), (0, 40, 30), 34)]
            for f in range(1, seg * FPS + 1):
                _, _, ri, rd = tray[f - 1]
                for n, vueltas in (('I', ri), ('D', rd)):
                    o = obj[f'rueda_{n}']
                    o.rotation_euler = (-vueltas * 2 * math.pi, 0, 0)
                    o.keyframe_insert('rotation_euler', frame=f)
    else:
        raise SystemExit('Toma desconocida: ' + nombre)
    if pl:
        planos(cam, pl)
    return round(seg * FPS), etiquetas, efectos, pl, fx


TOMAS = ['piezas', 'completo360', 'revisar', 'voltear', 'motores', 'tuercas', 'ruedas', 'rueda_loca', 'sensor', 'postes', 'pila', 'horizontal',
         'bandeja', 'bandeja_postes', 'final1',
         'paso1', 'paso2', 'paso3', 'paso4', 'paso5', 'paso6', 'paso7', 'paso8', 'paso9', 'final2',
         'usb', 'caja', 'prueba_motores', 'final',
         'bt', 'app_caja', 'manejar']                                     # 'manejar' al final: deja el robot colgado

if __name__ == '__main__':
    obj = preparar()
    cam = escena((960, 540) if PRUEBA else (1280, 720) if HD720 else (1920, 1080), mesa_centro=(0, 0))
    bpy.context.scene.world.color = (0.24, 0.255, 0.275)
    for nombre in TOMAS_PEDIDAS or TOMAS:
        cuadros, etiquetas, efectos, pl, puntos_fx = toma(nombre, obj, cam)
        renderizar(SALIDA, nombre, cuadros, etiquetas, efectos, pl, cam, puntos_fx, prueba=PRUEBA)
