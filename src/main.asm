; CRIMSON REQUIEM: montaje del cartucho (MMC3, 32 bancos de 8 KB).
;   0-9   niveles 1 a 10, en $A000        20-22 música y efectos, en $8000
;   10-19 jefes, en $A000                 23    voces, bloques, ayudas de los enemigos y menú, en $8000
;   26    sala de pruebas, en $A000       24    pantallas, historia y contraseña, en $A000
;   30-31 el motor, siempre en $C000      25, 27-29 los dibujos de las escenas, en $8000
.include "../build/gen/constants.asm"
.include "defs.asm"

.bank 30, $C000, $4000
.include "system.asm"
.include "play.asm"
.include "level.asm"
.include "player.asm"
.include "shots.asm"
.include "objects.asm"
.include "boss.asm"
.include "sprites.asm"
.include "hud.asm"
.include "audio.asm"
.include "../build/gen/common.asm"
engine_end:

; El último banco es el único que el MMC3 garantiza al encender: desde aquí se colocan los demás.
.org $FFD8
boot:
    sei
    ldx #0
    stx IRQ_OFF
    stx MMC_MIRROR        ; espejado vertical
    lda #6                ; de paso, modo de programa y de gráficos 0
    sta MMC_SEL
    lda #BANK_PLAY
    sta MMC_DATA
    lda #$80
    sta MMC_WRAM
    jmp reset
.org $FFFA
    .word nmi, boot, irq

.bank BANK_PLAY, $8000
.include "voices.asm"
.include "blocks.asm"
.include "foelib.asm"
.include "menu.asm"

.bank BANK_STORY, $A000
.include "screens.asm"
.include "scene.asm"
.include "story.asm"
.include "song.asm"
.include "../build/gen/story.asm"
.include "../build/gen/screens.asm"

.include "../build/gen/music.asm"
.include "../build/gen/scenes.asm"

.bank 0, $A000
.scope world1
.include "../build/gen/level1.asm"
.include "bank.asm"
.include "world1.asm"
.endscope

.bank 1, $A000
.scope world2
.include "../build/gen/level2.asm"
.include "bank.asm"
.include "world2.asm"
.endscope

.bank 2, $A000
.scope world3
.include "../build/gen/level3.asm"
.include "bank.asm"
.include "world3.asm"
.endscope

.bank 3, $A000
.scope world4
.include "../build/gen/level4.asm"
.include "bank.asm"
.include "world4.asm"
.endscope

.bank 4, $A000
.scope world5
.include "../build/gen/level5.asm"
.include "bank.asm"
.include "world5.asm"
.endscope

.bank 5, $A000
.scope world6
.include "../build/gen/level6.asm"
.include "bank.asm"
.include "world6.asm"
.endscope

.bank 6, $A000
.scope world7
.include "../build/gen/level7.asm"
.include "bank.asm"
.include "world7.asm"
.endscope

.bank BANK_ROOM, $A000
.scope room
.include "../build/gen/level_room.asm"
.include "bank.asm"
.include "room.asm"
.endscope

.bank 10, $A000
.scope boss1
.include "../build/gen/boss1.asm"
.include "bank.asm"
.include "boss1.asm"
.endscope

.bank 12, $A000
.scope boss3
.include "../build/gen/boss3.asm"
.include "bank.asm"
.include "boss3.asm"
.endscope

.bank 13, $A000
.scope boss4
.include "../build/gen/boss4.asm"
.include "bank.asm"
.include "boss4.asm"
.endscope

.bank 14, $A000
.scope boss5
.include "../build/gen/boss5.asm"
.include "bank.asm"
.include "boss5.asm"
.endscope

.bank 15, $A000
.scope boss6
.include "../build/gen/boss6.asm"
.include "bank.asm"
.include "boss6.asm"
.endscope

.bank 16, $A000
.scope boss7
.include "../build/gen/boss7.asm"
.include "bank.asm"
.include "boss7.asm"
.endscope
