# Guion del video de presentación del Mini fútbol con marcador electrónico (versión práctica con Wokwi, 10 sábados).
# Contenido de las guías 1 a 3 (Tinkercad), de las guías 4 a 10 práctica y de
# Códigos finales\Mini fútbol\futbol_marcador.
import os
import math
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import escena_etapas, NARANJA, AZUL, VERDE_S, MORADO

IMG = os.path.join(PLATAFORMA, 'contenido', 'mini-futbol', 'imagenes')
VID = os.path.join(VIDEOS, 'Mini fútbol')
CESPED = (21, 128, 61)          # color del proyecto
AZUL_EQ = (37, 99, 235)
ROJO_EQ = (220, 38, 38)


def img(nombre):
    return os.path.join(IMG, nombre)


# ---------------- la pantalla OLED ----------------
def oled(d, cx, cy, s, azul, rojo, queda=None, gol=None):
    """Pantalla OLED de 128 × 64 dibujada como en el programa: AZUL / ROJO arriba, el marcador y 'Quedan … s'."""
    w, h = 300 * s, 160 * s
    d.rounded_rectangle((cx - w / 2 - 14 * s, cy - h / 2 - 14 * s, cx + w / 2 + 14 * s, cy + h / 2 + 14 * s), radius=10 * s,
                        fill=(30, 58, 138, 255))
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=(8, 10, 16, 255))
    luz = (186, 230, 253, 255)
    chica = fuente('consolab.ttf', max(8, int(20 * s)))
    if gol:
        d.text((cx, cy - 22 * s), 'GOL!', font=fuente('consolab.ttf', max(10, int(64 * s))), fill=luz, anchor='mm')
        d.text((cx, cy + 50 * s), gol, font=fuente('consolab.ttf', max(8, int(34 * s))), fill=luz, anchor='mm')
        return
    d.text((cx - w / 2 + 12 * s, cy - h / 2 + 14 * s), 'AZUL', font=chica, fill=luz, anchor='lm')
    d.text((cx + w / 2 - 12 * s, cy - h / 2 + 14 * s), 'ROJO', font=chica, fill=luz, anchor='rm')
    d.text((cx, cy + 2 * s), f'{azul} - {rojo}', font=fuente('consolab.ttf', max(10, int(60 * s))), fill=luz, anchor='mm')
    if queda is not None:
        d.text((cx, cy + h / 2 - 16 * s), f'Quedan {queda} s', font=chica, fill=luz, anchor='mm')


# ---------------- la cancha vista desde arriba ----------------
def cancha(lienzo, t, cx, cy, s, pelota=None, alfa=1.0, marcador=(0, 0), queda=None, gol=None, luz_sensor=(False, False)):
    """Cancha de 52,5 × 34 cm vista desde arriba, centrada en (cx, cy); s = píxeles por cm."""
    L, A = 52.5 * s, 34 * s

    def dib(d):
        d.rounded_rectangle((cx - L / 2 - 30, cy - A / 2 - 30, cx + L / 2 + 30, cy + A / 2 + 30), radius=12,
                            fill=(214, 182, 140, 255), outline=(170, 135, 90, 255), width=3)          # base y bandas
        d.rectangle((cx - L / 2 - 30, cy - A / 2 - 30, cx + L / 2 + 30, cy - A / 2 - 14), fill=(148, 163, 184, 255))
        d.rectangle((cx - L / 2 - 30, cy + A / 2 + 14, cx + L / 2 + 30, cy + A / 2 + 30), fill=(148, 163, 184, 255))
        d.rectangle((cx - L / 2, cy - A / 2, cx + L / 2, cy + A / 2), fill=(34, 160, 80, 255))
        for k in range(6):                                                                      # franjas del césped
            if k % 2:
                d.rectangle((cx - L / 2 + k * L / 6, cy - A / 2, cx - L / 2 + (k + 1) * L / 6, cy + A / 2), fill=(30, 148, 72, 255))
        blanco = (255, 255, 255, 255)
        g = max(2, int(0.25 * s))
        d.rectangle((cx - L / 2, cy - A / 2, cx + L / 2, cy + A / 2), outline=blanco, width=g)
        d.line((cx, cy - A / 2, cx, cy + A / 2), fill=blanco, width=g)
        r = 4.6 * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=blanco, width=g)
        for lado in (-1, 1):
            x0 = cx + lado * L / 2
            d.rectangle((min(x0, x0 - lado * 8.3 * s), cy - 10.1 * s, max(x0, x0 - lado * 8.3 * s), cy + 10.1 * s), outline=blanco, width=g)
        # porterías (azul a la izquierda, roja a la derecha) con su sensor
        for lado, col, luz in ((-1, AZUL_EQ, luz_sensor[0]), (1, ROJO_EQ, luz_sensor[1])):
            x0 = cx + lado * L / 2
            d.rectangle((min(x0, x0 + lado * 4 * s), cy - 5 * s, max(x0, x0 + lado * 4 * s), cy + 5 * s), fill=(*col, 255))
            d.rectangle((min(x0 + lado * 0.6 * s, x0 + lado * 3.4 * s), cy - 4.2 * s, max(x0 + lado * 0.6 * s, x0 + lado * 3.4 * s), cy + 4.2 * s),
                        fill=(*claro(col, 0.6), 255))
            xs = x0 + lado * 4.8 * s
            d.rectangle((xs - 0.8 * s, cy - 1.6 * s, xs + 0.8 * s, cy + 1.6 * s), fill=(30, 64, 175, 255))
            d.ellipse((xs - 0.4 * s, cy - 2.4 * s, xs + 0.4 * s, cy - 1.6 * s), fill=(239, 68, 68, 255) if luz else (90, 30, 30, 255))
        if pelota:
            px, py = pelota
            bx, by = cx + px * s, cy + py * s
            rb = 1.3 * s
            d.ellipse((bx - rb, by - rb, bx + rb, by + rb), fill=(255, 255, 255, 255), outline=(40, 40, 40, 255), width=2)
            d.ellipse((bx - rb * 0.35, by - rb * 0.35, bx + rb * 0.35, by + rb * 0.35), fill=(40, 40, 40, 255))
        # soporte del marcador y protoboard abajo de la cancha
        oled(d, cx + 8 * s, cy + A / 2 + 95, 0.55, *marcador, queda=queda, gol=gol)
        d.rounded_rectangle((cx - 18 * s, cy + A / 2 + 55, cx - 6 * s, cy + A / 2 + 135), radius=6, fill=(241, 245, 249, 255),
                            outline=(148, 163, 184, 255), width=2)
        icono_boton(d, cx - 12 * s, cy + A / 2 + 95, 0.35)
        icono_buzzer(d, cx + 8 * s + 130, cy + A / 2 + 95, 0.35)
    capa(lienzo, alfa, dib)
    return {'azul': (cx - L / 2 - 2 * s, cy - 5 * s), 'roja': (cx + L / 2 + 2 * s, cy - 5 * s), 'cancha': (cx - 12 * s, cy + 8 * s),
            'bandas': (cx - 10 * s, cy - A / 2 - 22), 'pelota': None, 'marcador': (cx + 8 * s, cy + A / 2 + 50),
            'boton': (cx - 12 * s, cy + A / 2 + 135), 'sensor_azul': (cx - L / 2 - 4.8 * s, cy + 1.6 * s),
            'buzzer': (cx + 8 * s + 130, cy + A / 2 + 115)}


def partido(t, inicio=0.5):
    """Recorrido de la pelota (en cm desde el centro) con goles en momentos fijos. Devuelve pelota, goles y si hay GOL!."""
    goles = [(3.2, 'ROJO', 1), (7.6, 'AZUL', -1), (12.4, 'ROJO', 1)]       # (segundo, quien anota, portería: 1 = roja, -1 = azul)
    azul = rojo = 0
    pelota = (0.0, 0.0)
    mostrar = None
    previo = inicio
    for k, (tg, quien, lado) in enumerate(goles):
        if t < tg:
            f = suave((t - previo) / (tg - previo))
            x = lado * 28.5 * f
            y = 7 * math.sin(f * math.pi * (1.5 + k)) * (1 - f)
            pelota = (x, y)
            break
        if quien == 'ROJO':
            rojo += 1
        else:
            azul += 1
        if t < tg + 1.2:
            mostrar = quien
            pelota = (lado * 28.5, 0)
            break
        previo = tg + 1.2
        pelota = (0.0, 0.0)
    # el sensor de la portería donde entró la pelota se enciende
    luces = (pelota[0] < -27, pelota[0] > 27)
    return pelota, (azul, rojo), mostrar, luces


# ---------------- escenas: ¿de qué trata? ----------------
def escena_cancha():
    def dib(lienzo, t, m):
        pel, marc, gol, luces = partido(t % 16)
        cancha(lienzo, t, 960, 370, 17, pelota=pel, marcador=marc, gol=gol, queda=max(0, 120 - int(t)), luz_sensor=luces)
        titulo_area(lienzo, 'Un marcador que cuenta goles', CESPED)
    return Escena('¿De qué trata?', [
        'Una cancha de mini fútbol con un marcador electrónico.',
        'Cada portería tiene un sensor infrarrojo que detecta cuando entra la pelota.',
        'El Arduino suma el gol, lo muestra en una pantalla y lo celebra con el buzzer. Además, lleva el tiempo del partido.',
    ], dib, CESPED, despues=1.2)


def escena_partes():
    orden = [('azul', 'Portería azul', (150, 170), 0), ('roja', 'Portería roja', (1560, 170), 0),
             ('sensor_azul', 'Sensor infrarrojo', (60, 470), 0), ('cancha', 'Cancha a escala', (240, 620), 1),
             ('bandas', 'Bandas', (1480, 40), 1), ('marcador', 'Pantalla OLED en su soporte', (1340, 670), 2),
             ('buzzer', 'Buzzer', (1480, 800), 2), ('boton', 'Botón de inicio', (330, 790), 2)]

    def dib(lienzo, t, m):
        pts = cancha(lienzo, t, 960, 370, 17, marcador=(0, 0), queda=120)

        def etiq(d):
            for clave, texto, pos, frase in orden:
                etiqueta(d, pts[clave], pos, texto, alfa=m.desde(frase, t, 0.4))
        capa(lienzo, 1, etiq)
        titulo_area(lienzo, 'Sus partes', CESPED)
    return Escena('¿De qué trata?', [
        'Las dos porterías se imprimen en 3D: una azul y una roja, con el sensor detrás de su ventana.',
        'La cancha es de cartón, con sus líneas a escala y bandas a los lados.',
        'A un lado va el marcador: la pantalla y el buzzer en un soporte impreso, y el botón para empezar el partido.',
    ], dib, CESPED, entre=0.4, despues=1.2)


def escena_escala():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a = m.desde(0, t)
        # la cancha real, grande y con contorno; luego se encoge a la maqueta
        f = m.desde(1, t, 1.6)
        L = 1000 - 520 * f
        A = L * 68 / 105
        cx, cy = 700, 450
        def dibujo(dd):
            dd.rectangle((cx - L / 2, cy - A / 2, cx + L / 2, cy + A / 2), fill=(34, 160, 80, 255), outline=(255, 255, 255, 255), width=5)
            dd.line((cx, cy - A / 2, cx, cy + A / 2), fill=(255, 255, 255, 255), width=4)
            r = L * 9.15 / 105
            dd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 255), width=4)
            largo = '105 m' if f < 0.5 else '52,5 cm'
            ancho = '68 m' if f < 0.5 else '34 cm'
            dd.text((cx, cy - A / 2 - 40), largo, font=F_MEDIA, fill=(*TINTA, 255), anchor='mm')
            dd.text((cx + L / 2 + 30, cy), ancho, font=F_MEDIA, fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, a, dibujo)
        capa(lienzo, m.desde(1, t, 0.5), lambda dd: pastilla(dd, 1500, 240, 'Escala 1 : 200', MORADO, fnt=F_GRANDE, ancla='c'))
        capa(lienzo, m.desde(1, t, 0.5, 1.0), lambda dd: dd.text((1500, 360), '1 cm de la maqueta = 2 m', font=F_MEDIA,
                                                                  fill=(*TINTA, 255), anchor='mm'))
        capa(lienzo, m.desde(2, t, 0.5), lambda dd: (
            dd.text((1500, 500), '105 m ÷ 200 = 52,5 cm', font=fuente('consolab.ttf', 44), fill=(*TINTA, 255), anchor='mm'),
            dd.text((1500, 580), '68 m ÷ 200 = 34 cm', font=fuente('consolab.ttf', 44), fill=(*TINTA, 255), anchor='mm')))
        titulo_area(lienzo, 'Una cancha a escala', CESPED)
    return Escena('¿De qué trata?', [
        ('Una cancha profesional mide 105 por 68 metros.', 'Una cancha profesional mide ciento cinco por sesenta y ocho metros.'),
        ('Para que quepa en la mesa, usamos una escala 1 a 200: cada centímetro de la maqueta son dos metros.',
         'Para que quepa en la mesa, usamos una escala uno a doscientos: cada centímetro de la maqueta son dos metros.'),
        ('Por eso nuestra cancha mide 52,5 por 34 centímetros.', 'Por eso nuestra cancha mide cincuenta y dos punto cinco, por treinta y cuatro centímetros.'),
    ], dib, CESPED, despues=1.0)


# ---------------- escenas: ¿cómo funciona? ----------------
def sensor_ir(d, cx, cy, s, activo=False):
    d.rounded_rectangle((cx - 70 * s, cy - 50 * s, cx + 70 * s, cy + 50 * s), radius=8 * s, fill=(30, 64, 175, 255))
    for k, col in ((-1, (20, 20, 20)), (1, (230, 230, 240))):
        d.ellipse((cx + k * 34 * s - 22 * s, cy - 22 * s, cx + k * 34 * s + 22 * s, cy + 22 * s), fill=(*col, 255))
    d.ellipse((cx + 46 * s, cy + 30 * s, cx + 60 * s, cy + 44 * s), fill=(239, 68, 68, 255) if activo else (90, 30, 30, 255))


def escena_comunica():
    centro = ('Arduino UNO', 'el cerebro', lambda d, x, y, t, s: icono_arduino(d, x, y, s), 0)
    entradas = [('Sensor portería azul', 'D3', lambda d, x, y, t, s: sensor_ir(d, x, y, 0.65 * s, (t * 0.8) % 2 < 0.4), 1, AZUL_EQ),
                ('Sensor portería roja', 'D4', lambda d, x, y, t, s: sensor_ir(d, x, y, 0.65 * s, (t * 0.8 + 1) % 2 < 0.4), 1, ROJO_EQ),
                ('Botón de inicio', 'D2', lambda d, x, y, t, s: icono_boton(d, x, y, 0.8 * s, presionado=(t * 1.2) % 2 < 0.3), 1, AZUL)]
    salidas = [('Pantalla OLED', 'A4 y A5 · I2C', lambda d, x, y, t, s: oled(d, x, y, 0.42 * s, 1, 2), 2, CESPED),
               ('Buzzer', 'D5 · silbato y goles', lambda d, x, y, t, s: icono_buzzer(d, x, y, 0.75 * s, sonando=float((t * 1.5) % 2 < 1)), 2, CESPED)]
    return escena_bloques('¿Cómo funciona?', AZUL, [
        'El cerebro es un Arduino UNO.',
        'Lee los dos sensores de las porterías y el botón de inicio.',
        'Y maneja la pantalla, que muestra el marcador y el tiempo, y el buzzer.',
    ], centro, entradas, salidas)


def escena_sensor():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a = m.desde(0, t)
        ciclo = 4.0
        f = (max(0.0, t - m.t[1]) % ciclo) / ciclo if t > m.t[1] else 0.0
        bx = 1500 - 650 * math.sin(math.pi * f)
        cerca = bx < 1050
        capa(lienzo, a, lambda dd: sensor_ir(dd, 520, 420, 2.2, activo=cerca))
        capa(lienzo, a, lambda dd: (dd.text((445, 560), 'emite', font=F_NORMAL, fill=(*GRIS, 255), anchor='mm'),
                                    dd.text((595, 560), 'recibe', font=F_NORMAL, fill=(*GRIS, 255), anchor='mm')))
        if t > m.t[0] + 1.0:
            # luz infrarroja que sale del emisor
            for k in range(4):
                x = 600 + ((t * 300 + k * 110) % 440)
                if x < bx - 50 or not cerca:
                    d.arc((x - 30, 330, x + 30, 430), -40, 40, fill=(244, 114, 182), width=5)
            if cerca:
                for k in range(3):
                    x = bx - 60 - ((t * 300 + k * 120) % max(1, (bx - 680)))
                    d.arc((x - 30, 410, x + 30, 510), 140, 220, fill=(244, 114, 182), width=5)
        if t > m.t[1]:
            d.ellipse((bx - 60, 360, bx + 60, 480), fill=BLANCO, outline=(40, 40, 40), width=4)
            d.ellipse((bx - 20, 400, bx + 20, 440), fill=(40, 40, 40))
        capa(lienzo, m.desde(1, t), lambda dd: pastilla(dd, 520, 680, 'OUT: LOW' if cerca else 'OUT: HIGH', ROJO if cerca else GRIS,
                                                     fnt=F_GRANDE, ancla='c'))
        if m.frase(t) >= 2:
            capa(lienzo, m.desde(2, t), lambda dd: (
                dd.rounded_rectangle((1150, 600, 1850, 820), radius=24, fill=(255, 255, 255, 255), outline=(*AZUL_EQ, 255), width=5),
                dd.text((1500, 660), 'Entra en la portería azul', font=F_NORMAL, fill=(*AZUL_EQ, 255), anchor='mm'),
                dd.text((1500, 750), '→ gol del ROJO', font=F_GRANDE, fill=(*ROJO_EQ, 255), anchor='mm')))
        titulo_area(lienzo, 'El sensor infrarrojo', AZUL)
    return Escena('¿Cómo funciona?', [
        'El sensor tiene dos ojitos: uno emite luz infrarroja, que no vemos, y el otro la recibe.',
        'Si la pelota pasa frente a él, la luz rebota, el receptor la ve y la salida se pone en LOW.',
        'Ojo: si la pelota entra en la portería azul, el gol es para el rojo.',
    ], dib, AZUL, despues=1.6)


def escena_tiempo():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        base = 5000
        t0 = m.t[0] + 1.0
        ahora = base + int(max(0.0, t - t0) * 1000 * 6)           # 6 veces más rápido para que se note
        inicio = base
        pasado = ahora - inicio
        queda = max(0, (120000 - pasado) // 1000)
        a = m.desde(0, t)
        capa(lienzo, a, lambda dd: (icono_boton(dd, 260, 300, 1.1, presionado=t0 - 0.1 < t < t0 + 0.3,
                                                mano=suave((t - t0 + 0.7) / 0.6) if t < t0 + 0.4 else 0.0),
                                    dd.text((260, 430), 'Botón de inicio', font=F_NORMAL, fill=(*TINTA, 255), anchor='mm')))
        if t0 < t < t0 + 1.2:
            capa(lienzo, 1, lambda dd: icono_buzzer(dd, 260, 600, 0.9, sonando=1.0))
            pastilla(d, 260, 700, '¡silbato!', NARANJA, fnt=F_NORMAL, ancla='c')
        def cuentas(dd):
            dd.text((560, 240), f'inicio   = {inicio:>7} ms', font=fuente('consola.ttf', 48), fill=(*TINTA, 255), anchor='lm')
            dd.text((560, 320), f'millis() = {ahora:>7} ms', font=fuente('consola.ttf', 48), fill=(*TINTA, 255), anchor='lm')
            dd.line((560, 370, 1240, 370), fill=(*TINTA, 255), width=4)
            dd.text((560, 420), f'pasado   = {pasado:>7} ms', font=fuente('consolab.ttf', 48), fill=(*MORADO, 255), anchor='lm')
        capa(lienzo, m.desde(0, t, 0.6, 1.4), cuentas)
        capa(lienzo, m.desde(1, t), lambda dd: (
            dd.text((560, 560), 'DURACION = 120000 ms  (2 minutos)', font=fuente('consola.ttf', 40), fill=(*GRIS, 255), anchor='lm'),
            oled(dd, 1540, 380, 1.1, 0, 0, queda=queda)))
        titulo_area(lienzo, 'El tiempo del partido', AZUL)
    return Escena('¿Cómo funciona?', [
        ('Al presionar el botón de inicio, suena el silbato y el Arduino guarda el millis() de ese momento.',
         'Al presionar el botón de inicio, suena el silbato, y el Arduino guarda el mílis de ese momento.'),
        ('Restando, sabe cuánto lleva el partido, y muestra cuánto queda de los dos minutos.',
         'Restando, sabe cuánto lleva el partido, y muestra cuánto queda de los dos minutos.'),
    ], dib, AZUL, entre=0.6, despues=1.6)


def escena_antirrebote():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        x0, x1 = 220, 1700
        segs = 6.0
        X = lambda s_: x0 + (x1 - x0) * s_ / segs
        y_hi, y_lo = 330, 430
        # señal del sensor: la pelota entra en 1.0 s y rebota; otro gol en 4.2 s
        pulsos = [(1.0, 1.35), (1.55, 1.7), (1.9, 2.25), (4.2, 4.6)]
        avance = min(segs, max(0.0, (t - 0.6) * 1.1))
        a = m.desde(0, t)
        def senal_(dd):
            dd.text((x0 - 30, y_hi), 'HIGH', font=F_CHICA, fill=(*GRIS, 255), anchor='rm')
            dd.text((x0 - 30, y_lo), 'LOW', font=F_CHICA, fill=(*GRIS, 255), anchor='rm')
            pts = [(X(0), y_hi)]
            for p0, p1 in pulsos:
                if p0 > avance:
                    break
                pts += [(X(p0), y_hi), (X(p0), y_lo), (X(min(p1, avance)), y_lo)]
                if p1 <= avance:
                    pts += [(X(p1), y_hi)]
            pts.append((X(avance), pts[-1][1]))
            dd.line(pts, fill=(*TINTA, 255), width=6)
            dd.text((x0, 230), 'Sensor de la portería', font=F_MEDIA, fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, a, senal_)
        # conteo sin pausa (frase 0) y con pausa (frase 1)
        con_pausa = m.frase(t) >= 1
        b = m.desde(1, t)
        if con_pausa:
            for p in (1.0, 4.2):
                if p <= avance:
                    capa(lienzo, b, lambda dd, p=p: dd.rectangle((X(p), 470, X(min(p + 1.5, segs)), 520), fill=(*AMARILLO, 255)))
            capa(lienzo, b, lambda dd: dd.text((X(1.0) + 10, 560), 'PAUSA_GOL: 1,5 s sin contar', font=F_CHICA, fill=(*TINTA, 255), anchor='lm'))
        goles = 0
        for p0, p1 in pulsos:
            if p0 <= avance:
                cuenta = (not con_pausa) or p0 in (1.0, 4.2)
                if cuenta:
                    goles += 1
                    d.text((X(p0), 650), '+1', font=F_GRANDE, fill=(VERDE if con_pausa else ROJO), anchor='mm')
                else:
                    d.text((X(p0), 650), '×', font=F_GRANDE, fill=GRIS, anchor='mm')
        reales = sum(1 for p in (1.0, 4.2) if p <= avance)
        d.text((1500, 790), f'Marcador: {goles}   ·   Goles reales: {reales}', font=F_MEDIA, fill=TINTA, anchor='mm')
        titulo_area(lienzo, 'El antirrebote', AZUL)
    return Escena('¿Cómo funciona?', [
        'Cuando la pelota entra, rebota o se queda frente al sensor: sin protección, el marcador contaría varios goles.',
        ('Por eso, después de un gol, el marcador ignora los sensores durante una pausa: PAUSA_GOL, un segundo y medio.',
         'Por eso, después de un gol, el marcador ignora los sensores durante una pausa: pausa gol, un segundo y medio.'),
    ], dib, AZUL, entre=1.0, despues=2.2)


# ---------------- el código ----------------
def escena_codigo():
    loop = ['void loop() {',
            '  // 1. Esperar el botón para empezar',
            '  if (!jugando) { ... return; }',
            '',
            '  // 2. ¿Gol? (LOW = pelota en el sensor)',
            '  bool listo = millis() - ultimoGol > PAUSA_GOL;',
            '  if (listo && digitalRead(SENSOR_AZUL) == LOW)',
            '    gol(golesRojo, "ROJO");',
            '  if (listo && digitalRead(SENSOR_ROJO) == LOW)',
            '    gol(golesAzul, "AZUL");',
            '',
            '  // 3. Tiempo y fin del partido',
            '  unsigned long pasado = millis() - inicio;',
            '  if (pasado >= DURACION) { ... }',
            '  mostrarMarcador(DURACION - pasado);',
            '}']

    def dib(lienzo, t, m):
        f = max(0, m.frase(t))
        tramos = [(1, 2), (1, 2), (4, 9), (11, 14)]
        ventana_codigo(lienzo, (200, 40, W - 200, ALTO_AREA - 30), loop, 'futbol_marcador.ino', tramos[f], m.desde(f, t, 0.4) if f else 0.0,
                       fnt=fuente('consola.ttf', 34))
    return Escena('¿Cómo lo construimos?', [
        'Por último, subimos el programa del marcador. El loop hace tres cosas:',
        'espera el botón para empezar;',
        'revisa si hubo gol, respetando la pausa;',
        'y lleva el tiempo hasta el final del partido.',
    ], dib, VERDE_S, entre=0.3, despues=1.2)


# ---------------- el guion ----------------
def guion(trabajo):
    p1 = os.path.join(VID, 'Mini fútbol - Parte 1 - Armamos la cancha.mp4')
    p3 = os.path.join(VID, 'Mini fútbol - Parte 3 - Subimos los programas y calibramos.mp4')
    armado = Clip(p1, *CLIP_ARMADO, trabajo, 'fut_armado')
    calibrar = Clip(p3, *CLIP_CALIBRAR, trabajo, 'fut_calibrar')
    prueba = Clip(p3, *CLIP_PRUEBA, trabajo, 'fut_prueba')
    escenas = [
        escena_logo(CESPED),
        escena_portada('Mini fútbol', 'Con marcador electrónico · Video de apoyo para presentar el proyecto', CESPED, [
            'Mini fútbol con marcador electrónico.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', CESPED, ['¿De qué trata?']),
        escena_cancha(),
        escena_partes(),
        escena_escala(),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_comunica(),
        escena_sensor(),
        escena_tiempo(),
        escena_antirrebote(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(('Guías 2 y 3', 'Guías 1 y 4 a 6', 'Guías 7 y 8', 'Guías 9 y 10')),
        escena_imagenes('¿Cómo lo construimos?', [
            ('En Tinkercad Codeblocks diseñamos la portería con simetría: hicimos la mitad y la copiamos en espejo.',
             'En Tínkercad, con bloques, diseñamos la portería con simetría: hicimos la mitad, y la copiamos en espejo.'),
            'Y el soporte del marcador, con la ventana de la pantalla y el agujero del buzzer.',
        ], VERDE_S, [(img('IMAGEN 2.2T.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 2.3T.png'), 0, 1.0, (0.5, 0.5), 3.0),
                     (img('IMAGEN 3.1T.png'), 1, 1.0, (0.5, 0.5))],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Simulamos el marcador en Wokwi, con botones en lugar de los sensores:',
             'Simulamos el marcador en Wókui, con botones en lugar de los sensores:'),
            'primero los goles, luego el tiempo del partido, y al final la pausa y los datos de cada gol.',
        ], VERDE_S, [(img('IMAGEN 3.2.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 6.1P.png'), 1, 1.0, (0.5, 0.5), 2.5)],
            titulo='2 · Simulación'),
        escena_clip('¿Cómo lo construimos?', [
            'Armamos la cancha a escala, con sus líneas, las bandas y las porterías.',
        ], VERDE_S, armado, titulo='3 · Armado', velocidad=1.5),
        escena_imagenes('¿Cómo lo construimos?', [
            'Conectamos los sensores de las porterías, el botón de inicio, el buzzer y la pantalla.',
        ], VERDE_S, [(img('IMAGEN 8.7A.png'), 0, 1.12, (0.5, 0.52))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Calibramos cada sensor con su tornillo, para que vea la pelota dentro de la portería, pero no por fuera.',
        ], VERDE_S, calibrar, titulo='4 · Pruebas', velocidad=1.3),
        escena_clip('¿Cómo lo construimos?', [
            ('Y con 20 goles de prueba medimos la precisión del marcador.', 'Y con veinte goles de prueba medimos la precisión del marcador.'),
        ], VERDE_S, prueba, titulo='4 · Pruebas', velocidad=1.3),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Cómo sabe el marcador que hubo gol?',
                        'El sensor infrarrojo ve la luz que rebota en la pelota y pone su salida en LOW.', MORADO),
        escena_pregunta('Preguntas rápidas', '¿Por qué no cuenta un gol dos veces?',
                        'Por el antirrebote: después de un gol ignora los sensores durante PAUSA_GOL, 1,5 segundos.', MORADO,
                        voz_respuesta='Por el antirrebote: después de un gol, ignora los sensores durante la pausa, un segundo y medio.'),
        escena_pregunta('Preguntas rápidas', '¿Por qué la cancha mide 52,5 cm?',
                        'Por la escala 1:200: los 105 m de una cancha real, divididos entre 200.', MORADO,
                        voz_pregunta='¿Por qué la cancha mide cincuenta y dos punto cinco centímetros?',
                        voz_respuesta='Por la escala uno a doscientos: los ciento cinco metros de una cancha real, divididos entre doscientos.'),
        escena_lista('Para presentar', 'Su presentación: 3 minutos', CESPED, [
            ('La cancha a escala y las piezas en Tinkercad', 'La cancha a escala, y las piezas en Tínkercad'),
            ('La simulación en Wokwi', 'La simulación en Wókui'),
            'Sensores, antirrebote y precisión del marcador, con la demostración de un gol',
        ], intro='Para presentar, repártanse estas tres partes:', cierre='¡Y ensayen una vez antes de presentar!'),
        escena_final('Mini fútbol con marcador electrónico', CESPED),
    ]
    return 'Mini fútbol - Video de presentación', escenas


# tramos de los videos paso a paso (segundos): se eligen mirando la hoja de contactos de cada video
CLIP_ARMADO = (170, 200)      # Parte 1: líneas, bandas y porterías
CLIP_CALIBRAR = (88, 112)     # Parte 3: tornillo azul con la pelota dentro y fuera
CLIP_PRUEBA = (176, 196)      # Parte 3: gol, GOL! y el marcador
