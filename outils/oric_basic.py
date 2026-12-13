#!/usr/bin/env python3
"""
oric_basic.py — met au propre un programme BASIC Atmos écrit sur le Mac,
avant de l'envoyer à l'Oric (cassette ou collage dans Oricutron).
Créé le 2026-12-06 by GliouCNR©70

  python3 oric_basic.py programme.bas            affiche le programme corrigé
  python3 oric_basic.py programme.bas --remplace corrige le fichier lui-même
                                                 (garde les commentaires #)

Numérotation automatique (ajoutée le 2026-12-13 by GliouCNR©70) : un
programme écrit SANS numéros de ligne est numéroté 0, 10, 20... Pour aller à
une ligne, on la marque d'une étiquette, seule sur la ligne d'avant, et on
l'appelle par son nom :

      @debut                          0 CLS
      cls                             10 PRINT "BONJOUR"
      print "BONJOUR"         ->      20 GOTO 0
      goto @debut

  Une étiquette est remplacée par son numéro après GOTO, GOSUB, THEN, ELSE,
  RESTORE, et dans la liste d'un ON ... GOTO / GOSUB (@a,@b). Un programme
  qui a déjà ses numéros les garde ; mélanger lignes avec et sans numéro est
  refusé.

Ce qui est corrigé :
  - mots-clés et noms de variables en MAJUSCULES (print -> PRINT) ;
    rien ne change entre guillemets, après REM, ni dans les DATA ;
  - ? devient PRINT ;
  - accents retirés (é -> e) : l'Oric ne connaît que l'ASCII ;
  - lignes remises dans l'ordre des numéros ; une ligne en double remplace
    la précédente, et un numéro seul efface la ligne, comme au clavier.

Ce qui est signalé (format « fichier:line N: ... », que Sublime Text sait
suivre avec F4) :
  - ERREUR : lignes avec et sans numéro mélangées, numéro plus grand que
    63999, étiquette inconnue, définie deux fois ou sans ligne après elle ;
  - attention : deux noms de variable qui sont la même pour l'Oric (seules
    les 2 premières lettres comptent : SCORE et SCALE sont toutes deux SC),
    mot-clé caché dans un nom de variable (SCORE = SC OR E),
    guillemet non fermé, ligne en double, et pour le collage seulement,
    ligne de plus de 78 caractères (trop longue pour être tapée sur l'Oric).
"""
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from oric_tap import KEYWORDS, crunch, TOK_REM, TOK_DATA  # noqa: E402  (table de la ROM)
TOK_FN = 0x80 + KEYWORDS.index('FN')

LIGNE_MAX = 78          # caractères qu'on peut taper sur une ligne de l'Oric
NUMERO_MAX = 63999
PREMIER, PAS = 0, 10    # numérotation automatique : 0, 10, 20...

ETIQUETTE = re.compile(r'^\s*@([A-Za-z_][A-Za-z0-9_]*)\s*$')
# @nom après GOTO, GOSUB, THEN, ELSE, RESTORE, et listes « @a, @b » d'un ON
APPEL = re.compile(r'(GOTO|GOSUB|THEN|ELSE|RESTORE)(\s*)(@\w+(?:\s*,\s*@\w+)*)', re.I)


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


def hors_chaines(corps, fonction):
    """Applique fonction aux morceaux de la ligne qui sont hors des guillemets
    et avant un REM (rien ne change dans le texte)."""
    morceaux = re.split(r'("[^"]*"?)', corps)
    for k in range(0, len(morceaux), 2):
        rem = re.search(r'REM', morceaux[k], re.I)
        if rem:
            morceaux[k] = fonction(morceaux[k][:rem.start()]) + morceaux[k][rem.start():]
            return ''.join(morceaux[:k + 1] + morceaux[k + 1:])
        morceaux[k] = fonction(morceaux[k])
    return ''.join(morceaux)


def appels(corps, remplace):
    """Remplace chaque @nom appelé (après GOTO...) par remplace(nom)."""
    def un_appel(m):
        liste = re.sub(r'@(\w+)', lambda e: remplace(e.group(1)), m.group(3))
        return m.group(1) + m.group(2) + liste
    return hors_chaines(corps, lambda t: APPEL.sub(un_appel, t))


def est_code(brute):
    return brute.strip() and not brute.lstrip().startswith('#')


def numeroter(texte):
    """Programme sans numéros -> [(ligne du fichier, « N instructions »)] et
    messages ; None si le programme a déjà ses numéros."""
    lignes = list(enumerate(texte.splitlines(), 1))
    code = [(n, b) for n, b in lignes if est_code(b) and not ETIQUETTE.match(b)]
    avec = [n for n, b in code if re.match(r'\s*\d', b)]
    if not code or len(avec) == len(code):
        etiq = [n for n, b in lignes if est_code(b) and ETIQUETTE.match(b)]
        if not etiq:
            return None                         # programme numéroté : rien à faire
    messages = []
    if avec:
        sans = [n for n, b in code if n not in avec]
        n0 = sans[0] if len(avec) > len(sans) else avec[0]
        messages.append((n0, 'ERREUR', 'lignes avec et sans numéro mélangées : '
                         'écrire tout le programme sans numéros (numérotation '
                         'automatique) ou tout avec'))
        return [], messages
    # 1er passage : numéro de chaque ligne de code, place des étiquettes
    numeros, etiquettes, attente, numero = {}, {}, [], PREMIER
    for n, b in lignes:
        if not est_code(b):
            continue
        m = ETIQUETTE.match(b)
        if m:
            nom = m.group(1).upper()
            if nom in etiquettes or nom in [a for a, _ in attente]:
                messages.append((n, 'ERREUR', 'étiquette @%s déjà définie' % m.group(1)))
            attente.append((nom, n))
            continue
        numeros[n] = numero
        for nom, _ in attente:
            etiquettes[nom] = numero
        attente, numero = [], numero + PAS
    for nom, n in attente:
        messages.append((n, 'ERREUR', 'étiquette @%s à la fin : aucune ligne après elle' % nom))
    # 2e passage : « N instructions », étiquettes appelées remplacées
    sortie = []
    for n, b in lignes:
        if n not in numeros:
            continue
        def remplace(nom, n=n):
            if nom.upper() in etiquettes:
                return str(etiquettes[nom.upper()])
            messages.append((n, 'ERREUR', 'étiquette @%s inconnue' % nom))
            return '@' + nom
        sortie.append((n, '%d %s' % (numeros[n], appels(b.strip(), remplace))))
    return sortie, messages


def variables(corps):
    """Noms de variables d'une ligne corrigée, lus comme la ROM les lit (la
    ligne est tokenisée d'abord) : [(nom complet, clé pour l'Oric)].
    La clé : 2 premières lettres + $ ou % + « ( » pour un tableau ; deux noms
    de même clé sont la même variable (SCORE et SCALE sont toutes deux SC)."""
    b = crunch(corps)
    noms, i, guillemet, data = [], 0, False, False
    while i < len(b):
        c = b[i]
        if c == 0x22:
            guillemet = not guillemet; i += 1; continue
        if guillemet:
            i += 1; continue
        if data:
            data = c != 0x3A; i += 1; continue
        if c == TOK_REM:
            break
        if c == TOK_DATA:
            data = True; i += 1; continue
        if c == 0x23:                           # #BB80 : nombre hexadécimal
            i += 1
            while i < len(b) and chr(b[i]) in '0123456789ABCDEF':
                i += 1
            continue
        if 0x30 <= c <= 0x39 or c == 0x2E:      # nombre, et son exposant 1E5
            while i < len(b) and (0x30 <= b[i] <= 0x39 or b[i] == 0x2E):
                i += 1
            if i < len(b) and b[i] == 0x45:
                i += 1
                if i < len(b) and b[i] in (0x2B, 0x2D):
                    i += 1
            continue
        if 0x41 <= c <= 0x5A:
            debut = i
            while i < len(b) and (0x41 <= b[i] <= 0x5A or 0x30 <= b[i] <= 0x39):
                i += 1
            nom = b[debut:i].decode('ascii')
            genre = ''
            if i < len(b) and b[i] in (0x24, 0x25):     # $ ou %
                genre = chr(b[i]); i += 1
            tableau = '(' if i < len(b) and b[i] == 0x28 else ''
            if not (debut > 0 and b[debut - 1] == TOK_FN):   # nom d'une DEF FN
                noms.append((nom + genre, nom[:2] + genre + tableau))
            continue
        i += 1
    return noms


def analyser(texte, pour_coller=False):
    """Lit un programme texte. Rend (lignes, messages) :
    lignes   = [(numéro, corps corrigé)] dans l'ordre des numéros ;
    messages = [(ligne du fichier, 'ERREUR'|'attention', message)].
    pour_coller : signaler aussi les lignes trop longues pour être tapées
    (sur cassette, une ligne longue ne gêne pas)."""
    programme, messages = {}, []
    vus = {}                                    # clé Oric -> {nom complet}
    auto = numeroter(texte)
    if auto is None:
        entrees = list(enumerate(texte.splitlines(), 1))
    else:
        entrees, messages = auto[0], list(auto[1])
    for n, brute in entrees:
        if not est_code(brute):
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
        for nom, cle in variables(corps):
            autres = vus.setdefault(cle, set())
            if nom not in autres:
                if autres:
                    messages.append((n, 'attention', 'ligne %d : %s et %s sont la même '
                                     'variable %s pour l\'Oric (seules les 2 premières '
                                     'lettres comptent)' % (numero, nom, ' et '.join(sorted(autres)),
                                                             cle.rstrip('('))))
                autres.add(nom)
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
        if est_code(brute) and m and m.group(4).strip():
            corps, _ = corriger_corps(m.group(4))
            nouv.append(m.group(1) + m.group(2) + ' ' + corps)
        elif est_code(brute) and not ETIQUETTE.match(brute):
            # ligne sans numéro : corrigée, mais les @étiquettes appelées
            # restent telles quelles (cachées pendant la correction)
            noms = []
            def cache(nom):
                noms.append(nom)
                return '\x01%d\x01' % (len(noms) - 1)
            m = re.match(r'(\s*)(.*?)\s*$', ascii_seul(brute))
            corps, _ = corriger_corps(appels(m.group(2), cache))
            corps = re.sub('\x01(\\d+)\x01', lambda e: '@' + noms[int(e.group(1))], corps)
            nouv.append(m.group(1) + corps)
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
