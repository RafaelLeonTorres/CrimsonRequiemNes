# CRIMSON REQUIEM (NES, ensamblador 6502)

`python build.py` construye la ROM y `python tests/playtest.py fceumm` la juega y la comprueba. El README explica el juego y la estructura del código. Para hacer o cambiar un nivel, sus enemigos o su jefe, [docs/NIVELES.md](docs/NIVELES.md); qué lleva cada uno, [PLAN.md](PLAN.md). Lo que falta por hacer y los pasos para seguir están en su sección 14.

## Código

- Ensamblador propio (`tools/asm6502.py`): `etiqueta:`, `@local:` (visible entre dos etiquetas globales), `NOMBRE = expr`, `.byte`, `.word`, `.res`, `.enum`/`.ende`, `.assert`, `.bank n,origen` (banco de 8 KB) y `.scope nombre`/`.endscope` (dentro se dice `x`; fuera, `nombre.x`; no puede repetir un nombre del motor). Sin macros.
- Solo opcodes oficiales del 6502. No existen `bra`, `stz`, `phx`, `phy`, `plx`, `ply` ni `inc a`.
- Las ramas (`beq`, `bne`, `bcc`...) llegan a 127 bytes. Si el destino queda lejos, usa la rama contraria sobre un `jmp`.
- `cmp` deja C=1 si A >= operando, sin signo. `clc` antes de sumar y `sec` antes de restar.
- `tmp` a `tmp+7` son temporales: cualquier `jsr` puede cambiarlos.
- Las posiciones del nivel son de 16 bits en x (`o_x` byte bajo, `o_xh` byte alto) y de 8 en y. `(o_x, o_y)` es la esquina superior izquierda del sprite.
- Un comentario solo donde el motivo no se vea en el código, en español y en una línea.
- Python: solo la biblioteca estándar.

## Si eres un agente local (Ollama o LM Studio; tu encargo llegó como mensaje único)

- Lee solo los archivos que nombra el encargo; nunca abras la carpeta `Agentes`. Después de leerlos, escribe de inmediato.
- Cambia solo los archivos que el encargo te asigna: otro agente trabaja a la vez en los demás.
- Usa Edit para cambiar archivos que existen; Write solo para archivos nuevos.
- No puedes compilar ni ejecutar: relee tu cambio una vez antes de terminar. El coordinador construye la ROM y corre las pruebas.
- Razona breve: los datos del encargo ya están verificados. Si trae código, cópialo tal cual.
- Termina con un reporte de menos de 12 líneas: archivos, decisiones y dudas.
