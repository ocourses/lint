<!-- LTeX: language=fr-FR -->

# `ocots-lint` — vérifier les conventions de rédaction des cours

Outil d'analyse des sources LaTeX des cours `ocourses`. Il outille les règles
de [`ocourses/conventions`](https://github.com/ocourses/conventions)
(comment on **rédige**) sur des documents composés avec
[`latex-template`](https://github.com/ocots/latex-template)
(comment on **compose**).

| Dépôt | Question à laquelle il répond |
|---|---|
| `latex-template` | quelle commande, quel environnement, quel rendu ? |
| `ocourses/conventions` | quel texte autour, dans quel ordre, avec quelles notations ? |
| `ocots-lint` (ici) | le document respecte-t-il ces règles, et avec quelle garantie ? |

**Pour les cours en LaTeX seulement**, qui suivent la version 2 des conventions
(branche [`v2`](https://github.com/ocourses/conventions/tree/v2)). Un cours en Quarto suit
la version 3, et son moteur, [`doc-engine`](https://github.com/ocots/doc-engine), vérifie
ses sources à la construction : `ocots-lint` ne lit pas les fichiers `.qmd`.

> **État : `v0.13.1`.** Garanties, exemptions, empreintes, contrat JSON,
> `synchroniser`, `comparer`, vérification des PR, lecture par arbre
> syntaxique, vocabulaire lu dans le template, labels et renvois croisés
> sur tout le cours, extraction pour les règles de jugement (polycopié, TD, examens), exclusions
> `.agents-ignore` partout, règles des sites (`WEB*`) listées hors de l'outil. Voir la [roadmap](.agents/roadmap/README.md).

---

## Utilisation

Sans installation, depuis la racine d'un cours :

```bash
uvx --from git+https://github.com/ocourses/lint ocots-lint verifier
uvx --from git+https://github.com/ocourses/lint ocots-lint verifier P2 poly/
uvx --from git+https://github.com/ocourses/lint ocots-lint verifier --list
uvx --from git+https://github.com/ocourses/lint ocots-lint verifier --mesure poly/
uvx --from git+https://github.com/ocourses/lint ocots-lint couverture
uvx --from git+https://github.com/ocourses/lint ocots-lint couverture --support td
uvx --from git+https://github.com/ocourses/lint ocots-lint extraire --exercices
uvx --from git+https://github.com/ocourses/lint ocots-lint nettoyer C4 poly/              # aperçu
uvx --from git+https://github.com/ocourses/lint ocots-lint nettoyer C4 poly/ --appliquer  # écrit
```

`verifier` **analyse** ; `nettoyer` **modifie**, et seulement pour les
corrections dont l'équivalence est vérifiée (`~:`, guillemets si `csquotes`
est chargé). Après `--appliquer` : recompiler, relire le diff, commiter à
part.

**Fichiers exclus.** Le parcours d'un dossier saute `template/`,
`conventions/`, `build/`, et les préfixes de chemins listés dans
`.agents-ignore` à la racine du cours (un par ligne, `#` commente), par
exemple `attic/` pour des documents rangés. Ce fichier est le même que pour
`synchroniser` et les détecteurs d'`ocourses/agents`. Un fichier, ou un
dossier, nommé explicitement en argument reste vérifié :
`ocots-lint verifier attic/`.

Épingler une version : `git+https://github.com/ocourses/lint@v0.13.1`.

Sortie `1` s'il y a au moins une infraction, `2` pour un argument inconnu,
`0` sinon — utilisable en CI.

## Ce que l'outil garantit — et ce qu'il ne garantit pas

Un vérificateur peut se tromper de deux façons :

- **faux positif** — il signale du correct (mesure : la *précision*) ;
- **faux négatif** — il rate une infraction (mesure : le *rappel*).

Zéro trouvaille ne veut donc pas dire règle respectée. Chaque vérificateur
déclare sa **garantie** :

| Garantie | Ce qu'elle promet |
|---|---|
| `exact` | aucun faux négatif ni faux positif connu dans le périmètre déclaré |
| `heuristique` | une trouvaille est presque toujours une infraction, mais l'outil en rate |
| `signal` | une trouvaille dit *où regarder* ; elle n'est pas forcément une faute |
| `mesure` | compte, ne bloque jamais (`--mesure`) |

`ocots-lint couverture` liste chaque règle des conventions du cours
(`./conventions`) avec sa garantie, ou « non outillée ». Il sort `2` si
l'outil cite une règle que ces conventions ne connaissent pas.

Pour savoir ce que l'outil peut réellement conclure sur un support précis,
ajouter `--support commun|poly|slides|td|exam|site`. Le support inclut les règles
communes (`C*`) et ses règles propres : par exemple, `--support td` affiche
les `C*` et `TD*`, pas les règles `P*`, `SL*` ou `EX*`. Un sujet d'examen
suit aussi les règles des TD (`exam.md` les a pour prérequis) : `--support
exam` affiche les `C*`, `TD*` et `EX*`. Le résumé distingue
les règles vérifiées, mesurées seulement et non outillées. Une absence de
trouvaille sur un TD ne signifie donc pas qu'une règle `TD*` a été vérifiée.

Les règles des sites web (`WEB*`, `site.md`) ne sont pas vérifiées par cet
outil mais par le socle `site-kit`, dans `npm test` de chaque cours
([décision 0008](.agents/roadmap/decisions/0008-site.md)) : `couverture` les
liste « hors ocots-lint » (`--support site` pour elles seules) et les compte à
part ; le « Vérifié par » de chaque règle dit ce qui la contrôle.

Chaque limite connue
d'un vérificateur est écrite comme un **test attendu en échec**
([`tests/fixtures/*/limites/`](tests/fixtures/)) : la liste de ce que l'outil
rate est lisible, et le jour où il ne le rate plus, le test le signale.

**Lecture des sources.** C4, C5, P2 et P3 lisent un arbre syntaxique
(`pylatexenc`) : ils ne regardent que la prose, jamais les commentaires, les
formules ou les verbatims. Un fichier que l'analyse refuse (du LaTeX qu'elle
ne sait pas lire) est lu par des masques de secours, et `verifier` le dit par
un avertissement avec la position de l'erreur. P5 et C6 lisent le texte par
masques.

**Tout le cours pour C5.** Un label ne se pose que si l'objet est cité
(C5, P12) : C5 lit les renvois (`\ref`, `\eqref`, `\cref`…) dans **tout
le dossier courant** — polycopié, TD, transparents, examens —, quel que soit
le périmètre donné ; seuls les labels signalés s'y limitent. Lancer
`verifier` depuis la racine du cours.
C5 vérifie aussi que le préfixe d'un label nomme son objet (`thm:` pour
un théorème) : la table est celle de C5, lue dans `conventions/communes.md`
du cours, sinon dans une copie embarquée (conventions antérieures, avec un
avertissement).

**Vocabulaire du template.** L'outil ne connaît aucun nom d'environnement :
il lit `template/vocabulaire.json` dans le dossier courant — le template que
le cours épingle (`latex-template` ≥ `v1.2.0`) — et chaque règle
désigne des *familles* (une boîte, une remarque, un exemple…). Un
environnement ajouté au template est vu dès que le cours monte de version.
À défaut, l'outil lit sa copie embarquée ; il le dit sur la sortie d'erreur
si le cours a un `template/` sans vocabulaire (template plus ancien, ou
sous-module non initialisé). Un vocabulaire illisible arrête la commande
(sortie `2`). Un transparent se reconnaît à sa classe (`beamer`), ou à son
dossier `slides/` s'il n'en déclare pas.

### Exempter une trouvaille justifiée

Une trouvaille relue et jugée correcte s'exempte dans la source, **avec sa
raison** :

```latex
\end{theorem} % ocots-lint: ignore P2 — la proposition en est un corollaire immédiat

% ocots-lint: ignore P5 — quatre vrais apartés, relus avec l'auteur
\begin{remark}
```

- En fin de ligne, la directive couvre sa ligne. Seule sur sa ligne, elle
  couvre la prochaine ligne qui n'est pas un commentaire seul : on peut en
  empiler plusieurs.
- Sans raison, elle est ignorée et signalée.
- Une directive qui n'exempte plus rien est signalée : pas d'exemption morte.
- `verifier --sans-exemptions` montre tout, pour une revue des exemptions.

Pour poser une exemption sans rien toucher d'autre, par exemple depuis un
agent :

```bash
ocots-lint exempter poly/ch1.tex:42 P2 "la proposition en découle"
ocots-lint exempter poly/ch1.tex@3f9a0c2e71b84d55:0 P2 "…"   # par empreinte
git diff | ocots-lint exempter --controler -                 # le diff n'ajoute que des directives ?
```

`exempter` ajoute une seule ligne de commentaire au-dessus de la trouvaille,
refuse s'il n'y a pas de trouvaille active à cet endroit ou si la ligne est
dans un verbatim, et vérifie après coup que la trouvaille a disparu.

### Dans la CI d'un cours

Sur une PR, ne signaler **que ce qui est nouveau** par rapport à la branche
de base (par empreinte), en annotations dans la PR — quelques secondes, sans
licence, même sur un dépôt privé :

```yaml
# .github/workflows/conventions-pr.yml du cours
on:
  pull_request:
    paths: ["**.tex"]
jobs:
  conventions:
    uses: ocourses/lint/.github/workflows/verifier-pr.yml@v0.5.1
    with:
      runs-on: '["self-hosted"]'   # facultatif, voir ci-dessous
```

Runner : l'entrée `runs-on` si elle est renseignée. Sinon, la variable
`OCOURSES_RUNNER` du dépôt appelant, qu'`ocourses/agents` (`bin/runner-switch`)
pose pour basculer les dépôts privés sur le runner Occidata quand le quota de
minutes GitHub est épuisé. Sinon, `ubuntu-latest`.

À la main : `ocots-lint verifier --nouvelles origin/main`. Retirer une
exemption fait réapparaître la trouvaille. La révision de base est lue avec
ses sous-modules (`template/`…) à leur commit épinglé, quand ce commit est
présent dans le sous-module local.

Formats : `--format github` (annotations de workflow), `--format json`
(pour un script ou un agent — voir ci-dessous) et `--format sarif`
(SARIF 2.1.0, pour le *code scanning* de GitHub — gratuit sur un dépôt
public seulement). Une trouvaille exemptée figure en SARIF comme
suppression, avec sa raison.

### Avant une montée de version : `comparer`

```bash
OL=git+https://github.com/ocourses/lint
uvx --from $OL@v0.13.0 ocots-lint verifier --format json > avant.json
uvx --from $OL@v0.13.1 ocots-lint verifier --format json > apres.json
ocots-lint comparer avant.json apres.json
```

Trouvailles apparues et disparues (par empreinte), bilan par règle, et les
issues que `synchroniser` créera ou fermera. Sortie `1` s'il y a un
changement, comme `diff`.

### Les issues du cours : `synchroniser`

```bash
ocots-lint synchroniser --dry-run    # le plan des issues, sans rien toucher
ocots-lint synchroniser              # l'applique (gh, dépôt courant ou --depot)
```

Deux issues possibles par fichier : `[conventions] <fichier>` (label
`conventions-candidate`, mêmes titres que l'ancien détecteur des agents)
pour ce qui demande un jugement, et `[nettoyer] <fichier>` (label
`conventions-mecanique`) pour ce que `nettoyer` sait corriger — la file des
agents en fait une PR sans modèle, sur la branche
`ocots-lint/nettoyer/<fichier>`. Chaque trouvaille porte sa **voie** :

| Voie | Quand | Qui s'en occupe |
|---|---|---|
| `mecanique` | `nettoyer` sait la corriger à cette ligne (guillemets : si `csquotes` est chargé) | `ocots-lint nettoyer`, sans modèle |
| `correction` | garantie `exact` | l'agent de correction, sans tri |
| `tri` | garantie `heuristique` ou `signal` | l'agent de tri, puis correction ou exemption |

Une issue fermée « not planned » qui portait déjà toutes les empreintes
actuelles d'un fichier n'est pas recréée : le rejet n'est pas redemandé, et
le plan rappelle de poser les exemptions. Si l'analyse échoue, rien n'est
touché.

### Pour juger : `extraire`

P1, P3, P4 et P7 demandent un jugement : aucun vérificateur ne les tranche.
`extraire` donne le matériau, sans verdict — chaque boîte du polycopié avec
sa section (titres résolus, fichiers inclus suivis), son label et ses
citations dans tout le cours, le paragraphe qui l'amène, sa preuve, et le
paragraphe qui suit l'unité énoncé-preuve :

```bash
ocots-lint extraire > boites.json            # le polycopié (poly/)
ocots-lint extraire poly/mainmatter/ch1.tex  # un chapitre
```

Un résultat cité depuis un autre fichier (`citations.ailleurs`) est le cas
de P1 ; une boîte suivie d'un titre de section, sans reprise, le signal de
P4.

La **carte des sections** (`sections`), pour P7 : chaque chapitre, section,
sous-section dans l'ordre de lecture (fichiers inclus suivis, groupes et
environnements comme `appendix` traversés), avec son ouverture — texte avant
le premier objet, environnements de structure du template (introduction de
chapitre), `\minitoc` —, la suite de ce qu'elle contient (boîtes, preuves,
figures, texte, sous-sections), les hypothèses posées, et ce qui la termine.

Un fichier que l'analyse refuse n'est pas extrait : il est signalé, avec le
nombre de boîtes ou de titres manquants.

**Les TD et les examens** : `extraire --exercices`, pour les règles de
jugement `TD4`–`TD6`, `EX1`, `EX2`, `EX4`–`EX6`. Chaque exercice avec son
label, ses `points`, son texte d'intro, ses questions numérotées comme le
document les compose (2, 2.1), le corrigé rattaché à chacune et sa place
(après la question, dans la question, à l'exercice), le nombre de lignes de
chaque corrigé (calibrage, `TD6`), et ses renvois avec le fichier qui
définit leur cible (`null` : le renvoi ne résout pas, `EX1`) ; chaque
document avec son mode `solutions=`, ses champs d'examen (`\duree`…) et ce
qu'il inclut ; les consignes et les parties là où elles sont écrites (`EX2`,
`EX4`) ; les corrigés hors de tout exercice.

```bash
ocots-lint extraire --exercices > exercices.json   # td/ et exams/
ocots-lint extraire --exercices td/td1/            # un TD
```

### Le contrat JSON

`verifier --format json` est **le** format à lire pour un programme : la
sortie texte est faite pour un humain. Il porte un numéro de schéma
(`"schema": 1`), et le schéma est publié avec le paquet
([`schemas/verifier-1.schema.json`](src/ocots_lint/schemas/verifier-1.schema.json)).
Un champ ajouté reste compatible ; un changement incompatible crée un
schéma 2.

`extraire` a son propre contrat, publié de même
([`schemas/extraire-1.schema.json`](src/ocots_lint/schemas/extraire-1.schema.json)) :
ce que chaque champ décrit, et qu'aucun n'est un verdict. `extraire
--exercices` a le sien
([`schemas/extraire-exercices-1.schema.json`](src/ocots_lint/schemas/extraire-exercices-1.schema.json)),
qui évolue indépendamment.

Chaque trouvaille porte une **empreinte** (`3f9a0c2e71b84d55:0`), son
identité indépendante du numéro de ligne : la règle, le fichier, la ligne
signalée et ses voisines non vides, commentaires retirés. Ajouter des lignes
ailleurs, ou une exemption au-dessus, ne la change pas. La sortie JSON porte
aussi les avertissements sur les exemptions (sans raison, inutiles).

---

## Développement

```bash
uv sync                      # environnement de développement
uv run pytest                # tests unitaires et de non-régression
uvx ruff check               # style
```

Voir [`AGENTS.md`](AGENTS.md) pour la méthode de travail, et
[`tests/README.md`](tests/README.md) pour écrire une fixture.

## Versions

`ocots-lint` suit [SemVer](https://semver.org/lang/fr/) :

| | Ce qui la fait monter |
|---|---|
| **majeur** | CLI ou format de sortie incompatible |
| **mineur** | nouveau vérificateur, nouvelle option, nouvelle garantie |
| **correctif** | correction d'un faux positif ou d'un faux négatif |

Tant que la version est en `0.x`, la CLI peut encore changer d'un mineur à
l'autre. Chaque version est un tag `vX.Y.Z` avec son entrée dans
[`CHANGELOG.md`](CHANGELOG.md).

Publier une version : une PR `chore(release): vX.Y.Z` où « Non publié » devient
`## vX.Y.Z — date` et où `pyproject.toml` porte la version ; sa fusion suffit. Le
workflow `release.yml` vérifie la version du paquet, puis l'action commune
`ocots/agent-rules/actions/release` pose le tag sur le commit de merge et crée la
release, avec la section du CHANGELOG pour notes. Aucun tag à la main.

### Relais vers `ocourses/conventions`

La release créée (`release.yml`), le même workflow ouvre ensuite,
dans [`ocourses/conventions`](https://github.com/ocourses/conventions), sur la branche `v2`
(celle des cours en LaTeX, les seuls que l'outil vérifie), la PR qui passe
`OCOTS_LINT_VERSION` de `bin/ocots-lint` à cette version et ouvre une entrée du
`CHANGELOG` (`scripts/relais-conventions`, testé). Ce qui reste à faire à la main, et quand :
avant de fusionner, attendre la CI et relire l'entrée ; après, choisir la version des
conventions dans leur PR `chore(release)`, elle aussi sur `v2` (la PR du bot n'en porte
aucune) : sa fusion publie la version.

Le job `relais` est **sauté** tant que la GitHub App n'est pas configurée : la release n'en
dépend jamais. Pour l'activer, sur ce dépôt :

| Réglage | Valeur |
|---|---|
| variable `RELAIS_APP_ID` | l'identifiant de l'App |
| secret `RELAIS_APP_KEY` | sa clé privée (`.pem`) |

L'App est installée sur `ocourses/conventions` avec les permissions **Contents** et **Pull
requests** en écriture, et rien d'autre. Un jeton d'App fait tourner la CI de la PR ouverte
(`github.token` ne le ferait pas) et n'expire pas : rien à ajouter à `secrets-expiry.txt`.

## Licence

[MIT](LICENSE).
