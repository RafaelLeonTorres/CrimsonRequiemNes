codigo=0 cortado=false turnos=12 segundos=290 error=false

Listo. Cambios pequeños en los dos archivos, sin tocar nada más.

**Reporte**
- `README.md`: tabla de enemigos actualizada (Andante mira hacia Aria; Dron con picado y momento vulnerable; Torreta conserva su texto y añade el parpadeo de 20 cuadros; fila nueva de Guardián, aguante 3, escudo frontal roto por cargado o espalda). Nuevo punto en "Reglas" sobre el botín (cae, parpadea el último segundo, desaparece a los 4 s). En "Pruebas" se añaden picado del dron, aviso de torreta, escudo del guardián y caída del botín.
- `docs/ASSETS.md`: guardián en la fila de `sprites.txt`; párrafo sobre sprites compuestos (`COMPOSED` en `tools/assets.py`) tras el bloque de formato; `E` guardián en las letras del nivel, incluido en los que exigen suelo, con nota de 32 px / dos metatiles; efectos: 19.
- Verificado contra `tools/assets.py`: `COMPOSED` (guard_shield + guard_body) y `OBJECTS` con `E` existen tal cual. Sin compilar ni probar (no es mi encargo).
- Duda mínima: el README no menciona cuántos guardianes hay; no lo añadí por no pedirse.

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

