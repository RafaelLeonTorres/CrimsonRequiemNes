# CRIMSON REQUIEM: plan de los niveles 3 a 10

27 de diciembre de 2026. Esto es un plan: el juego sigue como estaba. Yo diseño, hago el motor, integro y pruebo; agentes Sonnet dibujan y programan los niveles.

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
| 1 | The Automaton Forest | ninguno | The Crimson Sentinel | nada | ya está hecho; suma dos enemigos |
| 2 | The Iron Cathedral | ninguno | The Black Sentinel | nada | **FIRE**; ya está hecho y cambia cuatro enemigos |
| 3 | The Frozen Crypt | ICE | The Pale Sentinel | FIRE | **ICE** |
| 4 | The Howling Pass | WIND | The Jade Sentinel | ICE | **WIND** |
| 5 | The Storm Spires | THUNDER | The Amber Sentinel | WIND | **THUNDER** |
| 6 | The Drowned Aqueduct | WATER | The Azure Sentinel | THUNDER | **WATER** |
| 7 | The Ember Foundry | FIRE | The Smith | WATER | más vida |
| 8 | The Clockwork Gallery | todos | The Metronome | cambia | carga más rápida |
| 9 | The Crimson Keep | todos | Echo | cambia | la voz de Aria |
| 10 | The Requiem Engine | todos | The Maestro y su órgano | cambia | el final |

Lo que pediste y dónde está:

| Petición | Sección |
|---|---|
| Historia e intro como la de Mega Man | 2 |
| Modos de Aria como en The Krion Conquest | 3 |
| Start para elegir elemento | 3, con un prototipo que ya funciona en la ROM |
| Enemigos con daño por elementos | 4 |
| Niveles 3 a 10 con sentido | 5 y 7 |
| Más tipos de enemigos en cada nivel | 7: seis por nivel y 56 en todo el juego: los cuatro de hoy, cinco versiones suyas y 47 nuevos. También cambian los niveles 1 y 2 |
| Niveles de dificultad | 6: EASY, NORMAL y HARD, ya probadas en la ROM |
| Contraseñas | 6: son melodías de ocho notas |
| Final secreto | 2 |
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

Sigue el modelo de Mega Man: texto sobre imágenes, la cámara sube por un edificio hasta el héroe, arranca la música y entra el título. Son seis escenas y unos 46 segundos. Start la salta entera, A pasa a la escena siguiente, y el título la repite tras 15 segundos sin tocar nada.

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

Debajo del nombre, dos líneas que cuentan por qué estás ahí.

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

Sustituye al LEVEL CLEAR en los niveles 2 a 6. Una pantalla con la voz saliendo del Centinela, su nombre y tres líneas: el toque, el especial y lo que hace por ti mientras la llevas. La primera vez añade `PRESS START TO CHOOSE`.

| Título | Líneas |
|---|---|
| `THE VOICE OF FIRE IS FREE` | `TAP: A SHORT FLAME`<br>`HOLD: A BURNING DASH`<br>`ICE WILL NOT HOLD YOU` |
| `THE VOICE OF ICE IS FREE` | `TAP: A SLOW SHARD`<br>`HOLD: FROST THAT FREEZES`<br>`GUSTS WILL NOT MOVE YOU` |
| `THE VOICE OF WIND IS FREE` | `TAP: A BLADE THAT RETURNS`<br>`HOLD: A WHIRL THAT GUARDS`<br>`KEEP A PRESSED TO GLIDE` |
| `THE VOICE OF THUNDER IS FREE` | `TAP: A SPARK PAST SHIELDS`<br>`HOLD: A BOLT FOR EACH FOE`<br>`LIVE WATER WILL NOT BITE` |
| `THE VOICE OF WATER IS FREE` | `TAP: A DROP THAT ROLLS`<br>`HOLD: A WAVE ON THE GROUND`<br>`HOT IRON WILL NOT BURN` |

### El final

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

Hay un fragmento escondido en cada nivel del 2 al 9, y cada uno lleva una nota. El menú de Start enseña cuáles tienes. Cuentan en cualquier dificultad, se guardan en la contraseña y no se pierden al morir.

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

| Voz | Se gana en | Toque, siempre gratis | Especial, 4 unidades de la barra | Mientras la llevas | Abre |
|---|---|---|---|---|---|
| **CRIMSON** | el principio | rayo recto; quita 1 | el cargado de hoy: quita 4 y no gasta | nada | nada |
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

![El menú, capturado en la ROM de prueba](docs/plan/menu.png)

Esta imagen es una captura del prototipo, no un dibujo. Start congela el juego y abre la lista; arriba y abajo mueven la flecha y Aria cambia de color al momento; Start o A cierran. Las voces que aún no tienes no se pueden elegir. Tarda 7 cuadros en abrirse y 7 en cerrarse, y lo probé en 10 puntos del nivel sin que dejara restos. Sustituye a la pausa actual, porque ya pausa.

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

**Un jefe de 48 puntos** cae con 12 cargados de CRIMSON, o con 4 especiales y 8 toques de su debilidad. También son 12 aciertos, pero 8 de ellos sin cargar. Después de cada golpe el jefe es invulnerable 16 cuadros, como hoy.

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

Reglas que cumplen los ocho niveles:

- Todo peligro nuevo aparece por primera vez donde fallar no cuesta nada.
- Tres balizas por nivel: en los primeros cuatro tramos, hacia la mitad y en la antesala. Nunca hay más de cuatro tramos entre dos.
- Seis tipos de enemigo por nivel. Cada uno sale en dos tramos o más, y nunca se estrenan dos en el mismo.
- Cuatro enemigos por tramo como mucho, también en HARD, que añade tres por nivel de tipos que ya has visto.
- Una vida escondida por nivel, que pide una voz de antes, y, menos en el 10, un fragmento de la última página en otro tramo. El Surge está siempre en el tramo 9.
- La antesala (tramo 10) es tranquila y la arena es el tramo 11.

## 6. Dificultad y contraseñas

### Tres dificultades

Se elige después de NEW GAME. NORMAL es el juego de hoy, sin tocar un número.

| | EASY | NORMAL | HARD |
|---|---|---|---|
| Daño que recibes | la mitad: 3 pasa a 2 | igual | la mitad más: 3 pasa a 5 |
| Caer al vacío | quita 4 y vuelves al último suelo firme | mueres | mueres |
| Cápsula de vida | la llena | 6 puntos | 4 puntos |
| Vida del jefe | tres cuartos: 36 | 48 | 48 |
| Segunda fase | a media vida | a media vida | con tres cuartos de la vida |
| Enemigos | los del mapa | los del mapa | tres más por nivel |

Los avisos de los ataques duran lo mismo en las tres. El más justo deja 11 cuadros de margen, y acortarlo lo haría imposible de esquivar. El final secreto se consigue en cualquiera.

Está escrita y probada en una copia de la ROM, y ocupa 169 bytes. Esto le pasa a un robot que hace una tontería 3 de cada 10 veces, en los niveles 1 y 2:

| | EASY | NORMAL | HARD |
|---|---|---|---|
| Muertes por nivel, de media | 0,3 | 3,8 | 4,9 |
| Combates ganados al jefe | 20 de 20 | 6 de 20 | 0 de 20 |

HARD es para quien ya se sabe el juego. El mismo robot, sin fallos, gana 9 de cada 10 combates en HARD y 10 de 10 en NORMAL. Con 1 fallo de cada 10 se queda en 5 y 9.

### La contraseña es una melodía

![A la izquierda, la melodía que te da el juego; a la derecha, la pantalla para volver a cantarla](docs/plan/clave.png)

Al terminar cada nivel, y en cada GAME OVER a partir del nivel 2, Aria canta ocho notas. Salen escritas en el pentagrama y también con números, del 1 al 8, para copiarlas sin saber música. En CONTINUE se cantan de vuelta: izquierda y derecha cambian de nota, arriba y abajo la suben o la bajan, y suena al momento.

Guarda el nivel, la dificultad y los fragmentos de la última página. Las voces, las celdas de vida y la carga rápida salen del nivel. Las vidas vuelven a 3.

Equivocarse en una o dos notas se detecta siempre, y la melodía se queda en pantalla para corregirla. Lo comprobé con las 3 066 partidas posibles: de las 247 135 maneras de cambiar una nota o intercambiar dos, ninguna da otra partida válida. Una melodía inventada acierta una vez de cada 5 472.

Al terminar el juego la melodía deja empezar en cualquier nivel, para recoger los fragmentos que falten y volver a por el final.

## 7. Los niveles

Las imágenes son bocetos, no capturas. Están hechos con el arte del juego y respetan los límites de la consola: 256 dibujos de fondo, cuatro paletas de fondo y cuatro de sprites, y 8 sprites por línea. En las tablas, la letra es la que se escribe en el mapa, ★ es una baliza, y la vida y el fragmento llevan entre paréntesis la voz que piden.

Las paletas van en el código de color de la NES. Las que no aparecen son iguales en todos: `fondo 3` es el marcador (`0F 16 30`), `sprites 0` es Aria con sus disparos de CRIMSON, FIRE, WIND y THUNDER (`0F`, el color de la voz y `37`), y `sprites 1` son los cristales, los corazones y los disparos de ICE y WATER (`16 2C 30`).

### Niveles 1 y 2: enemigos nuevos

Hoy los dos usan los mismos cuatro enemigos. El 1 suma dos y el 2 cambia los andantes y los drones por cuatro propios de la catedral. El recorrido y los jefes no cambian.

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

| Tramo | Nivel 1, hoy | Nivel 1, nuevo | Nivel 2, hoy | Nivel 2, nuevo |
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

**A media vida.** Caen cinco carámbanos y siempre dejan un hueco de 48 px. Uno se queda clavado como bloque de hielo: frena su derrape y sirve de escalón.

**Dibujos nuevos.** Suelo y bloque de hielo, carámbano, columnas con escarcha, tumbas y vidriera rota. Fondo casi negro para que el hielo resalte. Los seis enemigos gastan 38 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `01 21 31`; fondo 1 `0F 00 10`; fondo 2 `0C 1C 2C`; sprites 2 `0F 00 27`; sprites 3 `0F 2C 30`.

**Música.** Lenta (tempo 9), arpegios agudos como cristal. El bajo lleva las cuatro primeras notas del Dies irae.

### Nivel 4: The Howling Pass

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

**A media vida.** Dos remolinos, uno por cada lado, con 50 cuadros entre el primero y el segundo. Un especial de ICE lo derriba en pleno vuelo.

**Dibujos nuevos.** Molino con aspas, ventilador, puente de cuerda, tejas y trampilla de madera. Cielo violeta, con la tormenta del nivel 5 al fondo. Los seis enemigos gastan 32 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `04`; fondo 0 `07 17 27`; fondo 1 `0F 00 10`; fondo 2 `0F 03 13`; sprites 2 `0F 00 27`; sprites 3 `0F 1A 3A`.

**Música.** Tempo 7, bajo al galope y melodía de notas largas, como un silbido.

### Nivel 5: The Storm Spires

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

**Paletas.** Color de fondo `01`; fondo 0 `0F 00 10`; fondo 1 `07 17 27`; fondo 2 `0F 02 12`; sprites 2 `0F 00 27`; sprites 3 `0F 23 38`.

**Música.** Tempo 6, sincopada. El canal de ruido hace de trueno.

### Nivel 6: The Drowned Aqueduct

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

**Dibujos nuevos.** Arcos de piedra verdosa, superficie y fondo del agua, conductor, reja y cable roto. Los seis enemigos gastan 30 de los 60 dibujos de sprite.

**Paletas.** Color de fondo `0F`; fondo 0 `08 18 28`; fondo 1 `0F 00 10`; fondo 2 `0C 1C 2C`; sprites 2 `0F 00 27`; sprites 3 `0F 12 31`.

**Música.** Tranquila (tempo 8) y con eco: el segundo pulso repite al primero dos pasos después.

### Nivel 7: The Ember Foundry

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
| `O` | Prensa | ninguno | no se rompe | Golpea cada 2 segundos y tiembla 24 cuadros antes. Quita 8. |
| `Q` | Cucharón | ninguno | 4 | Corre por un raíl del techo. Se inclina 30 cuadros y vuelca: el suelo queda al rojo un segundo. |
| `X` | Caldera | FIRE | 5 | Anda despacio. Al tercer golpe silba un segundo y revienta en un radio de 40 px. Con WATER se apaga y no revienta. |
| `Y` | Salamandra | FIRE | 2 | Trepa por paredes y techos. Abre la boca 24 cuadros y escupe hacia abajo. |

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

**A media vida.** Los dos tercios laterales del suelo se ponen al rojo por turnos, con 48 cuadros de aviso. Cruzar uno cuesta 35.

**Dibujos nuevos.** Crisoles, tuberías con vapor, cintas, prensa, lava animada y moldes con forma de guardián. Los seis enemigos gastan 36 de los 60 dibujos de sprite.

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

El cartucho actual no da para más: los cuatro bancos de gráficos ya están ocupados (título, bosque, jefe y catedral) y los dos niveles comparten la misma tabla de 256 bloques. Hace falta cambiarlo, y es lo primero que se hace.

| | Hoy | Después |
|---|---|---|
| Cartucho | CNROM (mapper 3), 32 KB de programa y 32 KB de gráficos | MMC3 (mapper 4), 256 KB y 256 KB. Es el de Mega Man 4 y Super Mario Bros. 3 |
| Marcador | el programa espera a que la pantalla llegue a la línea 31 | la consola avisa con una interrupción; se ahorran unas 45 líneas de proceso por cuadro |
| Mapa | en ROM, no cambia | se copia a los 8 KB de RAM del cartucho, para poder derretir, hacer roca o abrir rejas |
| Enemigos y jefe | todos en el mismo código | cada nivel lleva los suyos: un banco de 8 KB para el mapa y los enemigos, y otro para el jefe |
| Gráficos | 256 bloques y 128 objetos entre todos los niveles | por nivel: 160 dibujos de fondo, 60 de enemigos y 64 de jefe |

Reparto de la memoria del programa:

| Dirección | Qué hay | Cambia |
|---|---|---|
| `$6000-$7FFF` | RAM: el mapa del nivel (2 496 bytes) y los bloques cambiados con su temporizador | siempre visible |
| `$8000-$9FFF` | música, pantallas e historia | según lo que toque |
| `$A000-$BFFF` | el nivel: mapa, objetos, paletas y enemigos; en la arena, el jefe | dos por nivel |
| `$C000-$FFFF` | el motor: Aria, voces, disparos, colisiones, marcador, sonido | nunca |

Un nivel ocupará unos 5,5 KB de los 8 de su banco. Está calculado con el mapa entero (2 496 bytes) y seis enemigos tan largos como el dron, que con 367 bytes es el mayor de hoy. El jefe, que ahora mide 1 275 bytes, tiene un banco para él solo.

Los sprites también se reparten en dos mitades de 64 dibujos. Una es común: 32 para Aria y 32 para los objetos y los disparos de la voz que lleva puesta. Las 28 poses de Aria no caben en 32 dibujos, pero sí en dos bancos que se turnan según la pose; lo comprobé con el arte del juego. La otra mitad es de los seis enemigos del nivel, y al llegar a la arena pasa a ser del jefe. Los bocetos de los enemigos gastan 46 dibujos de los 60 en el nivel que más.

Bloques nuevos que entiende el motor. El mapa los usa como cualquier otro bloque:

| Bloque | Qué hace | Lo cambia |
|---|---|---|
| hielo, suelo | patina | FIRE puesta |
| hielo o madera, pared | cierra el paso | toque de FIRE: desaparece la columna |
| ráfaga izquierda, derecha o arriba | empuja 1,25 px por cuadro (1,5 hacia arriba) | ICE puesta |
| ventilador | empuja 3 px por cuadro en su fila | toque de ICE: para 5 segundos |
| agua y agua electrificada | gravedad a la mitad; la segunda quita 2 | THUNDER puesta |
| conductor y reja | el conductor abre la primera reja a su derecha, a 16 bloques como mucho | toque de THUNDER |
| lava y roca | la lava es vacío | toque de WATER: un bloque pasa a roca |
| suelo al rojo y llama | quitan 2 | WATER puesta; el toque apaga la llama |
| cinta izquierda o derecha | arrastra 1 px por cuadro | nada |

También hay objetos sólidos que se mueven: vagonetas, engranajes, agujas de reloj y enemigos congelados usan la misma rutina.

Dos reglas que salieron al probar el prototipo y que quedan por escrito para los agentes: una sola subida de gráficos por cuadro, y la barra del menú se dibuja por columnas, porque una tira horizontal se corta en el borde de la memoria de pantalla.

## 9. Cómo trabajan los agentes

### Quién hace qué

| Quién | Qué hace | Archivos que puede tocar |
|---|---|---|
| Yo (Opus) | motor, voces, menú, dificultad, contraseña, contrato, integrar, revisar y commits | el código común, `tools/`, `docs/` |
| Sonnet, fondo y mapa del nivel N | los bloques, los 12 tramos y las paletas | `assets/level{N}.txt`, `assets/art/tiles{N}.txt` |
| Sonnet, enemigos del nivel N | los seis: dibujos, código y pruebas | `src/world{N}.asm`, `assets/art/sprites{N}.txt`, `tests/world{N}.py` |
| Sonnet, jefe del nivel N | dibujos, código y pruebas | `src/boss{N}.asm`, `assets/art/boss{N}.txt`, `tests/boss{N}.py` |
| Sonnet, escenas | dibujos de la intro, las voces y los dos finales | `assets/art/scene*.txt` |
| Sonnet, historia | la intro, los rótulos, las pantallas de la contraseña y los finales en código | `src/story.asm`, `assets/story.txt`, `tests/story.py` |
| Sonnet, música | las canciones y los efectos de cada fase | `tools/audio.py` |

Uso Sonnet con esfuerzo medio, y reservo Opus para el motor y el cambio de cartucho, como pide tu regla de modelos. Son unos 35 encargos, diez más que antes de sumar los enemigos nuevos y el final secreto. Van cuatro a la vez como mucho, para no cargar tu equipo.

Cada agente trabaja en una copia del proyecto en una carpeta temporal, sin ramas y sin commits. Dos agentes nunca tocan el mismo archivo. Yo paso su trabajo al proyecto, lo pruebo, lo corrijo y hago el commit; tú haces el push.

### El contrato

Al terminar la fase 1 escribo `docs/NIVELES.md` con el nivel 1 como ejemplo: formato del mapa y de los gráficos, rutinas del motor que pueden llamar, memoria que pueden usar y límites. Los bancos de todos los niveles empiezan igual:

```
; world{N}.asm: banco del nivel, en $A000
    jmp enemies_update      ; X = objeto activo; el motor la llama una vez por objeto
    jmp enemies_draw
    .word level_map, level_objects, level_palettes
    .word enemy_table       ; vida, elemento, ancho, alto, daño, paleta y premio de cada enemigo

; boss{N}.asm: banco del jefe, también en $A000; el motor lo pone al cerrarse la arena
    jmp boss_start
    jmp boss_tick
    jmp boss_draw
```

En el mapa siguen valiendo las letras de hoy (`P W D T E C H U L K`). Se añaden `N O Q X Y Z` para los enemigos propios de cada nivel y `J` para el fragmento de la última página; comprobé que están libres en los dos juegos de bloques que hay. `M` queda para las plataformas que se mueven, solo del nivel 3 en adelante, porque el bosque ya la usa. Debajo de cada tramo, una línea `hard` dice qué enemigos añade esa dificultad: letra, columna y fila.

Los dibujos se llaman como la letra (`N0`, `N1`, `boss_idle`), así que los tres agentes de un nivel trabajan a la vez sin esperarse.

### Fases

| Fase | Qué se hace | Quién | Al terminar puedes jugar |
|---|---|---|---|
| 0. Cartucho | MMC3, bancos en el ensamblador, marcador por interrupción, mapa en RAM, tablas por nivel | yo | el mismo juego de hoy, sin cambios a la vista |
| 1. Voces y dificultad | seis voces, menú, elementos, bloques y plataformas, sala de pruebas; las tres dificultades y las cuentas de la contraseña; el nivel 2 entrega FIRE; el contrato. Con él, un agente hace los enemigos nuevos de los niveles 1 y 2, que sirven para estrenarlo | yo y 1 Sonnet | niveles 1 y 2 con FIRE, enemigos nuevos y tres dificultades |
| 2. Historia | intro, rótulos, voz liberada, pantallas de la contraseña y su música | 3 Sonnet | el juego con su intro, y se puede dejar y seguir otro día |
| 3. Piloto | nivel 3 completo; con lo aprendido corrijo el contrato | 4 Sonnet | hasta el nivel 3 |
| 4. | niveles 4 y 5 | 7 Sonnet | hasta el 5 |
| 5. | niveles 6 y 7 | 7 Sonnet | hasta el 7 |
| 6. | niveles 8 y 9 | 7 Sonnet | hasta el 9 |
| 7. | nivel 10, combate final y los dos finales | 6 Sonnet | el juego completo |
| 8. Ajuste | los números de cada dificultad, revisión completa y README | yo, con lo que notes al jugar | la versión final |

Cada fase acaba en un commit con todas las pruebas pasando. Puedes parar o cambiar de idea en cualquiera de ellas y el juego queda entero.

### El encargo de fondo y mapa

```
Haces el fondo y el mapa del nivel {N} de CRIMSON REQUIEM, un juego de NES.
Trabaja solo en {copia}. Solo puedes cambiar assets/level{N}.txt y
assets/art/tiles{N}.txt.

Lee, en este orden: docs/NIVELES.md, la sección "Nivel {N}" de PLAN.md, la imagen
docs/plan/nivel{N}.png, assets/level2.txt y assets/art/tiles2.txt.

Entrega los 12 tramos en el orden de la tabla, con sus enemigos, los de HARD, las
puertas, las balizas, la vida y el fragmento. No añadas enemigos ni mecánicas nuevas.

Para comprobarlo ejecuta: python tests/nivel.py {N} --mapa
Mira las 12 fotos de build/nivel{N}/ una por una: que se lea qué es suelo, qué es
fondo y qué hace daño. Corrige y repite hasta que pase.

Termina con un reporte de menos de 12 líneas: qué hiciste, cuántos dibujos usas,
qué no te convence y qué dudas quedan.
```

### El encargo de enemigos

```
Dibujas y programas los seis enemigos del nivel {N} de CRIMSON REQUIEM, un juego de
NES en ensamblador 6502. Trabaja solo en {copia}. Solo puedes cambiar
src/world{N}.asm, assets/art/sprites{N}.txt y tests/world{N}.py.

Lee, en este orden: CLAUDE.md, docs/NIVELES.md, la sección "Nivel {N}" de PLAN.md,
la imagen docs/plan/enemigos{N}.png y src/world{ejemplo}.asm.

Cada enemigo se reconoce por su silueta, sin mirar el color, y se mueve a su manera:
no repitas uno de otro nivel cambiándole la paleta, salvo los que el plan presenta
como versión de otro, por ejemplo el andante helado o la guardia real. Respeta los
números del plan: vida, avisos, velocidades y daño.
Si alguno no funciona, no lo cambies: dilo en el reporte.

Escribe una prueba por enemigo: avisa, hace daño, muere, recibe doble de su
debilidad y nada de su elemento.

Para comprobarlo ejecuta: python build.py y python tests/nivel.py {N} --enemigos
Termina cuando pase entero, con un reporte de menos de 12 líneas: qué hiciste,
bytes y dibujos usados, qué no te convence y qué dudas quedan.
```

### El encargo del jefe

```
Dibujas y programas el jefe del nivel {N} de CRIMSON REQUIEM, un juego de NES en
ensamblador 6502. Trabaja solo en {copia}. Solo puedes cambiar src/boss{N}.asm,
assets/art/boss{N}.txt y tests/boss{N}.py.

Lee, en este orden: CLAUDE.md, docs/NIVELES.md, el apartado "Jefe" del nivel {N} en
PLAN.md y src/boss{ejemplo}.asm.

Respeta los números del plan. La vida y el momento de la segunda fase salen de la
tabla de dificultad del motor: no los escribas en tu código.

Escribe una prueba por cada ataque: avisa, hace el daño del plan y se esquiva como
dice la tabla, con CRIMSON y sin ninguna otra voz.

Para comprobarlo ejecuta: python build.py y python tests/nivel.py {N} --jefe
Termina cuando pase entero, con un reporte de menos de 12 líneas: qué hiciste,
bytes y dibujos usados, qué no te convence y qué dudas quedan.
```

### Cuándo está bien un nivel

`python tests/nivel.py {N}` comprueba todo esto en los tres núcleos (fceumm, Mesen y Nestopia):

1. El robot que explora lo cruza de punta a punta, y también desde cada baliza, con las voces que se tienen al llegar y ninguna más. Con esas mismas voces alcanza la vida y el fragmento.
2. Sin la voz del nivel no lo cruza. Si lo cruza, la puerta no sirve.
3. Los seis enemigos avisan, hacen el daño del plan, reciben el doble de su debilidad y nada de su elemento.
4. El jefe gana a quien se queda quieto disparando. En NORMAL pierde al menos 7 de cada 10 veces contra quien esquiva y carga con CRIMSON, y cae antes con su debilidad.
5. En EASY gana al jefe el robot torpe, el que falla 3 de cada 10 veces. En HARD gana el que no falla, al menos 7 de cada 10.
6. Cabe en la consola: dibujos, memoria de sus dos bancos, ningún cuadro perdido, y no más parpadeo que el nivel 1 de hoy: como mucho el 20 % de los cuadros con más de 8 sprites en una línea, disparando sin parar.
7. El menú se abre y se cierra en 10 puntos sin dejar restos.
8. La melodía que sale al terminarlo, metida en CONTINUE, devuelve la misma partida en las tres dificultades.
9. Como mucho un destello fuerte por segundo.

Después rompo a propósito el código del agente en varios sitios para comprobar que sus pruebas lo detectan, y miro las fotos de los 12 tramos.

## 10. Riesgos

| Riesgo | Qué hago |
|---|---|
| El dibujo de los agentes sale desigual | parten de mis bocetos; el nivel 3 va solo como piloto; retoco lo que no encaje |
| Seis enemigos por nivel son mucho dibujo y mucho código que revisar | llevan su propio encargo y sus pruebas; si un nivel se atasca, se queda con cuatro propios y dos de los clásicos |
| HARD puede salir injusto | solo lo ha jugado un robot, y sin los enemigos de más. Es una tabla de números y una línea por tramo: se corrige sin tocar el código |
| El nivel 8 no va fino con la música | se queda con ritmos fijos, sin seguir la canción |
| Parpadeo con muchos sprites | cuatro enemigos por tramo y el límite del 20 %, que es lo que da hoy el nivel 1 |
| Las pruebas las juega un robot | lo que se siente injusto o aburrido solo lo ves tú: por eso cada fase termina con algo jugable |

Si hay que recortar, este es el orden: animación del fondo, sincronía del nivel 8, el sexto enemigo de cada nivel, el modo blanco del combate final y la voz que piden las vidas escondidas. La historia, las voces y los diez niveles no se tocan.

## 11. Decisiones tuyas

Si no dices nada, sigo la columna del medio.

| Decisión | Propongo | La alternativa |
|---|---|---|
| Cómo se consiguen las voces | una por jefe | todas desde el principio, como en The Krion Conquest. Las puertas de los niveles dejarían de tener sentido. Hay un término medio: una melodía secreta, las ocho primeras notas del Dies irae (4 3 4 2 3 1 2 2), que empieza con las seis |
| Idioma de los textos | inglés, como ahora | español: hay que añadir la Ñ y las tildes a la fuente. Mejor decidirlo antes de la fase 2 |
| Los enemigos de los niveles 1 y 2 | también cambian: el 1 suma dos y el 2, cuatro | se quedan como están. Es menos trabajo, porque hay que volver a grabar sus pruebas, pero seguirían siendo los mismos cuatro en los dos |
| El segundo mando | no hace nada | mueve una luz que acompaña a Aria y dispara de uno en uno. Eso sí cabe: lo probé, no se pierde ningún cuadro y el parpadeo sube en el nivel 1 del 20 al 25 % de los cuadros |
| Cambiar de voz con Select, sin abrir el menú | no | es poco trabajo y vendría bien contra Echo |

## 12. Fuera del plan

Un segundo personaje, guardar la partida en el cartucho (para eso está la melodía) y la versión PAL.

## 13. Qué he comprobado y qué no

Todo se probó en copias; en el proyecto solo están este documento y sus imágenes.

| Prueba | Resultado |
|---|---|
| El juego actual con el cartucho nuevo | 111 de 111 comprobaciones en los tres núcleos, y arranca y se juega en tu emulador |
| Marcador por interrupción | la lógica acaba en la línea 106 de media en vez de la 151; ningún cuadro perdido |
| ROM de 512 KB | 111 de 111 en los tres núcleos, después de enseñar a las pruebas a leer la ROM por bancos, y misma imagen que la pequeña en tu emulador |
| RAM del cartucho | se lee y se escribe en los tres núcleos |
| Menú de Start | 10 puntos del nivel en los tres núcleos, y en tu emulador |
| Vacíos | foso a foso en la ROM: 6 bloques se cruzan sin voz y 7 no; planeando, 10 sí y 11 no |
| Ruta de los ocho niveles | un script comprueba que nunca se pide una voz que no tienes, que todo foso se puede saltar y que cada tramo cabe en su pantalla. También que cada nivel tiene seis tipos de enemigo que salen en dos tramos o más, y que cada fragmento se alcanza. Rompí los datos de 19 formas y las detectó todas |
| Ataques de los jefes | calculados con la física del juego: se esquivan sin voces, con 11 cuadros de margen o más |
| Ataques de los enemigos nuevos | con el mismo cálculo, 12 cuadros de margen o más |
| Dibujos de los enemigos | entre 30 y 46 por nivel, de los 60 que caben, contando dos cuadros de animación de cada uno |
| Dos jugadores | no cabe. Una sola Aria ya ocupa 4 de los 8 sprites que admite una línea. Con dos, el parpadeo pasa del 20 % de los cuadros a entre el 57 y el 78 % en el nivel 1, y se pierden de 131 a 238 cuadros de 1 674 |
| Dificultad | las tres, en los niveles 1 y 2: 12 partidas y 20 combates con el robot torpe en cada una |
| Contraseña | las cuentas, con todas las partidas posibles. Aún no está pasada a ensamblador |

Sin comprobar: consola real, el sonido de oído, cuánto dura una partida completa, los enemigos de más de HARD, la dificultad de los niveles 3 a 10 y el aspecto final de los gráficos, que son bocetos. Ninguna persona ha jugado todavía a EASY ni a HARD.

### Fuentes

- [The Krion Conquest en Hardcore Gaming 101](https://www.hardcoregaming101.net/the-krion-conquest/): críticas al original.
- [The Krion Conquest en Wikipedia](https://en.wikipedia.org/wiki/The_Krion_Conquest).
- [Manual de The Krion Conquest](https://archive.org/download/NESManuals/Krion%20Conquest%2C%20The%20%28USA%29_text.pdf): las seis magias y el menú de Start.
- [Las intros clásicas de Mega Man, en The Mega Man Network](https://themmnetwork.com/2010/01/21/a-look-back-at-the-classic-openings-of-mega-man/).
