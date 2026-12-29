# CRIMSON REQUIEM

Juego original de plataformas y acción para NES, en desarrollo. Aria atraviesa cinco niveles, cada uno con su jefe: **The Automaton Forest**, un bosque antiguo lleno de maquinaria en ruinas; **The Iron Cathedral**; **The Frozen Crypt**, la cripta helada que hay debajo; **The Howling Pass**, un puerto de montaña donde no para el viento; y **The Storm Spires**, las azoteas de una ciudad en plena tormenta. Una intro de seis escenas cuenta por qué. Tras cada jefe Start lleva al nivel siguiente; las vidas y los cristales se conservan. Lo que falta, hasta el nivel 10 y los dos finales, está en [PLAN.md](PLAN.md).

ROM: [build/crimson_requiem.nes](build/crimson_requiem.nes) · mapper 4 (MMC3) · 256 KB de PRG + 256 KB de CHR + 8 KB de RAM · NTSC

## Cómo jugar

Ábrela en cualquier emulador de NES que admita el mapper 4. Con el emulador de esta máquina:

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

## Seguir otro día

Al pasar de nivel, el juego enseña una melodía de ocho notas en un pentagrama, con su número debajo: es la contraseña (A la repite). Vuelve a salir al acabarse las vidas. En el título, CONTINUE la pide de vuelta: izquierda y derecha eligen la nota, arriba y abajo la cambian y Start la canta. Guarda el nivel, la dificultad y los fragmentos de la última página; las vidas y los cristales empiezan de nuevo.

## Reglas

- **Dificultad**, al empezar: en EASY recibes la mitad de daño y caer al vacío no mata; en HARD hay más enemigos, pegan más y el jefe se enfurece antes.
- **Voces**: Aria empieza con CRIMSON y cada Centinela, desde el del nivel 2, guarda otra. Cada una cambia su color, su disparo y su especial, que gasta la barra de voz, y hace el doble de daño a un elemento: FIRE a ICE, ICE a WIND, WIND a THUNDER, THUNDER a WATER y WATER a FIRE. Por ahora el juego entrega FIRE, ICE, WIND y THUNDER; WATER se prueba en la sala de `tests/room.py`.
- **Vida**: 8 corazones (16 puntos). **Vidas**: 3. Al acabarse las vidas, Start continúa desde la última baliza con 3 vidas y 0 cristales; Select vuelve al título.
- **Cristales**: 20 dan una vida extra (hay 23 en el bosque, 16 en la catedral, 21 en la cripta, 15 en el puerto y 24 en las azoteas).
- **Cápsula de corazón**: recupera 3 corazones.
- **Surge** (rayo): unos 8 segundos de disparos carmesí con el doble de daño y carga en la mitad de tiempo.
- **Balizas**: 3 puntos de control por nivel. Basta con pasar por ellas; al morir reapareces en la última.
- **Vida extra**: hay una escondida en cada nivel, y solo se llega por la ruta alta: las pasarelas del bosque, los balcones de la catedral y los de la cripta, donde además la tapa el hielo. En el puerto está bajo una trampilla de madera, que arde con FIRE, y en las azoteas detrás de un ventilador, que se para con ICE.
- **Hielo**: en el suelo azul Aria patina al soltar la cruceta; con FIRE puesta pisa firme. Los bloques de hielo se derriten con un toque de FIRE, la columna entera.
- **Viento**: en el puerto cambia de lado cada 3 segundos; las rayas del aire dicen hacia dónde sopla. Empuja a Aria y a muchos enemigos; con ICE puesta y los pies en el suelo no la mueve. Un ventilador se para un rato con un disparo de ICE.
- **Pararrayos**: en las azoteas cae un rayo en cada varilla cada segundo y medio, con una chispa en la punta medio segundo antes.
- **Peligros**: las púas quitan media vida; los fosos, una vida entera.
- Los enemigos destruidos vuelven cuando te alejas y regresas. Lo que recoges no vuelve, salvo las cápsulas de corazón: reaparecen si mueres.
- Lo que sueltan los enemigos cae al suelo, parpadea en el último segundo y desaparece a los 4 segundos.

El rayo normal quita 1, con Surge 2 y el cargado 4.

| Enemigo | Aguante | Qué hace |
|---|---|---|
| **En el bosque y en la catedral** | | |
| Torreta | 4 | Fija; solo dispara cuando ya se la ve en pantalla. Parpadea un instante (20 cuadros) antes de cada disparo |
| Guardián | 3 | Su escudo para los disparos normales de frente. Se rompe con el disparo cargado, o se le da por la espalda: tarda medio segundo en girarse |
| **En el bosque** | | |
| Andante mecánico | 2 | Aparece mirando hacia Aria y camina hacia ella |
| Dron | 2 | Vuela en onda. Si tiene a Aria debajo, se pone rojo un instante y baja en picado; al subir es lento y es buen momento para darle |
| Cepo | 2 | Tiembla cuando te acercas y se cierra de golpe: quita 3. Se salta, o se rompe de lejos disparando agachada |
| Cuervo de latón | 1 | Posado. Si te acercas grazna y cruza una vez en diagonal hacia donde estabas |
| **En la catedral** | | |
| Monaguillo | 3 | Anda despacio y voltea un incensario a su alrededor. Se le dispara desde fuera del círculo |
| Murciélago de campana | 2 | Cuelga de una cadena. Se balancea, cae y se va en zigzag hacia ti |
| Campana viva | 3 | Vibra cuando pasas por debajo y cae a plomo. En el suelo suelta una onda baja por cada lado, y vuelve a subir |
| Cirio | 2 | No se mueve. Se le aviva la llama y suelta una gota ardiendo que rueda hacia ti. Es de FIRE |
| **En la cripta: todos de ICE, así que FIRE les hace el doble** | | |
| Andante helado | 3 | El andante de siempre, con más aguante. No resbala |
| Guardián helado | 3 | Su escudo es de hielo: un toque de FIRE o un cargado de cualquier voz lo rompe. Sin él anda el doble de deprisa |
| Carámbano | 1 | Tiembla cuando pasas cerca y cae: quita 3. Espera a que caiga o pasa derrapando |
| Cantor helado | 4 | Cada dos segundos levanta los brazos, toma aire y sopla una nube a la altura del pecho. Se pasa agachada |
| Mano de hielo | 2 | Junto a las tumbas, el hielo cruje bajo tus pies y sale una mano. No te quedes quieta |
| Sudario | 2 | Atraviesa las paredes y te sigue, pero solo si le das la espalda. Si lo miras, se tapa la cara y se para |
| **En el puerto: de WIND menos la cabra, así que ICE les hace el doble** | | |
| Dron cometa | 2 | Un dron con alas de tela. Con el viento a favor su picado llega más lejos |
| Polilla de ráfaga | 2 | Entra por donde sopla el viento, a tu altura y ondulando. Se la oye aletear medio segundo antes |
| Fuelle | 4 | Se abre y sopla un segundo: te empuja hasta 64 px. Congelado sirve de escalón |
| Veleta | 3 | Gira cuando va a cambiar el viento y, con el cambio, suelta una pluma a la altura del pecho |
| Cabra de hierro | 4 | Rasca el suelo y embiste. Contra una pared se queda aturdida un segundo, y puede caerse por un borde |
| Cardo rodante | 1 | Rueda con el viento y se para cuando calla. FIRE lo prende, y el fuego pasa a los que tenga cerca |
| **En las azoteas: de THUNDER salvo el operario y el paraguas** | | |
| Operario de cable | 2 | Va y viene colgado de un cable. Levanta el brazo y deja caer una llave inglesa |
| Nubarrón | 3 | Te sigue por encima, se oscurece y suelta un rayo. Se le acierta saltando |
| Barrera de bobinas | 4 | Un arco que se enciende y se apaga, con chispas antes. Se rompe por la bobina de abajo |
| Chispa errante | 2 | Da vueltas al borde de una cornisa. No te persigue |
| Paraguas | 2 | Baja despacio, se cierra y cae en picado. El torbellino de WIND se lo lleva volando |
| Búho | 3 | Mira a un lado y a otro. Si te ve, cae un rayo donde te vio |
| **Los jefes** | | |
| The Crimson Sentinel | 48 | Disparo a tres alturas, onda de choque por el suelo y embestida. A media vida se enfurece: el cielo se vuelve rojo, ataca con menos pausa y salta hacia Aria |
| The Black Sentinel | 48 | Los mismos ataques, pero empieza ya enfurecido: salta hacia Aria y ataca con menos pausa desde el primer momento |
| The Pale Sentinel | 48 | De ICE. Sopla una nube a ras de suelo y derrapa: los dos ataques se saltan. Al levantar los brazos caen carámbanos donde haya una sombra. A media vida caen cinco, y uno queda clavado: es un bloque de hielo que frena su derrape |
| The Jade Sentinel | 48 | De WIND. Sube, marca un sitio y cae en picado: al clavarse se queda quieto, que es cuando se le pega. Llama al viento y lanza una pluma baja, que se salta, y otra alta, que se pasa agachada; y suelta un remolino a ras de suelo. A media vida son dos, uno por cada lado. Un especial de ICE lo derriba en pleno vuelo |
| The Amber Sentinel | 48 | De THUNDER. La azotea son cinco columnas: las que parpadean son las que reciben el rayo. También dispara a la altura del pecho, agáchate, y carga el suelo entero: salta. A media vida lo carga dos veces seguidas |

Si Aria y el jefe caen a la vez, cuenta como victoria.

**Consejos para los dos primeros**: mantén media pantalla de distancia, salta la onda y la embestida, y carga mientras no te ataca. El disparo a media altura se esquiva agachándose y el salto se esquiva derrapando por debajo. Tras cada golpe el jefe es invulnerable un instante (16 cuadros), así que rinde más el disparo cargado que pulsar rápido.

## Los niveles

**The Automaton Forest**:

- Ruinas con torreta en lo alto, tras las primeras plataformas.
- Primera baliza y guardián, con una bajada llena de púas al salir.
- Islote que se cruza por un túnel, con un andante dentro, o por encima.
- Instalación con dos rutas: la alta de pasarelas sube a la vida escondida.
- Campo de púas abajo; arriba, dron y Surge.
- Compuerta de bloques que solo se cruza derrapando.
- Antesala con guardián, cápsula y tercera baliza antes de la arena del jefe.

**The Iron Cathedral**:

- Nave de columnas con un guardián en lo alto del primer escalón.
- Foso con bloques flotantes y una escalera hasta la primera baliza.
- Terrazas con torreta y dos túneles seguidos, con un andante en cada uno.
- Islotes sobre el vacío; por los balcones de arriba se llega a la vida escondida.
- Púas y Surge entre dos drones.
- Dos muros seguidos que solo se cruzan derrapando, con una torreta en medio.
- Antesala con la tercera baliza antes de la arena del jefe.

**The Frozen Crypt**:

- El boquete del altar. Un muro de hielo cierra el paso: aquí se aprende el menú de Start.
- Suelo helado con andantes y un osario con carámbanos; los cristales marcan dónde esperar.
- Escalera de tumbas, con una mano en cada rellano.
- Foso con una columna de hielo en medio. Si la derrites, toca ir por el túnel de abajo.
- El coro alto: túnel de derrape por abajo o balcones por arriba, hasta la vida escondida.
- Púas con tres pilares que resbalan y un pasillo con dos cantores.
- Un muro doble de hielo con un guardián detrás.
- Bajada que resbala con un sudario a la espalda, Surge y foso.
- Antesala con cápsula y tercera baliza. La puerta del jefe también es de hielo.

**The Howling Pass**:

- Laderas y un puente de cuerda con un ventilador que sopla en contra: ICE lo para.
- Islotes sobre el vacío, con el viento a favor y en contra.
- Primera baliza y una corriente que sube hasta el tejado del molino.
- Tejados con dos fuelles; bajo una trampilla de madera está la vida escondida.
- Túnel con cardos y otro ventilador al fondo, y tres fosos con zarzas que se saltan con el viento.
- Segunda baliza, una cabra y una veleta; más islotes, con dos polillas.
- Puente largo con cabra y fuelle, Surge y, en lo alto, el fragmento.
- Antesala con la tercera baliza antes de la cumbre, que tiene dos plataformas.

**The Storm Spires**:

- Dos vacíos entre azoteas que solo se cruzan planeando con WIND.
- Azotea con pararrayos y una vagoneta que va por su cable sobre el vacío.
- Chimeneas con dos nubarrones y chispas.
- Cornisa con un búho; la vida escondida está detrás de un ventilador.
- Foso con un alero: el fragmento está debajo y se llega volviendo en el aire.
- Dos barreras de bobinas, otra vagoneta entre pararrayos y el último vacío, con Surge al llegar.
- Antesala con la tercera baliza antes de la última azotea, la del jefe.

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
assets/             gráficos, historia y niveles en texto (ver docs/ASSETS.md; para hacer un nivel, docs/NIVELES.md; una escena, docs/HISTORIA.md)
tools/              ensamblador, conversores y banco de pruebas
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

Juega la ROM sin ventana con un núcleo libretro (`fceumm`, `mesen` o `nestopia`, de una instalación de RetroArch o EmuDeck), leyendo la RAM. Cubre movimiento, salto, agacharse, derrapar, disparos, daño, muerte, puntos de control, fin de juego, el recorrido completo de los dos primeros niveles, la continuación de la partida tras quedarse sin vidas, los enemigos de cada nivel, los tres jefes, el picado del dron, el aviso de la torreta, el escudo del guardián, la compuerta, las púas, las cápsulas, la caída del botín, que lo que se ve coincida con los dibujos y varios casos límite. Las pruebas van por grupos, cada uno en su proceso. Necesita Pillow solo para `--shots`.

`python tests/nivel.py 3` comprueba un nivel entero: un robot lo cruza con las voces que se tienen al llegar, cada enemigo avisa y hace el daño del plan, el jefe se puede ganar y nada pasa de los límites de la consola. Deja fotos de sus doce tramos en `build/nivel3/`. `python tests/escena.py intro1` hace lo mismo con una escena, en `build/escenas/`.

`tests/rompe.py` prueba las pruebas: cambia el código a propósito, en copias temporales, y dice qué cambios no nota ninguna.

`tests/test_asm.py` contrasta el ensamblador con el `nestest.log` de referencia.

## Límites conocidos

- Probada en emuladores, no en una consola real.
- Temporizada para NTSC: en PAL iría más lenta.
