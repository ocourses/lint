"""`ocots-lint synchroniser` — une issue par fichier en infraction (S3.5).

    ocots-lint synchroniser --dry-run            le plan, sans rien toucher
    ocots-lint synchroniser                      applique le plan (gh)
    ocots-lint synchroniser --depot ocourses/x   dépôt (défaut : GITHUB_REPOSITORY)

Remplace `ocourses/agents/scripts/checkers/conventions.sh`, avec les mêmes
titres (`[conventions] <fichier>`) et les mêmes labels, pour que la file
d'attente et les rôles des agents continuent de fonctionner. Ce qui change :

- **le plan est une fonction pure** (`planifier`), testée ; `--dry-run`
  l'affiche sans rien toucher ;
- chaque issue porte, dans un commentaire HTML, les trouvailles au format du
  contrat JSON (empreinte, règle, ligne, garantie, voie) : les agents lisent
  ce bloc, pas le tableau ;
- **un rejet n'est pas redemandé** : si une issue fermée « not planned »
  portait déjà toutes les empreintes actuelles d'un fichier, elle n'est pas
  recréée — le plan le signale, et il faut poser les exemptions
  (`ocots-lint exempter`) ;
- les avertissements sur les exemptions figurent dans l'issue du fichier ;
- si l'analyse échoue, rien n'est touché (sortie 2).

Deux issues possibles par fichier : `[conventions] <fichier>` pour ce qui
demande un jugement (label `conventions-candidate`), et `[nettoyer] <fichier>`
pour la voie mécanique (label `conventions-mecanique`), que la file des agents
corrige par `ocots-lint nettoyer` sans modèle, sur la branche
`ocots-lint/nettoyer/<fichier>`. Tant qu'une PR est ouverte sur cette
branche, l'issue `[nettoyer]` n'est pas recréée.

De même, une issue fermée n'est pas recréée tant qu'une PR ouverte la cite
(« Closes #N », ou « #N » dans son corps) : la PR de correction d'un agent,
ou celle de ses exemptions, attend sa relecture — les trouvailles restent
actives sur la branche de base d'ici là, ce n'est pas une nouveauté.

Les issues promues `conventions-style` ne sont jamais touchées ; un fichier
exclu par `.agents-ignore` (préfixes de chemins, `#` commente) voit sa
candidate fermée.
"""

import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import PurePath

from ocots_lint import __version__, conventions
from ocots_lint.lecture import est_ignore, lire_ignores
from ocots_lint.regles import REGISTRE, REGLES
from ocots_lint.sorties import SCHEMA_JSON
from ocots_lint.verifier import analyser

LABEL_CANDIDAT = "conventions-candidate"
LABEL_PROMU = "conventions-style"
LABEL_MECANIQUE = "conventions-mecanique"
PREFIXE_TITRE = "[conventions] "
PREFIXE_NETTOYER = "[nettoyer] "
BRANCHE_NETTOYER = "ocots-lint/nettoyer/"
RE_BLOC = re.compile(r"<!-- ocots-lint (\{.*?\}) -->", re.S)
RE_REFERENCE = re.compile(r"(?<![\w/&])#(\d+)\b")
DOC_LIMITES = "https://github.com/ocourses/lint#ce-que-loutil-garantit--et-ce-quil-ne-garantit-pas"


# ------------------------------------------------------------------ modèle

@dataclass(frozen=True)
class Famille:
    """Une sorte d'issue : quelles trouvailles, quel titre, quel label."""
    nom: str
    prefixe: str
    label: str
    mecanique: bool         # la famille prend-elle les trouvailles `mecanique` ?


CONVENTIONS = Famille("conventions", PREFIXE_TITRE, LABEL_CANDIDAT, False)
NETTOYER = Famille("nettoyer", PREFIXE_NETTOYER, LABEL_MECANIQUE, True)
FAMILLES = (CONVENTIONS, NETTOYER)


def branche_nettoyer(fichier):
    """Branche de la PR de correction mécanique d'un fichier — même calcul
    que `ocourses/agents/scripts/nettoyer-pr.sh` (contrat)."""
    return BRANCHE_NETTOYER + re.sub(r"[^A-Za-z0-9._/-]", "-", fichier)


@dataclass(frozen=True)
class Issue:
    numero: int
    titre: str
    ouverte: bool
    labels: frozenset
    corps: str = ""
    raison_fermeture: str = ""       # "NOT_PLANNED", "COMPLETED"…

    @property
    def empreintes(self):
        m = RE_BLOC.search(self.corps)
        if not m:
            return frozenset()
        try:
            bloc = json.loads(m.group(1))
            return frozenset(t["empreinte"] for t in bloc["trouvailles"])
        except (ValueError, KeyError, TypeError):
            return frozenset()


@dataclass(frozen=True)
class Action:
    genre: str          # creer, mettre_a_jour, fermer, inchangee, promue,
                        # rejet, pr_en_cours
    fichier: str
    famille: "Famille" = CONVENTIONS
    numero: int = 0
    corps: str = ""
    commentaire: str = ""
    raison: str = ""    # pour fermer : completed, not planned


@dataclass
class Plan:
    actions: list = field(default_factory=list)

    def compte(self, genre):
        return sum(1 for a in self.actions if a.genre == genre)


# ------------------------------------------------------------------ plan

def titre(fichier, famille=CONVENTIONS):
    return famille.prefixe + fichier


def corps_issue(fichier, trouvailles, avertissements, contexte_versions,
                famille=CONVENTIONS):
    """Corps d'une issue : lisible par un humain, et un bloc JSON pour les
    agents."""
    if famille.mecanique:
        entete = [
            f"**Corrections mécaniques.** Sortie de `ocots-lint verifier` "
            f"({contexte_versions}) : `ocots-lint nettoyer` sait corriger ces "
            f"lignes, avec une équivalence vérifiée (voir son aide). Aucun "
            f"modèle : la file ouvre une PR Draft sur la branche "
            f"`{branche_nettoyer(fichier)}`, à relire avant fusion.",
            "",
            "Une forme voulue s'exempte dans la source "
            "(`ocots-lint exempter`) : `nettoyer` ne touche pas une ligne "
            "exemptée.",
        ]
    else:
        entete = [
            f"**⚠️ Candidat brut, pas relu.** Sortie de `ocots-lint verifier` "
            f"({contexte_versions}) — *un signal, pas un verdict*. L'outil rate "
            f"des choses et signale parfois du correct ; zéro trouvaille ne veut "
            f"pas dire règle respectée ([garanties]({DOC_LIMITES})).",
            "",
            "**Ne pas agir sans relecture.** Un agent (`conventions-reviewer`) "
            "tranche — confirmée → `conventions-style` ; rejetée → exemption "
            "posée par `ocots-lint exempter`, pour qu'elle ne revienne pas. "
            f"Les corrections mécaniques du fichier ont leur propre issue "
            f"(`{titre(fichier, NETTOYER)}`).",
        ]
    lignes = entete + [
        "",
        "| Ligne | Règle | Garantie | Voie | Message |",
        "|---|---|---|---|---|",
    ]
    for t in sorted(trouvailles, key=lambda t: (t.ligne, t.regle)):
        message = t.message.replace("|", "\\|")
        lignes.append(f"| {t.ligne} | {t.regle} | {t.garantie} | {t.voie} "
                      f"| {message} |")
    if avertissements:
        lignes += ["", "**À revoir :**", ""]
        lignes += [f"- ligne {a.ligne} : {a.message}"
                   for a in sorted(avertissements, key=lambda a: a.ligne)]
    bloc = {"schema": SCHEMA_JSON, "fichier": fichier, "trouvailles": [
        {"empreinte": t.empreinte, "regle": t.regle, "ligne": t.ligne,
         "garantie": t.garantie, "voie": t.voie}
        for t in sorted(trouvailles, key=lambda t: (t.ligne, t.regle))]}
    lignes += ["", "---",
               "_Détecté par `ocots-lint synchroniser`._",
               f"<!-- ocots-lint {json.dumps(bloc, ensure_ascii=False)} -->"]
    return "\n".join(lignes)


@dataclass(frozen=True)
class Constat:
    """Une trouvaille non exemptée, prête pour une issue."""
    fichier: str
    ligne: int
    regle: str
    garantie: str
    voie: str
    message: str
    empreinte: str


def planifier(constats, avertissements, issues, ignores=(), versions="",
              branches_ouvertes=frozenset(), issues_citees=frozenset()):
    """Le plan : fonction pure, sans accès à GitHub ni au disque.

    constats          : trouvailles non exemptées (Constat)
    avertissements    : sorties.Avertissement, rattachés à leur fichier
    issues            : Issue existantes portant l'un des labels suivis
    branches_ouvertes : branches des PR ouvertes du dépôt
    issues_citees     : numéros d'issues cités par une PR ouverte

    Deux familles d'issues par fichier : `[conventions]` (tri, correction) et
    `[nettoyer]` (voie mécanique). Les avertissements d'exemption vont dans
    l'issue `[conventions]` du fichier, ou dans `[nettoyer]` s'il n'y a
    qu'elle.
    """
    retenus = [c for c in constats if not est_ignore(c.fichier, ignores)]
    avert_par_fichier = {}
    for a in avertissements:
        avert_par_fichier.setdefault(PurePath(a.fichier).as_posix(), []).append(a)
    fichiers_conventions = {c.fichier for c in retenus if c.voie != "mecanique"}

    plan = Plan()
    for famille in FAMILLES:
        par_fichier = {}
        for c in retenus:
            if (c.voie == "mecanique") == famille.mecanique:
                par_fichier.setdefault(c.fichier, []).append(c)
        _planifier_famille(plan, famille, par_fichier, avert_par_fichier,
                           fichiers_conventions, issues, ignores, versions,
                           branches_ouvertes, issues_citees)
    return plan


def _planifier_famille(plan, famille, par_fichier, avert_par_fichier,
                       fichiers_conventions, issues, ignores, versions,
                       branches_ouvertes, issues_citees):
    ouvertes = {i.titre: i for i in issues
                if i.ouverte and famille.label in i.labels}
    promues = ({i.titre for i in issues if i.ouverte and LABEL_PROMU in i.labels}
               if not famille.mecanique else set())
    rejetees = {}
    for i in issues:
        if (not famille.mecanique and not i.ouverte
                and i.raison_fermeture == "NOT_PLANNED" and famille.label in i.labels):
            rejetees.setdefault(i.titre, []).append(i)

    for fichier in sorted(par_fichier):
        t = titre(fichier, famille)
        if t in promues:
            plan.actions.append(Action("promue", fichier, famille))
            continue
        avert = (avert_par_fichier.get(fichier, [])
                 if not famille.mecanique or fichier not in fichiers_conventions
                 else [])
        corps = corps_issue(fichier, par_fichier[fichier], avert, versions, famille)
        if t in ouvertes:
            issue = ouvertes[t]
            genre = "inchangee" if issue.corps == corps else "mettre_a_jour"
            plan.actions.append(Action(genre, fichier, famille, issue.numero, corps))
            continue
        if famille.mecanique and branche_nettoyer(fichier) in branches_ouvertes:
            plan.actions.append(Action(
                "pr_en_cours", fichier, famille,
                commentaire=f"PR ouverte sur `{branche_nettoyer(fichier)}`"))
            continue
        liees = sorted(i.numero for i in issues if i.titre == t
                       and not i.ouverte and i.numero in issues_citees)
        if liees:
            plan.actions.append(Action(
                "pr_en_cours", fichier, famille, liees[-1],
                commentaire=f"une PR ouverte cite #{liees[-1]}"))
            continue
        actuelles = {c.empreinte for c in par_fichier[fichier]}
        deja = [i for i in rejetees.get(t, []) if actuelles <= i.empreintes]
        if deja:
            plan.actions.append(Action(
                "rejet", fichier, famille, deja[0].numero,
                commentaire=f"déjà rejeté en #{deja[0].numero}, sans exemption "
                            f"posée : `ocots-lint exempter` pour clore"))
            continue
        plan.actions.append(Action("creer", fichier, famille, corps=corps))

    for t, issue in sorted(ouvertes.items()):
        if not t.startswith(famille.prefixe):
            continue
        fichier = t[len(famille.prefixe):]
        if fichier in par_fichier:
            continue
        if est_ignore(fichier, ignores):
            plan.actions.append(Action(
                "fermer", fichier, famille, issue.numero, raison="not planned",
                commentaire=f"Cible désormais exclue par `.agents-ignore` "
                            f"(`{fichier}`). Fermeture automatique : hors "
                            f"périmètre des détecteurs."))
        else:
            plan.actions.append(Action(
                "fermer", fichier, famille, issue.numero, raison="completed",
                commentaire="Plus aucune trouvaille active de `ocots-lint` pour "
                            "cette issue sur ce fichier (corrigée, exemptée, ou "
                            "passée dans l'autre issue du fichier). Fermeture "
                            "automatique — zéro trouvaille ne certifie pas la "
                            "conformité."))


def constats_depuis(trouvailles):
    """Constat pour chaque trouvaille non exemptée."""
    garanties = {v.regle: v.garantie for v in REGISTRE}
    return [Constat(PurePath(t.fichier).as_posix(), t.ligne, t.regle,
                    garanties[t.regle], t.voie, t.message, t.empreinte)
            for t in trouvailles if not t.exemption]


def afficher(plan, depot):
    symboles = {"creer": "+", "mettre_a_jour": "~", "fermer": "x",
                "inchangee": "=", "promue": "=", "rejet": "!", "pr_en_cours": "="}
    textes = {"creer": "créer", "mettre_a_jour": "mettre à jour",
              "fermer": "fermer", "inchangee": "inchangée",
              "promue": "déjà promue conventions-style, ignorée",
              "rejet": "non recréée", "pr_en_cours": "non recréée, PR en cours"}
    for a in plan.actions:
        numero = f" #{a.numero}" if a.numero else ""
        detail = f" — {a.commentaire}" if a.genre in ("rejet", "pr_en_cours") else ""
        print(f"  {symboles[a.genre]} {textes[a.genre]}{numero} : "
              f"{titre(a.fichier, a.famille)}{detail}")
    print(f"\n{depot} : {plan.compte('creer')} à créer, "
          f"{plan.compte('mettre_a_jour')} à mettre à jour, "
          f"{plan.compte('fermer')} à fermer, {plan.compte('inchangee')} "
          f"inchangée(s), {plan.compte('promue')} promue(s), "
          f"{plan.compte('rejet')} rejet(s) sans exemption, "
          f"{plan.compte('pr_en_cours')} PR en cours.", file=sys.stderr)


# ------------------------------------------------------------ GitHub (gh)

class ErreurGitHub(Exception):
    pass


def _gh(*args, entree=None):
    try:
        r = subprocess.run(["gh", *args], input=entree, capture_output=True,
                           text=True)
    except OSError as e:
        raise ErreurGitHub(f"gh introuvable : {e}") from e
    if r.returncode != 0:
        raise ErreurGitHub(f"gh {' '.join(args[:3])} : {r.stderr.strip()}")
    return r.stdout


def lire_issues(depot):
    issues = []
    for label in (LABEL_CANDIDAT, LABEL_PROMU, LABEL_MECANIQUE):
        brut = _gh("issue", "list", "--repo", depot, "--label", label,
                   "--state", "all", "--limit", "1000", "--json",
                   "number,title,body,state,labels,stateReason")
        for i in json.loads(brut or "[]"):
            issues.append(Issue(
                i["number"], i["title"], i["state"] == "OPEN",
                frozenset(lab["name"] for lab in i.get("labels", [])),
                i.get("body") or "", i.get("stateReason") or ""))
    return issues


def lire_prs_ouvertes(depot):
    """(branches des PR ouvertes, numéros d'issues qu'elles citent)."""
    brut = _gh("pr", "list", "--repo", depot, "--state", "open", "--limit",
               "1000", "--json", "headRefName,body,closingIssuesReferences")
    branches, citees = set(), set()
    for p in json.loads(brut or "[]"):
        branches.add(p["headRefName"])
        citees.update(int(n) for n in RE_REFERENCE.findall(p.get("body") or ""))
        citees.update(r["number"] for r in p.get("closingIssuesReferences") or [])
    return frozenset(branches), frozenset(citees)


def appliquer(plan, depot):
    for label, couleur, description in (
            (LABEL_CANDIDAT, "fbca04", "Candidat brut (ocots-lint) à trier — "
                                       "pas encore un verdict"),
            (LABEL_PROMU, "d93f0b", "Infraction confirmée par un agent "
                                    "après relecture"),
            (LABEL_MECANIQUE, "0e8a16", "Corrections mécaniques (ocots-lint "
                                        "nettoyer), sans modèle")):
        try:
            _gh("label", "create", label, "--repo", depot, "--color", couleur,
                "--description", description)
        except ErreurGitHub:
            pass    # existe déjà
    for a in plan.actions:
        if a.genre == "creer":
            _gh("issue", "create", "--repo", depot,
                "--title", titre(a.fichier, a.famille),
                "--label", a.famille.label, "--body-file", "-", entree=a.corps)
        elif a.genre == "mettre_a_jour":
            _gh("issue", "edit", str(a.numero), "--repo", depot,
                "--body-file", "-", entree=a.corps)
        elif a.genre == "fermer":
            _gh("issue", "comment", str(a.numero), "--repo", depot,
                "--body-file", "-", entree=a.commentaire)
            _gh("issue", "close", str(a.numero), "--repo", depot,
                "--reason", a.raison)


def depot_courant():
    if os.environ.get("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    return _gh("repo", "view", "--json", "nameWithOwner",
               "-q", ".nameWithOwner").strip()


# ------------------------------------------------------------------ main

def _options(argv):
    options = {"dry_run": False, "depot": None, "ignore": ".agents-ignore",
               "racines": []}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--dry-run":
            options["dry_run"] = True
        elif a in ("--depot", "--ignore"):
            if i + 1 >= len(argv):
                raise ValueError(f"{a} attend une valeur")
            options[a[2:]] = argv[i + 1]
            i += 1
        elif a.startswith("-"):
            raise ValueError(f"option inconnue : {a}")
        else:
            options["racines"].append(a)
        i += 1
    for r in options["racines"]:
        if not os.path.exists(r):
            raise ValueError(f"chemin inconnu : {r}")
    return options


def main(argv):
    try:
        options = _options(argv)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2

    try:
        trouvailles, avertissements = analyser(options["racines"] or ["."],
                                               sorted(REGLES))
    except Exception as e:  # l'analyse a échoué : ne rien toucher
        print(f"analyse impossible, aucune issue touchée : {e}", file=sys.stderr)
        return 2

    version_conv = (conventions.version("conventions")
                    if os.path.isdir("conventions") else None)
    versions = f"ocots-lint {__version__}" + (
        f", conventions {version_conv}" if version_conv else "")

    try:
        depot = options["depot"] or depot_courant()
        issues = lire_issues(depot)
        branches, citees = lire_prs_ouvertes(depot)
        plan = planifier(constats_depuis(trouvailles), avertissements, issues,
                         lire_ignores(options["ignore"]), versions,
                         branches, citees)
        afficher(plan, depot)
        for a in avertissements:
            print(f"{a.fichier}:{a.ligne}: [ocots-lint] {a.message}", file=sys.stderr)
        if not options["dry_run"]:
            appliquer(plan, depot)
    except ErreurGitHub as e:
        print(f"GitHub : {e}", file=sys.stderr)
        return 2
    return 0
