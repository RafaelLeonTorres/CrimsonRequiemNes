# Cómo se hace una escena

La intro, las voces que se liberan y los finales son escenas: un fondo, un texto que sale letra a letra y unas figuras que se mueven. Qué cuenta cada una está en la sección 2 de [PLAN.md](../PLAN.md). El formato de los dibujos está en [ASSETS.md](ASSETS.md).

| Qué | Dónde |
|---|---|
| Orden, duración y texto de cada escena, rótulos de los niveles y textos de las voces | `assets/story.txt` |
| Dibujo de la escena `x` | `assets/art/scene_x.txt` |
| Lo que se mueve en ella: la rutina `tick_x` | cualquier archivo de `src/`; si no hay ninguna, la escena está quieta |
| El motor: carga, texto, reloj y botones | `src/scene.asm` |
| La melodía que guarda la partida y CONTINUE | `src/song.asm` |
| El tablero de jefes y el mapa del nivel oculto (no son escenas) | `src/board.asm`, `tools/hub.py`, `assets/art/board.txt` y `map.txt` |

`python tests/escena.py x` construye el juego, pone la escena en marcha, comprueba los límites y deja en `build/escenas/x.png` doce momentos de ella, de izquierda a derecha y de arriba abajo. Hay que mirarlos. No lances a la vez dos órdenes que construyan: las dos escriben en `build/`.

## El dibujo

```
; Aria se aleja bajo la luna, con el castillo detrás
backdrop 0C
palette bg0 07 0A 1A
palette sp1 0F 16 30

image trees bg2
................
...
end

sprite bat0 sp1
................
...
end

place trees 0 112 2 16 0
```

- `image` es un trozo de fondo de cualquier tamaño, y `place nombre x y` lo pone. Con tres números más se repite: `place trees 0 112 2 16 0` lo pone 2 veces, avanzando 16 en x y 0 en y. Los puntos `.` dejan ver lo que haya debajo; se pinta en el orden de los `place`.
- Si algo baja de la línea 240, la escena mide dos pantallas (480 líneas) y la cámara puede recorrerla.
- Fondo: cada bloque de 16 × 16 lleva una sola paleta, `bg0`, `bg1` o `bg2`. La `bg3` es la del texto. Caben 256 dibujos de 8 × 8 distintos, y la letra ya gasta 43. Repetir trozos no cuesta. Con 128 o menos, el fondo ocupa 2 KB de gráficos y no 4; las figuras, 2 KB siempre (en total quedan 256 KB para todo: ver NIVELES.md).
- `sprite` y `compose` son las figuras que mueve la rutina: ancho múltiplo de 8, alto múltiplo de 16, hasta 64 celdas de 8 × 16 distintas por escena (repetidas o reflejadas cuentan una vez).
- Paletas de las figuras: `sp0` es la de Aria (`0F 16 37`: contorno, vestido y pelo, piel). `sp1`, `sp2` y `sp3` son de la escena: ponlas con `palette`.
- El texto va en las filas 23, 25 y 27 (líneas 184 a 222), salvo que `story.txt` diga columna y fila. Ahí no pongas nada claro.

## Lo que se mueve

```
tick_intro4:              ; se aleja andando
    lda sc_t
    ...
    ldx #128
    jmp aria_figure
```

El motor llama a `tick_x` una vez por cuadro. Antes ha escondido todos los sprites, así que la rutina pinta los suyos cada vez. `sc_t` y `sc_t+1` son los cuadros que lleva puesta la escena (16 bits; 60 por segundo). La primera llamada es con `sc_t` = 0 y la pantalla a oscuras: es el sitio para preparar variables.

| Rutina | Qué hace |
|---|---|
| `figure` | pinta el dibujo Y (`#x.MS_nombre`, con el nombre de la escena delante) en x = A, y = X. Con `spr_flip` = `$40` sale reflejado, y después vuelve a 0. Con `spr_pal` = 0 a 3 usa esa paleta; con `$FF`, la suya: es lo que hay al empezar cada cuadro, y no se restaura solo |
| `aria_figure` | lo mismo con una pose de Aria: Y = `#P_idle0`, `#P_walk0` a `#P_walk3`, `#P_fall`, `#P_jump`, `#P_hurt`... (los `aria_` de `sprites.txt`). Miden 24 × 32 y miran a la derecha |
| `scene_color` | pone el color A en el sitio X de la paleta: 4 por paleta, más 1 a 3, y 16 más en las de las figuras. El 2 de `sp1` es 16 + 4 + 2 = 22. Conserva X e Y |
| `play_sfx` | A = `SFX_x`; conserva X e Y |
| `random` | A al azar; conserva X |

Las dos primeras cambian A, X, Y y los temporales (`tmp` a `tmp+7`, `ptr`, `ptr2`): guarda lo que necesites en variables tuyas. Tienes unos 100 bytes desde `story_vars`, a cero al abrirse cada escena:

```
bat_x = story_vars+0
```

Las figuras van siempre delante del fondo, y las que pintas primero, delante de las demás. `sc_y` es la línea por la que empieza lo que se ve en una escena de dos pantallas, de 240 (abajo) a 0 (arriba): la rutina la cambia y las figuras se quedan en su sitio de la escena. Mientras `sc_y` no sea 0, el texto espera.

Dentro de una escena no cambies el fondo, ni escribas en la consola (`PPU...`), ni leas los botones: todo eso es del motor.

## Límites

| Qué | Tope |
|---|---|
| Sprites en una línea | 8: una figura de 32 px son 4; Aria, 2 o 3 |
| Sprites en total | 63 |
| Tiempo | ningún cuadro perdido |
| Luz | un destello fuerte por segundo |
| Código de todas las escenas, sus textos, las pantallas y la contraseña | 8.192 bytes en `BANK_STORY` (36); quedan unos 90 bytes: los textos nuevos van en el banco de quien los usa |

Lo aprendido con los finales:

- Los bancos 36 (escenas) y 39 (finales) van los dos en `$A000`. El motor cruza por `tick_end1`... de `system.asm`; desde el 39 no se puede llamar a `figure` ni a `scene_color`, y `ending.asm` tiene las suyas.
- Varias escenas pueden compartir página de fondo (213 dibujos además de la letra) y de figuras: `SHARED` en `tools/scenes.py`. Sin eso, cada escena cuesta 4 KB.
- Para cambiar un trozo de fondo (los huecos de la página, las cantoras en pie) se dibuja una plantilla en la propia escena y, en el primer cuadro, con la pantalla apagada, se lee a la RAM y se borra.
- Cada figura grande quieta que comparte líneas con Aria va de fondo, no de sprites (el Maestro de la página y del teclado).
- El texto se escribe sobre el color del fondo: en las filas donde hay letras no puede haber dibujo. En una escena clara, `palette bg3` pone letras oscuras.
- Para que una escena use los botones sin que `story_update` se los lleve, su rutina deja `sc_t` en 2; para pasar a la siguiente, `sc_left` = 1 y dejar correr el reloj.

Una escena nueva es: sus líneas `scene` en `assets/story.txt`, `assets/art/scene_x.txt`, su banco en `SCENE_BANKS` (`tools/assets.py`, por el nombre sin número) y, si se mueve, `tick_x`. Cada línea de texto, 30 letras como mucho.

Una escena se entiende sin leer: primero se ve quién está, después pasa una cosa, y al final queda quieta el rato de acabar de leer. El movimiento más fuerte va en el primer tercio o acompaña a la línea que lo cuenta.

## Por dónde se pasa

| Desde | A |
|---|---|
| Elegir la dificultad | el tablero, el rótulo del nivel señalado y el nivel |
| Vencer un jefe por primera vez | su voz o LEVEL CLEAR, la melodía y el tablero, que destapa el siguiente |
| Repetir un nivel vencido | LEVEL CLEAR, la melodía y el tablero |
| GAME OVER | START continúa; SELECT va al tablero |
| CONTINUE | el tablero con lo guardado y 3 vidas |

El tablero se abre desde cualquier parte con `jsr fade_out`, `lda #SCR_BOARD`, `jmp open_screen`. Con `reach` 10 o más sale el mapa, y SELECT pasa de uno a otro.

## La contraseña

Diez notas de 3 bits (`src/song.asm`; `SAVE_MAX`, el mayor `reach` válido, es `LEVEL_COUNT`): 20 bits de partida y 10 de comprobación.

| Bits | Qué |
|---|---|
| 4 | `reach`, de 1 a 14 |
| 5 | `dif * 10 + tanks` |
| 8 | fragmentos de la última página |
| 3 | los trajes, menos BREEZE |

No vale un `reach` 0 o mayor que `SAVE_MAX`, ni un fragmento o un traje de un nivel al que no se ha llegado. El resto de 10 bits se mezcla por encima de la partida para que dos partidas parecidas no suenen parecidas, y todo es lineal: `tests/story.py` comprueba con cada error posible que cambiar una nota o trocar dos nunca da otra partida. La melodía secreta, 4 3 4 2 3 1 2 2 4 4, da las seis voces y los cuatro trajes.

## Pruebas

Una función `test_x(g, states)` por escena:

```python
from game import *  # noqa: F401,F403


def test_lights(g, states):
    """Las cinco luces se encienden de una en una, de izquierda a derecha."""
    open_scene(g, states, "intro3")          # recién abierta, a plena luz; para la de las voces, voice=ICE
    e = g.e
    ...
```

`g.run(n)` deja pasar cuadros. `e["sc_t", 2]` es una variable de 16 bits; `e["bat_x"]`, una tuya. Los sprites que se ven están en `e.ram[0x200 + i * 4 : ...]`, cuatro bytes cada uno: y − 1, dibujo, atributos (los dos bits bajos, la paleta) y x; los escondidos tienen y ≥ 239. `read_screen(g)` da el texto. Se prueba que pasa lo que cuenta la escena y en su orden, no cada coordenada.

Se lanzan con `python tests/playtest.py fceumm --only archivo`, después de `python build.py`.
