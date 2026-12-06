#!/bin/sh
# installer.sh - branche Sublime Text sur les outils Oric du dépôt.
# Créé le 2026-12-06 by GliouCNR©70
#
# Fait du dossier sublime/ un paquet de Sublime Text nommé « Oric », par un
# lien symbolique : Packages/Oric -> ce dossier. Les modifications faites ici
# (build, couleurs) sont donc vues tout de suite par Sublime Text.
# À relancer si le dépôt change de place.
set -e
ICI="$(cd "$(dirname "$0")" && pwd)"
PAQUETS="$HOME/Library/Application Support/Sublime Text/Packages"
mkdir -p "$PAQUETS"
if [ -e "$PAQUETS/Oric" ] && [ ! -L "$PAQUETS/Oric" ]; then
    echo "ERREUR : $PAQUETS/Oric existe déjà et n'est pas un lien ; à déplacer d'abord."
    exit 1
fi
ln -sfn "$ICI" "$PAQUETS/Oric"
echo "Paquet Oric installé : $PAQUETS/Oric -> $ICI"

# Vérification des outils
for outil in python3 cl65 xa; do
    if PATH="/opt/homebrew/bin:/usr/local/bin:$PATH" command -v $outil >/dev/null; then
        echo "  ok  $outil"
    else
        echo "  MANQUE  $outil   (brew install cc65 xa python)"
    fi
done
if [ -x /Applications/Oricutron.app/Contents/MacOS/Oricutron ]; then
    echo "  ok  Oricutron"
else
    echo "  MANQUE  /Applications/Oricutron.app"
fi
echo "Dans Sublime Text : Tools › Build System › Oric, puis Cmd+B."
