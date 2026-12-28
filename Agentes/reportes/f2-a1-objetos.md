codigo=0 cortado=false turnos=18 segundos=3580 error=false

Listo: los 7 apartados aplicados solo en `src/objects.asm`.

**Cambios**
- Tablas: columna guardián (4, 2, 16, 30) y `upd_guard-1` en `update_table`.
- `spawn_object`: `o_state=0`; `o_dir` por resta de 16 bits px−o_x; guardián sube 16 px y nace con `o_state=1`; `o_base` tras el ajuste.
- `upd_drone` reescrito: estados 0 patrulla (sine + persecución a media velocidad), 1 avisa (apunte 20 + `SFX_ALERT`), 2 baja (3 px/cuadro, sondeo y clamp al destino), 3 sube hasta `o_base` con descanso de 60. Ramas largas resueltas con `jmp` (`@other`, `@keep`).
- `upd_turret`: apunte de 20 en `o_xsub` antes de disparar; recarga bajada a 90 (mismo ritmo total).
- `upd_guard` nueva: gira en 30 cuadros sin caminar; avance $60 con escudo / $C0 sin él; antes del paso sondea pecho (o_y+24 = aire) y suelo (o_y+32 = sólido/plataforma); paso de 1 px con arrastre a 16 bits.
- `upd_item`: si el botín sigue vivo sondea (o_x+4, o_y+16); cae 2 px y muere al pasar 200; si no es aire apoya con `and #$F0`.
- `obj_damage` en `@die`: +4 a cx y +8 a cy si el muerto es el guardián (leído antes de borrar `o_type`).

**Dudas**
- No compilé ni probé (no puedo); el coordinador debe construir y pasar el playtest.
- Doy por hecho que `SFX_ALERT` existirá en `tools/audio.py` como indica el encargo.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

