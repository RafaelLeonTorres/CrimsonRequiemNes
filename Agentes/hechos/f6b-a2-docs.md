<!-- pensar: 0 -->
# Encargo: documentar la fase 6

Lee `README.md` y `docs/ASSETS.md` y cambia SOLO esos dos archivos, con Edit y cambios pequeños. No abras nada más. Español claro y directo.

El juego tiene ahora dos mundos: el bosque (`assets/level1.txt`, `assets/art/tiles.txt`, banco CHR 1, música LEVEL) y la catedral de hierro (`assets/level2.txt`, `assets/art/tiles2.txt`, banco CHR 3, música CATHEDRAL). La arena es la misma en los dos y usa el banco 2.

## README.md
1. Donde describe el juego: dos niveles con su jefe. Tras el primer jefe sale LEVEL CLEAR y Start lleva al segundo mundo, The Iron Cathedral. Vidas y cristales se conservan.
2. "Reglas": al acabarse las vidas, Start continúa desde la última baliza con 3 vidas y 0 cristales, y Select vuelve al título.
3. "El nivel" pasa a llamarse "Los niveles": añade una lista corta de cuatro o cinco puntos para la catedral: nave de columnas, foso con bloques flotantes, pasillos que solo se cruzan derrapando, balcones con una vida escondida y antesala.
4. Tabla de enemigos: The Black Sentinel, el jefe del segundo mundo: aguante 48, el mismo ataque que el primero pero enfurecido desde el principio.
5. "Límites conocidos": quita "Un solo nivel." y deja "Sin guardado."
6. "Estructura" y "Pruebas": añade los dos archivos nuevos, y que las pruebas recorren los dos niveles, continúan la partida y vencen a los dos jefes.

## docs/ASSETS.md
1. Tabla de archivos: `assets/level2.txt` y `assets/art/tiles2.txt`, con el mismo formato que los del primer mundo.
2. Bancos CHR: 0 título, 1 bosque, 2 jefe, 3 catedral.
3. "Nivel": los dos niveles comparten la tabla de columnas: cada columna distinta de 13 metatiles se guarda una sola vez y cada nivel es una lista de 192 índices. El último tramo de los dos es la arena y tiene que ser igual.
4. Límites: 256 columnas distintas y 128 objetos entre los dos niveles.
5. Canciones: añade CATHEDRAL.

Reporte final de menos de 12 líneas.
