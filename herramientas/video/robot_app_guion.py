# Guion compartido de la Parte 4 del robot (la app): qué botón de la app está presionado en cada momento y cómo se mueve
# el robot. Lo usan robot_3d.py (para mover el robot y las ruedas) y componer.py (para dibujar la app en el celular),
# así los dos van al mismo tiempo.
# Los botones son los de la app de las guías 6 y 7: Adelante (1, 1), Atrás (−1, −1), Izquierda (−1, 1) y Derecha
# (1, −1), por la velocidad del deslizador (de 100 a 255; empieza en 180). Al soltar, (0, 0). El programa del robot
# detiene los motores si no le llega una orden en 500 ms (TIMEOUT), por ejemplo al cerrar la app.
import math

FPS = 30
BOTONES = {'Adelante': (1, 1), 'Atrás': (-1, -1), 'Izquierda': (-1, 1), 'Derecha': (1, -1)}
MM_S = 100.0          # a velocidad 180, el robot avanza 100 mm por segundo (ruedas de 65 mm)
GRADOS_S = 45.0       # a velocidad 180, gira 45° por segundo sobre su lugar
SEPARACION = 151.4    # entre las ruedas (mm): para la vuelta de cada rueda al girar
RADIO_RUEDA = 32.5

# Robot sobre la caja (ruedas en el aire): (desde, hasta, botón) en segundos
CAJA = [(1.0, 3.5, 'Adelante'), (5.0, 7.5, 'Atrás'), (9.0, 11.5, 'Izquierda'), (13.0, 15.5, 'Derecha')]
SEG_CAJA = 17

# A manejar en el piso, hacia una caja que hace de obstáculo
MANEJAR = [(1.0, 4.0, 'Adelante'), (5.5, 7.0, 'Adelante'), (10.0, 12.0, 'Atrás'), (12.4, 14.4, 'Izquierda'),
           (14.8, 16.8, 'Derecha'), (19.4, 22.0, 'Adelante')]
DESLIZADOR = (17.2, 18.2, 180, 255)   # entre esos segundos el deslizador pasa de 180 a 255
CIERRA_APP = 20.4                      # cierran la app con el robot avanzando
TIMEOUT = 0.5
SEG_MANEJAR = 25
Y_INICIO = -300.0                      # el robot empieza 30 cm atrás
Y_CARA_CAJA = 360.0                    # cara de la caja que mira al robot
Y_SENSOR = 89.0                        # el frente de los ojos del sensor, desde el centro del robot


def velocidad(t, guion):
    if guion is not MANEJAR:
        return 180
    a, b, v0, v1 = DESLIZADOR
    if t <= a:
        return v0
    if t >= b:
        return v1
    return round(v0 + (v1 - v0) * (t - a) / (b - a))


def boton(t, guion):
    """El botón presionado en la app en el segundo t (None si ninguno, o si la app ya se cerró)."""
    if guion is MANEJAR and t >= CIERRA_APP:
        return None
    for a, b, nombre in guion:
        if a <= t < b:
            return nombre
    return None


def motores(t, guion):
    """Sentido de cada motor (izquierdo, derecho) por velocidad/180. Al cerrar la app, el robot sigue con la última
    orden hasta que pasa el TIMEOUT."""
    tt = t
    if guion is MANEJAR and CIERRA_APP <= t < CIERRA_APP + TIMEOUT:
        tt = CIERRA_APP - 1e-6
    elif guion is MANEJAR and t >= CIERRA_APP:
        return 0.0, 0.0
    b = boton(tt, guion)
    if not b:
        return 0.0, 0.0
    k = velocidad(tt, guion) / 180
    izq, der = BOTONES[b]
    return izq * k, der * k


def trayecto(guion, segundos):
    """Por cada cuadro: (y del robot en mm, giro en grados, vueltas acumuladas de la rueda izquierda y de la derecha)."""
    y, ang, ri, rd = (Y_INICIO if guion is MANEJAR else 0.0), 0.0, 0.0, 0.0
    salida = []
    for f in range(int(segundos * FPS) + 1):
        t = f / FPS
        salida.append((y, ang, ri, rd))
        izq, der = motores(t, guion)
        dt = 1 / FPS
        if izq == der:                       # recto
            avance = MM_S * izq * dt
            if guion is MANEJAR:
                y += avance * math.cos(math.radians(ang))
            ri += avance / (2 * math.pi * RADIO_RUEDA)
            rd += avance / (2 * math.pi * RADIO_RUEDA)
        else:                                # gira sobre su lugar
            giro = GRADOS_S * (der - izq) / 2 * dt
            ang += giro
            arco = math.radians(giro) * SEPARACION / 2
            ri -= arco / (2 * math.pi * RADIO_RUEDA)
            rd += arco / (2 * math.pi * RADIO_RUEDA)
    return salida


_GUARDADO = {}


def distancia_cm(t, guion):
    """Lo que muestra la app en Distancia: la del sensor a la caja (en el piso), o lejos si el robot no la mira."""
    if guion is not MANEJAR:
        return 85
    if 'manejar' not in _GUARDADO:
        _GUARDADO['manejar'] = trayecto(MANEJAR, SEG_MANEJAR)
    tray = _GUARDADO['manejar']
    y, ang, _, _ = tray[min(len(tray) - 1, int(t * FPS))]
    if abs(ang) > 25:
        return 120
    return max(2, round((Y_CARA_CAJA - (y + Y_SENSOR)) / 10))
