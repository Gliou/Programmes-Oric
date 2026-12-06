#!/usr/bin/env python3
"""
oric.py — construit un programme Oric (BASIC, C ou assembleur 6502) et le
lance dans Oricutron. C'est le moteur des « build systems » de Sublime Text
(voir sublime/README.md), mais il marche aussi tout seul dans le Terminal.
Créé le 2026-12-06 by GliouCNR©70

  python3 oric.py ACTION fichier

  ACTION :
    lancer      construit la cassette .tap et la disquette Sedoric .dsk,
                puis démarre Oricutron sur la disquette : le programme se
                lance tout seul
    construire  construit seulement la cassette et la disquette
    coller      BASIC seulement : met le texte du programme dans le
                presse-papiers, ouvre Oricutron et le « tape » (touche F12
                d'Oricutron), puis RUN
    propre      BASIC seulement : corrige le fichier lui-même (majuscules,
                ? -> PRINT, accents), sans rien lancer
    deboguer    comme « lancer », mais Oricutron s'ouvre dans son débogueur,
                avec les étiquettes du programme (assembleur et C)

  Le langage est choisi d'après l'extension :
    .bas          BASIC Atmos   -> mis au propre par oric_basic.py (majuscules,
                                   ? -> PRINT, accents...), puis oric_tap.py basic
    .c            C (cc65)      -> cl65 -t atmos, avec tous les .c du dossier
    .s .asm .a65  6502 (xa)     -> xa, adresse prise dans « * = $xxxx »
                                   (défaut $0800), puis oric_tap.py bin

  Si le dossier du fichier contient un script faire.sh, c'est lui qui
  construit (programmes à plusieurs pièces, comme le Serpent en C) ; la
  cassette lancée est alors la plus récente du dossier.

  Le programme est lancé à partir d'une disquette Sedoric 4.11 (2026-12-06
  by GliouCNR©70) : oric_sedoric.py le met sur une copie de la disquette
  vierge sedoric/sedoric-4.11-vierge.dsk, avec son nom comme commande de
  démarrage ; Oricutron démarre dessus (lecteur Microdisc).

  Fichiers produits : la cassette NOM.tap à côté du source, et dans le
  sous-dossier compil/ la disquette Sedoric NOM.dsk et les fichiers
  intermédiaires (.bin, .map, .sym).
"""
import os
import re
import shutil
import subprocess
import sys
import time

# realpath et non abspath : Sublime Text lance « Packages/Oric/../outils/oric.py »,
# où Packages/Oric est un lien vers sublime/ ; abspath retirerait « Oric/.. »
# sans suivre le lien et chercherait les outils dans Packages/outils.
OUTILS = os.path.dirname(os.path.realpath(__file__))
ORIC_TAP = os.path.join(OUTILS, 'oric_tap.py')
sys.path.insert(0, OUTILS)
import oric_basic  # noqa: E402  (mise au propre du BASIC)
import oric_sedoric  # noqa: E402  (disquette Sedoric 4.11)
ORICUTRON_APP = '/Applications/Oricutron.app'
ORICUTRON = os.path.join(ORICUTRON_APP, 'Contents/MacOS/Oricutron')
# Homebrew n'est pas dans le PATH des programmes lancés depuis le Dock
# (Sublime Text) : on l'ajoute.
os.environ['PATH'] = '/opt/homebrew/bin:/usr/local/bin:' + os.environ.get('PATH', '')

EXT_BASIC = ('.bas',)
EXT_C = ('.c', '.h')
EXT_ASM = ('.s', '.asm', '.a65')


def erreur(msg):
    print('ERREUR :', msg)
    sys.exit(1)


def lancer_commande(cmd, cwd):
    """Lance une commande, affiche ce qu'elle dit ; arrêt si elle échoue."""
    print('>', ' '.join(cmd))
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode != 0:
        erreur('la commande a échoué (code %d)' % r.returncode)


def nom_oric(base):
    """Nom de cassette : 16 caractères au plus, en majuscules."""
    n = re.sub(r'[^A-Z0-9]', '', base.upper())
    return (n or 'PROG')[:16]


def dossier_compil(dossier):
    d = os.path.join(dossier, 'compil')
    os.makedirs(d, exist_ok=True)
    return d


# ---------------------------------------------------------------- BASIC ---

def texte_basic(source, pour_coller=False):
    """Le programme mis au propre par oric_basic.py (majuscules, ? -> PRINT,
    accents retirés, lignes dans l'ordre) : [« 10 PRINT ... », ...].
    Les remarques s'affichent au format que Sublime Text suit avec F4 ;
    arrêt s'il y a une erreur (ligne sans numéro...)."""
    with open(source, encoding='utf-8') as f:
        lignes, messages = oric_basic.analyser(f.read(), pour_coller)
    if oric_basic.afficher(messages, os.path.basename(source)):
        erreur('programme BASIC à corriger (voir ci-dessus, F4 pour y aller)')
    if not lignes:
        erreur('aucune ligne de programme')
    return ['%d %s' % (numero, corps) for numero, corps in lignes]


def construire_basic(source):
    dossier, fichier = os.path.split(source)
    base = os.path.splitext(fichier)[0]
    tap = os.path.join(dossier, base + '.tap')
    # la version mise au propre, dans compil/, est celle qui va sur la cassette
    propre = os.path.join('compil', base + '.bas')
    with open(os.path.join(dossier_compil(dossier), base + '.bas'), 'w', encoding='ascii') as f:
        f.write('\n'.join(texte_basic(source)) + '\n')
    lancer_commande([sys.executable, ORIC_TAP, 'basic', propre,
                     base + '.tap', nom_oric(base)], dossier)
    return tap, None


# -------------------------------------------------------------------- C ---

def construire_c(source):
    dossier = os.path.dirname(source)
    base = os.path.basename(os.path.normpath(dossier))
    # le programme porte le nom du fichier qui contient main(), sinon du dossier
    sources = sorted(f for f in os.listdir(dossier) if f.endswith('.c'))
    if not sources:
        erreur('aucun fichier .c dans ' + dossier)
    for f in sources:
        with open(os.path.join(dossier, f), encoding='utf-8', errors='replace') as g:
            if re.search(r'\bmain\s*\(', g.read()):
                base = os.path.splitext(f)[0]
                break
    compil = dossier_compil(dossier)
    tap = os.path.join(dossier, base + '.tap')
    sym = os.path.join(compil, base + '.sym')
    lancer_commande(['cl65', '-t', 'atmos', '-O', '-g',
                     '-o', base + '.tap',
                     '-m', os.path.join('compil', base + '.map'),
                     '-Ln', os.path.join('compil', base + '.sym'),
                     '--ld-args', '-D,__AUTORUN__=$C7'] + sources, dossier)
    for f in sources:               # cl65 laisse les .o à côté des .c
        o = os.path.join(dossier, os.path.splitext(f)[0] + '.o')
        if os.path.exists(o):
            os.remove(o)
    return tap, sym


# ----------------------------------------------------------- assembleur ---

def adresse_asm(source):
    """Adresse de chargement : le premier « * = $xxxx » du source."""
    with open(source, encoding='utf-8', errors='replace') as f:
        for ligne in f:
            ligne = ligne.split(';')[0]
            m = re.match(r'\s*\*\s*=\s*(\$|0x)?([0-9A-Fa-f]+)', ligne)
            if m:
                return int(m.group(2), 16 if m.group(1) else 10)
    return 0x0800


def construire_asm(source):
    dossier, fichier = os.path.split(source)
    base = os.path.splitext(fichier)[0]
    compil = dossier_compil(dossier)
    binaire = os.path.join('compil', base + '.bin')
    etiquettes = os.path.join('compil', base + '.lbl')
    lancer_commande(['xa', '-l', etiquettes, '-o', binaire, fichier], dossier)
    adresse = adresse_asm(source)
    print('adresse de chargement et de lancement : $%04X' % adresse)
    lancer_commande([sys.executable, ORIC_TAP, 'bin', binaire, base + '.tap',
                     '0x%04X' % adresse, nom_oric(base)], dossier)
    # étiquettes de xa (« nom, 0x0800, 0, 0x0000 ») -> symboles Oricutron
    # (« 0800 nom »), visibles dans son débogueur
    sym = os.path.join(compil, base + '.sym')
    with open(os.path.join(dossier, etiquettes)) as f, open(sym, 'w') as g:
        for ligne in f:
            m = re.match(r'\s*([^,\s]+)\s*,\s*0x([0-9A-Fa-f]+)', ligne)
            if m:
                g.write('%04x %s\n' % (int(m.group(2), 16), m.group(1)))
    return os.path.join(dossier, base + '.tap'), sym


# ------------------------------------------------------------- faire.sh ---

def construire_faire(source):
    dossier = os.path.dirname(source)
    debut = time.time()
    lancer_commande(['sh', 'faire.sh'], dossier)
    taps = [os.path.join(dossier, f) for f in os.listdir(dossier) if f.endswith('.tap')]
    taps = [t for t in taps if os.path.getmtime(t) >= debut - 1]
    if not taps:
        erreur('faire.sh n\'a fabriqué aucune cassette .tap')
    return max(taps, key=os.path.getmtime), None


def construire(source):
    dossier = os.path.dirname(source)
    ext = os.path.splitext(source)[1].lower()
    if os.path.exists(os.path.join(dossier, 'faire.sh')):
        return construire_faire(source)
    if ext in EXT_BASIC:
        return construire_basic(source)
    if ext in EXT_C:
        return construire_c(source)
    if ext in EXT_ASM:
        return construire_asm(source)
    erreur('extension inconnue : %s (attendu .bas, .c, .s, .asm)' % ext)


# ------------------------------------------------------------ Oricutron ---

def fermer_oricutron():
    """Ferme l'Oricutron déjà ouvert, pour repartir d'une machine neuve."""
    if subprocess.run(['pgrep', '-x', 'Oricutron'], capture_output=True).returncode != 0:
        return
    subprocess.run(['pkill', '-x', 'Oricutron'])
    for _ in range(30):
        if subprocess.run(['pgrep', '-x', 'Oricutron'], capture_output=True).returncode != 0:
            return
        time.sleep(0.1)
    subprocess.run(['pkill', '-9', '-x', 'Oricutron'])
    time.sleep(0.3)


def ouvrir_oricutron(arguments):
    if not os.path.exists(ORICUTRON):
        erreur('Oricutron introuvable : ' + ORICUTRON)
    fermer_oricutron()
    # « open » : Oricutron devient l'application au premier plan, et il ne
    # s'arrête pas quand Sublime Text arrête la construction.
    cmd = ['open', '-n', '-a', ORICUTRON_APP, '--args'] + arguments
    print('>', ' '.join(cmd))
    subprocess.run(cmd, check=True)


def coller(source):
    lignes = texte_basic(source, pour_coller=True)
    # Un retour chariot d'abord (si un programme attend une touche, c'est lui
    # qu'il prend, pas le N de NEW), puis NEW : efface le programme précédent.
    texte = '\nNEW\n' + '\n'.join(lignes) + '\nRUN\n'
    subprocess.run(['pbcopy'], input=texte.encode('ascii', 'replace'), check=True)
    print('%d lignes copiées dans le presse-papiers' % len(lignes))
    # Oricutron déjà ouvert : on colle dedans (l'Oric doit attendre au
    # « Ready », pas faire tourner un programme). Sinon on l'ouvre.
    if subprocess.run(['pgrep', '-x', 'Oricutron'], capture_output=True).returncode != 0:
        # démarrage sur une copie de la disquette Sedoric 4.11 vierge
        dsk = os.path.join(dossier_compil(os.path.dirname(source)), 'sedoric.dsk')
        shutil.copyfile(oric_sedoric.VIERGE, dsk)
        ouvrir_oricutron(['-k', 'm', '-d', dsk])
        time.sleep(6)               # le temps que Sedoric démarre (« Ready »)
    # F12 = « Paste from clipboard » d'Oricutron (code de touche 111).
    # Il faut que Sublime Text ait le droit de piloter l'ordinateur :
    # Réglages Système › Confidentialité et sécurité › Accessibilité.
    r = subprocess.run(['osascript', '-e',
                        'tell application "Oricutron" to activate',
                        '-e', 'delay 0.3',
                        '-e', 'tell application "System Events" to key code 111'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print('Collage automatique impossible (%s).' % r.stderr.strip())
        print('Dans Oricutron, appuyez sur F12 (fn+F12) pour coller le programme.')
        print('Pour que ce soit automatique : Réglages Système › Confidentialité et')
        print('sécurité › Accessibilité, autoriser Sublime Text.')
    else:
        print('Programme collé dans Oricutron (F12), suivi de RUN.')


def main():
    sys.stdout.reconfigure(line_buffering=True)  # ordre des messages dans Sublime
    if len(sys.argv) != 3 or sys.argv[1] not in ('lancer', 'construire', 'coller', 'propre', 'deboguer'):
        print(__doc__)
        sys.exit(2)
    action, source = sys.argv[1], os.path.abspath(sys.argv[2])
    if not os.path.exists(source):
        erreur('fichier introuvable : ' + source)

    if action == 'propre':
        if os.path.splitext(source)[1].lower() not in EXT_BASIC:
            erreur('« propre » ne sert qu\'aux programmes BASIC (.bas)')
        messages = oric_basic.remplacer(source)
        if oric_basic.afficher(messages, os.path.basename(source)):
            sys.exit(1)
        return

    if action == 'coller':
        if os.path.splitext(source)[1].lower() not in EXT_BASIC:
            erreur('« coller » ne sert qu\'aux programmes BASIC (.bas)')
        coller(source)
        return

    debut = time.time()
    tap, sym = construire(source)
    print('cassette : %s (%d octets, %.1f s)' % (tap, os.path.getsize(tap), time.time() - debut))
    # la disquette Sedoric 4.11 qui lance le programme, dans compil/ (à côté
    # de la cassette, elle écraserait la disquette d'un faire.sh, comme
    # serpent-c.dsk et son Hall of Fame)
    base = os.path.splitext(os.path.basename(tap))[0]
    dsk = os.path.join(dossier_compil(os.path.dirname(tap)), base + '.dsk')
    print(oric_sedoric.faire(tap, dsk, base))
    if action == 'construire':
        return

    arguments = ['-k', 'm', '-d', dsk]       # lecteur Microdisc, démarre sur la disquette
    if sym and os.path.exists(sym):
        arguments += ['-s', sym]
    if action == 'deboguer':
        arguments.append('-b')
    ouvrir_oricutron(arguments)


if __name__ == '__main__':
    main()
