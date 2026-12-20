# Pantallas de la LCD 16 × 2 para la animación de la banda (texturas de banda_3d.py): apagada y con el conteo que
# escribe el programa del clasificador (mostrarCuentas: "R:0 V:0 A:0").
# Uso: python texturas_banda.py <carpeta de datos>
import os, sys
from PIL import Image, ImageDraw, ImageFont

SALIDA = sys.argv[1]
ANCHO, ALTO = 1024, 240                     # proporción de la ventana de la pantalla (64 × 15 mm)
COLUMNAS = 16
FUENTE = ImageFont.truetype(r'C:\Windows\Fonts\consolab.ttf', 92)


def pantalla(nombre, lineas, prendida=True):
    fondo = (37, 99, 235) if prendida else (23, 37, 84)
    im = Image.new('RGB', (ANCHO, ALTO), fondo)
    d = ImageDraw.Draw(im)
    celda = (ANCHO - 40) / COLUMNAS
    for fila in range(2):                          # las celdas de 5 × 8 puntos, apenas marcadas
        for col in range(COLUMNAS):
            x0 = 20 + col * celda
            y0 = 16 + fila * 108
            d.rectangle((x0 + 3, y0, x0 + celda - 3, y0 + 96), fill=tuple(min(255, c + 10) for c in fondo))
    for fila, texto in enumerate(lineas):
        for col, letra in enumerate(texto[:COLUMNAS]):
            x = 20 + col * celda + celda / 2
            d.text((x, 16 + fila * 108 + 50), letra, font=FUENTE, fill=(240, 248, 255), anchor='mm')
    im.save(os.path.join(SALIDA, f'lcd_{nombre}.png'))


os.makedirs(SALIDA, exist_ok=True)
pantalla('apagada', [], prendida=False)
for r, v, a in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1), (3, 3, 3)):
    pantalla(f'{r}_{v}_{a}', [f'R:{r} V:{v} A:{a}'])
print('listo')
