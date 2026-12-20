# Música de fondo original y alegre para los videos (sin derechos de autor de terceros): ritmo de batería suave
# (bombo, palmas y platillo), bajo saltarín, acordes cortos y una melodía de campanitas, a 112 pulsos por minuto.
# Todo se calcula con números: no usa grabaciones de nadie.
# Uso: python musica.py <segundos> <salida.wav> [semilla]
import sys, wave
import numpy as np

SR = 44100
seg = float(sys.argv[1])
salida = sys.argv[2]
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 7)

BPM = 112
pulso = 60 / BPM
corchea = pulso / 2
compas = 4 * pulso
n = int(SR * (seg + 4))
izq = np.zeros(n)
der = np.zeros(n)


def nota(m):
    return 440 * 2 ** ((m - 69) / 12)


def poner(senal, t0, pan=0.0, vol=1.0):
    i = int(t0 * SR)
    if i >= n:
        return
    j = min(n, i + len(senal))
    izq[i:j] += vol * senal[:j - i] * (1 - pan) / 2 * 2 ** 0.5
    der[i:j] += vol * senal[:j - i] * (1 + pan) / 2 * 2 ** 0.5


def t_de(dur):
    return np.arange(int(dur * SR)) / SR


# ---------------- instrumentos ----------------
def bombo():
    t = t_de(0.35)
    f = 50 + 90 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def palmas():
    t = t_de(0.22)
    ruido = rng.standard_normal(len(t))
    # tres golpecitos muy juntos, como una palmada, con ruido filtrado (más agudo)
    env = np.exp(-t * 22) + 0.6 * np.exp(-np.maximum(t - 0.012, 0) * 30) * (t > 0.012)
    agudo = np.diff(ruido, prepend=0)
    return agudo * env * 0.5


def platillo(abierto=False):
    t = t_de(0.25 if abierto else 0.07)
    ruido = np.diff(np.diff(rng.standard_normal(len(t)), prepend=0), prepend=0)
    return ruido * np.exp(-t * (14 if abierto else 60)) * 0.18


def bajo(freq, dur):
    t = t_de(dur)
    s = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 6)
    env = np.minimum(1, t / 0.008) * np.exp(-t * 3.5) * np.minimum(1, (dur - t) / 0.03).clip(0)
    return s * env


def acorde_corto(midis, dur):
    """Acorde tipo teclado eléctrico, corto (stab)."""
    t = t_de(dur)
    s = sum(np.sin(2 * np.pi * nota(m) * t) + 0.3 * np.sin(2 * np.pi * 2 * nota(m) * t) * np.exp(-t * 8) for m in midis)
    env = np.minimum(1, t / 0.006) * np.exp(-t * 5.5)
    return s / len(midis) * env


def colchon(midis, dur):
    t = t_de(dur)
    s = sum(np.sin(2 * np.pi * nota(m) * d * t + rng.uniform(0, 6)) for m in midis for d in (0.997, 1.003)) / (2 * len(midis))
    env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6).clip(0)
    return s * env


def campana(freq, dur=1.2):
    t = t_de(dur)
    s = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * 3.01 * freq * t) * np.exp(-t * 6)
    return s * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)


# ---------------- canción ----------------
# Do – Sol – La menor – Fa (I–V–vi–IV), notas MIDI; cada 4 compases cambia la melodía
ACORDES = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
MELODIAS = [
    [(0, 76), (1, 79), (2, 76), (3, 74), (4, 72), (6, 74)],
    [(0, 74), (1, 76), (2, 79), (4, 81), (5, 79), (6, 76)],
    [(0, 72), (2, 76), (3, 79), (4, 76), (5, 74), (6, 72)],
    [(0, 77), (1, 76), (2, 74), (4, 72), (6, 72)],
]
BOMBO = [0, 3, 4, 6.5]                 # en corcheas dentro del compás (con una síncopa)
k = 0
t = 0.0
bmb, plm = bombo(), palmas()
while t < seg + 1:
    acorde = ACORDES[k % 4]
    raiz = acorde[0]
    intro = k < 2                         # los dos primeros compases, sin batería: entra de a poco
    poner(colchon([m + 12 for m in acorde], compas + 0.3), t, vol=0.10)
    if not intro:
        for c in BOMBO:
            poner(bmb, t + c * corchea, vol=0.55)
        for p in (1, 3):
            poner(plm, t + p * pulso, pan=0.1, vol=0.30)
        for c in range(8):
            poner(platillo(c == 7), t + c * corchea, pan=0.35, vol=0.8 if c % 2 else 0.45)
    # Bajo saltarín: raíz y octava en corcheas
    for c, salto in enumerate((0, 0, 12, 0, 0, 12, 0, 7)):
        if intro and c % 2:
            continue
        poner(bajo(nota(raiz - 24 + salto), corchea * 0.9), t + c * corchea, vol=0.26)
    # Acordes cortos a contratiempo
    if not intro:
        for c in (1, 3, 5, 7):
            poner(acorde_corto(acorde, corchea * 0.9), t + c * corchea, pan=-0.3, vol=0.13)
    # Melodía de campanitas (de 2 en 2 compases para que respire)
    if k % 2 == 0 and not intro:
        for c, m in MELODIAS[(k // 2) % 4]:
            poner(campana(nota(m)), t + c * corchea, pan=0.3, vol=0.09)
    t += compas
    k += 1

# Un poco de eco para que no suene seco
for canal, r in ((izq, 0.137), (der, 0.151)):
    d = int(r * SR)
    eco = np.zeros(n)
    eco[d:] = canal[:-d] * 0.18
    canal += eco

mezcla = np.stack([izq, der], axis=1)[:int(seg * SR)]
f = int(2.5 * SR)
mezcla[:f] *= np.linspace(0, 1, f)[:, None]
mezcla[-f:] *= np.linspace(1, 0, f)[:, None]
# Mismo volumen medio que la música anterior (que a Bairon le pareció bien) y un limitador suave para los golpes
rms = np.sqrt(np.mean(mezcla[f:-f] ** 2))
mezcla *= 0.162 / rms
mezcla = 0.86 * np.tanh(mezcla / 0.86)
datos = (mezcla * 32767).astype(np.int16)
with wave.open(salida, 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(datos.tobytes())
print('ok', salida, round(seg, 1), 's')
