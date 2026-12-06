#!/usr/bin/env python3
"""
oric_basic.py — met au propre un programme BASIC Atmos écrit sur le Mac,
avant de l'envoyer à l'Oric (cassette ou collage dans Oricutron).
Créé le 2026-12-06 by GliouCNR©70

  python3 oric_basic.py programme.bas            affiche le programme corrigé
  python3 oric_basic.py programme.bas --remplace corrige le fichier lui-même
                                                 (garde les commentaires #)

Ce qui est corrigé :
  - mots-clés et noms de variables en MAJUSCULES (print -> PRINT) ;
    rien ne change entre guillemets, après REM, ni dans les DATA ;
  - ? devient PRINT ;
  - accents retirés (é -> e) : l'Oric ne connaît que l'ASCII ;
  - lignes remises dans l'ordre des numéros ; une ligne en double remplace
    la précédente, et un numéro seul efface la ligne, comme au clavier.

Ce qui est signalé (format « fichier:line N: ... », que Sublime Text sait
suivre avec F4) :
  - ERREUR : ligne sans numéro, numéro plus grand que 63999 ;
  - attention : mot-clé caché dans un nom de variable (SCORE = SC OR E),
    guillemet non fermé, ligne en double, et pour le collage seulement,
    ligne de plus de 78 caractères (trop longue pour être tapée sur l'Oric).
"""
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from oric_tap import KEYWORDS  # noqa: E402  (table des mots-clés de la ROM)

LIGNE_MAX = 78          # caractères qu'on peut taper sur une ligne de l'Oric
NUMERO_MAX = 63999


def ascii_seul(texte):
    """é -> e, œ -> oe... ; ce qui reste hors ASCII devient « ? »."""
    texte = texte.replace('œ', 'oe').replace('Œ', 'OE').replace('æ', 'ae').replace('Æ', 'AE')
    texte = unicodedata.normalize('NFKD', texte)
    texte = ''.join(c for c in texte if not unicodedata.combining(c))
    return ''.join(c if ord(c) < 128 else '?' for c in texte)


def majuscule(c):
    return c.upper() if 'a' <= c <= 'z' else c


def corriger_corps(corps):
    """Corrige les instructions d'une ligne (sans son numéro).
    Rend (corps corrigé, liste d'avertissements).
    Les mots-clés sont cherchés comme le fait la ROM : partout, dans l'ordre
    de sa table, sauf entre guillemets, après REM et dans un DATA."""
    haut = ''.join(majuscule(c) for c in corps)
    sortie, avert = [], []
    i, guillemet, data, mot = 0, False, False, ''
    while i < len(corps):
        c = corps[i]
        if c == '"':
            guillemet = not guillemet
            sortie.append(c); i += 1; mot = ''
            continue
        if guillemet:
            sortie.append(c); i += 1
            continue
        if data:
            if c == ':':
                data = False
            sortie.append(c); i += 1
            continue
        if c == '?':
            sortie.append('PRINT'); i += 1; mot = ''
            continue
        if c == ' ' or '0' <= c <= ';':
            sortie.append(c); i += 1
            if not ('0' <= c <= '9'):
                mot = ''
            elif mot:
                mot += c
            continue
        for kw in KEYWORDS:
            if haut.startswith(kw, i):
                suite = re.match(r'[A-Z0-9]*', haut[i + len(kw):]).group(0)
                # « SCORE » (SC OR E), « COLOR » (COL OR) : un nom coupé.
                # « ATO 5 » (A TO 5) est voulu : une seule lettre avant, rien après.
                if mot and kw[0].isalpha() and (suite or len(mot) > 1):
                    avert.append('« %s » est lu comme le mot-clé %s au milieu de « %s »'
                                 % (kw, kw, mot + kw + suite))
                sortie.append(kw); i += len(kw); mot = ''
                if kw == 'REM':                 # le reste de la ligne : du texte
                    sortie.append(corps[i:]); i = len(corps)
                elif kw == 'DATA':
                    data = True
                break
        else:
            sortie.append(majuscule(c)); i += 1
            mot = mot + majuscule(c) if c.isalpha() else ''
    if guillemet:
        avert.append('guillemet non fermé')
    return ''.join(sortie), avert


def analyser(texte, pour_coller=False):
    """Lit un programme texte. Rend (lignes, messages) :
    lignes   = [(numéro, corps corrigé)] dans l'ordre des numéros ;
    messages = [(ligne du fichier, 'ERREUR'|'attention', message)].
    pour_coller : signaler aussi les lignes trop longues pour être tapées
    (sur cassette, une ligne longue ne gêne pas)."""
    programme, messages = {}, []
    for n, brute in enumerate(texte.splitlines(), 1):
        if not brute.strip() or brute.lstrip().startswith('#'):
            continue
        propre = ascii_seul(brute)
        if propre != brute:
            messages.append((n, 'attention', 'accents retirés (l\'Oric ne connaît que l\'ASCII)'))
        m = re.match(r'\s*(\d+)\s?(.*?)\s*$', propre)
        if not m:
            messages.append((n, 'ERREUR', 'ligne sans numéro : %s' % brute.strip()))
            continue
        numero = int(m.group(1))
        if numero > NUMERO_MAX:
            messages.append((n, 'ERREUR', 'numéro de ligne %d plus grand que %d' % (numero, NUMERO_MAX)))
            continue
        if not m.group(2).strip():
            programme.pop(numero, None)         # un numéro seul efface la ligne
            messages.append((n, 'attention', 'ligne %d vide : elle efface la ligne %d' % (numero, numero)))
            continue
        corps, avert = corriger_corps(m.group(2))
        for a in avert:
            messages.append((n, 'attention', 'ligne %d : %s' % (numero, a)))
        if pour_coller and len('%d %s' % (numero, corps)) > LIGNE_MAX:
            messages.append((n, 'attention', 'ligne %d : %d caractères, trop longue pour être '
                             'tapée sur l\'Oric (%d au plus)'
                             % (numero, len('%d %s' % (numero, corps)), LIGNE_MAX)))
        if numero in programme:
            messages.append((n, 'attention', 'ligne %d en double : elle remplace la précédente' % numero))
        programme[numero] = corps
    return sorted(programme.items()), messages


def afficher(messages, fichier):
    """Affiche les messages ; rend le nombre d'erreurs."""
    for n, genre, msg in messages:
        print('%s:line %d: %s : %s' % (fichier, n, genre, msg))
    return sum(1 for m in messages if m[1] == 'ERREUR')


def remplacer(chemin):
    """Corrige le fichier lui-même, ligne à ligne (commentaires, lignes vides
    et ordre gardés)."""
    with open(chemin, encoding='utf-8') as f:
        texte = f.read()
    _, messages = analyser(texte)
    nouv = []
    for brute in texte.splitlines():
        m = re.match(r'(\s*)(\d+)(\s?)(.*?)\s*$', ascii_seul(brute))
        if brute.strip() and not brute.lstrip().startswith('#') and m and m.group(4).strip():
            corps, _ = corriger_corps(m.group(4))
            nouv.append(m.group(1) + m.group(2) + ' ' + corps)
        else:
            nouv.append(brute)
    nouveau = '\n'.join(nouv) + ('\n' if texte.endswith('\n') else '')
    if nouveau != texte:
        with open(chemin, 'w', encoding='utf-8') as f:
            f.write(nouveau)
        changees = sum(1 for a, b in zip(texte.splitlines(), nouv) if a != b)
        print('%s : %d ligne(s) corrigée(s)' % (chemin, changees))
    else:
        print('%s : rien à corriger' % chemin)
    return messages


def main(argv):
    if len(argv) < 2 or argv[1].startswith('-'):
        print(__doc__)
        return 2
    chemin = argv[1]
    fichier = os.path.basename(chemin)
    if '--remplace' in argv:
        return 1 if afficher(remplacer(chemin), fichier) else 0
    with open(chemin, encoding='utf-8') as f:
        lignes, messages = analyser(f.read())
    erreurs = afficher(messages, fichier)
    for numero, corps in lignes:
        print('%d %s' % (numero, corps))
    return 1 if erreurs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
