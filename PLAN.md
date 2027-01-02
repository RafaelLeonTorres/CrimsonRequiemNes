# CRIMSON REQUIEM: plan de los ajustes, los niveles 3 a 10 y el nivel oculto

Al día a 30 de diciembre de 2026. **Están hechas las fases 0 a 9**: el juego entero, de la intro a los dos finales, con sus diez niveles y las cuatro etapas del nivel oculto. Queda la fase 10, el ajuste con lo que notes al jugar. Cómo seguir y qué falta por comprobar está en la [sección 14](#14-cómo-seguir).

Yo diseño, hago el motor, integro y pruebo; agentes Sonnet dibujan y programan los niveles.

Palabras que uso en todo el documento:

- **Voz**: un modo de Aria. En pantalla se llaman CRIMSON, FIRE, ICE, WIND, THUNDER y WATER, y uso esos mismos nombres para los elementos de los enemigos.
- **Toque**: pulsar B. **Especial**: mantener B un segundo y soltar.
- **Bloque**: 16 píxeles. **Tramo**: 16 bloques, una pantalla de ancho. Cada nivel tiene 12, numerados del 0 al 11.
- **Cuadro**: 1/60 de segundo.

## La fase 6: los ajustes

**Hecha.** Las imágenes de esta sección son los bocetos con los que se aprobó; las capturas del juego están en el README. Lo que acabó distinto:

- El corazón con cristales del nivel 2 está en el tramo 0 y no en el 7, donde no cabía.
- En el nivel 6, a la vida del tramo 5 se llega con WIND o con BREEZE.
- El rosa del bote tiñe también el corazón de las cápsulas: comparten paleta.
- En el menú, al llegar al bote Aria vuelve a llevar lo que llevaba al abrirlo.
- La contraseña se escribe en dos pentagramas de cinco notas.
- La arena del Black Sentinel es de color horno: contra el negro no se le veía el contorno.

### Lo que preguntaste: ¿tienen todos los jefes dos fases?

No la tenían todos. **Al del nivel 2, The Black Sentinel, le faltaba en las tres dificultades, no solo en HARD.** Empezaba ya enfurecido, y por eso nunca cambiaba. Además usaba el mismo código que el del nivel 1. En los demás había cambio de fase, pero en varios se notaba poco. Ahora las tienen los siete, en EASY, NORMAL y HARD.

| Nivel | Jefe | Segunda fase antes | Qué hice |
|---|---|---|---|
| 1 | The Crimson Sentinel | sí: añade el salto | se queda como está |
| 2 | The Black Sentinel | **no tiene** | jefe nuevo, de fuego, con dos fases |
| 3 | The Pale Sentinel | sí: cinco carámbanos en vez de tres | un ataque nuevo, solo de la segunda |
| 4 | The Jade Sentinel | sí: dos remolinos en vez de uno | cambia su patrón entero |
| 5 | The Amber Sentinel | sí: dos descargas en vez de una | cambia cómo se mueve y gana un ataque |
| 6 | The Azure Sentinel | sí: una corriente que empuja | un ataque nuevo, solo de la segunda |
| 7 | The Smith | sí: suelo al rojo | un ataque nuevo, solo de la segunda |

Desde ahora es una regla para todos: dos fases en las tres dificultades, y la segunda trae al menos un ataque que la primera no tiene. En HARD sigue llegando antes, con tres cuartos de la vida.

### Jefes: cada uno con su elemento y su manera de moverse

![Los ataques nuevos: Black, Black en su segunda fase y Pale; Jade, Jade en su segunda fase y Amber; Amber en su segunda fase, Azure y Smith](docs/plan/jefes2.png)

De izquierda a derecha y de arriba abajo: el Negro en sus dos fases y la Pálida; el de Jade en sus dos fases y el Ámbar; el Ámbar furioso, la Azul y el Herrero.

| Jefe | Cómo se mueve | Ataques | Solo en la segunda fase |
|---|---|---|---|
| **Black** (FIRE), nuevo | anda pesado hacia Aria y deja brasas en el suelo | **Llamarada**: golpea el suelo y sale una fila de columnas de fuego hacia Aria; se salta. **Aliento de horno**: fuego a la altura del pecho; se pasa agachada | **Corona**: cuatro llamas giran a su alrededor y las lanza de una en una |
| **Pale** (ICE) | patina | los de ahora: aliento, carámbanos y derrape | **Púas**: tres picos de hielo salen del suelo, uno tras otro, donde está Aria |
| **Jade** (WIND), rehecho | vuela siempre, en ochos; solo baja si se clava | **Succión**: aspira y atrae a Aria; se corre hacia fuera. **Picado**: se queda clavado y ahí se le pega. **Media luna**: cuchilla que va y vuelve | **Dos tornados** que se cierran hacia el centro |
| **Amber** (THUNDER), rehecho | no anda: desaparece y cae como un rayo en otra de las tres varillas | los de ahora: columnas, rayo al pecho y suelo cargado | **Centella**: una bola que rebota por la arena mientras él sigue atacando |
| **Azure** (WATER) | nada y salta entre los muelles | los de ahora: arpón, burbujas y embestida | **Géiseres**: columnas de agua donde estaba Aria |
| **Smith** (FIRE) | anda y se planta | los de ahora: martillo, escoria y prensa | **Lluvia de metal**: gotas del techo, con su sombra, que dejan un hueco |

Todos avisan 24 cuadros o más, y todo se esquiva sin voces, como hasta ahora.

### Música de jefe más épica

- Un tema nuevo para los Centinelas, original, con la fuerza de los combates de Mega Man 4: un golpe de entrada de dos compases, bajo en octavas a todo galope, arpegios rápidos, una segunda parte que sube de tono y vuelta.
- Al empezar la segunda fase, la canción se acelera.
- El Herrero conserva el suyo, con la misma aceleración.
- También llevan música propia el tablero y el mapa del nivel oculto.

### Corazón y botes de vida

![El menú nuevo, con los trajes y los botes, y los objetos](docs/plan/menu2.png)

| Qué | Regla |
|---|---|
| **Corazón con la vida llena** | EASY y NORMAL: una vida extra, si no ha muerto aún en el nivel. HARD: nada |
| **Bote rosa con corazón** | se guarda al cogerlo, hasta 9 |
| **Usarlo** | Start, bajar hasta el bote y pulsar A: la vida se llena poco a poco, hasta arriba. Con la vida llena no se gasta |
| **Se conservan** | al morir, al continuar y en la contraseña |

En el menú caben ahora las seis voces, los cuatro trajes, los botes, la barra y las notas de la última página.

### Trajes

![Los cuatro trajes: BREEZE, LEAP, TIDE y WING](docs/plan/trajes.png)

Se eligen en el mismo menú de Start y cada uno tiene su color. Con un traje puesto, Aria dispara como CRIMSON.

| Traje | Cómo se consigue | Qué hace | Límite |
|---|---|---|---|
| **BREEZE**, rosa | **desde el principio** | un segundo A en el aire, también recién empezada la caída, la impulsa con viento: llega a 5 bloques en vez de 3 | uno por salto; gratis. Casi no avanza, así que no sirve para cruzar vacíos |
| **LEAP**, oliva | escondido en el nivel 3 | con A mantenida, salto de 9 bloques; soltándola antes, menos | gratis |
| **TIDE**, turquesa | escondido en el nivel 5 | nada en cualquier dirección y las corrientes no la mueven | solo dentro del agua |
| **WING**, plata | escondido en el nivel 7 | vuela en cualquier dirección mientras mantiene A | poco más de 3 segundos con la barra llena; se recarga con cristales y balizas |

WING no es WIND: WIND planea, o sea, cae despacio y gratis; WING sube y vuela, pero gasta y se acaba.

Los tres escondidos salen de la idea de los perritos de Mega Man 4. Aquí son los **sabuesos del coro**: el objeto es una cabecita de perro, y al cogerlo Aria se pone su traje.

### Caminos y premios nuevos en los niveles 1 a 7

Cada nivel gana un camino que se bifurca, y los botes y trajes van en sitios que piden un traje. **Ningún traje hace falta para terminar un nivel.** En los bocetos, los puntos blancos son el camino corto y los rosas, el de los premios. La posición exacta la fija el explorador de las pruebas, que comprueba que se llega y que no se puede hacer trampa.

| Nivel | Tramo | Premio | Pide | Dónde |
|---|---|---|---|---|
| 1 | 2 y 3 | bote y corazón | BREEZE | por las vigas, encima del foso y de las ruinas |
| 1 | 9 | bote | LEAP | en lo alto del muro de metal: hay que volver |
| 2 | 6 | bote y corazón | BREEZE | balcones delante de las vidrieras |
| 2 | 0 | corazón y cristales | BREEZE | en la bóveda, subiendo por la repisa del estandarte |
| 3 | 7 y 8 | **traje LEAP** y corazón | BREEZE y FIRE | por los balcones, detrás de una pared de hielo |
| 3 | 5 | bote | LEAP | encima del coro |
| 4 | 2 y 3 | bote y corazón | BREEZE | de cornisa en cornisa, por encima de las islas |
| 4 | 9 | corazón y cristales | LEAP | en la nube más alta |
| 5 | 4 | **traje TIDE** | BREEZE | por encima de los nubarrones |
| 5 | 8 | bote | WING | en una aguja suelta |
| 6 | 4 | bote | TIDE | en lo alto de un pozo inundado: saltando no se llega |
| 6 | 5 | corazón | BREEZE | tras la compuerta colgante, sobre la orilla derecha |
| 7 | 9 | **traje WING** | BREEZE y THUNDER | tras una reja, encima de la pasarela |
| 7 | 5 | bote | LEAP | al extremo del raíl del cucharón, en un tramo firme más bajo |
| 8 | 6 | bote | LEAP | encima del techo de la lava |
| 8 | 9 | corazón y cristales | WING | en una viga suelta sobre el hueco |
| 9 | 3 | bote | BREEZE | en la repisa de la galería rota |
| 9 | 7 | corazón y cristales | WING | en el desván, sobre el techo de la lava |
| 10 | 4 | bote | BREEZE | en un balcón a 5 bloques del teclado, entre los tubos |
| 10 | 6 | corazón y cristales | WING | en un balcón en lo alto, sobre el fuelle mayor |
| 11 | 2 | corazón y cristales | BREEZE | en el facistol, por encima de los coristas |
| 11 | 5 | bote | LEAP | en lo alto del respaldo mayor, sobre los atriles |
| 12 | 5 | corazón y cristales | BREEZE | en la línea más alta del pentagrama |
| 12 | 8 | bote | WING | en una página suelta sobre el vacío |
| 13 | 2 | corazón y cristales | BREEZE | en una cornisa rota, sobre la balsa |
| 13 | 6 | bote | TIDE | en un hueco de la balsa, contra la corriente |
| 14 | 2 | corazón y cristales | BREEZE | en un contrafuerte, sobre las primeras páginas |
| 14 | 7 | bote | WING | en la nube más alta |

![Nivel 1, tramos 1 a 3](docs/plan/ruta1.png)

![Nivel 2, tramos 4 a 6](docs/plan/ruta2.png)

![Nivel 3, tramos 7 a 9](docs/plan/ruta3.png)

![Nivel 4, tramos 2 a 4](docs/plan/ruta4.png)

![Nivel 5, tramos 3 a 5](docs/plan/ruta5.png)

![Nivel 6, tramos 3 a 5](docs/plan/ruta6.png)

![Nivel 7, tramos 8 a 10](docs/plan/ruta7.png)

BREEZE sube más de lo que los niveles esperaban. En algunos sitios abriría un atajo que se salta una voz, como el foso del tramo 0 del nivel 5 o la roca del tramo 5 del nivel 4. Esos se cierran con un techo o un saliente, y se comprueba.

### El tablero de jefes

![El tablero al empezar, con tres jefes vencidos, y cuando se abre el décimo](docs/plan/tablero.png)

- Nueve casillas con las caras de los jefes. Al empezar solo se ve la primera; las demás están tapadas.
- Al vencer a uno se destapa el siguiente, en otra parte del tablero. El juego sigue siendo lineal, pero no lo parece.
- **Se puede volver a un nivel vencido**, y eso es lo que da sentido a los trajes escondidos. En un nivel ya vencido, Select dentro del menú de Start devuelve al tablero.
- GAME OVER deja continuar o volver al tablero.
- Con los nueve vencidos se abre en el centro el décimo: The Requiem Engine.
- Hasta que existan los niveles 8 y 9, sus casillas siguen tapadas aunque venzas al séptimo.

### El mapa del nivel oculto

![El mapa al llegar y con dos etapas terminadas](docs/plan/castillo.png)

Al caer el décimo jefe aparece este mapa. El camino es un pentagrama que se ilumina en cada etapa, y Aria avanza hasta la siguiente. Las cuatro etapas se hicieron en la fase 9. Son los cuatro movimientos de la partitura que el Maestro nunca terminó:

| Etapa | Lugar | Qué pide | Jefe |
|---|---|---|---|
| **I. Kyrie** | el coro vacío, bajo el órgano | elegir bien la voz en cada bifurcación | The Empty Choir: cinco capuchas, una por elemento, que cantan por turnos |
| **II. Dies Irae** | la biblioteca del coro, en llamas | atriles y notas que caen | The Last Measure: la batuta del Maestro, hecha llama |
| **III. Lacrimosa** | la nave inundada, bajo la lluvia | agua, corrientes y rayos | The Weeping Bell: una campana que inunda la arena |
| **IV. Lux Aeterna** | la subida hacia la luz | todas las voces, y al final nueve portales con los jefes de los niveles 1 a 9 | The Heart, en tres fases, y el final |

### Qué cambia por debajo

| Cambio | Por qué |
|---|---|
| El cartucho pasa de 256 a 512 KB de programa, el tamaño de Mega Man 4 | con diez niveles y diez jefes estaba lleno: las cuatro etapas no cabían |
| La contraseña pasa de 8 a 10 notas | ahora guarda también los trajes y los botes. **Las contraseñas de antes dejan de valer** |
| La melodía secreta gana dos notas | por lo mismo |

### Cómo sé que está bien

1. Los siete niveles se cruzan sin trajes escondidos, y sin su voz siguen sin cruzarse, aunque se use BREEZE.
2. Cada premio de la tabla se alcanza con lo que pide y no sin ello.
3. Cada jefe enseña su segunda fase en EASY, NORMAL y HARD, con su ataque nuevo.
4. El corazón, los botes (de 0 a 9) y los trajes pasan por muerte, GAME OVER y contraseña sin perderse.
5. El tablero destapa las caras en orden y no deja entrar donde no toca.
6. Las pruebas de antes siguen pasando y no se pierde ningún cuadro.

## 1. Resumen

Aria no tiene elemento propio, y por eso puede llevar las voces de otros. De esa idea salen la historia, los modos y el orden de los niveles: cada jefe libera una voz, y esa voz es la que hace falta en el nivel siguiente.

![Mapa del recorrido, del bosque al órgano](docs/plan/mapa.png)

| Nivel | Lugar | Elemento | Jefe | Débil a | Qué ganas |
|---|---|---|---|---|---|
| 1 | The Automaton Forest | ninguno | The Crimson Sentinel | nada | nada. Ya se juega |
| 2 | The Iron Cathedral | FIRE desde la fase 6 | The Black Sentinel | WATER | **FIRE**. Ya se juega |
| 3 | The Frozen Crypt | ICE | The Pale Sentinel | FIRE | **ICE**. Ya se juega |
| 4 | The Howling Pass | WIND | The Jade Sentinel | ICE | **WIND**. Ya se juega |
| 5 | The Storm Spires | THUNDER | The Amber Sentinel | WIND | **THUNDER**. Ya se juega |
| 6 | The Drowned Aqueduct | WATER | The Azure Sentinel | THUNDER | **WATER**. Ya se juega |
| 7 | The Ember Foundry | FIRE | The Smith | WATER | más vida. Ya se juega |
| 8 | The Clockwork Gallery | todos | The Metronome | cambia | carga más rápida. Ya se juega |
| 9 | The Crimson Keep | todos | Echo | cambia | la voz de Aria. Ya se juega |
| 10 | The Requiem Engine | todos | The Maestro y su órgano | cambia | abre el nivel oculto. Ya se juega |
| I a IV | The Unfinished Score | todos | cuatro etapas, cada una con su jefe | cambia | el final |

Lo que pediste y dónde está:

| Petición | Sección |
|---|---|
| Historia e intro como la de Mega Man | 2. La intro ya está en el juego |
| Modos de Aria como en The Krion Conquest | 3. En el juego: la partida entrega ya las cinco que se ganan |
| Start para elegir elemento | 3. En el juego |
| Enemigos con daño por elementos | 4. En el juego |
| Niveles 3 a 10 con sentido | 5 y 7. Hechos |
| Más tipos de enemigos en cada nivel | 7: seis por nivel y 56 en todo el juego: los cuatro clásicos, cinco versiones suyas y 47 nuevos. Los de los niveles 1 a 7 ya están |
| Niveles de dificultad | 6: EASY, NORMAL y HARD. En el juego |
| Contraseñas | 6: son melodías de diez notas. En el juego |
| Final secreto | 2. Se hace en la fase 9 |
| Dos fases por jefe, botes, trajes, caminos, tablero y nivel oculto | la fase 6, arriba |
| README detallado, con capturas de cada nivel | hecho hasta el nivel 7; cada fase añade los suyos: 14, paso 11 |
| Dos jugadores | no cabe. Lo probé en la ROM y lo dejo fuera, como dijiste; los números están en la 13 |
| Hacerlo con agentes Sonnet | 9 |

## 2. Historia e intro

### La historia

Durante cien años, seis voces cantaron cada noche el Réquiem en la catedral para que los muertos del valle descansaran. Cinco mandaban sobre un elemento. La sexta, Aria, sobre ninguno.

El Maestro dirigía el coro y quiso un réquiem que no terminara nunca. Construyó un órgano del tamaño de un castillo, el Motor del Réquiem, arrancó las cinco voces y encerró cada una en un Centinela de hierro. A Aria la dejó marchar: una voz sin elemento no le servía.

Ahora el Motor toca solo. Se alimenta del calor de la tierra, del viento, de la tormenta y de los ríos. Como ya nadie canta para los muertos, no descansan: andan, metidos en cuerpos de hierro. Son los autómatas que llevas dos niveles combatiendo. Un réquiem sin final necesita muertos sin parar, y pronto llamará a los vivos.

Pero una voz vacía puede llevar cualquier otra.

Los seis Centinelas encajan con lo que ya existe. El Carmesí del nivel 1 se construyó para la voz de Aria y está vacío. El Negro del nivel 2 guarda FIRE, y por eso está cubierto de hollín y empieza enfurecido. Los otros cuatro son los jefes de los niveles 3 a 6. Del 7 en adelante manda la corte del Maestro.

### La intro

Hecha en la fase 2. Sigue el modelo de Mega Man: texto sobre imágenes, la cámara sube por un edificio hasta el héroe, arranca la música y entra el título. Son seis escenas y unos 46 segundos. Start la salta entera, A pasa a la escena siguiente, y el título la repite tras 15 segundos sin tocar nada.

![Guion gráfico de la intro](docs/plan/intro.png)

| Escena | Qué se ve | Texto en pantalla | En español | Segundos |
|---|---|---|---|---|
| 1 | La catedral. Cinco cantoras, cada una con su color, y Aria al final de la fila | `FOR A HUNDRED YEARS`<br>`SIX VOICES SANG THE REQUIEM`<br>`SO THE DEAD COULD REST.` | Durante cien años, seis voces cantaron el réquiem para que los muertos descansaran. | 7 |
| 2 | El Maestro delante del órgano | `THE MAESTRO WANTED A SONG`<br>`THAT NEVER ENDED.`<br>`HE BUILT THE REQUIEM ENGINE.` | El Maestro quería una canción que no terminara nunca. Creó el Motor del Réquiem. | 7 |
| 3 | Cinco Centinelas colgados de cadenas; se enciende una luz en cada pecho | `HE TORE OUT FIVE VOICES`<br>`AND LOCKED EACH ONE`<br>`INSIDE A SENTINEL.` | Arrancó cinco voces y encerró cada una en un Centinela. | 7 |
| 4 | Aria se aleja sola bajo la luna, con el castillo detrás | `THE SIXTH HAD NO ELEMENT.`<br>`HE LAUGHED`<br>`AND LET HER GO.` | La sexta no tenía elemento. Él se rio y la dejó marchar. | 7 |
| 5 | El cielo se vuelve rojo y los muertos desfilan | `THE ENGINE PLAYS ALONE NOW`<br>`AND THE DEAD WALK IN IRON.`<br>`SOON IT CALLS THE LIVING.` | El Motor toca solo y los muertos andan en cuerpos de hierro. Pronto llamará a los vivos. | 8 |
| 6 | La cámara sube por la torre hasta Aria, con el pelo al viento. Entran la música y el título | `BUT AN EMPTY VOICE`<br>`CAN CARRY ANY OTHER.` | Pero una voz vacía puede llevar cualquier otra. | 10 |

El texto sale letra a letra, a 3 cuadros por letra. En la última escena la cámara sube un cuarto de pantalla por segundo con dos pantallas apiladas en memoria, que es como lo hace el cartucho nuevo sin gastar proceso.

### El rótulo de cada nivel

Debajo del nombre, dos líneas que cuentan por qué estás ahí. Los diez están ya en `assets/story.txt`: salen en cuanto existe su nivel.

| Nivel | Texto en pantalla | En español |
|---|---|---|
| 1 | `THE DEAD WALK IN IRON.`<br>`THE ROAD STARTS HERE.` | Los muertos andan en hierro. El camino empieza aquí. |
| 2 | `THE CHOIR SANG HERE.`<br>`ONLY THE BELLS ANSWER NOW.` | Aquí cantaba el coro. Ya solo contestan las campanas. |
| 3 | `THE ENGINE DRINKS THE HEAT`<br>`OUT OF THE EARTH.` | El Motor se bebe el calor de la tierra. |
| 4 | `A HUNDRED MILLS BREATHE`<br>`FOR THE ENGINE.` | Cien molinos respiran para el Motor. |
| 5 | `IRON TOWERS STEAL`<br>`THE LIGHTNING.` | Torres de hierro roban los rayos. |
| 6 | `THE STORM DRAINS DOWN HERE`<br>`AND TURNS THE WHEELS.` | La tormenta acaba aquí abajo y mueve las ruedas. |
| 7 | `HERE THE DEAD ARE GIVEN`<br>`THEIR IRON BODIES.` | Aquí reciben los muertos sus cuerpos de hierro. |
| 8 | `EVERY GEAR KEEPS TIME`<br>`FOR A SONG WITHOUT END.` | Cada engranaje lleva el compás de una canción sin final. |
| 9 | `FIVE SINGERS SLEEP INSIDE.`<br>`SOMETHING ELSE IS AWAKE.` | Dentro duermen cinco cantoras. Algo más está despierto. |
| 10 | `ONE SONG.`<br>`ONE LAST NOTE.` | Una canción. Una última nota. |

### Al liberar una voz

Hecha en la fase 2, para las cinco voces. Sustituye al LEVEL CLEAR en los niveles 2 a 6: una pantalla con la voz saliendo del Centinela, su nombre y tres líneas: el toque, el especial y lo que hace por ti mientras la llevas. La primera vez añade `PRESS START TO CHOOSE`.

| Título | Líneas |
|---|---|
| `THE VOICE OF FIRE IS FREE` | `TAP: A SHORT FLAME`<br>`HOLD: A BURNING DASH`<br>`ICE WILL NOT HOLD YOU` |
| `THE VOICE OF ICE IS FREE` | `TAP: A SLOW SHARD`<br>`HOLD: FROST THAT FREEZES`<br>`GUSTS WILL NOT MOVE YOU` |
| `THE VOICE OF WIND IS FREE` | `TAP: A BLADE THAT RETURNS`<br>`HOLD: A WHIRL THAT GUARDS`<br>`KEEP A PRESSED TO GLIDE` |
| `THE VOICE OF THUNDER IS FREE` | `TAP: A SPARK PAST SHIELDS`<br>`HOLD: A BOLT FOR EACH FOE`<br>`LIVE WATER WILL NOT BITE` |
| `THE VOICE OF WATER IS FREE` | `TAP: A DROP THAT ROLLS`<br>`HOLD: A WAVE ON THE GROUND`<br>`HOT IRON WILL NOT BURN` |

### El final

Hecho en la fase 9 (ver «Hecho en la fase 9», al final de la sección siguiente).

| Texto en pantalla | En español |
|---|---|
| `THE ENGINE FELL SILENT.`<br>`THE IRON STOOD STILL.` | El Motor calló. El hierro se quedó quieto. |
| `FIVE VOICES WENT HOME.`<br>`FIVE SINGERS WOKE.` | Cinco voces volvieron a casa. Cinco cantoras despertaron. |
| `ARIA WAS EMPTY AGAIN.`<br>`SO SHE SANG WITH HER OWN.` | Aria volvía a estar vacía. Así que cantó con la suya. |
| `THE DEAD LAY DOWN TO LISTEN.` | Los muertos se tumbaron a escuchar. |
| `THEY STILL CALL THAT SONG`<br>`THE CRIMSON REQUIEM.` | A esa canción todavía la llaman el Réquiem Carmesí. |

La última línea explica el nombre del juego.

### El final secreto: la última página

El Réquiem sí tenía final. El Maestro murió hace cien años y siguió dirigiendo el coro como si nada. Le daba miedo el final de la canción, porque cuando termina los muertos descansan, y él es uno de ellos. Arrancó la última página, la rompió en ocho pedazos y construyó una máquina que nunca llegara a ella.

![El final normal, la última página y la tarjeta del final secreto](docs/plan/final.png)

Hay un fragmento escondido en cada nivel del 2 al 9, y cada uno lleva una nota. El menú de Start enseña cuáles tienes. El del nivel 2 ya está en su sitio. Cuentan en cualquier dificultad, se guardan en la contraseña y no se pierden al morir.

| Nivel | Tramo | Voz | Dónde está |
|---|---|---|---|
| 2 | 9 | ninguna | El segundo muro que se pasa derrapando está hueco: hay que saltar a mitad de camino |
| 3 | 4 | FIRE | Al fondo del túnel que hay bajo el foso, detrás de un bloque de hielo |
| 4 | 9 | ICE | Congelas el fuelle y te sirve de escalón para llegar a la viga de encima del puente |
| 5 | 6 | WIND | Desde el pináculo, planeando hacia atrás, hay una cornisa bajo el alero de la primera azotea |
| 6 | 1 | THUNDER | Un conductor escondido en el fondo de la primera balsa abre una reja que no se ve desde arriba |
| 7 | 6 | WATER | La lava sigue por debajo de la plataforma de entrada: haciendo las rocas hacia atrás se llega a un nicho |
| 8 | 7 | ninguna | La esfera del reloj se abre cuando las dos agujas están en las doce |
| 9 | 8 | ninguna | El espejo que no refleja a Aria es una puerta: la abre un especial de cualquier voz |

Todos se alcanzan con las voces que ya llevas al llegar, así que se pueden reunir a la primera.

- **Si te falta alguno**, después de THE END sale la página con los huecos y el Maestro todavía de pie: `ALL BUT ONE.` y `THE LAST PAGE: 5 OF 8`. Es la pista de que queda algo.
- **Con los ocho**, el juego no acaba al caer The Heart. El teclado de la cuarta etapa tiene ocho teclas, de do a do. La página enciende la que toca y Aria la pisa. No hay enemigos ni tiempo, y no se puede perder. Al terminar, la tarjeta final dice REQUIEM a secas, y es la única escena de día de todo el juego.

| Texto en pantalla | En español |
|---|---|
| `HE DIED A HUNDRED YEARS AGO.`<br>`HE WAS AFRAID OF THE END.` | Murió hace cien años. Le daba miedo el final. |
| `HE TORE OUT THE LAST PAGE`<br>`SO THE SONG COULD NOT END.` | Arrancó la última página para que la canción no pudiera acabar. |
| `NOW ARIA HAS IT.`<br>`SING IT TO HIM.` | Ahora la tiene Aria. Cántasela. (Aquí se juega) |
| `THE LAST NOTE FADED.`<br>`THE BATON FELL.` | La última nota se apagó. La batuta cayó al suelo. |
| `REST NOW.`<br>`THE SONG IS OVER.` | Descansa. La canción ha terminado. |
| `THE VALLEY SLEPT THAT NIGHT.`<br>`AND THE SUN CAME UP.` | El valle durmió esa noche. Y salió el sol. |

#### Hecho en la fase 9

- `src/ending.asm` (banco 39) lleva los dos finales; las escenas son `end1` a `end5` (normal), `page1` (la página) y `page2` a `page7` (secreto), todas sobre el motor de la intro. `tests/ending.py` los recorre desde la caída del último jefe.
- El normal dura cinco escenas; la quinta lleva el título y THE END y espera a A. Si faltan fragmentos, detrás va la página: los huecos que faltan, `ALL BUT ONE.` o `TWO ARE MISSING.` a `EIGHT ARE MISSING.`, y `THE LAST PAGE: n OF 8`.
- Con los ocho, el secreto **sustituye** al normal. Música `MUS_REQUIEM`; calla en el teclado y vuelve al caer la batuta.
- El teclado: una tecla se pisa al pasar andando o al caer sobre ella. La buena suena y enciende su nota en el pentagrama; otra suena bajito (`SFX_SOFT1` a `8`, nuevos). Start no se lo salta. Como la melodía va casi seguida, se puede tocar sin saltar.
- Start salta cualquiera de los dos finales hasta la melodía de la partida (con `reach` 14); desde ella, Start va al título.
- Gráficos: 28 KB. Las escenas comparten página de fondo y de figuras (`SHARED` en `tools/scenes.py`).

## 3. Las seis voces

![Las seis voces: arriba el toque, abajo el especial](docs/plan/voces.png)

Hechas en la fase 1. Las tres que la partida aún no entrega se prueban en la sala de `tests/room.py`.

| Voz | Se gana en | Toque, siempre gratis | Especial, 4 unidades de la barra | Mientras la llevas | Abre |
|---|---|---|---|---|---|
| **CRIMSON** | el principio | rayo recto; quita 1 | el cargado de siempre: quita 4 y no gasta | nada | nada |
| **FIRE** | nivel 2 | llama de 64 px que atraviesa enemigos | embestida de 96 px sin recibir daño; quita 4 | no resbala en el hielo | hielo y madera |
| **ICE** | nivel 3 | esquirla lenta que cruza la pantalla | escarcha: quita 4 y congela 4 segundos, menos a los jefes. Un enemigo congelado es un escalón | las ráfagas no la mueven del suelo | para los ventiladores 5 segundos |
| **WIND** | nivel 4 | cuchilla que va 80 px y vuelve; puede dar dos veces | torbellino de 3 segundos que borra balas y quita 2 por contacto | planea si mantienes A | vacíos de 7 y 8 bloques |
| **THUNDER** | nivel 5 | chispa rápida que atraviesa escudos | un rayo a cada uno de los 3 enemigos más cercanos; quita 4 | el agua electrificada no le hace daño | conductores, que abren rejas |
| **WATER** | nivel 6 | gota que cae en arco y rueda por el suelo | ola que cruza la pantalla y atraviesa enemigos; quita 4 | el suelo al rojo no la quema | lava, que vuelve roca; apaga llamas |

Reglas comunes:

- Cambia el color del pelo y del vestido, como la ropa en The Krion Conquest. Los seis colores están elegidos midiendo la distancia entre ellos y contra el fondo de cada nivel, y el marcador siempre escribe el nombre: no hace falta distinguirlos solo por color.
- Hay una sola barra de voz para las cinco, de 16 unidades: cuatro especiales. Un cristal devuelve 1. Las balizas, las cápsulas y reaparecer la llenan.
- Las puertas se abren con el toque, que es gratis. Nadie se queda atascado por gastar la barra.
- El Surge funciona con todas: dobla el toque y acorta la carga, como ahora.

### El menú de Start

![El menú, capturado en el juego](docs/plan/menu.png)

Es una captura del juego, no un dibujo. Start congela la partida y abre la lista, que también hace de pausa; arriba y abajo mueven la flecha y Aria cambia de color al momento; Start o A cierran. Las voces que aún no tienes salen como guiones. Debajo están la barra de voz y las notas que llevas de la última página. Las pruebas lo abren y lo cierran en todos los tramos de cada nivel para ver que no deja restos.

En el marcador, la segunda fila muestra el nombre de la voz y su barra a la izquierda, y la vida del jefe o el Surge a la derecha.

### Qué tomo de The Krion Conquest y qué no

| En The Krion Conquest | Aquí |
|---|---|
| Start abre la lista de magias y la ropa cambia de color | igual |
| Las seis magias están desde el principio | se ganan de una en una, porque la historia y las puertas dependen de ello |
| Fire limpia la pantalla y cuesta un tercio de la vida | FIRE gasta barra, nunca vida |
| Freeze se parece mucho al disparo normal | ICE convierte al enemigo en escalón |
| Shield protege y Broom vuela | WIND hace las dos cosas: el torbellino borra balas y el planeo cruza vacíos |
| Ball rebota | la cuchilla de WIND vuelve y la gota de WATER rueda |
| Oxígeno bajo el agua, púas que matan de un golpe, jefes sin barra de vida, sin continuar | nada de eso |

## 4. Elementos y daño

![La rueda: cada voz vence a la siguiente](docs/plan/rueda.png)

El fuego derrite el hielo, el hielo congela las alas, el viento deshace la tormenta, el trueno recorre el agua y el agua apaga el fuego.

**Lo que tú haces.** El daño de tu disparo se multiplica según el elemento del enemigo:

| Tu voz | contra FIRE | contra ICE | contra WIND | contra THUNDER | contra WATER | sin elemento |
|---|---|---|---|---|---|---|
| **CRIMSON** | ×1 | ×1 | ×1 | ×1 | ×1 | ×1 |
| **FIRE** | ×0 | **×2** | ×1 | ×1 | ×1 | ×1 |
| **ICE** | ×1 | ×0 | **×2** | ×1 | ×1 | ×1 |
| **WIND** | ×1 | ×1 | ×0 | **×2** | ×1 | ×1 |
| **THUNDER** | ×1 | ×1 | ×1 | ×0 | **×2** | ×1 |
| **WATER** | **×2** | ×1 | ×1 | ×1 | ×0 | ×1 |

Un toque pasa de 1 a 2 y un especial de 4 a 8. Contra su mismo elemento el disparo rebota y suena a metal. CRIMSON siempre hace el daño normal, así que ningún enemigo ni jefe es imposible sin la voz adecuada.

**Lo que te hacen.** Los ataques de los enemigos también llevan elemento. Si llevas puesta la voz que lo vence, recibes la mitad: 3 pasa a 2, 2 pasa a 1 y 4 pasa a 2. Llevar la voz equivocada no tiene castigo.

**Un jefe de 48 puntos** cae con 12 cargados de CRIMSON, o con 4 especiales y 8 toques de su debilidad. También son 12 aciertos, pero 8 de ellos sin cargar. Después de cada golpe el jefe es invulnerable 16 cuadros.

**El color avisa.** Cada elemento se dibuja siempre con los mismos colores: rojo y naranja FIRE, cian y blanco ICE, verdes WIND, violeta y amarillo THUNDER, azules WATER. El metal gris no tiene elemento.

## 5. El recorrido

Cada lugar le da algo al Motor y desemboca en el siguiente.

| Nivel | Qué saca de ahí el Motor | Cómo se llega al siguiente |
|---|---|---|
| 2 Catedral | las voces | el jefe cae y rompe el suelo del altar |
| 3 Cripta | el calor de la tierra | la cripta sale a la ladera |
| 4 Paso de los molinos | el aire de los fuelles | por los tejados hasta la cumbre |
| 5 Agujas | los rayos | por el hueco de la última torre |
| 6 Acueducto | la fuerza del agua | el agua baja y llega hecha vapor |
| 7 Fundición | cuerpos para los muertos | el montacargas |
| 8 Galería | el compás | la maquinaria sale al patio del castillo |
| 9 Castillo | las cantoras dormidas | por detrás del trono |
| 10 Motor | aquí suena todo | |

La dificultad crece por lo que pide cada nivel, no por amontonar enemigos. Del 3 al 7 cada uno enseña una voz: primero sola y sin riesgo, luego con enemigos y al final mezclada. El 8 pide dos voces en la misma sala, el 9 las cinco con enemigos que cambian, y el 10 lo repasa todo.

| Nivel | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Enemigos | 19 | 18 | 18 | 16 | 14 | 17 | 20 | 15 | 22 | 22 |
| Voces que pide | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 5 | 5 | 3 |

Hasta dónde llega Aria, medido en la ROM o calculado con la misma física del juego, y cómo lo uso en los mapas:

| Situación | En el aire | Distancia | Altura | Qué hago con ello |
|---|---|---|---|---|
| Salto corriendo | 40 cuadros | 85 px | 52 px | fosos de 4 bloques como mucho; en la ROM se cruzan 6 y no 7 |
| Con viento en contra | 40 cuadros | 35 px | 52 px | un hueco de 4 obliga a parar el ventilador |
| Con viento a favor | 40 cuadros | 135 px | 52 px | islotes a 5 bloques |
| Planeo (WIND) | 76 cuadros | 162 px | 52 px | vacíos de 7 y 8; en la ROM se cruzan 10 y no 11 |
| Bajo techo de 3 bloques | 16 cuadros | 34 px | 20 px | la lava de 9 no se salta |
| Planeo bajo techo de 3 | 26 cuadros | 55 px | 20 px | ni se planea: hace falta WATER |
| Dentro del agua | 82 cuadros | 131 px | 76 px | subidas de 4 bloques; fuera del agua, 3 |

`docs/NIVELES.md` trae la misma tabla con margen para el jugador. Al dibujar un nivel mandan esos números.

Reglas que cumplen los ocho niveles:

- Todo peligro nuevo aparece por primera vez donde fallar no cuesta nada.
- Tres balizas por nivel: en los primeros cuatro tramos, hacia la mitad y en la antesala. Nunca hay más de cuatro tramos entre dos.
- Seis tipos de enemigo por nivel. Cada uno sale en dos tramos o más, y nunca se estrenan dos en el mismo.
- Cuatro enemigos por tramo como mucho, también en HARD, que añade tres por nivel de tipos que ya has visto.
- Una vida escondida por nivel, que pide una voz de antes, y, menos en el 10, un fragmento de la última página en otro tramo. El Surge está siempre en el tramo 9.
- La antesala (tramo 10) es tranquila y la arena es el tramo 11.
- Desde la fase 6: un camino que se bifurca, un bote y un premio que pide un traje escondido. Ningún traje hace falta para terminar.
- Desde la fase 6: todo jefe tiene dos fases en las tres dificultades, y la segunda trae un ataque propio.

## 6. Dificultad y contraseñas

### Tres dificultades

Hechas en la fase 1. Se elige después de NEW GAME. NORMAL es el juego de siempre, sin tocar un número.

| | EASY | NORMAL | HARD |
|---|---|---|---|
| Daño que recibes | la mitad: 3 pasa a 2 | igual | la mitad más: 3 pasa a 5 |
| Caer al vacío | quita 4 y vuelves al último suelo firme | mueres | mueres |
| Cápsula de vida | la llena | 6 puntos | 4 puntos |
| Vida del jefe | tres cuartos: 36 | 48 | 48 |
| Segunda fase | a media vida | a media vida | con tres cuartos de la vida |
| Enemigos | los del mapa | los del mapa | tres más por nivel |

Los avisos de los ataques duran lo mismo en las tres. El más justo deja 11 cuadros de margen, y acortarlo lo haría imposible de esquivar. El final secreto se consigue en cualquiera.

Esto le pasaba a un robot que hace una tontería 3 de cada 10 veces en los niveles 1 y 2, antes de cambiarles los enemigos:

| | EASY | NORMAL | HARD |
|---|---|---|---|
| Muertes por nivel, de media | 0,3 | 3,8 | 4,9 |
| Combates ganados al jefe | 20 de 20 | 6 de 20 | 0 de 20 |

HARD es para quien ya se sabe el juego. El mismo robot, sin fallos, gana 9 de cada 10 combates en HARD y 10 de 10 en NORMAL. Con 1 fallo de cada 10 se queda en 5 y 9.

### La contraseña es una melodía

![A la izquierda, la melodía que te da el juego; a la derecha, la pantalla para volver a cantarla](docs/plan/clave.png)

Hecha en la fase 2 con ocho notas y cambiada en la 6: ahora son diez. Al terminar cada nivel, y en cada GAME OVER a partir del nivel 2, Aria canta diez notas. Salen escritas en el pentagrama y también con números, del 1 al 8, para copiarlas sin saber música. En CONTINUE se cantan de vuelta: izquierda y derecha cambian de nota, arriba y abajo la suben o la bajan, y suena al momento.

Guarda hasta qué nivel has llegado, la dificultad, los fragmentos de la última página, los trajes y los botes, y lleva al tablero. Las voces, las celdas de vida y la carga rápida salen del nivel. Las vidas vuelven a 3.

Cambiar una nota o intercambiar dos se detecta siempre, y la melodía se queda en pantalla para corregirla. Lo comprobé sobre todas las partidas posibles.

Desde el tablero se puede volver a cualquier nivel vencido, para recoger los fragmentos que falten y volver a por el final.

## 7. Los niveles

Las imágenes son bocetos, no capturas. Están hechos con el arte del juego y respetan los límites de la consola: 256 dibujos de fondo, cuatro paletas de fondo y cuatro de sprites, y 8 sprites por línea. En las tablas, la letra es la que se escribe en el mapa, ★ es una baliza, y la vida y el fragmento llevan entre paréntesis la voz que piden.

Cada boceto está también como texto, en el formato del juego, en `docs/plan/bocetos/`: los bloques en `tiles{N}.txt` y los enemigos en `sprites{N}.txt`. De ahí parte cada agente.

Las líneas «Medidas» dan el tamaño y la velocidad con los que calculé que todo se esquiva sin voces. Si una cambia, hay que rehacer la cuenta: Aria corre a 2,125 px por cuadro, mide 10 px de ancho y tarda 6 cuadros en agacharse. Saltando pasa 33 cuadros por encima de algo de 16 px de alto, 27 si mide 28 y 24 si mide 32.

Las paletas van en el código de color de la NES. Las que no aparecen son iguales en todos: `fondo 3` es el marcador (`0F 16 30`), `sprites 0` es Aria con sus disparos de CRIMSON, FIRE, WIND y THUNDER (`0F`, el color de la voz y `37`), y `sprites 1` son los cristales, los corazones y los disparos de ICE y WATER (`25 2C 30`; el rosa es del bote y del corazón).

### Niveles 1 y 2: enemigos nuevos

Hecho en la fase 1. Los dos usaban los mismos cuatro enemigos. El 1 sumó dos y el 2 cambió los andantes y los drones por cuatro propios de la catedral. El recorrido y los jefes no cambiaron. En la fase 10, el jefe del nivel 1 descansa 8 cuadros más entre ataques en EASY y NORMAL (56, y 32 furioso) y tarda 16 más en soltar el primer disparo.

![Los seis enemigos del nivel 1, cada uno con su letra](docs/plan/enemigos1.png)

| Letra | Nivel 1 | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Cepo | ninguno | 2 | Tiembla 20 cuadros cuando Aria está a 32 px y se cierra de golpe. Quita 3. Se salta o se rompe de lejos. |
| `O` | Cuervo de latón | ninguno | 1 | Posado. Grazna 20 cuadros si Aria se acerca a 64 px y cruza una vez en diagonal hacia donde estaba. |

![Los seis enemigos del nivel 2, cada uno con su letra](docs/plan/enemigos2.png)

| Letra | Nivel 2 | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Monaguillo | ninguno | 3 | Anda despacio y hace girar un incensario en un círculo de 24 px. Se le dispara desde fuera. |
| `O` | Murciélago de campana | ninguno | 2 | Cuelga como una campanilla. Se balancea 20 cuadros, cae 24 px y se va en zigzag. |
| `Q` | Campana viva | ninguno | 3 | Vibra 24 cuadros cuando Aria pasa por debajo y cae a plomo. Al tocar el suelo suelta una onda baja por cada lado, y luego vuelve a subir. |
| `X` | Cirio | FIRE | 2 | No se mueve. Cada segundo y medio se le aviva la llama, 24 cuadros, y suelta una gota ardiendo que rueda 48 px. |

Dónde va cada uno. Entre paréntesis, el que solo sale en HARD:

| Tramo | Nivel 1, antes | Nivel 1, ahora | Nivel 2, antes | Nivel 2, ahora |
|---|---|---|---|---|
| 0 | W | W |  |  |
| 1 | W | N | D E T | O E T |
| 2 | D T W | D W N (+N) | D W | N O |
| 3 | T W | T N | D | Q (+O) |
| 4 | D E | D E | T W | T X |
| 5 | D W | O W | W W | N X |
| 6 | E T | E T (+D) | E T | E T O |
| 7 | D T | O T | D | Q (+N) |
| 8 | T W | N W | D D | O O |
| 9 | D T | D T (+O) | T | T (+O) |
| 10 | E | E | D E | O E |

**Jefe: The Black Sentinel.** Elemento: FIRE. Débil a: WATER. Vida: 32 (24 en EASY, 48 en HARD). Premio: la voz FIRE.

El cuerpo del Centinela cubierto de hollín, gris oscuro y ámbar, con una rejilla de horno en el pecho y hombreras que humean. Hecho en la fase 6: hasta entonces era el jefe 1 recoloreado y ya enfurecido. En reposo anda hacia Aria a medio píxel por cuadro, sin acercarse a menos de 56 px, 48 cuadros (24 furioso). Los ataques van por turnos en una tabla de 8, y la primera vuelta enseña cada uno.

| Ataque | Aviso | Cómo se esquiva |
|---|---|---|
| Llamarada: una fila de columnas de fuego desde sus pies hacia Aria, hasta el borde | levanta los dos brazos 36 cuadros | saltando: hay 19 cuadros de margen |
| Aliento de horno: tres bocanadas a la altura del pecho | se le enciende la rejilla 30 cuadros | agachada |
| Pisotón: salta hacia Aria y deja una brasa a cada lado | se agacha 30 cuadros | derrapando por debajo del salto; las brasas se saltan |
| Corona (solo furioso): cuatro llamas giran a su alrededor y las lanza de una en una | abre los brazos 30 cuadros | andando y saltando; mientras, él no se mueve y es cuando se le pega |

Cada columna mide 16 × 24 px, sale a 24 px de la anterior y 8 cuadros después, dura 12 y quita 3. Las bocanadas miden 16 × 16, salen cada 12 cuadros a 2,5 px por cuadro y quitan 3. El pisotón salta 120 px como mucho; las brasas, 16 × 8, duran 90 cuadros y quitan 2, y tras caer descansa 24. Las llamas de la corona giran a 32 px de su centro 72 cuadros (junto a un borde se quedan dentro de la arena), y luego salen cada 24, apuntando a Aria, a 2 px por cuadro; quitan 3. Tocarlo quita 4.

A media vida (HARD, tres cuartos) se pone al rojo, la Corona entra en la tabla dos veces de cada ocho y la Llamarada va hacia los dos lados.

### Nivel 3: The Frozen Crypt

Hecho en la fase 3. La imagen es el boceto de partida: en el juego hay más decorado, y solo es azul vivo lo que resbala o se derrite.

Este plan no daba todos los números. Se pusieron estos, y se cambian con una línea cada uno: el andante, el guardián y el carámbano quitan 3 y los demás enemigos 2; el carámbano salta a 32 px y la mano a 48; la mano pasa 45 cuadros fuera y descansa 30; la nube del cantor dura 30. Del jefe, el cuerpo y el derrape quitan 4, y el aliento y los carámbanos 3. En el tramo 0 Aria no cae: empieza de pie bajo el boquete.

![Boceto del nivel 3](docs/plan/nivel3.png)

El Centinela Negro cae sobre el altar de la catedral y el suelo se rompe. Debajo está la cripta del coro antiguo. El Motor saca por aquí el calor de la tierra, y por eso está todo congelado.

**Lo nuevo**

- **Suelo helado.** Al soltar la cruceta, Aria patina 58 px en vez de 14. Con FIRE pisa firme.
- **Bloques de hielo.** Un toque de FIRE derrite la columna entera.

**Enemigos**

![Los seis enemigos del nivel 3, cada uno con su letra](docs/plan/enemigos3.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `W` | Andante helado | ICE | 3 | El andante de siempre, cubierto de escarcha. No resbala. |
| `E` | Guardián helado | ICE | 3 | Su escudo es de hielo: lo rompe un toque de FIRE o un cargado de cualquier voz. |
| `N` | Carámbano | ICE | 1 | Tiembla 20 cuadros cuando Aria pasa cerca y cae. Quita 3. Derrapando se pasa antes de que llegue al suelo. |
| `O` | Cantor helado | ICE | 4 | Un antiguo corista. Cada 2 segundos toma aire 30 cuadros y sopla una nube de 48 px a la altura del pecho: se pasa agachada. |
| `Q` | Mano de hielo | ICE | 2 | El hielo cruje 30 cuadros bajo los pies de Aria y sale una mano. No te deja quedarte quieta junto a una tumba. |
| `X` | Sudario | ICE | 2 | Atraviesa paredes a 0,75 px por cuadro, pero solo cuando Aria le da la espalda. Si lo mira, se tapa la cara y se para. |

**Medidas.** La mano, 16 px de ancho. La nube del cantor deja libres los 14 px de abajo. El sudario no despierta a menos de 48 px: así da tiempo a girarse.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Aria cae por el suelo roto del altar. Sala segura; al fondo, un muro de 3 bloques de hielo cierra el paso y no hay nada más en pantalla. Aquí se aprende el menú. |  |  | FIRE |  |
| 1 | Suelo helado llano, dos andantes y dos escalones de 1. Se aprende a resbalar sin castigo. | W W |  |  |  |
| 2 | Tres carámbanos sobre un pasillo; los cristales marcan dónde esperar. | N N N | W |  |  |
| 3 | Escalera de tumbas. En cada rellano sale del suelo una mano de hielo. | Q Q |  |  | ★1 |
| 4 | Foso con una columna de hielo en medio: 3 + 1 + 3 bloques. Si la derrites, queda el túnel de abajo, más largo. Al otro lado espera un cantor. | O |  |  | fragmento (FIRE) |
| 5 | Dos rutas. Abajo, túnel de derrape con un andante. Arriba, balcones con carámbanos; la vida está tras un bloque de hielo del techo. El primer sudario te sigue por cualquiera de las dos. | W N X |  |  | vida (FIRE) |
| 6 | Púas y tres pilares helados de 2 de ancho, a 3 bloques uno de otro. |  | N |  |  |
| 7 | Pasillo con dos cantores y una tumba. El aliento se pasa agachada, pero la mano no deja quedarse quieta. | O O Q |  |  | ★2 |
| 8 | Muro de hielo doble con un guardián detrás. Al derretirlo, se te echa encima. | E W | W | FIRE |  |
| 9 | Bajada larga que resbala, con un andante y un guardián delante y un sudario a la espalda. Foso de 2 al final; el Surge está justo antes. | W E X |  |  | Surge |
| 10 | Antesala con cápsula. La puerta del jefe es de hielo. |  |  | FIRE | ★3, cápsula |
| 11 | Arena de suelo helado, sin desniveles. |  |  |  |  |

**Señales de voz** (como las del nivel oculto): `g_fire` en la piedra gris, en los tramos 0, 8 y 10, a la altura de los ojos y antes del paso.

**Jefe: The Pale Sentinel.** Elemento: ICE. Débil a: FIRE. Vida: 48. Premio: la voz ICE. Entre ataques descansa 48 cuadros (24 furioso), y 8 más en EASY y NORMAL.

Arena de suelo helado: sin FIRE puesta, frenar cuesta.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Aliento bajo: una nube de 16 px de alto cruza el suelo | inspira 30 cuadros | saltarla; sobran 13 cuadros |
| Tres carámbanos | tres sombras en el suelo, 36 cuadros | salir de la sombra, 24 px como mucho |
| Derrape, copiado del de Aria | se agacha 30 cuadros | saltarlo; sobran 13 cuadros |

**Medidas del jefe.** El aliento, 16 px de alto y 48 de ancho; el derrape, 28 de alto y 32 de ancho. Los dos van a 3 px por cuadro. En el reposo patina a 0,75 px por cuadro hasta quedar entre 80 y 120 px de Aria, inclinándose; el bloque clavado lo para como una pared. Cada pico de las púas mide 16 × 32, dura 16 cuadros y quita 3.

**A media vida.** Caen cinco carámbanos y siempre dejan un hueco de 48 px. Uno se queda clavado como bloque de hielo: frena su derrape y sirve de escalón. Y gana las **Púas**, lo primero que hace y 2 de cada 8 turnos: levanta los brazos y tres veces, cada 40 cuadros, marca 30 cuadros el sitio donde está Aria, de donde sale un pico. Sin FIRE se esquivan andando tras cada marca, con 10 cuadros de margen o más aunque patine.

**Dibujos nuevos.** Suelo y bloque de hielo, carámbano, columnas con escarcha, tumbas y vidriera rota. Fondo casi negro para que el hielo resalte. Los seis enemigos gastan 38 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `01 21 31`; fondo 1 `0F 00 10`; fondo 2 `0C 1C 2C`; sprites 2 `0F 00 27`; sprites 3 `0F 2C 30`.

**Música.** Lenta (tempo 9), arpegios agudos como cristal. El bajo lleva las cuatro primeras notas del Dies irae.

### Nivel 4: The Howling Pass

Hecho en la fase 4. La imagen es el boceto de partida.

Números que el plan no daba: el dron cometa quita 3 y los demás enemigos 2. La polilla despierta a 96 px, el fuelle a 112 y la cabra a 80, y los tres descansan antes de repetir: 60, 45 y 30 cuadros. El cardo encendido arde 40 cuadros y, a la mitad, prende a los que tenga a 32 px. Del jefe, el cuerpo quita 4, y las plumas, la media luna y los tornados 3. Para picar sube a 4 px por cuadro y cae a 6; si un especial de ICE lo derriba, se queda clavado 80 cuadros en vez de 40.

![Boceto del nivel 4](docs/plan/nivel4.png)

La cripta sale a la ladera de la montaña. Aquí arriba, un centenar de molinos mueve los fuelles del órgano.

**Lo nuevo**

- **Ráfagas** de 1,25 px por cuadro. En contra, andando no se avanza y el salto se queda en 35 px en vez de 85; a favor llega a 135. Con ICE puesta no la mueven del suelo.
- **Ventiladores** de 3 px por cuadro, más rápidos que el derrape: no se pasa. Un toque de ICE para 5 segundos todos los de la pantalla.

**Enemigos**

![Los seis enemigos del nivel 4, cada uno con su letra](docs/plan/enemigos4.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `D` | Dron cometa | WIND | 2 | Un dron con alas de tela. El viento lo arrastra: a favor, su picado llega más lejos. |
| `N` | Polilla de ráfaga | WIND | 2 | Entra por donde sopla el viento, a la altura de Aria y ondulando. Se oye aletear 30 cuadros antes. Dos a la vez como mucho. |
| `O` | Fuelle | WIND | 4 | Se abre 30 cuadros y sopla 60: empuja hasta 64 px. Congelado es un escalón de 2 bloques. |
| `Q` | Veleta | WIND | 3 | Gira 30 cuadros antes de que cambie el viento, así que también avisa. Con el cambio dispara una pluma hacia ese lado, a la altura del pecho. |
| `X` | Cabra de hierro | ninguno | 4 | Rasca el suelo 30 cuadros y embiste 96 px. Contra una pared se queda aturdida un segundo, y se puede caer por un borde. |
| `Y` | Cardo rodante | WIND | 1 | Rueda con el viento y se para cuando el viento calla. FIRE lo prende, y el fuego pasa a los cardos que tenga cerca. |

**Medidas.** La pluma de la veleta va a la altura del pecho, a 2,5 px por cuadro. La cabra ocupa 16 px de alto y 24 de ancho y embiste a 3. El cardo, 16 × 16, rueda a 1,5.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | La cripta sale a la montaña. Cornisa segura con una ráfaga a favor que no hace daño. |  |  |  |  |
| 1 | Puente con viento en contra y un hueco de 4. Contra el viento es imposible: hay que parar el ventilador. |  |  | ICE |  |
| 2 | Dos islotes y dos drones cometa. | D D |  |  |  |
| 3 | Corriente de aire que sube a Aria 5 bloques, hasta los tejados. Arriba, la primera veleta. | Q |  |  | ★1 |
| 4 | Tejados de los molinos con dos fuelles. La vida está bajo una trampilla de madera. | O O | D |  | vida (FIRE) |
| 5 | Túnel de 14 bloques con un ventilador al fondo que te echa cardos encima. Con él en marcha no se avanza; parado, sobran 3 de los 5 segundos y los cardos no ruedan. | Y Y |  | ICE |  |
| 6 | Púas, viento cruzado y polillas de dos en dos. | N N | D |  |  |
| 7 | Prado cercado, con una cabra de hierro, un cardo y una veleta en lo alto. | X Y Q |  |  | ★2, Surge |
| 8 | Tres islotes a 5 bloques. El viento cambia de sentido cada 3 segundos: se espera y se salta a favor. Con uno de los cambios entra una polilla. | N | N |  |  |
| 9 | Puente estrecho con un fuelle, un dron y otra cabra, que se puede tirar abajo. | O D X |  |  | fragmento (ICE) |
| 10 | El viento se calma. Cápsula y puerta. |  |  |  | ★3, cápsula |
| 11 | Cumbre con dos plataformas a 3 bloques del suelo. |  |  |  |  |

**Señales de voz** (como las del nivel oculto): `g_ice` en la piedra gris, en los tramos 1 y 5, a la altura de los ojos y antes del paso.

**Jefe: The Jade Sentinel.** Elemento: WIND. Débil a: ICE. Vida: 48. Premio: la voz WIND.

Cumbre con dos plataformas a 3 bloques del suelo.

No se posa: entra bajando desde arriba y vuela en ochos por la parte alta (x de 24 a 200, y de 24 a 56, un ocho cada 256 cuadros), aleteando. Entre ataque y ataque sigue volando 56 cuadros (32 furiosa). Se le pega saltando, desde las plataformas o cuando se clava.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Picado | silba 30 cuadros y marca el sitio | apartarse. Se queda clavado 40 cuadros: es el momento de pegarle |
| Succión: aspira 90 cuadros a 0,75 px por cuadro y suelta seis plumas en abanico hacia abajo | va al centro y abre las alas 30 cuadros; las rayas de viento entran por los bordes | correr hacia fuera y meterse en un hueco del abanico. Con ICE puesta no la atrae |
| Media luna que cruza la arena y vuelve, al pecho y a ras de suelo por turnos | echa un ala atrás 24 cuadros, por arriba o por abajo, y la cuchilla parpadea en el borde por el que saldrá | agacharse con la alta, saltar la baja |

**Medidas del jefe.** Las plumas van a 2 px por cuadro y dejan huecos de 40 px lejos del centro. La media luna, 16 × 16, a 3 px por cuadro, sale del borde más lejano a Aria. La caja que recibe el golpe en el aire baja 8 px más que el dibujo, para llegarle desde el suelo. El robot sin fallos tarda unos 28 s en NORMAL.

**A media vida.** Dos tornados de 16 × 32, uno en cada borde, tras 30 cuadros de aviso en el suelo. Avanzan hacia el centro a 1 px por cuadro y se deshacen a 40 px uno de otro: se saltan, o se esperan en el medio o sobre una plataforma. Mientras, el jefe sigue volando y puede picar.

**Dibujos nuevos.** Molino con aspas, ventilador, puente de cuerda, tejas y trampilla de madera. Cielo violeta, con la tormenta del nivel 5 al fondo. Los seis enemigos gastan 32 de los 60 dibujos de sprite.

**Lo que comparten el mapa, los enemigos y el jefe.** Ya está hecho en `src/world4.asm`, `assets/level4.txt` y `assets/art/tiles4.txt`; nadie lo cambia por su cuenta.

- El viento que cambia de lado sopla donde haya un bloque de clase `gust_level`: 180 cuadros a la derecha y 180 a la izquierda. En los tramos 10 y 11 calla. `wind_dir` dice hacia dónde y `wind_left`, cuántos cuadros faltan para el cambio.
- `wind_at` dice qué viento hay en un punto, sea ráfaga, corriente o ventilador en marcha. Con él se mueven el cardo y el dron. Un cardo solo rueda si el aire por el que rueda es de viento.
- Las rayas del viento son sprites que pinta `bank_draw` mientras Aria está en un bloque de viento. Los adornos que caigan dentro de una zona de viento llevan su misma clase: con `air`, el viento se corta al pasar por delante.
- El fuelle mide 24 × 32 y ocupa dos bloques de alto. Empuja hacia donde mira, 1,25 px por cuadro como una ráfaga, y con ICE no mueve a quien pisa suelo. La viga del fragmento es de teja maciza y va siete bloques por encima del puente: con BREEZE desde el suelo se sube a cinco, y desde el fuelle congelado, a siete.
- La polilla no se ve donde está su letra: esa celda solo dice cuándo despierta.
- La arena tiene el suelo en la fila 11, dos plataformas en la fila 8 (columnas 4 a 6 y 9 a 11) y una pared en la columna 15. Su aire, de la fila 2 a la 10, es `gale`, un `gust_level` sin dibujo: el jefe deja `gust_dir` en calma y, cuando aspira, mueve a Aria sumando a `push`.

**Paletas.** Color de fondo `04`; fondo 0 `07 17 27`; fondo 1 `0F 00 10`; fondo 2 `0F 03 13`; sprites 2 `0F 00 27`; sprites 3 `0F 1A 3A`.

**Música.** Tempo 7, bajo al galope y melodía de notas largas, como un silbido.

### Nivel 5: The Storm Spires

Hecho en la fase 4. La imagen es el boceto de partida.

Números que el plan no daba: los enemigos quitan 2 al tocarlos, y el arco de la barrera, 3. El operario suelta la llave cuando tiene a Aria a 24 px y descansa 60 cuadros. El nubarrón y el búho la ven a 112 px. Con Aria por encima de la tormenta (py menor que 56), el nubarrón ni la sigue ni descarga: baja hasta y = 96. El búho descansa 60 cuadros después de llamar al rayo; el paraguas pasa 45 clavado en el suelo antes de volver a subir. Del jefe, el cuerpo quita 4, y las descargas, el rayo con el que aparece y la centella 3. El rayo al pecho va a 4 px por cuadro y los que caen del cielo duran 12 cuadros. No anda: se mueve de varilla en varilla.

![Boceto del nivel 5](docs/plan/nivel5.png)

En la cumbre hay torres de hierro que cazan rayos para mover el Motor. Se va de azotea en azotea, sin suelo debajo.

**Lo nuevo**

- **Vacíos de 7 y 8 bloques.** El salto no los cruza (0 de 40 intentos en la ROM) y el planeo de WIND sí (26 de 40 en el de 8).
- **Pararrayos**, con una chispa 30 cuadros antes de cada rayo.
- **Vagonetas** de cable que llevan a Aria.

**Enemigos**

![Los seis enemigos del nivel 5, cada uno con su letra](docs/plan/enemigos5.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Operario de cable | ninguno | 2 | Va colgado de un gancho, de un extremo a otro del cable. Levanta el brazo 24 cuadros y deja caer una llave inglesa. |
| `O` | Nubarrón | THUNDER | 3 | Sigue a Aria 48 px por encima. Se oscurece 30 cuadros, suelta un rayo y descansa 90. Se le acierta saltando, y la cuchilla de WIND lo deshace si le da a la ida y a la vuelta. |
| `Q` | Barrera de bobinas | THUNDER | 4 | Un arco entre dos bobinas: 60 cuadros encendido y 90 apagado, con chispas 20 antes. Rompiendo la de abajo se acaba. |
| `X` | Chispa errante | THUNDER | 2 | Da vueltas al borde de una cornisa a 1 px por cuadro. No persigue: se espera a que pase o se salta. |
| `Y` | Paraguas | ninguno | 2 | Baja despacio, meciéndose. Se cierra, 20 cuadros después cae en picado. El torbellino de WIND se lo lleva volando. |
| `Z` | Búho | THUNDER | 3 | Mira a un lado y a otro cada segundo. Si te ve, 30 cuadros después cae un rayo en el sitio donde te vio. |

**Medidas.** La llave inglesa mide 8 px de ancho y cae 64. La chispa, 16 × 16. El paraguas, 16 de ancho, y se lanza desde 48 px de altura. El rayo del búho, 16 de ancho.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Primera azotea. Hueco de 7 con un foso de 3 debajo: si fallas, vuelves a subir por donde viniste (la pared de enfrente mide 6: ni BREEZE la sube). Una línea de cristales dibuja el planeo. |  |  | WIND |  |
| 1 | El mismo hueco, ahora sobre el vacío. Al llegar baja el primer paraguas. | Y |  | WIND |  |
| 2 | Pararrayos: cae un rayo en cada varilla cada 90 cuadros, con chispa 30 antes. Una chispa errante da vueltas a una cornisa. | X | Y |  |  |
| 3 | Vagoneta de cable sobre un vacío de 12 bloques. Por el cable de al lado va un operario tirando llaves. | N |  |  | ★1 |
| 4 | Dos nubarrones sobre una azotea larga: aquí se aprende a disparar saltando. | O O | X |  |  |
| 5 | Dos rutas. Por dentro de la torre, un túnel que vigila un búho. Por fuera, planeo desde lo alto y una chispa en la cornisa; un ventilador guarda la vida. | Z X |  |  | vida (ICE) |
| 6 | Dos planeos seguidos, con un pináculo de 2 bloques en medio del vacío. |  |  | WIND | fragmento (WIND) |
| 7 | Dos barreras de bobinas que se encienden a destiempo, y un paraguas que baja entre ellas. | Q Q Y |  |  | ★2 |
| 8 | Vagoneta entre pararrayos, con un operario en el cable y un búho en la última torre. Hay que agacharse y saltar sin bajar. | N Z | O |  |  |
| 9 | Hueco de 8, el más ancho del juego. Al llegar, una barrera y un nubarrón guardan el Surge. | Q O |  | WIND | Surge |
| 10 | Antesala a cubierto, con cápsula. |  |  |  | ★3, cápsula |
| 11 | Azotea cerrada por barandillas, con tres varillas. |  |  |  |  |

**Señales de voz** (como las del nivel oculto): `g_wind` en gris, en los tramos 0, 1, 6 y 9, a la altura de los ojos y antes del paso.

**Jefe: The Amber Sentinel.** Elemento: THUNDER. Débil a: WIND. Vida: 48. Premio: la voz THUNDER.

Azotea cerrada por barandillas, dividida en cinco columnas de 48 px, con tres varillas. El jefe no anda. Entra con un rayo en la del centro y, tras cada ataque, se deshace en chispas 16 cuadros (ni da ni se le puede dar), brilla la punta de otra varilla 24 cuadros y cae en ella como un rayo, que quita 3 a quien esté debajo. Va a la más lejana a Aria, salvo una de cada tres veces, a la más cercana que no la tenga debajo. Se queda 24 cuadros de pie, que es cuando se le pega, y ataca desde allí.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Rayos en las columnas 1, 3 y 5, o en la 2 y la 4 | las columnas parpadean 36 cuadros | la segura está siempre al lado |
| Rayo al pecho | el brazo brilla 24 cuadros | agacharse |
| Suelo cargado durante 24 cuadros | zumba 48 cuadros | saltar: el salto dura 40 |

**Medidas del jefe.** El rayo de aparición dura 12 cuadros y, desde que cae hasta el siguiente daño de un ataque, pasan 48 o más. El robot sin fallos tarda unos 18 s en NORMAL.

**A media vida.** La Centella: levanta los brazos 30 cuadros y suelta una bola de 16 × 16 que rebota en el suelo, en las paredes y a 80 px de altura, a 1,5 px por cuadro en cada eje, durante 240 cuadros; un disparo no la rompe. Solo hay una, y mientras está no carga el suelo. Sin ella, el suelo carga dos descargas seguidas, con 22 cuadros entre una y otra, que se pasan con dos saltos.

**Dibujos nuevos.** Azoteas, chimeneas, varillas, bobinas, agujas lejanas, cable y vagoneta. Noche azul. Los seis enemigos gastan 42 de los 60 dibujos de sprite.

**Lo que comparten el mapa, los enemigos y el jefe.** Ya está hecho en `src/world5.asm`, `assets/level5.txt` y `assets/art/tiles5.txt`; nadie lo cambia por su cuenta.

- La vagoneta es la letra `M`: 32 px de ancho, 1 px por cuadro, y espera 45 cuadros en cada punta. Va por los bloques `cable` de su fila y su suelo queda en el borde de arriba de esa fila, a ras de la azotea. La `M` se pone de la segunda columna del cable en adelante, para que debajo le quede cable. El cable mide justo lo que el vacío.
- El operario (`N`) cuelga de otro cable: la letra va en la fila de debajo y él llega hasta donde llegue el `cable`. Ese cable va siete filas por encima del de la vagoneta: la llave cae unos 60 px hasta la cabeza de Aria.
- Un pararrayos es un bloque `rod_top` con los `rod` que quiera debajo, hasta algo sólido. Lo mueve el código del nivel: cada 90 cuadros cae un rayo de 16 px de ancho en cada `rod_top` que se vea, desde el cielo hasta el suelo de esa columna, con una chispa en la punta los 30 cuadros anteriores. Dura 12 cuadros. Dentro de la vista, dos como mucho.
- Todo rayo de este nivel quita 3 y es de THUNDER: el de la varilla, el del nubarrón, el del búho y los del jefe.
- La barrera (`Q`) ocupa cinco filas: la bobina de abajo en el suelo, tres de arco y la bobina de arriba, que cuelga de un bloque sólido en la sexta. No se salta por encima.
- La chispa (`X`) recorre el borde de una cornisa suelta: un rectángulo de bloques sólidos con aire por los cuatro lados. Empieza encima.
- La arena tiene el suelo en la fila 11, una pared en la columna 15 y las quince columnas que quedan en cinco grupos de tres. El suelo de los grupos impares va en la paleta `bg0`, como sus tres varillas, y el de los pares en `bg1`: así el jefe avisa haciendo parpadear una paleta, sin gastar sprites. En la arena no hay nada más de `bg1`; el fondo es `bg2`.

**Paletas.** Color de fondo `01`; fondo 0 `0F 00 10`; fondo 1 `07 17 27`; fondo 2 `0F 02 12`; sprites 2 `0F 00 27`; sprites 3 `0F 23 38`.

**Música.** Tempo 6, sincopada. El canal de ruido hace de trueno.

### Nivel 6: The Drowned Aqueduct

Hecho en la fase 5. La imagen es el boceto de partida.

Números que el plan no daba: los enemigos quitan 2 al tocarlos, la perla 2 y el ancla 3. El cangrejo se queda cerrado 48 cuadros. La almeja ve a Aria a 80 px, escupe 12 cuadros después de abrirse y descansa 60. La rana la ve a 96 px y descansa 24 entre salto y salto. El buzo la ve a 64 px, el ancla tarda 24 cuadros en ir y otros 24 en volver, y descansa 60. Del jefe, el cuerpo quita 4 y el arpón y las burbujas, 3. El arpón va a 4 px por cuadro; las burbujas salen cada 20 cuadros y duran 150. Entre ataque y ataque descansa 32 cuadros, y 24 con la furia.

![Boceto del nivel 6](docs/plan/nivel6.png)

La lluvia de la tormenta baja por el hueco de la última aguja y llena el acueducto. Esa agua mueve las ruedas del Motor y lo enfría.

**Lo nuevo**

- **Agua.** Dentro se salta más alto (76 px en vez de 52) y se cae despacio. No hay medidor de oxígeno: solo añadiría prisa.
- **Agua electrificada**, encendida 1 segundo de cada 3. Quita 2; con THUNDER, nada.
- **Conductores.** Un toque de THUNDER los enciende y abre la primera reja a su derecha.

**Enemigos**

![Los seis enemigos del nivel 6, cada uno con su letra](docs/plan/enemigos6.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Cangrejo de hierro | WATER | 3 | Mide un bloque de alto: se le dispara agachada. Se cierra si le das de frente, pero la chispa de THUNDER atraviesa el caparazón. |
| `O` | Anguila | WATER | 2 | Nada de lado a lado ondulando. Solo vive en el agua. |
| `Q` | Medusa | WATER | 2 | Sube y baja despacio: hay que medir el paso. |
| `X` | Almeja | WATER | 3 | Cerrada no recibe daño. Tiembla 24 cuadros, se abre un segundo y escupe una perla lenta: ese es el momento. |
| `Y` | Rana de cuerda | WATER | 3 | Dos saltos cortos y uno largo. Croa 20 cuadros antes del largo, que se pasa por debajo derrapando. |
| `Z` | Buzo | ninguno | 4 | Camina por el fondo. Levanta el ancla 30 cuadros y la lanza a 48 px; el ancla vuelve. |

**Medidas.** La perla va a la altura del pecho, a 1 px por cuadro. El salto largo de la rana dura 20 cuadros o más por encima de Aria derrapando. El ancla sale a la altura del pecho, a 2 px por cuadro.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Bajada por el hueco de la última aguja. Agua por los tobillos, un conductor y una compuerta, nada más. |  |  | THUNDER |  |
| 1 | Primera balsa. Dentro del agua se salta 4 bloques; los cristales están arriba. |  |  |  | fragmento (THUNDER) |
| 2 | Canal largo con dos anguilas. | O O |  |  |  |
| 3 | Conductor al otro lado de una reja: el disparo pasa, Aria no. Lo vigila una rana de cuerda. | Y |  | THUNDER | ★1 |
| 4 | Túnel inundado con tres medusas que suben y bajan a destiempo. | Q Q Q | O |  |  |
| 5 | Dos rutas. Por la superficie, de islote en islote con una rana; por el fondo, más corta, una almeja y una anguila. A la vida se llega planeando desde la compuerta alta o, desde los muelles, con BREEZE. | Y X O |  |  | vida |
| 6 | Un cable roto electrifica el agua 1 de cada 3 segundos. Hay bloques secos donde esperar. |  | O |  |  |
| 7 | Dos cangrejos de hierro: el caparazón es bajo, así que se dispara agachada o con THUNDER. | N N | Y |  | ★2, Surge |
| 8 | Tres compuertas seguidas. Cada conductor abre la siguiente y suelta un enemigo: una rana, un cangrejo y el primer buzo. | Y N Z |  | THUNDER |  |
| 9 | Corriente que empuja hacia atrás, con una medusa, una almeja y un buzo esperando al final con el ancla. | Q X Z |  |  |  |
| 10 | Antesala seca con cápsula. |  |  |  | ★3, cápsula |
| 11 | Arena medio inundada, con dos plataformas secas. |  |  |  |  |

**Señales de voz** (como las del nivel oculto): `g_bolt` en amarillo, en los tramos 0, 3 y 8, a la altura de los ojos y antes del paso.

**Jefe: The Azure Sentinel.** Elemento: WATER. Débil a: THUNDER. Vida: 48. Premio: la voz WATER.

Arena medio inundada, con dos plataformas secas.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Arpón a la altura de Aria | apunta 30 cuadros | saltar o hundirse |
| Cuatro burbujas que suben despacio | se hinchan 24 cuadros | reventarlas con un toque |
| Embestida bajo el agua | burbujas 30 cuadros | subir a una plataforma |

**El reposo.** Nada de lado a lado a 1 px por cuadro, asomando solo la cabeza: se le pega igual, pero solo la cabeza hace daño al tocarla. Una de cada dos veces salta al muelle que Aria tiene más lejos, espera allí de pie y vuelve al agua para atacar.

**Medidas del jefe.** Cada géiser, 16 px de ancho y 96 de alto, desde el suelo, muelles incluidos; dura 30 cuadros y quita 3.

**A media vida.** Una corriente empuja medio píxel por cuadro y cambia de lado con cada ataque. Y gana los **Géiseres**, lo primero que hace y 2 de cada 8 turnos: hunde los brazos, salen burbujas 36 cuadros donde está Aria y a 72 px, hacia el lado con más arena, y suben dos columnas de agua. Se sale de la burbuja andando, con 9 cuadros de margen o más.

**Dibujos nuevos.** Arcos de piedra verdosa, superficie y fondo del agua, conductor, reja y cable roto. Los seis enemigos gastan 42 de los 60 dibujos de sprite.

**Lo que comparten el mapa, los enemigos y el jefe.** Ya está hecho en `src/world6.asm`, `assets/level6.txt` y `assets/art/tiles6.txt`; nadie lo cambia por su cuenta.

- Cada conductor abre la primera reja que tenga a su derecha, y solo esa. Una reja que se abre bajo el agua deja agua.
- El agua que se electrifica es la de clase `live`, y solo está en el tramo 6. El medio segundo antes parpadea y mientras pica se aclara: es un color de `bg2` que cambia `bank_tick`, solo con la cámara entre las columnas 84 y 110, porque fuera de ahí teñiría el resto del agua. La punta del cable que echa chispas está fija en la columna 104 (`CABLE_X`).
- La arena tiene el suelo en la fila 11, agua en la 9 y la 10, dos muelles a ras del agua en la fila 9 (columnas 4 a 6 y 9 a 11), que se atraviesan desde abajo, y una pared en la columna 15. La corriente de la furia solo arrastra a quien está dentro del agua.

**Paletas.** Color de fondo `0F`; fondo 0 `08 18 28`; fondo 1 `0F 00 10`; fondo 2 `0C 1C 2C`; sprites 2 `0F 00 27`; sprites 3 `0F 12 31`.

**Música.** Tranquila (tempo 8) y con eco: el segundo pulso repite al primero dos pasos después.

### Nivel 7: The Ember Foundry

Hecho en la fase 5. La imagen es el boceto de partida. Cambié una cosa: las prensas golpean cada 2,4 segundos y no cada 2. Van por turnos de 48 cuadros, que es lo que Aria tarda en ir de una a la siguiente, y así ninguna sube mientras otra cae. A la vez se verían partidas.

Números que el plan no daba: los enemigos quitan 2 al tocarlos, el escupitajo de la salamandra 2, la colada del cucharón 3 y la caldera al reventar 4. La brasa pasa 26 cuadros escondida, 24 avisando y 40 en el aire, y las de columna impar van medio ciclo por detrás. El cucharón suelta tres goterones, uno cada 8 cuadros, y descansa 50. La salamandra escupe si tiene a Aria a 16 px o menos y descansa 60. El molde no suelta otro andante si hay dos vivos. Del jefe, el cuerpo quita 4, la onda y la escoria 3 y la prensa 8. Descansa 48 cuadros entre ataques, y 24 con la furia; mientras, anda para quedarse entre 88 y 120 px de Aria.

![Boceto del nivel 7](docs/plan/nivel7.png)

El agua llega hecha vapor. Aquí termina el calor robado en la cripta: con él se funden los cuerpos de hierro en los que andan los muertos.

**Lo nuevo**

- **Lava.** Caer en ella es caer al vacío. Cada gota de WATER deja una roca de un bloque, que dura hasta que mueres.
- **Suelo al rojo.** Quita 2; con WATER, nada.
- **Cintas** que arrastran 1 px por cuadro.

**Enemigos**

![Los seis enemigos del nivel 7, cada uno con su letra](docs/plan/enemigos7.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `W` | Andante de escoria | FIRE | 3 | Al morir deja una llama 40 cuadros, salvo que lo venzas con WATER. |
| `N` | Brasa | FIRE | 1 | Salta 48 px fuera de la lava cada 90 cuadros. Una burbuja avisa 24 antes. |
| `O` | Prensa | ninguno | no se rompe | Golpea cada 2,4 segundos y tiembla 24 cuadros antes. Quita 8. |
| `Q` | Cucharón | ninguno | 4 | Corre por un raíl del techo. Se inclina 30 cuadros y vuelca: el suelo queda al rojo un segundo. |
| `X` | Caldera | FIRE | 5 | Anda despacio. Al tercer golpe silba un segundo y revienta en un radio de 40 px. Con WATER se apaga y no revienta. |
| `Y` | Salamandra | FIRE | 2 | Trepa por paredes y techos. Abre la boca 24 cuadros y escupe hacia abajo. |

**Medidas.** La colada del cucharón mide 16 px de ancho y cae 64. El escupitajo de la salamandra, 8 de ancho, y cae 48.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | El agua llega hecha vapor. Lava de 9 bloques con techo bajo: ni el salto ni el planeo llegan. Tres gotas, tres rocas. |  |  | WATER |  |
| 1 | Tres saltos sobre la lava, con brasas que salen entre las plataformas. | N N |  |  |  |
| 2 | Dos cintas, una a favor y otra en contra, con dos andantes de escoria. | W W |  |  |  |
| 3 | Tres prensas con ritmo fijo. Se pasan corriendo o derrapando. | O O O |  |  | ★1 |
| 4 | Franjas de suelo al rojo de 4 bloques. Una salamandra escupe desde el techo sobre las partes frías. | Y | W |  |  |
| 5 | Dos rutas. Abajo, cinta con prensa; arriba, pasarela bajo el raíl de un cucharón. La vida está tras una reja con su conductor. | O Q | W |  | vida (THUNDER) |
| 6 | Lava de 9 bloques con techo bajo, y brasas saltando mientras haces las rocas. | N N |  | WATER | fragmento (WATER) |
| 7 | Cadena de moldes: suelta un andante cada 3 segundos hasta que apagas el quemador. Al lado, la primera caldera. | W W X |  | WATER | ★2 |
| 8 | Cinta en contra sobre lava, con una prensa y un cucharón. | O Q | N |  |  |
| 9 | Una cinta te acerca una caldera y un andante mientras una salamandra baja por la pared. Surge al final. | X W Y |  |  | Surge |
| 10 | Antesala con cápsula. |  |  |  | ★3, cápsula |
| 11 | La forja: una prensa cuelga sobre el centro. |  |  |  |  |

**Carteles de voz.** La gota, antes de cada paso que pide WATER (tramos 0, 6 y 7).

**Jefe: The Smith.** Elemento: FIRE. Débil a: WATER. Vida: 48. Premio: dos celdas de vida más (de 16 a 20 puntos).

La forja, con una prensa colgada sobre el centro.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Martillazo con ondas a los dos lados | levanta el martillo 36 cuadros | saltar la onda; sobran 22 cuadros |
| Tres bolas de escoria que dejan brasas 2 segundos | las saca del horno 30 cuadros | moverse entre ellas; WATER las apaga |
| Prensa | sombra en el suelo, 40 cuadros | salir de la sombra; sobran 20 cuadros |

**Medidas del jefe.** La onda, 16 × 16, a 2,5 px por cuadro. La sombra de la prensa, 32 px. El tercio que se pone al rojo, 75. El goterón de la lluvia, 16 × 16, a 4 px por cuadro; quita 3.

**A media vida.** Los dos tercios laterales del suelo se ponen al rojo por turnos, con 48 cuadros de aviso. Cruzar uno cuesta 35. Y gana la **Lluvia de metal**, lo primero que hace y 2 de cada 8 turnos: golpea el suelo y caen dos tandas de cuatro goterones, cada una con su sombra 40 cuadros antes y 48 cuadros entre una y otra. Siempre queda un hueco de 48 px junto a Aria, que no repite el sitio anterior y siempre pisa alguna columna del centro; una gota va a por ella. Se anda al hueco con 9 cuadros de margen o más.

**Dibujos nuevos.** Crisoles, tuberías con vapor, cintas, prensa, lava animada y moldes con forma de guardián. Los seis enemigos gastan 46 de los 60 dibujos de sprite.

**Lo que comparten el mapa, los enemigos y el jefe.** Ya está hecho en `src/world7.asm`, `assets/level7.txt` y `assets/art/tiles7.txt`; nadie lo cambia por su cuenta.

- La prensa no usa sprites: son bloques. La cabeza ocupa dos por dos y debajo lleva su guía hasta el suelo; la letra `O` va abajo del todo, en la columna izquierda, y el código busca desde ahí el techo y el suelo. El turno sale de la columna: prensas seguidas van separadas cuatro bloques.
- El cucharón va de punta a punta de su fila de bloques `rail`. Donde vuelca, el suelo pasa a `hot` 60 cuadros.
- Los moldes, el quemador y su ritmo están fijos en `src/world7.asm` (`MOLD_COL` y `BURNER`, en el tramo 7). Un andante cada 180 cuadros, con chispas los 32 últimos.
- La lava, los hornos y las llamas ondean porque `bank_tick` cambia un color de `bg0` cada 16 cuadros.
- La arena tiene el suelo en la fila 11 y una pared en la columna 15. Las columnas 0 a 4 y 10 a 14 del suelo son de rejilla, que es lo que se pone al rojo. La prensa baja por las columnas 7 y 8.

**Paletas.** Color de fondo `0F`; fondo 0 `06 16 27`; fondo 1 `0F 00 10`; fondo 2 `05 06 17`; sprites 2 `0F 00 27`; sprites 3 `0F 16 27`.

**Música.** Pesada (tempo 7). El ruido da un martillazo en el primer y el tercer tiempo.

### Nivel 8: The Clockwork Gallery

![Boceto del nivel 8](docs/plan/nivel8.png)

El montacargas de la fundición sube a la maquinaria que marca el compás del Motor.

**Lo nuevo**

- **Todo va al compás de la música**: 96 cuadros por compás, 1,6 segundos. Engranajes que llevan a Aria, agujas de reloj y péndulos.
- **Dos voces en la misma sala.** Es la primera vez que se usan las cinco en un mismo nivel.

**Enemigos**

![Los seis enemigos del nivel 8, cada uno con su letra](docs/plan/enemigos8.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Rueda dentada | ninguno | 3 | Rueda a 1,5 px por cuadro, rebota en las paredes y sube escalones de 1. |
| `O` | Soldado de cuerda | ICE o WATER | 3 | Avanza a tirones. El color del escudo dice su elemento, y el toque de la voz que lo vence se lo rompe. |
| `Q` | Cuco | ninguno | 2 | Sale de su casilla cada cuatro compases, después de asomarse 30 cuadros, y vuelve a entrar. |
| `X` | Caja de sorpresas | ninguno | 3 | Parece un bloque, y se puede pisar. La tapa tiembla 30 cuadros y la cabeza salta 48 px, siempre a compás. Cerrada no recibe daño. |
| `Y` | Ratón de cuerda | ninguno | 1 | Tan bajo que hay que agacharse para darle. Corre 3 segundos y se para 1 a darse cuerda. |
| `Z` | Bailarina | ninguno | 3 | Mientras gira devuelve los disparos. Cada dos compases se para 40 cuadros. |

**Medidas.** La rueda dentada, 16 × 16. La cabeza de la caja, 16 px de ancho. El ratón, 12 de alto y 16 de ancho, a 2,5 px por cuadro. A la bailarina parada le caben tres toques.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | El montacargas de la fundición sube hasta la maquinaria. Primer engranaje que lleva a Aria, sin peligro debajo. |  |  |  |  |
| 1 | Barricada de madera y, detrás, un hueco de 7: FIRE y luego WIND. De las tablas sale corriendo un ratón de cuerda. | Y |  | FIRE, WIND |  |
| 2 | Tres engranajes plataforma al compás de la música y dos ruedas dentadas sueltas. | N N |  |  |  |
| 3 | Ventilador y conductor: ICE para las aspas y THUNDER abre la reja antes de que vuelvan a girar. |  | N | ICE, THUNDER | ★1 |
| 4 | Soldados de cuerda con escudo de hielo o de agua. La voz que lo vence lo rompe de un golpe. | O O |  |  |  |
| 5 | Dos rutas, una rueda dentada y el primer cuco. La vida está detrás de una llama, en el hueco del péndulo. | Q N | Y |  | vida (WATER) |
| 6 | Lava de 9 bloques con techo bajo y un ventilador que te echa de las rocas: WATER e ICE. Al otro lado hay un bloque con una estrella, que no es un bloque. | X |  | WATER, ICE | Surge |
| 7 | Esfera de reloj: las agujas son plataformas que avanzan en cuatro pasos. En el centro gira una bailarina. | Z | Q |  | ★2, fragmento (sin voz) |
| 8 | Cuarto de los juguetes, sobre una cinta: dos cajas de sorpresas, un ratón y un cuco. | X X Y Q |  |  |  |
| 9 | Reja a la vista al otro lado de un hueco de 7: THUNDER la abre desde aquí y WIND cruza. Al llegar, una bailarina y un soldado esperan. | Z O |  | THUNDER, WIND |  |
| 10 | Antesala con cápsula. El tictac se acelera. |  |  |  | ★3, cápsula |
| 11 | Arena llana; el péndulo la barre por encima del suelo. |  |  |  |  |

**Carteles de voz.** Los ocho, pequeños: el dibujo de la voz, repetido, en una placa negra (tramos 1, 3, 6 y 9). Para que cupieran se quitaron `pipe` y `belt_r`, que no salían en el mapa.

**Jefe: The Metronome.** Elemento: cambia cada 4 compases. Débil a: la voz que vence al elemento de turno. Vida: 64 (con 48 ganaba quien se quedaba quieto disparando). Premio: el disparo se carga en 40 cuadros en vez de 60.

Arena llana. El color del jefe dice su elemento y una campana avisa 48 cuadros antes del cambio.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Péndulo que barre a 20 px del suelo | su sombra pasa un compás antes | agacharse: Aria mide 14 px agachada |
| Dos ruedas dentadas que rebotan | giran 30 cuadros en el sitio | saltarlas; sobran 15 cuadros |
| Campanada con ondas a los dos lados | levanta el mazo 36 cuadros | saltar la onda; sobran 22 cuadros |

**Medidas del jefe.** Las ondas de la campanada, 16 × 16, a 2,5 px por cuadro. Las ruedas, 16 × 16, a 1,5.

**A media vida.** El compás baja de 96 a 80 cuadros, música incluida, y las agujas del fondo barren la arena: hay que cambiar de lado a cada compás.

**Desde la fase 6.** El camino que se bifurca es el del tramo 5. Bote en el 6, entre los engranajes altos (LEAP). Corazón y cristales en el 9, sobre el hueco (WING). La lámina de su cara para el tablero.

**Dibujos nuevos.** Engranajes de tres tamaños, esfera de reloj, barricadas y péndulo. Es el nivel más justo de espacio: el boceto usa 203 de los 256 dibujos de fondo. Los seis enemigos gastan 44 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `07 17 28`; fondo 1 `08 00 10`; fondo 2 `08 07 18`; sprites 2 `0F 00 27`; sprites 3 `0F 12 31`. El jefe usa `sprites 3`, que toma el color de su elemento.

**Música.** Tempo 6 con tictac continuo. Las plataformas siguen esta música, así que se escribe antes que el nivel.

#### Hecho en la fase 7

- **El reloj** es del motor: `mus_beat`, `mus_bar` y `mus_frame` salen del contador de la música. Se para con el menú y los efectos no lo mueven. Furioso el jefe, el compás pasa a 80 cuadros él solo.
- **El mapa** tiene pared de planchas, columnas, vigas, cadenas y esferas octogonales de 3 × 3, 5 × 5 y 9 bloques (la del tramo 7). El suelo sube y baja en los tramos 0, 1, 2, 4 y 10. El 5 se bifurca: por la viga se va a la vida y por la zanja se sigue. Hay engranajes que suben en los tramos 2, 4 y 8. Los relojitos colgados del tramo 8 son fondo: se pisa lo gris claro con borde.
- Gasta 254 de los 256 dibujos de fondo, 55 de las 60 celdas de enemigos y los 64 objetos: **no cabe nada más sin quitar algo**.
- **El parpadeo** quedó en un 20 % de cuadros con más de 8 sprites en una línea (tope 22 %); al montar el nivel era el 29 %.

**Números que el plan no daba**

| Qué | Cuánto |
|---|---|
| Daño de los enemigos al tocarlos | 2 los seis (la caja, solo su cabeza) |
| Rueda | salta 21 px; baja escalones de un bloque y da la vuelta ante más |
| Soldado | anda 12 cuadros de cada medio compás; el escudo para de frente todo menos la voz que lo vence (FIRE el de hielo, THUNDER el de agua) |
| Cuco | se le oye a menos de 160 px; asoma 30 cuadros y sale 48 px a 2 px por cuadro |
| Caja de sorpresas | tiembla desde el cuadro 162 de cada dos compases; la cabeza sube en 6 cuadros y aguanta hasta el 48; las de columna impar, un compás después |
| Ratón | arranca a menos de 112 px, tras 30 cuadros; corre 180 y se para 60 |
| Engranajes | 64 px de lado o 32 hacia arriba, quietos 16 cuadros en cada punta |
| Agujas del tramo 7 | un cuarto de vuelta en el último tercio de cada compás, a 48 px del eje |
| Jefe: reposo | 30 cuadros (24 furioso) y luego hasta que empieza el compás |
| Jefe: elemento | FIRE, ICE, WIND, THUNDER, WATER; la campana, 48 cuadros antes |
| Jefe: daño | cuerpo 4, péndulo 5, ruedas y ondas 4, agujas 6 |
| Jefe: péndulo y sombra | 3 px por cuadro |
| Jefe: agujas | 4 compases seguidos; golpean del cuadro 40 al 52; la primera mitad es la de Aria |

**Lo que comparten el mapa, los enemigos y el jefe**

- El reloj de la música: plataformas, cuco, cajas, bailarina y jefe salen de él, así que van juntos.
- Las `M` se numeran por columna: `path_kind`, `path_phase` y `path_dx`, en `src/world8.asm`, van en ese orden. Añadir o mover una obliga a tocar las tablas y `tests/world8.py`.
- El elemento del escudo sale de la columna del soldado: en el tramo 4 tiene que haber uno en columna par y otro en impar.
- La esfera de la arena (`dial_l`, `num_l`, `dial_r`, `num_r`) la enciende el jefe cambiando las paletas `bg0` y `bg2`.
- `foe_reflect`, en `src/foelib.asm`, sirve también para el espejo del nivel 9.

### Nivel 9: The Crimson Keep

![Boceto del nivel 9](docs/plan/nivel9.png)

El castillo que se ve al fondo desde la pantalla de título y desde el nivel 1. En cada sala duerme una de las cinco cantoras, en una urna de cristal.

**Lo nuevo**

- **La campana.** Toca cada 5 segundos, y los guardias y las gárgolas cambian de elemento y de color en el orden de la rueda.
- **Cinco salas, una por voz.**

**Enemigos**

![Los seis enemigos del nivel 9, cada uno con su letra](docs/plan/enemigos9.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `E` | Guardia real | cambia | 3 | Un guardián con escudo. Su color es su elemento. |
| `D` | Gárgola | cambia | 2 | Espera quieta como una estatua hasta que pasas por debajo, y entonces se tira. |
| `N` | Candelabro | ninguno | 1 | Tiembla y cae, como los carámbanos. |
| `O` | Cantor de palacio | ninguno | 3 | No ataca. Mientras canta, los demás no reciben daño: hay que vencerlo primero. |
| `Q` | Armadura | cambia | 4 | Parece un adorno del pasillo. Cuando ya has pasado cruje 30 cuadros y te lanza la alabarda por la espalda, a la altura del pecho. |
| `X` | Espejo | ninguno | 1 | No ataca, pero te devuelve los toques. Su único punto de vida solo lo quita un especial de cualquier voz. Prepara el combate contra Echo. |

**Medidas.** La alabarda va a la altura del pecho, a 2,5 px por cuadro.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Puente levadizo y patio. Dos guardias reales: cuando toca la campana, todos cambian de color. | E E |  |  |  |
| 1 | Sala del fuego: barricadas y dos candelabros que caen. Al fondo, en su urna, duerme la primera cantora. | N N | E | FIRE |  |
| 2 | Sala del hielo: dos ventiladores enfrentados, un guardia y la primera gárgola. | E D |  | ICE |  |
| 3 | Sala del viento: galería rota con un hueco de 7. La baliza está al llegar. |  |  | WIND | ★1 |
| 4 | Un cantor de palacio y dos guardias. Mientras canta, los demás no reciben daño. | O E E |  |  |  |
| 5 | Dos rutas: el salón, con una fila de armaduras y una que no es de adorno, o las vigas, con dos gárgolas. Un ventilador guarda la vida. | Q D D |  |  | vida (ICE) |
| 6 | Sala del trueno: tres conductores en el orden que marcan las vidrieras. El último está detrás del primer espejo. | X | E | THUNDER |  |
| 7 | Sala del agua: lava de 9 bloques con techo bajo y dos gárgolas. | D D |  | WATER | ★2 |
| 8 | Gran salón: un cantor, un guardia, una armadura que dejas atrás y un espejo. | O E Q X |  |  | fragmento (sin voz) |
| 9 | Escalera de honor con dos candelabros y un guardia. Surge arriba. | N N E | D |  | Surge |
| 10 | Las cinco urnas, juntas, y un sexto hueco vacío. Cápsula. |  |  |  | ★3, cápsula |
| 11 | Salón del trono, llano: un duelo entre iguales. |  |  |  |  |

**Carteles de voz.** Pequeños, uno por sala (tramos 1, 2, 3, 6 y 7), pintados con el color de la voz de la sala: cambian con la pared al acercarse.

**Jefe: Echo.** Elemento: cambia para vencer a tu voz. Débil a: la voz que vence a la suya. Vida: 80 en NORMAL, 60 en EASY y 128 en HARD. En EASY y NORMAL descansa además 24 cuadros más entre ataques (no entre los dos que encadena furiosa). Premio: su propia voz, que en el último combate hace sonar las cinco a la vez.

Salón del trono, llano. Echo es el Centinela Carmesí del nivel 1, reconstruido. Estaba hecho para guardar la voz de Aria y la oyó durante aquel combate: por eso la copia. Cada 5 segundos canta la voz que vence a la tuya, con 40 cuadros de aviso, y entonces te toca cambiar a ti. Contra CRIMSON se queda sin elemento.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Dispara al pecho | levanta el brazo 24 cuadros | agacharse |
| Derrapa | se agacha 24 cuadros | saltarla; sobran 13 cuadros |
| Disparo cargado | brilla 45 cuadros | saltarlo |

**Medidas del jefe.** El derrape es el del nivel 3: 28 px de alto y 32 de ancho, a 3 px por cuadro.

**A media vida.** Usa el especial de la voz que esté cantando: embestida, escarcha, torbellino, rayos u ola.

**Desde la fase 6.** El camino que se bifurca es el del tramo 5. Bote en el 3, en la galería rota (BREEZE). Corazón y cristales en el 7, sobre la lava (WING). La lámina de su cara para el tablero.

**Dibujos nuevos.** Tapices, vidrieras, urnas, lámparas, alfombra y campana. Los seis enemigos gastan 46 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `05 16 26`; fondo 1 `0F 00 10`; fondo 2 `06 15 27`; sprites 2 `0F 00 27`; sprites 3 `0F 16 27`. `sprites 3` cambia con cada campanada.

**Música.** El tema del título, más lento y con sonido de órgano (tempo 9): Aria vuelve a casa.

#### Hecho en la fase 7

- **El mapa** va vestido: sillería, columnas, lámparas, galerías, barandas, escalera de honor y saeteras. Lo gris y la madera se pisan; el adorno va en rojo oscuro, hundido en el muro.
- En los tramos 4 y 8 el cantor va en la galería alta y un guardia en una baja: con los cuatro en el suelo parpadeaba.
- Lleva 21 cristales. Gasta 251 de los 256 dibujos de fondo y 55 de los 64 objetos.
- **Echo** salta tus disparos también en el respiro y al disparar, ataca antes a quien se queda lejos y, furiosa, encadena dos ataques. Con 48 de vida el combate duraba 11 segundos y el robot torpe ganaba siempre; ahora gana 1 de 20.
- En `tests/nivel.py`, `route` busca en el 9 solo con las voces que el nivel pide: con todas no salía del tramo 6.

**Números que el plan no daba**

| Qué | Cuánto |
|---|---|
| Guardia real | anda a 3/8 de px por cuadro con escudo y 3/4 sin él; tarda 30 cuadros en girarse |
| Gárgola | despierta a menos de 40 px; 24 cuadros de aviso, cae a 3 px por cuadro, espera 30 y vuelve |
| Candelabro | a menos de 40 px; tiembla 24 cuadros |
| Cantor | canta 180 cuadros y toma aire 60 |
| Armadura | despierta con Aria de 24 a 112 px por detrás; sin alabarda 150 cuadros y 60 de descanso |
| Daño | guardia y gárgola 3; candelabro, cantor y alabarda 2 |
| Campana | cada 300 cuadros, con 30 de aviso |
| Conductores | a destiempo, se apagan a los 40 cuadros |
| Jefe: daño | 4 el cuerpo y todos los ataques |
| Jefe: reposo | 36 cuadros; furiosa, 24 y luego 2; en HARD, 8 más en los dos primeros (el siguiente ataque va pegado) |
| Jefe: saltar disparos | los que vienen a menos de 72 px |
| Jefe: quien se queda lejos | a más de 120 px, la cuenta hasta el ataque va al doble |
| Jefe: canto | cada 300 cuadros, con 40 de aviso |

**Lo que comparten el mapa, los enemigos y el jefe**

- La campana (`bell_elem`, en `src/world9.asm`) pone el elemento de `E`, `D` y `Q` cada cuadro; al reaparecer vuelve a FIRE.
- Los conductores y la reja se buscan por columna (`order`, `GRATE_COL`): mover el tramo 6 obliga a tocarlas y `tests/world9.py`.
- Debajo de un objeto queda el bloque de aire de su izquierda (cielo si es sólido o si es la columna 0): a su izquierda, muro liso.
- Las paletas de las salas van por columna de la cámara (`room_from`).
- El espejo usa `foe_reflect`, de `src/foelib.asm`.

### Nivel 10: The Requiem Engine

![Boceto del nivel 10](docs/plan/nivel10.png)

Detrás del trono está el órgano. Todo lo robado en los niveles anteriores termina aquí.

**Cambia con el nivel oculto.** Aquí se combate al Maestro y a los cinco tubos: son sus dos fases. The Heart, la tercera, pasa a ser el jefe de la cuarta etapa, con vida 48 y tres fases. Al caer los tubos no llega el final: el órgano se abre y aparece el mapa. Bote en el tramo 4 (BREEZE), y corazón y cristales en el 6 (WING).

**Lo nuevo**

- No hay nada que aprender: es todo lo aprendido, junto.
- **Cada baliza calla un canal de la música.** Al llegar al jefe solo queda el bajo.

**Enemigos**

![Los seis enemigos del nivel 10, cada uno con su letra](docs/plan/enemigos10.png)

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `E` | Guardia real | ninguno | 3 | Aquí no hay campana: no cambia. |
| `N` | Nota | FIRE o WIND | 1 | Recorre una de las cinco líneas del pentagrama a 1,5 px por cuadro. Cada cuatro compases todas cambian a la vez de FIRE (naranjas) a WIND (verdes) o al revés. |
| `O` | Tubo | ninguno | no se rompe | Sopla al compás y sube a Aria. |
| `Q` | Fuelle | ninguno | 4 | El de los molinos, ya conectado al órgano: sopla a compás. |
| `X` | Batuta | ninguno | 3 | Flota marcando el compás. En el cuarto tiempo te señala 30 cuadros y lanza una esquirla recta. |
| `Y` | Corista | ninguno | 2 | Toman aire 30 cuadros y cantan juntos. Con tres, la onda cruza la pantalla a la altura del pecho; con dos llega a 96 px y con uno, a 48. |

**Medidas.** La esquirla de la batuta y la onda de los coristas van a la altura del pecho, a 2,5 px por cuadro.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Dentro del órgano. La música suena con sus cuatro canales; un tubo de aire sube a Aria. |  |  |  |  |
| 1 | Teclado: cada tecla se hunde al pisarla y suelta una nota por un pentagrama. | N N |  |  |  |
| 2 | Las cinco líneas del pentagrama son plataformas. Notas de fuego y de viento. | N N N |  |  |  |
| 3 | Calla el primer canal del Motor. Dos tubos que soplan al compás. | O O | N |  | ★1 |
| 4 | Tubos que suben y bajan; entre ellos, un guardia. | O E |  |  |  |
| 5 | Dos rutas entre los fuelles del órgano, con una nota suelta. La vida pide encender un conductor. | Q Q N | E |  | vida (THUNDER) |
| 6 | Hueco de 8 sobre el fuelle mayor. Al otro lado marca el compás la primera batuta. | X | N | WIND | Surge |
| 7 | Calla el segundo canal. Lava de la caldera, 9 bloques con techo bajo, y un fuelle que empuja fuera de las rocas. | Q |  | WATER | ★2 |
| 8 | Dos rejas con sus conductores. Tras la primera cantan tres coristas; tras la segunda hay un guardia. | Y Y Y E |  | THUNDER |  |
| 9 | Último pentagrama, con una nota, una batuta y dos coristas. Ya solo suenan la melodía y el bajo. | N X Y Y |  |  |  |
| 10 | Calla el tercer canal y queda el bajo. Dos cápsulas. |  |  |  | ★3, 2 cápsulas |
| 11 | El teclado mayor. El Maestro dirige desde el balcón, con cinco tubos detrás. |  |  |  |  |

**Carteles de voz.** WIND antes del hueco sobre el fuelle (al final del tramo 5), WATER antes de la lava (tramo 6) y THUNDER antes de la primera reja (tramo 8).

**Jefe: The Maestro y The Requiem Engine.** Elemento: cambia. Débil a: según la fase. Vida: 48 + 5 × 8. Premio: abre el nivel oculto. Sus balas quitan 4.

**Hecho** (`src/boss10.asm`, `tests/boss10.py`). El teclado mayor, con un balcón en la fila 4 (columnas 6 a 9) y cinco tubos detrás, con la boca en las filas 8 y 9. Son dos fases, cada una con su vida y su barra; The Heart, la tercera, espera en la cuarta etapa.

**The Maestro** (48, en EASY 36; sin elemento). Dirige desde el balcón, al compás. Pentagrama, golpe de batuta y baja; golpe de batuta, pentagrama y baja. Para bajar se funde (16 cuadros), brilla donde va a aparecer (24), a más de 64 px de Aria, y se queda 90 dirigiendo; cuando le quedan 60 señala 24 cuadros y lanza otra esquirla. En el balcón descansa 48 cuadros entre ataques (64 en EASY y NORMAL), y tras la tercera nota solo espera 40: encadena sin que las notas hayan salido.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| **Pentagrama.** Tres de las cinco líneas (y = 72, 96, 120, 144, 160), una nota por línea a 2 px por cuadro, cada 24, desde el borde más lejano | las líneas brillan 30 cuadros, con destellos que corren hacia donde irá la nota | cada dibujo lleva una sola línea baja: la de 144 se pasa agachada y la de 160, saltando |
| **Golpe de batuta.** Una esquirla recta a 3 px por cuadro, hacia donde está Aria al lanzarla | 30 cuadros señalándola, con un destello sobre ella | andar o saltar |

Los seis dibujos, en orden de entrada: 144-72-96, 72-96-160, 144-72-120, 160-72-120, 144-96-120 y 160-96-120. Salen por turno.

**The Requiem Engine** (cinco tubos de 8; en EASY, de 6). El Maestro se sienta al órgano, de espaldas, y no recibe daño. De izquierda a derecha: FIRE, ICE, WIND, THUNDER, WATER. Suena uno cada vez, 240 cuadros (HARD, 180), entre los vivos y sin repetir seguido; entre dos hay un silencio de 60 cuadros (48 con dos tubos o menos). Solo el que suena recibe daño, en la boca, y su débil le quita el doble. Vibra 36 cuadros, ataca, y a mitad del turno repite. Si Aria está de pie en una punta de tubo o en el balcón, con FIRE y WIND sale además del tubo una esquirla hacia ella (la llama y las plumas no llegan tan arriba); si lleva dos turnos sin pulsar izquierda, derecha, abajo ni salto, la esquirla sale con cualquier tubo.

| Tubo | Ataque | Cómo se esquiva sin voces |
|---|---|---|
| FIRE | dos llamas bajas que recorren 80 px a cada lado | saltar |
| ICE | tres carámbanos cada 64 px (huecos de 48), uno sobre Aria, con su sombra desde que vibra | apartarse |
| WIND | 90 cuadros de viento hacia el lado de Aria, con una pluma alta y 40 cuadros después otra baja | agacharse y saltar |
| THUNDER | un rayo en la columna de Aria, marcada 36 cuadros | apartarse |
| WATER | tres burbujas a 1 px por cuadro, cada 20, que un disparo revienta | agacharse, saltar o dispararles |

Un tubo sin vida se raja, humea y calla. La barra enseña lo que les queda entre todos (240 puntos llenos en las tres dificultades).

**El cambio y lo que se recuerda.** Al caer el Maestro hay 60 cuadros de cambio y cae una cápsula del lado de Aria, entre dos tubos (x 48 o 192) para que llegue al suelo; la música se acelera. Si Aria muere en la segunda fase, vuelve a ella con los tubos enteros. Al salir del nivel, al continuar tras GAME OVER o en otra partida, empieza por el Maestro. Al caer el último tubo, temblor, el órgano se apaga tubo a tubo y LEVEL CLEAR; la primera vez, `THE ORGAN IS OPEN`.

**La última fase** (The Heart, en la cuarta etapa): **The Heart** (24) lanza un anillo de notas cada 96 cuadros, con un solo hueco que brilla 48 cuadros, a 64 px como mucho; sobran 18 cuadros. Aria canta con las cinco voces: se vuelve blanca, todo pega doble y la barra no baja.

**Dibujos nuevos.** Tubos dorados, teclado, pentagrama y fuelles. Los seis enemigos gastan 42 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `07 27 37`; fondo 1 `0F 10 30`; fondo 2 `05 06 16`; sprites 2 `0F 00 27`; sprites 3 `0F 16 27`. `sprites 3` alterna entre naranja y verde (`0F 1A 3A`) con las notas. En el combate, `sprites 2` pasa a `05 15 37`, el Maestro, y `sprites 3` toma el color del tubo que suena.

**Música.** El Dies irae completo. En el combate final se junta con el tema de Aria.

#### Hecho en la fase 8

El mapa y los seis enemigos (`assets/level10.txt`, `src/world10.asm`, `tests/world10.py`). Lo que cambió al hacerlo:

- La baliza 2 está al final del tramo 7, pasada la lava.
- Los «tubos que suben y bajan» del tramo 4 son tubos y escalones fijos.
- La corriente del tramo 0 la mueve el nivel, no un bloque de ráfaga, para que ICE no la sujete.
- En la punta de los tubos dorados, anchos y finos, se está de pie (se atraviesan desde abajo); el cuerpo es aire. Hay cristales sobre varias. En el tramo 4, las columnas 1, 3 y 8 son tubos oscuros (sus puntas abrían atajos) y en el 6 se bajaron los dos dorados.
- El bote del tramo 4 pide BREEZE con la voz de salida; planeando con WIND desde la pasarela del tramo 3 también se llega.
- El coro canta si está en pantalla, no a una distancia fija.
- Gasta 212 de los 256 dibujos de fondo, 33 de las 64 celdas de enemigos y 59 de los 64 objetos.

**Números que el plan no daba**

| Qué | Cuánto |
|---|---|
| Daño de las balas y del contacto | 2 (el tubo no hace daño) |
| Nota | 1,5 px por cuadro; cambia entre FIRE y WIND cada 4 compases |
| Tubo | sopla en los pasos 0 a 7, alcanza 96 px desde su pie y tiembla en los pasos 14 y 15 |
| Fuelle | descansa 3 pasos, se hincha 5 y sopla 8; empuja a 1,25 px por cuadro a unos 60 px de la boca; con ICE en el suelo no mueve |
| Batuta | en el paso 12, si Aria está a menos de 96 px, señala 30 cuadros y lanza |
| Coro | cada 2 compases |
| Teclas del tramo 1 | la nota dura 48 cuadros |
| Canales mudos | baliza 1, el arpegio; 2, además la batería; 3, además la melodía |

**Lo que comparten el mapa, los enemigos y el jefe**

- La arena: suelo de teclas en la fila 11, pared en la columna 15, balcón en la fila 4 (columnas 6 a 9) y cinco tubos en las columnas 1-2, 4-5, 7-8, 10-11 y 13-14, con la punta, que se pisa, en las filas 2, 4, 6, 4 y 2.
- Los bloques de los tubos son los mismos en el nivel y en la arena: cambiar `tip_l`, `tip_r` o `thin_tip` cambia los dos.
- El reloj de la música: tubos, fuelles, batuta, coro y notas salen de `mus_beat` y `mus_bar`.
- Los canales mudos de las balizas se quitan en el combate, que suena entero.
- El mapa usa `sprites 3` para las notas y el jefe para el tubo que suena; cada uno solo con su banco puesto.

### Etapa I: Kyrie

Hecha el 30 de diciembre. Números que el plan no daba o que cambiaron: el jefe tiene 96 de vida (72 en EASY), porque con 48 caía en 14 segundos y el robot torpe le ganaba 15 de 20; cada cantora ataca tres veces por turno. La capucha despierta cuando Aria va entre 32 y 112 px a su derecha y quita 2; el cirio salta a 64 px y descansa 48 cuadros. Encima de cada puerta hay una señal con el dibujo de su voz. Las sillas del jefe van en el suelo, sin grada, para no dibujar bordes que parezcan pisables. Pendiente: al bote del tramo 5 se llega también sin LEAP (no he mirado por dónde; quizá helando a la capucha, que hace de escalón), y `nivel.py 11 --mapa` lo avisa. La vida de ese tramo se coge con WATER, comprobado jugándola desde tres sitios; el buscador de caminos no da con ella y ese es el otro aviso que deja.

El coro vacío, bajo el órgano: sillerías de madera oscura en gradas, atriles, cirios y polvo en los rayos de luz.

**Lo nuevo**

- **Elegir voz.** En cuatro sitios el camino se parte en dos puertas, cada una de una voz, y vale cualquiera de las dos. Una da a un tramo corto con un enemigo y la otra, a uno más largo con cristales. Encima de cada puerta, una vidriera del color de su voz.
- La lava, aquí, es cera fundida.

**Enemigos**

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Capucha | ninguno | 2 | Un hábito vacío sentado en la sillería. Los de adorno no se mueven; este respira. Cuando Aria ya ha pasado se levanta 30 cuadros y flota hacia ella por la espalda. Si se vuelve a mirarlo, cae al suelo como un trapo 60 cuadros. |
| `O` | Cirio errante | FIRE | 2 | Una llama que anda por los respaldos. Se encoge 24 cuadros y salta 48 px hacia Aria. |
| `Q` | Murciélago de campana | ninguno | 2 | El del nivel 2: cuelga como una campanilla, se balancea 20 cuadros, cae 24 px y se va en zigzag. |
| `Y` | Corista | ninguno | 2 | El del nivel 10: toman aire 30 cuadros y cantan juntos. Con tres, la onda cruza la pantalla a la altura del pecho; con dos llega a 96 px y con uno, a 48. |

**Medidas.** La capucha, 16 × 32; flota a 1 px por cuadro, 16 px por encima del suelo, y al levantarse otra vez aguanta 60 cuadros aunque la miren. El cirio errante, 16 × 16, anda a 1 px por cuadro.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Al pie de la sillería: gradas que suben y bajan, con hábitos vacíos. Uno respira, y se levanta cuando ya has pasado. Aquí no hay foso. | N |  |  |  |
| 1 | Primera elección: arriba, una puerta de madera y, detrás, un cirio errante; abajo, un conductor que abre una reja. | O |  | FIRE o THUNDER |  |
| 2 | Las dos rutas se juntan en la grada alta, delante de dos coristas. | Y Y | N |  |  |
| 3 | Dos murciélagos entre las lámparas. | Q Q |  |  | ★1 |
| 4 | Segunda elección: arriba, un ventilador corta la galería; abajo, un vacío de 7. | N |  | ICE o WIND |  |
| 5 | Dos rutas: por la sillería o por los atriles, más arriba. La vida está detrás de una llama. | O N |  |  | vida (WATER) |
| 6 | Tercera elección: abajo, cera fundida de 9 bloques con techo bajo; arriba, un muro de hielo y un murciélago. | Q | Y | FIRE o WATER |  |
| 7 | La grada mayor: tres coristas arriba y una capucha que se levanta detrás. | Y Y Y N |  |  | ★2 |
| 8 | Cuarta elección: un conductor con su reja o un ventilador, y un cirio al otro lado. | O Q |  | ICE o THUNDER |  |
| 9 | El pasillo de las sillas: dos capuchas y un cirio. | N N O | Q |  | Surge |
| 10 | Antesala con cápsula. Al fondo, cinco sillas vacías. |  |  |  | ★3, cápsula |
| 11 | El coro: cinco sillas en una grada, y suelo llano delante. |  |  |  |  |

**Jefe: The Empty Choir.** Elemento: el de la que canta. Débil a: la voz que lo vence. Vida: 96, entre todas.

Cinco capuchas sentadas en el coro, una por elemento. Cantan por turnos de 180 cuadros, con 40 de silencio entre dos: la que canta se levanta, se enciende con su color y flota entre 16 y 40 px sobre el suelo, así que abajo se le da de pie y arriba, saltando. Solo ella recibe daño y solo ella lo hace. Las sentadas son bloques del fondo; la que canta, sprites. Nunca sale dos veces seguidas la misma. En EASY y NORMAL, los avisos de la tabla duran 8 cuadros más.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| FIRE: una nota rasante a cada lado, a 2,5 px por cuadro | alza la cabeza 30 cuadros | saltar |
| ICE: tres notas que caen, una sobre Aria, a 64 px unas de otras | su sombra, 36 cuadros | apartarse |
| WIND: una onda al pecho hacia Aria, a 2 px por cuadro | se encoge 30 cuadros | agacharse |
| THUNDER: una nota en arco que cae donde estaba Aria | una marca en el suelo, 36 cuadros | apartarse |
| WATER: una nota que rueda y bota 32 px, a 1,5 px por cuadro | se mece 30 cuadros | derrapar por debajo de un bote, o saltarla |

**A media vida.** Cantan de dos en dos: la segunda ataca cuando la primera va por la mitad de su turno. Cada cinco turnos, **el acorde**: se levantan todas y cae una cortina de notas por toda la arena con un solo hueco de 48 px, que brilla 48 cuadros antes, a 64 px como mucho de Aria.

**Dibujos nuevos.** Sillería, respaldos, atriles, facistol, lámparas, cinco vidrieras, puerta de madera, cera fundida y dura.

**Paletas.** Color de fondo `0F`; madera `07 17 27`, azul noche `0C 1C 2C`, oro y fuego `06 16 28`. Sprites 2 `07 17 27`, como la madera, para que las capuchas de adorno y la de verdad sean iguales; sprites 3 `0F 16 27`; en el combate, sprites 3 toma el color de la que canta.

**Música.** `KYRIE`: canto llano en modo dórico, al órgano (tempo 9). El jefe, `COURT`.

### Etapa II: Dies Irae

Un corredor en llamas dentro de la partitura: pentagramas que arden, notas que caen y atriles volcados.

**Lo nuevo**

- **El suelo y los pentagramas que arden**: se camina entre llamas y brasas, y la partitura se quema al fondo.
- **Las notas que caen**: cuelgan de los pentagramas, se encienden y bajan a correr por el suelo.

**Enemigos**

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Nota en llamas | FIRE | 1 | Cuelga de un pentagrama. Se enciende 24 cuadros cuando Aria está cerca, cae y corre por el suelo 64 px. |
| `O` | Atril | ninguno | 3 | Parece volcado, como los de adorno, pero humea. Se endereza 30 cuadros y lanza tres hojas ardiendo en abanico; luego descansa 60. |
| `W` | Andante de escoria | FIRE | 3 | El del nivel 7: al morir deja una llama 40 cuadros, salvo que lo venzas con WATER. |
| `X` | Cirio | FIRE | 2 | El del nivel 2: cada segundo y medio se le aviva la llama, 24 cuadros, y suelta una gota ardiendo que rueda 48 px. |

**Medidas.** La nota se enciende con Aria a 48 px y corre a 2 px por cuadro. El atril se activa a 96 px; la hoja alta pasa por encima de quien se agacha y la baja se salta.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Una página que arde. La primera nota se descuelga sobre suelo llano. | N |  |  |  |
| 1 | El primer atril, en llano, junto a uno de adorno: este humea. Dos notas caen sobre suelo al rojo. | N N O | W |  |  |
| 2 | Suelo al rojo y llamas entre atriles volcados. Uno se endereza. | W O | N |  |  |
| 3 | Una barricada de madera; detrás, un cirio. | X |  | FIRE | ★1 |
| 4 | Un cirio delante de una reja con su conductor; detrás, una nota. | X N | O | THUNDER |  |
| 5 | Dos rutas: por las líneas del pentagrama o por el suelo. La vida, en el chorro de un ventilador. | N O | W |  | vida (ICE) |
| 6 | Lava de 9 bloques con techo bajo. | N |  | WATER | ★2, Surge |
| 7 | Dos alturas: por las líneas del pentagrama o por abajo, entre un andante y un atril. Notas sobre las brasas del suelo. | N N W | X |  |  |
| 8 | Un vacío de 7 sobre el fuego. Al otro lado, un cirio y una nota. | N X | O | WIND |  |
| 9 | Una reja con su conductor, entre un atril y un andante. | O W |  | THUNDER |  |
| 10 | Antesala con cápsula; se pasa andando a la arena. |  |  |  | ★3, cápsula |
| 11 | El último compás: arena llana, con cuatro tiempos marcados en el suelo. |  |  |  |  |

**Jefe: The Last Measure.** Elemento: FIRE. Débil a: WATER. Vida: 32.

La batuta del Maestro, hecha llama. El suelo de la arena tiene cuatro tiempos de 64 px. Entre compás y compás baja a dirigir a la altura del pecho 90 cuadros (78 en NORMAL), junto a un tiempo que no sea el de Aria: ahí es donde se le pega.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| **Compás.** Golpea un tiempo tras otro, cuatro en cada tanda, en uno de tres órdenes | el tiempo brilla 36 cuadros | salir de él |
| **Anacrusa.** Tres brasas en abanico desde lo alto | se echa atrás 30 cuadros | ponerse entre dos |
| **Redoble** (solo furiosa): los cuatro tiempos de un lado a otro, uno cada 20 cuadros | se tumba hacia el lado por el que empieza, 36 cuadros | cruzar a uno que ya ha golpeado |

**A media vida.** Golpea dos tiempos a la vez y aparece el Redoble.

**Dibujos nuevos.** Pentagramas que arden, atriles volcados, páginas y los cuatro tiempos del suelo.

**Paletas.** Color de fondo `0F`; ceniza `0F 00 10`, brasa `06 16 27`, papel quemado `07 17 37`. Sprites 2 `0F 00 27`, sprites 3 `0F 16 27`.

**Música.** `DIES`: el Dies irae a buen paso (tempo 5). El último compás, `BOSS`.

**Hecho** (`assets/level12.txt`, `src/world12.asm`, `src/boss12.asm` y sus pruebas). Cambios sobre lo de arriba: cada tiempo que arde lleva dos llamas de 16 px (una, alternando, cuando arden dos) para no pasar de 8 sprites en una línea; entra y dirige 40 cuadros antes del primer compás; en el tramo 5 la vida está dentro del chorro, delante del ventilador, y el corazón de la línea más alta pide BREEZE. Las siete puertas y sus rejas se han quitado: los tramos 1, 4, 7 y 10 son tramos normales. Con WATER el jefe cae mucho antes (unos 14 s frente a 24 s) si el especial se guarda para cuando baja.

### Etapa III: Lacrimosa

Hecho (mapa y enemigos; el jefe y su arena, aparte). El agua se mueve en las filas 8 a 10, una columna por cuadro, y la tabla `t_*` de `src/world13.asm` dice sus columnas. Como BREEZE sube más de lo que el agua deja saltar, las puertas no son de altura: en el tramo 1 el agua sube a flote una fila de bancos que lleva del dique a la cornisa, y en los tramos 4, 6 y 8 arrastra restos que atascan el paso (en el 6 y el 8 la tribuna y el desagüe siguen la misma regla). La pila tiene 1 punto de vida que no baja. El bote del tramo 6 está arriba de una cascada con corriente al pie (TIDE) y la vida del 5 en una repisa bajo techo, contra el ventilador. La estatua llora con Aria delante a 144 px o menos; las lágrimas se saltan saltando hacia ella. Un relámpago cada 420 cuadros enciende las vidrieras 8, y en la antesala suena una campana cada 256. Para que el explorador de `--mapa` funcione, en `tests/game.py` las pilas no se borran en este nivel y WATER no se descarta, y `tests/nivel.py` la cuenta como voz útil.

La nave inundada, bajo la lluvia: bóvedas rotas, estatuas que lloran, bancos que flotan y vidrieras apagadas.

**Lo nuevo**

- **El agua sube y baja.** En dos tramos la mueve un conductor, una sola vez, y en otros dos una pila: un toque de WATER la sube y otro la baja, cuantas veces quieras. Cambia columna a columna, como una ola, entre dos alturas a tres bloques una de otra.
- La lluvia y los relámpagos son de fondo. Un relámpago cada varios segundos, suave.

**Enemigos**

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Estatua que llora | ninguno | 3 | Quieta en su pedestal. Cada dos segundos se le llenan los ojos, 30 cuadros, y suelta tres lágrimas que ruedan hacia Aria. Si está a su espalda, no llora. |
| `O` | Banco vivo | ninguno | no se rompe | Una banca que flota y se puede pisar. 30 cuadros después de pisarla se da la vuelta, y a los 60 vuelve. |
| `Q` | Medusa | WATER | 2 | La del nivel 6: sube y baja despacio en el agua. |
| `X` | Nubarrón | THUNDER | 3 | El del nivel 5: sigue a Aria 48 px por encima, se oscurece 30 cuadros, suelta un rayo y descansa 90. |
| `Z` | Pila | ninguno | 1 | Una cabeza de león que mana; no se rompe (ese punto no baja nunca: con 0 los disparos ni la verían). Un toque de WATER cambia el agua de su tramo. |

**Medidas.** Las lágrimas, 8 × 16, a 1,5 px por cuadro, una cada 16 cuadros. El banco, 32 × 16; avisa balanceándose.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | El pórtico, bajo la lluvia. La primera estatua llora al otro lado de un escalón. | N |  |  |  |
| 1 | Un conductor llena la nave: nadando se llega a una cornisa que saltando no. |  |  | THUNDER |  |
| 2 | Dos bancos que flotan sobre una balsa honda. | O O | Q |  |  |
| 3 | Un nubarrón sobre la galería. | X |  |  | ★1 |
| 4 | La primera pila: hay que bajar el agua para pasar por debajo del arco. Una estatua la vigila. | Z N |  | WATER |  |
| 5 | Dos rutas: por los bancos o bajo el agua, entre medusas. La vida, detrás de un ventilador. | Q Q O |  |  | vida (ICE) |
| 6 | Agua electrificada bajo un techo bajo: el conductor la vacía. | Q | X | THUNDER |  |
| 7 | Dos estatuas a los lados de la nave, y un banco en medio. | N N O |  |  | ★2 |
| 8 | La segunda pila: con el agua alta se llega a la tribuna y con el agua baja, a la salida. | Z Q |  | WATER |  |
| 9 | La bóveda rota: un vacío de 8 bajo la lluvia. Al otro lado, un nubarrón. | X | N | WIND | Surge |
| 10 | Antesala con cápsula. Se oye una campana. |  |  |  | ★3, cápsula |
| 11 | La nave mayor, seca y llana, con una cadena que sube a la bóveda. |  |  |  |  |

**Jefe: The Weeping Bell.** Elemento: WATER. Débil a: THUNDER. Vida: 48.

Una campana enorme con rostro, colgada de una cadena. No se está quieta: entre ataques se balancea de lado a lado de la arena, con el borde a 24 px del suelo. Agachada, le pasa por encima; de pie o saltando se le da.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| **Badajo.** Se para sobre Aria y cae a plomo; suelta una onda baja a cada lado y se queda 48 cuadros en el suelo | vibra 30 cuadros | salir de debajo y saltar la onda. En el suelo es cuando mejor se le pega |
| **Lágrimas.** Tres gotas que ruedan hacia Aria, una cada 24 cuadros | se le llenan los ojos 30 cuadros | saltarlas |
| **Tañido.** Un anillo a la altura del pecho, a 2,5 px por cuadro | se echa a un lado 30 cuadros | agacharse |
| **Marea** (solo furiosa): el agua sube tres bloques 300 cuadros, con un remolino que atrae | el suelo se moja 48 cuadros | dentro se salta más; nadar o andar contra el remolino, que tira menos de lo que Aria anda |

**A media vida.** Llega la marea, una de cada tres veces, y mientras dura la campana sigue atacando.

**Hecho (jefe).** 32 × 48, colgada con el borde a 24 px (su caja que recibe daño baja hasta el badajo, a 14 px). Tocarla quita 6 (con 4 el robot torpe ganaba 9 de 20); lágrimas, anillo y ondas, 3. Se balancea a 1,5 px y reposa 44 cuadros (28 furiosa). El badajo sube a por Aria y cae desde y = 72; para moverse de sitio se recoge a y = 80, donde no toca a quien está de pie. Las lágrimas salen a 1,5 px desde 72 px de Aria. La marea moja la fila del suelo 48 cuadros, deja tres filas 300 y tira 0,75 px; con agua hasta y = 128 el salto no sube más, pero dura más.

**Dibujos nuevos.** Bóvedas rotas, columnas, vidrieras apagadas, pila, agua en calma y con lluvia, cadena.

**Paletas.** Color de fondo `0F`; piedra mojada `0F 00 10`, agua `01 11 21`, verde de vidriera `09 1A 2C`. Sprites 2 `0F 00 27`, sprites 3 `0F 11 31`.

**Música.** `LACRIMOSA`: arpegios como gotas y una melodía larga encima (tempo 9). El jefe, `COURT`.

### Etapa IV: Lux Aeterna

La subida hacia la luz, primero por dentro de la torre más alta y luego por fuera, entre nubes. Cada tres tramos la paleta aclara: rojo oscuro, cobre, oro y, en la sala de los portales, blanco y dorado.

**Lo nuevo**

- **Nada que aprender.** Todas las voces, una detrás de otra, y al final de dos en dos.
- **Páginas de partitura que flotan** y suben y bajan al compás de la música (`mus_beat`): son las `M`.
- **La sala de los portales** (tramo 10): los nueve jefes de los niveles 1 a 9, uno en cada portal de 2 × 3 con su emblema, cinco sobre una repisa (1 a 5) y cuatro debajo (6 a 9). El de delante de Aria brilla; ARRIBA (sin A) entra en su arena, en cualquier orden. Al vencer vuelve ante él con la barra llena y queda sellado y apagado. A la derecha, el portal final, de 3 × 4: macizo hasta que están los nueve; entonces se enciende con un destello y se cruza andando hacia el corazón. Morir dentro cuesta una vida y devuelve a ★3; lo sellado se conserva, también al continuar tras GAME OVER, y se borra al entrar en la etapa desde el tablero.

**Enemigos**

| Letra | Enemigo | Elemento | Vida | Qué hace |
|---|---|---|---|---|
| `N` | Ángel de latón | WIND | 3 | Espera en lo alto con las alas plegadas. Las abre 30 cuadros y cruza en arco hasta el otro lado, con el ala por delante; allí vuelve a esperar. |
| `O` | Página que corta | ninguno | 1 | Una hoja que cruza la pantalla en zigzag. Se rompe de un toque. |
| `E` | Guardia real | ninguno | 3 | El del nivel 10. |
| `X` | Batuta | ninguno | 3 | La del nivel 10: en el cuarto tiempo te señala 30 cuadros y lanza una esquirla recta. |

**Medidas.** El ángel, 24 × 32; su arco baja hasta la altura del pecho y dura 64 cuadros. La página que corta, 16 × 16, a 1,5 px por cuadro, con 16 px de zigzag.

**Tramos**

| Tramo | Qué pasa | Enemigos | En HARD | Voz que pide | Además |
|---|---|---|---|---|---|
| 0 | Al pie de la torre, en rojo oscuro: una barricada de madera y la escalera. |  |  | FIRE |  |
| 1 | Una chimenea por la que sopla un ventilador. | O |  | ICE |  |
| 2 | Las primeras páginas que flotan, sobre suelo firme, y un ángel. | N |  |  |  |
| 3 | Un vacío de 8 entre dos contrafuertes. | O | N | WIND | ★1 |
| 4 | Un patio con un conductor y su reja, y un guardia. | E |  | THUNDER |  |
| 5 | Dos rutas: por las campanas o por las páginas. La vida, detrás de una llama. | O O |  |  | vida (WATER) |
| 6 | Metal fundido, 9 bloques con techo bajo, y un ángel a la salida. | N |  | WATER |  |
| 7 | Fuera, entre las nubes: páginas sobre el vacío, y una batuta que marca el tiempo. | X | O |  | ★2 |
| 8 | De dos en dos: una puerta de madera y, detrás, un vacío de 7. | N |  | FIRE, WIND |  |
| 9 | Un ventilador y un conductor con su reja; detrás, un guardia y una batuta. | E X | N | ICE, THUNDER | Surge, cápsula |
| 10 | La sala de los portales, blanca y dorada: nueve portales y el final. Sin enemigos. |  |  |  | ★3 |
| 11 | El corazón del Motor, entre cuerdas de piano. |  |  |  |  |

**Jefe: The Heart.** Elemento: cambia cada cuatro latidos. Débil a: la voz que vence al de turno. Vida: 48, y otros 48 en la tercera fase. Al caer en ella se abre el final.

Un corazón de cristal rojo, de 32 × 48, quieto en el centro de la arena, a la altura de un salto. No se mueve nunca: descansar, para él, es latir 60 cuadros, y ahí se le pega.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| **Anillo.** Ocho notas que salen en círculo con un solo hueco | el hueco brilla 48 cuadros, a 64 px como mucho de Aria | ponerse en el hueco |
| **Cuerdas.** Tres cuerdas verticales se tensan 20 cuadros | vibran 36 cuadros | salir de ellas |
| **Latido.** Una onda por el suelo a cada lado | se encoge 30 cuadros | saltar |
| **Cinco voces** (solo furioso): dos anillos seguidos, con el segundo hueco a un lado del primero | los dos huecos brillan, uno detrás de otro | del primero al segundo |

**A media vida.** Aria canta con las cinco voces: se vuelve blanca, todo pega doble y la barra no baja (`white`). Él responde con las Cinco voces, y las cuerdas se mueven 32 px mientras están tensas.

**Sin barra.** No cae: se raja y se apaga 60 cuadros sin que nada haga daño, `white` se va, y la barra y la vida de Aria se llenan. Es la tercera fase (`boss_part`). Morir en cualquiera de las tres devuelve a Aria delante del portal final, que sigue abierto, y el combate empieza por la primera (lo pediste el 31 de diciembre); continuar tras GAME OVER, igual.

**Tercera fase, un ciclo.** Se desvanece 24 cuadros; no está 150, sin sprites ni cajas, y ataca una vez (cuerdas y latido desde los muros, por turnos); los últimos 48, tres destellos del color que trae dicen dónde sale (uno de cinco sitios, a más de 48 px de Aria, nunca el sitio ni el color de antes); aparece 180 cuadros (EASY 200, HARD 120) y a mitad ataca con lo que no tocó antes (cuerdas tras el latido, anillo tras las cuerdas). Un ataque no empieza con balas del anterior en el aire. Solo le hiere la voz que vence a su color, con un toque basta; las demás, CRIMSON y los trajes rebotan (la primera vez: `ONLY THE VOICE THAT WINS`). Cada aparición aguanta 10 (en EASY, 8) y después parpadea: cae a la quinta.

**Fondo.** Las cuerdas quietas, las diagonales y el clavijero van en bg1 con `07 17 27`, puesta por el jefe: lo naranja y blanco es lo que se pisa o hiere.

**Hecho (jefe).** Un latido son 60 cuadros y la voz cambia cada 240, contados por él (la pausa no los adelanta). Anillo, cuerdas, latido y ondas quitan 4, lo mismo que tocarlo (eran 7 y 6 antes de la tercera fase: con ella, el robot torpe no ganaba nunca); mientras late, tocarlo no daña, porque saltar la onda desde debajo da contra él. El anillo nace ya en círculo (radio 30), a los 48 cuadros cada nota va a su columna y a los 80 caen: nueve posiciones de 18 px centradas en Aria, ocho notas y un hueco. Reposa 60 cuadros, 30 furioso. Las cuerdas van a 5 columnas unas de otras, una sobre Aria; furiosas, se corren dos columnas y un destello dice adónde. Si Aria está a menos de 24 px del centro, las ondas llegan desde los muros.

**Dibujos nuevos.** Escaleras, contrafuertes, campanas, nubes, páginas, cuerdas de piano, la luz de la antesala.

**Paletas.** Color de fondo `0F`; las tres de fondo cambian cada tres tramos: del rojo `06 16 26` al blanco y oro `27 37 30`. Sprites 2 `0F 00 27`, sprites 3 `0F 27 30`; en el combate, sprites 3 toma el color de turno.

**Música.** `LUX`: el tema del título en modo mayor (tempo 7). El jefe, `MAESTRO`.

**Hecho: el mapa y los enemigos** (`assets/level14.txt`, `src/world14.asm`, `tests/world14.py`; el jefe va aparte). El suelo sube de la fila 11 al pie a la 7 en la cima y en la sala de los portales vuelve a la 11, la de la arena. Dentro de la torre hasta el tramo 6; desde el 7, cielo, nubes y agujas. El ángel abre las alas si Aria está a menos de 80 px, cruza el doble de la distancia (96 px como poco) en 64 cuadros y descansa 40; agachada pasa por encima. La página que corta despega cuando Aria está a menos de 120 px. Las páginas que flotan van y vienen en dos compases de LUX (224 cuadros): 32 px, y las dos primeras, 16. El corazón del tramo 2 está en una hornacina cerrada que solo se abre por debajo, y el bote del 7, sobre una nube maciza a la que solo se sube volando. La paleta la escribe `bank_draw` (no `bank_tick`), que corre también al cargar el nivel y así no asoma la roja al reaparecer. El fondo del rojo es `07 06 15` y el color 3 del fondo es el de lo que quema. Sprites 3, `0F 27 30`.

**Hecho: la sala de los portales** (`src/world14.asm`, `assets/art/tiles14.txt`; en el motor, `sealed` de dos bytes en `defs.asm`, `play.asm` y `board.asm`). Los emblemas del 1 al 7 son los que dibujó la etapa II y se añaden el metrónomo (8) y el eco (9). El arco de los cuatro de abajo es la repisa de los de arriba. El de delante de Aria parpadea cada 16 cuadros entre blanco y apagado. El portal final se abre a la vista, con destello y sonido, al volver del noveno; en cualquier carga posterior ya está abierto. La cápsula pasó al final del tramo 9 y ★3 está en el escalón de entrada a la sala. Para que cupieran los emblemas (231 de 232 dibujos) se quitaron la almena, la escalera, los haces, las agujas lejanas y la mitad de abajo de las ventanas.

## 8. El motor

Hecho en las fases 0 y 1. El cartucho anterior no daba para más: los cuatro bancos de gráficos estaban ocupados y los dos niveles compartían la misma tabla de 256 bloques.

| | Antes | Ahora |
|---|---|---|
| Cartucho | CNROM (mapper 3), 32 KB de programa y 32 KB de gráficos | MMC3 (mapper 4), 512 KB y 256 KB desde la fase 6. Es el de Mega Man 4 y Super Mario Bros. 3 |
| Marcador | el programa esperaba a que la pantalla llegara a la línea 31 | la consola avisa con una interrupción; se ahorran unas 45 líneas de proceso por cuadro |
| Mapa | en ROM | se copia a la RAM del cartucho, para poder derretir, hacer roca o abrir rejas |
| Enemigos y jefe | todos en el mismo código | cada nivel lleva los suyos: un banco de 8 KB para el mapa y los enemigos, y otro para el jefe |
| Gráficos | 256 bloques y 128 objetos entre todos los niveles | por nivel: unos 145 dibujos de fondo, 60 de enemigos y 64 de jefe |

Qué hay en cada parte de la memoria y cuánto está gastado. Cada banco tiene 8 192 bytes:

| Bancos | Dirección | Qué hay | Gastado |
|---|---|---|---|
| | `$6000-$7FFF` | la RAM del cartucho: el mapa del nivel y los bloques cambiados | |
| 0 a 13 | `$A000-$BFFF` | los niveles y las cuatro etapas, cada uno con su mapa y sus enemigos | entre 5 213 y 5 963 los siete hechos |
| 16 a 29 | `$A000-$BFFF` | los jefes | entre 1 227 y 2 098 |
| 32 a 34 | `$8000-$9FFF` | la música, mientras suena | 8 042, 8 093 y 4 264 |
| 35 | `$8000-$9FFF` | voces, trajes, bloques, ayudas de los enemigos y menú | 6 686 |
| 36 | `$A000-$BFFF` | las pantallas, la historia y la contraseña | 7 041 |
| 37 | `$A000-$BFFF` | el tablero y el mapa del nivel oculto | 5 005 |
| 40 a 43 | `$8000-$9FFF` | los dibujos de las escenas | 3 840, 558 y dos vacíos |
| 62 y 63 | `$C000-$FFFF` | el motor, siempre a la vista: Aria, disparos, colisiones, marcador y sonido | 10 939 de 16 344 |

De los 512 KB de programa se usan unos 111. **Lo justo son los gráficos**: 134 de 256 KB. Un nivel gasta 6 y su jefe 2; con lo que falta, calculo entre 215 y 230.

Los sprites van en dos mitades de 64 dibujos. Una es común: 32 para Aria, que tiene dos bancos y se turnan según la pose, y 32 para los objetos y los disparos de la voz puesta. La otra es de los seis enemigos del nivel, y en la arena pasa a ser del jefe. En el nivel que más, los bocetos gastan 46 de los 60 que hay para enemigos.

Los bloques con efecto (hielo, ráfagas, ventiladores, agua, lava, cintas, conductores, rejas...) están hechos y se prueban en la sala. La lista, con el nombre que lleva cada uno en el mapa, está en `docs/NIVELES.md`.

### Lo que hubo que añadirle

| Para el nivel | Ya estaba | Añadido |
|---|---|---|
| 8 | las plataformas `M`, para engranajes y agujas. El elemento de un enemigo o de un jefe se puede cambiar en marcha | un reloj que siga a la música: en qué cuadro del compás va (de 0 a 95) y qué compás es. Empieza con la canción, se para en el menú y el jefe lo baja a 80 |
| 9 | los conductores en orden, con `grates_own`, `lit_col` y `lit_row` | el espejo, que devuelve un toque como bala enemiga |
| 10 | la vida del jefe a medida, con `boss_life` | callar canales de la música, dos barras de vida seguidas, el modo blanco (daño doble y especiales gratis) y sitio para los finales: en el banco de la historia quedan 1 444 bytes, así que parte de `story.asm` tiene que irse a otro |
| I a IV | el mapa y el sitio en el cartucho | entrar en la arena de otro jefe y volver (`arena_borrow`), lo que queda sellado, Aria con todas las voces (`white`) y el sitio del final (`src/ending.asm`). Hecho |

La arena del nivel 10 no es llana, y `tools/andamio.py` la deja llana. Hay que dibujarla antes de repartir las copias, porque la necesitan a la vez quien hace el mapa y quien hace el jefe.

## 9. Cómo trabajan los agentes

### Quién hace qué

| Quién | Qué hace | Archivos que puede tocar |
|---|---|---|
| Yo (Opus) | motor, contrato, arenas, integrar, revisar y commits | el código común, `tools/`, `docs/` |
| Sonnet, fondo y mapa del nivel N | los bloques, los 12 tramos y las paletas | `assets/level{N}.txt`, `assets/art/tiles{N}.txt` |
| Sonnet, enemigos del nivel N | los seis: dibujos, código y pruebas | `src/world{N}.asm`, `assets/art/sprites{N}.txt`, `tests/world{N}.py` |
| Sonnet, jefe del nivel N | dibujos, código y pruebas | `src/boss{N}.asm`, `assets/art/boss{N}.txt`, `tests/boss{N}.py` |
| Sonnet, cada uno de los dos finales | dibujos, movimiento y pruebas de sus escenas | `assets/art/scene_*.txt`, su archivo de `src/` y su archivo de `tests/` |

Uso Sonnet con esfuerzo medio y reservo Opus para el motor, como pide tu regla de modelos. Van hechos once encargos: los enemigos de los niveles 1 y 2, la música, las dos mitades de la intro, los tres del nivel 3, los jefes del 4 y del 5 en uno solo, los del 6 y del 7 en otro, y las pruebas de los enemigos del 6 y las del 7. En las fases 4 y 5 los mapas y los enemigos los hice yo (en la sección 14 está el porqué). Quedan los de tres niveles y los dos finales. Van cuatro a la vez como mucho, para no cargar tu equipo.

Cada agente trabaja en una copia del proyecto en una carpeta temporal, sin ramas y sin commits. Dos agentes nunca tocan el mismo archivo. Yo paso su trabajo al proyecto, lo pruebo, lo corrijo y hago el commit; tú haces el push.

### El contrato

Está escrito y ya lo han usado: [docs/NIVELES.md](docs/NIVELES.md) para niveles, enemigos y jefes, y [docs/HISTORIA.md](docs/HISTORIA.md) para escenas. Dicen qué formato tiene cada archivo, qué rutinas del motor se pueden llamar, qué memoria se puede usar, cómo se prueba y dónde están los límites.

Cada nivel empieza con `python tools/andamio.py N`, que monta una versión provisional con los bocetos: suelo llano, los enemigos en su tramo sin hacer nada y un jefe que no ataca. Construye y se juega desde el primer momento, así que los tres agentes de un nivel trabajan a la vez, y cada prueba les dice qué le falta a su parte.

### Fases

| Fase | Estado | Qué se hace | Quién | Al terminar puedes jugar |
|---|---|---|---|---|
| 0. Cartucho | hecha, `3b85174` | MMC3, bancos en el ensamblador, marcador por interrupción, mapa en RAM, tablas por nivel | yo | el mismo juego de antes, sin cambios a la vista |
| 1. Voces y dificultad | hecha, `6000142` y `0c0b739` | seis voces, menú, elementos, bloques y plataformas, sala de pruebas, las tres dificultades, el contrato y los enemigos nuevos de los niveles 1 y 2 | yo y 1 Sonnet | niveles 1 y 2 con FIRE, enemigos nuevos y tres dificultades |
| 2. Historia | hecha, `712e1a5` | intro, rótulos, voz liberada, contraseña y toda la música, también la de los niveles 3 a 10 | yo y 3 Sonnet | el juego con su intro, y se puede dejar y seguir otro día |
| 3. Piloto | hecha, `a19052f` | nivel 3 completo; con lo aprendido, el contrato y los encargos corregidos | yo y 3 Sonnet | hasta el nivel 3 |
| 4. Viento y tormenta | hecha, `30a39dc` | niveles 4 y 5 completos | yo y 1 Sonnet | hasta el 5 |
| 5. Agua y fuego | hecha, `9700146` | niveles 6 y 7 completos | yo y 1 Sonnet, tres encargos seguidos | hasta el 7 |
| 6. Ajustes | hecha | segunda fase y ataques por elemento de todos los jefes, música de combate, corazones, botes, cuatro trajes, caminos nuevos en los niveles 1 a 7, tablero, mapa del nivel oculto, contraseña de diez notas y cartucho de 512 KB | yo y 10 encargos Sonnet | hasta el 7, entrando desde el tablero y volviendo a por lo escondido |
| 7. Reloj y castillo | hecha | el reloj de la música y los niveles 8 y 9, con su camino, su bote, su premio de traje y su cara en el tablero | yo y 4 encargos Sonnet | hasta el 9, con el tablero entero |
| 8. El Motor | hecha | nivel 10, con el Maestro y los cinco tubos | yo y 4 encargos Sonnet | hasta el 10 y el mapa |
| 9. El nivel oculto | hecha | las cuatro etapas con sus jefes y los dos finales | yo y Sonnet | el juego completo |
| 10. Ajuste | hecha | la dificultad de los jefes, medida con robots; los carteles de voz de los niveles 3 a 10; una búsqueda de fallos al azar en los niveles 8 a 14 | yo y 4 Sonnet | la versión final |
| 11. README | hecha | cada dato del README, comprobado contra el juego; las capturas que hayan cambiado | yo y 1 Sonnet | el mismo |
| 12. Español e inglés | hecha | la Ñ y las tildes, `assets/es.txt` y la segunda ROM; las pruebas corren contra las dos | yo | cualquiera de las dos |

Cada fase acaba con todas las pruebas pasando, el README al día con capturas de lo nuevo y un commit. Puedes parar o cambiar de idea en cualquiera de ellas y el juego queda entero.

### Lo que llevan los tres encargos

Va al principio de cada uno. `{copia}` es la carpeta de ese agente y `{N}`, el nivel.

```
Trabajas en CRIMSON REQUIEM, un juego de NES en ensamblador 6502 con herramientas
propias en Python. Tu carpeta es {copia}: no salgas de ella, no uses git y no toques
más archivos que los tuyos. El apartado "Si eres un agente local" de CLAUDE.md no es
para ti: tú sí construyes, pruebas y miras las fotos.

El nivel {N} ya existe en versión provisional, hecha con los bocetos: llano, con los
enemigos quietos y un jefe que no ataca. Otros dos agentes hacen las otras dos partes
en su propia copia. La tuya tiene que funcionar con cualquier versión de las suyas.

No ejecutes dos órdenes que construyan a la vez. Las salidas y las lecturas largas te
llegan cortadas: manda a un archivo lo que pase de 4 KB y lee los archivos de 80 en 80
líneas.

Respeta los números del plan: vida, avisos, medidas, velocidades y daño. Si algo no
funciona con ellos no lo cambies: dilo en el informe. Si falta uno, docs/NIVELES.md
dice cuál poner.

Termina con un informe de menos de 12 líneas: qué hiciste, bytes y dibujos usados, qué
no te convence y qué dudas quedan.
```

### El encargo de fondo y mapa

```
Haces el fondo y el mapa del nivel {N}. Tus archivos: assets/level{N}.txt y
assets/art/tiles{N}.txt.

Lee, en este orden: docs/NIVELES.md, la sección "Nivel {N}" de PLAN.md, la imagen
docs/plan/nivel{N}.png, assets/level3.txt y assets/art/tiles3.txt.

Antes de dibujar, decide qué significa cada color y escríbelo en la cabecera de
tiles{N}.txt. Que cada columna llegue del suelo al techo, que lo colgado cuelgue de algo
y que ningún objeto parta un adorno.

Entrega los 12 tramos en el orden de la tabla, con sus enemigos, los de HARD, las
puertas, las balizas, la vida y el fragmento, y entre 16 y 24 cristales que marquen el
camino. Reparte los enemigos en alturas distintas: en la misma fila parpadean. No
añadas enemigos ni mecánicas nuevas. El tramo 11, la arena, se queda como está; solo
puedes ponerle fondo que no se pise.

Para comprobarlo ejecuta: python tests/nivel.py {N} --mapa
Cuando pase, mira build/nivel{N}/hoja.png y las fotos sueltas: que se lea qué es
suelo, qué es fondo y qué hace daño. Corrige y repite.
```

### El encargo de enemigos

```
Dibujas y programas los seis enemigos del nivel {N}. Tus archivos: src/world{N}.asm,
assets/art/sprites{N}.txt y tests/world{N}.py.

Lee, en este orden: el apartado "Código" de CLAUDE.md, docs/NIVELES.md, la sección
"Nivel {N}" de PLAN.md, la imagen docs/plan/enemigos{N}.png, src/world3.asm y
tests/world3.py.

Cada enemigo se reconoce por su silueta, sin mirar el color, y se mueve a su manera.
Los dibujos que hay son los del boceto: mejóralos y dales los cuadros de animación que
necesiten. No repitas uno de otro nivel cambiándole la paleta, salvo los que el plan
presenta como versión de otro, por ejemplo el andante helado o la guardia real.

Escribe una prueba por enemigo: avisa, hace daño, se esquiva como dice el plan, muere,
recibe el doble de su debilidad y nada de su elemento, y se ve el dibujo de cada aviso y
de cada postura. Luego rompe tu código con tests/rompe.py, como explica docs/NIVELES.md.
Yo haré después otros veinte cambios.

Para comprobarlo ejecuta: python tests/nivel.py {N} --enemigos
Cuando pase, pon g.shot en cada postura, ejecuta python tests/playtest.py fceumm
--only world{N} --shots build/fotos y míralas: ahí se ve lo que las pruebas no ven.
```

### El encargo de las pruebas de enemigos

Es el de la fase 5, para cuando los enemigos los programo yo. Detrás va un párrafo por enemigo con todos sus números: caja, velocidad, a cuántos píxeles ve a Aria, cuadros de cada aviso y de cada descanso, daño y dibujo de cada postura.

```
Escribes las pruebas de los enemigos del nivel {N}: tests/world{N}.py. Toca
src/world{N}.asm solo si algo no hace lo que dice este encargo, con el cambio más corto,
y apúntalo en el informe.

Lee enteros src/world{N}.asm, tests/foes.py y tests/world7.py, y de docs/NIVELES.md las
secciones "Enemigos", "Pruebas" y "Límites".

Mide lo que se ve o se juega: posición, vida, dibujo y balas. Los límites, justos: a esa
distancia sí y a un píxel más no. Mira al menos una foto de cada enemigo.

Cuando pasen, rompe el código con tests/rompe.py, unos sesenta cambios, hasta que se note
todo lo que un jugador vería. Cambia siempre los valores de las tablas, el sitio donde nace
cada bala y las sumas de 16 bits. No entregues con esa orden a medias: lee qué cambios no
notó nadie y escribe la prueba que falte. Termina con los tres núcleos y un informe de menos de 25
líneas.
```

### El encargo del jefe

```
Dibujas y programas el jefe del nivel {N}. Tus archivos: src/boss{N}.asm,
assets/art/boss{N}.txt y tests/boss{N}.py.

Lee, en este orden: el apartado "Código" de CLAUDE.md, docs/NIVELES.md, el apartado
"Jefe" del nivel {N} en PLAN.md, src/boss4.asm, assets/art/boss4.txt y tests/boss4.py.

La vida y el momento de la segunda fase salen de la tabla de dificultad del motor: no
los escribas en tu código.

Escribe una prueba por cada ataque: avisa, hace el daño del plan y se esquiva como
dice la tabla, con CRIMSON y sin ninguna otra voz. Y una de cada postura: su dibujo y sus
cajas. Luego rompe tu código con tests/rompe.py, como explica docs/NIVELES.md. Yo haré
después otros veinte cambios.

Para comprobarlo ejecuta: python tests/nivel.py {N} --jefe
Cuando pase, pon g.shot en cada aviso, ejecuta python tests/playtest.py fceumm
--only boss{N} --shots build/fotos y míralas: que un aviso no se confunda con otro.
```

### Cuándo está bien un nivel

`python tests/nivel.py {N}` y `python tests/playtest.py` comprueban todo esto. Las pruebas que escriben los agentes pasan además en los tres núcleos (fceumm, Mesen y Nestopia).

1. El robot que explora lo cruza de punta a punta, y también desde cada baliza, con las voces que se tienen al llegar y ninguna más. Con esas mismas voces alcanza la vida y el fragmento.
2. Sin la voz del nivel no lo cruza. Si lo cruza, la puerta no sirve.
3. Los seis enemigos avisan, hacen el daño del plan, reciben el doble de su debilidad y nada de su elemento.
4. El jefe gana a quien se queda quieto disparando. En NORMAL pierde al menos 7 de cada 10 veces contra quien esquiva y carga con CRIMSON, y cae antes con su debilidad.
5. En EASY gana al jefe el robot torpe, el que falla 3 de cada 10 veces. En HARD gana el que no falla, al menos 7 de cada 10.
6. Cabe en la consola: dibujos, memoria de sus dos bancos, ningún cuadro perdido y, disparando sin parar, como mucho el 22 % de los cuadros con más de 8 sprites en una línea.
7. El menú se abre y se cierra en los 12 tramos sin dejar restos.
8. La melodía que sale al terminarlo, metida en CONTINUE, devuelve la misma partida en las tres dificultades.
9. Como mucho un destello fuerte por segundo.

Después rompo a propósito el código del agente con `tests/rompe.py`, para ver si sus pruebas lo notan, y miro las fotos de los 12 tramos.

## 10. Riesgos

| Riesgo | Qué hago |
|---|---|
| El dibujo de los agentes sale desigual | parten de mis bocetos y yo retoco lo que no encaje, como en la intro y en el nivel 3 |
| Seis enemigos por nivel son mucho dibujo y mucho código que revisar | llevan su propio encargo y sus pruebas; si un nivel se atasca, se queda con cuatro propios y dos de los clásicos |
| HARD puede salir injusto | solo lo ha jugado un robot. Es una tabla de números y una línea por tramo: se corrige sin tocar el código |
| El nivel 8 no va fino con la música | se queda con ritmos fijos, sin seguir la canción |
| Parpadeo con muchos sprites | cuatro enemigos por tramo, repartidos en alturas, y un límite del 22 % de los cuadros |
| Las pruebas las juega un robot | lo que se siente injusto o aburrido solo lo ves tú: por eso cada fase termina con algo jugable |

Si hay que recortar, este es el orden: animación del fondo, sincronía del nivel 8, el sexto enemigo de cada nivel, el modo blanco del combate final y la voz que piden las vidas escondidas. La historia, las voces y los diez niveles no se tocan.

## 11. Decisiones tuyas

Seguí la columna del medio, porque no dijiste otra cosa. Las dos últimas se pueden cambiar cuando quieras sin rehacer nada.

| Decisión | Lo que hay | La alternativa |
|---|---|---|
| Cómo se consiguen las voces | una por jefe. Y una melodía secreta, las ocho primeras notas del Dies irae (4 3 4 2 3 1 2 2), que empieza con las seis | todas desde el principio, como en The Krion Conquest. Las puertas de los niveles dejarían de tener sentido |
| Idioma de los textos | los dos: `build.py` da una ROM en inglés y otra en español; las traducciones, en `assets/es.txt` | solo uno |
| Los enemigos de los niveles 1 y 2 | cambiaron: el 1 sumó dos y el 2, cuatro | volver a los mismos cuatro en los dos |
| El segundo mando | no hace nada | mueve una luz que acompaña a Aria y dispara de uno en uno. Eso sí cabe: lo probé, no se pierde ningún cuadro y el parpadeo sube en el nivel 1 del 20 al 25 % de los cuadros |
| Select en el menú de un nivel ya vencido | vuelve al tablero (fase 6) | que no haga nada |
| Cambiar de voz con Select, sin abrir el menú | no | es poco trabajo y vendría bien contra Echo |

## 12. Fuera del plan

Un segundo personaje, guardar la partida en el cartucho (para eso está la melodía) y la versión PAL.

## 13. Qué he comprobado y qué no

Antes de empezar, en copias del juego:

| Prueba | Resultado |
|---|---|
| Vacíos | foso a foso en la ROM: 6 bloques se cruzan sin voz y 7 no; planeando, 10 sí y 11 no |
| Ruta de los ocho niveles | un script comprueba que nunca se pide una voz que no tienes, que todo foso se puede saltar y que cada tramo cabe en su pantalla. También que cada nivel tiene seis tipos de enemigo que salen en dos tramos o más, y que cada fragmento se alcanza. Rompí los datos de 19 formas y las detectó todas |
| Ataques de los jefes | calculados con la física del juego: se esquivan sin voces, con 11 cuadros de margen o más |
| Ataques de los enemigos nuevos | con el mismo cálculo, 12 cuadros de margen o más |
| Dibujos de los enemigos | entre 30 y 46 por nivel, de los 60 que caben, contando dos cuadros de animación de cada uno |
| Dos jugadores | no cabe. Una sola Aria ya ocupa 4 de los 8 sprites que admite una línea. Con dos, el parpadeo pasa del 20 % de los cuadros a entre el 57 y el 78 % en el nivel 1, y se pierden de 131 a 238 cuadros de 1 674 |
| Dificultad | las tres, en los niveles 1 y 2: 12 partidas y 20 combates con el robot torpe en cada una |

Con las fases 10 a 12 hechas:

| Prueba | Resultado |
|---|---|
| Las pruebas del juego, en las dos ROMs (fases 10 a 12) | las 583 pasan en los tres emuladores, con la inglesa y con la española |
| La dificultad de los jefes | la tabla de abajo. El robot torpe falla la mitad de las esquivas y usa solo CRIMSON |
| Niveles 8 a 14 jugados al azar | 132 partidas por nivel, más las arenas, los portales y los finales: un solo fallo, el hueco del corazón de la etapa IV, del que no se podía salir. Ya se sale |
| En tu emulador | antes del ajuste de los jefes: The Heart entero, un portal con su vuelta, los nueve jefes prestados y los dos finales. Con la versión final: las dos ROMs arrancan y llegan al tablero |
| Los textos en español | 82 pantallas leídas una a una; una melodía de una ROM vale en la otra |

| Jefe | Qué cambia | NORMAL, de 40 | EASY, de 40 |
|---|---|---|---|
| 1 | descansa 8 cuadros más y tarda 16 más en soltar el primer disparo | 3 → 5 y 4 | 35 → 36 |
| 2 | vida 32 en vez de 48 | 3 → 12 y 11 | 20 → 34 |
| 3 | descansa 8 cuadros más | 2 → 7 y 8 | 29 → 35 |
| 9 | vida 80 en vez de 128, y descansa 24 cuadros más | 1 → 6 y 12 | 27 → 40 |
| 10 | descansa 16 cuadros más en el balcón | 2 → 3 y 3 | 30 → 32 |
| 11 | avisa 8 cuadros antes | 2 → 5 y 3 | 23 → 31 |
| 12 | en NORMAL descansa 12 cuadros menos: era fácil | 13 → 7 y 9 | 38 → 38 |
| 14 | en NORMAL se deja ver 180 cuadros en vez de 150 en la tercera fase | 1 → 3 y 5 | 40 → 40 |

Son las victorias del robot torpe, antes y después, con dos juegos de combates en NORMAL. Los jefes 4 a 8 y el 13 ya estaban en su sitio y no cambian, y HARD no cambia en ninguno.

Con las fases 7 a 9 hechas:

| Prueba | Resultado |
|---|---|
| Las pruebas del juego, con los diez niveles (antes de la fase 9) | 442 en fceumm, todas bien, y las mismas en mesen y nestopia |
| El camino de cada nivel, con el doble salto nuevo (`nivel.py N --mapa`) | los diez pasan: se cruzan sin ningún traje, cada puerta pide su voz y cada premio se alcanza con lo que dice la tabla y no sin ello |
| El parpadeo de los tres niveles nuevos | 20 % de los cuadros en el 8, 18 en el 9 y 21 en el 10, disparando sin parar; el tope es 22 |
| Los tres jefes nuevos, con el robot que no falla | gana 10 de 10 en NORMAL a los tres. En HARD, 10 al Metrónomo, 7 a Echo y 10 al Maestro. Duran 19, 27 y 58 segundos. Quien se queda quieto y dispara pierde siempre |
| Los mismos, con el robot torpe, que falla la mitad | en NORMAL gana 1 de 20 al Metrónomo, 1 a Echo y 1 al Maestro. A los jefes 1 a 7 les gana entre 0 y 3 de 10 |
| Cambios a propósito en el código nuevo | 83 en los niveles 8 y 9, con sus jefes: 14 no se notaban; se les pusieron pruebas a las que cambian algo en el juego. Las del nivel 10 (83, preparadas) no se han corrido |
| La etapa I, Kyrie | se cruza sin ningún traje desde las cuatro balizas; en las cuatro elecciones no se pasa sin una de las dos voces y vale cualquiera de ellas. Sus pruebas pasan en fceumm, mesen y nestopia |
| The Empty Choir | el robot que no falla gana 10 de 10 en NORMAL y en HARD, en 28 segundos; el torpe, 1 de 20. Quien se queda quieto pierde. 43 cambios a propósito en los enemigos y el jefe: 7 no se notaban y ya tienen prueba |
| El camino de las etapas II, III y IV (`nivel.py N --mapa`) | pasa entero en las tres: se cruzan sin trajes, cada puerta pide su voz y cada premio se alcanza con lo que dice la tabla. Parpadean el 12, el 12 y el 16 % de los cuadros |
| La etapa II, Dies Irae | se cruza sin trajes; el robot torpe le gana al jefe 3 o 4 de 20 y el que no falla, siempre. Parpadean del 11 al 21 % de los cuadros, según el tramo |
| La etapa III, Lacrimosa | cinco puertas piden su voz, el agua no deja a Aria encerrada y no se pierde un cuadro. El torpe le gana a The Weeping Bell 3 de 10 |
| Los nueve portales | dos combates completos con cada jefe entrando desde la etapa IV: los nueve enseñan sus dos fases, se vencen, sellan su portal y devuelven a Aria con la barra llena. Con uno solo sin sellar, el último no se abre |
| The Heart, con sus tres fases | quieto pierde siempre; el robot que no falla gana 10 de 10 en NORMAL y en HARD, y en EASY gana 10 de 10 fallando 3 de cada 10 esquivas. El torpe (5 de cada 10) ganó 1 de 20 en una medida y 0 de 10 en otra: es el jefe más duro. Llega a 11 sprites en una línea, así que parpadea en algunos momentos |
| Las pruebas del juego entero, con el nivel oculto y los finales | las 579 pasan en los tres emuladores: unos 8 minutos en fceumm, 11 en Nestopia y 16 en Mesen |
| En tu emulador | la contraseña cantada con el mando, el mapa del castillo y la entrada en la etapa IV. Los combates y los finales no se han repetido ahí |
| Los dos finales | las doce escenas, con 0, 5, 7 y 8 fragmentos; el teclado, jugado con los botones; ningún cuadro perdido |
| El motor de la fase 9, sin etapas y con ellas llanas | las siete arenas prestadas empiezan, se ganan y se pierden bien, y el mapa del nivel oculto deja entrar solo en las etapas que existen |

Con la fase 6 hecha:

| Prueba | Resultado |
|---|---|
| Las pruebas del juego, con todo junto | pasan enteras en fceumm y Nestopia. En Mesen pasaron por partes, cada una al hacerse; falta la pasada entera |
| La segunda fase | los siete jefes la tienen en EASY, NORMAL y HARD, y su ataque nuevo no sale nunca en la primera |
| El robot sin fallos contra los jefes 2 a 7, en NORMAL | gana siempre, en 15, 15, 28, 18, 17 y 15 segundos. Quien se queda quieto pierde |
| La contraseña | cambiar una nota o intercambiar dos nunca da otra partida; 200 partidas al azar van y vuelven por las pantallas de verdad |
| Azar con los cuatro trajes y el menú, en los 12 tramos de los siete niveles y en las siete arenas | tres fallos, arreglados con su prueba: quedarse encima del techo de la arena, saltarse una baliza volando y hundirse al recibir un golpe en un túnel |
| Una partida de una vez, del título al nivel 5, en EASY y en HARD | cada pantalla lleva a la que toca, con su música y sin cuadros perdidos |

Con las fases 0 a 5 hechas:

| Prueba | Resultado |
|---|---|
| Las pruebas del juego | pasan todas en los tres núcleos: fceumm, Mesen y Nestopia |
| Los siete niveles, con `tests/nivel.py` | pasan enteros |
| El nivel 3 de una vez, con los enemigos vivos | un robot lo cruza desde el encendido sin perder vida y vence al jefe |
| El jefe del nivel 3 | el robot que no falla gana 10 de 10 en NORMAL y 8 de 10 en HARD, y el torpe 10 de 10 en EASY. Quien se queda quieto pierde. El combate dura 16 segundos, 10 con FIRE |
| 56 cambios a propósito en el nivel 3 | las pruebas notan 52. Los otros cuatro no estropean nada: dos mueven algo un píxel, uno no tiene efecto a la vista y el otro deja el tramo tan cruzable como estaba |
| Los niveles 4 y 5 de una vez, con los enemigos vivos | el robot los cruza sin perder vida y gana a los dos jefes, las tres veces que jugó cada uno. En el 5 hubo que barajarle las jugadas para que encontrara el camino |
| El jefe del nivel 4 | el robot que no falla gana 10 de 10 en NORMAL y en HARD, y el torpe 10 de 10 en EASY. Quien se queda quieto pierde. El combate dura 28 segundos, 18 con ICE |
| El jefe del nivel 5 | 10 de 10 en NORMAL y en EASY, y 7 de 10 en HARD, que es el mínimo. Quien se queda quieto pierde. Dura 17 segundos, 10 con WIND |
| 293 cambios a propósito en los doce enemigos, el viento, la vagoneta y los rayos | las pruebas notan 271. Los otros 22 no se ven: un píxel, el cuadro en que empieza una animación, un sonido lejano |
| 90 cambios a propósito en sus dos jefes | las pruebas notan 88. Los otros dos no se ven |
| Los niveles 6 y 7 de una vez, con los enemigos vivos | el robot los cruza desde el encendido sin perder vida y vence a los dos jefes, una vez en cada dificultad |
| El jefe del nivel 6 | el robot que no falla gana 10 de 10 en NORMAL y en HARD, y el torpe 10 de 10 en EASY. Quien se queda quieto pierde. Dura 18 segundos, 7 con THUNDER |
| El jefe del nivel 7 | el robot que no falla gana 10 de 10 en NORMAL y en HARD, y el torpe 10 de 10 en EASY. Quien se queda quieto pierde. Dura 16 segundos, 7 con WATER |
| Los jefes del 3 al 7 contra un robot que falla la mitad de sus decisiones, en NORMAL y con CRIMSON | gana siempre al 3, al 4 y al 6, y dos de cada tres veces al 5 y al 7. Son entre 8 y 12 combates con cada uno: orienta, no mide |
| 633 cambios a propósito en los doce enemigos nuevos y sus bloques | las pruebas notan 591. De los otros 42, uno no construye y los demás no cambian nada que se vea |
| 101 cambios a propósito en los dos jefes nuevos | las pruebas notan 99. Los otros dos no cambian nada |
| Las escenas de la intro y la de la voz | ningún cuadro perdido y 8 sprites por línea como mucho |
| La contraseña, ya en ensamblador | las 3 066 partidas posibles dan su melodía y vuelven de ella |
| 61 cambios a propósito en la historia, la contraseña y las pantallas | las pruebas los notan todos menos uno: el color de una luz que solo se ve durante un fundido |
| Tu emulador | la intro, el título y los niveles 3 a 7 enteros con su jefe, repitiendo la partida del robot |
| Los ocho niveles que faltaban, provisionales y a la vez | construyen, caben, y los diez arrancan |

Sin comprobar: consola real, el sonido de oído, cuánto dura una partida completa y la dificultad de los niveles 8 a 10 y del nivel oculto, que solo la han medido robots.

### Fuentes

- [The Krion Conquest en Hardcore Gaming 101](https://www.hardcoregaming101.net/the-krion-conquest/): críticas al original.
- [The Krion Conquest en Wikipedia](https://en.wikipedia.org/wiki/The_Krion_Conquest).
- [Manual de The Krion Conquest](https://archive.org/download/NESManuals/Krion%20Conquest%2C%20The%20%28USA%29_text.pdf): las seis magias y el menú de Start.
- [Las intros clásicas de Mega Man, en The Mega Man Network](https://themmnetwork.com/2010/01/21/a-look-back-at-the-classic-openings-of-mega-man/).

## 14. Cómo seguir

Basta con pedir «sigue con lo pendiente». Lo que viene ahora es para quien lo haga.

### Auditoría de enero de 2027

Aplicada sobre `127919d` (el detalle de cada identificador está en `AUDIT/`, fuera del repositorio). Queda pendiente:

| ID | Qué falta | Por qué |
|---|---|---|
| QA-01, QA-02, AUD-02 | Consola real, partidas de personas y escuchar el audio | Los guiones están en `docs/QA_*.md` |
| LVL-05 | Que el nivel 10 pida FIRE e ICE | El intento se cruzaba sin ICE, dejaba una puerta sin alcanzar y subía el parpadeo al 27 % |
| TEC-04 | Bajar el parpadeo en los jefes: 9 de 14 pasan del 22 % (`tests/parpadeo.py`) | Pide redibujar jefes o quitarles piezas, y cambia las peleas |
| ART-03 | Barra de energía del color de la voz | La paleta del marcador ya usa sus tres colores y la comparte el menú |
| LVL-01 | Mover las bifurcaciones (los Surge ya no caen en el mismo tramo dos niveles seguidos) | Obliga a rehacer tramos, columnas fijas del código y pruebas |
| GP-06 | Revisar con una persona la batuta del nivel 14 y la bailarina del 8, junto a vacío | Son piezas pensadas sobre el vacío |
| GP-04 | Confirmar que los sitios nuevos de los niveles 6 y 13 solo se alcanzan con TIDE | El comprobador no mira cristales |
| Nivel 5 | La fila de cristales sobre la vagoneta del tramo 3 | Con ella `tests/nivel.py` no alcanza el bote del tramo 8 y falta saber por qué |

### Qué hay en el proyecto para ayudar

| Para qué | Orden o archivo |
|---|---|
| Montar un nivel provisional sobre el que trabajar | `python tools/andamio.py N` |
| Saber cómo se escribe un nivel, un enemigo o un jefe | `docs/NIVELES.md` |
| Saber cómo se escribe una escena | `docs/HISTORIA.md` |
| Comprobar un nivel contra este plan | `python tests/nivel.py N`, o solo una parte con `--mapa`, `--enemigos` o `--jefe` |
| Ver sus 12 tramos en una hoja | `python tests/nivel.py N --fotos` y `build/nivelN/hoja.png` |
| Comprobar el juego entero | `python tests/todo.py`: construye, las dos ROMs en los tres núcleos y los 14 mapas |
| Escribir las pruebas de un enemigo o de un jefe | los ayudantes de `tests/foes.py` y `tests/bosses.py` |
| Cambiar números a propósito y ver qué no nota nadie | `python tests/rompe.py cambios.txt worldN` |
| Hacer las capturas del README | `python tools/capturas.py`, o solo unas: `python tools/capturas.py nivel8 enemigo8` |
| Rehacer la página de este plan | `python docs/plan/pagina.py` |

`tests/nivel.py` lee de la sección 7 la vida y el elemento de cada enemigo y lo que lleva cada tramo. Si algo de eso cambia aquí, el juego tiene que cambiar también, o la prueba falla.

### Dónde se quedó

**Estado al cerrar el 31 de diciembre de 2026.** Las doce fases están hechas. No queda nada a medias. Lo que venga sale de jugarlo.

**Para seguir:**

1. Juega el castillo. En CONTINUE, las melodías de abajo abren todos los niveles y dan los cuatro trajes y los ocho fragmentos; el cursor sale en la etapa IV.
2. Apunta dónde te matan, qué se ve mal y qué no se entiende. Eso va primero.
3. Si The Heart sigue demasiado duro, sus números están en `src/boss14.asm`: `HURT` y `TOUCH_DMG` son el daño, 4; `REST_CALM` y `REST_FURY`, lo que descansa; `WARN`, el aviso antes de reaparecer; `CAP`, lo que aguanta cada aparición. Lo que dura visible son los tres números 200, 120 y 180 (EASY, HARD y NORMAL) que hay más abajo en ese archivo.
4. Tras cada cambio: `python build.py`, `python tests/nivel.py 14 --jefe` y `python tests/playtest.py fceumm --only boss14 doors ending`. Antes del commit, la batería entera en los tres emuladores.

| Dificultad | Melodía |
|---|---|
| NORMAL | 5 2 1 6 6 · 4 4 5 7 3 |
| EASY | 4 6 7 7 4 · 6 3 4 6 3 |
| HARD | 6 4 6 2 2 · 4 6 7 7 2 |

Estos cambios los pediste el 30 y el 31 de diciembre, y mandan sobre lo que diga el resto del plan:

- **Nueve portales al final de la etapa IV**, con los jefes de los niveles 1 a 9. Al vencerlos a todos se abre el portal del jefe final. Las siete puertas que llevaba la etapa II se quitaron para no repetir jefes dos veces.
- **The Heart tiene tres fases.** En la última es invisible, reaparece en ciertos momentos y solo le hiere la voz que vence al color con el que vuelve. Quien muere, en la fase que sea, reaparece delante del portal final y empieza por la primera.
- **Dos ROMs**, una en inglés y otra en español, iguales en todo lo demás.
- **Echo también se ajusta**: en NORMAL y EASY tiene menos vida y descansa más.

**Lo que decidí yo, por si quieres otra cosa:**

- Lo sellado se conserva al continuar tras GAME OVER, y se borra al salir de la etapa.
- Al empezar la tercera fase de The Heart, Aria recupera la vida.
- Con los ocho fragmentos sale el final secreto en vez del normal. El teclado se toca también andando. Start salta el final hasta la melodía de la partida, menos mientras se toca el teclado.

**Lo que queda, si quieres:**

1. Retocar la dificultad con lo que notes al jugar. Al borde del objetivo quedan los jefes 1, 10 y 11, duros en NORMAL; en EASY, Echo y The Heart los gana siempre hasta el robot torpe.
2. The Maestro (nivel 10) devuelve a su segunda fase a quien muere en ella. The Heart ya no lo hace.
3. La ROM va justa en los dibujos de fondo de la etapa IV y del nivel 8 (254 de 256). Los bancos 32 a 36 ya tienen más de 1 KB libre cada uno.

**Arreglado el 30 de diciembre, tras probarlo tú:**

- BREEZE: el segundo salto casi no salía. Ahora vale también recién empezada la caída y sube siempre lo mismo: de 56 maneras de pulsarlo, antes llegaban 5 a la altura prometida y ahora 52.
- Nivel 1: las copas de los árboles parecían plataformas y no lo eran. Ya se pisan, y las dos de antes del jefe llevan cristales. También los pilares y los tubos de los niveles 1 y 5.
- Nivel 2: el corazón de encima de la salida pedía un traje que se consigue en el nivel 7 y tenía debajo unos espinos que parecían un balcón y mataban. Ya no hay espinos: con BREEZE se sube del escalón a una repisa y de ahí al corazón. Los demás espinos del nivel son ahora púas altas, que no se confunden con nada.
- Nivel 4: el dintel de la puerta del jefe también se pisa.
- LEAP: el salto alto pedía ARRIBA y A a la vez y gastaba barra; con A sola salía el salto de siempre, y parecía que el traje no hacía nada. Ahora basta con mantener A, y es gratis: 9 bloques en vez de 3.
- Vidas sin fin: la cápsula de delante de cada jefe da una vida a quien llega con la barra llena, y volvía a salir cada vez que Aria moría. Ahora solo la da si aún no ha muerto en ese nivel.
- Nivel 4, primer foso: el viento es de un ventilador, que se para disparándole con la voz ICE, y el juego no lo decía. Ahora, si un ventilador te empuja con otra voz puesta, el marcador avisa: `SHOOT THE FAN WITH ICE`.

**Sin comprobar**: la consola de verdad, el sonido a oído (tampoco las canciones nuevas), PAL, y una persona jugando los niveles 5 a 10, el nivel oculto y los finales, o en EASY y HARD. Hasta ahora los números de dificultad de los jefes salen de robots.

### Lo que aprendí en la fase 9

- Pasar todas las pruebas no quiere decir que se vea bien. La etapa II cruzaba y se vencía, y era un pasillo negro: hizo falta una segunda pasada solo de decorado, con la lista de lo que faltaba. De paso bajó el parpadeo del 22 al 12 % en casi toda la etapa.
- La cadena de la campana no llegaba a la campana y una cuerda rompía el dibujo del fondo del Corazón. Ninguna prueba lo veía; una foto, sí.
- Con BREEZE, una puerta «de altura» no cierra nada. En Lacrimosa el agua mueve cosas que tapan el paso en vez de dejar saltar más.
- Un robot que evita vaciar la barra porque se vuelve a llenar no mide nada: hay que decirle que cambiar de fase es un avance.
- Al juntar copias, antes que nada, los finales de línea iguales.

### Lo que aprendí en las fases 7 y 8

- **Lo que parece que se pisa, se pisa.** Lo encontraste tú jugando, dos veces: las copas de los árboles del nivel 1, que eran aire, y los espinos del principio del nivel 2, que llevaban el naranja de los balcones y mataban. Ninguna prueba lo ve. En los niveles 8, 9 y 10 había cinco sitios así y se arreglaron mirando las fotos.
- Un premio que aún no se puede coger no lleva una trampa delante. Si está a la vista y pide un traje de más adelante, quien lo intenta falla y ya está.
- **Una puerta que pide una voz tiene que decir cuál.** El primer ventilador del nivel 4 parecía un fallo del juego: el robot sabía la respuesta y por eso ninguna prueba se quejó. El aviso está hecho para los ventiladores (`hint_show`, en `src/suits.asm`); las demás puertas dependen todavía del texto que sale al vencer al jefe anterior.
- El robot que falla la mitad de las veces es quien dice si un jefe vale. A Echo le ganaba siempre, en 15 segundos, y al Maestro también. Ahora le gana 1 de 20 a cada uno, y el que no falla sigue ganando casi siempre.
- El parpadeo se arregla mirando qué enemigos comparten la línea del suelo, tramo a tramo (`build/relevo/bichos.py`). En el nivel 9 bastó con subir al cantor y a un guardia a las galerías: del 45 % de los cuadros al 18.
- Al endurecer a un jefe hay que mirar otra vez a quien no se mueve. Subida a una punta del órgano, Aria ganaba sin hacer nada.
- Con seis voces y cuatro trajes, el explorador que busca caminos se pierde en su propia cuenta. Se le da solo lo que el nivel pide.

### Lo que aprendí en las fases 1 a 5

- Los agentes clavan los números del plan. Donde fallan es en lo que se mueve: en la intro, los muertos que andaban parecían bichos, y los cambié por guardianes. Hay que mirar sus animaciones.
- Sus pruebas son buenas pero no completas. De 35 cambios que hice a propósito en sus escenas se les escaparon tres.
- Las notas sueltas tienen que estar en el tono de la canción que suena debajo. Las del coro de la intro no lo estaban.
- Los enemigos puestos en la misma fila parpadean. En los niveles provisionales, que son llanos, entre el 17 y el 44 % de los cuadros pasan de 8 sprites en una línea, y el límite es el 22 %. El peor es el 7, el de las prensas.
- Dos órdenes que construyen a la vez en la misma carpeta se estropean la una a la otra. En copias distintas no hay problema.
- En el nivel 3, las primeras pruebas de los agentes notaron 9 de 24 cambios en los enemigos y 8 de 22 en el jefe. Probaban los números y casi nada de lo que se ve: posturas, avisos, animación. Con una segunda ronda llegaron a 22 y a 23. Ahora los encargos lo piden desde el principio.
- El mapa llegó pasando todas las pruebas, y aun así hubo que retocarlo mirando las fotos: columnas cortadas, enemigos encima de un adorno, piedra del mismo azul que el hielo. Eso no lo ve ninguna prueba.
- El explorador que comprueba que una puerta pide su voz tenía un punto ciego: no veía que a la vida del tramo 5 se llegaba con un salto recto hacia arriba. Lo descubrió un cambio a propósito, y está arreglado.
- Un modelo local pequeño no puede con un encargo de ensamblador. En la fase 4 probé con dos agentes: siete vueltas por pieza, a once minutos cada una, y ninguna pasó sus pruebas, ni con el código casi escrito en el encargo. Lo mismo, escrito por mí de una vez, construyó casi a la primera.
- Lo que separa un encargo que sale de uno que no es que no quede nada por decidir. El de los jefes llevaba cuatro páginas con todos los números y volvió terminado.
- Los enemigos de verdad cambian el mapa. Con los provisionales pasaba todo; con los buenos, la cabra del puente alcanzaba a Aria nada más reaparecer en la última baliza. Hay que repetir `--mapa` con ellos puestos.
- Cuatro cosas en la misma fila ya parpadean. En esa baliza estaban a la vez la cabra, el Surge, la baliza y el corazón, y a la consola no le caben más de 8 sprites por línea. Lo encontró la prueba de los dibujos, y se arregló subiendo el Surge dos bloques. Las cápsulas del mapa flotan.
- Una prueba de lo que se ve encuentra código que no sirve. El paraguas que se lleva el viento daba vueltas con un reflejo, y su dibujo es simétrico: no se movía nada.
- Con dos disparos en el aire, el motor solo recordaba el último que había movido. El especial de ICE podía no derribar al jefe del nivel 4 si quedaba un toque volando. Ahora se apunta con qué se da cada golpe (`boss_by`).
- Quien prueba no debe ser quien escribe. En la fase 5 programé yo los doce enemigos y el agente escribió sus pruebas leyendo el plan. Encontró un buzo que atacaba a quien estaba un píxel más arriba de la cuenta, y yo ya lo había dado por bueno.
- El robot que no falla no dice si un jefe es fácil, porque gana siempre. Haciéndole equivocarse la mitad de las veces salen las diferencias: la Centinela Azul era la más fácil de los jefes del 3 al 7, y le quité un tercio del descanso.
- A la pantalla sube una columna de bloques por cuadro. Con las tres prensas a su aire, una subía mientras otra caía y las dos se veían partidas. Se arregló con el ritmo, no con el motor.
- Las rutas del README de los niveles 1 y 2 seguían hablando de drones y andantes que la fase 1 había quitado. Salió al ponerlas al lado del mapa. Las de los niveles nuevos se escriben con la imagen delante.
