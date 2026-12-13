# etiquettes.bas - BASIC sans numéros de ligne : à la construction (F5,
# Ctrl+Option+R), les lignes sont numérotées 0, 10, 20... et chaque @étiquette
# appelée (GOTO, GOSUB, THEN, ELSE, ON ... GOTO) est remplacée par son numéro.
# Créé le 2026-12-13 by GliouCNR©70

@menu
cls:print:print "  1 - CHRISTMAS EN ESCALIER"
print "  2 - COMPTE A REBOURS"
print "  3 - FIN"
print:input "  VOTRE CHOIX";c
if c<1 or c>3 then @menu
on c goto @escalier,@rebours,@fin

@escalier
cls
for i=1 to 10:? spc(i);"CHRISTMAS":next
gosub @touche:goto @menu

@rebours
cls
for i=10 to 0 step -1:? i:wait 50:next
ping:gosub @touche:goto @menu

@touche
print:print "UNE TOUCHE...";:get k$:return

@fin
cls:print "AU REVOIR"
end
