# CRIMSON REQUIEM: plan de los niveles 3 a 10

Al día a 29 de diciembre de 2026. **Están hechas las fases 0 a 5**: el cartucho nuevo, las seis voces con su menú, las tres dificultades, los enemigos nuevos de los niveles 1 y 2, la intro, la contraseña, toda la música y los niveles 3 a 7 con sus jefes. **La siguiente es la 6, el reloj de la música y los niveles 8 y 9.** Para retomarlo basta con pedir «sigue con la fase 6»; los pasos están en la sección 14.

Yo diseño, hago el motor, integro y pruebo; agentes Sonnet dibujan y programan los niveles.

Palabras que uso en todo el documento:

- **Voz**: un modo de Aria. En pantalla se llaman CRIMSON, FIRE, ICE, WIND, THUNDER y WATER, y uso esos mismos nombres para los elementos de los enemigos.
- **Toque**: pulsar B. **Especial**: mantener B un segundo y soltar.
- **Bloque**: 16 píxeles. **Tramo**: 16 bloques, una pantalla de ancho. Cada nivel tiene 12, numerados del 0 al 11.
- **Cuadro**: 1/60 de segundo.

## 1. Resumen

Aria no tiene elemento propio, y por eso puede llevar las voces de otros. De esa idea salen la historia, los modos y el orden de los niveles: cada jefe libera una voz, y esa voz es la que hace falta en el nivel siguiente.

![Mapa del recorrido, del bosque al órgano](docs/plan/mapa.png)

| Nivel | Lugar | Elemento | Jefe | Débil a | Qué ganas |
|---|---|---|---|---|---|
| 1 | The Automaton Forest | ninguno | The Crimson Sentinel | nada | nada. Ya se juega |
| 2 | The Iron Cathedral | ninguno | The Black Sentinel | nada | **FIRE**. Ya se juega |
| 3 | The Frozen Crypt | ICE | The Pale Sentinel | FIRE | **ICE**. Ya se juega |
| 4 | The Howling Pass | WIND | The Jade Sentinel | ICE | **WIND**. Ya se juega |
| 5 | The Storm Spires | THUNDER | The Amber Sentinel | WIND | **THUNDER**. Ya se juega |
| 6 | The Drowned Aqueduct | WATER | The Azure Sentinel | THUNDER | **WATER**. Ya se juega |
| 7 | The Ember Foundry | FIRE | The Smith | WATER | más vida. Ya se juega |
| 8 | The Clockwork Gallery | todos | The Metronome | cambia | carga más rápida |
| 9 | The Crimson Keep | todos | Echo | cambia | la voz de Aria |
| 10 | The Requiem Engine | todos | The Maestro y su órgano | cambia | el final |

Lo que pediste y dónde está:

| Petición | Sección |
|---|---|
| Historia e intro como la de Mega Man | 2. La intro ya está en el juego |
| Modos de Aria como en The Krion Conquest | 3. En el juego: la partida entrega ya las cinco que se ganan |
| Start para elegir elemento | 3. En el juego |
| Enemigos con daño por elementos | 4. En el juego |
| Niveles 3 a 10 con sentido | 5 y 7. Del 3 al 7 ya se juegan; faltan el 8, el 9 y el 10 |
| Más tipos de enemigos en cada nivel | 7: seis por nivel y 56 en todo el juego: los cuatro clásicos, cinco versiones suyas y 47 nuevos. Los de los niveles 1 a 7 ya están |
| Niveles de dificultad | 6: EASY, NORMAL y HARD. En el juego |
| Contraseñas | 6: son melodías de ocho notas. En el juego |
| Final secreto | 2. Se hace en la fase 7 |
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
| 2 | El Maestro delante del órgano | `THE MAESTRO WANTED A SONG`<br>`THAT NEVER ENDED.`<br>`HE BUILT THE REQUIEM ENGINE.` | El Maestro quería una canción que no terminara nunca. Construyó el Motor del Réquiem. | 7 |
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

Por hacer, en la fase 7. Su música ya está escrita.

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
- **Con los ocho**, el juego no acaba al caer The Heart. El teclado del nivel 10 tiene ocho teclas, de do a do. La página enciende la que toca y Aria la pisa. No hay enemigos ni tiempo, y no se puede perder. Al terminar, la tarjeta final dice REQUIEM a secas, y es la única escena de día de todo el juego.

| Texto en pantalla | En español |
|---|---|
| `HE DIED A HUNDRED YEARS AGO.`<br>`HE WAS AFRAID OF THE END.` | Murió hace cien años. Le daba miedo el final. |
| `HE TORE OUT THE LAST PAGE`<br>`SO THE SONG COULD NOT END.` | Arrancó la última página para que la canción no pudiera acabar. |
| `NOW ARIA HAS IT.`<br>`SING IT TO HIM.` | Ahora la tiene Aria. Cántasela. (Aquí se juega) |
| `THE LAST NOTE FADED.`<br>`THE BATON FELL.` | La última nota se apagó. La batuta cayó al suelo. |
| `REST NOW.`<br>`THE SONG IS OVER.` | Descansa. La canción ha terminado. |
| `THE VALLEY SLEPT THAT NIGHT.`<br>`AND THE SUN CAME UP.` | El valle durmió esa noche. Y salió el sol. |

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

Hecha en la fase 2. Al terminar cada nivel, y en cada GAME OVER a partir del nivel 2, Aria canta ocho notas. Salen escritas en el pentagrama y también con números, del 1 al 8, para copiarlas sin saber música. En CONTINUE se cantan de vuelta: izquierda y derecha cambian de nota, arriba y abajo la suben o la bajan, y suena al momento.

Guarda el nivel, la dificultad y los fragmentos de la última página. Las voces, las celdas de vida y la carga rápida salen del nivel. Las vidas vuelven a 3.

Equivocarse en una o dos notas se detecta siempre, y la melodía se queda en pantalla para corregirla. Lo comprobé con las 3 066 partidas posibles: de las 247 135 maneras de cambiar una nota o intercambiar dos, ninguna da otra partida válida. Una melodía inventada acierta una vez de cada 5 472.

Al terminar el juego la melodía deja empezar en cualquier nivel, para recoger los fragmentos que falten y volver a por el final.

## 7. Los niveles

Las imágenes son bocetos, no capturas. Están hechos con el arte del juego y respetan los límites de la consola: 256 dibujos de fondo, cuatro paletas de fondo y cuatro de sprites, y 8 sprites por línea. En las tablas, la letra es la que se escribe en el mapa, ★ es una baliza, y la vida y el fragmento llevan entre paréntesis la voz que piden.

Cada boceto está también como texto, en el formato del juego, en `docs/plan/bocetos/`: los bloques en `tiles{N}.txt` y los enemigos en `sprites{N}.txt`. De ahí parte cada agente.

Las líneas «Medidas» dan el tamaño y la velocidad con los que calculé que todo se esquiva sin voces. Si una cambia, hay que rehacer la cuenta: Aria corre a 2,125 px por cuadro, mide 10 px de ancho y tarda 6 cuadros en agacharse. Saltando pasa 33 cuadros por encima de algo de 16 px de alto, 27 si mide 28 y 24 si mide 32.

Las paletas van en el código de color de la NES. Las que no aparecen son iguales en todos: `fondo 3` es el marcador (`0F 16 30`), `sprites 0` es Aria con sus disparos de CRIMSON, FIRE, WIND y THUNDER (`0F`, el color de la voz y `37`), y `sprites 1` son los cristales, los corazones y los disparos de ICE y WATER (`16 2C 30`).

### Niveles 1 y 2: enemigos nuevos

Hecho en la fase 1. Los dos usaban los mismos cuatro enemigos. El 1 sumó dos y el 2 cambió los andantes y los drones por cuatro propios de la catedral. El recorrido y los jefes no cambiaron.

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
| 2 | D T W | D W (+N) | D W | N O |
| 3 | T W | T N | D | Q (+O) |
| 4 | D E | D E | T W | T X |
| 5 | D W | O W | W W | N X |
| 6 | E T | E T (+D) | E T | E T |
| 7 | D T | O T | D | Q (+N) |
| 8 | T W | N W | D D | O O |
| 9 | D T | D T (+O) | T | T (+O) |
| 10 | E | E | D E | O E |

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
| 8 | Muro de hielo doble con un guardián detrás. Al derretirlo, se te echa encima. | E | W | FIRE |  |
| 9 | Bajada larga que resbala, con un andante y un guardián delante y un sudario a la espalda. Foso de 2 al final; el Surge está justo antes. | W E X |  |  | Surge |
| 10 | Antesala con cápsula. La puerta del jefe es de hielo. |  |  | FIRE | ★3, cápsula |
| 11 | Arena de suelo helado, sin desniveles. |  |  |  |  |

**Jefe: The Pale Sentinel.** Elemento: ICE. Débil a: FIRE. Vida: 48. Premio: la voz ICE.

Arena de suelo helado: sin FIRE puesta, frenar cuesta.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Aliento bajo: una nube de 16 px de alto cruza el suelo | inspira 30 cuadros | saltarla; sobran 13 cuadros |
| Tres carámbanos | tres sombras en el suelo, 36 cuadros | salir de la sombra, 24 px como mucho |
| Derrape, copiado del de Aria | se agacha 30 cuadros | saltarlo; sobran 13 cuadros |

**Medidas del jefe.** El aliento, 16 px de alto y 48 de ancho; el derrape, 28 de alto y 32 de ancho. Los dos van a 3 px por cuadro.

**A media vida.** Caen cinco carámbanos y siempre dejan un hueco de 48 px. Uno se queda clavado como bloque de hielo: frena su derrape y sirve de escalón.

**Dibujos nuevos.** Suelo y bloque de hielo, carámbano, columnas con escarcha, tumbas y vidriera rota. Fondo casi negro para que el hielo resalte. Los seis enemigos gastan 38 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `01 21 31`; fondo 1 `0F 00 10`; fondo 2 `0C 1C 2C`; sprites 2 `0F 00 27`; sprites 3 `0F 2C 30`.

**Música.** Lenta (tempo 9), arpegios agudos como cristal. El bajo lleva las cuatro primeras notas del Dies irae.

### Nivel 4: The Howling Pass

Hecho en la fase 4. La imagen es el boceto de partida.

Números que el plan no daba: el dron cometa quita 3 y los demás enemigos 2. La polilla despierta a 96 px, el fuelle a 112 y la cabra a 80, y los tres descansan antes de repetir: 60, 45 y 30 cuadros. El cardo encendido arde 40 cuadros y, a la mitad, prende a los que tenga a 32 px. Del jefe, el cuerpo quita 4, y las plumas y el remolino 3. Sube a 4 px por cuadro y cae a 6. Las plumas van a 3, con 48 cuadros entre la baja y la alta, y el orden cambia de un vendaval al siguiente. Si un especial de ICE lo derriba, se queda clavado 80 cuadros en vez de 40.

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
| 7 | Prado cercado, con una cabra de hierro, un cardo y una veleta en lo alto. | X Y Q |  |  | ★2 |
| 8 | Tres islotes a 5 bloques. El viento cambia de sentido cada 3 segundos: se espera y se salta a favor. Con uno de los cambios entra una polilla. | N | N |  |  |
| 9 | Puente estrecho con un fuelle, un dron y otra cabra, que se puede tirar abajo. Surge al final. | O D X |  |  | Surge, fragmento (ICE) |
| 10 | El viento se calma. Cápsula y puerta. |  |  |  | ★3, cápsula |
| 11 | Cumbre con dos plataformas a 3 bloques del suelo. |  |  |  |  |

**Jefe: The Jade Sentinel.** Elemento: WIND. Débil a: ICE. Vida: 48. Premio: la voz WIND.

Cumbre con dos plataformas a 3 bloques del suelo.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Picado | silba 30 cuadros y marca el sitio | apartarse. Se queda clavado 40 cuadros: es el momento de pegarle |
| Vendaval con plumas a dos alturas | el viento cambia 30 cuadros antes | saltar la pluma baja, agacharse con la alta |
| Remolino de 32 px a ras de suelo | gira 30 cuadros en el sitio | saltarlo; sobran 11 cuadros |

**Medidas del jefe.** El remolino, 32 px de alto y 16 de ancho, a 2 px por cuadro.

**A media vida.** Dos remolinos, uno por cada lado, con 50 cuadros entre el primero y el segundo. Un especial de ICE lo derriba en pleno vuelo.

**Dibujos nuevos.** Molino con aspas, ventilador, puente de cuerda, tejas y trampilla de madera. Cielo violeta, con la tormenta del nivel 5 al fondo. Los seis enemigos gastan 32 de los 60 dibujos de sprite.

**Lo que comparten el mapa, los enemigos y el jefe.** Ya está hecho en `src/world4.asm`, `assets/level4.txt` y `assets/art/tiles4.txt`; nadie lo cambia por su cuenta.

- El viento que cambia de lado sopla donde haya un bloque de clase `gust_level`: 180 cuadros a la derecha y 180 a la izquierda. En los tramos 10 y 11 calla. `wind_dir` dice hacia dónde y `wind_left`, cuántos cuadros faltan para el cambio.
- `wind_at` dice qué viento hay en un punto, sea ráfaga, corriente o ventilador en marcha. Con él se mueven el cardo y el dron. Un cardo solo rueda si el aire por el que rueda es de viento.
- Las rayas del viento son sprites que pinta `bank_draw` mientras Aria está en un bloque de viento. Los adornos que caigan dentro de una zona de viento llevan su misma clase: con `air`, el viento se corta al pasar por delante.
- El fuelle mide 24 × 32 y ocupa dos bloques de alto. Empuja hacia donde mira, 1,25 px por cuadro como una ráfaga, y con ICE no mueve a quien pisa suelo. La viga del fragmento va cinco bloques por encima del puente: desde el suelo se sube a tres, y desde el fuelle congelado, a cinco.
- La polilla no se ve donde está su letra: esa celda solo dice cuándo despierta.
- La arena tiene el suelo en la fila 11, dos plataformas en la fila 8 (columnas 4 a 6 y 9 a 11) y una pared en la columna 15. Su aire, de la fila 2 a la 10, es `gale`, un `gust_level` sin dibujo: el jefe mueve a Aria escribiendo `gust_dir` (0 calma, 1 a la derecha, 2 a la izquierda).

**Paletas.** Color de fondo `04`; fondo 0 `07 17 27`; fondo 1 `0F 00 10`; fondo 2 `0F 03 13`; sprites 2 `0F 00 27`; sprites 3 `0F 1A 3A`.

**Música.** Tempo 7, bajo al galope y melodía de notas largas, como un silbido.

### Nivel 5: The Storm Spires

Hecho en la fase 4. La imagen es el boceto de partida.

Números que el plan no daba: los enemigos quitan 2 al tocarlos, y el arco de la barrera, 3. El operario suelta la llave cuando tiene a Aria a 24 px y descansa 60 cuadros. El nubarrón y el búho la ven a 112 px. El búho descansa 60 cuadros después de llamar al rayo; el paraguas pasa 45 clavado en el suelo antes de volver a subir. Del jefe, el cuerpo quita 4 y las tres descargas 3. El rayo al pecho va a 4 px por cuadro y los que caen del cielo duran 12 cuadros. Entre ataque y ataque anda para quedarse a unos 100 px de Aria.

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
| 0 | Primera azotea. Hueco de 7 con un foso de 3 debajo: si fallas, vuelves a subir por donde viniste (la pared de enfrente mide 4). Una línea de cristales dibuja el planeo. |  |  | WIND |  |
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

**Jefe: The Amber Sentinel.** Elemento: THUNDER. Débil a: WIND. Vida: 48. Premio: la voz THUNDER.

Azotea cerrada por barandillas, dividida en cinco columnas de 48 px.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Rayos en las columnas 1, 3 y 5, o en la 2 y la 4 | las columnas parpadean 36 cuadros | la segura está siempre al lado; sobran 13 cuadros |
| Rayo al pecho | el brazo brilla 24 cuadros | agacharse |
| Suelo cargado durante 24 cuadros | zumba 48 cuadros | saltar: el salto dura 40 |

**A media vida.** Dos descargas seguidas en el suelo, con 22 cuadros entre una y otra. Se pasan con dos saltos o con un solo planeo.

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
| 5 | Dos rutas. Por la superficie, de islote en islote con una rana; por el fondo, más corta, una almeja y una anguila. A la vida se llega planeando desde la compuerta alta. | Y X O |  |  | vida (WIND) |
| 6 | Un cable roto electrifica el agua 1 de cada 3 segundos. Hay bloques secos donde esperar. |  | O |  |  |
| 7 | Dos cangrejos de hierro: el caparazón es bajo, así que se dispara agachada o con THUNDER. | N N | Y |  | ★2 |
| 8 | Tres compuertas seguidas. Cada conductor abre la siguiente y suelta un enemigo: una rana, un cangrejo y el primer buzo. | Y N Z |  | THUNDER |  |
| 9 | Corriente que empuja hacia atrás, con una medusa, una almeja y un buzo esperando al final con el ancla. Surge al fondo. | Q X Z |  |  | Surge |
| 10 | Antesala seca con cápsula. |  |  |  | ★3, cápsula |
| 11 | Arena medio inundada, con dos plataformas secas. |  |  |  |  |

**Jefe: The Azure Sentinel.** Elemento: WATER. Débil a: THUNDER. Vida: 48. Premio: la voz WATER.

Arena medio inundada, con dos plataformas secas.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Arpón a la altura de Aria | apunta 30 cuadros | saltar o hundirse |
| Cuatro burbujas que suben despacio | se hinchan 24 cuadros | reventarlas con un toque |
| Embestida bajo el agua | burbujas 30 cuadros | subir a una plataforma |

**A media vida.** Una corriente empuja medio píxel por cuadro y cambia de lado con cada ataque.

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

**Jefe: The Smith.** Elemento: FIRE. Débil a: WATER. Vida: 48. Premio: dos celdas de vida más (de 16 a 20 puntos).

La forja, con una prensa colgada sobre el centro.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Martillazo con ondas a los dos lados | levanta el martillo 36 cuadros | saltar la onda; sobran 22 cuadros |
| Tres bolas de escoria que dejan brasas 2 segundos | las saca del horno 30 cuadros | moverse entre ellas; WATER las apaga |
| Prensa | sombra en el suelo, 40 cuadros | salir de la sombra; sobran 20 cuadros |

**Medidas del jefe.** La onda, 16 × 16, a 2,5 px por cuadro. La sombra de la prensa, 32 px. El tercio que se pone al rojo, 75.

**A media vida.** Los dos tercios laterales del suelo se ponen al rojo por turnos, con 48 cuadros de aviso. Cruzar uno cuesta 35.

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
| 6 | Lava de 9 bloques con techo bajo y un ventilador que te echa de las rocas: WATER e ICE. Al otro lado hay un bloque con una estrella, que no es un bloque. | X |  | WATER, ICE |  |
| 7 | Esfera de reloj: las agujas son plataformas que avanzan en cuatro pasos. En el centro gira una bailarina. | Z | Q |  | ★2, fragmento (sin voz) |
| 8 | Cuarto de los juguetes, sobre una cinta: dos cajas de sorpresas, un ratón y un cuco. | X X Y Q |  |  |  |
| 9 | Reja a la vista al otro lado de un hueco de 7: THUNDER la abre desde aquí y WIND cruza. Al llegar, una bailarina y un soldado guardan el Surge. | Z O |  | THUNDER, WIND | Surge |
| 10 | Antesala con cápsula. El tictac se acelera. |  |  |  | ★3, cápsula |
| 11 | Arena llana; el péndulo la barre por encima del suelo. |  |  |  |  |

**Jefe: The Metronome.** Elemento: cambia cada 4 compases. Débil a: la voz que vence al elemento de turno. Vida: 48. Premio: el disparo se carga en 40 cuadros en vez de 60.

Arena llana. El color del jefe dice su elemento y una campana avisa 48 cuadros antes del cambio.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Péndulo que barre a 20 px del suelo | su sombra pasa un compás antes | agacharse: Aria mide 14 px agachada |
| Dos ruedas dentadas que rebotan | giran 30 cuadros en el sitio | saltarlas; sobran 15 cuadros |
| Campanada con ondas a los dos lados | levanta el mazo 36 cuadros | saltar la onda; sobran 22 cuadros |

**Medidas del jefe.** Las ondas de la campanada, 16 × 16, a 2,5 px por cuadro. Las ruedas, 16 × 16, a 1,5.

**A media vida.** El compás baja de 96 a 80 cuadros, música incluida.

**Dibujos nuevos.** Engranajes de tres tamaños, esfera de reloj, barricadas y péndulo. Es el nivel más justo de espacio: el boceto usa 203 de los 256 dibujos de fondo. Los seis enemigos gastan 44 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `07 17 28`; fondo 1 `0F 00 10`; fondo 2 `08 07 18`; sprites 2 `0F 00 27`; sprites 3 `0F 12 31`. El jefe usa `sprites 3`, que toma el color de su elemento.

**Música.** Tempo 6 con tictac continuo. Las plataformas siguen esta música, así que se escribe antes que el nivel.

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
| `X` | Espejo | ninguno | 1 especial | No ataca, pero te devuelve los toques. Lo rompe un especial de cualquier voz. Prepara el combate contra Echo. |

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

**Jefe: Echo.** Elemento: cambia para vencer a tu voz. Débil a: la voz que vence a la suya. Vida: 48. Premio: su propia voz, que en el último combate hace sonar las cinco a la vez.

Salón del trono, llano. Echo es el Centinela Carmesí del nivel 1, reconstruido. Estaba hecho para guardar la voz de Aria y la oyó durante aquel combate: por eso la copia. Cada 5 segundos canta la voz que vence a la tuya, con 40 cuadros de aviso, y entonces te toca cambiar a ti. Contra CRIMSON se queda sin elemento.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| Dispara al pecho | levanta el brazo 20 cuadros | agacharse |
| Derrapa | se agacha 24 cuadros | saltarla; sobran 13 cuadros |
| Disparo cargado | brilla 45 cuadros | saltarlo |

**Medidas del jefe.** El derrape es el del nivel 3: 28 px de alto y 32 de ancho, a 3 px por cuadro.

**A media vida.** Usa el especial de la voz que esté cantando: embestida, escarcha, torbellino, rayos u ola.

**Dibujos nuevos.** Tapices, vidrieras, urnas, lámparas, alfombra y campana. Los seis enemigos gastan 46 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `05 16 26`; fondo 1 `0F 00 10`; fondo 2 `06 15 27`; sprites 2 `0F 00 27`; sprites 3 `0F 16 27`. `sprites 3` cambia con cada campanada.

**Música.** El tema del título, más lento y con sonido de órgano (tempo 9): Aria vuelve a casa.

### Nivel 10: The Requiem Engine

![Boceto del nivel 10](docs/plan/nivel10.png)

Detrás del trono está el órgano. Todo lo robado en los niveles anteriores termina aquí.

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
| 6 | Hueco de 8 sobre el fuelle mayor. Al otro lado marca el compás la primera batuta. | X | N | WIND |  |
| 7 | Calla el segundo canal. Lava de la caldera, 9 bloques con techo bajo, y un fuelle que empuja fuera de las rocas. | Q |  | WATER | ★2 |
| 8 | Dos rejas con sus conductores. Tras la primera cantan tres coristas; tras la segunda hay un guardia. | Y Y Y E |  | THUNDER |  |
| 9 | Último pentagrama, con una nota, una batuta y dos coristas. Ya solo suenan la melodía y el bajo. | N X Y Y |  |  | Surge |
| 10 | Calla el tercer canal y queda el bajo. Dos cápsulas. |  |  |  | ★3, 2 cápsulas |
| 11 | El teclado mayor. El Maestro dirige desde el balcón, con cinco tubos detrás. |  |  |  |  |

**Jefe: The Maestro y The Requiem Engine.** Elemento: cambia. Débil a: según la fase. Vida: 32 + 5 × 8 + 24. Premio: el final.

El teclado mayor, con cinco tubos detrás. Son tres fases con su propia vida. Entre fase y fase cae una cápsula, y si mueres vuelves a la fase en la que estabas.

| Ataque | Aviso | Cómo se esquiva sin voces |
|---|---|---|
| **The Maestro** (32, sin elemento). Lanza notas por tres de las cinco líneas | las líneas brillan 30 cuadros | agacharse o saltar, según el dibujo. Tras cada frase baja al teclado 90 cuadros: ahí se le pega |
| **The Requiem Engine** (5 tubos de 8). El tubo que suena se enciende con su elemento 4 segundos, y solo ese recibe daño; el doble si llevas la voz que lo vence | el tubo vibra 36 cuadros | cada uno ataca con lo más sencillo de su nivel: llama, carámbano, ráfaga, rayo o burbujas |
| **The Heart** (24). Un anillo de notas cada 96 cuadros, con un solo hueco | el hueco brilla 48 cuadros, a 64 px como mucho | meterse en el hueco; sobran 18 cuadros |

**La última fase.** En la fase del corazón Aria canta con las cinco voces: se vuelve blanca, todo pega doble y la barra no baja.

**Dibujos nuevos.** Tubos dorados, teclado, pentagrama y fuelles. Los seis enemigos gastan 42 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `07 27 37`; fondo 1 `0F 10 30`; fondo 2 `05 06 16`; sprites 2 `0F 00 27`; sprites 3 `0F 16 27`. `sprites 3` alterna entre naranja y verde (`0F 1A 3A`) con las notas. En el combate, `sprites 2` pasa a `05 15 37`, el Maestro, y `sprites 3` toma el color del tubo que suena.

**Música.** El Dies irae completo. En el combate final se junta con el tema de Aria.

## 8. El motor

Hecho en las fases 0 y 1. El cartucho anterior no daba para más: los cuatro bancos de gráficos estaban ocupados y los dos niveles compartían la misma tabla de 256 bloques.

| | Antes | Ahora |
|---|---|---|
| Cartucho | CNROM (mapper 3), 32 KB de programa y 32 KB de gráficos | MMC3 (mapper 4), 256 KB y 256 KB. Es el de Mega Man 4 y Super Mario Bros. 3 |
| Marcador | el programa esperaba a que la pantalla llegara a la línea 31 | la consola avisa con una interrupción; se ahorran unas 45 líneas de proceso por cuadro |
| Mapa | en ROM | se copia a la RAM del cartucho, para poder derretir, hacer roca o abrir rejas |
| Enemigos y jefe | todos en el mismo código | cada nivel lleva los suyos: un banco de 8 KB para el mapa y los enemigos, y otro para el jefe |
| Gráficos | 256 bloques y 128 objetos entre todos los niveles | por nivel: unos 145 dibujos de fondo, 60 de enemigos y 64 de jefe |

Qué hay en cada parte de la memoria y cuánto está gastado. Cada banco tiene 8 192 bytes:

| Dirección | Qué hay | Gastado |
|---|---|---|
| `$6000-$7FFF` | la RAM del cartucho: el mapa del nivel y los bloques cambiados | |
| `$8000-$9FFF` | voces, bloques, ayudas de los enemigos y menú | 5 165 |
| `$8000-$9FFF` | la música, mientras suena: tres bancos | 8 022, 7 990 y 2 087 |
| `$8000-$9FFF` | los dibujos de las escenas: cuatro bancos | 3 840, 528 y dos vacíos |
| `$A000-$BFFF` | el nivel, con su mapa y sus enemigos | 5 627 el 1, 5 551 el 2, 5 526 el 3, 5 955 el 4, 5 924 el 5, 5 205 el 6, 5 730 el 7 |
| `$A000-$BFFF` | el jefe | 1 249 el de los dos primeros, 1 466 el del 3, 1 523 el del 4, 1 399 el del 5, 1 508 el del 6, 1 706 el del 7 |
| `$A000-$BFFF` | las pantallas, la historia y la contraseña | 6 748 |
| `$C000-$FFFF` | el motor, siempre a la vista: Aria, disparos, colisiones, marcador y sonido | 10 658 de 16 344 |

De los 256 KB de gráficos se usan 120. Antes de empezar el nivel 3 monté los ocho que faltaban con sus bocetos para ver si cabía todo, y se queda en 144.

Los sprites van en dos mitades de 64 dibujos. Una es común: 32 para Aria, que tiene dos bancos y se turnan según la pose, y 32 para los objetos y los disparos de la voz puesta. La otra es de los seis enemigos del nivel, y en la arena pasa a ser del jefe. En el nivel que más, los bocetos gastan 46 de los 60 que hay para enemigos.

Los bloques con efecto (hielo, ráfagas, ventiladores, agua, lava, cintas, conductores, rejas...) están hechos y se prueban en la sala. La lista, con el nombre que lleva cada uno en el mapa, está en `docs/NIVELES.md`.

### Lo que le falta

| Para el nivel | Ya está | Falta |
|---|---|---|
| 8 | las plataformas `M`, para engranajes y agujas. El elemento de un enemigo o de un jefe se puede cambiar en marcha | un reloj que siga a la música: en qué cuadro del compás va (de 0 a 95) y qué compás es. Empieza con la canción, se para en el menú y el jefe lo baja a 80 |
| 9 | los conductores en orden, con `grates_own`, `lit_col` y `lit_row` | el espejo, que devuelve un toque como bala enemiga |
| 10 | la vida del jefe a medida, con `boss_life` | callar canales de la música, tres barras de vida seguidas, el modo blanco (daño doble y especiales gratis) y sitio para los finales: en el banco de la historia quedan 1 444 bytes, así que parte de `story.asm` tiene que irse a otro |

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
| 6. | **la siguiente** | el reloj de la música y los niveles 8 y 9 | yo y Sonnet | hasta el 9 |
| 7. | pendiente | nivel 10, combate final y los dos finales | yo y 5 Sonnet | el juego completo |
| 8. Ajuste | pendiente | los números de cada dificultad y una revisión completa | yo, con lo que notes al jugar | la versión final |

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
| Idioma de los textos | inglés | español: hay que añadir la Ñ y las tildes a la fuente y reescribir los textos, que ya están hechos. Cuanto más tarde, más cuesta |
| Los enemigos de los niveles 1 y 2 | cambiaron: el 1 sumó dos y el 2, cuatro | volver a los mismos cuatro en los dos |
| El segundo mando | no hace nada | mueve una luz que acompaña a Aria y dispara de uno en uno. Eso sí cabe: lo probé, no se pierde ningún cuadro y el parpadeo sube en el nivel 1 del 20 al 25 % de los cuadros |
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

Sin comprobar: consola real, el sonido de oído, cuánto dura una partida completa, la dificultad de los niveles 8 a 10 y el aspecto final de sus gráficos, que son bocetos. Ninguna persona ha jugado todavía a los niveles 3 a 7, ni a EASY ni a HARD.

### Fuentes

- [The Krion Conquest en Hardcore Gaming 101](https://www.hardcoregaming101.net/the-krion-conquest/): críticas al original.
- [The Krion Conquest en Wikipedia](https://en.wikipedia.org/wiki/The_Krion_Conquest).
- [Manual de The Krion Conquest](https://archive.org/download/NESManuals/Krion%20Conquest%2C%20The%20%28USA%29_text.pdf): las seis magias y el menú de Start.
- [Las intros clásicas de Mega Man, en The Mega Man Network](https://themmnetwork.com/2010/01/21/a-look-back-at-the-classic-openings-of-mega-man/).

## 14. Cómo seguir

Basta con pedir «sigue con la fase 6». Lo que viene ahora es para quien lo haga.

### Qué hay en el proyecto para ayudar

| Para qué | Orden o archivo |
|---|---|
| Montar un nivel provisional sobre el que trabajar | `python tools/andamio.py N` |
| Saber cómo se escribe un nivel, un enemigo o un jefe | `docs/NIVELES.md` |
| Saber cómo se escribe una escena | `docs/HISTORIA.md` |
| Comprobar un nivel contra este plan | `python tests/nivel.py N`, o solo una parte con `--mapa`, `--enemigos` o `--jefe` |
| Ver sus 12 tramos en una hoja | `python tests/nivel.py N --fotos` y `build/nivelN/hoja.png` |
| Comprobar el juego entero | `python build.py` y `python tests/playtest.py` con `fceumm`, `mesen` y `nestopia` |
| Escribir las pruebas de un enemigo o de un jefe | los ayudantes de `tests/foes.py` y `tests/bosses.py` |
| Cambiar números a propósito y ver qué no nota nadie | `python tests/rompe.py cambios.txt worldN` |
| Hacer las capturas del README | `python tools/capturas.py`, o solo unas: `python tools/capturas.py nivel8 enemigo8` |
| Rehacer la página de este plan | `python docs/plan/pagina.py` |

`tests/nivel.py` lee de la sección 7 la vida y el elemento de cada enemigo y lo que lleva cada tramo. Si algo de eso cambia aquí, el juego tiene que cambiar también, o la prueba falla.

### La fase 6, paso a paso

1. En el proyecto, `python tools/andamio.py 8`, `python tools/andamio.py 9` y `python build.py`. El guion añade los niveles al final, así que van en ese orden. El juego pasa a tener nueve.
2. Lo que falta del motor (sección 8): el reloj de la música, para el nivel 8, y el espejo que devuelve un toque, para el 9. El reloj, lo primero: de él dependen los enemigos del 8 y su jefe. Si no va fino, el nivel se queda con ritmos fijos (sección 10).
3. Mirar qué comparten en cada nivel el mapa, los enemigos y el jefe, como la prensa del 7 o los rayos del 5. Eso va primero y se escribe en la sección 7, en «Lo que comparten».
4. Los mapas y el código de los enemigos, en `assets/level{N}.txt` y `src/world{N}.asm`. Ver a cada enemigo moverse en su mapa antes de darlo por bueno, y medir pronto lo que gasta: `python tests/nivel.py N --enemigos` lo dice.
5. A un Sonnet con esfuerzo medio, en una copia y de uno en uno: los dos jefes, las pruebas de los enemigos del 8 y las del 9. El encargo de los jefes lleva el diseño cerrado: cada estado con sus cuadros, cada bala con su x, su y y su velocidad, y los dibujos ya hechos y vistos. El de las pruebas lleva lo que hace cada enemigo con sus números, y pide romper el código con `tests/rompe.py` hasta que se note todo lo que un jugador vería.
6. Al llegar cada pieza, leer su código, ver una foto de cada ataque y romperla con otra tanda de cambios.
7. Repetir `--mapa` con los enemigos de verdad, y comparar a los jefes nuevos con los de antes frente a un robot que falla la mitad de sus decisiones.
8. Que «LEVEL CLEAR» diga qué se gana cuando no es una voz: las dos celdas de vida del nivel 7 y la carga rápida del 8. Hoy se notan al jugar el nivel siguiente, pero no se anuncian.
9. Pasar enteros `python tests/nivel.py 8` y `python tests/nivel.py 9`, y `python tests/playtest.py` con los tres núcleos.
10. Verlos en el emulador. Las pruebas no saben si un enemigo parece lo que es.
11. El README, con capturas. Cada nivel nuevo lleva sus líneas en `tools/capturas.py` y su sección: tres escenas, lo que trae, sus enemigos con foto, el jefe, el mapa entero y la ruta, escrita mirando ese mapa. Los pasos están en «El README», en `docs/NIVELES.md`. Si cambian las voces, los controles o las reglas, esa parte y su imagen también.
12. Poner al día `docs/NIVELES.md` con lo aprendido y la tabla de fases de este documento. Rehacer la página y hacer el commit.

La fase 7 es el nivel 10, el combate final y los dos finales. Las escenas se escriben como dice `docs/HISTORIA.md`. En el README, el final secreto se nombra pero no se enseña.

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
