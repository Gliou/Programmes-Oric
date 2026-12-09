#!/bin/sh
# faire.sh - construit clavier-midi-c.tap et clavier-midi-c.dsk (clavier MIDI
# en C, cc65).
# Créé le 2026-12-07 by GliouCNR©70
#
# 1. tables_c.py fabrique tables.h (mêmes tables que la version assembleur) ;
# 2. cl65 -t atmos compile clavier-midi.c en un binaire brut chargé en $0800
#    (clavier-midi.cfg), comme la version assembleur ; les variables sont
#    après le programme, pour que CALL#800 le relance après ESC ;
# 2b. oric_tap.py en fait une cassette de code machine qui démarre toute
#    seule après CLOAD"" - modifié le 2026-12-07 by GliouCNR©70 : la cassette
#    de cc65 (ligne BASIC en $0501) ne marchait pas sur le vrai Oric ;
# 3. oric_sedoric.py met la cassette sur une disquette Sedoric 4.11 qui la
#    lance au démarrage (commande CLAVIERC) ;
# 4. copie dans les dossiers des cassettes et des disquettes d'Oricutron.
#
#   ./faire.sh asm   garde aussi clavier-midi-c.s (le 6502 produit par cc65)
set -e
cd "$(dirname "$0")"
python3 tables_c.py
if [ "$1" = asm ]; then
    cc65 -t atmos -O -o clavier-midi-c.s clavier-midi.c
fi
cl65 -t atmos -C clavier-midi.cfg -O -o clavier-midi-c.bin -m clavier-midi-c.map clavier-midi.c
rm -f *.o
python3 ../../outils/oric_tap.py bin clavier-midi-c.bin clavier-midi-c.tap 0x0800 CLAVIERC
rm -f clavier-midi-c.bin
ls -l clavier-midi-c.tap
python3 ../../outils/oric_sedoric.py clavier-midi-c.tap clavier-midi-c.dsk CLAVIERC
BANDES="$HOME/Library/Application Support/Oricutron/tapes"
if [ -d "$BANDES" ]; then
    cp clavier-midi-c.tap "$BANDES/clavier-midi-c.tap"
    echo "copié dans $BANDES/clavier-midi-c.tap"
fi
DISQUES="$HOME/Library/Application Support/Oricutron/disks"
if [ -d "$DISQUES" ]; then
    cp clavier-midi-c.dsk "$DISQUES/clavier-midi-c.dsk"
    echo "copié dans $DISQUES/clavier-midi-c.dsk"
fi
