# Videos paso a paso (Dispensador de comida, Dispensador doble, Banda clasificadora, Mini invernadero, Mini fútbol, Puente levadizo, Robot con app y Garra robótica, versiones Práctica)

Tres videos cortos por proyecto que siguen las guías prácticas, con el texto de cada paso abajo y música alegre
original (sin voz). Empiezan con el logo de la academia y el nombre del docente. Salen en `..\Videos\<proyecto>\`,
fuera del repositorio.

0. **Datos del circuito** (Python, usa `..\diagramas_armado.py`, Fritzing e Inkscape):

   ```
   python datos_circuito.py "<carpeta de datos>" [--doble | --proyecto banda | clasificador | banda-motor | invernadero | futbol | puente | robot-video | garra]
   ```

   `--doble`: el dispensador doble. `--proyecto`: cualquier circuito de `diagramas_armado.PROYECTOS`; cada paso se
   anima con sus piezas nuevas juntas y después cada cable. Para la banda se hacen las tres (`banda`, `clasificador` y
   `banda-motor`) en subcarpetas de una misma carpeta de datos, y `python texturas_banda.py "<carpeta de datos>"` dibuja
   las pantallas de la LCD. El invernadero va en la subcarpeta `invernadero` y el fútbol en `futbol`, donde
   `python texturas_futbol.py "<carpeta de datos>\futbol"` dibuja las pantallas de la OLED (el marcador, el «GOL!» y el
   tiempo, como las escribe el programa del marcador). El puente levadizo va en la subcarpeta `puente`.
   El robot va en la subcarpeta `robot_video`, hecha con `--proyecto robot-video`: el circuito de la Guía 9 con tres
   cambios que pidió el docente solo para los videos: sin el fusible (el + de la batería va directo al interruptor),
   con la protoboard de 400 puntos que compraron (el 5V y el GND a sus filas + y −, de donde toman energía el sensor,
   el HC-05 y el divisor) y con el HC-05 sin el divisor de 1 kΩ y 2 kΩ (RXD directo a D11). Los diagramas de las guías
   (IMAGEN 9.1AR a 9.10AR) siguen como estaban (`--proyecto robot` o `robot-sin-fusible`). La garra va en la subcarpeta
   `garra` (`--proyecto garra`).

   Separa cada paso de la Guía 8 en capas: el fondo (lo de pasos anteriores en gris claro), cada pieza y cada cable
   por separado, con sus etiquetas. También guarda `circuito.json` (por dónde pasa cada cable) y las texturas del
   Arduino y la protoboard para el 3D.

1. **Tomas 3D** (Blender, motor Workbench, unos 4 000 cuadros en 1080p, cerca de una hora):

   ```
   "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python dispensador_3d.py -- "<carpeta de tomas>" "<carpeta de datos>" [toma …] [--prueba] [--720]
   ```

   Arma el mecanismo con las mismas medidas de `verificar_dispensador_stl.py` sobre una base (tabla o cartón), con el
   Arduino y la protoboard al lado y el circuito con los cables de los diagramas. Hay pistola de silicona y
   destornillador que hacen la acción, acercamientos desde varios ángulos y la comida cayendo al plato.
   Cada toma queda en `<carpeta de tomas>\<toma>\0001.png…` con un `.json` de las etiquetas y efectos (LED, buzzer).
   `--prueba` hace solo algunos cuadros por toma a media resolución; `--720` las hace en 1280×720 (usa menos memoria).
   Cada toma se renderiza de una vez como animación: cuadro por cuadro, Blender va guardando memoria que no suelta.
   Para muchas tomas conviene hacerlas en tandas (un Blender nuevo por tanda).

   El diagrama se pasa al mundo 3D girado 180° (`W()`): así, visto desde el frente, se lee igual que el dibujo.
   `--doble` arma el dispensador doble (torre del líquido, recipiente, bomba, relé y jack).

   La banda: `banda_3d.py` (mismos argumentos; la carpeta de datos con `banda\`, `clasificador\` y las pantallas). Usa
   las piezas de `..\banda_stl.py` en las posiciones de `..\verificar_banda_stl.py` y las funciones comunes de
   `comun_3d.py`. Dónde va cada nodo sobre la base es una propuesta (las guías no lo dicen): el nodo banda del lado
   del motor con el jack, el clasificador y la pantalla del otro lado y el bus por delante del rodillo libre.

   El mini invernadero: `invernadero_3d.py` (la carpeta de datos es la subcarpeta `invernadero`). La casa es una caja
   transparente con tapa de 40 × 20 × 20 cm, como pidió Bairon: la escotilla de 8 × 6 cm en la tapa con la bisagra
   impresa y el servo en su soporte (medidas de `..\invernadero_stl.py`); el Arduino, la protoboard, el relé y el
   jack por fuera, sobre la mesa; un agujero en la pared para los cables; la bomba, la maceta, los sensores y la luz
   adentro. La ventana se apoya en el palito del servo (se calcula cuánto sube con cada ángulo). Dónde va cada cosa
   dentro de la caja y el lugar del agujero son propuestas (la Guía 6 habla de un compartimento seco).

   El mini fútbol: `futbol_3d.py` (la carpeta de datos es la subcarpeta `futbol`). La cancha de la Guía 7 a escala
   1:200 sobre la base de 60 × 40 cm, con las porterías y el soporte del marcador hechos con las mismas funciones de
   `..\futbol_stl.py`; los sensores FC-51 acostados en el pie de cada portería (medidas de
   `..\verificar_futbol_stl.py`), sus cables por el borde de la base, y la pantalla con el buzzer detrás del soporte.
   La pantalla cambia de imagen como en el programa (el silbato, los goles y el tiempo) y el LED del sensor se prende
   al calibrar. El soporte va sobre la mesa detrás de la cancha y el Arduino con la protoboard detrás de él: propuesta
   (la guía dice "a un lado de la cancha, mirando hacia los jugadores").

   El puente levadizo: `puente_3d.py` (la carpeta de datos es la subcarpeta `puente`). Las orillas, las hojas, las
   torres y el soporte del sensor se arman con las mismas piezas de `..\puente_stl.py`; el río de 16,4 cm en la base
   de 50 × 30 cm, los servos acostados en el cajón de cada orilla y las hojas que giran en espejo (A +ángulo,
   B −ángulo) con la velocidad de `moverPuente()`. El semáforo prende cada LED con su brillo (`led_v`, `led_a`,
   `led_r` en los efectos). El Arduino y la protoboard van sobre la mesa a la derecha de la base y los cables de la
   orilla B cruzan el río por el borde de atrás: propuesta (las guías no dicen dónde van las placas).

   El robot con app: `robot_3d.py` (la carpeta de datos es la subcarpeta `robot_video`). El chasis, los postes, la bandeja
   y el soporte del sensor salen de `../robot_stl.py` y el lugar de los motores, las ruedas y las piezas de la
   bandeja, de `../verificar_robot_stl.py`. Cada cable va al mismo pin o agujero que en el diagrama (30 cables,
   numerados como en `circuito.json`); los de los motores y los de la pila de 9 V suben por los pasos de los cables
   en dos etapas (hasta el chasis en la Parte 1 y hasta la bandeja en la Parte 2). En la prueba de motores las ruedas
   hacen adelante, atrás, giro y pausa con el robot sobre una caja. También hay una toma de cómo se enroscan las
   tuercas (`tuercas`) y una vuelta de 360° al robot completo (`completo360`). Propuestas (las guías no lo dicen): los
   dos interruptores en el borde izquierdo de la bandeja; la protoboard de 400 puntos girada, a lo largo del borde
   derecho y delante del L298N, saliendo unos 36 mm de la bandeja (no cabe entera), con el L298N 3,5 mm más atrás; y
   el HC-05 con cinta doble faz entre el paso de los cables y la protoboard, con los pines hacia el paso de los
   cables.

   La Parte 4 del robot (instalar la app, emparejar el HC-05 y manejar: Guía 7 con app, Parte 2, y Guía 11 con app)
   usa tres tomas más: `bt` (se encienden los interruptores; el LED del HC-05 parpadea rápido y, a los 7 s, lento),
   `app_caja` (el robot sobre la caja y las ruedas girando con cada botón) y `manejar` (el robot en el piso avanza,
   retrocede, gira, cambia de velocidad y se detiene al cerrar la app, frente a una caja). Lo que se presiona en la app
   y cuándo está en `robot_app_guion.py`, que usan las tomas 3D y `componer.py`, para que el celular y el robot vayan
   al mismo tiempo. El celular (Archivos, el aviso de apps desconocidas, el instalador, el permiso de dispositivos
   cercanos, los Ajustes de Bluetooth con la clave y la app de las guías 6 y 7) se dibuja con `celular.py`: los
   textos de Android son los de un celular en español y cambian un poco según la marca. La app no se ha probado con
   un HC-05 real (Guía 11, notas del docente): la batería (7.4 V) y la distancia del video son de ejemplo.

   La garra robótica (guías 8, 9 y 10 de la versión Blender práctica): `garra_3d.py` (la carpeta de datos es la
   subcarpeta `garra`). Las piezas impresas son los STL de `STL\Garra robotica - STL para imprimir` (de `..\garra_stl.py`),
   puestos como en `..\garra_armada_render.py`; al importarlos se unen sus vértices repetidos para que las sombras no se
   escapen. Las articulaciones giran con objetos vacíos encadenados (base → hombro → codo → engranes) y los ángulos
   son los de los servos (90° la L, 60° la pinza a medio abrir); los cables de cada servo bajan pegados al brazo y se
   doblan con él (ganchos Hook). La pinza se arma aparte, delante del brazo, y después se lleva al codo. Cada cable del
   circuito va al mismo pin o agujero que en el diagrama (31 cables, numerados como en `circuito.json`). Propuestas
   (las guías no lo dicen): el Arduino y la protoboard sobre la mesa delante de la garra, con las filas de arriba hacia
   ella; los conectores de los servos entre la base y la protoboard; el jack hembra junto a la protoboard y la fuente a
   la derecha de la garra; y los cables de los servos por detrás del brazo.

2. **Videos** (Python con Pillow y ffmpeg):

   ```
   python componer.py "<carpeta de tomas>" "<carpeta de datos>" "<carpeta de salida>" [1 2 3 4] [--muestras] [--rapido] [--doble | --banda | --invernadero | --futbol | --puente | --robot | --garra]
   ```

   El guion (qué escena va y con qué texto) está en `parte1()`, `parte2()` y `parte3()` (y sus versiones `_doble`,
   `_banda`, `_invernadero`, `_futbol`, `_puente`, `_robot` y `_garra`). Una toma 3D se puede partir en tramos (`desde`, `hasta`, en segundos) para que cada
   texto vaya con su parte de la animación: si el texto dura más, se queda quieto el último cuadro del tramo. Los
   textos salen de las guías. En el circuito (`escena_circuito`) la cámara se acerca a cada cosa nueva, la marca con
   un círculo amarillo y una flecha, y el cable se va tendiendo desde donde dice el texto; las capas de cada paso se
   cargan solo mientras se dibuja ese paso (cada capa ocupa unos 16 MB). Abrir el programa final se muestra con una
   ventana del Explorador y el aviso «Moviendo» de Arduino IDE dibujados. `--muestras` hace una hoja con cuadros de
   cada escena sin hacer el video. Cada texto dura 1,4 s más 0,36 s por palabra (se puede pausar o retroceder).

3. **Música:** `musica.py` la compone con números (batería suave, bajo, acordes y campanitas a 112 pulsos por
   minuto), así que no tiene derechos de terceros. `componer.py` la llama sola con la duración de cada video.

4. **Espacio en disco:** los PNG de las tomas ocupan mucho (unos 3 GB por cada 10 tomas en 720p). Cuando los videos
   de un proyecto están listos, cada toma se puede guardar como un video de alta calidad
   (`ffmpeg -framerate 30 -i <toma>\%04d.png -c:v libx264 -crf 12 -pix_fmt yuv444p <toma>.mp4`) y borrar sus PNG; se
   recuperan con `ffmpeg -i <toma>.mp4 <toma>\%04d.png`.

## Videos de presentación (2D, con voz)

Un video corto (4 a 5 minutos) por proyecto, para que los equipos preparen su presentación: de qué trata, cómo
funciona y cómo se armó y programó. Son animaciones 2D dibujadas con Pillow (sin Blender), imágenes de las guías,
trozos de los videos paso a paso y una voz que narra, con subtítulos abajo. El contenido sale de las guías de la
versión que usa cada equipo y de `Códigos finales`.

1. **Voz:** [Piper](https://github.com/OHF-Voice/piper1-gpl) (sin internet), instalado en un entorno propio en
   `..\Voces Piper\entorno` (fuera del repositorio) con las voces en `..\Voces Piper\modelos`. Se usa
   `es_MX-claude-high` (licencia Apache 2.0). `voz.py` se corre con ese Python y graba cada frase en un .wav; si el
   texto no cambia, no la vuelve a grabar. Algunas palabras se escriben como se pronuncian solo en el texto de la
   voz (led, búzer, mílis, Tínkercad, lup, tres de).
2. **Guion:** `presentacion_<proyecto>.py` con la función `guion(trabajo)`, que devuelve el nombre del video y sus
   escenas. Cada escena tiene sus frases `(texto en pantalla, texto para la voz)` y una función que dibuja cada
   cuadro; las animaciones se sincronizan con el inicio de cada frase. Las piezas comunes (portada, separadores,
   imágenes con acercamiento, trozos de video, código resaltado, preguntas y lista final) están en
   `presentacion_comun.py`.
3. **Armar el video:**

   ```
   python presentacion.py <proyecto> "<carpeta de trabajo>" "<carpeta de salida>" [--muestras] [--rapido]
   ```

   Cada escena dura lo que dura su narración. La música (`musica.py`) va suave debajo de la voz y más fuerte en el
   logo y en el cierre. `--muestras` hace una hoja con dos cuadros de cada escena y dice cuánto dura el video.
   Hechos (13 dic 2026), uno por proyecto con la versión que usa cada equipo: `dispensador` (Tinkercad práctica),
   `dispensador_doble` (doble práctica), `banda` (práctica), `invernadero` (práctica), `futbol` (práctica con
   Wokwi), `puente` (Tinkercad práctica), `garra` (Blender práctica), `laberinto` (práctica con Wokwi; no tiene
   videos paso a paso, así que solo lleva animaciones e imágenes) y `robot` (práctica con app).
   Los tramos de los videos paso a paso (`CLIP_ARMADO`, `CLIP_PRUEBA`) se eligen con una hoja de contactos:

   ```
   ffmpeg -i "<video>.mp4" -filter_script:v hoja.txt -frames:v 1 hoja.jpg
   ```

   donde `hoja.txt` tiene `fps=1/6,scale=240:-1,drawtext=fontfile='C\:/Windows/Fonts/consolab.ttf':text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=8x8`.
