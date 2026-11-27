; ode-a-la-joie.s — Beethoven, Symphonie n° 9 en ré mineur, op. 125, finale,
; thème de l'« Ode à la joie » - arrangement à 2 voix pour la puce son de
; l'Oric (AY-3-8912).
; Créé le 2026-11-26 by GliouCNR©70
;
; Utilisée par le SERPENT en BASIC (morceau 2 du moteur ../serpent/son.s) - sur
; l'écran de victoire, quand le serpent atteint 256 anneaux.
;
; En ré majeur comme chez Beethoven, noire = 30 centièmes, 16 mesures à 4
; temps + une blanche de silence, ~20 s en boucle.
;   A  fa# fa# sol la | la sol fa# mi | ré ré mi fa# | fa#. mi mi
;   A' fa# fa# sol la | la sol fa# mi | ré ré mi fa# | mi. ré ré
;   B  mi mi fa# ré | mi fa#-sol fa# ré | mi fa#-sol fa# mi | ré mi la fa#
;      (le fa# arrive un temps en avance et se prolonge - la syncope de
;      Beethoven)
;   A' fa# sol la | la sol fa# mi | ré ré mi fa# | mi. ré ré | silence
; Basse (canal C, détachée) - blanches sur ré, sol et la (I, IV, V).
;
; Notes (période AY = 1 MHz / 16 / fréquence) - la4 142, ré5 106, mi5 95,
; fa#5 84, sol5 80, la5 71 ; basse - ré3 426, sol2 638, la2 568.
;
; Format des tables (celui du moteur serpent/son.s) -
;   joie   - période sur 1 octet, durée en centièmes ; période 1 = silence ;
;            0 = fin (reprise)
;   jbasse - période sur 2 octets (bas, haut), durée ; 1,0,durée = silence ;
;            0 = fin (reprise)
; Les deux tables durent 1980 centièmes - elles restent ensemble en boucle.
; Attention avec xa - un deux-points est un séparateur, même dans un commentaire.

joie    .byt 84,30,84,30,80,30,71,30,71,30,80,30,84,30,95,30,106,30,106,30
        .byt 95,30,84,30,84,45,95,15,95,60,84,30,84,30,80,30,71,30,71,30
        .byt 80,30,84,30,95,30,106,30,106,30,95,30,84,30,95,45,106,15,106,60
        .byt 95,30,95,30,84,30,106,30,95,30,84,15,80,15,84,30,106,30,95,30
        .byt 84,15,80,15,84,30,95,30,106,30,95,30,142,30,84,60,84,30,80,30
        .byt 71,30,71,30,80,30,84,30,95,30,106,30,106,30,95,30,84,30,95,45
        .byt 106,15,106,60,1,60,0
jbasse  .byt 170,1,60,56,2,60,126,2,60,56,2,60,170,1,60,56,2,60,56,2,60
        .byt 56,2,60,170,1,60,56,2,60,126,2,60,56,2,60,170,1,60,56,2,60
        .byt 56,2,60,170,1,60,56,2,60,170,1,60,56,2,60,170,1,60,56,2,60
        .byt 56,2,60,170,1,60,56,2,60,170,1,60,56,2,60,126,2,60,56,2,60
        .byt 170,1,60,56,2,60,56,2,60,170,1,60,1,0,60,0

