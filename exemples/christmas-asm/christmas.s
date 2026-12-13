; christmas.s - test 6502 (xa) pour Sublime Text + Oricutron + Sedoric 4.11
; Créé le 2026-12-09 by GliouCNR©70
;
; Écrit CHRISTMAS sur 10 lignes, décalé d'un caractère vers la droite à
; chaque ligne, chaque ligne dans une couleur (attribut d'encre 1 à 7 posé
; juste avant le mot). Une touche rend la main à Sedoric.
;
; Ctrl+Option+R (ou Cmd+B) - assemble, met CHRISTMAS.COM sur une disquette
; Sedoric 4.11 et démarre Oricutron dessus.
; Rappel - xa refuse le caractère deux-points dans les commentaires.

ECRAN   = $BB80          ; écran texte, 40 colonnes x 28 lignes
LITCLAV = $EB78          ; ROM Atmos - lit le clavier, bit 7 de A = touche
LIGNE0  = 9              ; ligne du premier CHRISTMAS
COL0    = 10             ; colonne de son attribut de couleur
NLIGNES = 10

        * = $0800

; efface les lignes 1 à 26, colonnes 2 à 39 (les colonnes 0 et 1 gardent
; les attributs de papier et d'encre posés par la ROM)
debut   cli              ; interruptions permises (lecture du clavier par la ROM)
        lda #<(ECRAN+40+2)
        sta efface+1
        lda #>(ECRAN+40+2)
        sta efface+2
        ldx #26
eligne  ldy #37
        lda #32          ; espace
efface  sta $FFFF,y      ; adresse écrite par le programme
        dey
        bpl efface
        clc
        lda efface+1
        adc #40
        sta efface+1
        bcc esuite
        inc efface+2
esuite  dex
        bne eligne

; les 10 lignes - ecrit pointe sur la case de l'attribut de couleur, qui
; avance de 41 cases à chaque ligne (une ligne plus bas, une colonne à droite)
        lda #<(ECRAN+40*LIGNE0+COL0)
        sta ecrit+1
        lda #>(ECRAN+40*LIGNE0+COL0)
        sta ecrit+2
        ldx #0
ligne   lda couleur
        sta texte        ; 1er octet du texte = attribut d'encre
        ldy #0
lettre  lda texte,y
        beq finmot
ecrit   sta $FFFF,y      ; adresse écrite par le programme
        iny
        bne lettre
finmot  clc
        lda ecrit+1
        adc #41
        sta ecrit+1
        bcc csuite
        inc ecrit+2
csuite  inc couleur      ; couleur suivante, de 1 (rouge) à 7 (blanc)
        lda couleur
        cmp #4           ; sans le bleu (4), peu lisible sur fond noir
        bne pasbleu
        inc couleur
        lda couleur
pasbleu cmp #8
        bne lsuite
        lda #1
        sta couleur
lsuite  inx
        cpx #NLIGNES
        bne ligne

; attend une touche (routine de la ROM, comme GET), puis retour à Sedoric
attend  jsr LITCLAV
        bpl attend
        rts

couleur .byt 1
texte   .byt 1, "CHRISTMAS", 0
