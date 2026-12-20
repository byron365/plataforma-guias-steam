# Piezas comunes de los videos de presentación (animación 2D con voz): escenas que duran lo que dura su narración,
# subtítulos abajo, dibujos planos (íconos, flechas con señales, tarjetas), imágenes de las guías con acercamiento
# lento, trozos de los videos paso a paso y código con líneas resaltadas.
# Los guiones de cada proyecto (presentacion_<proyecto>.py) usan estas piezas; presentacion.py arma el video.
import os
import math
import re
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
PLATAFORMA = os.path.dirname(os.path.dirname(AQUI))
CARPETA_STEAM = os.path.dirname(PLATAFORMA)                  # Poyecto Steam Final
VIDEOS = os.path.join(CARPETA_STEAM, 'Videos')
LOGO = os.path.join(PLATAFORMA, 'publico', 'img', 'logo.jpg')
DOCENTE = 'Bairon Alas'
W, H, FPS = 1920, 1080, 30
BANDA = 190                       # alto de la banda de subtítulos
ALTO_AREA = H - BANDA             # zona de la animación
FUENTES = r'C:\Windows\Fonts'


def fuente(nombre, tam):
    return ImageFont.truetype(os.path.join(FUENTES, nombre), tam)


F_SUB = fuente('seguisb.ttf', 44)
F_PILL = fuente('segoeuib.ttf', 32)
F_TITULO = fuente('segoeuib.ttf', 100)
F_SUBTITULO = fuente('seguisb.ttf', 52)
F_GRANDE = fuente('segoeuib.ttf', 60)
F_MEDIA = fuente('seguisb.ttf', 44)
F_NORMAL = fuente('seguisb.ttf', 38)
F_CHICA = fuente('seguisb.ttf', 30)
F_ETIQ = fuente('segoeuib.ttf', 34)
F_CODIGO = fuente('consola.ttf', 40)
F_NUM = fuente('consolab.ttf', 96)

TINTA = (30, 41, 59)
GRIS = (100, 116, 139)
BLANCO = (255, 255, 255)
AMARILLO = (251, 191, 36)
VERDE = (22, 163, 74)
ROJO = (220, 38, 38)


# ---------------- utilidades ----------------
def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mezclar(a, b, alfa):
    alfa = max(0.0, min(1.0, alfa))
    return tuple(round(x + (y - x) * alfa) for x, y in zip(a, b))


def claro(color, cuanto=0.88):
    return mezclar(color, BLANCO, cuanto)


def envolver(texto, fnt, ancho):
    lineas = []
    for parrafo in texto.split('\n'):
        linea = ''
        for p in parrafo.split(' '):
            prueba = (linea + ' ' + p).strip()
            if not linea or fnt.getlength(prueba) <= ancho:
                linea = prueba
            else:
                lineas.append(linea)
                linea = p
        lineas.append(linea)
    return lineas


def capa(lienzo, alfa, dibujar):
    """Dibuja en una capa transparente y la pega con la opacidad 'alfa' (0–1)."""
    if alfa <= 0:
        return
    c = Image.new('RGBA', lienzo.size, (0, 0, 0, 0))
    dibujar(ImageDraw.Draw(c))
    if alfa < 1:
        c.putalpha(c.getchannel('A').point(lambda v: int(v * alfa)))
    lienzo.paste(c, (0, 0), c)


def pastilla(d, x, y, texto, color, fnt=F_PILL, ancla='l'):
    ancho, alto = fnt.getlength(texto) + 44, fnt.size + 24
    if ancla == 'c':
        x -= ancho / 2
    d.rounded_rectangle((x, y, x + ancho, y + alto), radius=alto // 2, fill=color)
    d.text((x + 22, y + alto / 2), texto, font=fnt, fill=BLANCO, anchor='lm')
    return ancho, alto


def texto_multilinea(d, x, y, texto, fnt, ancho, color=TINTA, interlinea=1.28, ancla='l'):
    """Escribe un texto que se parte en líneas; devuelve el alto usado."""
    lineas = envolver(texto, fnt, ancho)
    paso = fnt.size * interlinea
    for i, l in enumerate(lineas):
        if ancla == 'c':
            d.text((x, y + i * paso), l, font=fnt, fill=color, anchor='mt')
        else:
            d.text((x, y + i * paso), l, font=fnt, fill=color, anchor='lt')
    return len(lineas) * paso


# ---------------- marcas de tiempo de las frases ----------------
class Marcas:
    """Cuándo empieza y termina cada frase de la escena (en segundos desde el inicio de la escena)."""

    def __init__(self, inicios, fines, dur):
        self.t, self.fin, self.dur = inicios, fines, dur

    def desde(self, i, t, dur=0.6, retraso=0.0):
        """Avance suave 0→1 que empieza con la frase i (más un retraso)."""
        if i >= len(self.t):
            return 0.0
        return suave((t - self.t[i] - retraso) / dur)

    def frase(self, t):
        """Índice de la frase que se está diciendo (o la última que se dijo)."""
        actual = -1
        for i, t0 in enumerate(self.t):
            if t >= t0:
                actual = i
        return actual


class Escena:
    """Una escena: frases [(texto en pantalla, texto para la voz)] y una función que dibuja cada cuadro.
    dibujar(lienzo, t, marcas) pinta el área de arriba; la banda de subtítulos la pone presentacion.py.
    seccion: la pastilla de la banda. banda=False: la escena usa toda la pantalla y no lleva subtítulos.
    minimo: duración mínima (segundos), por si la animación necesita más tiempo que la voz."""

    def __init__(self, seccion, frases, dibujar, color, banda=True, antes=0.6, entre=0.45, despues=1.0, minimo=0.0,
                 musica_alta=False):
        self.seccion, self.dibujar, self.color, self.banda = seccion, dibujar, color, banda
        self.frases = [(f, f) if isinstance(f, str) else f for f in frases]
        self.antes, self.entre, self.despues, self.minimo = antes, entre, despues, minimo
        self.musica_alta = musica_alta
        self.marcas = None

    def medir(self, duraciones):
        """Con lo que dura cada audio, calcula cuándo empieza cada frase y cuánto dura la escena."""
        t, inicios, fines = self.antes, [], []
        for d in duraciones:
            inicios.append(t)
            fines.append(t + d)
            t += d + self.entre
        dur = max(self.minimo, (fines[-1] if fines else self.antes) + self.despues)
        self.marcas = Marcas(inicios, fines, dur)
        return dur


# ---------------- capas comunes ----------------
def fondo(color):
    return Image.new('RGB', (W, H), claro(color, 0.9))


def banda_subtitulos(lienzo, color, pill, texto, alfa):
    d = ImageDraw.Draw(lienzo)
    d.rectangle((0, H - BANDA, W, H), fill=BLANCO)
    d.rectangle((0, H - BANDA, W, H - BANDA + 6), fill=color)
    if not texto or alfa <= 0:
        return
    x = 60
    if pill:
        ancho, alto = F_PILL.getlength(pill) + 44, F_PILL.size + 24
        capa(lienzo, alfa, lambda dd: pastilla(dd, x, H - BANDA + (BANDA - alto) // 2 + 3, pill, color))
        x += ancho + 34
    lineas = envolver(texto, F_SUB, W - x - 60)
    paso = 58
    y0 = H - BANDA + 3 + (BANDA - paso * len(lineas)) / 2
    for i, l in enumerate(lineas):
        d.text((x, y0 + i * paso + paso / 2), l, font=F_SUB, fill=mezclar(BLANCO, TINTA, alfa), anchor='lm')


def titulo_area(lienzo, texto, color, alfa=1.0):
    """Título de la escena, arriba a la izquierda."""
    capa(lienzo, alfa, lambda d: pastilla(d, 60, 44, texto, color, fnt=fuente('segoeuib.ttf', 40)))


def tarjeta(d, caja, color, grosor=5, radio=34, relleno=BLANCO):
    d.rounded_rectangle(caja, radius=radio, fill=relleno, outline=color, width=grosor)


def sombra(lienzo, caja, radio=30, fuerza=60):
    x0, y0, x1, y1 = [int(v) for v in caja]
    s = Image.new('RGBA', (x1 - x0 + 80, y1 - y0 + 80), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((40, 48, 40 + x1 - x0, 48 + y1 - y0), radius=radio, fill=(15, 23, 42, fuerza))
    s = s.filter(ImageFilter.GaussianBlur(16))
    lienzo.paste(s, (x0 - 40, y0 - 40), s)


def etiqueta(d, punto, caja_txt, texto, alfa=1.0, fnt=F_ETIQ):
    """Etiqueta blanca con borde y una línea hasta el punto. caja_txt = (x, y) de la esquina de la etiqueta, o
    ('izq'|'der', dx, dy) relativo al punto."""
    a = int(255 * alfa)
    if a <= 0:
        return
    ancho = fnt.getlength(texto) + 36
    px, py = punto
    if isinstance(caja_txt[0], str):
        lado, dx, dy = caja_txt
        x = px + dx if lado == 'der' else px - dx - ancho
        y = py + dy - 26
    else:
        x, y = caja_txt
    conexion = (x if x > px else x + ancho, y + 26)
    d.line((px, py, *conexion), fill=(*TINTA, a), width=4)
    d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(255, 255, 255, a), outline=(*TINTA, a), width=4)
    d.rounded_rectangle((x, y, x + ancho, y + 52), radius=15, fill=(255, 255, 255, a), outline=(*TINTA, a), width=3)
    d.text((x + 18, y + 26), texto, font=fnt, fill=(*TINTA, a), anchor='lm')


def flecha_recta(d, a, b, color, grosor=8, alfa=1.0, avance=1.0):
    """Flecha de a hacia b que crece con 'avance' (0–1)."""
    if avance <= 0 or alfa <= 0:
        return
    k = int(255 * alfa)
    ax, ay = a
    bx, by = ax + (b[0] - ax) * avance, ay + (b[1] - ay) * avance
    d.line((ax, ay, bx, by), fill=(*color, k), width=grosor)
    ang = math.atan2(by - ay, bx - ax)
    L = grosor * 3
    p1 = (bx - L * math.cos(ang - 0.45), by - L * math.sin(ang - 0.45))
    p2 = (bx - L * math.cos(ang + 0.45), by - L * math.sin(ang + 0.45))
    d.polygon([(bx + math.cos(ang) * 4, by + math.sin(ang) * 4), p1, p2], fill=(*color, k))


def senal(d, a, b, t, color=AMARILLO, n=3, alfa=1.0, vel=0.7):
    """Puntos que viajan de a a b: la señal que va por el cable."""
    if alfa <= 0:
        return
    k = int(255 * alfa)
    for i in range(n):
        f = (t * vel + i / n) % 1.0
        x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(*color, k), outline=(*TINTA, k), width=3)


def anillo(d, x, y, r, alfa=1.0, grosor=7):
    a = int(255 * alfa)
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), outline=(*TINTA, a), width=grosor + 6)
    d.ellipse((x - r, y - r, x + r, y + r), outline=(*AMARILLO, a), width=grosor)


# ---------------- íconos planos de componentes ----------------
def icono_arduino(d, cx, cy, s=1.0, alfa=1.0):
    a = int(255 * alfa)
    w, h = 230 * s, 160 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=16 * s, fill=(0, 129, 132, a),
                        outline=(0, 90, 92, a), width=int(4 * s))
    for i in range(12):                                   # fila de pines
        x = cx - w / 2 + 40 * s + i * 14 * s
        d.rectangle((x, cy - h / 2 + 10 * s, x + 8 * s, cy - h / 2 + 22 * s), fill=(20, 20, 20, a))
    d.rectangle((cx - 30 * s, cy - 10 * s, cx + 40 * s, cy + 22 * s), fill=(25, 25, 25, a))   # chip
    d.rounded_rectangle((cx - w / 2 - 14 * s, cy - 32 * s, cx - w / 2 + 26 * s, cy + 2 * s), radius=4 * s,
                        fill=(190, 195, 200, a))                                                 # USB
    d.text((cx + 70 * s, cy + 50 * s), 'UNO', font=fuente('segoeuib.ttf', int(28 * s)), fill=(255, 255, 255, a), anchor='mm')


def icono_servo(d, cx, cy, s=1.0, alfa=1.0, angulo=0.0):
    a = int(255 * alfa)
    w, h = 120 * s, 70 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=8 * s, fill=(29, 78, 216, a),
                        outline=(20, 50, 150, a), width=int(3 * s))
    d.rectangle((cx - w / 2 - 18 * s, cy - 8 * s, cx + w / 2 + 18 * s, cy + 2 * s), fill=(29, 78, 216, a))   # pestañas
    hx, hy = cx - 25 * s, cy - h / 2 - 6 * s
    ang = math.radians(angulo)
    ex, ey = hx + math.cos(ang) * 55 * s, hy - math.sin(ang) * 0 * s
    d.line((hx, hy, ex, ey), fill=(255, 255, 255, a), width=int(14 * s))
    d.ellipse((hx - 14 * s, hy - 14 * s, hx + 14 * s, hy + 14 * s), fill=(255, 255, 255, a), outline=(150, 160, 170, a), width=2)
    for i, col in enumerate([(120, 72, 40), (200, 40, 40), (240, 140, 30)]):   # cables café, rojo y naranja
        d.line((cx + w / 2 - 10 * s, cy + (8 + i * 8) * s, cx + w / 2 + 40 * s, cy + (14 + i * 8) * s), fill=(*col, a), width=int(5 * s))


def icono_led(d, cx, cy, s=1.0, alfa=1.0, encendido=False, color=(230, 40, 40)):
    a = int(255 * alfa)
    if encendido:
        for r, k in ((70, 50), (52, 80), (38, 120)):
            d.ellipse((cx - r * s, cy - 10 * s - r * s, cx + r * s, cy - 10 * s + r * s), fill=(*AMARILLO, int(k * alfa)))
    col = color if encendido else mezclar(color, (120, 120, 120), 0.45)
    d.chord((cx - 26 * s, cy - 50 * s, cx + 26 * s, cy + 2 * s), 180, 360, fill=(*col, a))
    d.rectangle((cx - 26 * s, cy - 24 * s, cx + 26 * s, cy + 14 * s), fill=(*col, a))
    d.rectangle((cx - 32 * s, cy + 10 * s, cx + 32 * s, cy + 20 * s), fill=(*col, a))
    d.line((cx - 12 * s, cy + 20 * s, cx - 12 * s, cy + 70 * s), fill=(150, 150, 150, a), width=int(5 * s))
    d.line((cx + 12 * s, cy + 20 * s, cx + 12 * s, cy + 58 * s), fill=(150, 150, 150, a), width=int(5 * s))


def icono_buzzer(d, cx, cy, s=1.0, alfa=1.0, sonando=0.0):
    a = int(255 * alfa)
    d.ellipse((cx - 48 * s, cy - 48 * s, cx + 48 * s, cy + 48 * s), fill=(35, 35, 35, a))
    d.ellipse((cx - 10 * s, cy - 10 * s, cx + 10 * s, cy + 10 * s), fill=(90, 90, 90, a))
    d.text((cx + 26 * s, cy - 24 * s), '+', font=fuente('segoeuib.ttf', int(26 * s)), fill=(255, 255, 255, a), anchor='mm')
    if sonando > 0:
        for i in range(3):
            r = (64 + i * 22) * s
            d.arc((cx - r, cy - r, cx + r, cy + r), -40, 40, fill=(*TINTA, int(a * sonando)), width=int(6 * s))


def icono_boton(d, cx, cy, s=1.0, alfa=1.0, presionado=False, mano=0.0):
    a = int(255 * alfa)
    d.rounded_rectangle((cx - 50 * s, cy - 50 * s, cx + 50 * s, cy + 50 * s), radius=10 * s, fill=(40, 40, 40, a))
    for ex, ey in ((-36, -36), (36, -36), (-36, 36), (36, 36)):
        d.ellipse((cx + (ex - 6) * s, cy + (ey - 6) * s, cx + (ex + 6) * s, cy + (ey + 6) * s), fill=(160, 160, 160, a))
    r = 26 * s if not presionado else 22 * s
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(230, 60, 60, a) if not presionado else (180, 40, 40, a))
    if mano > 0:                                    # dedo que baja a presionar
        y = cy - 150 * s + 110 * s * mano
        d.rounded_rectangle((cx - 22 * s, y - 90 * s, cx + 22 * s, y), radius=20 * s, fill=(241, 194, 150, a),
                            outline=(190, 140, 100, a), width=3)


def icono_reloj(d, cx, cy, r, t_horas, alfa=1.0, color=TINTA):
    a = int(255 * alfa)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a), outline=(*color, a), width=max(4, int(r / 12)))
    for i in range(12):
        ang = math.radians(i * 30)
        d.line((cx + math.sin(ang) * r * 0.78, cy - math.cos(ang) * r * 0.78, cx + math.sin(ang) * r * 0.9,
                cy - math.cos(ang) * r * 0.9), fill=(*color, a), width=4)
    am = math.radians(t_horas * 360)
    ah = math.radians(t_horas * 30)
    d.line((cx, cy, cx + math.sin(ah) * r * 0.5, cy - math.cos(ah) * r * 0.5), fill=(*color, a), width=max(6, int(r / 9)))
    d.line((cx, cy, cx + math.sin(am) * r * 0.75, cy - math.cos(am) * r * 0.75), fill=(*color, a), width=max(4, int(r / 14)))
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(*color, a))


def caja_componente(lienzo, caja, titulo, detalle, color, alfa, icono=None, resaltar=0.0):
    """Recuadro con un ícono, un título y un detalle (p. ej. 'Servo' / 'pin 9'). Si el recuadro es bajo, el ícono va
    a la izquierda y el texto a la derecha."""
    def dib(d):
        x0, y0, x1, y1 = caja
        borde = mezclar(color, AMARILLO, resaltar)
        d.rounded_rectangle(caja, radius=28, fill=(255, 255, 255, 255), outline=(*borde, 255), width=6 + int(4 * resaltar))
        if y1 - y0 >= 230:
            if icono:
                icono(d, (x0 + x1) / 2, y0 + (y1 - y0) * 0.38)
            d.text(((x0 + x1) / 2, y1 - 86), titulo, font=F_MEDIA, fill=(*TINTA, 255), anchor='mm')
            if detalle:
                d.text(((x0 + x1) / 2, y1 - 38), detalle, font=F_CHICA, fill=(*GRIS, 255), anchor='mm')
        else:
            cy = (y0 + y1) / 2
            if icono:
                icono(d, x0 + 95, cy)
            d.text((x0 + 185, cy - (20 if detalle else 0)), titulo, font=F_NORMAL, fill=(*TINTA, 255), anchor='lm')
            if detalle:
                d.text((x0 + 185, cy + 26), detalle, font=F_CHICA, fill=(*GRIS, 255), anchor='lm')
    capa(lienzo, alfa, dib)


def icono_rele(d, cx, cy, s=1.0, alfa=1.0, encendido=False):
    a = int(255 * alfa)
    d.rounded_rectangle((cx - 80 * s, cy - 50 * s, cx + 80 * s, cy + 50 * s), radius=8 * s, fill=(37, 99, 235, a))
    d.rectangle((cx - 40 * s, cy - 34 * s, cx + 30 * s, cy + 34 * s), fill=(30, 64, 175, a), outline=(20, 40, 120, a))
    d.text((cx - 5 * s, cy), 'RELÉ', font=fuente('segoeuib.ttf', max(10, int(20 * s))), fill=(255, 255, 255, a), anchor='mm')
    for k in range(3):                                           # bornes de tornillo
        d.rectangle((cx + 42 * s, cy - 38 * s + k * 26 * s, cx + 72 * s, cy - 18 * s + k * 26 * s), fill=(20, 120, 200, a))
        d.ellipse((cx + 50 * s, cy - 35 * s + k * 26 * s, cx + 64 * s, cy - 21 * s + k * 26 * s), fill=(200, 200, 200, a))
    col = (239, 68, 68) if encendido else (120, 40, 40)
    d.ellipse((cx - 70 * s, cy + 26 * s, cx - 56 * s, cy + 40 * s), fill=(*col, a))


def icono_bomba(d, cx, cy, s=1.0, alfa=1.0, encendida=False, t=0.0):
    a = int(255 * alfa)
    d.rounded_rectangle((cx - 50 * s, cy - 30 * s, cx + 40 * s, cy + 30 * s), radius=14 * s, fill=(40, 40, 40, a))
    d.rectangle((cx + 40 * s, cy - 10 * s, cx + 62 * s, cy + 10 * s), fill=(60, 60, 60, a))
    d.line((cx - 50 * s, cy - 14 * s, cx - 80 * s, cy - 30 * s), fill=(200, 40, 40, a), width=max(2, int(4 * s)))
    d.line((cx - 50 * s, cy + 14 * s, cx - 80 * s, cy + 30 * s), fill=(30, 30, 30, a), width=max(2, int(4 * s)))
    if encendida:
        for k in range(4):
            f = (t * 1.5 + k / 4) % 1
            x, y = cx + 70 * s + f * 30 * s, cy - f * 40 * s
            r = (4 + 4 * f) * s
            d.ellipse((x - r, y - r, x + r, y + r), outline=(59, 130, 246, a), width=max(2, int(3 * s)))


def icono_fuente(d, cx, cy, s=1.0, alfa=1.0, texto='5 V'):
    a = int(255 * alfa)
    d.rounded_rectangle((cx - 55 * s, cy - 40 * s, cx + 55 * s, cy + 40 * s), radius=10 * s, fill=(30, 30, 30, a))
    for k in (-1, 1):
        d.rectangle((cx + k * 18 * s - 5 * s, cy - 62 * s, cx + k * 18 * s + 5 * s, cy - 40 * s), fill=(190, 190, 190, a))
    d.text((cx, cy), texto, font=fuente('segoeuib.ttf', max(10, int(28 * s))), fill=(255, 255, 255, a), anchor='mm')


def escena_bloques(seccion, color, frases, centro, entradas, salidas, titulo='Cómo se comunica'):
    """Diagrama de bloques: entradas → cerebro → salidas, con señales que viajan por las flechas.
    centro: (título, detalle, ícono, frase). entradas / salidas: [(título, detalle, ícono, frase, color)].
    ícono: función (d, x, y, t, s) que dibuja en (x, y) con escala s."""
    cx0, cx1, cy0, cy1 = W / 2 - 210, W / 2 + 210, 240, 600
    cy = (cy0 + cy1) / 2

    def columna(n, x0, x1):
        # zona útil: desde abajo del título (y = 120) hasta 20 px antes de los subtítulos
        alto = min(260, (ALTO_AREA - 140 - 24 * (n - 1)) / n)
        total = n * alto + 24 * (n - 1)
        y = 120 + (ALTO_AREA - 140 - total) / 2
        return [(x0, y + i * (alto + 24), x1, y + i * (alto + 24) + alto) for i in range(n)]

    cajas_e = columna(len(entradas), 90, 590)
    cajas_s = columna(len(salidas), 1330, 1830)

    def esc_icono(caja):
        return 1.0 if caja[3] - caja[1] >= 230 else 0.62

    def dib(lienzo, t, m):
        tit, det, ico, fr = centro
        caja_componente(lienzo, (cx0, cy0, cx1, cy1), tit, det, (0, 129, 132), m.desde(fr, t),
                        icono=lambda dd, x, y: ico(dd, x, y, t, 1.1))
        for lado, cajas, datos in (('e', cajas_e, entradas), ('s', cajas_s, salidas)):
            for i, (caja, (tit, det, ico, fr, col)) in enumerate(zip(cajas, datos)):
                a = m.desde(fr, t)
                s = esc_icono(caja)
                caja_componente(lienzo, caja, tit, det, col, a, icono=lambda dd, x, y, ico=ico, s=s: ico(dd, x, y, t, s))
                ym = (caja[1] + caja[3]) / 2
                if lado == 'e':
                    p, q = (caja[2] + 10, ym), (cx0 - 14, cy + (ym - cy) * 0.25)
                else:
                    p, q = (cx1 + 10, cy + (ym - cy) * 0.25), (caja[0] - 14, ym)
                capa(lienzo, a, lambda dd, p=p, q=q, a=a, col=col, i=i: (
                    flecha_recta(dd, p, q, col, avance=a), senal(dd, p, (q[0] - 16, q[1]), t + i * 0.3, alfa=a)))
        titulo_area(lienzo, titulo, color)
    return Escena(seccion, frases, dib, color, entre=0.3)


def escena_final(nombre, color, voz='Piper (es_MX claude, licencia Apache 2.0)'):
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        d.rectangle((0, 0, W, H), fill=color)
        a = suave(t / 0.6)
        d.text((W / 2, H / 2 - 60), '¡Mucho éxito en su presentación!', font=F_TITULO, fill=mezclar(color, BLANCO, a), anchor='mm')
        d.text((W / 2, H / 2 + 60), nombre, font=F_SUBTITULO, fill=mezclar(color, BLANCO, a), anchor='mm')
        d.text((W / 2, H - 60), 'Voz: ' + voz, font=F_CHICA, fill=mezclar(color, BLANCO, 0.6 * a), anchor='mm')
    return Escena('', ['¡Mucho éxito en su presentación!'], dib, color, banda=False, antes=0.8, despues=3.5,
                  musica_alta=True)


# ---------------- mascotas ----------------
def mascota(d, x, y, s, tipo='gato', feliz=False, alfa=1.0):
    """Mascota sentada, de frente, con las patas en (x, y). tipo: gato, perro o perro_grande."""
    a = int(255 * alfa)
    col = (244, 162, 97) if tipo == 'gato' else (181, 131, 90) if tipo == 'perro' else (139, 94, 60)
    osc = mezclar(col, (60, 40, 20), 0.35)
    if tipo == 'perro_grande':
        s *= 1.35
    # cuerpo y cola
    d.ellipse((x - 60 * s, y - 130 * s, x + 60 * s, y), fill=(*col, a))
    d.arc((x + 20 * s, y - 120 * s, x + 120 * s, y - 10 * s), -80, 60, fill=(*osc, a), width=int(16 * s))
    # cabeza
    hy = y - 170 * s
    d.ellipse((x - 62 * s, hy - 58 * s, x + 62 * s, hy + 58 * s), fill=(*col, a))
    if tipo == 'gato':
        for lado in (-1, 1):
            d.polygon([(x + lado * 54 * s, hy - 24 * s), (x + lado * 50 * s, hy - 92 * s), (x + lado * 14 * s, hy - 50 * s)], fill=(*col, a))
            d.polygon([(x + lado * 44 * s, hy - 34 * s), (x + lado * 44 * s, hy - 74 * s), (x + lado * 22 * s, hy - 50 * s)], fill=(250, 200, 200, a))
    else:
        for lado in (-1, 1):
            d.ellipse((x + lado * 50 * s - 24 * s, hy - 46 * s, x + lado * 50 * s + 24 * s, hy + 36 * s), fill=(*osc, a))
        d.ellipse((x - 30 * s, hy + 2 * s, x + 30 * s, hy + 46 * s), fill=(*mezclar(col, BLANCO, 0.4), a))
    # ojos, nariz y boca
    for lado in (-1, 1):
        ex, ey = x + lado * 24 * s, hy - 8 * s
        if feliz:
            d.arc((ex - 12 * s, ey - 8 * s, ex + 12 * s, ey + 12 * s), 200, 340, fill=(*TINTA, a), width=int(5 * s))
        else:
            d.ellipse((ex - 9 * s, ey - 11 * s, ex + 9 * s, ey + 11 * s), fill=(*TINTA, a))
    d.polygon([(x - 9 * s, hy + 12 * s), (x + 9 * s, hy + 12 * s), (x, hy + 22 * s)], fill=(*TINTA, a))
    if feliz:
        d.arc((x - 20 * s, hy + 10 * s, x + 20 * s, hy + 40 * s), 20, 160, fill=(*TINTA, a), width=int(4 * s))
    if tipo == 'gato':
        for lado in (-1, 1):
            for k in (-1, 1):
                d.line((x + lado * 20 * s, hy + 20 * s, x + lado * 62 * s, hy + (16 + k * 10) * s), fill=(*TINTA, a), width=2)
    # patas
    for lado in (-1, 1):
        d.ellipse((x + lado * 30 * s - 18 * s, y - 22 * s, x + lado * 30 * s + 18 * s, y + 4 * s), fill=(*osc, a))


# ---------------- imágenes y trozos de video ----------------
_cache_img = {}


def cargar(ruta):
    if ruta not in _cache_img:
        _cache_img[ruta] = Image.open(ruta).convert('RGB')
    return _cache_img[ruta]


def pegar_en(lienzo, img, caja, zoom=1.0, centro=(0.5, 0.5), alfa=1.0, marco=True, rapido=False):
    """Pega img ajustada dentro de caja (x0, y0, x1, y1), con acercamiento 'zoom' hacia 'centro' (0–1)."""
    x0, y0, x1, y1 = [int(v) for v in caja]
    cw, ch = x1 - x0, y1 - y0
    esc = min(cw / img.width, ch / img.height)
    w, h = max(1, round(img.width * esc)), max(1, round(img.height * esc))
    # recorte para el acercamiento
    rw, rh = img.width / zoom, img.height / zoom
    cx = min(max(centro[0] * img.width, rw / 2), img.width - rw / 2)
    cy = min(max(centro[1] * img.height, rh / 2), img.height - rh / 2)
    trozo = img.crop((round(cx - rw / 2), round(cy - rh / 2), round(cx + rw / 2), round(cy + rh / 2)))
    trozo = trozo.resize((w, h), Image.BILINEAR if rapido else Image.LANCZOS)
    px, py = x0 + (cw - w) // 2, y0 + (ch - h) // 2
    if marco:
        sombra(lienzo, (px, py, px + w, py + h), radio=18, fuerza=int(70 * alfa))
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), radius=18 if marco else 0, fill=int(255 * alfa))
    lienzo.paste(trozo, (px, py), m)
    return (px, py, px + w, py + h)


class Clip:
    """Un trozo de un video paso a paso, sin la banda de texto ni la pastilla de la parte: se extrae una vez a JPG."""

    def __init__(self, video, desde, hasta, trabajo, nombre, recorte=(220, 80, 1699, 856)):
        self.carpeta = os.path.join(trabajo, 'clips', nombre)
        self.n = int(round((hasta - desde) * FPS))
        if not os.path.exists(os.path.join(self.carpeta, f'{self.n:04d}.jpg')):
            os.makedirs(self.carpeta, exist_ok=True)
            x0, y0, x1, y1 = recorte
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(desde), '-t', str(hasta - desde), '-i', video,
                            '-vf', f'crop={x1 - x0}:{y1 - y0}:{x0}:{y0},fps={FPS}', '-q:v', '2',
                            os.path.join(self.carpeta, '%04d.jpg')], check=True)
        self.n = len([f for f in os.listdir(self.carpeta) if f.endswith('.jpg')])

    def cuadro(self, t, velocidad=1.0):
        """Cuadro del clip en el segundo t (se queda en el último si la escena dura más)."""
        k = min(self.n, max(1, int(t * velocidad * FPS) + 1))
        return Image.open(os.path.join(self.carpeta, f'{k:04d}.jpg')).convert('RGB')


# ---------------- código ----------------
PALABRAS = {'void', 'int', 'const', 'unsigned', 'long', 'if', 'else', 'return', 'while', 'for', 'bool', 'float',
            '#include', 'true', 'false'}
FUNCIONES = {'setup', 'loop', 'pinMode', 'digitalWrite', 'digitalRead', 'analogRead', 'delay', 'millis', 'tone',
             'attach', 'write', 'print', 'println', 'begin', 'map'}


def colorear(linea):
    """Rangos (desde, hasta, color) como los pinta Arduino IDE."""
    rangos = []
    com = linea.find('//')
    for m in re.finditer(r'#?[A-Za-z_][A-Za-z_0-9]*|\d+|"[^"]*"|<[A-Za-z_.]+>', linea):
        if 0 <= com <= m.start():
            break
        w = m.group()
        if w in PALABRAS:
            rangos.append((m.start(), m.end(), (0, 151, 157)))
        elif w in FUNCIONES or w in ('OUTPUT', 'INPUT', 'INPUT_PULLUP', 'HIGH', 'LOW', 'Serial'):
            rangos.append((m.start(), m.end(), (211, 84, 0)))
        elif w[0].isdigit() or w[0] in '"<':
            rangos.append((m.start(), m.end(), (0, 92, 95)))
    if com >= 0:
        rangos.append((com, len(linea), (149, 165, 166)))
    return rangos


def ventana_codigo(lienzo, caja, lineas, archivo, resaltado=None, alfa_res=0.0, fnt=F_CODIGO):
    """Código con los colores de Arduino IDE. resaltado: (desde, hasta) índices de líneas (incluidos)."""
    d = ImageDraw.Draw(lienzo)
    x0, y0, x1, y1 = caja
    sombra(lienzo, caja, radio=22)
    d.rounded_rectangle(caja, radius=22, fill=BLANCO, outline=(0, 129, 132), width=4)
    d.rounded_rectangle((x0, y0, x1, y0 + 60), radius=22, fill=(0, 129, 132))
    d.rectangle((x0, y0 + 36, x1, y0 + 60), fill=(0, 129, 132))
    d.text((x0 + 30, y0 + 30), archivo, font=F_CHICA, fill=BLANCO, anchor='lm')
    paso = fnt.size * 1.32
    if resaltado and alfa_res > 0:
        a, b = resaltado
        d.rounded_rectangle((x0 + 14, y0 + 80 + a * paso - 6, x1 - 14, y0 + 80 + (b + 1) * paso - 2), radius=10,
                            fill=mezclar(BLANCO, (254, 240, 138), alfa_res))
    for i, linea in enumerate(lineas):
        y = y0 + 80 + i * paso + paso / 2
        x = x0 + 40
        colores = colorear(linea)
        for j, ch in enumerate(linea):
            col = (40, 50, 60)
            for p, q, c in colores:
                if p <= j < q:
                    col = c
            d.text((x, y), ch, font=fnt, fill=col, anchor='lm')
            x += fnt.getlength(ch)


# ---------------- escenas que se repiten en todos los proyectos ----------------
def dibujo_logo(color):
    logo = Image.open(LOGO).convert('RGB')
    alto = 640
    logo = logo.resize((round(logo.width * alto / logo.height), alto), Image.LANCZOS)

    def dib(lienzo, t, m):
        lienzo.paste((0, 0, 0), (0, 0, W, H))
        a = suave(t / 0.8) * (1 - suave((t - 3.4) / 0.6))
        lienzo.paste(Image.blend(Image.new('RGB', logo.size, (0, 0, 0)), logo, a), ((W - logo.width) // 2, 90))
        d = ImageDraw.Draw(lienzo)
        b = suave((t - 0.9) / 0.6) * (1 - suave((t - 3.4) / 0.6))
        d.text((W / 2, 830), f'Docente: {DOCENTE}', font=fuente('seguisb.ttf', 60), fill=mezclar((0, 0, 0), BLANCO, b), anchor='mm')
        d.rectangle((W / 2 - 160, 895, W / 2 + 160, 901), fill=mezclar((0, 0, 0), color, b))
    return dib


def escena_logo(color):
    return Escena('', [], dibujo_logo(color), color, banda=False, minimo=4.0, musica_alta=True)


def escena_portada(titulo, subtitulo, color, frases):
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        d.rectangle((0, 0, W, H), fill=color)
        a = suave(t / 0.6)
        d.text((W / 2, H / 2 - 90), titulo, font=F_TITULO, fill=mezclar(color, BLANCO, a), anchor='mm')
        for i, l in enumerate(envolver(subtitulo, F_SUBTITULO, 1500)):
            d.text((W / 2, H / 2 + 40 + i * 70), l, font=F_SUBTITULO, fill=mezclar(color, BLANCO, suave((t - 0.4) / 0.6)), anchor='mm')
    return Escena('', frases, dib, color, banda=False, antes=1.0)


def escena_seccion(numero, titulo, color, frases):
    """Separador de sección: número grande y título."""
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        d.rectangle((0, 0, W, H), fill=claro(color, 0.9))
        a = suave(t / 0.5)
        r = 120
        d.ellipse((W / 2 - r, 300 - r, W / 2 + r, 300 + r), fill=mezclar(claro(color, 0.9), color, a))
        d.text((W / 2, 300), str(numero), font=F_NUM, fill=mezclar(claro(color, 0.9), BLANCO, a), anchor='mm')
        d.text((W / 2, 520), titulo, font=F_TITULO, fill=mezclar(claro(color, 0.9), TINTA, suave((t - 0.2) / 0.5)), anchor='mm')
    return Escena(titulo, frases, dib, color, antes=0.8)


def escena_imagenes(seccion, frases, color, imagenes, titulo=None):
    """Imágenes de las guías que se van turnando con un acercamiento lento.
    imagenes: [(ruta, frase desde la que se ve, zoom final, centro del zoom[, segundos después del inicio de la frase])]."""
    def inicio(j, m):
        x = imagenes[j]
        if j == 0:
            return 0.0
        return m.t[x[1]] - 0.3 + (x[4] if len(x) > 4 else 0.0)

    def dib(lienzo, t, m):
        caja = (90, 110 if titulo else 50, W - 90, ALTO_AREA - 40)
        actual = max(j for j in range(len(imagenes)) if j == 0 or t >= inicio(j, m))
        ruta, desde, zoom, centro = imagenes[actual][:4]
        t0 = inicio(actual, m)
        fin = inicio(actual + 1, m) if actual + 1 < len(imagenes) else m.dur
        avance = (t - t0) / max(0.1, fin - t0)
        z = 1.0 + (zoom - 1.0) * suave(avance)
        alfa = suave((t - t0) / 0.5) if actual > 0 else 1.0
        if actual > 0 and alfa < 1:
            anterior = imagenes[actual - 1]
            pegar_en(lienzo, cargar(anterior[0]), caja, zoom=anterior[2], centro=anterior[3])
        pegar_en(lienzo, cargar(ruta), caja, zoom=z, centro=centro, alfa=alfa)
        if titulo:
            titulo_area(lienzo, titulo, color)
    return Escena(seccion, frases, dib, color)


def escena_clip(seccion, frases, color, clip, titulo=None, velocidad=1.0, etiquetas_2d=None):
    """Un trozo de los videos paso a paso como vista general del proyecto."""
    def dib(lienzo, t, m):
        img = clip.cuadro(t, velocidad)
        f = img.resize((96, 54)).filter(ImageFilter.GaussianBlur(4)).resize((W, ALTO_AREA), Image.BILINEAR)
        lienzo.paste(Image.blend(f, Image.new('RGB', f.size, BLANCO), 0.45), (0, 0))
        pegar_en(lienzo, img, (60, 40, W - 60, ALTO_AREA - 30))
        if titulo:
            titulo_area(lienzo, titulo, color)
    return Escena(seccion, frases, dib, color)


def escena_pregunta(seccion, pregunta, respuesta, color, voz_pregunta=None, voz_respuesta=None):
    """Pregunta rápida: primero la pregunta y luego la respuesta."""
    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        caja = (200, 120, W - 200, ALTO_AREA - 60)
        sombra(lienzo, caja)
        tarjeta(d, caja, color)
        pastilla(d, 260, 170, 'Pregunta', color, fnt=fuente('segoeuib.ttf', 40))
        texto_multilinea(d, 260, 260, pregunta, F_GRANDE, W - 520)
        a = m.desde(1, t, 0.5)
        if a > 0:
            capa(lienzo, a, lambda dd: pastilla(dd, 260, 470, 'Respuesta', VERDE, fnt=fuente('segoeuib.ttf', 40)))
            texto_multilinea(d, 260, 560, respuesta, F_MEDIA, W - 520, color=mezclar(BLANCO, TINTA, a))
    return Escena(seccion, [(pregunta, voz_pregunta or pregunta), (respuesta, voz_respuesta or respuesta)], dib, color,
                  entre=0.9, despues=1.6)


def escena_lista(seccion, titulo, color, elementos, intro=None, cierre=None):
    """Lista que aparece elemento por elemento, cada uno con su frase. elementos: [(texto en pantalla, voz)]."""
    frases = ([intro] if intro else []) + elementos + ([cierre] if cierre else [])
    k0 = 1 if intro else 0

    def dib(lienzo, t, m):
        d = ImageDraw.Draw(lienzo)
        caja = (200, 70, W - 200, ALTO_AREA - 50)
        sombra(lienzo, caja)
        tarjeta(d, caja, color)
        pastilla(d, 260, 115, titulo, color, fnt=fuente('segoeuib.ttf', 40))
        y = 225
        for i, e in enumerate(elementos):
            txt = e if isinstance(e, str) else e[0]
            a = m.desde(k0 + i, t, 0.4)
            actual = m.frase(t) == k0 + i
            col = mezclar(BLANCO, TINTA, a)
            if a > 0:
                d.ellipse((265, y + 4, 309, y + 48), fill=mezclar(BLANCO, color, a))
                d.text((287, y + 26), str(i + 1), font=F_CHICA, fill=BLANCO, anchor='mm')
                if actual:
                    d.rounded_rectangle((330, y - 8, W - 250, y + 62), radius=16, fill=mezclar(BLANCO, claro(AMARILLO, 0.7), a))
            alto = texto_multilinea(d, 345, y + 2, txt, F_MEDIA, W - 620, color=col)
            y += max(alto, 60) + 30
    return Escena(seccion, frases, dib, color)
