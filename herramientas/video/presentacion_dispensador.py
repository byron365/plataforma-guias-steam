# Guion del video de presentación del Dispensador de comida para mascotas (versión Tinkercad práctica, 10 sábados).
# Todo el contenido sale de las guías 1 a 10 práctica y de Códigos finales\Dispensador de comida\dispensador_final.
# Cada frase es (texto en pantalla, texto para la voz): la voz lleva algunas palabras escritas como se pronuncian
# (led, búzer, mílis, Tínkercad, lup, tres de...).
import os
import math
from PIL import ImageDraw

from presentacion_comun import *

IMG = os.path.join(PLATAFORMA, 'contenido', 'dispensador-comida', 'imagenes')
VID = os.path.join(VIDEOS, 'Dispensador de comida')
NARANJA, AZUL, VERDE_S, MORADO = (234, 88, 12), (37, 99, 235), (22, 163, 74), (124, 58, 237)


def img(nombre):
    return os.path.join(IMG, nombre)


# ---------------- el dispensador dibujado de lado ----------------
def dispensador(lienzo, cx, piso, s, apertura=0.0, flujo=None, monton=0.0, led=False, sonido=0.0, alfa=1.0,
                solo_plato=False, electronica=True, boton=False):
    """Dibuja el dispensador de lado con el pie en (cx, piso) y escala s. apertura: 0 cerrada, 1 abierta.
    flujo: (segundos desde que se abrió, segundos que estuvo abierta) para las croquetas que caen.
    monton: 0–1, cuánta comida hay en el plato. Devuelve los puntos para las etiquetas."""
    def P(x, y):
        return (cx + x * s, piso + y * s)

    def R(x0, y0, x1, y1):
        a, b = P(x0, y0), P(x1, y1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    MADERA, MADERA_O = (217, 185, 140), (170, 135, 90)
    TORRE, TORRE_O = (232, 145, 58), (180, 100, 30)
    CROQ = (150, 90, 40)

    def plato(d):
        # comida en el plato
        if monton > 0:
            h = 34 * monton
            d.ellipse(R(-70, -62 - h, 70, -62 + h * 0.6), fill=CROQ)
            for k in range(int(14 * monton)):
                x = -55 + (k * 37) % 110
                y = -62 - h * 0.5 + (k * 13) % max(1, int(h * 0.8))
                d.ellipse(R(x - 5, y - 5, x + 5, y + 5), fill=mezclar(CROQ, (90, 50, 20), 0.5))
        d.polygon([P(-80, -62), P(80, -62), P(62, -26), P(-62, -26)], fill=(217, 72, 72), outline=(160, 40, 40))
        d.line([P(-80, -62), P(80, -62)], fill=(160, 40, 40), width=max(2, int(4 * s)))

    def todo(d):
        # base y torre
        d.rectangle(R(-340, -14, 240, 0), fill=MADERA, outline=MADERA_O, width=3)
        d.rectangle(R(-110, -26, 122, -14), fill=TORRE, outline=TORRE_O, width=2)        # pie de la torre
        d.rectangle(R(100, -470, 122, -14), fill=TORRE, outline=TORRE_O, width=2)        # columna
        d.rectangle(R(-95, -345, 122, -331), fill=TORRE, outline=TORRE_O, width=2)       # repisa del embudo
        d.rectangle(R(12, -262, 122, -250), fill=TORRE, outline=TORRE_O, width=2)        # repisa del servo
        # botella boca abajo con croquetas
        d.rounded_rectangle(R(-48, -565, 48, -415), radius=int(22 * s), fill=(205, 232, 248), outline=(110, 160, 195), width=3)
        d.polygon([P(-48, -425), P(48, -425), P(16, -398), P(-16, -398)], fill=(205, 232, 248), outline=(110, 160, 195))
        for k in range(46):
            x = -38 + (k % 9) * 9.5 + (k // 9 % 2) * 4
            y = -432 - (k // 9) * 11
            d.ellipse(R(x - 5, y - 5, x + 5, y + 5), fill=CROQ)
        # embudo con cuello
        d.rectangle(R(-20, -400, 20, -345), fill=(148, 163, 184), outline=(100, 116, 139), width=2)
        d.polygon([P(-85, -345), P(85, -345), P(12, -300), P(-12, -300)], fill=(148, 163, 184), outline=(100, 116, 139))
        # croquetas que caen
        if flujo:
            desde, abierta = flujo
            k = 0
            while k * 0.045 < min(desde, abierta):
                edad = desde - k * 0.045
                y = -296 + 900 * edad * edad
                if y < -66:
                    x = ((k * 7) % 11 - 5) * 1.6
                    d.ellipse(R(x - 5, y - 5, x + 5, y + 5), fill=CROQ)
                k += 1
        # servo (colgando de sus pestañas) y compuerta
        d.rectangle(R(30, -286, 84, -232), fill=(29, 78, 216), outline=(20, 50, 150), width=2)
        d.rectangle(R(22, -268, 92, -262), fill=(29, 78, 216))
        d.ellipse(R(45, -296, 63, -282), fill=(245, 245, 245), outline=(150, 160, 170))
        off = 78 * apertura
        d.line([P(54, -290), P(34 + off, -292)], fill=(245, 245, 245), width=max(3, int(8 * s)))
        d.rectangle(R(-36 + off, -297, 36 + off, -288), fill=(230, 195, 74), outline=(170, 140, 40), width=2)
        # cables del servo que bajan por detrás de la torre
        for i, col in enumerate([(120, 72, 40), (200, 40, 40), (240, 140, 30)]):
            d.line([P(84, -250 + i * 4), P(96 + i * 3, -250 + i * 4), P(96 + i * 3, -20), P(-220, -20 + i * 2)],
                   fill=col, width=max(2, int(3 * s)))
        if electronica:
            # Arduino y protoboard con el LED, el buzzer y el botón, al frente
            d.rounded_rectangle(R(-335, -50, -235, -16), radius=4, fill=(0, 129, 132), outline=(0, 90, 92), width=2)
            d.rectangle(R(-225, -40, -118, -16), fill=(248, 248, 248), outline=(190, 190, 190), width=2)
            if led:
                for r, k in ((26, 60), (18, 110)):
                    d.ellipse(R(-205 - r, -52 - r, -205 + r, -52 + r), fill=mezclar((248, 248, 248), AMARILLO, k / 255))
            d.chord(R(-213, -64, -197, -48), 180, 360, fill=(235, 40, 40) if led else (170, 90, 90))
            d.rectangle(R(-213, -56, -197, -42), fill=(235, 40, 40) if led else (170, 90, 90))
            d.ellipse(R(-180, -58, -154, -32), fill=(35, 35, 35))
            if sonido > 0:
                for i in range(3):
                    r = 20 + i * 10
                    d.arc(R(-167 - r, -45 - r, -167 + r, -45 + r), -60, 20, fill=TINTA, width=max(2, int(3 * s)))
            d.rectangle(R(-145, -50, -125, -40), fill=(40, 40, 40))
            d.ellipse(R(-140, -54 + (2 if boton else 0), -130, -46 + (2 if boton else 0)), fill=(230, 60, 60))
        plato(d)

    capa(lienzo, alfa, plato if solo_plato else todo)
    return {'botella': P(0, -500), 'embudo': P(-50, -330), 'compuerta': P(-20 + 78 * apertura, -292), 'servo': P(70, -245),
            'plato': P(-50, -45), 'torre': P(111, -420), 'arduino': P(-285, -33), 'protoboard': P(-130, -28),
            'led': P(-205, -58), 'buzzer': P(-167, -45), 'boton': P(-135, -48), 'salida': P(0, -300)}


# ---------------- escenas propias ----------------
def escena_problema():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        # casa
        cx, piso = 820, 820
        d.polygon([(cx - 560, piso - 470), (cx, piso - 760), (cx + 560, piso - 470)], fill=(254, 226, 196), outline=TINTA)
        d.rectangle((cx - 500, piso - 470, cx + 500, piso), fill=(255, 247, 237), outline=TINTA, width=5)
        d.rectangle((cx - 420, piso - 330, cx - 260, piso), fill=(203, 160, 120), outline=TINTA, width=4)     # puerta
        d.ellipse((cx - 300, piso - 170, cx - 284, piso - 154), fill=TINTA)
        d.rectangle((0, piso, W, ALTO_AREA), fill=(226, 232, 240))
        # reloj que corre: pasa el día
        horas = 8 + 10 * suave((t - 0.3) / max(1, m.t[1] - 0.6)) if len(m.t) > 1 else 8
        icono_reloj(d, cx - 120, piso - 400, 70, horas / 12, color=TINTA)
        d.text((cx - 120, piso - 302), 'Todo el día solos', font=F_CHICA, fill=GRIS, anchor='mm')
        # gato y plato
        abre = m.t[1] + 2.2 if len(m.t) > 1 else 99
        lleno = suave((t - abre) / 2.0)
        feliz = t > abre + 1.5
        mascota(d, cx - 90, piso, 0.95, 'gato', feliz=feliz)
        a_disp = m.desde(1, t, 0.8) if len(m.t) > 1 else 0
        abierta = 1.0 if abre < t < abre + 2.2 else 0.0
        flujo = (t - abre, 2.2) if t > abre else None
        dispensador(lienzo, cx + 170, piso, 0.95, solo_plato=True, monton=lleno)
        dispensador(lienzo, cx + 170, piso, 0.95, alfa=a_disp, apertura=abierta, flujo=flujo, monton=lleno,
                    electronica=False, led=abierta > 0)
        if a_disp <= 0:
            capa(lienzo, 1, lambda dd: dd.text((cx + 170, piso - 120), '?', font=fuente('segoeuib.ttf', 120),
                                              fill=(*NARANJA, 255), anchor='mm'))
    return Escena('¿De qué trata?', [
        '¿Qué pasa con una mascota cuando su familia sale todo el día?',
        'Un dispensador automático le sirve comida a la hora correcta y en la cantidad correcta.',
    ], dib, NARANJA, despues=2.6)


def escena_partes():
    def dib(lienzo, t, m):
        abre = m.t[3] + 0.3
        cierra = m.fin[3] + 0.2
        apertura = suave((t - abre) / 0.4) * (1 - suave((t - cierra) / 0.4))
        flujo = (t - abre, cierra - abre) if t > abre else None
        monton = 0.6 * suave((t - abre - 0.5) / (cierra - abre))
        pts = dispensador(lienzo, 900, 830, 1.38, apertura=apertura, flujo=flujo, monton=monton)
        orden = [('botella', 'Depósito (botella)', ('der', 190, 0), 0), ('embudo', 'Embudo', ('izq', 160, 0), 1),
                 ('compuerta', 'Compuerta', ('izq', 210, 30), 2), ('servo', 'Servo', ('der', 150, 10), 3),
                 ('plato', 'Plato', ('izq', 220, 0), 3), ('torre', 'Torre', ('der', 120, 0), 4)]

        def etiq(d):
            for clave, texto, pos, frase in orden:
                a = m.desde(frase, t, 0.4)
                if clave == 'compuerta':
                    pos = ('izq', 210 + 78 * 1.38 * apertura, 30)
                etiqueta(d, pts[clave], pos, texto, alfa=a)
        capa(lienzo, 1, etiq)
        titulo_area(lienzo, 'Sus partes', NARANJA)
    return Escena('¿De qué trata?', [
        ('Tiene un depósito: una botella boca abajo con las croquetas.',
         'Tiene un depósito: una botella boca abajo, con las croquetas.'),
        'Un embudo lleva la comida hacia una salida pequeña,',
        'y una compuerta tapa la salida.',
        'Cuando el servo gira la compuerta, la comida cae al plato.',
        'Todo va montado en una torre.',
    ], dib, NARANJA, entre=0.3)


def escena_bloques():
    ard = (W / 2 - 230, 230, W / 2 + 230, 600)
    btn = (170, 270, 560, 560)
    sal = [(1330, 40, 1720, 290), (1330, 320, 1720, 570), (1330, 600, 1720, 850)]

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        caja_componente(lienzo, ard, 'Arduino UNO', 'el cerebro', (0, 129, 132), m.desde(0, t),
                        icono=lambda dd, x, y: icono_arduino(dd, x, y, 1.1))
        a1 = m.desde(1, t)
        caja_componente(lienzo, btn, 'Botón', 'pin 2 · entrada', AZUL, a1,
                        icono=lambda dd, x, y: icono_boton(dd, x, y, 0.9, presionado=(t * 1.2) % 2 < 0.3))
        capa(lienzo, a1, lambda dd: (flecha_recta(dd, (btn[2] + 10, 415), (ard[0] - 14, 415), AZUL, avance=a1),
                                     senal(dd, (btn[2] + 10, 415), (ard[0] - 30, 415), t, alfa=a1)))
        datos = [('Servo', 'pin 9 · compuerta', lambda dd, x, y: icono_servo(dd, x, y, 0.95, angulo=70 * (math.sin(t * 2) > 0))),
                 ('LED', 'pin 4 · aviso', lambda dd, x, y: icono_led(dd, x, y - 10, 0.85, encendido=(t * 1.3) % 2 < 1)),
                 ('Buzzer', 'pin 5 · sonido', lambda dd, x, y: icono_buzzer(dd, x, y, 0.8, sonando=float((t * 1.5) % 2 < 1)))]
        for i, (caja, (tit, det, ico)) in enumerate(zip(sal, datos)):
            a = m.desde(2 + i, t)
            caja_componente(lienzo, caja, tit, det, NARANJA, a, icono=ico)
            y = (caja[1] + caja[3]) / 2
            capa(lienzo, a, lambda dd, y=y, a=a: (flecha_recta(dd, (ard[2] + 10, 415), (caja[0] - 14, y), NARANJA, avance=a),
                                                  senal(dd, (ard[2] + 10, 415), (caja[0] - 30, y), t + i * 0.3, alfa=a)))
        titulo_area(lienzo, 'Cómo se comunica', AZUL)
    return Escena('¿Cómo funciona?', [
        'El cerebro es un Arduino UNO.',
        ('Recibe la señal del botón, en el pin 2,', 'Recibe la señal del botón, en el pin dos,'),
        ('y controla el servo de la compuerta, en el pin 9;', 'y controla el servo de la compuerta, en el pin nueve;'),
        ('el LED, en el pin 4;', 'el led, en el pin cuatro;'),
        ('y el buzzer, en el pin 5.', 'y el búzer, en el pin cinco.'),
    ], dib, AZUL, entre=0.25)


def escena_servir():
    pasos = ['Suena el buzzer y se enciende el LED', 'Se abre la compuerta: cae la comida',
             'Espera el tiempo de la porción', 'Se cierra la compuerta y se apaga el LED', 'Suma una comida a la cuenta']

    def dib(lienzo, t, m):
        abre = m.t[2]
        cierra = m.t[3] + 0.6 * (m.fin[3] - m.t[3])
        apertura = suave((t - abre) / 0.4) * (1 - suave((t - cierra) / 0.4))
        flujo = (t - abre, cierra - abre) if t > abre else None
        monton = 0.7 * suave((t - abre - 0.5) / max(0.5, cierra - abre))
        led = m.t[1] <= t < cierra
        sonido = 1.0 if m.t[1] <= t < m.t[1] + 1.2 else 0.0
        pts = dispensador(lienzo, 500, 830, 1.32, apertura=apertura, flujo=flujo, monton=monton, led=led, sonido=sonido)
        d = ImageDraw.Draw(lienzo)
        actual = m.frase(t)
        for i, p in enumerate(pasos):
            y0 = 60 + i * 165
            caja = (980, y0, 1830, y0 + 125)
            hecho = actual > i + 1 or (i == 4 and t > m.fin[4])
            activo = actual == i + 1
            a = 0.35 if actual < i + 1 else 1.0
            color = AMARILLO if activo else (VERDE if hecho else AZUL)
            d.rounded_rectangle(caja, radius=24, fill=mezclar(claro(AZUL, 0.9), BLANCO, a),
                                outline=mezclar(claro(AZUL, 0.9), color, a), width=8 if activo else 5)
            d.ellipse((1005, y0 + 32, 1065, y0 + 92), fill=mezclar(claro(AZUL, 0.9), color, a))
            d.text((1035, y0 + 62), '✓' if hecho else str(i + 1), font=fuente('seguisym.ttf' if hecho else 'segoeuib.ttf', 34),
                   fill=BLANCO, anchor='mm')
            d.text((1090, y0 + 62), p, font=F_NORMAL, fill=mezclar(claro(AZUL, 0.9), TINTA, a), anchor='lm')
            if i < 4:
                flecha_recta(ImageDraw.Draw(lienzo), (1035, y0 + 128), (1035, y0 + 160), mezclar(claro(AZUL, 0.9), GRIS, a), grosor=5)
        if actual >= 4:
            n = 1
            capa(lienzo, m.desde(4, t, 0.4), lambda dd: pastilla(dd, pts['plato'][0] - 130, pts['plato'][1] + 60,
                                                                 f'Comidas: {n}', VERDE, fnt=F_ETIQ))
        if apertura > 0.05:
            capa(lienzo, apertura, lambda dd: anillo(dd, *pts['salida'], 50))
    return Escena('¿Cómo funciona?', [
        'Cada vez que sirve, hace siempre lo mismo:',
        ('suena el buzzer y se enciende el LED;', 'suena el búzer, y se enciende el led;'),
        'la compuerta se abre y cae la comida;',
        'espera el tiempo de la porción, y se cierra;',
        'y suma una comida a la cuenta.',
    ], dib, AZUL, entre=0.3, despues=1.0)


def escena_dos_formas():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        cajas = [(220, 170, 900, 800), (1020, 170, 1700, 800)]
        for i, caja in enumerate(cajas):
            a = m.desde(1 + i, t, 0.5)
            activo = m.frase(t) == 1 + i
            sombra(lienzo, caja)
            d.rounded_rectangle(caja, radius=36, fill=BLANCO, outline=AMARILLO if activo else AZUL, width=10 if activo else 5)
            cx = (caja[0] + caja[2]) / 2
            if i == 0:
                ciclo = (t - m.t[1]) % 2.0 if t > m.t[1] else 0
                mano = suave(ciclo / 0.5) * (1 - suave((ciclo - 0.9) / 0.5))
                capa(lienzo, max(0.35, a), lambda dd: icono_boton(dd, cx, 460, 2.0, presionado=mano > 0.9, mano=mano))
                d.text((cx, 690), 'Con el botón', font=F_GRANDE, fill=mezclar(BLANCO, TINTA, max(0.35, a)), anchor='mm')
            else:
                horas = (t - m.t[2]) * 2 if t > m.t[2] else 0
                capa(lienzo, max(0.35, a), lambda dd: icono_reloj(dd, cx, 440, 170, horas / 12))
                d.text((cx, 690), 'Solo, cada cierto tiempo', font=F_GRANDE, fill=mezclar(BLANCO, TINTA, max(0.35, a)), anchor='mm')
        titulo_area(lienzo, '¿Cuándo sirve?', AZUL)
    return Escena('¿Cómo funciona?', [
        'Sirve de dos formas:',
        'cuando alguien presiona el botón,',
        'o solo, cada cierto tiempo.',
    ], dib, AZUL, entre=0.3, despues=1.0)


def escena_porciones():
    filas = [('gato', 'Gato', 1, 1), ('perro', 'Perro pequeño', 2, 2), ('perro_grande', 'Perro grande', 4, 3)]

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        for i, (tipo, nombre, n, num) in enumerate(filas):
            y = 300 + i * 255
            a = m.desde(0, t, 0.5, retraso=i * 0.4)
            mascota(d, 230, y + 40, 0.62, tipo, alfa=a)
            capa(lienzo, a, lambda dd, y=y, nombre=nombre: dd.text((400, y - 50), nombre, font=F_MEDIA, fill=(*TINTA, 255), anchor='lm'))
            num_a = m.desde(2, t, 0.4, retraso=1.2 + i * 0.6)
            capa(lienzo, num_a, lambda dd, y=y, num=num: pastilla(dd, 400, y + 5, f'MASCOTA = {num}', MORADO, fnt=F_ETIQ))
            # barra de porciones
            crece = m.desde(0, t, 0.8, retraso=2.0 + i * 1.3)
            x0 = 800
            for k in range(n):
                f = max(0.0, min(1.0, crece * n - k))
                if f > 0:
                    d.rounded_rectangle((x0 + k * 190, y - 70, x0 + k * 190 + 176 * f, y + 30), radius=16,
                                        fill=mezclar(BLANCO, NARANJA, 0.85))
            capa(lienzo, crece, lambda dd, y=y, n=n: dd.text((x0 + 12, y - 105), f'{n} porción' + ('es' if n > 1 else '') + ' del gato',
                                                              font=F_CHICA, fill=(*GRIS, 255), anchor='lm'))
            ta = m.desde(1, t, 0.5, retraso=i * 0.5)
            capa(lienzo, ta, lambda dd, y=y, n=n: pastilla(dd, x0 + n * 190 + 6, y - 52, f'{n} s abierta', AZUL, fnt=F_ETIQ))
        titulo_area(lienzo, 'Porciones con proporción', NARANJA)
    return Escena('¿Cómo funciona?', [
        'No todas comen lo mismo: un perro pequeño come el doble que un gato, y un perro grande, cuatro veces más.',
        'Por eso la compuerta queda abierta el doble, o cuatro veces más tiempo.',
        ('En el código elegimos la mascota con un número: 1, 2 o 3.',
         'En el código elegimos la mascota con un número: uno, dos o tres.'),
    ], dib, NARANJA, despues=1.6)


def escena_horario(frases=None, lineas=None):
    """El cronómetro millis(): cada minuto sirve. lineas(comidas) da lo que escribe el Monitor serie."""
    MAX = 200000
    lineas = lineas or (lambda n: [f'Comida {k + 1}: 1 porciones del gato' for k in range(n)])

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        avance = max(0.0, (t - m.t[0] - 1.0) / max(1, m.dur - m.t[0] - 2.0))
        ms = int(min(1.0, avance) * MAX)
        # cronómetro
        caja = (560, 60, 1360, 250)
        sombra(lienzo, caja)
        d.rounded_rectangle(caja, radius=30, fill=(15, 23, 42))
        d.text((W / 2, 110), 'millis()', font=F_CODIGO, fill=(148, 163, 184), anchor='mm')
        d.text((W / 2, 185), f'{ms:,} ms'.replace(',', ' '), font=fuente('consolab.ttf', 72), fill=(74, 222, 128), anchor='mm')
        # línea de tiempo
        x0, x1, y = 160, 1760, 430
        d.rounded_rectangle((x0, y - 12, x1, y + 12), radius=12, fill=(203, 213, 225))
        xa = x0 + (x1 - x0) * ms / MAX
        d.rounded_rectangle((x0, y - 12, max(x0 + 24, xa), y + 12), radius=12, fill=AZUL)
        comidas = ms // 60000
        for k in range(1, 4):
            xk = x0 + (x1 - x0) * k * 60000 / MAX
            d.line((xk, y - 40, xk, y + 40), fill=GRIS, width=4)
            d.text((xk, y + 70), f'{k} min', font=F_CHICA, fill=GRIS, anchor='mm')
            if comidas >= k:
                pastilla(d, xk, y - 110, f'Comida {k}', VERDE, fnt=F_ETIQ, ancla='c')
        d.ellipse((xa - 20, y - 20, xa + 20, y + 20), fill=BLANCO, outline=AZUL, width=6)
        # pregunta
        a = m.desde(1, t, 0.5)
        if a > 0:
            def burbuja(dd):
                dd.rounded_rectangle((160, 560, 1000, 780), radius=30, fill=(255, 255, 255, 255), outline=(*NARANJA, 255), width=6)
                texto_multilinea(dd, 200, 595, '¿Ya pasó un minuto desde la última comida?', F_MEDIA, 760, color=(*TINTA, 255))
                dd.text((200, 735), 'millis() − ultimaComida >= INTERVALO', font=fuente('consola.ttf', 30), fill=(*GRIS, 255), anchor='lm')
            capa(lienzo, a, burbuja)
        # Monitor serie
        b = m.desde(2, t, 0.5)
        if b > 0:
            def monitor(dd):
                dd.rounded_rectangle((1080, 540, 1760, 840), radius=20, fill=(30, 30, 30, 255))
                dd.rectangle((1080, 540, 1760, 590), fill=(0, 129, 132, 255))
                dd.text((1105, 565), 'Monitor serie', font=F_CHICA, fill=(255, 255, 255, 255), anchor='lm')
                for k, texto in enumerate(lineas(comidas)[-4:]):
                    dd.text((1105, 625 + k * 55), texto, font=fuente('consola.ttf', 32), fill=(230, 230, 230, 255), anchor='lm')
            capa(lienzo, b, monitor)
        titulo_area(lienzo, 'El horario automático', AZUL)
    return Escena('¿Cómo funciona?', frases or [
        ('El Arduino no tiene reloj, pero tiene un cronómetro que empieza en 0 al encenderse: millis().',
         'El Arduino no tiene reloj, pero tiene un cronómetro que empieza en cero al encenderse: se llama mílis.'),
        ('Anota la hora de la última comida y pregunta, una y otra vez: ¿ya pasó un minuto?',
         'Anota la hora de la última comida, y pregunta, una y otra vez: ¿ya pasó un minuto?'),
        'Si ya pasó, sirve y lo anota en el Monitor serie. En una casa serían varias horas.',
    ], dib, AZUL, despues=2.2)


def escena_etapas(guias=('Guías 2 y 3', 'Guías 4 a 6', 'Guías 7 y 8', 'Guías 9 y 10')):
    """Las cuatro etapas del proyecto; guias: en qué guías se hizo cada una."""
    etapas = list(zip(('Diseño 3D', 'Simulación', 'Armado y circuito', 'Programa y pruebas'), guias))

    def icono(d, i, cx, cy, a):
        k = int(255 * a)
        if i == 0:      # cubo
            d.polygon([(cx, cy - 60), (cx + 55, cy - 30), (cx, cy), (cx - 55, cy - 30)], fill=(255, 255, 255, k))
            d.polygon([(cx - 55, cy - 30), (cx, cy), (cx, cy + 62), (cx - 55, cy + 32)], fill=(225, 230, 240, k))
            d.polygon([(cx + 55, cy - 30), (cx, cy), (cx, cy + 62), (cx + 55, cy + 32)], fill=(200, 210, 225, k))
        elif i == 1:    # pantalla con un circuito
            d.rounded_rectangle((cx - 62, cy - 48, cx + 62, cy + 34), radius=8, fill=(255, 255, 255, k))
            d.line((cx - 40, cy + 10, cx - 10, cy + 10, cx - 10, cy - 20, cx + 30, cy - 20), fill=(22, 163, 74, k), width=6)
            d.rectangle((cx - 20, cy + 34, cx + 20, cy + 52), fill=(255, 255, 255, k))
            d.rectangle((cx - 44, cy + 52, cx + 44, cy + 60), fill=(255, 255, 255, k))
        elif i == 2:    # destornillador
            d.rounded_rectangle((cx - 18, cy - 62, cx + 18, cy - 4), radius=10, fill=(255, 255, 255, k))
            d.rectangle((cx - 5, cy - 4, cx + 5, cy + 50), fill=(225, 230, 240, k))
            d.polygon([(cx - 5, cy + 50), (cx + 5, cy + 50), (cx, cy + 64)], fill=(225, 230, 240, k))
        else:           # código
            d.text((cx, cy), '</>', font=fuente('consolab.ttf', 64), fill=(255, 255, 255, k), anchor='mm')

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        xs = [300, 740, 1180, 1620]
        y = 360
        for i in range(3):
            a = m.desde(i + 1, t, 0.6)
            d.line((xs[i] + 125, y, xs[i] + 125 + (xs[i + 1] - xs[i] - 250) * a, y), fill=VERDE_S, width=10)
        for i, (tit, guia) in enumerate(etapas):
            a = m.desde(i, t, 0.5)
            col = mezclar(claro(VERDE_S, 0.9), VERDE_S, a)
            d.ellipse((xs[i] - 115, y - 115, xs[i] + 115, y + 115), fill=col)
            capa(lienzo, a, lambda dd, i=i: icono(dd, i, xs[i], y, 1.0))
            d.text((xs[i], y + 180), tit, font=F_MEDIA, fill=mezclar(claro(VERDE_S, 0.9), TINTA, a), anchor='mm')
            d.text((xs[i], y + 240), guia, font=F_CHICA, fill=mezclar(claro(VERDE_S, 0.9), GRIS, a), anchor='mm')
        titulo_area(lienzo, 'Cuatro etapas', VERDE_S)
    return Escena('¿Cómo lo construimos?', [
        ('Diseñamos las piezas en 3D,', 'Diseñamos las piezas en tres de,'),
        'lo simulamos en la computadora,',
        'lo armamos y conectamos el circuito,',
        'y subimos el programa y lo probamos.',
    ], dib, VERDE_S, entre=0.3, despues=1.2)


def escena_codigo():
    servir = ['void servir() {',
              '  int veces = porciones();',
              '  tone(BUZZER, 1500, 300);  // llamar a la mascota',
              '  digitalWrite(LED, HIGH);',
              '  compuerta.write(ABIERTA);',
              '  delay(TIEMPO_GATO * veces);  // proporción',
              '  compuerta.write(CERRADA);',
              '  digitalWrite(LED, LOW);',
              '  comidasHoy++;',
              '}']
    loop = ['void loop() {',
            '  // 1. Horario automático',
            '  if (millis() - ultimaComida >= INTERVALO) {',
            '    servir();',
            '    ultimaComida = millis();',
            '  }',
            '  // 2. Botón manual',
            '  if (digitalRead(BOTON) == LOW) {',
            '    servir();',
            '    delay(500);  // evitar doble toque',
            '  }',
            '}']

    def dib(lienzo, t, m):
        f = m.frase(t)
        caja = (230, 60, W - 230, ALTO_AREA - 40)
        if f < 2:
            res = (2, 8) if f == 1 else None
            ventana_codigo(lienzo, caja, servir, 'equipo_NOMBRE_final.ino', res, m.desde(1, t, 0.4) if res else 0)
        else:
            res = (2, 5) if t < m.t[2] + 0.55 * (m.fin[2] - m.t[2]) else (7, 10)
            ventana_codigo(lienzo, caja, loop, 'equipo_NOMBRE_final.ino', res, m.desde(2, t, 0.4))
    return Escena('¿Cómo lo construimos?', [
        'Por último, subimos el programa al Arduino.',
        'La función servir() hace todos los pasos de una porción.',
        ('Y en loop(), el Arduino revisa si ya pasó el intervalo o si alguien presionó el botón: en los dos casos, llama a servir().',
         'Y en el lup, el Arduino revisa si ya pasó el intervalo, o si alguien presionó el botón: en los dos casos, llama a servir.'),
    ], dib, VERDE_S, despues=1.2)


# ---------------- el guion ----------------
def guion(trabajo):
    p3 = os.path.join(VID, 'Dispensador - Parte 3 - Subimos el programa y probamos.mp4')
    prueba = Clip(p3, 89, 108, trabajo, 'disp_prueba')
    escenas = [
        escena_logo(NARANJA),
        escena_portada('Dispensador de comida para mascotas', 'Video de apoyo para presentar el proyecto', NARANJA, [
            'Dispensador de comida para mascotas.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', NARANJA, ['¿De qué trata?']),
        escena_problema(),
        escena_partes(),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_bloques(),
        escena_servir(),
        escena_dos_formas(),
        escena_porciones(),
        escena_horario(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Diseñamos la torre, la compuerta y el embudo en Tinkercad Codeblocks,',
             'Diseñamos la torre, la compuerta y el embudo en Tínkercad, con bloques,'),
            ('y las exportamos en STL para imprimirlas en 3D.', 'y las exportamos en ese, te, ele, para imprimirlas en tres de.'),
        ], VERDE_S, [(img('IMAGEN 2.3T.png'), 0, 1.12, (0.45, 0.5)), (img('IMAGEN 2.1T.png'), 1, 1.1, (0.5, 0.5))],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Antes de armarlo, lo simulamos en Tinkercad Circuits,', 'Antes de armarlo, lo simulamos en Tínkercad Sércuits,'),
            'y probamos el botón, las porciones y el horario.',
        ], VERDE_S, [(img('IMAGEN 4.1P.png'), 0, 1.08, (0.5, 0.5)), (img('IMAGEN 4.2P.png'), 1, 1.12, (0.5, 0.5))],
            titulo='2 · Simulación'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Con las piezas impresas lo armamos, con el servo en 0° y la compuerta tapando la salida del embudo.',
             'Con las piezas impresas lo armamos, con el servo en cero grados, y la compuerta tapando la salida del embudo.'),
        ], VERDE_S, [(img('IMAGEN 2.1T.png'), 0, 1.08, (0.5, 0.45)), (img('IMAGEN 4.1T.png'), 0, 1.1, (0.45, 0.5), 3.0)],
            titulo='3 · Armado'),
        escena_imagenes('¿Cómo lo construimos?', [
            'Luego conectamos el circuito, componente por componente:',
            ('5V y GND, el LED, el buzzer, el botón y el servo,', 'cinco ve y ge ene de, el led, el búzer, el botón y el servo,'),
            'y lo revisamos cable por cable.',
        ], VERDE_S, [(img('IMAGEN 8.1A.png'), 0, 1.04, (0.5, 0.5)), (img('IMAGEN 8.2A.png'), 1, 1.0, (0.5, 0.5), 0.8),
                     (img('IMAGEN 8.3A.png'), 1, 1.0, (0.5, 0.5), 1.5), (img('IMAGEN 8.4A.png'), 1, 1.0, (0.5, 0.5), 2.2),
                     (img('IMAGEN 8.5A.png'), 1, 1.0, (0.5, 0.5), 2.9), (img('IMAGEN 8.6A.png'), 2, 1.08, (0.5, 0.5))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Y lo probamos con croquetas de verdad, ajustando la porción hasta que sirviera bien.',
        ], VERDE_S, prueba, titulo='4 · Pruebas', velocidad=1.6),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Por qué el perro grande recibe más comida que el gato?',
                        'Porque la compuerta queda abierta más tiempo: cuatro veces el tiempo del gato.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Cómo sabe el Arduino cuándo servir, si no tiene reloj?',
                        'Usa millis(), un cronómetro que cuenta el tiempo desde que se encendió.', MORADO,
                        voz_respuesta='Usa mílis, un cronómetro que cuenta el tiempo desde que se encendió.'),
        escena_pregunta('Preguntas rápidas', '¿Cómo se cambia la mascota?',
                        'Cambiando el número de MASCOTA en el código: 1 gato, 2 perro pequeño y 3 perro grande.', MORADO,
                        voz_respuesta='Cambiando el número de la mascota en el código: uno, gato; dos, perro pequeño; y tres, perro grande.'),
        escena_lista('Para presentar', 'Su presentación: 3 minutos', NARANJA, [
            'El problema: mascotas solas en casa',
            ('Cómo diseñamos las piezas en Tinkercad', 'Cómo diseñamos las piezas en Tínkercad'),
            'Cómo lo simulamos antes de armarlo',
            'Demostración: porción con el botón y comida automática',
        ], intro='Para presentar, repártanse estas cuatro partes:', cierre='¡Y ensayen una vez antes de presentar!'),
        escena_final('Dispensador de comida para mascotas', NARANJA),
    ]
    return 'Dispensador de comida - Video de presentación', escenas
