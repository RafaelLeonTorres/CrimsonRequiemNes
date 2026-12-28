codigo=0 cortado=false turnos=18 segundos=312 error=false

Releí los cambios en `src/sprites.asm`: el bloque de `@bob`/`@flat` queda entre `sta cy+1` y `jsr screen_pos`, sin caer en él desde fuera; en `@effect` las dos comparaciones (`FX_BOOM`, luego `FX_DUST`) mantienen el flags para los `beq`; `@dust` carga `ptr` y cae en `@boom`→`@draw_effect`. En `tools/audio.py`, `LAND` va tras `JUMP` y pasa a haber 20 efectos, coincidente con la documentación.

Reporte:
- `src/sprites.asm`: `screen_pos` usa `view_x` (comentario actualizado); bob de paso en `draw_player`; parpadeo alterno por efecto y rama `FX_DUST` con tabla `dust_frames`.
- `tools/audio.py`: `SHOOT` a 4 cuadros, `CHARGE` a 6, nuevo `LAND` (ruido) tras `JUMP`.
- `docs/ASSETS.md`: 20 efectos, extra de `tiles.txt`, paleta `bg2` como cielo.
- `README.md`: frase de efectos en cuadros alternos al final del punto **Sprites**.
- Duda menor: el README no citaba cifra de efectos, así que no había qué corregir ahí.
- Sin compilar ni probar (no puedo ejecutar); lo verifica el coordinador con `build.py` y el playtest.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

