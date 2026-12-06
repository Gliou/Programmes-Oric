# bonjour.bas - exemple BASIC pour Sublime Text + Oricutron
# Créé le 2026-12-06 by GliouCNR©70
# Les lignes qui commencent par # sont des commentaires : retirées à la
# conversion en cassette et au collage.
# Cmd+B : cassette + lancement ; Cmd+Maj+B : choisir « Coller dans Oricutron ».
10 CLS:PAPER 0:INK 7
20 PRINT:PRINT "  BONJOUR DEPUIS SUBLIME TEXT !"
30 PRINT
40 FOR I=1 TO 6
50 PRINT SPC(I*2);CHR$(27);CHR$(64+I);"ORIC ATMOS"
60 NEXT I
70 PING
80 PRINT:PRINT "  APPUYEZ SUR UNE TOUCHE"
90 GET A$:CLS
