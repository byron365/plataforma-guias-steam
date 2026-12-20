# Pantallas de un celular Android dibujadas con Pillow para la Parte 4 del robot (instalar la app, emparejar el HC-05
# y manejar). Cada función devuelve la pantalla (480 × 960 px) y, si hace falta, dónde se toca.
# La app es la de las guías 6 y 7 con app: título Robot con app, el botón Conectar con el robot, el Estado, los cuatro
# botones en cruz, Velocidad con su deslizador (100 a 255, empieza en 180), Batería, Distancia y Orden.
# Los textos de Android son los de un celular en español; cambian un poco según la marca.
import math
import os
from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO = 480, 960
FUENTES = r'C:\Windows\Fonts'
AZUL_APP = (63, 81, 181)          # el color de la barra de las apps de App Inventor
AZUL_ANDROID = (26, 115, 232)
TINTA = (32, 33, 36)
GRIS = (95, 99, 104)
LINEA = (218, 220, 224)


def f(tam, negrita=False):
    return ImageFont.truetype(os.path.join(FUENTES, 'seguisb.ttf' if negrita else 'segoeui.ttf'), tam)


def lienzo(fondo=(255, 255, 255)):
    im = Image.new('RGB', (ANCHO, ALTO), fondo)
    d = ImageDraw.Draw(im)
    barra_estado(d, oscura=fondo[0] < 100)
    return im, d


def barra_estado(d, oscura=False):
    col = (255, 255, 255) if oscura else TINTA
    d.text((22, 17), '10:30', font=f(18, True), fill=col, anchor='lm')
    d.rectangle((420, 10, 446, 24), outline=col, width=2)
    d.rectangle((423, 13, 440, 21), fill=col)
    d.rectangle((447, 14, 450, 20), fill=col)
    for i in range(4):
        d.rectangle((390 + i * 6, 22 - i * 4, 393 + i * 6, 24), fill=col)


def barra_titulo(d, texto, color=(255, 255, 255), tinta=TINTA, atras=True):
    d.rectangle((0, 34, ANCHO, 100), fill=color)
    x = 24
    if atras:
        d.text((24, 67), '←', font=f(30), fill=tinta, anchor='lm')
        x = 70
    d.text((x, 67), texto, font=f(25, True), fill=tinta, anchor='lm')


def boton_texto(d, x, y, texto, color=AZUL_ANDROID, negrita=True, tam=21):
    d.text((x, y), texto, font=f(tam, negrita), fill=color, anchor='mm')


def interruptor(d, x, y, activo):
    if activo:
        d.rounded_rectangle((x - 26, y - 13, x + 26, y + 13), radius=13, fill=(138, 180, 248))
        d.ellipse((x + 2, y - 15, x + 32, y + 15), fill=AZUL_ANDROID)
    else:
        d.rounded_rectangle((x - 26, y - 13, x + 26, y + 13), radius=13, fill=(189, 193, 198))
        d.ellipse((x - 32, y - 15, x - 2, y + 15), fill=(241, 243, 244), outline=(160, 160, 160))


def oscurecer(im, a=0.45):
    return Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), a)


def dialogo(im, titulo, texto, botones, alto=None):
    """Cuadro de diálogo de Android sobre la pantalla oscurecida. botones: [(texto, x)]. Devuelve la imagen y la y de
    los botones."""
    im = oscurecer(im)
    d = ImageDraw.Draw(im)
    lineas = partir(texto, f(20), 360)
    h = alto or (80 + (36 if titulo else 0) + len(lineas) * 28 + 70)
    y0 = (ALTO - h) // 2
    d.rounded_rectangle((40, y0, ANCHO - 40, y0 + h), radius=26, fill=(255, 255, 255))
    y = y0 + 36
    if titulo:
        d.text((ANCHO // 2, y), titulo, font=f(24, True), fill=TINTA, anchor='mm')
        y += 44
    for linea in lineas:
        d.text((ANCHO // 2, y), linea, font=f(20), fill=GRIS, anchor='mm')
        y += 28
    yb = y0 + h - 36
    for texto_b, x in botones:
        boton_texto(d, x, yb, texto_b)
    return im, d, yb


def partir(texto, letra, ancho):
    lineas, actual = [], ''
    for palabra in texto.split():
        prueba = (actual + ' ' + palabra).strip()
        if actual and letra.getlength(prueba) > ancho:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    return lineas + ([actual] if actual else [])


def icono_app(d, x, y, s=56):
    """El ícono de la app (propio: un robot en un cuadro azul)."""
    d.rounded_rectangle((x, y, x + s, y + s), radius=s // 4, fill=AZUL_APP)
    d.rounded_rectangle((x + s * 0.22, y + s * 0.3, x + s * 0.78, y + s * 0.7), radius=4, fill=(255, 255, 255))
    for cx in (0.38, 0.62):
        d.ellipse((x + s * cx - 4, y + s * 0.44, x + s * cx + 4, y + s * 0.52), fill=AZUL_APP)
    d.line((x + s / 2, y + s * 0.3, x + s / 2, y + s * 0.18), fill=(255, 255, 255), width=3)
    d.ellipse((x + s / 2 - 4, y + s * 0.12, x + s / 2 + 4, y + s * 0.2), fill=(255, 255, 255))


def icono_bt(d, x, y, col=GRIS):
    """El símbolo de Bluetooth, centrado a la izquierda en (x, y)."""
    a, b = x + 8, x + 18
    pts = [(x, y - 7), (b, y + 7), (a + 2, y + 15), (a + 2, y - 15), (b, y - 7), (x, y + 7)]
    d.line(pts, fill=col, width=3, joint='curve')


def icono_engrane(d, x, y, col=GRIS):
    for k in range(8):
        an = k * math.pi / 4
        d.line((x + 7 * math.cos(an), y + 7 * math.sin(an), x + 12 * math.cos(an), y + 12 * math.sin(an)), fill=col, width=4)
    d.ellipse((x - 8, y - 8, x + 8, y + 8), outline=col, width=4)


# ---------------- instalar ----------------
APK = 'equipo_NOMBRE_robot.apk'


def archivos():
    im, d = lienzo()
    barra_titulo(d, 'Descargas')
    d.text((24, 130), 'Hoy', font=f(18, True), fill=GRIS, anchor='lm')
    d.rounded_rectangle((24, 160, 80, 216), radius=10, fill=(61, 220, 132))
    d.text((52, 188), 'APK', font=f(16, True), fill=(255, 255, 255), anchor='mm')
    d.text((98, 176), APK, font=f(20, True), fill=TINTA, anchor='lm')
    d.text((98, 202), '3,8 MB · hace un momento', font=f(17), fill=GRIS, anchor='lm')
    d.line((24, 236, ANCHO - 24, 236), fill=LINEA, width=1)
    return im, (240, 188)


def aviso_desconocidas():
    im, _ = archivos()
    im, d, yb = dialogo(im, 'Instalar apps desconocidas',
                        'Por tu seguridad, tu teléfono no tiene permiso para instalar apps desconocidas de esta fuente.',
                        [('Cancelar', 190), ('Ajustes', 330)])
    return im, (330, yb)


def permitir_fuente(activo):
    im, d = lienzo()
    barra_titulo(d, 'Instalar apps desconocidas')
    d.rounded_rectangle((24, 130, 72, 178), radius=12, fill=(66, 133, 244))
    d.rectangle((36, 146, 60, 164), fill=(255, 255, 255))
    d.rectangle((36, 142, 46, 146), fill=(255, 255, 255))
    d.text((90, 154), 'Archivos', font=f(22, True), fill=TINTA, anchor='lm')
    d.line((24, 206, ANCHO - 24, 206), fill=LINEA)
    d.text((24, 250), 'Permitir de esta fuente', font=f(21), fill=TINTA, anchor='lm')
    interruptor(d, 420, 250, activo)
    d.text((24, 300), 'Tu teléfono y tus datos personales', font=f(16), fill=GRIS, anchor='lm')
    d.text((24, 322), 'son más vulnerables a las apps desconocidas.', font=f(16), fill=GRIS, anchor='lm')
    return im, (420, 250)


def instalador(fase, progreso=0.0):
    im, _ = archivos()
    im = oscurecer(im)
    d = ImageDraw.Draw(im)
    y0, h = 330, 300
    d.rounded_rectangle((40, y0, ANCHO - 40, y0 + h), radius=26, fill=(255, 255, 255))
    icono_app(d, 70, y0 + 34, 52)
    d.text((138, y0 + 60), 'Robot con app', font=f(23, True), fill=TINTA, anchor='lm')
    if fase == 'pregunta':
        d.text((70, y0 + 140), '¿Quieres instalar esta app?', font=f(21), fill=GRIS, anchor='lm')
        boton_texto(d, 230, y0 + h - 40, 'Cancelar')
        boton_texto(d, 370, y0 + h - 40, 'Instalar')
        return im, (370, y0 + h - 40)
    if fase == 'instalando':
        d.text((70, y0 + 140), 'Instalando…', font=f(21), fill=GRIS, anchor='lm')
        d.rounded_rectangle((70, y0 + 190, ANCHO - 70, y0 + 198), radius=4, fill=(232, 240, 254))
        d.rounded_rectangle((70, y0 + 190, 70 + (ANCHO - 140) * max(0.03, progreso), y0 + 198), radius=4, fill=AZUL_ANDROID)
        return im, None
    d.text((70, y0 + 140), 'App instalada.', font=f(21), fill=GRIS, anchor='lm')
    boton_texto(d, 250, y0 + h - 40, 'Listo')
    boton_texto(d, 370, y0 + h - 40, 'Abrir')
    return im, (370, y0 + h - 40)


def permiso_cercanos():
    im = app({})
    im, d, _ = dialogo(im, None, '', [], alto=330)
    y0 = (ALTO - 330) // 2
    for r in (6, 13, 20):
        d.ellipse((ANCHO // 2 - r, y0 + 40 - r, ANCHO // 2 + r, y0 + 40 + r), outline=AZUL_ANDROID, width=3)
    for i, linea in enumerate(partir('¿Permitir que Robot con app encuentre dispositivos cercanos, se conecte a ellos '
                                     'y determine su posición relativa?', f(21, True), 360)):
        d.text((ANCHO // 2, y0 + 90 + i * 30), linea, font=f(21, True), fill=TINTA, anchor='mm')
    for i, texto in enumerate(('Permitir', 'No permitir')):
        yb = y0 + 230 + i * 56
        d.rounded_rectangle((70, yb - 22, ANCHO - 70, yb + 22), radius=22, fill=(232, 240, 254))
        boton_texto(d, ANCHO // 2, yb, texto, tam=20)
    return im, (ANCHO // 2, y0 + 230)


# ---------------- Bluetooth ----------------
def ajustes_bt(encendido, fase='lista'):
    """fase: 'buscando' (sin el HC-05 todavía), 'lista' (aparece el HC-05) o 'vinculado'."""
    im, d = lienzo()
    barra_titulo(d, 'Bluetooth')
    d.rounded_rectangle((24, 122, ANCHO - 24, 182), radius=30, fill=(232, 240, 254) if encendido else (241, 243, 244))
    d.text((50, 152), 'Usar Bluetooth', font=f(22, True), fill=TINTA, anchor='lm')
    interruptor(d, 410, 152, encendido)
    toque = (410, 152)
    if not encendido:
        return im, toque
    y = 220
    if fase == 'vinculado':
        d.text((24, y), 'Dispositivos vinculados', font=f(17, True), fill=AZUL_ANDROID, anchor='lm')
        y += 44
        icono_bt(d, 28, y)
        d.text((70, y), 'HC-05', font=f(22), fill=TINTA, anchor='lm')
        icono_engrane(d, ANCHO - 42, y)
        y += 60
    d.text((24, y), 'Dispositivos disponibles', font=f(17, True), fill=AZUL_ANDROID, anchor='lm')
    if fase == 'buscando':
        d.text((ANCHO - 30, y), 'Buscando…', font=f(16), fill=GRIS, anchor='rm')
    y += 44
    if fase in ('lista', 'buscando'):
        otros = ['Audífonos'] + (['HC-05'] if fase == 'lista' else [])
        for nombre in otros:
            icono_bt(d, 28, y)
            d.text((70, y), nombre, font=f(22), fill=TINTA, anchor='lm')
            if nombre == 'HC-05':
                toque = (140, y)
            y += 56
    return im, toque


def pin_hc05(pin):
    im, _ = ajustes_bt(True, 'lista')
    im, d, yb = dialogo(im, '¿Vincular con HC-05?', 'Suele ser 0000 o 1234.', [('Cancelar', 190), ('Vincular', 330)],
                        alto=290)
    y0 = (ALTO - 290) // 2
    d.text((70, y0 + 140), 'PIN', font=f(16, True), fill=AZUL_ANDROID, anchor='lm')
    d.text((70, y0 + 172), pin + ('|' if len(pin) < 4 else ''), font=f(24), fill=TINTA, anchor='lm')
    d.line((70, y0 + 192, ANCHO - 70, y0 + 192), fill=AZUL_ANDROID, width=2)
    return im, (330, yb)


# ---------------- la app ----------------
FILAS = {'Adelante': (240, 270), 'Izquierda': (115, 350), 'Derecha': (365, 350), 'Atrás': (240, 430)}
CONECTAR = (240, 140)


def app(e):
    """e: {'estado', 'boton' (el presionado), 'vel', 'vel_texto' (si ya se movió el deslizador), 'bat', 'dist',
    'orden'}."""
    im, d = lienzo()
    d.rectangle((0, 34, ANCHO, 100), fill=AZUL_APP)
    d.text((24, 67), 'Robot con app', font=f(25, True), fill=(255, 255, 255), anchor='lm')
    x, y = CONECTAR
    d.rounded_rectangle((x - 150, y - 28, x + 150, y + 28), radius=6, fill=(224, 224, 224))
    d.text((x, y), 'Conectar con el robot', font=f(20, True), fill=TINTA, anchor='mm')
    d.text((240, 200), e.get('estado', 'Desconectado'), font=f(21), fill=TINTA, anchor='mm')
    for nombre, (bx, by) in FILAS.items():
        presionado = e.get('boton') == nombre
        d.rounded_rectangle((bx - 72, by - 32, bx + 72, by + 32), radius=6,
                            fill=(158, 158, 158) if presionado else (224, 224, 224))
        d.text((bx, by), nombre, font=f(20, True), fill=TINTA, anchor='mm')
    vel = e.get('vel', 180)
    d.text((240, 500), f'Velocidad: {vel}' if e.get('vel_texto') else 'Velocidad', font=f(21), fill=TINTA, anchor='mm')
    x0, x1, ys = 70, 410, 545
    xp = x0 + (x1 - x0) * (vel - 100) / 155
    d.line((x0, ys, x1, ys), fill=(189, 189, 189), width=6)
    d.line((x0, ys, xp, ys), fill=(255, 64, 129), width=6)
    d.ellipse((xp - 13, ys - 13, xp + 13, ys + 13), fill=(255, 64, 129))
    bat = e.get('bat')
    if bat is None:
        d.text((240, 600), 'Batería: -- V', font=f(21), fill=TINTA, anchor='mm')
    elif float(bat) < 6.8:
        d.text((240, 600), f'¡BATERÍA BAJA! {bat} V', font=f(21), fill=(230, 0, 0), anchor='mm')
    else:
        d.text((240, 600), f'Batería: {bat} V', font=f(21), fill=TINTA, anchor='mm')
    dist = e.get('dist')
    d.text((240, 645), f'Distancia: {dist if dist is not None else "--"} cm', font=f(21), fill=TINTA, anchor='mm')
    d.text((240, 690), e.get('orden', 'M,0,0'), font=f(21), fill=TINTA, anchor='mm')
    return im


def lista_conectar():
    """La lista del SelectorDeLista: dirección y nombre de cada dispositivo vinculado."""
    im, d = lienzo()
    d.rectangle((0, 34, ANCHO, 100), fill=AZUL_APP)
    d.text((24, 67), 'Robot con app', font=f(25, True), fill=(255, 255, 255), anchor='lm')
    d.text((24, 150), '98:D3:61:F5:C2:10 HC-05', font=f(22), fill=TINTA, anchor='lm')
    d.line((0, 190, ANCHO, 190), fill=LINEA)
    d.text((24, 230), '41:42:5A:7C:10:03 Audífonos', font=f(22), fill=TINTA, anchor='lm')
    d.line((0, 270, ANCHO, 270), fill=LINEA)
    return im, (200, 150)


def inicio():
    """La pantalla de inicio (después de cerrar la app)."""
    im = Image.new('RGB', (ANCHO, ALTO))
    d = ImageDraw.Draw(im)
    for yy in range(ALTO):
        k = yy / ALTO
        d.line((0, yy, ANCHO, yy), fill=(int(40 + 40 * k), int(70 + 60 * k), int(120 + 50 * k)))
    barra_estado(d, oscura=True)
    d.text((ANCHO // 2, 200), '10:30', font=f(72, True), fill=(255, 255, 255), anchor='mm')
    for i, (nombre, col) in enumerate((('Cámara', (234, 67, 53)), ('Archivos', (66, 133, 244)), ('Ajustes', (95, 99, 104)))):
        x = 40 + i * 110
        d.rounded_rectangle((x, 700, x + 60, 760), radius=16, fill=col)
        d.text((x + 30, 780), nombre, font=f(16), fill=(255, 255, 255), anchor='mm')
    icono_app(d, 370, 700, 60)
    d.text((400, 780), 'Robot con app', font=f(16), fill=(255, 255, 255), anchor='mm')
    return im
