# Estado del proyecto · Plataforma de guías STEAM

*Última actualización: 20 de diciembre de 2026*

Este documento resume qué está hecho, qué falta y cómo retomar el trabajo.
Para usar la plataforma, ver `LEEME.md`. Para escribir guías, ver `COMO_AGREGAR_PROYECTOS.md`.
Respaldo del código y las guías en GitHub: https://github.com/byron365/plataforma-guias-steam (ver `LEEME.md`).

> **Estado:** las animaciones de los 11 proyectos están completas (112 en la galería, 129 bloques en las guías).
> **Archivos de trabajo del equipo:** listos (10 de octubre), ver sección 2.1.1.
> **13 de octubre:** guías paso a paso, bitácora del equipo, revisión de las 154 guías y nombres de Blender 5.2
> (secciones 2.1.2 a 2.1.5).
> **14 de octubre:** proyecto respaldado en GitHub (público; sin datos de estudiantes ni contraseña) y animación de
> simetría con los nombres de Blender 5.2. Para subir cambios: `git add -A`, `git commit -m "…"`, `git push` (ver `LEEME.md`).
> **16 de octubre:** el Dispensador, el Mini invernadero, el Puente levadizo y el Laberinto tienen versión **Tinkercad (bloques)** de sus guías de diseño 3D;
> el docente elige la versión de cada equipo (sección 2.1.6).
> **17 de octubre:** imagen 1.3 del Mini invernadero (sensor de humedad) hecha y probada en Tinkercad Circuits.
> **20 de octubre:** guías 2 y 3 del Puente (versión Tinkercad) reestructuradas: diseño 3D completo del puente en
> piezas imprimibles (sección 2.1.6). Guías 4 a 8 adaptadas al puente impreso el 30 de octubre.
> **21 de octubre:** Dispensador con una tercera versión, **"Doble: cereal y líquido (Tinkercad)"** (guías 2, 3 y 5),
> para un grupo que hace un dispensador doble con bomba (sección 2.1.6). Nuevo campo `"base"` en las versiones.
> También el **dispensador sencillo (versión Tinkercad)**: guías 2 y 3 reestructuradas con la misma torre impresa y nueva
> Guía 4 para armar lo impreso; la programación empieza en la Guía 5 (sección 2.1.6).
> **Mini fútbol (versión Tinkercad)** reestructurado igual: 2T portería, 3T soporte del marcador (pieza nueva), 4T cancha +
> marcador en Wokwi, 5T sensores reales (sección 2.1.6). Corregida la escena de la Guía 13T (el Cubo no pasa de 200 mm).
> **Laberinto (versión Tinkercad)** reestructurado: 2T tablero, 3T marco y torres (soporte cardán rediseñado: el de
> antes pedía cubos de 240 y 220 mm), 4T armar, 5T control + 3 piezas pequeñas, 6T con el código del juego (sección 2.1.6).
> **23 de octubre:** **Robot con mando** con versión nueva **"Práctica (6 sábados)"** (guías 2 a 6 nuevas, chasis y mando
> impresos). Las versiones ahora pueden tener menos guías que el proyecto (`"guias"` en `proyecto.json`; sección 2.1.6).
> **24 de octubre:** **Garra robótica** con versión nueva **"Blender práctica (7 sábados)"** (guías 2 a 7, sección 2.1.6).
> **30 de octubre:** listas de materiales en Word por grupo (`herramientas/lista_materiales.py` + `herramientas/materiales/<proyecto>.json`; salida e imágenes de Wikimedia Commons en `..\Listas de materiales\`). Hecho: Puente levadizo (2 grupos, versión Tinkercad).
> Guías **4 a 8 del Puente (versión Tinkercad)** adaptadas al puente impreso (sección 2.1.6). Lista del puente revisada por Bairon
> (protoboard de 400, 2 servos, eliminador de 9 V, sin consumibles de la academia) y guías **11 y 12 Tinkercad** con mejoras sin comprar piezas.
> **30 de octubre (resumen):** versiones prácticas con **simulación primero y armado después**: Puente y Dispensador
> (sencillo y doble) en 8 sábados con Tinkercad Circuits; Robot con mando en 9 y Banda en 10 (LCD 16 × 2 I2C en vez de
> OLED/MAX7219); Mini invernadero en 8 con Wokwi (y la Guía 4 en Tinkercad). Fuente de 5 V con jack hembra en lugar de
> pilas o cargador pelado. `servidor/contenido.js` sigue la cadena de versiones base. Listas de materiales en Word para
> Puente, Dispensador, Banda e Invernadero (`herramientas/lista_materiales.py`, acepta un grupo).
> **31 de octubre:** **Garra robótica** práctica pasa a **9 sábados**: simulación en Tinkercad Circuits (guías 4 a 6), piezas en
> Blender (7) y armado físico (8 y 9), con fuente de 5 V con jack (sección de la versión práctica de la Garra).
> **31 de octubre:** **Mini fútbol** con versión nueva **"Práctica con Wokwi (9 sábados)"** (base `tinkercad`): guías 1 a 3
> iguales; 4 a 6 simulan el marcador en Wokwi (goles; tiempo del partido; antirrebote, estadísticas y programa final),
> 7 revisa las piezas impresas y arma la cancha, 8 sensores, calibración y marcador real, 9 prueba de 20 goles, reglas y
> torneo. Programas compilados con arduino-cli. [ ] Pasar al equipo a la versión nueva (desde el panel).
> [ ] Imagen nueva 6.1P (Monitor serie en Wokwi) y las de la versión completa que faltan: 4.1, 5.1, 5.2, 5.3 y 9.1 (la 3.1 y la 3.2 ya están).
> **6 de noviembre:** **Robot** con versión nueva **"Práctica con app (9 sábados)"** (id `app`, base `practica`): el mando físico se reemplaza por una
> app de Android en **MIT App Inventor** (botones con velocidad y telemetría en la app). Salen el segundo Arduino, el segundo HC-05, el joystick, la LCD,
> la caja del mando y los comandos AT. G1 un solo Arduino y Monitor serie · G2 y G3 sin caja · G4 igual · G5 programa final con el Monitor en serie como
> app (`#define bt Serial`, fin de mensaje `\n` o `;`) · G6 y G7 la app · G8 armar · G9 HC-05, emparejar y manejar. Proyecto de referencia `equipo_robot_app`
> en la cuenta del docente (141 bloques, sin errores, genera el APK). `protocolo.js` tiene `sistema="robot-app"`.
> [ ] Probar la app con un celular y un HC-05 real. [ ] Decidir si el equipo del robot pasa a esta versión. Lista de materiales hecha (`herramientas/materiales/robot-telemetria.json`, con `lista_materiales.py robot-telemetria <carpeta> <grupo> app`).
> **6 de noviembre:** animación nueva `perillas-color` en la Guía 5 práctica de la **Banda**: tres perillas que imitan al sensor de color, con la pantalla, la canaleta y la línea de `leerColor()` que decide. Probada en la galería.
> **6 de noviembre:** **Banda**, guías 6 y 8: el I2C funcionaba; faltaba el pulsador en D2 y el paro solo actuaba mientras se presionaba. Paro con enclavamiento (un toque detiene y otro reanuda), `bool antes = true` y, en la Guía 6, color en vivo y PARO en la fila de abajo. Probado en Tinkercad en una copia del diseño. [ ] Rehacer la imagen 6.1S con el pulsador.
> **Pendiente (30 de octubre):** lista de materiales del **Robot con mando** (Bairon quiere revisarla con calma; cambia por la LCD 16 × 2 I2C y los cables macho–hembra).
> **6 de noviembre:** **Laberinto** con versión nueva **"Práctica con Wokwi (7 sábados)"** (base `tinkercad`), simplificada a pedido de Bairon:
> solo los dos servos con el joystick, **sin sensor de meta, pantalla ni buzzer** (tiempos con el celular). Guías 1 a 3 propias (mismos campos que
> las Tinkercad, sin mencionar el sensor); 4 simula en Wokwi y deja el programa final `equipo_NOMBRE_control`; 5 revisa piezas, diseña la base del
> joystick, fija torres y deja los servos en 90° con fuente de 5 V con jack; 6 arma y ajusta; 7 práctica, reglas y torneo. La animación `laberinto`
> acepta `pantalla="no"`. Imágenes 2.1P y 5.1P sacadas de la 2.1T y la 5.1T. Programas compilados.
> [ ] Pasar al equipo a la versión nueva (desde el panel). [ ] Imágenes 6.1P y 9.1.
> Lista de materiales hecha (`herramientas/materiales/laberinto-inclinable.json`; `lista_materiales.py` acepta la versión como
> cuarto argumento, para generar la lista antes de cambiar al equipo de versión).
> **Próximo paso:** probar en clase el modo paso a paso y la bitácora, revisar los puntos "Para revisar" de
> `REVISION_GUIAS.md` y completar los pendientes del docente (sección 2.2).
> **6 de noviembre (visor y pruebas):** botón **Ampliar** en todas las imágenes de las guías y del panel docente
> (`publico/js/visor-imagen.js`). **Mini invernadero:** Guía 5 práctica probada en Wokwi, imágenes 5.1P y 5.2P y circuito en
> `herramientas/wokwi/`. **Banda:** simulador de perillas de color (Guía 5) y paro y pantalla corregidos (guías 6 y 8).
> **7 de noviembre (descargas):** apartado **Descargas** en la bitácora: cada equipo baja en PDF sus guías desbloqueadas
> (en blanco, sin notas del docente; `servidor/pdf.js` con Edge) y su lista de materiales (PDF del Word, `listas_a_pdf.py`).
> **Garra, guías 6 práctica y 7:** el programa final no compilaba en Tinkercad (`'Servo' was not declared`): se agregó la línea
> `void mover(Servo &s, int &actual, int meta);` debajo de `Servo base…`. Probado en Tinkercad: compila y el pulsador hace la rutina.
> **Mini fútbol:** Guía 6 práctica probada en Wokwi (Monitor serie y antirrebote), imagen 6.1P y circuito en `herramientas/wokwi/`.
> Lista de materiales de la versión Práctica (`herramientas/materiales/mini-futbol.json`, 10 materiales, con eliminador de 9 V
> para jugar sin computadora); la cancha se forra con cartulina verde (Guía 7 práctica). Faltan las imágenes 4.1, 5.1, 5.2, 5.3 y 9.1.
> **Listas de materiales, columna "¿Quién lo consigue?"** en las 11 listas (la del segundo equipo de mini fútbol se hizo copiando
> el Word del primero, que tiene imágenes cambiadas por Bairon; el segundo equipo de la banda queda sin lista por decisión de
> Bairon): `herramientas/reparto_materiales.py` reparte las
> compras para que cada integrante gaste parecido, sobre los Word ya existentes (conserva los cambios hechos a mano). Precios de
> referencia en `herramientas/materiales/precios.json` (Steren en línea, 7 de noviembre; el resto estimados: Casa Rivas no
> publica precios y Facebook pide sesión). Los integrantes están en `..\Listas de materiales\integrantes.json` y el resumen de
> gastos en `reparto.md` (fuera del repositorio).
> **STL del puente revisados y corregidos** contra los planos reales del SG90 y del HC-SR04 (detalle en la sección del puente).
> Verificación en Blender: `herramientas/verificar_puente_stl.py` (carga los STL y los compara con modelos del servo, su cable,
> la torre, los LEDs, el buzzer y el sensor; mide choques y saca dos imágenes).
> **[x] Revisión de todos los STL terminada (12 de noviembre)** con el mismo método del puente (medidas reales de cada
> componente con margen, salida de cables, que las piezas encajen entre sí, comprobado en Blender con un script
> `herramientas/verificar_<proyecto>_stl.py` por proyecto): Dispensador (compuerta y torre del líquido), Robot (orejas,
> rebaje de tuerca, soporte del sensor y bandeja), Mini fútbol (portería con pie del sensor y soporte del marcador), Banda
> (oreja del soporte del motor) y Laberinto (lado de adelante del marco y distancia entre torres). Ver sus secciones.
> [ ] Reimprimir las piezas corregidas de cada equipo y rehacer las imágenes que muestran las piezas anteriores.
> [x] **Diseños de referencia en el Tinkercad del docente actualizados (12 de noviembre)** con las medidas nuevas (22 diseños):
> Puente (orilla, torres del semáforo y del buzzer, soporte del sensor y propuesta completa, con las torres detrás de la
> ranura), Dispensador (compuerta, torre del líquido y las dos propuestas), Robot (chasis, soporte del sensor, bandeja y
> propuesta), Mini fútbol (portería, soporte del marcador y propuesta), Banda (rodillos y soportes, propuesta), Laberinto
> (marco, piezas pequeñas y propuesta, con las torres a 21,5 cm) e Invernadero (modelo piezas y propuesta). Se editaron por
> JavaScript sobre los bloques (editor: `tinkercad.com/codeblocks/edit?doc=<id>`; ayudas en localStorage 'ayudasRevision'),
> se ejecutaron con ▷ y se comprobó al recargar que quedaron guardados. Las hojas del puente, el embudo, la torre del
> cereal, las torres del laberinto y la caja del mando no cambiaron.
> [x] **Clip de la manguera del Mini invernadero** revisado (12 de noviembre): hueco 7,5 → 8,5 mm (manguera de 8), abertura 4 → 6 mm
> (con 4 había que abrir el anillo de PLA y se podía quebrar) y pestaña parada de 20 × 4 × 8 bien unida al anillo (antes, placa
> de 2 mm a media altura, casi suelta y con soportes). Guía 2T y 7 práctica actualizadas; `herramientas/invernadero_stl.py` y
> `herramientas/verificar_invernadero_stl.py`; STL en `..\STL\Mini invernadero - STL para imprimir\`. [ ] Reimprimir el clip,
> rehacer la imagen 2.5T (el diseño "Invernadero - modelo piezas" ya está actualizado).
> [x] **Soporte del servo y bisagra del invernadero** revisados el mismo día: el soporte no tenía salida para el cable del
> servo (0,45 mm entre su punta y la pared; cable de 1,2): **ranura del cable** de 6 mm. La bisagra tenía el nudillo (Ø6)
> centrado en el grueso de la hoja, que quedaba 1,5 mm al aire (soportes, no se pegaba plana), y el agujero de 3 mm no
> dejaba pasar un palito de 3: hoja y **nudillo de Ø7** apoyados en la cama, **agujero de 3,5**. Guías 2T y 6 práctica
> actualizadas; STL en la misma carpeta. [ ] Reimprimir el soporte y las 2 hojas; rehacer las imágenes 2.3T y 2.4T.
> **12 de noviembre (guías de armado, en curso):** diagramas de conexiones paso a paso con los dibujos reales de las piezas
> de Fritzing (fritzing-parts, CC BY-SA 3.0, crédito escrito en cada imagen). `herramientas/diagramas_armado.py <proyecto>
> <carpeta de piezas> <salida>` compone los SVG y exporta PNG con Inkscape. Piezas descargadas en `..\Diagramas\piezas\`
> (con sus licencias y las medidas de los pines en `consultas\`). Hecho de prueba: **Puente levadizo** (`..\Diagramas\puente\`,
> pasos 1 a 10 + completo; tabla de conexiones de la Guía 7 práctica). A Bairon le gustaron. Pendientes para la próxima sesión:
> - [x] **Resaltado del paso nuevo cambiado (13 de noviembre)** (el halo amarillo se confundía con el cable amarillo). Bairon eligió:
>       (1) lo de los pasos anteriores apagado (gris claro o transparente; Arduino y protoboard siempre normales) y lo nuevo a
>       todo color, y (4) etiquetas en las puntas de los cables nuevos con el agujero o pin ("D4", "E12", "A16", "fila −").
>       Hecho: además, "220 Ω" sobre cada resistencia en su paso. Las imágenes con halo quedaron en
>       `..\Diagramas\puente\anteriores (halo amarillo)\`. Avance publicado en una página privada de claude.ai.
> - [x] Bairon aprobó los diagramas ("quedaron excelente"), con los 2 cables entre las filas de arriba y de abajo y el orden
>       de la protoboard (botón 2–4, buzzer 8, LED rojo 12–16, amarillo 17–21, verde 22–26).
> - [x] **Puente, versión práctica pasa a 10 sábados (13 de noviembre)**, decisiones de Bairon: las guías de armado siguen a
>       la Guía 7; tienen otro color; la Guía 7 deja que el docente suba el programa de centrado; la Guía 9 es un sábado entero.
>       - **Guía 7** (Armamos el puente de verdad): sin la Parte 5 (circuito); el docente sube el programa de centrado (código en
>         su nota); tiempos 15 + 15 + 40 + 35 + 5 + 10. Se quitó la pregunta de la bitácora (pasó a la 8) y el .ino del archivo.
>       - **Guía 8 nueva** (Armamos el circuito paso a paso, `tipo: armado`): cómo leer los diagramas, filas + y −, semáforo,
>         buzzer y botón, sensor, servos y eliminador, revisión cable por cable. Imágenes 8.1A–8.11A (los diagramas).
>       - **Guía 9 nueva** (Subimos el programa al Arduino, `tipo: armado`): partes de Arduino IDE, placa y puerto, verificar,
>         subir y la comparación con el simulador (antes Parte 1 de la Guía 8). Imágenes 9.1A–9.4A: capturas reales de Arduino
>         IDE 2.3.10 en español (tomadas por el puerto de depuración de Electron, sin Arduino conectado: por eso 9.2A no muestra
>         el COM y la Parte 4 solo señala el botón Subir). Después se dejó el IDE en inglés, como estaba.
>       - **Guía 10** (la antigua 8, Ajustamos el puente y lo presentamos): sin la Parte 1; campos g10p-…; tiempos 40 + 10 + 55 + 5 + 10.
>       - No había respuestas guardadas de las guías 5 en adelante, así que cambiar los números no afecta a los equipos.
>       - Plataforma: `tipo: armado` en el encabezado → color morado (tarjeta, número, etiqueta "Práctica de armado" y portada).
>         También se corrigió que la lista mostrara la sesión de la versión Blender en las guías de otras versiones.
> - [ ] Rehacer la 9.2A con un Arduino conectado (para que se vea el puerto COM) y, si se quiere, una captura después de subir.
> - [ ] Revisar con Bairon: el paso 10 (eliminador en el jack sin enchufar en la Guía 8, se enchufa en la 9), la bitácora de la
>       Guía 7 (quedó solo la foto) y el botón en las filas B y E en vez de sobre la canaleta (nota del docente en la Guía 8).
> - [x] **Dispensador, versiones práctica y doble práctica pasan a 10 sábados (13 de noviembre)**, con la misma estructura
>       que el puente (Bairon: "sigamos con el siguiente proyecto"; se eligió el Dispensador porque sus dos equipos ya terminaron
>       la Guía 6). Las respuestas guardadas llegan hasta la Guía 6: cambiar los números no afecta a los equipos.
>       - **Guía 7** (las dos): solo armado mecánico. El docente deja el servo en 0° (programa en su nota; antes se subía
>         `equipo_NOMBRE_compuerta` de la Guía 1); la revisión de la abertura y el programa final pasaron a la 9. Tiempos
>         25 + 15 + 50 + 15 + 5 + 10 (sencillo) y 15 + 15 + 45 + 25 + 5 + 15 (doble).
>       - **Guía 8** (armado): sencillo con LED (patas dobladas: corta a la fila −, larga a A9), buzzer en C2/C5, botón en
>         A/D 17–19 y servo; doble con 2 botones (C en 20–22, L en 15–17), módulo relé (IN D8) y fuente, jack y bomba.
>         Imágenes 8.1A–8.6A y 8.1AD–8.9AD (`diagramas_armado.py dispensador` y `dispensador-doble`; relé, jack y bomba son
>         dibujos propios). En el doble, el cable del botón L a la fila − cruza el de D2 (único cruce).
>       - **Guía 9** (armado): Arduino IDE, programa final, subir, botón y revisión de la abertura (doble: fuente, botones C y L),
>         y la comparación con el simulador (antes Parte 1 de la Guía 8). Capturas 9.1A–9.4A y 9.1AD–9.4AD con los programas
>         del dispensador.
>       - **Guía 10**: la antigua 8 sin su Parte 1; campos g10p-… / g10dp-…; tiempos 45 + 10 + 50 + 5 + 10.
>       - `diagramas_armado.py`: lo común (Arduino, protoboard, paso 1 y cables por la canaleta) quedó en
>         `arduino_y_protoboard()` y el servo de abajo en `servo_hacia_la_derecha()`; las imágenes del puente salen idénticas.
> - [x] **Robot con mando, versión "Práctica con app" pasa a 11 sábados (13 de noviembre)**, misma estructura (su equipo va en la
>       Guía 7; respuestas guardadas hasta la 5). La versión "Práctica" con mando físico no tiene equipos y no se tocó.
>       - **Guía 8**: solo el armado mecánico (piezas, piso de abajo, bandeja); tiempos 15 + 45 + 45 + 5 + 10.
>       - **Guía 9 nueva** (armado): las dos fuentes con GND común, L298N y motores, 5V y GND repartidos en la protoboard
>         pequeña (números 17 y 5: propuesta del dibujo, para revisar con Bairon), HC-SR04, divisor de la batería y HC-05 con su
>         divisor. Imágenes 9.1AR–9.10AR (L298N y batería 2S dibujados; HC-05, pila de 9 V, fusible, interruptor, protoboard
>         pequeña y motor TT de Fritzing). Las señales del L298N se cruzan en el dibujo: con el orden de sus pines no hay forma de evitarlo.
>       - **Guía 10 nueva** (armado): Arduino IDE, prueba de motores (antes Guía 8) y programa final con `SoftwareSerial` (antes
>         Guía 9). Capturas 10.1AR–10.4AR con el programa final ya cambiado.
>       - **Guía 11**: la antigua 9 sin el HC-05 ni el programa final; campos g11a-…; tiempos 10 + 25 + 40 + 25 + 5 + 15.
>       - Referencias corregidas en las guías 4, 5 y 7 con app. `contenido.js`: los títulos de la lista ya no muestran las
>         comillas de YAML (la Guía 7 salía como 'La app (2)…').
> - [x] **Mini fútbol, versión "Práctica con Wokwi" pasa a 10 sábados (13 de noviembre)**. Sus dos equipos de esta versión
>       tienen respuestas hasta la Guía 6 (el de la versión normal, hasta la 2): cambiar números no los afecta.
>       - **Guía 7** sin cambios (ya era solo piezas y cancha).
>       - **Guía 8** (armado): instalar sensores, pantalla y buzzer (antes Parte 1) y conectar con diagramas: sensores FC-51
>         directo a D4 (roja) / D3 (azul) y a las filas + y −, botón de inicio sobre la canaleta (E6–F8, A6 → D2, J8 → fila −),
>         buzzer directo a D5, OLED a A4/A5 y a las filas de abajo. Imágenes 8.1A–8.7A (OLED dibujada; FC-51 de Fritzing).
>       - **Guía 9** (armado): Arduino IDE, programa de prueba y calibración, librerías y programa final (antes Partes 3 y 4 de
>         la 8; campos g9a-…). Capturas 9.1A–9.4A con el programa del marcador armado con las guías 5 y 6 (compila con las
>         librerías Adafruit instaladas en la PC del docente).
>       - **Guía 10**: la antigua 9 (prueba de 20 goles y torneo), campos g10p-…. Referencias corregidas en las guías 4 y 6.
> - [x] **Garra robótica, versión "Blender práctica" pasa a 11 sábados (13 de noviembre)**, misma estructura (su equipo va en
>       la Guía 6, con respuestas hasta la 4).
>       - **Guía 8**: solo el armado (centrar servos, base, plato, brazo y pinza); los servos los centra el docente (programa en
>         su nota). Tiempos 20 + 50 + 35 + 5 + 10.
>       - **Guía 9** (armado): las dos fuentes (el Arduino a las filas de abajo, la fuente de 5 V en el jack a las de arriba y
>         solo el GND común entre las dos filas −), los 4 servos (uno por paso), las 4 perillas en la mitad de abajo (patas
>         en F4–F8, F10–F14, F16–F20 y F22–F26, de izquierda a derecha pinza, codo, hombro y base, para que sus cables a A3…A0
>         no se crucen) y el pulsador sobre la canaleta (E27–F29). Imágenes 9.1A–9.10A (perillas vistas desde arriba: dibujo
>         propio). `arduino_y_protoboard(..., unir_filas=False)`: aquí no se unen las filas +.
>       - **Guía 10** (armado): Arduino IDE, programa de la rutina, prueba de las perillas y Monitor serie (antes Parte 5 de
>         la 8). Capturas 10.1A–10.4A con el programa de la rutina (Guía 6).
>       - **Guía 11**: la antigua 9 (límites, agarre, rutina y reto), campos g11p-…. Referencias corregidas en las guías 4, 5 y 6.
>       - Para revisar con Bairon: el orden de las perillas en el dibujo (pinza → base de izquierda a derecha).
> - [x] **Banda clasificadora, versión "Práctica" pasa a 11 sábados (13 de noviembre)**, misma estructura (sus dos equipos
>       van en la Guía 6, con respuestas hasta la 6).
>       - **Guía 7**: solo el armado (banda, túnel, sensores, puente, servo) y la canaleta pegada con el servo en 90°: el
>         programa lo sube el docente (en su nota). Tiempos 10 + 45 + 30 + 25 + 5 + 5.
>       - **Guía 8** (armado): los circuitos de los dos nodos. Nodo banda (8.1A–8.10A): el Arduino a las filas de abajo, la
>         fuente en el jack a las de arriba, GND común, TIP41C de pie con las patas B, C, E en A7, A8, A9, D9 → E3 y 220 Ω
>         C3–C7, 10 kΩ D7–D11 con A11 a la fila − (base → 10 kΩ → GND), emisor E9 → fila − de abajo, colector B8 → B15, LED
>         en A15/A16 con 220 Ω D16–D20 y A20 → fila +, perilla F22–F26 (A0) y sensor IR (D2; VCC y GND en las filas de la
>         fuente). Clasificador (8.11A–8.18A): bus I2C en dos números de su protoboard (A5 → 17 = SCL, A4 → 18 = SDA; ahí
>         van el TCS34725 y los cables a A4/A5 de la banda), la pantalla en los pines SDA y SCL de arriba del Arduino, botón
>         de paro E24–F26 (D7), servo con la fuente de la banda (D6) y GND común; el nodo banda se dibuja en pequeño.
>       - **Guía 9** (armado): Arduino IDE, prueba con el LED, cambio al motor + diodo + capacitor (9.5A–9.7A, con
>         `diagramas_armado.py banda-motor`), nodo banda, color crudo (librerías), nodo clasificador y primera prueba.
>         Capturas 9.1A–9.4A con el programa de prueba del LED. Campos g9a-… (antes g7p-led/motor/pruebas y g8p-…).
>       - **Guías 10 y 11**: las antiguas 9 y 10 (calibrar; luz, ángulos y lote final), campos g10p-… y g11p-…. Referencias
>         corregidas en las guías 4, 5 y 6.
>       - Para revisar con Bairon: el sensor IR en las filas de la fuente (el texto decía "VCC → 5V"), el bus I2C en la
>         protoboard del clasificador y la pantalla en SDA/SCL de arriba (en un pin cabe un solo cable), la 10 kΩ de D7 a
>         D11 con un cable a GND, y el LED y el motor en el número 15 (con un cable desde el colector).
> - [x] **Mini invernadero, versión "Práctica con Wokwi" pasa a 9 sábados (13 de noviembre)**, misma estructura (sus dos
>       equipos van en la Guía 5, con respuestas hasta la 5).
>       - **Guía 6**: solo el armado (cuerpo, ventana, bisagra y el servo con el palito); el servo lo pone en 0° el docente
>         (programa en su nota). Tiempos 10 + 35 + 25 + 35 + 5 + 10.
>       - **Guía 7** (armado): revisar plantas y el circuito en 8 pasos (7.1A–7.9A): servo D9, botón D2 (patas A24–D26), luz
>         D6 (LED blanco con cables macho–hembra, 220 Ω C13–C17), sensor de humedad A0 (abajo a la derecha), DHT11 D7 (S → A8),
>         relé D8 y la fuente con el jack y la bomba (igual que el dispensador doble); después el agua (bomba, clip, sensor).
>       - **Guía 8** (armado): revisar plantas, Arduino IDE, programa de la ventana y elegir el ángulo (antes en la Guía 6),
>         programa final con DHT11, calibrar el umbral y probar (antes en la Guía 7). Capturas 8.1A–8.4A con el programa de
>         la ventana. Campos g8a-….
>       - **Guía 9**: la antigua 8 (plantas, datos y demostración), campos g9p-…. Referencias corregidas en las guías 3, 4 y 5.
>       - Para revisar con Bairon: el orden de los pines del sensor de humedad del dibujo (AOUT, VCC, GND) y que las guías
>         7 y 8 también tienen la tabla de las plantas (para la gráfica de todos los sábados).
> - [x] **Laberinto, versión "Práctica con Wokwi" pasa a 8 sábados (13 de noviembre)**, decisión de Bairon (el armado
>       estaba repartido entre las guías 5 y 6; su equipo tiene respuestas solo en la Guía 1).
>       - **Guía 5**: sin circuito; los servos los centra el docente (programa en su nota). Tiempos 15 + 40 + 15 + 15 + 20 + 5 + 10.
>       - **Guía 6** (armado): el montaje del marco y el tablero y el circuito en 6 pasos (6.1A–6.7A): el Arduino abajo, la
>         fuente en el jack arriba, solo el GND común, servo del marco D9 y del tablero D10 (parados arriba, como la garra) y el
>         joystick debajo del Arduino con VRx y VRy derecho a A0 y A1 (+5V y GND dan la vuelta por abajo; dibujo propio).
>       - **Guía 7** (armado): Arduino IDE, programa del control (Guía 4) y ajuste del sentido y la inclinación. Capturas
>         7.1A–7.4A con el programa del control. Campos g7a-… (antes g6p-sentido, g6p-inclinacion, g6p-p1, g6p-foto).
>       - **Guía 8**: la antigua 7 (el torneo), campos g8p-…. Referencias corregidas en la Guía 4.
> - [x] **Las guías de armado de los 8 proyectos quedaron hechas (13 de noviembre).** Falta la revisión de Bairon de cada uno.
> - [x] **PDF de piezas impresas por equipo (21 de noviembre, a pedido de Bairon):** uno por equipo en
>       `..\Piezas impresas por equipo\` (14 PDF): imagen del proyecto armado (la 2.1 de sus guías) y una tabla con la imagen
>       de cada pieza (render del STL), archivo, para qué sirve, la nota de impresión de las guías, la cantidad y una casilla.
>       Cantidades de las listas de materiales de las guías de armado (banda 10 piezas, robot 7 con 4 postes, invernadero 2
>       hojas de bisagra, mini fútbol 2 porterías…). El equipo de mini fútbol sin versión (Blender) solo recibe las 2 porterías.
>       El generador está en el scratchpad de la sesión (lee la base en solo lectura).
> - [x] **Códigos finales (28 de noviembre, a pedido de Bairon):** carpeta `Códigos finales` junto a `Plataforma-guias`
>       (fuera del repositorio), con el programa final de cada proyecto en la versión que usan los equipos, ya con los
>       cambios de las guías posteriores (DHT11, SoftwareSerial, INPUT de los sensores, leerColor() de la Guía 11…), un
>       `LEEME.txt` con la guía de origen, las librerías y los valores que calibra cada equipo, y el APK del robot. Los 10
>       compilan para Arduino UNO (TCS34725 con copia mínima). Mini fútbol Práctica y Blender terminan con el mismo programa.
>       **En Descargas** (mismo día, decisión de Bairon: visibles desde el primer día): `"codigos"` en el `proyecto.json` de los
>       8 proyectos (carpeta y programas por versión; `CODIGOS_DIR` en el `.env`), ruta `/api/descargas/codigo/:archivo`.
>       Probado con sesiones de prueba de cada versión en uso: cada equipo recibe solo los suyos (la banda, sus dos programas);
>       las versiones sin equipo no reciben nada. Hay que reiniciar el servidor.
> - [x] **Videos paso a paso de las versiones prácticas (3 y 4 de diciembre):** 3 videos por proyecto (armado, circuito y
>       programa) que siguen las guías de armado, con el logo, "Docente: Bairon Alas", música alegre sin voz, tomas 3D de
>       dónde va cada pieza y el circuito cable por cable. Hechos: **Dispensador de comida (v2), Dispensador doble, Banda
>       clasificadora, Mini invernadero, Mini fútbol, Puente levadizo y Robot con app** (este último el 7 de diciembre, guías
>       8, 9 y 10 con app; rehechos el 7 de diciembre con lo que pidió Bairon solo para el video: **sin el fusible**, con la
>       **protoboard de 400 puntos** que compraron (5V y GND en sus filas + y −) y el **HC-05 sin divisor** (RXD directo
>       a D11), variante `robot-video` de `diagramas_armado.py`; las guías 8 y 9 y sus diagramas siguen como estaban.
>       También: frase inicial «vean el video completo una vez», vista de 360°, agujeros de los motores, toma de las
>       tuercas, y en la Parte 3 el código del robot de `Códigos finales` en lugar de `equipo_NOMBRE_robot.txt`; la
>       prueba de motores quedó en `Códigos finales\Robot con app y telemetría\prueba_motores` para compartirla). Del robot
>       hay además una **Parte 4** (7 de diciembre, a pedido de Bairon): instalar el APK en Android, emparejar el HC-05
>       (clave 1234) y manejar con la app, con el celular dibujado (`celular.py`) al lado del robot en 3D y el guion
>       compartido `robot_app_guion.py` (Guía 7 con app, Parte 2, y Guía 11 con app). Salen en 1080p en `..\Videos\<proyecto>\` (fuera del
>       repositorio) y en 720p en la página privada de avance. Herramientas y forma de uso en `herramientas/video/LEEME.md`
>       (`datos_circuito.py`, un `<proyecto>_3d.py` por proyecto para Blender 5.2 y `componer.py --<proyecto>`).
>       **Pendiente de Bairon:** revisar los videos y las propuestas de ubicación de cada uno (dónde van las placas y por dónde
>       pasan los cables, que las guías no dicen). **Puente:** los valores buenos son 90° abajo y 35° arriba con
>       `DISTANCIA_BARCO = 4` (como `Códigos finales`); las guías 4T, 5, 6, 7P y 12 y el video usan 0°/180°, 75° y 10 cm.
>       Bairon decidió dejar el video así y cambiar él mismo el código de las guías. **Robot:** propuestas de los
>       interruptores en el borde izquierdo de la bandeja, la protoboard de 400 puntos a lo largo del borde derecho
>       saliendo unos 36 mm (no cabe entera; el L298N 3,5 mm más atrás) y el HC-05 entre el paso de los cables y la
>       protoboard; [ ] decidir si las guías 8 y 9 también quitan el fusible, cambian a la protoboard de 400 puntos y
>       quitan el divisor del HC-05. **Garra robótica** (8 y 9 de
>       diciembre, versión Blender práctica, guías 8, 9 y 10 práctica; **no se subió a la página** porque ya no hay
>       espacio): `garra_3d.py` (usa los STL de `..\STL\Garra robotica - STL para imprimir\`) y `componer.py --garra`;
>       tomas 3D archivadas en `..\Videos\Garra robótica\tomas 3D`. [ ] Propuestas de ubicación a revisar: Arduino y
>       protoboard sobre la mesa delante de la garra (filas de arriba hacia ella), conectores de los servos entre la base y
>       la protoboard, jack hembra junto a la protoboard y fuente a la derecha de la garra, cables de los servos por detrás
>       del brazo, pinza armada aparte y unida al codo al final. Falta el video del Laberinto, si se quiere.
> - [x] **Videos de presentación con voz (13 de diciembre, a pedido de Bairon):** uno por proyecto (los 9, de 4:31 a
>       5:18), para que los equipos sepan qué decir al presentar: de qué trata, cómo funciona, cómo se armó y programó,
>       preguntas rápidas y lo que piden las guías para la presentación. Animaciones 2D con Pillow, imágenes de las
>       guías y trozos de los videos paso a paso, con la voz de **Piper** (`es_MX-claude-high`, sin internet, instalada
>       fuera del repositorio en `..\Voces Piper`) y subtítulos. Guiones `herramientas/video/presentacion_<proyecto>.py`,
>       piezas comunes en `presentacion_comun.py`; uso en `herramientas/video/LEEME.md`. Contenido solo de las guías de la
>       versión de cada equipo. Para revisar: la banda práctica y el robot con app no tienen tabla de presentación (se
>       adaptó la de la versión completa) y el laberinto no tiene videos paso a paso (solo animaciones e imágenes).
> - [x] **Banda clasificadora en la banda real (17 de diciembre):** los programas de `..\Códigos finales\Banda
>       clasificadora` cambiaron y **ya no son iguales a las guías** (Bairon decidió no cambiar las guías): funciona **por
>       pasos** (la banda se detiene sola en cada pieza, el clasificador lee, muestra, mueve la canaleta y confirma el número
>       de pieza), colores **rojo, verde y amarillo**, color más parecido con 5 lecturas, **modo calibrar** al encender con
>       el botón de paro (guarda en la EEPROM), vigilante del bus I2C en el nodo banda (se trababa sosteniendo SCL) y
>       programas de prueba (`banda_prueba_color`, `banda_escaner_i2c`). Explicado en el `LEEME.txt` de Códigos finales.
>       Cubos de 20 mm con chaflán de 1 mm: `herramientas/banda_cubos_stl.py` (revisa que pasen por túnel, puente y canaleta).
> - [x] **Carpeta "Proyectos Steam 2026" en Google Drive (20 de diciembre, a pedido de Bairon):** una carpeta por proyecto con
>       sus videos (paso a paso y presentación), códigos finales (con su parte del LEEME), guías en PDF de la versión que
>       usan los equipos y piezas 3D (STL de su versión, como en Descargas). Las guías se crearon con el script nuevo
>       `herramientas/guias_a_pdf.js` (mismo `servidor/pdf.js` de Descargas).
> - [x] **STL de referencia de la Garra (21 de noviembre):** `herramientas/garra_stl.py` hace las 7 piezas de la versión
>       Blender práctica con los pasos y medidas de las guías 2 y 3 práctica (base, plato giratorio, eslabones del hombro y del
>       codo, engranes motriz y seguidor con su mandíbula y placa de la pinza) en `..\STL\Garra robotica - STL para imprimir\`;
>       todas son sólidos cerrados. Imagen del conjunto `revision - garra armada.png` (`herramientas/garra_armada_render.py`
>       y `garra_armada_etiquetas.py`, armado como en la Guía 8 práctica). La garra **no** está en Descargas (sin `"stl"` en su
>       `proyecto.json`): los STL son de referencia del docente. [ ] Decidir si se ofrecen en Descargas.
>       - **Engranes corregidos en la Guía 3 práctica y la Guía 4 (21 de noviembre, a pedido de Bairon):** con solo
>         "12 dientes, radio 10, ancho 4", la extensión Extra Mesh Objects dejaba un aro hueco de 8 mm con dientes de unas
>         décimas que no engrana a 20,5 mm. Ahora el panel lleva **Teeth 12, Radio 10, Ancho 2, Base 8, Dedendum 2 y
>         Addendum 1.7** (23 × 23 × 4 mm, centro lleno) y el seguidor va directo con **Rotación Z = 15**. Además, unir la
>         mandíbula con **Ctrl + J** y después restar el agujero dejaba la pieza **vacía** (comprobado): ahora se une con
>         **Booleana Unión**. Todo probado paso a paso en Blender 5.2 con `base_garra.blend`: piezas cerradas y los dientes
>         calzan sin encimarse (entran unos 2,9 mm). `garra_stl.py` ya usa la extensión con esos valores (correrlo sin
>         `--factory-startup`). Nombres del panel en español como en la captura de Bairon (Teeth, Radio, Ancho, Base…).
>         [ ] Rehacer la **imagen 4.5** (panel con los valores nuevos): Blender solo muestra ese panel cuando una persona crea
>         el engrane desde el menú, así que hay que capturarlo en pantalla.
> - [x] **Robot con app, guías 6 y 7 paso a paso (13 de noviembre, a pedido de Bairon):** los estudiantes usan App Inventor por
>       primera vez, así que cada acción tiene su captura con recuadros morados numerados (31 imágenes: 6.1A–6.26A y 7.1A–7.5A;
>       las de los bloques terminados se renumeraron en el orden de lectura). Hechas armando desde cero `equipo_ejemplo_robot` en la
>       cuenta del docente (al final quedó con los 141 bloques de `equipo_robot_app`, sin avisos). Correo y códigos QR tapados.
>       Guía 6: crear el proyecto, cada pieza (poner, cambiar nombre, cambiar datos), las invisibles, la pantalla de Bloques,
>       el primer bloque paso a paso, el engranaje de `mover` y el `tomar`. Nueva sección **"Ver la app en vivo en el
>       celular"** con **MIT AI2 Companion** (Google Play, misma Wi-Fi, Conectar → AI Companion, QR o código de 6 letras), sin
>       tiempo propio. Guía 7: el engranaje de `unir`, Generar paso a paso y probar con el Companion antes del APK.
>       [ ] Probar el Companion con un celular en la Wi-Fi de la academia (no se probó). [ ] Revisión de Bairon.
>       Marcas: `herramientas/app_inventor/anotar_appinventor.py` (las capturas originales no se suben: algunas muestran el correo).
> - **Cómo se hace cada proyecto (receta del 13 de noviembre):**
>       1. Ver en la base (solo lectura) qué versión usa cada equipo y hasta qué guía tiene respuestas: solo se renumeran
>          guías sin respuestas.
>       2. Las guías de armado van después de la última guía de armado mecánico: N+1 = circuito con diagramas, N+2 = subir
>          los programas con Arduino IDE (y lo que use el programa: calibrar, probar). La guía final pasa a N+3. Si una guía
>          mecánica sube un programa antes de la de IDE (centrar un servo), lo sube el docente (decisión de Bairon).
>       3. Diagramas: función nueva en `herramientas/diagramas_armado.py` (usar `arduino_y_protoboard`, `servo_hacia_la_derecha`,
>          `resistencia`, dibujos propios si Fritzing no trae la pieza; piezas de fritzing-parts en `..\Diagramas\piezas\`).
>          Pasos separados para que cada paso tenga pocos cruces; los cruces con pasos anteriores (en gris) no importan.
>       4. Capturas del IDE: `herramientas/arduino_ide/capturar_ide.py <programa.ino> <carpeta>` y luego
>          `anotar_ide.py <salida> <carpeta> <sufijo> <guía>`. Abre el IDE con el puerto de depuración (CDP, sin instalar nada),
>          lo pone en español (también `arduino-cli.yaml`) y deja todo como estaba. No hay Arduino en la PC: la ventana de
>          placa y puerto sale sin COM.
>       5. Guías con `tipo: armado`, imágenes `N.xA` (o `AR`/`AD` si la A ya se usa), notas del docente y LEEME de imágenes.
>       6. Página privada de avance (claude.ai, la de los artefactos de Bairon): su copia está en `..\Diagramas\avance\`,
>          con `herramientas\exportar_guias.js` y `pagina_proyecto.py` (ejemplo de configuración: `cfg_futbol.json`).
>       7. Scripts con barras invertidas: escribirlos en un archivo, no por heredoc de Bash (se convirtieron en caracteres de
>          control el 13 de noviembre); al final, revisar que no haya caracteres de control en los archivos cambiados.
> - Subido a GitHub el 13 de noviembre (commit 8d72c10).

---

## 1. Lo que está terminado

Las **4 fases** del plan original (`PROMPT_plataforma_guias.md`) están completas y probadas.

| Fase | Qué incluye |
| --- | --- |
| **1** | Servidor (Node + Express + SQLite), página de inicio, entrada con equipo + PIN + nombre, guía interactiva por partes con autoguardado, animaciones del servo y la perilla |
| **2** | Lector de las 14 guías de la Garra (encabezado `---`, `:::opciones`, `:::foto`, preguntas individuales) y las animaciones de conexiones, booleano, engranes, GND común, diagrama de flujo, rutina y joystick. Galería en `/animaciones` |
| **3** | Panel del docente en `/docente`: avance con colores, equipos y PIN, desbloqueo por proyecto o por equipo, visor de respuestas con notas, reinicio, CSV y QR |
| **4** | Fotos y videos en la bitácora, respaldos diarios automáticos, `Iniciar plataforma.bat` |

**Después de la Fase 4:**
- Interfaz en **celeste** (antes naranja).
- **Logo:** recortado en la cabecera, completo en la portada.
- **Modo oscuro** con botón 🌙/☀️.
- **Guía 3 de la Garra:** el diagrama de flujo oculta las respuestas (`ocultar="si"`).
- **Plantilla `base_garra.blend`** (9 de octubre): unidades en mm y un servo SG90 de referencia en gris,
  con las medidas de la Guía 2. Está en `contenido/garra-robotica/archivos/` y se descarga desde la Guía 2
  con el bloque nuevo `:::descarga` (ruta `/archivos/<proyecto>/<archivo>`).
- **Ajustes en las guías de los demás proyectos** (solo en los bloques `:::animacion`, el texto no cambió):
  - Guía 3 de cada proyecto: `ocultar="si"` en el diagrama de flujo.
  - Bloques de servo con el nombre del código: `variable="izq"`, `"ventana"`, `"compuerta"` e `inicial="0"`.
  - Circuitos de la protoboard aparte de los de Wokwi: Estación G5 → `estacion-real`,
    Laberinto G6 → `laberinto-real`, Mini fútbol G5 → `futbol-real`.
  - Estación G2 → `coordenadas-3d modo="columnas"`; Laberinto G2 → `modo="tablero"`.
  - Laberinto G1 → `joystick servos="no"` (la lectura de Y la descubren en Wokwi).
  - Laberinto G6 / Mini fútbol G5 → `ir objeto="Canica"` / `"Pelota"`.
  - Mini fútbol G2 → `escala fija="si"` con objetos que no están en la tabla (la pregunta g2-p1 pide pensar qué pasa con 1:100).
  - Intermedio II: `diagrama-bloques ... ocultar="si"` en la Guía 2 de los cuatro proyectos; Casa G1 `i2c orden="L"`,
    Casa G3 `mosfet pwm="no"`; Elevador G5 `i2c esclavos=...`; `sistema="..."` en `caida-voltaje`, `rampa`,
    `lazo-cerrado` y `protocolo`; Robot G3 `puente-h sentidos="Adelante|Atrás"`; Robot G4 `gnd-comun pilas=...`.

### Proyectos cargados

Todas las guías cargan sin errores. Las notas del docente nunca llegan a los estudiantes.

| Proyecto | Nivel | Guías | Animaciones listas |
| --- | --- | --- | --- |
| Garra robótica | Básico | 14 | ✅ todas (11) |
| Dispensador de comida para mascotas | Básico | 14 | ✅ todas (13) — 7 de octubre |
| Mini invernadero inteligente | Básico | 14 | ✅ todas (10) — 7 de octubre |
| Puente levadizo automatizado | Básico | 14 | ✅ todas (12) — 7 de octubre |
| Estación meteorológica con gemelo digital | Básico II | 14 | ✅ todas (13) — 7 de octubre |
| Laberinto inclinable | Básico II | 14 | ✅ todas (13) — 7 de octubre |
| Mini fútbol con marcador electrónico | Básico II | 14 | ✅ todas (13) — 7 de octubre |
| Banda transportadora clasificadora | Intermedio II | 14 | ✅ todas (11) — 9 de octubre |
| Casa inteligente distribuida | Intermedio II | 14 | ✅ todas (9) — 9 de octubre |
| Elevador a escala de tres pisos | Intermedio II | 14 | ✅ todas (11) — 9 de octubre |
| Robot con mando y telemetría | Intermedio II | 14 | ✅ todas (13) — 9 de octubre |

Mientras una animación no existe, la guía muestra *"La animación … todavía no está disponible"*
en su lugar. **Todo lo demás de la guía funciona.**

---

## 2. Lo que falta

### 2.1 Animaciones de los proyectos nuevos (trabajo principal)

**Todas las animaciones están hechas** (9 de octubre): no queda ningún tipo, programa de diagrama de flujo
ni circuito pendiente. Este inventario queda como referencia de dónde se usa cada una. Las de la Garra sirven de base: muchas se pueden armar
reutilizando el servo, la perilla, el diagrama de flujo y el diagrama de conexiones.

**Compartidas entre varios proyectos** (conviene hacerlas primero):

| Animación | Proyectos | Dónde |
| --- | --- | --- |
| ~~`diagrama-bloques`~~ ✅ | 4 | Sistemas `banda`, `casa`, `elevador` y `robot` |
| ~~`grafica-datos`~~ ✅ | 3 | Sirve para cualquier tabla del equipo (Elevador G6, Robot G6 ya la usan) |
| ~~`i2c`~~ ✅ | 3 | Elevador G5 ya tiene sus 3 pisos (`esclavos=`) |
| ~~`caida-voltaje`~~ ✅ | 2 | Casa G7 (`sistema="casa"`) y Robot G7 (`sistema="robot"`) |
| ~~`coordenadas-3d`~~ ✅ | 2 | Estación G2, Laberinto G2 |
| ~~`escala`~~ ✅ | 2 | Mini fútbol G2 (Puente G2 ya la usa) |
| ~~`ir`~~ ✅ | 2 | Laberinto G6, Mini fútbol G5 |
| ~~`lazo-cerrado`~~ ✅ | 2 | `sistema="elevador"` y `sistema="robot"` |
| ~~`mosfet`~~ ✅ | 2 | Casa G3 con `pwm="no"` (su tabla pregunta si regula con PWM) |
| ~~`protocolo`~~ ✅ | 2 | Sistemas `banda` y `robot` |
| ~~`puente-h`~~ ✅ | 2 | Robot G3 con `sentidos="Adelante|Atrás"` |
| ~~`rampa`~~ ✅ | 2 | `sistema="elevador"` (frenado) y `sistema="robot"` (aceleración) |

**De un solo proyecto:**

| Proyecto | Animaciones |
| --- | --- |
| ~~Dispensador~~ ✅ | Completo: `dispensador`, `mecanismos`, `embudo-angulo`, `tiempo-gramos`, `selector`, `pasos-porcion`, `nivel-ultrasonico` |
| ~~Invernadero~~ ✅ | Completo: `invernadero`, `causa-efecto`, `rele`, `umbral`, `histeresis`, `temporizador`, `nivel-agua` |
| ~~Puente levadizo~~ ✅ | Completo: `puente`, `semaforo`, `triangulo`, `espejo-servos`, `ultrasonico`, `grafica-carga` |
| ~~Estación meteorológica~~ ✅ | Completo: `gemelo-digital`, `extrusion`, `rgb`, `ldr`, `oled`, `calibracion`, `max-min`, `wifi-datos` (+ `coordenadas-3d`) |
| ~~Laberinto~~ ✅ | Completo: `laberinto`, `cardan`, `suavizado`, `eeprom`, `acelerometro` (+ `ir`, `coordenadas-3d` y `joystick servos="no"`) |
| ~~Mini fútbol~~ ✅ | Completo: `futbol`, `simetria`, `escaneo-3d`, `calibracion-ir`, `antirrebote`, `oled-animacion`, `contador-personas`, `bluetooth` (+ `escala fija="si"` e `ir`) |
| ~~Banda clasificadora~~ ✅ | Completo: `banda`, `rueda-libre`, `calibracion-color`, `proporcion-color`, `matriz-confusion` (+ las compartidas `i2c`, `diagrama-bloques`, `mosfet`, `protocolo`, `grafica-datos`) |
| ~~Casa inteligente~~ ✅ | Completo: `casa`, `optoacoplador`, `integracion`, `iot` (+ `caida-voltaje`, `i2c orden="L"`, `mosfet pwm="no"`, `diagrama-bloques sistema="casa"`) |
| ~~Elevador~~ ✅ | Completo: `elevador`, `siete-segmentos`, `contrapeso`, `algoritmo-ascensor` (+ `puente-h`, `rampa`, `lazo-cerrado`, `i2c`, `grafica-datos`) |
| ~~Robot con telemetría~~ ✅ | Completo: `robot-mando`, `uart`, `pwm`, `divisor`, `mezcla-diferencial` (+ las compartidas con su `sistema="robot"`) |

**Diagramas de flujo** (`tipo="diagrama-flujo" programa="…"`, todos en la Guía 3):
Todos listos: `garra`, `puente`, `invernadero`, `dispensador`, `estacion`, `laberinto` y `futbol` ✅.
Se arman leyendo la guía y el `.ino` de cada proyecto. También se pueden escribir como lista
dentro del bloque, sin programar nada (ver `COMO_AGREGAR_PROYECTOS.md`).

**Circuitos** (`tipo="conexiones" circuito="…"`):
Todos listos.
(`semaforo` y `puente-boton` del Puente; `dispensador-basico` y `dispensador` del Dispensador;
`estacion` y `estacion-real` de la Estación; `laberinto` y `laberinto-real` del Laberinto; `futbol` y `futbol-real` del Mini fútbol; `banda-potencia` de la Banda; `casa-nodos` de la Casa, con un botón por nodo; `elevador-central` del Elevador ✅.)
Los pines se toman de las guías y de los `.ino` de cada proyecto, que están fuera de esta
carpeta en `../Básico 1/`, `../Básico 2/` e `../Intermedio 2/`.

> **Forma de trabajo acordada:** ir proyecto por proyecto (empezando por el que se use primero
> en clases), guía por guía, como se hizo con la Garra. No inventar contenido pedagógico:
> usar lo que dicen las guías y los `.ino`; preguntar si algo no está claro.

### 2.1.1 Archivos de trabajo del equipo ✅ (programado el 10 de octubre)

**Hecho:** bloque `:::archivo` en la Bitácora de las 154 guías (en las 16 guías sin Bitácora, al final de la última
parte antes de "¿Lo logramos?"); texto con el programa en las 123 guías de la tabla y texto general en las 31 restantes.
Servidor: `servidor/archivos-equipo.js`, tabla `archivos_equipo`, subida `POST /api/guias/:n/archivos/:campo`
(nombre en la cabecera X-Nombre-Archivo), descarga privada `/api/archivos-equipo/:id`, lista `/api/mis-archivos`.
Navegador: `publico/js/archivos-equipo.js` (guía, página del proyecto y panel). Respaldos: espejo cada hora en
`respaldos/subidas/` + `respaldos/subidas-borradas/<fecha>/` (30 días). Reiniciar progreso no borra los archivos;
borrar el equipo sí. Probado en el puerto 3001 (versiones, tipos, 100 MB, permisos, CSV, respaldos, borrado).
**Tipos (10 de octubre):** Bairon agregó .xlsx y .csv para las hojas de cálculo; las guías con H dicen "su hoja de cálculo (.xlsx o .csv)".

Plan original:

**Problema:** los alumnos no siempre usan la misma computadora de la academia. Lo que hicieron en Blender
(u otro archivo) se queda en la PC de esa sesión.
**Idea:** al terminar la guía, el equipo sube su archivo a la plataforma; en la siguiente sesión lo descarga
desde cualquier PC y sigue donde se quedó.

**Plan propuesto** (se reutiliza casi todo lo de las fotos de la bitácora, `servidor/fotos.js`):
1. **Bloque nuevo en las guías:** `:::archivo id="g2-blend" tipos=".blend,.stl"` con un texto ("Sube tu archivo
   de Blender antes de irte"). Muestra un botón para subir y, debajo, las versiones ya guardadas con botón de descarga.
2. **"Archivos del equipo"** en la página del proyecto: la lista de todo lo que el equipo subió (de cualquier guía),
   para que al empezar la siguiente sesión lo encuentren sin buscar en qué guía lo subieron.
3. **Dónde se guarda:** `subidas/<proyecto>/equipo-<id>/archivos/` y una tabla nueva `archivos_equipo` en la base
   de datos (equipo, guía, campo, nombre original, tamaño, fecha). Como las fotos: solo lo ve el equipo dueño y el
   docente, nunca es público, y no sale de la PC.
4. **Versiones:** no sobrescribir; guardar las últimas versiones (por ejemplo 5) con fecha, para recuperar si alguien
   sube el archivo equivocado.
5. **Panel del docente:** ver y descargar los archivos de cada equipo (útil para revisar y para el portafolio).
6. **Guías donde ponerlo:** las que trabajan en Blender o Wokwi (por ejemplo Garra G2, G11, G13; Estación G2, G4, G8;
   Laberinto G2, G3; Mini fútbol G2, G4…). Se revisa guía por guía con Bairon.

**Decisiones de Bairon (9 de octubre):**
- Tamaño máximo: **100 MB por archivo**. Se guardan las **últimas 5 versiones** de cada recuadro.
- Tipos permitidos: **.blend, .stl, .ino, .zip, .txt, .docx, .xlsx y .csv** (.txt y .docx para quien lleve la bitácora en el
  bloc de notas o en Word).
- Los **respaldos automáticos** copian también los archivos subidos (`subidas/`; hoy solo copian la base de datos).
  Ojo: con archivos de hasta 100 MB los respaldos pueden pesar bastante; revisar cuántos respaldos se guardan.
- El recuadro va en **las 154 guías** (en la parte de Bitácora), para el trabajo con programas y para quien lleve
  la bitácora en .txt o .docx.
- **Los archivos no se borran** al cerrar el ciclo (solo el docente podría borrarlos a mano, si se agrega esa opción).

**Referencia: guías que usan programas** (el recuadro va en todas, pero estas son las más importantes; detectadas buscando Blender = B, Wokwi = W, código de Arduino = A,
hoja de cálculo = H, app de escaneo = E; 123 de 154 guías). Revisarlas al programarlo, porque la búsqueda
es automática y puede incluir una guía que solo menciona el programa:

| Proyecto | Guías |
| --- | --- |
| Garra robótica | 1 (B, A) · 2 (B) · 3 (B) · 4 (B, A) · 5 · 6 · 7 (A) · 8 (B) · 10 (B, H) · 11 (B, A) · 12 (A) · 13 (B) · 14 (W, A) |
| Dispensador | 1 (B, A) · 2 (B) · 3 (B) · 5 · 6 · 7 (A, H) · 8 · 10 (H) · 11 · 12 (A) · 13 (B) · 14 (W, A) |
| Mini invernadero | 1 (B, A) · 2 (B) · 3 (B) · 4 · 5 · 6 · 7 (A, H) · 8 · 10 (H) · 11 · 13 (B) · 14 (W, A) |
| Puente levadizo | 1 (B, A) · 2 (B) · 3 (B, A) · 5 · 6 · 7 · 8 (B) · 10 (H) · 11 · 12 (A) · 13 (B) · 14 (W) |
| Estación meteorológica | 1 (B, W, A) · 2 (B) · 3 (W, A) · 4 (B, A) · 5 (W, A) · 6 · 7 (A, H) · 8 (B, H) · 10 (B, H) · 11 (B, A) · 12 (H) · 13 (B, A) · 14 (W, A) |
| Laberinto | 1 (B, W, A) · 2 (B) · 3 (B, W, A) · 4 (B, A) · 5 · 6 · 7 (A, H) · 10 (H) · 11 (B, A) · 12 (W, A) · 13 (B, A) · 14 (W, A) |
| Mini fútbol | 1 (B, W, A) · 2 (B) · 3 (B, W, A) · 4 (B, E) · 5 · 6 · 7 (A, H) · 8 (B, H) · 10 (H) · 11 · 12 (A) · 13 (B, A) · 14 (A) |
| Banda clasificadora | 1 · 2 (W, A) · 4 · 5 · 6 (H) · 7 · 8 (A, H) · 12 (H) · 13 · 14 (A, H) |
| Casa inteligente | 1 · 2 (W, A) · 4 · 5 · 7 · 8 · 12 (H) · 14 (W, A) |
| Elevador | 1 · 2 (W, A) · 4 · 5 (W, A) · 7 · 8 (A, H) · 12 (H) · 13 · 14 |
| Robot con telemetría | 1 · 2 (W, A) · 3 · 4 · 5 · 7 · 8 · 9 (W) · 12 (H) |

(Sin letra = código de Arduino.) En estas guías conviene que el texto del recuadro nombre el programa
("Sube tu archivo de Blender…"); en las demás, un texto general para la bitácora.

Todas las decisiones están tomadas: en la próxima sesión se puede programar directamente.

### 2.1.3 Bitácora del equipo ✅ (13 de octubre)

Botón flotante 📓 en guías y página del proyecto (`publico/js/bitacora.js`, `servidor/bitacora.js`, tabla `notas`).
Notas separadas con autor, guía y fecha; autoguardado; el docente las ve en la tarjeta del equipo y en el CSV.

### 2.1.6 Versiones de guías en Tinkercad: los 7 proyectos con Blender ✅ (16 de octubre)

**Estación, Garra y Mini fútbol** (16 de octubre, a pedido). Con esto, los 7 proyectos que usan Blender tienen versión Tinkercad:
- **Estación meteorológica** (guías 1, 2, 4, 8, 10, 11 y 13): torre de platos con Repetir (Copiar + Mover Z 15), columnas con las
  coordenadas de la tabla, carcasa con tapa/base/soporte/huecos, gemelo digital con **Definir color** (Rojo, Verde, Azul) después del
  último Group Selection, texto parado con Girar alrededor, carcasa v2 (platos inclinados con dos Conos) e imagen final.
  La pregunta g4-p2 (aplicar Repetir antes de Ctrl + J) se adaptó: qué pasa si se exporta sin agrupar.
- **Garra robótica** (guías 1, 2, 3, 4, 8, 10, 11 y 13): base, plato con pared, eslabones (un diseño por pieza), pinza con
  **engrane armado con bloques** (disco + 6 barras giradas 30° con Repetir = 12 dientes rectos), placa con la ventana del servo
  según la distancia eje-borde que mida el equipo, pinza v2 y una **maqueta** para la imagen final (Codeblocks no junta diseños).
  La Guía 2 se llama "Del papel a Tinkercad": una versión puede traer su propio `titulo:` (cambio en `servidor/contenido.js`).
- **Mini fútbol** (guías 1, 2, 3, 8 y 13): portería con **simetría** = Copiar + **Escala X −1** + Mover X −52.5, red con Repetir
  (se pone antes del espejo), medalla con Texto, maqueta de la cancha con las porterías en espejo y Tubo para el círculo central.
  La Guía 4, Parte 4 (limpiar y escalar el trofeo escaneado) se queda en Blender para todos (decisión de Bairon): la hace el docente o un equipo con Blender.
- **Bloques verificados hoy en Tinkercad:** **Escala** X/Y/Z con −1 refleja la pieza (espejo); **Definir color** con Rojo, Verde y
  Azul pinta todo el grupo seleccionado; **Copiar** después de Group Selection copia el grupo. En Modificar también hay
  **Escala** uniforme, **Mover … a** y **Definir color** con Tonalidad/Saturación/Brillo; en Controlar, **Contar con**, **Pausar** y **si … entonces**.
- [ ] Probar en clase: el engrane de la Garra (que los dientes rectos engranen bien impresos) y la ventana del servo de la placa.

**Dispensador doble: cereal y líquido (21 de octubre, a pedido de Bairon).** Un grupo hará un dispensador doble: cereal
(compuerta con servo) y líquido (mini bomba de 5 V con relé, como en el Mini invernadero), con **dos botones**. Más
práctica y menos experimentos con cartón. Tercera versión del proyecto: `"doble"` con `"base": "tinkercad"`.
- **Servidor:** `obtenerGuia` usa `guia-NN.doble.md`; si no existe, `guia-NN.tinkercad.md`; si tampoco, la normal
  (`servidor/contenido.js`, campo `base` de cada versión). **Reiniciar el servidor del puerto 3000** para que lo tome.
- **Guía 2D:** piezas del dispensador, Codeblocks, torre del cereal (pie 100 × 110, pared de 150 de alto, repisa del
  embudo con agujero de 82 mm, repisa del servo con hueco de 23,4 × 12,8) y compuerta (paleta de 54 × 30, encastre a −22).
  **Guía 3D:** embudo con tapa de 90 mm (se apoya en la repisa), torre del líquido (brazo con agujero de la manguera) y
  dónde va cada pieza. **Guía 5D:** relé, circuito completo (botón cereal D2, botón líquido D3, LED D4, buzzer D5,
  relé D8, servo D9) y programa con `servirCereal()` y `servirLiquido()`; tabla de mililitros según `TIEMPO_BOMBA`.
  El programa compila para Arduino UNO (comprobado con arduino-cli y una copia mínima de Servo.h).
- Campos propios (g2d-…, g3d-…, g5d-…). Guías 1 y 13: usan las de Tinkercad. Guía 4: usa la normal (cartón).
- Diseños de referencia en el Tinkercad del docente: "Dispensador doble - propuesta completa" y "Dispensador doble -
  modelo torre cereal / compuerta / embudo / torre liquido" (todos probados). Imágenes 2.1D, 2.3D, 2.4D, 3.1D y 3.2D
  capturadas de esos diseños. La 2.1D lleva etiquetas con el nombre de cada pieza.
- **STL para imprimir** (21 de octubre): `..\Dispensador doble - STL para imprimir\` (fuera de esta carpeta), 4 archivos:
  torre del cereal, compuerta, embudo y torre del líquido. Las torres ya vienen **acostadas sobre su pared** (como se
  imprimen) y el embudo con el cono hacia abajo. Se generan con Blender igual que los del puente:
  `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python herramientas/dispensador_stl.py -- "<carpeta de salida>"`.
  Sólidos cerrados y volúmenes comprobados con las cuentas a mano (torre del cereal 142 cm³, torre del líquido 67 cm³,
  embudo 32 cm³, compuerta 5 cm³). Para ajustar una medida (hueco del servo, cuello, manguera) se cambia en `PIEZAS`.
- **STL revisados el 12 de noviembre** contra los planos del SG90 (Addicore), su brazo de un lado (Printables: centro Ø7,4 × 5,2,
  brazo de 2,6 mm hasta 18,1 mm del centro) y la mini bomba de 3–6 V (salida de 7,5 mm, manguera de unos 8 mm). Sirven para
  los dos equipos (versión sencilla: torre, compuerta y embudo; doble: además la torre del líquido).
  - Bien: servo en su hueco (0,9 a 1 mm de holgura, cuelga de las pestañas, el cable sale por abajo), embudo en el agujero de
    82 mm (se apoya con la tapa), botella de boca de 28 mm en el cuello.
  - **Compuerta corregida:** el encastre (cilindro con agujero de 5 mm) no recibía el brazo (centro de 7,4) y, metido directo en el
    eje, giraba suelto; con el brazo puesto, la paleta quedaba pegada al embudo; al abrir hacia la pared, la paleta de 54 mm
    chocaba con la pared entre 70° y 80°. Ahora: paleta de 47 × 30, encastre de 26 × 10 × 2,6 con el hueco del brazo y
    agujerito para el tornillo; queda 0,8 mm debajo de la salida y no choca girando de −90° a 90°.
  - **Torre del líquido:** agujero de la manguera de 7,5 → 8,5 mm (ejemplo de la Guía 3 doble: manguera de 8).
  - Guías 2T, 2 doble, 3T, 3 doble, 5 doble, 7 práctica y 7 doble práctica actualizadas; imagen 2.4D por rehacer.
  - Verificación en Blender: `herramientas/verificar_dispensador_stl.py` (compara el generador anterior con el actual).
    STL anteriores en `..\STL\Dispensador doble - STL para imprimir\anteriores (21 de octubre)`.
  - [ ] Reimprimir la compuerta de los dos equipos y la torre del líquido del equipo doble. [x] Diseños de referencia en Tinkercad actualizados.
    [ ] Rehacer la imagen 2.4D.
- [ ] Imagen 5.1D (circuito del dispensador doble).
- [ ] Probar en la academia: el servo colgando de la repisa y la altura del brazo hasta la compuerta (depende del brazo).
- [ ] **Pendiente para otra tanda:** Guía 6 doble (gramos y mililitros; hoy usa `servir()` y `TIEMPO_ABIERTA`), 7, 8
  (porciones), 10, 11 y 13. La Guía 4 doble usa la nueva `guia-04.tinkercad.md` (armar lo impreso, lado del cereal).

**Dispensador sencillo, versión Tinkercad reestructurada (21 de octubre, a pedido de Bairon).** Igual que el Puente:
más práctica y menos teoría. Usa la **misma torre del lado del cereal del doble** (Bairon eligió esa torre, la
electrónica en la protoboard y adaptar también la Guía 4).
- **Guía 2T:** piezas del dispensador (imagen 2.1T con etiquetas), Codeblocks, torre (`equipo_NOMBRE_torre`) y compuerta.
  Se quitaron la comparación de mecanismos, el prototipo de cartón, el boceto y el soporte suelto del servo.
- **Guía 3T:** embudo con tapa de 90 mm, tiempo para terminar las piezas atrasadas, medir el servo (hueco = servo + 0,6)
  y el plato (menos de 9 × 5 cm), revisión de las 3 piezas y dónde va cada una. Se quitaron diagrama de flujo y cronograma.
- **Guía 4T (nueva, `guia-04.tinkercad.md`):** revisar las piezas impresas, circuito y programa de la Guía 1 para
  dejar el servo en 0°, montar servo y compuerta (imagen 4.1T), la botella y prueba con croquetas.
- Campos propios g2t-…, g3t-…, g4t-… (las respuestas de la versión anterior no se ven en estas guías).
- Diseño de referencia: "Dispensador sencillo - propuesta completa" en el Tinkercad del docente (copia del doble sin
  el lado del líquido y con un solo botón). STL: los de la torre del cereal, compuerta y embudo del doble.
- [ ] Guía 5 (normal) dice "pegar la protoboard en el frente de la base": con la torre no hay base aparte (nota al docente en la 4T).
- [ ] Guía 13T: la escena final todavía menciona el soporte suelto del servo; adaptarla a la torre.

**Descargas del equipo (7 de noviembre, a pedido de Bairon):** apartado **⬇ Descargas** arriba del panel de la bitácora (`publico/js/descargas.js`, rutas en `servidor/descargas.js`). Decisiones de Bairon: guías **en blanco**, lista de materiales desde **los Word ya hechos** y el botón **en la bitácora**. Las guías se imprimen a PDF con Microsoft Edge sin ventanas (`servidor/pdf.js` + `publico/css/imprimir.css`; caché en la carpeta temporal de Windows); las listas, con Word (`herramientas/listas_a_pdf.py`, que `lista_materiales.py` llama solo). Las 9 listas existentes ya tienen su PDF. Probado: las 90 guías de las versiones en uso salen en PDF sin errores (1 a 2 s cada una, máx. 1,9 MB); cada equipo ve solo sus guías desbloqueadas; las bloqueadas y sin sesión se rechazan; se ve bien a 390 px y en los dos temas. Mini fútbol no tiene lista de materiales y un equipo de la banda tampoco tiene la suya: a esos no les aparece. Hay que reiniciar el servidor para que funcione. **Piezas 3D (13 de noviembre, a pedido de Bairon):** el apartado también da los **STL** del proyecto del equipo, uno por pieza, desde `..\STL\<proyecto> - STL para imprimir\` (sin las subcarpetas de versiones anteriores ni los GCODE). Cada proyecto dice su carpeta en `"stl"` de su `proyecto.json`, con `"quitar"` por versión: el dispensador sencillo no recibe la torre del líquido, el robot con app no recibe la caja ni la tapa del mando y el laberinto práctica no recibe los soportes de la pantalla ni del sensor. La Garra no tiene carpeta de STL. Otra carpeta con `STL_DIR` en el `.env`. Hay que reiniciar el servidor. **App del robot (27 de noviembre, a pedido de Bairon):** el apartado también da el **APK** de App Inventor que generó Bairon (`equipo_ejemplo_robot.apk`, 3,6 MB), solo a los equipos del robot con la versión **Práctica con app**. Está fuera del repositorio, en `..\Apps\Robot con mando - App\` (`"app"` en el `proyecto.json`, otra carpeta con `APPS_DIR`); para cambiar la app basta con reemplazar el archivo. Probado con una sesión de prueba: la versión app la recibe y se baja completa como APK; práctica y completa no. Aparece desde el primer día (no depende de qué guías estén desbloqueadas). Hay que reiniciar el servidor.

**Visor de imágenes (6 de noviembre, a pedido de Bairon):** cada imagen de las guías lleva un botón **Ampliar** (`publico/js/visor-imagen.js`, sin librerías). Abre la imagen a pantalla completa; se acerca con − y +, rueda, doble clic o pellizco, se mueve arrastrando o con las flechas, y se cierra con ✕, Esc o tocando el fondo. Funciona en las guías de los estudiantes y en la vista de guía del panel docente. Clases `ampliador-…` (`visor-…` ya la usa el panel). Probado en Chrome con mouse y teclado, a 390 px de ancho y en los dos temas; el pellizco, con eventos simulados.

**Desde el 13 de noviembre, la versión Práctica con Wokwi del Mini invernadero tiene 9 sábados** (ver la nota del 13 de
noviembre arriba). Lo que sigue es como quedó el 30 de octubre.

**Mini invernadero: versión nueva "Práctica con Wokwi (8 sábados)" (30 de octubre, a pedido de Bairon).** `practica`,
base `tinkercad`: guías 1 y 2 = Tinkercad (sembrar y piezas 3D); **3P** simular en **Wokwi** la luz con temporizador y la
ventana con botón; **4P** riego en **Tinkercad Circuits** (Sensor de humedad del suelo con `1023 - analogRead` porque el de Tinkercad sube con el
agua, Relé SPDT en D8, Motor de CC + Fuente de alimentación en 5 V, umbral; decisión de Bairon); en la **5P** el riego se agrega en
Wokwi con potenciómetro, **Relay Module** y LED azul; **5P** DHT22 (en Wokwi; DHT11 en el real), histéresis y **programa final** (el de la Guía 8 normal con
`ANGULO_ABIERTA`), se guarda como .txt; **6P** armar la casa y la ventana (3T + 4T); **7P** circuito real completo con la
**fuente de 5 V con jack hembra** para la bomba (decisión de Bairon), cambiar `DHT22` → `DHT11`, calibrar el umbral con tierra;
**8P** grupo control, gráfica de los datos del Monitor y demostración. Campos propios g3p-… a g8p-….
- Simulación en Wokwi y no en Tinkercad por decisión de Bairon (Tinkercad no tiene DHT11 ni módulo relé).
- Los 5 programas compilan con arduino-cli (DHT con copia mínima).
- Equipo ya en la versión nueva. [ ] Imagen 7.1P; las 3.1P, 3.2P, 4.1P, 5.1P y 5.2P ya están.
- **Guía 5P probada en Wokwi (6 de noviembre):** con el código exacto de la guía compilan Servo y DHT sensor library; pasan ventana con histéresis (30,5 °C abre a 60°, 28 °C sigue abierta, 26,9 °C cierra), riego automático (se apaga solo), riego con el botón, luz apagada al pasar 60 s (esto último con el primer cableado) y Monitor. Un clic corto en el botón no se detecta: hay que mantenerlo 1 segundo (nota en guías 5P y 7P). [ ] No comprobado: la luz encendiéndose otra vez a los 120 s. El proyecto no quedó guardado en Wokwi (el plan gratuito solo guarda públicos y Unlisted es de pago): el circuito está en `herramientas/wokwi/mini-invernadero-guia-05.diagram.json`.
- Lista de materiales (14 materiales) generada para el equipo: `herramientas/materiales/mini-invernadero.json` (sensor de humedad = ilustración propia; DHT11 de Wikimedia Commons).
- [ ] Lista de materiales revisada el 6 de noviembre, con cuatro ajustes propuestos que esperan la decisión de Bairon (todavía no aplicados): avisar que el servo y la manguera se miden en la Guía 2; pedir la bomba con manguera; escribir la bomba como "de 3 a 6 V"; agregar a "No hace falta comprar" regla o calibrador, plumón, etiquetas, tijeras y 2 vasos más (falta definir si los pone la academia o el hogar).

**Desde el 13 de noviembre, la versión Práctica de la Banda tiene 11 sábados** (ver la nota del 13 de noviembre arriba).
Lo que sigue es como quedó el 30 de octubre.

**Banda clasificadora: versión Práctica ahora de 10 sábados (30 de octubre, a pedido de Bairon).** Guías 1 a 3
iguales; **4P** simular el nodo banda en Tinkercad (Fuente de alimentación en 5 V = cargador, **Transistor NPN** en lugar
del TIP41C, primero con LED y luego con el Motor de CC y el diodo, perilla en A0, **pulsador = sensor IR**, multímetro);
**5P** simular el nodo clasificador (**tres potenciómetros = TCS34725**, servo D6, **LCD 16 × 2 I2C**, botón de paro);
**6P** sistema completo por I2C (los programas de la Guía 8; el clasificador solo cambia `leerColor()`; prueba de
"ERROR: sin banda" quitando el cable A4; se guardan los dos .txt); **7P** = antigua 4P (armar banda y potencia);
**8P** = antigua 5P (los dos nodos, ahora con la LCD); **9P** = antigua 6P (calibrar); **10P** = antigua 7P (luz,
ángulos y lote final). Campos renombrados g4p→g7p … g7p→g10p (los equipos van en las guías 1 y 2).
- **Pantalla LCD 16 × 2 I2C en vez del MAX7219** (decisión de Bairon; el MAX7219 no existe en Tinkercad). Comparte el bus
  I2C (0x27) con el TCS34725 (0x29) y el nodo banda (0x08). Conteo "R:3 V:2 A:4" arriba y "ERROR: sin banda" abajo.
- Nodo banda con `INPUT_PULLUP` en el sensor (sirve para el pulsador y para el módulo IR). Comentario corregido: el PWM va a
  la base del TIP41C, no a un MOSFET.
- Los 11 programas de las guías 4 a 10 compilan con arduino-cli (TCS34725 y LCD con copias mínimas, sin instalar nada),
  incluida la `leerColor()` con proporciones de la Guía 10 dentro del clasificador.
- [ ] Imágenes 5.1S y 6.1S (simulación) y la 5.1 con la LCD. La 4.2S ya está (Bairon), con el emisor a GND.
- **Fuente de 5 V con jack hembra de bornera** en lugar del cargador con cable USB pelado (decisión de Bairon): guías 4, 5 y 7 a 10 actualizadas (en la 7, los cables salen de los tornillos + y − del jack a las filas largas).
- Lista de materiales (versión Práctica, 21 materiales) generada solo para un grupo: `herramientas/materiales/banda-clasificadora.json`. El generador acepta ahora un tercer dato con el nombre del grupo. Ilustraciones propias del motor TT, el sensor IR y el TCS34725.

**Robot con mando: versión Práctica ahora de 9 sábados (30 de octubre, a pedido de Bairon).** Guías 1 a 3 iguales;
**4P** simular el robot en Tinkercad Circuits (chip **L293D** en lugar del L298N, mismos pines; **Motor de aficionado**;
pila de 9 V; HC-SR04; divisor 10k/10k en A0); **5P** simular el mando (segundo Arduino, **dos potenciómetros** como
joystick, **LCD 16 × 2 I2C** tipo PCF8574 en 0x27; el Bluetooth se reemplaza por cables D10 ↔ D11 y GND; el robot solo
escucha y manda telemetría); **6P** sistema completo (programa final del robot, manejar con las perillas, parada de
seguridad cortando el cable de las órdenes; se guardan los dos .txt); **7P** = antigua 4P (armar el robot); **8P** =
antigua 5P (HC-05 y mando, ahora con la LCD; HC-05 acostado con cables macho–hembra); **9P** = antigua 6P (¡a manejar!,
código del mando con `LiquidCrystal_I2C`, dirección 0x27 o 0x3F). Los campos de las guías movidas se renombraron
(g4p → g7p, g5p → g8p, g6p → g9p); el equipo iba en la Guía 2, sin respuestas en esas guías.
- **Pantalla LCD 16 × 2 I2C en vez de la OLED** (decisión de Bairon, más barata): Tinkercad tiene la LCD con
  "Tipo: Basado en PCF8574" y la librería **LiquidCrystal I2C**; compila con `init()` y `backlight()` (comprobado).
- Caja del mando para la LCD: 150 × 66 × 45 (antes 126 × 66 × 33); tapa de 150 × 66 con ventana de 66 × 17 en X 27 y
  joystick en X −45. Guía 3P y `herramientas/robot_stl.py` actualizados; STL regenerados en `..\Robot con mando - STL para imprimir\`.
- Los 9 programas de las guías 4 a 9 compilan con arduino-cli (la LCD con una copia mínima de la librería, sin instalar nada).
- [ ] Imagen 5.1S (simulación) y rehacer la 3.2P (caja nueva). La 4.1S, 4.2S y 4.3S ya están. Siguen pendientes las de antes: 4.1P, 4.2 y 5.1P.
- [ ] La versión Completa (14 sábados) sigue con la OLED.

**Desde el 13 de noviembre, las dos versiones prácticas del Dispensador tienen 10 sábados** (ver la nota del 13 de noviembre
arriba). Lo que sigue es como quedaron el 30 de octubre.

**Dispensador: versiones prácticas de 8 sábados (30 de octubre, a pedido de Bairon).** Igual que el Puente: guías 4-6
simulan por partes en Tinkercad Circuits, 7 arma en físico y 8 prueba y presenta.
- `practica` = "Tinkercad práctica (8 sábados)", base `tinkercad` (sencillo): 4P compuerta + botón + LED + piezo con
  `servir()`; 5P porciones con la constante `MASCOTA` (1 gato, 2 perro pequeño, 3 perro grande = 1, 2 y 4 veces
  `TIEMPO_GATO`; sin perilla); 6P horario con `millis()` + contador (programa final, se guarda como .txt); 7P armar
  (piezas, circuito copiado, servo en 0° con el programa de la Guía 1, compuerta, botella, programa final); 8P comparar
  con el simulador, pruebas con croquetas y ajuste **a ojo** (sin báscula) y demostración.
- `doble-practica` = "Doble práctica (8 sábados)", base `doble` (que a su vez usa `tinkercad`): 4DP compuerta + dos
  botones; 5DP **Relé SPDT + Motor de CC + Pila de 9 V** en el simulador (bobina directo a D8 solo en Tinkercad; el
  módulo real lleva VCC, GND e IN); 6DP porciones para cereal y líquido (`TIEMPO_GATO`, `BOMBA_GATO`) + horario +
  `anotar()`; 7DP armar con el módulo relé y la bomba; 8DP pruebas con cereal y agua y demostración. Campos g4p-…/g4dp-….
- **`servidor/contenido.js`:** las versiones ahora siguen la cadena completa de bases (`cadenaDeVersiones`).
  Reiniciar el servidor del puerto 3000 para que lo tome.
- Los 6 programas compilan con arduino-cli. Equipos ya reasignados. Imágenes 4.1P, 4.2P, 4.2DP y 5.1DP hechas por Bairon y revisadas.
- Listas de materiales: `herramientas/materiales/dispensador-comida.json` (bomba = ilustración propia hecha con Blender;
  relé = Wikimedia Commons). Generadas y revisadas para los dos grupos.
- **Doble: la bomba usa una fuente de 5 V con jack hembra de bornera** en lugar del portapilas de 4 AA (decisión de
  Bairon). Guías 5DP (texto), 7DP y 8DP actualizadas: jack + → COM, NO → bomba +, bomba − → jack −; el simulador sigue
  con la Pila de 9 V. Imagen del jack = ilustración propia (Blender).
- [ ] Imagen 5.1D (circuito real del doble) sigue pendiente; la usa la Guía 7 doble.

**Mini fútbol, versión Tinkercad reestructurada (21 de octubre, a pedido de Bairon).** Más práctica: primero el diseño
y luego la programación. Decisiones de Bairon: 2-3 diseño y 4 armar; escala corta al trazar la cancha (sin boceto);
pieza nueva = soporte del marcador; sin escaneo 3D en esta versión. La Guía 1 (Wokwi) no cambia.
- **Guía 2T:** piezas del mini fútbol (imagen 2.1T con etiquetas), Codeblocks, portería con espejo y ventana (la misma
  de antes), medir los ojitos del sensor y la pelota, exportar. Sin tabla de escala ni boceto.
- **Guía 3T:** medir pantalla y buzzer, **soporte del marcador** (panel 70 × 4 × 50 con ventana 25 × 14 y agujero de
  radio 6,2 para el buzzer; Girar −15° en X; base 70 × 45 × 4), tiempo para terminar la portería, revisión y dónde va
  cada pieza. Sin pseudocódigo, diagrama de flujo ni cronograma.
- **Guía 4T (nueva):** escala corta (círculo y área grande), cancha de cartón con porterías y soporte, y el marcador
  completo en Wokwi con el código base (antes en la Guía 3). Sin escaneo 3D.
- **Guía 5T (nueva):** igual que la normal, pero el código viene de la Guía 4 y la pantalla y el buzzer van en el soporte.
- Campos propios g2t-…, g3t-…, g4t-…; la 5T mantiene los campos de la normal (comparar-versiones ✔ en 1, 5, 8 y 13).
- **Guía 13T corregida:** decía Cubo 525 × 340 para la cancha, pero Codeblocks acepta como máximo 200 mm ("Values out of
  range"). Ahora: Cubo 105 × 68 × 2 + **Escala 5, 5, 1**; las líneas largas, igual con Escala en su eje (probado).
- Diseños de referencia en el Tinkercad del docente: "Mini futbol - propuesta completa", "… modelo porteria" y
  "… modelo soporte marcador". Imágenes 2.1T, 2.2T, 2.3T y 3.1T hechas de esos diseños.
- **STL para imprimir** (21 de octubre): `..\Mini futbol - STL para imprimir\` (fuera de esta carpeta):
  `futbol_porteria.stl` (105 × 44 × 52,5 mm; imprimir 2, azul y roja, con el piso en la cama; el travesaño es un puente
  de 95 mm) y `futbol_soporte_marcador.stl` (70 × 45 × 52 mm, base en la cama, sin soportes). Sólidos cerrados y volúmenes
  comprobados con las cuentas a mano (30,6 y 24,5 cm³). Se generan con
  `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python herramientas/futbol_stl.py -- "<carpeta de salida>"`.
- [ ] Guía 7 (normal) dice "medidas y escala en la Guía 2": en la versión Tinkercad están en la Guía 4.
- [x] ~~Probar que el vidrio tape la ventana y que los ojitos quepan~~: **STL revisados el 12 de noviembre** con las medidas del
  FC-51 (placa 31,3 × 14,2 × 6,6; ojitos de Ø5 que sobresalen 7,7 mm y juntos miden ~11), de la OLED de 0,96" (vidrio
  26,7 × 19,26, parte iluminada 21,7 × 10,9, placa 27,3 × 27,8) y del buzzer (Ø12 × 8,5); comprobado en Blender
  (`herramientas/verificar_futbol_stl.py`). Corregido:
  - **Portería:** ventana 12 → 14 mm (quedaban 0,5 mm por lado) y **pie del sensor** detrás del fondo (16 × 30 × 18,4) con un
    **tope**: antes el sensor se pegaba solo por la orilla de su placa y los ojitos asomaban 4,7 mm dentro de la portería
    (la pelota les pegaba). Ahora quedan 1 mm adentro de la ventana, a la altura del centro de la pelota. La portería mide
    74 mm de fondo: el pie queda ~3,5 cm por fuera de la base de 60 cm (normal).
  - **Soporte del marcador:** ventana de la pantalla 25 → 23 mm (el vidrio la tapaba solo 0,85 mm por lado) y agujero del
    buzzer 12,4 → 12,8. La pantalla con sus cables y el buzzer caben detrás del panel.
  - Guías 2T, 3T, 4T, 5T, 7 práctica y 8 práctica actualizadas (el agujero de los cables en la base ya no hace falta).
    STL anteriores en `..\STL\Mini futbol - STL para imprimir\anteriores (21 de octubre)`.
  - [ ] Reimprimir las porterías y el soporte de los dos equipos. [x] Diseños de referencia en Tinkercad actualizados.
    [ ] Rehacer la imagen 2.3T (y la 2.1T, que muestra las porterías sin pie).

**Laberinto inclinable, versión Tinkercad reestructurada (21 de octubre)**, a pedido de Bairon ("los chicos son un poco
más lentos": menos teoría, más práctica, y diseñar en 3D lo que faltaba). Decisiones de Bairon: impresora de 220 × 220 o
más; base de MDF o cartón (solo se imprimen las torres); las tres piezas extra (soporte del sensor, soporte de la pantalla
y base del joystick); sin el juego en Wokwi (el código va en la Guía 6); torres altas con el sensor parado.
- **Problemas del soporte anterior (Guía 4T vieja):** base de 240 mm y marco de 220 mm (el Cubo de Codeblocks llega a
  200), ventana del servo de 23 mm en una torre de 20 mm de ancho, y la ubicación de los servos y de los ejes del tablero
  quedaba "pregunten al docente".
- **Diseño nuevo** (todo probado en Codeblocks): ejes de giro a **120 mm** de la base; marco de 198 × 206 × 19 mm (lados de
  6 mm) con ventana para el servo del tablero (23,4 × 12,8, corrida 5,4 mm para que el eje caiga en el centro) y agujeros
  de 4 mm atrás y a la izquierda; torres de 6 × 40 × 134 mm con dos aletas, pie de 30 × 70 con dos agujeros, una con
  ventana (servo parado, eje arriba) y otra con agujero; tablero con **bisagra** atrás (12 × 6 × 12 con agujero de 4 mm).
  Los ejes son palitos de pincho; los brazos de los servos se pegan con silicona al lado derecho del marco y al borde de
  adelante del tablero. Caras lisas de las torres a 21,3 cm. Holgura comprobada con un script: con el sensor colgando
  65 mm bajo la meta en una esquina, el punto más bajo queda a 13 mm de la base a 15° y a 5 mm a 20°.
- **Guías:** 2T (piezas, laberinto en papel, coordenadas, Codeblocks, tablero con paredes) · 3T (terminar el tablero con la
  meta y la bisagra, marco, torres, dónde va cada pieza) · 4T nueva (torres en la base, circuito, servos a 90°, montaje,
  `prueba_servos`) · 5T nueva (control, inclinación y las 3 piezas pequeñas; el soporte de la pantalla es el del mini
  fútbol) · 6T nueva (igual que la normal con las piezas impresas y el código del juego completo, con `INPUT`) · 13T con
  la escena del soporte nuevo (base con Escala 2). Campos propios g2t- a g5t-; la 6T mantiene los de la normal
  (comparar-versiones ✔ en 1, 6, 11 y 13; verificar.js OK).
- Diseños en el Tinkercad del docente: "Laberinto inclinable - propuesta completa" y "Laberinto - modelo tablero / marco /
  torres / piezas pequenas". Imágenes 2.1T, 2.2T, 3.1T, 3.2T, 3.3T y 5.1T con etiquetas.
- [ ] Probar en la academia antes de imprimir para todos: un marco y una torre con un servo SG90 real (que el eje caiga
  alineado y que el brazo llegue al marco, unos 7 mm), y el soporte del sensor con un FC-51.
- **STL de las piezas pequeñas** (21 de octubre): `..\Laberinto - STL para imprimir\` (fuera de esta carpeta):
  `laberinto_soporte_sensor.stl` (30 × 24 × 14 mm, 2,5 cm³, tapa en la cama), `laberinto_base_joystick.stl`
  (60 × 50 × 10 mm, 14,1 cm³) y `laberinto_soporte_pantalla.stl` (70 × 45 × 52 mm, 24,5 cm³, igual al del mini fútbol).
  Con las medidas de ejemplo de la Guía 5T; sólidos cerrados y volúmenes iguales a las cuentas a mano. Se generan con
  `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python herramientas/laberinto_stl.py -- "<carpeta de salida>"`.
- **Revisado el 12 de noviembre** armando el laberinto en Blender (`herramientas/verificar_laberinto_stl.py`) con el plano del
  SG90 (Addicore) y de su brazo (Printables) y el joystick KY-023 (34 × 26). Bien: servos en sus ventanas, tablero dentro del
  marco, marco y tablero inclinándose ±25° sin rozar nada, base del joystick con sus cables.
  - **Corregido:** el centro del brazo del servo del tablero se metía 0,95 mm en el borde de adelante del tablero y este solo
    puede correrse 1 mm (la bisagra toca el marco): lado de adelante del marco de **6 → 8 mm** (marco de 198 × 208; queda 1 mm
    libre). El brazo del servo del marco se metía 0,45 mm en el marco: torres a **21,5 cm** (antes 21,3; queda 0,55 mm).
    Guías 3 (Práctica y Tinkercad), 5 Práctica y 4 Tinkercad actualizadas.
  - El soporte de la pantalla quedó igual al del mini fútbol (ventana de 23 × 14, agujero de 12,8; Guía 5T).
  - **STL de referencia nuevos:** `laberinto_marco.stl`, `laberinto_torre_servo.stl` y `laberinto_torre_eje.stl` (el tablero no,
    porque cada equipo diseña su laberinto). STL anteriores en `..\STL\Laberinto - STL para imprimir\anteriores (21 de octubre)`.
  - **Tablero de ejemplo (13 de noviembre, a pedido de Bairon):** `laberinto_tablero.stl` con el laberinto de papel de la
    imagen 2.1 (13 paredes, salida en A1, meta en G7), hecho como en las guías 2 y 3 (placa de 180 × 180 × 3, bordes y
    paredes de 3 × 12, agujero de la meta de 8 mm, bisagra con agujero de 4 mm): 180 × 186 × 15 mm, 155 cm³, sólido cerrado.
    Revisado visto desde arriba contra la imagen 2.1. Sale en Descargas junto con las demás piezas. Se genera solo con
    `… --python herramientas/laberinto_stl.py -- "<carpeta>" laberinto_tablero` (sin nombres de piezas, genera todas).
  - [ ] Si el equipo ya imprimió el marco con el lado de adelante de 6 mm, reimprimirlo (o usar el de referencia).
    [x] Marco y propuesta actualizados en Tinkercad. [ ] Imagen 3.2T.
- [ ] Imagen 6.1T: foto real del sensor en su soporte.
- **Imagen 2.1 (23 de octubre)**, la usan la Guía 2 normal y la 2T: laberinto de ejemplo a lápiz sobre papel cuadriculado
  (casillas de 2 × 2 cuadritos, letras A–G arriba, números 1–7 con el 1 abajo, salida en A1 y meta en G7). Es un laberinto
  "perfecto" revisado con un script: un solo camino de 19 casillas (A1 → A5 → B5 → B3 → C3 → C5 → D5 → D6 → C6 → C7 → G7),
  5 callejones sin salida y 13 paredes rectas.
- [ ] El laberinto del tablero de referencia en Tinkercad (y de las imágenes 2.1T, 2.2T y 3.1T) tiene la salida encerrada:
  A1, B1 y C1 quedan cerradas por la pared horizontal A–C entre las filas 1 y 2 y la vertical C|D de las filas 1 y 2.
  No afecta a los estudiantes (cada equipo dibuja el suyo), pero conviene cambiarlo por el de la imagen 2.1 si Bairon quiere.

**Robot con mando, versión "Práctica (6 sábados)" (23 de octubre)**, a pedido de Bairon ("más prácticas y no tanto
teóricas… no es necesario que sean 14, entre se termine más rápido mejor"). Decisiones de Bairon: versión nueva (las 14
guías quedan como "Completa (14 sábados)"), 6 sábados, el chasis se diseña e imprime (no tienen chasis de kit; sí motores
TT, ruedas y rueda loca) y se diseñan las cuatro piezas propuestas.
- **Servidor:** una versión puede traer `"guias": [1, 2, …]` en `proyecto.json`. `guiasDeVersion()` (contenido.js) filtra
  las guías del equipo y pone el título del archivo de la versión; `estadosDeGuias()` (progreso.js) la usa, así que la
  lista del estudiante, el permiso para abrir una guía, el panel y el CSV respetan la versión. En el panel, las guías que
  no están en la versión salen con "—" y el CSV dice "No aplica". De paso, las listas de guías ahora muestran el título de
  la versión (por ejemplo "El laberinto en 3D (1): el tablero"). **Hay que reiniciar el servidor del 3000** para que tome
  el cambio. Probado en el 3001 con datos temporales: un equipo "practica" ve 6 guías y la 9 da "Guía no encontrada".
- **Guías** (`guia-NN.practica.md`, campos propios gNp-; la Guía 1 es la normal):
  2P chasis + soporte del HC-SR04 (medir motor, rueda y rueda loca; X de la oreja y alto de la columna calculados) ·
  3P poste, bandeja y caja + tapa del mando · 4P armar (piso de abajo, bandeja, dos baterías,
  L298N, sensor, divisor, prueba de motores) · 5P HC-05 en modo AT, mando armado en su caja y prueba UART inalámbrica con
  `equipo_NOMBRE_uart` · 6P mezcla diferencial, código del robot y del mando (copiados de la Guía 5 normal), prueba
  integrada, tabla de motores y AJUSTE_DER (de la Guía 7 normal); reto: slalom de 4 conos (de la Guía 10).
  Quedan fuera: arquitectura, comparación de puentes H, fusible calculado, pruebas con datos, rampa, freno, alerta de
  batería, documentación, pista, presentación y evaluación.
- **Diseño** (todo en mm; origen en el centro de cada pieza): chasis 120 × 160 × 4 con orejas 3 × 30 × 24 en X ±39.7,
  Y −20 y ranura 3.4 × 20 (sirve para cualquier separación de agujeros del motor), columna de la rueda loca R12 × 24 en
  Y 60 (frente = Y positiva), paso de cables 40 × 12 y agujeros de postes R1.8 en (±48, ±68). Se imprime con orejas y
  columna arriba y se voltea al armar: motores debajo, con la cara de arriba contra la placa (chasis a 43,75 mm del piso con
  ruedas de 65). Postes R5 × 40 con agujero para palito de pincho. Bandeja 120 × 160 × 3 con cerco para portabaterías
  77 × 41 (+0,6) en Y 45. Soporte del HC-SR04: base 50 × 15 × 3 y panel 50 × 3 × 26 con ojos R9 a ±13. Caja del mando
  126 × 66 × 33 (paredes de 3, agujero del USB en la pared izquierda) y tapa 126 × 66 × 3 con ventana de la OLED 25 × 14 y
  cerco del joystick (el mismo de la base del laberinto).
- Diseños en el Tinkercad del docente: "Robot con mando - propuesta completa" y "Robot - modelo chasis / soporte del
  sensor / bandeja / caja y tapa del mando". Imágenes 2.1P, 2.3P, 2.4P, 3.1P y 3.2P con etiquetas; la 2.2P es el
  editor de Codeblocks con sus partes (la misma IMAGEN 2.3T del Dispensador).
- **STL** en `..\Robot con mando - STL para imprimir\` (fuera de esta carpeta), generados con `herramientas/robot_stl.py`
  (sólidos cerrados): chasis 89,5 cm³, poste 2,7, bandeja 59,8, soporte del sensor 4,6, caja 57,8 y tapa 25,5 cm³.
- [ ] Probar con piezas reales antes de imprimir para todos: un motor TT en la oreja (tornillos M3 × 30 o cincho), el
  alto de la columna con la rueda loca de la academia, el portabaterías en su cerco y el HC-SR04 en su soporte.
- **Dos fuentes y L298N (23 de octubre, decisión de Bairon):** batería 2S → fusible → interruptor → +12V del L298N; pila de
  9 V → interruptor → jack del Arduino (regulador interno); GND del L298N unido al del Arduino; el borne 5V del L298N queda
  libre (con su puente puesto) y se quitan los puentes de ENA/ENB. Sin LM2596: la Guía 3P ya no ajusta regulador (la caja
  del mando pasa a 45 min). Mismos pines que la versión completa (ENA D5, IN1 D7, IN2 D8, ENB D6, IN3 D4, IN4 D9); el código
  de la 4P y la 6P solo pierde STBY (compilado con arduino-cli). La pila de 9 V va sobre el chasis, entre los postes. Imagen
  2.1P y diseño "propuesta completa" actualizados (L298N y pila de 9 V); la 2.2P es el editor de Codeblocks (la 2.3T del
  Dispensador) y el chasis y el soporte pasaron a 2.3P y 2.4P.
- [ ] Imagen 5.1P: foto real del mando armado en su caja.
- [ ] Imagen 4.1P: esquema de las dos fuentes con el GND común.
- [ ] Revisar en el panel docente la tabla de avance con un equipo en versión Práctica (columnas 7 a 14 con "—").
- Ranura del chasis alargada a 22 mm (Z 15.5) el 23 de octubre: según el plano de Adafruit del TT (producto 3777), los
  agujeros están a 2,4 mm de la cara de arriba del motor y la ranura de 20 mm empezaba a 2 mm. Guía 2P, `robot_stl.py`, el
  STL y el diseño "Robot - modelo chasis" actualizados.
- **STL revisados el 12 de noviembre** contra los planos del TT (Einstronic: caja de engranes de 19 de grueso y 48,2 de largo,
  eje a 14 mm de la punta y a 22,55 de los agujeros; motorcito con clip de 22,4 de grueso desde 11,65 mm después de los
  agujeros), del HC-SR04 (Makerguides) y de los componentes de la bandeja (Arduino 68,6 × 53,4, L298N 43 × 43 × 27–29,
  protoboard 47 × 35, portabaterías 2 × 18650 de 74,5–77,5 × 40–41, pila de 9 V 48,5 × 26,5 × 17,5). Armado y
  comprobado en Blender (`herramientas/verificar_robot_stl.py`). Bien: ranura y agujeros del motor, ruedas (no tocan el chasis
  ni la bandeja), robot horizontal con rueda loca de 20 mm, postes, pila de 9 V entre los pisos (lo más alto, 29 de 40 mm),
  portabaterías, Arduino, L298N y protoboard en la bandeja. Corregido:
  - **Orejas de 30 → 20 mm:** el motorcito con su clip sobresale 1,7 mm hacia la oreja y se montaba sobre ella (232 mm³).
  - **Rebaje de 1,5 mm** junto a cada oreja: la tuerca o la cabeza del tornillo de arriba chocaba 0,3–0,8 mm con la placa.
  - **Soporte del sensor:** ojos a Z 15 (antes 13; la placa del HC-SR04 chocaba 1,5 mm con la base), agujeros de 17 y hueco
    para el cristal.
  - **Bandeja:** paso de los cables a X −20, Y 5 (con el Arduino y la protoboard donde dice la guía, el anterior quedaba
    tapado a la mitad).
  - Guías 2 y 3 (Práctica y app) con los números nuevos; Guía 7 Práctica y 8 app: los dos motores en el mismo sentido (eje
    hacia el frente) y lugar exacto del Arduino. STL anteriores en `..\STL\Robot con mando - STL para imprimir\anteriores (23 de octubre)`.
  - [ ] Reimprimir chasis, soporte del sensor y bandeja del equipo del robot (postes y caja del mando sin cambios).
    [x] "Robot - modelo chasis / soporte del sensor / bandeja" y la propuesta actualizados en Tinkercad. [ ] Imágenes 2.3P, 2.4P y 3.1P.

**Banda clasificadora, versión "Práctica (7 sábados)" (23 de octubre)**, a pedido de Bairon ("más prácticas… 6 o 7 guías
comenzando desde la 2, vamos con el diseño"). Decisiones de Bairon: imprimir rodillos y soportes, túnel del sensor y
soporte del servo con desviador; 7 sábados; sin la simulación en Wokwi; motor **TT** (no el de 12 V) con **TIP41C** y un
**cargador de celular de 5 V** (≥ 2 A) en lugar de la fuente de 12 V, el LM2596 y el IRLZ44N.
- **Guías** (`guia-NN.practica.md`, campos gNp-; la Guía 1 es la normal): 2P rodillos (del motor con hueco del eje TT
  3.9 × 5.6, libre con agujero R2), soporte del rodillo (×3), soporte del motor (ranura 3.4 × 22 a 55 mm) y soporte del
  servo · 3P túnel (TCS34725 arriba, ventana del IR en la pared), puente de salida (agujero 26 × 28, tope, patas solo del
  lado de la banda) y canaleta (Cuña 20³ con Escala 1.5 × 2.75 × 1.25 y dos paredes) · 4P armar la banda, TIP41C con LED y
  con motor (diodo, capacitor de 470–1000 µF), túnel, IR, puente y servo · 5P la Guía 5 normal (mismos programas) con la
  canaleta pegada con el servo en 90° y el servo en los 5 V del cargador · 6P la Guía 6 normal (calibrar, RECORRIDO hasta el
  agujero del puente, lote de 15) · 7P luz ambiente con proporciones, ángulos de la canaleta, antirrebote y lote final de
  30 piezas (de la Guía 10).
- **Desviador:** canaleta giratoria debajo del final (una paleta con un solo servo solo da dos salidas). El puente de salida
  recibe la pieza al final de la banda y la deja caer sobre el eje del servo; la canaleta (55 mm, rampa de 25 mm) gira a
  30/90/150° sin tocar el rodillo (las patas del puente están en X 218–230 y la canaleta barre desde X 216).
- **Medidas del armado** (origen en el centro de la banda, X a lo largo, base en Z 0): ejes de los rodillos a 55 mm, rodillo
  libre en X −200 y del motor en X 200 (40 cm), banda arriba a 70 mm; túnel centrado en X 110 (sensor a 12 cm del agujero);
  agujero del puente y eje del servo en X 233; servo con el horn a unos 32 mm; contenedores a 65–70 mm del eje del servo,
  de menos de 3 cm de alto. Base de unos 60 × 22 cm.
- **La Cuña de Codeblocks** no tiene medidas: 20 × 20 × 20 mm, centrada, lado alto en Y negativa; se ajusta con Escala.
- Diseños en el Tinkercad del docente: "Banda clasificadora - propuesta completa", "Banda - modelo rodillos y soportes" y
  "Banda - modelo tunel, puente y canaleta". Imágenes 2.1P, 2.3P y 3.1P con etiquetas; la 2.2P es el editor de Codeblocks.
- **STL** en `..\Banda clasificadora - STL para imprimir\` (fuera de esta carpeta), generados con `herramientas/banda_stl.py`
  (sólidos cerrados). El túnel y el puente se imprimen volteados.
- **STL revisados el 12 de noviembre** con los planos del TT (Einstronic), SG90 (Addicore) y su brazo, FC-51 y TCS34725, con la
  banda armada en Blender (`herramientas/verificar_banda_stl.py`). Bien: eje del TT en el rodillo (hueco 3,9 × 5,6 para el eje
  de 5,4 con planos de 3,7), servo y cable en su soporte, canaleta a 30°, 90° y 150° sin tocar el puente ni los soportes,
  contenedores de menos de 30 mm (quedan 2,5 mm), ventana del IR (16 × 8 para ojitos de 11 × 5) y del TCS34725 (12 × 12).
  - **Corregido:** oreja del soporte del motor de 30 → 20 mm (el motorcito con su clip sobresale 1,7 mm y se montaba sobre
    la oreja). Guía 2P actualizada.
  - **Guía 7P:** el cuerpo del motor va hacia el inicio de la banda (hacia el puente choca con su pata) y la cara del soporte
    del motor a 5,5 cm de la línea central (tercer soporte a 3,6 cm) para que el rodillo quede centrado.
  - STL anteriores en `..\STL\Banda clasificadora - STL para imprimir\anteriores (23 de octubre)`.
  - [ ] Reimprimir el soporte del motor (las demás piezas no cambian). [x] "Banda - modelo rodillos y soportes" y la propuesta actualizados en Tinkercad.
- [ ] Probar con piezas reales: el rodillo en el eje del TT, la banda tensa entre rodillos de 40 cm, que la pieza caiga por
  el agujero del puente sobre la canaleta y resbale hasta el contenedor (rampa de unos 24°), y el TIP41C con el TT.
- [ ] La Guía 1 normal todavía habla de la fuente de 12 V, el regulador y el MOSFET (tabla de roles): ajustar si se quiere.

**Garra robótica, versión "Blender práctica (7 sábados)" (24 de octubre)**, a pedido de Bairon ("centrémonos más en la
práctica… el grupo trabaja la opción en Blender… guías más concisas para unos 6 o 7 sábados"). Tercera versión del proyecto
(`"guias": [1..7]`); la Blender completa y la Tinkercad quedan igual. Archivos `guia-NN.practica.md`, campos gNp-; la Guía 1
es la normal. Mismos programas que la versión completa (comprobado: los bloques de código son idénticos).
- 2P base (con agujeros y plato de apoyo) y plato giratorio, sin boceto · 3P eslabones del hombro y del codo y pinza de
  engranes (Extra Mesh Objects: instalar antes de la clase) · 4P centrar 3 servos, montar base, plato y brazo, y la base con
  la perilla de la Guía 1 · 5P circuito por etapas con pilas y GND común, modo manual, montar la pinza (servo en 60°) y
  límites seguros · 6P pruebas de agarre, posiciones, botón y rutina automática, práctica del reto y piloto · 7P revisión
  técnica, presentación de 2 minutos, reto, rutina y tabla de resultados.
- Quedan fuera: boceto, diagrama de flujo, cronograma, ficha técnica, cartel, guion largo, evaluación y versión 2.0.
- Imágenes 4.3 (render de la pinza: los engranes se dibujan en el script, sin la extensión), 5.2 (circuito completo) y 7.1
  (botón) hechas el 24 de octubre con `herramientas/garra_pinza_render.py` (Blender) y `herramientas/garra_imagenes.py`;
  sirven también para la versión completa.
- [ ] Siguen pendientes (fotos y capturas): 4.1, 4.2, 5.1, 6.1 y 6.2 (la 4.4 y la 4.5 ya están).

**Garra robótica práctica, ahora de 9 sábados (31 de octubre)**, a pedido de Bairon ("a partir de la guía 4 comenzar con la
simulación completa paso a paso del sistema en Tinkercad, luego terminar las piezas en Blender y por último seguir con el
armado físico"). Misma versión `practica` (`"guias": [1..9]`, nombre "Blender práctica (9 sábados)"); guías 1 a 3 iguales.
- **4P** Tinkercad Circuits: base y hombro con dos perillas (`leer()`), sentido del giro · **5P** cuatro servos y cuatro
  perillas, **Fuente de alimentación** en 5 V en las filas de arriba, GND común, modo manual con el Monitor en serie y dónde
  van los límites · **6P** pulsador en D2, posiciones planeadas (animación `rutina`) y **programa final** `equipo_NOMBRE_rutina`
  (modo manual con Monitor en serie + rutina con el botón), guardado en .txt · **7P** Blender: probar el servo en la base y el
  plato ya impresos, terminar eslabones y pinza, agrandar ventanas 0,3 mm si el servo entró justo, revisar medidas y exportar ·
  **8P** centrar los 4 servos, montar base, plato, brazo y pinza, circuito copiado del simulador con la **fuente de 5 V con
  jack hembra** (en lugar del portapilas 4 AA) y subir el programa final · **9P** límites reales, pruebas de agarre, rutina
  corregida con objetos reales y el reto (presentación de 1 minuto).
- Impresión: base y plato durante las simulaciones; eslabones y pinza después de la Guía 7, para el sábado 8.
- Todos los programas compilados con arduino-cli. Imagen nueva **5.2F** (circuito con la fuente, el jack y el botón) con
  `herramientas/garra_imagenes.py`; la **4.1S** es copia de la del Dispensador.
- [ ] Imágenes que hace Bairon: 6.1S (Tinkercad); siguen las fotos 4.1, 4.2, 5.1, 6.1 y 6.2. La 4.2S, 5.1S, 4.4 y 4.5 ya están.
- Lista de materiales en Word del grupo (31 de octubre, `herramientas/materiales/garra-robotica.json`): 3 SG90 +
  1 MG90S (hombro), 4 potenciómetros, pulsador, fuente de 5 V y 2 A con jack hembra y tornillo M3 con tuerca (ilustración
  propia `tornillo_m3.jpg`).

**Mini invernadero, versión Tinkercad reestructurada (23 de octubre)**, a pedido de Bairon ("centrarla más en la práctica,
comenzar con los diseños 3D y colocar las imágenes"). Sigue con 14 sábados (las guías 5 en adelante son las normales).
- **2T** "Las piezas del invernadero en 3D": las tres piezas impresas (soporte del servo, bisagra y clip de la manguera,
  que venía en la 3T), con la imagen del conjunto, el editor y cada pieza. Sin boceto.
- **3T** "La casa y la ventana en la mesa": compartimento seco, corte de la ventana (8 × 6 cm) y el programa de la ventana
  con servo y botón (de la Guía 4 normal) en la mesa, mientras se imprimen las piezas. Sin variables, causa y efecto,
  diagrama de flujo ni cronograma.
- **4T** "Montar la ventana" (nueva): bisagra, soporte y palito del servo en el techo y ajuste del ángulo (la Guía 7 usa
  ese ángulo).
- Campos propios g2t-/g3t-/g4t-; las tablas de plantas, la foto y la bitácora de la Guía 4 mantienen sus campos.
- Diseños en el Tinkercad del docente: "Mini invernadero - propuesta completa" (caja de 30 × 20 × 20 cm sin la pared de
  adelante) e "Invernadero - modelo piezas". Imágenes 2.1T, 2.3T, 2.4T, 2.5T y 4.1T con etiquetas; la 2.2T es el editor.

**Mini invernadero, imagen 1.3 (17 de octubre):** circuito del sensor de humedad armado en Tinkercad Circuits (diseño
"Invernadero G1 - sensor de humedad" en la cuenta del docente) y probado con el código de la Guía 1 (0 en seco, 847
mojado). La imagen 1.2 (macetas) debe ser una foto real.
- [ ] Decidir el pie de la imagen 1.3: dice "sensor capacitivo", pero Tinkercad solo tiene el sensor resistivo, cuyo
  número **sube** con el agua; en el capacitivo suele **bajar** (pregunta g1-p3). Propuesta: "sensor de humedad de suelo".
- Truco de Tinkercad Circuits: al pasar de Bloques a Texto quedan restos ocultos del ejemplo; borrar todo (Ctrl + A).

**Mini invernadero:** versión Tinkercad de las guías **1, 2, 3 y 13** (soporte del servo, bisagra con nudillo acostado y agujero
del pasador, clip de la manguera y escena final con caja transparente).

**Laberinto inclinable:** versión Tinkercad de las guías **1, 2, 3, 4, 11 y 13** (tablero con bordes y paredes, agujero de la meta,
pieza de prueba, soporte cardán en dos diseños —base y marco— con ejes y agujeros acostados con Girar alrededor, tablero v2
con Tubo, Texto y Definir tamaño, escena final). Verificados también los bloques **Copiar** (dentro de Repetir hace una fila)
y **Texto**. El Robot con telemetría y la Banda clasificadora no tienen guías con Blender: no llevan versión Tinkercad.

**Puente levadizo** (16 de octubre, a pedido): versión **Tinkercad (bloques)** de las guías **1, 2, 3, 8 y 13**: soporte del
servo, hoja con barandas y encastre (agujero acostado con **Girar alrededor**, Eje x 90°), barco con proa redondeada y
escena final con las hojas levantadas (Girar alrededor, Eje y ±40°) y el barco. Mismos campos que la versión Blender.

**Puente levadizo: guías 2 y 3 reestructuradas (20 de octubre, a pedido de Bairon).** Algunos chicos trabajan más lento:
Bairon pidió centrarse en la práctica y que en los sábados 2 y 3 terminen el **diseño 3D completo del puente en
piezas imprimibles** (Tinkercad Codeblocks). Solo cambió la **versión Tinkercad**; la de Blender sigue igual.
- Piezas: **orilla** ×2 (camino + cajón del servo acostado, ventana y ranura del brazo; la segunda en espejo con
  **Escala X −1**), **hoja** ×2 (tablero, barandas y "oreja" donde se pega el brazo del servo; también en espejo),
  **torre del semáforo** (hueca, 3 agujeros de 5,2 mm a 8 mm), **torre del buzzer** (agujero de 12,4 mm) y
  **soporte del sensor** HC-SR04 (placa en L con dos agujeros de 16,6 mm a 26 mm). Río de 16,4 cm; puente de ~28 × 14 cm.
- Guía 2T: piezas del puente, Codeblocks, orilla y hoja. Guía 3T: torres, soporte del sensor y dónde va cada pieza.
  Se quitaron escala, boceto, diagrama de flujo, servo con `for` y cronograma.
- **Campos propios** (g2t-…, g3t-…): `comparar-versiones.js` marca diferencias en estas dos guías **a propósito**
  (decisión de Bairon); si un equipo cambia de versión, no ve sus respuestas de las guías 2 y 3.
- Servos en espejo, como antes: el código `a` / `180 - a` de las guías 5 a 7 sigue sirviendo.
- Diseños de referencia en el Tinkercad del docente: "Puente levadizo - propuesta completa" y "Puente - modelo orilla /
  hoja / torre semaforo / torre buzzer / soporte sensor" (todos probados). Imágenes 2.1T, 2.3T, 2.4T, 3.1T, 3.2T y 3.3T
  capturadas de esos diseños.
- **STL para imprimir** (20 de octubre): `..\Puente levadizo - STL para imprimir\` (fuera de esta carpeta), 7 archivos.
  Se generan con Blender, con las mismas formas y medidas que los bloques:
  `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python herramientas/puente_stl.py -- "<carpeta de salida>"`.
  Para ajustar una medida (por ejemplo el cajón del servo), se cambia en `PIEZAS` del script y en la guía.
- [x] ~~Probar un servo SG90 en la orilla impresa~~ (Bairon, 7 de noviembre): el servo entraba, pero sobresalía y el cable no
  tenía salida, así que las torres no asentaban. **STL corregidos el 7 de noviembre** con los planos del SG90 (Addicore) y del
  HC-SR04 (Makerguides): cajón y ventana con piso a 17,5 mm (servo 0,7 mm abajo del camino), cajón 33,4 × 19,4, canal del
  cable hacia atrás, ranura 24 × 14 con piso a 10 mm; LEDs Ø5,4, buzzer Ø12,8, ojos del sensor Ø17 y hueco del cristal.
  Verificado en Blender con modelos de los componentes (sin choques). Guías 2T, 3T, 4T y 7 práctica actualizadas (medidas,
  canal del cable y torre detrás de la ranura). Los STL anteriores quedaron en `..\STL\Puente levadizo - STL para imprimir\anteriores (20 de octubre)`.
- **Guías 4 a 8 adaptadas al puente impreso (30 de octubre, a pedido de Bairon):**
  - **4T "Armamos el puente"** (campos g4t-…): revisar las 7 piezas, base de **50 × 30 cm** con el río de 16,4 cm,
    centrar los servos (programa `equipo_NOMBRE_centrar`, izquierdo 0° y derecho 180°; la animación `espejo-servos`
    pasó aquí desde la Guía 5), servo acostado en el cajón, brazo de un lado pegado a la oreja con la hoja cerrada,
    LEDs y buzzer por dentro de las torres con cables macho–hembra, soporte del sensor pegado delante de la orilla A.
    Las torres **no se pegan** hasta la Guía 5. Sin experimento del triángulo ni torres de palitos (quedan en el reto).
  - **5T:** circuito completo (cables de la orilla B cruzan el río por el borde de atrás), **diagrama de flujo**
    (tomado de la Guía 3 normal, `g5t-secuencia` + foto `g5t-diagrama`), mismo programa del botón, pegar las torres.
  - **6T:** igual a la 6 normal (mismos campos), con el sensor en su soporte (pines hacia arriba) y prueba con el río vacío.
  - **7T:** prueba de carga con el programa encendido (las hojas cuelgan de los servos), diagrama de la Guía 5 y ficha
    técnica sin escala (`g7t-ficha`).
  - **8T:** guion y cartel sin escala ni torres de palitos.
  - Imágenes nuevas pendientes: 4.1T, 4.2T, 4.3T, 6.1T, 7.1T y 8.2T (en el LEEME de imágenes).
  - **11T:** contador de barcos (Monitor serie + parpadeos del verde) o botón de emergencia con el mismo botón del pin 6.
    **12T:** tabla de aplicaciones igual; sin barrera (tercer servo): rojo intermitente con pitidos mientras el puente
    está arriba (cruce de tren) y `bajarConCuidado()`, que vuelve a subir si llega otro barco (puerta automática).
    Código de la 6T + 11T + 12T compilado con arduino-cli (en `%LOCALAPPDATA%\Programs\Arduino IDE\resources\app\lib\backend\resources\`,
    con `--libraries %LOCALAPPDATA%\Arduino15\libraries` para Servo.h).
- **Desde el 13 de noviembre es "Tinkercad práctica (10 sábados)"**, guías 1-10: la 8 y la 9 son guías de armado
  (`tipo: armado`) y la antigua 8 pasó a ser la 10 (ver la nota del 13 de noviembre arriba). Lo que sigue es como quedó el 30 de octubre:
- **Versión nueva "Tinkercad práctica (8 sábados)"** (`practica`, base `tinkercad`, guías 1-8; 30 de octubre, a pedido de
  Bairon): guías 1-3 = las de Tinkercad; **4P** simular semáforo + piezo + pulsador en Tinkercad Circuits y diagrama de
  flujo; **5P** dos microservomotores en espejo + secuencia con botón + VELOCIDAD; **6P** HC-SR04 + puente automático +
  ajustes (el código final se guarda como .txt); **7P** armar en físico (piezas + centrar servos + circuito copiado del
  simulador); **8P** comparar real con simulado, 5 pasadas, pegar torres y demostración final (barco = cualquier objeto;
  sin prueba de carga, ficha ni cartel). Campos propios g4p-… a g8p-….
  - Comprobado en Tinkercad Circuits (30 de octubre): componentes de **Básico** (Arduino Uno R3, Placa de pruebas pequeña,
    LED, Resistencia, Pulsador, Piezo, Microservomotor); el sensor de Básico es el **PING de 3 pines**; el **HC-SR04** de
    4 pines (Vcc, Trig, Echo, GND) aparece en **Otros componentes** al buscar "ultras". Código → Bloques → **Texto** pide
    confirmar ("¿Está seguro?" → Continuar). El programa automático de la Guía 6 compila y corre en el simulador.
    Al hacer clic en el sensor durante la simulación aparece el objeto con su distancia.
  - [ ] Imagen 6.1P (la hace Bairon); la 4.1P, la 4.2P y la 5.1P ya están. Quedó empezado el diseño **"Puente - simulacion completa"**
    (circuito de la Guía 4 armado y con el código, pero al simular se enciende el LED rojo en vez del verde: revisar a qué
    pines llegan los cables de D2/D3/D4). El diseño de prueba "Smooth Uusam-Maimu" se puede borrar.
  - Los dos grupos del puente ya están en la versión nueva; listas de materiales regeneradas y revisadas (30 de octubre).
  - [ ] La Guía 9 (pregunta "¿por qué triángulos?") y la rúbrica de la Guía 10 (escala, triángulos) no tienen versión
    Tinkercad: mencionan cosas que esta versión ya no hace.

**Importante (comprobado en Tinkercad):** en Codeblocks las formas nacen **centradas en el origen** (también en Z), como
en Blender, y **Girar alrededor** gira la forma desde su centro. Por eso los números de **Mover** son las mismas
Posiciones de las guías de Blender. Las primeras guías Tinkercad del Dispensador se habían escrito creyendo que las
formas nacían apoyadas en el plano; se corrigieron (soporte: hueco Z 2; embudo: sin Mover −1, tapa Z 26.5, cuello
Z 35.5; compuerta: Z 4 y 4.5; escena de la Guía 13). También se quitaron los recuadros de "programa completo" en texto,
porque confundían a los chicos.

Algunos grupos diseñan mejor en Tinkercad que en Blender. El **Dispensador** tiene ahora una versión
**Tinkercad (bloques)** de las guías **1, 2, 3 y 13** (`guia-NN.tinkercad.md`), con el diseño 3D en
**Tinkercad Codeblocks**: mismas piezas y medidas que en Blender (soporte, embudo con cuello, compuerta)
y, en la Guía 13, una escena con botella transparente y croquetas al azar exportada como imagen.

- **Cómo funciona:** `"versiones"` en `proyecto.json`; columna `version` en la tabla `equipos` (se agrega sola);
  `obtenerGuia(proyecto, número, versión)` en `servidor/contenido.js`. El docente elige la versión de cada equipo en
  **Equipos** (menú "Versión de las guías") y puede ver cada versión en el visor. El CSV usa la versión de cada equipo.
- **Respuestas:** las versiones tienen los mismos campos que las guías normales (comprobado con
  `herramientas/comparar-versiones.js`), así que cambiar de versión no borra nada.
- **Nombres verificados** en Tinkercad en español (16 de octubre): Codeblocks, **+ Crear → Codeblocks**, categorías
  Formas / Modificar / Controlar / Matemáticas / Variables / Plantillas / Marcar; bloque **Añadir** con medidas
  (Cubo: A, L, A, arista · Cilindro: Radio, A, Lados · Cono: Radio superior, Radio inferior, A, Lados · Tubo: Radio,
  Grosor del muro, A · Esfera: Radio); círculo rayado = hueco; **Mover:**, **Seleccionar todo**, **Group Selection**
  (en inglés), **Establecer transparencia** (False/True), **Repetir … veces**, **Aleatorio entre … y …**;
  **Compartir → Exportar y compartir → .STL** e **Imagen o vídeo → Captura de pantalla / GIF animado**.
  Los programas del soporte, el embudo, la compuerta y la escena se probaron y funcionan.
- [ ] Probar con un grupo: que los programas de las guías 2 y 3 salgan igual en sus computadoras.
- [ ] No pude confirmar: cómo se gira la vista 3D de Codeblocks con el mouse (la guía dice arrastrar, o con el
      botón derecho) y que el diseño se renombre haciendo clic en su nombre.
- [ ] Imágenes nuevas de las versiones Tinkercad: Dispensador `2.3T`, `2.4T`, `3.1T`, `3.2T`, `13.1T`; Puente `2.2T`,
      `8.1T`, `13.1T`; Laberinto `2.2T`, `3.3T`, `4.2T`, `11.2T`, `13.1T`;
      Invernadero `2.2T`, `2.3T`, `2.4T`, `3.1T`, `13.1T`; Estación (10), Garra (11) y Mini fútbol (3)
      (listas en `imagenes/LEEME.md` de cada proyecto).
- [ ] En el Tinkercad del docente quedó un diseño de prueba de Codeblocks ("Tremendous Jaiks-Esboo") que se puede borrar.

### 2.1.2 Guías paso a paso ✅ (13 de octubre)

Cada parte se muestra un paso a la vez (`publico/js/pasos.js`), con "Ver toda la parte" para el proyector.
Está activo en **todos los proyectos** (se apaga con `"pasoAPaso": false` en `proyecto.json`). Revisado en las 154 guías: sin errores ni pasos vacíos.
El equipo vuelve al paso donde iba en cualquier computadora (tabla `posiciones`). La vista del docente no cambia.

- [ ] Probarlo con los chicos y anotar los pasos que queden mal cortados o muy largos para ajustarlos.

### 2.1.4 Revisión de las guías ✅ (10 al 13 de octubre)

Las 154 guías se revisaron para que cada paso esté explicado en detalle para los chicos: se repiten los pasos
completos donde decía "como en la guía N", se corrigieron incoherencias y errores del código o de las medidas,
y los recuadros de archivo de trabajo nombran el programa que se usa ese día. Supuestos: Blender 5.2 en español
y Arduino IDE 2.x.

- **Registro:** `REVISION_GUIAS.md` (por proyecto: "Correcciones" y "Para revisar").
- **Originales:** `respaldos/guias-antes-de-la-revision-2026-10-10/`.
- **Verificador:** `node respaldos/guias-antes-de-la-revision-2026-10-10/verificar.js "<carpeta de la plataforma>" [proyecto]`.
  Compara cada guía con su original y avisa si cambió algo que guarda respuestas (IDs, casillas de tablas,
  líneas `____`, casillas de "¿Lo logramos?"), el código, las animaciones, los títulos de las partes o la cantidad
  de `[IMAGEN]`. Debe decir "OK: respuestas, código y animaciones intactos". Los cambios aprobados están en su
  lista `EXCEPCIONES`.
- **Ojo al editar guías:** las tablas Markdown simples con celdas vacías también guardan respuestas (se numeran
  solas: `g5-tabla-1`, `g5-tabla-2`…). Insertar una tabla nueva antes de ellas mueve las respuestas: usar listas.
- **Mini fútbol (Blender):** cada pieza explica cómo agregarla y dónde escribir sus medidas; reto de la red con
  posiciones exactas; reto de la medalla corregido (hay que convertir el texto a malla antes de unirlo).

### 2.1.5 Nombres de Blender 5.2 ✅ (13 de octubre)

La academia usa **Blender 5.2 en español** y varios nombres de las guías no existían en esa versión
(Matriz → **Repetir**, Simetría → **Simetrizar**, Booleano → **Booleana**, Esquema → **Listado**,
Ubicación → **Posición**, Añadir modificador → **Agregar modificador**, Fuente → **Tipografía**…).
Se corrigieron unas 270 líneas en los 7 proyectos con Blender. La tabla completa está en `REVISION_GUIAS.md`.

- **Cómo comprobar un nombre:** la traducción oficial está en
  `C:\Program Files\Blender Foundation\Blender 5.2\5.2\datafiles\locale\es\LC_MESSAGES\blender.mo`
  (formato gettext; se puede leer con un script pequeño de Node). No adivinar nombres de menús.
- [x] **Animación `simetria`** (Mini fútbol G2): ahora dice **Simetrizar** y **Definir origen** (14 de octubre).
- [ ] Confirmar en una PC de la academia cómo aparecen: la carpeta **Object/Objeto** al anexar (Garra, Puente y
      Laberinto G13) y los menús de la extensión de engranajes (Garra G4, en inglés: **Gears → Gear**).

### 2.2 Pendientes del docente (no son de programación)

- [ ] **Imágenes** de las guías (`IMAGEN_x.y.png`) en la carpeta `imagenes/` de cada proyecto.
      La `IMAGEN_1.1.png` de cada proyecto también es la portada de su tarjeta en el inicio.
- [ ] **Regla del firewall** para el puerto 3000 (comando en `LEEME.md`). Al revisar no se encontró.
- [ ] **Ensayo con celulares reales** (Android e iPhone): entrar por el QR, responder,
      mover una animación y **subir una foto**. Las pruebas se hicieron en Chrome de computadora.
- [ ] Opcional: espacio `:::foto` en la Guía 9 de la Garra (Día de presentación).

### 2.3 Ideas opcionales (cuando haya tiempo)

- Agrupar los proyectos por nivel en la página de inicio (Básico, Básico II, Intermedio II).
  Hoy aparecen todos juntos, ordenados por nombre; se puede definir `"orden"` en cada `proyecto.json`.
- Descargar las fotos de un equipo en un ZIP desde el panel.

---

## 3. Notas técnicas para retomar

**Estructura**

```
servidor/   index.js (arranque) · api-estudiantes.js · api-docente.js · markdown.js (lector de guías)
            contenido.js · progreso.js · fotos.js · respaldos.js · db.js · config.js · util.js
publico/    páginas .html · css/ (estilos, animaciones, docente, tema-oscuro) · js/ · fuentes/ · img/
publico/js/animaciones/   una animación por archivo (<tipo>.js) + comun/ (svg.js, servo-svg.js, grafica.js)
contenido/  un proyecto por carpeta + _galeria/animaciones.md (ejemplos de la galería)
```

**Cómo se agrega una animación nueva**

1. Crear `publico/js/animaciones/<tipo>.js` con `export default function montar(contenedor, config, contexto)`.
   - `config` trae los atributos del bloque. Las tablas y listas escritas dentro del bloque llegan
     como `config.tabla` y `config.lista`.
   - `contexto.respuestas` trae las respuestas del equipo. Por ejemplo, la rutina lee la tabla
     `g7-posiciones`.
2. Estilos en `publico/css/animaciones.css`. Usar las variables de color (`--acento`, `--superficie`,
   `--linea`…) para que funcione también en modo oscuro.
3. Si la guía usa otro nombre, agregar el alias en `ALIAS_ANIMACIONES` (`servidor/markdown.js`).
4. Agregar un ejemplo a `contenido/_galeria/animaciones.md` y documentarla en `COMO_AGREGAR_PROYECTOS.md`.

**Versiones fijadas (por Node 20.10)**

- `better-sqlite3` v11: la v12 no compila y la v13 pide Node 22.
- `marked` v15: la v16 o más nueva solo funciona como ESM.
- No se usa `multer` (las fotos llegan sin intermediarios) ni librerías en el navegador.

**Probar sin tocar los datos reales**

```
set DATOS_DIR=C:\ruta\temporal\datos
set RESPALDOS_DIR=C:\ruta\temporal\respaldos
set SUBIDAS_DIR=C:\ruta\temporal\subidas
set PUERTO=3001
node servidor/index.js
```

**Piezas reutilizables nuevas (7 de octubre):** `comun/grafica.js` (gráfica de línea de una serie,
color validado `--serie-1`; sirve para `grafica-datos`), `ultrasonico` (sirve también para
`nivel-ultrasonico` del Dispensador) y `escala` (también la usa Mini fútbol).
Después: `comun/oled.js` + `comun/letra5x7.js` (pantalla OLED píxel a píxel, misma forma de usar que
Adafruit, con `invertDisplay`), `ir` (sensor infrarrojo genérico) y `coordenadas-3d` con dos modos.
Banda (9 de octubre): `comun/siete-segmentos.js` (display de 7 segmentos, posiciones como LedControl; sirve para
`siete-segmentos` del Elevador). `diagrama-bloques` y `protocolo` tienen un objeto `SISTEMAS`: para Casa,
Elevador y Robot se agrega su sistema ahí. `grafica-datos`, `calibracion-color` y `matriz-confusion` leen la
tabla del equipo aunque esté en otra guía.

**Instalar en otra PC:** usar Node LTS y no copiar `node_modules` (ver `LEEME.md`). En una PC con
Node 26 `better-sqlite3` falló; Bairon lo resolvió allá. Esta PC se queda con Node 20.10 sin cambios.

**Revisión rápida de todas las guías** (detecta animaciones que faltan o marcas sin procesar):
cargar cada guía con `obtenerGuia(proyecto, numero)` de `servidor/contenido.js` y buscar
`data-tipo="…"` sin archivo en `publico/js/animaciones/`.
