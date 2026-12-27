codigo=0 cortado=false turnos=9 segundos=369 error=false

Listo. Resumen del trabajo en `tests/playtest.py`:

- **`test_movement`**: bloque de velocidades actualizado según lo pedido (andar a los 12 cuadros, carrera a los 30, corte de carrera al soltar un cuadro). Frenada, parada y giro intactos.
- **Ayudas nuevas**: `hold` y `stand_at` copiadas tal cual, justo antes de la sección de casos límite. Ojo: el encargo traía en `stand_at` `pvx = 100`; lo corregí a `pvx = 0` (la línea asigna `(cur, 100, 0, 0)`, que es lo que tiene sentido para dejarla quieta).
- **Tres pruebas nuevas**: `test_crouch` (agacharse, no caminar, giro, disparo a y=166, bala al pecho que solo golpea de pie), `test_slide` (velocidad 0x280, distancia 60–72 px con texto devuelto, salto que cancela, corte por golpe) y `test_slide_tunnel` (bloqueo de pie en x≤347, levantarse al salir entre 480–500, no levantarse ni saltar bajo techo con py=148, giro dentro).
- **Registro en `main()`**: `test_crouch, test_slide, test_slide_tunnel` tras `test_pause`.

Dudas: las líneas de comprobación del pecho y del túnel rozan los 110 caracteres pero quedan por debajo de 120. No he podido compilar ni ejecutar (no puedo en este entorno); el coordinador debe construir la ROM y pasar las pruebas para confirmar los valores esperados (166, 0x280, distancias, py=148).

## stderr
[claude-code:unrecognized_model] {"model":"qwen3.8-flash-next-iq3_xxs","query_source":"sdk"}

