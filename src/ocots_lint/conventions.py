"""Lecture des règles de ocourses/conventions : identifiants, titres, ancres.

L'outil ne recopie pas la liste des règles : il la lit dans le dépôt des
conventions, à la version épinglée par le cours (`./conventions`).
"""

import os
import re
import subprocess
from dataclasses import dataclass

FICHIERS = ("communes.md", "poly.md", "slides.md", "td.md", "exam.md")
# Lus s'ils existent : des conventions épinglées avant leur arrivée restent lisibles.
FACULTATIFS = ("site.md",)
DEPOT = "https://github.com/ocourses/conventions"
MOTEUR = "https://github.com/ocots/doc-engine"

RE_REGLE = re.compile(r"^## ((?:C|P|SL|TD|EX|WEB)\d+) — (.+?)\s*$", re.M)
# Depuis la version 3 (cours en Quarto), une règle est un titre de niveau 3.
RE_REGLE_V3 = re.compile(r"^### C\d+ — ", re.M)


class ConventionsIntrouvables(Exception):
    pass


class ConventionsQuarto(Exception):
    """Des conventions en version 3 ou plus : elles ne sont pas pour cet outil."""


@dataclass(frozen=True)
class Regle:
    ident: str
    titre: str
    fichier: str

    @property
    def ancre(self):
        return ancre(f"{self.ident} — {self.titre}")


def ancre(titre):
    """Reproduit la fabrication d'ancre de GitHub (comme `bin/liens`)."""
    titre = re.sub(r"`([^`]*)`", r"\1", titre)
    titre = re.sub(r"\*\*?([^*]*)\*\*?", r"\1", titre)
    titre = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", titre)
    titre = "".join(c for c in titre.strip().lower() if c.isalnum() or c in " -_")
    return titre.replace(" ", "-")


def trouver(chemin=None):
    """Le dossier des conventions : celui donné, sinon `./conventions`."""
    dossier = chemin or "conventions"
    if not all(os.path.isfile(os.path.join(dossier, f)) for f in FICHIERS):
        raise ConventionsIntrouvables(
            f"conventions introuvables dans « {dossier} » "
            f"(attendu : {', '.join(FICHIERS)}) — préciser --conventions CHEMIN")
    with open(os.path.join(dossier, "communes.md"), encoding="utf-8") as fh:
        communes = fh.read()
    if RE_REGLE_V3.search(communes) and not RE_REGLE.search(communes):
        raise ConventionsQuarto(
            f"les conventions de « {dossier} » sont en version 3 ou plus, pour les "
            "cours en Quarto. ocots-lint vérifie les cours en LaTeX, qui suivent la "
            f"version 2 (branche v2 de {DEPOT}). Les sources d'un cours en Quarto "
            f"sont vérifiées à la construction par son moteur : {MOTEUR}")
    return dossier


def regles(dossier):
    """Les règles, dans l'ordre des fichiers puis du texte."""
    trouvees = []
    for fichier in FICHIERS + FACULTATIFS:
        chemin = os.path.join(dossier, fichier)
        if fichier in FACULTATIFS and not os.path.isfile(chemin):
            continue
        with open(chemin, encoding="utf-8") as fh:
            for m in RE_REGLE.finditer(fh.read()):
                trouvees.append(Regle(m.group(1), m.group(2), fichier))
    return trouvees


def _git(dossier, *args):
    try:
        r = subprocess.run(["git", "-C", dossier, *args],
                           capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return r.stdout.strip() or None


def version(dossier):
    """`git describe` du dossier (`v2.0.0`, `v2.0.0-3-gabc1234`), ou None."""
    return _git(dossier, "describe", "--tags", "--always")


def lien(dossier, regle):
    """URL de la règle sur GitHub, à la révision exacte du dossier."""
    revision = _git(dossier, "rev-parse", "HEAD") or "main"
    return f"{DEPOT}/blob/{revision}/{regle.fichier}#{regle.ancre}"
