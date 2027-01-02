# CRIMSON REQUIEM

<p align="center">
  <img src="docs/capturas/titulo.png" width="512" alt="Pantalla de título: el logotipo sobre un bosque, una torre en ruinas y la luna">
</p>

Juego original de plataformas y acción para NES, en desarrollo. Aria es la única cantora de su coro que conserva la voz, y sale a recuperar las otras cinco. Cada una que consigue le cambia el color, el disparo y los sitios a los que puede llegar. Además hay [cuatro trajes](#trajes), tres de ellos escondidos.

Se juega entero, de la intro a los dos finales: diez niveles y un castillo oculto de cuatro etapas, seis voces, cuatro trajes, 66 enemigos distintos, catorce jefes, un tablero para elegir a cuál ir, tres dificultades y una contraseña que es una melodía. Cómo se pensó cada cosa está en [PLAN.md](PLAN.md).

ROM en inglés: [build/crimson_requiem.nes](build/crimson_requiem.nes) · en español: [build/crimson_requiem_es.nes](build/crimson_requiem_es.nes) · mapper 4 (MMC3) · 512 KB de PRG + 256 KB de CHR + 8 KB de RAM · NTSC

**Índice**: [La historia](#la-historia) · [Cómo jugar](#cómo-jugar) · [Las voces](#las-voces) · [Trajes y botes](#trajes-y-botes) · [El tablero](#el-tablero) · [Reglas](#reglas) · [Los niveles y sus jefes](#los-niveles) · [Contra Echo](#contra-echo) · [Construir desde el código](#construir-desde-el-código) · [Estructura](#estructura) · [Pruebas](#pruebas) · [Límites conocidos](#límites-conocidos)

Todas las imágenes son capturas del juego. Las escenas se ven al doble de tamaño si las abres.

## La historia

Durante cien años, seis voces cantaron el réquiem para que los muertos descansaran. El Maestro quería una canción que no terminara nunca y construyó el Motor del Réquiem: arrancó cinco de las voces y encerró cada una en un Centinela. La sexta, la de Aria, no tenía elemento. Él se rio y la dejó marchar.

Ahora el Motor toca solo, los muertos andan en cuerpos de hierro y pronto llamará a los vivos. Pero una voz vacía puede llevar cualquier otra.

<p align="center">
  <img src="docs/capturas/intro1.png" width="256" alt="El coro: cinco cantoras de colores y Aria al final de la fila">
  <img src="docs/capturas/intro2.png" width="256" alt="El Maestro delante de los tubos del órgano">
  <img src="docs/capturas/intro3.png" width="256" alt="Cinco Centinelas colgados de cadenas, con una luz en el pecho">
  <br>
  <img src="docs/capturas/intro4.png" width="256" alt="Aria se aleja sola bajo la luna">
  <img src="docs/capturas/intro5.png" width="256" alt="El cielo rojo y los muertos desfilando">
  <img src="docs/capturas/intro6.png" width="256" alt="Aria en lo alto de una torre, delante de la luna">
</p>

Es la intro del juego: seis escenas y unos 50 segundos. Sale al encender, y el título la repite tras 15 segundos sin tocar nada. A pasa a la escena siguiente y Start la salta entera.

## Cómo jugar

Abre la ROM en cualquier emulador de NES que admita el mapper 4. Las pruebas la juegan en FCEUmm, Mesen y Nestopia. Con el emulador propio, que está en la carpeta de al lado:

```powershell
& "..\Emulador NES\NesEmu.exe" "build\crimson_requiem_es.nes"   # la inglesa es crimson_requiem.nes
```

| Botón (mando 1) | Acción |
|---|---|
| Izquierda / derecha | Andar. Aria echa a correr en un cuarto de segundo si mantienes la dirección |
| A | Saltar. Cuanto más lo mantienes, más alto. Con el traje BREEZE, un segundo A en el aire da un impulso; con LEAP, A mantenida da un salto alto; con WING, mantenida, vuela |
| Abajo | Agacharse. Las balas a la altura del pecho le pasan por encima, y puede disparar agachada |
| Abajo + A | Derrapar. Pasa por huecos de un bloque de alto; pulsar A otra vez lo corta con un salto. Mientras derrapa no dispara, pero no pierde la carga |
| B | Disparo de energía (3 en pantalla como mucho) |
| Mantener B y soltar | El especial de la voz (1 segundo). Con CRIMSON, disparo cargado: 4 de daño y atraviesa a los que destruye |
| Start | Empezar, y saltarse la historia. En la partida, pausa y abre el menú de voces, trajes y botes: arriba y abajo eligen y Start cierra. A también cierra sobre una voz o un traje, y sobre el bote lo usa. El marcador explica lo que está señalado |
| Select | En la partida, pasa a la siguiente voz que tengas. En el menú, si el nivel ya está vencido, sale al tablero: el primer toque avisa y el segundo sale. Al acabarse las vidas, va al tablero. En la pantalla de CONTINUE, vuelve al título |

<p align="center">
  <img src="docs/capturas/agacharse.png" width="256" alt="Aria agachada mientras dos nubes de aliento helado le pasan por encima">
  <img src="docs/capturas/derrapar.png" width="256" alt="Aria derrapando por el hueco que queda bajo un muro">
  <img src="docs/capturas/voz-crimson.png" width="256" alt="El disparo cargado a punto de dar en el escudo de un guardián">
  <br>
  <sub>Agachada, el aliento del cantor le pasa por encima · Derrapando cabe bajo un muro · El disparo cargado rompe el escudo de un guardián</sub>
</p>

En el marcador, arriba, están la vida, las vidas y los cristales. Debajo, desde que tienes otra voz o llevas un traje, el nombre de lo que llevas y la barra; a la derecha salen la vida del jefe o lo que queda de Surge. Al cerrarse la arena sale el nombre del jefe, y junto a su barra dos letras con su elemento (FI, IC, WI, TH, WA), para no depender del color. Con un corazón la vida parpadea y suena un aviso. En el nivel 1, el marcador explica Start, agacharse, cargar y derrapar al llegar a cada sitio.

### Dificultad

Se elige al empezar. NORMAL es el juego tal como se diseñó.

| | EASY | NORMAL | HARD |
|---|---|---|---|
| Daño que recibes | la mitad | el normal | la mitad más |
| Caer al vacío o a la lava | quita 2 corazones, sin dejarte con menos de medio, y vuelves al último suelo firme | cuesta una vida | cuesta una vida |
| Cápsula de corazón | llena la vida | 3 corazones | 2 corazones |
| Cápsula con la vida ya llena, si no has muerto aún en el nivel | una vida extra | una vida extra | nada |
| [Vida del jefe](#los-niveles) | tres cuartos de la de NORMAL | la de las tablas | la misma, menos The Crimson Sentinel y The Black Sentinel (48) y Echo (128) |
| Descanso de los jefes 1, 3, 9 y 10, y aviso del 11 | más largo | más largo | el justo |
| El jefe pasa a su segunda fase | a media vida | a media vida | con tres cuartos |
| Enemigos | los del mapa | los del mapa | tres más por nivel (seis en Dies Irae) |

### Seguir otro día

Al pasar de nivel, el juego enseña una melodía de diez notas en dos pentagramas, con su número debajo: es la contraseña (A la repite). Vuelve a salir al acabarse las vidas, desde que has vencido algún nivel. En el título, CONTINUE la pide de vuelta: izquierda y derecha eligen la nota, arriba y abajo la cambian y Start la canta. Si te equivocas en una o dos notas lo nota siempre, y deja la melodía en pantalla para corregirla.

Guarda hasta dónde has llegado, la dificultad, los fragmentos de la última página, los trajes y los botes; las vidas y los cristales empiezan de nuevo. **Las contraseñas de ocho notas de versiones anteriores ya no valen.**

<p align="center">
  <img src="docs/capturas/dificultad.png" width="256" alt="La pantalla de dificultad: EASY, NORMAL y HARD">
  <img src="docs/capturas/contrasena.png" width="256" alt="REMEMBER THIS SONG: diez notas en dos pentagramas con sus números">
  <img src="docs/capturas/continuar.png" width="256" alt="SING IT BACK: la pantalla donde se vuelve a cantar la melodía">
  <br>
  <sub>La dificultad · La melodía que te da el juego · Y la pantalla para cantarla de vuelta</sub>
</p>

## Las voces

Aria empieza con CRIMSON, que no tiene elemento. Los Centinelas de los niveles 2 al 6 guardan las otras cinco: al vencer a uno, su voz queda libre y entra en el menú de Start, que congela la partida mientras eliges. En el mismo menú están los trajes, los botes, la barra y las notas de la última página.

<p align="center">
  <img src="docs/capturas/voz-libre.png" width="256" alt="THE VOICE OF WATER IS FREE: la voz sale del Centinela vencido y se explica en tres líneas">
  <img src="docs/capturas/menu.png" width="256" alt="El menú de Start con las seis voces, los cuatro trajes, tres botes, la barra y las notas de la última página">
  <br>
  <sub>La voz sale del Centinela vencido · El menú de Start, con las voces, los trajes, los botes, la barra y las notas</sub>
</p>

| Voz | Se gana en | Toque, siempre gratis | Especial | Mientras la llevas | Abre |
|---|---|---|---|---|---|
| **CRIMSON** | el principio | rayo recto; quita 1 | disparo cargado: quita 4 y no gasta barra | | |
| **FIRE** | nivel 2 | llama corta que atraviesa enemigos | embestida de 6 bloques sin recibir daño; quita 4 | no resbala en el hielo | hielo y madera |
| **ICE** | nivel 3 | esquirla lenta que cruza la pantalla | escarcha: quita 4 sin llegar a destruir y congela 4 segundos (a los jefes no los congela). Un enemigo congelado sirve de escalón | las ráfagas no la mueven del suelo | para los ventiladores 5 segundos |
| **WIND** | nivel 4 | cuchilla que va 5 bloques y vuelve; puede dar dos veces | torbellino de 3 segundos que borra balas y quita 2 al tocar | planea si mantienes A | vacíos de 7 y 8 bloques |
| **THUNDER** | nivel 5 | chispa rápida que atraviesa escudos | un rayo a cada uno de los 3 enemigos más cercanos; quita 4 | el agua electrificada no le hace daño | conductores, que abren rejas |
| **WATER** | nivel 6 | gota que cae en arco y rueda por el suelo | ola que cruza la pantalla y atraviesa enemigos; quita 4 y apaga las brasas que alcanza | el suelo al rojo no la quema | lava, que vuelve roca; apaga llamas |

<p align="center">
  <img src="docs/capturas/voz-fire.png" width="256" alt="Aria, naranja, embiste envuelta en llamas junto a un muro de hielo">
  <img src="docs/capturas/voz-ice.png" width="256" alt="Aria, azul claro, suelta una nube de escarcha">
  <img src="docs/capturas/voz-wind.png" width="256" alt="Aria, verde, rodeada de cuchillas de viento sobre una barrera de bobinas">
  <br>
  <sub>La embestida de FIRE · La escarcha de ICE · El torbellino de WIND</sub>
</p>

<p align="center">
  <img src="docs/capturas/planear.png" width="256" alt="Aria, verde, planea sobre el vacío entre dos azoteas">
  <img src="docs/capturas/voz-thunder.png" width="256" alt="Aria, amarilla, manda un rayo a una almeja del fondo del agua">
  <img src="docs/capturas/voz-water.png" width="256" alt="Aria, azul, lanza una ola contra un andante de escoria">
  <br>
  <sub>Con WIND también se planea · El rayo de THUNDER · La ola de WATER</sub>
</p>

- **Elementos**: cada voz hace el doble de daño al elemento que vence. FIRE vence a ICE, ICE a WIND, WIND a THUNDER, THUNDER a WATER y WATER a FIRE. A los de su mismo elemento no les hace nada. CRIMSON siempre hace el daño normal, así que ningún enemigo es imposible sin la voz adecuada. El golpe doble suena distinto, y la pantalla de cada voz dice a quién vence.
- **También protegen**: si llevas la voz que vence a un ataque, ese ataque te quita la mitad.
- **El color avisa**: rojo y naranja es FIRE; cian y blanco, ICE; verde, WIND; violeta y amarillo, THUNDER; azul, WATER. El metal gris no tiene elemento.
- **La barra** tiene 16 unidades y cada especial gasta 4. Un cristal devuelve una; las balizas, las cápsulas y reaparecer la llenan. Todo lo que cierra el paso se abre con el toque, que es gratis: nadie se queda atascado por gastar la barra.

## Trajes y botes

### Trajes

Se ponen desde el menú de Start y cada uno le da a Aria su color. Con un traje puesto dispara como CRIMSON, así que no se combinan con las voces.

| Traje | Dónde se consigue | Qué hace | Límite |
|---|---|---|---|
| **BREEZE**, rosa | lo tienes desde el principio | un segundo A en el aire la impulsa, también recién empezada la caída: llega 5 bloques arriba en vez de 3 | uno por salto y gratis; frena en horizontal, así que no sirve para cruzar vacíos |
| **LEAP**, oliva | [nivel 3](#nivel-3-the-frozen-crypt): balcones de después de las púas, tras una pared de hielo (BREEZE para subir, FIRE para derretirla) | con A mantenida, salto de 9 bloques; soltándola antes, menos | gratis |
| **TIDE**, turquesa | [nivel 5](#nivel-5-the-storm-spires): por encima de los nubarrones, con BREEZE | nada en cualquier dirección y las corrientes no la mueven | solo dentro del agua |
| **WING**, plata | [nivel 7](#nivel-7-the-ember-foundry): sobre la pasarela del último cucharón, tras una reja (BREEZE para subir, THUNDER para abrirla) | vuela en cualquier dirección mientras mantiene A | poco más de 3 segundos con la barra llena; no va bajo el agua |

Los tres escondidos los guardan los **sabuesos del coro**: una cabeza de perro que, al cogerla, le pone el traje en el acto con la barra llena. Ningún traje hace falta para terminar un nivel: solo abren los caminos de los premios.

<p align="center">
  <img src="docs/capturas/traje-breeze.png" width="256" alt="Aria, rosa, sube de nuevo en el aire sobre una ráfaga">
  <img src="docs/capturas/traje-leap.png" width="256" alt="Aria, oliva, en lo alto de un salto de LEAP">
  <br>
  <img src="docs/capturas/traje-tide.png" width="256" alt="Aria, turquesa, nada entre dos anguilas">
  <img src="docs/capturas/traje-wing.png" width="256" alt="Aria, gris plata, vuela con un ala a cada lado">
  <br>
  <sub>El impulso de BREEZE · El salto de LEAP · TIDE bajo el agua · WING volando</sub>
</p>

### Botes de vida

El bote rosa con un corazón no se gasta al cogerlo: se guarda, hasta 4. Para usarlo, Start, baja hasta el bote y pulsa A: la vida sube poco a poco hasta llenarse. Con la vida llena no se gasta. Se conservan al morir, al continuar y en la contraseña.

## El tablero

Al empezar, y después de cada jefe, se elige nivel en un tablero de nueve caras. La cruceta mueve el cursor entre las destapadas y A o Start entran. Al principio solo se ve una; al vencer a un jefe queda tachada y se destapa la siguiente, en otro sitio. El orden sigue siendo uno solo, pero **a un nivel vencido se puede volver** cuando quieras: allí llevas todas las voces y trajes que ya tienes, lo recogido vuelve a estar, y con Select en el menú de Start sales al tablero sin terminarlo. Abajo se leen los botes y los trajes que llevas.

<p align="center">
  <img src="docs/capturas/tablero-inicio.png" width="256" alt="El tablero al empezar: solo The Automaton Forest destapado">
  <img src="docs/capturas/tablero-tres.png" width="256" alt="El tablero con tres jefes tachados y The Howling Pass señalado">
  <img src="docs/capturas/tablero-nueve.png" width="256" alt="El tablero con los nueve tachados y el décimo abierto en el centro">
  <br>
  <sub>Al empezar · Con tres vencidos · Con los nueve se abre el centro</sub>
</p>

Detrás del décimo jefe hay un **nivel oculto** de cuatro etapas. Al vencerlo sale el mapa que las une. Son [Kyrie](#etapa-i-kyrie), [Dies Irae](#etapa-ii-dies-irae), [Lacrimosa](#etapa-iii-lacrimosa) y [Lux Aeterna](#etapa-iv-lux-aeterna), que acaba en una sala con [nueve portales](#los-nueve-portales) y el jefe final.

<p align="center">
  <img src="docs/capturas/mapa-llegada.png" width="256" alt="The Unfinished Score: un castillo con cuatro etapas unidas por un pentagrama, Aria en la primera">
  <img src="docs/capturas/mapa-etapas.png" width="256" alt="El mismo mapa con tres etapas terminadas y el pentagrama encendido hasta la cuarta">
  <br>
  <sub>El mapa al llegar · Y con tres etapas terminadas</sub>
</p>

## Reglas

- **Vida**: 8 corazones (16 puntos), y 10 al vencer al jefe de la fundición. **Vidas**: 3. Al acabarse las vidas, Start continúa desde la última baliza con 3 vidas y 0 cristales; Select va al tablero.
- **Daño**: el rayo normal quita 1, con Surge 2 y el cargado 4.
- **Cristales**: 20 dan una vida extra. Hay entre 18 y 31 en cada nivel.
- **Cápsula de corazón**: recupera vida según la dificultad; con la vida llena, en EASY y NORMAL, da una vida, mientras no hayas muerto en ese nivel.
- **Botes**: se guardan y llenan la vida cuando tú quieras ([Trajes y botes](#trajes-y-botes)).
- **Surge** (rayo): unos 8 segundos de disparos con el doble de daño y carga en la mitad de tiempo. Hay uno por nivel.
- **Balizas**: 3 puntos de control por nivel. Basta con pasar por ellas; al morir reapareces en la última.
- **Vida extra**: hay una escondida en cada nivel. Del 3 en adelante hace falta una voz para llegar a ella, salvo en el 6.
- **Fragmentos**: del nivel 2 al 9 hay uno escondido en cada nivel, ocho en total. Son las notas de la última página del réquiem, y con los ocho sale el final secreto.
- **Peligros**: las púas quitan media vida; los fosos, una vida entera.
- Los enemigos destruidos vuelven cuando te alejas y regresas. Lo que recoges no vuelve, salvo las cápsulas de corazón, que reaparecen si mueres. Al volver a un nivel desde el tablero está todo otra vez, menos el sabueso de un traje que ya tienes.
- Lo que sueltan los enemigos cae al suelo, parpadea en el último segundo y desaparece a los 4 segundos.
- Si Aria y el jefe caen a la vez, cuenta como victoria.

## Los niveles

Los jefes del 2 al 6 liberan una voz cada uno, y esa voz es la que hace falta en el nivel siguiente. Del 8 en adelante hacen falta todas. Tras cada jefe sale la melodía y el tablero; las vidas y los cristales se conservan.

En los niveles 3 a 10, como en las etapas del nivel oculto, un cartel con el dibujo de la voz avisa antes de cada paso que la pide.

Cada nivel tiene un camino que se bifurca: el corto, que no pide ningún traje, y otro, casi siempre alto, que lleva a un bote, un corazón o un traje. Varios piden volver más adelante.

**Todos los jefes tienen al menos dos fases en las tres dificultades** (The Heart, tres), y a partir de la segunda atacan de otra manera. La segunda empieza a media vida (en HARD, con tres cuartos) y la música se acelera; en los jefes 1, 2, 5 y 6 el orden de sus ataques cambia según lo cerca que estés; The Maestro la empieza al vaciarse su primera barra.

La vida de las tablas es la de NORMAL; en EASY, tres cuartos. En HARD es la misma, menos en tres jefes: The Crimson Sentinel y The Black Sentinel tienen 48 y Echo, 128. «Débil a» es la voz que hace el doble de daño; CRIMSON siempre hace el normal, salvo en la última fase de The Heart.

| | Nivel | Jefe | Vida | Elemento | Débil a | Entrega |
|---|---|---|---|---|---|---|
| 1 | [The Automaton Forest](#nivel-1-the-automaton-forest) | The Crimson Sentinel | 32 | ninguno | nada | nada: está vacío |
| 2 | [The Iron Cathedral](#nivel-2-the-iron-cathedral) | The Black Sentinel | 32 | FIRE | WATER | FIRE |
| 3 | [The Frozen Crypt](#nivel-3-the-frozen-crypt) | The Pale Sentinel | 48 | ICE | FIRE | ICE |
| 4 | [The Howling Pass](#nivel-4-the-howling-pass) | The Jade Sentinel | 48 | WIND | ICE | WIND |
| 5 | [The Storm Spires](#nivel-5-the-storm-spires) | The Amber Sentinel | 48 | THUNDER | WIND | THUNDER |
| 6 | [The Drowned Aqueduct](#nivel-6-the-drowned-aqueduct) | The Azure Sentinel | 48 | WATER | THUNDER | WATER |
| 7 | [The Ember Foundry](#nivel-7-the-ember-foundry) | The Smith | 48 | FIRE | WATER | dos corazones más |
| 8 | [The Clockwork Gallery](#nivel-8-the-clockwork-gallery) | The Metronome | 64 | cambia | la que vence al de turno | una carga más rápida |
| 9 | [The Crimson Keep](#nivel-9-the-crimson-keep) | Echo | 80 | cambia para vencerte | [ver la tabla](#contra-echo) | la propia voz de Aria |
| 10 | [The Requiem Engine](#nivel-10-the-requiem-engine) | The Maestro | 48, y 5 tubos de 8 (en EASY, de 6) | ninguno, y luego los cinco | según el tubo | abre el nivel oculto |

El nivel oculto tiene cuatro etapas, cada una con su jefe. Se hacen en orden, y para entonces ya llevas todas las voces:

| | Etapa | Jefe | Vida | Elemento | Débil a |
|---|---|---|---|---|---|
| I | [Kyrie](#etapa-i-kyrie) | The Empty Choir | 96 | el de la que canta | la que vence a la suya |
| II | [Dies Irae](#etapa-ii-dies-irae) | The Last Measure | 32 | FIRE | WATER |
| III | [Lacrimosa](#etapa-iii-lacrimosa) | The Weeping Bell | 48 | WATER | THUNDER |
| IV | [Lux Aeterna](#etapa-iv-lux-aeterna) | The Heart, tras los nueve portales | dos barras de 48 | cambia | la que vence al de turno |

### Contra Echo

Cada 5 segundos Echo canta la voz que vence a la que llevas, así que mira su color:

| Echo está de color | Es | Usa |
|---|---|---|
| naranja | FIRE | **WATER** |
| celeste | ICE | **FIRE** |
| verde | WIND | **ICE** |
| amarillo | THUNDER | **WIND** |
| azul | WATER | **THUNDER** |
| rojo y blanco | sin elemento | cualquiera: daño normal |

**El truco**: cambia de voz justo tras el aviso (un sonido, y Echo parpadea con el color que viene; en blanco si repite). En ese momento ya ha elegido, así que la voz nueva te sirve hasta el siguiente aviso. Si cambias de voz tras cada aviso, la que toca sigue este orden: FIRE → THUNDER → ICE → WATER → WIND → FIRE. Con CRIMSON o con un traje puesto, Echo se queda sin elemento.

### Nivel 1: The Automaton Forest

> *The dead walk in iron. The road starts here.*

Un bosque antiguo lleno de maquinaria en ruinas, con el castillo del Maestro al fondo. No pide ninguna voz: aquí se aprende a saltar, agacharse, derrapar y cargar el disparo.

<p align="center">
  <img src="docs/capturas/nivel1-1.png" width="256" alt="Aria rompe un cepo junto a unas ruinas con una torreta en lo alto; detrás, el castillo">
  <img src="docs/capturas/nivel1-2.png" width="256" alt="Aria dispara al escudo de un guardián junto a la primera baliza">
  <img src="docs/capturas/nivel1-3.png" width="256" alt="Aria corre por las pasarelas altas hacia el Surge; abajo, un guardián y púas">
  <br>
  <sub>Un cepo y, en lo alto, la primera torreta · El guardián para los disparos con el escudo · La ruta alta de pasarelas, con el Surge</sub>
</p>

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo1T.png" width="96" alt="Torreta"> | **Torreta** | 4 | Fija; solo dispara cuando ya se la ve en pantalla. Parpadea un instante (20 cuadros) antes de cada disparo |
| <img src="docs/capturas/enemigo1E.png" width="96" alt="Guardián"> | **Guardián** | 3 | Su escudo para los disparos normales de frente. Se rompe con el disparo cargado, o se le da por la espalda: tarda medio segundo en girarse |
| <img src="docs/capturas/enemigo1W.png" width="96" alt="Andante mecánico"> | **Andante mecánico** | 2 | Aparece mirando hacia Aria y camina hacia ella |
| <img src="docs/capturas/enemigo1D.png" width="96" alt="Dron"> | **Dron** | 2 | Vuela en onda. Si tiene a Aria debajo, se pone rojo un instante y baja en picado; al subir es lento y es buen momento para darle |
| <img src="docs/capturas/enemigo1N.png" width="96" alt="Cepo"> | **Cepo** | 2 | Tiembla cuando te acercas y se cierra de golpe: quita 3. Se salta, o se rompe de lejos disparando agachada |
| <img src="docs/capturas/enemigo1O.png" width="96" alt="Cuervo de latón"> | **Cuervo de latón** | 1 | Posado. Si te acercas grazna y cruza una vez en diagonal hacia donde estabas |

<table>
<tr>
<td width="282"><img src="docs/capturas/nivel1-jefe.png" width="256" alt="Aria salta por encima de la onda de choque de The Crimson Sentinel"></td>
<td><b>El jefe: The Crimson Sentinel</b> · 32 de vida (48 en HARD), sin elemento<br><br>Disparo a tres alturas, onda de choque por el suelo y embestida. En la segunda fase el cielo se vuelve rojo, ataca con menos pausa y salta hacia Aria.<br><br><b>Consejos</b>: mantén media pantalla de distancia, salta la onda y la embestida, y carga mientras no te ataca. El disparo a media altura se esquiva agachándose y el salto se esquiva derrapando por debajo. Tras cada golpe el jefe es invulnerable un instante (16 cuadros), así que rinde más el disparo cargado que pulsar rápido.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (31 cristales)</summary>

<img src="docs/capturas/nivel1-mapa.png" alt="El nivel 1 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Ruinas con torreta en lo alto, tras las primeras plataformas.
- Primera baliza y guardián, con una bajada llena de púas al salir.
- Islote que se cruza por un túnel, con un andante dentro, o por encima.
- Instalación con dos rutas: la alta, de pasarelas, sigue hasta la vida escondida, encima de la segunda baliza.
- Campo de púas abajo; arriba, un cuervo y el Surge.
- Compuerta de bloques que solo se cruza derrapando.
- Antesala con guardián, cápsula y tercera baliza antes de la arena del jefe.

**Caminos altos**
- Con BREEZE, desde el segundo tramo se sube a las vigas y se va por encima del foso y de las ruinas hasta un corazón y un bote.
- Encima del muro de metal bajo el que se derrapa hay otro bote. Pide LEAP, así que hay que volver.

</details>

### Nivel 2: The Iron Cathedral

> *The choir sang here. Only the bells answer now.*

La catedral donde cantaba el coro. Su jefe guarda la primera voz, FIRE.

<p align="center">
  <img src="docs/capturas/nivel2-1.png" width="256" alt="Aria dispara a un guardián en la nave, entre columnas y vidrieras">
  <img src="docs/capturas/nivel2-2.png" width="256" alt="Aria dispara junto a una torreta; atrás queda un monaguillo y delante cuelga una campana">
  <img src="docs/capturas/nivel2-3.png" width="256" alt="Aria con Surge en una plataforma sobre púas, con murciélagos que se descuelgan">
  <br>
  <sub>La nave, con un guardián en el primer escalón · Un monaguillo atrás y, delante, una campana viva · Púas y murciélagos, con el Surge en marcha</sub>
</p>

Aquí vuelven la torreta y el guardián del bosque.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo2N.png" width="96" alt="Monaguillo"> | **Monaguillo** | 3 | Anda despacio y voltea un incensario a su alrededor. Se le dispara desde fuera del círculo |
| <img src="docs/capturas/enemigo2O.png" width="96" alt="Murciélago de campana"> | **Murciélago de campana** | 2 | Cuelga de una cadena. Se balancea, cae y se va en zigzag hacia ti |
| <img src="docs/capturas/enemigo2Q.png" width="96" alt="Campana viva"> | **Campana viva** | 3 | Vibra cuando pasas por debajo y cae a plomo. En el suelo suelta una onda baja por cada lado, y vuelve a subir |
| <img src="docs/capturas/enemigo2X.png" width="96" alt="Cirio"> | **Cirio** | 2 | No se mueve. Se le aviva la llama y suelta una gota ardiendo que rueda hacia ti. Es de FIRE |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe2-llamarada.png" width="256" alt="The Black Sentinel golpea el suelo y una fila de columnas de fuego avanza hacia Aria"><br><img src="docs/capturas/jefe2-corona.png" width="256" alt="The Black Sentinel, al rojo, con cuatro llamas girando a su alrededor"></td>
<td><b>El jefe: The Black Sentinel</b> · 32 de vida (48 en HARD), de FIRE, débil a WATER<br><br>Anda pesado hacia Aria. <b>Llamarada</b>: golpea el suelo y salen columnas de fuego hacia ella; sáltalas. <b>Aliento de horno</b>: tres bocanadas a la altura del pecho; agáchate. Y salta a donde estás, dejando una brasa a cada lado.<br><br><b>Segunda fase</b>: se pone al rojo, la llamarada sale hacia los dos lados y aparece la <b>corona</b>: cuatro llamas giran a su alrededor y las lanza de una en una.<br><br>La primera vez lo vences con CRIMSON; si vuelves, WATER le hace el doble. Entrega <b>FIRE</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (21 cristales)</summary>

<img src="docs/capturas/nivel2-mapa.png" alt="El nivel 2 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Nave de columnas con un guardián en lo alto del primer escalón.
- Foso con bloques flotantes y una escalera con un monaguillo hasta la primera baliza.
- Terrazas con un cirio y una torreta, y dos túneles seguidos que se pasan derrapando; entre los dos hay una cápsula y otro cirio.
- Segunda baliza e islotes sobre el vacío; por los balcones de arriba se llega a la vida escondida, encima de una campana viva.
- Púas y Surge, con dos murciélagos que se descuelgan.
- Dos muros seguidos que solo se cruzan derrapando, con una torreta en medio. El segundo está hueco: el fragmento está dentro.
- Antesala con la tercera baliza antes de la arena del jefe.

**Caminos altos**
- Con BREEZE, los balcones delante de las vidrieras, antes de la segunda mitad, llevan a un bote y a un corazón.
- En la bóveda del primer tramo hay un corazón y cristales. Con BREEZE, desde el escalón se sube a la repisa del estandarte y de ahí al hueco.

</details>

### Nivel 3: The Frozen Crypt

> *The Engine drinks the heat out of the earth.*

La cripta que hay debajo de la catedral. Se entra por el boquete del altar.

- **Hielo**: en el suelo azul Aria patina al soltar la cruceta; con FIRE puesta pisa firme. Los bloques de hielo se derriten con un toque de FIRE, la columna entera.

<p align="center">
  <img src="docs/capturas/nivel3-1.png" width="256" alt="Aria, con FIRE, dispara bajo unos carámbanos en un osario">
  <img src="docs/capturas/nivel3-2.png" width="256" alt="Un cantor helado en lo alto, un bote en el hueco del techo y, abajo, el fragmento entre dos bloques de hielo">
  <img src="docs/capturas/nivel3-3.png" width="256" alt="Un sudario flota a la espalda de Aria, que dispara a un guardián helado">
  <br>
  <sub>El osario, con sus carámbanos · Un cantor en lo alto y, debajo, el fragmento · Un sudario detrás y un guardián delante</sub>
</p>

Todos son de ICE, así que FIRE les hace el doble.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo3W.png" width="96" alt="Andante helado"> | **Andante helado** | 3 | El andante de siempre, con más aguante. No resbala |
| <img src="docs/capturas/enemigo3E.png" width="96" alt="Guardián helado"> | **Guardián helado** | 3 | Su escudo es de hielo: un toque de FIRE o un cargado de cualquier voz lo rompe. Sin él anda el doble de deprisa |
| <img src="docs/capturas/enemigo3N.png" width="96" alt="Carámbano"> | **Carámbano** | 1 | Tiembla cuando pasas cerca y cae: quita 3. Espera a que caiga o pasa derrapando |
| <img src="docs/capturas/enemigo3O.png" width="96" alt="Cantor helado"> | **Cantor helado** | 4 | Cada dos segundos levanta los brazos, toma aire y sopla una nube a la altura del pecho. Se pasa agachada |
| <img src="docs/capturas/enemigo3Q.png" width="96" alt="Mano de hielo"> | **Mano de hielo** | 2 | Junto a las tumbas, el hielo cruje bajo tus pies y sale una mano. No te quedes quieta |
| <img src="docs/capturas/enemigo3X.png" width="96" alt="Sudario"> | **Sudario** | 2 | Atraviesa las paredes y te sigue, pero solo si le das la espalda. Si lo miras, se tapa la cara y se para |

<table>
<tr>
<td width="282"><img src="docs/capturas/nivel3-jefe.png" width="256" alt="Aria, con FIRE, lanza una llama a The Pale Sentinel mientras salta el pico de hielo que ha brotado bajo ella"></td>
<td><b>El jefe: The Pale Sentinel</b> · 48 de vida, de ICE, débil a FIRE<br><br>Patina por la arena. Sopla una nube a ras de suelo y derrapa: los dos ataques se saltan. Al levantar los brazos caen carámbanos donde haya una sombra.<br><br><b>Segunda fase</b>: caen cinco, y uno queda clavado (un bloque de hielo que frena su derrape); y salen del suelo tres <b>púas</b> de hielo, una tras otra, donde estás: no te pares.<br><br>Entrega <b>ICE</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (23 cristales)</summary>

<img src="docs/capturas/nivel3-mapa.png" alt="El nivel 3 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- El boquete del altar. Un muro de hielo cierra el paso: aquí se aprende el menú de Start.
- Suelo helado con andantes y un osario con carámbanos; los cristales marcan dónde esperar.
- Escalera de tumbas, con una mano en cada rellano.
- Foso con una columna de hielo en medio. Si la derrites, toca ir por el túnel de abajo, donde el hielo guarda el fragmento.
- El coro alto: túnel de derrape por abajo o balcones por arriba, hasta la vida escondida, que está tras un bloque de hielo.
- Púas con tres pilares que resbalan y un pasillo con dos cantores.
- Un muro doble de hielo con un guardián detrás.
- Bajada que resbala con un sudario a la espalda, Surge y foso.
- Antesala con cápsula y tercera baliza. La puerta del jefe también es de hielo.

**Caminos altos**
- Por los balcones de después de las púas, detrás de una pared de hielo (BREEZE para subir y FIRE para derretirla), está el sabueso de **LEAP**, con un corazón.
- En el hueco que sube del techo, encima del coro, hay un bote. Pide LEAP.

</details>

### Nivel 4: The Howling Pass

> *A hundred mills breathe for the Engine.*

Un puerto de montaña donde no para el viento, con puentes de cuerda y molinos.

- **Viento**: cambia de lado cada 3 segundos; las rayas del aire dicen hacia dónde sopla. Empuja a Aria y a muchos enemigos; con ICE puesta y los pies en el suelo no la mueve.
- **Ventiladores**: soplan siempre hacia el mismo lado. Un disparo de ICE los para un rato.

<p align="center">
  <img src="docs/capturas/nivel4-1.png" width="256" alt="Aria, con ICE, dispara al ventilador que sopla contra ella en un puente de cuerda">
  <img src="docs/capturas/nivel4-2.png" width="256" alt="Aria en el tejado de un molino, entre dos fuelles, sobre el cuarto de la vida escondida">
  <img src="docs/capturas/nivel4-3.png" width="256" alt="Una veleta sobre una cornisa y Aria disparando a una cabra y un cardo">
  <br>
  <sub>El primer ventilador sopla en contra: ICE lo para · Dos fuelles en los tejados y, bajo la trampilla, la vida escondida · La veleta avisa del cambio de viento</sub>
</p>

Son de WIND menos la cabra, así que ICE les hace el doble.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo4D.png" width="96" alt="Dron cometa"> | **Dron cometa** | 2 | Un dron con alas de tela. Con el viento a favor su picado llega más lejos |
| <img src="docs/capturas/enemigo4N.png" width="96" alt="Polilla de ráfaga"> | **Polilla de ráfaga** | 2 | Entra por donde sopla el viento, a tu altura y ondulando. Se la oye aletear medio segundo antes |
| <img src="docs/capturas/enemigo4O.png" width="96" alt="Fuelle"> | **Fuelle** | 4 | Se abre y sopla un segundo: te empuja hasta 64 px. Congelado sirve de escalón |
| <img src="docs/capturas/enemigo4Q.png" width="96" alt="Veleta"> | **Veleta** | 3 | Gira cuando va a cambiar el viento y, con el cambio, suelta una pluma a la altura del pecho |
| <img src="docs/capturas/enemigo4X.png" width="96" alt="Cabra de hierro"> | **Cabra de hierro** | 4 | Rasca el suelo y embiste. Contra una pared se queda aturdida un segundo, y puede caerse por un borde |
| <img src="docs/capturas/enemigo4Y.png" width="96" alt="Cardo rodante"> | **Cardo rodante** | 1 | Rueda con el viento y se para cuando calla. FIRE lo prende, y el fuego pasa a los que tenga cerca |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe4-succion.png" width="256" alt="The Jade Sentinel aspira desde lo alto y el aire tira de Aria"><br><img src="docs/capturas/jefe4-tornados.png" width="256" alt="Dos tornados salen de los lados de la arena hacia el centro"></td>
<td><b>El jefe: The Jade Sentinel</b> · 48 de vida, de WIND, débil a ICE<br><br>No para de volar, en ochos. <b>Picado</b>: sube, marca un sitio y cae; apártate y pégale mientras está clavado. <b>Succión</b>: aspira desde el centro (corre hacia fuera; con ICE puesta no te arrastra) y al acabar suelta seis plumas en abanico hacia abajo: ponte en un hueco. <b>Media luna</b>: una cuchilla que va y vuelve, unas veces al pecho (agáchate) y otras a ras de suelo (salta).<br><br><b>Segunda fase</b>: añade <b>dos tornados</b> que salen de los lados y se cierran: sáltalos o espéralos en el medio.<br><br>El especial de ICE lo derriba en pleno vuelo. Entrega <b>WIND</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (20 cristales)</summary>

<img src="docs/capturas/nivel4-mapa.png" alt="El nivel 4 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Laderas y un puente de cuerda con un ventilador que sopla en contra: ICE lo para.
- Islotes sobre el vacío, con el viento a favor y en contra.
- Primera baliza y una corriente que sube hasta el tejado del molino.
- Tejados con dos fuelles; bajo una trampilla de madera, que arde con FIRE, está la vida escondida.
- Túnel con cardos y otro ventilador al fondo, y tres fosos con zarzas que se saltan con el viento y con dos polillas en el aire.
- Segunda baliza, una cabra y una veleta; más islotes y otra polilla.
- Puente largo con cabra y fuelle, Surge y, en lo alto, el fragmento: el fuelle congelado sirve de escalón.
- Antesala con la tercera baliza antes de la cumbre, que tiene dos plataformas.

**Caminos altos**
- Con BREEZE, de cornisa en cornisa por encima de las islas, hasta un bote y un corazón.
- En la nube más alta, pasados los fosos, hay un corazón y cristales. Pide LEAP.

</details>

### Nivel 5: The Storm Spires

> *Iron towers steal the lightning.*

Las azoteas de una ciudad en plena tormenta, separadas por vacíos que solo se cruzan planeando con WIND.

- **Pararrayos**: cae un rayo en cada varilla cada segundo y medio, con una chispa en la punta medio segundo antes.
- **Vagonetas**: van y vienen por su cable sobre el vacío, y llevan a Aria.

<p align="center">
  <img src="docs/capturas/nivel5-1.png" width="256" alt="Aria en una vagoneta entre dos rayos; arriba, un operario suelta una llave inglesa">
  <img src="docs/capturas/nivel5-2.png" width="256" alt="Un nubarrón sobre las chimeneas; a la derecha, un búho y la vida escondida tras un ventilador">
  <img src="docs/capturas/nivel5-3.png" width="256" alt="Aria lanza la cuchilla de WIND a una barrera de bobinas junto a una baliza">
  <br>
  <sub>En vagoneta entre dos pararrayos · Un nubarrón y, a la derecha, la cornisa del búho · Una barrera de bobinas</sub>
</p>

Son de THUNDER salvo el operario y el paraguas, así que WIND les hace el doble.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo5N.png" width="96" alt="Operario de cable"> | **Operario de cable** | 2 | Va y viene colgado de un cable. Levanta el brazo y deja caer una llave inglesa |
| <img src="docs/capturas/enemigo5O.png" width="96" alt="Nubarrón"> | **Nubarrón** | 3 | Te sigue por encima, se oscurece y suelta un rayo. Se le acierta saltando |
| <img src="docs/capturas/enemigo5Q.png" width="96" alt="Barrera de bobinas"> | **Barrera de bobinas** | 4 | Un arco que se enciende y se apaga, con chispas antes. Se rompe por la bobina de abajo |
| <img src="docs/capturas/enemigo5X.png" width="96" alt="Chispa errante"> | **Chispa errante** | 2 | Da vueltas al borde de una cornisa. No te persigue |
| <img src="docs/capturas/enemigo5Y.png" width="96" alt="Paraguas"> | **Paraguas** | 2 | Baja despacio, se cierra y cae en picado. El torbellino de WIND se lo lleva volando |
| <img src="docs/capturas/enemigo5Z.png" width="96" alt="Búho"> | **Búho** | 3 | Mira a un lado y a otro. Si te ve, cae un rayo donde te vio |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe5-rayos.png" width="256" alt="Rayos sobre las columnas encendidas de la azotea y The Amber Sentinel con los brazos en alto"><br><img src="docs/capturas/jefe5-centella.png" width="256" alt="The Amber Sentinel se deshace en chispas mientras su centella rebota por la arena"></td>
<td><b>El jefe: The Amber Sentinel</b> · 48 de vida, de THUNDER, débil a WIND<br><br>No anda: se deshace en chispas y cae como un rayo en otra de las tres varillas, así que no te quedes debajo de la que brilla. Las columnas del suelo que parpadean son las que reciben el rayo; dispara a la altura del pecho (agáchate) y carga el suelo entero (salta).<br><br><b>Segunda fase</b>: carga el suelo dos veces seguidas y suelta una <b>centella</b> que rebota por la arena mientras él sigue atacando.<br><br>Entrega <b>THUNDER</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (27 cristales)</summary>

<img src="docs/capturas/nivel5-mapa.png" alt="El nivel 5 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Dos huecos entre azoteas que solo se cruzan planeando con WIND. El primero tiene suelo debajo, para ensayar.
- Azotea con pararrayos y una vagoneta que va por su cable sobre el vacío.
- Chimeneas con dos nubarrones.
- Cornisa con un búho y una chispa; la vida escondida está detrás de un ventilador, que se para con ICE.
- Foso con un alero: el fragmento está debajo y se llega volviendo en el aire.
- Dos barreras de bobinas, otra vagoneta entre pararrayos y el último vacío, con Surge al llegar.
- Antesala con la tercera baliza antes de la última azotea, la del jefe.

**Caminos altos**
- Con BREEZE, por encima de los nubarrones, está el sabueso de **TIDE**.
- Hacia el final, sobre unos pinchos colgados en el aire, hay un bote al que solo se llega volando: pide WING.

</details>

### Nivel 6: The Drowned Aqueduct

> *The storm drains down here and turns the wheels.*

El acueducto inundado donde acaba la tormenta. Buena parte se juega bajo el agua, sin límite de aire.

- **Agua**: dentro, Aria cae despacio y salta más alto. Si está electrificada quita un corazón, un segundo de cada tres; con THUNDER puesta no hace nada.
- **Compuertas**: un toque de THUNDER en el conductor, el bloque del rayo, abre la reja siguiente.

<p align="center">
  <img src="docs/capturas/nivel6-1.png" width="256" alt="Aria salta entre los muelles, sobre una anguila y una almeja; arriba a la derecha, la vida escondida">
  <img src="docs/capturas/nivel6-2.png" width="256" alt="Aria, con THUNDER, cruza sin daño el agua electrificada por un cable roto">
  <img src="docs/capturas/nivel6-3.png" width="256" alt="Aria nada contra la corriente hacia una almeja y un buzo">
  <br>
  <sub>Por los muelles o por el fondo · El agua electrificada, que con THUNDER no hace nada · La corriente en contra y un buzo</sub>
</p>

Son de WATER menos el buzo, así que THUNDER les hace el doble.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo6N.png" width="96" alt="Cangrejo de hierro"> | **Cangrejo de hierro** | 3 | Es bajo: se le dispara agachada. Si le das de frente se cierra, pero la chispa de THUNDER atraviesa el caparazón |
| <img src="docs/capturas/enemigo6O.png" width="96" alt="Anguila"> | **Anguila** | 2 | Nada de lado a lado, ondulando. No sale del agua |
| <img src="docs/capturas/enemigo6Q.png" width="96" alt="Medusa"> | **Medusa** | 2 | Sube y baja despacio. Hay que medir el paso |
| <img src="docs/capturas/enemigo6X.png" width="96" alt="Almeja"> | **Almeja** | 3 | Cerrada no recibe daño. Tiembla, se abre un segundo y escupe una perla lenta: ese es el momento |
| <img src="docs/capturas/enemigo6Y.png" width="96" alt="Rana de cuerda"> | **Rana de cuerda** | 3 | Dos saltos cortos y uno largo. Croa antes del largo, que se pasa por debajo derrapando |
| <img src="docs/capturas/enemigo6Z.png" width="96" alt="Buzo"> | **Buzo** | 4 | Anda por el fondo. Levanta el ancla medio segundo y la lanza a tres bloques, a la altura del pecho: agáchate |

<table>
<tr>
<td width="282"><img src="docs/capturas/nivel6-jefe.png" width="256" alt="The Azure Sentinel embiste por el agua mientras Aria salta sobre un muelle"></td>
<td><b>El jefe: The Azure Sentinel</b> · 48 de vida, de WATER, débil a THUNDER<br><br>Lanza un arpón a tu altura: sáltalo, o húndete si estás en un muelle. Suelta cuatro burbujas que suben despacio y se revientan con un toque. Y se zambulle y embiste por el agua: súbete a un muelle. <br><br><b>Segunda fase</b>: una corriente te arrastra y cambia de lado con cada ataque, y levanta <b>géiseres</b>: dos columnas de agua, donde estás y al lado.<br><br>Entrega <b>WATER</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (18 cristales)</summary>

<img src="docs/capturas/nivel6-mapa.png" alt="El nivel 6 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Bajada con el primer conductor y su compuerta.
- Balsa honda, donde se salta más alto; otro conductor, en el fondo, abre la cueva del fragmento.
- Canal largo con dos anguilas. El conductor siguiente está detrás de una reja: el disparo pasa.
- Primera baliza y un túnel inundado con tres medusas.
- Dos rutas: por los muelles, con una rana, o por el fondo, con una almeja y una anguila. La vida escondida, arriba, se alcanza desde los muelles con BREEZE.
- Un cable roto que electrifica el agua: se cruza de bloque en bloque.
- Galería con dos cangrejos, segunda baliza y tres compuertas seguidas, con alguien detrás de cada una.
- Canal con la corriente en contra, con Surge en el fondo y un buzo al final.
- Antesala seca con la tercera baliza antes de la arena, que está medio inundada.

**Caminos altos**
- En lo alto del pozo inundado hay un bote: saltando no se llega, hay que nadar con TIDE.
- Con BREEZE, sobre la orilla derecha, tras la compuerta colgante, hay un corazón.

</details>

### Nivel 7: The Ember Foundry

> *Here the dead are given their iron bodies.*

La fundición donde los muertos reciben sus cuerpos de hierro.

- **Lava**: caer en ella es perder una vida. Cada gota de WATER deja una roca que dura hasta que mueres.
- **Suelo al rojo y llamas**: quitan un corazón. Con WATER puesta el suelo no quema, y su gota apaga las llamas.
- **Prensas, cintas y moldes**: las prensas caen siempre al mismo ritmo, las cintas arrastran a quien las pisa y los moldes sueltan un andante cada tres segundos hasta que apagas su quemador.

<p align="center">
  <img src="docs/capturas/nivel7-1.png" width="256" alt="Aria sobre un pilar entre la lava; una gota de WATER acaba de dejar una roca y una brasa salta a su lado">
  <img src="docs/capturas/nivel7-2.png" width="256" alt="Aria entre tres prensas; la de la derecha está abajo">
  <img src="docs/capturas/nivel7-3.png" width="256" alt="Un cucharón vuelca escoria sobre una pasarela con un conductor; detrás de una reja está la vida escondida">
  <br>
  <sub>Una gota de WATER deja una roca en la lava · Tres prensas a destiempo · El cucharón vuelca; tras la reja, la vida escondida</sub>
</p>

Son de FIRE menos la prensa y el cucharón, así que WATER les hace el doble.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo7W.png" width="96" alt="Andante de escoria"> | **Andante de escoria** | 3 | Al morir deja una llama un momento, salvo que lo venzas con WATER |
| <img src="docs/capturas/enemigo7N.png" width="96" alt="Brasa"> | **Brasa** | 1 | Salta fuera de la lava. Una burbuja avisa medio segundo antes |
| <img src="docs/capturas/enemigo7O.png" width="96" alt="Prensa"> | **Prensa** | no se rompe | Tiembla y cae, siempre al mismo ritmo: quita media vida |
| <img src="docs/capturas/enemigo7Q.png" width="96" alt="Cucharón"> | **Cucharón** | 4 | Corre por un raíl del techo. Se inclina medio segundo y vuelca: el suelo queda al rojo un segundo |
| <img src="docs/capturas/enemigo7X.png" width="96" alt="Caldera"> | **Caldera** | 5 | Anda despacio. Al tercer golpe silba un segundo y revienta. Con WATER se apaga y no revienta |
| <img src="docs/capturas/enemigo7Y.png" width="96" alt="Salamandra"> | **Salamandra** | 2 | Trepa por paredes y techos. Si pasas por debajo, abre la boca y escupe |

<table>
<tr>
<td width="282"><img src="docs/capturas/nivel7-jefe.png" width="256" alt="The Smith lanza tres bolas de escoria mientras una ola de WATER va hacia él"></td>
<td><b>El jefe: The Smith</b> · 48 de vida, de FIRE, débil a WATER<br><br>Su martillazo manda una onda a cada lado: salta. Tira tres bolas de escoria que dejan brasas dos segundos, y WATER las apaga. Y baja la prensa del centro: sal de su sombra. <br><br><b>Segunda fase</b>: los dos lados del suelo se ponen al rojo por turnos (con WATER no quema) y cae una <b>lluvia de metal</b> del techo, con sombras que avisan: busca el hueco.<br><br>No guarda ninguna voz: al vencerlo ganas dos corazones más.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (18 cristales)</summary>

<img src="docs/capturas/nivel7-mapa.png" alt="El nivel 7 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Lava ancha con el techo bajo: solo se cruza haciendo rocas con WATER.
- Tres saltos sobre la lava, con brasas, y dos cintas con andantes de escoria.
- Tres prensas a destiempo, con un cristal en cada sitio donde esperar, y la primera baliza.
- Franjas de suelo al rojo que vigila una salamandra.
- Dos rutas: la cinta con la prensa o la pasarela del cucharón, y la vida escondida tras su reja, que abre THUNDER.
- Otra lava ancha con dos brasas; el fragmento está en un hueco del techo.
- Moldes que sueltan un andante cada tres segundos hasta que apagas el quemador, la primera caldera y la segunda baliza.
- Cintas en contra sobre la lava, y otra que te lleva hacia una caldera. Surge al final.
- Antesala con la tercera baliza antes de la forja.

**Caminos altos**
- Encima de la pasarela del último cucharón, tras una reja (BREEZE para subir y THUNDER para abrirla), está el sabueso de **WING**.
- Al extremo del raíl del primer cucharón, en un tramo firme más bajo, hay un bote. Pide LEAP.

</details>

### Nivel 8: The Clockwork Gallery

> *Every gear keeps time for a song without end.*

La maquinaria que marca el compás del Motor. Se llega en el montacargas de la fundición.

- **Todo va al compás de la música**: engranajes, agujas, cucos y cajas de sorpresas se mueven con el tictac, un compás cada segundo y medio. Escuchar ayuda tanto como mirar.
- **Dos voces en la misma sala**: es el primer nivel que pide las cinco que has recuperado, y a veces una detrás de otra.
- **Agujas que son suelo**: en la esfera grande se cruza de aguja en aguja, y avanzan un cuarto de vuelta por compás.

<p align="center">
  <img src="docs/capturas/nivel8-1.png" width="256" alt="Aria en un engranaje que sube, con una rueda dentada debajo">
  <img src="docs/capturas/nivel8-2.png" width="256" alt="La esfera del reloj: una aguja hace de puente y una bailarina gira en el centro">
  <img src="docs/capturas/nivel8-3.png" width="256" alt="El cuarto de los juguetes: una caja de sorpresas abierta sobre la cinta">
  <br>
  <sub>Los engranajes llevan a Aria al compás · La esfera del reloj, con las agujas por suelo · El cuarto de los juguetes</sub>
</p>

Ninguno tiene elemento salvo el soldado, que lleva el suyo en el escudo.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo8N.png" width="96" alt="Rueda dentada"> | **Rueda dentada** | 3 | Rueda, rebota en las paredes y sube escalones de un bloque |
| <img src="docs/capturas/enemigo8O.png" width="96" alt="Soldado de cuerda"> | **Soldado de cuerda** | 3 | Avanza a tirones. Su escudo lo para todo de frente menos la voz que lo vence, que se lo rompe de un toque: FIRE el de hielo, THUNDER el de agua |
| <img src="docs/capturas/enemigo8Q.png" width="96" alt="Cuco"> | **Cuco** | 2 | Asoma medio segundo antes de salir de su casilla, cada cuatro compases, y vuelve a entrar |
| <img src="docs/capturas/enemigo8X.png" width="96" alt="Caja de sorpresas"> | **Caja de sorpresas** | 3 | Parece un bloque con una estrella, y se puede pisar. La tapa tiembla y la cabeza salta, siempre a compás. Cerrada no recibe daño |
| <img src="docs/capturas/enemigo8Y.png" width="96" alt="Ratón de cuerda"> | **Ratón de cuerda** | 1 | Corre tres segundos y se para uno a darse cuerda. Tan bajo que hay que agacharse para darle |
| <img src="docs/capturas/enemigo8Z.png" width="96" alt="Bailarina"> | **Bailarina** | 3 | Mientras gira devuelve los disparos. Cada dos compases se para un momento: es cuando se le da |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe8-pendulo.png" width="256" alt="El péndulo barre la arena por encima de Aria, que se agacha, y The Metronome espera a la derecha"><br><img src="docs/capturas/jefe8-agujas.png" width="256" alt="Las agujas de la esfera caen sobre media arena y Aria está en la otra media"></td>
<td><b>El jefe: The Metronome</b> · 64 de vida, de un elemento que cambia cada cuatro compases<br><br>Su color dice cuál es, y una campana avisa antes del cambio: ponte la voz que lo vence. Un péndulo barre la arena, y su sombra pasa un compás antes: agáchate. Suelta dos ruedas que rebotan y da una campanada con una onda a cada lado: salta.<br><br><b>Segunda fase</b>: el compás se acelera, con la música, y las <b>agujas de la esfera del fondo</b> caen sobre media arena cada vez. Hay que cambiar de lado a cada compás.<br><br>No guarda ninguna voz: al vencerlo, el disparo se carga en dos tercios del tiempo.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (29 cristales)</summary>

<img src="docs/capturas/nivel8-mapa.png" alt="El nivel 8 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- El montacargas y el primer engranaje, sin peligro debajo.
- Una barricada de madera y, detrás, un vacío de 7 bloques: FIRE y luego WIND. De las tablas sale corriendo un ratón.
- Tres engranajes a compás y dos ruedas sueltas.
- Un ventilador y un conductor: ICE para las aspas y THUNDER abre la reja antes de que vuelvan a girar. Primera baliza.
- Dos soldados de cuerda, uno con escudo de hielo y otro de agua.
- Dos rutas: por la viga se va a la vida escondida, detrás de una llama que apaga WATER; por la zanja se sigue, con una rueda y el primer cuco.
- Lava de 9 bloques con el techo bajo y un ventilador que te echa de las rocas: WATER e ICE. Al otro lado, un bloque con una estrella que no es un bloque.
- La esfera del reloj, con una bailarina en el centro y la segunda baliza. El fragmento está dentro: se abre cuando las dos agujas marcan las doce.
- El cuarto de los juguetes, sobre una cinta: dos cajas de sorpresas, un ratón y un cuco.
- Una reja al otro lado de un vacío de 7: THUNDER la abre desde aquí y WIND cruza. Detrás, una bailarina y un soldado guardan el Surge.
- Antesala con la tercera baliza y una cápsula. El tictac se acelera.

**Caminos altos**
- Encima del techo de la lava hay un bote. Pide LEAP.
- Sobre el vacío de la reja, en una viga suelta, hay un corazón y cristales a los que solo se llega volando: pide WING.

</details>

### Nivel 9: The Crimson Keep

> *Five singers sleep inside. Something else is awake.*

El castillo que se ve al fondo desde la pantalla de título y desde el primer nivel. En sus salas duermen las cinco cantoras, cada una en una urna de cristal.

- **La campana**: toca cada cinco segundos, y con cada toque los guardias, las gárgolas y las armaduras cambian de elemento y de color, en el orden de la rueda.
- **Cinco salas, una por voz**: fuego, hielo, viento, trueno y agua.
- **Cantores que protegen**: mientras uno canta, nadie más recibe daño.

<p align="center">
  <img src="docs/capturas/nivel9-1.png" width="256" alt="La sala del fuego: una barricada de madera, un candelabro que cae y una cantora dormida en su urna">
  <img src="docs/capturas/nivel9-2.png" width="256" alt="El salón de las armaduras: una de ellas no es de adorno">
  <img src="docs/capturas/nivel9-3.png" width="256" alt="Las cinco urnas juntas y un sexto hueco vacío">
  <br>
  <sub>La sala del fuego, con la primera cantora en su urna · Una de las armaduras no es de adorno · Las cinco urnas, y un sexto hueco</sub>
</p>

Los que cambian con la campana llevan el color de su elemento: mira antes de elegir voz.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo9E.png" width="96" alt="Guardia real"> | **Guardia real** | 3 | Un guardián con escudo, de un elemento distinto a cada campanada |
| <img src="docs/capturas/enemigo9D.png" width="96" alt="Gárgola"> | **Gárgola** | 2 | Quieta como una estatua hasta que pasas por debajo; entonces se tira |
| <img src="docs/capturas/enemigo9N.png" width="96" alt="Candelabro"> | **Candelabro** | 1 | Tiembla y cae |
| <img src="docs/capturas/enemigo9O.png" width="96" alt="Cantor de palacio"> | **Cantor de palacio** | 3 | No ataca. Mientras canta, los demás no reciben daño: véncelo primero |
| <img src="docs/capturas/enemigo9Q.png" width="96" alt="Armadura"> | **Armadura** | 4 | Parece un adorno. Cuando ya has pasado, cruje medio segundo y te lanza la alabarda por la espalda, a la altura del pecho |
| <img src="docs/capturas/enemigo9X.png" width="96" alt="Espejo"> | **Espejo** | 1 | No ataca, pero te devuelve los toques. Lo rompe un especial de cualquier voz |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe9-cargado.png" width="256" alt="Echo, frente a Aria en el salón del trono, brilla antes de soltar su disparo cargado"><br><img src="docs/capturas/jefe9-voz.png" width="256" alt="Echo usa el especial de la voz que está cantando"></td>
<td><b>El jefe: Echo</b> · 80 de vida (128 en HARD), un elemento que cambia para vencer a tu voz<br><br>Es el Centinela del nivel 1, reconstruido: oyó a Aria en aquel combate y la copia. Cada cinco segundos canta la voz que vence a la tuya, y lo avisa: entonces te toca cambiar a ti ([qué voz usar](#contra-echo)). Contra CRIMSON se queda sin elemento. Dispara al pecho (agáchate), derrapa (salta) y suelta un disparo cargado (salta).<br><br><b>Segunda fase</b>: usa también el <b>especial de la voz que esté cantando</b>: embestida, escarcha, torbellino, rayos u ola.<br><br>Al vencerlo, Aria se queda con su propia voz: ya no hace falta que la preste nadie. Sonará en el último combate.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (21 cristales)</summary>

<img src="docs/capturas/nivel9-mapa.png" alt="El nivel 9 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Puente levadizo y patio, con dos guardias reales que cambian de color cuando toca la campana.
- Sala del fuego: barricadas y dos candelabros. Al fondo duerme la primera cantora.
- Sala del hielo: dos ventiladores enfrentados, un guardia y la primera gárgola.
- Sala del viento: una galería rota con un vacío de 7. La primera baliza está al llegar.
- Un cantor de palacio con dos guardias.
- Dos rutas: el salón, con su fila de armaduras, o las vigas, con dos gárgolas. La vida escondida está tras un ventilador, que se para con ICE.
- Sala del trueno: tres conductores, en el orden que marcan las vidrieras. El último está detrás del primer espejo.
- Sala del agua: lava de 9 bloques con el techo bajo y dos gárgolas. Segunda baliza.
- Gran salón: un cantor, un guardia, una armadura y un espejo. El espejo que no refleja a Aria es una puerta, y detrás está el fragmento.
- Escalera de honor con dos candelabros y un guardia. Surge arriba.
- Las cinco urnas, juntas, y un sexto hueco vacío. Tercera baliza y cápsula.

**Caminos altos**
- En la galería rota, sobre una repisa, hay un bote. Pide BREEZE.
- En el desván, encima del techo de la lava, un corazón y cristales. Pide WING.

</details>

### Nivel 10: The Requiem Engine

> *One song. One last note.*

Detrás del trono está el órgano, y dentro, el Motor. Se abre cuando has vencido a los otros nueve.

- **No enseña nada nuevo**: es todo lo aprendido, junto.
- **Cada baliza calla un canal de la música**: al llegar al jefe solo queda el bajo.
- **Teclas y pentagramas**: cada tecla se hunde al pisarla y suelta una nota, y las cinco líneas del pentagrama son plataformas.

<p align="center">
  <img src="docs/capturas/nivel10-1.png" width="256" alt="Aria sobre una línea del pentagrama mientras tres notas lo recorren">
  <img src="docs/capturas/nivel10-2.png" width="256" alt="Un tubo del órgano sube a Aria con su soplido">
  <img src="docs/capturas/nivel10-3.png" width="256" alt="Tres coristas cantan a la vez, cada uno en su balcón">
  <br>
  <sub>Las cinco líneas del pentagrama son suelo · Los tubos soplan a compás y te suben · Tres coristas cantan juntos</sub>
</p>

Las notas son de FIRE o de WIND, y cambian todas a la vez cada cuatro compases. Los demás no tienen elemento.

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo10E.png" width="96" alt="Guardia real"> | **Guardia real** | 3 | El del castillo. Aquí no hay campana: no cambia |
| <img src="docs/capturas/enemigo10N.png" width="96" alt="Nota"> | **Nota** | 1 | Recorre una línea del pentagrama. Naranja es FIRE; verde, WIND |
| <img src="docs/capturas/enemigo10O.png" width="96" alt="Tubo"> | **Tubo** | no se rompe | No es un enemigo: sopla a compás y sube a Aria |
| <img src="docs/capturas/enemigo10Q.png" width="96" alt="Fuelle"> | **Fuelle** | 4 | El de los molinos, conectado al órgano: sopla a compás |
| <img src="docs/capturas/enemigo10X.png" width="96" alt="Batuta"> | **Batuta** | 3 | Flota marcando el compás. Al cuarto tiempo te señala medio segundo y lanza una esquirla recta |
| <img src="docs/capturas/enemigo10Y.png" width="96" alt="Corista"> | **Corista** | 2 | Toman aire medio segundo y cantan juntos. Con tres, la onda cruza la pantalla a la altura del pecho; cuantos menos quedan, menos llega |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe10-maestro.png" width="256" alt="El Maestro dirige desde el balcón y tres líneas del pentagrama brillan antes de las notas"><br><img src="docs/capturas/jefe10-tubos.png" width="256" alt="Uno de los cinco tubos del órgano suena y ataca; los demás callan"></td>
<td><b>El jefe: The Maestro</b> · dos barras: la suya, de 48, y la del órgano, cinco tubos de 8<br><br>Dirige desde el balcón. Hace brillar tres líneas del pentagrama y por ellas entran tres notas: la baja se salta o se pasa agachada, según cuál sea. Te señala con la batuta y lanza una esquirla. Y cada poco baja al teclado: es cuando mejor se le pega.<br><br><b>Segunda fase</b>: se sienta al órgano y toca contra ti los <b>cinco tubos</b>, uno por elemento. Solo recibe daño el que suena, en la boca, y la voz que lo vence le hace el doble. Cada uno ataca a su manera: llamas, carámbanos, viento con plumas, rayos y burbujas. Si caes aquí, vuelves a esta fase.<br><br>Al callar el último, el órgano se abre: detrás está el <a href='#el-tablero'>nivel oculto</a>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (25 cristales)</summary>

<img src="docs/capturas/nivel10-mapa.png" alt="El nivel 10 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Dentro del órgano: la música suena con sus cuatro canales y un tubo de aire sube a Aria.
- Un teclado: cada tecla se hunde y suelta una nota por el pentagrama.
- Las cinco líneas del pentagrama, como plataformas, con notas de fuego y de viento.
- Dos tubos que soplan a compás. En la primera baliza calla un canal.
- Tubos que suben y bajan y, entre ellos, un guardia.
- Dos rutas entre los fuelles, con una nota suelta. La vida escondida está tras una reja, que abre THUNDER.
- Un vacío de 8 sobre el fuelle mayor. Al otro lado, la primera batuta.
- Lava de la caldera, 9 bloques con el techo bajo, y un fuelle que te empuja fuera de las rocas. En la segunda baliza calla otro canal.
- Dos rejas con sus conductores: tras la primera cantan tres coristas y tras la segunda hay un guardia.
- El último pentagrama, con una nota, una batuta y dos coristas. Surge.
- En la tercera baliza queda solo el bajo. Dos cápsulas antes del teclado mayor.

**Caminos altos**
- En un balcón, cinco bloques por encima del teclado y entre los tubos, hay un bote. Pide BREEZE.
- En otro balcón más alto, sobre el fuelle mayor, un corazón y cristales. Pide WING.

</details>

### Etapa I: Kyrie

> *The choir is empty. It sings all the same.*

La primera etapa del nivel oculto. El coro vacío, bajo el órgano: sillerías de madera en gradas, cirios y hábitos sin nadie dentro.

- **Elige tu voz**: en cuatro sitios el camino se parte en dos puertas, cada una con la señal de su voz, y vale cualquiera de las dos. Una da a un tramo corto con un enemigo; la otra, a uno más largo con cristales.
- **No todos los hábitos están vacíos**: los de adorno no se mueven. El que respira se levanta cuando ya has pasado.
- **La lava, aquí, es cera fundida**: cada gota de WATER deja un trozo duro.

<p align="center">
  <img src="docs/capturas/nivel11-1.png" width="256" alt="Aria ante una puerta de madera con la señal del fuego; debajo, una reja con la del rayo">
  <img src="docs/capturas/nivel11-2.png" width="256" alt="Aria dispara a un cirio errante, con una vida guardada detrás de una llama">
  <img src="docs/capturas/nivel11-3.png" width="256" alt="Tres coristas en la grada mayor">
  <br>
  <sub>Arriba, FIRE; abajo, THUNDER · La vida está detrás de una llama: la apaga WATER · La grada mayor</sub>
</p>

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo11N.png" width="96" alt="Capucha"> | **Capucha** | 2 | Un hábito que respira. Cuando ya has pasado se levanta y flota hacia ti por la espalda. Si te vuelves a mirarlo, cae al suelo como un trapo |
| <img src="docs/capturas/enemigo11O.png" width="96" alt="Cirio errante"> | **Cirio errante** | 2 | FIRE. Anda por los respaldos, se encoge y salta hacia ti |
| <img src="docs/capturas/enemigo11Q.png" width="96" alt="Murciélago"> | **Murciélago** | 2 | El de la cripta: cuelga como una campanilla, cae y se va en zigzag |
| <img src="docs/capturas/enemigo11Y.png" width="96" alt="Corista"> | **Corista** | 2 | El del Motor: toman aire y cantan juntos. Cuantos más son, más lejos llega la onda. Aquí, una de cada dos ondas que salen al pecho vuelve una vez |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe11-coro.png" width="256" alt="Una de las cinco capuchas del coro se enciende y ataca"><br><img src="docs/capturas/jefe11-acorde.png" width="256" alt="El acorde: una cortina de notas con un solo hueco"></td>
<td><b>El jefe: The Empty Choir</b> · 96 de vida, entre las cinco; el elemento, el de la que canta<br><br>Cinco capuchas en sus sillas, una por voz. Cantan por turnos: la que se levanta se enciende con su color, y solo ella hace daño y lo recibe. Cada una tiene su ataque: una nota rasante a cada lado, tres que caen, una onda al pecho, una nota en arco y otra que rueda botando.<br><br><b>Segunda fase</b>: cantan de dos en dos. Cada cinco turnos se levantan todas para <b>el acorde</b>: una cortina de notas por toda la arena, con un solo hueco que brilla antes.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero</b> (26 cristales)</summary>

<img src="docs/capturas/nivel11-mapa.png" alt="La etapa Kyrie entera, en tres filas de cuatro pantallas">

</details>

### Etapa II: Dies Irae

La biblioteca del coro, en llamas: estanterías carbonizadas, atriles volcados y pentagramas que arden.

- **No todo lo caído está muerto**: hay atriles de adorno y atriles que humean. Esos se enderezan.
- **El fuego cae de la música**: las notas en llamas cuelgan de las líneas y se sueltan cuando te acercas.
- Cada puerta lleva al lado la señal de la voz que pide.

<p align="center">
  <img src="docs/capturas/nivel12-1.png" width="256" alt="Aria salta ante un arco en llamas, con una nota ardiendo encima">
  <img src="docs/capturas/nivel12-2.png" width="256" alt="Un atril lanza hojas ardiendo en abanico">
  <img src="docs/capturas/nivel12-3.png" width="256" alt="Aria cruza un foso de llamas hacia los tubos del órgano">
  <br>
  <sub>Una nota a punto de caer · El atril se ha enderezado y lanza sus hojas · Al otro lado del foso, los tubos</sub>
</p>

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo12N.png" width="96" alt="Nota en llamas"> | **Nota en llamas** | 1 | FIRE. Cuelga de un pentagrama. Se enciende cuando estás cerca, cae y corre por el suelo |
| <img src="docs/capturas/enemigo12O.png" width="96" alt="Atril"> | **Atril** | 3 | Parece volcado, pero humea. Se endereza medio segundo y lanza tres hojas ardiendo en abanico |
| <img src="docs/capturas/enemigo12W.png" width="96" alt="Andante de escoria"> | **Andante de escoria** | 3 | FIRE. El de la fundición: al morir deja una llama, salvo que lo venzas con WATER |
| <img src="docs/capturas/enemigo12X.png" width="96" alt="Cirio"> | **Cirio** | 2 | FIRE. El de la catedral, pero aquí derrama dos gotas, una a cada lado |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe12-compas.png" width="256" alt="La batuta en llamas enciende uno de los cuatro tiempos del suelo"><br><img src="docs/capturas/jefe12-redoble.png" width="256" alt="En la segunda fase el redoble recorre los cuatro tiempos"></td>
<td><b>El jefe: The Last Measure</b> · 32 de vida · FIRE, débil a WATER<br><br>La batuta del Maestro, hecha llama. El suelo tiene cuatro tiempos: el que brilla es el que va a arder. Entre compás y compás baja a dirigir a la altura del pecho, y ahí es donde se le pega. También suelta tres brasas en abanico.<br><br><b>Segunda fase</b>: enciende dos tiempos a la vez y aparece <b>el redoble</b>, los cuatro de un lado a otro. Se cruza hacia uno que ya haya ardido.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero</b> (27 cristales)</summary>

<img src="docs/capturas/nivel12-mapa.png" alt="La etapa Dies Irae entera, en tres filas de cuatro pantallas">

</details>

### Etapa III: Lacrimosa

La nave inundada, bajo la lluvia: bóvedas rotas, vidrieras apagadas y estatuas que lloran.

- **El agua sube y baja**: en dos sitios la mueve un conductor, una sola vez. En otros dos, una pila con cabeza de león: un toque de WATER la cambia, y otro la devuelve.
- **El agua no solo moja**: pone a flote los bancos que hacen de puente y arrastra los restos que atascan el paso.
- **Los bancos se dan la vuelta** poco después de pisarlos. Antes se balancean.

<p align="center">
  <img src="docs/capturas/nivel13-1.png" width="256" alt="Aria sobre un banco que flota en una balsa honda">
  <img src="docs/capturas/nivel13-2.png" width="256" alt="La primera pila, con una estatua que la vigila bajo el agua">
  <img src="docs/capturas/nivel13-3.png" width="256" alt="Dos estatuas a los lados de la nave">
  <br>
  <sub>Los bancos aguantan medio segundo · La pila cambia la altura del agua · Las estatuas lloran si te tienen delante</sub>
</p>

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo13N.png" width="96" alt="Estatua que llora"> | **Estatua que llora** | 3 | Cada dos segundos se le llenan los ojos y suelta tres lágrimas que ruedan hacia ti. Si estás a su espalda, no llora |
| <img src="docs/capturas/enemigo13O.png" width="96" alt="Banco vivo"> | **Banco vivo** | no se rompe | Se puede pisar. Al medio segundo se da la vuelta, y luego vuelve |
| <img src="docs/capturas/enemigo13Q.png" width="96" alt="Medusa"> | **Medusa** | 2 | WATER. La del acueducto: sube y baja despacio |
| <img src="docs/capturas/enemigo13X.png" width="96" alt="Nubarrón"> | **Nubarrón** | 3 | THUNDER. El de las agujas, pero aquí descarga dos veces seguidas antes de descansar |
| <img src="docs/capturas/enemigo13Z.png" width="96" alt="Pila"> | **Pila** | no se rompe | No es un enemigo: un toque de WATER cambia el agua de su tramo |

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe13-badajo.png" width="256" alt="La campana se para sobre Aria antes de caer"><br><img src="docs/capturas/jefe13-marea.png" width="256" alt="La marea sube y la campana ataca desde el agua"></td>
<td><b>El jefe: The Weeping Bell</b> · 48 de vida · WATER, débil a THUNDER<br><br>Una campana con rostro que se balancea de su cadena. Agachada, te pasa por encima. Se para sobre ti y cae a plomo, con una onda a cada lado; suelta lágrimas que ruedan, y tañe un anillo a la altura del pecho. Cuando mejor se le pega es en el suelo, después de caer.<br><br><b>Segunda fase</b>: <b>la marea</b>. El suelo se moja, el agua sube tres bloques y un remolino tira de ti mientras la campana sigue atacando.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero</b> (24 cristales)</summary>

<img src="docs/capturas/nivel13-mapa.png" alt="La etapa Lacrimosa entera, en tres filas de cuatro pantallas">

</details>

### Etapa IV: Lux Aeterna

La subida hacia la luz, primero por dentro de la torre y luego por fuera, entre nubes. Los colores aclaran tramo a tramo: rojo, cobre, oro y blanco.

- **Todas las voces**, una detrás de otra, y al final de dos en dos.
- **Páginas de partitura que flotan**: suben y bajan al compás de la música.

<p align="center">
  <img src="docs/capturas/nivel14-1.png" width="256" alt="Aria sobre una página que flota y un ángel de latón que cruza en arco">
  <img src="docs/capturas/nivel14-2.png" width="256" alt="Campanas con cristales y páginas que cortan">
  <img src="docs/capturas/nivel14-3.png" width="256" alt="Aria entre las nubes, sobre el vacío">
  <br>
  <sub>Un ángel cruza de lado a lado · Por las campanas o por las páginas · Fuera, entre las nubes</sub>
</p>

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Enemigo | Aguante | Qué hace |
|---|---|---|---|
| <img src="docs/capturas/enemigo14N.png" width="96" alt="Ángel de latón"> | **Ángel de latón** | 3 | WIND. Espera en lo alto con las alas plegadas. Las abre medio segundo y cruza en arco hasta el otro lado |
| <img src="docs/capturas/enemigo14O.png" width="96" alt="Página que corta"> | **Página que corta** | 1 | Cruza la pantalla en zigzag. Se rompe de un toque |
| <img src="docs/capturas/enemigo14E.png" width="96" alt="Guardia real"> | **Guardia real** | 3 | El del Motor |
| <img src="docs/capturas/enemigo14X.png" width="96" alt="Batuta"> | **Batuta** | 3 | La del Motor: en el cuarto tiempo te señala y lanza dos esquirlas, la segunda más baja |

#### Los nueve portales

Al final de la etapa hay una sala con **nueve portales**, uno por cada jefe de los niveles 1 a 9, con su emblema. ARRIBA delante de uno te lleva a su arena, con su música y sus dos fases.

- Se hacen **en el orden que quieras**. Al vencer vuelves delante del portal, que queda sellado, con la barra llena.
- Caer dentro de una de las nueve arenas cuesta una vida y te devuelve a la baliza de la sala. **Lo sellado sigue sellado**, también si continúas tras quedarte sin vidas. Solo se borra al salir de la etapa.
- Si caes contra The Heart, en cualquier fase, Aria reaparece delante del portal del corazón. En EASY y NORMAL el combate sigue en la fase a la que habías llegado; en HARD empieza de nuevo. Los nueve portales siguen vencidos.
- Con los nueve sellados se enciende **el portal del corazón**, que lleva al jefe final.

<p align="center">
  <img src="docs/capturas/portales.png" width="256" alt="La sala con los nueve portales encendidos y el portal del corazón apagado">
  <img src="docs/capturas/portales-abierto.png" width="256" alt="Los nueve portales sellados y el portal del corazón encendido">
  <br>
  <sub>Al llegar · Con los nueve sellados se abre el último</sub>
</p>

<table>
<tr>
<td width="282"><img src="docs/capturas/jefe14-anillo.png" width="256" alt="The Heart lanza un anillo de notas"><br><img src="docs/capturas/jefe14-invisible.png" width="256" alt="El corazón no está y las cuerdas de piano se tensan"><br><img src="docs/capturas/jefe14-aviso.png" width="256" alt="Un destello verde avisa de dónde va a salir"><br><img src="docs/capturas/jefe14-vuelve.png" width="256" alt="El corazón ha vuelto, con el centro del color de su elemento"></td>
<td><b>El jefe final: The Heart</b> · tres fases y dos barras de 48<br><br>El corazón del Motor, entre cuerdas de piano. En las dos primeras fases cambia de elemento cada pocos segundos, con un parpadeo antes.<br><br><b>Primera fase</b>: quieto, a la altura de un salto. Lanza un anillo de notas con un solo hueco, que brilla antes; tensa tres cuerdas, que vibran antes de hacer daño, y late con una onda a cada lado.<br><br><b>Segunda fase</b>: Aria canta con las cinco voces. Se vuelve blanca, pega doble y su barra no baja. Él responde con dos anillos seguidos.<br><br><b>Tercera fase</b>: se raja, la barra se llena otra vez y <b>se hace invisible</b>. Mientras no está, ataca y no se le puede tocar. Un destello avisa de dónde va a salir y de qué color. Vuelve unos dos segundos y medio (en EASY algo más de tres; en HARD, dos), y <b>solo le hiere la voz que vence a ese color</b>: las demás rebotan. Hay tiempo de abrir el menú y cambiar.<br><br>Si caes, en la fase que sea, vuelves a la sala de los portales y el combate empieza desde la primera.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero</b> (26 cristales)</summary>

<img src="docs/capturas/nivel14-mapa.png" alt="La etapa Lux Aeterna entera, en tres filas de cuatro pantallas">

</details>

### Los finales

Al caer The Heart se abre el final: cinco escenas y THE END. Después sale la melodía de tu partida, por si quieres seguir otro día.

<p align="center">
  <img src="docs/capturas/final-cantoras.png" width="256" alt="Las cinco cantoras despiertan una a una">
  <img src="docs/capturas/final-voz.png" width="256" alt="Aria canta con su propia voz y las notas salen de todos los colores">
  <img src="docs/capturas/final-muertos.png" width="256" alt="Los muertos de hierro se tumban a escuchar bajo la luna">
</p>

En cada nivel del 2 al 9 hay escondido un fragmento de la última página del Réquiem. Si te falta alguno, tras THE END lo verás.

<details>
<summary><b>Qué pasa con los ocho fragmentos</b> (cuenta el final secreto)</summary>

<p align="center">
  <img src="docs/capturas/final-pagina.png" width="256" alt="La página con siete notas y un hueco, y el Maestro de pie">
  <img src="docs/capturas/final-maestro.png" width="256" alt="El Maestro arranca la última página del libro">
  <img src="docs/capturas/final-teclado.png" width="256" alt="Aria sobre un teclado de ocho teclas con una encendida">
</p>

Con la página entera sale otro final, y **se juega**: Aria pisa en orden las teclas que se encienden y toca la última página. No hay tiempo ni daño y no se puede perder. Lo que viene después, mejor verlo.

</details>

## Construir desde el código

Solo hace falta Python 3 (sin paquetes). El ensamblador 6502 y los conversores de gráficos y música están en el proyecto.

```powershell
python build.py
```

Genera dos ROMs, `build/crimson_requiem.nes` (inglés) y `build/crimson_requiem_es.nes` (español), con sus `build/symbols.txt` y `build/symbols_es.txt` (valor de cada nombre y, si es una etiqueta, su posición en la ROM). Se juegan igual y las melodías de una valen en la otra. `NES_IDIOMA=es` hace que las pruebas jueguen la española.

## Estructura

```
build.py            construye la ROM
src/
  main.asm          reparto del cartucho en bancos, arranque y vectores
  defs.asm          registros, constantes y mapa de RAM
  system.asm        cambio de bancos, NMI, interrupción del marcador, paletas, mandos, textos
  screens.asm       título, dificultad, presentación, fin de juego y victoria
  scene.asm         reproductor de escenas: texto letra a letra, figuras y tintes
  story.asm         lo que se mueve en cada escena de la intro
  ending.asm        los dos finales y el teclado de la última página
  song.asm          la contraseña: la melodía que se enseña y la que se canta
  play.asm          bucle del nivel y cámara
  level.asm         carga del nivel en la RAM del cartucho, colisión y columnas al desplazar
  player.asm        física y estados de Aria
  shots.asm         disparos, balas enemigas, efectos y choques
  objects.asm       aparición, daño y objetos que se recogen
  boss.asm          lo común a todos los jefes
  sprites.asm       armado de la OAM y reparto del parpadeo
  hud.asm           marcador
  audio.asm         motor de música y efectos
  world1.asm...     banco de cada nivel: sus enemigos y sus mecánicas
  foe_*.asm         enemigos que comparten varios niveles
  foelib.asm        ayudas para programar enemigos
  voices.asm        las seis voces: disparos, especiales y daño por elementos
  blocks.asm        bloques con efecto: hielo, cintas, agua, lava, rejas...
  menu.asm          el menú de Start
  suits.asm         los cuatro trajes
  board.asm         el tablero de jefes y el mapa del nivel oculto
  drone.asm         el vuelo del dron
  room.asm          sala de pruebas, con todas las voces y todos los bloques
  boss1.asm...      banco de cada jefe: ataques y dibujo
  bank.asm          lo que lleva todo banco de nivel o de jefe
  hints.asm         los avisos del marcador: consejos, nombres de jefe y ayuda del menú
assets/             gráficos, historia y niveles en texto (docs/ASSETS.md, HISTORIA.md y NIVELES.md)
tools/              ensamblador, conversores, banco de pruebas, andamio.py y capturas.py
docs/               guías para hacer niveles, dibujos y escenas, y las capturas de este README
tests/              pruebas del ensamblador y de la partida
```

### Cómo funciona

- El **bucle principal** calcula un cuadro (física, enemigos, OAM, cambios pendientes de vídeo) y espera a la **NMI**, que los vuelca en el vblank: OAM por DMA, una columna del nivel, paleta, cola de VRAM y páginas de gráficos.
- El **HUD** queda fijo gracias a la interrupción por línea del MMC3: el scroll cambia en la línea 31 sin que el juego espere.
- Cada **nivel** mide 192×13 metatiles de 16×16 y se carga columna a columna según avanza la cámara, en los dos sentidos. Al empezar se copia entero a la RAM del cartucho (`$6000`), así que el juego puede cambiar bloques.
- **Bancos de programa**, de 8 KB: el motor ocupa los dos últimos, siempre en `$C000`; en `$8000` van las voces y el menú (y la música mientras suena) y en `$A000` el nivel, el jefe o las pantallas. `src/main.asm` tiene el reparto.
- **Gráficos**, en páginas de 1 KB: 4 de fondo por nivel, 1 para la pose de Aria (hay dos y se turnan), 1 de objetos y disparos y 2 de enemigos o de jefe.
- **Sprites** de 8×16. Aria tiene huecos fijos de OAM; el resto rota cada cuadro, así que con más de 8 en una línea parpadean en vez de desaparecer. Pasa sobre todo cuando sus disparos coinciden con un guardián, una torreta o el jefe. Chispas, explosiones y polvo se dibujan en cuadros alternos para dejar sitio a lo demás.

## Pruebas

```powershell
python tests/playtest.py fceumm
python tests/todo.py          # las dos ROMs en los tres núcleos y los 14 mapas
```

Juega la ROM sin ventana con un núcleo libretro (`fceumm`, `mesen` o `nestopia`, de una instalación de RetroArch o EmuDeck), leyendo la RAM. Cubre movimiento, salto, agacharse, derrapar, disparos, daño, muerte, puntos de control, fin de juego, el recorrido completo de los dos primeros niveles, el tablero, los trajes, la contraseña, la continuación de la partida tras quedarse sin vidas, los enemigos y el jefe de cada nivel, el picado del dron, el aviso de la torreta, el escudo del guardián, la compuerta, las púas, las cápsulas, la caída del botín, que lo que se ve coincida con los dibujos y varios casos límite. Las pruebas van por grupos, cada uno en su proceso. Necesita Pillow solo para `--shots`.

`python tests/nivel.py 3` comprueba un nivel entero: un robot lo cruza con las voces que se tienen al llegar, cada enemigo avisa y hace el daño del plan, el jefe se puede ganar y nada pasa de los límites de la consola. Deja fotos de sus doce tramos en `build/nivel3/`. `python tests/escena.py intro1` hace lo mismo con una escena, en `build/escenas/`.

`tests/rompe.py` prueba las pruebas: cambia el código a propósito, en copias temporales, y dice qué cambios no nota ninguna.

`tests/dificultad.py` mide los 14 jefes en las tres dificultades (tabla en [docs/DIFICULTAD.md](docs/DIFICULTAD.md)), `tests/parpadeo.py` cuánto parpadea cada combate y `tests/soak.py` juega al azar buscando cuelgues. Lo que solo puede probar una persona tiene su guion: [consola real](docs/QA_CONSOLA.md), [partidas](docs/QA_JUGADORES.md) y [sonido](docs/QA_AUDIO.md).

`tests/test_asm.py` contrasta el ensamblador con el `nestest.log` de referencia: lo busca en la carpeta del emulador, o se le pasa la ruta. Sin él no compara ningún opcode.

Las imágenes de este README salen también de jugar la ROM: `python tools/capturas.py` las rehace todas en unos segundos, y `python tools/capturas.py nivel6 voz`, solo las que empiecen así. Necesita Pillow.

## Límites conocidos

- Probada en emuladores, no en una consola real.
- Pensada para NTSC. En PAL y Dendy la música mantiene el tempo; el resto del juego va más lento.
