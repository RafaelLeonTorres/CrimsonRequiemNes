; La Centinela de Ámbar: no anda, se deshace en chispas y cae como un rayo en otra varilla. Rayo por columnas (se cambia de
; columna), disparo de cañón (se agacha), suelo cargado (se salta) y, furiosa, la centella que rebota.
HIT_X     = 4                     ; de pie
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48

B_IDLE   = 2
B_SKY    = 3
B_STRIKE = 4
B_AIM    = 5
B_SHOT   = 6
B_HUM    = 7
B_FLOOR  = 8
B_GAP    = 9
B_ORB    = 10
B_FADE   = 11
B_GLINT  = 12

SKY_TIME    = 36
STRIKE_TIME = 12
AIM_TIME    = 24
SHOT_TIME   = 24
HUM_TIME    = 48
FLOOR_TIME  = 24
GAP_TIME    = 22
ORB_TIME    = 30
STAND_TIME  = 24                  ; de pie tras aparecer: cuando se le pega
FADE_TIME   = 16
GLINT_TIME  = 24
RAY_TIME    = 12                  ; lo que dura el rayo con el que aparece
ORB_LIFE    = 240
ORB_SPEED   = $0180
ORB_TOP     = BOSS_FLOOR - 80
ORB_LOW     = BOSS_FLOOR - 16
ORB_RIGHT   = 240 - 16
ZAP_DMG     = 3
EB_SHOCK    = EB_OWN
EB_SPARK    = EB_OWN + 1
ROD_FIRST   = 8                   ; boss_x bajo cada varilla: 8, 104 y 200
ROD_STEP    = 96
UNDER       = 20                  ; a menos de esto del centro de la varilla, el rayo la alcanza
HIDDEN      = $10000 - 64         ; fuera de la pantalla: sin caja que dé ni que reciba

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

cols    = level_vars+0            ; 0 caen en las columnas pares, 1 en las impares
again   = level_vars+1            ; falta la segunda descarga
lit     = level_vars+2            ; paletas encendidas: 1 la 0, 2 la 1
amber_i = level_vars+3
rod     = level_vars+4            ; la varilla en la que está, o a la que va
turns   = level_vars+5            ; 0, 1, 2: a la tercera va a la cercana
ray_t   = level_vars+6            ; cuadros que le quedan al rayo de aparición
orb     = level_vars+7            ; hueco de bala de la centella
tries   = level_vars+8

; Ataques por turnos: en calma y en la segunda fase.
pattern:
    .byte B_SKY, B_AIM, B_HUM, B_SKY, B_AIM, B_HUM, B_AIM, B_SKY
    .byte B_ORB, B_SKY, B_AIM, B_HUM, B_ORB, B_AIM, B_SKY, B_HUM
    .byte B_ORB, B_AIM, B_SKY, B_HUM, B_ORB, B_SKY, B_AIM, B_HUM      ; furia con Aria cerca
; por estado, desde B_SKY
durations: .byte SKY_TIME, 0, AIM_TIME, 0, HUM_TIME, 0, 0, ORB_TIME
sounds:    .byte SFX_STORM, 0, SFX_CHARGE, 0, SFX_STEAM, 0, 0, SFX_ALERT

bank_start:
    lda #V_THUNDER
    sta boss_elem
    lda #1                  ; entra por la del centro
    sta rod
    jsr to_rod
    jmp hide

bank_tick:
    lda boss_state
    beq @done
    bmi @off
    jsr @step
    jsr ray
    jsr bounce
    jmp set_boxes
@off:
    lda #0                  ; la furia o la caída apagan el suelo
    sta ray_t
    jsr lights
    jmp set_boxes
@step:
    asl a
    tax
    lda steps-1,x
    pha
    lda steps-2,x
    pha
@done:
    rts
steps:
    .word b_intro-1, b_idle-1, b_sky-1, b_strike-1, b_aim-1, b_shot-1, b_hum-1, b_floor-1, b_gap-1
    .word b_orb-1, b_fade-1, b_glint-1

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    bmi @copy
    cmp #B_HUM
    bcc @copy
    cmp #B_GAP+1
    bcs @copy
    ldx #15
@copy:
    ldy #7
@each:
    lda boxes,x
    sta boss_hit,y
    dex
    dey
    bpl @each
    rts
boxes:
    .byte HIT_X, HIT_Y, HIT_W, HIT_H, TOUCH_X, TOUCH_Y, TOUCH_W, TOUCH_H
    .byte 4, 12, 24, 36, 5, 16, 22, 32      ; agachada

; Tras cada ataque se deshace en chispas.
rest:
    lda #0
    jsr lights
    jsr hide
    lda #B_FADE
    sta boss_state
    lda #FADE_TIME
    sta boss_timer
    rts

hide:
    lda #<HIDDEN
    sta boss_y
    lda #>HIDDEN
    sta boss_y+1
    rts

; boss_x = el de la varilla `rod`
to_rod:
    ldx rod
    lda rod_x,x
    sta boss_x
    lda #>MAX_CAM
    sta boss_x+1
    rts
rod_x: .byte ROD_FIRST, ROD_FIRST+ROD_STEP, ROD_FIRST+2*ROD_STEP

b_intro:
    dec boss_timer
    beq @stand
    lda boss_timer
    cmp #RAY_TIME
    bne @done
    jmp arrive
@stand:
    lda #B_IDLE
    sta boss_state
    lda #STAND_TIME
    sta boss_timer
@done:
    rts

; El rayo que la trae: aparece de pie.
arrive:
    lda #STAND
    sta boss_y
    lda #0
    sta boss_y+1
    lda #RAY_TIME
    sta ray_t
    jsr boss_face
    lda #8
    sta shake
    lda #SFX_ZAP
    jmp play_sfx

; Mientras dura, quita a quien está debajo.
ray:
    lda ray_t
    beq @done
    dec ray_t
    ldx rod
    jsr rod_far
    cmp #UNDER
    bcs @done
    jmp zap
@done:
    rts

; X = varilla (se conserva) -> A = distancia de su centro al de Aria
rod_far:
    lda rod_x,x
    clc
    adc #16-PW/2
    sta tmp+2
    lda px
    sec
    sbc tmp+2
    bcs @done
    eor #$FF
    adc #1                ; C=0
@done:
    rts

b_idle:
    jsr boss_face
    dec boss_timer
    bne @done
    jsr boss_turn
    lda boss_attack
    clc
    adc #1
    and #7
    sta boss_attack
    lda pattern,x
    cmp #B_HUM
    beq @busy
    cmp #B_ORB
    bne @set
@busy:                      ; con la centella en la arena, ni otra ni el suelo cargado
    ldy orb
    ldx e_type,y
    cpx #EB_SPARK
    bne @set
    lda #B_SKY
@set:
    sta boss_state
    tax
    lda durations-B_SKY,x
    sta boss_timer
    lda sounds-B_SKY,x
    jsr play_sfx
    lda boss_state
    cmp #B_HUM
    bne @sky
    lda boss_rage
    sta again
    rts
@sky:
    cmp #B_SKY
    beq choose
@done:
    rts

; El rayo cae donde está Aria: la columna de al lado queda libre, porque ella solo ocupa una varilla.
choose:
    jsr aria_col
    and #1
    sta cols
    rts

b_fade:
    dec boss_timer
    bne @done
    lda #B_GLINT
    sta boss_state
    lda #GLINT_TIME
    sta boss_timer
    jsr pick_rod
    lda #SFX_CHARGE
    jmp play_sfx
@done:
    rts

; La más lejana a Aria de las otras dos; una de cada tres veces, la más cercana que no la tenga debajo.
pick_rod:
    ldy #$FF              ; la elegida
    lda #2
    sta tries
@each:
    ldx tries
    cpx rod
    beq @next
    cpy #$FF
    beq @take
    jsr rod_far
    sta tmp
    lda turns
    cmp #2
    beq @near
    lda tmp
    cmp tmp+1
    bcs @take
    bcc @next
@near:
    lda tmp+1             ; la que tengo la tiene debajo: cualquier otra es mejor
    cmp #UNDER
    bcc @take
    lda tmp
    cmp #UNDER
    bcc @next
    cmp tmp+1
    bcs @next
@take:
    jsr rod_far
    sta tmp+1
    ldy tries
@next:
    dec tries
    bpl @each
    sty rod
    inc turns
    lda turns
    cmp #3
    bcc @move
    lda #0
    sta turns
@move:
    jmp to_rod

b_glint:
    dec boss_timer
    bne @done
    lda #B_IDLE
    sta boss_state
    lda #STAND_TIME
    sta boss_timer
    jmp arrive
@done:
    rts

b_orb:
    dec boss_timer
    bne @done
    jsr boss_face
    lda boss_x
    clc
    adc #8
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #ORB_TOP+4
    sta cy
    lda #<ORB_SPEED
    sta tmp
    sta tmp+2
    lda #>ORB_SPEED
    sta tmp+1
    sta tmp+3
    lda boss_dir
    beq @spawn
    lda #<(-ORB_SPEED)
    sta tmp
    lda #>(-ORB_SPEED)
    sta tmp+1
@spawn:
    lda #EB_SPARK
    jsr ebullet_spawn
    bcc @gone
    stx orb
    lda #ORB_LIFE+1       ; el cuadro en que sale ya descuenta uno
    sta e_time,x
    lda #SFX_BOLT
    jsr play_sfx
@gone:
    jmp rest
@done:
    rts

; Rebota en las paredes, en el suelo y a 80 px de altura.
bounce:
    ldx orb
    lda e_type,x
    cmp #EB_SPARK
    bne @done
    lda e_x,x
    ldy e_vxh,x
    bmi @left
    cmp #ORB_RIGHT
    bcc @y
    bcs @flipx
@left:
    cmp #2
    bcs @y
@flipx:
    lda #0
    sec
    sbc e_vxl,x
    sta e_vxl,x
    lda #0
    sbc e_vxh,x
    sta e_vxh,x
@y:
    lda e_y,x
    ldy e_vyh,x
    bmi @up
    cmp #ORB_LOW
    bcc @done
    bcs @flipy
@up:
    cmp #ORB_TOP+2
    bcs @done
@flipy:
    lda #0
    sec
    sbc e_vyl,x
    sta e_vyl,x
    lda #0
    sbc e_vyh,x
    sta e_vyh,x
@done:
    rts

aria_col:
    lda px
    clc
    adc #PW/2
; A = x de la arena -> A = su columna de 48 px
column:
    ldy #$FF
    sec
@next:
    iny
    sbc #48
    bcs @next
    tya
    rts

; A = paletas del suelo encendidas: 1 las columnas pares, 2 las impares. Solo toca la paleta si cambia.
lights:
    cmp lit
    beq @same
    sta lit
    ldx #1                  ; los tres colores de la paleta 0
    lsr a
    jsr @one
    ldx #5                  ; y los de la 1
    lda lit
    lsr a
    lsr a
    jsr @one
    lda #1
    sta pal_dirty
@same:
    rts
@one:
    bcs @on
    ldy #3
@off:
    lda pal_target,x
    sta pal_buf,x
    inx
    dey
    bne @off
    rts
@on:
    ldy #0
@bright:
    lda lit_colors,y
    sta pal_buf,x
    inx
    iny
    cpy #3
    bne @bright
    rts
lit_colors: .byte $08, $28, $38

b_sky:
    lda boss_timer
    and #8
    bne @dark
    ldx cols
    inx
    txa
    bne @set
@dark:
    lda #0
@set:
    jsr lights
    dec boss_timer
    bne @done
    lda #B_STRIKE
    ldx #STRIKE_TIME
    jmp charge_up
@done:
    rts

; A = estado, X = cuadros: cae la descarga
charge_up:
    sta boss_state
    stx boss_timer
    lda #8
    sta shake
    lda #SFX_ZAP
    jmp play_sfx

zap:
    lda #ZAP_DMG
    ldx #V_THUNDER
    jmp player_damage_by

b_strike:
    ldx cols
    inx
    txa
    jsr lights
    jsr aria_col
    and #1
    cmp cols
    bne @safe
    jsr zap
@safe:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_aim:
    dec boss_timer
    bne @done
    lda #B_SHOT
    sta boss_state
    lda #SHOT_TIME
    sta boss_timer
    jsr muzzle
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #143
    sta cy
    lda #0
    sta cy+1
    sta tmp
    sta tmp+2
    sta tmp+3
    lda #>$0400
    ldx boss_dir
    beq @speed
    lda #>(-$0400)
@speed:
    sta tmp+1
    lda #EB_SHOCK
    jsr ebullet_spawn
    lda #SFX_BLAST
    jmp play_sfx
@done:
    rts

; A = x de la boca del cañón
muzzle:
    lda boss_dir
    beq @right
    lda boss_x
    sec
    sbc #8
    bcs @done
    lda #0
@done:
    rts
@right:
    lda boss_x
    clc
    adc #24
    rts

b_shot:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

b_hum:
    lda boss_timer
    and #8
    bne @dark
    lda #3
    bne @set
@dark:
    lda #0
@set:
    jsr lights
    dec boss_timer
    bne @done
    lda #B_FLOOR
    ldx #FLOOR_TIME
    jmp charge_up
@done:
    rts

b_floor:
    lda #3
    jsr lights
    lda grounded
    beq @air
    jsr zap
@air:
    dec boss_timer
    bne @done
    lda again
    beq @rest
    lda #0
    sta again
    lda #B_GAP
    sta boss_state
    lda #GAP_TIME
    sta boss_timer
    rts
@rest:
    jmp rest
@done:
    rts

b_gap:
    lda #0
    jsr lights
    dec boss_timer
    bne @done
    lda #B_FLOOR
    ldx #FLOOR_TIME
    jmp charge_up
@done:
    rts

bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte ZAP_DMG, V_THUNDER, 1, 4, 14, 6, BF_ANIM, MS_shock0
    .byte ZAP_DMG, V_THUNDER, 3, 3, 10, 10, BF_GHOST|BF_STAY|BF_ANIM, MS_orb0

; por estado, desde B_INTRO
poses:
    .byte MS_boss_idle, MS_boss_idle, MS_boss_sky, MS_boss_sky, MS_boss_aim, MS_boss_aim
    .byte MS_boss_hum, MS_boss_hum, MS_boss_hum, MS_boss_sky

bank_draw:
    lda boss_state
    bmi @body
    cmp #B_FADE
    bne @seen
    jmp sparks
@seen:
    cmp #B_GLINT
    beq @away
    lda boss_y+1          ; antes de que caiga el primer rayo no está
    beq @body
@away:
    jmp glint
@body:
    ldy #MS_boss_idle
    ldx boss_state
    bmi @draw
    beq @draw
    ldy poses-1,x
@draw:
    jsr paint
    lda ray_t
    beq @attack
    lda boss_x
    clc
    adc #12
    ldx #32
    ldy #MS_boss_ray
    jsr at
@attack:
    lda boss_state
    cmp #B_ORB
    bne @aim
    lda frame             ; la centella se forma entre sus manos
    and #4
    beq @done
    lda boss_x
    clc
    adc #8
    ldx #STAND-18
    ldy #MS_orb0
    jmp at
@aim:
    cmp #B_AIM
    bne @ray
    lda frame
    and #4
    beq @done
    jsr muzzle
    ldx #140
    ldy #MS_flare0
    jmp at
@ray:
    cmp #B_STRIKE
    bne @floor
    lda cols
    sta amber_i
@column:
    lda amber_i             ; 48 * columna + 20
    asl a
    asl a
    asl a
    asl a
    sta tmp
    asl a
    clc
    adc tmp
    adc #20
    ldx #32
    ldy #MS_boss_ray
    jsr at
    inc amber_i
    inc amber_i
    lda amber_i
    cmp #5
    bcc @column
    rts
@floor:
    cmp #B_FLOOR
    bne @done
    lda #4
    sta amber_i
@spark:
    lda amber_i
    asl a
    asl a
    asl a
    asl a
    sta tmp
    asl a
    clc
    adc tmp
    adc #8
    sta tmp
    lda frame
    and #31
    clc
    adc tmp
    ldx #160
    ldy #MS_glint0
    jsr at
    dec amber_i
    bpl @spark
@done:
    rts

; Seis chispas que se abren desde donde estaba.
sparks:
    lda #5
    sta amber_i
@each:
    lda #FADE_TIME+2
    sec
    sbc boss_timer        ; 2 a 17
    sta tmp
    ldx amber_i
    lda spark_side,x
    beq @middle
    bmi @left
    lda boss_x
    clc
    adc #12
    adc tmp
    jmp @at
@left:
    lda boss_x
    clc
    adc #12
    sec
    sbc tmp
    bcs @at
    lda #0
    beq @at
@middle:
    lda boss_x
    clc
    adc #12
@at:
    ldy spark_y,x
    sty tmp+1
    ldx tmp+1
    ldy #MS_glint0
    jsr at
    dec amber_i
    bpl @each
    rts
spark_side: .byte $FF, 1, $FF, 1, 0, 0
spark_y:    .byte STAND, STAND+8, STAND+28, STAND+22, STAND+4, STAND+32

; La punta de la varilla a la que va, brillando.
glint:
    lda frame
    and #4
    beq @done
    lda boss_x
    clc
    adc #8
    ldx #54
    ldy #MS_flare0
    jmp at
@done:
    rts

; Pinta Y en la x A de la arena, altura X.
at:
    sta cx
    stx cy
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy+1
    tya
    pha
    jsr screen_pos
    pla
    tay
    jmp paint
