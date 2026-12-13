# oric_syntaxe.py - (1) dans le dépôt Programmes-Oric, les fichiers assembleur
# s'ouvrent avec la coloration « 6502 (xa) » du paquet Oric. (2) en BASIC,
# autocomplétion des @étiquettes (en bas du fichier).
# Créé le 2026-12-13 by GliouCNR©70
#
# Le paquet Kick Assembler (C64) réclame aussi les extensions .s et .asm, et
# il gagne : sans cette règle, christmas.s s'ouvrait en « KickAssembler
# (C64) », et les touches Oric (Ctrl+Option+R...) n'y marchaient pas.
# Ici, seuls les fichiers rangés dans le dépôt passent en « 6502 (xa) » ;
# ailleurs (programmes C64), Kick Assembler garde ses fichiers.
import os
import re

import sublime
import sublime_plugin

SYNTAXE = 'Packages/Oric/6502 xa.sublime-syntax'
EXTENSIONS = ('.s', '.asm', '.a65')
# Packages/Oric est un lien vers sublime/ du dépôt : le dépôt est le dossier
# au-dessus de la vraie place de ce fichier.
DEPOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def corriger(view):
    chemin = view.file_name()
    if not chemin or not chemin.lower().endswith(EXTENSIONS):
        return
    chemin = os.path.realpath(chemin)
    if not chemin.startswith(DEPOT + os.sep):
        return
    if view.settings().get('syntax') != SYNTAXE:
        view.assign_syntax(SYNTAXE)


def plugin_loaded():
    # fichiers déjà ouverts (au démarrage de Sublime Text, ou quand ce
    # fichier vient d'être ajouté au paquet)
    for window in sublime.windows():
        for view in window.views():
            corriger(view)


class OricSyntaxe(sublime_plugin.EventListener):
    def on_load(self, view):
        corriger(view)

    def on_post_save(self, view):       # fichier renommé en .s, « Enregistrer sous »
        corriger(view)


# Autocomplétion des étiquettes du BASIC (2026-12-13 by GliouCNR©70) : après
# « @ », Sublime Text propose les étiquettes @nom définies dans le fichier.
# Les mots-clés, eux, sont dans « Oric BASIC.sublime-completions ».
ETIQUETTE = re.compile(r'^[ \t]*@([A-Za-z_][A-Za-z0-9_]*)[ \t]*$', re.M)


class OricEtiquettes(sublime_plugin.EventListener):
    def on_query_completions(self, view, prefix, locations):
        point = locations[0]
        if not view.match_selector(point, 'source.basic.oric - string - comment'):
            return None
        debut = point - len(prefix)
        if debut < 1 or view.substr(debut - 1) != '@':
            return None
        texte = view.substr(sublime.Region(0, view.size()))
        noms = sorted(set(ETIQUETTE.findall(texte)), key=str.lower)
        return sublime.CompletionList(
            [sublime.CompletionItem(nom, annotation='étiquette',
                                    kind=sublime.KIND_NAVIGATION) for nom in noms],
            flags=sublime.INHIBIT_WORD_COMPLETIONS | sublime.INHIBIT_EXPLICIT_COMPLETIONS)
