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
; (1 à 15) vient de la vélocité par la table vel_vol (tables_notes.py), faite
; sur les vrais niveaux de l'AY - avant, vélocité / 8 rendait muettes les notes
; jouées moins fort dans un accord (modifié le 2026-12-06 by GliouCNR©70).
; La touche ESC de l'Oric coupe le son et rend la main au BASIC ; les autres
; touches sont ignorées (modifié le 2026-12-06 by GliouCNR©70 - avant, une
; touche quelconque, parfois reçue sans le vouloir, arrêtait le programme).
; Le bip des touches de l'Oric est coupé pendant le programme et remis en
; sortant - la ROM le fait sonner sur la puce AY, ce qui coupait les notes,
; vu sur un vrai Oric avec la LOCI - modifié le 2026-12-07 by GliouCNR©70.
;
; Modifié le 2026-12-06 by GliouCNR©70 - nom du clavier. L'Oric envoie la
; demande d'identité MIDI (F0 7E 7F 06 01 F7) au démarrage, puis environ
; toutes les 2 secondes tant que personne n'a répondu. Le clavier répond
; F0 7E dd 06 02 fabricant famille(2) modèle(2) version(4) F7 ; le KeyStep 32
; répond F0 7E 7F 06 02 00 20 6B 02 00 08 00 1C 00 01 01 F7 (Arturia).
; Le nom vient des tables fabricants et modeles ; sinon les codes en hexa.
; (Tables retirées le 2026-12-07 by GliouCNR©70 - le vrai nom vient de la
; LOCI ou d Oricutron, voir plus bas ; sinon les codes en hexa.)
;
; Modifié le 2026-12-06 by GliouCNR©70 - clavier débranché ou changé. La
; demande d'identité part toutes les 2 secondes environ, même quand un clavier
; a répondu. Sans réponse 2 fois de suite - AUCUN CLAVIER et silence ; un
; clavier qui répond (le même ou un autre) est de nouveau affiché.
;
; Modifié le 2026-12-07 by GliouCNR©70 - la barre PITCH va jusqu'à la
; dernière case quand la roue est tout en haut - avant, elle s'arrêtait une
; case avant, la roue allant de -64 à +63 seulement.
;
; Modifié le 2026-12-07 by GliouCNR©70 - branchement vu tout de suite. La LOCI
; met la ligne DSR à 0, bit 6 de $0381, quand un clavier USB-MIDI est relié à
; son ACIA, et à 1 quand il est retiré. Le programme la surveille - clavier
; branché, la demande d'identité part aussitôt et encore 0,5 s après ; clavier
; retiré, AUCUN CLAVIER et silence aussitôt. Oricutron laisse DSR à 0 - seule
; la demande toutes les 2 secondes y sert, comme avant.
;
; Modifié le 2026-12-06 by GliouCNR©70 - la demande d'identité part 2 fois -
; à tous les appareils (7F), et à l'appareil 0. Le Yamaha reface DX ne répond
; pas à 7F ; il répond F0 7E 7F 06 02 43 00 41 53 06 03 00 00 7F F7.
;
; Modifié le 2026-12-06 by GliouCNR©70 - roues Pitch et Mod.
;   En lsb msb   roue Pitch - toutes les notes montent ou descendent, jusqu'à
;                2 demi-tons (seul msb compte - 1/32 de demi-ton par pas) ;
;   Bn 01 v      roue Mod - vibrato, jusqu'à un demi-ton, à 6,25 Hz ;
;   Bn 0A v      pareil - la roue de modulation du KeyStep 32 envoie le contrôleur 10.
; Le timer 2 de la VIA (inutilisé par la ROM) donne un top toutes les 10 ms ;
; à chaque top, le décalage de hauteur (roue Pitch + vibrato) est recalculé.
; S'il a changé, les voix sont refaites une à une entre deux octets MIDI -
; période = période de la note x facteur / 1024 (tables fac_lo, fac_hi).
;
; Modifié le 2026-12-07 by GliouCNR©70 - volume général, réglé avec les
; flèches de l'Oric (droite ou haut = plus fort, gauche ou bas = moins fort),
; barre VOLUME à l'écran. Un vrai Oric n'a pas de bouton de volume. Chaque
; cran retire 1 au volume AY de chaque note (environ 3 dB) ; 15 = plein.
; Modifié le 2026-12-07 by GliouCNR©70 - roues au clavier de l'Oric, pour les
; claviers sans roues (Akai LPK25). E ou D tenue fait monter ou descendre la
; hauteur, qui revient au milieu quand on lâche (comme une roue Pitch) ; R ou F
; tenue fait monter ou descendre la modulation, qui reste où on l'a laissée
; (comme une roue Mod). La ROM range en $0208 la touche tenue (bit 7 = 1),
; $38 si aucune ; codes de la matrice relevés dans la ROM 1.1 (table $FF78).
; E D R F sont à la même place en QWERTY et en AZERTY - d'abord Q A W S, mais
; sur un clavier AZERTY (Mac avec Oricutron) W et Z, Q et A sont échangés
; (modifié le 2026-12-07 by GliouCNR©70).
; Modifié le 2026-12-07 by GliouCNR©70 - touche V de l'Oric - vélocité OUI ou
; NON. Avec NON, toutes les notes jouent au volume 15 - pour l'Akai LPK25, qui
; envoie souvent des vélocités très basses (1 à 30, volume AY 1 à 9) dès qu'on
; joue un peu doucement. OUI au démarrage (nuances du KeyStep, du reface DX).
; Modifié le 2026-12-07 by GliouCNR©70 - vrai nom du clavier. La LOCI
; (firmware MIDI) et Oricutron répondent aussi à la demande d'identité par
; F0 7D 4E 41 4D 45 nom F7 (NAME, puis le nom USB ou macOS du clavier, comme
; Logic l'affiche). Ce nom passe avant les tables, qui restent pour les
; anciens firmwares.
; Attention avec xa - un deux-points est un séparateur, même dans un commentaire.

ACIA    = $0380          ; ACIA de la LOCI (Oricutron - serial_address = $380)
ADATA   = ACIA           ; octet reçu
ASTAT   = ACIA+1         ; état (bit 3 = octet reçu) ; écrire = remise à zéro
ACMD    = ACIA+2         ; commande
ACTL    = ACIA+3         ; contrôle

AY      = $F590          ; WriteToAY de la ROM - A = registre, X = valeur
SCREEN  = $BB80
KEY     = $02DF          ; dernière touche lue par la ROM (bit 7 = nouvelle touche)
TENUE   = $0208          ; touche tenue (bit 7 = 1), $38 = aucune
T_HAUT  = $9E            ; E - roue Pitch vers le haut
T_BAS   = $B9            ; D - roue Pitch vers le bas
T_PLUS  = $91            ; R - roue Mod, plus
T_MOINS = $99            ; F - roue Mod, moins
FLAGS   = $026A          ; bit 0 = curseur affiché, bit 3 = pas de bip des touches
T2L     = $0308          ; VIA - timer 2, octet bas
T2H     = $0309          ; VIA - timer 2, octet haut (l'écrire le relance)
IFR     = $030D          ; VIA - drapeaux (bit 5 = timer 2 arrivé à 0)
TOP     = 10000          ; 10 ms à 1 MHz

#define ROW(r) SCREEN+40*r

        * = $0800

start   lda FLAGS
        sta oldflags
        and #$FE               ; cache le curseur
        ora #$08               ; coupe le bip des touches (comme CTRL-F)
        sta FLAGS
        lda #0
        sta KEY
        sta status
        sta count
        sta horloge
        sta insx
        sta ident
        sta attente
        sta attente+1
        sta manque
        sta nomok
        sta nomusb
        sta bendv
        sta modv
        sta phase
        sta pending
        sta pclav
        lda #80                ; décalage 0
        sta oidx
        lda #15                ; volume général plein
        sta vgen
        lda #1                 ; vélocité OUI
        sta velo
        lda #$FF               ; force le premier affichage des roues
        sta bend_vu
        sta mod_vu
        lda #<TOP              ; premier top dans 10 ms
        sta T2L
        lda #>TOP
        sta T2H
        jsr efface
        jsr textes
        jsr aff_vol
        jsr aff_velo

; --- ACIA - 19200 bauds, 8 bits, horloge interne ; DTR actif, sans interruption
        sta ASTAT              ; remise à zéro (n'importe quelle valeur)
        lda #$1F
        sta ACTL
        lda #$0B
        sta ACMD
        lda ASTAT              ; DSR de départ - bit 6, 0 = clavier relié
        and #$40
        sta dsr

; --- Puce son - les 3 voix en son pur, pas de bruit, tout à zéro --------------
        lda #7
        ldx #$38
        jsr AY
        jsr silence
        jsr demande            ; qui est là ?

; --- Boucle - ESC pour sortir, sinon un octet MIDI -------------------------
boucle  lda KEY
        bpl b_att              ; pas de touche nouvelle
        ldx #0
        stx KEY                ; touche lue - on l'oublie
        and #$7F
        cmp #27                ; ESC
        bne b_fl
        jmp sortie
b_fl    cmp #8                 ; flèches - volume général
        bcc b_att
        cmp #12
        bcs b_v
        jsr fleche
        jmp b_att
b_v     and #$DF               ; V ou v - vélocité OUI ou NON
        cmp #"V"
        bne b_att
        lda velo
        eor #1
        sta velo
        jsr aff_velo
b_att   lda ASTAT              ; DSR a changé ? clavier branché ou retiré
        and #$40
        cmp dsr
        beq b_dem
        sta dsr
        cmp #0
        bne b_ret
        lda #0                 ; branché - on demande tout de suite qui c'est
        sta manque
        sta attente
        lda #$C0               ; et encore dans 0,5 s environ
        sta attente+1
        jsr demande
        jmp b_midi
b_ret   lda #2                 ; retiré - AUCUN CLAVIER tout de suite
        sta manque
        lda #0
        sta ident
        jsr aucun
        jmp b_midi
b_dem
        inc attente            ; toutes les 2 s environ, on redemande
        bne b_midi             ; qui est là
        inc attente+1
        bne b_midi
        jsr qui
b_midi  lda ASTAT
        and #$08
        beq b_top
        lda ADATA
        jsr octet
        jmp boucle
b_top   lda IFR                ; top des 10 ms ?
        and #$20
        beq b_maj
        jsr top
b_maj   lda pending            ; une voix à remettre à la bonne hauteur ?
        beq b_fin
        ldx #2
bm1     lda pending
        and bits,x
        bne bm2
        dex
        bpl bm1
bm2     lda bits,x
        eor #$FF
        and pending
        sta pending
        lda vnote,x
        bmi b_fin
        jsr per_voix
b_fin   jmp boucle

bits    .byt 1, 2, 4

; --- Top des 10 ms - vibrato, décalage de hauteur, affichage des roues -------
top     lda #<TOP              ; relance le timer (efface le drapeau)
        sta T2L
        lda #>TOP
        sta T2H
        jsr roues              ; touches E D R F de l'Oric
        inc phase
        lda phase
        and #15
        sta phase
        lda modv               ; amplitude = roue Mod / 8, x 16 pas
        asl                    ; (modifié le 2026-12-06 by GliouCNR©70 - lsr
        and #$F0               ; ne donnait que l'amplitude 3 sur 15)
        ora phase
        tax
        lda vib,x              ; vibrato signé
        clc
        adc bendv              ; + roue Pitch (signée)
        clc
        adc #80
        cmp oidx
        beq tp1
        sta oidx               ; décalage changé - les 3 voix à refaire
        lda #7
        sta pending
tp1     lda bendv              ; roues - réaffichées si elles ont bougé
        cmp bend_vu
        beq tp2
        sta bend_vu
        jsr aff_pitch
tp2     lda modv
        cmp mod_vu
        beq tp3
        sta mod_vu
        jmp aff_mod
tp3     rts

; --- Roues au clavier de l'Oric - touche tenue en $0208 ---------------------
; La roue Pitch est comptée de 0 à 127 (bendv + 64, milieu 64) le temps du
; calcul - 4 pas par top avec E ou D, retour de 8 pas par top touche lâchée.
roues   lda TENUE
        cmp #T_HAUT
        beq r_haut
        cmp #T_BAS
        beq r_bas
        lda pclav              ; touche lâchée - retour au milieu
        beq r_mod
        lda bendv
        clc
        adc #64
        cmp #64+8+1            ; au-dessus du milieu + 8
        bcs r_desc
        cmp #64-8              ; au-dessous du milieu - 8
        bcc r_mont
        lda #0                 ; tout près - au milieu, fini
        sta pclav
        sta bendv
        jmp r_mod
r_desc  sbc #8                 ; (retenue à 1)
        jmp r_fin
r_mont  adc #8                 ; (retenue à 0)
        jmp r_fin
r_haut  lda #1
        sta pclav
        lda bendv
        clc
        adc #64+4
        cmp #128
        bcc r_fin
        lda #127
        bne r_fin
r_bas   lda #1
        sta pclav
        lda bendv
        clc
        adc #64
        sec
        sbc #4
        bcs r_fin
        lda #0
r_fin   sec
        sbc #64
        sta bendv
r_mod   lda TENUE
        cmp #T_PLUS
        bne r_s
        lda modv               ; R - plus de modulation, 127 au plus
        clc
        adc #2
        bpl r_m
        lda #127
r_m     sta modv
        rts
r_s     cmp #T_MOINS
        bne r_rien
        lda modv               ; F - moins de modulation, 0 au moins
        sec
        sbc #2
        bcs r_m
        lda #0
        beq r_m
r_rien  rts

; --- Période d'une voix (X), avec le décalage - période x facteur / 1024 ----
per_voix stx voix_p
        ldy vnote,x
        lda per_lo,y
        sta ma
        lda per_hi,y
        sta ma+1
        ldy oidx
        lda fac_lo,y
        sta mb
        lda fac_hi,y
        sta mb+1
        lda #0
        sta r2
        sta r3
        ldx #16                ; r3 r2 r1 r0 = ma x mb
pm1     lsr mb+1
        ror mb
        bcc pm2
        lda r2
        clc
        adc ma
        sta r2
        lda r3
        adc ma+1
        sta r3
pm2     ror r3
        ror r2
        ror r1
        ror r0
        dex
        bne pm1
        ldx #2                 ; / 1024 - r2 r1 = (r3 r2 r1) / 4
pm3     lsr r3
        ror r2
        ror r1
        dex
        bne pm3
        lda r2                 ; la période tient sur 12 bits
        cmp #$10
        bcc pm4
        lda #$0F
        sta r2
        lda #$FF
        sta r1
pm4     lda voix_p             ; registres 2 x voix et 2 x voix + 1
        asl
        sta reg
        ldx r1
        jsr AY
        lda reg
        clc
        adc #1
        ldx r2
        jsr AY
        ldx voix_p
        rts

; --- Roues à l'écran ---------------------------------------------------------
aff_pitch ldx #16              ; 17 cases - le repère du milieu en colonne 18
ap1     lda #"-"
        sta ROW(12)+10,x
        dex
        bpl ap1
        lda #"!"
        sta ROW(12)+18
        lda bendv              ; position - roue Pitch / 8 (signée)
        bmi ap_neg
        clc                    ; vers le haut, arrondi au-dessus - +63 donne +8,
        adc #7                 ; la dernière case, comme -64 donne -8
        lsr
        lsr
        lsr
        bpl ap_pos
ap_neg  cmp #$80
        ror
        cmp #$80
        ror
        cmp #$80
        ror
ap_pos  clc
        adc #8
        tax
        lda #"*"
        sta ROW(12)+10,x
        rts

aff_mod lda modv               ; barre - roue Mod / 8 (0 à 15)
        lsr
        lsr
        lsr
        sta n
        ldx #0
am1     lda #" "
        cpx n
        bcs am2
        lda #"="
am2     sta ROW(13)+10,x
        inx
        cpx #15
        bne am1
        rts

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
        cmp #$F7               ; fin d'un SysEx ?
        bne pas_f7
        ldx insx
        beq pas_f7
        pha
        jsr analyse
        pla
pas_f7  ldx #0                 ; un SysEx commence par F0
        cmp #$F0
        bne pas_f0
        inx
pas_f0  stx insx
        ldx #0
        stx sxlen
        sta status             ; octet d'état - garde-le (« running status »)
        lda #0
        sta count
fin     rts

donnee  ldx insx               ; dans un SysEx - on range l'octet
        beq pas_sx
        ldx sxlen
        cpx #40
        bcs fin
        sta sxbuf,x
        inc sxlen
        rts
pas_sx  ldx count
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
        cmp #$E0               ; roue Pitch - msb - 64, signé
        bne pas_e0
        jsr montre
        lda d2
        sec
        sbc #64
        sta bendv
        lda #0                 ; la vraie roue reprend la main
        sta pclav
        rts
pas_e0  cmp #$C0
        bcs pas_note           ; C0, D0, F0 - rien à jouer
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
        lda d1                 ; contrôleur 1 - roue Mod
        cmp #1
        beq mod_ok
        cmp #10                ; contrôleur 10 - roue de modulation du KeyStep 32
        bne pas_mod            ; (modifié le 2026-12-06 by GliouCNR©70)
mod_ok  lda d2
        sta modv
        rts
pas_mod cmp #120               ; contrôleur 120 ou 123 - tout se tait
        beq tout_off
        cmp #123
        bne pas_note           ; (fin est trop loin depuis le 2026-12-07)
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
        lda #15                ; vélocité NON - volume plein
        ldy velo
        beq vel_non
        ldy d2                 ; volume selon la vélocité (table vel_vol,
        lda vel_vol,y          ; modifié le 2026-12-06 by GliouCNR©70)
vel_non sta vvol,x
        jsr per_voix           ; période, avec roue Pitch et vibrato
        ldx voix
        jsr vol_voix           ; volume, avec le volume général
        ldx voix
        jmp affiche

; --- Volume d'une voix (X) - volume de la note moins (15 - volume général) --
vol_voix stx voix_p
        lda vgen
        eor #$0F               ; 15 - vgen
        sta n
        lda vvol,x
        sec
        sbc n
        bcs vv1
        lda #0                 ; trop bas - muet
vv1     tax
        lda voix_p
        clc
        adc #8                 ; registres 8, 9, 10
        jsr AY
        ldx voix_p
        rts

; --- Flèche (A = 8 gauche, 9 droite, 10 bas, 11 haut) - volume général ----
fleche  cmp #9                 ; droite ou haut - plus fort
        beq fl_plus
        cmp #11
        beq fl_plus
        lda vgen               ; gauche ou bas - moins fort
        beq fl_fin
        dec vgen
        jmp fl_maj
fl_plus lda vgen
        cmp #15
        beq fl_fin
        inc vgen
fl_maj  ldx #2                 ; les voix qui jouent changent tout de suite
fl1     jsr vol_voix
        dex
        bpl fl1
        jmp aff_vol
fl_fin  rts

; Barre VOLUME (vgen cases de 15).
aff_vol ldx #0
av1     lda #" "
        cpx vgen
        bcs av2
        lda #"="
av2     sta ROW(18)+10,x
        inx
        cpx #15
        bne av1
        rts

; Vélocité OUI ou NON, en ROW(22).
aff_velo ldx #2
        lda velo
        beq avl1
        ldx #5
avl1    ldy #2
avl2    lda x_ouinon,x
        sta ROW(22)+18,y
        dex
        dey
        bpl avl2
        rts

x_ouinon .asc "NONOUI"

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

; --- Toutes les 2 s - le clavier a-t-il répondu à la demande d'avant ? -------
qui     lda ident
        beq qu1
        lda #0                 ; oui - on compte de nouveau
        sta ident
        sta manque
        beq demande
qu1     lda manque             ; non
        cmp #2
        bcs demande            ; déjà « AUCUN CLAVIER »
        inc manque
        lda manque
        cmp #2
        bne demande
        jsr aucun              ; 2 fois sans réponse - débranché
        jmp demande

; AUCUN CLAVIER affiché, et silence
aucun   lda #0
        sta nomok
        sta nomusb
        jsr silence
        lda #<x_aucun
        sta ec1+1
        lda #>x_aucun
        sta ec1+2
        jmp nom_txt

; --- Demande d'identité - F0 7E 7F 06 01 F7 puis F0 7E 00 06 01 F7 ---------
demande ldy #0
dm1     lda req_id,y
        jsr envoi
        iny
        cpy #12
        bne dm1
        rts

; Envoie A par l'ACIA, dès qu'elle est prête (bit 4 = registre d'envoi vide).
; Sans réponse au bout de ~3 ms (pas de clavier, pas d'ACIA) l'octet est perdu.
envoi   ldx #0
en1     pha
        lda ASTAT
        and #$10
        bne en2
        pla
        dex
        bne en1
        rts
en2     pla
        sta ADATA
        rts

req_id  .byt $F0, $7E, $7F, $06, $01, $F7   ; à tous les appareils
        .byt $F0, $7E, $00, $06, $01, $F7   ; à l'appareil 0 (Yamaha)

; --- Réponse d'identité (sxbuf = les octets après F0, sans F7) ---------------
;   7E dd 06 02 fabricant(1 ou 3 octets) famille(2) modèle(2) version(4)
analyse lda sxbuf
        cmp #$7D               ; nom envoyé par la LOCI ou Oricutron ?
        bne an_id
        lda sxbuf+1            ; 4E 41 4D 45 = NAME (d abord NOM,
        cmp #$4E               ; modifié le 2026-12-09 by GliouCNR©70)
        bne an_non
        lda sxbuf+2
        cmp #$41
        bne an_non
        lda sxbuf+3
        cmp #$4D
        bne an_non
        lda sxbuf+4
        cmp #$45
        bne an_non
        lda sxlen
        cmp #6
        bcc an_non
        lda #1
        sta ident
        sta nomok
        sta nomusb
        jsr nom_eff
        ldx #5                 ; le nom, colonnes 11 à 39
        ldy #11
an_nm   lda sxbuf,x
        sta ROW(4),y
        inx
        iny
        cpx sxlen
        beq an_nf
        cpy #40
        bne an_nm
an_nf   rts
an_id   cmp #$7E               ; réponse d'identité ?
        bne an_non
        lda sxbuf+2
        cmp #$06
        bne an_non
        lda sxbuf+3
        cmp #$02
        beq an_oui
an_non  rts
an_oui
        ldx #4                 ; fabricant sur 1 octet, ou 00 + 2 octets
        lda sxbuf+4
        sta m0
        bne an1
        lda sxbuf+5
        sta m1
        lda sxbuf+6
        sta m2
        ldx #7
        bne an2
an1     lda #0
        sta m1
        sta m2
        ldx #5
an2     ldy #0                 ; famille et modèle (4 octets)
an3     lda sxbuf,x
        sta fam,y
        inx
        iny
        cpy #4
        bne an3
        lda #1
        sta ident
        lda nomusb             ; le vrai nom est déjà affiché ?
        beq an_tb
        rts
an_tb   ; même clavier que celui affiché ? alors rien à réécrire
        lda nomok
        beq an5
        ldx #6
an6     lda m0,x
        cmp ancien,x
        bne an5
        dex
        bpl an6
        rts
an5     ldx #6                 ; retient le clavier affiché
an7     lda m0,x
        sta ancien,x
        dex
        bpl an7
        lda #1
        sta nomok
        jsr nom_eff
        ; les codes en hexa (fabricant, famille, modèle) - plus de tables des
        ; noms depuis le 2026-12-07 by GliouCNR©70, le vrai nom vient de la LOCI
        ldy #11
        ldx #0
an8     stx col
        lda m0,x               ; m0 m1 m2 fam se suivent en mémoire
        jsr hex4
        ldx col
        inx
        cpx #7
        bne an8
an_fin  rts

; Efface la place du nom (ROW(4), colonnes 11 à 39).
nom_eff lda #" "
        ldy #11
an4     sta ROW(4),y
        iny
        cpy #40
        bne an4
        rts

; Efface la place du nom et y écrit le texte dont l'adresse est en ec1+1.
nom_txt jsr nom_eff
        ldy #11

; Écrit en ROW(4)+Y le texte dont l'adresse est en ec1+1 (fini par 0).
ecris   ldx #0
ec1     lda $FFFF,x
        beq ec2
        sta ROW(4),y
        iny
        inx
        bne ec1
ec2     rts

; Écrit A en 2 chiffres hexa en ROW(4)+Y, puis un espace.
hex4    pha
        lsr
        lsr
        lsr
        lsr
        tax
        lda chiffres,x
        sta ROW(4),y
        iny
        pla
        and #$0F
        tax
        lda chiffres,x
        sta ROW(4),y
        iny
        iny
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
        .word ROW(4)+3, x_clavier
        .word ROW(4)+11, x_attente
        .word ROW(6)+0, a_voix
        .word ROW(6)+3, x_voixa
        .word ROW(8)+0, a_voix
        .word ROW(8)+3, x_voixb
        .word ROW(10)+0, a_voix
        .word ROW(10)+3, x_voixc
        .word ROW(12)+0, a_voix
        .word ROW(12)+3, x_pitch
        .word ROW(13)+0, a_voix
        .word ROW(13)+3, x_mod
        .word ROW(15)+0, a_info
        .word ROW(15)+3, x_msg
        .word ROW(18)+0, a_voix
        .word ROW(18)+3, x_volume
        .word ROW(20)+0, a_info
        .word ROW(20)+3, x_sortie
        .word ROW(21)+0, a_info
        .word ROW(21)+3, x_roues
        .word ROW(22)+0, a_info
        .word ROW(22)+3, x_velo
        .word 0, 0

a_titre .byt 16, 3, 0          ; papier noir, encre jaune
a_info  .byt 16, 7, 0          ; papier noir, encre blanche
a_voix  .byt 16, 6, 0          ; papier noir, encre cyan
x_titre .asc "CLAVIER MIDI ORIC - 3 VOIX", 0
x_info1 .asc "ACIA EN $0380 - LOCI OU ORICUTRON", 0
x_clavier .asc "CLAVIER", 0
x_attente .asc "PAS DE REPONSE", 0
x_aucun .asc "AUCUN CLAVIER", 0
x_voixa .asc "VOIX A", 0
x_voixb .asc "VOIX B", 0
x_voixc .asc "VOIX C", 0
x_pitch .asc "PITCH", 0
x_mod   .asc "MOD", 0
x_msg   .asc "DERNIER MESSAGE MIDI", 0
x_volume .asc "VOLUME", 0
x_sortie .asc "FLECHES - VOLUME   ESC - SORTIR", 0
x_roues .asc "E/D - PITCH        R/F - MOD", 0
x_velo  .asc "V - VELOCITE", 0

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
velo    .byt 1                 ; 1 = vélocité OUI (touche V)
vgen    .byt 15                ; volume général, 0 à 15 (flèches)
bendv   .byt 0                 ; roue Pitch, -64 à +63
modv    .byt 0                 ; roue Mod, 0 à 127
phase   .byt 0                 ; pas du vibrato, 0 à 15
oidx    .byt 80                ; décalage de hauteur + 80 (index de fac_lo)
pending .byt 0                 ; voix à remettre à la bonne hauteur (bits 0-2)
bend_vu .byt 0                 ; roues affichées
mod_vu  .byt 0
pclav   .byt 0                 ; 1 = la roue Pitch vient des touches E et D
voix_p  .byt 0
ma      .byt 0, 0              ; multiplication
mb      .byt 0, 0
r0      .byt 0
r1      .byt 0
r2      .byt 0
r3      .byt 0
vnote   .byt $FF, $FF, $FF     ; note de chaque voix ($FF = libre)
vvol    .byt 0, 0, 0           ; volume de chaque voix
vage    .byt 0, 0, 0           ; « heure » du début de la note
insx    .byt 0                 ; 1 = dans un SysEx (après F0)
sxlen   .byt 0                 ; octets du SysEx rangés
sxbuf   .dsb 40, 0             ; le SysEx (sans F0 ni F7), 40 pour le nom
nomusb  .byt 0                 ; 1 = le nom vient de la LOCI ou d Oricutron
ident   .byt 0                 ; 1 = un clavier a répondu à la dernière demande
manque  .byt 0                 ; demandes restées sans réponse (2 au plus)
nomok   .byt 0                 ; 1 = un nom de clavier est affiché
ancien  .byt 0, 0, 0, 0, 0, 0, 0 ; le clavier affiché (m0 m1 m2 fam)
attente .byt 0, 0              ; compteur pour redemander l'identité
dsr     .byt 0                 ; dernier DSR lu - bit 6, 0 = clavier relié
m0      .byt 0                 ; code du fabricant
m1      .byt 0
m2      .byt 0
fam     .byt 0, 0, 0, 0        ; famille et modèle
col     .byt 0

#include "tables_notes.s"
