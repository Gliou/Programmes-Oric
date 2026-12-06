; bonjour.s - exemple 6502 (assembleur xa) pour Sublime Text + Oricutron
; Créé le 2026-12-06 by GliouCNR©70
;
; Cmd+B - assemble (xa), fait la cassette bonjour.tap qui se charge et se
; lance à l'adresse du « * = » ci-dessous, et la lance dans Oricutron.
; Variante « Déboguer » - Oricutron s'ouvre dans son débogueur, avec les
; étiquettes de ce fichier (debut, boucle, texte...).
; Attention - xa refuse le caractère deux-points dans les commentaires.

ECRAN   = $BB80          ; écran texte, 40 colonnes x 28 lignes
TOUCHE  = $02DF          ; dernière touche lue par la ROM (bit 7 = nouvelle)
PING    = $FA9F          ; routine PING de la ROM Atmos

        * = $0800

debut   ldx #0
boucle  lda texte,x      ; copie le texte en ligne 12 de l'écran
        beq fini
        sta ECRAN+40*12+4,x
        inx
        bne boucle
fini    jsr PING
        lda #0
        sta TOUCHE
attend  lda TOUCHE       ; attend une touche
        bpl attend
        lda #0
        sta TOUCHE
        rts              ; retour au BASIC

texte   .byt 1, "BONJOUR EN ASSEMBLEUR 6502 !", 7, 0
