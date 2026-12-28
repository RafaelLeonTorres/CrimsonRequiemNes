<!-- pensar: 0 -->
# Encargo: paso de Aria, polvo y sonidos

Lee y cambia SOLO `src/sprites.asm`, `tools/audio.py`, `README.md` y `docs/ASSETS.md`, con Edit. No abras nada más. Otro agente cambia a la vez `src/play.asm` y `src/player.asm`. El código que va aquí está probado: cópialo tal cual.

`defs.asm` ya está actualizado: variable nueva `view_x` (2 bytes: la cámara con el temblor sumado) y efecto `FX_DUST` = 4. Los dibujos `ms_dust0` y `ms_dust1` ya existen.

## 1. `src/sprites.asm`
1. `screen_pos`: usa `view_x` en lugar de `cam_x` (byte bajo y alto), para que los sprites tiemblen con el fondo. Dilo en su comentario.
2. `draw_player`, en `@y`, entre el `sta cy+1` y el `jsr screen_pos` que le sigue:
```
    lda p_frame           ; al andar y correr el cuerpo sube 1 px en los pasos impares
    lsr a
    bcc @flat
    cmp #1                ; mitad del cuadro: 1 a 4 (cuadros 2 a 9) y 10 a 13 (20 a 27)
    bcc @flat
    cmp #5
    bcc @bob
    cmp #10
    bcc @flat
    cmp #14
    bcs @flat
@bob:
    lda cy
    bne @low
    dec cy+1
@low:
    dec cy
@flat:
```
3. `draw_projectiles`, bucle `@effect`: entre el primer `beq @next_effect` y el `stx obj_draw` que le sigue:
```
    txa                   ; en cuadros alternos: el parpadeo se lo llevan los efectos
    eor frame
    lsr a
    bcs @next_effect
```
   Y después de `cmp #FX_BOOM` / `beq @boom`, si es `FX_DUST` salta a `@dust`. `@dust` va justo antes de `@boom`:
```
@dust:
    lda dust_frames,y
    sta ptr
    lda dust_frames+1,y
    sta ptr+1
    jmp @draw_effect
```
y la tabla nueva, junto a `boom_frames`: `dust_frames:` con `.word ms_dust0, ms_dust1`.

## 2. `tools/audio.py`, tabla `SFX`
- `SHOOT`: de 8 cuadros a 4: `"SHOOT": (0, 4, pulse(1, sweep(1400, 520, 4, 9, 4))),`
- `CHARGE`: 6 cuadros en vez de 40, porque ahora se repite: `"CHARGE": (0, 2, pulse(2, sweep(300, 520, 6, 5, 3))),`
- Nuevo, después de `JUMP`: `"LAND": (1, 1, noise([(12, 6), (13, 4), (14, 2)])),`

## 3. Documentación
- `docs/ASSETS.md`: ahora son 20 efectos. En la tabla de archivos, `tiles.txt` tiene además luna, castillo y bosque lejano. La paleta `bg2` es cielo: negro para siluetas, bosque y nubes, y luna.
- `README.md`: si dice cuántos efectos de sonido hay, corrígelo a 20. En "Cómo funciona", al final del punto **Sprites**, añade: "Chispas, explosiones y polvo se dibujan en cuadros alternos para dejar sitio a lo demás." Nada más.
