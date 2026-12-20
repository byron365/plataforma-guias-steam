# Arma un video de presentación de un proyecto: animación 2D con voz (Piper, sin internet), subtítulos y música
# de fondo suave. El guion de cada proyecto está en presentacion_<proyecto>.py (función guion(trabajo)).
# Uso: python presentacion.py <proyecto> <carpeta de trabajo> <carpeta de salida> [--muestras] [--rapido]
#   <carpeta de trabajo>: guarda los audios de cada frase (no se vuelven a grabar si el texto no cambia) y los
#   cuadros de los trozos de video. --muestras: hoja con cuadros de cada escena, sin hacer el video.
# La voz la graba voz.py con el Python de Piper (Poyecto Steam Final\Voces Piper\entorno).
import os
import sys
import json
import math
import wave
import importlib
import subprocess
import numpy as np
from PIL import Image, ImageDraw

import presentacion_comun as C

args = sys.argv[1:]
MUESTRAS = '--muestras' in args
RAPIDO = '--rapido' in args
args = [a for a in args if not a.startswith('--')]
PROYECTO, TRABAJO, SALIDA = args[0], args[1], args[2]
PIPER_PY = os.path.join(C.CARPETA_STEAM, 'Voces Piper', 'entorno', 'Scripts', 'python.exe')
MODELO, LENTITUD = 'es_MX-claude-high', 1.0
VOL_MUSICA, VOL_MUSICA_SOLA = 0.11, 0.45      # música debajo de la voz / cuando no hay voz (logo y final)


def grabar_voces(escenas):
    """Graba todas las frases con Piper y devuelve, por escena, la lista de (archivo, duración)."""
    carpeta = os.path.join(TRABAJO, 'voz')
    os.makedirs(carpeta, exist_ok=True)
    lista = []
    for i, e in enumerate(escenas):
        for j, (_, voz) in enumerate(e.frases):
            lista.append({'id': f'{PROYECTO}_{i:02d}_{j:02d}', 'texto': voz})
    ruta = os.path.join(TRABAJO, 'frases.json')
    json.dump(lista, open(ruta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    subprocess.run([PIPER_PY, os.path.join(C.AQUI, 'voz.py'), ruta, carpeta, MODELO, str(LENTITUD)], check=True)
    salida = []
    for i, e in enumerate(escenas):
        audios = []
        for j in range(len(e.frases)):
            wav = os.path.join(carpeta, f'{PROYECTO}_{i:02d}_{j:02d}.wav')
            with wave.open(wav) as w:
                audios.append((wav, w.getnframes() / w.getframerate()))
        salida.append(audios)
    return salida


def pista_de_voz(escenas, audios, inicios, total, ruta):
    """Une todas las frases en un solo audio, cada una en su momento."""
    sr = None
    for lista in audios:
        for wav, _ in lista:
            with wave.open(wav) as w:
                sr = w.getframerate()
            break
        if sr:
            break
    pista = np.zeros(int((total + 1) * sr), dtype=np.int32)
    for e, lista, t0 in zip(escenas, audios, inicios):
        for (wav, _), tf in zip(lista, e.marcas.t):
            with wave.open(wav) as w:
                datos = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
            k = int((t0 + tf) * sr)
            pista[k:k + len(datos)] += datos[:max(0, len(pista) - k)]
    pista = np.clip(pista, -32768, 32767).astype(np.int16)
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pista.tobytes())


def cuadro(e, t):
    lienzo = C.fondo(e.color)
    e.dibujar(lienzo, t, e.marcas)
    if e.banda:
        i = e.marcas.frase(t)
        if i >= 0:
            texto = e.frases[i][0]
            alfa = C.suave((t - e.marcas.t[i]) / 0.25)
        else:
            texto, alfa = None, 0
        C.banda_subtitulos(lienzo, e.color, e.seccion, texto, alfa)
    return lienzo


def muestras(nombre, escenas):
    cuadros = []
    for e in escenas:
        for f in (0.4, 0.85):
            cuadros.append(cuadro(e, e.marcas.dur * f).resize((480, 270)))
    hoja = Image.new('RGB', (480 * 4, 270 * math.ceil(len(cuadros) / 4)), 'white')
    for i, c in enumerate(cuadros):
        hoja.paste(c, ((i % 4) * 480, (i // 4) * 270))
    os.makedirs(SALIDA, exist_ok=True)
    ruta = os.path.join(SALIDA, nombre + ' - muestras.png')
    hoja.save(ruta)
    print('MUESTRAS', ruta)


def hacer(nombre, escenas, inicios, total):
    os.makedirs(SALIDA, exist_ok=True)
    musica = os.path.join(TRABAJO, 'musica.wav')
    voz = os.path.join(TRABAJO, 'voz_completa.wav')
    subprocess.run([sys.executable, os.path.join(C.AQUI, 'musica.py'), str(total + 1), musica, str(len(nombre))], check=True)
    pista_de_voz(escenas, AUDIOS, inicios, total, voz)
    # Música más fuerte en las escenas sin voz (logo y cierre)
    altas = [(t0, t0 + e.marcas.dur) for e, t0 in zip(escenas, inicios) if e.musica_alta]
    cond = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in altas) or '0'
    vol = f"if({cond},{VOL_MUSICA_SOLA},{VOL_MUSICA})"
    mp4 = os.path.join(SALIDA, nombre + '.mp4')
    escala = 'scale=960:540' if RAPIDO else 'null'
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{C.W}x{C.H}',
                           '-r', str(C.FPS), '-i', '-', '-i', musica, '-i', voz, '-filter_complex',
                           f"[0:v]{escala}[v];[1:a]volume='{vol}':eval=frame,afade=t=out:st={total - 3:.2f}:d=3[m];"
                           f"[2:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.0[z];"
                           f"[m][z]amix=inputs=2:duration=first:normalize=0[a]",
                           '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast' if RAPIDO else 'medium',
                           '-crf', '28' if RAPIDO else '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                           '-t', f'{total:.2f}', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    previo = None
    for i, e in enumerate(escenas):
        n = int(round(e.marcas.dur * C.FPS))
        for k in range(n):
            t = k / C.FPS
            if RAPIDO and k % 3 and previo is not None:
                ff.stdin.write(previo)
                continue
            img = cuadro(e, t)
            if t < 0.3 and i > 0:
                img = Image.blend(Image.new('RGB', (C.W, C.H), (255, 255, 255)), img, C.suave(t / 0.3))
            previo = img.tobytes()
            ff.stdin.write(previo)
    ff.stdin.close()
    ff.wait()
    os.remove(musica)
    print('VIDEO', mp4, f'{total:.1f} s')


if __name__ == '__main__':
    os.makedirs(TRABAJO, exist_ok=True)
    guion = importlib.import_module('presentacion_' + PROYECTO)
    nombre, escenas = guion.guion(TRABAJO)
    AUDIOS = grabar_voces(escenas)
    inicios, t = [], 0.0
    for e, lista in zip(escenas, AUDIOS):
        inicios.append(t)
        t += e.medir([d for _, d in lista])
    total = t
    print('ESCENAS', ' | '.join(f'{e.seccion or "-"} {e.marcas.dur:.1f}' for e in escenas))
    print('TOTAL', f'{total:.1f} s', f'({int(total // 60)}:{int(total % 60):02d})')
    if MUESTRAS:
        muestras(nombre, escenas)
    else:
        hacer(nombre, escenas, inicios, total)
