# Guion del video de presentación del Robot con app y telemetría (versión Práctica con app, 11 sábados).
# Contenido de las guías 1 a 11 de la versión con app y de Códigos finales\Robot con app y telemetría\robot_app.
import os
import math
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import escena_etapas, NARANJA, AZUL, VERDE_S, MORADO

IMG = os.path.join(PLATAFORMA, 'contenido', 'robot-telemetria', 'imagenes')
VID = os.path.join(VIDEOS, 'Robot con app')
FUCSIA = (219, 39, 119)         # color del proyecto
CHASIS = (234, 88, 12)
VERDE_APP = (139, 195, 74)


def img(nombre):
    return os.path.join(IMG, nombre)


# ---------------- el celular con la app ----------------
def celular(d, cx, cy, s, boton=None, vel=180, bat=7.4, dist=32, estado='Conectado', orden='M,0,0', alfa=1.0):
    """La pantalla de la app de la Guía 6: conectar, estado, los cuatro botones, la velocidad y la telemetría."""
    A = lambda c: (*c, int(255 * alfa))
    w, h = 300 * s, 600 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=34 * s, fill=A((30, 41, 59)))
    x0, y0, x1, y1 = cx - w / 2 + 14 * s, cy - h / 2 + 40 * s, cx + w / 2 - 14 * s, cy + h / 2 - 40 * s
    d.rectangle((x0, y0, x1, y1), fill=A((255, 255, 255)))
    d.rectangle((x0, y0, x1, y0 + 40 * s), fill=A(VERDE_APP))
    f = lambda n: fuente('seguisb.ttf', max(8, int(n * s)))
    d.text((x0 + 10 * s, y0 + 20 * s), 'Robot con app', font=f(18), fill=A((255, 255, 255)), anchor='lm')
    d.rounded_rectangle((cx - 110 * s, y0 + 55 * s, cx + 110 * s, y0 + 88 * s), radius=4 * s, fill=A((226, 232, 240)))
    d.text((cx, y0 + 72 * s), 'Conectar con el robot', font=f(15), fill=A(TINTA), anchor='mm')
    d.text((cx, y0 + 108 * s), estado, font=f(15), fill=A(VERDE if estado == 'Conectado' else ROJO), anchor='mm')
    # cuadrícula de 3 × 3 con los cuatro botones
    for nombre, (c, r) in (('Adelante', (1, 0)), ('Izquierda', (0, 1)), ('Derecha', (2, 1)), ('Atrás', (1, 2))):
        bx = cx + (c - 1) * 88 * s
        by = y0 + 160 * s + r * 52 * s
        activo = boton == nombre
        d.rounded_rectangle((bx - 42 * s, by - 20 * s, bx + 42 * s, by + 20 * s), radius=4 * s,
                            fill=A(claro(FUCSIA, 0.3) if activo else (226, 232, 240)))
        d.text((bx, by), nombre, font=f(13), fill=A((255, 255, 255) if activo else TINTA), anchor='mm')
    yv = y0 + 330 * s
    d.text((cx, yv), f'Velocidad: {vel}', font=f(15), fill=A(TINTA), anchor='mm')
    d.line((x0 + 20 * s, yv + 30 * s, x1 - 20 * s, yv + 30 * s), fill=A((148, 163, 184)), width=max(2, int(4 * s)))
    px = x0 + 20 * s + (x1 - x0 - 40 * s) * vel / 255
    d.ellipse((px - 10 * s, yv + 20 * s, px + 10 * s, yv + 40 * s), fill=A(VERDE_APP))
    d.text((cx, yv + 72 * s), f'Batería: {bat:0.1f} V', font=f(15), fill=A(TINTA), anchor='mm')
    d.text((cx, yv + 100 * s), f'Distancia: {dist} cm', font=f(15), fill=A(TINTA), anchor='mm')
    d.text((cx, yv + 128 * s), orden, font=fuente('consola.ttf', max(8, int(14 * s))), fill=A(GRIS), anchor='mm')


# ---------------- el robot visto desde arriba ----------------
def robot(d, cx, cy, s, ang=0.0, izq=0, der=0, t=0.0, alfa=1.0):
    """Robot visto desde arriba; ang en grados (0 = mira hacia arriba). izq y der: velocidad de cada motor (−255 a 255)."""
    A = lambda c: (*c, int(255 * alfa))
    a = math.radians(ang)
    def P(x, y):                 # x a la derecha del robot, y hacia adelante
        return (cx + (x * math.cos(a) + y * math.sin(a)) * s, cy + (x * math.sin(a) - y * math.cos(a)) * s)
    def caja(x0, y0, x1, y1, color):
        d.polygon([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], fill=A(color))
    caja(-60, -70, 60, 70, CHASIS)
    caja(-48, -40, 48, 30, (30, 64, 175))                     # bandeja con Arduino
    caja(-30, 40, 30, 62, (37, 99, 235))                       # sensor al frente
    for x in (-16, 16):
        q = P(x, 62)
        d.ellipse((q[0] - 8 * s, q[1] - 8 * s, q[0] + 8 * s, q[1] + 8 * s), fill=A((226, 232, 240)))
    for lado, vel in ((-1, izq), (1, der)):
        caja(lado * 62, -30, lado * 82, 30, (31, 41, 55))           # rueda
        # rayas de la rueda que avanzan según la velocidad
        fase = (t * vel / 60.0) % 1.0
        for k in range(3):
            y = -30 + ((k / 3 + fase) % 1.0) * 60
            d.line(P(lado * 62, y) + P(lado * 82, y), fill=A((100, 116, 139)), width=max(2, int(3 * s)))
        if abs(vel) > 10:
            sgn = 1 if vel > 0 else -1
            punta = P(lado * 100, sgn * 34)
            d.line(P(lado * 100, -sgn * 20) + punta, fill=A(FUCSIA), width=max(2, int(6 * s)))
            d.polygon([punta, P(lado * 100 - 9, sgn * 20), P(lado * 100 + 9, sgn * 20)], fill=A(FUCSIA))


def burbuja(d, x, y, texto, color, alfa=1.0):
    f = fuente('consolab.ttf', 40)
    ancho = f.getlength(texto) + 44
    d.rounded_rectangle((x - ancho / 2, y - 34, x + ancho / 2, y + 34), radius=34, fill=(*color, int(255 * alfa)))
    d.text((x, y), texto, font=f, fill=(255, 255, 255, int(255 * alfa)), anchor='mm')


# ---------------- escenas: ¿de qué trata? ----------------
def escena_robot():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        # el robot avanza, gira a la derecha y vuelve a avanzar
        ciclo = t % 8
        if ciclo < 3:
            boton, izq, der, ang = 'Adelante', 180, 180, 0
            x, y = 1300, 700 - ciclo * 110
        elif ciclo < 4.2:
            boton, izq, der = 'Derecha', 180, -180
            ang = 90 * (ciclo - 3) / 1.2
            x, y = 1300, 370
        elif ciclo < 6.5:
            boton, izq, der, ang = 'Adelante', 180, 180, 90
            x, y = 1300 + (ciclo - 4.2) * 110, 370
        else:
            boton, izq, der, ang = None, 0, 0, 90
            x, y = 1300 + 2.3 * 110, 370
        orden = f'M,{izq},{der}'
        capa(lienzo, 1, lambda dd: celular(dd, 330, 480, 1.12, boton=boton, orden=orden, dist=max(5, int(60 - x / 40))))
        capa(lienzo, 1, lambda dd: robot(dd, x, y, 1.3, ang, izq, der, t))
        # mensajes que viajan
        if m.frase(t) >= 1:
            f = (t * 0.9) % 1.0
            capa(lienzo, m.desde(1, t), lambda dd: burbuja(dd, 560 + 420 * f, 300, orden, FUCSIA))
            g = (t * 0.9 + 0.5) % 1.0
            capa(lienzo, m.desde(1, t), lambda dd: burbuja(dd, 980 - 420 * g, 560, 'T,7.4,32', AZUL))
        titulo_area(lienzo, 'Un robot que se maneja con el celular', FUCSIA)
    return Escena('¿De qué trata?', [
        'Un robot con dos motores, que se maneja desde una app en el celular, hecha por nosotros en App Inventor.',
        ('El celular y el robot se hablan por Bluetooth: la app envía órdenes, y el robot responde con telemetría: el voltaje de su batería y la distancia a los obstáculos.',
         'El celular y el robot se hablan por Bluetooth: la app envía órdenes, y el robot responde con telemetría: el voltaje de su batería, y la distancia a los obstáculos.'),
    ], dib, FUCSIA, entre=0.6, despues=2.0)


# ---------------- escenas: ¿cómo funciona? ----------------
def icono_bt(d, cx, cy, s):
    d.rounded_rectangle((cx - 70 * s, cy - 32 * s, cx + 70 * s, cy + 32 * s), radius=6 * s, fill=(37, 99, 235, 255))
    d.text((cx, cy), 'HC-05', font=fuente('consolab.ttf', max(8, int(30 * s))), fill=(255, 255, 255, 255), anchor='mm')


def icono_puente_h(d, cx, cy, s):
    d.rounded_rectangle((cx - 60 * s, cy - 50 * s, cx + 60 * s, cy + 50 * s), radius=6 * s, fill=(220, 38, 38, 255))
    d.rectangle((cx - 28 * s, cy - 30 * s, cx + 28 * s, cy + 30 * s), fill=(20, 20, 20, 255))
    d.text((cx, cy), 'L298N', font=fuente('consolab.ttf', max(8, int(18 * s))), fill=(255, 255, 255, 255), anchor='mm')


def icono_ultra(d, cx, cy, s):
    d.rounded_rectangle((cx - 80 * s, cy - 40 * s, cx + 80 * s, cy + 40 * s), radius=6 * s, fill=(30, 64, 175, 255))
    for k in (-1, 1):
        d.ellipse((cx + k * 42 * s - 28 * s, cy - 28 * s, cx + k * 42 * s + 28 * s, cy + 28 * s), fill=(226, 232, 240, 255))


def icono_bateria(d, cx, cy, s, texto='7,4 V'):
    d.rounded_rectangle((cx - 70 * s, cy - 30 * s, cx + 70 * s, cy + 30 * s), radius=6 * s, fill=(22, 163, 74, 255))
    d.rectangle((cx + 70 * s, cy - 12 * s, cx + 80 * s, cy + 12 * s), fill=(22, 163, 74, 255))
    d.text((cx, cy), texto, font=fuente('segoeuib.ttf', max(8, int(28 * s))), fill=(255, 255, 255, 255), anchor='mm')


def escena_comunica():
    centro = ('Arduino UNO', 'el cerebro', lambda d, x, y, t, s: icono_arduino(d, x, y, s), 0)
    entradas = [('Bluetooth HC-05', 'D10 y D11 · órdenes de la app', lambda d, x, y, t, s: icono_bt(d, x, y, 0.7 * s), 1, AZUL),
                ('Sensor ultrasónico', 'D2 y D3 · distancia', lambda d, x, y, t, s: icono_ultra(d, x, y, 0.6 * s), 1, AZUL),
                ('Batería de los motores', 'A0 · con un divisor', lambda d, x, y, t, s: icono_bateria(d, x, y, 0.6 * s), 1, AZUL)]
    salidas = [('Puente H L298N', 'D4 a D9 · los dos motores', lambda d, x, y, t, s: icono_puente_h(d, x, y, 0.7 * s), 2, FUCSIA),
               ('Bluetooth HC-05', 'telemetría a la app', lambda d, x, y, t, s: icono_bt(d, x, y, 0.7 * s), 2, FUCSIA)]
    return escena_bloques('¿Cómo funciona?', AZUL, [
        'El cerebro del robot es un Arduino UNO.',
        'Recibe las órdenes de la app por el módulo Bluetooth, y mide la distancia y la batería.',
        'Mueve los motores con un puente H, y envía la telemetría de vuelta a la app.',
    ], centro, entradas, salidas)


def escena_protocolo():
    ordenes = [('Adelante', 180, 180), ('Derecha', 180, -180), ('Atrás', -180, -180), (None, 0, 0)]

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        k = int(max(0.0, t - m.t[1]) / 2.2) % len(ordenes) if m.frase(t) >= 1 else 0
        boton, izq, der = ordenes[k]
        if m.frase(t) < 1:
            boton, izq, der = None, 0, 0
        orden = f'M,{izq},{der}'
        capa(lienzo, 1, lambda dd: celular(dd, 300, 480, 1.12, boton=boton, orden=orden))
        def tabla(dd):
            x0, y0 = 620, 120
            dd.rounded_rectangle((x0, y0, x0 + 760, y0 + 300), radius=22, fill=(255, 255, 255, 255), outline=(*FUCSIA, 255), width=5)
            dd.text((x0 + 40, y0 + 70), 'M,izq,der', font=fuente('consolab.ttf', 50), fill=(*FUCSIA, 255), anchor='lm')
            dd.text((x0 + 40, y0 + 130), 'App → Robot: velocidad de cada motor', font=F_CHICA, fill=(*TINTA, 255), anchor='lm')
            dd.text((x0 + 40, y0 + 175), 'de −255 (atrás) a 255 (adelante)', font=F_CHICA, fill=(*GRIS, 255), anchor='lm')
            dd.text((x0 + 40, y0 + 240), orden, font=fuente('consolab.ttf', 54), fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, m.desde(0, t), tabla)
        capa(lienzo, m.desde(1, t), lambda dd: robot(dd, 1640, 270, 1.3, 0, izq, der, t))
        def tabla_t(dd):
            x0, y0 = 620, 480
            dd.rounded_rectangle((x0, y0, x0 + 760, y0 + 260), radius=22, fill=(255, 255, 255, 255), outline=(*AZUL, 255), width=5)
            dd.text((x0 + 40, y0 + 70), 'T,bat,dist', font=fuente('consolab.ttf', 50), fill=(*AZUL, 255), anchor='lm')
            dd.text((x0 + 40, y0 + 130), 'Robot → App: batería (V) y distancia (cm)', font=F_CHICA, fill=(*TINTA, 255), anchor='lm')
            dd.text((x0 + 40, y0 + 200), 'T,7.4,32', font=fuente('consolab.ttf', 54), fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, m.desde(2, t), tabla_t)
        titulo_area(lienzo, 'Los mensajes', AZUL)
    return Escena('¿Cómo funciona?', [
        ('Se hablan con mensajes de texto cortos. La app envía M, con la velocidad de cada motor: un número negativo lo hace girar hacia atrás.',
         'Se hablan con mensajes de texto cortos. La app envía eme, con la velocidad de cada motor: un número negativo lo hace girar hacia atrás.'),
        'Para avanzar, los dos motores van adelante; para girar, uno va adelante y el otro atrás.',
        ('Y el robot responde con T: la batería en voltios y la distancia en centímetros.',
         'Y el robot responde con te: la batería en voltios, y la distancia en centímetros.'),
    ], dib, AZUL, entre=0.5, despues=1.6, minimo=4 * 2.2 + 6)


def escena_timeout():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        corte = m.t[1] + 0.6                    # se cierra la app
        para = corte + 0.5 * 2.5                # TIMEOUT de 500 ms, mostrado 2,5 veces más lento
        andando = t < para
        x = 300 + min(t, para) * 70
        capa(lienzo, 1, lambda dd: robot(dd, x, 300, 1.2, 90, 180 if andando else 0, 180 if andando else 0, t))
        if t > para:
            pastilla(d, x, 160, 'se detiene solo', VERDE, fnt=F_NORMAL, ancla='c')
        # línea de tiempo de los mensajes: uno cada 100 ms
        x0, x1, y = 200, 1720, 620
        def linea(dd):
            dd.line((x0, y, x1, y), fill=(*GRIS, 255), width=4)
            dd.text((x0, y + 50), 'mensajes de la app: 10 por segundo', font=F_CHICA, fill=(*GRIS, 255), anchor='lm')
        capa(lienzo, m.desde(0, t), linea)
        escala = (x1 - x0) / max(1.0, m.dur)
        k = 0
        while k * 0.25 < min(t, corte):
            xx = x0 + k * 0.25 * escala
            d.line((xx, y - 40, xx, y), fill=FUCSIA, width=6)
            k += 1
        if t > corte:
            xc = x0 + corte * escala
            xp = x0 + para * escala
            d.text((xc, y - 80), 'se cierra la app', font=F_CHICA, fill=ROJO, anchor='mm')
            d.rectangle((xc, y - 20, x0 + min(t, para) * escala, y + 20), fill=claro(AMARILLO, 0.3))
            d.text(((xc + xp) / 2, y + 120), 'TIMEOUT = 500 ms', font=fuente('consolab.ttf', 34), fill=TINTA, anchor='mm')
        titulo_area(lienzo, 'Seguridad sin señal', AZUL)
    return Escena('¿Cómo funciona?', [
        'La app envía una orden diez veces por segundo, mientras presionamos un botón.',
        'Si el robot pierde la señal, porque la app se cierra o el celular se aleja, se detiene solo: medio segundo sin mensajes, y para los motores.',
    ], dib, AZUL, entre=0.6, despues=2.2)


def escena_fuentes():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a = m.desde(0, t)
        def motores(dd):
            icono_bateria(dd, 260, 230, 1.4, '7,4 V')
            dd.text((260, 320), 'Batería de los motores', font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
            dd.line((380, 230, 700, 230), fill=(220, 38, 38, 255), width=8)
            icono_puente_h(dd, 800, 230, 1.3)
            for k in (-1, 1):
                dd.line((880, 230, 1100, 230 + k * 80), fill=(71, 85, 105, 255), width=6)
                dd.rounded_rectangle((1100, 230 + k * 80 - 30, 1230, 230 + k * 80 + 30), radius=8, fill=(250, 204, 21, 255))
            dd.text((1170, 360), 'motores', font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
        capa(lienzo, a, motores)
        def arduino(dd):
            icono_bateria(dd, 260, 560, 1.4, '9 V')
            dd.text((260, 650), 'Pila del Arduino', font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
            dd.line((380, 560, 680, 560), fill=(220, 38, 38, 255), width=8)
            icono_arduino(dd, 800, 560, 1.1)
        capa(lienzo, m.desde(0, t, 0.5, 1.0), arduino)
        b = m.desde(1, t)
        capa(lienzo, b, lambda dd: (dd.line((800, 285, 800, 495), fill=(30, 41, 59, 255), width=8),
                                    dd.text((830, 390), 'GND común', font=F_ETIQ, fill=(*TINTA, 255), anchor='lm')))
        c = m.desde(2, t)
        def divisor(dd):
            dd.rounded_rectangle((1280, 430, 1840, 760), radius=22, fill=(255, 255, 255, 255), outline=(*AZUL, 255), width=5)
            dd.text((1560, 480), 'Divisor 10 kΩ + 10 kΩ', font=F_NORMAL, fill=(*TINTA, 255), anchor='mm')
            dd.text((1560, 560), '8,4 V ÷ 2 = 4,2 V', font=fuente('consolab.ttf', 46), fill=(*AZUL, 255), anchor='mm')
            dd.text((1560, 630), 'el Arduino aguanta hasta 5 V', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            dd.text((1560, 690), 'en A0, y luego multiplica × 2', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
        capa(lienzo, c, divisor)
        titulo_area(lienzo, 'Dos fuentes de energía', AZUL)
    return Escena('¿Cómo funciona?', [
        'El robot tiene dos fuentes separadas: una batería solo para el puente H y los motores, y una pila de nueve voltios solo para el Arduino.',
        ('Sus tierras se unen: sin GND común, el puente H no entiende las señales del Arduino.',
         'Sus tierras se unen: sin tierra común, el puente H no entiende las señales del Arduino.'),
        ('Para medir la batería, que llega a 8,4 voltios, dos resistencias iguales la dividen entre dos: el Arduino solo aguanta 5.',
         'Para medir la batería, que llega a ocho punto cuatro voltios, dos resistencias iguales la dividen entre dos: el Arduino solo aguanta cinco.'),
    ], dib, AZUL, entre=0.5, despues=1.6)


# ---------------- el código ----------------
def escena_codigo():
    lineas = ['void loop() {',
              '  // 1. Recibir mensajes letra por letra',
              '  while (bt.available()) { ... procesar(buffer); ... }',
              '',
              '  // 2. Seguridad: sin señal, detener',
              '  if (millis() - ultimoMensaje > TIMEOUT) {',
              '    motor(PWMA, AIN1, AIN2, 0);',
              '    motor(PWMB, BIN1, BIN2, 0);',
              '  }',
              '  // 3. Telemetría cada 300 ms',
              '  if (millis() - ultimaTelemetria > 300) {',
              '    float v = lectura * 5.0 / 1023 * FACTOR_BAT;',
              '    bt.print("T,"); ... bt.println(distancia());',
              '  }',
              '}']

    def dib(lienzo, t, m):
        f = max(0, m.frase(t))
        tramos = [None, (1, 2), (4, 8), (9, 13)]
        ventana_codigo(lienzo, (170, 40, W - 170, ALTO_AREA - 30), lineas, 'robot_app.ino', tramos[f],
                       m.desde(f, t, 0.4) if f else 0.0, fnt=fuente('consola.ttf', 34))
    return Escena('¿Cómo lo construimos?', [
        'Subimos el programa final al robot. El loop hace tres cosas:',
        ('recibe los mensajes de la app, letra por letra, y obedece cada orden M;',
         'recibe los mensajes de la app, letra por letra, y obedece cada orden eme;'),
        'si pasa medio segundo sin mensajes, detiene los motores;',
        'y cada 300 milisegundos envía la telemetría.',
    ], dib, VERDE_S, entre=0.3, despues=1.2)


# ---------------- el guion ----------------
def guion(trabajo):
    p1 = os.path.join(VID, 'Robot con app - Parte 1 - Armamos el robot.mp4')
    p4 = os.path.join(VID, 'Robot con app - Parte 4 - Instalamos la app y a manejar.mp4')
    armado = Clip(p1, *CLIP_ARMADO, trabajo, 'robot_armado')
    prueba = Clip(p4, *CLIP_PRUEBA, trabajo, 'robot_prueba')
    escenas = [
        escena_logo(FUCSIA),
        escena_portada('Robot con app', 'Con telemetría · Video de apoyo para presentar el proyecto', FUCSIA, [
            'Robot con app y telemetría.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', FUCSIA, ['¿De qué trata?']),
        escena_robot(),
        escena_imagenes('¿De qué trata?', [
            'El robot tiene dos pisos. Abajo, el chasis, con los dos motores, la rueda loca y el sensor de distancia.',
            'Arriba, la bandeja, con la batería de los motores, el Arduino y el puente H.',
        ], FUCSIA, [(img('IMAGEN 2.1A.png'), 0, 1.0, (0.5, 0.5))], titulo='Sus partes'),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_comunica(),
        escena_protocolo(),
        escena_timeout(),
        escena_fuentes(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(('Guías 2 y 3', 'Guías 1, 4 a 7', 'Guías 8 y 9', 'Guías 10 y 11')),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Medimos los motores y las baterías, y en Tinkercad Codeblocks diseñamos el chasis, el soporte del sensor y la bandeja.',
             'Medimos los motores y las baterías, y en Tínkercad, con bloques, diseñamos el chasis, el soporte del sensor, y la bandeja.'),
        ], VERDE_S, [(img('IMAGEN 2.3P.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 3.1P.png'), 0, 1.0, (0.5, 0.5), 3.5)],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('En Tinkercad Circuits simulamos los motores, el sensor y la batería, y las órdenes y la telemetría.',
             'En Tínkercad Sércuits simulamos los motores, el sensor y la batería, y las órdenes y la telemetría.'),
            'Después hicimos la app en App Inventor: los botones envían las órdenes, y la pantalla muestra la telemetría.',
        ], VERDE_S, [(img('IMAGEN 4.3S.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 6.26A.png'), 1, 1.0, (0.5, 0.5)),
                     (img('IMAGEN 7.5A.png'), 1, 1.0, (0.5, 0.5), 3.0)],
            titulo='2 · Simulación y app'),
        escena_clip('¿Cómo lo construimos?', [
            'Armamos los dos pisos del robot: el chasis con los motores, y la bandeja.',
        ], VERDE_S, armado, titulo='3 · Armado', velocidad=2.0),
        escena_imagenes('¿Cómo lo construimos?', [
            'Conectamos las dos fuentes, el puente H con los motores, el sensor, el divisor de la batería y el módulo Bluetooth.',
        ], VERDE_S, [(img('IMAGEN 9.10AR.png'), 0, 1.1, (0.5, 0.52))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Instalamos la app, la emparejamos con el robot, y a manejar: probamos cada botón, la telemetría, y que se detenga al cerrar la app.',
        ], VERDE_S, prueba, titulo='4 · Pruebas', velocidad=2.0),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Qué hace el robot con la orden M,180,-180?',
                        'Gira: el motor izquierdo va hacia adelante y el derecho hacia atrás.', MORADO,
                        voz_pregunta='¿Qué hace el robot con la orden eme, ciento ochenta, menos ciento ochenta?'),
        escena_pregunta('Preguntas rápidas', '¿Qué pasa si se cierra la app?',
                        'El robot se detiene solo: si pasa medio segundo sin mensajes, para los motores.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Por qué hay dos fuentes de energía?',
                        'Los motores tienen su batería y el Arduino su pila de 9 V. Sus GND se unen para que se entiendan.', MORADO,
                        voz_respuesta='Los motores tienen su batería, y el Arduino su pila de nueve voltios. Sus tierras se unen para que se entiendan.'),
        escena_lista('Para presentar', 'Su presentación', FUCSIA, [
            'El sistema: el robot y la app, cada uno con su trabajo',
            'Potencia: las dos fuentes, el puente H y la batería',
            ('Comunicación: Bluetooth, los mensajes M y T, y la parada sin señal',
             'Comunicación: Bluetooth, los mensajes eme y te, y la parada sin señal'),
            'Demostración: manejar el robot y cerrar la app',
        ], intro='Para presentar, repártanse estas cuatro partes:', cierre='¡Y ensayen una vez antes de presentar!'),
        escena_final('Robot con app y telemetría', FUCSIA),
    ]
    return 'Robot con app - Video de presentación', escenas


# tramos de los videos paso a paso (segundos): se eligen mirando la hoja de contactos de cada video
CLIP_ARMADO = (210, 240)      # Parte 1: soporte del sensor, postes, pila y el robot en el piso
CLIP_PRUEBA = (178, 202)      # Parte 4: avanza, retrocede, velocidad y se detiene al cerrar la app
