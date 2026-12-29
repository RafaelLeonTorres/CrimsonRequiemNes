# CRIMSON REQUIEM

<p align="center">
  <img src="docs/capturas/titulo.png" width="512" alt="Pantalla de título: el logotipo sobre un bosque, una torre en ruinas y la luna">
</p>

Juego original de plataformas y acción para NES, en desarrollo. Aria es la única cantora de su coro que conserva la voz, y sale a recuperar las otras cinco. Cada una que consigue le cambia el color, el disparo y los sitios a los que puede llegar.

Ya se juega desde la intro hasta el jefe del nivel 7, con seis voces, 40 enemigos distintos, tres dificultades y una contraseña que es una melodía. Lo que falta, hasta el nivel 10 y los dos finales, está en [PLAN.md](PLAN.md).

ROM: [build/crimson_requiem.nes](build/crimson_requiem.nes) · mapper 4 (MMC3) · 256 KB de PRG + 256 KB de CHR + 8 KB de RAM · NTSC

**Índice**: [La historia](#la-historia) · [Cómo jugar](#cómo-jugar) · [Las voces](#las-voces) · [Reglas](#reglas) · [Los niveles](#los-niveles) · [Construir desde el código](#construir-desde-el-código) · [Estructura](#estructura) · [Pruebas](#pruebas) · [Límites conocidos](#límites-conocidos)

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

Es la intro del juego: seis escenas y unos 46 segundos. Sale al encender, y el título la repite tras 15 segundos sin tocar nada. A pasa a la escena siguiente y Start la salta entera.

## Cómo jugar

Abre la ROM en cualquier emulador de NES que admita el mapper 4. Las pruebas la juegan en FCEUmm, Mesen y Nestopia. Con el emulador propio, que está en la carpeta de al lado:

```powershell
& "..\Emulador NES\NesEmu.exe" "build\crimson_requiem.nes"
```

| Botón (mando 1) | Acción |
|---|---|
| Izquierda / derecha | Andar. Aria echa a correr en un cuarto de segundo si mantienes la dirección |
| A | Saltar. Cuanto más lo mantienes, más alto |
| Abajo | Agacharse. Las balas a la altura del pecho le pasan por encima, y puede disparar agachada |
| Abajo + A | Derrapar. Pasa por huecos de un bloque de alto; pulsar A otra vez lo corta con un salto. Mientras derrapa no dispara, pero no pierde la carga |
| B | Disparo de energía (3 en pantalla como mucho) |
| Mantener B y soltar | El especial de la voz (1 segundo). Con CRIMSON, disparo cargado: 4 de daño y atraviesa a los que destruye |
| Start | Empezar, y saltarse la historia. En la partida, pausa y abre la lista de voces: arriba y abajo eligen, Start o A cierran |
| Select | Vuelve al título al acabarse las vidas |

<p align="center">
  <img src="docs/capturas/agacharse.png" width="256" alt="Aria agachada mientras dos nubes de aliento helado le pasan por encima">
  <img src="docs/capturas/derrapar.png" width="256" alt="Aria derrapando por el hueco que queda bajo un muro">
  <img src="docs/capturas/voz-crimson.png" width="256" alt="El disparo cargado a punto de dar en el escudo de un guardián">
  <br>
  <sub>Agachada, el aliento del cantor le pasa por encima · Derrapando cabe bajo un muro · El disparo cargado rompe el escudo de un guardián</sub>
</p>

En el marcador, arriba, están la vida, las vidas y los cristales. Debajo, desde que tienes otra voz, el nombre de la que llevas y su barra; a la derecha salen la vida del jefe o lo que queda de Surge.

### Dificultad

Se elige al empezar. NORMAL es el juego tal como se diseñó.

| | EASY | NORMAL | HARD |
|---|---|---|---|
| Daño que recibes | la mitad | el normal | la mitad más |
| Caer al vacío o a la lava | quita 2 corazones y vuelves al último suelo firme | cuesta una vida | cuesta una vida |
| Cápsula de corazón | llena la vida | 3 corazones | 2 corazones |
| Vida del jefe | 36 | 48 | 48 |
| El jefe se enfurece | a media vida | a media vida | con tres cuartos |
| Enemigos | los del mapa | los del mapa | tres más por nivel |

### Seguir otro día

Al pasar de nivel, el juego enseña una melodía de ocho notas en un pentagrama, con su número debajo: es la contraseña (A la repite). Vuelve a salir al acabarse las vidas. En el título, CONTINUE la pide de vuelta: izquierda y derecha eligen la nota, arriba y abajo la cambian y Start la canta. Si te equivocas en una o dos notas lo nota siempre, y deja la melodía en pantalla para corregirla.

Guarda el nivel, la dificultad y los fragmentos de la última página; las vidas y los cristales empiezan de nuevo.

<p align="center">
  <img src="docs/capturas/dificultad.png" width="256" alt="La pantalla de dificultad: EASY, NORMAL y HARD">
  <img src="docs/capturas/contrasena.png" width="256" alt="REMEMBER THIS SONG: ocho notas en un pentagrama con sus números">
  <img src="docs/capturas/continuar.png" width="256" alt="SING IT BACK: la pantalla donde se vuelve a cantar la melodía">
  <br>
  <sub>La dificultad · La melodía que te da el juego · Y la pantalla para cantarla de vuelta</sub>
</p>

## Las voces

Aria empieza con CRIMSON, que no tiene elemento. Los Centinelas de los niveles 2 al 6 guardan las otras cinco: al vencer a uno, su voz queda libre y entra en el menú de Start, que congela la partida mientras eliges.

<p align="center">
  <img src="docs/capturas/voz-libre.png" width="256" alt="THE VOICE OF WATER IS FREE: la voz sale del Centinela vencido y se explica en tres líneas">
  <img src="docs/capturas/menu.png" width="256" alt="El menú de Start con las seis voces, la barra y las notas de la última página">
  <br>
  <sub>La voz sale del Centinela vencido · El menú de Start, con las voces, la barra y las notas de la última página</sub>
</p>

| Voz | Se gana en | Toque, siempre gratis | Especial | Mientras la llevas | Abre |
|---|---|---|---|---|---|
| **CRIMSON** | el principio | rayo recto; quita 1 | disparo cargado: quita 4 y no gasta barra | | |
| **FIRE** | nivel 2 | llama corta que atraviesa enemigos | embestida de 6 bloques sin recibir daño; quita 4 | no resbala en el hielo | hielo y madera |
| **ICE** | nivel 3 | esquirla lenta que cruza la pantalla | escarcha: quita 4 y congela 4 segundos, menos a los jefes. Un enemigo congelado sirve de escalón | las ráfagas no la mueven del suelo | para los ventiladores 5 segundos |
| **WIND** | nivel 4 | cuchilla que va 5 bloques y vuelve; puede dar dos veces | torbellino de 3 segundos que borra balas y quita 2 al tocar | planea si mantienes A | vacíos de 7 y 8 bloques |
| **THUNDER** | nivel 5 | chispa rápida que atraviesa escudos | un rayo a cada uno de los 3 enemigos más cercanos; quita 4 | el agua electrificada no le hace daño | conductores, que abren rejas |
| **WATER** | nivel 6 | gota que cae en arco y rueda por el suelo | ola que cruza la pantalla y atraviesa enemigos; quita 4 | el suelo al rojo no la quema | lava, que vuelve roca; apaga llamas |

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

- **Elementos**: cada voz hace el doble de daño al elemento que vence. FIRE vence a ICE, ICE a WIND, WIND a THUNDER, THUNDER a WATER y WATER a FIRE. A los de su mismo elemento no les hace nada. CRIMSON siempre hace el daño normal, así que ningún enemigo es imposible sin la voz adecuada.
- **También protegen**: si llevas la voz que vence a un ataque, ese ataque te quita la mitad.
- **El color avisa**: rojo y naranja es FIRE; cian y blanco, ICE; verde, WIND; violeta y amarillo, THUNDER; azul, WATER. El metal gris no tiene elemento.
- **La barra** tiene 16 unidades y cada especial gasta 4. Un cristal devuelve una; las balizas, las cápsulas y reaparecer la llenan. Todo lo que cierra el paso se abre con el toque, que es gratis: nadie se queda atascado por gastar la barra.

## Reglas

- **Vida**: 8 corazones (16 puntos), y 10 al vencer al jefe de la fundición. **Vidas**: 3. Al acabarse las vidas, Start continúa desde la última baliza con 3 vidas y 0 cristales; Select vuelve al título.
- **Daño**: el rayo normal quita 1, con Surge 2 y el cargado 4.
- **Cristales**: 20 dan una vida extra. Hay entre 15 y 24 en cada nivel.
- **Cápsula de corazón**: recupera 3 corazones.
- **Surge** (rayo): unos 8 segundos de disparos con el doble de daño y carga en la mitad de tiempo. Hay uno por nivel.
- **Balizas**: 3 puntos de control por nivel. Basta con pasar por ellas; al morir reapareces en la última.
- **Vida extra**: hay una escondida en cada nivel. Del 3 en adelante hace falta una voz para llegar a ella.
- **Fragmentos**: del nivel 2 en adelante hay uno escondido en cada nivel. Son las notas de la última página del réquiem, y harán falta para el final secreto.
- **Peligros**: las púas quitan media vida; los fosos, una vida entera.
- Los enemigos destruidos vuelven cuando te alejas y regresas. Lo que recoges no vuelve, salvo las cápsulas de corazón: reaparecen si mueres.
- Lo que sueltan los enemigos cae al suelo, parpadea en el último segundo y desaparece a los 4 segundos.
- Si Aria y el jefe caen a la vez, cuenta como victoria.

## Los niveles

Cada jefe libera una voz, y esa voz es la que hace falta en el nivel siguiente. Tras cada jefe Start lleva al nivel siguiente; las vidas y los cristales se conservan.

| | Nivel | Jefe | Elemento | Débil a | Entrega |
|---|---|---|---|---|---|
| 1 | [The Automaton Forest](#nivel-1-the-automaton-forest) | The Crimson Sentinel | ninguno |  | nada: está vacío |
| 2 | [The Iron Cathedral](#nivel-2-the-iron-cathedral) | The Black Sentinel | ninguno |  | FIRE |
| 3 | [The Frozen Crypt](#nivel-3-the-frozen-crypt) | The Pale Sentinel | ICE | FIRE | ICE |
| 4 | [The Howling Pass](#nivel-4-the-howling-pass) | The Jade Sentinel | WIND | ICE | WIND |
| 5 | [The Storm Spires](#nivel-5-the-storm-spires) | The Amber Sentinel | THUNDER | WIND | THUNDER |
| 6 | [The Drowned Aqueduct](#nivel-6-the-drowned-aqueduct) | The Azure Sentinel | WATER | THUNDER | WATER |
| 7 | [The Ember Foundry](#nivel-7-the-ember-foundry) | The Smith | FIRE | WATER | dos corazones más |

El 8, el 9 y el 10 y los dos finales aún no están hechos: [PLAN.md](PLAN.md) tiene su diseño.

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
<td width="282"><img src="docs/capturas/nivel1-jefe.png" width="256" alt="Aria salta por encima de un disparo y de la onda de choque de The Crimson Sentinel"></td>
<td><b>El jefe: The Crimson Sentinel</b> · 48 de vida, sin elemento<br><br>Disparo a tres alturas, onda de choque por el suelo y embestida. A media vida se enfurece: el cielo se vuelve rojo, ataca con menos pausa y salta hacia Aria.<br><br><b>Consejos</b>, que valen también para el siguiente: mantén media pantalla de distancia, salta la onda y la embestida, y carga mientras no te ataca. El disparo a media altura se esquiva agachándose y el salto se esquiva derrapando por debajo. Tras cada golpe el jefe es invulnerable un instante (16 cuadros), así que rinde más el disparo cargado que pulsar rápido.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (23 cristales)</summary>

<img src="docs/capturas/nivel1-mapa.png" alt="El nivel 1 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Ruinas con torreta en lo alto, tras las primeras plataformas.
- Primera baliza y guardián, con una bajada llena de púas al salir.
- Islote que se cruza por un túnel, con un andante dentro, o por encima.
- Instalación con dos rutas: la alta, de pasarelas, sigue hasta la vida escondida, encima de la segunda baliza.
- Campo de púas abajo; arriba, un cuervo y el Surge.
- Compuerta de bloques que solo se cruza derrapando.
- Antesala con guardián, cápsula y tercera baliza antes de la arena del jefe.

</details>

### Nivel 2: The Iron Cathedral

> *The choir sang here. Only the bells answer now.*

La catedral donde cantaba el coro. Su jefe guarda la primera voz, FIRE.

<p align="center">
  <img src="docs/capturas/nivel2-1.png" width="256" alt="Aria dispara a un guardián en la nave, entre columnas y vidrieras">
  <img src="docs/capturas/nivel2-2.png" width="256" alt="Aria salta sobre un monaguillo que voltea su incensario; al fondo, un murciélago">
  <img src="docs/capturas/nivel2-3.png" width="256" alt="Aria con Surge en una plataforma sobre púas, con murciélagos que se descuelgan">
  <br>
  <sub>La nave, con un guardián en el primer escalón · Un monaguillo y, detrás, un murciélago de campana · Púas y murciélagos, con el Surge en marcha</sub>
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
<td width="282"><img src="docs/capturas/nivel2-jefe.png" width="256" alt="Aria derrapa por debajo del salto de The Black Sentinel"></td>
<td><b>El jefe: The Black Sentinel</b> · 48 de vida, sin elemento<br><br>Los mismos ataques que The Crimson Sentinel, pero empieza ya enfurecido: salta hacia Aria y ataca con menos pausa desde el primer momento.<br><br>Entrega <b>FIRE</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (16 cristales)</summary>

<img src="docs/capturas/nivel2-mapa.png" alt="El nivel 2 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Nave de columnas con un guardián en lo alto del primer escalón.
- Foso con bloques flotantes y una escalera con un monaguillo hasta la primera baliza.
- Terrazas con un cirio y una torreta, y dos túneles seguidos que se pasan derrapando; entre los dos hay una cápsula y otro cirio.
- Segunda baliza e islotes sobre el vacío; por los balcones de arriba se llega a la vida escondida, encima de una campana viva.
- Púas y Surge, con dos murciélagos que se descuelgan.
- Dos muros seguidos que solo se cruzan derrapando, con una torreta en medio. El segundo está hueco: el fragmento está dentro.
- Antesala con la tercera baliza antes de la arena del jefe.

</details>

### Nivel 3: The Frozen Crypt

> *The Engine drinks the heat out of the earth.*

La cripta que hay debajo de la catedral. Se entra por el boquete del altar.

- **Hielo**: en el suelo azul Aria patina al soltar la cruceta; con FIRE puesta pisa firme. Los bloques de hielo se derriten con un toque de FIRE, la columna entera.

<p align="center">
  <img src="docs/capturas/nivel3-1.png" width="256" alt="Aria, con FIRE, dispara bajo unos carámbanos en un osario">
  <img src="docs/capturas/nivel3-2.png" width="256" alt="Un cantor helado en lo alto; abajo, el fragmento entre dos bloques de hielo">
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
<td width="282"><img src="docs/capturas/nivel3-jefe.png" width="256" alt="Aria salta la nube de The Pale Sentinel mientras le lanza llamas"></td>
<td><b>El jefe: The Pale Sentinel</b> · 48 de vida, de ICE, débil a FIRE<br><br>Sopla una nube a ras de suelo y derrapa: los dos ataques se saltan. Al levantar los brazos caen carámbanos donde haya una sombra. A media vida caen cinco, y uno queda clavado: es un bloque de hielo que frena su derrape.<br><br>Entrega <b>ICE</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (21 cristales)</summary>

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

</details>

### Nivel 4: The Howling Pass

> *A hundred mills breathe for the Engine.*

Un puerto de montaña donde no para el viento, con puentes de cuerda y molinos.

- **Viento**: cambia de lado cada 3 segundos; las rayas del aire dicen hacia dónde sopla. Empuja a Aria y a muchos enemigos; con ICE puesta y los pies en el suelo no la mueve.
- **Ventiladores**: soplan siempre hacia el mismo lado. Un disparo de ICE los para un rato.

<p align="center">
  <img src="docs/capturas/nivel4-1.png" width="256" alt="Aria, con ICE, dispara al ventilador que sopla contra ella en un puente de cuerda">
  <img src="docs/capturas/nivel4-2.png" width="256" alt="Aria dispara a un fuelle en el tejado de un molino">
  <img src="docs/capturas/nivel4-3.png" width="256" alt="Una veleta sobre una cornisa y Aria disparando a una cabra y un cardo">
  <br>
  <sub>El primer ventilador sopla en contra: ICE lo para · Un fuelle en el tejado del molino · La veleta avisa del cambio de viento</sub>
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
<td width="282"><img src="docs/capturas/nivel4-jefe.png" width="256" alt="The Jade Sentinel, enroscado en sus alas, suelta un remolino que Aria salta"></td>
<td><b>El jefe: The Jade Sentinel</b> · 48 de vida, de WIND, débil a ICE<br><br>Sube, marca un sitio y cae en picado: al clavarse se queda quieto, que es cuando se le pega. Llama al viento y lanza una pluma baja, que se salta, y otra alta, que se pasa agachada; y suelta un remolino a ras de suelo. A media vida son dos, uno por cada lado. Un especial de ICE lo derriba en pleno vuelo.<br><br>Entrega <b>WIND</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (15 cristales)</summary>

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
<td width="282"><img src="docs/capturas/nivel5-jefe.png" width="256" alt="Dos columnas de la azotea reciben el rayo mientras Aria se agacha entre ellas"></td>
<td><b>El jefe: The Amber Sentinel</b> · 48 de vida, de THUNDER, débil a WIND<br><br>La azotea son cinco columnas: las que parpadean son las que reciben el rayo. También dispara a la altura del pecho, agáchate, y carga el suelo entero: salta. A media vida lo carga dos veces seguidas.<br><br>Entrega <b>THUNDER</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (24 cristales)</summary>

<img src="docs/capturas/nivel5-mapa.png" alt="El nivel 5 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Dos huecos entre azoteas que solo se cruzan planeando con WIND. El primero tiene suelo debajo, para ensayar.
- Azotea con pararrayos y una vagoneta que va por su cable sobre el vacío.
- Chimeneas con dos nubarrones.
- Cornisa con un búho y una chispa; la vida escondida está detrás de un ventilador, que se para con ICE.
- Foso con un alero: el fragmento está debajo y se llega volviendo en el aire.
- Dos barreras de bobinas, otra vagoneta entre pararrayos y el último vacío, con Surge al llegar.
- Antesala con la tercera baliza antes de la última azotea, la del jefe.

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
<td><b>El jefe: The Azure Sentinel</b> · 48 de vida, de WATER, débil a THUNDER<br><br>Lanza un arpón a tu altura: sáltalo, o húndete si estás en un muelle. Suelta cuatro burbujas que suben despacio y se revientan con un toque. Y se zambulle y embiste por el agua: súbete a un muelle. A media vida una corriente te arrastra y cambia de lado con cada ataque.<br><br>Entrega <b>WATER</b>.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (16 cristales)</summary>

<img src="docs/capturas/nivel6-mapa.png" alt="El nivel 6 entero, en tres filas de cuatro pantallas">

Se lee de izquierda a derecha y de arriba abajo.

- Bajada con el primer conductor y su compuerta.
- Balsa honda, donde se salta más alto; otro conductor, en el fondo, abre la cueva del fragmento.
- Canal largo con dos anguilas. El conductor siguiente está detrás de una reja: el disparo pasa.
- Primera baliza y un túnel inundado con tres medusas.
- Dos rutas: por los muelles, con una rana, o por el fondo, con una almeja y una anguila. La vida escondida se alcanza planeando con WIND desde el muelle más alto.
- Un cable roto que electrifica el agua: se cruza de bloque en bloque.
- Galería con dos cangrejos, segunda baliza y tres compuertas seguidas, con alguien detrás de cada una.
- Canal con la corriente en contra, con Surge en el fondo y un buzo al final.
- Antesala seca con la tercera baliza antes de la arena, que está medio inundada.

</details>

### Nivel 7: The Ember Foundry

> *Here the dead are given their iron bodies.*

La fundición donde los muertos reciben sus cuerpos de hierro.

- **Lava**: caer en ella es perder una vida. Cada gota de WATER deja una roca que dura hasta que mueres.
- **Suelo al rojo y llamas**: quitan un corazón. Con WATER puesta el suelo no quema, y su gota apaga las llamas.
- **Prensas, cintas y moldes**: las prensas caen siempre al mismo ritmo, las cintas arrastran a quien las pisa y los moldes sueltan un andante cada tres segundos hasta que apagas su quemador.

<p align="center">
  <img src="docs/capturas/nivel7-1.png" width="256" alt="Aria salta sobre la lava, donde una gota de WATER acaba de dejar una roca; una brasa y un andante de escoria la esperan">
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
<td><b>El jefe: The Smith</b> · 48 de vida, de FIRE, débil a WATER<br><br>Su martillazo manda una onda a cada lado: salta. Tira tres bolas de escoria que dejan brasas dos segundos, y WATER las apaga. Y baja la prensa del centro: sal de su sombra. A media vida los dos lados del suelo se ponen al rojo por turnos, que con WATER no quema.<br><br>No guarda ninguna voz: al vencerlo ganas dos corazones más.</td>
</tr>
</table>

<details>
<summary><b>El mapa entero y la ruta, con sus secretos</b> (16 cristales)</summary>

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

</details>

## Construir desde el código

Solo hace falta Python 3 (sin paquetes). El ensamblador 6502 y los conversores de gráficos y música están en el proyecto.

```powershell
python build.py
```

Genera `build/crimson_requiem.nes` y `build/symbols.txt` (valor de cada nombre y, si es una etiqueta, su posición en la ROM).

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
  room.asm          sala de pruebas, con todas las voces y todos los bloques
  boss1.asm...      banco de cada jefe: ataques y dibujo (los dos primeros comparten el 1)
  bank.asm          lo que lleva todo banco de nivel o de jefe
assets/             gráficos, historia y niveles en texto (docs/ASSETS.md, HISTORIA.md y NIVELES.md)
tools/              ensamblador, conversores, banco de pruebas y capturas.py
docs/               guías para hacer niveles, dibujos y escenas, y las capturas de este README
tests/              pruebas del ensamblador y de la partida
```

### Cómo funciona

- El **bucle principal** calcula un cuadro (física, enemigos, OAM, cambios pendientes de vídeo) y espera a la **NMI**, que los vuelca en el vblank: OAM por DMA, una columna del nivel, paleta, cola de VRAM y páginas de gráficos.
- El **HUD** queda fijo gracias a la interrupción por línea del MMC3: el scroll cambia en la línea 31 sin que el juego espere.
- Cada **nivel** mide 192×13 metatiles de 16×16 y se carga columna a columna según avanza la cámara, en los dos sentidos. Al empezar se copia entero a la RAM del cartucho (`$6000`), así que el juego puede cambiar bloques.
- **Bancos de programa**, de 8 KB: el motor está siempre en `$C000`; en `$8000` van las voces y el menú (y la música mientras suena) y en `$A000` el nivel, el jefe o las pantallas. `src/main.asm` tiene el reparto.
- **Gráficos**, en páginas de 1 KB: 4 de fondo por nivel, 1 para la pose de Aria (hay dos y se turnan), 1 de objetos y disparos y 2 de enemigos o de jefe.
- **Sprites** de 8×16. Aria tiene huecos fijos de OAM; el resto rota cada cuadro, así que con más de 8 en una línea parpadean en vez de desaparecer. Pasa sobre todo cuando sus disparos coinciden con un guardián, una torreta o el jefe. Chispas, explosiones y polvo se dibujan en cuadros alternos para dejar sitio a lo demás.

## Pruebas

```powershell
python tests/playtest.py fceumm
```

Juega la ROM sin ventana con un núcleo libretro (`fceumm`, `mesen` o `nestopia`, de una instalación de RetroArch o EmuDeck), leyendo la RAM. Cubre movimiento, salto, agacharse, derrapar, disparos, daño, muerte, puntos de control, fin de juego, el recorrido completo de los dos primeros niveles, la continuación de la partida tras quedarse sin vidas, los enemigos y el jefe de cada nivel, el picado del dron, el aviso de la torreta, el escudo del guardián, la compuerta, las púas, las cápsulas, la caída del botín, que lo que se ve coincida con los dibujos y varios casos límite. Las pruebas van por grupos, cada uno en su proceso. Necesita Pillow solo para `--shots`.

`python tests/nivel.py 3` comprueba un nivel entero: un robot lo cruza con las voces que se tienen al llegar, cada enemigo avisa y hace el daño del plan, el jefe se puede ganar y nada pasa de los límites de la consola. Deja fotos de sus doce tramos en `build/nivel3/`. `python tests/escena.py intro1` hace lo mismo con una escena, en `build/escenas/`.

`tests/rompe.py` prueba las pruebas: cambia el código a propósito, en copias temporales, y dice qué cambios no nota ninguna.

`tests/test_asm.py` contrasta el ensamblador con el `nestest.log` de referencia.

Las imágenes de este README salen también de jugar la ROM: `python tools/capturas.py` las rehace todas en unos segundos, y `python tools/capturas.py nivel6 voz`, solo las que empiecen así. Necesita Pillow.

## Límites conocidos

- Probada en emuladores, no en una consola real.
- Temporizada para NTSC: en PAL iría más lenta.
