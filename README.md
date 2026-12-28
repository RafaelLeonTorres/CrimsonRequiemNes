# CRIMSON REQUIEM

Demo original de plataformas y acción para NES. Aria atraviesa dos niveles con su jefe: **The Automaton Forest**, un bosque antiguo lleno de maquinaria en ruinas, y **The Iron Cathedral**. Tras el primer jefe sale LEVEL CLEAR y Start lleva al segundo mundo; las vidas y los cristales se conservan.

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
| Mantener B y soltar | Disparo cargado (1 segundo): 4 de daño y atraviesa a los que destruye |
| Start | Empezar y pausar |
| Select | Vuelve al título al acabarse las vidas |

## Reglas

- **Vida**: 8 corazones (16 puntos). **Vidas**: 3. Al acabarse las vidas, Start continúa desde la última baliza con 3 vidas y 0 cristales; Select vuelve al título.
- **Cristales**: 20 dan una vida extra (hay 23 en el bosque y 16 en la catedral).
- **Cápsula de corazón**: recupera 3 corazones.
- **Surge** (rayo): unos 8 segundos de disparos carmesí con el doble de daño y carga en la mitad de tiempo.
- **Balizas**: 3 puntos de control por nivel. Basta con pasar por ellas; al morir reapareces en la última.
- **Vida extra**: hay una escondida en cada nivel, y solo se llega por la ruta alta: las pasarelas del bosque y los balcones de la catedral.
- **Peligros**: las púas quitan media vida; los fosos, una vida entera.
- Los enemigos destruidos vuelven cuando te alejas y regresas. Lo que recoges no vuelve, salvo las cápsulas de corazón: reaparecen si mueres.
- Lo que sueltan los enemigos cae al suelo, parpadea en el último segundo y desaparece a los 4 segundos.

El rayo normal quita 1, con Surge 2 y el cargado 4.

| Enemigo | Aguante | Qué hace |
|---|---|---|
| Andante mecánico | 2 | Aparece mirando hacia Aria y camina hacia ella |
| Dron | 2 | Vuela en onda. Si tiene a Aria debajo, se pone rojo un instante y baja en picado; al subir es lento y es buen momento para darle |
| Torreta | 4 | Fija; solo dispara cuando ya se la ve en pantalla. Parpadea un instante (20 cuadros) antes de cada disparo |
| Guardián | 3 | Su escudo para los disparos normales de frente. Se rompe con el disparo cargado, o se le da por la espalda: tarda medio segundo en girarse |
| The Crimson Sentinel | 48 | Disparo a tres alturas, onda de choque por el suelo y embestida. A media vida se enfurece: el cielo se vuelve rojo, ataca con menos pausa y salta hacia Aria |
| The Black Sentinel | 48 | Los mismos ataques, pero empieza ya enfurecido: salta hacia Aria y ataca con menos pausa desde el primer momento |

Si Aria y el jefe caen a la vez, cuenta como victoria.

**Consejos para el jefe**: mantén media pantalla de distancia, salta la onda y la embestida, y carga mientras no te ataca. El disparo a media altura se esquiva agachándose y el salto se esquiva derrapando por debajo. Tras cada golpe el jefe es invulnerable un instante (16 cuadros), así que rinde más el disparo cargado que pulsar rápido.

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
  screens.asm       título, presentación, pausa, fin de juego y victoria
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
  boss1.asm         banco de los centinelas: ataques y dibujo
  bank.asm          lo que lleva todo banco de nivel o de jefe
assets/             gráficos y los dos niveles en texto (ver docs/ASSETS.md)
tools/              ensamblador, conversores y banco de pruebas
tests/              pruebas del ensamblador y de la partida
```

### Cómo funciona

- El **bucle principal** calcula un cuadro (física, enemigos, OAM, cambios pendientes de vídeo) y espera a la **NMI**, que los vuelca en el vblank: OAM por DMA, una columna del nivel, paleta, cola de VRAM y páginas de gráficos.
- El **HUD** queda fijo gracias a la interrupción por línea del MMC3: el scroll cambia en la línea 31 sin que el juego espere.
- Cada **nivel** mide 192×13 metatiles de 16×16 y se carga columna a columna según avanza la cámara, en los dos sentidos. Al empezar se copia entero a la RAM del cartucho (`$6000`), así que el juego puede cambiar bloques.
- **Bancos de programa**, de 8 KB: el motor está siempre en `$C000`; en `$8000` van las pantallas (y la música mientras suena) y en `$A000` el nivel o el jefe. `src/main.asm` tiene el reparto.
- **Gráficos**, en páginas de 1 KB: 4 de fondo por nivel, 1 para la pose de Aria (hay dos y se turnan), 1 de objetos y disparos y 2 de enemigos o de jefe.
- **Sprites** de 8×16. Aria tiene huecos fijos de OAM; el resto rota cada cuadro, así que con más de 8 en una línea parpadean en vez de desaparecer. Pasa sobre todo cuando sus disparos coinciden con un guardián, una torreta o el jefe. Chispas, explosiones y polvo se dibujan en cuadros alternos para dejar sitio a lo demás.

## Pruebas

```powershell
python tests/playtest.py fceumm
```

Juega la ROM sin ventana con un núcleo libretro (`fceumm`, `mesen` o `nestopia`, de una instalación de RetroArch o EmuDeck), leyendo la RAM. Cubre movimiento, salto, agacharse, derrapar, disparos, daño, muerte, puntos de control, fin de juego, el recorrido completo de los dos niveles, la continuación de la partida tras quedarse sin vidas, los dos jefes, el picado del dron, el aviso de la torreta, el escudo del guardián, la compuerta, las púas, las cápsulas, la caída del botín, que lo que se ve coincida con los dibujos y varios casos límite. Las pruebas van por grupos, cada uno en su proceso. Necesita Pillow solo para `--shots`.

`tests/test_asm.py` contrasta el ensamblador con el `nestest.log` de referencia.

## Límites conocidos

- Sin guardado.
- Probada en emuladores, no en una consola real.
- Temporizada para NTSC: en PAL iría más lenta.
