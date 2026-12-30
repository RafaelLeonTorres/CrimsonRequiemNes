; El final. Se entra con open_screen y SCR_ENDING, con la pantalla ya apagada, al caer el jefe de la última etapa.
ending_enter:
    lda #SCR_VICTORY      ; mientras no exista, la victoria de siempre
    jmp open_screen
