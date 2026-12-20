# Compone los videos paso a paso del dispensador: tomas 3D (Blender), el circuito animado cable por cable (capas de
# datos_circuito.py), capturas de Arduino IDE con acercamientos, el texto de cada paso abajo y música alegre.
# Genera un .mp4 por parte.
# Uso: python componer.py <carpeta de tomas 3D> <carpeta de datos_circuito> <carpeta de salida> [parte …] [--rapido] [--muestras] [--doble | --banda | --invernadero]
#   --banda: la banda clasificadora (guías 7, 8 y 9 prácticas). La carpeta de datos tiene las subcarpetas banda/,
#   clasificador/ y banda-motor/ de datos_circuito.py --proyecto.
#   --invernadero: el mini invernadero (guías 6, 7 y 8 prácticas). La carpeta de datos tiene la subcarpeta invernadero/.
#   --futbol: el mini fútbol (guías 7, 8 y 9 prácticas). La carpeta de datos tiene la subcarpeta futbol/.
#   --puente: el puente levadizo (guías 7, 8 y 9 prácticas). La carpeta de datos tiene la subcarpeta puente/.
#   --robot: el robot con app (guías 8, 9 y 10 con app). La carpeta de datos tiene la subcarpeta robot_video/
#   (datos_circuito.py --proyecto robot-video: sin fusible, con la protoboard de 400 puntos y el HC-05 sin divisor).
#   La parte 4 del robot (instalar la app, emparejar el HC-05 y manejar: guías 7 y 11 con app) dibuja el celular con
#   celular.py y sigue el guion de robot_app_guion.py, el mismo de las tomas 3D bt, app_caja y manejar.
#   --garra: la garra robótica (guías 8, 9 y 10 de la versión Blender práctica). La carpeta de datos tiene la subcarpeta
#   garra/ (datos_circuito.py --proyecto garra); las tomas 3D son de garra_3d.py.
import os, sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

AQUI = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
RAPIDO = '--rapido' in args
SOLO_MUESTRAS = '--muestras' in args
DOBLE = '--doble' in args              # el dispensador doble (cereal y líquido): sus guiones, capturas y programa
BANDA_C = '--banda' in args            # la banda clasificadora
INVERNADERO = '--invernadero' in args  # el mini invernadero
FUTBOL = '--futbol' in args            # el mini fútbol
PUENTE = '--puente' in args            # el puente levadizo
ROBOT = '--robot' in args              # el robot con app y telemetría
GARRA = '--garra' in args              # la garra robótica
args = [a for a in args if not a.startswith('--')]
TOMAS, DATOS, SALIDA, PARTES = args[0], args[1], args[2], args[3:]
PLATAFORMA = os.path.dirname(os.path.dirname(AQUI))
IMG = os.path.join(PLATAFORMA, 'contenido', 'banda-clasificadora' if BANDA_C else 'mini-invernadero' if INVERNADERO else
                   'mini-futbol' if FUTBOL else 'puente-levadizo' if PUENTE else 'robot-telemetria' if ROBOT else 'garra-robotica' if GARRA else
                   'dispensador-comida', 'imagenes')
LOGO = os.path.join(PLATAFORMA, 'publico', 'img', 'logo.jpg')
DOCENTE = 'Bairon Alas'
W, H, FPS = 1920, 1080, 30
BANDA = 200                       # alto de la banda del texto, abajo
AREA = (0, 0, W, H - BANDA)       # zona de la imagen
FUENTES = r'C:\Windows\Fonts'


def fuente(nombre, tam):
    return ImageFont.truetype(os.path.join(FUENTES, nombre), tam)


F_TEXTO = fuente('seguisb.ttf', 46)
F_PASTILLA = fuente('segoeuib.ttf', 34)
F_PARTE = fuente('seguisb.ttf', 28)
F_TITULO = fuente('segoeuib.ttf', 96)
F_SUBTITULO = fuente('seguisb.ttf', 54)
F_TARJETA = fuente('seguisb.ttf', 52)
F_ETIQUETA = fuente('segoeuib.ttf', 32)
F_CODIGO = fuente('consola.ttf', 46)
F_UI = fuente('segoeui.ttf', 30)
F_UI_B = fuente('seguisb.ttf', 30)

TINTA = (30, 41, 59)
SUAVE = (100, 116, 139)
FONDO = (238, 242, 247)
AMARILLO = (251, 191, 36)
COLORES = {1: (234, 88, 12), 2: (37, 99, 235), 3: (22, 163, 74), 4: (124, 58, 237)}


# ---------------- utilidades ----------------
def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def envolver(texto, fnt, ancho):
    lineas = []
    for parrafo in texto.split('\n'):
        palabras, linea = parrafo.split(' '), ''
        for p in palabras:
            prueba = (linea + ' ' + p).strip()
            if fnt.getlength(prueba) <= ancho:
                linea = prueba
            else:
                lineas.append(linea)
                linea = p
        lineas.append(linea)
    return lineas


def tiempo_lectura(texto):
    """Segundos para leerlo (un poco más rápido que la primera versión: pueden pausar o retroceder)."""
    return 1.4 + 0.36 * len(texto.split())


def mezclar(a, b, alfa):
    return tuple(round(x + (y - x) * alfa) for x, y in zip(a, b))


def pastilla(d, x, y, texto, color, fnt=F_PASTILLA, alfa=1.0):
    ancho = fnt.getlength(texto) + 44
    alto = fnt.size + 26
    d.rounded_rectangle((x, y, x + ancho, y + alto), radius=alto // 2, fill=mezclar((255, 255, 255), color, alfa))
    d.text((x + 22, y + alto / 2), texto, font=fnt, fill=(255, 255, 255), anchor='lm')
    return ancho, alto


# ---------------- capas comunes ----------------
def banda_texto(lienzo, color, pill, texto, alfa):
    d = ImageDraw.Draw(lienzo)
    d.rectangle((0, H - BANDA, W, H), fill=(255, 255, 255))
    d.rectangle((0, H - BANDA, W, H - BANDA + 6), fill=color)
    if not texto or alfa <= 0:
        return
    x = 60
    if pill:
        capa = Image.new('RGBA', (W, BANDA), (0, 0, 0, 0))
        ancho, alto = pastilla(ImageDraw.Draw(capa), 0, 0, pill, color)
        capa = capa.crop((0, 0, int(ancho) + 2, alto + 2))
        capa.putalpha(capa.getchannel('A').point(lambda v: int(v * alfa)))
        lienzo.paste(capa, (x, H - BANDA + (BANDA - alto) // 2 + 3), capa)
        x += ancho + 34
    lineas = envolver(texto, F_TEXTO, W - x - 60)
    alto_linea = 60
    y0 = H - BANDA + 3 + (BANDA - alto_linea * len(lineas)) / 2
    for i, l in enumerate(lineas):
        d.text((x, y0 + i * alto_linea + alto_linea / 2), l, font=F_TEXTO, fill=mezclar((255, 255, 255), TINTA, alfa), anchor='lm')


def etiqueta_parte(lienzo, color, texto):
    d = ImageDraw.Draw(lienzo)
    ancho = F_PARTE.getlength(texto) + 40
    d.rounded_rectangle((28, 24, 28 + ancho, 24 + 54), radius=27, fill=(255, 255, 255), outline=color, width=3)
    d.text((48, 51), texto, font=F_PARTE, fill=color, anchor='lm')


def etiquetas(lienzo, puntos, caja, alfas):
    """Etiquetas con línea hacia su punto (puntos en 0–1 del cuadro 3D; caja = dónde se dibujó el cuadro)."""
    capa = Image.new('RGBA', lienzo.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x0, y0, x1, y1 = caja
    usados = []
    for texto, (u, v) in sorted(puntos.items(), key=lambda kv: kv[1][1]):
        alfa = alfas.get(texto, 1)
        if alfa <= 0:
            continue
        px, py = x0 + u * (x1 - x0), y0 + v * (y1 - y0)
        lado = -1 if u < 0.5 else 1
        ancho = F_ETIQUETA.getlength(texto) + 36
        lx = px + lado * 170
        lx = min(max(lx, x0 + 20 + (ancho if lado < 0 else 0)), x1 - 20 - (ancho if lado > 0 else 0))
        ly = min(max(py - 70, y0 + 90), y1 - 60)
        for uy in sorted(usados):                     # que no se encimen
            if abs(uy - ly) < 60:
                ly = uy + 62
        ly = min(ly, y1 - 60)
        usados.append(ly)
        bx0 = lx if lado > 0 else lx - ancho
        a = int(255 * alfa)
        d.line((px, py, lx, ly + 24), fill=(30, 41, 59, a), width=4)
        d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(255, 255, 255, a), outline=(30, 41, 59, a), width=4)
        d.rounded_rectangle((bx0, ly, bx0 + ancho, ly + 48), radius=14, fill=(255, 255, 255, a), outline=(30, 41, 59, a), width=3)
        d.text((bx0 + 18, ly + 24), texto, font=F_ETIQUETA, fill=(30, 41, 59, a), anchor='lm')
    lienzo.paste(capa, (0, 0), capa)


def fondo_difuso(img):
    peque = img.resize((96, 54)).filter(ImageFilter.GaussianBlur(4))
    f = peque.resize((W, H - BANDA), Image.BILINEAR)
    return Image.blend(f, Image.new('RGB', f.size, (255, 255, 255)), 0.45)


def pegar_ajustado(lienzo, img, margen=24, sombra=True):
    aw, ah = AREA[2] - 2 * margen, AREA[3] - 2 * margen
    esc = min(aw / img.width, ah / img.height)
    w, h = round(img.width * esc), round(img.height * esc)
    x, y = (W - w) // 2, margen + (ah - h) // 2
    if sombra:
        s = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle((30, 36, 30 + w, 36 + h), radius=18, fill=(15, 23, 42, 70))
        s = s.filter(ImageFilter.GaussianBlur(14))
        lienzo.paste(s, (x - 30, y - 30), s)
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), radius=18, fill=255)
    lienzo.paste(img.resize((w, h), Image.BILINEAR if RAPIDO else Image.LANCZOS), (x, y), m)
    return (x, y, x + w, y + h)


def anillo(d, x, y, r, alfa=1.0, grosor=7):
    """Círculo amarillo que late: marca dónde va lo nuevo."""
    a = int(255 * alfa)
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), outline=(30, 41, 59, a), width=grosor + 6)
    d.ellipse((x - r, y - r, x + r, y + r), outline=(*AMARILLO, a), width=grosor)


def flecha(d, x, y, alfa=1.0, largo=120, angulo=-135):
    """Flecha amarilla con borde que apunta a (x, y), llegando desde 'angulo' (grados)."""
    a = int(255 * alfa)
    ang = math.radians(angulo)
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    punta = (x + ux * 22, y + uy * 22)
    cola = (punta[0] + ux * largo, punta[1] + uy * largo)
    cuello = (punta[0] + ux * 42, punta[1] + uy * 42)
    pts = [punta, (cuello[0] + px * 30, cuello[1] + py * 30), (cuello[0] + px * 11, cuello[1] + py * 11),
           (cola[0] + px * 11, cola[1] + py * 11), (cola[0] - px * 11, cola[1] - py * 11),
           (cuello[0] - px * 11, cuello[1] - py * 11), (cuello[0] - px * 30, cuello[1] - py * 30)]
    d.polygon(pts, fill=(*AMARILLO, a), outline=(30, 41, 59, a), width=5)


def cursor(d, x, y):
    """Puntero del mouse (flecha blanca con borde negro) con la punta en (x, y)."""
    pts = [(0, 0), (0, 44), (11, 34), (19, 52), (27, 48), (19, 31), (34, 31)]
    d.polygon([(x + a * 1.2, y + b * 1.2) for a, b in pts], fill=(255, 255, 255), outline=(0, 0, 0), width=3)


def clic(d, x, y, t):
    """Ondas de un clic en (x, y), t de 0 a 1."""
    for k in range(2):
        tt = t - k * 0.25
        if 0 <= tt <= 1:
            r = 14 + 46 * tt
            d.ellipse((x - r, y - r, x + r, y + r), outline=(*AMARILLO, int(255 * (1 - tt))), width=6)


# ---------------- escenas ----------------
def textos_con_tiempos(textos, inicio=0.4):
    """[(pill, texto[, t0])] → [(t0, pill, texto)] y duración total. t0 fija cuándo empieza ese texto."""
    t, salida = inicio, []
    for x in textos:
        pill, texto = x[0], x[1]
        if len(x) > 2:
            t = max(t, x[2])
        salida.append((t, pill, texto))
        t += tiempo_lectura(texto)
    return salida, t + 0.3


def texto_en(tiempos, t):
    actual = None
    for t0, pill, texto in tiempos:
        if t >= t0:
            actual = (t0, pill, texto)
    if not actual:
        return None, None, 0
    t0, pill, texto = actual
    return pill, texto, suave((t - t0) / 0.3)


def escena_logo(color):
    """Entrada: el logo de la academia y el nombre del docente, sobre negro."""
    logo = Image.open(LOGO).convert('RGB')
    alto = 640
    logo = logo.resize((round(logo.width * alto / logo.height), alto), Image.LANCZOS)
    dur = 4.0

    def cuadro(t):
        lienzo = Image.new('RGB', (W, H), (0, 0, 0))
        a = suave(t / 0.8) * (1 - suave((t - 3.4) / 0.6))
        lienzo.paste(Image.blend(Image.new('RGB', logo.size, (0, 0, 0)), logo, a), ((W - logo.width) // 2, 90))
        d = ImageDraw.Draw(lienzo)
        b = suave((t - 0.9) / 0.6) * (1 - suave((t - 3.4) / 0.6))
        d.text((W / 2, 830), f'Docente: {DOCENTE}', font=fuente('seguisb.ttf', 60), fill=mezclar((0, 0, 0), (255, 255, 255), b), anchor='mm')
        d.rectangle((W / 2 - 160, 895, W / 2 + 160, 901), fill=mezclar((0, 0, 0), color, b))
        return lienzo
    return dur, cuadro


def escena_tarjeta(titulo, texto, color, parte, dur=None, grande=False):
    dur = dur or max(3.5, tiempo_lectura(titulo + ' ' + texto) + 0.3)

    def cuadro(t):
        lienzo = Image.new('RGB', (W, H), mezclar(color, (255, 255, 255), 0.88))
        d = ImageDraw.Draw(lienzo)
        a = suave(t / 0.5)
        if grande:
            d.rectangle((0, 0, W, H), fill=color)
            d.text((W / 2, H / 2 - 70), titulo, font=F_TITULO, fill=(255, 255, 255), anchor='mm')
            for i, l in enumerate(envolver(texto, F_SUBTITULO, 1500)):
                d.text((W / 2, H / 2 + 50 + i * 70), l, font=F_SUBTITULO, fill=mezclar(color, (255, 255, 255), a), anchor='mm')
            return lienzo
        lineas = envolver(texto, F_TARJETA, W - 460)
        alto_caja = 60 + 70 + 50 + len(lineas) * 76 + 50
        y = (H - alto_caja) / 2
        d.rounded_rectangle((160, y, W - 160, y + alto_caja), radius=40, fill=(255, 255, 255), outline=color, width=6)
        pastilla(d, 230, y + 60, titulo, color, fnt=fuente('segoeuib.ttf', 44))
        for i, l in enumerate(lineas):
            d.text((230, y + 60 + 70 + 50 + 38 + i * 76), l, font=F_TARJETA, fill=mezclar((255, 255, 255), TINTA, a), anchor='lm')
        etiqueta_parte(lienzo, color, parte)
        return lienzo
    return dur, cuadro


def partir_lineas(texto, letra, ancho):
    """Parte un texto en líneas que caben en 'ancho' píxeles (cortando entre palabras)."""
    lineas, actual = [], ''
    for palabra in texto.split():
        prueba = (actual + ' ' + palabra).strip()
        if actual and letra.getlength(prueba) > ancho:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    return lineas + ([actual] if actual else [])


def escena_lista(titulo, elementos, color, parte):
    """Lista de materiales. Si un elemento no cabe en el recuadro, sigue en la línea de abajo; si son muchas líneas, la
    letra se achica un poco para que todo quepa en la pantalla."""
    dur = 2.4 + 1.0 * len(elementos) + 1.6
    tam = 48
    while True:
        letra = fuente('seguisb.ttf', tam)
        partes = [partir_lineas(e, letra, W - 160 - 60 - 295) for e in elementos]
        alto_linea, sep = int(tam * 1.22), int(tam * 0.62)
        alto_items = sum(len(ls) * alto_linea for ls in partes) + sep * (len(partes) - 1)
        if 60 + 70 + 60 + alto_items + 50 <= H - 80 or tam <= 34:
            break
        tam -= 2

    def cuadro(t):
        lienzo = Image.new('RGB', (W, H), mezclar(color, (255, 255, 255), 0.88))
        d = ImageDraw.Draw(lienzo)
        alto_caja = 60 + 70 + 60 + alto_items + 50
        y0 = (H - alto_caja) / 2
        d.rounded_rectangle((160, y0, W - 160, y0 + alto_caja), radius=40, fill=(255, 255, 255), outline=color, width=6)
        pastilla(d, 230, y0 + 60, titulo, color, fnt=fuente('segoeuib.ttf', 44))
        y = y0 + 60 + 70 + 60 + 30
        for i, lineas in enumerate(partes):
            a = suave((t - 0.8 - i * 0.8) / 0.35)
            if a > 0:
                d.ellipse((240, y - 14, 268, y + 14), fill=mezclar((255, 255, 255), color, a))
                for j, linea in enumerate(lineas):
                    d.text((295, y + j * alto_linea), linea, font=letra, fill=mezclar((255, 255, 255), TINTA, a), anchor='lm')
            y += len(lineas) * alto_linea + sep
        etiqueta_parte(lienzo, color, parte)
        return lienzo
    return dur, cuadro


def tramos_de_etiquetas(puntos, n):
    """Para cada etiqueta, en qué cuadro empezó a verse esta vez (para que aparezca suave)."""
    inicio, salida = {}, {}
    for f in range(1, n + 1):
        vis = puntos.get(str(f), {})
        for k in list(inicio):
            if k not in vis:
                del inicio[k]
        for k in vis:
            inicio.setdefault(k, f)
        salida[f] = dict(inicio)
    return salida


def efectos(lienzo, fx, caja):
    """LED prendido (brillo rojo; en el invernadero, la luz blanca; en el fútbol, el LED verde del sensor; en el puente,
    el color de cada LED del semáforo) y buzzer sonando
    (ondas y una nota)."""
    if not fx:
        return
    x0, y0, x1, y1 = caja
    capa = Image.new('RGBA', lienzo.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    color_led = {'led': (255, 244, 200) if INVERNADERO else (90, 255, 130) if FUTBOL else (255, 80, 80),
                 'led_v': (90, 255, 130), 'led_a': (255, 214, 60), 'led_r': (255, 80, 80)}
    for clave, (cr, cg, cb) in color_led.items():
        if not (fx.get(clave) and '_' + clave in fx):
            continue
        u, v = fx['_' + clave]
        if 0 < u < 1 and 0 < v < 1:
            x, y = x0 + u * (x1 - x0), y0 + v * (y1 - y0)
            for r, a in ((70, 50), (45, 90), (26, 150), (12, 230)):
                d.ellipse((x - r, y - r, x + r, y + r), fill=(cr, cg, cb, a))
    if fx.get('bip') and '_buzzer' in fx:
        u, v = fx['_buzzer']
        if 0 < u < 1 and 0 < v < 1:
            x, y = x0 + u * (x1 - x0), y0 + v * (y1 - y0)
            for r in (40, 64, 88):
                d.arc((x - r, y - r - 10, x + r, y + r - 10), 200, 340, fill=(37, 99, 235, 220), width=7)
            d.text((x + 70, y - 110), '¡bip!', font=fuente('segoeuib.ttf', 46), fill=(37, 99, 235, 255), anchor='mm')
    capa = capa.filter(ImageFilter.GaussianBlur(1.2))
    lienzo.paste(capa, (0, 0), capa)


def escena_3d(toma, textos, color, parte, desde=0, hasta=None):
    """Toma 3D renderizada con el texto abajo, etiquetas y efectos. desde/hasta: tramo de la toma (en segundos).
    Si el texto necesita más tiempo, se queda el último cuadro."""
    datos = json.load(open(os.path.join(TOMAS, toma + '.json')))
    n_total = datos['cuadros']
    f0 = 1 + int(desde * FPS)
    f1 = n_total if hasta is None else min(n_total, int(hasta * FPS))
    n = f1 - f0 + 1
    tiempos, dur_texto = textos_con_tiempos(textos)
    dur = max(n / FPS + 0.2, dur_texto)
    tramos = tramos_de_etiquetas(datos['puntos'], n_total)
    cache = {}

    def cuadro(t):
        f = min(f1, f0 + int(t * FPS))
        ruta = os.path.join(TOMAS, toma, f'{f:04d}.png')
        if not os.path.exists(ruta):                  # en las pruebas solo hay algunos cuadros
            hay = sorted(int(x[:4]) for x in os.listdir(os.path.join(TOMAS, toma)))
            g = max([h for h in hay if h <= f] or [hay[0]])
            ruta = os.path.join(TOMAS, toma, f'{g:04d}.png')
        if ruta not in cache:
            cache.clear()
            cache[ruta] = Image.open(ruta).convert('RGB')
        img = cache[ruta]
        lienzo = Image.new('RGB', (W, H), FONDO)
        lienzo.paste(fondo_difuso(img), (0, 0))
        caja = pegar_ajustado(lienzo, img)
        efectos(lienzo, datos['efectos'].get(str(f)), caja)
        alfas = {k: suave((f - max(i, f0)) / 12) for k, i in tramos[f].items()}
        etiquetas(lienzo, datos['puntos'][str(f)], caja, alfas)
        etiqueta_parte(lienzo, color, parte)
        pill, texto, a = texto_en(tiempos, t)
        banda_texto(lienzo, color, pill, texto, a)
        return lienzo
    return dur, cuadro


def recorte_para(img_w, img_h, cx, cy, ancho):
    """Rectángulo (x0, y0, x1, y1) con la proporción del área de imagen, centrado en (cx, cy) px y 'ancho' px."""
    h = ancho * AREA[3] / AREA[2]
    return (cx - ancho / 2, cy - h / 2, cx + ancho / 2, cy + h / 2)


def vista_de(img, r, fondo=(255, 255, 255)):
    x0, y0, x1, y1 = r
    escala = AREA[2] / (x1 - x0)
    return img.transform((AREA[2], AREA[3]), Image.AFFINE, (1 / escala, 0, x0, 0, 1 / escala, y0),
                         resample=Image.BILINEAR, fillcolor=fondo)


def escena_imagen(archivo, textos, color, parte, base=None, zoom=None, zoom_en=1.2, fondo=(255, 255, 255), carpeta=IMG):
    """Imagen fija (diagrama o captura). 'base' y 'zoom' = (centro x, centro y, ancho) en 0–1 de la imagen."""
    img = Image.open(os.path.join(carpeta, archivo)).convert('RGB')
    tiempos, dur = textos_con_tiempos(textos, inicio=0.6)
    dur = max(dur, 3.5)

    def recorte(c):
        cx, cy, ancho = c
        w = ancho * img.width
        h = w * AREA[3] / AREA[2]
        x0 = min(max(cx * img.width - w / 2, 0), img.width - w) if w <= img.width else (img.width - w) / 2
        y0 = min(max(cy * img.height - h / 2, 0), img.height - h) if h <= img.height else (img.height - h) / 2
        return (x0, y0, x0 + w, y0 + h)

    entera = max(1.0, img.height * AREA[2] / (AREA[3] * img.width)) * 1.04   # toda la imagen a la vista
    r0 = recorte(base or (0.5, 0.5, entera))
    r1 = recorte(zoom) if zoom else r0

    def cuadro(t):
        a = suave((t - zoom_en) / 1.4) if zoom else 0
        r = tuple(p + (q - p) * a for p, q in zip(r0, r1))
        lienzo = Image.new('RGB', (W, H), fondo)
        lienzo.paste(vista_de(img, r, fondo), (0, 0))
        pill, texto, al = texto_en(tiempos, t)
        banda_texto(lienzo, color, pill, texto, al)
        return lienzo
    return dur, cuadro


# ---------------- el circuito, cable por cable ----------------
CIRC = {}


def circuito(carpeta=None):
    ruta = os.path.join(DATOS, carpeta) if carpeta else DATOS
    if ruta not in CIRC:
        CIRC[ruta] = json.load(open(os.path.join(ruta, 'circuito.json')))
    return CIRC[ruta]


def capa(nombre, carpeta=None):
    ruta = os.path.join(DATOS, carpeta) if carpeta else DATOS
    return Image.open(os.path.join(ruta, 'capas', nombre)).convert('RGBA')


def largo_de(puntos):
    return sum(math.dist(a, b) for a, b in zip(puntos, puntos[1:]))


def hasta_largo(puntos, L):
    """Los puntos de la línea quebrada hasta recorrer L píxeles (y la punta)."""
    salida = [puntos[0]]
    for a, b in zip(puntos, puntos[1:]):
        d = math.dist(a, b)
        if L <= d:
            s = L / d if d else 0
            salida.append((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s))
            return salida
        salida.append(b)
        L -= d
    return salida


PESADO = {}                  # las imágenes del paso del circuito que se está dibujando (uno a la vez)


def escena_circuito(paso, textos, color, parte, revisa=None, carpeta=None):
    """Un paso de la Guía 8: se acerca a cada cosa nueva, la marca con un círculo y una flecha y la pone: las piezas
    bajan a su lugar y los cables se van tendiendo de una punta a la otra. Al final se aleja para ver el paso entero."""
    datos = circuito(carpeta)
    acciones = datos['pasos'][str(paso)]
    assert len(acciones) == len(textos), (paso, len(acciones), len(textos))
    # Tiempos: cada acción dura lo que pide su animación o su texto (solo con los datos, sin cargar imágenes)
    T = []
    t = 1.0
    for a, (pill, texto, *_) in zip(acciones, textos):
        anim = 3.4 if a['tipo'] == 'cable' else 2.8
        d = max(anim, tiempo_lectura(texto))
        T.append((t, d))
        t += d
    fin_acciones = t
    tiempos = [(t0, pill, texto) for (t0, d), (pill, texto, *_) in zip(T, textos)]
    if revisa:
        tiempos.append((fin_acciones + 0.4, *revisa))
        dur = fin_acciones + 0.4 + tiempo_lectura(revisa[1]) + 0.4
    else:
        dur = fin_acciones + 2.0
    cambios = [0.2] + [t0 for t0, d in T] + [fin_acciones]

    def preparar():
        """Las capas, los estados ya hechos y las vistas de este paso. Se cargan cuando el paso empieza y se sueltan
        al empezar el siguiente: cada capa ocupa unos 16 MB y la banda tiene más de cien."""
        if PESADO.get('paso') is cuadro:
            return PESADO['datos']
        PESADO.clear()
        fondo = capa(f'paso{paso}_fondo.png', carpeta).convert('RGB')
        iw, ih = fondo.size
        capas = []
        for a, tx in zip(acciones, textos):
            a = dict(a)
            # «Un cable de E13 al pin D4»: si el texto lo nombra desde la otra punta (tercer dato 'invertir'), el
            # cable se tiende desde esa punta
            if len(tx) > 2 and tx[2] == 'invertir':
                a['puntos_px'] = a['puntos_px'][::-1]
            c = capa(a['capa'], carpeta)
            g = capa(a['globos'], carpeta) if a['tipo'] == 'cable' else None
            caja = a['caja_px'] if a['tipo'] == 'cable' else list(c.getbbox())
            capas.append((a, c, g, caja))
        # Estados ya hechos: el fondo con las acciones 0..k-1 puestas (con sus etiquetas)
        hechos = [fondo]
        for a, c, g, caja in capas:
            im = hechos[-1].convert('RGBA')
            im.alpha_composite(c)
            if g is not None:
                im.alpha_composite(g)
            hechos.append(im.convert('RGB'))
        # Vista general: todo el dibujo (sin la franja vacía de arriba)
        completo = hechos[-1]
        caja_todo = ImageChops.difference(completo, Image.new('RGB', completo.size, 'white')).getbbox()
        cx, cy = (caja_todo[0] + caja_todo[2]) / 2, (caja_todo[1] + caja_todo[3]) / 2
        ancho_todo = max(caja_todo[2] - caja_todo[0], (caja_todo[3] - caja_todo[1]) * AREA[2] / AREA[3]) * 1.06
        r_todo = recorte_para(iw, ih, cx, cy, ancho_todo)

        def r_de(caja):
            x0, y0, x1, y1 = caja
            w = max(x1 - x0, (y1 - y0) * AREA[2] / AREA[3]) * 1.7
            w = min(max(w, iw * 0.42), ancho_todo)
            return recorte_para(iw, ih, (x0 + x1) / 2, (y0 + y1) / 2, w)

        vistas = [r_todo] + [r_de(caja) for *_, caja in capas] + [r_todo]
        PESADO.update({'paso': cuadro, 'datos': (capas, hechos, vistas)})
        return PESADO['datos']

    def vista_en(t, vistas):
        k = max(i for i, c in enumerate(cambios) if t >= c) if t >= cambios[0] else 0
        previa = vistas[max(0, k - 1)] if k > 0 else vistas[0]
        s = suave((t - cambios[k]) / 0.9)
        return tuple(p + (q - p) * s for p, q in zip(previa, vistas[k]))

    def cuadro(t):
        capas, hechos, vistas = preparar()
        k = sum(1 for t0, d in T if t >= t0) - 1          # acción en curso (−1 = ninguna todavía)
        base = hechos[max(0, k)]
        img = base
        marcas = []                                      # (tipo, x, y, alfa) en píxeles del dibujo
        if 0 <= k < len(capas):
            a, c, g, caja = capas[k]
            t0, d = T[k]
            u = t - t0 - 0.9                             # la cámara llega en 0,9 s
            im = base.convert('RGBA')
            if a['tipo'] == 'pieza':
                s = suave(u / 0.7)
                if u > 0:
                    capa_m = c.copy()
                    capa_m.putalpha(c.getchannel('A').point(lambda v: int(v * s)))
                    im.alpha_composite(capa_m, (0, int(-70 * (1 - s))))
                bx = ((caja[0] + caja[2]) / 2, (caja[1] + caja[3]) / 2)
                if u > 0.5:
                    marcas.append(('anillo', *bx, min(max(caja[2] - caja[0], caja[3] - caja[1]) / 2 + 14, 110), 1 - suave((u - 1.8) / 0.5)))
                if -0.5 < u < 0.6:
                    marcas.append(('flecha', *bx, suave((u + 0.5) / 0.3), 0))
            else:
                pts = a['puntos_px']
                L = largo_de(pts)
                s = suave((u - 0.8) / 1.3)
                if u > 0.8:
                    mascara = Image.new('L', im.size, 0)
                    dm = ImageDraw.Draw(mascara)
                    parte_pts = hasta_largo(pts, L * s)
                    dm.line(parte_pts, fill=255, width=30, joint='curve')
                    for p in (parte_pts[0], parte_pts[-1]):
                        dm.ellipse((p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15), fill=255)
                    capa_m = c.copy()
                    capa_m.putalpha(ImageChops.multiply(c.getchannel('A'), mascara))
                    im.alpha_composite(capa_m)
                    if s < 1:
                        punta = parte_pts[-1]
                        marcas.append(('punto', *punta, 1, 0))
                if u > 2.2:
                    capa_g = g.copy()
                    capa_g.putalpha(g.getchannel('A').point(lambda v: int(v * suave((u - 2.2) / 0.4))))
                    im.alpha_composite(capa_g)
                if -0.3 < u < 1.0:
                    marcas.append(('anillo', *pts[0], 26 + 6 * math.sin(u * 9), 1))
                    marcas.append(('flecha', *pts[0], suave((u + 0.3) / 0.3), 0))
                if 2.0 < u < 3.0:
                    marcas.append(('anillo', *pts[-1], 26 + 6 * math.sin(u * 9), 1 - suave((u - 2.6) / 0.4)))
            img = im.convert('RGB')
        r = vista_en(t, vistas)
        lienzo = Image.new('RGB', (W, H), (255, 255, 255))
        lienzo.paste(vista_de(img, r), (0, 0))
        # Marcas en la pantalla
        escala = AREA[2] / (r[2] - r[0])
        sobre = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(sobre)
        for tipo, x, y, v1, v2 in marcas:
            sx, sy = (x - r[0]) * escala, (y - r[1]) * escala
            if tipo == 'anillo' and v2 > 0:
                anillo(d, sx, sy, max(22, v1 * escala), v2)
            elif tipo == 'flecha' and v1 > 0:
                flecha(d, sx, sy, v1, angulo=-135 if sx > 420 else -45)
            elif tipo == 'punto':
                d.ellipse((sx - 11, sy - 11, sx + 11, sy + 11), fill=(*AMARILLO, 255), outline=(30, 41, 59, 255), width=4)
        lienzo.paste(sobre, (0, 0), sobre)
        etiqueta_parte(lienzo, color, parte)
        pill, texto, al = texto_en(tiempos, t)
        banda_texto(lienzo, color, pill, texto, al)
        return lienzo
    return dur, cuadro


# ---------------- pantallas dibujadas ----------------
CODIGO_SERVO = [
    ('#include <Servo.h>', [(0, 8, (0, 151, 157)), (9, 18, (0, 92, 95))]),
    ('Servo compuerta;', [(0, 5, (0, 151, 157))]),
    ('', []),
    ('void setup() {', [(0, 4, (0, 151, 157))]),
    ('  compuerta.attach(9);', [(12, 18, (211, 84, 0))]),
    ('  compuerta.write(0);   // compuerta cerrada', [(12, 17, (211, 84, 0)), (24, 43, (149, 165, 166))]),
    ('}', []),
    ('', []),
    ('void loop() {', [(0, 4, (0, 151, 157))]),
    ('}', []),
]


PALABRAS = {'void', 'int', 'bool', 'char', 'float', 'const', 'unsigned', 'long', 'uint16_t', 'if', 'else', 'return',
            'true', 'false', 'Servo', 'Adafruit_TCS34725', '#include', '#define', 'for', 'SoftwareSerial', 'while', 'String'}
FUNCIONES = {'setup', 'loop', 'pinMode', 'analogRead', 'analogWrite', 'digitalRead', 'delay', 'attach', 'write', 'begin',
             'print', 'println', 'getRawData', 'digitalWrite', 'abs',
             'millis', 'available', 'read', 'constrain', 'pulseIn', 'delayMicroseconds', 'indexOf', 'substring', 'toInt'}


def colorear(linea):
    """Rangos (desde, hasta, color) como los pinta Arduino IDE: palabras clave, funciones, números y comentarios."""
    import re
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


def escena_codigo(textos, color, parte, codigo=None, archivo='servo_cero.ino', desde=1):
    """Un programa corto, grande y con los colores de Arduino IDE, para copiarlo (por defecto, el del servo en 0°).
    codigo: lista de líneas (los colores se calculan). desde: número de la primera línea (para mostrar un programa
    largo en dos partes). Si una línea es muy larga, la letra se achica para que quepa en el recuadro."""
    lineas = CODIGO_SERVO if codigo is None else [(l, colorear(l)) for l in codigo]
    tiempos, dur = textos_con_tiempos(textos, inicio=0.6)
    dur = max(dur, 8)
    paso_y = min(58, (H - BANDA - 40 - 70 - 130) / len(lineas))
    tam = min(46, int(paso_y * 0.8))
    ancho_max = max(F_CODIGO.getlength(l) for l, _ in lineas) * tam / 46
    if ancho_max > W - 600 - 170:                    # x1 − x0 menos los números de línea y los márgenes
        tam = int(tam * (W - 600 - 170) / ancho_max)
    letra = F_CODIGO if tam == 46 else fuente('consola.ttf', tam)

    def cuadro(t):
        lienzo = Image.new('RGB', (W, H), mezclar(color, (255, 255, 255), 0.88))
        d = ImageDraw.Draw(lienzo)
        x0, y0, x1, y1 = 300, 70, W - 300, H - BANDA - 40
        d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=(255, 255, 255), outline=(0, 129, 132), width=4)
        d.rounded_rectangle((x0, y0, x1, y0 + 64), radius=22, fill=(0, 129, 132))
        d.rectangle((x0, y0 + 40, x1, y0 + 64), fill=(0, 129, 132))
        d.text((x0 + 30, y0 + 32), archivo, font=F_UI_B, fill=(255, 255, 255), anchor='lm')
        n = len(lineas)
        visibles = min(n, int(max(0, t - 0.4) / (0.35 if n <= 12 else 0.2)) + 1)
        for i, (linea, colores) in enumerate(lineas[:visibles]):
            y = y0 + 110 + i * paso_y
            d.text((x0 + 40, y), f'{i + desde:2d}', font=letra, fill=(180, 190, 200), anchor='lm')
            x = x0 + 130
            for j, ch in enumerate(linea):
                col = (40, 50, 60)
                for a, b, c in colores:
                    if a <= j < b:
                        col = c
                d.text((x, y), ch, font=letra, fill=col, anchor='lm')
                x += letra.getlength(ch)
        etiqueta_parte(lienzo, color, parte)
        pill, texto, al = texto_en(tiempos, t)
        banda_texto(lienzo, color, pill, texto, al)
        return lienzo
    return dur, cuadro


def icono_ino(d, x, y, s):
    """Icono de un archivo de Arduino: hoja con la esquina doblada y el símbolo ∞ en un círculo turquesa."""
    d.polygon([(x, y), (x + s * 0.72, y), (x + s, y + s * 0.28), (x + s, y + s * 1.2), (x, y + s * 1.2)], fill=(255, 255, 255), outline=(120, 130, 140), width=2)
    d.ellipse((x + s * 0.18, y + s * 0.42, x + s * 0.82, y + s * 1.06), fill=(0, 151, 157))
    d.text((x + s * 0.5, y + s * 0.72), '∞', font=fuente('segoeuib.ttf', int(s * 0.55)), fill=(255, 255, 255), anchor='mm')


def ventana_explorador(seleccionado, archivo):
    """Explorador de archivos de Windows (dibujado) en la carpeta Descargas, con el archivo del programa final."""
    im = Image.new('RGB', (W, H - BANDA), (225, 232, 240))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 140, 60, W - 140, H - BANDA - 50
    d.rounded_rectangle((x0 + 8, y0 + 12, x1 + 8, y1 + 12), radius=14, fill=(190, 198, 208))
    d.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=(255, 255, 255), outline=(170, 180, 190), width=2)
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y0 + 70), fill=(243, 246, 250))
    d.text((x0 + 70, y0 + 36), 'Descargas', font=F_UI_B, fill=(30, 30, 30), anchor='lm')
    d.rectangle((x0 + 26, y0 + 24, x0 + 52, y0 + 48), fill=(250, 200, 70))
    for i, s in enumerate(('—', '☐', '✕')):
        d.text((x1 - 170 + i * 60, y0 + 36), s, font=F_UI, fill=(60, 60, 60), anchor='mm')
    d.rounded_rectangle((x0 + 20, y0 + 86, x1 - 20, y0 + 136), radius=8, fill=(243, 246, 250))
    d.text((x0 + 40, y0 + 111), '›  Este equipo  ›  Descargas', font=F_UI, fill=(60, 60, 60), anchor='lm')
    # Panel izquierdo
    for i, nombre in enumerate(('Inicio', 'Escritorio', 'Descargas', 'Documentos', 'Imágenes')):
        yy = y0 + 190 + i * 60
        if nombre == 'Descargas':
            d.rounded_rectangle((x0 + 16, yy - 24, x0 + 300, yy + 24), radius=8, fill=(224, 236, 250))
        d.text((x0 + 50, yy), nombre, font=F_UI, fill=(40, 40, 40), anchor='lm')
    d.line((x0 + 320, y0 + 150, x0 + 320, y1 - 20), fill=(225, 230, 236), width=2)
    # Lista de archivos
    cx = x0 + 350
    for texto, dx in (('Nombre', 0), ('Fecha de modificación', 560), ('Tipo', 900), ('Tamaño', 1170)):
        d.text((cx + dx + 20, y0 + 180), texto, font=F_UI, fill=(90, 90, 90), anchor='lm')
    d.line((cx, y0 + 210, x1 - 30, y0 + 210), fill=(225, 230, 236), width=2)
    fila = (cx, y0 + 230, x1 - 30, y0 + 300)
    if seleccionado:
        d.rounded_rectangle(fila, radius=6, fill=(204, 228, 247), outline=(153, 201, 239), width=2)
    icono_ino(d, cx + 20, y0 + 238, 44)
    d.text((cx + 84, y0 + 265), archivo, font=F_UI_B, fill=(20, 20, 20), anchor='lm')
    d.text((cx + 580, y0 + 265), 'hoy', font=F_UI, fill=(90, 90, 90), anchor='lm')
    d.text((cx + 920, y0 + 265), 'Archivo INO', font=F_UI, fill=(90, 90, 90), anchor='lm')
    d.text((cx + 1190, y0 + 265), '2 KB', font=F_UI, fill=(90, 90, 90), anchor='lm')
    return im, ((fila[0] + 300, (fila[1] + fila[3]) / 2))


def escena_abrir(textos, color, parte, archivo='dispensador_final.ino', captura='IMAGEN 9.1A.png'):
    """Paso 3: doble clic en el archivo que les dio el docente; Arduino IDE pregunta si crea la carpeta: Aceptar."""
    tiempos, dur = textos_con_tiempos(textos, inicio=0.6)
    t_doble = 2.6                         # doble clic
    t_dialogo = tiempos[1][0] if len(tiempos) > 1 else 6
    dur = max(dur, t_dialogo + 5)
    ide = Image.open(os.path.join(IMG, captura)).convert('RGB')
    ide = vista_de(ide, (0, 0, ide.width, ide.width * AREA[3] / AREA[2]), FONDO)
    ide = Image.blend(ide, Image.new('RGB', ide.size, (40, 40, 40)), 0.35)
    exp_normal, destino = ventana_explorador(False, archivo)
    exp_sel, _ = ventana_explorador(True, archivo)
    mensaje = (f'El archivo "{archivo}" tiene que estar dentro de una carpeta de bocetos llamada '
               f'"{archivo[:-4]}".\n¿Crear esta carpeta, mover el archivo y continuar?')

    def cuadro(t):
        lienzo = Image.new('RGB', (W, H), (255, 255, 255))
        if t < t_dialogo - 0.6:
            lienzo.paste(exp_sel if t > t_doble else exp_normal, (0, 0))
            d = ImageDraw.Draw(lienzo, 'RGBA')
            s = suave((t - 0.8) / 1.5)
            px = 1500 + (destino[0] - 1500) * s
            py = 700 + (destino[1] - 700) * s
            if t > t_doble:
                clic(d, destino[0], destino[1], (t - t_doble) / 0.8)
            cursor(d, px, py)
        else:
            lienzo.paste(ide, (0, 0))
            d = ImageDraw.Draw(lienzo, 'RGBA')
            a = suave((t - t_dialogo + 0.6) / 0.4)
            bx0, by0, bx1, by1 = 460, 220, W - 460, 640
            d.rounded_rectangle((bx0 + 10, by0 + 14, bx1 + 10, by1 + 14), radius=12, fill=(0, 0, 0, int(70 * a)))
            d.rounded_rectangle((bx0, by0, bx1, by1), radius=12, fill=(255, 255, 255, int(255 * a)), outline=(150, 160, 170, int(255 * a)), width=2)
            if a > 0.5:
                d.text((bx0 + 30, by0 + 36), 'Moviendo', font=F_UI, fill=(30, 30, 30), anchor='lm')
                d.ellipse((bx0 + 40, by0 + 100, bx0 + 104, by0 + 164), fill=(37, 99, 235))
                d.text((bx0 + 72, by0 + 132), '?', font=fuente('segoeuib.ttf', 46), fill=(255, 255, 255), anchor='mm')
                for i, l in enumerate(envolver(mensaje, F_UI, bx1 - bx0 - 190)):
                    d.text((bx0 + 140, by0 + 110 + i * 42), l, font=F_UI, fill=(30, 30, 30), anchor='lm')
                d.rectangle((bx0 + 2, by1 - 100, bx1 - 2, by1 - 2), fill=(243, 246, 250))
                botones = {'Aceptar': (bx1 - 420, by1 - 76, bx1 - 230, by1 - 24), 'Cancelar': (bx1 - 210, by1 - 76, bx1 - 30, by1 - 24)}
                for nombre, b in botones.items():
                    principal = nombre == 'Aceptar'
                    d.rounded_rectangle(b, radius=8, fill=(0, 95, 184) if principal else (255, 255, 255), outline=(0, 95, 184) if principal else (170, 180, 190), width=2)
                    d.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), nombre, font=F_UI_B if principal else F_UI,
                           fill=(255, 255, 255) if principal else (30, 30, 30), anchor='mm')
                b = botones['Aceptar']
                bx, by = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                s = suave((t - t_dialogo - 1.0) / 1.2)
                px, py = 1300 + (bx - 1300) * s, 820 + (by - 820) * s
                t_acepta = t_dialogo + 2.6
                if t > t_acepta:
                    clic(d, bx, by, (t - t_acepta) / 0.8)
                cursor(d, px, py)
        etiqueta_parte(lienzo, color, parte)
        pill, texto, al = texto_en(tiempos, t)
        banda_texto(lienzo, color, pill, texto, al)
        return lienzo
    return dur, cuadro


# ---------------- guiones ----------------
def parte1():
    c, p = COLORES[1], 'Parte 1 · Armamos el dispensador'
    return 'Dispensador - Parte 1 - Armamos el dispensador', [
        escena_logo(c),
        escena_tarjeta('Dispensador de comida', 'Parte 1 · Armamos el dispensador', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['Piezas impresas: torre, compuerta y embudo', 'Una botella pequeña, sin tapa',
                                     'Servo SG90 con sus brazos y su tornillo pequeño',
                                     'Arduino UNO, protoboard y 3 cables macho–macho',
                                     'Una base de cartón grueso o tabla y silicona caliente',
                                     'Destornillador pequeño, lija y un plato'], c, p),
        escena_3d('piezas', [('Paso 1', 'Revisen las piezas: quiten los restos de plástico, lijen lo que raspe y prueben que encajen, sin pegar nada.')], c, p),
        escena_3d('base', [('Paso 2', 'Peguen el pie de la torre sobre la base (cartón grueso o tabla) con unas gotas de silicona caliente, con ayuda del docente.')], c, p),
        escena_3d('componentes', [('Paso 2', 'Pongan el Arduino y la protoboard al lado de la torre, en el frente, donde se vean el botón y el LED.')], c, p),
        escena_tarjeta('Paso 3 · El servo en 0°', 'Antes de montar la compuerta, el servo debe quedar en 0°: la compuerta cerrada.', c, p),
        escena_3d('servo_cero', [('Paso 3', 'Con el USB desconectado, conecten solo el servo con 3 cables macho–macho en su conector.'),
                                 ('Paso 3', 'Naranja → D9, rojo → 5V y café → GND del Arduino.', 3.4),
                                 ('Paso 3', 'Conecten el USB del Arduino a la computadora.', 5.9)], c, p),
        escena_codigo([('Paso 3', 'Abran Arduino IDE y escriban este programa corto: deja el servo en 0°.'),
                       ('Paso 3', 'Escríbanlo igual, con sus puntos y comas, paréntesis y llaves.')], c, p),
        escena_imagen('IMAGEN 9.2A.png', [('Paso 3', 'Elijan la placa Arduino UNO y su puerto COM, y toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_imagen('IMAGEN 9.4A.png', [('Paso 3', 'Toquen Subir (la flecha) y esperen a que termine. El servo gira a 0°.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_tarjeta('Paso 3', 'Cuando el servo se quede quieto en 0°, desconecten el USB y los 3 cables. Desde aquí, no giren el eje con la mano.', c, p),
        escena_3d('servo', [('Paso 4', 'Metan el servo desde arriba en el hueco de la repisa, con el eje hacia arriba, y bájenlo hasta que cuelgue de sus pestañas.'),
                            ('Paso 4', 'Los cables del servo bajan y pasan por detrás de la torre.', 7.7)], c, p),
        escena_3d('embudo', [('Paso 5', 'Pongan el embudo en el agujero de arriba, apoyado con su tapa.')], c, p),
        escena_3d('brazo', [('Paso 6', 'La compuerta va boca abajo. Metan el brazo de un solo lado (el más largo) en el hueco del encastre.')], c, p),
        escena_3d('pegar', [('Paso 7', 'Para que quede firme, volteen la compuerta y peguen el brazo con una gota de silicona a cada lado.'),
                            ('Paso 7', 'Nunca en el centro del brazo: ahí entra el eje del servo. Esperen a que se enfríe.', 4.2)], c, p),
        escena_3d('compuerta', [('Paso 8', 'Encajen el centro del brazo en el eje del servo, con la paleta debajo de la salida del embudo, tapándola.')], c, p),
        escena_3d('tornillo', [('Paso 9', 'Pongan el tornillo pequeño por el agujerito de la paleta, con el destornillador.')], c, p),
        escena_3d('botella', [('Paso 10', 'La botella va boca abajo, sin tapa, en el cuello del embudo. La parte cortada queda arriba: por ahí se rellena.')], c, p),
        escena_3d('plato', [('Paso 11', 'Pongan el plato sobre el pie de la torre, debajo de la salida.')], c, p),
        escena_3d('armado', [('¡Listo!', 'Revisen: con el servo en 0°, la compuerta tapa toda la salida y no roza con el embudo.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
    ]


def parte2():
    c, p = COLORES[2], 'Parte 2 · Conectamos el circuito'
    return 'Dispensador - Parte 2 - Conectamos el circuito', [
        escena_logo(c),
        escena_tarjeta('Dispensador de comida', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['El dispensador armado (Parte 1)', 'Arduino UNO y protoboard en la base',
                                     'Botón, LED, resistencia de 220 Ω y buzzer', 'Cables macho–macho'], c, p),
        escena_3d('circuito', [('Así queda', 'Este es el circuito terminado. Lo vamos a armar paso a paso.'),
                               ('Así queda', 'El LED, el buzzer y el botón van en la protoboard, al frente.', 5.0)], c, p),
        escena_tarjeta('Regla de oro', 'El Arduino se queda desconectado del USB. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_tarjeta('Cómo leer los dibujos', 'Lo nuevo de cada paso se marca con un círculo amarillo y una flecha; lo que ya conectaron se ve gris claro.\nE13 es la letra E en el número 13 de la protoboard. D4 es el pin 4 del Arduino.', c, p),
        escena_circuito(1, [('Paso 1', 'Un cable rojo del 5V del Arduino a la fila + de abajo.'),
                            ('Paso 1', 'Uno negro del GND del Arduino a la fila − de abajo.'),
                            ('Paso 1', 'Un cable rojo de la fila + de abajo a la fila + de arriba, en el extremo derecho de la protoboard.'),
                            ('Paso 1', 'Y uno negro de la fila − de abajo a la fila − de arriba.')], c, p,
                        revisa=('Revisa', 'El rojo siempre en una fila +, el negro en una fila −.')),
        escena_circuito(2, [('Paso 2', 'Doblen un poco las patas del LED. La pata corta va a la fila − de arriba y la pata larga a A9.'),
                            ('Paso 2', 'La resistencia de 220 Ω va de C9 a C13: una pata en cada uno.'),
                            ('Paso 2', 'Un cable de E13 al pin D4 del Arduino.', 'invertir')], c, p,
                        revisa=('Revisa', 'La resistencia debe quedar en la misma fila que la pata larga del LED.')),
        escena_circuito(3, [('Paso 3', 'Claven el buzzer con la pata + en C2 y la − en C5. La + está marcada con + o es la más larga.'),
                            ('Paso 3', 'Un cable de E2 al pin D5.', 'invertir'),
                            ('Paso 3', 'Un cable de A5 a la fila − de arriba.')], c, p),
        escena_circuito(4, [('Paso 4', 'Claven el botón con sus 4 patas en A17, D17, A19 y D19.'),
                            ('Paso 4', 'Un cable de E17 al pin D2.', 'invertir'),
                            ('Paso 4', 'Un cable de E19 a la fila − de abajo: es la pata en diagonal a la del pin.')], c, p),
        escena_circuito(5, [('Paso 5', 'El cable del servo baja por detrás de la torre. Metan tres cables macho–macho en su conector.'),
                            ('Paso 5', 'Naranja → D9.'),
                            ('Paso 5', 'Rojo → fila + de abajo.'),
                            ('Paso 5', 'Café → fila − de abajo.')], c, p),
        escena_imagen('completo.png', [('Revisen', 'Sigan cada cable con el dedo: servo en D9, botón en D2, LED con su resistencia en D4 y buzzer en D5.'),
                                       ('Revisen', 'Ningún cable rojo toca una fila − ni un cable negro una fila +.')],
                      c, p, base=(0.5, 0.5, 0.95), carpeta=os.path.join(DATOS, 'capas')),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
    ]


def parte3():
    c, p = COLORES[3], 'Parte 3 · Subimos el programa y probamos'
    return 'Dispensador - Parte 3 - Subimos el programa y probamos', [
        escena_logo(c),
        escena_tarjeta('Dispensador de comida', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
        escena_imagen('IMAGEN 9.1A.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                          ('Arduino IDE', 'Verificar revisa que el programa no tenga errores. Subir lo pasa al Arduino por el cable USB.')],
                      c, p, zoom=(0.3, 0.22, 0.68), zoom_en=4.2, fondo=FONDO),
        escena_tarjeta('Paso 1', 'Revisen que el circuito esté completo. Conecten el USB del Arduino a la computadora: se enciende la luz ON.', c, p),
        escena_imagen('IMAGEN 9.2A.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                          ('Paso 2', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM. Toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_abrir([('Paso 3', 'Descarguen el archivo dispensador_final.ino desde Descargas de la plataforma. Búsquenlo en su carpeta Descargas y denle doble clic.'),
                      ('Paso 3', 'Arduino IDE pregunta si crea una carpeta para el programa: toquen Aceptar.')], c, p),
        escena_imagen('IMAGEN 9.3A.png', [('Paso 3', 'Se abre el programa. Si no se abre con doble clic, abran Arduino IDE y usen Archivo → Abrir.'),
                                          ('Paso 3', 'Toquen Verificar (el botón de la palomita) y esperen el aviso Compilación completada.')],
                      c, p, zoom=(0.6, 0.8, 0.8), zoom_en=5.2, fondo=FONDO),
        escena_imagen('IMAGEN 9.4A.png', [('Paso 4', 'Toquen Subir (la flecha, al lado de Verificar) y esperen a que termine, sin letras rojas.'),
                                          ('Paso 4', 'Mientras sube, parpadean las luces TX y RX del Arduino. La compuerta queda cerrada.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_3d('probar', [('Paso 5', 'Presionen el botón una vez: suena el aviso, se enciende el LED y la compuerta se abre un momento.'),
                             ('Paso 5', 'Otra vez, de cerca: la comida cae al plato mientras la compuerta está abierta.', 3.3),
                             ('Revisen', 'La compuerta debe destapar la salida sin chocar con la torre y después volver a taparla.', 6.8)], c, p),
        escena_tarjeta('Paso 6', 'Sin tocar nada, esperen: el dispensador sirve solo al pasar el intervalo, cada minuto.', c, p),
        escena_3d('final', [('¡Listo!', 'El dispensador de comida funciona: con el botón y solo, cada cierto tiempo.')], c, p),
        escena_tarjeta('Si algo falla', 'Si la compuerta no tapa la salida en 0°: desconecten el USB, saquen el brazo del eje, gírenlo un poquito y vuelvan a encajarlo.\nSi algo no funciona, revisen el cable de ese componente con el diagrama. Desconecten el USB antes de cambiar un cable.', c, p),
        escena_tarjeta('¡Listo!', 'El dispensador de comida funciona', c, p, dur=4, grande=True),
    ]


# ---------------- guiones del dispensador doble (guías 7, 8 y 9 doble práctica) ----------------
def parte1_doble():
    c, p = COLORES[1], 'Parte 1 · Armamos el dispensador doble'
    return 'Dispensador doble - Parte 1 - Armamos el dispensador', [
        escena_logo(c),
        escena_tarjeta('Dispensador doble', 'Parte 1 · Armamos el dispensador: cereal y líquido', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['Piezas impresas: torre del cereal, compuerta, embudo y torre del líquido',
                                     'Una botella pequeña, sin tapa', 'Servo SG90 con sus brazos y su tornillo pequeño',
                                     'Mini bomba de agua de 5 V con su manguera',
                                     'Arduino UNO, protoboard y 3 cables macho–macho',
                                     'Recipiente, agua, vaso, plato y una bandeja o trapo',
                                     'Base de cartón grueso o tabla y silicona caliente'], c, p),
        escena_tarjeta('Seguridad', 'El líquido y la electrónica no se llevan bien. El Arduino, la protoboard y el relé van del lado del cereal, lejos del líquido.', c, p),
        escena_3d('piezas', [('Paso 1', 'Revisen las piezas: quiten los restos de plástico, lijen lo que raspe y prueben que encajen, sin pegar nada.')], c, p),
        escena_3d('base', [('Paso 2', 'Peguen el pie de la torre del cereal sobre la base (cartón grueso o tabla) con unas gotas de silicona caliente, con ayuda del docente.')], c, p),
        escena_3d('componentes', [('Paso 2', 'Pongan el Arduino y la protoboard al lado de la torre del cereal, lejos de donde irá el líquido.')], c, p),
        escena_tarjeta('Paso 3 · El servo en 0°', 'Antes de montar la compuerta, el servo debe quedar en 0°: la compuerta cerrada.', c, p),
        escena_3d('servo_cero', [('Paso 3', 'Con el USB desconectado, conecten solo el servo con 3 cables macho–macho en su conector.'),
                                 ('Paso 3', 'Naranja → D9, rojo → 5V y café → GND del Arduino.', 3.4),
                                 ('Paso 3', 'Conecten el USB del Arduino a la computadora.', 5.9)], c, p),
        escena_codigo([('Paso 3', 'Abran Arduino IDE y escriban este programa corto: deja el servo en 0°.'),
                       ('Paso 3', 'Escríbanlo igual, con sus puntos y comas, paréntesis y llaves.')], c, p),
        escena_imagen('IMAGEN 9.2AD.png', [('Paso 3', 'Elijan la placa Arduino UNO y su puerto COM, y toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_imagen('IMAGEN 9.4AD.png', [('Paso 3', 'Toquen Subir (la flecha) y esperen a que termine. El servo gira a 0°.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_tarjeta('Paso 3', 'Cuando el servo se quede quieto en 0°, desconecten el USB y los 3 cables. Desde aquí, no giren el eje con la mano.', c, p),
        escena_3d('servo', [('Paso 4', 'Metan el servo desde arriba en el hueco de la repisa de en medio, con el eje hacia arriba y del lado que queda debajo del embudo.'),
                            ('Paso 4', 'Bájenlo hasta que cuelgue de sus pestañas. Sus cables bajan por detrás de la torre.', 7.7)], c, p),
        escena_3d('embudo', [('Paso 5', 'Pongan el embudo en el agujero de arriba, apoyado con su tapa.')], c, p),
        escena_3d('brazo', [('Paso 6', 'La compuerta va boca abajo. Metan el brazo de un solo lado en el hueco del encastre.')], c, p),
        escena_3d('pegar', [('Paso 7', 'Para que quede firme, volteen la compuerta y peguen el brazo con una gota de silicona a cada lado.'),
                            ('Paso 7', 'Nunca en el centro del brazo: ahí entra el eje del servo. Esperen a que se enfríe.', 4.2)], c, p),
        escena_3d('compuerta', [('Paso 8', 'Encajen el centro del brazo en el eje del servo, con la paleta tapando la salida del embudo.')], c, p),
        escena_3d('tornillo', [('Paso 9', 'Pongan el tornillo pequeño por el agujerito de la paleta, con el destornillador.')], c, p),
        escena_3d('botella', [('Paso 10', 'La botella va boca abajo, sin tapa, en el cuello del embudo. La parte cortada queda arriba: por ahí se rellena.')], c, p),
        escena_3d('liquido', [('Paso 11', 'Peguen la torre del líquido al lado de la torre del cereal, del lado contrario al Arduino.'),
                              ('Paso 11', 'Llenen el recipiente con agua hasta la mitad y metan la bomba sumergida, acostada en el fondo. Nunca la enciendan fuera del agua: se daña.', 6.0),
                              ('Paso 11', 'Pasen la manguera desde la bomba hasta el agujero del brazo y métanla a presión, apuntando al vaso.', 10.3),
                              ('Paso 11', 'Pongan el vaso en el pie de la torre del líquido y el plato en el pie de la torre del cereal.', 13.3)], c, p),
        escena_3d('armado', [('¡Listo!', 'Revisen: la bomba está sumergida, la manguera apunta al vaso y en 0° la compuerta tapa la salida del embudo.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos el circuito doble', c, p, dur=3.5, grande=True),
    ]


def parte2_doble():
    c, p = COLORES[2], 'Parte 2 · Conectamos el circuito doble'
    return 'Dispensador doble - Parte 2 - Conectamos el circuito', [
        escena_logo(c),
        escena_tarjeta('Dispensador doble', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['El dispensador doble armado (Parte 1)', 'Arduino UNO y protoboard en la base',
                                     '2 botones, LED, resistencia de 220 Ω y buzzer', 'Módulo relé de 5 V',
                                     'Fuente de 5 V y un jack hembra con tornillos',
                                     'Cables macho–macho y macho–hembra, cinta aislante y destornillador'], c, p),
        escena_3d('circuito', [('Así queda', 'Este es el circuito terminado. Lo vamos a armar paso a paso.'),
                               ('Así queda', 'El LED, el buzzer y los dos botones van en la protoboard, al frente.', 5.0),
                               ('Así queda', 'El relé y el jack van detrás del Arduino, del lado del cereal, lejos del líquido.', 8.0),
                               ('Así queda', 'Los cables de la bomba llegan hasta el recipiente, con las uniones tapadas con cinta.', 10.7)], c, p),
        escena_tarjeta('Seguridad', 'Todo el sábado, el USB queda desconectado y la fuente de 5 V desenchufada. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_tarjeta('Cómo leer los dibujos', 'Lo nuevo de cada paso se marca con un círculo amarillo y una flecha; lo que ya conectaron se ve gris claro.\nE13 es la letra E en el número 13 de la protoboard. D4 es el pin 4 del Arduino.', c, p),
        escena_circuito(1, [('Paso 1', 'Un cable rojo del 5V del Arduino a la fila + de abajo.'),
                            ('Paso 1', 'Uno negro del GND del Arduino a la fila − de abajo.'),
                            ('Paso 1', 'Un cable rojo de la fila + de abajo a la fila + de arriba, en el extremo derecho de la protoboard.'),
                            ('Paso 1', 'Y uno negro de la fila − de abajo a la fila − de arriba.')], c, p,
                        revisa=('Revisa', 'El rojo siempre en una fila +, el negro en una fila −.')),
        escena_circuito(2, [('Paso 2', 'Doblen un poco las patas del LED. La pata corta va a la fila − de arriba y la pata larga a A9.'),
                            ('Paso 2', 'La resistencia de 220 Ω va de C9 a C13.'),
                            ('Paso 2', 'Un cable de E13 al pin D4.', 'invertir')], c, p,
                        revisa=('Revisa', 'La resistencia debe quedar en la misma fila que la pata larga del LED.')),
        escena_circuito(3, [('Paso 3', 'Claven el buzzer con la pata + en C2 y la − en C5. La + está marcada con + o es la más larga.'),
                            ('Paso 3', 'Un cable de E2 al pin D5.', 'invertir'),
                            ('Paso 3', 'Y otro de A5 a la fila − de arriba.')], c, p),
        escena_tarjeta('Los botones C y L', 'Marquen cada botón con un papelito o cinta: C (cereal) y L (líquido).', c, p),
        escena_circuito(4, [('Paso 4', 'El botón del cereal (C) va con sus patas en A20, D20, A22 y D22.'),
                            ('Paso 4', 'Un cable de E20 al pin D2.', 'invertir'),
                            ('Paso 4', 'Un cable de E22 a la fila − de abajo: la pata en diagonal.')], c, p),
        escena_circuito(5, [('Paso 5', 'El botón del líquido (L) va con sus patas en A15, D15, A17 y D17.'),
                            ('Paso 5', 'Un cable de E15 al pin D3.', 'invertir'),
                            ('Paso 5', 'Un cable de E17 a la fila − de abajo.')], c, p),
        escena_circuito(6, [('Paso 6', 'El cable del servo baja por detrás de la torre. Metan tres cables macho–macho en su conector.'),
                            ('Paso 6', 'Naranja → D9.'),
                            ('Paso 6', 'Rojo → fila + de abajo.'),
                            ('Paso 6', 'Café → fila − de abajo.')], c, p),
        escena_circuito(7, [('Paso 7', 'El relé es un módulo: tres pines (VCC, GND e IN) y tres tornillos (COM, NO y NC). Busquen los nombres impresos en su módulo.'),
                            ('Paso 7', 'Con cables macho–hembra (la punta hembra en el pin del módulo): IN → D8.'),
                            ('Paso 7', 'GND → fila − de arriba.'),
                            ('Paso 7', 'VCC → fila + de arriba.')], c, p),
        escena_circuito(8, [('Paso 8', 'La fuente de 5 V va en el jack hembra, de tornillos + y −. Para atornillar: aflojen, metan la punta pelada del cable y aprieten.'),
                            ('Paso 8', 'Un cable del tornillo + del jack al tornillo COM del relé.'),
                            ('Paso 8', 'Un cable del tornillo NO del relé al cable rojo de la bomba.'),
                            ('Paso 8', 'El cable negro de la bomba al tornillo − del jack. Tuerzan las uniones y tápenlas con cinta aislante.', 'invertir')], c, p,
                        revisa=('Revisa', 'NC no se usa. Pongan el plug de la fuente en el jack, sin enchufarla a la pared.')),
        escena_imagen('completo.png', [('Revisen', 'Sigan cada cable con el dedo: servo en D9, botón C en D2, botón L en D3, LED en D4, buzzer en D5 y relé en D8.'),
                                       ('Revisen', 'El relé está lejos del líquido, los tornillos apretados y la fuente desenchufada.')],
                      c, p, base=(0.5, 0.5, 0.95), carpeta=os.path.join(DATOS, 'capas')),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
    ]


def parte3_doble():
    c, p = COLORES[3], 'Parte 3 · Subimos el programa y probamos'
    return 'Dispensador doble - Parte 3 - Subimos el programa y probamos', [
        escena_logo(c),
        escena_tarjeta('Dispensador doble', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
        escena_imagen('IMAGEN 9.1AD.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                           ('Arduino IDE', 'Verificar revisa que el programa no tenga errores. Subir lo pasa al Arduino por el cable USB.')],
                      c, p, zoom=(0.3, 0.22, 0.68), zoom_en=4.2, fondo=FONDO),
        escena_tarjeta('Paso 1', 'Revisen que el circuito esté completo y la fuente desenchufada. Conecten el USB del Arduino a la computadora: se enciende la luz ON.', c, p),
        escena_imagen('IMAGEN 9.2AD.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                           ('Paso 2', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM. Toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_abrir([('Paso 3', 'Descarguen el archivo dispensador_doble_final.ino desde Descargas de la plataforma. Búsquenlo en su carpeta Descargas y denle doble clic.'),
                      ('Paso 3', 'Arduino IDE pregunta si crea una carpeta para el programa: toquen Aceptar.')], c, p,
                     archivo='dispensador_doble_final.ino', captura='IMAGEN 9.1AD.png'),
        escena_imagen('IMAGEN 9.3AD.png', [('Paso 3', 'Se abre el programa. Si no se abre con doble clic, abran Arduino IDE y usen Archivo → Abrir.'),
                                           ('Paso 3', 'Toquen Verificar (el botón de la palomita) y esperen el aviso Compilación completada.')],
                      c, p, zoom=(0.6, 0.8, 0.8), zoom_en=5.2, fondo=FONDO),
        escena_imagen('IMAGEN 9.4AD.png', [('Paso 4', 'Toquen Subir (la flecha, al lado de Verificar) y esperen a que termine, sin letras rojas.'),
                                           ('Paso 4', 'Mientras sube, parpadean las luces TX y RX del Arduino.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_tarjeta('Paso 5 · Seguridad', 'El tomacorriente y el cargador van lejos del agua. Revisen que la bomba esté sumergida y enchufen la fuente de 5 V.', c, p),
        escena_3d('probar', [('Paso 5', 'Presionen el botón C: suena el aviso, se enciende el LED y la compuerta se abre y se cierra.'),
                             ('Paso 5', 'Presionen el botón L: suena un aviso más grave, se enciende el LED y la bomba echa agua al vaso.', 3.7),
                             ('Revisen', 'La compuerta destapa la salida sin chocar y vuelve a taparla. El agua cae en el vaso.', 8.9)], c, p),
        escena_tarjeta('Si la bomba se enciende sola', 'Si la bomba se enciende sin presionar nada, desenchufen la fuente y avisen al docente: algunos relés funcionan «al revés».', c, p),
        escena_tarjeta('Paso 6', 'Sin tocar nada, esperen: al pasar el intervalo, cada minuto, el dispensador sirve solo cereal y después líquido.', c, p),
        escena_3d('final', [('¡Listo!', 'El dispensador doble funciona: cereal y líquido, con sus botones y solo, cada cierto tiempo.')], c, p),
        escena_tarjeta('Si algo falla', 'Si la compuerta no tapa la salida en 0°: desenchufen la fuente, desconecten el USB, saquen el brazo del eje, gírenlo un poquito y vuelvan a encajarlo.\nSi algo no funciona, revisen el cable de ese componente con el diagrama. Desenchufen la fuente y desconecten el USB antes de cambiar un cable.', c, p),
        escena_tarjeta('Antes de irse', 'Desenchufen la fuente, vacíen el vaso y dejen el dispensador armado.', c, p),
        escena_tarjeta('¡Listo!', 'El dispensador doble funciona', c, p, dur=4, grande=True),
    ]


# ---------------- guiones de la banda clasificadora (guías 7, 8 y 9 prácticas) ----------------
CODIGO_SERVO_90 = ['#include <Servo.h>', 'Servo desviador;', '', 'void setup() {', '  desviador.attach(6);',
                   '  desviador.write(90);   // contenedor del medio', '}', '', 'void loop() {', '}']
CODIGO_LED = ['void setup() {', '  pinMode(9, OUTPUT);', '}', '', 'void loop() {', '  int vel = analogRead(A0) / 4;   // perilla: 0 a 255',
              '  analogWrite(9, vel);', '}']
CODIGO_COLOR = ['#include <Wire.h>', '#include <Adafruit_TCS34725.h>',
                'Adafruit_TCS34725 color(TCS34725_INTEGRATIONTIME_50MS, TCS34725_GAIN_4X);', '', 'void setup() {',
                '  Serial.begin(9600);', '  if (!color.begin()) Serial.println("Sensor no encontrado");', '}', '', 'void loop() {',
                '  uint16_t r, g, b, c;', '  color.getRawData(&r, &g, &b, &c);', '  Serial.print("R:"); Serial.print(r);',
                '  Serial.print(" G:"); Serial.print(g);', '  Serial.print(" B:"); Serial.print(b);',
                '  Serial.print(" C:"); Serial.println(c);', '  delay(300);', '}']


def parte1_banda():
    c, p = COLORES[1], 'Parte 1 · Armamos la banda'
    return 'Banda clasificadora - Parte 1 - Armamos la banda', [
        escena_logo(c),
        escena_tarjeta('Banda clasificadora', 'Parte 1 · Armamos la banda', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['Piezas impresas: rodillos, soportes, túnel, puente y canaleta',
                                     'Base de MDF o cartón grueso de unos 60 × 22 cm',
                                     'Banda de 6 cm de ancho cerrada en lazo (unos 90 cm)',
                                     '3 palitos de pincho, regla, lápiz y silicona caliente',
                                     'Motor TT con 2 tornillos M3 y sus tuercas',
                                     'Servo, sensor IR, TCS34725 y 3 contenedores',
                                     'Arduino del clasificador y 3 cables macho–macho'], c, p),
        escena_3d('piezas', [('Revisar', 'Estas son las piezas impresas. Antes de armar, prueben cada cosa sin pegar nada.')], c, p, 0, 4.7),
        escena_3d('piezas', [('Revisar', 'El rodillo del motor entra en el eje del TT sin patinar, y el palito entra apretado en el soporte. Si algo no entra, avisen al docente.')], c, p, 4.7),
        escena_3d('linea', [('Línea central', 'Con regla y lápiz, tracen una línea a lo largo de la base, por el centro.')], c, p, 0, 5.3),
        escena_3d('linea', [('Línea central', 'Marquen el inicio a 7 cm de un extremo y el final a 40 cm del inicio.')], c, p, 5.3),
        escena_3d('rodillo_libre', [('Rodillo libre', 'En el inicio, pasen un palito por un soporte, por el rodillo libre y por el otro soporte.')], c, p, 0, 6),
        escena_3d('rodillo_libre', [('Rodillo libre', 'Las caras de adentro de los soportes quedan a 72 mm, una a cada lado de la línea.')], c, p, 6, 7.7),
        escena_3d('rodillo_libre', [('Rodillo libre', 'Corten lo que sobre del palito y pongan una gota de silicona donde entra en cada soporte.')], c, p, 7.7),
        escena_3d('motor', [('Motor', 'Atornillen el motor a su soporte: los tornillos pasan por la ranura y por los dos agujeros del motor, con las tuercas del otro lado.')], c, p, 0, 5),
        escena_3d('motor', [('Motor', 'El soporte va en el final, con el motor por dentro. El cuerpo del motor va hacia el inicio: si no, choca con la pata del puente.')], c, p, 5, 7.7),
        escena_3d('motor', [('Motor', 'Metan el rodillo del motor en el eje del TT, por el lado del hueco plano. En la otra punta, un palito que entra en el tercer soporte.')], c, p, 7.7, 10.3),
        escena_3d('motor', [('Motor', 'Para que el rodillo quede centrado: la cara del soporte del motor queda a 5,5 cm de la línea y la del tercer soporte, a 3,6 cm del otro lado.')], c, p, 10.3),
        escena_3d('banda', [('Banda', 'Pongan el lazo de la banda alrededor de los dos rodillos antes de fijar el final. Corran el motor con su rodillo hasta que la banda quede tensa.')], c, p, 0, 4.7),
        escena_3d('banda', [('Banda', 'Fijen los soportes del final con tornillos o silicona. Los dos rodillos deben quedar paralelos y a la misma altura: mídanlo con la regla.')], c, p, 4.7),
        escena_3d('revisa', [('Revisa', 'Giren el rodillo libre con la mano: la banda avanza sin patinar ni irse hacia un lado.')], c, p),
        escena_3d('tunel', [('Túnel', 'El túnel va sobre la banda, con su centro a 31 cm del rodillo libre. La pared con la ventana del IR va del lado del motor.')], c, p, 0, 3.3),
        escena_3d('tunel', [('Sensor IR', 'El sensor IR va pegado por fuera de esa pared, con sus dos LEDs mirando por la ventana.')], c, p, 3.3, 6.7),
        escena_3d('tunel', [('Sensor de color', 'El TCS34725 va sobre el techo, con el sensor y su LED mirando hacia abajo por la ventana. Péguenlo por las esquinas de su placa.')], c, p, 6.7, 10),
        escena_3d('tunel', [('Túnel', 'Los dos sensores se conectan en la Parte 2.')], c, p, 10),
        escena_3d('puente', [('Puente', 'El puente de salida va justo después del rodillo del motor, con las patas del lado de la banda.')], c, p, 0, 3.7),
        escena_3d('puente', [('Puente', 'La placa del puente queda a 3 mm del final de la banda.')], c, p, 3.7),
        escena_3d('servo', [('Servo', 'Metan el servo en su soporte, parado y con el eje hacia arriba.')], c, p, 0, 3.5),
        escena_3d('servo', [('Servo', 'El eje queda justo debajo del centro del agujero del puente.')], c, p, 3.5, 6),
        escena_3d('servo', [('Servo', 'Peguen el soporte del servo a la base.')], c, p, 6),
        escena_tarjeta('La canaleta en 90°', 'Antes de pegar la canaleta, el servo debe estar en 90°: la posición del contenedor del medio.', c, p),
        escena_3d('servo_90', [('Servo en 90°', 'Con el Arduino desconectado, conecten el servo directo al Arduino del clasificador: café → GND, rojo → 5V y naranja → pin 6.'),
                               ('Servo en 90°', 'Conecten el USB del Arduino a la computadora.', 5.0)], c, p, 0, 5.3),
        escena_codigo([('Servo en 90°', 'Abran Arduino IDE y escriban este programa corto: deja el servo en 90°.'),
                       ('Servo en 90°', 'Escríbanlo igual, con sus puntos y comas, paréntesis y llaves.')], c, p,
                      codigo=CODIGO_SERVO_90, archivo='servo_90.ino'),
        escena_imagen('IMAGEN 9.2A.png', [('Servo en 90°', 'Elijan la placa Arduino UNO y su puerto COM, y toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_imagen('IMAGEN 9.4A.png', [('Servo en 90°', 'Toquen Subir (la flecha) y esperen a que termine.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_3d('servo_90', [('Servo en 90°', 'El servo gira un poquito y se queda quieto en 90°. No giren el eje con la mano.')], c, p, 5.3),
        escena_3d('canaleta', [('Canaleta', 'Pongan el brazo del servo en el eje y unas gotas de silicona encima.')], c, p, 0, 4),
        escena_3d('canaleta', [('Canaleta', 'Peguen la canaleta sobre el brazo: el lado alto sobre el eje y la rampa apuntando hacia adelante, siguiendo la banda.')], c, p, 4),
        escena_3d('contenedores', [('Contenedores', 'Pongan el contenedor del medio adelante, bajo la punta de la canaleta.')], c, p, 0, 4),
        escena_3d('contenedores', [('Contenedores', 'Giren la canaleta con la mano a un lado (30°) y pongan otro contenedor bajo la punta.')], c, p, 4, 9.3),
        escena_3d('contenedores', [('Contenedores', 'Y al otro lado (150°), el tercero.')], c, p, 9.3),
        escena_tarjeta('Para terminar', 'Desconecten el USB y los tres cables del servo: el servo se conecta en la Parte 2.\nDesde ahora, no giren el eje del servo con la mano.', c, p),
        escena_3d('final1', [('¡Listo!', 'La banda está armada y tensa, con el túnel, los dos sensores, el puente, el servo y la canaleta en su lugar.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos los circuitos', c, p, dur=3.5, grande=True),
    ]


def parte2_banda():
    c, p = COLORES[2], 'Parte 2 · Conectamos los circuitos'
    B, Cl = 'banda', 'clasificador'
    return 'Banda clasificadora - Parte 2 - Conectamos los circuitos', [
        escena_logo(c),
        escena_tarjeta('Banda clasificadora', 'Parte 2 · Conectamos los circuitos', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['La banda armada (Parte 1)', '2 Arduino UNO y 2 protoboards',
                                     'TIP41C, 2 resistencias de 220 Ω, una de 10 kΩ, LED y perilla',
                                     'Pantalla LCD I2C y un botón (el botón de paro)',
                                     'Fuente de 5 V y 2 A, y un jack hembra con tornillos',
                                     'Cables macho–macho y macho–hembra, y un destornillador'], c, p),
        escena_tarjeta('Regla de oro', 'Todo el tiempo, los USB desconectados y la fuente desenchufada. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_3d('nodos', [('Dos nodos', 'Hoy trabajamos con dos Arduino: el de la banda (B) y el clasificador (C). Pónganles etiqueta, y también a sus protoboards.')], c, p, 0, 4.7),
        escena_3d('nodos', [('Sobre la base', 'El nodo banda va del lado del motor, con el jack de la fuente. El nodo clasificador y la pantalla, del otro lado.')], c, p, 4.7),
        escena_tarjeta('Cómo leer los dibujos', 'Lo nuevo de cada paso se marca con un círculo amarillo y una flecha; lo que ya conectaron se ve gris claro.\nE3 es la letra E en el número 3. D9 es el pin 9 del Arduino y A0, el pin A0. Fila − es cualquier agujero de una fila −.', c, p),
        escena_tarjeta('Las filas del nodo banda', 'Las filas + y − de arriba llevan la fuente de 5 V; las de abajo, el 5V y el GND del Arduino. Un cable une las dos filas −: el GND común.\nNunca se unen las dos filas +.', c, p),
        escena_circuito(1, [('Paso 1', 'Un cable negro del GND del Arduino B a la fila − de abajo.'),
                            ('Paso 1', 'Y uno rojo del 5V a la fila + de abajo.')], c, p, carpeta=B),
        escena_circuito(2, [('Paso 2', 'La fuente se enchufa en el jack hembra, que tiene dos tornillos marcados + y −.'),
                            ('Paso 2', 'Un cable del tornillo − del jack a la fila − de arriba.'),
                            ('Paso 2', 'Un cable del tornillo + del jack a la fila + de arriba.')], c, p, carpeta=B),
        escena_3d('jack', [('Paso 2', 'Para meter un cable en un tornillo: aflójenlo con el destornillador, metan la punta pelada del cable y aprieten.')], c, p, 0, 4.7),
        escena_3d('jack', [('Paso 2', 'El plug de la fuente entra en el jack. El cargador sigue desenchufado.')], c, p, 4.7),
        escena_circuito(3, [('Paso 3', 'GND común: nunca unan las dos filas +.'),
                            ('Paso 3', 'Un cable de la fila − de arriba a la fila − de abajo.')], c, p, carpeta=B),
        escena_circuito(4, [('Paso 4', 'El TIP41C con las letras hacia ustedes: base en A7, colector en A8 y emisor en A9, cada pata en un número distinto.')], c, p, carpeta=B),
        escena_circuito(5, [('Paso 5', 'Una resistencia de 220 Ω de C3 a C7 (el número de la base).'),
                            ('Paso 5', 'Un cable de D9 a E3.')], c, p, carpeta=B),
        escena_circuito(6, [('Paso 6', 'Una resistencia de 10 kΩ de D7 (la base) a D11.'),
                            ('Paso 6', 'Un cable de A11 a la fila − de arriba: así la base queda unida a GND por la 10 kΩ.'),
                            ('Paso 6', 'Un cable de E9 (el emisor) a la fila − de abajo.')], c, p, carpeta=B),
        escena_circuito(7, [('Paso 7', 'El LED con la pata corta en A15 y la larga en A16, y una resistencia de 220 Ω de D16 a D20.'),
                            ('Paso 7', 'Un cable de B8 (el colector) a B15.'),
                            ('Paso 7', 'Un cable de A20 a la fila + de arriba: los +5 V de la fuente.')], c, p, carpeta=B,
                        revisa=('Revisa', 'El emisor va a GND y el colector al LED. Colector y emisor invertidos es uno de los errores más comunes.')),
        escena_circuito(8, [('Paso 8', 'La perilla en la mitad de abajo, con las patas en F22, F24 y F26.'),
                            ('Paso 8', 'J22 a la fila + de abajo.'),
                            ('Paso 8', 'J26 a la fila − de abajo.'),
                            ('Paso 8', 'J24 a A0.')], c, p, carpeta=B),
        escena_circuito(9, [('Paso 9', 'El sensor IR, con cables macho–hembra.'),
                            ('Paso 9', 'OUT → D2.'),
                            ('Paso 9', 'GND → fila − de arriba.'),
                            ('Paso 9', 'VCC → fila + de arriba.')], c, p, carpeta=B),
        escena_3d('ir', [('Paso 9', 'En la banda, los cables del sensor IR bajan por fuera del túnel y llegan a la protoboard B.')], c, p, 0, 5.7),
        escena_3d('ir', [('Paso 9', 'El sensor se queda pegado en el túnel: solo sus cables llegan a la protoboard.')], c, p, 5.7),
        escena_3d('nodo_b', [('Nodo banda', 'Así queda el nodo banda: la fuente, el GND común, el TIP41C con el LED de prueba, la perilla y el sensor IR.')], c, p),
        escena_tarjeta('Nodo clasificador', 'El bus I2C es compartido: el sensor, la pantalla y el nodo banda van a los mismos A4 (SDA) y A5 (SCL).\nEn la protoboard C usamos el número 17 para SCL y el 18 para SDA.', c, p),
        escena_circuito(1, [('Paso 1', 'Un cable negro del GND del Arduino C a la fila − de abajo.'),
                            ('Paso 1', 'Uno rojo del 5V a la fila + de abajo.'),
                            ('Paso 1', 'En esta protoboard sí se unen las filas: un cable rojo de la fila + de abajo a la de arriba…'),
                            ('Paso 1', '…y uno negro de la fila − de abajo a la de arriba, por la izquierda.')], c, p, carpeta=Cl),
        escena_circuito(2, [('Paso 2', 'El bus I2C: el número 17 es SCL y el 18 es SDA.'),
                            ('Paso 2', 'Un cable de A5 a J17 (SCL).'),
                            ('Paso 2', 'Un cable de A4 a J18 (SDA).')], c, p, carpeta=Cl),
        escena_circuito(3, [('Paso 3', 'El sensor de color, con cables macho–hembra.'),
                            ('Paso 3', 'VIN → fila + de arriba.'),
                            ('Paso 3', 'GND → fila − de arriba.'),
                            ('Paso 3', 'SCL → F17.'),
                            ('Paso 3', 'SDA → F18.')], c, p, carpeta=Cl),
        escena_3d('tcs', [('Paso 3', 'En la banda, los cables del sensor de color bajan por el costado del túnel hasta la protoboard C.')], c, p),
        escena_circuito(4, [('Paso 4', 'La pantalla, con cables macho–hembra.'),
                            ('Paso 4', 'GND → fila − de abajo.'),
                            ('Paso 4', 'VCC → fila + de abajo.'),
                            ('Paso 4', 'SDA → el pin SDA de arriba del Arduino, junto a AREF.'),
                            ('Paso 4', 'SCL → el pin SCL, a su lado.')], c, p, carpeta=Cl),
        escena_3d('lcd', [('Paso 4', 'Los pines SDA y SCL de arriba del Arduino son los mismos A4 y A5: ahí va la pantalla.')], c, p),
        escena_circuito(5, [('Paso 5', 'El botón de paro sobre la canaleta del centro, con sus patas en E24, F24, E26 y F26.'),
                            ('Paso 5', 'Un cable de A24 al pin D7.', 'invertir'),
                            ('Paso 5', 'Un cable de J26 a la fila − de abajo: es la pata en diagonal.')], c, p, carpeta=Cl),
        escena_circuito(6, [('Paso 6', 'El servo: metan tres cables en su conector.'),
                            ('Paso 6', 'Rojo → fila + de la fuente, en la protoboard de la banda.'),
                            ('Paso 6', 'Café → fila − de la fuente.'),
                            ('Paso 6', 'Naranja → D6 del clasificador.')], c, p, carpeta=Cl),
        escena_3d('servo_cables', [('Paso 6', 'En la banda, el cable del servo sale por debajo de su soporte y pasa por debajo de la banda hasta su conector.'),
                                   ('Paso 6', 'El servo toma la energía de la fuente, no del 5V del Arduino.', 6.0)], c, p),
        escena_circuito(7, [('Paso 7', 'Unir los dos nodos: A4 con A4, A5 con A5 y GND común.'),
                            ('Paso 7', 'Un cable de G17 (SCL) a A5 del Arduino de la banda.'),
                            ('Paso 7', 'Un cable de H18 (SDA) a A4 del Arduino de la banda.'),
                            ('Paso 7', 'Un cable de la fila − de arriba del clasificador a la fila − de la fuente: el GND común de los dos nodos.')], c, p, carpeta=Cl),
        escena_3d('bus', [('Paso 7', 'Sobre la base, estos tres cables pasan por delante del rodillo libre, sin cruzar por encima de la banda.')], c, p),
        escena_imagen('completo.png', [('Revisen', 'Una persona lee cada fila de la tabla de la guía y la otra sigue el cable con el dedo.'),
                                       ('Revisen', 'El + del jack en la fila + de arriba, la 10 kΩ entre la base y GND, y el GND del Arduino unido al − del jack.')],
                      c, p, carpeta=os.path.join(DATOS, B, 'capas')),
        escena_imagen('completo.png', [('Revisen', 'El servo toma la energía de la fuente. A4 con A4, A5 con A5 y GND común entre los dos nodos.')],
                      c, p, carpeta=os.path.join(DATOS, Cl, 'capas')),
        escena_3d('circuitos', [('¡Listo!', 'Los dos nodos están conectados y revisados. Los USB y la fuente siguen desconectados.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos los programas y probamos', c, p, dur=3.5, grande=True),
    ]


def parte3_banda():
    c, p = COLORES[3], 'Parte 3 · Subimos los programas y probamos'
    M = 'banda-motor'
    return 'Banda clasificadora - Parte 3 - Subimos los programas y probamos', [
        escena_logo(c),
        escena_tarjeta('Banda clasificadora', 'Parte 3 · Subimos los programas y probamos', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['La banda con los dos circuitos (Parte 2)', 'Diodo 1N4007 y capacitor de 470–1000 µF',
                                     'Computadora con Arduino IDE y los dos cables USB', 'La fuente de 5 V y el multímetro',
                                     '3 contenedores y piezas de los tres colores',
                                     'Librerías Adafruit TCS34725 y LiquidCrystal I2C'], c, p),
        escena_tarjeta('Seguridad', 'Conecten y desconecten cables siempre con la fuente desenchufada, y pidan al docente que revise antes de enchufarla.', c, p),
        escena_imagen('IMAGEN 9.1A.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                          ('Arduino IDE', 'Verificar revisa que no haya errores, Subir lo pasa al Arduino y el Monitor serie (la lupa) muestra lo que el Arduino escribe.')],
                      c, p, zoom=(0.3, 0.22, 0.68), zoom_en=4.2, fondo=FONDO),
        escena_tarjeta('Primero con un LED', 'El TIP41C es un interruptor electrónico: una corriente pequeña en su base deja pasar una corriente grande. Antes del motor, probamos con el LED.', c, p),
        escena_3d('usb_b', [('Paso 1', 'Con la fuente desenchufada, conecten solo el Arduino de la banda (B) por USB. Se enciende su luz ON.')], c, p),
        escena_imagen('IMAGEN 9.2A.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                          ('Paso 2', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM. Toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_codigo([('Paso 3', 'Creen un programa nuevo (Archivo → Nuevo) y escriban este código.'),
                       ('Paso 3', 'La perilla (A0) da la velocidad: el pin 9 manda esa señal a la base del transistor.')], c, p,
                      codigo=CODIGO_LED, archivo='Programa nuevo'),
        escena_imagen('IMAGEN 9.3A.png', [('Paso 4', 'Toquen Verificar: debe aparecer el aviso Compilación completada.')],
                      c, p, zoom=(0.6, 0.8, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_imagen('IMAGEN 9.4A.png', [('Paso 5', 'Toquen Subir, al lado de Verificar, y esperen a que termine, sin letras rojas.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_3d('led_prueba', [('Paso 6', 'Después enchufen la fuente.')], c, p, 0, 1.7),
        escena_3d('led_prueba', [('Paso 6', 'Giren la perilla: el brillo del LED cambia. Anoten lo que ven en la tabla de la guía.')], c, p, 1.7),
        escena_tarjeta('Ahora el motor', 'Desenchufen la fuente. El motor va en el lugar del LED, con un diodo y un capacitor.', c, p),
        escena_circuito(1, [('Paso 1', 'Quiten el LED, su resistencia de 220 Ω y el cable rojo de A20. El motor va en su lugar, sin resistencia.'),
                            ('Paso 1', 'Un cable del motor a la fila + de arriba (los +5 V de la fuente).'),
                            ('Paso 1', 'El otro a D15: la columna donde llega el cable del colector.')], c, p, carpeta=M),
        escena_circuito(2, [('Paso 2', 'El diodo en paralelo con el motor: la pata de la franja en la fila + de arriba y la otra en A15.')], c, p, carpeta=M),
        escena_circuito(3, [('Paso 3', 'El capacitor entre las filas de arriba: la pata larga (+) en la fila + y la del lado de la franja (−) en la fila −.')], c, p, carpeta=M),
        escena_3d('motor_conectado', [('En la banda', 'Así queda en la banda: sin el LED…')], c, p, 0, 1.7),
        escena_3d('motor_conectado', [('En la banda', '…con los dos cables del motor en la protoboard B…')], c, p, 1.7, 5.7),
        escena_3d('motor_conectado', [('En la banda', '…y el diodo y el capacitor junto a las filas de arriba.')], c, p, 5.7),
        escena_tarjeta('Revisen con el docente', 'El diodo tiene la franja hacia +5 V y el capacitor, su franja (−) hacia GND. La 10 kΩ está entre la base y GND, y el GND del Arduino está unido al − del jack.', c, p),
        escena_3d('motor_gira', [('Paso 4', 'Enchufen la fuente: el programa de la prueba sigue en el Arduino. Giren la perilla: la banda cambia de velocidad.')], c, p),
        escena_tarjeta('Nodo banda', 'Desenchufen la fuente y conecten solo el Arduino de la banda por USB. Ahora le subimos su programa: el del nodo banda.', c, p),
        escena_abrir([('Nodo banda', 'Descarguen banda_nodo_banda.ino desde Descargas de la plataforma. Búsquenlo en su carpeta Descargas y denle doble clic.'),
                      ('Nodo banda', 'Arduino IDE pregunta si crea una carpeta para el programa: toquen Aceptar. Después verifiquen y súbanlo.')], c, p,
                     archivo='banda_nodo_banda.ino'),
        escena_tarjeta('Librerías', 'Una sola vez por computadora: abran el Gestor de bibliotecas (el icono de los libros). Busquen Adafruit TCS34725 e instálenla (si pregunta, Instalar todo).\nLuego busquen LiquidCrystal I2C, de Frank de Brabander, e instálenla.', c, p),
        escena_tarjeta('Clasificador', 'Desconecten el USB de la banda y conecten solo el clasificador (C). Elijan Arduino UNO y su puerto: puede ser otro número COM.', c, p),
        escena_codigo([('Color crudo', 'Antes del programa completo, este programa muestra en el Monitor serie (9600 baudios) lo que mide el sensor.'),
                       ('Color crudo', 'Pongan cada pieza dentro del túnel, bajo el sensor, esperen a que los números se queden quietos y anótenlos.')], c, p,
                      codigo=CODIGO_COLOR, archivo='Programa nuevo'),
        escena_abrir([('Clasificador', 'Ahora el programa completo: descarguen banda_clasificador.ino, búsquenlo en Descargas y denle doble clic.'),
                      ('Clasificador', 'Toquen Aceptar. Después verifiquen y súbanlo al Arduino clasificador.')], c, p,
                     archivo='banda_clasificador.ino'),
        escena_3d('prueba', [('Prueba', 'Conecten los dos Arduino, cada uno con su USB, y enchufen la fuente. Pongan la perilla a una velocidad media.')], c, p, 0, 3),
        escena_3d('prueba', [('Prueba', 'Coloquen las piezas de una en una. Al pasar, el sensor IR avisa que llegó una pieza y el sensor de color la lee.')], c, p, 3, 5),
        escena_3d('prueba', [('Prueba', 'La canaleta gira hacia el contenedor de ese color antes de que la pieza caiga.')], c, p, 5, 8.3),
        escena_3d('prueba', [('Prueba', 'La pantalla muestra el conteo: R (rojo), V (verde) y A (azul).')], c, p, 8.3, 11),
        escena_3d('prueba', [('Prueba', 'Cada pieza cae en su contenedor: rojo a 30°, verde a 90° y azul a 150°.')], c, p, 11),
        escena_3d('paro', [('Paro', 'El botón de paro: un toque detiene la banda…')], c, p, 0, 4),
        escena_3d('paro', [('Paro', '…y otro toque la reanuda.')], c, p, 4),
        escena_tarjeta('Si algo falla', 'Si la pantalla muestra ERROR: sin banda, revisen los cables A4, A5 y GND entre las placas.\nSi algo no funciona igual que en el simulador, revisen el cable de ese componente con los diagramas, con la fuente desenchufada.', c, p),
        escena_3d('final', [('¡Listo!', 'La banda clasificadora funciona: mueve las piezas, lee su color, las manda a su contenedor y las cuenta.')], c, p),
        escena_tarjeta('¡Listo!', 'La banda clasificadora funciona', c, p, dur=4, grande=True),
    ]


# ---------------- guiones del mini invernadero (guías 6, 7 y 8 prácticas) ----------------
# La caja transparente con tapa (40 × 20 × 20 cm), la escotilla, el agujero de los cables y las placas por fuera
# siguen lo que pidió Bairon; el resto es el texto de las guías.
CODIGO_VENTANA = ['#include <Servo.h>', 'Servo ventana;', 'const int BOTON = 2;', 'const int ANGULO_ABIERTA = 60;   // grados',
                  'bool abierta = false;', 'void setup() {', '  pinMode(BOTON, INPUT_PULLUP);   // botón suelto = HIGH',
                  '  ventana.attach(9);', '  ventana.write(0);               // cerrada', '}', 'void loop() {',
                  '  if (digitalRead(BOTON) == LOW) {    // botón presionado',
                  '    abierta = !abierta;               // cambiar: abierta <-> cerrada', '    if (abierta) {',
                  '      ventana.write(ANGULO_ABIERTA);', '    } else {', '      ventana.write(0);', '    }',
                  '    delay(500);                       // evitar doble toque', '  }', '}']
INV = 'invernadero'


def parte1_invernadero():
    c, p = COLORES[1], 'Parte 1 · Armamos la casa y la ventana'
    return 'Mini invernadero - Parte 1 - Armamos la casa y la ventana', [
        escena_logo(c),
        escena_tarjeta('Mini invernadero', 'Parte 1 · Armamos la casa y la ventana', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['Caja plástica transparente con tapa, de unos 40 × 20 × 20 cm',
                                     'Piezas impresas: 2 hojas de bisagra, el soporte del servo y el clip',
                                     'Un palito de pincho y un palito de paleta',
                                     'Servo SG90 con su brazo',
                                     'Arduino UNO y 3 cables macho–macho',
                                     'Regla, plumón, cinta y tijeras',
                                     'Cutter y silicona: los usa el docente'], c, p),
        escena_3d('piezas', [('Revisar', 'Estas son las piezas impresas: las dos hojas de la bisagra, el soporte del servo y el clip de la manguera.')], c, p, 0, 4.7),
        escena_3d('piezas', [('Revisar', 'También necesitamos el palito de pincho, el palito de paleta y el servo con su brazo.')], c, p, 4.7),
        escena_3d('caja', [('La casa', 'La casa del invernadero es una caja plástica transparente con tapa: unos 40 cm de largo, 20 de ancho y 20 de alto. La tapa es el techo.')], c, p),
        escena_3d('ventana', [('La ventana', 'Con regla y plumón, marquen en la tapa un rectángulo de 8 × 6 cm, cerca de un lado y no en el centro: al lado de la ventana irá el servo.')], c, p, 0, 6.5),
        escena_3d('ventana', [('La ventana', 'El docente corta el rectángulo con el cutter. Ustedes solo marcan.')], c, p, 6.5, 11.2),
        escena_3d('ventana', [('La ventana', 'Ese pedazo será la ventana: guárdenlo.')], c, p, 11.2),
        escena_3d('agujero', [('Agujero', 'En la pared del lado de la ventana, cerca de arriba, marquen un círculo de unos 3 cm: por ahí entrarán los cables.')], c, p, 0, 4.3),
        escena_3d('agujero', [('Agujero', 'El docente lo corta. Arriba, el agujero queda lejos del agua.')], c, p, 4.3, 8.5),
        escena_3d('agujero', [('Afuera', 'El Arduino, la protoboard, el relé y el jack van afuera, sobre la mesa junto a esa pared: así el agua no llega a ellos.')], c, p, 8.5),
        escena_3d('lugares', [('Lugares', 'Quiten la tapa y marquen con plumón dónde irán la maceta y el depósito de agua.')], c, p, 0, 8),
        escena_3d('lugares', [('Lugares', 'Y afuera, junto al agujero, el lugar de las placas.')], c, p, 8),
        escena_3d('bisagra', [('Bisagra', 'Pongan las dos hojas de la bisagra una al lado de la otra, en el borde donde la ventana debe girar, con los nudillos alineados.')], c, p, 0, 3.5),
        escena_3d('bisagra', [('Bisagra', 'Pasen el palito de pincho por los dos nudillos y corten lo que sobre.')], c, p, 3.5, 6.5),
        escena_3d('bisagra', [('Bisagra', 'Peguen una hoja al techo y la otra a la ventana (silicona con el docente, o cinta fuerte). La bisagra va en el lado contrario al servo.')], c, p, 6.5),
        escena_3d('bisagra_prueba', [('Revisa', 'La ventana abre y cierra sin trabarse y, al cerrarla, tapa el corte. Si se traba, revisen que el palito esté derecho y que no haya silicona en los nudillos.')], c, p),
        escena_tarjeta('Muy importante', 'Antes de pegar el palito al brazo del servo, el servo debe estar en 0°: la ventana cerrada.', c, p),
        escena_3d('servo_0', [('Servo en 0°', 'Con el Arduino desconectado, conecten el servo directo al Arduino: café → GND, rojo → 5V y naranja → pin 9.')], c, p, 0, 4.7),
        escena_3d('servo_0', [('Servo en 0°', 'Llamen al docente: conecta el USB y sube un programa corto que deja el servo en 0°. El servo gira un poquito y se queda quieto.')], c, p, 4.7),
        escena_tarjeta('Después', 'Desconecten el USB y los tres cables del servo.\nDesde ahora, no giren el eje del servo con la mano.', c, p),
        escena_3d('soporte', [('Soporte', 'Peguen el soporte del servo debajo del techo, junto al corte, del lado contrario a la bisagra: el lado que se abre.')], c, p),
        escena_3d('palito', [('Palito', 'Encajen el brazo en el eje del servo (en 0°) y peguen encima un palito de paleta: será la mano que empuja la ventana.')], c, p, 0, 5),
        escena_3d('palito', [('Servo', 'Metan el servo en el soporte, con el eje del lado del corte. El palito queda acostado, justo debajo de la ventana cerrada.')], c, p, 5, 10),
        escena_3d('palito', [('Servo', 'El cable sale por la ranura de la punta del soporte.')], c, p, 10),
        escena_3d('final1', [('¡Listo!', 'La casa está lista: la ventana gira en su bisagra y el servo, en 0°, tiene el palito justo debajo. El circuito se conecta en la Parte 2.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
    ]


def parte2_invernadero():
    c, p = COLORES[2], 'Parte 2 · Conectamos el circuito'
    return 'Mini invernadero - Parte 2 - Conectamos el circuito', [
        escena_logo(c),
        escena_tarjeta('Mini invernadero', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['La casa con la ventana y el servo (Parte 1)',
                                     'Arduino UNO, protoboard, botón y cables',
                                     'Sensor de humedad, DHT11 y LED blanco con 220 Ω',
                                     'Módulo relé de 5 V',
                                     'Mini bomba de 5 V, manguera y clip impreso',
                                     'Fuente de 5 V y jack hembra con tornillos',
                                     'Depósito con agua, destornillador y cinta aislante'], c, p),
        escena_tarjeta('Regla de oro', 'Todo el tiempo, el USB desconectado y la fuente desenchufada. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_3d('adentro_afuera', [('Adentro', 'Dentro de la caja van la maceta, el depósito con la bomba, los dos sensores, la luz y el servo de la ventana.')], c, p, 0, 6.7),
        escena_3d('adentro_afuera', [('Afuera', 'Afuera, junto al agujero, el Arduino, la protoboard, el relé y el jack. Los cables de lo de adentro salen por el agujero.')], c, p, 6.7),
        escena_tarjeta('Los diagramas', 'En cada paso, lo de antes se ve gris claro y lo nuevo, a todo color.\nE24 es la letra E en el número 24 de la protoboard; D9 es el pin 9 del Arduino.', c, p),
        escena_circuito(1, [('Paso 1', 'Un cable negro del GND del Arduino a la fila − de abajo.'),
                            ('Paso 1', 'Uno rojo del 5V a la fila + de abajo.'),
                            ('Paso 1', 'Dos cables cortos pasan la fila + de abajo a la de arriba…'),
                            ('Paso 1', '…y la fila − de abajo a la de arriba.')], c, p, carpeta=INV),
        escena_3d('paso1', [('Paso 1', 'Así queda en la protoboard, afuera de la caja.')], c, p),
        escena_circuito(2, [('Paso 2', 'El servo de la ventana, con tres cables macho–macho en su conector:'),
                            ('Paso 2', 'naranja → D9,'),
                            ('Paso 2', 'rojo → fila + de abajo…'),
                            ('Paso 2', '…y café → fila − de abajo.')], c, p, carpeta=INV),
        escena_3d('servo_cables', [('En la caja', 'El cable del servo va por el techo y por la pared, y sale por el agujero. Su conector queda afuera.')], c, p, 0, 5.3),
        escena_3d('servo_cables', [('En la caja', 'Desde el conector van los tres cables: a D9, a la fila + y a la fila −.')], c, p, 5.3),
        escena_circuito(3, [('Paso 3', 'El botón va con sus patas en A24, D24, A26 y D26.'),
                            ('Paso 3', 'Un cable de D2 a E24.'),
                            ('Paso 3', 'Y uno de E26 a la fila − de abajo: es la pata en diagonal.')], c, p, carpeta=INV),
        escena_circuito(4, [('Paso 4', 'La luz: el LED blanco y una resistencia de 220 Ω de C13 a C17.'),
                            ('Paso 4', 'Con cables macho–hembra: la pata corta a la fila − de arriba…'),
                            ('Paso 4', '…y la pata larga a A17.'),
                            ('Paso 4', 'Un cable de D6 a E13.')], c, p, carpeta=INV),
        escena_3d('luz', [('En la caja', 'El LED blanco va arriba, dentro del invernadero, apuntando a la planta.')], c, p, 0, 4),
        escena_3d('luz', [('En la caja', 'Sus cables van por el techo y salen por el agujero hasta la protoboard.')], c, p, 4),
        escena_circuito(5, [('Paso 5', 'El sensor de humedad, con cables macho–hembra:'),
                            ('Paso 5', 'VCC → fila + de abajo,'),
                            ('Paso 5', 'GND → fila − de abajo…'),
                            ('Paso 5', '…y AOUT → A0.')], c, p, carpeta=INV),
        escena_3d('humedad_cables', [('En la caja', 'El sensor va en la maceta y sus cables salen por el agujero.')], c, p),
        escena_circuito(6, [('Paso 6', 'El DHT11: + es VCC, − es GND y S es DATA.'),
                            ('Paso 6', 'Con cables macho–hembra: S → A8,'),
                            ('Paso 6', '+ → fila + de arriba…'),
                            ('Paso 6', '…y − → fila − de arriba.'),
                            ('Paso 6', 'Un cable de D7 a E8.')], c, p, carpeta=INV),
        escena_3d('dht', [('En la caja', 'Peguen el DHT11 con cinta en una pared, a media altura, lejos de la manguera y del depósito.')], c, p, 0, 5),
        escena_3d('dht', [('En la caja', 'Sus cables también salen por el agujero.')], c, p, 5),
        escena_circuito(7, [('Paso 7', 'El módulo relé: de un lado, los pines VCC, GND e IN; del otro, los tornillos COM, NO y NC.'),
                            ('Paso 7', 'Con cables macho–hembra: IN → D8,'),
                            ('Paso 7', 'GND → fila −…'),
                            ('Paso 7', '…y VCC → fila + de arriba.')], c, p, carpeta=INV),
        escena_3d('rele', [('En la mesa', 'El relé también va afuera, junto al Arduino.')], c, p),
        escena_tarjeta('Tornillos', 'Para meter un cable en un tornillo: aflojen el tornillo con el destornillador, metan la punta pelada y aprieten.\nNC no se usa.', c, p),
        escena_circuito(8, [('Paso 8', 'La fuente de 5 V va en el jack hembra, que tiene dos tornillos: + y −.'),
                            ('Paso 8', 'Un cable del + del jack al COM del relé.'),
                            ('Paso 8', 'Un cable del NO del relé al cable rojo de la bomba.'),
                            ('Paso 8', 'El cable negro de la bomba al − del jack.')], c, p, carpeta=INV),
        escena_3d('bomba', [('En la mesa', 'Jack + → COM, con las puntas peladas y atornilladas.')], c, p, 0, 2.5),
        escena_3d('bomba', [('En la caja', 'Los dos cables de la bomba entran por el agujero y llegan hasta el depósito.')], c, p, 2.5, 8.3),
        escena_3d('bomba', [('Uniones', 'Donde se unan dos cables pelados, tuérzanlos y cúbranlos con cinta aislante.')], c, p, 8.3, 10),
        escena_3d('bomba', [('Fuente', 'La fuente de 5 V va en el jack, pero sigue desenchufada.')], c, p, 10),
        escena_3d('agua', [('El agua', 'Metan la bomba en el depósito, sumergida y acostada en el fondo. Nunca la enciendan fuera del agua: se daña.')], c, p, 0, 3.7),
        escena_3d('agua', [('El agua', 'Peguen el clip por su pestaña en la pared, encima de la maceta. Metan la manguera en el clip: queda parada, con la punta hacia la tierra.')], c, p, 3.7, 10),
        escena_3d('agua', [('El agua', 'Claven el sensor de humedad en la tierra de la maceta, sin pasar la línea marcada, entre la planta y la orilla.')], c, p, 10),
        escena_tarjeta('Revisión', 'Con el circuito de Wokwi abierto, una persona lee cada conexión y la otra sigue el cable con el dedo:\nservo D9, botón D2, luz D6, DHT11 D7, relé D8 y sensor de humedad A0.', c, p),
        escena_3d('final2', [('¡Listo!', 'Las placas y la fuente quedan afuera, lejos del agua; la bomba en el agua y el sensor en la tierra. El USB y la fuente siguen desconectados.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
    ]


def parte3_invernadero():
    c, p = COLORES[3], 'Parte 3 · Subimos el programa y probamos'
    return 'Mini invernadero - Parte 3 - Subimos el programa y probamos', [
        escena_logo(c),
        escena_tarjeta('Mini invernadero', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['El invernadero con el circuito revisado (Parte 2)',
                                     'La fuente de 5 V y el depósito con agua',
                                     'Un vaso de tierra seca y un vaso vacío',
                                     'Computadora con Arduino IDE y el cable USB',
                                     'Su archivo equipo_NOMBRE_final.txt (Guía 5)'], c, p),
        escena_imagen('IMAGEN 8.1A.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                          ('Arduino IDE', 'Verificar revisa que no haya errores, Subir lo pasa al Arduino y el Monitor serie (la lupa) muestra lo que el Arduino escribe.')],
                      c, p, zoom=(0.3, 0.22, 0.68), zoom_en=4.2, fondo=FONDO),
        escena_3d('usb', [('Paso 1', 'Con la fuente desenchufada, conecten el USB del Arduino a la computadora. Se enciende la luz ON del Arduino.')], c, p),
        escena_imagen('IMAGEN 8.2A.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                          ('Paso 2', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM. Toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_codigo([('La ventana', 'Creen un programa nuevo y escriban el de la ventana.'),
                       ('La ventana', 'Guárdenlo como equipo_NOMBRE_ventana.')], c, p,
                      codigo=CODIGO_VENTANA, archivo='equipo_NOMBRE_ventana'),
        escena_imagen('IMAGEN 8.3A.png', [('Verificar', 'Toquen Verificar: debe aparecer el aviso Compilación completada.')],
                      c, p, zoom=(0.6, 0.8, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_imagen('IMAGEN 8.4A.png', [('Subir', 'Toquen Subir, al lado de Verificar, y esperen a que termine, sin letras rojas. Al encender, el servo va a 0°.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_3d('ventana_boton', [('Prueba', 'Presionen el botón: el palito sube por el corte y empuja la ventana. Otro toque la cierra.'),
                                    ('Prueba', 'Si el palito no alcanza la ventana, alárguenlo o acerquen el soporte.', 8.0)], c, p),
        escena_3d('angulos', [('Ángulo', 'Cambien el número de ANGULO_ABIERTA por 30, 60 y 90. Con cada uno, suban el código y abran la ventana con el botón.'),
                              ('Ángulo', 'Anoten cuánto se abre y si el servo fuerza o choca. Elijan su ángulo.', 7.0)], c, p),
        escena_tarjeta('Librería', 'Abran el Gestor de bibliotecas (el icono de los libros), busquen DHT sensor library, elijan la de Adafruit y toquen Instalar (si pregunta, Instalar todo).', c, p),
        escena_tarjeta('Programa final', 'Abran equipo_NOMBRE_final.txt, copien todo, péguenlo en un programa nuevo y guárdenlo como equipo_NOMBRE_final.', c, p),
        escena_tarjeta('Dos cambios', 'En la línea DHT dht(DHT_PIN, DHT22); cambien DHT22 por DHT11 (el sensor real).\nEn ANGULO_ABIERTA pongan el ángulo que eligieron. Verifiquen y súbanlo.', c, p),
        escena_3d('fuente', [('Fuente', 'Enchufen la fuente de 5 V.')], c, p),
        escena_tarjeta('Atención', 'Si la bomba se enciende sola sin que la tierra esté seca, desenchufen la fuente y avisen al docente: algunos relés funcionan "al revés".', c, p),
        escena_tarjeta('El umbral', 'Abran el Monitor serie a 9600 baudios: el primer número de cada línea es la humedad de la tierra.\nMidan tierra muy seca, un poco húmeda y recién regada: tres veces cada una, y saquen el promedio.', c, p),
        escena_tarjeta('El umbral', 'UMBRAL_SECO es un número entre el promedio de "un poco húmeda" y el de "muy seca".\nPónganlo en el programa, súbanlo otra vez y devuelvan el sensor a la maceta.', c, p),
        escena_3d('riego', [('Prueba', 'Con la tierra seca, la bomba riega sola. Para probarlo: el sensor en el vaso de tierra seca y la manguera en otro vaso.'),
                            ('Prueba', 'Manteniendo presionado el botón 1 segundo, riega a mano.', 6.0)], c, p),
        escena_3d('luz_prueba', [('Prueba', 'La luz se enciende y se apaga cada minuto.')], c, p),
        escena_3d('calor', [('Prueba', 'Con calor (una lámpara, con el docente), la ventana se abre; al enfriarse, se cierra.')], c, p),
        escena_tarjeta('Si algo falla', 'Si algo no funciona igual que en el simulador, el código está bien: revisen el cable de ese componente con Wokwi y con los diagramas.\nDesenchufen la fuente y desconecten el USB antes de cambiar un cable.', c, p),
        escena_3d('final', [('¡Listo!', 'El invernadero funciona solo: riega cuando la tierra está seca, prende la luz y abre la ventana con el calor.'),
                            ('Antes de irse', 'Desenchufen la fuente.', 6.0)], c, p),
        escena_tarjeta('¡Listo!', 'El mini invernadero funciona solo', c, p, dur=4, grande=True),
    ]


CODIGO_PRUEBA_IR = ['void setup() {', '  pinMode(3, INPUT);', '  pinMode(4, INPUT);', '  Serial.begin(9600);', '}', '',
                    'void loop() {', '  Serial.print("Azul: ");', '  Serial.print(digitalRead(3));', '  Serial.print("   Rojo: ");',
                    '  Serial.println(digitalRead(4));', '  delay(200);', '}']
FUT = 'futbol'


def parte1_futbol():
    c, p = COLORES[1], 'Parte 1 · Armamos la cancha'
    return 'Mini fútbol - Parte 1 - Armamos la cancha', [
        escena_logo(c),
        escena_tarjeta('Mini fútbol', 'Parte 1 · Armamos la cancha', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['Las dos porterías y el soporte del marcador impresos',
                                     'Un sensor infrarrojo, la pantalla OLED, el buzzer y la pelota',
                                     'Base de 60 × 40 cm: cartón grueso, cartón pluma o MDF',
                                     'Cartulina verde y marcador o cinta blanca',
                                     'Tiras de cartón de 3 cm de alto',
                                     'Regla, compás, tijeras, calculadora y pegamento caliente'], c, p),
        escena_tarjeta('Seguridad', 'La punta de la pistola y el pegamento recién puesto queman. Esperen unos segundos antes de tocarlo y dejen la pistola parada en su base.', c, p),
        escena_3d('piezas', [('Revisar', 'Estas son las piezas: las dos porterías y el soporte del marcador impresos, el sensor, la pelota, la pantalla y el buzzer.')], c, p, 0, 5),
        escena_3d('piezas', [('Revisar', 'Prueben cada pieza real en su lugar, con cuidado, sin forzarla. Todavía no peguen nada.')], c, p, 5),
        escena_3d('prueba_sensor', [('¿Cabe?', 'Acuesten el sensor sobre el pie de la portería: los ojitos se asoman por la ventana del fondo.')], c, p),
        escena_3d('prueba_pelota', [('¿Cabe?', 'La pelota entra entre los postes de la portería.')], c, p),
        escena_3d('prueba_marcador', [('¿Cabe?', 'El vidrio de la pantalla tapa la ventana del soporte por detrás…')], c, p, 0, 5.7),
        escena_3d('prueba_marcador', [('¿Cabe?', '…y el buzzer entra justo en su agujero.')], c, p, 5.7),
        escena_tarjeta('Si algo no cupo', 'Abran su diseño en Tinkercad, cambien el número que dice la tabla de la Guía 7 y exporten otra vez (Compartir → .STL).\nEl docente lo vuelve a imprimir.', c, p),
        escena_tarjeta('La escala', 'Una cancha profesional mide 105 × 68 m. Usamos una escala 1:200: cada centímetro de la maqueta son 200 cm (2 m) de la cancha real.\nPor eso nuestra cancha mide 52,5 × 34 cm.', c, p),
        escena_tarjeta('Calculen', 'Medida de la maqueta = medida real ÷ 200.\nPasen los metros a centímetros (× 100) y dividan entre 200: el radio del círculo central y el largo y el fondo del área grande.', c, p),
        escena_3d('base', [('Paso 1', 'Corten la base y fórrenla con la cartulina verde: pegamento en las orillas y en el centro, alisando con la mano para que no queden burbujas. Si es MDF, la corta el docente.')], c, p),
        escena_3d('lineas', [('Paso 2', 'Tracen el rectángulo de la cancha, de 52,5 × 34 cm, centrado en la base: sobran unos 3,75 cm a cada lado del largo y 3 cm a cada lado del ancho.')], c, p, 0, 8.3),
        escena_3d('lineas', [('Paso 2', 'La línea central y el círculo central: abran el compás con el radio de su tabla y pinchen en el centro de la cancha.')], c, p, 8.3),
        escena_3d('areas', [('Paso 2', 'Las dos áreas grandes, una en cada lado corto y centradas: el largo del área va a lo ancho de la cancha y el fondo, hacia adentro.')], c, p, 0, 7.3),
        escena_3d('areas', [('Paso 2', 'Marquen primero a lápiz con la regla; cuando todo esté bien, repasen con marcador o cinta blanca.')], c, p, 7.3),
        escena_3d('bandas', [('Paso 3', 'Peguen las bandas laterales para que la pelota no se salga: las tiras de 3 cm van paradas sobre las líneas del borde.')], c, p, 0, 4.7),
        escena_3d('bandas', [('Paso 3', 'En el centro de cada lado corto dejen un hueco de 10 cm: el ancho de la portería.')], c, p, 4.7),
        escena_3d('porterias', [('Paso 4', 'Peguen las porterías en el centro de cada lado corto: la boca en su hueco, la ventana del sensor mirando hacia la cancha y el fondo hacia afuera.')], c, p, 0, 5.4),
        escena_3d('porterias', [('Paso 4', 'Si una portería se va a volver a imprimir, péguenla solo con un punto de pegamento, para cambiarla después.')], c, p, 5.4),
        escena_3d('pie', [('Paso 5', 'El pie del sensor de cada portería queda detrás del fondo, por fuera de la base. Ahí se acuesta el sensor en la Parte 2, y sus cables van por el borde de la base.')], c, p),
        escena_3d('soporte', [('Paso 6', 'Pongan el soporte del marcador a un lado de la cancha, mirando hacia los jugadores. La pantalla y el buzzer se colocan en la Parte 2.')], c, p),
        escena_3d('final1', [('¡Listo!', 'La cancha tiene sus líneas a escala y sus bandas, y las porterías tienen la ventana del sensor hacia la cancha.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos el marcador', c, p, dur=3.5, grande=True),
    ]


def parte2_futbol():
    c, p = COLORES[2], 'Parte 2 · Conectamos el marcador'
    return 'Mini fútbol - Parte 2 - Conectamos el marcador', [
        escena_logo(c),
        escena_tarjeta('Mini fútbol', 'Parte 2 · Conectamos el marcador', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['La cancha con las porterías y el soporte (Parte 1)',
                                     'Arduino UNO y protoboard',
                                     '2 sensores infrarrojos de obstáculos (FC-51 o similar)',
                                     'Pantalla OLED, buzzer y botón',
                                     'Cables largos macho–hembra y macho–macho',
                                     'Pegamento caliente y cinta doble cara o silicona',
                                     'El proyecto de Wokwi abierto (Guía 6)'], c, p),
        escena_tarjeta('Regla de oro', 'El Arduino se queda desconectado del USB todo el tiempo. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_3d('sensor_montar', [('Sensores', 'Acuesten cada sensor sobre el pie que está detrás de la portería, con los componentes hacia arriba y los ojitos hacia la ventana del fondo.')], c, p, 0, 4.4),
        escena_3d('sensor_montar', [('Sensores', 'Empújenlo hasta que la orilla de la placa toque el tope. Una gota de pegamento caliente en la placa: no en los ojitos ni en el tornillo azul, que se usa para calibrar.')], c, p, 4.4, 8.3),
        escena_3d('sensor_montar', [('Sensores', 'Pongan cables macho–hembra en los tres pines del sensor, con la punta hembra en el sensor…')], c, p, 8.3, 12),
        escena_3d('sensor_montar', [('Sensores', '…y márquenlos con cinta: "rojo" y "azul", según la portería.')], c, p, 12),
        escena_3d('sensor_azul', [('Sensores', 'Lo mismo en la otra portería, con su cinta "azul".')], c, p),
        escena_3d('marcador_montar', [('Marcador', 'Coloquen la pantalla por detrás de la ventana del soporte, con el vidrio tapando la ventana, y el buzzer por detrás de su agujero.')], c, p, 0, 3.6),
        escena_3d('marcador_montar', [('Marcador', 'Péguenlos con cinta doble cara o silicona, solo en la placa: nunca sobre el vidrio de la pantalla.')], c, p, 3.6, 6.6),
        escena_3d('marcador_montar', [('Marcador', 'Pongan cables macho–hembra en los pines de la pantalla y en las patas del buzzer, y marquen con cinta la pata + del buzzer (la marcada o la más larga).')], c, p, 6.6),
        escena_tarjeta('Los diagramas', 'En cada paso, lo de antes se ve gris claro y lo nuevo, a todo color.\nA6 es la letra A en el número 6 de la protoboard; D4 es el pin 4 del Arduino y A4, el pin A4 (abajo, en ANALOG IN).', c, p),
        escena_tarjeta('Los diagramas', 'Las filas + y − de arriba no están unidas con las de abajo: en el paso 1 se unen con dos cables.\nEl dibujo no muestra dónde va cada pieza: los sensores se quedan en sus porterías y la pantalla y el buzzer, en el soporte.', c, p),
        escena_circuito(1, [('Paso 1', 'Un cable negro del GND del Arduino a la fila − de abajo…'),
                            ('Paso 1', '…y uno rojo del 5V a la fila + de abajo.'),
                            ('Paso 1', 'Un cable rojo une la fila + de abajo con la de arriba…'),
                            ('Paso 1', '…y uno negro, la fila − de abajo con la de arriba, en el extremo derecho.')], c, p, carpeta=FUT),
        escena_3d('paso1', [('Paso 1', 'El Arduino y la protoboard van sobre la mesa, detrás del soporte del marcador. Así quedan las filas + y −.')], c, p),
        escena_circuito(2, [('Paso 2', 'El sensor de la portería roja. Sus tres pines vienen escritos en la placa: OUT, GND y VCC.'),
                            ('Paso 2', 'OUT → D4,'),
                            ('Paso 2', 'GND → fila − de arriba…'),
                            ('Paso 2', '…y VCC → fila + de arriba.')], c, p, carpeta=FUT),
        escena_3d('paso2', [('En la cancha', 'Los cables del sensor salen de la parte de atrás del pie y van pegados con cinta por el borde de la base…')], c, p, 0, 5),
        escena_3d('paso2', [('En la cancha', '…y por detrás de la cancha, hasta la protoboard.')], c, p, 5, 9.3),
        escena_3d('paso2', [('Paso 2', 'OUT → D4, GND → fila − y VCC → fila + de arriba.')], c, p, 9.3),
        escena_circuito(3, [('Paso 3', 'El sensor de la portería azul:'),
                            ('Paso 3', 'OUT → D3,'),
                            ('Paso 3', 'GND → fila − de arriba…'),
                            ('Paso 3', '…y VCC → fila + de arriba.')], c, p, carpeta=FUT,
                        revisa=('Revisa', 'La portería roja va en D4 y la azul en D3. Si se cambian, cada gol suma al equipo equivocado.')),
        escena_3d('paso3', [('En la cancha', 'Los cables de la portería azul van por el otro lado de la base.')], c, p, 0, 9.3),
        escena_3d('paso3', [('Paso 3', 'OUT → D3, GND → fila − y VCC → fila + de arriba.')], c, p, 9.3),
        escena_circuito(4, [('Paso 4', 'El botón de inicio va sobre la canaleta del centro, con sus patas en E6, F6, E8 y F8.'),
                            ('Paso 4', 'Un cable de A6 al pin D2.', 'invertir'),
                            ('Paso 4', 'Un cable de J8 a la fila − de abajo: es la pata en diagonal.')], c, p, carpeta=FUT),
        escena_3d('paso4', [('Paso 4', 'Así queda el botón de inicio en la protoboard.')], c, p),
        escena_circuito(5, [('Paso 5', 'El buzzer, en el soporte del marcador:'),
                            ('Paso 5', 'pata + → D5…'),
                            ('Paso 5', '…y la otra → fila − de arriba.')], c, p, carpeta=FUT),
        escena_3d('paso5', [('Paso 5', 'Los cables del buzzer van del soporte a la protoboard.')], c, p),
        escena_circuito(6, [('Paso 6', 'La pantalla OLED. Lean el orden de sus pines: algunas traen GND primero y otras VCC. Conecten por el nombre, no por el lugar.'),
                            ('Paso 6', 'GND → fila − de abajo,'),
                            ('Paso 6', 'VCC → fila + de abajo,'),
                            ('Paso 6', 'SCL → A5…'),
                            ('Paso 6', '…y SDA → A4.')], c, p, carpeta=FUT),
        escena_3d('paso6', [('Paso 6', 'Los cuatro cables de la pantalla también van del soporte a la protoboard.')], c, p),
        escena_tarjeta('Revisión', 'Con la simulación de Wokwi abierta, una persona lee cada conexión y la otra sigue el cable con el dedo:\nsensor azul D3, sensor rojo D4, botón D2, buzzer D5 y pantalla SDA A4 y SCL A5.', c, p),
        escena_tarjeta('Revisión', 'Ningún cable rojo toca una fila − ni un cable negro una fila +.', c, p),
        escena_3d('final2', [('¡Listo!', 'Los dos sensores están en sus porterías, la pantalla y el buzzer en el soporte y todo el circuito conectado. El USB sigue desconectado.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos los programas y calibramos', c, p, dur=3.5, grande=True),
    ]


def parte3_futbol():
    c, p = COLORES[3], 'Parte 3 · Subimos los programas y calibramos'
    return 'Mini fútbol - Parte 3 - Subimos los programas y calibramos', [
        escena_logo(c),
        escena_tarjeta('Mini fútbol', 'Parte 3 · Subimos los programas y calibramos', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['La cancha con el marcador conectado y revisado (Parte 2)',
                                     'Computadora con Arduino IDE y el cable USB del Arduino',
                                     'Su archivo equipo_NOMBRE_marcador.txt (Guía 6)',
                                     'Destornillador pequeño y la pelota'], c, p),
        escena_imagen('IMAGEN 9.1A.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                          ('Arduino IDE', 'Verificar revisa que no haya errores, Subir lo pasa al Arduino y el Monitor serie (la lupa) muestra lo que el Arduino escribe.')],
                      c, p, zoom=(0.3, 0.22, 0.68), zoom_en=4.2, fondo=FONDO),
        escena_3d('usb', [('Paso 1', 'Conecten el USB del Arduino a la computadora. Se enciende la luz ON del Arduino.')], c, p),
        escena_imagen('IMAGEN 9.2A.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                          ('Paso 2', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM. Toquen Aceptar.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_codigo([('Prueba', 'Archivo → Nuevo boceto: borren lo que trae y escriban este código de prueba.'),
                       ('Prueba', 'Toquen Verificar (la palomita), luego Subir (la flecha) y abran el Monitor serie (la lupa) a 9600 baudios.')], c, p,
                      codigo=CODIGO_PRUEBA_IR, archivo='Programa nuevo'),
        escena_imagen('IMAGEN 9.4A.png', [('Subir', 'Subir, al lado de Verificar, pasa el programa al Arduino por el cable USB.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_tarjeta('Calibrar', 'Cada sensor tiene un tornillo azul que cambia hasta qué distancia detecta.\nGírenlo con el destornillador pequeño, poco a poco: un cuarto de vuelta cada vez.', c, p),
        escena_3d('calibrar', [('Calibrar', 'Giren el tornillo a la izquierda hasta que el LED del sensor se apague sin pelota.')], c, p, 0, 4.6),
        escena_3d('calibrar', [('Calibrar', 'Pongan la pelota dentro de la portería y giren poco a poco a la derecha, hasta que la detecte.')], c, p, 4.6, 11.5),
        escena_3d('calibrar', [('Calibrar', 'Debe detectarla dentro de la portería, pero no cuando pasa por fuera, frente a ella. Después de cada giro, miren el LED y el Monitor serie.')], c, p, 11.5),
        escena_tarjeta('Las pruebas', 'Hagan cada prueba de la tabla en las dos porterías y anoten Sí o No: la pelota en el fondo, en la línea de gol, pasando por fuera y la mano de un jugador cerca.', c, p),
        escena_tarjeta('Programa final', 'Abran equipo_NOMBRE_marcador.txt, copien todo, péguenlo en un programa nuevo de Arduino IDE y guárdenlo como equipo_NOMBRE_marcador.', c, p),
        escena_tarjeta('Librerías', 'Instalen Adafruit SSD1306 y Adafruit GFX Library: Gestor de bibliotecas (el icono de los libros) → buscar → Instalar (si pregunta por otras, Instalar todo).', c, p),
        escena_tarjeta('Cambio importante', 'En setup(), cambien INPUT_PULLUP por INPUT en los dos sensores: las líneas de SENSOR_AZUL y SENSOR_ROJO, las que dicen // en el real: INPUT.\nEl botón de inicio se queda con INPUT_PULLUP.', c, p),
        escena_imagen('IMAGEN 9.3A.png', [('Verificar', 'Toquen Verificar (la palomita): debe aparecer el aviso Compilación completada. Después toquen Subir (la flecha).')],
                      c, p, zoom=(0.6, 0.8, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_3d('gol_azul', [('Prueba', 'Presionen el botón de inicio: suena el silbato.')], c, p, 0, 3.2),
        escena_3d('gol_azul', [('Prueba', 'Metan la pelota con la mano en la portería azul…')], c, p, 3.2, 6.6),
        escena_3d('gol_azul', [('Prueba', '…y el gol suma al ROJO, con su celebración.')], c, p, 6.6),
        escena_3d('gol_roja', [('Prueba', 'Un gol en la portería roja suma al AZUL.')], c, p, 0, 6),
        escena_3d('gol_roja', [('Prueba', 'Y el tiempo baja.')], c, p, 6),
        escena_tarjeta('Si algo falla', 'Si algo no funciona igual que en el simulador, el código está bien: revisen el cable de ese componente comparándolo con Wokwi y con el diagrama de la Parte 2.\nDesconecten el USB antes de cambiar un cable.', c, p),
        escena_3d('final', [('¡Listo!', 'El marcador real cuenta los goles, los celebra y lleva el tiempo del partido.'),
                            ('Antes de irse', 'Guarden equipo_NOMBRE_marcador (Ctrl + S) y súbanlo a la plataforma.', 5.0)], c, p),
        escena_tarjeta('¡Listo!', 'El marcador del mini fútbol funciona', c, p, dur=4, grande=True),
    ]


PUE = 'puente'


def parte1_puente():
    c, p = COLORES[1], 'Parte 1 · Armamos el puente'
    return 'Puente levadizo - Parte 1 - Armamos el puente', [
        escena_logo(c),
        escena_tarjeta('Puente levadizo', 'Parte 1 · Armamos el puente', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['Las 7 piezas impresas (orillas, hojas, torres y soporte del sensor)',
                                     'Base de MDF delgado o cartón grueso de 50 × 30 cm',
                                     '2 servos SG90 con sus brazos y tornillos',
                                     '3 LEDs, buzzer y sensor HC-SR04',
                                     'Arduino UNO, protoboard y cables macho–macho y macho–hembra',
                                     'Pistola de silicona, regla, lápiz, cinta y un libro o una caja'], c, p),
        escena_tarjeta('Seguridad', 'La punta de la pistola y la silicona recién puesta queman. No toquen la silicona hasta que se ponga opaca (unos segundos) y dejen la pistola siempre parada en su base.', c, p),
        escena_3d('piezas', [('Revisar', 'Estas son las 7 piezas impresas: las orillas A y B, las hojas A y B, la torre del semáforo, la torre del buzzer y el soporte del sensor.')], c, p, 0, 5),
        escena_3d('piezas', [('Revisar', 'Y los componentes: 2 servos, 3 LEDs, el buzzer y el sensor HC-SR04.')], c, p, 5),
        escena_3d('soportes', [('Piezas', 'Quiten los soportes de impresión de las hojas (debajo de la oreja).')], c, p),
        escena_3d('prueba_servo', [('Piezas', 'Prueben sin pegar que el servo entre acostado en el cajón de cada orilla. Si algo no entra, no lo fuercen: avisen al docente.')], c, p),
        escena_3d('rio', [('Base', 'Dibujen el río en el centro de la base: 16,4 cm de ancho.')], c, p, 0, 3.3),
        escena_3d('rio', [('Base', 'Marquen el centro del largo (25 cm), midan 8,2 cm hacia cada lado y tracen dos líneas de adelante hacia atrás.')], c, p, 3.3),
        escena_3d('orillas', [('Orillas', 'Pongan las orillas: la A a la derecha del río y la B a la izquierda, con el borde de la ranura justo sobre la línea.')], c, p, 0, 6.5),
        escena_3d('orillas', [('Orillas', 'El camino queda adelante y el cajón del servo atrás. Marquen su contorno con lápiz y péguenlas con silicona.')], c, p, 6.5),
        escena_tarjeta('Centrar los servos', 'En el simulador vieron que, con el puente cerrado, el servo izquierdo está en 0° y el derecho en 180°.\nAntes de pegar las hojas hay que dejar los servos de verdad en esa posición.', c, p),
        escena_3d('centrar', [('Servos', 'Con el Arduino desconectado, conecten solo los dos servos: el izquierdo (va en la orilla B), naranja → D9; el derecho (va en la orilla A), naranja → D10.')], c, p, 0, 8),
        escena_3d('centrar', [('Servos', 'Los rojos → 5V y los cafés → GND (filas + y − de la protoboard). Márquenlos con cinta: I y D.')], c, p, 8, 13.3),
        escena_3d('centrar', [('Servos', 'Llamen al docente: conecta el USB y sube un programa corto que deja los servos en esa posición.')], c, p, 13.3, 19.3),
        escena_3d('centrar', [('Servos', 'Esperen a que los servos se queden quietos y desconecten el USB. Desde ahora no giren los ejes con la mano.')], c, p, 19.3),
        escena_3d('servo_A', [('Servos', 'Empiecen por la orilla A con el servo D: métanlo acostado en el cajón, con las pestañas dentro y la parte del eje en la ventana; el eje asoma en la ranura.')], c, p, 0, 6.5),
        escena_3d('servo_A', [('Servos', 'El cable va en el canal de la orilla y sale por atrás; el servo no debe sobresalir del camino. Una gota de silicona en cada pestaña.')], c, p, 6.5),
        escena_3d('brazo_A', [('Brazos', 'Pongan el brazo de un solo lado en el eje, acostado y apuntando al río, sin girar el eje (si no queda justo, en el diente más cercano). Pongan el tornillo del centro.')], c, p),
        escena_3d('hoja_A', [('Hojas', 'Pongan la hoja A cerrada: la oreja dentro de la ranura, pegada al brazo, y el tablero plano a la altura del camino. Sostengan la punta con un libro o una caja.')], c, p, 0, 5.7),
        escena_3d('hoja_A', [('Hojas', 'Peguen el brazo a la oreja con silicona y sostengan hasta que enfríe. Nada de silicona en el eje ni en la ventana.')], c, p, 5.7),
        escena_3d('hoja_B', [('Hojas', 'Repitan en la orilla B con el servo I y la hoja B.')], c, p),
        escena_3d('leds', [('Torres', 'LEDs en la torre del semáforo, por dentro: rojo arriba, amarillo en medio y verde abajo, con una gota de silicona.')], c, p, 0, 7.2),
        escena_3d('leds', [('Torres', 'El buzzer va en el agujero del techo de la torre del buzzer, también por dentro.')], c, p, 7.2),
        escena_3d('cables_torres', [('Torres', 'Un cable macho–hembra en cada pata de los LEDs y del buzzer, con la punta hembra en la pata.')], c, p, 0, 5.5),
        escena_3d('cables_torres', [('Torres', 'Marquen con cinta las patas largas y la + del buzzer, y saquen los cables por la salida de atrás de la torre.')], c, p, 5.5),
        escena_3d('torres', [('Torres', 'Pongan cada torre sobre su orilla, tapando el servo, justo detrás de la ranura sin taparla.')], c, p, 0, 5),
        escena_3d('torres', [('Torres', 'El semáforo en la A, con los LEDs hacia afuera, y el buzzer en la B. Todavía no las peguen.')], c, p, 5),
        escena_3d('sensor', [('Sensor', 'Peguen el soporte del sensor a la base: la placa parada sobre la línea del río, tocando el frente de la orilla A, con el pie hacia afuera.')], c, p, 0, 5.3),
        escena_3d('sensor', [('Sensor', 'Metan el sensor por detrás, con los pines hacia arriba, y fíjenlo con una gota de silicona en las esquinas.')], c, p, 5.3),
        escena_3d('final1', [('¡Listo!', 'El puente está armado sobre la base: los servos centrados y montados, los LEDs y el buzzer en sus torres y el sensor en su soporte.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
    ]


def parte2_puente():
    c, p = COLORES[2], 'Parte 2 · Conectamos el circuito'
    return 'Puente levadizo - Parte 2 - Conectamos el circuito', [
        escena_logo(c),
        escena_tarjeta('Puente levadizo', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['El puente armado sobre la base (Parte 1)',
                                     'Arduino UNO, protoboard y eliminador de 9 V',
                                     '3 resistencias de 220 Ω y el botón',
                                     'Cables macho–macho y macho–hembra',
                                     'Cinta adhesiva para marcar y para pegar cables a la base',
                                     'El circuito simulado abierto en Tinkercad (Guía 6)'], c, p),
        escena_tarjeta('Regla de oro', 'El Arduino se queda desconectado (sin USB ni eliminador) todo el tiempo. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_tarjeta('Los diagramas', 'En cada paso, lo de antes se ve gris claro y lo nuevo, a todo color.\nE12 es la letra E en el número 12 de la protoboard; D4 es el pin 4 del Arduino y fila − es cualquier agujero de una fila −.', c, p),
        escena_tarjeta('Los diagramas', 'Las filas + y − de arriba no están unidas con las de abajo: en el paso 1 se unen con dos cables.\nMacho–hembra para lo que está en las torres y en el soporte del sensor; macho–macho para todo lo demás.', c, p),
        escena_circuito(1, [('Paso 1', 'Un cable negro del GND del Arduino a la fila − de abajo…'),
                            ('Paso 1', '…y uno rojo del 5V a la fila + de abajo.'),
                            ('Paso 1', 'Un cable rojo une la fila + de abajo con la de arriba…'),
                            ('Paso 1', '…y uno negro, la fila − de abajo con la de arriba, en el extremo derecho.')], c, p, carpeta=PUE,
                        revisa=('Revisa', 'El rojo siempre en una fila + y el negro en una fila −.')),
        escena_3d('paso1', [('Paso 1', 'Así quedan las filas + y −. El Arduino y la protoboard van sobre la mesa, a la derecha de la base, al lado de la orilla A.')], c, p),
        escena_tarjeta('El semáforo', 'Cada LED llega desde la torre con dos cables macho–hembra (la pata larga ya está marcada con cinta).\nComo en el simulador: pata larga → resistencia → pin; pata corta → fila −.', c, p),
        escena_circuito(2, [('Paso 2', 'LED rojo. Resistencia de 220 Ω de C12 a C16 (una pata en cada uno).'),
                            ('Paso 2', 'Cable de la pata corta → fila − de arriba.'),
                            ('Paso 2', 'Cable de la pata larga → A16.'),
                            ('Paso 2', 'Un cable de E12 al pin D4 del Arduino.', 'invertir')], c, p, carpeta=PUE),
        escena_3d('paso2', [('En el puente', 'Los cables salen por atrás de la torre, bajan por atrás de la orilla A y van por la base y la mesa hasta la protoboard.')], c, p, 0, 6.7),
        escena_3d('paso2', [('Paso 2', 'Pata corta → fila −, pata larga → A16, resistencia de C12 a C16 y cable de E12 a D4.')], c, p, 6.7),
        escena_circuito(3, [('Paso 3', 'LED amarillo: igual, cinco números más a la derecha. Resistencia de C17 a C21.'),
                            ('Paso 3', 'Pata corta → fila −.'),
                            ('Paso 3', 'Pata larga → A21.'),
                            ('Paso 3', 'Cable de E17 a D3.', 'invertir')], c, p, carpeta=PUE),
        escena_circuito(4, [('Paso 4', 'LED verde. Resistencia de C22 a C26.'),
                            ('Paso 4', 'Pata corta → fila −.'),
                            ('Paso 4', 'Pata larga → A26.'),
                            ('Paso 4', 'Cable de E22 a D2.', 'invertir')], c, p, carpeta=PUE,
                        revisa=('Revisa', 'Sigan cada cable con el dedo. Un error muy común es que la resistencia quede en una fila distinta de la pata larga.')),
        escena_3d('paso34', [('Pasos 3 y 4', 'Así quedan el amarillo y el verde en la protoboard.')], c, p),
        escena_circuito(5, [('Paso 5', 'El buzzer llega desde su torre con dos cables macho–hembra (la + marcada con cinta).'),
                            ('Paso 5', 'Cable de la + → A8.'),
                            ('Paso 5', 'Cable de la − → fila − de arriba.'),
                            ('Paso 5', 'Un cable de E8 al pin D5.', 'invertir')], c, p, carpeta=PUE),
        escena_3d('paso5', [('En el puente', 'Los cables de la orilla B (el buzzer y el servo izquierdo) cruzan el río por el borde de atrás de la base, pegados planos con cinta.')], c, p, 0, 8),
        escena_3d('paso5', [('Paso 5', '+ → A8, − → fila − y E8 → D5.')], c, p, 8),
        escena_circuito(6, [('Paso 6', 'Claven el botón con sus 4 patas en B2, E2, B4 y E4.'),
                            ('Paso 6', 'Un cable de A2 al pin D6.', 'invertir'),
                            ('Paso 6', 'Un cable de A4 a la fila − de arriba: es la pata en diagonal a la del pin.')], c, p, carpeta=PUE),
        escena_3d('paso6', [('Paso 6', 'Así queda el botón en la protoboard.')], c, p),
        escena_circuito(7, [('Paso 7', 'El sensor llega desde su soporte con cuatro cables macho–hembra. Los nombres de los pines vienen escritos en el sensor.'),
                            ('Paso 7', 'Trig → D7.'),
                            ('Paso 7', 'Echo → D8.'),
                            ('Paso 7', 'GND → fila − de arriba.'),
                            ('Paso 7', 'Vcc → fila + de arriba.')], c, p, carpeta=PUE,
                        revisa=('Revisa', 'Trig y Echo se cruzan fácilmente. Trig va al 7 y Echo al 8.')),
        escena_3d('paso7', [('Paso 7', 'Los cuatro cables del sensor van por la base, por delante de la orilla A, hasta la protoboard y el Arduino.')], c, p),
        escena_tarjeta('Los servos', 'El cable de cada servo termina en un conector de 3 agujeros (café, rojo y naranja). De ahí salen tres cables macho–macho.\nUsen la cinta I y D para no confundirlos.', c, p),
        escena_circuito(8, [('Paso 8', 'Servo izquierdo (orilla B):'),
                            ('Paso 8', 'café → fila − de abajo,'),
                            ('Paso 8', 'rojo → fila + de abajo…'),
                            ('Paso 8', '…y naranja → D9.')], c, p, carpeta=PUE),
        escena_3d('paso8', [('En el puente', 'Sus cables también cruzan el río por el borde de atrás. Si un cable no alcanza, únanlo con otro.')], c, p, 0, 7),
        escena_3d('paso8', [('Paso 8', 'Naranja → D9, rojo → fila + y café → fila − de abajo.')], c, p, 7),
        escena_circuito(9, [('Paso 9', 'Servo derecho (orilla A):'),
                            ('Paso 9', 'naranja → D10,'),
                            ('Paso 9', 'rojo → fila + de abajo…'),
                            ('Paso 9', '…y café → fila − de abajo.')], c, p, carpeta=PUE),
        escena_3d('paso9', [('Paso 9', 'Naranja → D10, rojo → fila + y café → fila − de abajo.')], c, p),
        escena_circuito(10, [('Paso 10', 'Pongan la punta del eliminador de 9 V en el jack del Arduino, sin enchufarlo a la pared. Se enchufa en la Parte 3.')], c, p, carpeta=PUE),
        escena_3d('paso10', [('Paso 10', 'El eliminador, en el jack del Arduino. Todavía sin enchufar.')], c, p),
        escena_tarjeta('Revisión', 'Con el circuito de Tinkercad abierto, una persona lee cada conexión y la otra sigue el cable con el dedo:\nLEDs verde, amarillo y rojo en D2, D3 y D4; buzzer D5; botón D6; Trig D7 y Echo D8; servos D9 (izquierdo) y D10 (derecho).', c, p),
        escena_tarjeta('Revisión', 'Ningún cable rojo toca una fila − ni un cable negro una fila +.', c, p),
        escena_3d('final2', [('¡Listo!', 'Todos los componentes están conectados y revisados, y los cables que cruzan el río, pegados con cinta. El USB y el eliminador siguen desconectados.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
    ]


def parte3_puente():
    c, p = COLORES[3], 'Parte 3 · Subimos el programa y probamos'
    return 'Puente levadizo - Parte 3 - Subimos el programa y probamos', [
        escena_logo(c),
        escena_tarjeta('Puente levadizo', 'Parte 3 · Subimos el programa y probamos', c, p, dur=3.5, grande=True),
        escena_lista('Necesitamos', ['El puente con el circuito conectado y revisado (Parte 2)',
                                     'Computadora con Arduino IDE y el cable USB del Arduino',
                                     'El eliminador de 9 V, ya puesto en el jack',
                                     'Su archivo equipo_NOMBRE_automatico.txt (Guía 6)',
                                     'Un "barco": una caja pequeña, un bloque o un vaso'], c, p),
        escena_imagen('IMAGEN 9.1A.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                          ('Arduino IDE', 'Verificar revisa que no haya errores, Subir lo pasa al Arduino y el Monitor serie (la lupa) muestra lo que el Arduino escribe.')],
                      c, p, zoom=(0.3, 0.22, 0.68), zoom_en=4.2, fondo=FONDO),
        escena_3d('usb', [('Paso 1', 'Revisen que la lista de la Parte 2 esté completa. Conecten el USB del Arduino a la computadora: se enciende la luz ON.')], c, p),
        escena_imagen('IMAGEN 9.2A.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                          ('Paso 2', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM y un número. Toquen Aceptar.'),
                                          ('Revisa', 'Si no aparece ningún puerto, prueben otro puerto USB de la computadora o avisen al docente.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_tarjeta('El programa del puente', 'Abran equipo_NOMBRE_automatico.txt y copien todo. En Arduino IDE, abran un programa nuevo, borren lo que trae y peguen el código.\nGuárdenlo como equipo_NOMBRE_automatico.', c, p),
        escena_imagen('IMAGEN 9.3A.png', [('Verificar', 'Toquen Verificar (la palomita) y esperen: aparece el aviso Compilación completada y cuánto espacio usa el programa.'),
                                          ('Verificar', 'Si aparece un error en rojo, lean la línea que dice: casi siempre falta un pedazo del código al copiar. Copien todo otra vez.')],
                      c, p, zoom=(0.6, 0.8, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_imagen('IMAGEN 9.4A.png', [('Subir', 'Toquen Subir (la flecha), al lado de Verificar. Esperen a que el cuadro de mensajes diga que terminó, sin letras rojas.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_3d('subir', [('Subir', 'Debe encenderse el verde y las hojas deben quedarse planas.')], c, p, 0, 5.7),
        escena_3d('subir', [('Subir', 'Enchufen el eliminador a la pared: así el Arduino no se reinicia cuando se mueven los servos.')], c, p, 5.7),
        escena_tarjeta('Monitor serie', 'Abran el Monitor serie (la lupa) a 9600 baudios. Con el río vacío, el sensor debe mostrar un número grande (más de 20) o 0.\nSi muestra un número pequeño, está viendo la orilla B o una torre: avisen al docente.', c, p),
        escena_3d('barco', [('Prueba', 'Pasen el barco frente al sensor: amarillo y alarma…')], c, p, 0, 3.8),
        escena_3d('barco', [('Prueba', '…luego el rojo, y las dos hojas suben juntas, en espejo.')], c, p, 3.8, 6.3),
        escena_3d('barco', [('Prueba', 'Esperan arriba mientras pasa el barco…')], c, p, 6.3, 10),
        escena_3d('barco', [('Prueba', '…y bajan hasta quedar planas. Vuelve el verde.')], c, p, 10),
        escena_tarjeta('Si algo falla', 'Si algo falla en el real pero funcionaba en el simulador, el código está bien: revisen el cable de ese componente comparándolo con el simulador y con el diagrama de la Parte 2.\nDesconecten el USB y el eliminador antes de cambiar un cable.', c, p),
        escena_3d('final', [('¡Listo!', 'El puente se abre solo cuando llega el barco, igual que en el simulador.'),
                            ('Antes de irse', 'Suban su código de Arduino (.ino) a la plataforma.', 5.0)], c, p),
        escena_tarjeta('¡Listo!', 'El puente levadizo funciona', c, p, dur=4, grande=True),
    ]


ROB = 'robot_video'
CODIGO_ROBOT = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(AQUI))), 'Códigos finales',
                                 'Robot con app y telemetría', 'robot_app', 'robot_app.ino'), encoding='utf-8').read().splitlines()
PRIMERO_COMPLETO = ('Antes de empezar', 'Primero vean el video completo una vez, sin armar nada.\n'
                    'Después repítanlo y vayan haciendo cada paso junto con el video: páusenlo cuando lo necesiten.')
# Prueba de motores de la Guía 10 con app (tal cual)
CODIGO_PRUEBA_MOTORES = [
    '// L298N: PWMA = ENA, AIN1 = IN1, AIN2 = IN2, PWMB = ENB, BIN1 = IN3, BIN2 = IN4',
    'const int PWMA = 5, AIN1 = 7, AIN2 = 8;',
    'const int PWMB = 6, BIN1 = 4, BIN2 = 9;',
    '',
    'void motor(int pwm, int in1, int in2, int vel) {',
    '  digitalWrite(in1, vel > 0);',
    '  digitalWrite(in2, vel < 0);',
    '  analogWrite(pwm, abs(vel));',
    '}',
    '',
    'void setup() {',
    '  int pines[] = {PWMA, AIN1, AIN2, PWMB, BIN1, BIN2};',
    '  for (int p : pines) pinMode(p, OUTPUT);',
    '}',
    '',
    'void loop() {',
    '  motor(PWMA, AIN1, AIN2, 150);  motor(PWMB, BIN1, BIN2, 150);   delay(1500); // adelante',
    '  motor(PWMA, AIN1, AIN2, -150); motor(PWMB, BIN1, BIN2, -150);  delay(1500); // atrás',
    '  motor(PWMA, AIN1, AIN2, 150);  motor(PWMB, BIN1, BIN2, -150);  delay(1000); // gira',
    '  motor(PWMA, AIN1, AIN2, 0);    motor(PWMB, BIN1, BIN2, 0);     delay(2000); // para',
    '}',
]
CODIGO_BT_ANTES = ['// En el simulador, "bt" es el Monitor en serie', '#define bt Serial']
CODIGO_BT_AHORA = ['#include <SoftwareSerial.h>', 'SoftwareSerial bt(10, 11);  // RX, TX al HC-05']


def parte1_robot():
    c, p = COLORES[1], 'Parte 1 · Armamos el robot'
    return 'Robot con app - Parte 1 - Armamos el robot', [
        escena_logo(c),
        escena_tarjeta('Robot con app', 'Parte 1 · Armamos el robot', c, p, dur=3.5, grande=True),
        escena_tarjeta(*PRIMERO_COMPLETO, c, p),
        escena_lista('Necesitamos', ['Piezas impresas: chasis, soporte del sensor, 4 postes y bandeja',
                                     '2 motores TT con sus ruedas, rueda loca, 4 tornillos M3 × 30 con tuerca y 4 palitos de pincho',
                                     'Batería de los motores (2S, 7,4 V) en su portabaterías, con su interruptor',
                                     'Pila de 9 V con su broche y plug, con un segundo interruptor',
                                     'Puente H L298N, protoboard de 400 puntos, Arduino UNO y HC-SR04',
                                     'Silicona, cinta doble faz, tijeras o alicate'], c, p),
        escena_tarjeta('Seguridad', 'La punta de la pistola y el pegamento recién puesto queman. Esperen unos segundos antes de tocarlo y dejen la pistola parada en su base.', c, p),
        escena_3d('piezas', [('Revisar', 'Estas son las piezas impresas: el chasis, la bandeja, los 4 postes y el soporte del sensor.')], c, p, 0, 5),
        escena_3d('piezas', [('Revisar', 'Y lo que va encima: los motores con sus ruedas, la rueda loca, las baterías, el Arduino, el L298N, la protoboard y los dos interruptores.')], c, p, 5),
        escena_3d('revisar', [('Revisar', 'Prueben cada cosa sin pegar nada. El portabaterías de los motores entra en el cerco de la bandeja.')], c, p, 0, 4),
        escena_3d('revisar', [('Revisar', 'Los ojos del HC-SR04 asoman por los agujeros del soporte.')], c, p, 4, 7.7),
        escena_3d('revisar', [('Revisar', 'Un palito de pincho pasa por un poste y por los agujeros del chasis y de la bandeja.')], c, p, 7.7, 11),
        escena_3d('revisar', [('Revisar', 'Los tornillos pasan por la ranura de la oreja y por los agujeros del motor. Si algo no entra, avisen al docente antes de seguir.')], c, p, 11),
        escena_3d('completo360', [('El robot', 'Así queda el robot completo. Miren cómo da la vuelta para ver dónde va cada cosa.'),
                                  ('El robot', 'Abajo, el chasis con los motores, el sensor y la pila; arriba, la bandeja con la batería, el Arduino, el L298N y la protoboard.')], c, p),
        escena_3d('voltear', [('Piso de abajo', 'Volteen el chasis: las orejas y la columna quedan abajo.')], c, p),
        escena_3d('motores', [('Motores', 'Pongan cada motor debajo del chasis, por fuera de su oreja: la cara de arriba del motor pegada a la placa y el eje hacia afuera.')], c, p, 0, 3.2),
        escena_3d('motores', [('Motores', 'Pasen los dos tornillos por los agujeros del motor y por la ranura de la oreja, y pongan las tuercas.')], c, p, 3.2, 6),
        escena_3d('tuercas', [('Tuercas', 'Cada tuerca va por dentro de la oreja: pónganla en la punta del tornillo y gírenla hasta que el motor quede firme.'),
                              ('Tuercas', 'Lo mismo con la de abajo y con las dos del otro motor.')], c, p),
        escena_3d('motores', [('Motores', 'Los cables de los motores suben por el paso de los cables del chasis.')], c, p, 6, 8),
        escena_3d('motores', [('Motores', 'Los dos motores en el mismo sentido: con el eje hacia el frente del robot (el lado de la rueda loca).')], c, p, 8, 15.7),
        escena_3d('motores', [('Motores', 'Si uno queda al revés, las ruedas no quedan una frente a la otra.')], c, p, 15.7),
        escena_3d('ruedas', [('Ruedas', 'Las ruedas, a presión en el eje de cada motor, hasta el fondo.')], c, p),
        escena_3d('rueda_loca', [('Rueda loca', 'Peguen (o atornillen) la rueda loca en la punta de la columna, en el frente.')], c, p),
        escena_3d('sensor', [('Sensor', 'Metan el HC-SR04 en su soporte desde atrás, con los ojos asomando por los agujeros y los pines hacia arriba.')], c, p, 0, 5),
        escena_3d('sensor', [('Sensor', 'Con las ruedas abajo, peguen el soporte con silicona sobre el chasis, en el borde del frente, mirando hacia adelante.')], c, p, 5),
        escena_3d('postes', [('Postes', 'Peguen los cuatro postes sobre los agujeros del chasis, con un palito de pincho adentro de cada uno para que queden alineados.')], c, p),
        escena_3d('pila', [('Pila de 9 V', 'La pila de 9 V del Arduino va sobre el chasis, entre los postes, con cinta doble faz o velcro.')], c, p, 0, 4.5),
        escena_3d('pila', [('Pila de 9 V', 'Su cable sube a la bandeja por el paso de los cables.')], c, p, 4.5),
        escena_3d('horizontal', [('Revisa', 'Pongan el robot en el piso. Debe quedar horizontal, apoyado en las dos ruedas y en la rueda loca.')], c, p),
        escena_3d('bandeja', [('Bandeja', 'Ubiquen las piezas en la bandeja con cinta doble faz gruesa o una gota de silicona en las esquinas. El portabaterías, en su cerco, adelante.')], c, p, 0, 4),
        escena_3d('bandeja', [('Bandeja', 'El Arduino atrás a la izquierda (mirando el robot desde atrás), acostado a lo largo y con su jack hacia el borde.')], c, p, 4, 7.3),
        escena_3d('bandeja', [('Bandeja', 'El L298N atrás a la derecha y la protoboard de 400 puntos delante del L298N. Es más grande que la bandeja: sale por el borde derecho.')], c, p, 7.3, 11),
        escena_3d('bandeja', [('Bandeja', 'El paso de los cables de la bandeja queda libre, entre el Arduino y el portabaterías.')], c, p, 11, 13),
        escena_3d('bandeja', [('Bandeja', 'Los dos interruptores, en un borde de la bandeja.')], c, p, 13),
        escena_3d('bandeja_postes', [('Bandeja', 'Pongan la bandeja sobre los postes: los palitos entran en sus agujeros.')], c, p, 0, 5.5),
        escena_3d('bandeja_postes', [('Bandeja', 'Corten lo que sobre de cada palito y pongan una gota de silicona arriba.')], c, p, 5.5),
        escena_3d('final1', [('¡Listo!', 'El robot armado sobre sus ruedas, con la bandeja sobre los postes y todo en su lugar. Las conexiones se hacen en la Parte 2.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
    ]


def parte2_robot():
    c, p = COLORES[2], 'Parte 2 · Conectamos el circuito'
    return 'Robot con app - Parte 2 - Conectamos el circuito', [
        escena_logo(c),
        escena_tarjeta('Robot con app', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
        escena_tarjeta(*PRIMERO_COMPLETO, c, p),
        escena_lista('Necesitamos', ['El robot armado (Parte 1), con todo en su lugar en la bandeja',
                                     'Los 2 interruptores, cables para atornillar y destornillador pequeño',
                                     '2 resistencias de 10 kΩ',
                                     'Módulo HC-05',
                                     'Cables macho–macho y macho–hembra',
                                     'El circuito simulado abierto en Tinkercad (Guía 4)'], c, p),
        escena_tarjeta('Regla de oro', 'Todo el tiempo, las dos baterías desconectadas y el USB sin conectar. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_tarjeta('Los diagramas', 'Lo que ya conectaron en los pasos anteriores se ve gris claro; lo nuevo de ese paso, a todo color.\nD5 es el pin 5 del Arduino, 12V es un borne del L298N y J9 es un agujero de la protoboard.', c, p),
        escena_tarjeta('Los diagramas', 'En la protoboard cada agujero tiene su letra (A a J) y su número (1 a 30). Los 5 agujeros de un mismo número, de un mismo lado de la canaleta, están conectados.\nEn los bordes están las filas + (raya roja) y − (raya azul): todos sus agujeros están conectados a lo largo.', c, p),
        escena_tarjeta('Los diagramas', 'Los cables pelados (con la punta de cobre) van atornillados en un borne. Los de punta negra son hembra: van en un pin del L298N, del sensor o del HC-05.\nEl dibujo no muestra dónde va cada pieza: todo se queda donde lo pusieron en la Parte 1.', c, p),
        escena_tarjeta('Las dos fuentes', 'El robot tiene dos fuentes separadas: la batería 2S solo para el L298N y los motores, y la pila de 9 V solo para el Arduino.\nHagan una conexión a la vez.', c, p),
        escena_circuito(1, [('Paso 1', 'La batería de los motores, su interruptor y el L298N.'),
                            ('Paso 1', 'El + de la batería va al interruptor…'),
                            ('Paso 1', '…y del interruptor al borne 12V del L298N (puede decir 12V o VCC). Funciona con 7,4 V.'),
                            ('Paso 1', 'El − de la batería va al borne GND del L298N.')], c, p, carpeta=ROB,
                        revisa=('Revisa', 'El borne 5V del L298N queda libre: no lo conecten al Arduino. Dejen puesto el puente (jumper) que trae junto a los bornes.')),
        escena_3d('paso1', [('Paso 1', 'En el robot: los cables de la batería, atornillados en el interruptor y en los bornes 12V y GND del L298N.')], c, p, 0, 4.7),
        escena_3d('paso1', [('Paso 1', 'El borne 5V queda libre y el puente de 5V se queda puesto: así el L298N se alimenta solo con su batería.')], c, p, 4.7),
        escena_circuito(2, [('Paso 2', 'GND común: en el borne GND del L298N pongan otro cable hasta un GND del Arduino.')], c, p, carpeta=ROB,
                        revisa=('Revisa', 'Sin este cable, el L298N no entiende las señales del Arduino.')),
        escena_3d('paso2', [('Paso 2', 'Del borne GND del L298N a un GND del Arduino.')], c, p),
        escena_circuito(3, [('Paso 3', 'La pila de 9 V del Arduino, con su propio interruptor en el cable rojo.'),
                            ('Paso 3', 'El + de la pila va al interruptor…'),
                            ('Paso 3', '…y del interruptor al plug, que va en el jack del Arduino.'),
                            ('Paso 3', 'El − de la pila también va al plug.')], c, p, carpeta=ROB,
                        revisa=('Revisa', 'El Arduino baja los 9 V a 5 V con su regulador interno. Ninguna batería llega al pin 5V.')),
        escena_3d('paso3', [('Paso 3', 'Los cables de la pila suben por el paso de los cables. El + pasa por su interruptor y el plug entra en el jack del Arduino.')], c, p),
        escena_circuito(4, [('Paso 4', 'Primero quiten los dos puentes (jumpers) de ENA y ENB: si se quedan, los motores siempre van a fondo.'),
                            ('Paso 4', 'Con cables macho–hembra, la punta hembra en el pin del L298N: ENA → D5,'),
                            ('Paso 4', 'IN1 → D7…'),
                            ('Paso 4', '…e IN2 → D8.'),
                            ('Paso 4', 'Los dos cables del motor izquierdo van a los bornes OUT1…', 'invertir'),
                            ('Paso 4', '…y OUT2.', 'invertir')], c, p, carpeta=ROB),
        escena_3d('paso4', [('Paso 4', 'En el robot: quiten los puentes de ENA y ENB.')], c, p, 0, 3),
        escena_3d('paso4', [('Paso 4', 'ENA → D5, IN1 → D7 e IN2 → D8.')], c, p, 3, 8.7),
        escena_3d('paso4', [('Paso 4', 'Los cables del motor izquierdo suben por el paso de los cables y se atornillan en OUT1 y OUT2.')], c, p, 8.7),
        escena_circuito(5, [('Paso 5', 'El motor derecho.'),
                            ('Paso 5', 'ENB → D6,'),
                            ('Paso 5', 'IN3 → D4…'),
                            ('Paso 5', '…e IN4 → D9.'),
                            ('Paso 5', 'Los dos cables del motor derecho van a los bornes OUT3…', 'invertir'),
                            ('Paso 5', '…y OUT4.', 'invertir')], c, p, carpeta=ROB,
                        revisa=('Revisa', 'En el dibujo los cables se cruzan; en el robot no importa. Lo importante es que cada pin llegue al número de la tabla.')),
        escena_3d('paso5', [('Paso 5', 'ENB → D6, IN3 → D4 e IN4 → D9.')], c, p, 0, 6.7),
        escena_3d('paso5', [('Paso 5', 'Y los cables del motor derecho, en OUT3 y OUT4.')], c, p, 6.7),
        escena_tarjeta('Paso 6', 'El sensor, el HC-05 y el divisor toman la energía del 5V y del GND del Arduino. Como el Arduino tiene un solo pin 5V, se reparte en las filas + y − de la protoboard.', c, p),
        escena_circuito(6, [('Paso 6', 'Un cable de un GND del Arduino a la fila − (raya azul): toda esa fila queda con GND.'),
                            ('Paso 6', 'Un cable del 5V del Arduino a la fila + (raya roja): toda esa fila queda con 5V.')], c, p, carpeta=ROB),
        escena_3d('paso6', [('Paso 6', 'GND → fila − y 5V → fila +, en el borde de la protoboard que queda hacia afuera.')], c, p),
        escena_circuito(7, [('Paso 7', 'Sensor HC-SR04: sus cables suben del soporte a la bandeja por el costado. Con cables macho–hembra:'),
                            ('Paso 7', 'Echo → D3,'),
                            ('Paso 7', 'Trig → D2,'),
                            ('Paso 7', 'VCC → fila + (5V)…'),
                            ('Paso 7', '…y GND → fila − (GND).')], c, p, carpeta=ROB,
                        revisa=('Revisa', 'Trig y Echo se cruzan fácilmente: Trig va al 2 y Echo al 3.')),
        escena_3d('paso7', [('Paso 7', 'Los cuatro cables del sensor suben por el costado del robot hasta la bandeja.')], c, p, 0, 6.7),
        escena_3d('paso7', [('Paso 7', 'Trig → D2, Echo → D3, VCC → fila + y GND → fila −.')], c, p, 6.7),
        escena_circuito(8, [('Paso 8', 'El Arduino mide la batería en A0, pero solo aguanta hasta 5 V y la batería llega a 8,4 V. Dos resistencias de 10 kΩ en fila la dividen entre 2: una de H9 a H13 y la otra de I5 a I9.'),
                            ('Paso 8', 'Un cable corto de J5 a la fila −: así la columna 5 queda en GND.'),
                            ('Paso 8', 'El punto donde se unen (el número 9) va a A0: un cable de J9 a A0.', 'invertir'),
                            ('Paso 8', 'El número 13 va al + de la batería de los motores, después del interruptor: un cable de J13 a la salida del interruptor.', 'invertir')], c, p, carpeta=ROB,
                        revisa=('Revisa', 'Así el Arduino mide la batería que mueve el robot, no la pila de 9 V.')),
        escena_3d('paso8', [('Paso 8', 'Las dos resistencias de 10 kΩ en la protoboard…')], c, p, 0, 3.5),
        escena_3d('paso8', [('Paso 8', '…J5 → fila −, A0 → J9 y J13 → la salida del interruptor de los motores.')], c, p, 3.5),
        escena_tarjeta('El HC-05', 'Es el módulo Bluetooth del robot. De fábrica ya sirve para conectarse con un celular: no hay que configurarlo.\nVa conectado directo, sin resistencias. EN y KEY quedan sin conectar.', c, p),
        escena_circuito(9, [('Paso 9', 'El HC-05, con cables macho–hembra: la punta hembra en el pin del módulo.'),
                            ('Paso 9', 'RXD → D11,'),
                            ('Paso 9', 'TXD → D10,'),
                            ('Paso 9', 'VCC → fila + (5V)…'),
                            ('Paso 9', '…y GND → fila − (GND).')], c, p, carpeta=ROB,
                        revisa=('Revisa', 'RXD y TXD van cruzados: el RXD del módulo al 11 y el TXD al 10.')),
        escena_3d('paso9', [('Paso 9', 'El HC-05 en la bandeja (por ejemplo, con cinta doble faz), con sus pines hacia el paso de los cables.')], c, p, 0, 4),
        escena_3d('paso9', [('Paso 9', 'RXD → D11, TXD → D10, VCC → fila + y GND → fila −.')], c, p, 4),
        escena_imagen('completo.png', [('Revisión', 'Antes de conectar las baterías, pidan al docente que revise. Una persona lee cada fila de las tablas y la otra sigue el cable con el dedo.'),
                                       ('Revisión', 'Los puentes de ENA y ENB quitados, cada pin del L298N en su número, el sensor y el HC-05 en las filas + y −, el divisor en A0, y RXD en D11 y TXD en D10.')],
                      c, p, base=(0.5, 0.5, 0.95), carpeta=os.path.join(DATOS, ROB, 'capas')),
        escena_3d('final2', [('¡Listo!', 'Todo el circuito del robot conectado y revisado. Las dos baterías quedan desconectadas.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos los programas', c, p, dur=3.5, grande=True),
    ]


def parte3_robot():
    c, p = COLORES[3], 'Parte 3 · Subimos los programas'
    return 'Robot con app - Parte 3 - Subimos los programas', [
        escena_logo(c),
        escena_tarjeta('Robot con app', 'Parte 3 · Subimos los programas', c, p, dur=3.5, grande=True),
        escena_tarjeta(*PRIMERO_COMPLETO, c, p),
        escena_lista('Necesitamos', ['El robot con el circuito conectado y revisado por el docente (Parte 2)',
                                     'Computadora con Arduino IDE y el cable USB del Arduino',
                                     'El código de la prueba de motores y el código del robot (los comparte el docente)',
                                     'Una caja para poner el robot con las ruedas en el aire'], c, p),
        escena_imagen('IMAGEN 10.1AR.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                            ('Arduino IDE', 'Verificar revisa que no haya errores, Subir lo pasa al Arduino por el cable USB y el selector de placa dice qué Arduino está conectado.'),
                                            ('Arduino IDE', 'El Monitor serie (la lupa) muestra lo que el Arduino escribe, y abajo, en el cuadro de mensajes, aparecen los avisos y los errores.')],
                      c, p, zoom=(0.3, 0.22, 0.68), zoom_en=4.2, fondo=FONDO),
        escena_3d('usb', [('Paso 1', 'Con las dos baterías apagadas, conecten el USB del Arduino del robot a la computadora. Se enciende la luz ON del Arduino.')], c, p),
        escena_imagen('IMAGEN 10.2AR.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                            ('Paso 2', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM y un número. Toquen Aceptar.'),
                                            ('Revisa', 'Arriba debe decir Arduino UNO. Si no aparece ningún puerto, prueben otro puerto USB de la computadora o avisen al docente.')],
                      c, p, zoom=(0.42, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_3d('caja', [('Prueba de motores', 'Pongan el robot sobre una caja, con las ruedas en el aire.')], c, p),
        escena_codigo([('Prueba de motores', 'Programa nuevo: escriban este código o copien el que les comparte el docente, y guárdenlo como equipo_NOMBRE_prueba_motores.')], c, p,
                      codigo=CODIGO_PRUEBA_MOTORES[:14], archivo='equipo_NOMBRE_prueba_motores'),
        escena_codigo([('Prueba de motores', 'Sigue el loop: adelante, atrás, gira y para.'),
                       ('Prueba de motores', 'Toquen Verificar (la palomita).')], c, p,
                      codigo=CODIGO_PRUEBA_MOTORES[15:], archivo='equipo_NOMBRE_prueba_motores', desde=16),
        escena_imagen('IMAGEN 10.4AR.png', [('Subir', 'Toquen Subir, el botón que está al lado de Verificar, y esperen a que el cuadro de mensajes diga que terminó, sin letras rojas.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.3, 0.5, 0.75), zoom_en=0.8, fondo=FONDO),
        escena_3d('prueba_motores', [('Prueba de motores', 'Enciendan las dos baterías con sus interruptores…')], c, p, 0, 2.5),
        escena_3d('prueba_motores', [('Prueba de motores', '…las ruedas hacen adelante, atrás, giro y pausa, y se repite.')], c, p, 2.5),
        escena_tarjeta('Si un motor gira al revés', 'Apaguen las baterías e intercambien sus dos cables en OUT1/OUT2 (o OUT3/OUT4).', c, p),
        escena_tarjeta('El programa final', 'Apaguen las dos baterías. Con el robot sobre la caja, abran un programa nuevo de Arduino IDE, borren lo que trae y peguen el código del robot: pueden usar el que les comparte el docente.\nGuárdenlo como equipo_NOMBRE_robot.', c, p),
        escena_codigo([('El código del robot', 'Así empieza: SoftwareSerial para el HC-05 (RX en 10 y TX en 11), los pines del L298N y de los sensores, y el TIMEOUT de 500 ms.')], c, p,
                      codigo=CODIGO_ROBOT[0:18], archivo='equipo_NOMBRE_robot'),
        escena_codigo([('El código del robot', 'setup prepara los pines y el Bluetooth, y motor mueve cada rueda: de −255 (atrás) a 255 (adelante).')], c, p,
                      codigo=CODIGO_ROBOT[19:37], archivo='equipo_NOMBRE_robot', desde=20),
        escena_codigo([('El código del robot', 'procesar lee los mensajes "M,izq,der" que manda la app y mueve los motores.')], c, p,
                      codigo=CODIGO_ROBOT[38:53], archivo='equipo_NOMBRE_robot', desde=39),
        escena_codigo([('El código del robot', 'distancia mide en centímetros con el HC-SR04.')], c, p,
                      codigo=CODIGO_ROBOT[54:64], archivo='equipo_NOMBRE_robot', desde=55),
        escena_codigo([('El código del robot', 'loop recibe los mensajes del Bluetooth letra por letra.')], c, p,
                      codigo=CODIGO_ROBOT[65:76], archivo='equipo_NOMBRE_robot', desde=66),
        escena_codigo([('El código del robot', 'Si no llega señal en 500 ms, los motores se detienen; y cada 300 ms manda la telemetría: la batería y la distancia.')], c, p,
                      codigo=CODIGO_ROBOT[77:93], archivo='equipo_NOMBRE_robot', desde=78),
        escena_imagen('IMAGEN 10.3AR.png', [('Verificar', 'Revisen que diga TIMEOUT = 500. Toquen Verificar: debe aparecer el aviso Compilación completada.'),
                                            ('Verificar', 'Así se ve el programa del robot en Arduino IDE, con las líneas de SoftwareSerial.')],
                      c, p, zoom=(0.32, 0.3, 0.62), zoom_en=5.5, fondo=FONDO),
        escena_tarjeta('Subir', 'Toquen Subir y esperen a que termine. Desconecten el USB: en la Guía 11 el robot se maneja con la app.', c, p),
        escena_3d('final', [('¡Listo!', 'Los motores probados y el programa final en el Arduino, listo para manejar con la app.'),
                            ('Antes de irse', 'Apaguen las dos baterías y suban equipo_NOMBRE_prueba_motores y equipo_NOMBRE_robot a la plataforma.', 4.0)], c, p),
        escena_tarjeta('¡Listo!', 'El robot está listo para la app', c, p, dur=4, grande=True),
    ]


# ---------------- Parte 4 del robot: el celular ----------------
def marco_celular(pantalla, alto):
    """El celular: la pantalla dentro de un marco negro con esquinas redondeadas, de 'alto' píxeles."""
    b = 22
    w, h = pantalla.width + 2 * b, pantalla.height + 2 * b + 30
    marco = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(marco)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=64, fill=(17, 24, 39))
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=62, outline=(75, 85, 99), width=3)
    m = Image.new('L', pantalla.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, pantalla.width, pantalla.height), radius=40, fill=255)
    marco.paste(pantalla, (b, b + 15), m)
    d.ellipse((w / 2 - 8, b + 2, w / 2 + 8, b + 14), fill=(55, 65, 81))
    esc = alto / h
    return marco.resize((round(w * esc), alto), Image.BILINEAR if RAPIDO else Image.LANCZOS), esc, (b, b + 15)


def dedo(pantalla, x, y, t_toque):
    """El toque en la pantalla: un círculo gris (como 'mostrar toques' de Android); t_toque ≥ 0 dibuja las ondas."""
    capa = Image.new('RGBA', pantalla.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(60, 64, 67, 110), outline=(255, 255, 255, 200), width=3)
    if t_toque is not None and t_toque >= 0:
        clic(d, x, y, min(1, t_toque / 0.6))
    pantalla = pantalla.convert('RGBA')
    pantalla.alpha_composite(capa)
    return pantalla.convert('RGB')


def secuencia(tramos):
    """tramos: [(dur, pantalla, toque)]. pantalla: imagen o función de t (dentro del tramo) que la devuelve; toque:
    (x, y) que se toca al final del tramo (el dedo aparece 0.6 s antes). Devuelve la función de t y la duración."""
    cache = {}

    def en(t):
        t0 = 0
        for i, (dur, pant, toque) in enumerate(tramos):
            if t < t0 + dur or i == len(tramos) - 1:
                tl = t - t0
                if callable(pant):
                    img = pant(tl)
                else:
                    if i not in cache:
                        cache[i] = pant
                    img = cache[i]
                if toque and tl >= dur - 0.6:
                    img = dedo(img, *toque, tl - (dur - 0.25))
                return img
            t0 += dur
    return en, sum(d for d, _, _ in tramos)


def escena_cel(pantalla_en, textos, color, parte, dur=None, toma=None, desde=0, bucle=None):
    """El celular (pantalla_en(t) da la pantalla). Sin toma, el celular va en el centro; con toma, a la izquierda y el
    robot en 3D a la derecha, desde el segundo 'desde' de la toma. bucle: si la escena dura más que la toma, repite sus
    últimos 'bucle' cuadros (en bt, 60 cuadros son un parpadeo lento del LED del HC-05)."""
    tiempos, dur_texto = textos_con_tiempos(textos)
    dur = max(dur or 0, dur_texto)
    fondo = mezclar(color, (255, 255, 255), 0.9)
    if toma:
        datos = json.load(open(os.path.join(TOMAS, toma + '.json')))
        n_total = datos['cuadros']
        tramos = tramos_de_etiquetas(datos['puntos'], n_total)
        f0 = 1 + int(desde * FPS)
    cache = {}

    def cuadro(t):
        lienzo = Image.new('RGB', (W, H), fondo)
        cel, _, _ = marco_celular(pantalla_en(t), 840)
        if toma:
            f = f0 + int(t * FPS)
            if f > n_total:
                f = n_total - bucle + 1 + (f - n_total - 1) % bucle if bucle else n_total
            ruta = os.path.join(TOMAS, toma, f'{f:04d}.png')
            if not os.path.exists(ruta):
                hay = sorted(int(x[:4]) for x in os.listdir(os.path.join(TOMAS, toma)) if x[:4].isdigit())
                g = max([h for h in hay if h <= f] or [hay[0]])
                ruta = os.path.join(TOMAS, toma, f'{g:04d}.png')
            if ruta not in cache:
                cache.clear()
                cache[ruta] = Image.open(ruta).convert('RGB')
            img = cache[ruta].resize((1290, 726), Image.BILINEAR if RAPIDO else Image.LANCZOS)
            caja = (590, 77, 590 + 1290, 77 + 726)
            s = Image.new('RGBA', (1290 + 60, 726 + 60), (0, 0, 0, 0))
            ImageDraw.Draw(s).rounded_rectangle((30, 36, 30 + 1290, 36 + 726), radius=18, fill=(15, 23, 42, 70))
            s = s.filter(ImageFilter.GaussianBlur(14))
            lienzo.paste(s, (caja[0] - 30, caja[1] - 30), s)
            m = Image.new('L', img.size, 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width, img.height), radius=18, fill=255)
            lienzo.paste(img, caja[:2], m)
            efectos(lienzo, datos['efectos'].get(str(f)), caja)
            alfas = {k: suave((f - max(i, f0)) / 12) for k, i in tramos[f].items()}
            etiquetas(lienzo, datos['puntos'][str(f)], caja, alfas)
            lienzo.paste(cel, (80, 20), cel)
        else:
            lienzo.paste(cel, ((W - cel.width) // 2, 20), cel)
        etiqueta_parte(lienzo, color, parte)
        pill, texto, a = texto_en(tiempos, t)
        banda_texto(lienzo, color, pill, texto, a)
        return lienzo
    return dur, cuadro


def pantalla_app(guion, conectado_desde=None, telemetria_desde=None):
    """La app mientras se maneja: el botón presionado (con el dedo encima), el deslizador, la Orden que se envía y la
    telemetría (batería 7.4 V, como el ejemplo de la Guía 7, y la distancia del guion)."""
    import celular as CEL
    import robot_app_guion as GUION

    def en(t):
        b = GUION.boton(t, guion)
        vel = GUION.velocidad(t, guion)
        izq, der = GUION.BOTONES[b] if b else (0, 0)
        e = {'estado': 'Conectado', 'boton': b, 'vel': vel, 'vel_texto': vel != 180,
             'bat': '7.4', 'dist': GUION.distancia_cm(t, guion), 'orden': f'M,{izq * vel},{der * vel}'}
        img = CEL.app(e)
        if b:
            img = dedo(img, *CEL.FILAS[b], None)
        a, bb, _, _ = GUION.DESLIZADOR
        if guion is GUION.MANEJAR and a - 0.5 <= t <= bb + 0.3:
            x0, x1 = 70, 410
            img = dedo(img, x0 + (x1 - x0) * (vel - 100) / 155, 545, None)
        if guion is GUION.MANEJAR and t >= GUION.CIERRA_APP:
            return CEL.inicio()
        return img
    return en


def parte4_robot():
    import celular as CEL
    import robot_app_guion as GUION
    c, p = COLORES[4], 'Parte 4 · La app y a manejar'
    CEL.APK = 'equipo_NOMBRE_robot.apk'

    # Instalar (Guía 7 con app, Parte 2, pasos 4 y 5)
    instalar, d_inst = secuencia([
        (6.0, CEL.archivos()[0], CEL.archivos()[1]),
        (5.4, CEL.aviso_desconocidas()[0], CEL.aviso_desconocidas()[1]),
        (1.6, CEL.permitir_fuente(False)[0], CEL.permitir_fuente(False)[1]),
        (1.4, CEL.permitir_fuente(True)[0], (36, 67)),
        (3.4, CEL.instalador('pregunta')[0], CEL.instalador('pregunta')[1]),
        (2.0, lambda tl: CEL.instalador('instalando', tl / 2.0)[0], None),
        (1.3, CEL.instalador('listo')[0], CEL.instalador('listo')[1]),
        (5.5, CEL.permiso_cercanos()[0], CEL.permiso_cercanos()[1]),
        (1.0, CEL.app({}), None)])
    # Emparejar en los Ajustes del celular (Guía 11, Parte 2, paso 2)
    pin = [CEL.pin_hc05(x)[0] for x in ('', '1', '12', '123', '1234')]
    emparejar, d_emp = secuencia([
        (3.0, CEL.ajustes_bt(False)[0], CEL.ajustes_bt(False)[1]),
        (2.2, CEL.ajustes_bt(True, 'buscando')[0], None),
        (3.6, CEL.ajustes_bt(True, 'lista')[0], CEL.ajustes_bt(True, 'lista')[1]),
        (1.0, pin[0], None), (0.4, pin[1], None), (0.4, pin[2], None), (0.4, pin[3], None),
        (2.6, pin[4], CEL.pin_hc05('1234')[1]),
        (5.0, CEL.ajustes_bt(True, 'vinculado')[0], None)])
    # Conectar desde la app (pasos 3 a 5), con el robot: el LED del HC-05 pasa a lento a los 7 s de la toma bt
    conectado = CEL.app({'estado': 'Conectado'})
    con_datos = CEL.app({'estado': 'Conectado', 'bat': '7.4', 'dist': 85})
    conectar, d_con = secuencia([
        (2.6, CEL.app({}), CEL.CONECTAR),
        (2.4, CEL.lista_conectar()[0], CEL.lista_conectar()[1]),
        (7.0, conectado, None),
        (5.5, con_datos, None)])

    return 'Robot con app - Parte 4 - Instalamos la app y a manejar', [
        escena_logo(c),
        escena_tarjeta('Robot con app', 'Parte 4 · Instalamos la app y a manejar', c, p, dur=3.5, grande=True),
        escena_tarjeta(*PRIMERO_COMPLETO, c, p),
        escena_lista('Necesitamos', ['El robot con el programa final cargado (Parte 3)',
                                     'Un celular Android con el archivo .apk de la app ya descargado',
                                     'Espacio libre en el piso y una caja o pared como obstáculo'], c, p),
        escena_cel(instalar, [('Instalar', 'En el celular abran el archivo .apk descargado (en Archivos, en Descargas).'),
                              ('Instalar', 'Android pregunta si permite instalar apps de este origen: toquen Ajustes…', 4.3),
                              ('Instalar', '…activen Permitir y regresen.', 8.3),
                              ('Instalar', 'Vuelvan a tocar Instalar y esperen.', 11.0),
                              ('Instalar', 'Cuando termine, toquen Abrir.', 17.0),
                              ('Permisos', 'Si la app pide permiso para dispositivos cercanos o Bluetooth, toquen Permitir.', 19.6)],
                   c, p, dur=d_inst + 0.5),
        escena_tarjeta('Ojo', 'Los nombres de los menús cambian un poco según la marca del celular. Si el celular no es suyo, pidan permiso a su familia antes de instalar.', c, p),
        escena_cel(lambda t: CEL.app({}), [('La app', 'Arriba, el botón Conectar con el robot y el estado: Desconectado.'),
                                            ('La app', 'En medio, los cuatro botones; abajo, la velocidad, la batería, la distancia y la orden que se envía.')],
                   c, p),
        escena_3d('bt', [('Paso 1', 'Enciendan el robot con sus dos interruptores. El LED del HC-05 parpadea rápido: está esperando.')],
                  c, p, 0, 6.9),
        escena_cel(emparejar, [('Paso 2', 'En el celular: Ajustes → Bluetooth. Activen el Bluetooth y busquen dispositivos.'),
                               ('Paso 2', 'Elijan HC-05 y escriban la clave 1234 (si no funciona, 0000).', 5.6),
                               ('Paso 2', 'El HC-05 queda en Dispositivos vinculados. Esto se hace solo una vez.', 13.2)],
                   c, p, dur=d_emp + 0.4),
        escena_cel(conectar, [('Paso 3', 'Abran la app, toquen Conectar con el robot y elijan HC-05 en la lista.'),
                              ('Paso 4', 'El texto cambia a Conectado y el LED del HC-05 parpadea lento.', 3.4),
                              ('Paso 5', 'En unos segundos aparecen la batería y la distancia.', 7.0)],
                   c, p, dur=d_con, toma='bt', desde=2.0, bucle=60),
        escena_tarjeta('Si no se conecta', 'Si el HC-05 no aparece en la lista de la app, primero emparéjenlo en los Ajustes del celular. Si la app se cierra al tocar Conectar con el robot, revisen que tenga el permiso de Dispositivos cercanos.', c, p),
        escena_tarjeta('Primero, sobre la caja', 'Pongan el robot sobre la caja, con las ruedas en el aire, y prueben cada botón: el robot se mueve mientras lo mantienen presionado.', c, p),
        escena_cel(pantalla_app(GUION.CAJA), [('Adelante', 'Las dos ruedas giran hacia adelante.', 0.8),
                                              ('Atrás', 'Las dos ruedas giran hacia atrás.', 4.8),
                                              ('Izquierda', 'La izquierda atrás y la derecha adelante.', 8.8),
                                              ('Derecha', 'Al revés. Al soltar, se detienen.', 12.8)],
                   c, p, dur=GUION.SEG_CAJA, toma='app_caja'),
        escena_tarjeta('¡A manejar!', 'Ahora pongan el robot en el piso, con espacio libre, y una caja o pared como obstáculo.', c, p),
        escena_cel(pantalla_app(GUION.MANEJAR), [('Adelante', 'El robot avanza. Al soltar, se detiene.', 0.6),
                                                 ('Distancia', 'La distancia baja al acercarse a la caja.', 5.4),
                                                 ('Atrás', 'Retrocede.', 9.8),
                                                 ('Girar', 'Izquierda y Derecha: gira hacia ese lado.', 12.3),
                                                 ('Velocidad', 'El deslizador cambia la velocidad.', 16.6),
                                                 ('Cerrar la app', 'Si cierran la app con el robot avanzando, se detiene solo.', 19.9)],
                   c, p, dur=GUION.SEG_MANEJAR, toma='manejar'),
        escena_tarjeta('Si algo no va bien', 'Si Izquierda y Derecha están cambiados, revisen los números de esos botones en los bloques. Si un motor gira al revés, intercambien sus dos cables en el L298N.', c, p),
        escena_tarjeta('¡Listo!', 'A manejar el robot con la app', c, p, dur=4, grande=True),
    ]


# ---------------- salida ----------------
GAR = 'garra'


def parte1_garra():
    c, p = COLORES[1], 'Parte 1 · Armamos la garra'
    return 'Garra robótica - Parte 1 - Armamos la garra', [
        escena_logo(c),
        escena_tarjeta('Garra robótica', 'Parte 1 · Armamos la garra', c, p, dur=3.5, grande=True),
        escena_tarjeta(*PRIMERO_COMPLETO, c, p),
        escena_lista('Necesitamos', ['Piezas impresas: base, plato giratorio, eslabón del hombro, eslabón del codo, engrane motriz, engrane seguidor y placa de la pinza',
                                     '4 servos SG90 o MG90S (el hombro, de preferencia MG90S) con sus tornillos y brazos (horns)',
                                     'Tornillo M3 con tuerca, lija fina, destornillador pequeño, cinta para etiquetas',
                                     'Arduino UNO y 3 cables macho–macho (para centrar los servos)'], c, p),
        escena_3d('piezas', [('Revisar', 'Estas son las piezas impresas: la base, el plato giratorio, los eslabones del hombro y del codo, los engranes motriz y seguidor y la placa de la pinza.')], c, p, 0, 6),
        escena_3d('piezas', [('Revisar', 'Y además: los 4 servos con sus brazos (horns) y tornillos, el tornillo M3 con tuerca, la lija y el Arduino UNO.')], c, p, 6),
        escena_tarjeta('Centrar los servos', 'Muy importante: antes de atornillar cualquier pieza a un servo, hay que ponerlo en el centro (90°).\nAsí cada articulación podrá girar lo mismo hacia los dos lados.', c, p),
        escena_3d('centrar', [('Centrar', 'Con el Arduino desconectado, conecten un servo directo al Arduino: café → GND, rojo → 5V, naranja → pin 9.')], c, p, 0, 1.1),
        escena_3d('centrar', [('Centrar', 'Llamen al docente: conecta el USB y sube un programa corto que deja el servo en el centro (90°). El servo gira un poquito y se queda quieto.')], c, p, 1.1, 5.5),
        escena_3d('centrar', [('Centrar', 'Desconecten el USB, cambien al siguiente servo y vuelvan a conectar el USB: el programa ya está en el Arduino y centra el nuevo servo.'),
                              ('Centrar', 'Centren así tres servos y pónganles una etiqueta de cinta: B (base), H (hombro) y C (codo).')], c, p, 5.5, 10.5),
        escena_3d('centrar', [('Pinza', 'El de la pinza va en 60° (pinza a medio abrir): el docente sube el programa con 60 y el cuarto servo conectado. Pónganle la etiqueta P.'),
                              ('Importante', 'Desde ahora, no giren los ejes con la mano.')], c, p, 10.5),
        escena_3d('servo_base', [('Base', 'Coloquen el servo B en la base, con el eje hacia arriba, y atornillen sus pestañas sobre los dos agujeros pequeños del borde.')], c, p, 0, 4.5),
        escena_3d('servo_base', [('Base', 'Pasen los cables por el hueco sin doblarlos fuerte. Aprieten sin forzar: el plástico se puede romper.')], c, p, 4.5),
        escena_3d('plato', [('Plato', 'Atornillen un brazo (horn) debajo del plato giratorio, con su agujero central justo debajo del agujero central del plato.')], c, p, 0, 4.3),
        escena_3d('plato', [('Plato', 'Encajen el plato en el eje del servo con la pared mirando al frente (hacia donde estará quien maneja la garra) y pongan el tornillo central sin apretar demasiado.')], c, p, 4.3),
        escena_3d('servo_hombro', [('Hombro', 'Servo del hombro (H): colóquenlo en la ventana de la pared del plato, con el eje hacia afuera, y atornillen sus pestañas en los dos agujeros de los lados.')], c, p),
        escena_3d('hombro', [('Hombro', 'Eslabón del hombro: atornillen un brazo del servo al agujero redondo del extremo (no a la ventana).')], c, p, 0, 3.6),
        escena_3d('hombro', [('Hombro', 'Encájenlo en el eje del servo H con el eslabón apuntando hacia arriba y pongan el tornillo central.')], c, p, 3.6),
        escena_3d('servo_codo', [('Codo', 'Servo del codo (C): colóquenlo en la ventana de la otra punta del eslabón del hombro y atornillen sus pestañas.')], c, p),
        escena_3d('codo', [('Codo', 'Eslabón del codo: igual que el del hombro, en el eje del servo C, pero apuntando al frente (acostado hacia adelante).')], c, p),
        escena_3d('revisar_L', [('Revisa', 'Sin conectar nada, el brazo queda como una L: el eslabón del hombro de pie y el del codo hacia adelante.')], c, p),
        escena_3d('engranes', [('Pinza', 'Lijen un poco los dientes de los engranes si no giran suave al juntarlos con la mano.')], c, p),
        escena_3d('servo_pinza', [('Pinza', 'Servo de la pinza (P): colóquenlo en la ventana de la placa de la pinza y atornillen las pestañas.')], c, p),
        escena_3d('motriz', [('Pinza', 'Engrane motriz: atornillen un brazo del servo debajo de su agujero central…')], c, p, 0, 3.6),
        escena_3d('motriz', [('Pinza', '…y encájenlo en el eje con las mandíbulas medio abiertas. Pongan el tornillo central.')], c, p, 3.6),
        escena_3d('seguidor', [('Pinza', 'Engrane seguidor: pasen el tornillo M3 por su agujero y por el de la placa, con la tuerca del otro lado.')], c, p, 0, 5.5),
        escena_3d('seguidor', [('Pinza', 'Antes de apretar, gírenlo para que su mandíbula quede en espejo con la otra. Debe girar libre con el dedo.')], c, p, 5.5),
        escena_3d('unir_pinza', [('Pinza', 'Unan la placa de la pinza al extremo del eslabón del codo, con los tornillos que indique el docente.')], c, p),
        escena_3d('final1', [('¡Listo!', 'La garra está armada, con los cuatro servos centrados y montados. El circuito se conecta en la Parte 2.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
    ]


def parte2_garra():
    c, p = COLORES[2], 'Parte 2 · Conectamos el circuito'
    s = lambda n, txt, *extra: ('Paso ' + str(n), txt, *extra)
    return 'Garra robótica - Parte 2 - Conectamos el circuito', [
        escena_logo(c),
        escena_tarjeta('Garra robótica', 'Parte 2 · Conectamos el circuito', c, p, dur=3.5, grande=True),
        escena_tarjeta(*PRIMERO_COMPLETO, c, p),
        escena_lista('Necesitamos', ['Garra armada (Parte 1), con los cuatro servos etiquetados B, H, C y P',
                                     'Arduino UNO, protoboard, cables macho–macho, 4 potenciómetros de 10 kΩ y 1 pulsador',
                                     'Fuente (cargador) de 5 V con plug de 5,5 × 2,1 mm y un conector jack hembra con tornillos',
                                     'Destornillador pequeño y cinta para etiquetas',
                                     'El circuito simulado abierto en Tinkercad (Guía 6)'], c, p),
        escena_tarjeta('Regla de oro', 'Todo el sábado, el USB desconectado y la fuente desenchufada. Los cables se ponen y se cambian solo sin corriente.', c, p),
        escena_tarjeta('Los diagramas', 'Lo que ya conectaron se ve gris claro; lo nuevo de cada paso, a todo color.\nA27 es la letra A en el número 27; D3 es el pin 3 del Arduino, A0 es el pin A0 (abajo, en ANALOG IN) y fila − es cualquier agujero de una fila −.', c, p),
        escena_tarjeta('Los diagramas', 'Los cables con la punta de cobre van atornillados en el jack.\nEl dibujo no muestra dónde va cada pieza: los servos se quedan en la garra; sus cables llegan hasta la protoboard.', c, p),
        escena_imagen('IMAGEN 9.10A.png', [('El circuito', 'Este es el circuito completo: la fuente de 5 V en las filas de arriba, el Arduino en las de abajo, el GND común, los 4 servos, las 4 perillas y el pulsador.')], c, p),
        escena_tarjeta('Las dos fuentes', 'Cuatro servos piden más corriente de la que da el Arduino: por eso usan una fuente de 5 V aparte.\nLas filas + y − de arriba llevan la fuente (los 4 servos); las de abajo, el 5V y el GND del Arduino (las 4 perillas y el pulsador).', c, p),
        escena_tarjeta('GND común', 'Un cable entre las dos filas − es el GND común.\nNunca se unen las dos filas +: una tiene los 5 V de la fuente y la otra los del Arduino.', c, p),
        escena_3d('mesa', [('La mesa', 'El Arduino y la protoboard van sobre la mesa, delante de la garra, con las filas de arriba (las de la fuente y los servos) hacia la garra.')], c, p),
        escena_circuito(1, [s(1, 'El Arduino. Un cable negro del GND a la fila − de abajo…'),
                            s(1, '…y uno rojo del 5V a la fila + de abajo.')], c, p, carpeta=GAR),
        escena_3d('paso1', [s(1, '5V → fila + de abajo y GND → fila − de abajo.')], c, p),
        escena_circuito(2, [s(2, 'La fuente de 5 V se enchufa en el jack hembra, que tiene dos tornillos marcados + y −. Para meter un cable: aflojen el tornillo, metan la punta pelada y aprieten.'),
                            s(2, 'Un cable del tornillo − del jack a la fila − de arriba…'),
                            s(2, '…y uno del tornillo + a la fila + de arriba.')], c, p, carpeta=GAR),
        escena_3d('paso2', [s(2, 'El jack hembra, con la fuente todavía desenchufada: + → fila + de arriba y − → fila − de arriba.')], c, p),
        escena_circuito(3, [s(3, 'GND común. Nunca unan las dos filas +.'),
                            s(3, 'Un cable de la fila − de arriba a la fila − de abajo.')], c, p, carpeta=GAR),
        escena_3d('paso3', [s(3, 'El GND común une las dos filas −. Las filas + no se unen.')], c, p),
        escena_tarjeta('Los servos', 'Cada servo tiene un conector de 3 (café, rojo y naranja). Metan tres cables macho–macho en su conector:\ncafé → fila − de arriba, rojo → fila + de arriba y naranja → su pin.', c, p),
        escena_circuito(4, [s(4, 'Servo de la base (B).'), s(4, 'Café → fila − de arriba,'), s(4, 'rojo → fila + de arriba…'),
                            s(4, '…y naranja → D3.')], c, p, carpeta=GAR),
        escena_3d('paso4', [s(4, 'El cable del servo B baja por la garra hasta su conector. Café → fila −, rojo → fila + de arriba y naranja → D3.')], c, p),
        escena_circuito(5, [s(5, 'Servo del hombro (H).'), s(5, 'Café → fila − de arriba,'), s(5, 'rojo → fila + de arriba…'),
                            s(5, '…y naranja → D5.')], c, p, carpeta=GAR),
        escena_3d('paso5', [s(5, 'Servo H: café → fila −, rojo → fila + de arriba y naranja → D5.')], c, p),
        escena_circuito(6, [s(6, 'Servo del codo (C).'), s(6, 'Café → fila − de arriba,'), s(6, 'rojo → fila + de arriba…'),
                            s(6, '…y naranja → D6.')], c, p, carpeta=GAR),
        escena_3d('paso6', [s(6, 'Servo C: café → fila −, rojo → fila + de arriba y naranja → D6.')], c, p),
        escena_circuito(7, [s(7, 'Servo de la pinza (P).'), s(7, 'Café → fila − de arriba,'), s(7, 'rojo → fila + de arriba…'),
                            s(7, '…y naranja → D9.')], c, p, carpeta=GAR,
                        revisa=('Revisa', 'Ningún servo va en el 5V del Arduino: todos toman la energía de las filas de arriba.')),
        escena_3d('paso7', [s(7, 'Servo P: café → fila −, rojo → fila + de arriba y naranja → D9.')], c, p),
        escena_tarjeta('Las perillas', 'Cada perilla tiene 3 patas: la de la izquierda va a la fila + de abajo, la del centro a su pin y la de la derecha a la fila − de abajo.', c, p),
        escena_circuito(8, [s(8, 'Claven las cuatro perillas en la mitad de abajo, con las patas en la fila F: pinza en F4–F8, codo en F10–F14, hombro en F16–F20 y base en F22–F26.'),
                            s(8, 'Pinza. Desde la fila J, la pata izquierda → fila + de abajo,'), s(8, 'la derecha → fila − de abajo…'),
                            s(8, '…y la del centro → A3.'),
                            s(8, 'Codo: izquierda → fila +,'), s(8, 'derecha → fila −,'), s(8, 'centro → A2.'),
                            s(8, 'Hombro: izquierda → fila +,'), s(8, 'derecha → fila −,'), s(8, 'centro → A1.'),
                            s(8, 'Base: izquierda → fila +,'), s(8, 'derecha → fila −,'), s(8, 'centro → A0.')], c, p, carpeta=GAR,
                        revisa=('Paso 8', 'Márquenlas con cinta, en el mismo orden que los servos del dibujo.')),
        escena_3d('paso8', [s(8, 'Las cuatro perillas: pinza, codo, hombro y base, de izquierda a derecha.')], c, p),
        escena_circuito(9, [s(9, 'El pulsador va sobre la canaleta del centro, con sus patas en E27, F27, E29 y F29.'),
                            s(9, 'Un cable de A27 al pin D2.', 'invertir'),
                            s(9, 'Un cable de J29 a la fila − de abajo: es la pata en diagonal.')], c, p, carpeta=GAR),
        escena_3d('paso9', [s(9, 'A27 → D2 y J29 → fila − de abajo.')], c, p),
        escena_tarjeta('Revisión', 'Con la simulación de Tinkercad abierta, una persona lee cada conexión y la otra sigue el cable con el dedo:\njack + / − → filas + / − de arriba; Arduino 5V / GND → filas + / − de abajo; GND común entre las dos filas −.', c, p),
        escena_tarjeta('Revisión', 'Servos: rojo → fila + de arriba, café → fila − de arriba y naranja a su pin: base D3, hombro D5, codo D6, pinza D9.\nPerillas: izquierda → fila + de abajo, centro a su pin (base A0, hombro A1, codo A2, pinza A3), derecha → fila − de abajo. Pulsador: D2 y la pata en diagonal → fila −.', c, p),
        escena_3d('final2', [('¡Listo!', 'Las dos fuentes con el GND común, los cuatro servos, las cuatro perillas y el pulsador están conectados. El USB y la fuente siguen desconectados.')], c, p),
        escena_tarjeta('Siguiente', 'Parte 3 · Subimos el programa', c, p, dur=3.5, grande=True),
    ]


def parte3_garra():
    c, p = COLORES[3], 'Parte 3 · Subimos el programa'
    return 'Garra robótica - Parte 3 - Subimos el programa', [
        escena_logo(c),
        escena_tarjeta('Garra robótica', 'Parte 3 · Subimos el programa', c, p, dur=3.5, grande=True),
        escena_tarjeta(*PRIMERO_COMPLETO, c, p),
        escena_lista('Necesitamos', ['Garra con el circuito conectado y revisado (Parte 2)',
                                     'Computadora con Arduino IDE y el cable USB del Arduino',
                                     'La fuente de 5 V',
                                     'Su archivo equipo_NOMBRE_rutina.txt (Guía 6) y el circuito simulado abierto en Tinkercad'], c, p),
        escena_imagen('IMAGEN 10.1A.png', [('Arduino IDE', 'Es el programa que pasa el código de la computadora al Arduino.'),
                                           ('Arduino IDE', 'Verificar revisa que el programa no tenga errores, Subir lo pasa al Arduino por el cable USB y el selector de placa dice qué Arduino está conectado y en qué puerto.'),
                                           ('Arduino IDE', 'El Monitor serie (la lupa, arriba a la derecha) muestra lo que el Arduino escribe. Abajo, en el cuadro de mensajes, aparecen los avisos y los errores.')],
                      c, p, zoom=(0.5, 0.3, 1.0), zoom_en=4.2, fondo=FONDO),
        escena_3d('usb', [('Paso 1', 'Con la fuente desenchufada, conecten el USB del Arduino a la computadora. Se enciende la luz ON del Arduino.')], c, p),
        escena_imagen('IMAGEN 10.2A.png', [('Paso 2', 'Toquen el selector de placa y luego Seleccione otra placa y puerto…'),
                                           ('Paso 3', 'En Placas escriban uno y elijan Arduino UNO. En Puertos elijan el que dice COM y un número. Toquen Aceptar.'),
                                           ('Revisa', 'Si no aparece ningún puerto, prueben otro puerto USB de la computadora o avisen al docente.')],
                      c, p, zoom=(0.45, 0.42, 0.8), zoom_en=3.6, fondo=FONDO),
        escena_tarjeta('El programa final', 'Abran equipo_NOMBRE_rutina.txt (si están en otra computadora, descárguenlo del recuadro de la Guía 6) y copien todo.\nPéguenlo en un programa nuevo de Arduino IDE y guárdenlo como equipo_NOMBRE_rutina.', c, p),
        escena_imagen('IMAGEN 10.3A.png', [('Verificar', 'Toquen Verificar (la palomita): debe aparecer el aviso Compilación completada.')],
                      c, p, zoom=(0.6, 0.8, 0.8), zoom_en=1.6, fondo=FONDO),
        escena_imagen('IMAGEN 10.4A.png', [('Subir', 'Toquen Subir (la flecha), el botón que está al lado de Verificar, y esperen a que el cuadro de mensajes diga que terminó, sin letras rojas.')],
                      c, p, base=(0.5, 0.5, 1.05), zoom=(0.2, 0.5, 0.6), zoom_en=0.8, fondo=FONDO),
        escena_3d('fuente', [('Fuente', 'Después enchufen la fuente de 5 V al tomacorriente y a su jack hembra.')], c, p),
        escena_tarjeta('Probar las perillas', 'Prueben una perilla a la vez, despacio. Si una pieza va a chocar, suelten la perilla. Si algo hace ruido raro o se calienta, desenchufen la fuente.\nTodavía no presionen el botón: las posiciones de la rutina se corrigen en la Guía 11.', c, p),
        escena_3d('perillas', [('Prueba', 'Una perilla a la vez, despacio: primero la de la base…', 0.0),
                               ('Prueba', '…luego la del hombro…', 6.3), ('Prueba', '…la del codo…', 12.7),
                               ('Prueba', '…y la de la pinza.', 19.0)], c, p),
        escena_tarjeta('Si gira al revés', 'Si una articulación gira al revés de la perilla, intercambien los dos últimos números de su leer(), como en la Guía 4.\nEjemplo: leer(A1, 165, 15).', c, p),
        escena_tarjeta('Monitor serie', 'Abran el Monitor serie (la lupa, arriba a la derecha) a 9600 baudios: deben aparecer los cuatro ángulos, y cambian al girar las perillas.', c, p),
        escena_tarjeta('Si algo falla', 'Si algo no funciona igual que en el simulador, el código está bien: revisen el cable de ese componente comparándolo con Tinkercad y con el diagrama de la Guía 9.\nDesenchufen la fuente y desconecten el USB antes de cambiar un cable.', c, p),
        escena_3d('final', [('¡Listo!', 'La garra completa se mueve con las cuatro perillas.'),
                            ('Antes de irse', 'Suban su código de Arduino (.ino) a la plataforma. Desenchufen la fuente y el USB.', 5.0)], c, p),
        escena_tarjeta('¡Listo!', 'La garra robótica funciona', c, p, dur=4, grande=True),
    ]


def hacer(nombre, escenas):
    os.makedirs(SALIDA, exist_ok=True)
    total = sum(d for d, _ in escenas)
    musica = os.path.join(SALIDA, nombre + ' - musica.wav')
    subprocess.run([sys.executable, os.path.join(AQUI, 'musica.py'), str(total + 1), musica, str(len(nombre))], check=True)
    mp4 = os.path.join(SALIDA, nombre + '.mp4')
    escala = 'scale=960:540' if RAPIDO else 'null'
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', musica, '-filter_complex', f'[0:v]{escala}[v];[1:a]volume=0.55,afade=t=out:st={total - 3:.2f}:d=3[a]',
                           '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast' if RAPIDO else 'medium',
                           '-crf', '28' if RAPIDO else '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                           '-shortest', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    previo = None
    for i, (dur, cuadro) in enumerate(escenas):
        n = int(round(dur * FPS))
        for k in range(n):
            t = k / FPS
            if RAPIDO and k % 3 and previo is not None:
                ff.stdin.write(previo)
                continue
            img = cuadro(t)
            if t < 0.3 and i > 0:
                img = Image.blend(Image.new('RGB', (W, H), (255, 255, 255)), img, suave(t / 0.3))
            previo = img.tobytes()
            ff.stdin.write(previo)
    ff.stdin.close()
    ff.wait()
    os.remove(musica)
    print('VIDEO', mp4, f'{total:.1f} s')


def muestras(nombre, escenas):
    """Hoja con cuadros de cada escena (a 1/3 y 3/4 de su duración), para revisar sin hacer el video."""
    cuadros = []
    for d, c in escenas:
        for f in (0.35, 0.8):
            cuadros.append(c(d * f).resize((480, 270)))
    hoja = Image.new('RGB', (480 * 4, 270 * math.ceil(len(cuadros) / 4)), 'white')
    for i, c in enumerate(cuadros):
        hoja.paste(c, ((i % 4) * 480, (i // 4) * 270))
    os.makedirs(SALIDA, exist_ok=True)
    hoja.save(os.path.join(SALIDA, nombre + ' - muestras.png'))
    print('MUESTRAS', nombre, ' | '.join(f'{d:.1f}' for d, _ in escenas), '| total', round(sum(d for d, _ in escenas), 1))


GUIONES = ({'1': parte1_doble, '2': parte2_doble, '3': parte3_doble} if DOBLE else
           {'1': parte1_banda, '2': parte2_banda, '3': parte3_banda} if BANDA_C else
           {'1': parte1_invernadero, '2': parte2_invernadero, '3': parte3_invernadero} if INVERNADERO else
           {'1': parte1_futbol, '2': parte2_futbol, '3': parte3_futbol} if FUTBOL else
           {'1': parte1_puente, '2': parte2_puente, '3': parte3_puente} if PUENTE else
           {'1': parte1_robot, '2': parte2_robot, '3': parte3_robot, '4': parte4_robot} if ROBOT else
           {'1': parte1_garra, '2': parte2_garra, '3': parte3_garra} if GARRA else
           {'1': parte1, '2': parte2, '3': parte3})
if __name__ == '__main__':
    for clave in PARTES or ['1', '2', '3']:
        nombre, escenas = GUIONES[clave]()
        (muestras if SOLO_MUESTRAS else hacer)(nombre, escenas)
