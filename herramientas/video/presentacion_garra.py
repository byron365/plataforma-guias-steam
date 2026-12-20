# Guion del video de presentación de la Garra robótica (versión Blender práctica, 11 sábados).
# Contenido de la guía 1, de las guías 2 a 11 práctica y de Códigos finales\Garra robótica\garra_rutina.
import os
import math
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import escena_etapas, NARANJA, AZUL, VERDE_S, MORADO

IMG = os.path.join(PLATAFORMA, 'contenido', 'garra-robotica', 'imagenes')
VID = os.path.join(VIDEOS, 'Garra robótica')
CARMIN = (190, 18, 60)          # color del proyecto
PIEZA = (59, 130, 246)          # piezas impresas
SERVO = (30, 64, 175)
OBJETO = (234, 88, 12)

# Medidas del boceto de la Guía 2 (mm): eslabón del hombro 80, del codo 70; la pinza mide unos 35
L1, L2, LP = 80, 70, 35
Z_HOMBRO = 62

# La rutina del programa final: (servo, meta) en orden; VELOCIDAD = 15 ms por grado
PASOS = [('P', 90, 'Abrir la pinza'), ('B', 30, 'Girar hacia el objeto'), ('H', 120, 'Bajar el brazo'),
         ('C', 85, 'Acercar el codo'), ('P', 30, 'Cerrar la pinza'), ('H', 80, 'Levantar'),
         ('B', 150, 'Girar hacia el vaso'), ('P', 90, 'Abrir la pinza'), ('B', 90, 'Volver al centro')]
INICIO = {'B': 90, 'H': 90, 'C': 90, 'P': 60}
VELOCIDAD = 0.015


def img(nombre):
    return os.path.join(IMG, nombre)


def rutina_estado(tt, lento=1.6):
    """Ángulos de la garra tt segundos después de presionar el botón (lento: cuánto más despacio que el real).
    Devuelve (ángulos, paso actual o -1, paso en que soltó el objeto o None)."""
    ang = dict(INICIO)
    if tt < 0:
        return ang, -1
    for k, (srv, meta, _) in enumerate(PASOS):
        dur = abs(meta - ang[srv]) * VELOCIDAD * lento
        if tt < dur:
            ang[srv] = ang[srv] + (meta - ang[srv]) * tt / max(dur, 1e-6)
            return ang, k
        tt -= dur
        ang[srv] = meta
    return ang, len(PASOS)


def duracion_rutina(lento=1.6):
    ang = dict(INICIO)
    total = 0.0
    for srv, meta, _ in PASOS:
        total += abs(meta - ang[srv]) * VELOCIDAD * lento
        ang[srv] = meta
    return total


def cinematica(B, H, C):
    """Puntos del brazo en mm: (r, z) del hombro, codo, muñeca y punta; r es la distancia horizontal al eje de la base.
    El dibujo exagera un poco los ángulos para que el movimiento se lea bien en pantalla."""
    e1 = math.radians(90 - (H - 90) * 1.8)
    e2 = e1 - math.radians(1.15 * (180 - C))
    hombro = (0.0, Z_HOMBRO)
    codo = (hombro[0] + L1 * math.cos(e1), hombro[1] + L1 * math.sin(e1))
    muneca = (codo[0] + L2 * math.cos(e2), codo[1] + L2 * math.sin(e2))
    punta = (muneca[0] + LP * math.cos(e2), muneca[1] + LP * math.sin(e2))
    return hombro, codo, muneca, punta, e2


def proyectar(cx, piso, s, B, r, z):
    """Vista oblicua: el ángulo de la base gira el brazo; lo que apunta hacia nosotros baja un poco en pantalla."""
    a = math.radians(B)
    return (cx + r * math.cos(a) * s, piso - z * s + r * math.sin(a) * 0.3 * s)


# punto donde está el objeto (la punta al terminar el paso 4) y donde está el vaso (la punta al terminar el paso 7)
_, _, _, P_OBJ, _ = cinematica(30, 120, 85)
_, _, _, P_VASO, _ = cinematica(150, 80, 85)


def garra(lienzo, t, cx, piso, s, ang, objeto='mesa', alfa=1.0, resaltar=None, caida=0.0, mesa=True):
    """Dibuja la garra con los ángulos ang = {'B','H','C','P'}.
    objeto: 'mesa', 'pinza', 'cayendo' (caida 0–1) o 'vaso'; resaltar: 'B', 'H', 'C' o 'P' para marcar una articulación."""
    B, H, C, P = ang['B'], ang['H'], ang['C'], ang['P']
    hombro, codo, muneca, punta, e2 = cinematica(B, H, C)
    pr = lambda r, z: proyectar(cx, piso, s, B, r, z)
    puntos = {}

    def dib(d):
        w = lambda n: max(2, int(n * s))
        if mesa:
            d.rounded_rectangle((cx - 175 * s, piso - 10 * s, cx + 175 * s, piso + 55 * s), radius=int(10 * s), fill=(226, 205, 170, 255))
        # vaso (lado izquierdo)
        vx, vy = proyectar(cx, piso, s, 150, P_VASO[0] + 4, 0)
        d.polygon([(vx - 22 * s, vy - 60 * s), (vx + 22 * s, vy - 60 * s), (vx + 17 * s, vy), (vx - 17 * s, vy)],
                  fill=(186, 230, 253, 200), outline=(56, 189, 248, 255))
        # objeto en la mesa o en el vaso
        ox, oy = proyectar(cx, piso, s, 30, P_OBJ[0], 0)
        cubo = lambda x, y: d.rectangle((x - 10 * s, y - 20 * s, x + 10 * s, y), fill=(*OBJETO, 255), outline=(154, 52, 18, 255), width=w(2))
        if objeto == 'mesa':
            cubo(ox, oy)
        elif objeto == 'vaso':
            cubo(vx, vy - 4 * s)
        # base y plato giratorio
        d.rectangle((cx - 30 * s, piso - 40 * s, cx + 30 * s, piso), fill=(*PIEZA, 255), outline=(30, 64, 175, 255), width=w(2))
        d.ellipse((cx - 50 * s, piso - 50 * s, cx + 50 * s, piso - 34 * s), fill=(*claro(PIEZA, 0.35), 255), outline=(30, 64, 175, 255), width=w(2))
        # pared del hombro (gira con el plato)
        hx, hy = pr(*hombro)
        d.rectangle((hx - 9 * s, hy - 8 * s, hx + 9 * s, piso - 40 * s), fill=(*claro(PIEZA, 0.2), 255))
        # eslabones
        cx_, cy_ = pr(*codo)
        mx, my = pr(*muneca)
        d.line((hx, hy, cx_, cy_), fill=(*PIEZA, 255), width=w(13))
        d.line((cx_, cy_, mx, my), fill=(*claro(PIEZA, 0.15), 255), width=w(11))
        # pinza: dos mandíbulas que se abren con P (30 = cerrada, 90 = abierta)
        abre = 3 + 11 * (P - 30) / 60
        nx, nz = -math.sin(e2), math.cos(e2)
        for lado in (-1, 1):
            r0, z0 = muneca[0] + lado * abre * 0.4 * nx, muneca[1] + lado * abre * 0.4 * nz
            r1, z1 = punta[0] + lado * abre * nx, punta[1] + lado * abre * nz
            d.line(pr(r0, z0) + pr(r1, z1), fill=(71, 85, 105, 255), width=w(6))
        # servos en cada articulación
        for (px, py) in ((hx, hy), (cx_, cy_), (mx, my)):
            d.rounded_rectangle((px - 8 * s, py - 8 * s, px + 8 * s, py + 8 * s), radius=int(3 * s), fill=(*SERVO, 255))
            d.ellipse((px - 3 * s, py - 3 * s, px + 3 * s, py + 3 * s), fill=(255, 255, 255, 255))
        d.rounded_rectangle((cx - 9 * s, piso - 30 * s, cx + 9 * s, piso - 14 * s), radius=int(3 * s), fill=(*SERVO, 255))
        tx, ty = pr(*punta)
        if objeto == 'pinza':
            cubo(tx, ty + 10 * s)
        elif objeto == 'cayendo':
            cubo(tx + (vx - tx) * caida, ty + 10 * s + (vy - 4 * s - ty - 10 * s) * caida * caida)
        puntos.update({'B': (cx, piso - 22 * s), 'H': (hx, hy), 'C': (cx_, cy_), 'P': ((mx + tx) / 2, (my + ty) / 2),
                       'objeto': (ox, oy - 10 * s), 'vaso': (vx, vy - 30 * s)})
    capa(lienzo, alfa, dib)
    if resaltar and resaltar in puntos:
        d = ImageDraw.Draw(lienzo)
        anillo(d, *puntos[resaltar], 26 * s, alfa=alfa)
    return puntos


def estado_con_objeto(tt, lento=1.6):
    """Ángulos de la rutina y dónde está el objeto."""
    ang, paso = rutina_estado(tt, lento)
    if paso <= 4:
        obj = 'mesa' if paso < 4 or ang['P'] > 40 else 'pinza'
        if paso == 4 and ang['P'] <= 40:
            obj = 'pinza'
        return ang, paso, obj, 0.0
    if paso < 7:
        return ang, paso, 'pinza', 0.0
    if paso == 7:
        f = (ang['P'] - 30) / 60
        return ang, paso, 'cayendo' if f > 0.15 else 'pinza', min(1.0, max(0.0, (f - 0.15) / 0.5))
    return ang, paso, 'vaso', 0.0


# ---------------- escenas: ¿de qué trata? ----------------
def escena_garra():
    lento = 1.4
    dur = duracion_rutina(lento)

    def dib(lienzo, t, m):
        tt = (t - 1.0) % (dur + 2.0)
        ang, paso, obj, caida = estado_con_objeto(tt, lento)
        garra(lienzo, t, 960, 810, 3.9, ang, objeto=obj, caida=caida)
        titulo_area(lienzo, 'Un brazo que agarra y suelta', CARMIN)
    return Escena('¿De qué trata?', [
        'Un brazo robótico con pinza, que agarra objetos y los lleva a otro lugar.',
        'Primero lo controlamos con perillas, y al final trabaja solo, con una rutina automática.',
    ], dib, CARMIN, entre=0.5, despues=1.5)


def escena_partes():
    orden = [('B', 'Base: gira a los lados', (80, 700)), ('H', 'Hombro: sube y baja', (80, 420)),
             ('C', 'Codo: dobla el brazo', (1350, 120)), ('P', 'Pinza: abre y cierra', (1400, 470))]
    demo = {'B': [('B', 50)], 'H': [('H', 112)], 'C': [('C', 70)], 'P': [('P', 90)]}

    def dib(lienzo, t, m):
        f = m.frase(t)
        ang = {'B': 60, 'H': 100, 'C': 95, 'P': 60}
        activa = orden[f - 1][0] if 1 <= f <= 4 else None
        if activa:
            srv, meta = demo[activa][0]
            osc = 0.5 - 0.5 * math.cos((t - m.t[f]) * 2.2)
            ang[srv] = ang[srv] + (meta - ang[srv]) * osc
        pts = garra(lienzo, t, 960, 820, 4.0, ang, objeto='mesa', resaltar=activa)

        def etiq(d):
            for k, (clave, texto, pos) in enumerate(orden):
                etiqueta(d, pts[clave], pos, texto, alfa=m.desde(k + 1, t, 0.4))
        capa(lienzo, 1, etiq)
        titulo_area(lienzo, 'Cuatro articulaciones', CARMIN)
    return Escena('¿De qué trata?', [
        'Tiene cuatro articulaciones, y cada una se mueve con un servomotor:',
        'la base gira todo el brazo hacia los lados;',
        'el hombro sube y baja el brazo;',
        'el codo dobla el antebrazo;',
        'y la pinza abre y cierra para agarrar.',
    ], dib, CARMIN, entre=0.3, despues=1.4)


# ---------------- escenas: ¿cómo funciona? ----------------
def perilla(d, cx, cy, s, giro):
    """Potenciómetro visto de frente; giro de 0 a 1."""
    d.rounded_rectangle((cx - 42 * s, cy - 42 * s, cx + 42 * s, cy + 42 * s), radius=8 * s, fill=(30, 64, 175, 255))
    d.ellipse((cx - 30 * s, cy - 30 * s, cx + 30 * s, cy + 30 * s), fill=(51, 65, 85, 255))
    a = math.radians(225 - 270 * giro)
    d.line((cx, cy, cx + 24 * s * math.cos(a), cy - 24 * s * math.sin(a)), fill=(255, 255, 255, 255), width=max(2, int(6 * s)))


def escena_comunica():
    centro = ('Arduino UNO', 'el cerebro', lambda d, x, y, t, s: icono_arduino(d, x, y, s), 0)
    entradas = [('Cuatro perillas', 'A0, A1, A2 y A3', lambda d, x, y, t, s: perilla(d, x, y, 0.8 * s, 0.5 + 0.4 * math.sin(t)), 1, AZUL),
                ('Botón de la rutina', 'D2', lambda d, x, y, t, s: icono_boton(d, x, y, 0.8 * s, presionado=(t * 1.2) % 2 < 0.3), 1, AZUL)]
    servo_ = lambda fase: (lambda d, x, y, t, s: icono_servo(d, x, y, 0.7 * s, angulo=40 * math.sin(t + fase)))
    salidas = [('Servo de la base', 'D3', servo_(0), 2, CARMIN), ('Servo del hombro', 'D5', servo_(1), 2, CARMIN),
               ('Servo del codo', 'D6', servo_(2), 2, CARMIN), ('Servo de la pinza', 'D9', servo_(3), 2, CARMIN)]
    return escena_bloques('¿Cómo funciona?', AZUL, [
        'El cerebro es un Arduino UNO.',
        'Lee cuatro perillas, una por articulación, y el botón de la rutina.',
        'Y mueve los cuatro servos.',
    ], centro, entradas, salidas)


def escena_perilla():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        giro = 0.5 + 0.5 * math.sin((t - 0.5) * 0.9)
        lectura = int(round(giro * 1023))
        angulo = int(round(15 + (165 - 15) * giro))
        a = m.desde(0, t)
        capa(lienzo, a, lambda dd: perilla(dd, 300, 360, 2.4, giro))
        capa(lienzo, a, lambda dd: dd.text((300, 520), 'Perilla del hombro (A1)', font=F_NORMAL, fill=(*TINTA, 255), anchor='mm'))
        capa(lienzo, a, lambda dd: (dd.text((760, 300), 'analogRead(A1)', font=fuente('consola.ttf', 44), fill=(*GRIS, 255), anchor='mm'),
                                    dd.text((760, 380), f'{lectura}', font=F_NUM, fill=(*AZUL, 255), anchor='mm'),
                                    dd.text((760, 460), 'de 0 a 1023', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')))
        flecha_recta(d, (960, 380), (1130, 380), GRIS, alfa=a)
        capa(lienzo, a, lambda dd: (icono_servo(dd, 1420, 330, 1.6, angulo=angulo - 90),
                                    dd.text((1420, 480), f'{angulo}°', font=F_GRANDE, fill=(*CARMIN, 255), anchor='mm')))
        b = m.desde(1, t)
        def barra(dd):
            x0, x1, y = 380, 1540, 650
            dd.rounded_rectangle((x0, y - 14, x1, y + 14), radius=14, fill=(226, 232, 240, 255))
            X = lambda g: x0 + (x1 - x0) * g / 180
            dd.rounded_rectangle((X(15), y - 14, X(165), y + 14), radius=14, fill=(*claro(VERDE, 0.4), 255))
            for g in (0, 15, 165, 180):
                dd.text((X(g), y + 44), f'{g}°', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            dd.ellipse((X(angulo) - 18, y - 18, X(angulo) + 18, y + 18), fill=(*CARMIN, 255))
            dd.text((960, y - 60), 'leer(A1, 15, 165): el hombro nunca pasa de su límite seguro', font=fuente('consolab.ttf', 36),
                    fill=(*TINTA, 255), anchor='mm')
        capa(lienzo, b, barra)
        titulo_area(lienzo, 'Las perillas y los límites seguros', AZUL)
    return Escena('¿Cómo funciona?', [
        ('Cada perilla da un número de 0 a 1023, y el Arduino lo convierte en un ángulo para su servo.',
         'Cada perilla da un número de cero a mil veintitrés, y el Arduino lo convierte en un ángulo para su servo.'),
        'Pero con un límite seguro: aunque la perilla llegue al fondo, el servo nunca pasa de ahí, para no chocar ni forzarse.',
    ], dib, AZUL, entre=0.6, despues=1.6)


def escena_fuente():
    Y = 70   # todo el dibujo baja para no tapar el título

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a = m.desde(0, t)
        # filas de arriba: fuente de 5 V → servos
        def arriba(dd):
            icono_fuente(dd, 230, 250 + Y, 1.1, texto='5 V')
            dd.text((230, 350 + Y), 'Fuente de 5 V', font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
            dd.line((400, 220 + Y, 1500, 220 + Y), fill=(220, 38, 38, 255), width=8)
            dd.line((400, 280 + Y, 1500, 280 + Y), fill=(37, 99, 235, 255), width=8)
            dd.line((300, 230 + Y, 400, 220 + Y), fill=(220, 38, 38, 255), width=6)
            dd.line((300, 270 + Y, 400, 280 + Y), fill=(37, 99, 235, 255), width=6)
            for k in range(4):
                x = 700 + k * 220
                icono_servo(dd, x, 120 + Y, 0.7, angulo=20 * math.sin(t * 2 + k))
                dd.line((x - 10, 150 + Y, x - 10, 220 + Y), fill=(220, 38, 38, 255), width=4)
                dd.line((x + 10, 150 + Y, x + 10, 280 + Y), fill=(120, 72, 40, 255), width=4)
            dd.text((1530, 220 + Y), '+', font=F_GRANDE, fill=(220, 38, 38, 255), anchor='lm')
            dd.text((1530, 280 + Y), '−', font=F_GRANDE, fill=(37, 99, 235, 255), anchor='lm')
        capa(lienzo, a, arriba)
        # filas de abajo: Arduino → perillas
        def abajo(dd):
            icono_arduino(dd, 230, 560 + Y, 1.0)
            dd.line((400, 520 + Y, 1500, 520 + Y), fill=(220, 38, 38, 255), width=8)
            dd.line((400, 580 + Y, 1500, 580 + Y), fill=(37, 99, 235, 255), width=8)
            dd.line((310, 530 + Y, 400, 520 + Y), fill=(220, 38, 38, 255), width=6)
            dd.line((310, 580 + Y, 400, 580 + Y), fill=(37, 99, 235, 255), width=6)
            for k in range(4):
                x = 700 + k * 220
                perilla(dd, x, 680 + Y, 0.8, 0.3 + 0.1 * k)
                dd.line((x - 20, 650 + Y, x - 20, 520 + Y), fill=(220, 38, 38, 255), width=4)
                dd.line((x + 20, 650 + Y, x + 20, 580 + Y), fill=(37, 99, 235, 255), width=4)
            dd.text((1530, 520 + Y), '+', font=F_GRANDE, fill=(220, 38, 38, 255), anchor='lm')
            dd.text((1530, 580 + Y), '−', font=F_GRANDE, fill=(37, 99, 235, 255), anchor='lm')
        capa(lienzo, m.desde(0, t, 0.5, 1.2), abajo)
        # GND común
        b = m.desde(1, t)
        brillo = 0.5 + 0.5 * math.sin(t * 5) if m.frase(t) == 1 else 1.0
        capa(lienzo, b, lambda dd: (dd.line((1460, 280 + Y, 1460, 580 + Y), fill=(*mezclar((37, 99, 235), AMARILLO, 0.6 * brillo), 255), width=12),
                                    dd.text((1640, 430 + Y), 'GND común', font=F_ETIQ, fill=(*TINTA, 255), anchor='mm')))
        # las filas + nunca se unen
        c = m.desde(2, t)
        capa(lienzo, c, lambda dd: (dd.line((480, 240 + Y, 480, 500 + Y), fill=(220, 38, 38, 120), width=6),
                                    dd.line((450, 340 + Y, 510, 400 + Y), fill=(220, 38, 38, 255), width=10),
                                    dd.line((510, 340 + Y, 450, 400 + Y), fill=(220, 38, 38, 255), width=10),
                                    dd.text((540, 370 + Y), 'Las filas + nunca se unen', font=F_CHICA, fill=(*ROJO, 255), anchor='lm')))
        titulo_area(lienzo, 'Una fuente aparte para los servos', AZUL)
    return Escena('¿Cómo funciona?', [
        'Cuatro servos piden más corriente de la que da el Arduino: por eso usan una fuente de 5 voltios aparte.',
        ('La regla de oro: todas las tierras, los GND, deben estar unidas. Sin GND común, los servos no entienden la señal del Arduino.',
         'La regla de oro: todas las tierras, los ge ene de, deben estar unidas. Sin tierra común, los servos no entienden la señal del Arduino.'),
        'Y nunca se unen las dos filas positivas: una tiene la fuente y la otra el Arduino.',
    ], dib, AZUL, entre=0.5, despues=1.6)


def engrane(d, cx, cy, r, giro, color, dientes=12):
    pts = []
    for k in range(dientes * 4):
        a = giro + 2 * math.pi * k / (dientes * 4)
        rr = r + (r * 0.16 if k % 4 in (1, 2) else 0)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(*color, 255), outline=(60, 40, 20, 255))
    d.ellipse((cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), fill=(80, 80, 80, 255))


def escena_engranes():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        f = 0.5 - 0.5 * math.cos(t * 1.4)          # 0 = abierta, 1 = cerrada
        g = math.radians(28) * f
        r = 110
        cx1, cx2, cy = 960 - r * 1.08, 960 + r * 1.08, 330
        a = m.desde(0, t)
        # mandíbulas: salen de cada engrane hacia abajo y giran con él
        def mandibulas(dd):
            for cx_, signo, col in ((cx1, 1, (217, 119, 6)), (cx2, -1, (34, 140, 90))):
                ang = math.radians(90) - signo * (math.radians(14) - g)
                x2 = cx_ + 330 * math.cos(ang)
                y2 = cy + 330 * math.sin(ang)
                dd.line((cx_, cy, x2, y2), fill=(*col, 255), width=40)
            engrane(dd, cx1, cy, r, -g, (245, 158, 11))
            engrane(dd, cx2, cy, r, g + math.pi / 12, (74, 190, 120))
        capa(lienzo, a, mandibulas)
        capa(lienzo, m.desde(1, t), lambda dd: (
            dd.text((cx1 - 260, cy - 40), 'Engrane motriz', font=F_ETIQ, fill=(*TINTA, 255), anchor='rm'),
            dd.text((cx1 - 260, cy + 10), '(lo mueve el servo)', font=F_CHICA, fill=(*GRIS, 255), anchor='rm'),
            dd.text((cx2 + 260, cy - 40), 'Engrane seguidor', font=F_ETIQ, fill=(*TINTA, 255), anchor='lm'),
            dd.text((cx2 + 260, cy + 10), '(gira al revés)', font=F_CHICA, fill=(*GRIS, 255), anchor='lm')))
        titulo_area(lienzo, 'La pinza de engranes', AZUL)
    return Escena('¿Cómo funciona?', [
        'La pinza tiene dos engranes iguales.',
        'El servo mueve uno, el motriz, y el otro, el seguidor, gira al revés: así las dos mitades cierran parejas.',
    ], dib, AZUL, entre=0.5, despues=1.6)


def escena_rutina():
    lento = 1.6
    dur = duracion_rutina(lento)

    def dib(lienzo, t, m):
        t0 = m.t[1] + 0.3
        tt = t - t0
        ang, paso, obj, caida = estado_con_objeto(tt, lento)
        garra(lienzo, t, 660, 810, 3.4, ang, objeto=obj, caida=caida)
        if -0.6 < tt < 0.3:
            capa(lienzo, 1, lambda dd: icono_boton(dd, 230, 200, 1.0, presionado=tt > -0.1, mano=suave((tt + 0.6) / 0.5)))

        def lista(dd):
            dd.rounded_rectangle((1240, 40, 1880, 800), radius=24, fill=(255, 255, 255, 255), outline=(*CARMIN, 255), width=5)
            dd.text((1280, 90), 'La rutina: 9 pasos', font=F_NORMAL, fill=(*TINTA, 255), anchor='lm')
            for k, (srv, meta, texto) in enumerate(PASOS):
                yy = 160 + k * 70
                if k == paso:
                    dd.rounded_rectangle((1260, yy - 30, 1860, yy + 30), radius=14, fill=(*claro(AMARILLO, 0.7), 255))
                hecho = paso > k
                dd.ellipse((1275, yy - 20, 1315, yy + 20), fill=(*(VERDE if hecho else claro(CARMIN, 0.3)), 255))
                dd.text((1295, yy), str(k + 1), font=F_CHICA, fill=(255, 255, 255, 255), anchor='mm')
                dd.text((1335, yy), texto, font=F_CHICA, fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, m.desde(1, t), lista)
        titulo_area(lienzo, 'La rutina automática', AZUL)
    return Escena('¿Cómo funciona?', [
        'Y al presionar el botón, la garra trabaja sola.',
        'Hace una rutina de nueve pasos: abre la pinza, va al objeto, lo agarra, lo lleva al vaso, lo suelta y vuelve al centro.',
        ('Cada servo se mueve grado a grado, así el movimiento es suave.',
         'Cada servo se mueve grado a grado: así el movimiento es suave.'),
    ], dib, AZUL, entre=0.4, despues=1.4, minimo=duracion_rutina(1.6) + 4.0)


# ---------------- el código ----------------
def escena_codigo():
    lineas = ['void rutina() {',
              '  mover(pinza, pP, 90);    // 1. abrir',
              '  mover(base, pB, 30);     // 2. ir al objeto',
              '  ...',
              '  mover(base, pB, 90);     // 9. volver',
              '}',
              '',
              'void loop() {',
              '  if (digitalRead(BOTON) == LOW) {',
              '    rutina();',
              '  } else {',
              '    pB = leer(A0, 0, 180);   // perillas con',
              '    pH = leer(A1, 15, 165);  // sus límites',
              '    pC = leer(A2, 15, 165);',
              '    pP = leer(A3, 30, 90);',
              '    base.write(pB);  ...',
              '  }',
              '}']

    def dib(lienzo, t, m):
        f = max(0, m.frase(t))
        tramos = [(8, 9), (8, 9), (11, 15), (0, 5)]
        ventana_codigo(lienzo, (200, 30, W - 200, ALTO_AREA - 20), lineas, 'garra_rutina.ino', tramos[f],
                       m.desde(f, t, 0.4) if f else 0.0, fnt=fuente('consola.ttf', 32))
    return Escena('¿Cómo lo construimos?', [
        'Por último, subimos el programa final. En el loop:',
        'si el botón está presionado, hace la rutina;',
        'si no, lee las cuatro perillas y mueve cada servo, dentro de sus límites.',
        ('La rutina son nueve llamadas a mover(), con los números de su tabla de posiciones.',
         'La rutina son nueve llamadas a mover, con los números de su tabla de posiciones.'),
    ], dib, VERDE_S, entre=0.3, despues=1.2)


# ---------------- el guion ----------------
def guion(trabajo):
    p1 = os.path.join(VID, 'Garra robótica - Parte 1 - Armamos la garra.mp4')
    p3 = os.path.join(VID, 'Garra robótica - Parte 3 - Subimos el programa.mp4')
    armado = Clip(p1, *CLIP_ARMADO, trabajo, 'garra_armado')
    prueba = Clip(p3, *CLIP_PRUEBA, trabajo, 'garra_prueba')
    escenas = [
        escena_logo(CARMIN),
        escena_portada('Garra robótica', 'Video de apoyo para presentar el proyecto', CARMIN, [
            'Garra robótica.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', CARMIN, ['¿De qué trata?']),
        escena_garra(),
        escena_partes(),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_comunica(),
        escena_perilla(),
        escena_fuente(),
        escena_engranes(),
        escena_rutina(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(('Guías 2, 3 y 7', 'Guías 4 a 6', 'Guías 8 y 9', 'Guías 10 y 11')),
        escena_imagenes('¿Cómo lo construimos?', [
            'En Blender diseñamos la base y el plato giratorio, con el hueco justo para cada servo;',
            'después los eslabones del brazo, y la pinza de engranes.',
        ], VERDE_S, [(img('IMAGEN 2.5.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 3.2.png'), 0, 1.0, (0.5, 0.5), 2.5),
                     (img('IMAGEN 3.3.png'), 1, 1.0, (0.5, 0.5)), (img('IMAGEN 4.3.png'), 1, 1.0, (0.5, 0.5), 2.0)],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('En Tinkercad Circuits simulamos la base y el hombro con sus perillas,', 'En Tínkercad Sércuits simulamos la base y el hombro con sus perillas,'),
            'después las cuatro articulaciones con la fuente aparte, y al final el botón de la rutina.',
        ], VERDE_S, [(img('IMAGEN 4.2S.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 5.1S.png'), 1, 1.0, (0.5, 0.5)),
                     (img('IMAGEN 6.1S.png'), 1, 1.0, (0.5, 0.5), 3.0)],
            titulo='2 · Simulación'),
        escena_clip('¿Cómo lo construimos?', [
            'Con los servos centrados, armamos la base, el plato, el brazo y la pinza.',
        ], VERDE_S, armado, titulo='3 · Armado', velocidad=2.2),
        escena_imagenes('¿Cómo lo construimos?', [
            'Conectamos las dos fuentes con su GND común, los cuatro servos, las cuatro perillas y el botón.',
        ], VERDE_S, [(img('IMAGEN 9.10A.png'), 0, 1.12, (0.5, 0.52))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Subimos el programa y probamos las perillas, una a la vez.',
            'Con la garra real medimos los límites seguros, y corregimos la rutina con objetos de verdad.',
        ], VERDE_S, prueba, titulo='4 · Pruebas', velocidad=1.6),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Por qué los servos usan una fuente aparte?',
                        'Porque cuatro servos piden más corriente de la que da el Arduino: se reiniciaría y la garra temblaría.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Para qué sirve el límite seguro?',
                        'Para que el servo nunca pase de ahí, aunque la perilla llegue al fondo: así no choca ni se fuerza.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Por qué la pinza cierra pareja?',
                        'Porque el engrane motriz mueve al seguidor en sentido contrario: las dos mitades se cierran juntas.', MORADO),
        escena_lista('Para presentar', 'Su presentación y el reto', CARMIN, [
            'Qué construimos: las cuatro articulaciones y la pinza de engranes',
            'Cómo la simulamos, la diseñamos en Blender y la armamos',
            'El piloto hace el reto de los cinco objetos, y después la rutina con el botón',
        ], intro='Para el día del reto, repártanse estas tres partes:', cierre='¡Y ensayen el reto antes de presentar!'),
        escena_final('Garra robótica', CARMIN),
    ]
    return 'Garra robótica - Video de presentación', escenas


# tramos de los videos paso a paso (segundos): se eligen mirando la hoja de contactos de cada video
CLIP_ARMADO = (170, 216)      # Parte 1: hombro, codo y su eslabón
CLIP_PRUEBA = (142, 168)      # Parte 3: una perilla a la vez
