# Guion del video de presentación del Laberinto inclinable (versión práctica con Wokwi, 8 sábados).
# Contenido de las guías 1 a 8 práctica (con las guías 2 y 3 de Tinkercad) y de
# Códigos finales\Laberinto inclinable\laberinto_control.
# Este proyecto no tiene videos paso a paso: todo se cuenta con animaciones y con las imágenes de las guías.
import os
import math
import random
from collections import deque
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import escena_etapas, NARANJA, AZUL, VERDE_S, MORADO

IMG = os.path.join(PLATAFORMA, 'contenido', 'laberinto-inclinable', 'imagenes')
INDIGO = (79, 70, 229)          # color del proyecto
TABLERO = (21, 128, 61)
PARED = (20, 83, 45)
MARCO = (220, 38, 38)


def img(nombre):
    return os.path.join(IMG, nombre)


# ---------------- un laberinto de 7 × 7 casillas ----------------
def crear_laberinto(n=7, semilla=7):
    """Laberinto perfecto (un solo camino entre dos casillas). Devuelve las paredes abiertas y el camino de la salida a la meta."""
    rnd = random.Random(semilla)
    abiertas = set()
    visto = {(0, 0)}
    pila = [(0, 0)]
    while pila:
        c, f = pila[-1]
        vecinos = [(c + dc, f + df) for dc, df in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if 0 <= c + dc < n and 0 <= f + df < n and (c + dc, f + df) not in visto]
        if not vecinos:
            pila.pop()
            continue
        v = rnd.choice(vecinos)
        abiertas.add(frozenset(((c, f), v)))
        visto.add(v)
        pila.append(v)
    # camino de la salida (A1: columna 0, fila 0 abajo) a la meta (columna 6, fila 6 arriba)
    salida, meta = (0, 0), (n - 1, n - 1)
    previo = {salida: None}
    cola = deque([salida])
    while cola:
        a = cola.popleft()
        for dc, df in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b = (a[0] + dc, a[1] + df)
            if b not in previo and frozenset((a, b)) in abiertas:
                previo[b] = a
                cola.append(b)
    camino = [meta]
    while camino[-1] != salida:
        camino.append(previo[camino[-1]])
    return abiertas, camino[::-1]


ABIERTAS, CAMINO = crear_laberinto()


def canica_en(t, vel=2.2):
    """Posición de la canica (columna, fila en casillas, con decimales) y dirección en que rueda, t segundos después de salir."""
    k = t * vel
    if k >= len(CAMINO) - 1:
        c, f = CAMINO[-1]
        return (c, f), (0, 0)
    i = int(k)
    fr = suave(k - i)
    (c0, f0), (c1, f1) = CAMINO[i], CAMINO[i + 1]
    return (c0 + (c1 - c0) * fr, f0 + (f1 - f0) * fr), (c1 - c0, f1 - f0)


def laberinto(lienzo, cx, cy, lado, t_canica, alfa=1.0, inclinar=(0, 0), letras=False):
    """Tablero visto desde arriba, centrado en (cx, cy). inclinar = (dx, dy) de −1 a 1: sombra que muestra hacia dónde baja."""
    n = 7
    paso = lado / n
    x0, y0 = cx - lado / 2, cy - lado / 2
    X = lambda c: x0 + c * paso
    Y = lambda f: y0 + (n - f) * paso          # la fila 0 va abajo

    def dib(d):
        m = 26
        d.rounded_rectangle((x0 - m, y0 - m, x0 + lado + m, y0 + lado + m), radius=12, fill=(*MARCO, 255))
        d.rectangle((x0, y0, x0 + lado, y0 + lado), fill=(*claro(TABLERO, 0.55), 255))

    def sombra_(d):
        # sombra de inclinación: el lado que baja se ve más oscuro (en su propia capa, para que se mezcle)
        dx, dy = inclinar
        if abs(dx) + abs(dy) > 0.05:
            for k in range(10):
                f = k / 10
                a = int(70 * f * min(1.0, abs(dx) + abs(dy)))
                if dx:
                    xx = x0 + lado * (f if dx > 0 else 1 - f)
                    d.rectangle((min(xx, xx + (lado / 10) * (1 if dx > 0 else -1)), y0, max(xx, xx + (lado / 10) * (1 if dx > 0 else -1)), y0 + lado),
                                fill=(*TABLERO, a))
                if dy:
                    yy = y0 + lado * (1 - f if dy > 0 else f)
                    d.rectangle((x0, min(yy, yy - (lado / 10) * (1 if dy > 0 else -1)), x0 + lado, max(yy, yy - (lado / 10) * (1 if dy > 0 else -1))),
                                fill=(*TABLERO, a))

    def paredes(d):
        g = max(4, int(paso * 0.14))
        # paredes: entre casillas vecinas que no están abiertas
        for c in range(n):
            for f in range(n):
                if c + 1 < n and frozenset(((c, f), (c + 1, f))) not in ABIERTAS:
                    d.line((X(c + 1), Y(f + 1), X(c + 1), Y(f)), fill=(*PARED, 255), width=g)
                if f + 1 < n and frozenset(((c, f), (c, f + 1))) not in ABIERTAS:
                    d.line((X(c), Y(f + 1), X(c + 1), Y(f + 1)), fill=(*PARED, 255), width=g)
        d.rectangle((x0, y0, x0 + lado, y0 + lado), outline=(*PARED, 255), width=g + 2)
        # salida y meta
        d.text((X(0.5), Y(0.5)), 'S', font=F_CHICA, fill=(*PARED, 255), anchor='mm')
        mx, my = X(n - 0.5), Y(n - 0.5)
        d.ellipse((mx - paso * 0.3, my - paso * 0.3, mx + paso * 0.3, my + paso * 0.3), fill=(15, 23, 42, 255))
        if letras:
            for k in range(n):
                d.text((X(k + 0.5), y0 - 50), 'ABCDEFG'[k], font=F_CHICA, fill=(255, 255, 255, 255), anchor='mm')
        # canica
        if t_canica is not None:
            (c, f), _ = canica_en(t_canica)
            bx, by = X(c + 0.5), Y(f + 0.5)
            r = paso * 0.26
            d.ellipse((bx - r, by - r, bx + r, by + r), fill=(203, 213, 225, 255), outline=(71, 85, 105, 255), width=3)
            d.ellipse((bx - r * 0.5, by - r * 0.6, bx - r * 0.1, by - r * 0.2), fill=(255, 255, 255, 255))
    capa(lienzo, alfa, dib)
    capa(lienzo, alfa, sombra_)
    capa(lienzo, alfa, paredes)


def joystick(d, cx, cy, s, dx, dy, alfa=1.0):
    """Joystick visto desde arriba; dx, dy de −1 a 1 (dy positivo = arriba)."""
    d.rounded_rectangle((cx - 80 * s, cy - 80 * s, cx + 80 * s, cy + 80 * s), radius=10 * s, fill=(185, 28, 28, int(255 * alfa)))
    d.ellipse((cx - 62 * s, cy - 62 * s, cx + 62 * s, cy + 62 * s), fill=(55, 65, 81, int(255 * alfa)))
    kx, ky = cx + dx * 30 * s, cy - dy * 30 * s
    d.ellipse((kx - 36 * s, ky - 36 * s, kx + 36 * s, ky + 36 * s), fill=(31, 41, 55, int(255 * alfa)), outline=(100, 116, 139, int(255 * alfa)), width=max(2, int(4 * s)))


def mando(t):
    """Hacia dónde empuja el jugador: la misma dirección en que rueda la canica."""
    _, (dc, df) = canica_en(t)
    return dc, df


# ---------------- escenas: ¿de qué trata? ----------------
def escena_juego():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        tc = max(0.0, t - 0.8)
        dx, dy = mando(tc)
        laberinto(lienzo, 760, 445, 660, tc, inclinar=(dx * 0.8, dy * 0.8))
        capa(lienzo, 1, lambda dd: joystick(dd, 1500, 560, 1.3, dx * 0.8, dy * 0.8))
        segs = min(tc, (len(CAMINO) - 1) / 2.2)
        capa(lienzo, m.desde(1, t), lambda dd: (dd.text((1500, 250), f'{segs:0.1f} s', font=F_NUM, fill=(*TINTA, 255), anchor='mm'),
                                                 dd.text((1500, 340), 'cronómetro', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')))
        titulo_area(lienzo, 'Llevar la canica a la meta', INDIGO)
    return Escena('¿De qué trata?', [
        'Un laberinto con una canica. Dos servomotores inclinan el tablero, y nosotros los controlamos con un joystick.',
        'El reto: llevar la canica de la salida a la meta en el menor tiempo posible.',
    ], dib, INDIGO, entre=0.6, despues=2.0)


# ---------------- escenas: ¿cómo funciona? ----------------
def escena_comunica():
    centro = ('Arduino UNO', 'el cerebro', lambda d, x, y, t, s: icono_arduino(d, x, y, s), 0)
    entradas = [('Joystick', 'eje X en A0 · eje Y en A1',
                 lambda d, x, y, t, s: joystick(d, x, y, 0.5 * s, math.sin(t * 1.3), math.cos(t * 0.9)), 1, AZUL)]
    servo_ = lambda fase: (lambda d, x, y, t, s: icono_servo(d, x, y, 0.75 * s, angulo=25 * math.sin(t + fase)))
    salidas = [('Servo del marco', 'D9 · sigue el eje X', servo_(0), 2, INDIGO),
               ('Servo del tablero', 'D10 · sigue el eje Y', servo_(1.5), 2, INDIGO)]
    return escena_bloques('¿Cómo funciona?', AZUL, [
        'El cerebro es un Arduino UNO.',
        'Lee el joystick, que tiene dos ejes: X, de izquierda a derecha, y Y, de arriba abajo.',
        'Y mueve dos servos: el del marco sigue el eje X, y el del tablero, el eje Y.',
    ], centro, entradas, salidas)


def escena_dos_ejes():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a1 = 12 * math.sin(t * 1.3)
        a2 = 12 * math.sin(t * 1.3 + 1.6)

        def panel(dd, cx, ang, titulo, sub, color, desde):
            dd.rounded_rectangle((cx - 400, 120, cx + 400, 760), radius=30, fill=(255, 255, 255, 255), outline=(*color, 255), width=5)
            dd.text((cx, 180), titulo, font=F_MEDIA, fill=(*color, 255), anchor='mm')
            dd.text((cx, 235), sub, font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            # torres y el eje
            dd.rectangle((cx - 330, 480, cx - 290, 700), fill=(245, 158, 11, 255))
            dd.rectangle((cx + 290, 480, cx + 330, 700), fill=(245, 158, 11, 255))
            dd.rectangle((cx - 360, 700, cx + 360, 720), fill=(214, 182, 140, 255))
            r = math.radians(ang)
            L = 260
            pts = [(cx - L * math.cos(r), 470 - L * math.sin(r)), (cx + L * math.cos(r), 470 + L * math.sin(r))]
            dd.line(pts, fill=(*MARCO, 255), width=26)
            dd.line(((pts[0][0], pts[0][1] - 14), (pts[1][0], pts[1][1] - 14)), fill=(*TABLERO, 255), width=10)
            # la canica rueda hacia el lado que baja
            p = max(-1.0, min(1.0, ang / 12))
            bx = cx + 180 * p * math.cos(r)
            by = 470 + 180 * p * math.sin(r) - 38
            dd.ellipse((bx - 20, by - 20, bx + 20, by + 20), fill=(203, 213, 225, 255), outline=(71, 85, 105, 255), width=3)
            dd.text((cx, 650), desde, font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
        capa(lienzo, m.desde(0, t), lambda dd: panel(dd, 500, a1, 'Servo del marco', 'el marco gira entre las dos torres', INDIGO,
                                                  'visto de lado: adelante y atrás'))
        capa(lienzo, m.desde(1, t), lambda dd: panel(dd, 1420, a2, 'Servo del tablero', 'el tablero gira dentro del marco', AZUL,
                                                  'visto de frente: a los lados'))
        titulo_area(lienzo, 'Dos servos, dos ejes', AZUL)
    return Escena('¿Cómo funciona?', [
        'El tablero va dentro de un marco, y el marco, entre dos torres. Un servo inclina el marco hacia adelante y atrás;',
        'y el otro inclina el tablero hacia los lados. Así la canica rueda hacia donde movemos el joystick.',
    ], dib, AZUL, entre=0.5, despues=1.6)


def escena_inclinacion():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        x = 0.5 + 0.5 * math.sin((t - 0.5) * 0.9)
        lectura = int(round(x * 1023))
        ang = 75 + 30 * x
        a = m.desde(0, t)
        capa(lienzo, a, lambda dd: joystick(dd, 260, 380, 1.5, 2 * x - 1, 0))
        capa(lienzo, a, lambda dd: (dd.text((260, 560), 'Eje X (A0)', font=F_NORMAL, fill=(*TINTA, 255), anchor='mm'),
                                    dd.text((720, 300), 'analogRead(A0)', font=fuente('consola.ttf', 44), fill=(*GRIS, 255), anchor='mm'),
                                    dd.text((720, 390), f'{lectura}', font=F_NUM, fill=(*AZUL, 255), anchor='mm'),
                                    dd.text((720, 470), 'en el centro, cerca de 512', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')))
        flecha_recta(d, (930, 390), (1080, 390), GRIS, alfa=a)
        def arco(dd):
            cx, cy, r = 1440, 520, 260
            dd.pieslice((cx - r, cy - r, cx + r, cy + r), 180 + 75, 180 + 105, fill=(*claro(VERDE, 0.5), 255))
            rr = math.radians(180 + ang)
            dd.line((cx, cy, cx + r * math.cos(rr), cy + r * math.sin(rr)), fill=(*INDIGO, 255), width=10)
            dd.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(*INDIGO, 255))
            dd.text((cx, cy + 60), f'{ang:0.0f}°', font=F_GRANDE, fill=(*INDIGO, 255), anchor='mm')
        capa(lienzo, a, arco)
        capa(lienzo, m.desde(1, t), lambda dd: (
            dd.text((1440, 150), 'CENTRO ± INCLINACION', font=fuente('consolab.ttf', 40), fill=(*TINTA, 255), anchor='mm'),
            dd.text((1440, 205), '90 ± 15: de 75° a 105°', font=F_MEDIA, fill=(*VERDE_S, 255), anchor='mm')))
        if m.frase(t) >= 2:
            capa(lienzo, m.desde(2, t), lambda dd: pastilla(dd, 960, 740, 'Mucha inclinación: la canica salta las paredes', ROJO, fnt=F_MEDIA, ancla='c'))
        titulo_area(lienzo, 'Del joystick al ángulo', AZUL)
    return Escena('¿Cómo funciona?', [
        ('Cada eje del joystick da un número de 0 a 1023; en el centro, cerca de 512.',
         'Cada eje del joystick da un número de cero a mil veintitrés; en el centro, cerca de quinientos doce.'),
        ('El Arduino lo convierte en un ángulo cerca de 90 grados: con INCLINACION igual a 15, de 75 a 105.',
         'El Arduino lo convierte en un ángulo cerca de noventa grados: con una inclinación de quince, de setenta y cinco a ciento cinco.'),
        'No más, porque con mucha inclinación la canica salta las paredes.',
    ], dib, AZUL, entre=0.5, despues=1.4)


def escena_suave():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        x0, x1, y0, y1 = 300, 1500, 220, 700
        vueltas = 20
        X = lambda k: x0 + (x1 - x0) * k / vueltas
        Y = lambda g: y1 - (y1 - y0) * (g - 85) / 25
        a = m.desde(0, t)

        def ejes(dd):
            dd.line((x0, y0 - 20, x0, y1), fill=(*GRIS, 255), width=3)
            dd.line((x0, y1, x1 + 40, y1), fill=(*GRIS, 255), width=3)
            dd.line((x0, Y(105), x1, Y(105)), fill=(*ROJO, 160), width=3)
            dd.text((x1 + 20, Y(105)), 'meta 105°', font=F_CHICA, fill=(*ROJO, 255), anchor='lm')
            dd.text((x0 - 20, Y(90)), '90°', font=F_CHICA, fill=(*GRIS, 255), anchor='rm')
            dd.text(((x0 + x1) / 2, y1 + 50), 'vueltas del loop', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
        capa(lienzo, a, ejes)
        # sin suavizar: salto directo
        avance = max(0.0, t - m.t[0] - 0.8) * 4
        sin_pts = [(X(0), Y(90)), (X(1), Y(90)), (X(1), Y(105)), (X(min(vueltas, max(1, avance))), Y(105))]
        if avance > 1:
            capa(lienzo, a * (1 - 0.6 * m.desde(1, t)), lambda dd: dd.line(sin_pts, fill=(*GRIS, 255), width=5))
        capa(lienzo, a, lambda dd: dd.text((X(2), Y(108)), 'Directo: un salto', font=F_CHICA, fill=(*GRIS, 255), anchor='lm'))
        # con SUAVE = 0,2
        if m.frase(t) >= 1:
            k_max = min(vueltas, (t - m.t[1]) * 4)
            ang = 90.0
            pts = [(X(0), Y(ang))]
            for k in range(1, int(k_max) + 1):
                ang += (105 - ang) * 0.2
                pts.append((X(k), Y(ang)))
            if len(pts) > 1:
                d.line(pts, fill=INDIGO, width=7)
            for p in pts:
                d.ellipse((p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7), fill=INDIGO)
            capa(lienzo, m.desde(1, t), lambda dd: dd.text((960, 130), 'angX += (metaX - angX) * SUAVE;', font=fuente('consolab.ttf', 46),
                                                         fill=(*TINTA, 255), anchor='mm'))
            capa(lienzo, m.desde(2, t), lambda dd: dd.text((X(7), Y(96)), 'SUAVE = 0,2: avanza el 20 % de lo que falta',
                                                         font=F_CHICA, fill=(*INDIGO, 255), anchor='lm'))
        titulo_area(lienzo, 'El movimiento suave', AZUL)
    return Escena('¿Cómo funciona?', [
        'Si el servo va directo a donde marca el joystick, el tablero da saltos y la canica sale disparada.',
        'Por eso suavizamos: en cada vuelta del loop, el servo solo avanza una parte del camino.',
        ('Con SUAVE igual a 0,2, avanza el 20 por ciento de lo que le falta: rápido al principio y suave al llegar.',
         'Con suave igual a cero punto dos, avanza el veinte por ciento de lo que le falta: rápido al principio, y despacio al llegar.'),
    ], dib, AZUL, entre=0.5, despues=1.8)


# ---------------- el código ----------------
def escena_codigo():
    lineas = ['void loop() {',
              '  // 1. Leer el joystick y calcular la meta',
              '  int metaX = map(analogRead(A0), 0, 1023,',
              '                 CENTRO - INCLINACION, CENTRO + INCLINACION);',
              '  int metaY = map(analogRead(A1), 0, 1023,',
              '                 CENTRO - INCLINACION, CENTRO + INCLINACION);',
              '  // 2. Suavizar',
              '  angX += (metaX - angX) * SUAVE;',
              '  angY += (metaY - angY) * SUAVE;',
              '  // 3. Mover los servos',
              '  servoX.write(angX);',
              '  servoY.write(angY);',
              '  ...',
              '  delay(20);',
              '}']

    def dib(lienzo, t, m):
        f = max(0, m.frase(t))
        tramos = [None, (1, 5), (6, 8), (9, 13)]
        ventana_codigo(lienzo, (160, 30, W - 160, ALTO_AREA - 20), lineas, 'laberinto_control.ino', tramos[f],
                       m.desde(f, t, 0.4) if f else 0.0, fnt=fuente('consola.ttf', 34))
    return Escena('¿Cómo lo construimos?', [
        'Subimos el programa final. El loop se repite cincuenta veces por segundo:',
        'lee los dos ejes del joystick y calcula a qué ángulo debe ir cada servo;',
        'suaviza el movimiento;',
        'y mueve los dos servos.',
    ], dib, VERDE_S, entre=0.3, despues=1.2)


def escena_pruebas():
    def dib(lienzo, t, m):
        tc = max(0.0, t - 0.5)
        dx, dy = mando(tc)
        laberinto(lienzo, 620, 445, 600, tc, inclinar=(dx * 0.8, dy * 0.8))

        def tabla(dd):
            x0, y0 = 1100, 150
            dd.rounded_rectangle((x0, y0, x0 + 720, y0 + 470), radius=22, fill=(255, 255, 255, 255), outline=(*VERDE_S, 255), width=5)
            dd.text((x0 + 360, y0 + 50), 'Ajustar el control', font=F_NORMAL, fill=(*TINTA, 255), anchor='mm')
            filas = [('INCLINACION', '5 · 10 · 15 · 20'), ('SUAVE', 'si da saltos, bajarlo'), ('', 'si responde lento, subirlo'),
                     ('Sentido', 'si un eje va al revés,'), ('', 'se invierte su map')]
            for k, (a_, b_) in enumerate(filas):
                yy = y0 + 130 + k * 66
                dd.text((x0 + 40, yy), a_, font=fuente('consolab.ttf', 32), fill=(*INDIGO, 255), anchor='lm')
                dd.text((x0 + 300, yy), b_, font=F_CHICA, fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, m.desde(0, t), tabla)
        capa(lienzo, m.desde(1, t), lambda dd: pastilla(dd, 1460, 720, 'Práctica con cronómetro → ¡torneo!', NARANJA, fnt=F_MEDIA, ancla='c'))
        titulo_area(lienzo, '4 · Pruebas', VERDE_S)
    return Escena('¿Cómo lo construimos?', [
        ('Con la canica de verdad ajustamos el control: el sentido de cada eje, INCLINACION y SUAVE.',
         'Con la canica de verdad ajustamos el control: el sentido de cada eje, la inclinación, y el suavizado.'),
        'Y practicamos con cronómetro, en nuestro laberinto y en el de otro equipo, para el torneo.',
    ], dib, VERDE_S, entre=0.5, despues=1.6)


# ---------------- el guion ----------------
def guion(trabajo):
    escenas = [
        escena_logo(INDIGO),
        escena_portada('Laberinto inclinable', 'Video de apoyo para presentar el proyecto', INDIGO, [
            'Laberinto inclinable.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', INDIGO, ['¿De qué trata?']),
        escena_juego(),
        escena_imagenes('¿De qué trata?', [
            'El tablero con el laberinto va dentro de un marco rojo, y el marco, entre dos torres.',
            'Las piezas se imprimen en 3D; la base es una tabla de MDF o cartón, y los ejes, palitos de pincho.',
        ], INDIGO, [(img('IMAGEN 2.1P.png'), 0, 1.05, (0.5, 0.5))], titulo='Sus partes'),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_comunica(),
        escena_dos_ejes(),
        escena_inclinacion(),
        escena_suave(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(('Guías 2, 3 y 5', 'Guías 1 y 4', 'Guías 5 y 6', 'Guías 7 y 8')),
        escena_imagenes('¿Cómo lo construimos?', [
            'Primero dibujamos nuestro laberinto en papel, en un cuadro de siete por siete casillas.',
            ('Luego lo diseñamos en Tinkercad Codeblocks: el tablero, el marco y las torres.',
             'Luego lo diseñamos en Tínkercad, con bloques: el tablero, el marco, y las torres.'),
        ], VERDE_S, [(img('IMAGEN 2.1.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 3.1T.png'), 1, 1.0, (0.5, 0.5)),
                     (img('IMAGEN 3.2T.png'), 1, 1.0, (0.5, 0.5), 2.0), (img('IMAGEN 3.3T.png'), 1, 1.0, (0.5, 0.5), 4.0)],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('En Wokwi simulamos el joystick con un servo,', 'En Wókui simulamos el joystick con un servo,'),
            'y luego con los dos servos, probando la inclinación y el suavizado.',
        ], VERDE_S, [(img('IMAGEN 1.3.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 4.1P.png'), 1, 1.0, (0.5, 0.5))],
            titulo='2 · Simulación'),
        escena_imagenes('¿Cómo lo construimos?', [
            'Con los servos en noventa grados, armamos el laberinto.',
            ('Y conectamos los servos a una fuente de 5 voltios aparte, con el GND común, y el joystick al Arduino.',
             'Y conectamos los servos a una fuente de cinco voltios aparte, con la tierra común, y el joystick al Arduino.'),
        ], VERDE_S, [(img('IMAGEN 2.1P.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 6.7A.png'), 1, 1.12, (0.5, 0.52))],
            titulo='3 · Armado y circuito'),
        escena_codigo(),
        escena_pruebas(),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Para qué sirve el suavizado?',
                        'Para que el tablero no dé saltos: en cada vuelta, el servo avanza solo una parte del camino.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Qué pasa si la inclinación es muy grande?',
                        'La canica sale disparada y salta las paredes. Por eso la elegimos probando con la canica real.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Por qué los servos usan una fuente aparte?',
                        'Porque piden más corriente de la que da el Arduino. Y su GND se une al del Arduino.', MORADO,
                        voz_respuesta='Porque piden más corriente de la que da el Arduino. Y su tierra se une a la del Arduino.'),
        escena_lista('Para presentar', 'Su presentación: 3 minutos', INDIGO, [
            ('La idea y el diseño 3D del laberinto', 'La idea, y el diseño tres de del laberinto'),
            ('La simulación en Wokwi: inclinación y suavizado', 'La simulación en Wókui: inclinación y suavizado'),
            'El circuito y una demostración en vivo',
        ], intro='Para presentar, repártanse estas tres partes:', cierre='¡Y mucha suerte en el torneo!'),
        escena_final('Laberinto inclinable', INDIGO),
    ]
    return 'Laberinto inclinable - Video de presentación', escenas
