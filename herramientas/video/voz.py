# Convierte frases en audio con la voz de Piper (sin internet). Lo llama presentacion.py.
# Se corre con el Python del entorno de Piper (Poyecto Steam Final\Voces Piper\entorno), que tiene piper-tts instalado.
# Uso: <python de Piper> voz.py <frases.json> <carpeta de salida> [modelo] [lentitud]
#   frases.json: lista de {"id": "...", "texto": "..."}. Cada frase se guarda como <id>.wav; si ya existe un audio con
#   el mismo texto (se guarda al lado un .txt con el texto), no se vuelve a grabar.
import json
import os
import sys
import wave

from piper_tts import PiperVoice, SynthesisConfig

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELOS = os.path.join(AQUI, '..', '..', '..', 'Voces Piper', 'modelos')

frases = json.load(open(sys.argv[1], encoding='utf-8'))
salida = sys.argv[2]
modelo = sys.argv[3] if len(sys.argv) > 3 else 'es_MX-claude-high'
lentitud = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0   # más de 1 = más despacio
os.makedirs(salida, exist_ok=True)

voz = PiperVoice.load(os.path.join(MODELOS, modelo + '.onnx'))
config = SynthesisConfig(length_scale=lentitud)
nuevas = 0
for f in frases:
    wav = os.path.join(salida, f['id'] + '.wav')
    txt = os.path.join(salida, f['id'] + '.txt')
    clave = f'{modelo}|{lentitud}|{f["texto"]}'
    if os.path.exists(wav) and os.path.exists(txt) and open(txt, encoding='utf-8').read() == clave:
        continue
    with wave.open(wav, 'wb') as archivo:
        voz.synthesize_wav(f['texto'], archivo, syn_config=config)
    open(txt, 'w', encoding='utf-8').write(clave)
    nuevas += 1
print('VOZ', nuevas, 'frases nuevas de', len(frases))
