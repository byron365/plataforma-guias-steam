# Genera los cubos de colores que clasifica la banda (≈20 mm, Guía 1) y revisa que pasen por la banda.
# Los bordes llevan un chaflán de 1 mm: así la primera capa no hace "pata de elefante" y el cubo no se
# atora en el agujero del puente de salida ni en la canaleta.
# Uso: python banda_cubos_stl.py "<carpeta de salida>"
import sys, os, itertools
import numpy as np
import trimesh

LADO = 20.0      # mm (Guía 1: cubos impresos de ≈20 mm)
CHAFLAN = 1.0    # mm en cada borde
POR_CAMA = 10    # la Guía 1 pide 10 de cada color: una cama por color
SEPARACION = 6.0 # mm entre cubos en la cama

# Medidas de la banda (banda_stl.py y guías 2P y 3P) para revisar que el cubo pase
ALTO_TUNEL = 97 - 70      # del techo del túnel a la banda
AGUJERO_PUENTE = (26, 28) # por donde cae la pieza
ANCHO_CANALETA = 32 - 2   # entre las dos paredes de la canaleta
ALTURA_IR = 10            # la ventana del sensor IR queda a 10 mm sobre la banda


def cubo_chaflanado(lado, chaflan):
    # Cubo con los bordes chaflanados: la envolvente de los 24 puntos (±h, ±(h−c), ±(h−c)) en todas sus permutaciones
    h, k = lado / 2, lado / 2 - chaflan
    puntos = set()
    for orden in set(itertools.permutations((h, k, k))):
        for signos in itertools.product((-1, 1), repeat=3):
            puntos.add(tuple(s * v for s, v in zip(signos, orden)))
    malla = trimesh.convex.convex_hull(np.array(sorted(puntos)))
    malla.apply_translation((0, 0, lado / 2))  # apoyado en Z = 0
    return malla


def revisar(malla):
    x, y, z = malla.extents
    print(f'Cubo: {x:.1f} × {y:.1f} × {z:.1f} mm, volumen {malla.volume / 1000:.2f} cm³, cerrado: {malla.is_watertight}')
    pruebas = [
        ('Cabe bajo el techo del túnel', z < ALTO_TUNEL, f'{z:.0f} < {ALTO_TUNEL} mm (quedan {ALTO_TUNEL - z:.0f} mm)'),
        ('El sensor IR lo ve', z > ALTURA_IR, f'{z:.0f} > {ALTURA_IR} mm'),
        ('Cae por el agujero del puente', max(x, y) < min(AGUJERO_PUENTE), f'{max(x, y):.0f} < {min(AGUJERO_PUENTE)} mm'),
        ('Cabe en la canaleta', x < ANCHO_CANALETA, f'{x:.0f} < {ANCHO_CANALETA} mm'),
    ]
    for nombre, bien, detalle in pruebas:
        print(f'  {"OK " if bien else "MAL"} {nombre}: {detalle}')
    return all(bien for _, bien, _ in pruebas)


def main():
    salida = sys.argv[1]
    os.makedirs(salida, exist_ok=True)
    cubo = cubo_chaflanado(LADO, CHAFLAN)
    if not revisar(cubo):
        sys.exit('El cubo no pasa por la banda: revisar las medidas')

    cubo.export(os.path.join(salida, 'banda_cubo.stl'))

    # Una cama con 10 cubos (5 × 2) para imprimir los de un color de una vez
    paso = LADO + SEPARACION
    copias = []
    for i in range(POR_CAMA):
        c = cubo.copy()
        c.apply_translation(((i % 5 - 2) * paso, (i // 5 - 0.5) * paso, 0))
        copias.append(c)
    cama = trimesh.util.concatenate(copias)
    cama.export(os.path.join(salida, 'banda_cubos_10.stl'))
    x, y, _ = cama.extents
    print(f'Cama de {POR_CAMA} cubos: {x:.0f} × {y:.0f} mm')


if __name__ == '__main__':
    main()
