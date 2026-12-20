# Pantallas de la OLED de 128 × 64 para la animación del mini fútbol (texturas de futbol_3d.py), con lo que dibuja el
# programa del marcador (Códigos finales/Mini fútbol/futbol_marcador.ino):
#   mostrarMarcador: "AZUL            ROJO" (tamaño 1 en 0,0), los goles "0 - 0" (tamaño 3 en 10,22) y "Quedan N s"
#   (tamaño 1 en 30,56); gol: "GOL!" (tamaño 3 en 20,10) y el equipo (tamaño 2 en 40,45).
# Cada punto de la pantalla son 8 × 8 píxeles de la imagen (1024 × 512).
# Uso: python texturas_futbol.py <carpeta de datos>
import os, sys
from PIL import Image, ImageDraw, ImageFont

SALIDA = sys.argv[1]
K = 8                                            # píxeles de la imagen por punto de la pantalla
LETRA = r'C:\Windows\Fonts\consolab.ttf'
FUENTES = {t: ImageFont.truetype(LETRA, int(t * 8 * K * 1.05)) for t in (1, 2, 3)}
BLANCO = (226, 240, 255)


def texto(d, x, y, cadena, tam):
    """Como pantalla.setTextSize(tam); setCursor(x, y); print(cadena): cada letra ocupa 6 × 8 puntos por tamaño."""
    for i, letra in enumerate(cadena):
        cx = (x + i * 6 * tam + 2.5 * tam) * K
        cy = (y + 3.5 * tam) * K
        d.text((cx, cy), letra, font=FUENTES[tam], fill=BLANCO, anchor='mm')


def guardar(nombre, dibujar=None):
    im = Image.new('RGB', (128 * K, 64 * K), (6, 8, 12))
    if dibujar:
        dibujar(ImageDraw.Draw(im))
    im.save(os.path.join(SALIDA, f'oled_{nombre}.png'))


def marcador(azul, rojo, resta):
    def dibujar(d):
        texto(d, 0, 0, 'AZUL            ROJO', 1)
        texto(d, 10, 22, f'{azul} - {rojo}', 3)
        texto(d, 30, 56, f'Quedan {resta} s', 1)
    return dibujar


def gol(equipo):
    def dibujar(d):
        texto(d, 20, 10, 'GOL!', 3)
        texto(d, 40, 45, equipo, 2)
    return dibujar


os.makedirs(SALIDA, exist_ok=True)
guardar('apagada')
for azul, rojo, resta in ((0, 0, 120), (0, 0, 119), (0, 0, 118), (0, 0, 117), (0, 1, 112), (0, 1, 111),
                          (1, 1, 97), (1, 1, 96), (1, 1, 95), (1, 1, 94)):
    guardar(f'{azul}_{rojo}_{resta}', marcador(azul, rojo, resta))
guardar('gol_ROJO', gol('ROJO'))
guardar('gol_AZUL', gol('AZUL'))
print('listo')
