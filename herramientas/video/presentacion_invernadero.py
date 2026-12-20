# Guion del video de presentación del Mini invernadero inteligente (versión práctica con Wokwi, 9 sábados).
# Contenido de las guías 1 y 2 (Tinkercad), de las guías 3 a 9 práctica y de
# Códigos finales\Mini invernadero\invernadero_final.
import os
import math
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import escena_etapas, NARANJA, AZUL, VERDE_S, MORADO

IMG = os.path.join(PLATAFORMA, 'contenido', 'mini-invernadero', 'imagenes')
VID = os.path.join(VIDEOS, 'Mini invernadero')
HOJA = (77, 124, 15)          # verde hoja: color del proyecto
AGUA = (96, 165, 250)
TIERRA_SECA = (176, 132, 86)
TIERRA_HUMEDA = (101, 67, 33)


def img(nombre):
    return os.path.join(IMG, nombre)


# ---------------- el invernadero de frente (corte) ----------------
def planta(d, x, y, s, alto=1.0, a=255):
    """Tallo con hojas desde (x, y) hacia arriba."""
    h = 150 * s * alto
    d.line((x, y, x, y - h), fill=(56, 142, 60, a), width=max(3, int(8 * s)))
    for k, lado in ((0.35, -1), (0.6, 1), (0.85, -1)):
        yy = y - h * k
        d.ellipse((x + (0 if lado > 0 else -70 * s * alto), yy - 22 * s, x + (70 * s * alto if lado > 0 else 0), yy + 22 * s),
                  fill=(76, 175, 80, a))
    d.ellipse((x - 26 * s, y - h - 30 * s, x + 26 * s, y - h + 10 * s), fill=(102, 187, 106, a))


def invernadero(lienzo, cx, piso, s, ventana=0.0, bomba=None, t=0.0, humedad=0.2, luz=False, alfa=1.0):
    """Corte de frente del invernadero. ventana: 0 cerrada – 1 abierta. bomba: segundos desde que se encendió (o None).
    humedad: 0 seca – 1 mojada (color de la tierra). Devuelve puntos para las etiquetas."""
    def P(x, y):
        return (cx + x * s, piso + y * s)

    def R(x0, y0, x1, y1):
        a, b = P(x0, y0), P(x1, y1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    w = lambda n: max(2, int(n * s))

    def dib(d):
        # caja de vidrio (sin la pared de adelante)
        d.rectangle(R(-400, -450, 400, 0), fill=(224, 242, 254, 255), outline=(125, 160, 190, 255), width=w(6))
        d.rectangle(R(-415, 0, 415, 16), fill=(205, 170, 125, 255))
        # luz de crecimiento bajo el techo
        if luz:
            d.polygon([P(-150, -425), P(-260, -160), P(-40, -160)], fill=(254, 249, 195, 255))
        d.rounded_rectangle(R(-190, -440, -110, -418), radius=w(8), fill=(255, 255, 255, 255) if luz else (203, 213, 225, 255),
                            outline=(120, 130, 140, 255), width=w(2))
        # compartimento seco
        d.rectangle(R(240, -170, 400, 0), fill=(226, 232, 240, 255), outline=(125, 140, 160, 255), width=w(5))
        icono_arduino(d, *P(320, -95), 0.42 * s)
        # depósito de agua con la bomba
        d.rectangle(R(-370, -210, -200, 0), fill=(240, 249, 255, 255), outline=(120, 160, 200, 255), width=w(4))
        d.rectangle(R(-366, -150, -204, -4), fill=mezclar((240, 249, 255), AGUA, 0.55))
        d.rounded_rectangle(R(-320, -50, -260, -12), radius=w(8), fill=(40, 40, 40, 255))
        encendida = bomba is not None and 0 <= bomba < 3.0
        if encendida:
            for k in range(4):
                f = (t * 1.3 + k / 4) % 1
                x, y = -250 + 20 * math.sin(k * 2.1), -55 - f * 70
                d.ellipse(R(x - 5, y - 5, x + 5, y + 5), outline=(255, 255, 255, 255), width=w(2))
        # manguera hasta el clip sobre la maceta
        d.line([P(-290, -50), P(-290, -330), P(-250, -370), P(10, -370), P(30, -350), P(30, -300)],
               fill=(203, 213, 225, 255), width=w(10), joint='curve')
        d.rounded_rectangle(R(10, -318, 50, -292), radius=w(6), fill=(234, 88, 12, 255))
        if bomba is not None and bomba >= 0.3:
            dura = 3.0
            fin = min(bomba, dura)
            corte = max(0.0, bomba - dura)
            y0 = -290 + 900 * corte * corte
            y1 = min(-160, -290 + 900 * (fin - 0.3) ** 2)
            if y1 > y0:
                d.line([P(30, y0), P(30, y1)], fill=(*AGUA, 255), width=w(8))
        # maceta, tierra y planta
        d.polygon([P(-110, -160), P(110, -160), P(85, 0), P(-85, 0)], fill=(194, 120, 62, 255), outline=(140, 80, 40, 255))
        d.rectangle(R(-106, -168, 106, -150), fill=mezclar(TIERRA_SECA, TIERRA_HUMEDA, humedad) + (255,))
        planta(d, *P(-60, -165), s)
        # sensor de humedad clavado en la tierra
        d.rectangle(R(72, -230, 92, -100), fill=(30, 30, 30, 255))
        d.rectangle(R(64, -262, 100, -226), fill=(30, 30, 30, 255))
        # sensor de temperatura en la pared
        d.rounded_rectangle(R(150, -330, 205, -260), radius=w(6), fill=(255, 255, 255, 255), outline=(37, 99, 235, 255), width=w(3))
        for k in range(3):
            d.line(P(160, -312 + k * 18) + P(195, -312 + k * 18), fill=(148, 163, 184, 255), width=w(3))
        # techo con la ventana (gira sobre la bisagra de la izquierda) y el servo que la empuja
        ang = math.radians(32 * ventana)
        hx, hy = P(60, -450)
        largo = 200 * s
        ex, ey = hx + largo * math.cos(ang), hy - largo * math.sin(ang)
        d.rectangle(R(-415, -462, 60, -444), fill=(148, 163, 184, 255))
        d.rectangle(R(260, -462, 415, -444), fill=(148, 163, 184, 255))
        d.line((hx, hy - 9 * s, ex, ey - 9 * s), fill=(56, 189, 248, 255), width=w(18))
        d.ellipse((hx - 12 * s, hy - 21 * s, hx + 12 * s, hy + 3 * s), fill=(34, 197, 94, 255))
        sx, sy = P(240, -400)
        d.rounded_rectangle((sx - 34 * s, sy - 22 * s, sx + 34 * s, sy + 22 * s), radius=w(5), fill=(29, 78, 216, 255))
        px, py = hx + 150 * s * math.cos(ang), hy - 150 * s * math.sin(ang)
        d.line((sx - 20 * s, sy - 22 * s, px, py), fill=(202, 138, 4, 255), width=w(8))
    capa(lienzo, alfa, dib)
    return {'caja': P(-400, -300), 'luz': P(-150, -418), 'deposito': P(-370, -120), 'bomba': P(-290, -30),
            'manguera': P(-170, -370), 'clip': P(30, -318), 'maceta': P(-60, -60), 'planta': P(-60, -270),
            'humedad': P(82, -230), 'temperatura': P(205, -295), 'ventana': P(160, -460), 'servo': P(240, -378),
            'compartimento': P(400, -100)}


# ---------------- escenas: ¿de qué trata? ----------------
def escena_planta():
    necesidades = [('Agua', AGUA), ('Luz', AMARILLO), ('Temperatura', (239, 68, 68)), ('Aire', (148, 163, 184))]

    def icono(d, i, x, y, t):
        if i == 0:
            d.polygon([(x, y - 50), (x + 34, y + 6), (x - 34, y + 6)], fill=(*AGUA, 255))
            d.ellipse((x - 34, y - 26, x + 34, y + 42), fill=(*AGUA, 255))
        elif i == 1:
            for k in range(8):
                a = k * math.pi / 4 + t * 0.4
                d.line((x + math.cos(a) * 40, y + math.sin(a) * 40, x + math.cos(a) * 58, y + math.sin(a) * 58), fill=(*AMARILLO, 255), width=8)
            d.ellipse((x - 32, y - 32, x + 32, y + 32), fill=(*AMARILLO, 255))
        elif i == 2:
            d.rounded_rectangle((x - 13, y - 55, x + 13, y + 25), radius=13, fill=(255, 255, 255, 255), outline=(*TINTA, 255), width=4)
            d.ellipse((x - 24, y + 12, x + 24, y + 58), fill=(239, 68, 68, 255))
            d.rectangle((x - 5, y - 20, x + 5, y + 20), fill=(239, 68, 68, 255))
        else:
            for k in range(3):
                yy = y - 30 + k * 30
                d.arc((x - 50 + 10 * k, yy - 20, x + 40, yy + 20), 200, 360, fill=(100, 116, 139, 255), width=7)

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a = m.desde(0, t)
        def maceta(dd):
            dd.polygon([(860, 560), (1060, 560), (1035, 720), (885, 720)], fill=(194, 120, 62, 255))
            dd.rectangle((864, 548, 1056, 566), fill=(*TIERRA_HUMEDA, 255))
            planta(dd, 960, 552, 1.8, alto=0.9 + 0.1 * suave(t / 6))
        capa(lienzo, a, maceta)
        pos = [(560, 260), (1360, 260), (560, 620), (1360, 620)]
        for i, (nombre, col) in enumerate(necesidades):
            b = m.desde(0, t, 0.5, retraso=0.8 + i * 0.6)
            def tarjeta_n(dd, i=i, nombre=nombre, col=col):
                x, y = pos[i]
                dd.rounded_rectangle((x - 150, y - 110, x + 150, y + 110), radius=26, fill=(255, 255, 255, 255), outline=(*col, 255), width=6)
                icono(dd, i, x, y - 20, t)
                dd.text((x, y + 75), nombre, font=F_MEDIA, fill=(*TINTA, 255), anchor='mm')
            capa(lienzo, b, tarjeta_n)
        if m.frase(t) >= 1:
            c = m.desde(1, t)
            def casa(dd):
                dd.polygon([(760, 420), (960, 300), (1160, 420)], outline=(*HOJA, 255), width=8)
                dd.rectangle((780, 420, 1140, 740), outline=(*HOJA, 255), width=8)
            capa(lienzo, c, casa)
        titulo_area(lienzo, '¿Qué necesita una planta?', HOJA)
    return Escena('¿De qué trata?', [
        'Una planta necesita agua, luz, una temperatura adecuada y aire.',
        'Un invernadero es una casa para plantas: las protege y les da lo que necesitan.',
    ], dib, HOJA, despues=1.2)


def escena_partes():
    def dib(lienzo, t, m):
        f = m.frase(t)
        b0 = m.t[2] + 1.2
        bomba = t - b0 if f >= 2 else None
        humedad = 0.15 + 0.75 * suave((t - b0 - 1.0) / 2.5) if f >= 2 else 0.15
        ventana = suave((t - m.t[3] - 1.0) / 1.0) if f >= 3 else 0.0
        luz = f >= 4 and (t - m.t[4]) % 3 < 2.2
        pts = invernadero(lienzo, 900, 868, 1.45, ventana=ventana, bomba=bomba, t=t, humedad=humedad, luz=luz)
        orden = [('maceta', 'Maceta', (520, 832), 1), ('humedad', 'Sensor de humedad', (1360, 520), 1),
                 ('compartimento', 'Arduino, en el compartimento seco', (1080, 832), 1),
                 ('deposito', 'Depósito', (60, 560), 2), ('bomba', 'Bomba', (120, 760), 2), ('manguera', 'Manguera', (300, 110), 2),
                 ('temperatura', 'Sensor de temperatura', (1340, 360), 3), ('ventana', 'Ventana', (1380, 110), 3),
                 ('servo', 'Servo', (1440, 220), 3), ('luz', 'Luz de crecimiento', (720, 50), 4)]

        def etiq(d):
            for clave, texto, pos, frase in orden:
                etiqueta(d, pts[clave], pos, texto, alfa=m.desde(frase, t, 0.4))
        capa(lienzo, 1, etiq)
        titulo_area(lienzo, 'Nuestro invernadero', HOJA)
    return Escena('¿De qué trata?', [
        'El nuestro es inteligente.',
        'La maceta tiene un sensor de humedad; el Arduino va en un compartimento seco, lejos del agua.',
        'Si la tierra está seca, una bomba saca agua del depósito y riega por una manguera.',
        'Si hace calor, un servo abre la ventana del techo.',
        'Y una luz de crecimiento se enciende y se apaga sola.',
    ], dib, HOJA, entre=0.35, despues=1.6)


def escena_control():
    def dib(lienzo, t, m):
        for i, (x, nombre, col) in enumerate(((620, 'Con sistema', HOJA), (1300, 'Control', GRIS))):
            a = m.desde(0, t, 0.5, retraso=i * 0.5)
            def maceta(dd, x=x, nombre=nombre, col=col, i=i):
                dd.polygon([(x - 130, 480), (x + 130, 480), (x + 100, 680), (x - 100, 680)], fill=(194, 120, 62, 255))
                dd.rectangle((x - 126, 468, x + 126, 486), fill=(*TIERRA_HUMEDA, 255))
                crece = 0.6 + 0.4 * suave((t - m.t[1]) / 3.0) if t > m.t[1] else 0.6
                planta(dd, x, 472, 1.9, alto=crece * (1.0 if i == 0 else 0.92))
                dd.rounded_rectangle((x - 140, 560, x + 140, 620), radius=12, fill=(255, 255, 255, 255), outline=(*col, 255), width=4)
                dd.text((x, 590), nombre, font=F_NORMAL, fill=(*TINTA, 255), anchor='mm')
            capa(lienzo, a, maceta)
        capa(lienzo, m.desde(0, t, 0.5, 1.0), lambda dd: dd.text((620, 760), 'la riega el invernadero', font=F_NORMAL, fill=(*GRIS, 255), anchor='mm'))
        capa(lienzo, m.desde(0, t, 0.5, 1.5), lambda dd: dd.text((1300, 760), 'la regamos a mano', font=F_NORMAL, fill=(*GRIS, 255), anchor='mm'))
        if t > m.t[1]:
            capa(lienzo, m.desde(1, t), lambda dd: pastilla(dd, 960, 820, '¿Cuál creció más?', MORADO, fnt=F_MEDIA, ancla='c'))
        titulo_area(lienzo, 'El grupo control', HOJA)
    return Escena('¿De qué trata?', [
        'Sembramos dos macetas iguales: una la cuida el invernadero, y la otra, la de control, la regamos a mano.',
        'Al final las medimos y comparamos, para ver si el sistema ayudó a la planta.',
    ], dib, HOJA, despues=1.4)


# ---------------- escenas: ¿cómo funciona? ----------------
def escena_comunica():
    centro = ('Arduino UNO', 'el cerebro', lambda d, x, y, t, s: icono_arduino(d, x, y, s), 0)
    entradas = [('Sensor de humedad', 'A0 · la tierra', lambda d, x, y, t, s: sensor_suelo(d, x, y, 0.8 * s), 1, AZUL),
                ('Sensor de temperatura', 'D7 · DHT11', lambda d, x, y, t, s: sensor_dht(d, x, y, 0.8 * s), 1, AZUL),
                ('Botón', 'D2 · regar a mano', lambda d, x, y, t, s: icono_boton(d, x, y, 0.8 * s, presionado=(t * 1.2) % 2 < 0.3), 1, AZUL)]
    salidas = [('Relé y bomba', 'D8 · el riego', lambda d, x, y, t, s: icono_rele(d, x, y, 0.75 * s, encendido=(t * 0.8) % 2 < 1), 2, HOJA),
               ('Servo', 'D9 · la ventana', lambda d, x, y, t, s: icono_servo(d, x, y, 0.8 * s, angulo=60 * (math.sin(t) > 0)), 2, HOJA),
               ('Luz', 'D6 · el LED blanco', lambda d, x, y, t, s: icono_led(d, x, y - 8 * s, 0.75 * s, encendido=(t * 0.7) % 2 < 1,
                                                                            color=(230, 230, 210)), 2, HOJA)]
    return escena_bloques('¿Cómo funciona?', AZUL, [
        'El cerebro es un Arduino UNO.',
        'Lee la humedad de la tierra, la temperatura y un botón para regar a mano.',
        'Y controla la bomba con un relé, el servo de la ventana y la luz.',
    ], centro, entradas, salidas)


def escena_riego():
    UMBRAL = 500

    def valor(t, m):
        """Número del sensor: sube despacio (se seca), baja al regar."""
        r0 = m.t[1] + 2.0
        if t < r0:
            return 380 + (t / r0) * 160
        return 540 - 300 * suave((t - r0 - 0.8) / 2.5)

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        v = valor(t, m)
        r0 = m.t[1] + 2.0
        bomba = t - r0 if t > r0 else None
        hum = 0.12 + 0.75 * suave((t - r0 - 1.0) / 2.5) if t > r0 else 0.12
        invernadero(lienzo, 570, 850, 1.3, bomba=bomba, t=t, humedad=hum)
        # medidor del sensor
        x0, x1, y = 1150, 1840, 300
        capa(lienzo, m.desde(0, t), lambda dd: (
            dd.text((x0, y - 90), 'Sensor de humedad (A0)', font=F_MEDIA, fill=(*TINTA, 255), anchor='lm'),
            dd.rounded_rectangle((x0, y - 30, x1, y + 30), radius=16, fill=(235, 238, 242, 255)),
            dd.rounded_rectangle((x0, y - 30, x0 + (x1 - x0) * v / 1023, y + 30), radius=16,
                                 fill=(*(mezclar(AGUA, TIERRA_SECA, min(1, max(0, (v - 200) / 400)))), 255)),
            dd.text((x0, y + 70), 'húmeda', font=F_CHICA, fill=(*GRIS, 255), anchor='lm'),
            dd.text((x1, y + 70), 'seca', font=F_CHICA, fill=(*GRIS, 255), anchor='rm'),
            dd.text((x1 - 10, y - 90), str(int(v)), font=fuente('consolab.ttf', 56), fill=(*TINTA, 255), anchor='rm')))
        xu = x0 + (x1 - x0) * UMBRAL / 1023
        capa(lienzo, m.desde(1, t), lambda dd: (
            dd.line((xu, y - 55, xu, y + 55), fill=(*ROJO, 255), width=6),
            dd.text((xu, y + 110), 'UMBRAL_SECO = 500', font=fuente('consolab.ttf', 32), fill=(*ROJO, 255), anchor='mm')))
        if bomba is not None and bomba < 3.0:
            pastilla(d, 1495, 520, 'Regando 3 s', AZUL, fnt=F_GRANDE, ancla='c')
        elif bomba is not None and bomba < 8.0:
            pastilla(d, 1495, 520, 'Espera 5 s: el agua baja', GRIS, fnt=F_MEDIA, ancla='c')
        if m.frase(t) >= 2:
            capa(lienzo, m.desde(2, t), lambda dd: (icono_boton(dd, 1260, 720, 0.8, mano=suave(((t - m.t[2]) % 3) / 0.6) * (((t - m.t[2]) % 3) < 1.2)),
                                                    dd.text((1350, 720), 'Botón: regar a mano', font=F_MEDIA, fill=(*TINTA, 255), anchor='lm')))
        titulo_area(lienzo, 'El riego automático', AZUL)
    return Escena('¿Cómo funciona?', [
        'El sensor de humedad da un número: mientras más seca está la tierra, más alto.',
        'Si pasa del umbral, el relé enciende la bomba tres segundos, y espera cinco a que el agua baje.',
        'Con el botón también se puede regar a mano.',
    ], dib, AZUL, entre=0.6, despues=1.4, minimo=0)


def escena_histeresis():
    def temp_en(x):
        """Curva de temperatura de ejemplo (x de 0 a 1)."""
        return 28.5 + 3.2 * math.sin(x * 2 * math.pi * 1.5 - 1.2) + 0.6 * math.sin(x * 17)

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        gx0, gx1, gy0, gy1 = 160, 1260, 160, 760
        tmin, tmax = 23.0, 34.0
        Y = lambda temp: gy1 - (temp - tmin) / (tmax - tmin) * (gy1 - gy0)
        d.rounded_rectangle((gx0 - 30, gy0 - 30, gx1 + 30, gy1 + 30), radius=20, fill=BLANCO, outline=(203, 213, 225), width=3)
        capa(lienzo, m.desde(0, t), lambda dd: (
            dd.line((gx0, Y(30), gx1, Y(30)), fill=(*ROJO, 255), width=5),
            dd.text((gx1 + 45, Y(30)), 'abrir: 30 °C', font=F_NORMAL, fill=(*ROJO, 255), anchor='lm')))
        capa(lienzo, m.desde(0, t, 0.6, 1.5), lambda dd: (
            dd.line((gx0, Y(27), gx1, Y(27)), fill=(*AZUL, 255), width=5),
            dd.text((gx1 + 45, Y(27)), 'cerrar: 27 °C', font=F_NORMAL, fill=(*AZUL, 255), anchor='lm')))
        capa(lienzo, m.desde(1, t), lambda dd: dd.rectangle((gx0, Y(30), gx1, Y(27)), fill=(251, 191, 36, 50)))
        # la curva avanza con el tiempo y la ventana sigue la regla con histéresis
        avance = min(1.0, max(0.0, (t - 0.5) / (m.dur - 1.5)))
        abierta = False
        puntos, tramos = [], []
        n = int(400 * avance)
        for k in range(n + 1):
            x = k / 400
            tp = temp_en(x)
            if tp > 30:
                abierta = True
            if tp < 27:
                abierta = False
            puntos.append((gx0 + x * (gx1 - gx0), Y(tp)))
            tramos.append(abierta)
        for k in range(1, len(puntos)):
            if tramos[k]:
                d.rectangle((puntos[k - 1][0], gy1 - 18, puntos[k][0] + 1, gy1), fill=(56, 189, 248))
        if len(puntos) > 1:
            d.line(puntos, fill=TINTA, width=6)
            d.ellipse((puntos[-1][0] - 12, puntos[-1][1] - 12, puntos[-1][0] + 12, puntos[-1][1] + 12), fill=TINTA)
        d.text((gx0, gy1 + 60), 'franja celeste: ventana abierta', font=F_CHICA, fill=GRIS, anchor='lm')
        # la ventana a la derecha
        temp = temp_en(avance)
        estado = tramos[-1] if tramos else False
        hx, hy = 1610, 470
        ang = math.radians(35 if estado else 0)
        d.rectangle((1580, 480, 1850, 700), fill=(224, 242, 254), outline=(125, 160, 190), width=5)
        d.line((hx, hy, hx + 210 * math.cos(ang), hy - 210 * math.sin(ang)), fill=(56, 189, 248), width=18)
        d.text((1715, 760), f'{temp:.1f} °C', font=fuente('consolab.ttf', 54), fill=TINTA, anchor='mm')
        d.text((1715, 830), 'abierta' if estado else 'cerrada', font=F_MEDIA, fill=(VERDE if estado else GRIS), anchor='mm')
        titulo_area(lienzo, 'La ventana y la histéresis', AZUL)
    return Escena('¿Cómo funciona?', [
        ('La ventana se abre con calor, sobre 30 grados, y se cierra bajo 27.',
         'La ventana se abre con calor, sobre treinta grados, y se cierra bajo veintisiete.'),
        ('Entre 27 y 30 se queda como estaba: así no abre y cierra sin parar. Eso se llama histéresis.',
         'Entre veintisiete y treinta se queda como estaba: así no abre y cierra sin parar. Eso se llama histéresis.'),
    ], dib, AZUL, entre=0.8, despues=3.0)


def escena_luz_datos():
    lineas = ['512,26.00', '515,26.10', '519,26.10', '523,26.20', '531,26.20', '298,26.30', '301,26.30']

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        # temporizador de la luz
        a = m.desde(0, t)
        ciclo = 4.0
        f = (t % ciclo) / ciclo
        encendida = f < 0.5
        def luz(dd):
            icono_led(dd, 320, 330, 1.6, encendido=encendida, color=(235, 235, 215))
            x0, x1, y = 120, 760, 560
            dd.rounded_rectangle((x0, y, (x0 + x1) / 2, y + 50), radius=12, fill=(254, 240, 138, 255))
            dd.rounded_rectangle(((x0 + x1) / 2, y, x1, y + 50), radius=12, fill=(203, 213, 225, 255))
            dd.text(((3 * x0 + x1) / 4, y + 95), 'LUZ_ON: 1 min', font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
            dd.text(((x0 + 3 * x1) / 4, y + 95), 'LUZ_OFF: 1 min', font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
            xm = x0 + (x1 - x0) * f
            dd.polygon([(xm, y - 6), (xm - 16, y - 34), (xm + 16, y - 34)], fill=(*TINTA, 255))
            dd.text((440, 730), 'millis() % ciclo', font=fuente('consolab.ttf', 40), fill=(*MORADO, 255), anchor='mm')
        capa(lienzo, a, luz)
        # Monitor serie y gráfica
        b = m.desde(1, t)
        n = int(max(0, t - m.t[1]) * 2.2)
        def datos(dd):
            dd.rounded_rectangle((900, 120, 1360, 760), radius=14, fill=(30, 41, 59, 255))
            dd.text((925, 155), 'Monitor serie', font=F_CHICA, fill=(203, 213, 225, 255), anchor='lm')
            vis = [lineas[k % len(lineas)] for k in range(n)][-9:]
            for k, l in enumerate(vis):
                dd.text((925, 220 + k * 60), l, font=fuente('consola.ttf', 40), fill=(230, 230, 230, 255), anchor='lm')
            gx0, gx1, gy0, gy1 = 1440, 1840, 200, 600
            dd.rectangle((gx0, gy0, gx1, gy1), fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=3)
            vals = [int(lineas[k % len(lineas)].split(',')[0]) for k in range(n)]
            if len(vals) > 1:
                pts = [(gx0 + 10 + k * (gx1 - gx0 - 20) / 20, gy1 - (v - 200) / 400 * (gy1 - gy0)) for k, v in enumerate(vals[:21])]
                dd.line(pts, fill=(*AZUL, 255), width=6)
            dd.text(((gx0 + gx1) / 2, gy1 + 45), 'humedad de la tierra', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            if n > 6:
                dd.text(((gx0 + gx1) / 2, gy1 + 110), '¡aquí regó!', font=F_MEDIA, fill=(*AZUL, 255), anchor='mm')
        capa(lienzo, b, datos)
        titulo_area(lienzo, 'La luz y los datos', AZUL)
    return Escena('¿Cómo funciona?', [
        'La luz de crecimiento se enciende y se apaga sola, como un temporizador: en el programa final, un minuto y un minuto.',
        'Y cada segundo, el Arduino escribe la humedad y la temperatura; con esos datos hacemos una gráfica.',
    ], dib, AZUL, entre=0.6, despues=2.0)


# ---------------- dibujos chicos ----------------
def sensor_suelo(d, cx, cy, s):
    d.rectangle((cx - 22 * s, cy - 70 * s, cx + 22 * s, cy - 30 * s), fill=(30, 30, 30, 255))
    d.polygon([(cx - 16 * s, cy - 30 * s), (cx + 16 * s, cy - 30 * s), (cx + 16 * s, cy + 50 * s), (cx, cy + 70 * s),
               (cx - 16 * s, cy + 50 * s)], fill=(30, 30, 30, 255))
    d.line((cx - 16 * s, cy, cx + 16 * s, cy), fill=(255, 255, 255, 255), width=max(2, int(3 * s)))


def sensor_dht(d, cx, cy, s):
    d.rounded_rectangle((cx - 36 * s, cy - 50 * s, cx + 36 * s, cy + 50 * s), radius=6 * s, fill=(37, 99, 235, 255))
    d.rectangle((cx - 26 * s, cy - 42 * s, cx + 26 * s, cy + 30 * s), fill=(255, 255, 255, 255))
    for k in range(4):
        d.line((cx - 20 * s, cy - 30 * s + k * 16 * s, cx + 20 * s, cy - 30 * s + k * 16 * s), fill=(148, 163, 184, 255), width=max(2, int(3 * s)))


# ---------------- el código ----------------
def escena_codigo():
    loop = ['void loop() {',
            '  // 1. Riego automático o manual',
            '  int suelo = analogRead(SENSOR_SUELO);',
            '  bool manual = digitalRead(BOTON) == LOW;',
            '  if (suelo > UMBRAL_SECO || manual) {',
            '    regar();',
            '    delay(5000);  // el agua baja',
            '  }',
            '  // 2. Ventilación con histéresis',
            '  float temp = dht.readTemperature();',
            '  if (temp > TEMP_ABRIR) ventana.write(ANGULO_ABIERTA);',
            '  if (temp < TEMP_CERRAR) ventana.write(0);',
            '  // 3. Luz con temporizador',
            '  // 4. Registro de datos: suelo,temperatura',
            '}']

    def dib(lienzo, t, m):
        f = max(0, m.frase(t))
        tramos = [(1, 7), (1, 7), (8, 11), (12, 13)]
        ventana_codigo(lienzo, (200, 40, W - 200, ALTO_AREA - 30), loop, 'invernadero_final.ino', tramos[f], m.desde(f, t, 0.4) if f else 0.0,
                       fnt=fuente('consola.ttf', 34))
    return Escena('¿Cómo lo construimos?', [
        'Por último, subimos el programa final. El loop hace cuatro cosas, una tras otra:',
        'riega si la tierra está seca o si presionan el botón;',
        'abre o cierra la ventana según la temperatura;',
        'y maneja la luz y escribe los datos.',
    ], dib, VERDE_S, entre=0.3, despues=1.2)


# ---------------- el guion ----------------
def guion(trabajo):
    p1 = os.path.join(VID, 'Mini invernadero - Parte 1 - Armamos la casa y la ventana.mp4')
    p3 = os.path.join(VID, 'Mini invernadero - Parte 3 - Subimos el programa y probamos.mp4')
    armado = Clip(p1, *CLIP_ARMADO, trabajo, 'inv_armado')
    prueba = Clip(p3, *CLIP_PRUEBA, trabajo, 'inv_prueba')
    escenas = [
        escena_logo(HOJA),
        escena_portada('Mini invernadero inteligente', 'Video de apoyo para presentar el proyecto', HOJA, [
            'Mini invernadero inteligente.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', HOJA, ['¿De qué trata?']),
        escena_planta(),
        escena_partes(),
        escena_control(),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_comunica(),
        escena_riego(),
        escena_histeresis(),
        escena_luz_datos(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(('Guía 2', 'Guías 3 a 5', 'Guías 6 y 7', 'Guías 8 y 9')),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Diseñamos en Tinkercad Codeblocks tres piezas: el soporte del servo, la bisagra y el clip de la manguera.',
             'Diseñamos en Tínkercad, con bloques, tres piezas: el soporte del servo, la bisagra, y el clip de la manguera.'),
        ], VERDE_S, [(img('IMAGEN 2.3T.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 2.4T.png'), 0, 1.0, (0.5, 0.5), 2.0),
                     (img('IMAGEN 2.5T.png'), 0, 1.0, (0.5, 0.5), 4.0)],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Simulamos la luz y la ventana en Wokwi;', 'Simulamos la luz y la ventana en Wókui;'),
            ('el riego con el relé, en Tinkercad Circuits;', 'el riego con el relé, en Tínkercad Sércuits;'),
            'y al final todo junto, con el sensor de temperatura.',
        ], VERDE_S, [(img('IMAGEN 3.2P.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 4.1P.png'), 1, 1.0, (0.5, 0.5)),
                     (img('IMAGEN 5.1P.png'), 2, 1.0, (0.5, 0.5))],
            titulo='2 · Simulación'),
        escena_clip('¿Cómo lo construimos?', [
            'Armamos la casa, la ventana con su bisagra, y el servo que la empuja.',
        ], VERDE_S, armado, titulo='3 · Armado', velocidad=1.5),
        escena_imagenes('¿Cómo lo construimos?', [
            'Conectamos el circuito: el servo y el botón, la luz y los sensores,',
            'y el relé con la fuente y la bomba, siempre lejos del agua.',
        ], VERDE_S, [(img('IMAGEN 7.6A.png'), 0, 1.1, (0.5, 0.52)), (img('IMAGEN 7.9A.png'), 1, 1.12, (0.5, 0.52))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Calibramos el umbral con tierra de verdad: muy seca, un poco húmeda y recién regada.',
            'Y lo probamos: con el sensor en tierra seca, riega solo.',
        ], VERDE_S, prueba, titulo="4 · Pruebas", velocidad=1.8),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Cómo sabe cuándo regar?',
                        'El sensor da un número más alto cuando la tierra está seca; si pasa del umbral que calibramos, riega.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Por qué la ventana usa dos temperaturas?',
                        'Para que no se abra y se cierre sin parar cerca de 30 °C: eso es la histéresis.', MORADO,
                        voz_respuesta='Para que no se abra y se cierre sin parar cerca de treinta grados: eso es la histéresis.'),
        escena_pregunta('Preguntas rápidas', '¿Para qué sirve la maceta control?',
                        'Para comparar: así sabemos si la planta creció mejor gracias al sistema.', MORADO),
        escena_lista('Para presentar', 'Su presentación: 4 minutos', HOJA, [
            '¿Qué necesita una planta y qué hace un invernadero?',
            ('Cómo diseñamos las piezas en Tinkercad y simulamos en Wokwi',
             'Cómo diseñamos las piezas en Tínkercad y simulamos en Wókui'),
            'Las dos plantas y la gráfica de los datos',
            'Demostración: secar la tierra y ver que riega',
        ], intro='Para presentar, repártanse estas cuatro partes:', cierre='¡Y ensayen una vez antes de presentar!'),
        escena_final('Mini invernadero inteligente', HOJA),
    ]
    return 'Mini invernadero - Video de presentación', escenas


# tramos de los videos paso a paso (segundos): se eligen mirando la hoja de contactos de cada video
CLIP_ARMADO = (126, 156)
CLIP_PRUEBA = (186, 216)
