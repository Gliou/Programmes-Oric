# oric_numeros.py - dans un programme BASIC écrit sans numéros de ligne,
# Sublime Text affiche en gris, devant chaque ligne, le numéro qu'elle aura
# sur l'Oric (0, 10, 20...), et à côté de chaque @étiquette le numéro qu'elle
# vaut. Rien n'est écrit dans le fichier.
# Créé le 2026-12-13 by GliouCNR©70
#
# Quand l'Oric dit « ?SYNTAX ERROR IN 40 », on voit tout de suite la ligne.
# Les numéros sont calculés par outils/oric_basic.py, celui qui numérote à
# l'envoi : ce sont exactement les mêmes.
# Pour ne plus les voir : "oric_numeros": false dans Oric BASIC.sublime-settings.
import importlib
import os
import sys

import sublime
import sublime_plugin

OUTILS = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), 'outils')
if OUTILS not in sys.path:
    sys.path.insert(0, OUTILS)
import oric_basic  # noqa: E402

CLE = 'oric_numeros'
STYLE = ('<span style="color: color(var(--foreground) alpha(0.35));">%s</span>')
jeux = {}           # view.id() -> PhantomSet


def plugin_loaded():
    importlib.reload(oric_basic)    # oric_basic.py modifié : relu au rechargement
    for window in sublime.windows():
        for view in window.views():
            mettre_a_jour(view)


def plugin_unloaded():
    for jeu in jeux.values():
        jeu.update([])
    jeux.clear()


def numeros(texte):
    """[(ligne du fichier, texte à afficher)] ; vide si le programme a déjà
    ses numéros ou s'il est en erreur."""
    resultat = oric_basic.numeroter(texte)
    if resultat is None:
        return []
    sortie, messages = resultat
    if not sortie:
        return []
    numero = {n: ligne.split(' ', 1)[0] for n, ligne in sortie}
    largeur = max(len(v) for v in numero.values())
    affiche, suivantes = [], sorted(numero)
    lignes = texte.splitlines()
    for n, brute in enumerate(lignes, 1):
        if n in numero:
            affiche.append((n, numero[n].rjust(largeur) + ' '))
        elif oric_basic.ETIQUETTE.match(brute):
            apres = [m for m in suivantes if m > n]
            if apres:
                affiche.append((n, None, '= ' + numero[apres[0]]))
    return affiche


def mettre_a_jour(view):
    if not view.match_selector(0, 'source.basic.oric'):
        if view.id() in jeux:
            jeux.pop(view.id()).update([])
        return
    jeu = jeux.setdefault(view.id(), sublime.PhantomSet(view, CLE))
    if not view.settings().get('oric_numeros', True):
        jeu.update([])
        return
    texte = view.substr(sublime.Region(0, view.size()))
    fantomes = []
    for entree in numeros(texte):
        n = entree[0]
        debut = view.text_point(n - 1, 0)
        if entree[1] is not None:       # numéro devant la ligne
            fantomes.append(sublime.Phantom(sublime.Region(debut), STYLE % entree[1].replace(' ', '&nbsp;'),
                                            sublime.LAYOUT_INLINE))
        else:                           # @étiquette : son numéro au bout
            fin = view.line(debut).end()
            fantomes.append(sublime.Phantom(sublime.Region(fin), STYLE % ('&nbsp;&nbsp;' + entree[2]),
                                            sublime.LAYOUT_INLINE))
    jeu.update(fantomes)


class OricNumeros(sublime_plugin.EventListener):
    attente = {}

    def plus_tard(self, view):
        # pendant la frappe : une mise à jour 300 ms après la dernière touche
        cle = view.id()
        self.attente[cle] = self.attente.get(cle, 0) + 1
        compte = self.attente[cle]

        def faire():
            if self.attente.get(cle) == compte and view.is_valid():
                mettre_a_jour(view)
        sublime.set_timeout(faire, 300)

    def on_load(self, view):
        mettre_a_jour(view)

    def on_activated(self, view):
        mettre_a_jour(view)

    def on_post_save(self, view):
        mettre_a_jour(view)

    def on_modified(self, view):
        if view.match_selector(0, 'source.basic.oric'):
            self.plus_tard(view)

    def on_close(self, view):
        jeux.pop(view.id(), None)
        self.attente.pop(view.id(), None)
