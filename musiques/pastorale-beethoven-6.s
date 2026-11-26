; pastorale-beethoven-6.s — Beethoven, Symphonie n° 6 en fa majeur, op. 68
; (« Pastorale »), 1er mouvement « Éveil d'impressions joyeuses en arrivant à
; la campagne » (Allegro ma non troppo) - arrangement à 2 voix pour la puce son
; de l'Oric (AY-3-8912).
; Créé le 2026-11-26 by GliouCNR©70
;
; Utilisée par le SERPENT en BASIC (morceau 0 du moteur ../serpent/son.s) -
; pendant « CHARGEMENT EN COURS », sur l'image titre et sur le Hall of Fame.
;
; Ce qui est joué (~47 s, en boucle) - noire = 44 centièmes de seconde -
;   mesures 1-4   le thème - fa la | si bémol ré do si bémol la | sol (point
;                 d'orgue), puis do fa sol la si bémol la | sol (tenu)
;   puis          l'écho la si bémol ré do, la phrase des violons
;                 « sol la si bémol sol la », la montée « sol la si bémol si
;                 do » répétée (le passage célèbre où Beethoven répète la
;                 même cellule), les arpèges sur le bourdon de fa et le tutti
;                 jusqu'à l'accord de fa, puis un temps de silence.
; Mélodie (canal A) - les premiers violons ; quand ils se taisent, le hautbois,
; la clarinette ou les seconds violons (montés d'une octave s'il le faut).
; Basse (canal C, détachée) - les violoncelles ; le bourdon fa-do en doubles
; croches devient une note tenue par temps (fa, ou do) ; dans le passage où
; violoncelles et altos se taisent (mesures 25-28), do, si bémol, do.
;
; Format des tables (celui du moteur serpent/son.s, adresses sur 16 bits
; depuis le 2026-11-26 - un morceau peut dépasser 255 octets) -
;   pastor - période AY sur 1 octet (1 MHz / 16 / fréquence), durée en
;            centièmes de seconde ; période 1 = silence ; 0 = fin (reprise)
;   pbas6  - période AY sur 2 octets (bas, haut), durée ; 1,0,durée =
;            silence ; 0 = fin (reprise)
; Les deux tables durent 4708 centièmes - elles restent ensemble en boucle.
;
; Les tables sont fabriquées par pastorale_tables.py à partir d'un fichier MIDI
; de la partition (domaine public) - notes relevées puis simplifiées pour 2
; voix ; le point d'orgue de la mesure 4 est ajouté à la main.
; Attention avec xa - un deux-points est un séparateur, même dans un commentaire.

pastor  .byt 179,22,142,22,134,22,106,22,119,22,134,11,142,11,159,66,239,22,179,22
        .byt 159,22,142,22,134,11,142,11,159,132,1,22,142,22,134,22,106,22,119,22
        .byt 159,11,142,11,134,22,159,22,142,22,142,22,134,22,134,22,159,22,159,11
        .byt 142,11,134,22,159,22,142,44,119,44,134,66,142,22,106,44,119,44,159,22
        .byt 159,11,142,11,134,22,159,22,142,44,119,44,134,66,142,22,106,44,119,44
        .byt 159,22,159,11,142,11,134,22,127,22,119,22,159,11,142,11,134,22,127,22
        .byt 119,22,159,11,142,11,134,22,127,22,119,22,159,11,142,11,134,22,127,22
        .byt 119,22,159,11,142,11,134,22,127,22,119,22,159,11,142,11,134,22,127,22
        .byt 119,22,159,11,142,11,134,22,127,22,119,22,159,11,142,11,134,22,127,22
        .byt 119,22,159,11,142,11,134,22,127,22,119,22,159,11,142,11,134,22,127,22
        .byt 119,22,142,11,134,11,119,22,113,22,106,22,134,11,119,11,106,22,95,22
        .byt 89,22,106,11,95,11,89,22,80,22,71,22,71,22,67,22,53,22,60,22
        .byt 67,11,71,11,80,22,119,22,89,22,80,22,71,22,67,11,71,11,80,22
        .byt 71,22,67,22,60,11,67,11,71,22,179,11,142,11,60,22,159,11,134,11
        .byt 60,22,142,11,119,11,60,22,159,11,95,11,60,22,142,11,89,11,60,22
        .byt 142,11,89,11,60,22,95,11,80,11,60,22,95,11,80,11,71,22,71,22
        .byt 67,22,53,22,60,22,67,11,71,11,80,22,119,22,89,22,80,22,71,22
        .byt 67,11,71,11,80,22,71,22,67,22,60,11,67,11,71,22,60,22,60,22
        .byt 60,22,60,44,67,11,71,11,80,11,89,11,95,22,89,22,80,22,71,11
        .byt 80,11,89,22,80,22,71,22,67,11,71,11,80,22,67,22,67,22,67,22
        .byt 67,44,60,11,67,11,71,11,80,11,71,22,67,22,60,22,53,11,60,11
        .byt 67,22,60,11,67,11,80,22,60,11,67,11,71,22,67,22,60,22,53,11
        .byt 60,11,67,22,60,11,67,11,80,22,60,11,67,11,71,22,60,11,67,11
        .byt 80,22,60,11,67,11,71,22,60,11,67,11,80,22,60,11,67,11,71,22
        .byt 1,22,0
pbas6   .byt 204,2,255,204,2,53,188,3,132,204,2,176,204,2,176,102,1,44,28,1,44
        .byt 63,1,66,102,1,22,24,2,44,102,1,44,222,1,88,204,2,44,56,2,44
        .byt 126,2,66,204,2,22,24,2,44,204,2,44,222,1,66,222,1,22,222,1,66
        .byt 222,1,22,222,1,66,222,1,22,222,1,66,222,1,22,222,1,66,222,1,22
        .byt 222,1,66,222,1,22,222,1,66,222,1,22,222,1,66,222,1,22,222,1,66
        .byt 222,1,22,222,1,22,1,0,22,222,1,132,24,2,88,222,1,88,204,2,88
        .byt 204,2,88,204,2,88,204,2,88,204,2,88,204,2,88,204,2,88,204,2,88
        .byt 204,2,88,204,2,88,204,2,88,204,2,88,204,2,88,204,2,88,188,3,88
        .byt 188,3,88,188,3,88,188,3,88,204,2,88,204,2,88,204,2,88,204,2,88
        .byt 204,2,88,204,2,88,204,2,22,1,0,22,0

