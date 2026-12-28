# Recursos del juego

Todo el arte, los niveles, la música y los efectos se crearon para este proyecto. Son texto editable: `python build.py` los convierte en CHR-ROM y datos.

## Gráficos (`assets/art/`)

| Archivo | Contenido |
|---|---|
| `sprites.txt` | Aria (28 poses de 24×32; la del derrape mide 32×32), objetos, disparos y efectos |
| `foes.txt` | Enemigos que comparten varios niveles: andante (`W0`, `W1`), dron (`D`), torreta (`T`) y guardián (`E`) |
| `boss{N}.txt` | El jefe del nivel N. Los dos primeros comparten `boss1.txt` (32×48, 4 poses) |
| `tiles{N}.txt`, `tiles_room.txt` | metatiles de 16×16 de cada nivel y de la sala de pruebas, con su paleta y colisión. El primero es el aire que queda bajo los objetos |
| `sprites{N}.txt` | enemigos propios del nivel N, o su versión de uno de `foes.txt` si tiene el mismo nombre |
| `title.txt` | Logotipo y escena del título |
| `scene_*.txt` | Escenas de la historia: su mapa, sus bloques y sus figuras. Cómo se hace una: [HISTORIA.md](HISTORIA.md) |
| `font.txt` | Fuente propia de 5×7: una línea por carácter, 7 filas en hexadecimal |
| `hud.txt` | Corazones, barra del jefe, Surge e iconos del marcador |

Formato (menos `font.txt`):

```
palette <nombre> <c1> <c2> <c3>     colores de la paleta de la NES, en hexadecimal
backdrop <color>                    color de fondo (índice 0)
sprite <nombre> <paleta>            ancho múltiplo de 8, alto múltiplo de 16
metatile <nombre> <paleta> <air|solid|platform|hazard> <carácter>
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

Paletas: 4 de fondo y 4 de sprites, con 3 colores cada una más el transparente. Cada metatile usa una sola paleta de fondo (la tabla de atributos de la NES trabaja en bloques de 16×16). La paleta `bg2` es cielo: negro para siluetas, bosque y nubes, y luna.

## Nivel (`assets/level{N}.txt`)

Bloques `chunk` … `end` de 13 filas × 16 columnas que se unen de izquierda a derecha (12 bloques = 192 columnas). Cada carácter es un metatile de `tiles{N}.txt` o un objeto:

`P` inicio · `W` andante · `D` dron · `T` torreta · `E` guardián · `N` `O` `Q` `X` `Y` `Z` enemigos propios del nivel · `M` plataforma móvil · `C` cristal · `H` cápsula · `U` Surge · `L` vida · `K` punto de control · `J` fragmento de la última página

Tras un tramo, `hard <letra> <columna> <fila>` pone un enemigo que solo sale en HARD. Cómo se hace un nivel de principio a fin: [NIVELES.md](NIVELES.md).

El salto llega a 3 metatiles. Agachada mide 14 px de alto, así que derrapando pasa por huecos de un metatile; de pie necesita dos. El conversor exige suelo bajo `P`, `K`, `W`, `T` y `E`. El guardián mide 32 px de alto: necesita dos metatiles libres. Un túnel necesita dos metatiles de suelo libre antes y después. Una pared más alta que 3 metatiles no se salta. Para que algo solo se alcance desde arriba tiene que estar a más de 5 metatiles del suelo. `tests/nivel.py N --mapa` comprueba que el nivel se puede recorrer de principio a fin.

El último tramo es la arena: el combate empieza cuando la cámara llega al final. Qué jefe y qué música lleva cada nivel se dice en `LEVELS`, en `tools/assets.py`.

## Música y efectos (`tools/audio.py`)

Un tema por nivel, por jefe y por escena, en cuatro canales: dos pulsos, triángulo y ruido. Se escriben como `NOTA:duración`, con `|` entre compases de 16 pasos; el conversor comprueba que cada compás cuadre. Los efectos usan el segundo pulso o el ruido, con prioridad para que no se pisen.

## Límites

`build.py` muestra el uso y falla si algo no cabe.

| Qué | Tope |
|---|---|
| Fondo de cada nivel (fuente, HUD y metatiles) | 256 dibujos de 8×8 |
| Metatiles y objetos por nivel | 128 y 64 |
| Aria | 2 páginas de 32 celdas de 8×16; cada pose, entera en una |
| Objetos, disparos y efectos | 32 celdas |
| Enemigos de un nivel, o un jefe | 64 celdas |
| Código y dibujos de un nivel | lo que queda de sus 8 KB tras el mapa: unos 4,4 KB |
