<!-- pensar: 0 -->
# Encargo: dos mundos en el código del nivel

Lee y cambia SOLO `src/level.asm`, `src/play.asm`, `src/player.asm` (solo `player_spawn`, al principio), `src/objects.asm` (solo `spawn_update`) y `src/system.asm` (solo la línea del apartado 5), con Edit. No abras nada más. Otro agente cambia a la vez `src/screens.asm` y `src/boss.asm`.

Ya está hecho: `defs.asm` tiene `world` (0 bosque, 1 catedral), `map_lo`, `map_hi`, `col_ptr`, `col_ptr2` (punteros de 2 bytes), `spawn_first` y `spawn_end`. El generador ya no crea `level_data` ni `pal_level`. Ahora crea, para i = 1 y 2: `map{i}_lo` y `map{i}_hi` (byte bajo y alto del puntero a cada columna: 13 metatiles seguidos), `pal_level{i}`, y `world_spawn` (3 bytes: dónde empieza cada mundo en la lista de objetos, y el final).

## 1. `src/level.asm`
Cambia el comentario de la cabecera (cada mundo es un mapa de punteros a columnas de 13 metatiles) y `mt_at` por:
```
; X = fila (0..12), Y = columna -> A = metatile. No toca X ni Y.
mt_at:
    lda (map_lo),y
    sta lvl_ptr
    lda (map_hi),y
    sta lvl_ptr+1
    sty ov_t+1
    txa
    tay
    lda (lvl_ptr),y
    ldy ov_t+1
    rts
```
`coll_at` no cambia. En `prepare_column`, el cálculo de `col_addr_*` y de `col_attr_*` no cambia; sustituye el bucle `@rows` (desde `ldx #0` / `stx pc_i` hasta su `bne @rows`) por:
```
    ldy pc_col
    lda (map_lo),y
    sta col_ptr
    lda (map_hi),y
    sta col_ptr+1
    ldx #0                ; X = fila de tiles, pc_row = fila de metatiles
    stx pc_row
@rows:
    ldy pc_row
    lda (col_ptr),y
    tay
    lda mt_tl,y
    sta col_buf_l,x
    lda mt_tr,y
    sta col_buf_r,x
    inx
    lda mt_bl,y
    sta col_buf_l,x
    lda mt_br,y
    sta col_buf_r,x
    inx
    inc pc_row
    cpx #26
    bne @rows
```
y todo lo que va desde `lda pc_col` / `and #$FE` / `sta pc_col` hasta el `rts` de `prepare_column` por:
```
    lda pc_col
    and #$FE
    tay                   ; las dos columnas del bloque de 32 px
    lda (map_lo),y
    sta col_ptr
    lda (map_hi),y
    sta col_ptr+1
    iny
    lda (map_lo),y
    sta col_ptr2
    lda (map_hi),y
    sta col_ptr2+1
    ldx #0                ; atributo 0..6
@attr:
    txa
    asl a
    sta pc_row            ; fila superior del bloque
    lda #0
    cpx #6                ; el último bloque solo tiene fila superior
    beq @upper
    ldy pc_row
    iny
    lda (col_ptr2),y      ; inferior derecha
    tay
    lda mt_pal,y
    asl a
    asl a
    sta pc_i
    ldy pc_row
    iny
    lda (col_ptr),y       ; inferior izquierda
    tay
    lda mt_pal,y
    ora pc_i
    asl a
    asl a
@upper:
    sta pc_i
    ldy pc_row
    lda (col_ptr2),y      ; superior derecha
    tay
    lda mt_pal,y
    ora pc_i
    asl a
    asl a
    sta pc_i
    ldy pc_row
    lda (col_ptr),y       ; superior izquierda
    tay
    lda mt_pal,y
    ora pc_i
    sta col_attr,x
    inx
    cpx #7
    bne @attr
    rts
```
Borra `pal_at`: ya no la usa nadie.

## 2. `src/play.asm`
- `new_game`: pone también `world` a 0.
- `level_enter`: `lda #1` / `sta chr_bank` pasa a ser `jsr world_setup`. La paleta sale de `world_pal` y la música de `world_song`, según `world`.
- `reset_actors`: `spawn_cursor` empieza en `spawn_first`, no en 0.
- Rutina y tablas nuevas, después de `level_enter`:
```
; Banco gráfico, mapa y objetos del mundo actual.
world_setup:
    ldx world
    lda world_bank,x
    sta chr_bank
    lda world_spawn,x
    sta spawn_first
    lda world_spawn+1,x
    sta spawn_end
    txa
    asl a
    asl a
    tax
    lda world_map,x
    sta map_lo
    lda world_map+1,x
    sta map_lo+1
    lda world_map+2,x
    sta map_hi
    lda world_map+3,x
    sta map_hi+1
    rts
world_bank: .byte 1, 3
world_song: .byte MUS_LEVEL, MUS_CATHEDRAL
world_map:  .word map1_lo, map1_hi, map2_lo, map2_hi
world_pal:  .word pal_level1, pal_level2
```

## 3. `src/objects.asm`, `spawn_update`
Al avanzar, la lista da la vuelta dentro de su mundo: `cpx spawn_end`, y si llega, `ldx spawn_first`.

## 4. `src/player.asm`, `player_spawn`
Hay 4 puntos por mundo (la salida y 3 balizas): el índice pasa a ser `world` * 4 + `checkpoint`.

## 5. `src/system.asm`
Borra las dos líneas `lda #<level_data` y `sta lvl_ptr`, con su comentario.
