# Recursos del juego

Todo el arte, los niveles, la música y los efectos se crearon para este proyecto. Son texto editable: `python build.py` los convierte en CHR-ROM y datos.

## Gráficos (`assets/art/`)

| Archivo | Contenido |
|---|---|
| `sprites.txt` | Aria (28 poses de 24×32; la del derrape mide 32×32), objetos (con el bote y el sabueso), disparos, efectos, la ráfaga, la burbuja y las alas de los trajes |
| `foes.txt` | Enemigos que comparten varios niveles: andante (`W0`, `W1`), dron (`D`), torreta (`T`) y guardián (`E`) |
| `boss{N}.txt` | El jefe del nivel N. Sus colores en el juego son los `sp2` y `sp3` de `sprites{N}.txt`, o los que ponga su código |
| `tiles{N}.txt`, `tiles_room.txt` | metatiles de 16×16 de cada nivel y de la sala de pruebas, con su paleta y colisión. El primero es el aire que queda bajo los objetos |
| `sprites{N}.txt` | enemigos propios del nivel N, o su versión de uno de `foes.txt` si tiene el mismo nombre |
| `title.txt` | Logotipo y escena del título |
| `scene_*.txt` | Escenas de la historia: su mapa, sus bloques y sus figuras. Cómo se hace una: [HISTORIA.md](HISTORIA.md) |
| `board.txt` | El tablero: las nueve caras de 32×32 (`face1` a `face9`), el paño, el marco, el décimo y el cursor. La cara vencida y su aspa las saca el build |
| `map.txt` | El mapa del nivel oculto: el castillo, la luna, las estrellas, los aros de las cuatro etapas y dónde va cada una. El pentagrama lo dibuja el build |
| `font.txt` | Fuente propia de 5×7: una línea por carácter, 7 filas en hexadecimal |
| `hud.txt` | Corazones, barra del jefe, Surge e iconos del marcador |

Formato (menos `font.txt`):

```
palette <nombre> <c1> <c2> <c3>     colores de la paleta de la NES, en hexadecimal
backdrop <color>                    color de fondo (índice 0)
sprite <nombre> <paleta>            ancho múltiplo de 8, alto múltiplo de 16
metatile <nombre> <paleta> <clase> <carácter>       las clases, en NIVELES.md
image <nombre> <paleta>
<filas de píxeles: . 1 2 3>
end
compose <nombre> <ancho> [<sprite> <dx> <dy>]...     junta sprites de paletas distintas
place <imagen> <x> <y> [<veces> <dx> <dy>]           solo en las escenas: pone una imagen en la pantalla, y la repite
```

Vista previa en PNG (necesita Pillow):

```powershell
python tools/art.py preview assets/art/sprites.txt build/preview_sprites.png
```

El guardián se arma con `compose`: su escudo y su cuerpo llevan paletas distintas. En el código, cada dibujo de un nivel o de un jefe se pide por su número, `MS_<nombre>`.

El tablero y el mapa los convierte `tools/hub.py`. En el tablero, `bg0` es el paño, `bg1` lo vencido, `bg2` el décimo y `bg3` las letras; cada cara lleva su paleta `faceN` (1 el cielo, 2 y 3 el jefe), que ocupa la `bg2` cuando es la encendida. Las nueve encendidas no caben juntas en 256 dibujos: hay una página de gráficos por cada una.

Paletas: 4 de fondo y 4 de sprites, con 3 colores cada una más el transparente. Cada metatile usa una sola paleta de fondo (la tabla de atributos de la NES trabaja en bloques de 16×16). La paleta `bg2` es cielo: negro para siluetas, bosque y nubes, y luna.

## Nivel (`assets/level{N}.txt`)

Bloques `chunk` … `end` de 13 filas × 16 columnas que se unen de izquierda a derecha (12 bloques = 192 columnas). Cada carácter es un metatile de `tiles{N}.txt` o un objeto:

`P` inicio · `W` andante · `D` dron · `T` torreta · `E` guardián · `N` `O` `Q` `X` `Y` `Z` enemigos propios del nivel · `M` plataforma móvil · `C` cristal · `H` cápsula · `U` Surge · `L` vida · `K` punto de control · `J` fragmento de la última página · `$` bote de vida · `@` sabueso (traje)

Tras un tramo, `hard <letra> <columna> <fila>` pone un enemigo que solo sale en HARD. Cómo se hace un nivel de principio a fin: [NIVELES.md](NIVELES.md).

El salto llega a 3 metatiles (5 con BREEZE; las medidas de cada traje, en NIVELES.md). Agachada mide 14 px de alto, así que derrapando pasa por huecos de un metatile; de pie necesita dos. El conversor exige suelo bajo `P`, `K`, `W`, `T` y `E`. El guardián mide 32 px de alto: necesita dos metatiles libres. Un túnel necesita dos metatiles de suelo libre antes y después. Una pared de más de 3 metatiles no se salta sin traje, ni una de más de 5 con BREEZE, que se tiene siempre. `tests/nivel.py N --mapa` comprueba que el nivel se puede recorrer de principio a fin.

El último tramo es la arena: el combate empieza cuando la cámara llega al final. Qué jefe y qué música lleva cada nivel se dice en `LEVELS`, en `tools/assets.py`.

## Música y efectos (`tools/audio.py`)

Un tema por nivel, para los jefes, las escenas, el tablero y el mapa, en cuatro canales: dos pulsos, triángulo y ruido. Se escriben como `NOTA:duración`, con `|` entre compases de 16 pasos; el conversor comprueba que cada compás cuadre. Cómo se da de alta una canción y su marca de vuelta: [NIVELES.md](NIVELES.md). Los efectos usan el segundo pulso o el ruido, con prioridad para que no se pisen.

## Límites

`build.py` muestra el uso y falla si algo no cabe.

| Qué | Tope |
|---|---|
| Fondo de cada nivel (fuente, HUD y metatiles) | 256 dibujos de 8×8 |
| Metatiles y objetos por nivel | 128 y 64 |
| Aria | 2 páginas de 32 celdas de 8×16; cada pose, entera en una |
| Gráficos del cartucho | 256 KB; cuánto gasta cada cosa, en NIVELES.md |
| Objetos, disparos y efectos | 32 celdas |
| Enemigos de un nivel, o un jefe | 64 celdas |
| Código y dibujos de un nivel | lo que queda de sus 8 KB tras el mapa: unos 4,2 KB |
