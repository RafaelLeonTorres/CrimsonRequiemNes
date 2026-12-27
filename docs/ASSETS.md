# Recursos del juego

Todo el arte, el nivel, la música y los efectos se crearon para este proyecto. Son texto editable: `python build.py` los convierte en CHR-ROM y datos.

## Gráficos (`assets/art/`)

| Archivo | Contenido |
|---|---|
| `sprites.txt` | Aria (28 poses de 24×32; la del derrape mide 32×32), andante, dron, torreta, jefe (32×48, 4 poses), objetos, disparos y efectos |
| `tiles.txt` | 26 metatiles de 16×16 del nivel, con su paleta y colisión |
| `title.txt` | Logotipo y escena del título |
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
```

Vista previa en PNG (necesita Pillow):

```powershell
python tools/art.py preview assets/art/sprites.txt build/preview_sprites.png
```

Paletas: 4 de fondo y 4 de sprites, con 3 colores cada una más el transparente. Cada metatile usa una sola paleta de fondo (la tabla de atributos de la NES trabaja en bloques de 16×16).

## Nivel (`assets/level1.txt`)

Bloques `chunk` … `end` de 13 filas × 16 columnas que se unen de izquierda a derecha (12 bloques = 192 columnas). Cada carácter es un metatile de `tiles.txt` o un objeto:

`P` inicio · `W` andante · `D` dron · `T` torreta · `C` cristal · `H` cápsula · `U` Surge · `L` vida · `K` punto de control

El salto llega a 3 metatiles. Agachada mide 14 px de alto, así que derrapando pasa por huecos de un metatile; de pie necesita dos. El conversor exige suelo bajo `P`, `K`, `W` y `T`. `tests/playtest.py` comprueba que el nivel se puede recorrer de principio a fin.

## Música y efectos (`tools/audio.py`)

Cinco temas (título, nivel, jefe, victoria, fin de juego) en cuatro canales: dos pulsos, triángulo y ruido. Se escriben como `NOTA:duración`, con `|` entre compases de 16 pasos; el conversor comprueba que cada compás cuadre. Los 17 efectos usan el segundo pulso o el ruido, con prioridad para que no se pisen.

## Presupuesto de CHR

Cada tabla admite 256 tiles de fondo o 128 sprites de 8×16. `build.py` muestra el uso y falla si algo no cabe.

| Banco | Fondo | Sprites |
|---|---|---|
| 0 título | fuente, logotipo, escena | comunes |
| 1 nivel | fuente, HUD, metatiles | comunes + enemigos y balizas |
| 2 jefe | igual que el 1 | comunes + jefe |
| 3 | copia del 0 | |
