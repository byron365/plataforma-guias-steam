# Guion del video de presentación del Dispensador doble: cereal y líquido (versión doble práctica, 10 sábados).
# Contenido de las guías 1 (Tinkercad), 2 y 3 doble, 4 a 10 doble práctica y de
# Códigos finales\Dispensador de comida\dispensador_doble_final. Usa el dibujo del dispensador de
# presentacion_dispensador.py y le agrega el lado del líquido.
import os
import math
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import (dispensador, escena_problema, escena_horario, escena_etapas,
                                      NARANJA, AZUL, VERDE_S, MORADO, IMG)

VID = os.path.join(VIDEOS, 'Dispensador doble')
AGUA = (96, 165, 250)


def img(nombre):
    return os.path.join(IMG, nombre)


# ---------------- el lado del líquido ----------------
def lado_liquido(lienzo, cx, piso, s, bomba=False, chorro=None, nivel=0.0, alfa=1.0, t=0.0):
    """Torre del líquido, vaso, recipiente con la bomba y la manguera, a la derecha del dispensador del cereal
    (mismo cx, piso y s). chorro: (segundos desde que se encendió la bomba, segundos encendida). nivel: 0–1 del vaso."""
    def P(x, y):
        return (cx + x * s, piso + y * s)

    def R(x0, y0, x1, y1):
        a, b = P(x0, y0), P(x1, y1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    TORRE, TORRE_O = (59, 130, 246), (30, 80, 180)

    def dib(d):
        d.rectangle(R(240, -14, 680, 0), fill=(217, 185, 140), outline=(170, 135, 90), width=3)
        # torre del líquido: pie, pared y brazo con el agujero de la manguera
        d.rectangle(R(320, -26, 500, -14), fill=TORRE, outline=TORRE_O, width=2)
        d.rectangle(R(478, -390, 500, -14), fill=TORRE, outline=TORRE_O, width=2)
        d.rectangle(R(370, -390, 500, -374), fill=TORRE, outline=TORRE_O, width=2)
        # recipiente con agua y la bomba sumergida
        d.rectangle(R(530, -150, 660, -14), fill=(226, 240, 252), outline=(120, 160, 200), width=3)
        d.rectangle(R(533, -110, 657, -17), fill=mezclar((226, 240, 252), AGUA, 0.55))
        d.rounded_rectangle(R(560, -50, 610, -20), radius=int(8 * s), fill=(40, 40, 40))
        if bomba:
            for k in range(4):
                f = (t * 1.3 + k / 4) % 1
                x, y = 600 + 20 * math.sin(k * 2.1), -50 - f * 55
                d.ellipse(R(x - 4, y - 4, x + 4, y + 4), outline=(255, 255, 255), width=2)
        # manguera: de la bomba, sube, pasa por la torre y baja por el brazo hasta el vaso
        d.line([P(585, -50), P(585, -175), P(560, -420), P(489, -420), P(392, -400), P(392, -372)],
               fill=(203, 213, 225), width=max(4, int(9 * s)), joint='curve')
        # chorro
        if chorro:
            desde, dura = chorro
            fin = min(desde, dura)
            corte = max(0.0, desde - dura)
            y0 = -366 + 900 * corte * corte
            y1 = min(-100 + 90 * nivel, -366 + 900 * fin * fin)
            if y1 > y0:
                d.line([P(392, y0), P(392, y1)], fill=AGUA, width=max(3, int(8 * s)))
        # vaso
        d.polygon([P(345, -125), P(439, -125), P(430, -26), P(354, -26)], fill=(240, 248, 255), outline=(120, 160, 200))
        if nivel > 0:
            ya = -30 - 90 * nivel
            d.polygon([P(355 - 4 * nivel, ya), P(429 + 4 * nivel, ya), P(430, -28), P(354, -28)], fill=AGUA)
    capa(lienzo, alfa, dib)
    return {'torre_liquido': P(489, -300), 'manguera': P(560, -300), 'vaso': P(392, -70), 'recipiente': P(640, -90),
            'bomba': P(585, -35), 'punta': P(392, -372)}


def doble(lienzo, t, cx, piso, s, cereal=None, liquido=None, led=False, sonido=0.0, monton=0.0, nivel=0.0):
    """Los dos lados juntos. cereal / liquido: (segundos desde que empezó, segundos que dura) o None."""
    apertura, flujo = 0.0, None
    if cereal:
        desde, dura = cereal
        apertura = suave(desde / 0.4) * (1 - suave((desde - dura) / 0.4))
        flujo = (desde, dura) if desde > 0 else None
    bomba, chorro = False, None
    if liquido:
        desde, dura = liquido
        bomba = 0 < desde < dura
        chorro = (desde, dura) if desde > 0 else None
    pts = dispensador(lienzo, cx, piso, s, apertura=apertura, flujo=flujo, monton=monton, led=led, sonido=sonido)
    pts.update(lado_liquido(lienzo, cx, piso, s, bomba=bomba, chorro=chorro, nivel=nivel, t=t))
    return pts


# ---------------- escenas propias ----------------
def escena_partes():
    def dib(lienzo, t, m):
        c0, c1 = m.t[2] + 0.3, m.fin[2]
        l0, l1 = m.t[3] + 1.0, m.fin[3]
        cereal = (t - c0, c1 - c0) if t > c0 else None
        liquido = (t - l0, l1 - l0) if t > l0 else None
        monton = 0.6 * suave((t - c0 - 0.5) / (c1 - c0))
        nivel = 0.7 * suave((t - l0 - 0.6) / (l1 - l0))
        pts = doble(lienzo, t, 560, 840, 1.2, cereal=cereal, liquido=liquido, monton=monton, nivel=nivel)
        orden = [('botella', 'Botella del cereal', (90, 200), 1), ('embudo', 'Embudo', (90, 330), 1),
                 ('compuerta', 'Compuerta', (90, 430), 2), ('servo', 'Servo', (735, 540), 2),
                 ('plato', 'Plato', (735, 690), 2),
                 ('manguera', 'Manguera', (1450, 380), 3), ('vaso', 'Vaso', (1080, 550), 3),
                 ('recipiente', 'Recipiente con la bomba', (1430, 610), 3),
                 ('arduino', 'Arduino', (50, 680), 4), ('protoboard', 'Protoboard', (290, 600), 4)]

        def etiq(d):
            for clave, texto, pos, frase in orden:
                etiqueta(d, pts[clave], pos, texto, alfa=m.desde(frase, t, 0.4))
        capa(lienzo, 1, etiq)
        titulo_area(lienzo, 'Sus partes', NARANJA)
    return Escena('¿De qué trata?', [
        'Tiene dos lados.',
        'Del lado del cereal, el cereal baja de una botella por un embudo,',
        'y una compuerta, movida por un servo, deja caer una porción en el plato.',
        'Del lado del líquido, una mini bomba, dentro de un recipiente, empuja el líquido por una manguera hasta el vaso.',
        'El Arduino y la protoboard van del lado del cereal, lejos del líquido.',
    ], dib, NARANJA, entre=0.3, despues=1.2)


def escena_comunica():
    def boton(color):
        return lambda d, x, y, t, s: icono_boton(d, x, y, 0.85 * s, presionado=(t * 1.2) % 2 < 0.3)
    centro = ('Arduino UNO', 'el cerebro', lambda d, x, y, t, s: icono_arduino(d, x, y, s), 0)
    entradas = [('Botón cereal', 'pin 2 · C', boton(AZUL), 1, AZUL),
                ('Botón líquido', 'pin 3 · L', boton(AZUL), 1, AZUL)]
    salidas = [('Servo', 'pin 9 · compuerta', lambda d, x, y, t, s: icono_servo(d, x, y, 0.8 * s, angulo=70 * (math.sin(t * 2) > 0)), 2, NARANJA),
               ('LED', 'pin 4 · aviso', lambda d, x, y, t, s: icono_led(d, x, y - 8 * s, 0.75 * s, encendido=(t * 1.3) % 2 < 1), 2, NARANJA),
               ('Buzzer', 'pin 5 · sonido', lambda d, x, y, t, s: icono_buzzer(d, x, y, 0.7 * s, sonando=float((t * 1.5) % 2 < 1)), 2, NARANJA),
               ('Relé y bomba', 'pin 8 · líquido', lambda d, x, y, t, s: icono_rele(d, x, y, 0.75 * s, encendido=(t * 0.8) % 2 < 1), 3, NARANJA)]
    return escena_bloques('¿Cómo funciona?', AZUL, [
        'El cerebro es un Arduino UNO.',
        ('Recibe dos botones: el del cereal, en el pin 2, y el del líquido, en el pin 3.',
         'Recibe dos botones: el del cereal, en el pin dos, y el del líquido, en el pin tres.'),
        ('Controla el servo de la compuerta, en el pin 9; el LED, en el 4; y el buzzer, en el 5.',
         'Controla el servo de la compuerta, en el pin nueve; el led, en el cuatro; y el búzer, en el cinco.'),
        ('Y la bomba, a través de un relé, en el pin 8.', 'Y la bomba, a través de un relé, en el pin ocho.'),
    ], centro, entradas, salidas)


def escena_rele():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        senal_on = t > m.t[1] + 0.8
        cerrado = t > m.t[2]
        # Arduino
        capa(lienzo, m.desde(0, t), lambda dd: icono_arduino(dd, 300, 420, 1.3))
        d.text((300, 600), 'Arduino · pin 8', font=F_MEDIA, fill=TINTA, anchor='mm')
        # relé grande: bobina e interruptor
        caja = (700, 170, 1220, 700)
        a_rel = m.desde(1, t)
        def rele(dd):
            dd.rounded_rectangle(caja, radius=30, fill=(239, 246, 255, 255), outline=(*AZUL, 255), width=6)
            dd.text((960, 215), 'Relé', font=F_GRANDE, fill=(*AZUL, 255), anchor='mm')
            # bobina
            col = AMARILLO if senal_on else (148, 163, 184)
            for k in range(6):
                dd.arc((770 + k * 30, 420, 810 + k * 30, 480), 180, 360, fill=(*col, 255), width=8)
            dd.text((860, 525), 'bobina', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            # interruptor COM → NO
            dd.ellipse((1060, 440, 1080, 460), fill=(*TINTA, 255))
            dd.ellipse((1150, 330, 1170, 350), fill=(*TINTA, 255))
            ang = math.radians(-50 if cerrado else -20)
            dd.line((1070, 450, 1070 + 110 * math.cos(ang) * (1 if cerrado else 0.95), 450 + 110 * math.sin(ang)),
                    fill=(*TINTA, 255), width=10)
            dd.text((1070, 495), 'COM', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            dd.text((1160, 300), 'NO', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            dd.text((960, 640), 'interruptor ' + ('cerrado' if cerrado else 'abierto'), font=F_CHICA,
                    fill=(*(VERDE if cerrado else GRIS), 255), anchor='mm')
        capa(lienzo, a_rel, rele)
        # señal del Arduino a la bobina
        capa(lienzo, a_rel, lambda dd: (dd.line((420, 450, 770, 450), fill=(*NARANJA, 255), width=8),
                                        senal(dd, (420, 450), (760, 450), t, alfa=1.0 if senal_on else 0.0)))
        # fuente y bomba
        a_f = m.desde(2, t)
        capa(lienzo, a_f, lambda dd: icono_fuente(dd, 1500, 250, 1.4))
        capa(lienzo, a_f, lambda dd: dd.text((1500, 350), 'Fuente de 5 V', font=F_MEDIA, fill=(*TINTA, 255), anchor='mm'))
        def bomba(dd):
            dd.rectangle((1380, 560, 1680, 760), fill=(226, 240, 252, 255), outline=(120, 160, 200, 255), width=4)
            dd.rectangle((1384, 610, 1676, 756), fill=(*mezclar((226, 240, 252), AGUA, 0.55), 255))
            icono_bomba(dd, 1520, 700, 1.3, encendida=cerrado, t=t)
            dd.text((1530, 800), 'Bomba', font=F_MEDIA, fill=(*TINTA, 255), anchor='mm')
        capa(lienzo, a_f, bomba)
        def corriente(dd):
            dd.line((1440, 300, 1160, 340), fill=(*ROJO, 255), width=7)
            dd.line((1080, 450, 1080, 720, 1440, 700), fill=(*ROJO, 255), width=7)
            if cerrado:
                senal(dd, (1440, 300), (1170, 338), t, color=(239, 68, 68), alfa=1.0)
                senal(dd, (1080, 720), (1430, 702), t + 0.3, color=(239, 68, 68), alfa=1.0)
        capa(lienzo, a_f, corriente)
        titulo_area(lienzo, '¿Qué es un relé?', AZUL)
    return Escena('¿Cómo funciona?', [
        'El Arduino da muy poca corriente: no puede mover la bomba él solo.',
        'El relé es un interruptor que el Arduino enciende con una señal pequeña, por el pin 8,',
        'y ese interruptor deja pasar la corriente de su propia fuente hasta la bomba.',
    ], dib, AZUL, despues=1.6)


def escena_botones():
    def dib(lienzo, t, m):
        c0, c1 = m.t[0] + 1.6, m.t[0] + 1.6 + 2.0
        l0, l1 = m.t[1] + 2.0, m.t[1] + 2.0 + 3.0
        cereal = (t - c0, c1 - c0) if t > c0 else None
        liquido = (t - l0, l1 - l0) if t > l0 else None
        led = c0 - 0.5 < t < c1 or l0 - 0.5 < t < l1
        sonido = 1.0 if (c0 - 0.6 < t < c0 + 0.3) or (l0 - 0.6 < t < l0 + 0.3) else 0.0
        monton = 0.6 * suave((t - c0 - 0.5) / 2.0)
        nivel = 0.75 * suave((t - l0 - 0.6) / 3.0)
        pts = doble(lienzo, t, 560, 840, 1.2, cereal=cereal, liquido=liquido, led=led, sonido=sonido, monton=monton, nivel=nivel)
        f = m.frase(t)
        if f >= 0:
            texto = 'Botón C: cereal' if f == 0 else 'Botón L: líquido' if f == 1 else ''
            if texto:
                capa(lienzo, m.desde(f, t, 0.4), lambda dd: pastilla(dd, 80, 130, texto, NARANJA if f == 0 else AZUL, fnt=F_GRANDE))
        anillo_en = pts['salida'] if f == 0 else pts['punta']
        if f in (0, 1):
            capa(lienzo, 0.9, lambda dd: anillo(dd, *anillo_en, 46))
        titulo_area(lienzo, 'Un botón para cada lado', AZUL)
    return Escena('¿Cómo funciona?', [
        ('Botón C: suena el aviso, se enciende el LED y la compuerta se abre.',
         'Botón ce: suena el aviso, se enciende el led, y la compuerta se abre.'),
        ('Botón L: suena un aviso más grave y se enciende la bomba. Además, cada minuto sirve solo.',
         'Botón ele: suena un aviso más grave, y se enciende la bomba. Además, cada minuto sirve solo.'),
    ], dib, AZUL, entre=0.9, despues=2.4)


def escena_porciones():
    filas = [('gato', 'Gato', 1, 1), ('perro', 'Perro pequeño', 2, 2), ('perro_grande', 'Perro grande', 4, 3)]

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        d.text((760, 150), 'cereal', font=F_CHICA, fill=NARANJA, anchor='lm')
        d.text((760, 185), 'líquido', font=F_CHICA, fill=AZUL, anchor='lm')
        for i, (tipo, nombre, n, num) in enumerate(filas):
            y = 320 + i * 245
            a = m.desde(0, t, 0.5, retraso=i * 0.4)
            mascota(d, 210, y + 50, 0.6, tipo, alfa=a)
            capa(lienzo, a, lambda dd, y=y, nombre=nombre: dd.text((370, y - 50), nombre, font=F_MEDIA, fill=(*TINTA, 255), anchor='lm'))
            capa(lienzo, m.desde(2, t, 0.4, retraso=1.0 + i * 0.6),
                 lambda dd, y=y, num=num: pastilla(dd, 370, y + 5, f'MASCOTA = {num}', MORADO, fnt=F_ETIQ))
            crece = m.desde(0, t, 0.8, retraso=2.2 + i * 1.3)
            x0 = 800
            for k in range(n):
                f = max(0.0, min(1.0, crece * n - k))
                if f > 0:
                    d.rounded_rectangle((x0 + k * 120, y - 80, x0 + k * 120 + 110 * f, y - 30), radius=12, fill=mezclar(BLANCO, NARANJA, 0.85))
                    d.rounded_rectangle((x0 + k * 240, y - 15, x0 + k * 240 + 230 * f, y + 35), radius=12, fill=mezclar(BLANCO, AZUL, 0.8))
            ta = m.desde(1, t, 0.5, retraso=i * 0.5)
            capa(lienzo, ta, lambda dd, y=y, n=n: pastilla(dd, x0 + n * 120 + 10, y - 86, f'{n} s', NARANJA, fnt=F_CHICA))
            capa(lienzo, ta, lambda dd, y=y, n=n: pastilla(dd, x0 + n * 240 + 10, y - 21, f'{2 * n} s', AZUL, fnt=F_CHICA))
        titulo_area(lienzo, 'Porciones con proporción', NARANJA)
    return Escena('¿Cómo funciona?', [
        'No todas comen lo mismo: un perro pequeño come el doble que un gato, y un perro grande, cuatro veces más.',
        'Por eso la compuerta queda abierta, y la bomba encendida, el doble o cuatro veces más tiempo.',
        ('En el código elegimos la mascota con un número: 1, 2 o 3.', 'En el código elegimos la mascota con un número: uno, dos o tres.'),
    ], dib, NARANJA, despues=1.6)


def escena_codigo():
    liquido = ['void servirLiquido() {',
               '  tone(BUZZER, 1000, 300);  // aviso más grave',
               '  digitalWrite(LED, HIGH);',
               '  digitalWrite(BOMBA, HIGH);  // encender bomba',
               '  delay(BOMBA_GATO * porciones());',
               '  digitalWrite(BOMBA, LOW);   // apagar bomba',
               '  digitalWrite(LED, LOW);',
               '  anotar("líquido");',
               '}']
    loop = ['void loop() {',
            '  if (millis() - ultimaComida >= INTERVALO) {',
            '    servirCereal();',
            '    delay(500);',
            '    servirLiquido();',
            '    ultimaComida = millis();',
            '  }',
            '  if (digitalRead(BOTON_CEREAL) == LOW) {',
            '    servirCereal();',
            '    delay(500);',
            '  }',
            '  if (digitalRead(BOTON_LIQUIDO) == LOW) {',
            '    servirLiquido();',
            '    delay(500);',
            '  }',
            '}']

    def dib(lienzo, t, m):
        f = m.frase(t)
        caja = (230, 50, W - 230, ALTO_AREA - 30)
        if f < 2:
            ventana_codigo(lienzo, caja, liquido, 'equipo_NOMBRE_final.ino', (3, 5) if f == 1 else None, m.desde(1, t, 0.4))
        else:
            mitad = m.t[2] + 0.45 * (m.fin[2] - m.t[2])
            res = (1, 6) if t < mitad else (7, 14)
            ventana_codigo(lienzo, caja, loop, 'equipo_NOMBRE_final.ino', res, m.desde(2, t, 0.4), fnt=fuente('consola.ttf', 34))
    return Escena('¿Cómo lo construimos?', [
        'Por último, subimos el programa al Arduino.',
        ('servirLiquido() es como servir el cereal, pero enciende la bomba en lugar de abrir la compuerta.',
         'Servir líquido es como servir el cereal, pero enciende la bomba en lugar de abrir la compuerta.'),
        ('En loop(), a su hora sirve cereal y después líquido; y cada botón sirve lo suyo.',
         'En el lup, a su hora sirve cereal y después líquido; y cada botón sirve lo suyo.'),
    ], dib, VERDE_S, despues=1.4)


# ---------------- el guion ----------------
def guion(trabajo):
    p3 = os.path.join(VID, 'Dispensador doble - Parte 3 - Subimos el programa y probamos.mp4')
    prueba = Clip(p3, 100, 124, trabajo, 'doble_prueba')
    lineas = lambda n: [x for k in range(n) for x in (f'Porción {2 * k + 1}: cereal', f'Porción {2 * k + 2}: líquido')]
    escenas = [
        escena_logo(NARANJA),
        escena_portada('Dispensador doble', 'Cereal y líquido · Video de apoyo para presentar el proyecto', NARANJA, [
            'Dispensador doble: cereal y líquido.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', NARANJA, ['¿De qué trata?']),
        escena_problema(),
        escena_partes(),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_comunica(),
        escena_rele(),
        escena_botones(),
        escena_porciones(),
        escena_horario(frases=[
            ('El Arduino no tiene reloj, pero tiene un cronómetro que empieza en 0 al encenderse: millis().',
             'El Arduino no tiene reloj, pero tiene un cronómetro que empieza en cero al encenderse: se llama mílis.'),
            ('Anota la hora de la última comida y pregunta, una y otra vez: ¿ya pasó un minuto?',
             'Anota la hora de la última comida, y pregunta, una y otra vez: ¿ya pasó un minuto?'),
            'Si ya pasó, sirve cereal y después líquido, y lo anota en el Monitor serie.',
        ], lineas=lineas),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Diseñamos cuatro piezas en Tinkercad Codeblocks: la torre del cereal, la compuerta, el embudo y la torre del líquido,',
             'Diseñamos cuatro piezas en Tínkercad, con bloques: la torre del cereal, la compuerta, el embudo, y la torre del líquido,'),
            ('y las exportamos en STL para imprimirlas en 3D.', 'y las exportamos en ese, te, ele, para imprimirlas en tres de.'),
        ], VERDE_S, [(img('IMAGEN 2.3D.png'), 0, 1.08, (0.5, 0.5)), (img('IMAGEN 2.1D.png'), 1, 1.1, (0.5, 0.5))],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Lo simulamos en Tinkercad Circuits: primero la compuerta y los botones,',
             'Lo simulamos en Tínkercad Sércuits: primero la compuerta y los botones,'),
            'y después el relé con la bomba.',
        ], VERDE_S, [(img('IMAGEN 4.2DP.png'), 0, 1.08, (0.5, 0.5)), (img('IMAGEN 5.1DP.png'), 1, 1.1, (0.5, 0.4))],
            titulo='2 · Simulación'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Con las piezas impresas armamos los dos lados: el servo en 0°, con la compuerta tapando la salida,',
             'Con las piezas impresas armamos los dos lados: el servo en cero grados, con la compuerta tapando la salida,'),
            'y la bomba sumergida, con la manguera apuntando al vaso.',
        ], VERDE_S, [(img('IMAGEN 2.1D.png'), 0, 1.25, (0.62, 0.5)), (img('IMAGEN 2.1D.png'), 1, 1.3, (0.3, 0.5))],
            titulo='3 · Armado'),
        escena_imagenes('¿Cómo lo construimos?', [
            'Luego conectamos el circuito, componente por componente:',
            ('5V y GND, el LED, el buzzer, los dos botones y el servo;', 'cinco ve y ge ene de, el led, el búzer, los dos botones, y el servo;'),
            'después el relé, y la fuente con la bomba.',
            'Y lo revisamos cable por cable.',
        ], VERDE_S, [(img('IMAGEN 8.1AD.png'), 0, 1.04, (0.5, 0.5)), (img('IMAGEN 8.2AD.png'), 1, 1.0, (0.5, 0.5), 0.6),
                     (img('IMAGEN 8.3AD.png'), 1, 1.0, (0.5, 0.5), 1.3), (img('IMAGEN 8.4AD.png'), 1, 1.0, (0.5, 0.5), 2.0),
                     (img('IMAGEN 8.5AD.png'), 1, 1.0, (0.5, 0.5), 2.7), (img('IMAGEN 8.6AD.png'), 1, 1.0, (0.5, 0.5), 3.4),
                     (img('IMAGEN 8.7AD.png'), 2, 1.0, (0.5, 0.5)), (img('IMAGEN 8.8AD.png'), 2, 1.0, (0.5, 0.5), 1.4),
                     (img('IMAGEN 8.9AD.png'), 3, 1.08, (0.5, 0.5))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Y lo probamos de verdad: el botón C sirve cereal, y el botón L, agua en el vaso.',
            'Siempre con la bomba sumergida y la electrónica lejos del agua.',
        ], VERDE_S, prueba, titulo='4 · Pruebas', velocidad=1.4),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Por qué se usa un relé para la bomba?',
                        'Porque el Arduino da muy poca corriente: el relé es un interruptor que deja pasar la corriente de la fuente a la bomba.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Cómo le sirve más a un perro grande?',
                        'Deja la compuerta abierta y la bomba encendida cuatro veces más tiempo que para el gato.', MORADO),
        escena_lista('Para presentar', 'Su presentación: 3 minutos', NARANJA, [
            'El problema: mascotas solas en casa',
            ('Cómo diseñamos las piezas en Tinkercad', 'Cómo diseñamos las piezas en Tínkercad'),
            'Cómo lo simulamos: la compuerta, el relé y la bomba',
            'Demostración: cereal, líquido y comida automática',
        ], intro='Para presentar, repártanse estas cuatro partes:', cierre='¡Y ensayen una vez antes de presentar!'),
        escena_final('Dispensador doble: cereal y líquido', NARANJA),
    ]
    return 'Dispensador doble - Video de presentación', escenas
