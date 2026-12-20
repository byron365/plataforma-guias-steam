# Guion del video de presentación de la Banda transportadora clasificadora (versión práctica, 11 sábados).
# Contenido de la Guía 1, de las guías 2 a 11 práctica y de Códigos finales\Banda clasificadora
# (banda_nodo_banda y banda_clasificador).
import os
import math
from PIL import ImageDraw

from presentacion_comun import *
from presentacion_dispensador import escena_etapas, NARANJA, AZUL, VERDE_S, MORADO

IMG = os.path.join(PLATAFORMA, 'contenido', 'banda-clasificadora', 'imagenes')
VID = os.path.join(VIDEOS, 'Banda clasificadora')
TEAL = (13, 148, 136)
COLORES = [(220, 38, 38), (22, 163, 74), (37, 99, 235)]      # rojo, verde, azul
LETRAS = ['R', 'V', 'A']
ANG = [30, 90, 150]                                            # ángulos de la canaleta (del código)


def img(nombre):
    return os.path.join(IMG, nombre)


# ---------------- la banda vista desde arriba ----------------
class Banda:
    """Simula la banda vista desde arriba. piezas: [(color 0–2, segundo en que se pone en la banda)].
    Las piezas avanzan a 'vel' px/s, pasan por el túnel, caen por el puente y la canaleta las lleva al contenedor."""

    def __init__(self, x0=170, x1=1260, y=430, vel=170, piezas=(), paro=None):
        self.x0, self.x1, self.y, self.vel = x0, x1, y, vel
        self.xt = x0 + 0.55 * (x1 - x0)          # centro del túnel
        self.xf = x1 - 30                         # agujero del puente de salida
        self.pivote = (x1 + 95, y)
        self.piezas = list(piezas)
        self.paro = paro                          # (desde, hasta): la banda se detiene

    def avance(self, t):
        """Segundos 'de banda en movimiento' hasta t (descuenta el paro)."""
        if not self.paro:
            return t
        a, b = self.paro
        return t - max(0.0, min(t, b) - a)

    def pos(self, t0, t):
        return self.x0 + 70 + self.vel * (self.avance(t) - self.avance(t0))

    def tiempo_hasta(self, t0, x):
        """Momento en que la pieza puesta en t0 llega a x."""
        lo, hi = t0, t0 + 120
        for _ in range(40):
            mid = (lo + hi) / 2
            if self.pos(t0, mid) < x:
                lo = mid
            else:
                hi = mid
        return hi

    def eventos(self):
        ev = []
        for c, t0 in self.piezas:
            ev.append((c, t0, self.tiempo_hasta(t0, self.xt), self.tiempo_hasta(t0, self.xf)))
        return ev

    def angulo(self, t):
        """Ángulo de la canaleta: apunta al color de la siguiente pieza que va a caer, después de que cae la anterior."""
        ang, previo = 90.0, 90.0
        caida_anterior = -1e9
        for c, t0, tt, tf in self.eventos():
            s = max(tt, caida_anterior + 0.15)
            if t >= s:
                ang = previo + (ANG[c] - previo) * suave((t - s) / 0.35)
                previo = ANG[c]
            caida_anterior = tf
        return ang

    def cuentas(self, t):
        n = [0, 0, 0]
        for c, t0, tt, tf in self.eventos():
            if t >= tt + 0.15:
                n[c] += 1
        return n

    def dibujar(self, lienzo, t, alfa=1.0, pantalla=True, error=False, ir_activo=True):
        x0, x1, y = self.x0, self.x1, self.y
        px, py = self.pivote
        ang = self.angulo(t)
        movimiento = self.avance(t)

        def dib(d):
            # base de MDF
            d.rounded_rectangle((x0 - 70, y - 210, px + 380, y + 230), radius=24, fill=(222, 196, 156, 255),
                                outline=(180, 145, 100, 255), width=4)
            # contenedores, en arco frente a la canaleta
            cuenta = self.cuentas(t)
            for k in range(3):
                phi = math.radians(ANG[k] - 90)
                cx, cy = px + 265 * math.cos(phi), py + 265 * math.sin(phi)
                d.ellipse((cx - 66, cy - 66, cx + 66, cy + 66), fill=(255, 255, 255, 255), outline=(*COLORES[k], 255), width=8)
                d.text((cx, cy), str(cuenta[k]), font=F_MEDIA, fill=(*COLORES[k], 255), anchor='mm')
            # soportes de los rodillos y del motor
            for x in (x0, x1):
                d.rectangle((x - 30, y - 105, x + 30, y - 80), fill=(234, 88, 12, 255))
                d.rectangle((x - 30, y + 80, x + 30, y + 105), fill=(234, 88, 12, 255))
            # motor TT junto al rodillo del final
            d.rounded_rectangle((x1 - 45, y + 105, x1 + 45, y + 205), radius=10, fill=(250, 204, 21, 255),
                                outline=(180, 140, 10, 255), width=3)
            d.text((x1, y + 155), 'M', font=F_MEDIA, fill=(120, 90, 0, 255), anchor='mm')
            # rodillos y banda (con rayas que avanzan)
            d.rounded_rectangle((x0 - 26, y - 86, x0 + 26, y + 86), radius=20, fill=(160, 165, 172, 255))
            d.rounded_rectangle((x1 - 26, y - 86, x1 + 26, y + 86), radius=20, fill=(160, 165, 172, 255))
            d.rectangle((x0, y - 75, x1, y + 75), fill=(55, 60, 68, 255))
            paso = 70
            desfase = (movimiento * self.vel) % paso
            xr = x0 + desfase
            while xr < x1:
                d.line((xr, y - 75, xr, y + 75), fill=(75, 80, 90, 255), width=6)
                xr += paso
            # piezas sobre la banda
            for c, t0, tt, tf in self.eventos():
                if t < t0:
                    continue
                if t < tf:
                    x = self.pos(t0, t)
                    d.rounded_rectangle((x - 30, y - 30, x + 30, y + 30), radius=6, fill=(*COLORES[c], 255),
                                        outline=(40, 40, 40, 255), width=3)
            # puente de salida
            d.rectangle((x1 - 75, y - 100, x1 + 15, y + 100), outline=(22, 163, 74, 255), width=10)
            # canaleta (gira sobre el servo)
            phi = math.radians(ang - 90)
            ex, ey = px + 180 * math.cos(phi), py + 180 * math.sin(phi)
            nx, ny = -math.sin(phi) * 34, math.cos(phi) * 34
            d.polygon([(px + nx, py + ny), (ex + nx * 0.8, ey + ny * 0.8), (ex - nx * 0.8, ey - ny * 0.8), (px - nx, py - ny)],
                      fill=(234, 179, 8, 255), outline=(160, 110, 0, 255))
            d.rounded_rectangle((px - 40, py - 30, px + 40, py + 30), radius=6, fill=(29, 78, 216, 255))
            # piezas que bajan por la canaleta
            for c, t0, tt, tf in self.eventos():
                if tf <= t < tf + 0.55:
                    f = (t - tf) / 0.55
                    a2 = math.radians(self.angulo(tf + 0.01) - 90)
                    r = 30 + 235 * f
                    x, yy = px + r * math.cos(a2), py + r * math.sin(a2)
                    lado = 30 - 8 * f
                    d.rounded_rectangle((x - lado, yy - lado, x + lado, yy + lado), radius=6, fill=(*COLORES[c], 255),
                                        outline=(40, 40, 40, 255), width=3)
            # túnel de los sensores (encima de la banda)
            d.rectangle((self.xt - 80, y - 110, self.xt + 80, y + 110), fill=(30, 41, 59, 235))
            hay = any(tt - 0.25 <= t <= tt + 0.25 for c, t0, tt, tf in self.eventos())
            luz = (239, 68, 68) if (hay and ir_activo) else (90, 30, 30)
            d.ellipse((self.xt - 58, y + 72, self.xt - 38, y + 92), fill=(*luz, 255))          # sensor IR
            d.rounded_rectangle((self.xt - 22, y - 22, self.xt + 22, y + 22), radius=6, fill=(255, 255, 255, 255))   # sensor de color
            if pantalla:
                d.rounded_rectangle((x0 + 40, y - 395, x0 + 520, y - 255), radius=14, fill=(22, 101, 52, 255))
                d.rectangle((x0 + 62, y - 375, x0 + 498, y - 275), fill=(132, 204, 22, 255))
                linea1 = '  '.join(f'{LETRAS[k]}:{cuenta[k]}' for k in range(3))
                d.text((x0 + 78, y - 345), linea1, font=fuente('consolab.ttf', 40), fill=(20, 40, 10, 255), anchor='lm')
                if error:
                    d.text((x0 + 78, y - 297), 'ERROR: sin banda', font=fuente('consolab.ttf', 36), fill=(20, 40, 10, 255), anchor='lm')
        capa(lienzo, alfa, dib)
        return {'banda': (x0 + 0.3 * (x1 - x0), y + 75), 'rodillo': (x0, y - 86), 'motor': (x1, y + 205),
                'tunel': (self.xt, y - 110), 'ir': (self.xt - 48, y + 92), 'color': (self.xt, y),
                'puente': (x1 - 30, y - 100), 'canaleta': (px + 120, py), 'servo': (px, py + 30),
                'contenedores': (px + 265 * math.cos(math.radians(60)), py + 265 * math.sin(math.radians(60)) + 66),
                'pantalla': (x0 + 280, y - 255)}


def lote(n, inicio=0.6, cada=1.6, semilla=(0, 2, 1, 0, 1, 2, 2, 0, 1)):
    return [(semilla[i % len(semilla)], inicio + i * cada) for i in range(n)]


# ---------------- escenas: ¿de qué trata? ----------------
def escena_fabrica():
    banda = Banda(piezas=lote(14, cada=1.3), x0=170, x1=1240, y=520)

    def dib(lienzo, t, m):
        banda.dibujar(lienzo, t)
        titulo_area(lienzo, 'Una fábrica en miniatura', TEAL)
    return Escena('¿De qué trata?', [
        'En las fábricas, las bandas transportadoras llevan productos y los clasifican automáticamente.',
        'La nuestra es una fábrica en miniatura: separa piezas rojas, verdes y azules, y las cuenta.',
    ], dib, TEAL, despues=1.0)


def escena_partes():
    banda = Banda(piezas=lote(16, cada=1.5), x0=170, x1=1240, y=520)
    orden = [('banda', 'Banda', (300, 760), 0), ('rodillo', 'Rodillo', (60, 300), 0), ('motor', 'Motor TT', (1300, 800), 0),
             ('tunel', 'Túnel', (1000, 300), 1), ('ir', 'Sensor IR', (760, 760), 1), ('color', 'Sensor de color', (740, 215), 1),
             ('puente', 'Puente de salida', (1110, 130), 2), ('canaleta', 'Canaleta', (1520, 250), 2), ('servo', 'Servo', (1560, 760), 2),
             ('contenedores', 'Contenedores', (1600, 860), 2), ('pantalla', 'Pantalla', (740, 110), 3)]

    def dib(lienzo, t, m):
        pts = banda.dibujar(lienzo, t)

        def etiq(d):
            for clave, texto, pos, frase in orden:
                etiqueta(d, pts[clave], pos, texto, alfa=m.desde(frase, t, 0.4))
        capa(lienzo, 1, etiq)
        titulo_area(lienzo, 'Sus partes', TEAL)
    return Escena('¿De qué trata?', [
        'Un motor mueve la banda sobre dos rodillos.',
        'Las piezas pasan por un túnel: un sensor detecta cada pieza y otro reconoce su color.',
        'Al final caen a una canaleta, que un servo gira hacia el contenedor de su color.',
        'Y una pantalla muestra cuántas piezas hay de cada color.',
    ], dib, TEAL, entre=0.35, despues=1.2)


# ---------------- escenas: ¿cómo funciona? ----------------
def escena_nodos():
    paneles = [((90, 120, 790, 780), 'Nodo banda', 'esclavo 8', [
                   ('Motor TT', 'D9, con un transistor', lambda d, x, y, t: motor_tt(d, x, y, 0.55, t * 4)),
                   ('Perilla', 'A0 · la velocidad', lambda d, x, y, t: perilla(d, x, y, 0.55, 0.3 + 0.3 * math.sin(t))),
                   ('Sensor IR', 'D2 · llega una pieza', lambda d, x, y, t: sensor_ir(d, x, y, 0.55, (t * 0.8) % 2 < 0.4))], 1),
               ((1130, 120, 1830, 780), 'Nodo clasificador', 'maestro', [
                   ('Sensor de color', 'el bus I2C', lambda d, x, y, t: sensor_color(d, x, y, 0.55)),
                   ('Servo', 'D6 · la canaleta', lambda d, x, y, t: icono_servo(d, x, y, 0.6, angulo=60 * (math.sin(t) > 0))),
                   ('Pantalla', 'el bus I2C', lambda d, x, y, t: lcd(d, x, y, 0.42)),
                   ('Botón de paro', 'D7', lambda d, x, y, t: icono_boton(d, x, y, 0.5))], 2)]

    def dib(lienzo, t, m):
        sombra_a = m.desde(0, t, 0.5)
        for (caja, tit, rol, comps, frase) in paneles:
            a = sombra_a
            def panel(d, caja=caja, tit=tit, rol=rol):
                d.rounded_rectangle(caja, radius=30, fill=(255, 255, 255, 255), outline=(*AZUL, 255), width=6)
                icono_arduino(d, caja[0] + 140, caja[1] + 105, 0.75)
                d.text((caja[0] + 270, caja[1] + 80), tit, font=fuente('segoeuib.ttf', 50), fill=(*TINTA, 255), anchor='lm')
                d.text((caja[0] + 272, caja[1] + 140), rol, font=F_NORMAL, fill=(*GRIS, 255), anchor='lm')
            capa(lienzo, a, panel)
            paso = (caja[3] - caja[1] - 230) / len(comps)
            for i, (nom, det, ico) in enumerate(comps):
                b = m.desde(frase, t, 0.4, retraso=i * 0.5)
                yc = caja[1] + 215 + paso * (i + 0.5)
                def fila(d, nom=nom, det=det, ico=ico, yc=yc, caja=caja):
                    ico(d, caja[0] + 120, yc, t)
                    d.text((caja[0] + 230, yc - 20), nom, font=F_NORMAL, fill=(*TINTA, 255), anchor='lm')
                    d.text((caja[0] + 230, yc + 24), det, font=F_CHICA, fill=(*GRIS, 255), anchor='lm')
                capa(lienzo, b, fila)
        # el bus I2C entre los dos paneles
        a = m.desde(3, t, 0.6)
        def bus(d):
            for k, (nombre, col) in enumerate((('SDA · A4', (37, 99, 235)), ('SCL · A5', (234, 179, 8)), ('GND', (30, 30, 30)))):
                yy = 360 + k * 110
                d.line((790, yy, 1130, yy), fill=(*col, 255), width=10)
                d.text((960, yy - 34), nombre, font=F_CHICA, fill=(*TINTA, 255), anchor='mm')
                if k < 2:
                    senal(d, (800, yy), (1120, yy), t + k * 0.4, alfa=1.0)
        capa(lienzo, a, bus)
        titulo_area(lienzo, 'Dos Arduino, dos trabajos', AZUL)
    return Escena('¿Cómo funciona?', [
        'Usamos dos Arduino.',
        'El nodo banda mueve el motor, y lee la perilla de velocidad y el sensor de llegada.',
        'El clasificador lee el color, mueve la canaleta, muestra la cuenta y atiende el botón de paro.',
        ('Y conversan por I2C, con dos cables: SDA y SCL.', 'Y conversan por i dos ce, con dos cables: ese de a, y ese ce ele.'),
    ], dib, AZUL, entre=0.35, despues=1.4)


def escena_i2c():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        izq, der = (420, 430), (1500, 430)
        capa(lienzo, m.desde(0, t), lambda dd: (icono_arduino(dd, *izq, 1.3), icono_arduino(dd, *der, 1.3)))
        capa(lienzo, m.desde(0, t), lambda dd: (
            dd.text((izq[0], 590), 'Nodo banda', font=F_GRANDE, fill=(*TINTA, 255), anchor='mm'),
            dd.text((izq[0], 655), 'esclavo 8: responde', font=F_NORMAL, fill=(*GRIS, 255), anchor='mm'),
            dd.text((der[0], 590), 'Nodo clasificador', font=F_GRANDE, fill=(*TINTA, 255), anchor='mm'),
            dd.text((der[0], 655), 'maestro: pregunta y ordena', font=F_NORMAL, fill=(*GRIS, 255), anchor='mm')))
        d.line((590, 430, 1330, 430), fill=AZUL, width=8)
        # el mensaje que va y viene: primero la orden (G o S), luego la respuesta (pieza y velocidad)
        if t > m.t[1]:
            ciclo = 3.2
            f = ((t - m.t[1]) % ciclo) / ciclo
            vuelta = int((t - m.t[1]) // ciclo)
            pieza = 1 if vuelta % 2 == 1 else 0
            if f < 0.45:
                x = 1330 - (1330 - 590) * suave(f / 0.45)
                orden = "'S' detener" if vuelta % 3 == 2 else "'G' avanzar"
                pastilla(d, x, 330, orden, ROJO if vuelta % 3 == 2 else NARANJA, fnt=F_MEDIA, ancla='c')
            elif t > m.t[2] and f > 0.5:
                x = 590 + (1330 - 590) * suave((f - 0.5) / 0.45)
                pastilla(d, x, 460, f'pieza: {pieza} · vel: 180', VERDE_S, fnt=F_MEDIA, ancla='c')
        titulo_area(lienzo, 'Cómo conversan por I2C', AZUL)
    return Escena('¿Cómo funciona?', [
        ('El clasificador es el maestro: pregunta y da órdenes. La banda es el esclavo número 8: responde.',
         'El clasificador es el maestro: pregunta y da órdenes. La banda es el esclavo número ocho: responde.'),
        'En cada vuelta, el clasificador le manda una letra: G para avanzar, o S para detener.',
        'Y la banda le responde dos números: si llegó una pieza, y la velocidad.',
    ], dib, AZUL, despues=2.4)


def escena_transistor():
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        a0, a1, a2 = m.desde(0, t), m.desde(1, t), m.desde(2, t)
        trabajo = 0.25 + 0.55 * (0.5 + 0.5 * math.sin((t - m.t[2]) * 0.9)) if t > m.t[2] else (0.8 if t > m.t[1] + 1.0 else 0.0)
        # Arduino con la flecha de 20 mA
        capa(lienzo, a0, lambda dd: icono_arduino(dd, 260, 420, 1.2))
        capa(lienzo, a0, lambda dd: dd.text((260, 560), 'Arduino · D9', font=F_MEDIA, fill=(*TINTA, 255), anchor='mm'))
        capa(lienzo, a0, lambda dd: pastilla(dd, 260, 620, '≈ 20 mA', NARANJA, fnt=F_NORMAL, ancla='c'))
        # motor con su fuente
        capa(lienzo, a0, lambda dd: icono_fuente(dd, 1560, 200, 1.3))
        capa(lienzo, a0, lambda dd: dd.text((1480, 200), 'Fuente de 5 V', font=F_NORMAL, fill=(*TINTA, 255), anchor='rm'))
        capa(lienzo, a0, lambda dd: motor_tt(dd, 1560, 470, 1.2, (t * 9 * trabajo)))
        capa(lienzo, a0, lambda dd: pastilla(dd, 1560, 620, 'cientos de mA', ROJO, fnt=F_NORMAL, ancla='c'))
        # transistor en el medio
        def tr(dd):
            # patas (de izquierda a derecha): base x=915, colector x=960, emisor x=1005; terminan en y=570
            dd.line((390, 420, 820, 420, 820, 640, 915, 640, 915, 570), fill=(*NARANJA, 255), width=8)   # D9 → base
            dd.rectangle((560, 402, 660, 438), fill=(210, 180, 140, 255), outline=(120, 90, 50, 255), width=3)   # 220 Ω
            dd.text((610, 375), '220 Ω', font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
            dd.line((1560, 250, 1560, 420), fill=(*ROJO, 255), width=8)                    # fuente + → motor
            dd.line((1464, 470, 1300, 470, 1300, 700, 960, 700, 960, 570), fill=(*ROJO, 255), width=8)   # motor → colector
            dd.line((1005, 570, 1005, 600, 1220, 600, 1220, 630), fill=(30, 30, 30, 255), width=8)       # emisor → GND
            dd.line((1180, 630, 1260, 630), fill=(30, 30, 30, 255), width=8)
            dd.line((1195, 648, 1245, 648), fill=(30, 30, 30, 255), width=6)
            dd.line((1210, 664, 1230, 664), fill=(30, 30, 30, 255), width=5)
            dd.text((1165, 652), 'GND común', font=F_CHICA, fill=(*GRIS, 255), anchor='rm')
            transistor(dd, 960, 430, 1.4)
            if trabajo > 0:
                senal(dd, (395, 420), (815, 420), t, color=NARANJA, alfa=1.0, vel=0.5)
                senal(dd, (1560, 255), (1560, 415), t, color=(239, 68, 68), n=3, alfa=1.0, vel=0.9 * trabajo + 0.2)
                senal(dd, (1300, 700), (965, 700), t, color=(239, 68, 68), n=4, alfa=1.0, vel=0.9 * trabajo + 0.2)
        capa(lienzo, a1, tr)
        capa(lienzo, a1, lambda dd: dd.text((960, 230), 'Transistor TIP41C', font=F_MEDIA, fill=(*TINTA, 255), anchor='mm'))
        # la onda PWM abajo
        def pwm(dd):
            x0, y0, ancho, alto = 360, 860, 1200, 70
            dd.rounded_rectangle((x0 - 30, y0 - alto - 30, x0 + ancho + 30, y0 + 25), radius=16, fill=(255, 255, 255, 255),
                                 outline=(200, 205, 215, 255), width=3)
            per = 120
            pts = []
            for k in range(int(ancho / per)):
                xa = x0 + k * per
                xb = xa + per * trabajo
                pts += [(xa, y0), (xa, y0 - alto), (xb, y0 - alto), (xb, y0), (xa + per, y0)]
            dd.line(pts, fill=(*NARANJA, 255), width=5)
            dd.text((x0 - 50, y0 - alto / 2), 'PWM', font=F_CHICA, fill=(*GRIS, 255), anchor='rm')
            dd.text((x0 + ancho + 50, y0 - alto / 2), f'{int(trabajo * 100)} %', font=F_CHICA, fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, a2, pwm)
        titulo_area(lienzo, 'El transistor mueve el motor', AZUL)
    return Escena('¿Cómo funciona?', [
        ('El Arduino da unos 20 mA por pin; el motor necesita cientos.',
         'El Arduino da unos veinte miliamperios por pin; el motor necesita cientos.'),
        'El transistor es un interruptor electrónico: una corriente pequeña en su base deja pasar la corriente grande al motor.',
        'Con PWM en la base controlamos la velocidad, y la perilla elige cuánta.',
    ], dib, AZUL, despues=1.6)


def escena_color():
    proporciones = [(0.55, 0.25, 0.20), (0.24, 0.52, 0.24), (0.18, 0.30, 0.52)]

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        k = int(max(0.0, t - 0.6) // 3.2) % 3
        f = (max(0.0, t - 0.6) % 3.2) / 3.2
        # sensor y pieza
        a = m.desde(0, t)
        def sensor(dd):
            dd.rounded_rectangle((180, 170, 520, 300), radius=16, fill=(30, 64, 175, 255))
            dd.ellipse((320, 205, 380, 265), fill=(255, 255, 255, 255))
            dd.text((350, 140), 'Sensor de color', font=F_NORMAL, fill=(*TINTA, 255), anchor='mm')
            for j in range(3):
                dd.line((330 + j * 20, 300, 290 + j * 40, 470), fill=(*COLORES[j], 160), width=6)
            dd.rounded_rectangle((260, 480, 440, 600), radius=14, fill=(*COLORES[k], 255), outline=(40, 40, 40, 255), width=4)
            dd.text((350, 650), 'pieza', font=F_NORMAL, fill=(*GRIS, 255), anchor='mm')
        capa(lienzo, a, sensor)
        # barras de proporción
        b = m.desde(1, t)
        def barras(dd):
            dd.text((700, 175), 'Qué parte de la luz es…', font=F_NORMAL, fill=(*TINTA, 255), anchor='lm')
            for j, nombre in enumerate(('roja', 'verde', 'azul')):
                yy = 260 + j * 120
                v = proporciones[k][j] * suave(f / 0.4)
                dd.text((700, yy + 30), nombre, font=F_NORMAL, fill=(*TINTA, 255), anchor='lm')
                dd.rounded_rectangle((850, yy, 850 + 600, yy + 60), radius=12, fill=(235, 238, 242, 255))
                if v > 0.01:
                    dd.rounded_rectangle((850, yy, 850 + 600 * v / 0.6, yy + 60), radius=12, fill=(*COLORES[j], 255))
                dd.text((1475, yy + 30), f'{v:.2f}', font=F_NORMAL, fill=(*TINTA, 255), anchor='lm')
        capa(lienzo, b, barras)
        # decisión y canaleta
        c = m.desde(2, t)
        def decide(dd):
            nombre = ('ROJA', 'VERDE', 'AZUL')[k]
            if f > 0.45:
                pastilla(dd, 1060, 650, f'{nombre} → {ANG[k]}°', COLORES[k], fnt=F_GRANDE, ancla='c')
            px, py = 1640, 720
            for j in range(3):
                phi = math.radians(ANG[j] - 90)
                cx, cy = px + 130 * math.cos(phi), py + 130 * math.sin(phi)
                dd.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), outline=(*COLORES[j], 255), width=6, fill=(255, 255, 255, 255))
            ang = 90 + (ANG[k] - 90) * suave((f - 0.45) / 0.2)
            phi = math.radians(ang - 90)
            dd.line((px, py, px + 85 * math.cos(phi), py + 85 * math.sin(phi)), fill=(234, 179, 8, 255), width=26)
            dd.rounded_rectangle((px - 26, py - 20, px + 26, py + 20), radius=5, fill=(29, 78, 216, 255))
        capa(lienzo, c, decide)
        titulo_area(lienzo, 'Cómo reconoce el color', AZUL)
    return Escena('¿Cómo funciona?', [
        'El sensor de color mide cuánta luz roja, verde y azul le refleja la pieza.',
        'Si cambia la luz, cambian los números; por eso usamos proporciones: qué parte de la luz es roja, verde o azul.',
        ('Según el color, la canaleta gira a 30, 90 o 150 grados.', 'Según el color, la canaleta gira a treinta, noventa, o ciento cincuenta grados.'),
    ], dib, AZUL, despues=2.0)


def escena_recorrido():
    banda = Banda(piezas=[(0, 0.3), (2, 1.4), (1, 4.2), (0, 5.0), (2, 8.2), (1, 9.1)], x0=170, x1=1240, y=470, vel=150)

    def dib(lienzo, t, m):
        pts = banda.dibujar(lienzo, t, pantalla=False)
        d = ImageDraw.Draw(lienzo)
        # barra de RECORRIDO de la pieza que va del sensor al puente
        for c, t0, tt, tf in banda.eventos():
            if tt <= t < tf:
                f = (t - tt) / (tf - tt)
                x0, x1 = banda.xt, banda.xf
                d.rounded_rectangle((x0, 720, x1, 760), radius=12, fill=(235, 238, 242))
                d.rounded_rectangle((x0, 720, x0 + (x1 - x0) * f, 760), radius=12, fill=COLORES[c])
                d.text((x0 - 25, 740), f'RECORRIDO: {int(f * 1200)} ms', font=F_NORMAL, fill=TINTA, anchor='rm')
                break
        capa(lienzo, m.desde(1, t), lambda dd: pastilla(dd, 1300, 800, 'const unsigned long RECORRIDO = 1200;', MORADO,
                                                     fnt=fuente('consola.ttf', 30), ancla='c'))
        titulo_area(lienzo, 'En el momento justo', AZUL)
    return Escena('¿Cómo funciona?', [
        'La pieza tarda un poco en ir del sensor a la canaleta: ese tiempo se llama RECORRIDO.',
        'El clasificador espera ese tiempo para girar la canaleta, así no desvía la pieza anterior.',
    ], dib, AZUL, despues=1.4)


def escena_paro():
    def dib(lienzo, t, m):
        p0 = m.t[0] + 1.4
        p1 = m.t[0] + 4.5
        e0 = m.t[1] + 0.8
        banda.paro = (p0, p1)
        pts = banda.dibujar(lienzo, t, error=t > e0)
        d = ImageDraw.Draw(lienzo)
        mano = 0.0
        for tp in (p0, p1):
            if tp - 0.6 < t < tp + 0.4:
                mano = suave((t - tp + 0.6) / 0.6) if t < tp else 1 - suave((t - tp) / 0.4)
        apretado = any(tp - 0.05 < t < tp + 0.25 for tp in (p0, p1))
        capa(lienzo, 1, lambda dd: icono_boton(dd, 1750, 160, 0.9, presionado=apretado, mano=mano))
        d.text((1750, 240), 'Paro', font=F_NORMAL, fill=TINTA, anchor='mm')
        if p0 < t < p1:
            pastilla(d, 700, 790, 'Banda detenida', ROJO, fnt=F_MEDIA, ancla='c')
        if t > e0:
            capa(lienzo, m.desde(1, t, 0.4, 0.8), lambda dd: dd.rounded_rectangle(
                (banda.x0 + 25, banda.y - 410, banda.x0 + 535, banda.y - 240), radius=20, outline=(*AMARILLO, 255), width=10))
        titulo_area(lienzo, 'Botón de paro y avisos', AZUL)
    banda = Banda(piezas=lote(12, cada=1.6), x0=170, x1=1240, y=520)
    return Escena('¿Cómo funciona?', [
        'El botón de paro: un toque detiene la banda, y otro la reanuda.',
        'Y si se suelta un cable del I2C, la pantalla avisa: ERROR, sin banda.',
    ], dib, AZUL, entre=1.6, despues=1.8, minimo=8.5)


# ---------------- dibujos chicos ----------------
def motor_tt(d, cx, cy, s, giro):
    d.rounded_rectangle((cx - 80 * s, cy - 45 * s, cx + 60 * s, cy + 45 * s), radius=10 * s, fill=(250, 204, 21, 255),
                        outline=(180, 140, 10, 255), width=max(2, int(3 * s)))
    r = 52 * s
    cx2 = cx + 60 * s
    d.ellipse((cx2 - r, cy - r, cx2 + r, cy + r), fill=(60, 60, 60, 255))
    for k in range(3):
        a = giro + k * 2 * math.pi / 3
        d.line((cx2, cy, cx2 + math.cos(a) * r * 0.85, cy + math.sin(a) * r * 0.85), fill=(200, 200, 200, 255), width=max(2, int(8 * s)))
    d.ellipse((cx2 - 10 * s, cy - 10 * s, cx2 + 10 * s, cy + 10 * s), fill=(220, 220, 220, 255))


def perilla(d, cx, cy, s, valor):
    d.ellipse((cx - 55 * s, cy - 55 * s, cx + 55 * s, cy + 55 * s), fill=(37, 99, 235, 255), outline=(20, 60, 160, 255), width=3)
    a = math.radians(225 - 270 * valor)
    d.line((cx, cy, cx + math.cos(a) * 45 * s, cy - math.sin(a) * 45 * s), fill=(255, 255, 255, 255), width=max(3, int(9 * s)))


def sensor_ir(d, cx, cy, s, activo):
    d.rounded_rectangle((cx - 60 * s, cy - 40 * s, cx + 60 * s, cy + 40 * s), radius=6 * s, fill=(30, 64, 175, 255))
    for k in (-1, 1):
        d.ellipse((cx + k * 30 * s - 18 * s, cy - 18 * s, cx + k * 30 * s + 18 * s, cy + 18 * s),
                  fill=(20, 20, 20, 255) if k < 0 else (230, 230, 240, 255))
    d.ellipse((cx + 40 * s, cy + 22 * s, cx + 52 * s, cy + 34 * s), fill=(239, 68, 68, 255) if activo else (90, 30, 30, 255))


def sensor_color(d, cx, cy, s):
    d.rounded_rectangle((cx - 60 * s, cy - 60 * s, cx + 60 * s, cy + 60 * s), radius=8 * s, fill=(30, 64, 175, 255))
    d.ellipse((cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s), fill=(255, 255, 255, 255))
    for j in range(3):
        d.ellipse((cx - 50 * s + j * 30 * s, cy + 34 * s, cx - 38 * s + j * 30 * s, cy + 46 * s), fill=(*COLORES[j], 255))


def lcd(d, cx, cy, s):
    d.rounded_rectangle((cx - 150 * s, cy - 70 * s, cx + 150 * s, cy + 70 * s), radius=10 * s, fill=(22, 101, 52, 255))
    d.rectangle((cx - 125 * s, cy - 45 * s, cx + 125 * s, cy + 45 * s), fill=(132, 204, 22, 255))
    d.text((cx, cy), 'R:3 V:2 A:4', font=fuente('consolab.ttf', max(10, int(36 * s))), fill=(20, 40, 10, 255), anchor='mm')


def transistor(d, cx, cy, s):
    """TIP41C de frente: cuerpo negro, pestaña metálica arriba y las patas B, C, E."""
    d.rounded_rectangle((cx - 50 * s, cy - 95 * s, cx + 50 * s, cy - 40 * s), radius=6 * s, fill=(190, 195, 200, 255))
    d.ellipse((cx - 14 * s, cy - 82 * s, cx + 14 * s, cy - 54 * s), fill=(235, 238, 242, 255))
    d.rectangle((cx - 50 * s, cy - 45 * s, cx + 50 * s, cy + 45 * s), fill=(30, 30, 30, 255))
    d.text((cx, cy), 'TIP41C', font=fuente('segoeuib.ttf', max(10, int(20 * s))), fill=(230, 230, 230, 255), anchor='mm')
    for k, letra in zip((-1, 0, 1), ('B', 'C', 'E')):
        x = cx + k * 32 * s
        d.line((x, cy + 45 * s, x, cy + 100 * s), fill=(160, 160, 160, 255), width=max(3, int(7 * s)))
        d.text((x, cy + 125 * s), letra, font=F_CHICA, fill=(*TINTA, 255), anchor='mm')


# ---------------- el código ----------------
def escena_codigo():
    clasificar = ['// Llega una pieza: leer, contar y programar',
                  'void clasificar() {',
                  '  delay(150);  // centrar la pieza bajo el sensor',
                  '  int c = leerColor();',
                  '  if (c < 0) return;  // color desconocido',
                  '  cuenta[c]++;',
                  '  mostrarCuentas();',
                  '  anguloPendiente = ANG[c];',
                  '  moverEn = max(millis(), ultimaPieza + RECORRIDO);',
                  '  ultimaPieza = millis();',
                  '}']
    loop = ['void loop() {',
            '  // 1. Paro de emergencia',
            "  Wire.write(parado ? 'S' : 'G');",
            '  // 2. Preguntar al nodo banda (2 bytes)',
            '  Wire.requestFrom(8, 2);',
            '  if (hay) clasificar();',
            '  // 3. Mover el desviador en el momento justo',
            '  if (anguloPendiente >= 0 && millis() >= moverEn) {',
            '    desviador.write(anguloPendiente);',
            '  }',
            '}']

    def dib(lienzo, t, m):
        f = m.frase(t)
        caja = (200, 50, W - 200, ALTO_AREA - 30)
        if f < 1:
            ventana_codigo(lienzo, caja, clasificar, 'equipo_NOMBRE_clasificador.ino', (3, 7), m.desde(0, t, 0.4, 1.0), fnt=fuente('consola.ttf', 36))
        else:
            tramos = [(1, 2), (3, 5), (6, 9)]
            k = min(2, int(3 * (t - m.t[1]) / max(0.1, m.fin[1] - m.t[1])))
            ventana_codigo(lienzo, caja, loop, 'equipo_NOMBRE_clasificador.ino', tramos[k], m.desde(1, t, 0.4), fnt=fuente('consola.ttf', 36))
    return Escena('¿Cómo lo construimos?', [
        'En el clasificador, cuando llega una pieza: lee el color, la cuenta, la muestra y programa el giro de la canaleta.',
        'Y en cada vuelta: avisa si hay paro, le pregunta a la banda si llegó una pieza, y mueve la canaleta a tiempo.',
    ], dib, VERDE_S, despues=1.4)


# ---------------- el guion ----------------
def guion(trabajo):
    p1 = os.path.join(VID, 'Banda clasificadora - Parte 1 - Armamos la banda.mp4')
    p3 = os.path.join(VID, 'Banda clasificadora - Parte 3 - Subimos los programas y probamos.mp4')
    armado = Clip(p1, *CLIP_ARMADO, trabajo, 'banda_armado')
    prueba = Clip(p3, *CLIP_PRUEBA, trabajo, 'banda_prueba')
    escenas = [
        escena_logo(TEAL),
        escena_portada('Banda clasificadora', 'Video de apoyo para presentar el proyecto', TEAL, [
            'Banda transportadora clasificadora.',
            'Un video de apoyo para preparar su presentación.',
        ]),
        escena_seccion(1, '¿De qué trata?', TEAL, ['¿De qué trata?']),
        escena_fabrica(),
        escena_partes(),
        escena_seccion(2, '¿Cómo funciona?', AZUL, ['¿Cómo funciona?']),
        escena_nodos(),
        escena_i2c(),
        escena_transistor(),
        escena_color(),
        escena_recorrido(),
        escena_seccion(3, '¿Cómo lo construimos?', VERDE_S, ['¿Cómo lo construimos? En cuatro etapas.']),
        escena_etapas(('Guías 2 y 3', 'Guías 4 a 6', 'Guías 7 y 8', 'Guías 9 a 11')),
        escena_imagenes('¿Cómo lo construimos?', [
            ('Diseñamos las piezas en Tinkercad Codeblocks: los rodillos y los soportes,',
             'Diseñamos las piezas en Tínkercad, con bloques: los rodillos y los soportes,'),
            'el túnel de los sensores, el puente de salida y la canaleta.',
        ], VERDE_S, [(img('IMAGEN 2.3P.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 3.1P.png'), 1, 1.0, (0.5, 0.5))],
            titulo='1 · Diseño 3D'),
        escena_imagenes('¿Cómo lo construimos?', [
            ('En Tinkercad Circuits simulamos primero el nodo banda, con el transistor;',
             'En Tínkercad Sércuits simulamos primero el nodo banda, con el transistor;'),
            'después el clasificador, con tres perillas en lugar del sensor de color;',
            ('y al final los dos juntos, conectados por I2C.', 'y al final los dos juntos, conectados por i dos ce.'),
        ], VERDE_S, [(img('IMAGEN 4.2S.png'), 0, 1.0, (0.5, 0.5)), (img('IMAGEN 5.1S.png'), 1, 1.0, (0.5, 0.5)),
                     (img('IMAGEN 6.1S.png'), 2, 1.0, (0.5, 0.5))],
            titulo='2 · Simulación'),
        escena_clip('¿Cómo lo construimos?', [
            'Con las piezas impresas armamos la banda, el túnel, el puente, y la canaleta con el servo en noventa grados.',
        ], VERDE_S, armado, titulo='3 · Armado', velocidad=1.5),
        escena_imagenes('¿Cómo lo construimos?', [
            'Conectamos el nodo banda: fuente, transistor, perilla y sensor IR;',
            'luego el clasificador: sensor de color, pantalla, botón y servo;',
            ('y unimos los dos nodos por I2C, con el GND común.', 'y unimos los dos nodos por i dos ce, con el ge ene de común.'),
        ], VERDE_S, [(img('IMAGEN 8.10A.png'), 0, 1.15, (0.5, 0.52)), (img('IMAGEN 8.18A.png'), 1, 1.12, (0.5, 0.52)),
                     (img('IMAGEN 8.17A.png'), 2, 1.12, (0.5, 0.52))],
            titulo='3 · Circuito'),
        escena_codigo(),
        escena_clip('¿Cómo lo construimos?', [
            'Al final calibramos los colores de nuestras piezas, medimos el RECORRIDO,',
            ('y probamos con un lote de 30 piezas: la meta es acertar al menos el 90 %.',
             'y probamos con un lote de treinta piezas: la meta es acertar al menos el noventa por ciento.'),
        ], VERDE_S, prueba, titulo='4 · Pruebas', velocidad=1.3),
        escena_seccion(4, 'Preguntas rápidas', MORADO, ['Preguntas que les pueden hacer.']),
        escena_pregunta('Preguntas rápidas', '¿Por qué el motor necesita un transistor?',
                        'Porque el Arduino da unos 20 mA por pin y el motor necesita cientos: el transistor deja pasar la corriente de la fuente.', MORADO,
                        voz_respuesta='Porque el Arduino da unos veinte miliamperios por pin, y el motor necesita cientos: el transistor deja pasar la corriente de la fuente.'),
        escena_pregunta('Preguntas rápidas', '¿Por qué usan proporciones de color?',
                        'Porque si cambia la luz, cambian R, G y B; la parte de la luz que es roja, verde o azul cambia mucho menos.', MORADO,
                        voz_respuesta='Porque si cambia la luz, cambian los tres números; la parte de la luz que es roja, verde o azul cambia mucho menos.'),
        escena_lista('Para presentar', 'Su presentación', TEAL, [
            'El proceso industrial y los dos nodos',
            'Potencia: el transistor y el motor',
            ('Comunicación: I2C entre las dos placas', 'Comunicación: i dos ce entre las dos placas'),
            'Calibración y fallos',
            ('Demostración con el lote de 30 piezas', 'Demostración con el lote de treinta piezas'),
        ], intro='Para presentar, repártanse estas partes:', cierre='¡Y ensayen una vez antes de presentar!'),
        escena_final('Banda transportadora clasificadora', TEAL),
    ]
    return 'Banda clasificadora - Video de presentación', escenas


# tramos de los videos paso a paso (segundos): se eligen mirando la hoja de contactos de cada video
CLIP_ARMADO = (292, 322)
CLIP_PRUEBA = (300, 330)
