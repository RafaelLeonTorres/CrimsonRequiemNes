; The Black Sentinel, de fuego: llamarada (se salta), aliento (se pasa agachada), pisotón y, furioso, la corona.
HIT_X     = 4                     ; de pie
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 5
TOUCH_Y   = 8
TOUCH_W   = 22
TOUCH_H   = 40
TOUCH_DMG = 4
EASE_LIFE = 32            ; en EASY y NORMAL, en vez de 48: con 48 el torpe ganaba 3 de 40
STAND     = BOSS_FLOOR - 48
MAX_X     = MAX_CAM + 240 - 32
LOW_Y     = 14                    ; agachado o golpeando el suelo mide 34

B_IDLE    = 2
B_RAISE   = 3         ; los dos brazos en alto
B_PILLARS = 4         ; y la fila de columnas
B_INHALE  = 5
B_BLOW    = 6
B_CROUCH  = 7
B_LEAP    = 8
B_LAND    = 9
B_WARN    = 10        ; la corona: aviso, giro y lanzamiento
B_SPIN    = 11
B_THROW   = 12

KEEP      = 56        ; no se le acerca más, entre centros
RING      = 4
THROW_GAP = 24

EB_PILLAR = EB_OWN
EB_PUFF   = EB_OWN + 1
EB_EMBER  = EB_OWN + 2
EB_RING   = EB_OWN + 3        ; girando no se gasta; lanzada, sí
EB_THROWN = EB_OWN + 4

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

pil_right = level_vars+0      ; 1 = esa fila sigue; y la x de su última columna
pil_left  = level_vars+1
pil_rx    = level_vars+2
pil_lx    = level_vars+3
angle     = level_vars+4      ; de la corona, 0 a 31
walking   = level_vars+5
walk_sub  = level_vars+6
ring_i    = level_vars+7      ; hueco de bala de cada llama, 4 bytes
ring_n    = level_vars+11     ; cuántas se han lanzado
ring_k    = level_vars+12

; Ataques por turnos, en calma y furioso: la primera vuelta enseña cada uno.
pattern:
    .byte B_RAISE, B_INHALE, B_CROUCH, B_INHALE, B_RAISE, B_CROUCH, B_INHALE, B_RAISE
    .byte B_WARN, B_RAISE, B_INHALE, B_CROUCH, B_RAISE, B_WARN, B_INHALE, B_CROUCH
    .byte B_WARN, B_CROUCH, B_RAISE, B_INHALE, B_WARN, B_RAISE, B_CROUCH, B_INHALE      ; furia con Aria cerca

bank_start:
    lda dif
    cmp #2                ; HARD
    beq @life
    lda #EASE_LIFE
    jsr boss_life
@life:
    lda #$04              ; violeta: sobre el cielo rojo, el jefe al rojo no se ve
    sta boss_tint
    lda #V_FIRE
    sta boss_elem
    lda #$07                ; el horno: contra el negro, su contorno no se vería
    jsr boss_sky
    ldx #5
@colors:                  ; sp2 para el fuego (y el destello del golpe) y sp3 para él
    lda colors,x
    cpx #3
    bcs @own
    sta pal_target+25,x
    sta pal_buf+25,x
    bcc @next
@own:
    sta pal_target+26,x
    sta pal_buf+26,x
@next:
    dex
    bpl @colors
    lda #<(MAX_X-16)
    sta boss_x
    lda #>(MAX_X-16)
    sta boss_x+1
    lda #<(-48)
    sta boss_y
    lda #>(-48)
    sta boss_y+1
    rts
colors: .byte $16, $27, $37,  $0F, $00, $27

bank_tick:
    lda boss_state
    beq @done
    lda boss_rage         ; el hollín se pone al rojo vivo
    beq @cold
    lda #$17
    cmp pal_target+30
    beq @cold
    sta pal_target+30
    sta pal_buf+30
    lda #1
    sta pal_dirty
@cold:
    lda boss_state
    bpl @live
    jsr boss_gravity
    jmp set_boxes
@live:
    lda boss_state
    jsr @step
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
    .word b_intro-1, b_idle-1, b_raise-1, b_pillars-1, b_inhale-1, b_blow-1
    .word b_crouch-1, b_leap-1, b_land-1, b_warn-1, b_spin-1, b_throw-1

; Las dos cajas según la postura.
set_boxes:
    ldx #7
    lda boss_state
    cmp #B_PILLARS
    beq @low
    cmp #B_CROUCH
    beq @low
    cmp #B_LAND
    bne @copy
@low:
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
    .byte HIT_X, LOW_Y, HIT_W, 48-LOW_Y, TOUCH_X, LOW_Y+2, TOUCH_W, 46-LOW_Y

rest:
    lda #B_IDLE
    sta boss_state
    lda boss_rage
    beq @calm
    lda #24               ; furioso: menos pausa
    bne @set
@calm:
    lda #48
@set:
    sta boss_timer
    rts

b_intro:
    jsr boss_gravity
    bcc @done
    lda boss_timer
    cmp #90
    bne @wait
    lda #20
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
@wait:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

; Anda hacia Aria hasta KEEP px entre centros.
b_idle:
    jsr boss_face
    lda #0
    sta walking
    lda boss_x
    clc
    adc #16-PW/2
    sec
    sbc px
    bcs @apart
    eor #$FF
    adc #1                ; C=0
@apart:
    cmp #KEEP+1
    bcc @wait
    inc walking
    lda walk_sub
    clc
    adc #$80
    sta walk_sub
    bcc @wait
    lda boss_dir          ; nunca llega al borde: se para antes, y la x no cambia de página
    beq @right
    dec boss_x
    jmp @wait
@right:
    inc boss_x
@wait:
    dec boss_timer
    bne @done
    jsr boss_turn
    lda boss_attack
    clc
    adc #1
    and #7
    sta boss_attack
    lda pattern,x
    sta boss_state
    ldy #36
    cmp #B_RAISE
    beq @set
    ldy #30
@set:
    sty boss_timer
    ldx #SFX_ALERT
    cmp #B_CROUCH         ; salta hacia Aria
    bne @sound
    ldx #SFX_ALERT_CHARGE
@sound:
    txa
    jmp play_sfx
@done:
    rts

; Las dos filas salen del centro; la primera columna, 24 px más allá.
b_raise:
    dec boss_timer
    bne @done
    lda boss_x
    clc
    adc #16-8
    sta pil_rx
    sta pil_lx
    ldx #1
    stx pil_right
    stx pil_left
    lda boss_rage         ; furioso, a los dos lados
    bne @both
    lda boss_dir
    beq @toright
    dec pil_right
    beq @both
@toright:
    dec pil_left
@both:
    lda #B_PILLARS
    sta boss_state
    lda #16
    sta shake
    lda #SFX_SLAM
    jsr play_sfx
    jmp columns
@done:
    rts

b_pillars:
    dec boss_timer
    bne @done
    lda pil_right
    ora pil_left
    bne columns
    jmp rest
@done:
    rts

columns:
    lda pil_right
    beq @left
    lda pil_rx
    clc
    adc #24
    bcs @endr
    cmp #241
    bcs @endr
    sta pil_rx
    jsr pillar
    jmp @left
@endr:
    lda #0
    sta pil_right
@left:
    lda pil_left
    beq @done
    lda pil_lx
    sec
    sbc #24
    bcc @endl
    sta pil_lx
    jsr pillar
    jmp @done
@endl:
    lda #0
    sta pil_left
@done:
    lda #8
    sta boss_timer
    rts

; A = x de la columna en la arena
pillar:
    sta cx
    lda #BOSS_FLOOR-32
    sta cy
    lda #EB_PILLAR
    jsr still
    bcc @done
    lda #12+1             ; el cuadro en que sale ya cuenta
    sta e_time,x
    lda #SFX_FLAME
    jmp play_sfx
@done:
    rts

; Una bala quieta en (cx, cy), con cx en la arena. C=1 y X = su hueco.
still:
    ldx #0
    stx tmp
    stx tmp+1
    stx tmp+2
    stx tmp+3
    ldx #>MAX_CAM
    stx cx+1
    jmp ebullet_spawn

b_inhale:
    dec boss_timer
    bne @done
    lda #B_BLOW
    sta boss_state
    lda #36
    sta boss_timer
    jmp puff
@done:
    rts

; Tres bocanadas, a la altura del pecho.
b_blow:
    dec boss_timer
    bne @more
    jmp rest
@more:
    lda boss_timer
    cmp #24
    beq puff
    cmp #12
    beq puff
    rts

puff:
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    lda boss_dir
    beq @right
    lda #$80              ; vx = -2,5
    sta tmp
    lda #>(-$0280)
    sta tmp+1
    lda boss_x
    sec
    sbc #8
    bcs @spawn
    lda #0
    beq @spawn
@right:
    lda #$80
    sta tmp
    lda #>$0280
    sta tmp+1
    lda boss_x
    clc
    adc #24
@spawn:
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #BOSS_FLOOR-32
    sta cy
    lda #EB_PUFF
    jsr ebullet_spawn
    lda #SFX_FLAME
    jmp play_sfx

; Salta hacia donde está Aria.
b_crouch:
    dec boss_timer
    bne @done
    jsr boss_face
    lda #B_LEAP
    sta boss_state
    lda #<(-$0500)
    sta boss_vy
    lda #>(-$0500)
    sta boss_vy+1
    lda #0
    sta boss_xsub
    lda px                ; A = distancia entre su centro y el de Aria, 128 como mucho
    sec
    sbc boss_x
    sec
    sbc #16-PW/2
    ldx boss_dir
    beq @range
    eor #$FF
    clc
    adc #1
@range:
    cmp #128
    bcc @speed
    lda #128              ; también si ya la ha pasado: la diferencia sale negativa
@speed:                   ; vx = distancia * 6 / 256: cae donde estaba Aria
    sta tmp
    lda #0
    sta tmp+1
    asl tmp
    rol tmp+1
    lda tmp
    ldx tmp+1
    asl a
    rol tmp+1
    clc
    adc tmp
    sta boss_vx
    txa
    adc tmp+1
    sta boss_vx+1
    lda boss_dir
    beq @done
    lda #0
    sec
    sbc boss_vx
    sta boss_vx
    lda #0
    sbc boss_vx+1
    sta boss_vx+1
@done:
    rts

b_leap:
    ldx #0
    lda boss_vx+1
    bpl @move
    dex
@move:
    lda boss_xsub
    clc
    adc boss_vx
    sta boss_xsub
    lda boss_x
    adc boss_vx+1
    sta boss_x
    txa
    adc boss_x+1
    sta boss_x+1
    lda boss_x
    cmp #<BOSS_MIN_X
    lda boss_x+1
    sbc #>BOSS_MIN_X
    bcs @max
    lda #<BOSS_MIN_X
    sta boss_x
    lda #>BOSS_MIN_X
    sta boss_x+1
@max:
    lda boss_x
    cmp #<MAX_X
    lda boss_x+1
    sbc #>MAX_X
    bcc @fall
    lda #<MAX_X
    sta boss_x
    lda #>MAX_X
    sta boss_x+1
@fall:
    jsr boss_gravity
    bcc @done
    lda #12
    sta shake
    lda #B_LAND
    sta boss_state
    lda #24
    sta boss_timer
    lda #SFX_SLAM
    jsr play_sfx
    lda boss_x            ; una brasa a cada lado
    sec
    sbc #16
    bcc @right
    jsr ember
@right:
    lda boss_x
    clc
    adc #32
    cmp #241
    bcc ember
@done:
    rts

ember:
    sta cx
    lda #BOSS_FLOOR-16
    sta cy
    lda #EB_EMBER
    jsr still
    bcc @done
    lda #90+1
    sta e_time,x
@done:
    rts

b_land:
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts

; Las cuatro llamas aparecen repartidas por el círculo.
b_warn:
    dec boss_timer
    bne @done
    lda #B_SPIN
    sta boss_state
    lda #72
    sta boss_timer
    lda #0
    sta angle
    sta ring_n
    ldx #RING-1
    stx ring_k
@each:
    lda #0
    sta cx
    sta cy
    lda #EB_RING
    jsr still
    txa
    bcs @got
    lda #$FF              ; sin hueco: esa llama no sale
@got:
    ldx ring_k
    sta ring_i,x
    dec ring_k
    bpl @each
    lda #SFX_WHIRL
    jsr play_sfx
    jmp orbit
@done:
    rts

b_spin:
    jsr turn
    dec boss_timer
    bne @done
    lda #B_THROW
    sta boss_state
    lda #RING*THROW_GAP
    sta boss_timer
@done:
    rts

; Una cada THROW_GAP cuadros, la primera nada más empezar; las demás siguen girando.
b_throw:
    lda boss_timer
    ldx #0
@which:
    cmp fire_at,x
    beq @throw
    inx
    cpx #RING
    bne @which
    beq @spin
@throw:
    jsr release
@spin:
    jsr turn
    dec boss_timer
    bne @done
    jmp rest
@done:
    rts
fire_at: .byte 4*THROW_GAP, 3*THROW_GAP, 2*THROW_GAP, THROW_GAP

turn:
    lda boss_timer
    lsr a
    bcs orbit
    inc angle

; Pone cada llama sin lanzar a 32 px del centro del jefe, sin salirse de la arena.
orbit:
    ldx #RING-1
@each:
    cpx ring_n
    bcc @next             ; ya lanzada
    ldy ring_i,x
    bmi @next
    txa
    asl a
    asl a
    asl a
    clc
    adc angle
    and #31
    stx ring_k
    tax
    lda circle,x
    sta tmp
    txa
    clc
    adc #24               ; el coseno: un cuarto de vuelta antes
    and #31
    tax
    lda boss_x
    clc
    adc #16-4
    sta tmp+1
    lda circle,x
    bmi @minus
    clc
    adc tmp+1
    bcs @high
    cmp #249
    bcc @x
@high:
    lda #248
    bne @x
@minus:
    clc
    adc tmp+1
    bcs @x
    lda #0
@x:
    sta e_x,y
    lda boss_y
    clc
    adc #24-8
    clc
    adc tmp
    sta e_y,y
    ldx ring_k
@next:
    dex
    bpl @each
    rts
circle:                   ; 32 * sen, una vuelta en 32 pasos
    .byte 0, 6, 12, 18, 23, 27, 30, 31, 32, 31, 30, 27, 23, 18, 12, 6
    .byte 0, -6, -12, -18, -23, -27, -30, -31, -32, -31, -30, -27, -23, -18, -12, -6

; La siguiente llama sale hacia Aria a 2 px por cuadro.
release:
    ldx ring_n
    inc ring_n
    ldy ring_i,x
    bmi @done
    sty ring_k
    lda e_x,y
    clc
    adc #4
    sta cx
    lda e_xh,y
    adc #0
    sta cx+1
    lda e_y,y
    clc
    adc #8
    sta cy
    lda #0
    sta cy+1
    lda #4
    jsr foe_aim
    ldx ring_k
    lda #EB_THROWN
    sta e_type,x
    lda tmp
    sta e_vxl,x
    lda tmp+1
    sta e_vxh,x
    lda tmp+2
    sta e_vyl,x
    lda tmp+3
    sta e_vyh,x
    lda #SFX_FLAME
    jmp play_sfx
@done:
    rts

bullets:
    .byte 3, V_FIRE, 0, 8, 16, 24, BF_GHOST|BF_STAY|BF_ANIM, MS_pillar0
    .byte 3, V_FIRE, 0, 0, 16, 16, BF_ANIM, MS_fireball0
    .byte 2, V_FIRE, 0, 8, 16, 8, BF_GHOST|BF_STAY|BF_ANIM, MS_ember0
    .byte 3, V_FIRE, 0, 2, 8, 12, BF_GHOST|BF_STAY|BF_ANIM, MS_halo0
    .byte 3, V_FIRE, 0, 2, 8, 12, BF_GHOST|BF_ANIM, MS_halo0

bank_draw:
    ldy #MS_boss_idle
    lda boss_state
    bmi @rage
    tax
    cmp #B_IDLE
    bne @pose
    lda walking
    beq @draw
    lda frame
    and #8
    beq @draw
    ldy #MS_boss_walk
    bne @draw
@pose:
    ldy poses,x
    cpx #B_RAISE
    beq @shake
    cpx #B_INHALE
    beq @shake
    cpx #B_CROUCH
    beq @shake
    cpx #B_WARN
    beq @shake
@draw:
    jmp paint
@rage:
    cmp #B_RAGE
    bne @draw             ; vencido, de pie
    ldy #MS_boss_crown
    lda frame
    and #8
    beq @shake
    ldy #MS_boss_slam
@shake:                   ; tiembla cuando avisa
    lda frame
    and #2
    beq @draw
    inc spr_x
    bne @draw
    inc spr_x+1
    jmp @draw
poses:
    .byte MS_boss_idle, MS_boss_idle, MS_boss_idle, MS_boss_raise, MS_boss_slam, MS_boss_breath, MS_boss_breath
    .byte MS_boss_crouch, MS_boss_air, MS_boss_crouch, MS_boss_crown, MS_boss_crown, MS_boss_crown
