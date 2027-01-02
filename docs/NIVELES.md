# Cómo se hace un nivel

El contrato entre el motor y cada nivel. Qué lleva cada uno está en la sección 7 de [PLAN.md](../PLAN.md); aquí se dice cómo escribirlo. El formato de los dibujos está en [ASSETS.md](ASSETS.md).

Un nivel N son ocho archivos, y nadie toca los de otro:

| Quién | Archivos |
|---|---|
| Fondo y mapa | `assets/level{N}.txt`, `assets/art/tiles{N}.txt` |
| Enemigos | `src/world{N}.asm`, `assets/art/sprites{N}.txt`, `tests/world{N}.py` |
| Jefe | `src/boss{N}.asm`, `assets/art/boss{N}.txt`, `tests/boss{N}.py` |

Los crea, menos los de pruebas, `python tools/andamio.py N`. Para verlos en el tablero, sus caras y nombres ya están hechos.

## Dar de alta un nivel o una etapa

Las etapas del mapa del nivel oculto son los niveles 11 a 14 y **se crean en orden**: 11, 12... El guion lo exige, porque `LEVELS` se numera por posición.

```
python tools/andamio.py 11
python build.py
```

| Qué | Lo hace andamio.py | Queda para ti |
|---|---|---|
| Mapa, bloques y dibujos | copia los bocetos de `docs/plan/bocetos/`; mapa llano con lo que dice el plan en cada tramo | dibujarlo |
| Enemigos y jefe | rutinas quietas; el jefe usa el arte del 1 | escribirlos |
| Alta | `LEVELS` y `BOSSES` en `tools/assets.py`, sus dos bancos en `src/main.asm` | |
| Música | pone una que ya existe (`SONGS` en `andamio.py`) | cambiarla en `LEVELS` y `BOSSES`, si hay otra |
| Rótulo | lo escribe en `assets/story.txt`; en pantalla, STAGE 01 a 04 | |
| Cara del tablero y nombre | ya están (`face1` a `face9`, `decimo`) | |

Una etapa sale llana, sin enemigos, con los bloques del nivel 10. Su diseño está en PLAN.md, `### Etapa I: Kyrie` y las que siguen, y `tests/nivel.py 11` lo comprueba igual que un nivel. Desde el mapa se entra cuando `LEVEL_COUNT` llega a su número.

Recién creado, `python tests/nivel.py N --mapa` falla en las puertas y en los premios que pidan una voz, y puede pasarse del tope de parpadeo: el mapa es llano y los enemigos van en fila.

Se construye con `python build.py`. Se comprueba con `python tests/nivel.py N --mapa`, `--enemigos` o `--jefe`, que construye antes. Las pruebas sueltas, con `python tests/playtest.py fceumm --only world{N}`. No ejecutes dos de estas órdenes a la vez: las dos escriben en `build/`.

### Lo que el motor da a las etapas

| Qué | Cómo |
|---|---|
| Una arena prestada (etapa IV) | `lda #n` (1 a 9), `jsr arena_borrow`, con Aria quieta en el suelo: empieza el combate de ese jefe en su arena. Al vencerlo vuelve donde estaba, con la barra llena y el bit n−1 de `sealed` puesto (dos bytes: el del 9 es el bit 0 de `sealed+1`). Morir dentro cuesta una vida y devuelve a la última baliza de la etapa. `world` no cambia; el nivel prestado es `loan` (0, ninguno) |
| Lo sellado | `sealed` se conserva al morir y al ir y volver; se conserva también al continuar tras GAME OVER y se borra al entrar en la etapa desde el tablero. El mapa se carga de nuevo cada vez: `bank_start` repone los portales sellados y el final abierto (`src/world14.asm`) |
| Aria con todas las voces (etapa IV) | `white` = 1: sale blanca, pega doble y la barra no baja. Se apaga al acabar el combate |
| El final | al caer el jefe de la etapa IV se abre `SCR_ENDING`, en `src/ending.asm`: hoy pasa de largo a LEVEL CLEAR |
| Puertas de «A o B» | en la columna de voces del plan, `FIRE o THUNDER`: `--mapa` comprueba que sin ninguna no se pasa y que con una sola, sí |

Sus pruebas son `tests/doors.py` y las de la sala, en `tests/world14.py`. `nivel.py 14 --mapa` empieza con los nueve portales sellados.

## Ensamblador

Es propio y estricto: lee la sección «Código» de `CLAUDE.md`. Lo que más falla:

- No hay macros ni opcodes del 65C02 (`bra`, `stz`, `phx`, `phy`, `inc a`...).
- Una rama llega a 127 bytes. Si no llega: la rama contraria sobre un `jmp`.
- Una etiqueta `@local` solo se ve entre dos etiquetas globales.
- `cmp` deja C=1 si A >= operando, sin signo. `clc` antes de `adc`, `sec` antes de `sbc`.
- `tmp` a `tmp+7` no sobreviven a un `jsr`. Tampoco X ni Y, salvo que la rutina diga que los conserva.
- El banco va dentro de `.scope world{N}` o `.scope boss{N}`: no repitas un nombre del motor.

## Coordenadas

El nivel mide 192 × 13 bloques de 16 px: 12 tramos de 16 columnas. La x es de 16 bits y la y de 8, contada desde el borde de arriba del campo de juego (en pantalla, 32 líneas más abajo). `(o_x, o_y)` es la esquina superior izquierda del dibujo. El suelo llano de los niveles es la fila 11, y = 176.

Aria mide 10 × 28; agachada o derrapando, 10 × 14: la mitad de abajo. Está en `px`, `py`. El centro de la pantalla queda siempre a unos 10 px de ella, salvo en los dos extremos del nivel: algo a menos de 112 px en horizontal se ve.

## Enemigos: `src/world{N}.asm`

Cada enemigo es una letra del mapa. Las que hay: `W D T E N O Q X Y Z`, y `M`, que no es un enemigo sino una plataforma que se mueve. Para cada una se define:

```
N_HP   = 2          ; vida; 0 = los disparos ni la ven
N_DMG  = 3          ; lo que quita al tocarlo, 8 como mucho; 0 = nada
N_ELEM = V_ICE      ; 0, V_FIRE, V_ICE, V_WIND, V_THUNDER o V_WATER
N_DX   = 2          ; su caja dentro del dibujo: sirve para que le den, para que toque a Aria y para pisar el suelo
N_DY   = 4
N_W    = 12         ; 48 como mucho
N_H    = 12

upd_N:              ; X = enemigo (también en obj_i): un cuadro de su vida
drw_N:              ; X = enemigo: lo dibuja
    ldy #MS_N0
    jmp paint
hit_N = foe_none    ; o una rutina: X = disparo, Y = enemigo
```

y al final del archivo, aunque no se usen:

```
bank_start:         ; al empezar el nivel, y al volver de cada derrota
bank_tick:          ; una vez por cuadro
bank_draw:          ; una vez por cuadro, para pintar lo que no sea un enemigo
    rts
bullets:            ; las balas propias, si las hay
```

El motor hace solo todo esto: hacerlo aparecer al acercarse la cámara (apoyado en el suelo de su celda y mirando hacia Aria), quitarlo al alejarse, el daño por contacto, los golpes con la rueda de elementos, el destello, la explosión y el premio, y la congelación. Un enemigo congelado no recibe llamadas a `upd_`, se puede pisar y se dibuja azul.

Si el plan no da un número, usa los de los niveles hechos y dilo en el informe: tocarlos quita 3 en los clásicos y 2 en los demás, sus balas quitan 2, se activan entre 32 y 64 px de Aria y descansan 30 cuadros o más entre un ataque y otro.

### Variables de cada enemigo

`o_x` y `o_xh` (x), `o_y`, `o_dir` (0 mira a la derecha, 1 a la izquierda), `o_hp`, `o_elem` (se puede cambiar en marcha) y `o_flash` son del motor. A tu gusto, y a cero al aparecer: `o_state`, `o_timer`, `o_aux`, `o_xsub`, `o_ysub`, `o_vxl`/`o_vxh`, `o_vyl`/`o_vyh`. `o_base` nace con su y. `o_solid` = 1 hace que se pueda pisar por arriba; si además se mueve, lleva a Aria.

Para el nivel entero hay 128 bytes en `level_vars` (`campana = level_vars+0`), a cero al empezar y tras cada derrota. No uses otra memoria.

### Ayudas (`src/foelib.asm`)

Reciben X = enemigo y lo conservan. Cambian A, Y, `cx`, `cy` y `tmp` a `tmp+5`.

| Rutina | Qué hace |
|---|---|
| `foe_near` | A = distancia horizontal hasta Aria, 255 si es más. Y = 0 si está a la derecha, 1 a la izquierda |
| `foe_face` | se vuelve hacia Aria; deja lo mismo que `foe_near` |
| `foe_walk` | anda hacia donde mira, a Y + A/256 px por cuadro, y da la vuelta ante una pared, unas púas o un hueco. C=1 si la ha dado |
| `foe_gravity` | suma 0,25 px a su velocidad de caída, hasta 4 |
| `foe_move` | suma `o_vx` y `o_vy` (8.8, con signo) a su posición. Si cae por debajo de y = 216, desaparece |
| `foe_floor` | después de `foe_move`: C=1 si pisa suelo, y lo deja justo encima |
| `foe_blocked`, `foe_edge` | C=1 si delante tiene una pared o unas púas; si se le acaba el suelo |
| `foe_ledge` | lo mismo que `foe_edge`, más barato, justo después de `foe_blocked` |
| `foe_muzzle` | (`cx`, `cy`) = un punto de su dibujo: A = dx mirando a la derecha, Y = dx mirando a la izquierda, `tmp` = dy |
| `foe_shoot` | lanza desde (`cx`, `cy`) la bala A hacia donde mira. `tmp` = velocidad horizontal como si mirase a la derecha y `tmp+2` = vertical, las dos de 16 bits (8.8). C=1 e Y = su hueco |
| `foe_aim` + `foe_throw` | lo mismo apuntando a Aria: `foe_aim` con A = medios píxeles por cuadro (2 a 8) deja `tmp` y `tmp+2`; luego `foe_throw` con A = bala |
| `foe_strike` | un golpe que no es una bala: quita A si Aria toca la caja `tmp` = dx, `tmp+1` = dy, `tmp+2` = ancho, `tmp+3` = alto, medida mirando a la izquierda. Y = ancho del dibujo. C=1 si la toca |
| `foe_spawn` | crea otro enemigo de tipo A (`OBJ_N`) en (`cx`, `cy`). C=1 e Y = su hueco |
| `foe_gone` | desaparece sin explotar |

Del motor también valen: `coll_at` (A = `COL_AIR`, `COL_SOLID`, `COL_PLATFORM` o `COL_HAZARD` del punto `cx`, `cy`, los dos de 16 bits; cambia X), `kind_at` (A = efecto del bloque, `K_WATER`...), `random` (A al azar; conserva X), `play_sfx` (A = `SFX_x`; conserva X e Y), `fx_spawn` (A = `FX_POOF`, `FX_SPARK`, `FX_DUST` o `FX_BOOM` en `cx`, `cy`; cambia X), `player_damage_by` (A = daño, X = elemento), `block_set` y `block_temp` (A = bloque para el punto `cx`, `cy`; el segundo dura X × 4 cuadros). El número de un bloque es `BLOCK_nombre`, con el nombre que lleva en `tiles{N}.txt`; no lo escribas a mano, que cambia al añadir otros. `frame` cuenta cuadros. Tras una rutina que cambia X: `ldx obj_i`.

Sonidos que hay: `SFX_ENEMY_SHOT`, `SFX_ALERT`, `SFX_ALERT_FALL`, `SFX_ALERT_CHARGE` (avisos, abajo), `SFX_SLAM` (golpe pesado), `SFX_CLINK` (rebote), `SFX_EXPLODE`, `SFX_HIT`, `SFX_LAND`, `SFX_FLAME`, `SFX_ZAP`, `SFX_BOLT`, `SFX_FREEZE`, `SFX_MELT`, `SFX_SPLASH`, `SFX_WHIRL`, `SFX_SHARD`, `SFX_BLADE`, `SFX_DROP`, `SFX_GRATE`, `SFX_BELL`, `SFX_STEAM`, `SFX_GEAR`, `SFX_GUST`, `SFX_STORM`, `SFX_GLASS`, `SFX_PIPE`, `SFX_CROAK`, `SFX_SPRING`, `SFX_HAMMER` (todos en `tools/audio.py`). Un aviso suena una vez, no en cada cuadro.

El aviso dice lo que viene, y los tres van por encima del disparo y del cristal (prioridad 5; la herida, 8):

| Sonido | Viene | Quién lo usa |
|---|---|---|
| `SFX_ALERT` | un disparo o algo que sale | Cantor helado, Fuelle, Veleta, Operario de cable, Barrera de bobinas, Almeja, Buzo, Salamandra, Corista, Batuta, Estatua que llora; cambio de voz de Echo; los ataques de jefe que no están abajo |
| `SFX_ALERT_FALL` | algo cae o pica desde arriba (o el suelo se va) | Dron, Murciélago de campana, Campana viva, Carámbano, Nubarrón, Paraguas, Búho, Cucharón, Gárgola, Candelabro, Banco vivo; picado de The Jade Sentinel, sombra de The Metronome, marca y cortina de The Empty Choir, badajo de The Weeping Bell |
| `SFX_ALERT_CHARGE` | una embestida o un salto hacia Aria | Cepo, Cuervo, Mano de hielo, Cabra de hierro, Rana de cuerda, Cuco, Caja de sorpresas, Capucha, Cirio errante, Ángel de latón; salto de The Black Sentinel, derrape de The Pale Sentinel, ola de The Azure Sentinel, impulso de Echo, redoble de The Last Measure |

### Algo grande que se mueve: con bloques

La prensa del nivel 7 mide dos bloques por dos y baja cinco. Con sprites eran ocho, y solo dibujarlos pasaba del tiempo de un enemigo; con bloques del fondo no gasta ninguno. El ejemplo es `press_paint`, en `src/world7.asm`: baja por la columna con `lvl_ptr` y llama a `block_put`, que es `block_set` sin buscar el sitio. Lo que hay que saber para repetirlo:

- A la pantalla sube una sola columna de bloques por cuadro. Si mide dos de ancho, una mitad va un cuadro por detrás; si se mueven dos cosas a la vez, se ven partidas. Por eso las prensas siguen todas el mismo reloj y ninguna sube mientras otra cae.
- Repinta solo las filas que cambian. Entera, una prensa gastaba 1.764 ciclos.
- Deja puesto en el mapa cómo es en reposo, y que el enemigo busque desde ahí su techo y su suelo.

### Balas

Hay 8 para todos. `EB_ORB` es la redonda de siempre (quita 2, sin elemento). Las propias se numeran desde `EB_OWN` en el orden de la tabla `bullets`, con 8 bytes cada una: daño, elemento, su caja (dx, dy, ancho, alto), marcas y dibujo (`MS_x`). Marcas, sumadas con `|`:

`BF_GHOST` atraviesa paredes · `BF_FALL` le pesa · `BF_ROLL` al tocar suelo rueda · `BF_GROUND` corre por el suelo y muere donde se acaba · `BF_STAY` no se gasta al tocar a Aria · `BF_POP` un disparo la revienta · `BF_ANIM` alterna su dibujo con el siguiente (`MS_x` + 1) · `BF_FLIP` el dibujo mira a la izquierda y se refleja al ir a la derecha

`e_time,y` (con la Y que devuelve `foe_shoot`) son los cuadros que vive; 0, sin límite. Una llama o una nube quieta es una bala sin velocidad, con `BF_STAY` y `e_time`.

### Golpes con regla propia

`hit_N` recibe X = disparo e Y = enemigo antes de que el golpe cuente. Con C=0, conservando Y, el golpe sigue su curso: daño por su elemento. Con C=1 ya está resuelto y no recibe daño. `s_dir,x` dice hacia dónde va el disparo (0 derecha) y `shot_k`, de qué voz es: voz × 2, más 1 si es especial. `jsr clink` pone el sonido y la chispa de un rebote. Para que el disparo se gaste, `jsr shot_spend` (conserva X, no Y). El ejemplo es `hit_E`, en `src/foe_e.asm`.

### Dibujos: `assets/art/sprites{N}.txt`

- Miran a la **izquierda**. El motor los refleja.
- Se llaman como su letra y un número: `N0`, `N1`. En el código, `MS_N0`. Los números van seguidos en el orden del nombre, así que `ldy #MS_N0` + `iny` da `N1`.
- Paletas `sp2` (metal, `0F 00 27`) y `sp3` (el elemento del nivel). Las dos salen de aquí: pon las líneas `palette sp2` y `palette sp3` del plan. `sp0` es Aria y `sp1` los objetos: no se tocan.
- Ancho múltiplo de 8 y alto múltiplo de 16. Los pies van en la última línea que dibujes: `N_DY + N_H` tiene que llegar justo ahí.
- 60 celdas de 8 × 16 entre todos. Las repetidas o reflejadas cuentan una vez; las vacías, ninguna.
- 16 px de ancho son 2 sprites por línea; 24, 3. La consola solo enseña 8 en una línea, y Aria ya gasta 3.

Los clásicos `W D T E` se dibujan solos con el arte de `foes.txt` si el archivo no trae el suyo, y su código se aprovecha con `.include "foe_w.asm"`. Si cambias su vida o su elemento, copia el código en tu archivo en vez de incluirlo. El dron no hace falta copiarlo: su vuelo está en `drone.asm`, sin las constantes. Define tú las siete, incluye ese archivo y haz que `upd_D` llame a `drone_fly`, como el dron cometa de `src/world4.asm`, que además se deja llevar por el viento.

### Pruebas: `tests/world{N}.py`

Una función `test_x(g, states)` por enemigo. No dependas del mapa: `stage` pinta un escenario a medida en la RAM. Ejemplo entero:

```python
"""Los enemigos del nivel 1."""
from game import *  # noqa: F401,F403

LEVEL = 1


def test_trap(g, states):
    """El cepo tiembla 20 cuadros a 32 px y se cierra: quita 3 a quien sigue encima. De lejos no hace nada."""
    e = g.e
    stage(g, states, LEVEL)                      # suelo llano, Aria quieta con toda la vida
    read = foe(g, "N", 60)                       # a 60 px a su derecha, mirándola
    g.run(60)
    check(read("o_state") == 0, "salta de lejos")

    read = foe(g, "N", 30)
    n = during(g, read, 1)                       # el estado 1 es el aviso
    check(n == 20, f"avisa {n} cuadros")
    g.run(20)
    check(lost(g) == 0, "muerde a quien no lo toca")

    stage(g, states, LEVEL)
    read = foe(g, "N", 30)
    g.run(10)
    e["px", 2] = left(read) + 3                  # se le mete encima durante el aviso
    g.run(15)
    check(lost(g) == 3, f"quita {lost(g)}")
```

Los modelos más completos son de `tests/world4.py` a `tests/world7.py`.

| Ayuda | Qué hace |
|---|---|
| `stage(g, states, N, rows, voice=FIRE, dif=HARD)` | escenario de 32 × 13 caracteres, los de `tiles_room.txt` (`.` aire, `#` suelo, `=` plataforma, `^` púas, `w` agua, `~` lava, `i` hielo, `m` hielo de pared...). Aria empieza en la columna 15; se ve de la 8 a la 23 |
| `foe(g, "N", dx, y, slot=1, o_state=2)` | el enemigo a dx píxeles de Aria; sin `y`, de pie en la fila 11. Devuelve cómo leer sus campos |
| `left(read)`, `during(g, read, 1)` | su x en el nivel; cuántos cuadros pasa en ese estado desde que entra en él |
| `lost(g)`, `flying(g)` | la vida que ha perdido Aria; las balas enemigas en vuelo, como (x, y) |
| `hits_to_kill(g, read, "N", dy)` | cuántos disparos normales aguanta, a la altura dy de su dibujo |
| `tap(g, n)`, `special(g, n)` | un toque o un especial de la voz puesta, y n cuadros más |
| `use(g, ICE)` | se pone esa voz, o ese traje (`BREEZE`, `LEAP`, `TIDE`, `WING`), con la barra llena. El color solo cambia poniéndoselo desde el menú |
| `wearing(g)` | la voz o el traje puestos, con esos números |
| `g.run(n, "RIGHT", "A")` | n cuadros con esos botones |
| `e["px", 2]`, `e["hp"]`, `e["invuln"]` | cualquier variable, para leer o escribir; con 2, de 16 bits |
| `g.objects(kind("N"))`, `put_bullet(...)` | huecos con ese enemigo; una bala enemiga |
| `drawn(g, "world3.ms_Q1")` | si ese dibujo está ahora en pantalla |
| `g.shot("nombre")` | captura, si las pruebas se lanzan con `--shots carpeta` |

Con `from foes import *` tienes además las de `tests/foes.py`:

| Ayuda | Qué hace |
|---|---|
| `dies(g, states, N, "O", dy, n)`, `elements(g, states, N, "O", dy)` | muere al enésimo disparo a esa altura y no antes; lo que le quita cada voz |
| `rows_with({(21, 9): "#"})` | el suelo llano con esos bloques cambiados, para `stage` |
| `pen(g, states, N, "X", y, n, lo, hi)` | lo suelta entre un foso y un muro: ni se cae ni lo atraviesa |
| `watch(g, ("O0", "O1"), n)` | qué dibujos de esos llegan a verse en n cuadros |
| `oam(g, "O1")` | sus sprites en pantalla, como (x, dibujo, atributos), para comprobar hacia dónde mira |
| `beats(g, ("O0", "O1"), n)` | cuántas veces cambia lo que se ve de esos dibujos en n cuadros: el ritmo de una animación |
| `pinned(g, n, px=300)` | n cuadros con Aria clavada en un sitio y sin recibir daño |
| `shoot(g, read, dy)` | un disparo a esa altura del enemigo |

De cada enemigo se prueba: que avisa los cuadros del plan, que hace su daño y se puede esquivar como dice el plan, que muere, y que recibe el doble de su debilidad y nada de su elemento. Y los bordes: un píxel más allá de donde se activa no se activa, y si anda, da la vuelta en los muros y en los fosos.

Y lo que se ve, que es lo que más se olvida: que cada aviso, cada postura y cada paso de la animación enseña su dibujo, y que mira hacia donde toca. Con `drawn` es una línea por postura. Un dibujo simétrico no se mueve por reflejarlo: para que parezca que gira hacen falta dos.

En cada límite de tramo cambia el byte alto de la x; en el escenario de las pruebas cae en el píxel 1024. Prueba también ahí cada ataque (`travel(g, 1024)`): fue donde menos se notaban las roturas.

Antes de entregar, rompe tu código a propósito: `python tests/rompe.py cambios.txt world{N}`, con unos veinte cambios de números, signos y saltos, uno por línea (`archivo | texto | reemplazo`). Un cambio que no note ninguna prueba pide una prueba, o ese código sobra. Alguien hará después otros veinte. Si las pruebas tardan más de 20 segundos, repártelas en una lista `GROUPS`, como en `tests/boss3.py`: cada grupo va en su proceso.

`tests/nivel.py N --enemigos` mira además la vida y el elemento, y el tiempo: 1.500 ciclos por cuadro cada uno, entre moverse y dibujarse. `foe_walk` gasta unos 450; un `coll_at`, 100. Pintar cuesta unos 320 más 95 por sprite, y 150 por cada uno si el enemigo está a medio salir de la pantalla. Con siete sprites o más no cabe en ese borde: allí pinta solo el cuerpo y deja fuera las rayas o los arcos, como hacen el fuelle y la barrera de bobinas. Para recorrer una columna entera, léela de `level_ram` como `ray_at` en `src/world5.asm`, no con un `coll_at` por fila.

## Mapa: `assets/level{N}.txt` y `assets/art/tiles{N}.txt`

El mapa son 12 bloques `chunk` ... `end` de 13 filas de 16 caracteres. Cada carácter es un bloque de `tiles{N}.txt` o un objeto: `P` inicio, `K` baliza, `C` cristal, `H` cápsula, `U` Surge, `L` vida, `J` fragmento, `$` bote de vida, `@` sabueso (da el traje del nivel, `level_suit` en `src/suits.asm`: TIDE en el 5, WING en el 7 y LEAP en todos los demás; si ya se tiene, no aparece), `M` plataforma, y las letras de los enemigos. Bajo un objeto queda el aire que tenga a su izquierda: en medio de una columna, una vidriera o un órgano, el adorno sale con un hueco o repetido. Ponlo en aire liso. Los de HARD van detrás del `end` de su tramo:

```
end
hard W 11 10
```

letra, columna del tramo (0 a 15) y fila (0 a 12).

El mapa lleva una `P`, tres `K` y 64 objetos como mucho, contando los de HARD (el nivel 1 ya gasta 60). Lo recogido no vuelve hasta que se repite el nivel, menos la cápsula `H`, que sale otra vez tras cada derrota. Cogida con la vida llena da una vida en EASY y NORMAL. Los botes `$` se guardan, hasta 9.

Un bloque es `metatile nombre paleta clase carácter`, y 16 filas de 16 píxeles. El primero del archivo es el aire. La clase:

| Clase | Qué es |
|---|---|
| `air`, `solid`, `platform`, `hazard` | aire, pared, suelo que se atraviesa desde abajo, púas (quita 4) |
| `ice` | suelo que patina |
| `melt` | pared de hielo o de madera: un toque de FIRE quita la columna |
| `belt_right`, `belt_left` | cinta, 1 px por cuadro |
| `gust_right`, `gust_left`, `gust_up` | ráfaga, 1,25 px por cuadro; con ICE no mueve a quien pisa suelo. `gust_level` sopla hacia donde diga `gust_dir` |
| `fan` | ventilador. Un toque de ICE para 5 segundos todos los de la pantalla. Detrás va su bloque sólido parado |
| `blow_right`, `blow_left` | el chorro del ventilador, 3 px por cuadro: ocupa su fila hasta donde llegue |
| `water`, `live` | agua; agua electrificada, que quita 2 un segundo de cada tres y con THUNDER nada |
| `stream_right`, `stream_left` | agua con corriente |
| `conductor`, `grate` | un toque de THUNDER lo enciende y abre la primera reja a su derecha, a 16 bloques como mucho. Detrás del conductor va el mismo encendido, `solid`. Al abrirse, la reja deja lo que tenga al lado, aire o agua |
| `lava` | caer en ella es perder. Una gota de WATER la hace roca: el bloque `solid` que va detrás |
| `hot`, `flame` | suelo al rojo y llama: quitan 2. Con WATER el suelo no quema y la llama quita 1; la gota la apaga |

El arte de cada bloque ocupa una sola paleta de fondo (`bg0`, `bg1`, `bg2`). Caben 256 dibujos de 8 × 8 menos los 101 de la letra y el marcador: unos 155 distintos, y 128 bloques. Si no cabe, repite trozos.

Lo que Aria puede hacer, medido en el juego. Diseña con ello:

| Situación | Alcance |
|---|---|
| Salto corriendo | cruza 5 bloques (6 apurando los 6 cuadros del borde); se usan fosos de 4 como mucho. Sube 3 |
| BREEZE (se tiene siempre): segundo A en el aire, subiendo o hasta unos 10 cuadros después de lo más alto | sube siempre a la misma altura, se pulse cuando se pulse: llega de pie a una repisa 5 bloques más alta, no a una de 6. Cruza 6, no 7 |
| LEAP (A, mantenida) | llega a 9 bloques, no a 10; soltándola antes, menos |
| TIDE (dentro del agua) | nada en ocho direcciones a 1,5 px; las corrientes no la mueven. Con A sale y sube a una orilla 1 bloque sobre el agua |
| WING (A en el aire, mantenida) | vuela a 1,5 px en ocho direcciones 192 cuadros con la barra llena (288 px); no pasa de y = 4 ni va en el agua |
| Planeo con WIND | cruza 9; se usan vacíos de 7 y 8 |
| Con ráfaga en contra, a favor | 35 px, 135 px |
| Dentro del agua | sube 4 bloques y llega a 131 px |
| Derrape | 65 px por huecos de 1 bloque, con 2 de suelo libre antes y después |
| Techo de 3 bloques sobre 9 de lava | no se salta ni se planea |

Con un traje, Aria dispara como CRIMSON y no tiene otra voz puesta. BREEZE se tiene desde el principio; LEAP, TIDE y WING son los sabuesos escondidos en los niveles 3, 5 y 7. LEAP y WING gastan la misma barra que los especiales (16). WIND no es WING: planea, cae despacio y gratis.

### Camino que se bifurca y premios

Cada nivel tiene al menos un tramo con dos caminos: el corto y otro, casi siempre alto, que lleva a un bote, un corazón o un traje.

- Ningún traje, ni BREEZE, hace falta para terminar: el camino corto se anda sin ellos.
- El premio pide su traje: se alcanza con él y no sin él.
- El camino alto no se salta ninguna puerta de voz, ni la lava, ni nada que el corto obligue a hacer.
- BREEZE abre atajos donde una puerta era un salto alto o un foso justo. Se cierran subiendo la roca o el túnel hasta la fila 0, para que no se pase por encima, o poniendo techo sobre el premio. Mira `assets/level4.txt`: en el tramo 5, las `g` llegan ahora a las filas 0 a 2.
- Un traje de otro nivel puede pedirse: quien no lo tenga volverá.

Lo que `--mapa` comprueba de los premios sale de la tabla «Caminos y premios nuevos en los niveles 1 a 7» de PLAN.md: nivel, tramos, premio (`bote`, `traje`, `corazón`) y lo que pide (nombres de trajes y voces en mayúsculas). Para que compruebe los de un nivel nuevo, **añade sus filas a esa tabla**. Cada uno se alcanza con las voces de ese nivel, BREEZE y lo que pide, y no si se quita una sola de las que pide. Con `corazón` basta con que un corazón de esos tramos lo cumpla. Con `--pendientes`, lo que el mapa aún no tiene no es fallo.

Reglas: un peligro nuevo se estrena donde fallar no cuesta nada. No se estrenan dos enemigos en el mismo tramo. Nada que mate queda fuera de la pantalla cuando hay que saltar. Aria nunca se queda encerrada: o hay salida o es un foso. Un enemigo que persigue no puede alcanzar a quien pasa andando sin pararse. La arena (tramo 11) no se toca: el jefe cuenta con ella.

Lo que costó acertar en los niveles 4 a 7:

- Un ventilador que hay que parar con ICE va a 8 bloques como mucho del sitio en calma desde el que se le dispara: más lejos, el disparo sale de la pantalla antes de llegar.
- Si se salta corriendo antes de planear, el planeo llega más lejos que parado. Mide los vacíos con carrera.
- Un cuarto con un premio necesita salida. Si se entra cayendo por una trampilla, tiene que haber un escalón para volver.
- Un premio puede pedir subirse a un enemigo congelado con ICE. Dilo en `STEPS`, en `tests/nivel.py`, para que el explorador lo tenga en cuenta.
- Con los enemigos de verdad hay que repetir `--mapa`: los provisionales no muestran si uno alcanza a Aria nada más reaparecer en una baliza. El informe lo dice, y se arregla con una valla, apartándolo 80 px o poniendo la baliza detrás de él.
- El viento que cambia de lado multiplica la búsqueda del explorador. Solo lo mira a 12 columnas o menos de un bloque `gust_level`: no llenes de ellos un tramo que no los necesita.
- Con WATER pasa igual: cada roca es un mapa distinto. El explorador solo la usa en los tramos con lava o llamas.
- Un andante no se queda en su tramo. En el 7 los del molde pasaban al anterior y se juntaban con las brasas. Un escalón de un bloque lo para.
- Lo que suelta enemigos sin parar necesita un tope de los que puede haber vivos. Con tres andantes, el 29 % de los cuadros de esa baliza pasaban de 8 sprites en una línea; con dos y el escalón, el nivel entero queda en el 18 %.

**Lo que parece que se pisa, se pisa.** Quien jugó el nivel 1 se cayó de las copas de los árboles: parecían plataformas y eran aire. Todo borde claro horizontal es `platform` o `solid`; el fondo es más oscuro y no lo lleva, y lo que hace daño tiene un color que nada más usa en el nivel. Ninguna prueba ve esto: hay que mirar las doce fotos. Un color significa lo mismo en los doce tramos, y se dice en la cabecera de `tiles{N}.txt`: en la cripta, el azul vivo resbala o se derrite, el gris es piedra que no resbala, el rojo hace daño y el azul apagado es fondo. Las columnas van del suelo al techo, y las cadenas y las lámparas cuelgan de algo.

`python tests/nivel.py N --mapa` compara cada tramo con la tabla del plan (enemigos, vida `L`, fragmento `J`, `U`, balizas y cápsulas; `$` y `@` no), lo cruza de baliza en baliza con las voces que se tienen al llegar y con BREEZE, lo cruza otra vez sin ningún traje, comprueba que cada puerta pide su voz aun con BREEZE, y que los premios se alcanzan. El explorador (`search`, en `tests/game.py`) lleva BREEZE, que hace de CRIMSON; cada traje que se le da prueba sus jugadas (`SUIT_MOVES`). Mide también los cuadros perdidos, los sprites por línea y que el menú no deje restos. Y deja en `build/nivel{N}/` la foto de los 12 tramos, y todas juntas en `hoja.png`. Hay que mirarlas.

## Jefe: `src/boss{N}.asm`

El motor lleva la entrada en la arena, la vida y su barra, los golpes con su elemento, el daño por contacto, el cambio de fase, la caída y la victoria. El banco pone los ataques y el dibujo. Declara estas constantes:

```
HIT_X = 4 ...  HIT_Y, HIT_W, HIT_H                       ; caja que recibe daño, desde (boss_x, boss_y)
TOUCH_X, TOUCH_Y, TOUCH_W, TOUCH_H, TOUCH_DMG            ; la que lo hace, y cuánto
STAND = BOSS_FLOOR - 48                                  ; boss_y con los pies en el suelo (BOSS_FLOOR = 176)
```

Al empezar el combate se copian a la RAM, seguidas y en ese orden: `boss_hit` (las dos cajas), `boss_touch` (el daño) y `boss_stand`. Si en una postura el jefe es más bajo o más ancho, escribe ahí sus cajas, en cada cuadro y según `boss_state`: la furia puede pillarlo a medias.

Declara también las rutinas `bank_start` (coloca al jefe, pone `boss_elem` y el color de fondo, y, si no son 48 puntos, llama a `boss_life` con un múltiplo de 16), `bank_tick` (un cuadro), `bank_draw` y la tabla `bullets`, igual que las de un nivel.

| Variable | Qué es |
|---|---|
| `boss_state` | `B_INTRO` (1) mientras entra: no recibe daño; lo dejas en 2 cuando aterriza. 2 es el reposo; del 3 al 127, tus ataques. Con el bit 7 puesto manda el motor: `B_RAGE` y `B_DYING`. Entonces solo haz caer al jefe con `boss_gravity` si está en el aire |
| `boss_x`, `boss_y` | 16 bits. La arena va de `MAX_CAM` a `MAX_CAM+255` |
| `boss_dir` | 1 mira a la izquierda, como el arte |
| `boss_timer`, `boss_attack` | tuyos. Al empezar, `boss_timer` = 90 |
| `boss_rage` | 1 en la segunda fase. Lo pone el motor cuando toca según la dificultad, limpia las balas y, un segundo después, deja `boss_state` = 2 y `boss_timer` = 24 |
| `boss_vx`, `boss_vy`, `boss_xsub`, `boss_ysub` | velocidad 8.8 y fracciones |
| `boss_flash`, `boss_by` | para reaccionar a un golpe: `boss_flash` vale 21 en el cuadro en que lo recibe y `boss_by` dice con qué, voz × 2 y 1 más si es el especial. No uses `shot_k`: es del último disparo que se movió |
| `level_vars` | 128 bytes a cero al empezar el combate |
| `boss_more` | ponlo a 1 en `bank_start` si el jefe tiene otra barra: al vaciarse esta no cae, pasa por `B_RAGE` y el banco llena la siguiente (`src/boss10.asm`). `jsr boss_fall` lo hace caer |

Rutinas: `boss_face` (mira a Aria), `boss_gravity` (cae; C=1 si está en el suelo), `boss_sky` (A = color de fondo), `ebullet_spawn` (A = bala, `cx`/`cy`, `tmp` = vx y `tmp+2` = vy con signo; C=1 y X = su hueco), `clear_ebullets`, `player_damage_by`, `coll_at`, `block_set` (A = `world{N}.BLOCK_nombre`), y `shake` = cuadros de temblor. Las ayudas `foe_` no sirven: son para enemigos.

`bank_draw` empieza con el sitio del jefe ya puesto: `ldy #MS_x` y `jsr paint`. Para pintar otra cosa, como la sombra de algo que va a caer, pon su punto del nivel en `cx` y `cy` (16 bits), llama a `screen_pos` y luego a `paint`.

### Dos fases, siempre

Todo jefe tiene dos fases en las tres dificultades, y la segunda trae **al menos un ataque que la primera no tiene**. Empieza a media vida; en HARD, con tres cuartos. EASY le quita un cuarto de vida. El motor hace el cambio (`boss_rage` = 1); el banco decide qué cambia.

La forma de los jefes 2, 4 y 5 es una tabla `pattern` de 16 estados: ocho por turnos en calma y ocho en la segunda fase; el índice es `boss_rage` × 8 + `boss_attack`. El motor pone `boss_attack` a 0 al enfurecerlo: el primero de la segunda fila es lo primero que se ve, así que pon ahí el ataque nuevo.

Cada jefe tiene su manera de esperar (`rest` y su estado 2): el 4 vuela en ochos, el 5 se deshace en chispas y reaparece en otra varilla. No hagas otro que aguarde de pie igual que los demás, y que en el reposo se le pueda pegar.

### Color de fondo, paletas y música

- `boss_sky` pone el fondo de toda la arena. Contra el negro, el contorno negro de un jefe no se ve: elige otro color (el 2 usa `$07`). **Al acabar el cambio de fase el motor deja `$06`**: mira al jefe también contra ese.
- El jefe se ve con las paletas `sp2` y `sp3` de `sprites{N}.txt`. Las líneas `palette` de `boss{N}.txt` no llegan al juego. Si quiere otros colores, escríbelos en `bank_start` en `pal_target` y `pal_buf` (`sp2` en 25 a 27, `sp3` en 29 a 31), como `src/boss2.asm`.
- Al empezar la segunda fase la canción se acelera sola: el motor resta 1 a `mus_tempo`. No hagas nada.

### Ejemplos

| Archivo | Qué enseña |
|---|---|
| `src/boss2.asm` | paletas y fondo propios, cajas según la postura, tabla de turnos |
| `src/boss3.asm` | cajas según la postura, sombras, un bloque que queda en la arena |
| `src/boss4.asm` | vuela en ochos y aspira a Aria sumando a `push` |
| `src/boss5.asm` | avisa haciendo parpadear una paleta del fondo; desaparece sacando sus cajas de la pantalla |
| `src/boss6.asm` | nada y arrastra a Aria |
| `src/boss7.asm` | baja una prensa y pone el suelo al rojo |

El jefe se dibuja en 64 celdas propias; 32 px de ancho son 4 sprites por línea, y Aria gasta 3: una nube de 48 px a su lado parpadea. El arte mira a la izquierda. Al entrar en la arena el motor quita los enemigos del nivel.

Si el plan no da el daño, su cuerpo y sus embestidas quitan 4, y los demás ataques, 3.

Reglas de un combate justo: cada ataque avisa lo que dice el plan, con una postura que no se confunda con otra. La primera vez que sale cada uno, sale solo. Tras cada ataque hay un reposo de 24 cuadros o más, que es cuando se le pega. Los avisos no se acortan con la furia ni con la dificultad.

Las pruebas empiezan con `from bosses import *`, que trae también lo de `game.py`: `place(e, aria, boss)` los pone en esas x de la arena, `lasts(g, estado)` cuenta los cuadros que quedan en ese estado, `damage(g, n, press)` dice lo que pierde Aria, `window(g, n)` en cuántos cuadros seguidos se puede saltar y salir ilesa, `boxes(e)` lee las dos cajas y `photo(g, nombre)` saca una foto sin gastar cuadros. El modelo es `tests/boss4.py`.

En las pruebas, `arena(g, states, N, voice, dif)` deja el combate empezado y al jefe en su primer reposo. Para probar un ataque se escribe `e["boss_state"]` y `e["boss_timer"]`. De cada postura se prueba su dibujo, con `drawn(g, "boss{N}.ms_boss_x")`, y sus cajas, un píxel dentro y uno fuera. `tests/nivel.py N --jefe` enfrenta al jefe con robots: quieto y disparando no puede ganar; sin fallos gana 7 de 10 en NORMAL y HARD; con 3 fallos de 10, 6 en EASY; y el torpe, que falla la mitad, gana 5 de 10 en NORMAL como mucho, porque a un jefe al que gana siempre se le gana sin mirarlo; ni un cuadro perdido y 2 cambios fuertes de luz por segundo como mucho. Si el jefe tiene una debilidad, añádela a `weak` en `check_boss` (llega hasta el 7). Prueba también que la segunda fase llega en las tres dificultades, que su ataque nuevo sale y que nunca sale en calma. El modelo es `tests/boss2.py`.

## Música

Una canción es una entrada de `SONGS` en `tools/audio.py` (`p1`, `p2`, `tri`, `noise`; compases de 16 pasos). Su nombre se pone en `LEVELS` o `BOSSES`, en `tools/assets.py`. `tempo` son cuadros por paso: menos es más rápido, y la de un jefe necesita 2 o más para acelerarse. `loop=True` vuelve al principio; `loop=2` es la **marca de vuelta**: repite desde el compás 3, y los dos primeros suenan una vez (la entrada de `BOSS`). `loop=False` suena una vez. Ya están las de las cuatro etapas (`KYRIE`, `DIES`, `LACRIMOSA`, `LUX`) y las de los finales (`ENDING`, `REQUIEM`).

## El tablero

Cada nivel del 1 al 9 tiene su casilla; el 10 es el centro grande. Todo sale de `assets/art/board.txt`:

- La cara de un jefe es `image faceN faceN`, de 32 × 32, con `palette faceN`: el 0 es negro, el 1 el cielo, 2 y 3 el jefe. N es el nivel. La cara vencida y su aspa las hace el build.
- El nombre sale de la línea `level N` de `assets/story.txt` (sin «THE», 22 letras como mucho). Cada texto nuevo en inglés lleva su traducción en `assets/es.txt`, o `build.py` falla y dice cuál.
- Se ve cuando `LEVEL_COUNT` llega a N. Las casillas y su orden son `cell_level` y `level_cell` en `src/board.asm`, y `CELL_LEVEL` en `tests/board.py`.

Pruebas en `tests/board.py`: `open_hub(g, states, reach, unveil, levels=9)` lo abre con esos vencidos.

## El cartucho: 512 KB de programa y 256 KB de gráficos

Bancos de 8 KB. `build.py` dice lo que gasta cada uno.

| Bancos | Qué | Libre hoy |
|---|---|---|
| 0 a 13 | nivel N en `BANK_LEVEL+N-1` (las etapas, 10 a 13) | 10 a 13 |
| 16 a 29 | su jefe, en `BANK_BOSS+N-1` | 26 a 29 |
| 32 a 34 | música y efectos | 1,5 KB en el 34 |
| 35 | voces, bloques, ayudas y menú | 1,5 KB |
| 36 | pantallas, escenas, sus textos y contraseña | 1,1 KB |
| 37, 38 | tablero y mapa; sala de pruebas | |
| 39 | el final, por hacer | entero |
| 40 a 43 | dibujos de las escenas | |
| 62, 63 | el motor | 5 KB |

**Lo escaso son los gráficos.** Se reparten en páginas de 1 KB (64 dibujos de 8 × 8):

| Qué | Gasta |
|---|---|
| Un nivel: fondo y enemigos | 4 + 2 KB, aunque vayan medio vacíos |
| Un jefe | 2 KB |
| Una escena: fondo y figuras | 4 + 2 KB; el fondo, 2 si no pasa de 128 dibujos |
| El tablero | 20 KB (2 comunes y 2 por cara) y 2 del cursor |
| El mapa; el título | 4 KB cada uno |

Hoy van 158 de 256 KB, y con las cuatro etapas, 190. Para los finales quedan 30. Para no malgastar:

- No añadas páginas medio vacías: lo que solo necesita 128 dibujos se guarda en 2 KB (`rom.add(datos[:2048], even=True)`, como en `tools/scenes.py`).
- Si varias pantallas comparten casi todo, una mitad común de 2 KB y otra por pantalla (así va el tablero).
- Los fondos empiezan en página par: una sola página de 1 KB suelta desperdicia otra.
- La página de objetos y disparos está llena en tres voces (32 de 32): no cabe un objeto común más sin quitar otro.

## El README

Con el nivel terminado, su sección en `README.md`:

1. Sus líneas en `NIVELES`, `JEFES` y `ENEMIGOS` de `tools/capturas.py`: tres escenas con algo pasando, el jefe a media jugada y cada enemigo en su sitio del mapa.
2. `python tools/capturas.py nivel8 enemigo8` las hace jugando la ROM construida. Míralas todas: Aria no puede salir parpadeando ni metida en un muro, y el jefe tiene que seguir vivo.
3. Copia la forma de la sección del nivel anterior y pon su fila en la tabla de «Los niveles». La ruta se escribe mirando `docs/capturas/nivel8-mapa.png`, no el plan: el mapa siempre cambia algo.
4. Si el nivel entrega una voz, cambia un botón o una regla, toca también esa parte y su imagen.

## Límites

| Qué | Tope |
|---|---|
| Código, dibujos y mapa de un nivel | 8.192 bytes; el mapa y sus tablas ya gastan unos 4.000 |
| Jefe | 8.192 bytes; 64 celdas de dibujo |
| Objetos del mapa | 64 |
| Enemigos a la vista | 4 por tramo, contando los de HARD |
| Balas a la vez | 5 de un tramo, 8 de un jefe |
| Cuadros perdidos | ninguno |
| Cuadros con más de 8 sprites en una línea | 22 % del nivel, disparando sin parar |
| Destellos fuertes | uno por segundo |
