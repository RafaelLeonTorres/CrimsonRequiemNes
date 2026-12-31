; El Maestro dirige desde el balcón (pentagrama y esquirla de la batuta) y baja al teclado, donde se le pega. Al caer se
; sienta al órgano y suenan los cinco tubos de The Requiem Engine, uno cada vez: esa es la segunda barra de vida.
HIT_X     = 4                     ; el Maestro, de pie
HIT_Y     = 4
HIT_W     = 24
HIT_H     = 44
TOUCH_X   = 8
TOUCH_Y   = 10
TOUCH_W   = 16
TOUCH_H   = 36
TOUCH_DMG = 4
STAND     = BOSS_FLOOR - 48

B_IDLE      = 2       ; el Maestro espera en el balcón; en la segunda fase, silencio entre dos tubos
B_GLOW      = 3       ; brillan tres líneas
B_NOTES     = 4
B_POINT     = 5
B_SHARD     = 6
B_FADE      = 7       ; se funde y aparece en el teclado
B_APPEAR    = 8
B_DOWN      = 9
B_FADE_UP   = 10      ; y de vuelta al balcón
B_APPEAR_UP = 11
B_SOUND     = 12      ; suena un tubo

HOME_X      = 112     ; en el balcón
HOME_Y      = 64 - 48
LEFT_X      = 40      ; donde baja: a más de 64 px de Aria, según de qué lado esté
RIGHT_X     = 184
REST_TIME   = 48
EASE_REST   = 16      ; cuadros más en EASY y NORMAL
GLOW_TIME   = 30
NOTE_GAP    = 24
NOTE_TAIL   = 40      ; tras la tercera nota no espera a que salgan: encadena
POINT_TIME  = 30
FADE_TIME   = 16
APPEAR_TIME = 24
DOWN_TIME   = 90
STRIKE      = 36      ; abajo lanza otra esquirla cuando le queda esto, avisada 24 cuadros
FIRST_GAP   = 60     ; silencio entre tubos, y con dos o menos vivos
LAST_GAP    = 48
TUBE_TIME   = 240
HARD_TIME   = 180
VIBRATE     = 36      ; lo que vibra antes de cada ataque
NONE        = $FF
PERCH       = 112     ; los pies a esta altura o más arriba: está subida a algo
DIF_EASY    = 1
DIF_HARD    = 2
MOUTH_Y     = 128     ; boss_y en la segunda fase
FLAME_LIFE  = 40      ; 80 px a 2 por cuadro
ICE_TIME10  = 38      ; del techo al suelo
BOLT_TIME   = 12
BUBBLE_LIFE = 200
WIND_TIME   = 90
FALL_PAIR   = 40      ; la pluma baja sale después de la alta
BUBBLE_GAP  = 20

EB_NOTE    = EB_OWN
EB_SHARD   = EB_OWN+1
EB_FLAME10 = EB_OWN+2
EB_ICICLE  = EB_OWN+3
EB_FEATHER = EB_OWN+4
EB_BOLT    = EB_OWN+5
EB_BUBBLE  = EB_OWN+6

; las x de la arena son su byte bajo
.assert (MAX_CAM & $FF) == 0

phase2  = level_vars+0      ; 1 = suenan los tubos
hurry   = level_vars+1      ; falta acelerar la música (se ha vuelto a la arena en la segunda fase)
fill    = level_vars+2      ; falta llenar la barra de los tubos
pat_n   = level_vars+3      ; pentagramas lanzados
pat     = level_vars+4      ; donde empieza el dibujo en `staves`
side    = level_vars+5      ; 1 = las notas entran por la derecha
ncount  = level_vars+6
tube_hp = level_vars+7      ; cinco
tube    = level_vars+12     ; el que suena, o NONE
last    = level_vars+13
shadow  = level_vars+14     ; la barra tal como la dejó el banco: lo que falte es el golpe
since   = level_vars+15     ; cuadros que lleva sonando
second  = level_vars+16     ; cuadro del segundo ataque
length  = level_vars+17     ; y el último
wind_t  = level_vars+18
wind_d  = level_vars+19     ; 1 = empuja a la izquierda
mark    = level_vars+20     ; x de la columna del rayo
ice_x   = level_vars+21     ; tres
vi      = level_vars+24
vj      = level_vars+25
aim_dx  = level_vars+26
aim_dy  = level_vars+27
aim_sx  = level_vars+28
aim_sy  = level_vars+29
aim_n   = level_vars+30
ax      = level_vars+31     ; el centro de Aria en la arena
moved     = level_vars+32     ; ha pulsado moverse o saltar en este turno
idle_n    = level_vars+33     ; turnos seguidos sin hacerlo (aunque la ráfaga la arrastre)

bank_start:
    lda #48
    jsr boss_life
    lda #0
    sta boss_rage_at        ; el motor no lo enfurece: la segunda fase es el órgano
    sta boss_elem
    lda #1
    sta boss_more
    lda #$0F
    jsr boss_sky
    ldx #2
@colors:
    lda maestro_colors,x
    sta pal_target+25,x
    sta pal_buf+25,x
    lda gold_colors,x
    sta pal_target+29,x
    sta pal_buf+29,x
    dex
    bpl @colors
    lda #HOME_X
    sta boss_x
    lda #>MAX_CAM
    sta boss_x+1
    lda #HOME_Y
    sta boss_y
    lda #0
    sta boss_y+1
    lda #NONE
    sta tube
    sta last
    lda boss_part
    beq @done
    jsr organ               ; ya estaba en la segunda: el Maestro sentado y los tubos enteros
    lda #0
    sta boss_more
    sta fill
    lda #1
    sta boss_rage
    sta hurry
    jmp fill_bar
@done:
    rts
maestro_colors: .byte $05, $15, $37
gold_colors:    .byte $16, $27, $30
tube_colors:    .byte $06, $16, $27,  $11, $21, $31,  $0A, $1A, $3A,  $17, $28, $38,  $02, $12, $32
tube_x:         .byte 16, 64, 112, 160, 208

; La segunda barra: cinco tubos de 8 (en EASY, de 6).
organ:
    lda #1
    sta phase2
    sta boss_part
    sta fill
    ldy #8
    lda dif
    cmp #DIF_EASY
    bne @life
    ldy #6
@life:
    tya
    ldx #4
@tube:
    sta tube_hp,x
    dex
    bpl @tube
    lda #NONE
    sta tube
    lda #0
    sta boss_elem
    sta boss_x
    lda #>MAX_CAM
    sta boss_x+1
    lda #MOUTH_Y
    sta boss_y
    lda #0
    sta boss_y+1
    rts

; La barra enseña lo que les queda entre todos, en la misma escala en las tres dificultades: 240 llena.
fill_bar:
    ldx #4
    lda #0
@sum:
    clc
    adc tube_hp,x
    dex
    bpl @sum
    sta tmp
    ldx #6
    ldy dif
    cpy #DIF_EASY
    bne @times
    ldx #8
@times:
    lda #0
@add:
    clc
    adc tmp
    dex
    bne @add
    sta boss_hp
    sta shadow
    lda #15
    sta boss_half
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
    rts

bank_tick:
    lda buttons
    and #BTN_LEFT|BTN_RIGHT|BTN_DOWN|BTN_A
    ora moved
    sta moved
    lda boss_state
    beq @done
    lda hurry
    beq @tempo
    dec mus_tempo
    lda #0
    sta hurry
@tempo:
    lda boss_state
    cmp #B_RAGE
    beq @change
    bcs @falling
    lda phase2
    beq @step
    lda fill                ; recién acabado el cambio: barra llena y el cielo negro de la arena
    beq @hit
    lda boss_state
    cmp #B_INTRO
    beq @hit
    lda #0
    sta fill
    jsr fill_bar
    lda #$0F
    jsr boss_sky
@hit:
    jsr damage
    lda boss_state
    bmi @boxes              ; acaba de caer: ni viento ni paso de estado
    jsr gust
@step:
    jsr step
    jmp set_boxes
@change:
    lda phase2
    bne @filling
    jsr organ
    jsr capsule_drop
@filling:
    lda boss_timer          ; los últimos 16 cuadros la barra se llena
    cmp #17
    bcs @boxes
    lda #16
    sec
    sbc boss_timer
    asl a
    asl a
    asl a
    asl a
    sec
    sbc #16
    clc
    adc boss_timer          ; (16 - t) * 15
    sta boss_hp
    lda #15
    sta boss_half
    lda hud_dirty
    ora #HUD_D_STATUS
    sta hud_dirty
@boxes:
    jmp set_boxes
@falling:
    cmp #B_DYING
    bne @done
    lda #2                  ; temblor largo mientras el órgano se apaga
    sta shake
@done:
    rts

step:
    lda boss_state
    asl a
    tax
    lda steps-1,x
    pha
    lda steps-2,x
    pha
    rts
steps:
    .word b_intro-1, b_idle-1, b_glow-1, b_notes-1, b_point-1, b_shard-1, b_fade-1, b_appear-1, b_down-1
    .word b_fade_up-1, b_appear_up-1, b_sound-1

; Las cajas según dónde está. Sin sitio donde darle, además queda invulnerable: el rayo de THUNDER no mira las cajas.
set_boxes:
    ldx #7
    lda phase2
    beq @maestro
    ldx #23
    lda boss_state
    cmp #B_SOUND
    beq @copy
    bne @away
@maestro:
    lda boss_state
    cmp #B_FADE
    beq @away
    cmp #B_APPEAR
    beq @away
    cmp #B_FADE_UP
    beq @away
    cmp #B_APPEAR_UP
    bne @copy
@away:
    lda #7
    sta boss_flash
    ldx #15
@copy:
    ldy #7
@each:
    lda boxes,x
    sta boss_hit,y
    dex
    dey
    bpl @each
    lda #TOUCH_DMG
    cpx #$FF                ; solo las del Maestro a la vista hacen daño
    beq @touch
    lda #0
@touch:
    sta boss_touch
    rts
boxes:
    .byte HIT_X, HIT_Y, HIT_W, HIT_H, TOUCH_X, TOUCH_Y, TOUCH_W, TOUCH_H
    .byte HIT_X, 240, HIT_W, 8, TOUCH_X, 240, TOUCH_W, 8        ; fuera de la pantalla
    .byte 0, 8, 32, 40, 0, 240, 32, 8                           ; la boca del tubo: de pie o agachada

; A = estado, X = cuadros
go:
    sta boss_state
    stx boss_timer
    rts

; -------------------------------------------------------------------- el Maestro
b_intro:
    dec boss_timer
    bne @done
    ldx #REST_TIME
    lda phase2
    beq @rest
    ldx #FIRST_GAP
@rest:
    lda #B_IDLE
    jmp go
@done:
    rts

b_idle:
    jsr boss_face
    dec boss_timer
    bne @done
    lda phase2
    beq @maestro
    jmp sound
@maestro:
    lda boss_attack         ; pentagrama, batuta, batuta, pentagrama...
    and #3
    beq staff
    cmp #3
    beq staff
    lda #SFX_ALERT
    jsr play_sfx
    lda #B_POINT
    ldx #POINT_TIME
    jmp go
@done:
    rts

staff:
    lda pat_n
    asl a
    adc pat_n               ; C=0
    sta pat
    inc pat_n
    lda pat_n
    cmp #6
    bcc @keep
    lda #0
    sta pat_n
@keep:
    lda px                  ; entran por el borde más lejano
    clc
    adc #PW/2
    bmi @left
    lda #1
    bne @side
@left:
    lda #0
@side:
    sta side
    lda #SFX_CHARGE
    jsr play_sfx
    lda #B_GLOW
    ldx #GLOW_TIME
    jmp go

b_glow:
    dec boss_timer
    bne @done
    lda #0
    sta ncount
    jsr note
    lda #B_NOTES
    ldx #NOTE_GAP
    jmp go
@done:
    rts

b_notes:
    dec boss_timer
    bne @done
    lda ncount
    cmp #3
    bcc @next
    jmp after
@next:
    ldx #NOTE_GAP
    cmp #2
    bne @set
    ldx #NOTE_TAIL
@set:
    stx boss_timer
    jmp note
@done:
    rts

; La nota que toca, por su línea.
note:
    lda pat
    clc
    adc ncount
    tax
    lda staves,x
    tax
    lda line_y,x
    sta cy
    inc ncount
    ldx #0
    stx tmp
    stx tmp+2
    stx tmp+3
    lda #2
    ldy side
    beq @spawn
    ldx #240
    lda #<-2
@spawn:
    stx cx
    sta tmp+1
    lda #>MAX_CAM
    sta cx+1
    lda #SFX_BOLT
    jsr play_sfx
    lda #EB_NOTE
    jmp ebullet_spawn
; Los seis dibujos: una línea baja (la 3 se pasa agachada; la 4, saltando) y dos altas, que solo estorban a quien salta.
staves:
    .byte 3, 0, 1,   0, 1, 4,   3, 0, 2,   4, 0, 2,   3, 1, 2,   4, 1, 2
line_y: .byte 72, 96, 120, 144, 160

b_point:
    jsr boss_face
    dec boss_timer
    bne @done
    jsr shard
    lda #B_SHARD
    sta boss_state
@done:
    rts

b_shard:
    lda #EB_SHARD
    jsr flying_one
    bcs @done
    jmp after
@done:
    rts

; A = bala -> C=1 si queda alguna en el aire
flying_one:
    ldx #MAX_BULLET-1
@each:
    cmp e_type,x
    beq @yes
    dex
    bpl @each
    clc
    rts
@yes:
    sec
    rts

; X = lo que descansa en el balcón; en EASY y NORMAL, más.
ease_rest:
    ldx #REST_TIME
    lda dif
    cmp #DIF_HARD
    beq @done
    ldx #REST_TIME+EASE_REST
@done:
    rts

; Acabado un ataque: cada dos, baja.
after:
    inc boss_attack
    lda boss_attack
    lsr a
    bcc @down
    jsr ease_rest
    lda #B_IDLE
    jmp go
@down:
    lda #B_FADE
    ldx #FADE_TIME
    jmp go

b_fade:
    dec boss_timer
    bne @done
    ldx #RIGHT_X
    lda px
    clc
    adc #PW/2
    bpl @far
    ldx #LEFT_X
@far:
    stx boss_x
    lda #STAND
    sta boss_y
    lda #B_APPEAR
    ldx #APPEAR_TIME
    jmp go
@done:
    rts

b_appear:
    dec boss_timer
    bne @done
    lda #B_DOWN
    ldx #DOWN_TIME
    jmp go
@done:
    rts

b_down:
    jsr boss_face
    lda boss_timer
    cmp #STRIKE
    bne @wait
    jsr shard
@wait:
    dec boss_timer
    bne @done
    lda #B_FADE_UP
    ldx #FADE_TIME
    jmp go
@done:
    rts

b_fade_up:
    dec boss_timer
    bne @done
    lda #HOME_X
    sta boss_x
    lda #HOME_Y
    sta boss_y
    lda #B_APPEAR_UP
    ldx #APPEAR_TIME
    jmp go
@done:
    rts

b_appear_up:
    dec boss_timer
    bne @done
    lda #B_IDLE
    ldx #APPEAR_TIME
    jmp go
@done:
    rts

; La esquirla sale de la mano hacia donde está Aria, a 3 px por cuadro.
shard:
    lda #0
    ldx boss_dir
    bne @hand
    lda #24
@hand:
    clc
    adc boss_x
    sta cx
    lda boss_y
    clc
    adc #16
    sta cy
    lda px
    clc
    adc #1                  ; su centro menos medio dibujo
    ldx #0
    sec
    sbc cx
    bcs @dx
    eor #$FF
    adc #1                  ; C=0
    inx
@dx:
    sta aim_dx
    stx aim_sx
    lda py
    clc
    adc #PH/2-8
    ldx #0
    sec
    sbc cy
    bcs @dy
    eor #$FF
    adc #1
    inx
@dy:
    sta aim_dy
    stx aim_sy
    cmp aim_dx              ; la distancia: la mayor y 3/8 de la menor
    bcs @tall
    ldx aim_dx
    jmp @far
@tall:
    tax
    lda aim_dx
@far:
    stx tmp
    lsr a
    lsr a
    lsr a
    sta tmp+1
    asl a
    adc tmp+1               ; C=0
    adc tmp
    bcc @fits
    lda #255
@fits:
    ldx #0                  ; los cuadros que tarda: distancia / 3
@third:
    inx
    sec
    sbc #3
    bcs @third
    stx aim_n
    lda aim_dx
    ldx aim_sx
    jsr speed
    sta tmp
    stx tmp+1
    lda aim_dy
    ldx aim_sy
    jsr speed
    sta tmp+2
    stx tmp+3
    lda #>MAX_CAM
    sta cx+1
    lda #SFX_BLAST
    jsr play_sfx
    lda #EB_SHARD
    jmp ebullet_spawn

; A = distancia, X = 1 si es hacia atrás -> A (baja) y X (alta) = distancia / aim_n en 8.8
speed:
    stx tmp+7
    ldx #0
@whole:
    cmp aim_n
    bcc @part
    sbc aim_n
    inx
    bne @whole
@part:
    ldy #8
@bit:
    asl a
    rol tmp+6
    cmp aim_n
    bcc @less
    sbc aim_n
    inc tmp+6
@less:
    dey
    bne @bit
    lda tmp+6
    ldy tmp+7
    beq @done
    eor #$FF
    clc
    adc #1
    pha
    txa
    eor #$FF
    adc #0
    tax
    pla
@done:
    rts

; -------------------------------------------------------------------- los tubos
; Al acabar el silencio: otro de los vivos, sin repetir seguido.
sound:
    ldx idle_n
    inx
    lda moved
    beq @count
    ldx #0
@count:
    stx idle_n
    lda #0
    sta moved
    jsr random
    and #7
    tax
    inx
    ldy #NONE               ; el que sale si no hay otro
    lda #0
    sta vi
@next:
    iny
    cpy #5
    bcc @in
    ldy #0
@in:
    inc vi
    lda vi
    cmp #48
    bcs @only               ; no queda más que el último
    lda tube_hp,y
    beq @next
    cpy last
    beq @next
    dex
    bne @next
    beq @found
@only:
    ldy last
@found:
    sty tube
    sty last
    lda tube_x,y
    sta boss_x
    tya
    clc
    adc #1
    sta boss_elem           ; V_FIRE a V_WATER, de izquierda a derecha
    lda tube
    asl a
    adc tube                ; C=0
    tax
    ldy #0
@color:
    lda tube_colors,x
    sta pal_target+29,y
    sta pal_buf+29,y
    inx
    iny
    cpy #3
    bne @color
    lda #1
    sta pal_dirty
    ldx #TUBE_TIME
    lda dif
    cmp #DIF_HARD
    bne @length
    ldx #HARD_TIME
@length:
    stx length
    txa
    sec
    sbc #VIBRATE
    lsr a
    clc
    adc #VIBRATE
    sta second
    lda #0
    sta since
    lda #SFX_ALERT
    jsr play_sfx
    lda #B_SOUND
    sta boss_state
    rts

; Vibra 36 cuadros y ataca; otra vez a mitad del turno.
b_sound:
    lda since
    beq @aim
    clc
    adc #VIBRATE
    cmp second
    bne @attack
@aim:
    jsr aim
@attack:
    lda since
    sec
    sbc second
    bcs @second
    lda since
    sec
    sbc #VIBRATE
    bcc @tick
@second:
    jsr attack              ; A = cuadros desde que empezó el ataque
@tick:
    inc since
    lda since
    cmp length
    bne @done
    jmp hush
@done:
    rts

; Calla y deja un silencio: más corto con dos tubos o menos.
hush:
    lda #NONE
    sta tube
    ldx #4
    ldy #0
@count:
    lda tube_hp,x
    beq @dead
    iny
@dead:
    dex
    bpl @count
    ldx #FIRST_GAP
    cpy #3
    bcs @rest
    ldx #LAST_GAP
@rest:
    lda #B_IDLE
    jmp go

; A = x de Aria en la arena, menos medio dibujo de 16
aria_left:
    lda px
    sec
    sbc #3
    bcs @done
    lda #0
@done:
    rts

; Al empezar a vibrar se apunta dónde caerán el rayo y los carámbanos.
aim:
    lda #SFX_CHARGE
    jsr play_sfx
    jsr aria_left
    cmp #240
    bcc @mark
    lda #240
@mark:
    sta mark
    ; tres carámbanos cada 64 px (quedan huecos de 48), uno encima de ella
    cmp #224
    bcc @in
    lda #224
@in:
    sta ice_x
    cmp #64
    bcc @right
    cmp #161
    bcs @left
    sec
    sbc #64
    sta ice_x+1
    adc #127                ; C=1: +128 - 64
    sta ice_x+2
    rts
@right:
    adc #64                 ; C=0
    sta ice_x+1
    adc #64
    sta ice_x+2
    rts
@left:
    sbc #64                 ; C=1
    sta ice_x+1
    sbc #64
    sta ice_x+2
    rts

; A = cuadros desde que empezó el ataque del tubo que suena
attack:
    sta vj
    jsr perch
    lda tube
    beq @fire
    cmp #1
    beq @ice
    cmp #2
    beq @wind
    cmp #3
    bne @water
    jmp @bolt
@water:
    jmp water
@fire:
    lda vj
    bne @done
    lda #2
    jsr @flame
    lda #<-2
@flame:
    sta vi
    lda #160
    jsr from_mouth
    lda vi
    sta tmp+1
    lda #SFX_FLAME
    jsr play_sfx
    lda #EB_FLAME10
    jsr ebullet_spawn
    bcc @done
    lda #FLAME_LIFE+1
    sta e_time,x
@done:
    rts
@ice:
    lda vj
    bne @done
    lda #2
    sta vi
@icicle:
    ldx vi
    lda ice_x,x
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #16
    sta cy
    lda #0
    sta tmp
    sta tmp+1
    sta tmp+2
    lda #4
    sta tmp+3
    lda #EB_ICICLE
    jsr ebullet_spawn
    bcc @next
    lda #ICE_TIME10
    sta e_time,x
@next:
    dec vi
    bpl @icicle
    lda #SFX_DROP
    jmp play_sfx
@wind:
    lda vj
    bne @low
    lda #WIND_TIME
    sta wind_t
    lda px                  ; sopla desde el tubo hacia donde está ella
    clc
    adc #PW/2
    bmi @east
    lda #1
    bne @dir
@east:
    lda #0
@dir:
    sta wind_d
    lda #SFX_WHIRL
    jsr play_sfx
    lda #144
    bne @feather
@low:
    cmp #FALL_PAIR
    bne @done
    lda #160
@feather:
    jsr from_mouth
    lda #2
    ldx wind_d
    beq @speed
    lda #<-2
@speed:
    sta tmp+1
    lda #EB_FEATHER
    jmp ebullet_spawn
@bolt:
    lda vj
    bne @done
    lda mark
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy
    sta tmp
    sta tmp+1
    sta tmp+2
    sta tmp+3
    lda #EB_BOLT
    jsr ebullet_spawn
    bcs @lit
    rts
@lit:
    lda #BOLT_TIME+1
    sta e_time,x
    lda #8
    sta shake
    lda #SFX_ZAP
    jmp play_sfx

; De pie en una punta o en el balcón, ni la llama ni las plumas llegan: con ellas sale del tubo una esquirla hacia ella.
perch:
    lda vj                  ; solo al empezar el ataque
    bne @done
    lda grounded
    beq @done
    lda idle_n              ; dos turnos sin moverse: con cualquier tubo
    cmp #2
    bcs @throw
    lda tube
    and #$FD                ; FIRE (0) y WIND (2)
    bne @done
    lda py
    cmp #PERCH-PH+1
    bcs @done
@throw:
    ldx tube
    lda tube_x,x
    sta boss_x
    lda #1
    sta boss_dir            ; sin el desplazamiento de la mano del Maestro
    jmp shard
@done:
    rts

; Tres burbujas lentas, una tras otra, hacia Aria.
water:
    lda vj
    beq @blow
    cmp #BUBBLE_GAP
    beq @blow
    cmp #BUBBLE_GAP*2
    bne @done
@blow:
    lda #140
    jsr from_mouth
    lda #0
    sta cy+1
    lda #2                  ; 1 px por cuadro
    jsr foe_aim
    lda #SFX_SPLASH
    jsr play_sfx
    lda #EB_BUBBLE
    jsr ebullet_spawn
    bcc @done
    lda #BUBBLE_LIFE
    sta e_time,x
@done:
    rts

; (cx, cy) = el centro de la boca que suena, a la altura A; sin velocidad
from_mouth:
    sta cy
    ldx tube
    lda tube_x,x
    clc
    adc #8
    sta cx
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta tmp
    sta tmp+2
    sta tmp+3
    rts

gust:
    lda wind_t
    beq @done
    dec wind_t
    lda wind_d
    bne @left
    lda push
    clc
    adc #<GUST
    sta push
    lda push+1
    adc #>GUST
    sta push+1
    rts
@left:
    lda push
    sec
    sbc #<GUST
    sta push
    lda push+1
    sbc #>GUST
    sta push+1
@done:
    rts

; Lo que el motor ha quitado de la barra se lo quita al tubo que suena.
damage:
    lda shadow
    sec
    sbc boss_hp
    beq @done
    ldx tube
    bmi @back
    sta tmp
    lda tube_hp,x
    sec
    sbc tmp
    bcs @left
    lda #0
@left:
    sta tube_hp,x
    jsr fill_bar
    ldx tube
    lda tube_hp,x
    bne @done
    lda #16                 ; se raja
    sta shake
    lda #SFX_EXPLODE
    jsr play_sfx
    jsr clear_ebullets
    lda #0
    sta wind_t
    lda boss_hp
    beq @fall
    jmp hush
@fall:
    jmp boss_fall
@back:
    lda shadow
    sta boss_hp
@done:
    rts

; La cápsula del cambio de fase: cae del lado de Aria, fuera del balcón.
capsule_drop:
    ldy #MAX_OBJ-1
@find:
    lda o_type,y
    beq @free
    dey
    bpl @find
    rts
@free:
    lda #OBJ_HEALTH
    sta o_type,y
    lda #$FF
    sta o_spawn,y
    jsr object_new
    ldx #192              ; entre dos tubos: cae hasta el suelo, no sobre una punta
    lda px
    clc
    adc #PW/2
    bmi @put
    ldx #48
@put:
    txa
    sta o_x,y
    lda #>MAX_CAM
    sta o_xh,y
    lda #32
    sta o_y,y
    lda #255
    sta o_timer,y
    rts

; -------------------------------------------------------------------- balas y dibujo
bullets:                  ; daño, elemento, caja, marcas, dibujo
    .byte 4, 0, 2, 2, 12, 12, BF_GHOST, MS_note0
    .byte 4, 0, 2, 4, 4, 8, 0, MS_spike0
    .byte 4, V_FIRE, 2, 6, 12, 10, BF_GHOST|BF_STAY|BF_ANIM, MS_lowfire0
    .byte 4, V_ICE, 2, 2, 4, 14, BF_GHOST, MS_icicle0
    .byte 4, V_WIND, 2, 4, 12, 8, BF_GHOST|BF_FLIP, MS_feather0
    .byte 4, V_THUNDER, 2, 0, 12, 176, BF_GHOST|BF_STAY, MS_ray0
    .byte 4, V_WATER, 2, 2, 12, 12, BF_GHOST|BF_POP, MS_bubble0

bank_draw:
    lda boss_state
    beq @none
    lda phase2
    beq @maestro
    jmp draw_organ
@maestro:
    lda boss_state
    bmi @body
    cmp #B_INTRO
    bne @fading
    lda boss_timer
    cmp #30
    bcc @body
    bcs @glint
@fading:
    cmp #B_FADE
    beq @blink
    cmp #B_FADE_UP
    beq @blink
    cmp #B_APPEAR
    beq @glint
    cmp #B_APPEAR_UP
    beq @glint
    bne @body
@blink:
    lda frame
    and #2
    beq @body
@none:
    rts
@glint:
    lda frame
    and #4
    beq @none
    lda boss_y
    clc
    adc #16
    tax
    lda boss_x
    clc
    adc #12
    ldy #MS_glint0
    jmp at
@body:
    ldy #MS_boss_point
    jsr pointing
    beq @draw
    lda boss_state
    cmp #B_SHARD
    beq @draw
    ldy #MS_boss_idle
    lda mus_beat            ; dirige al compás: la batuta arriba y abajo cada negra
    and #4
    beq @draw
    ldy #MS_boss_beat
@draw:
    lda boss_flash
    cmp #8
    bcc @paint
    and #2
    beq @paint
    lda #3
    sta spr_pal
@paint:
    jsr paint
    lda boss_state
    cmp #B_GLOW
    beq @lines
    jsr pointing
    bne @none
    lda frame               ; a quién señala
    and #4
    beq @none
    lda py
    clc
    adc #6
    tax
    lda px
    clc
    adc #1
    ldy #MS_glint0
    jmp at
; Cuatro destellos por línea, que corren hacia donde irá la nota.
@lines:
    lda #11
    sta vi
@spark:
    lda vi
    lsr a
    lsr a
    clc
    adc pat
    tax
    lda staves,x
    tax
    lda line_y,x
    sta vj
    lda boss_timer
    and #31
    ldx side
    bne @run
    eor #31
@run:
    sta tmp
    lda vi
    and #3
    asl a
    asl a
    asl a
    asl a
    asl a
    asl a
    adc #16                 ; C=0
    adc tmp
    ldx vj
    ldy #MS_glint0
    jsr at
    dec vi
    bpl @spark
    rts

; Z=1 si está señalando: en el balcón o abajo, antes de la segunda esquirla.
pointing:
    lda boss_state
    cmp #B_POINT
    beq @done
    cmp #B_DOWN
    bne @done
    lda boss_timer
    sec
    sbc #STRIKE+1
    cmp #24
    lda #0
    rol a                   ; 0 si cae en los 24 cuadros de aviso
@done:
    rts

draw_organ:
    lda boss_state
    cmp #B_DYING
    bne @alive
    lda #4                  ; se apaga tubo a tubo, de izquierda a derecha
    sta vi
@out:
    ldx vi
    lda boss_timer
    cmp off_at,x
    bcc @dark
    lda frame
    and #4
    lsr a
    lsr a
    eor vi
    and #1
    bne @dark
    lda tube_x,x
    clc
    adc #8
    ldx #136
    ldy #MS_glowsm0
    jsr at
@dark:
    dec vi
    bpl @out
    bmi @seat
@alive:
    cmp #B_INTRO            ; al volver a la arena se encienden uno tras otro
    bne @sound
    lda #90
    sec
    sbc boss_timer
    lsr a
    lsr a
    lsr a
    lsr a
    cmp #5
    bcs @sound
    tax
    lda tube_x,x
    clc
    adc #8
    ldx #136
    ldy #MS_glowsm0
    jsr at
@sound:
    lda boss_state
    cmp #B_SOUND
    bne @broken
    jsr draw_mouth
@broken:
    lda #4
    sta vi
@crack:
    ldx vi
    lda tube_hp,x
    bne @whole
    lda tube_x,x
    clc
    adc #12
    ldx #104
    ldy #MS_crack0
    jsr at
    lda frame
    lsr a
    lsr a
    lsr a
    and #15
    sta tmp
    lda #88
    sec
    sbc tmp
    tax
    ldy vi
    lda tube_x,y
    clc
    adc #12
    ldy #MS_smoke0
    jsr at
@whole:
    dec vi
    bpl @crack
@seat:
    lda #HOME_X
    ldx #HOME_Y
    ldy #MS_boss_seat
    jsr at
    jmp draw_warnings
off_at: .byte 150, 120, 90, 60, 30

; La boca encendida, que tiembla mientras vibra; con el golpe, en los colores del Maestro.
draw_mouth:
    ldy #0
    lda since
    cmp #VIBRATE
    bcc @shake
    lda second
    sec
    sbc since
    bcc @still
    cmp #VIBRATE+1
    bcs @still
@shake:
    ldy #1
    lda frame
    and #2
    beq @still
    ldy #$FF
@still:
    sty tmp
    lda #EB_BUBBLE
    jsr flying_one
    ldx tube
    lda tube_x,x
    php
    bcc @wide
    adc #7                  ; con C=1: +8
@wide:
    clc
    adc tmp
    ldx #140
    sta cx
    stx cy
    lda #>MAX_CAM
    sta cx+1
    lda #0
    sta cy+1
    jsr screen_pos
    lda boss_flash
    cmp #8
    bcc @paint
    and #2
    beq @paint
    lda #2
    sta spr_pal
@paint:
    ldy #MS_glow0
    plp                     ; con burbujas, la luz estrecha: si no, pasan de 8 sprites en la línea
    bcc @lit
    ldy #MS_glowsm0
@lit:
    jmp paint

; Las sombras de los carámbanos, la columna del rayo marcada y el resto del rayo.
draw_warnings:
    lda boss_state
    cmp #B_SOUND
    bne @flying
    lda since
    cmp #VIBRATE
    bcc @warn
    lda second
    sec
    sbc since
    bcc @flying
    cmp #VIBRATE+1
    bcs @flying
@warn:
    lda tube
    cmp #1
    beq @shadows
    cmp #3
    bne @flying
    lda frame
    and #4
    beq @done
    lda mark
    clc
    adc #4
    sta vj
    ldx #32
    ldy #MS_glint0
    jsr at
    lda vj
    ldx #96
    ldy #MS_glint0
    jsr at
    lda vj
    ldx #160
    ldy #MS_glint0
    jmp at
@flying:
    lda #EB_ICICLE
    jsr flying_one
    bcs @shadows
    lda #EB_BOLT
    jsr flying_one
    bcs @column
    rts
@column:
    lda #5
    sta vi
@ray:
    lda vi
    asl a
    asl a
    asl a
    asl a
    asl a
    cmp #160                ; el último tramo se monta sobre el anterior: acaba en el suelo
    bcc @high
    lda #144
@high:
    tax
    lda mark
    ldy #MS_ray0
    jsr at
    dec vi
    bne @ray
@done:
    rts
@shadows:
    lda #2
    sta vi
@shadow:
    ldx vi
    lda ice_x,x
    ldx #162
    ldy #MS_shadow0
    jsr at
    dec vi
    bpl @shadow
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
