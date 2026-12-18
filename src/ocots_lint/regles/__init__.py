"""Registre des vérificateurs, un module par règle de ocourses/conventions.

Un vérificateur est un générateur `regle_X(racines)` qui produit des
trouvailles `(chemin, ligne, message)`. La première ligne de sa docstring
est son résumé dans `--list`.

Ajouter un vérificateur : écrire le module, l'inscrire dans `REGISTRE` avec
sa garantie et sa lecture, et ses fixtures dans `tests/fixtures/<règle>/`.

Lecture (S4) : `masques` — le texte par expressions régulières
(`lecture.py`) ; `arbre` — l'arbre syntaxique (`arbre.py`), avec repli sur
les masques pour un fichier que l'analyse refuse (décision 0004). Une règle
sans `repli` (S8 : la place d'un environnement ne se lit pas sans arbre)
saute ce fichier, et `verifier` le dit.
"""

from dataclasses import dataclass
from typing import Callable

from ocots_lint.regles.c4 import regle_C4
from ocots_lint.regles.c5 import regle_C5
from ocots_lint.regles.c6 import regle_C6
from ocots_lint.regles.ex3 import regle_EX3
from ocots_lint.regles.p2 import regle_P2
from ocots_lint.regles.p3 import regle_P3
from ocots_lint.regles.p5 import regle_P5
from ocots_lint.regles.sl8 import regle_SL8
from ocots_lint.regles.supports import EXAMENS, EXERCICES, TRANSPARENTS
from ocots_lint.regles.td3 import regle_TD3
from ocots_lint.regles.td8 import regle_TD8

# Ce qu'une trouvaille — ou son absence — permet de conclure.
GARANTIES = {
    "exact": "aucun faux négatif ni faux positif connu dans le périmètre déclaré",
    "heuristique": "une trouvaille est presque toujours une infraction, "
                   "mais l'outil en rate (limites connues)",
    "signal": "une trouvaille dit où regarder ; elle n'est pas forcément une faute",
    "mesure": "compte, ne bloque jamais",
}


@dataclass(frozen=True)
class Verificateur:
    regle: str
    fonction: Callable
    garantie: str
    lecture: str = "masques"
    repli: bool = True
    supports: frozenset | None = None     # None : tous les supports

    @property
    def resume(self):
        return self.fonction.__doc__.splitlines()[0]


REGISTRE = (
    Verificateur("P2", regle_P2, "heuristique", lecture="arbre"),
    Verificateur("P3", regle_P3, "signal", lecture="arbre"),
    Verificateur("P5", regle_P5, "signal"),
    Verificateur("C4", regle_C4, "heuristique", lecture="arbre"),
    Verificateur("C5", regle_C5, "heuristique", lecture="arbre"),
    Verificateur("C6", regle_C6, "heuristique"),
    Verificateur("EX3", regle_EX3, "heuristique", lecture="arbre", repli=False,
                 supports=EXAMENS),
    Verificateur("SL8", regle_SL8, "heuristique", lecture="arbre", repli=False,
                 supports=TRANSPARENTS),
    Verificateur("TD3", regle_TD3, "heuristique", lecture="arbre", repli=False,
                 supports=EXERCICES),
    Verificateur("TD8", regle_TD8, "exact", lecture="arbre", repli=False,
                 supports=EXERCICES),
)

REGLES = {v.regle: v.fonction for v in REGISTRE}
SUR_ARBRE = frozenset(v.regle for v in REGISTRE if v.lecture == "arbre")
SANS_REPLI = frozenset(v.regle for v in REGISTRE if not v.repli)
SUPPORTS = {v.regle: v.supports for v in REGISTRE}
