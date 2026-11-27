# Pone fondo blanco y etiquetas (texto a los lados con una línea hasta cada parte) al render de garra_armada_render.py.
# Uso: python garra_armada_etiquetas.py <render .png> <salida .png>
import sys, os, json
from PIL import Image, ImageDraw, ImageFont

entrada, salida = sys.argv[1], sys.argv[2]
puntos = json.load(open(os.path.splitext(entrada)[0] + '.json', encoding='utf-8'))
render = Image.open(entrada).convert('RGBA')
# Recortar el aire alrededor de la garra
x0, y0, x1, y1 = render.getbbox()
render = render.crop((x0 - 20, y0 - 20, x1 + 20, y1 + 20))
dx, dy = 20 - x0, 20 - y0
MARGEN = 330
lienzo = Image.new('RGB', (render.width + 2 * MARGEN, render.height + 40), (250, 250, 250))
lienzo.paste(render, (MARGEN, 20), render)
d = ImageDraw.Draw(lienzo)
f = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 22)

# Qué etiquetas van a la izquierda y cuáles a la derecha
izquierda = ['Eslabón del codo', 'Servo del codo', 'Eslabón del hombro', 'Servo del hombro', 'Plato giratorio', 'Servo de la base (adentro)',
             'Base con plato de apoyo']
derecha = ['Placa de la pinza', 'Engrane seguidor', 'Engrane motriz', 'Mandíbulas']
alto = lienzo.height


def poner(nombres, lado, junto=False):
    # junto=False: etiquetas repartidas en todo el alto; junto=True: cada una a la altura de su pieza (sin encimarse)
    lista = sorted(nombres, key=lambda n: puntos[n][1])
    anterior = -1e9
    for i, n in enumerate(lista):
        px, py = puntos[n][0] + dx + MARGEN, puntos[n][1] + dy + 20
        ty = max(py, anterior + 70) if junto else 60 + i * (alto - 120) / max(len(lista) - 1, 1)
        anterior = ty
        if lado == 'izq':
            ancho = d.textlength(n, font=f)
            tx = 20
            d.text((tx, ty), n, font=f, fill=(20, 20, 20), anchor='lm')
            d.line((tx + ancho + 8, ty, px, py), fill=(30, 30, 30), width=2)
        else:
            tx = lienzo.width - 20
            d.text((tx, ty), n, font=f, fill=(20, 20, 20), anchor='rm')
            d.line((tx - d.textlength(n, font=f) - 8, ty, px, py), fill=(30, 30, 30), width=2)
        d.ellipse((px - 6, py - 6, px + 6, py + 6), fill='white', outline=(30, 30, 30), width=2)


poner(izquierda, 'izq')
poner(derecha, 'der', junto=True)   # así las líneas de la pinza no se cruzan
lienzo.save(salida, optimize=True)
print('OK', salida, lienzo.size)
