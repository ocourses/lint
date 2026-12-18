"""Parité avec `conventions/bin/verifier` (sprint S1), sur les fixtures.

Les deux outils doivent produire la même sortie standard, la même sortie
d'erreur et le même code de sortie.

Depuis S4, seulement pour les règles encore lues par les masques : une règle
qui passe sur l'arbre syntaxique (`SUR_ARBRE`) s'écarte volontairement de
l'ancien outil. Une règle encore sur les masques peut aussi s'écarter de
l'ancien outil pour un défaut corrigé : chaque fixture en écart est déclarée
dans `ECARTS_VOULUS`, avec sa raison, et un test vérifie que l'écart existe
bien.

Sur un cours réel, la référence n'est plus l'ancien outil mais le corpus
figé (S4.7) : `python -m ocots_lint.instantane verifier` (tests/README.md).
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from ocots_lint.mesures import MESURES
from ocots_lint.regles import REGLES, SUR_ARBRE

from outils import FIXTURES

RACINE = Path(__file__).parent.parent
ANCIEN = RACINE / "conventions" / "bin" / "verifier"

pytestmark = pytest.mark.skipif(
    not ANCIEN.exists(),
    reason="sous-module conventions absent (git submodule update --init)")

MASQUES = sorted(set(REGLES) - SUR_ARBRE)

# Fixtures où l'outil s'écarte volontairement de l'ancien : défaut corrigé.
ECARTS_VOULUS = {
    "C6/accepte/qedhere_avant_un_saut_espace.tex":
        "S4.6 : `\\\\[1em]` n'est pas l'ouverture de la formule",
    "C6/signale/alias_myexample.tex":
        "S5.2 : `myexample` pose le symbole de fin de `example` (vocabulaire)",
    "P5/signale/remarques_etoilees.tex":
        "S5.2 : `remark*` est une remarque (famille du vocabulaire du template)",
}

ARGUMENTS = (
    MASQUES,
    *([r] for r in MASQUES),
    MASQUES[:2],
    ["--mesure"],
    ["--list"],
    ["X"],
)


def executer(commande, cwd):
    r = subprocess.run(commande, cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def regles_de_l_ancien():
    """Les règles que l'ancien outil connaît, lues dans son `--list`."""
    _, sortie, _ = executer([sys.executable, str(ANCIEN), "--list"], RACINE)
    regles = set()
    for ligne in sortie.split("\n")[1:]:
        if not ligne.startswith("  "):
            break
        regles.add(ligne.split()[0])
    return regles


# Règles venues après l'ancien outil (S6 : C5) : absentes de son `--list` et
# de sa liste de règles sur un argument inconnu. On les retire de la sortie
# du nouveau avant de comparer ; leurs fixtures ne passent pas par ici.
NOUVELLES = sorted(set(REGLES) - regles_de_l_ancien()) if ANCIEN.exists() else []


def mesures_de_l_ancien():
    """Les messages des mesures que l'ancien outil connaît, lus dans son `--list`."""
    _, sortie, _ = executer([sys.executable, str(ANCIEN), "--list"], RACINE)
    section = sortie.split("Mesures", 1)[-1].split("\n")
    return {ligne.split("  ", 2)[2] for ligne in section if ligne.startswith("  ")}


# Mesures venues après l'ancien outil (P7, #73) : chacune de leurs lignes (dans
# `--list`, le bilan et les signalements de `--mesure`) finit par leur message.
NOUVELLES_MESURES = (sorted({m for _, _, m, _ in MESURES} - mesures_de_l_ancien())
                     if ANCIEN.exists() else [])


def sans_nouvelles(sortie):
    lignes = []
    for ligne in sortie.split("\n"):
        if any(ligne.startswith(f"  {r}  ") for r in NOUVELLES):
            continue
        if any(ligne.endswith(m) for m in NOUVELLES_MESURES):
            continue
        if ligne.startswith("règles : "):
            gardees = [r for r in ligne[len("règles : "):].split(", ")
                       if r not in NOUVELLES]
            ligne = "règles : " + ", ".join(gardees)
        lignes.append(ligne)
    return "\n".join(lignes)


def comparer(cwd, arguments):
    ancien = executer([sys.executable, str(ANCIEN), *arguments], cwd)
    code, sortie, erreur = executer(
        [sys.executable, "-m", "ocots_lint", "verifier", *arguments], cwd)
    assert (code, sans_nouvelles(sortie), sans_nouvelles(erreur)) == ancien


@pytest.mark.parametrize("arguments", ARGUMENTS, ids=lambda a: " ".join(a) or "(rien)")
def test_parite_sur_les_fixtures(tmp_path, arguments):
    copie = tmp_path / "fixtures"
    shutil.copytree(FIXTURES, copie)
    for fixture in ECARTS_VOULUS:
        (copie / fixture).unlink()
    comparer(copie, arguments)


@pytest.mark.parametrize("fixture", sorted(ECARTS_VOULUS))
def test_ecart_voulu_bien_reel(fixture):
    regle = fixture.split("/")[0]
    ancien = executer([sys.executable, str(ANCIEN), regle, fixture], FIXTURES)
    nouveau = executer([sys.executable, "-m", "ocots_lint", "verifier", regle,
                        fixture], FIXTURES)
    assert nouveau != ancien



# --------------------------------------------------------------- nettoyer

ANCIEN_NETTOYER = RACINE / "conventions" / "bin" / "nettoyer"

CAS_NETTOYER = ("sans-csquotes", "avec-csquotes")


@pytest.mark.parametrize("cas", CAS_NETTOYER)
@pytest.mark.parametrize("appliquer", [False, True], ids=["apercu", "appliquer"])
def test_parite_nettoyer(tmp_path, cas, appliquer):
    """Chaque outil travaille sur sa propre copie ; sorties et fichiers
    produits doivent être identiques."""
    argv = ["C4", "."] + (["--appliquer"] if appliquer else [])
    copies = {}
    for nom, commande in (
            ("ancien", [sys.executable, str(ANCIEN_NETTOYER)]),
            ("nouveau", [sys.executable, "-m", "ocots_lint", "nettoyer"])):
        copie = tmp_path / nom
        shutil.copytree(FIXTURES / "nettoyer" / cas, copie)
        copies[nom] = (executer([*commande, *argv], copie), copie)
    (sortie_a, dossier_a), (sortie_n, dossier_n) = copies["ancien"], copies["nouveau"]
    assert sortie_n == sortie_a
    for f in sorted(dossier_a.rglob("*.tex")):
        assert (dossier_n / f.relative_to(dossier_a)).read_text() == f.read_text()

