# Saca del diagrama oficial del dispensador (herramientas/diagramas_armado.py) todo lo que necesitan los videos:
#  1. Capas PNG para animar la Parte 2 cable por cable: para cada paso, una imagen de fondo (lo de antes apagado) y una
#     capa transparente por cada cosa nueva (pieza, cable y sus etiquetas), todas del mismo tamaño para encimarlas.
#  2. circuito.json: el recorrido de cada cable en píxeles de esas capas y en milímetros, y los pines del Arduino y de
#     la protoboard en milímetros, para armar el mismo circuito en 3D (dispensador_3d.py).
#  3. Las imágenes de arriba del Arduino y de la protoboard (dibujos de Fritzing) para pegarlas en los modelos 3D.
# Uso: python datos_circuito.py <carpeta de salida> [--doble | --proyecto <nombre>]
#   --doble: el circuito del dispensador doble (Guía 8 doble práctica: 8 pasos, con el relé, el jack y la bomba)
#   --proyecto: otro circuito de diagramas_armado.PROYECTOS (banda, banda-motor, clasificador…). En esos, cada paso se
#   anima así: primero todas sus piezas nuevas juntas (con sus etiquetas) y después cada cable, en el orden del diagrama.
import os, sys, json, subprocess

HERRAMIENTAS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERRAMIENTAS)
import diagramas_armado as da

PIEZAS = os.path.join(HERRAMIENTAS, '..', '..', 'Diagramas', 'piezas')
DOBLE = '--doble' in sys.argv
argumentos = sys.argv[1:]
PROYECTO = argumentos[argumentos.index('--proyecto') + 1] if '--proyecto' in argumentos else None
SALIDA = argumentos[0]
PX = 10                                   # píxeles por milímetro de las capas de la Parte 2
os.makedirs(SALIDA, exist_ok=True)

d = da.PROYECTOS[PROYECTO](PIEZAS) if PROYECTO else da.dispensador(PIEZAS, doble=DOBLE)
BAJAR = d.bajar                           # mm que el diagrama corre todo hacia abajo (deja lugar arriba)
BASE = ('arduino_Uno_Rev3_breadboard', 'halfBreadboard')
ard = next(p for p in d.piezas if p.nombre == BASE[0])
# El robot no tiene la protoboard mediana: su protoboard pequeña llega en el paso 6 como pieza nueva (no va en el fondo
# desde el paso 1), pero sus pines y su textura se guardan igual para el 3D.
bb = next((p for p in d.piezas if p.nombre == BASE[1]), None) or next(p for p in d.piezas if p.nombre == 'miniBreadboard')


def exportar(contenido, ruta, caja=None, px=PX, fondo_blanco=False):
    """SVG con 'contenido' (en mm del diagrama) → PNG. caja = (x, y, ancho, alto) en mm; por defecto, todo el diagrama."""
    x, y, w, h = caja or (0, 0, d.ancho, d.alto)
    fondo = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff"/>' if fondo_blanco else ''
    if caja is None and BAJAR:
        contenido = f'<g transform="translate(0 {BAJAR})">{contenido}</g>'
    doc = (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" '
           f'xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}mm" height="{h}mm" viewBox="{x} {y} {w} {h}">'
           f'{fondo}{contenido}</svg>')
    ruta_svg = ruta[:-4] + '.svg'
    open(ruta_svg, 'w', encoding='utf-8').write(doc)
    opciones = ['--export-background=white'] if fondo_blanco else ['--export-background-opacity=0']
    subprocess.run([da.INKSCAPE, ruta_svg, '--export-type=png', f'--export-dpi={px * 25.4:.2f}', *opciones,
                    f'--export-filename={ruta}'], capture_output=True, check=True)
    os.remove(ruta_svg)
    print('OK', os.path.basename(ruta))


DEFS = ('<defs><filter id="apagado" color-interpolation-filters="sRGB">'
        '<feColorMatrix type="saturate" values="0.2"/></filter></defs>')


def fondo_del_paso(n):
    """Lo que se ve al empezar el paso n: el Arduino, la protoboard y sus filas marcadas, y lo de los pasos de antes
    apagado. Abajo a la derecha, el crédito de los dibujos de Fritzing."""
    s = DEFS + ''.join(x for paso, x in d.fondo if paso < n or paso == 1)
    s += ''.join(p.svg() for p in d.piezas if p.nombre in BASE)
    if n > 1:
        s += f'<g filter="url(#apagado)" opacity="0.32">{d.capa(lambda paso: paso < n)}</g>'
    if BAJAR:                                       # el crédito no se corre: va abajo del todo
        s += da.texto(d.ancho - 3, d.alto - 2.5 - BAJAR, da.CREDITO, 2.2, '#777', 'end', False, False)
    else:
        s += da.texto(d.ancho - 3, d.alto - 2.5, da.CREDITO, 2.2, '#777', 'end', False, False)
    return s


# Cosas nuevas de cada paso, en el orden en que se ponen (como en la Guía 8 práctica)
cables = list(enumerate(d.cables))
def cables_del_paso(n):
    return [(i, c) for i, c in cables if c[0] == n]

acciones = {}
for n in sorted(d.pasos):
    if PROYECTO:                                   # genérico: las piezas nuevas juntas y después cada cable
        piezas = [p.svg() for p in d.piezas if p.paso == n and p.nombre not in BASE]
        extras = ([x for paso, x in d.fondo if paso == n and n != 1] + [x for paso, x in d.frente if paso == n]
                  + [x for paso, x in d.notas if paso == n])
        lista = [('pieza', 'piezas', ''.join(piezas + extras))] if piezas or extras else []
        acciones[n] = lista + [('cable', i, x) for i, x in cables_del_paso(n)]
        continue
    lista = []
    piezas = [p for p in d.piezas if p.paso == n and p.nombre not in BASE]
    frente = [x for paso, x in d.frente if paso == n]
    notas = [x for paso, x in d.notas if paso == n]
    zonas = [x for paso, x in d.fondo if paso == n and n != 1]
    if n == 1:
        c = cables_del_paso(1)                     # GND, 5V, puente rojo, puente negro: primero el rojo
        orden = [c[1], c[0], c[2], c[3]]
        lista = [('cable', i, x) for i, x in orden]
    elif n == 2:                                   # LED (con sus notas de las patas), resistencia (220 Ω), cable de D4
        led = next(p for p in piezas if p.nombre.startswith('LED'))
        res = next(p for p in piezas if p.nombre.startswith('resistor'))
        lista = [('pieza', 'led', led.svg() + notas[1] + notas[2]), ('pieza', 'resistencia', res.svg() + notas[0])]
        lista += [('cable', i, x) for i, x in cables_del_paso(2)]
    elif n == 3:                                   # buzzer, cable de D5, cable de A5 a la fila −
        lista = [('pieza', 'buzzer', frente[0])] + [('cable', i, x) for i, x in cables_del_paso(3)]
    elif n == 4 or (DOBLE and n == 5):             # botón, cable de su pin, cable de su pata en diagonal a la fila −
        bt = piezas[0]
        lista = [('pieza', 'boton', bt.svg())] + [('cable', i, x) for i, x in cables_del_paso(n)]
    elif n == (6 if DOBLE else 5):                 # servo (con su zona de la torre y su conector) y sus tres cables
        sv = piezas[0]
        lista = [('pieza', 'servo', ''.join(zonas) + sv.svg() + ''.join(frente))]
        lista += [('cable', i, x) for i, x in cables_del_paso(n)]
    elif n == 7:                                   # módulo relé y sus cables IN, GND y VCC
        lista = [('pieza', 'rele', frente[0])] + [('cable', i, x) for i, x in cables_del_paso(7)]
    elif n == 8:                                   # recipiente, fuente, jack y bomba; luego los 3 cables atornillados
        lista = [('pieza', 'fuente_jack_bomba', ''.join(zonas) + frente[0] + ''.join(notas))]
        lista += [('cable', i, x) for i, x in cables_del_paso(8)]
    acciones[n] = lista


def caja_px(puntos, margen=4):
    xs, ys = [p[0] for p in puntos], [p[1] for p in puntos]
    return [round((min(xs) - margen) * PX), round((min(ys) - margen) * PX), round((max(xs) + margen) * PX),
            round((max(ys) + margen) * PX)]


capas = os.path.join(SALIDA, 'capas')
os.makedirs(capas, exist_ok=True)
datos = {'px_mm': PX, 'ancho': round(d.ancho * PX), 'alto': round(d.alto * PX), 'bajar': BAJAR, 'pasos': {}}
for n, lista in acciones.items():
    exportar(fondo_del_paso(n), os.path.join(capas, f'paso{n}_fondo.png'), fondo_blanco=True)
    info = []
    for k, (tipo, clave, x) in enumerate(lista):
        if tipo == 'pieza':
            ruta = f'paso{n}_{k}_{clave}.png'
            exportar(x, os.path.join(capas, ruta))
            info.append({'tipo': 'pieza', 'nombre': clave, 'capa': ruta})
        else:
            paso, pts, col, hembra, puntas = x
            ruta, ruta_g = f'paso{n}_{k}_cable.png', f'paso{n}_{k}_globos.png'
            exportar(da.cable(pts, col, hembra), os.path.join(capas, ruta))
            exportar(da.globos_cable(pts, col, puntas), os.path.join(capas, ruta_g))
            pts_px = [(px, py + BAJAR) for px, py in pts]
            info.append({'tipo': 'cable', 'capa': ruta, 'globos': ruta_g, 'color': col, 'indice': clave,
                         'puntos_px': [[round(px * PX, 1), round(py * PX, 1)] for px, py in pts_px],
                         'caja_px': caja_px(pts_px)})
    datos['pasos'][str(n)] = info
# Imagen final (todo a todo color) para la revisión
completo = d.svg(max(d.pasos), final=True).replace(da.texto(5, 9, 'Circuito completo', 4.6, '#111', 'start', False), '')
exportar(completo, os.path.join(capas, 'completo.png'), caja=(0, 0, d.ancho, d.alto), fondo_blanco=True)   # ya viene corrido

# Para el 3D: cajas del Arduino y de la protoboard, todos sus pines y todos los cables, en mm del diagrama
def pines(p):
    return {k: p.pin(k) for k in p.cajas if k.endswith('pin')}

datos['ard'] = {'caja': ard.caja(), 'pines': pines(ard)}
datos['bb'] = {'caja': bb.caja(), 'pines': pines(bb)}
datos['cables_mm'] = [{'paso': c[0], 'puntos': c[1], 'color': c[2]} for c in d.cables]
otras = {}
for p in d.piezas:
    if p.nombre not in BASE:
        otras.setdefault(p.nombre, []).append({'caja': p.caja(), 'paso': p.paso})
datos['otras_piezas'] = otras
json.dump(datos, open(os.path.join(SALIDA, 'circuito.json'), 'w'), indent=1)

# Texturas del 3D: el Arduino solo, y la protoboard con sus rayas + y −, a 20 px/mm
x, y, w, h = ard.caja()
exportar(ard.svg(), os.path.join(SALIDA, 'textura_arduino.png'), caja=(x, y, w, h), px=20)
x, y, w, h = bb.caja()
rayas = ''.join(s for paso, s in d.fondo if paso == 1)
exportar(bb.svg() + rayas, os.path.join(SALIDA, 'textura_protoboard.png'), caja=(x, y, w, h), px=20)
print('listo', SALIDA)
