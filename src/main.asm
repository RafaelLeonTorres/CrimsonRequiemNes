; CRIMSON REQUIEM: montaje del cartucho (MMC3, PRG_BANKS bancos de 8 KB). Los números están en tools/assets.py:
;   BANK_LEVEL y siguientes: niveles 1 a 10 y las cuatro etapas, en $A000    BANK_MUSIC: música y efectos, en $8000
;   BANK_BOSS y siguientes: sus jefes, en $A000                              BANK_PLAY: voces, bloques, ayudas y menú, en $8000
;   BANK_STORY: pantallas, historia y contraseña, en $A000                   BANK_BOARD: tablero y mapa, en $A000
;   BANK_ROOM: sala de pruebas, en $A000                                     BANK_SCENE: dibujos de las escenas, en $8000
;   BANK_ENGINE: el motor (16 KB), siempre en $C000
.include "../build/gen/constants.asm"
.include "defs.asm"

.bank BANK_ENGINE, $C000, $4000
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
.include "../build/gen/title.asm"     ; la portada en español: en el banco de la historia no le queda sitio

.bank BANK_STORY, $A000
.include "screens.asm"
.include "scene.asm"
.include "story.asm"
.include "song.asm"
.include "../build/gen/story.asm"
.include "../build/gen/screens.asm"

.bank BANK_BOARD, $A000
.include "board.asm"
.include "../build/gen/board.asm"

.bank BANK_ENDING, $A000
.include "ending.asm"

.include "../build/gen/music.asm"
.include "../build/gen/scenes.asm"

.bank BANK_LEVEL+0, $A000
.scope world1
.include "../build/gen/level1.asm"
.include "bank.asm"
.include "world1.asm"
.endscope

.bank BANK_LEVEL+1, $A000
.scope world2
.include "../build/gen/level2.asm"
.include "bank.asm"
.include "world2.asm"
.endscope

.bank BANK_LEVEL+2, $A000
.scope world3
.include "../build/gen/level3.asm"
.include "bank.asm"
.include "world3.asm"
.endscope

.bank BANK_LEVEL+3, $A000
.scope world4
.include "../build/gen/level4.asm"
.include "bank.asm"
.include "world4.asm"
.endscope

.bank BANK_LEVEL+4, $A000
.scope world5
.include "../build/gen/level5.asm"
.include "bank.asm"
.include "world5.asm"
.endscope

.bank BANK_LEVEL+5, $A000
.scope world6
.include "../build/gen/level6.asm"
.include "bank.asm"
.include "world6.asm"
.endscope

.bank BANK_LEVEL+6, $A000
.scope world7
.include "../build/gen/level7.asm"
.include "bank.asm"
.include "world7.asm"
.endscope

.bank BANK_LEVEL+7, $A000
.scope world8
.include "../build/gen/level8.asm"
.include "bank.asm"
.include "world8.asm"
.endscope

.bank BANK_LEVEL+8, $A000
.scope world9
.include "../build/gen/level9.asm"
.include "bank.asm"
.include "world9.asm"
.endscope

.bank BANK_LEVEL+9, $A000
.scope world10
.include "../build/gen/level10.asm"
.include "bank.asm"
.include "world10.asm"
.endscope

.bank BANK_LEVEL+10, $A000
.scope world11
.include "../build/gen/level11.asm"
.include "bank.asm"
.include "world11.asm"
.endscope

.bank BANK_LEVEL+11, $A000
.scope world12
.include "../build/gen/level12.asm"
.include "bank.asm"
.include "world12.asm"
.endscope

.bank BANK_LEVEL+12, $A000
.scope world13
.include "../build/gen/level13.asm"
.include "bank.asm"
.include "world13.asm"
.endscope

.bank BANK_LEVEL+13, $A000
.scope world14
.include "../build/gen/level14.asm"
.include "bank.asm"
.include "world14.asm"
.endscope

.bank BANK_ROOM, $A000
.scope room
.include "../build/gen/level_room.asm"
.include "bank.asm"
.include "room.asm"
.endscope

.bank BANK_BOSS+0, $A000
.scope boss1
.include "../build/gen/boss1.asm"
.include "bank.asm"
.include "boss1.asm"
.endscope

.bank BANK_BOSS+1, $A000
.scope boss2
.include "../build/gen/boss2.asm"
.include "bank.asm"
.include "boss2.asm"
.endscope

.bank BANK_BOSS+2, $A000
.scope boss3
.include "../build/gen/boss3.asm"
.include "bank.asm"
.include "boss3.asm"
.endscope

.bank BANK_BOSS+3, $A000
.scope boss4
.include "../build/gen/boss4.asm"
.include "bank.asm"
.include "boss4.asm"
.endscope

.bank BANK_BOSS+4, $A000
.scope boss5
.include "../build/gen/boss5.asm"
.include "bank.asm"
.include "boss5.asm"
.endscope

.bank BANK_BOSS+5, $A000
.scope boss6
.include "../build/gen/boss6.asm"
.include "bank.asm"
.include "boss6.asm"
.endscope

.bank BANK_BOSS+6, $A000
.scope boss7
.include "../build/gen/boss7.asm"
.include "bank.asm"
.include "boss7.asm"
.endscope

.bank BANK_BOSS+7, $A000
.scope boss8
.include "../build/gen/boss8.asm"
.include "bank.asm"
.include "boss8.asm"
.endscope

.bank BANK_BOSS+8, $A000
.scope boss9
.include "../build/gen/boss9.asm"
.include "bank.asm"
.include "boss9.asm"
.endscope

.bank BANK_BOSS+9, $A000
.scope boss10
.include "../build/gen/boss10.asm"
.include "bank.asm"
.include "boss10.asm"
.endscope

.bank BANK_BOSS+10, $A000
.scope boss11
.include "../build/gen/boss11.asm"
.include "bank.asm"
.include "boss11.asm"
.endscope

.bank BANK_BOSS+11, $A000
.scope boss12
.include "../build/gen/boss12.asm"
.include "bank.asm"
.include "boss12.asm"
.endscope

.bank BANK_BOSS+12, $A000
.scope boss13
.include "../build/gen/boss13.asm"
.include "bank.asm"
.include "boss13.asm"
.endscope

.bank BANK_BOSS+13, $A000
.scope boss14
.include "../build/gen/boss14.asm"
.include "bank.asm"
.include "boss14.asm"
.endscope
