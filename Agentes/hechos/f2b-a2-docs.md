<!-- pensar: 0 -->
# Encargo: documentar la fase 2

Lee y cambia SOLO `README.md` y `docs/ASSETS.md`, con Edit y cambios pequeños. Español claro y directo; no cambies lo que no se nombra aquí.

## README.md
1. Tabla de enemigos:
   - Andante: aparece mirando hacia Aria y camina hacia ella.
   - Dron: vuela en onda. Si tiene a Aria debajo, se pone rojo un instante y baja en picado; al subir es lento y es buen momento para darle.
   - Torreta: parpadea un instante (20 cuadros) antes de cada disparo. Conserva lo que ya dice.
   - Fila nueva después de la torreta: Guardián, aguante 3. Su escudo para los disparos normales de frente. Se rompe con el disparo cargado, o se le da por la espalda: tarda medio segundo en girarse.
2. "Reglas": añade un punto: lo que sueltan los enemigos cae al suelo, parpadea en el último segundo y desaparece a los 4 segundos.
3. "Pruebas": la lista de lo que cubre incluye también el picado del dron, el aviso de la torreta, el escudo del guardián y la caída del botín.

## docs/ASSETS.md
1. Fila de `sprites.txt`: añade el guardián.
2. Después del bloque de formato de gráficos, un párrafo: algunos sprites se arman con varios dibujos (el guardián son su escudo y su cuerpo, con paletas distintas). Se declaran en `COMPOSED`, en `tools/assets.py`: nombre, ancho y lista de dibujos con su desplazamiento en x.
3. Sección "Nivel": añade `E` guardián a la lista de letras y a las que exigen suelo debajo. Mide 32 px de alto: necesita dos metatiles libres.
4. Sección "Música y efectos": ahora son 19 efectos.
