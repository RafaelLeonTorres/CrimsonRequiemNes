# Encargos de la fase 9: las cuatro etapas y los finales

La fase está hecha. Estos encargos se quedan como estaban al darlos; después las siete puertas de la etapa II pasaron a ser nueve portales al final de la IV, y The Heart ganó una tercera fase: manda [PLAN.md](../../PLAN.md).

El diseño de cada etapa está en [PLAN.md](../../PLAN.md), `### Etapa I: Kyrie` y las tres que siguen. Esto es lo que se le da a cada agente, además del plan.

## Cómo se reparte

1. En el proyecto, crear las cuatro etapas llanas: `python tools/andamio.py 11`, `12`, `13` y `14`, y `python build.py`. Con eso, `python tests/playtest.py fceumm --only board doors story` tiene que pasar entera.
2. Una copia del proyecto por agente, sin `build` ni `.git`, en una carpeta temporal. Un agente por etapa (Sonnet, esfuerzo medio), a la vez. A cada uno: esta página, «Lo común» y su apartado, y la ruta de su copia.
3. Al acabar, juntar archivo por archivo: cada etapa solo toca los suyos y su sección del plan. Antes de aceptar una, mirar sus doce fotos y una de cada ataque, leer su código y romperlo (`tests/rompe.py`).
4. Con las cuatro juntas: la batería en los tres emuladores, `nivel.py 11` a `14` enteros, README con capturas, y entonces los finales, un agente.

## Lo común a las cuatro etapas

Trabajas en CRIMSON REQUIEM, un juego de NES en ensamblador 6502 con herramientas propias en Python. Escribes en español el código comentado, los textos y el informe. Tu carpeta es la que dice tu encargo. No salgas de ella (salvo para leer los encargos), no uses git, no lances otros agentes y no abras la carpeta `Agentes`. El apartado «Si eres un agente local» de CLAUDE.md NO es para ti: tú sí construyes, pruebas y miras fotos.

Otros tres agentes hacen a la vez las otras etapas en copias de esta misma base. Al final junto las cuatro archivo por archivo, así que **cambia solo los archivos de tu etapa**: `assets/levelN.txt`, `assets/art/tilesN.txt`, `spritesN.txt` y `bossN.txt`, `src/worldN.asm`, `src/bossN.asm`, `tests/worldN.py`, `tests/bossN.py`, y en PLAN.md solo tu sección. Si te hace falta un cambio en un archivo común (motor, `tests/nivel.py`, `tests/game.py`, `tools/`), que sean pocas líneas y dilo en el informe: archivo, líneas y motivo.

La base lleva los diez niveles hechos y pasa todas las pruebas. Tu etapa existe ya, llana y vacía, con los bloques del nivel 10 y un jefe quieto. También están hechos, y no se tocan: su canción, su rótulo, la música de su jefe, su sitio en el mapa del nivel oculto y lo que el motor necesita.

### Qué se te pide

Una etapa entera: mapa, dibujos, enemigos, jefe y pruebas, tal como la describe su sección de PLAN.md (`#### Etapa ...`). Léela primero, entera. Después docs/NIVELES.md entera y docs/ASSETS.md. Es el contrato: lo que dice no se vuelve a decidir. Modelos: `assets/level10.txt`, `src/world10.asm` y `tests/world10.py` para mapa y enemigos; `src/boss2.asm`, `src/boss10.asm` y sus pruebas para el jefe.

1. **Mapa y dibujos.** Doce tramos, tres balizas (al principio de los tramos 3, 7 y 10, como en los demás niveles), antesala y arena. Ricos, con relieve y sin fondos negros vacíos: que cada tramo se reconozca de un vistazo. Mira cómo lo hacen los niveles 5, 7 y 9.
   - **Lo que parece que se pisa, se pisa.** El usuario probó el juego y se quejó justo de esto: copas de árbol y dinteles que parecían plataformas y eran aire. Todo borde claro horizontal es `platform` o `solid`. El fondo es más oscuro, sin borde claro arriba, y no se parece al suelo.
   - Lo que hace daño tiene un color que no usa nada más en la etapa.
   - Entre 18 y 27 cristales, puestos donde enseñan el camino o premian el rodeo, no en fila en el suelo.
   - Un camino que se bifurca (tramo 5), y los premios de tus dos filas de la tabla «Caminos y premios nuevos». Ningún traje escondido hace falta para terminar.
   - Es lo más difícil del juego, pero justo: todo se avisa, y nada nuevo se estrena donde fallar mata.
2. **Enemigos.** Los nuevos, con su dibujo propio. Los de otros niveles: copia su código y su dibujo a tus archivos y ajusta lo que haga falta. Que se reconozcan en una foto de 96 px.
3. **Jefe.** Dos fases en EASY, NORMAL y HARD, un ataque que solo sale en la segunda, su propia manera de descansar. Avisos de 24 cuadros o más, y 8 cuadros de margen o más para esquivar sin voces.
   - Difícil de verdad, sin ser injusto. Se mide con robots: quieto y disparando pierde siempre; sin fallos gana 7 de 10 o más en NORMAL y HARD, y le queda menos de 14 de vida; con 3 fallos de 10 gana 6 de 10 o más en EASY; **y el torpe, 5 fallos de 10 en NORMAL, gana entre 1 y 3 de 10**. Dura entre 25 y 90 segundos. Para el torpe y el perfecto: `python tests/nivel.py N --jefe` los juega todos. Si gana siempre, casi siempre es porque el jefe pasa demasiado rato quieto, porque su ataque no llega a donde está Aria o porque se le puede pegar mientras ataca sin riesgo.
4. **Pruebas.** Una función por enemigo y por ataque, con lo que dice el plan; y rompe el código a propósito (`tests/rompe.py`, unos 40 cambios entre mundo y jefe) hasta que se note todo lo que importa.

Orden que mejor ha funcionado: dibujos y mapa, fotos, enemigos con sus pruebas, jefe con las suyas, y al final `--mapa` entero (tarda de 10 a 25 minutos) una vez que el mapa ya no cambia. Antes, para probar un salto suelto, es más rápido pintarlo con `stage` o mirar las fotos.

Topes: 155 dibujos de fondo distintos (de 256, menos 101 del marcador), 128 bloques, 60 celdas de 8 × 16 entre todos los enemigos, 64 el jefe, 64 objetos contando cristales y los de HARD, 1500 ciclos por enemigo y cuadro, y 22 % de cuadros con más de 8 sprites en una línea.

Lo que el motor te da para estas etapas:
- `arena_borrow` (A = nivel de 1 a 7): lleva a la arena de ese jefe y, al vencerlo, devuelve a Aria a donde estaba, con la barra llena. `sealed`: un bit por jefe vencido así (bit 0, el del 1). Solo la etapa II.
- `white` = 1: Aria canta con todas las voces, pega doble y su barra no baja. Se apaga sola al salir del combate. Solo el jefe de la IV.
- `mus_beat`, `mus_bar`, `mus_frame`: el reloj de la música, como en el nivel 8.
- En el plan, «FIRE o THUNDER» en la columna de voces es una puerta que se abre con cualquiera de las dos: `--mapa` comprueba que sin ninguna no se pasa y que con una sola, sí.

### Órdenes (Git Bash)

Pon esto delante de cada orden larga: `cd TU_CARPETA && export NES_LENTO=5 && nice -n 10 python ...`. Somos varios a la vez en 16 núcleos: `NES_LENTO` alarga los límites de tiempo y `nice` deja respirar al equipo. Los emuladores (fceumm, mesen, nestopia) se encuentran solos.

- Construir: `python build.py`. Un archivo de pruebas: `python tests/playtest.py fceumm --only world11` (no construye: construye tú antes). Todas: sin `--only`.
- Un nivel: `python tests/nivel.py N --mapa`, `--enemigos`, `--jefe` o `--fotos` (construye solo). Las fotos quedan en `build/nivelN/tramo00.png` a `tramo11.png` y `hoja.png`.
- La hoja del mapa entero es `build/nivelN/hoja.png`, también con `--fotos`.
- Romper el código a propósito: `python tests/rompe.py build/cambios.txt worldN --copias 2`. Cada línea: `archivo | texto | reemplazo`; el texto sale una sola vez en el archivo y `\n` es un salto de línea. Mira el motivo de cada «detectado»: si dice que el grupo «no termina», no vale, repítelo.
- En tu carpeta, nunca dos órdenes que construyan a la vez.
- Lo que pase de 4 KB de salida se corta: mándalo a un archivo de `build/` y míralo con `tail` o `grep`. Los archivos de más de 20 KB, con Read por trozos (`offset`, `limit`).
- Una orden de más de 9 minutos, en segundo plano con su registro (`> build/mapa.log 2>&1`). **No termines tu turno con algo en marcha**: espera con `until grep -q "TODO OK\|hay FALLOS\|Traceback" build/mapa.log; do sleep 5; done` (timeout 600000), y repítelo si se acaba el tiempo. Mientras, revisa código.
- No pares procesos que no hayas lanzado tú.

### Reglas

- Los números del plan mandan. Si alguno no funciona, pon el más cercano que funcione y dilo.
- Solo opcodes oficiales del 6502. `tmp` a `tmp+7` los puede cambiar cualquier `jsr`. Comentarios solo donde el motivo no se vea, en español y en una línea. Python, solo biblioteca estándar (Pillow, solo en fotos).
- Ningún archivo lleva rutas de este equipo, nombres de personas ni correos: el repositorio es público.
- Todo es original: nada copiado de Mega Man ni de otro juego.
- Mira con Read una foto de cada cosa que se vea y que hayas cambiado. Las pruebas no ven si algo parece lo que es.
- Al arreglar un fallo, busca la causa y todos los sitios que la comparten; no tapes el síntoma ni aflojes la prueba. Una prueba vieja se cambia solo si cambia la regla que comprueba, y lo dices.
- No digas que algo pasa si no lo has ejecutado **con la versión final** de los archivos.

### Repasar el código (los fallos que más han salido)

Lee tu `.asm` entero con esta lista delante:
1. Sumas y restas de 16 bits: el acarreo, el byte alto, y lo que pasa en el borde de una pantalla (x de 255 a 256) y en las negativas.
2. `tmp` o X/Y usados después de un `jsr` que los cambia.
3. Tablas: que tengan una entrada para cada valor posible (cada dificultad, cada fase, cada elemento, cada columna) y que no se lea más allá del final.
4. Lo que queda puesto cuando no debe: al morir a mitad de un ataque, al reaparecer en cada baliza, al abrir el menú de Start, al volver a entrar en el nivel ya vencido, al cambiar de fase con un ataque en el aire, al caer el jefe con balas vivas.
5. Balas: dónde nacen (que no salgan de dentro de Aria ni de una pared), cuántas caben (8), y que el aviso se vea.
6. Paletas cambiadas que no vuelven a su color.

Cada fallo que encuentres: arreglo y una prueba que lo habría visto.

### El informe (menos de 30 líneas, sin adornos)

Qué estaba mal y cómo quedó; archivos cambiados (y los comunes, con el motivo); números que cambiaste; salida final de cada prueba, copiada; roturas que no se veían y qué prueba añadiste; y lo que no te convence o no comprobaste.

## Etapa I: Kyrie (nivel 11)

El diseño está en PLAN.md, `### Etapa I: Kyrie`.

- **Las elecciones** son lo que hace distinta esta etapa. Las dos puertas de un tramo se ven a la vez desde donde se elige, con su vidriera encima, y ninguna deja a Aria encerrada si entra con la voz equivocada: se puede volver. Cierra los tramos 1, 4, 6 y 8 de arriba abajo salvo por sus dos puertas (mira en docs/NIVELES.md por qué BREEZE abre atajos y cómo se cierran). La ruta corta lleva al enemigo; la larga, a los cristales.
- Los bloques que necesitas ya existen como clases: `melt` (madera y hielo), `conductor` + `grate`, `fan` + `blow_*`, `lava`. Un tramo con conductor y ventilador a la vez, como el 8, necesita que la reja quede a la derecha de su conductor y a 16 bloques como mucho, y que no la abra el conductor de otro tramo.
- **La capucha**: las de adorno se dibujan en el fondo y la de verdad, con sprites; tienen que parecer lo mismo, pero la de verdad se mueve un píxel cada segundo, más o menos. `foe_near` y la x de Aria te dicen si ya ha pasado; `facing`, hacia dónde mira. Que no pueda alcanzar a quien anda sin pararse ni quedarse montada sobre Aria: si la toca, se aparta 32 px.
- **El corista** y sus ondas están en `src/world10.asm` (letra `Y`), y el murciélago en `src/world2.asm` (letra `O`; aquí es la `Q`). Trae sus dibujos de `sprites10.txt` y `sprites2.txt`, y sus pruebas.
- **El jefe**: cuatro capuchas sentadas y una cantando, si todas fueran sprites, pasarían de 8 en una línea: por eso las sentadas son bloques (`block_set` al levantarse y al volver a sentarse, dos columnas en cuadros distintos). El color de la que canta se cambia en `pal_target` y `pal_buf`, 29 a 31. Los turnos salen de una tabla, como en `src/boss2.asm`. `boss_elem` es el elemento de la que canta, y en el silencio nadie recibe daño: saca sus cajas de la pantalla, como hace `src/boss5.asm` al desaparecer. En el acorde, las notas caen por columnas de 16 px: con 8 balas no se tapan 13 columnas, así que caen en dos o tres tandas o cada una ocupa 32 px; lo que importa es que el hueco se vea antes y siempre se llegue andando.

## Etapa II: Dies Irae (nivel 12)

El diseño está en PLAN.md, `### Etapa II: Dies Irae`.

- **Las puertas.** El motor ya sabe prestar una arena; tú pones las puertas. Una puerta son bloques del fondo, de 2 × 3, con el emblema de su jefe encima (uno distinto por jefe, reconocible: mira sus caras en `assets/art/` del tablero y sus sprites en `boss1.txt` a `boss7.txt`), y dos aspectos: abierta y sellada. En `bank_tick`: si Aria está en el suelo delante de una puerta sin sellar y se pulsa ARRIBA (no mantenida, y sin A, que con LEAP es el salto alto), `lda #nivel`, `jsr arena_borrow`. Lee en `src/play.asm` qué hace y qué conserva. Que se vea que se puede entrar: una flecha pequeña o el marco que brilla al ponerse delante.
- **Las rejas** de los tramos 1, 4, 7 y 10 miran `sealed` y se abren cuando están las suyas: 1 y 2; 3 y 4; 5 y 6; y para la última, las siete ($7F). Al volver de una arena y al reaparecer en una baliza, el mapa se carga de nuevo: `bank_start` tiene que poner otra vez cada puerta sellada y cada reja abierta. No uses un `conductor` en esos tramos.
- En esos tramos no hay enemigos: se vuelve a ellos con la vida que quede.
- `--mapa` empieza con las siete selladas (lo hace `start_level` en `tests/nivel.py`): mira el camino, no los jefes. Que con una sin sellar la reja NO se abra lo prueba tu `tests/world12.py`, puerta a puerta y reja a reja.
- `tests/doors.py` prueba ya el préstamo de las siete arenas llamando a `arena_borrow` a mano. Añade en `tests/world12.py` las que pasan por tus puertas de verdad: entrar en cada una de las siete, vencer (mira cómo lo hace `doors.py`), volver delante de ella, verla sellada y que no deje entrar otra vez; morir dentro; dejar la etapa por el tablero a mitad y volver (todo sin sellar); GAME OVER y continuar.
- **La nota y el atril** son nuevos. El andante de escoria está en `src/world7.asm` (letra `W`) y el cirio en `src/world2.asm` (letra `X`), con sus dibujos y sus pruebas.
- **El jefe** es corto: vida 32 (`boss_life`), así que se juzga distinto: el torpe puede ganar hasta 8 de 20, y dura entre 20 y 60 segundos. Los cuatro tiempos son bloques del suelo que cambian de aspecto; la columna de fuego de cada golpe, tres llamas de 16 px de ancho con hueco entre ellas o dos de 24: cuenta los sprites de su línea.

## Etapa III: Lacrimosa (nivel 13)

El diseño está en PLAN.md, `### Etapa III: Lacrimosa`.

- **El agua que sube y baja** es lo que hace distinta esta etapa, y lo más delicado. El nivel vive en RAM y se cambia con `block_set`/`block_put`; a la pantalla sube **una sola columna de bloques por cuadro**, así que el agua cambia como una ola: una columna por cuadro, tres filas a la vez. Lee «Algo grande que se mueve: con bloques» en docs/NIVELES.md y `press_paint` en `src/world7.asm`. Cuenta los ciclos (`frozen` en las pruebas): cero cuadros perdidos.
  - Solo cambian los bloques que son agua o el aire del hueco: una tabla por tramo (primera columna, última, fila de arriba) y dos bloques, agua y aire. Lo que haya sólido en medio no se toca.
  - Al reaparecer en una baliza el mapa vuelve a cargarse: cada tramo empieza con su altura de siempre, y eso no puede dejar a Aria encerrada ni regalarle una puerta.
  - El conductor: al encenderse cambia de bloque y abre la reja que tenga a su derecha. En estos tramos no hay reja, así que `bank_tick` mira si ese bloque ya está encendido y lanza la ola. La pila es un enemigo sin vida (`Z_HP = 0`) con su `hit_Z`: solo le hace caso al toque de WATER (`shot_k`). Mira cómo recibe golpes un enemigo sin vida; si el motor no le pasa los disparos, usa un punto de vida que nunca baja y dilo.
  - El explorador de `--mapa` distingue los mapas por sus rocas (WATER) y sus rejas: mira `search` en `tests/game.py`. Si no se entera de que el agua ha cambiado, da un camino por imposible o por bueno sin serlo: añade la altura del agua a lo que distingue, con el cambio más corto, solo para este nivel, y dilo.
- Aria en el agua: `src/player.asm` y `src/world6.asm`. Al bajar el agua con ella dentro, cae; al subir, flota como si acabara de entrar.
- **La estatua y el banco** son nuevos; la medusa está en `src/world6.asm` (letra `Q`) y el nubarrón en `src/world5.asm` (letra `O`; aquí es la `X`), con sus dibujos y pruebas. El banco es `o_solid` = 1, y al darse la vuelta deja de serlo 30 cuadros: que se vea venir.
- **El jefe** cuelga de su cadena, que es de sprites solo si caben (8 por línea, contando a Aria): si no, de bloques o sin cadena. El borde a 24 px del suelo deja pasar a Aria agachada (14 px) y no de pie (28). Si 48 × 48 no cabe en 64 celdas, 32 × 48. En la marea, las tres filas de agua de la arena se ponen y se quitan como en el mapa; al caer el jefe, al morir Aria y al cambiar de fase, el agua se va y no queda ningún bloque suelto. El remolino suma a `push`, como la succión de `src/boss4.asm`.

## Etapa IV: Lux Aeterna (nivel 14)

El diseño está en PLAN.md, `### Etapa IV: Lux Aeterna`.

- **Es la última etapa del juego**: tiene que verse la mejor. La subida se nota: el suelo va subiendo tramo a tramo y vuelve a bajar poco, y desde el 7 se ve el cielo. La paleta aclara cada tres tramos: `bank_tick` mira la x de la cámara y escribe `pal_target`, 1 a 11 (el fondo); hazlo en los dos sentidos, también al reaparecer en cada baliza y al volver del menú, y sin tocar los colores del marcador. Mira cómo se mezcla la paleta en `src/system.asm`. Con cada paleta, lo que se pisa se tiene que seguir distinguiendo del fondo: mira las doce fotos.
- **Las páginas que flotan** son las `M`. Las del nivel 8 (`src/world8.asm`: `path_kind`, `path_phase`, `path_dx`) ya van con `mus_frame`: parte de ellas. En `tests/nivel.py`, el nivel 8 está en `BY_CHUNKS` porque sus plataformas no paran: si el explorador no acaba en el tuyo, añade el 14.
- **El ángel y la página que corta** son nuevos. El guardia real y la batuta están en `src/world10.asm` (letras `E` y `X`), con sus dibujos y pruebas.
- **El jefe.** Está quieto en el centro de la arena; su caja baja hasta donde llega un salto normal (Aria sube 3 bloques), y desde el suelo no se le da de pie. El anillo son las 8 balas que hay: sale entero o no sale, así que ningún otro ataque puede tener balas vivas cuando empieza. El hueco se marca con un destello en el punto donde Aria puede ponerse, no en el centro. Las cuerdas son bloques del fondo que vibran (dos dibujos) y que, tensas, hacen daño con su propia caja (`player_damage_by`), no con balas.
  - `boss_elem` cambia cada cuatro latidos, con la rueda, y el color de la vidriera de dentro con él (`pal_target` y `pal_buf`, 29 a 31). El destello del cambio avisa 24 cuadros.
  - Al empezar la segunda fase, `white` = 1. Desde ahí todo pega doble: la segunda mitad de su vida cae el doble de deprisa, así que esa fase tiene que atacar más a menudo. Mira `tests/doors.py` (`test_white`) para ver qué hace el motor.
  - Al caer, el motor abre el final solo, porque es la última etapa: no hagas nada. Hoy esa pantalla lleva a LEVEL CLEAR; el final lo hace otro agente.

## Los finales (después de las cuatro etapas)

Lee docs/HISTORIA.md entera y, en PLAN.md, «El final» y «El final secreto: la última página». Mira docs/plan/final.png. Modelos: las escenas de la intro (`src/story.asm`, `assets/art/scene_intro*.txt`, `tests/intro.py`).

- El motor ya abre `SCR_ENDING` cuando cae The Heart. `src/ending.asm`, en su propio banco (39, entero), hoy pasa de largo a LEVEL CLEAR: ahí va el código. Los dibujos, en los bancos de escenas. Lo que se ve depende de `pages`, los fragmentos reunidos.
- **El final normal**: las cinco líneas de texto del plan en cuatro o cinco escenas: el Motor apagado, las cinco cantoras que despiertan, Aria cantando con su voz y todos los colores saliendo de ella, los muertos de hierro que se tumban a escuchar, y THE END con el título del juego. Música: `MUS_ENDING`.
- Si faltan fragmentos, tras THE END, la página con sus huecos y el Maestro de pie: `ALL BUT ONE.`, o cuántos faltan si son más, y `THE LAST PAGE: n OF 8`.
- **El final secreto**, con los ocho: las dos primeras escenas del plan y luego **se juega**. Un teclado de ocho teclas en una pantalla fija; Aria anda y salta como siempre, la página enciende la tecla que toca (la melodía es `page_notes`, la del menú) y ella la pisa. Suena la nota. Si pisa otra, suena bajito y no pasa nada. Sin tiempo, sin daño y sin perder. Después, la batuta que cae, el descanso y la salida del sol sobre el valle, la única escena de día de todo el juego, con REQUIEM a secas. Música: `MUS_REQUIEM`.
- Al acabar cualquiera de los dos, Start vuelve al título, y antes se enseña la melodía de la partida para poder seguir otro día.
- Los gráficos son lo escaso (docs/ASSETS.md): escenas de 128 dibujos o menos, y reutiliza los de la intro. Tope para todo: 30 KB.
- Pruebas en `tests/ending.py`: cada escena con sus textos, los casos de 0, 5 y 8 fragmentos, saltárselo, el teclado entero con aciertos y fallos, cero cuadros perdidos y 8 sprites por línea como mucho. Mira doce momentos de cada escena con `tests/escena.py`: que se reconozca a Aria, a las cantoras y al Maestro, y que nada salte.
- PLAN.md, «El final» y «El final secreto»: «Hecho en la fase 9» y lo que cambie. docs/HISTORIA.md, lo que aprendas.
