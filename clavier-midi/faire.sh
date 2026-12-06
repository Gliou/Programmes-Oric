#!/bin/sh
# faire.sh - construit clavier-midi.tap (jouer sur l'Oric avec un clavier MIDI)
# Créé le 2026-12-06 by GliouCNR©70
#
# 1. tables_notes.py fabrique tables_notes.s (périodes AY, noms des notes) ;
# 2. xa assemble clavier-midi.s en $0800 ;
# 3. oric_tap.py en fait une cassette qui démarre toute seule après CLOAD"" ;
# 4. copie dans le dossier des cassettes d'Oricutron.
set -e
cd "$(dirname "$0")"
python3 tables_notes.py
xa -o clavier-midi.bin clavier-midi.s
python3 ../outils/oric_tap.py bin clavier-midi.bin clavier-midi.tap 0x0800 CLAVIER
rm -f clavier-midi.bin
BANDES="$HOME/Library/Application Support/Oricutron/tapes"
if [ -d "$BANDES" ]; then
    cp clavier-midi.tap "$BANDES/clavier-midi.tap"
    echo "copié dans $BANDES/clavier-midi.tap"
fi
