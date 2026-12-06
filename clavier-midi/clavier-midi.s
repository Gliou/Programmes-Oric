; clavier-midi.s - jouer sur l'Oric Atmos avec un clavier MIDI (Arturia KeyStep
; ou tout clavier USB-MIDI), en assembleur 6502 (xa65).
; Créé le 2026-12-06 by GliouCNR©70
;
;   ./faire.sh            (ou, à la main)
;   python3 tables_notes.py
;   xa -o clavier-midi.bin clavier-midi.s
;   python3 ../outils/oric_tap.py bin clavier-midi.bin clavier-midi.tap 0x0800 CLAVIER
;
; Les octets MIDI arrivent par une ACIA 6551 en $0380 -
;   - sur un vrai Oric - la LOCI, dont le firmware passe le MIDI USB à son
;     ACIA imitée en $0380-$0383 (firmware à modifier, voir README.md) ;
;   - dans Oricutron - serial = 'midi' et serial_address = $380 (CoreMIDI).
; L'ACIA dit en $0381 (bit 3) qu'un octet est arrivé, on le lit en $0380.
;
; Messages compris (tous les canaux MIDI) -
;   9n note vélocité  note jouée (vélocité 0 = note relâchée)
;   8n note vélocité  note relâchée
;   Bn 120 ou 123     tout se tait (All Sound Off, All Notes Off)
; Les autres messages (horloge F8 du KeyStep, molettes...) sont ignorés.
;
; 3 voix - les 3 canaux A, B, C de la puce AY-3-8912. Une note nouvelle prend
; une voix libre, sinon celle qui joue depuis le plus longtemps. Le volume
; (0 à 15) vient de la vélocité divisée par 8.
; Une touche du clavier de l'Oric coupe le son et rend la main au BASIC.
; Attention avec xa - un deux-points est un séparateur, même dans un commentaire.

ACIA    = $0380          ; ACIA de la LOCI (Oricutron - serial_address = $380)
ADATA   = ACIA           ; octet reçu
ASTAT   = ACIA+1         ; état (bit 3 = octet reçu) ; écrire = remise à zéro
ACMD    = ACIA+2         ; commande
ACTL    = ACIA+3         ; contrôle

AY      = $F590          ; WriteToAY de la ROM - A = registre, X = valeur
SCREEN  = $BB80
KEY     = $02DF          ; dernière touche lue par la ROM (bit 7 = nouvelle touche)
FLAGS   = $026A          ; bit 0 = curseur affiché

#define ROW(r) SCREEN+40*r

        * = $0800

start   lda FLAGS
        sta oldflags
        and #$FE               ; cache le curseur
        sta FLAGS
        lda #0
        sta KEY
        sta status
        sta count
        sta horloge
        jsr efface
        jsr textes

; --- ACIA - 19200 bauds, 8 bits, horloge interne ; DTR actif, sans interruption
        sta ASTAT              ; remise à zéro (n'importe quelle valeur)
        lda #$1F
        sta ACTL
        lda #$0B
        sta ACMD

; --- Puce son - les 3 voix en son pur, pas de bruit, tout à zéro --------------
        lda #7
        ldx #$38
        jsr AY
        jsr silence

; --- Boucle - une touche de l'Oric pour sortir, sinon un octet MIDI ----------
boucle  lda KEY
        bmi sortie
        lda ASTAT
        and #$08
        beq boucle
        lda ADATA
        jsr octet
        jmp boucle

sortie  jsr silence
        lda #$02               ; DTR coupé, interruptions toujours bloquées
        sta ACMD
        lda #0
        sta KEY
        jsr efface
        lda oldflags
        sta FLAGS
        rts

; --- Un octet MIDI (A) -------------------------------------------------------
octet   cmp #$F8               ; temps réel (horloge, start, stop...) - ignoré
        bcs fin
        cmp #$80
        bcc donnee
        sta status             ; octet d'état - garde-le (« running status »)
        lda #0
        sta count
fin     rts

donnee  ldx count
        sta d1,x
        inx
        stx count
        lda status
        and #$F0
        cmp #$C0               ; programme et pression - 1 seul octet, ignorés
        beq raz
        cmp #$D0
        beq raz
        cpx #2
        bcc fin                ; il manque encore un octet
raz     lda #0
        sta count
        lda status
        and #$F0
        cmp #$C0
        bcs pas_note           ; C0 à F0 - rien à jouer
        jsr montre             ; affiche le message complet
        lda status
        and #$F0
        cmp #$90
        beq note_on
        cmp #$80
        bne pas_off
        jmp note_off
pas_off cmp #$B0
        bne fin
        lda d1                 ; contrôleur 120 ou 123 - tout se tait
        cmp #120
        beq tout_off
        cmp #123
        bne fin
tout_off jmp silence
pas_note rts

; --- Note jouée --------------------------------------------------------------
note_on lda d2
        bne joue
        jmp note_off           ; vélocité 0 = note relâchée
joue    ldx #2                ; la note joue déjà ? on reprend sa voix
cherche lda vnote,x
        cmp d1
        beq voix_ok
        dex
        bpl cherche
        ldx #0                 ; sinon une voix libre, de A à C
libre   lda vnote,x
        bmi voix_ok
        inx
        cpx #3
        bne libre
        ldx #0                 ; sinon la plus ancienne
        lda vage+1
        sec
        sbc vage
        bpl v1                 ; (écart signé - l'horloge tourne sur 8 bits)
        ldx #1
v1      lda vage+2
        sec
        sbc vage,x
        bpl voix_ok
        ldx #2
voix_ok stx voix
        lda d1
        sta vnote,x
        inc horloge
        lda horloge
        sta vage,x
        lda d2                 ; volume = vélocité / 8, au moins 1
        lsr
        lsr
        lsr
        bne vol_ok
        lda #1
vol_ok  sta vvol,x
        txa                    ; période - registres 2 x voix et 2 x voix + 1
        asl
        sta reg
        ldy d1
        ldx per_lo,y
        jsr AY
        ldy d1
        ldx per_hi,y
        lda reg
        clc
        adc #1
        jsr AY
        ldy voix
        ldx vvol,y
        tya
        clc
        adc #8                 ; volume - registres 8, 9, 10
        jsr AY
        ldx voix
        jmp affiche

; --- Note relâchée -----------------------------------------------------------
note_off ldx #2
cherche2 lda vnote,x
        cmp d1
        beq coupe
        dex
        bpl cherche2
        rts                    ; note inconnue (déjà volée par une autre)
coupe   stx voix
        lda #$FF
        sta vnote,x
        lda #0
        sta vvol,x
        txa
        clc
        adc #8
        ldx #0
        jsr AY
        ldx voix
        jmp affiche

; --- Silence - les 3 voix libres et muettes ----------------------------------
silence ldx #2
s1      stx voix
        lda #$FF
        sta vnote,x
        lda #0
        sta vvol,x
        txa
        clc
        adc #8
        ldx #0
        jsr AY
        ldx voix
        jsr affiche
        ldx voix
        dex
        bpl s1
        rts

; --- Affichage d'une voix (X) - nom de la note, octave, barre de volume -------
affiche ldy voff,x             ; Y = décalage de la ligne de la voix
        lda vvol,x
        sta n
        lda vnote,x
        bmi vide
        tax
        lda octave,x
        sta ROW(6)+14,y
        lda nom_idx,x
        tax
        lda noms,x
        sta ROW(6)+10,y
        lda noms+1,x
        sta ROW(6)+11,y
        lda noms+2,x
        sta ROW(6)+12,y
        lda noms+3,x
        sta ROW(6)+13,y
        jmp barre
vide    lda #"-"
        sta ROW(6)+10,y
        sta ROW(6)+11,y
        lda #" "
        sta ROW(6)+12,y
        sta ROW(6)+13,y
        sta ROW(6)+14,y
barre   ldx #0
b1      lda #" "
        cpx n
        bcs b2
        lda #"="
b2      sta ROW(6)+17,y
        iny
        inx
        cpx #15
        bne b1
        rts

; --- Dernier message reçu, en hexadécimal ------------------------------------
montre  lda status
        ldy #0
        jsr hexa
        lda d1
        ldy #3
        jsr hexa
        lda d2
        ldy #6
hexa    pha                    ; A en 2 chiffres hexa en ROW(15)+25+Y
        lsr
        lsr
        lsr
        lsr
        tax
        lda chiffres,x
        sta ROW(15)+25,y
        pla
        and #$0F
        tax
        lda chiffres,x
        sta ROW(15)+26,y
        rts

; --- Écran - tout en espaces -------------------------------------------------
efface  lda #" "
        ldx #0
e1      sta SCREEN,x
        sta SCREEN+$100,x
        sta SCREEN+$200,x
        sta SCREEN+$300,x
        inx
        bne e1
e2      sta SCREEN+$400,x      ; les 96 derniers octets (1120 en tout)
        inx
        cpx #96
        bne e2
        rts

; --- Textes fixes - table (adresse écran, texte terminé par 0) ---------------
textes  ldy #0
t1      lda tab_textes,y
        sta t3+1
        lda tab_textes+1,y
        beq t4                 ; fin de la table
        sta t3+2
        lda tab_textes+2,y
        sta t2+1
        lda tab_textes+3,y
        sta t2+2
        ldx #0
t2      lda $FFFF,x            ; (adresses écrites par le programme)
        beq t5
t3      sta $FFFF,x
        inx
        bne t2
t5      iny
        iny
        iny
        iny
        bne t1
t4      rts

tab_textes
        .word ROW(1)+0, a_titre
        .word ROW(1)+3, x_titre
        .word ROW(3)+0, a_info
        .word ROW(3)+3, x_info1
        .word ROW(4)+3, x_info2
        .word ROW(6)+0, a_voix
        .word ROW(6)+3, x_voixa
        .word ROW(8)+0, a_voix
        .word ROW(8)+3, x_voixb
        .word ROW(10)+0, a_voix
        .word ROW(10)+3, x_voixc
        .word ROW(15)+0, a_info
        .word ROW(15)+3, x_msg
        .word ROW(20)+0, a_info
        .word ROW(20)+3, x_sortie
        .word 0, 0

a_titre .byt 16, 3, 0          ; papier noir, encre jaune
a_info  .byt 16, 7, 0          ; papier noir, encre blanche
a_voix  .byt 16, 6, 0          ; papier noir, encre cyan
x_titre .asc "CLAVIER MIDI ORIC", 0
x_info1 .asc "ACIA EN $0380 - LOCI OU ORICUTRON", 0
x_info2 .asc "JOUE SUR LE KEYSTEP - 3 VOIX", 0
x_voixa .asc "VOIX A", 0
x_voixb .asc "VOIX B", 0
x_voixc .asc "VOIX C", 0
x_msg   .asc "DERNIER MESSAGE MIDI", 0
x_sortie .asc "UNE TOUCHE DE L'ORIC POUR SORTIR", 0

chiffres .asc "0123456789ABCDEF"
voff    .byt 0, 80, 160        ; lignes 6, 8 et 10

oldflags .byt 0
status  .byt 0                 ; dernier octet d'état MIDI
count   .byt 0                 ; octets de données déjà reçus
d1      .byt 0                 ; note (ou contrôleur)
d2      .byt 0                 ; vélocité (ou valeur)
voix    .byt 0
reg     .byt 0
n       .byt 0
horloge .byt 0                 ; compte les notes, pour trouver la plus ancienne
vnote   .byt $FF, $FF, $FF     ; note de chaque voix ($FF = libre)
vvol    .byt 0, 0, 0           ; volume de chaque voix
vage    .byt 0, 0, 0           ; « heure » du début de la note

#include "tables_notes.s"
