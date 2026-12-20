# Guion del video de presentación del Puente levadizo automático (versión Tinkercad práctica, 10 sábados).
# Contenido de las guías 1 a 3 (Tinkercad), de las guías 4 a 10 práctica y de
# Códigos finales\Puente levadizo\puente_automatico.
import os
import math
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import escena_etapas, NARANJA, AZUL, VERDE_S, MORADO

IMG = os.path.join(PLATAFORMA, 'contenido', 'puente-levadizo', 'imagenes')
VID = os.path.join(VIDEOS, 'Puente levadizo')
RIO = (3, 105, 161)            # color del proyecto
AGUA = (125, 211, 252)
LUCES = {'verde': (22, 163, 74), 'amarillo': (234, 179, 8), 'rojo': (220, 38, 38)}

# tiempos de la secuencia (del código: alarma 2 s, servos a 25 ms por grado de 90° a 35°, arriba 4 s)
T_AVISO = 2.0
T_MOVER = (90 - 35) * 0.025
T_ARRIBA = 4.0


def img(nombre):
    return os.path.join(IMG, nombre)


def orden(c):
    """Ordena una caja (x0, y0, x1, y1) para que Pillow la acepte aunque venga en espejo."""
    x0, y0, x1, y1 = c
    return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def estado(tr):
    """Estado del puente tr segundos después de detectar el barco: (luz, alarma, ángulo del servo izquierdo)."""
    if tr < 0:
        return 'verde', False, 90
    if tr < T_AVISO:
        return 'amarillo', tr < 1.5, 90
    tr -= T_AVISO
    if tr < T_MOVER:
        return 'rojo', False, 90 - (90 - 35) * tr / T_MOVER
    tr -= T_MOVER
    if tr < T_ARRIBA:
        return 'rojo', False, 35
    tr -= T_ARRIBA
    if tr < T_MOVER:
        return 'rojo', False, 35 + (90 - 35) * tr / T_MOVER
    return 'verde', False, 90


def barco_b(tr):
    """Cercanía del barco (0 = lejos, 1 = bajo el puente, 2 = ya pasó) tr segundos después de detectarlo."""
    if tr < 0:
        return max(0.0, 0.85 + tr * 0.2)
    abierto = T_AVISO + T_MOVER
    if tr < abierto:
        return 0.85
    return 0.85 + 1.25 * suave(min(1.0, (tr - abierto) / T_ARRIBA))


# ---------------- el puente visto de lado ----------------
# El río corre hacia la cámara: el barco sube por el canal entre las dos orillas y se ve más grande al acercarse.
def puente(lienzo, t, cx, y, s, angulo=90, luz='verde', alarma=False, b=None, electronica=True, alfa=1.0, onda=None):
    """Puente de lado. angulo: el del servo izquierdo (90 = abajo, 35 = arriba). b: cercanía del barco (o None).
    onda: fase (0–1) del ultrasonido que va del sensor al barco y vuelve."""
    def P(x, yy):
        return (cx + x * s, y + yy * s)

    w = lambda n: max(2, int(n * s))

    def fondo_(d):
        d.rectangle(orden(P(-760, 0) + P(760, 260)), fill=(*AGUA, 255))
        for k in range(14):
            x = -740 + k * 110 + 30 * math.sin(t * 1.2 + k)
            d.arc(P(x, 14) + P(x + 60, 40), 200, 340, fill=(56, 189, 248, 255), width=w(4))
        for lado in (-1, 1):
            d.polygon([P(lado * 760, -130), P(lado * 220, -130), P(lado * 220, 260), P(lado * 760, 260)], fill=(148, 163, 184, 255))
            d.rectangle(orden(P(lado * 760, -142) + P(lado * 220, -130)), fill=(71, 85, 105, 255))           # camino

    def barco(d):
        k = 0.35 + 0.65 * min(b, 1.0) + 0.5 * max(0.0, b - 1.0)
        yb = -10 + 40 * min(b, 1.0) + 120 * max(0.0, b - 1.0)
        Q = lambda x, yy: P(x * k, yb + yy * k)
        d.polygon([Q(-120, -50), Q(120, -50), Q(85, 0), Q(-85, 0)], fill=(255, 255, 255, 255), outline=(30, 41, 59, 255))
        d.rectangle(orden(Q(-45, -100) + Q(40, -50)), fill=(239, 68, 68, 255))
        d.line(Q(0, -100) + Q(0, -340), fill=(71, 85, 105, 255), width=w(7 * k))
        d.polygon([Q(4, -330), Q(100, -140), Q(4, -140)], fill=(254, 249, 195, 255), outline=(180, 160, 60, 255))

    def hojas(d):
        sube = math.radians(90 - angulo)
        for lado in (-1, 1):
            px, py = P(lado * 220, -136)
            ex = px - lado * 220 * s * math.cos(sube)
            ey = py - 220 * s * math.sin(sube)
            d.line((px, py, ex, ey), fill=(217, 119, 6, 255), width=w(16))
            d.ellipse((px - 10 * s, py - 10 * s, px + 10 * s, py + 10 * s), fill=(30, 64, 175, 255))
        if not electronica:
            return
        # torre del buzzer (izquierda) y torre del semáforo (derecha)
        d.rectangle(orden(P(-330, -290) + P(-250, -142)), fill=(203, 213, 225, 255), outline=(100, 116, 139, 255), width=w(3))
        icono_buzzer(d, *P(-290, -240), 0.4 * s, sonando=1.0 if alarma else 0.0)
        d.rectangle(orden(P(250, -330) + P(330, -142)), fill=(203, 213, 225, 255), outline=(100, 116, 139, 255), width=w(3))
        for k, nombre in enumerate(('rojo', 'amarillo', 'verde')):
            cy_ = -300 + k * 55
            col = LUCES[nombre] if luz == nombre else mezclar(LUCES[nombre], (60, 60, 60), 0.6)
            if luz == nombre:
                d.ellipse(P(290 - 30, cy_ - 30) + P(290 + 30, cy_ + 30), fill=(*col, 90))
            d.ellipse(P(290 - 18, cy_ - 18) + P(290 + 18, cy_ + 18), fill=(*col, 255))
        # soporte del sensor en el borde de la orilla izquierda, mirando al canal
        d.rectangle(orden(P(-262, -95) + P(-236, -5)), fill=(34, 197, 94, 255))
        for k in (-1, 1):
            d.ellipse(P(-240, -50 + k * 22 - 14) + P(-212, -50 + k * 22 + 14), fill=(226, 232, 240, 255), outline=(71, 85, 105, 255))

    def ultrasonido(d):
        f = onda % 1.0
        k = 0.35 + 0.65 * min(b, 1.0)
        x0, x1 = -205, -100 * k
        x = x0 + (x1 - x0) * (f * 2 if f < 0.5 else 2 - f * 2)
        ini, fin = (-45, 45) if f < 0.5 else (135, 225)
        d.arc(P(x - 25, -80) + P(x + 25, -20), ini, fin, fill=(168, 85, 247, 255), width=w(6))

    capa(lienzo, alfa, fondo_)
    a_barco = alfa * (1 - suave((b - 1.5) / 0.5)) if b is not None else 0
    if b is not None and b <= 1.0:
        capa(lienzo, a_barco, barco)
    capa(lienzo, alfa, hojas)
    if b is not None and b > 1.0:
        capa(lienzo, a_barco, barco)
    if onda is not None and b is not None and b < 1.0:
        capa(lienzo, alfa, ultrasonido)
    return {'orilla': P(-480, 80), 'hoja': P(-120, -136), 'semaforo': P(330, -280), 'buzzer': P(-330, -250),
            'sensor': P(-250, -5), 'servo': P(-220, -136)}


# ---------------- escenas: ¿de qué trata? ----------------
def escena_problema():
    def dib(lienzo, t, m):
        t1 = m.t[1] + 0.3
        ang = 90 if t < t1 else 90 - 55 * suave((t - t1) / 1.4)
        if t < t1:
            b = 0.85 * suave(t / max(0.1, m.fin[0]))
        else:
            b = 0.85 + 1.25 * suave((t - t1 - 1.2) / 4.0)
        puente(lienzo, t, 960, 560, 1.05, angulo=ang, b=b, electronica=False)
        if m.frase(t) == 0 and t > 1.5:
            capa(lienzo, m.desde(0, t, 0.4, 1.5), lambda dd: pastilla(dd, 960, 120, '¡No cabe!', ROJO, fnt=F_GRANDE, ancla='c'))
        titulo_area(lienzo, 'Un puente que se abre', RIO)
    return Escena('¿De qué trata?', [
        'Algunos ríos tienen barcos altos que no caben debajo de los puentes.',
        'La solución es un puente levadizo: se abre para que pase el barco.',
    ], dib, RIO, entre=0.5, despues=2.4)


def escena_partes():
    def dib(lienzo, t, m):
        f = m.frase(t)
        if f >= 3:
            tr = t - m.t[3] - 0.5
            luz, alarma, ang = estado(tr)
            b = barco_b(tr)
        else:
            luz, alarma, ang, b = 'verde', False, 90, None
        pts = puente(lienzo, t, 960, 600, 1.05, angulo=ang, luz=luz, alarma=alarma, b=b)
        orden = [('orilla', 'Orilla (adentro va el servo)', (60, 800), 0), ('hoja', 'Hoja', (560, 250), 0),
                 ('semaforo', 'Torre del semáforo', (1380, 150), 1), ('buzzer', 'Torre del buzzer', (300, 150), 1),
                 ('sensor', 'Sensor ultrasónico', (40, 520), 2)]

        def etiq(d):
            for clave, texto, pos, fr in orden:
                a = m.desde(fr, t, 0.4) * (1 - m.desde(3, t, 0.4))
                etiqueta(d, pts[clave], pos, texto, alfa=a)
        capa(lienzo, 1, etiq)
        titulo_area(lienzo, 'Nuestro puente', RIO)
    return Escena('¿De qué trata?', [
        'Nuestro puente es una maqueta: dos orillas y dos hojas que suben con servomotores.',
        'Tiene una torre con el semáforo de los carros, y otra con el buzzer de la alarma.',
        'Y un sensor ultrasónico que vigila el río.',
        'Cuando llega un barco: suena la alarma, el semáforo se pone en rojo, el puente sube, espera, y vuelve a bajar.',
    ], dib, RIO, entre=0.4, despues=6.5)


# ---------------- escenas: ¿cómo funciona? ----------------
def ultra(d, cx, cy, s):
    d.rounded_rectangle((cx - 80 * s, cy - 45 * s, cx + 80 * s, cy + 45 * s), radius=6 * s, fill=(30, 64, 175, 255))
    for k in (-1, 1):
        d.ellipse((cx + k * 42 * s - 30 * s, cy - 30 * s, cx + k * 42 * s + 30 * s, cy + 30 * s), fill=(226, 232, 240, 255),
                  outline=(100, 116, 139, 255), width=max(2, int(4 * s)))


def semaforo_ico(d, cx, cy, s, luz):
    d.rounded_rectangle((cx - 30 * s, cy - 80 * s, cx + 30 * s, cy + 80 * s), radius=10 * s, fill=(30, 41, 59, 255))
    for k, nombre in enumerate(('rojo', 'amarillo', 'verde')):
        col = LUCES[nombre] if luz == nombre else mezclar(LUCES[nombre], (60, 60, 60), 0.65)
        y = cy - 50 * s + k * 50 * s
        d.ellipse((cx - 18 * s, y - 18 * s, cx + 18 * s, y + 18 * s), fill=(*col, 255))


def escena_comunica():
    def luz_de(t):
        return ('verde', 'amarillo', 'rojo')[int(t / 1.2) % 3]
    centro = ('Arduino UNO', 'el cerebro', lambda d, x, y, t, s: icono_arduino(d, x, y, s), 0)
    entradas = [('Sensor ultrasónico', 'TRIG 7 · ECHO 8', lambda d, x, y, t, s: ultra(d, x, y, 0.75 * s), 1, AZUL)]
    salidas = [('Semáforo', 'D2, D3 y D4', lambda d, x, y, t, s: semaforo_ico(d, x, y, 0.5 * s, luz_de(t)), 2, RIO),
               ('Buzzer', 'D5 · la alarma', lambda d, x, y, t, s: icono_buzzer(d, x, y, 0.7 * s, sonando=float((t * 1.5) % 2 < 1)), 2, RIO),
               ('Servo izquierdo', 'D9 · una hoja', lambda d, x, y, t, s: icono_servo(d, x, y, 0.7 * s, angulo=50 * (math.sin(t) > 0)), 2, RIO),
               ('Servo derecho', 'D10 · la otra hoja', lambda d, x, y, t, s: icono_servo(d, x, y, 0.7 * s, angulo=50 * (math.sin(t) > 0)), 2, RIO)]
    return escena_bloques('¿Cómo funciona?', AZUL, [
        'El cerebro es un Arduino UNO.',
        'Lee el sensor ultrasónico, que mide a qué distancia está el barco.',
        'Y controla el semáforo, el buzzer, y los dos servos de las hojas.',
    ], centro, entradas, salidas)


def escena_ultrasonido():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a = m.desde(0, t)
        capa(lienzo, a, lambda dd: ultra(dd, 300, 400, 1.6))
        bxp = 1350 + 120 * math.sin(t * 0.5)
        def barco(dd):
            dd.polygon([(bxp - 120, 420), (bxp + 140, 420), (bxp + 100, 480), (bxp - 90, 480)], fill=(255, 255, 255, 255), outline=(30, 41, 59, 255))
            dd.rectangle((bxp - 50, 360, bxp + 40, 420), fill=(239, 68, 68, 255))
            dd.line((bxp, 360, bxp, 200), fill=(71, 85, 105, 255), width=7)
        capa(lienzo, a, barco)
        # el sonido va y vuelve
        f = (t * 0.45) % 1.0
        x0, x1 = 440, bxp - 125
        if f < 0.5:
            x = x0 + (x1 - x0) * f * 2
            d.arc((x - 40, 340, x + 40, 460), -45, 45, fill=(168, 85, 247), width=7)
        else:
            x = x1 - (x1 - x0) * (f - 0.5) * 2
            d.arc((x - 40, 340, x + 40, 460), 135, 225, fill=(168, 85, 247), width=7)
        dist = (bxp - 125 - 440) / 30
        capa(lienzo, m.desde(1, t), lambda dd: dd.text((960, 640), 'distancia = tiempo × 0,034 ÷ 2', font=fuente('consolab.ttf', 54),
                                                    fill=(*TINTA, 255), anchor='mm'))
        capa(lienzo, m.desde(2, t), lambda dd: dd.text((960, 740), '÷ 2: el sonido va y vuelve', font=F_MEDIA, fill=(*MORADO, 255), anchor='mm'))
        d.text((300, 540), 'HC-SR04', font=F_NORMAL, fill=GRIS, anchor='mm')
        titulo_area(lienzo, 'Cómo mide la distancia', AZUL)
    return Escena('¿Cómo funciona?', [
        'El sensor funciona como un murciélago: lanza un sonido muy agudo, que no escuchamos, y espera el eco.',
        'Midiendo cuánto tarda en volver, el Arduino calcula la distancia.',
        'Se divide entre dos porque el sonido va hasta el barco y regresa.',
    ], dib, AZUL, despues=1.4)


def escena_secuencia():
    pasos = [('1', 'Amarillo y alarma', 'amarillo'), ('2', 'Rojo: alto a los carros', 'rojo'),
             ('3', 'Sube, espera y baja', 'rojo'), ('4', 'Verde: paso libre', 'verde')]

    def dib(lienzo, t, m):
        # la secuencia avanza al ritmo de la voz: cada paso empieza con su frase
        total = 2 * T_MOVER + T_ARRIBA
        if t < m.t[1]:
            tr = (t - m.t[1]) * 0.6
        elif t < m.t[2]:
            tr = min(T_AVISO - 0.01, t - m.t[1])
        elif t < m.t[3]:
            tr = T_AVISO
        elif t < m.t[4]:
            tr = T_AVISO + min(total - 0.01, (t - m.t[3]) * total / (m.fin[3] - m.t[3] + 0.2))
        else:
            tr = T_AVISO + total + 1
        luz, alarma, ang = estado(tr)
        puente(lienzo, t, 700, 600, 0.82, angulo=ang, luz=luz, alarma=alarma, b=barco_b(tr), onda=(t * 0.8) if tr < 0.3 else None)
        # lista de pasos a la derecha
        actual = m.frase(t) - 1
        def lista(dd):
            dd.rounded_rectangle((1340, 150, 1860, 720), radius=24, fill=(255, 255, 255, 255), outline=(*RIO, 255), width=5)
            dd.text((1380, 200), 'Cuando hay un barco:', font=F_NORMAL, fill=(*TINTA, 255), anchor='lm')
            for k, (n, texto, col) in enumerate(pasos):
                yy = 290 + k * 110
                if k == actual:
                    dd.rounded_rectangle((1360, yy - 42, 1840, yy + 42), radius=16, fill=(*claro(AMARILLO, 0.7), 255))
                dd.ellipse((1380, yy - 26, 1432, yy + 26), fill=(*LUCES[col], 255))
                dd.text((1406, yy), n, font=F_CHICA, fill=(255, 255, 255, 255), anchor='mm')
                dd.text((1455, yy), texto, font=F_CHICA, fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, m.desde(0, t), lista)
        if tr < 0.3:
            pastilla(ImageDraw.Draw(lienzo), 420, 120, '¿Hay un barco cerca?', MORADO, fnt=F_MEDIA, ancla='c')
        titulo_area(lienzo, 'La secuencia del puente', AZUL)
    return Escena('¿Cómo funciona?', [
        'El Arduino mide la distancia una y otra vez. Cuando hay un barco cerca:',
        'primero avisa: luz amarilla y alarma;',
        'después, luz roja: alto a los carros;',
        'el puente sube, espera cuatro segundos con el barco pasando, y baja;',
        'y al final, luz verde: paso libre.',
    ], dib, AZUL, entre=0.3, despues=1.6)


def escena_espejo():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a_srv = 90 - 55 * (0.5 + 0.5 * math.sin(t * 0.9))
        for lado, cx in ((-1, 620), (1, 1300)):
            ang = a_srv if lado < 0 else 180 - a_srv
            sube = math.radians(90 - a_srv)
            px, py = cx, 520
            ex = px - lado * 300 * math.cos(sube)
            ey = py - 300 * math.sin(sube)
            d.rectangle((min(px, px + lado * 260), py, max(px, px + lado * 260), py + 140), fill=(148, 163, 184))
            d.line((px, py, ex, ey), fill=(217, 119, 6), width=18)
            d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=(30, 64, 175))
            nombre = 'izq.write(a)' if lado < 0 else 'der.write(180 - a)'
            d.text((px + lado * 130, 720), nombre, font=fuente('consolab.ttf', 40), fill=TINTA, anchor='mm')
            d.text((px + lado * 130, 790), f'{int(round(ang))}°', font=F_GRANDE, fill=(MORADO if lado > 0 else AZUL), anchor='mm')
        capa(lienzo, m.desde(1, t), lambda dd: pastilla(dd, 960, 150, 'moverPuente(): de grado en grado, cada 25 ms', VERDE_S,
                                                     fnt=F_MEDIA, ancla='c'))
        titulo_area(lienzo, 'Dos hojas en espejo', AZUL)
    return Escena('¿Cómo funciona?', [
        ('Las hojas giran en sentidos contrarios, porque los servos se miran: a uno le damos el ángulo a, y al otro, 180 menos a.',
         'Las hojas giran en sentidos contrarios, porque los servos se miran: a uno le damos el ángulo a, y al otro, ciento ochenta menos a.'),
        'Y suben de grado en grado, con una pequeña pausa entre cada uno: así el puente sube despacio.',
    ], dib, AZUL, entre=0.6, despues=1.8)


# ---------------- el código ----------------
def escena_codigo():
    lineas = ['void secuenciaPuente() {',
              '  // 1. Aviso: amarillo + alarma',
              '  digitalWrite(VERDE, LOW);',
              '  digitalWrite(AMARILLO, HIGH);',
              '  tone(BUZZER, 1000, 1500);',
              '  delay(2000);',
              '  // 2. Alto a los carros',
              '  digitalWrite(AMARILLO, LOW);',
              '  digitalWrite(ROJO, HIGH);',
              '  // 3. Subir, esperar y bajar',
              '  moverPuente(90, ANGULO_ARRIBA);',
              '  delay(TIEMPO_ARRIBA);',
              '  moverPuente(ANGULO_ARRIBA, 90);',
              '  // 4. Paso libre',
              '  digitalWrite(ROJO, LOW);',
              '  digitalWrite(VERDE, HIGH);',
              '}']

    def dib(lienzo, t, m):
        f = max(0, m.frase(t))
        tramos = [None, (1, 8), (9, 15)]
        ventana_codigo(lienzo, (200, 30, W - 200, ALTO_AREA - 20), lineas, 'puente_automatico.ino', tramos[f],
                       m.desde(f, t, 0.4) if f else 0.0, fnt=fuente('consola.ttf', 32))
    return Escena('¿Cómo lo construimos?', [
        ('Por último, subimos el programa. El loop mide la distancia, y si hay un barco, llama a secuenciaPuente():',
         'Por último, subimos el programa. El lup mide la distancia, y si hay un barco, llama a la secuencia del puente:'),
        'primero el aviso y el alto a los carros;',
        'después sube, espera, baja, y da paso libre.',
    ], dib, VERDE_S, entre=0.3, despues=1.2)


# ---------------- el guion ----------------
def guion(trabajo):
    p1 = os.path.join(VID, 'Puente levadizo - Parte 1 - Armamos el puente.mp4')
    p3 = os.path.join(VID, 'Puente levadizo - Parte 3 - Subimos el programa y probamos.mp4')
    armado = Clip(p1, *CLIP_ARMADO, trabajo, 'puente_armado')
    prueba = Clip(p3, *CLIP_PRUEBA, trabajo, 'puente_prueba')
    escenas = [
        escena_logo(RIO),
        escena_portada('Puente levadizo automático', 'Video de apoyo para presentar el proyecto', RIO, [
            'Puente levadizo automático.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', RIO, ['¿De qué trata?']),
        escena_problema(),
        escena_partes(),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_comunica(),
        escena_ultrasonido(),
        escena_secuencia(),
        escena_espejo(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(('Guías 2 y 3', 'Guías 4 a 6', 'Guías 7 y 8', 'Guías 9 y 10')),
        escena_imagenes('¿Cómo lo construimos?', [
            ('En Tinkercad Codeblocks diseñamos una orilla y una hoja, y sacamos su copia en espejo;',
             'En Tínkercad, con bloques, diseñamos una orilla y una hoja, y sacamos su copia en espejo;'),
            'después, las torres del semáforo y del buzzer, y el soporte del sensor.',
        ], VERDE_S, [(img('IMAGEN 2.3T.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 2.4T.png'), 0, 1.0, (0.5, 0.5), 2.5),
                     (img('IMAGEN 3.1T.png'), 1, 1.0, (0.5, 0.5)), (img('IMAGEN 2.1T.png'), 1, 1.0, (0.5, 0.5), 2.5)],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('En Tinkercad Circuits simulamos el semáforo y la alarma,', 'En Tínkercad Sércuits simulamos el semáforo y la alarma,'),
            'luego las hojas con los servos, y al final el sensor: el puente automático.',
        ], VERDE_S, [(img('IMAGEN 4.2P.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 5.1P.png'), 1, 1.0, (0.5, 0.5)),
                     (img('IMAGEN 6.1P.png'), 1, 1.0, (0.5, 0.5), 2.5)],
            titulo='2 · Simulación'),
        escena_clip('¿Cómo lo construimos?', [
            'Con las piezas impresas armamos el puente: los servos centrados, las hojas, las torres y el sensor.',
        ], VERDE_S, armado, titulo='3 · Armado', velocidad=1.5),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Conectamos el semáforo, el buzzer, el sensor y los servos, con un eliminador de 9 voltios.',
             'Conectamos el semáforo, el buzzer, el sensor y los servos, con un eliminador de nueve voltios.'),
        ], VERDE_S, [(img('IMAGEN 8.11A.png'), 0, 1.12, (0.5, 0.52))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Con el barco ajustamos la distancia y el ángulo, y probamos cinco pasadas seguidas sin fallar.',
        ], VERDE_S, prueba, titulo='4 · Pruebas', velocidad=1.6),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Cómo sabe el puente que viene un barco?',
                        'El sensor ultrasónico lanza un sonido y mide cuánto tarda el eco: así calcula la distancia.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Por qué un servo recibe 180 − a?',
                        'Porque los servos se miran: para que las hojas suban juntas, una gira al revés de la otra.', MORADO,
                        voz_pregunta='¿Por qué un servo recibe ciento ochenta menos a?'),
        escena_pregunta('Preguntas rápidas', '¿Para qué sirve la luz amarilla?',
                        'Es el aviso: junto con la alarma, avisa a los carros antes de cerrarles el paso.', MORADO),
        escena_lista('Para presentar', 'Su presentación: 3 minutos', RIO, [
            '¿Qué es un puente levadizo y para qué sirve?',
            ('Cómo diseñamos las piezas en Tinkercad', 'Cómo diseñamos las piezas en Tínkercad'),
            'Cómo lo simulamos antes de armarlo',
            'Demostración en vivo con el barco',
        ], intro='Para presentar, repártanse estas cuatro partes:', cierre='¡Y ensayen una vez antes de presentar!'),
        escena_final('Puente levadizo automático', RIO),
    ]
    return 'Puente levadizo - Video de presentación', escenas


# tramos de los videos paso a paso (segundos): se eligen mirando la hoja de contactos de cada video
CLIP_ARMADO = (180, 216)      # Parte 1: servo en la orilla, brazo y hoja
CLIP_PRUEBA = (134, 160)      # Parte 3: barco, amarillo, rojo y las hojas suben
