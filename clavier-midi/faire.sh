#!/bin/sh
# faire.sh - construit clavier-midi.tap et clavier-midi.dsk (jouer sur l'Oric
# avec un clavier MIDI)
# Créé le 2026-12-06 by GliouCNR©70
# Modifié le 2026-12-06 by GliouCNR©70 - aussi une disquette Sedoric 4.11 qui
# lance le programme toute seule (oric_sedoric.py)
#
# 1. tables_notes.py fabrique tables_notes.s (périodes AY, noms des notes) ;
# 2. xa assemble clavier-midi.s en $0800 ;
# 3. oric_tap.py en fait une cassette qui démarre toute seule après CLOAD"" ;
# 4. oric_sedoric.py met la cassette sur une disquette Sedoric 4.11 qui la
#    lance au démarrage (commande CLAVIER) ;
# 5. copie dans les dossiers des cassettes et des disquettes d'Oricutron.
set -e
cd "$(dirname "$0")"
python3 tables_notes.py
xa -o clavier-midi.bin clavier-midi.s
python3 ../outils/oric_tap.py bin clavier-midi.bin clavier-midi.tap 0x0800 CLAVIER
rm -f clavier-midi.bin
python3 ../outils/oric_sedoric.py clavier-midi.tap clavier-midi.dsk CLAVIER
BANDES="$HOME/Library/Application Support/Oricutron/tapes"
if [ -d "$BANDES" ]; then
    cp clavier-midi.tap "$BANDES/clavier-midi.tap"
    echo "copié dans $BANDES/clavier-midi.tap"
fi
DISQUES="$HOME/Library/Application Support/Oricutron/disks"
if [ -d "$DISQUES" ]; then
    cp clavier-midi.dsk "$DISQUES/clavier-midi.dsk"
    echo "copié dans $DISQUES/clavier-midi.dsk"
fi
