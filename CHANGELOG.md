<!-- LTeX: language=fr-FR -->

# Journal des versions

Format : une section par version, la plus récente en haut. La section
« Non publié » reçoit les changements au fil des PR ; elle devient
`## vX.Y.Z — AAAA-MM-JJ` dans la PR de version, dont la fusion publie la version.

---

## v0.13.2 — 2027-01-01

### Modifié

- **`couverture` avec des conventions en version 3** : elle s'arrête (sortie 2) et dit que `ocots-lint` sert aux cours en LaTeX, en version 2, et que `doc-engine` vérifie les cours en Quarto. Elle affichait « 0 règles ». Rien ne change avec la version 2. Le README dit aussi que l'outil ne lit pas les `.qmd` (#105).
- **Relais vers `ocourses/conventions`** : la PR vise la branche `v2`, celle des cours en LaTeX, et non plus `main`, qui passera à la version 3.

---

## v0.13.1 — 2026-12-24

Aucun changement pour les documents vérifiés : seul le relais de publication vers `ocourses/conventions` est réparé.

### Corrigé

- **Relais vers `ocourses/conventions`** : il crée la section « Non publié » du journal des conventions quand elle manque, ce qui est le cas juste après la publication d'une de leurs versions. Il échouait, et la v0.13.0 n'y a pas été relayée.

---

## v0.13.0 — 2026-12-24

Le corrigé d'un cours au template v1.16.0 ou plus est de nouveau reconnu : une montée peut **faire apparaître** des trouvailles de `TD8`.
Le dépôt a changé de nom : un cours qui appelle `verifier-pr.yml` doit écrire `uses: ocourses/lint/…`.

### Modifié

- **CI** : `actionlint` vérifie les workflows à chaque PR (un workflow invalide, dont `verifier-pr.yml` que les cours réutilisent, échoue ici). La directive `shellcheck` de `verifier-pr.yml` est corrigée : sa justification suit un `#`, plus un tiret (SC1125).

- **Publication d'une version** : fusionner la PR de version suffit ; le workflow `release.yml` appelle l'action commune `ocots/agent-rules/actions/release@v0.7.0`, qui pose le tag sur le commit de merge et crée la release. Plus de tag poussé à la main ; le relais vers `ocourses/conventions` lit les notes de la release créée. La copie de `notes-de-version` est retirée : elle avait divergé des autres (elle prenait la section `v1.2.1-rc.1` pour `v1.2.1`).

- **Socle des sites** : `ocots-site` s'appelle désormais `site-kit` ; le README et `couverture` suivent.
- **Dépôt renommé** : `ocourses/ocots-lint` s'appelle désormais `ocourses/lint` (ocots/agent-rules#2). Les adresses suivent : `uvx --from git+https://github.com/ocourses/lint`, l'appel `uses: ocourses/lint/.github/workflows/verifier-pr.yml@…` (un `uses:` **ne suit pas** la redirection : un cours doit changer son appel), le `$id` des schémas, `informationUri` de la sortie SARIF. La commande `ocots-lint` et le paquet `ocots_lint` gardent leur nom.
- **Conventions renommées** : le dépôt des conventions est désormais `ocourses/conventions`. Le sous-module, le clone du workflow `amont`, le workflow `release` (le jeton d'App est limité au dépôt **par son nom** : `repositories: conventions`, sans quoi la PR de relais échouerait) et les liens des règles (`DEPOT`) suivent. La ligne d'en-tête de `couverture` dit `Conventions : ocourses/conventions vX.Y.Z` (ocots/agent-rules#2).
- **Template renommé** : le dépôt du template est désormais `ocots/latex-template` (ocots/agent-rules#2). Le sous-module de test prend la nouvelle URL et le dossier `tests/amont/latex-template` (c'était `tests/amont/ocots-latex-template`), sur le même tag ; le workflow `amont`, `tests/README.md` et le README suivent. Outil inchangé.
- **Vocabulaire du template v1.19.0** : la copie embarquée suit `vocabulaire.json`
  de v1.19.0, dont la famille `corrige` qui accueille `correction` et ses alias
  depuis le template v1.16.0. Le corrigé est reconnu par sa famille — un cours
  qui ajoute un environnement à `corrige` dans son template est vu sans toucher
  à l'outil — et par son nom canonique pour un cours épinglant un template
  antérieur. Sans ce relais, `TD8` et `extraire --exercices` ne voyaient plus
  les corrigés d'un cours à jour.

### Ajouté

- **Règles communes** : `AGENTS.md` dit la langue du dépôt, le sous-module `rules/` apporte les règles de l'auteur, et la CI les vérifie.

- **Licence** : MIT ([`LICENSE`](LICENSE)).

---

## v0.12.0 — 2026-11-29

C5 lit `\externaldocument` (labels d'un document compagnon, comme les Compléments cités depuis
le poly) ; quatre vérificateurs s'ajoutent (`TD8`, `TD3`, `EX3`, `SL8`) ; `extraire --exercices`,
`couverture --support exam` et le support d'un fichier complètent l'outillage. Une montée depuis
v0.11.0 peut **faire apparaître** des trouvailles de `TD8`, `TD3`, `EX3` et `SL8` (voir leurs entrées).

- **`C5` lit `\externaldocument`** : un renvoi `\ref{comp-chap:x}`, préfixé par
  `\externaldocument[comp-]{…}`, cite aussi `chap:x` de l'autre document. Un label d'un
  document compagnon (Compléments cités depuis le poly) n'est plus signalé « jamais cité ».
- **Relais : la liste de la PR dit quand** (#27) : « Avant de fusionner » (CI, relire l'entrée) et
  « Après la fusion » (la version se choisit dans la PR `chore(release)` des conventions, le tag
  se pose sur son merge). Elle mêlait les deux.
- **`TD8` vérifiée** (`exact`, S8.1, #70) : une `correction` hors de tout `exercise`, ou
  imbriquée dans une `question` sans suivre la sous-question qu'elle corrige, est signalée,
  dans les TD et les examens. Une montée **fait apparaître** ces trouvailles : automatique 9
  (corrigés posés après `\end{exercise}` dans quatre sujets), mesure-integration,
  calcul-differentiel-edo et la démo 0.
- **`TD3` vérifiée** (`heuristique`, S8.2, #70) : dans les TD et les examens, un `enumerate`
  posé directement dans un `exercise` (il numérote les questions), un numéro de question saisi
  à la main en tête de ligne (« 1) », « 2. », `\textbf{3.}`), un titre libre passé en en-tête
  (`\begin{exercise}[Fourier]`). Un corrigé n'est pas lu. Une montée **fait apparaître** :
  mesure-integration 18 (`enumerate` dans les exercices de neuf sujets), automatique 3 (un
  `enumerate` dont chaque item porte son corrigé, dans une question), les autres cours 0.
  Limite connue : un `enumerate` de données dans l'intro (`TD3/limites/`).
- **`EX3` vérifiée** (`heuristique`, S8.3, #70) : un barème écrit dans le texte d'un sujet
  (`\begin{exercise}(7 points)`, « barème prévisionnel : 8 points », « (1 point) » devant une
  question) au lieu de la clé `points=`. Ni le préambule ni une `correction` (répartition par
  question, `EX6`) ne sont lus ; « 3 points d'intersection », « points fixes » sont écartés.
  Une montée **fait apparaître** : automatique 53 (sujets 2014–2023, dont `archive/`),
  mesure-integration 17, calcul-differentiel-edo 0. Limite connue : des points d'une figure
  (`EX3/limites/`).
- **`SL8` vérifiée** (`heuristique`, S8.4, #70) : dans un transparent, une couleur en dur
  posée dans une diapositive (`\textcolor{red}`, `{\color{blue!20} …}`, y compris dans une
  légende ou une formule) et un réglage de thème après `\begin{document}` (`\usetheme`,
  `\setbeamercolor`, `\definecolor`…). Une couleur du thème (`\ocotscolor{…}`) et
  `\slidecolor` ne sont pas signalées. Une montée **fait apparaître** : automatique 1 (un
  `\color{red}` dans une formule de `td/td4/slides-td4-rk.tex`), les autres cours 0.
- **`extraire --exercices`** (S8.5, #70) : l'inventaire des exercices des TD et des examens,
  sans verdict, pour les règles de jugement `TD4`–`TD6`, `EX1`, `EX2`, `EX4`–`EX6` : questions
  numérotées, corrigés rattachés et leur place, `points`, intro, renvois et leur cible ;
  documents (`solutions=`, champs d'examen), consignes, parties. Nouveau contrat publié,
  `schemas/extraire-exercices-1.schema.json`. Exhaustif sur les quatre cours : 191 exercices et
  293 corrigés, autant que comptés indépendamment.
- **`couverture --support exam`** liste aussi les `TD*` (S8.6) : `exam.md` a `td.md` pour
  prérequis, et `TD3`, `TD8` lisent les sujets.
- **Support d'un fichier** (S8.0) : lu par sa classe, sinon par son dossier le plus proche
  (`slides/`, `td/`, `exams/`), sinon le polycopié. Un fichier rangé sous `slides/` puis
  sous `td/` est un TD, plus un transparent. Aucun écart au corpus.
- Un fichier que l'analyse refuse : l'avertissement dit aussi les règles qu'il saute (règles
  sans repli : `TD8`), et ne cite que les règles qui valent pour son support.
---

## v0.11.0 — 2026-10-27

C4 vérifie le niveau des renvois (règle de C4 des conventions, ocots-conventions#50), et
les releases ouvrent la PR de montée dans `ocots-conventions`. Une montée depuis v0.10.0
peut **faire apparaître** des trouvailles C4 : un `Section~\ref{ssec:…}` (avant correction : mesure-integration
7, calcul-differentiel-edo : 4, automatique : 0). Elle fait disparaître le faux positif
« en bas de casse » sur `Sous-section~\ref{…}`.

- **C4 : le mot du renvoi nomme le niveau de la cible** (#85) : `Section~\ref{ssec:…}` et
  `Sous-section~\ref{sec:…}` sont signalés ; le préfixe du label (table de C5) décide du mot.
  Seul `\ref` est lu : `\cref` et `\autoref` posent le mot eux-mêmes. `labels.Renvoi` porte le
  mot de niveau écrit avant le renvoi (`niveau`).
- **C4 : `Sous-section~\ref{…}` n'est plus signalé « en bas de casse »** : la forme correcte
  contenait le mot `section` en minuscules.
- **Relais vers `ocots-conventions`** (#27) : `release.yml` ouvre, après la release, la PR qui
  monte `OCOTS_LINT_VERSION` et ouvre une entrée du `CHANGELOG` des conventions
  (`scripts/relais-conventions`). Sauté sans GitHub App (variable `RELAIS_APP_ID`) ; la
  release n'en dépend pas. Mise en place : README, « Relais vers `ocots-conventions` ».

---

## v0.10.0 — 2026-10-27

Deux règles des conventions v2.10.0 sont outillées (SL4 pour P2 dans les
transparents, P7 en mesure) et `couverture` lit `site.md`. Une montée depuis
v0.9.0 peut **faire disparaître** des trouvailles P2 dans les transparents ;
elle n'en fait pas apparaître.

- `couverture` lit `site.md` quand les conventions l'ont : les règles `WEB*`
  sont listées « hors ocots-lint » et comptées à part ; `--support site` les
  liste seules. Elles sont vérifiées par le socle `ocots-site` (décision 0008,
  #78). Le paragraphe sur `--support`, en double dans le README, n'y est plus
  qu'une fois.
- P2 n'est plus signalée entre deux boîtes sous une diapositive titrée d'un
  transparent (`slide{titre}`, `frame{titre}` ou `\frametitle`) ; les frames
  nues restent contrôlées selon SL4 (#74, conventions#34).
- `verifier --mesure` repère désormais le motif P7 d'un `\chapter*` ajouté à
  la table des matières sans `\adjustmtc` immédiatement après
  `\addcontentsline`. C'est une mesure non bloquante, avec fixtures positive et
  négative (#73, conventions#36).
- `couverture --support commun|poly|slides|td|exam` limite le tableau et le
  résumé aux règles applicables au support ; le résumé distingue vérifiées,
  mesurées seulement et non outillées (#79).
- Limite connue de P2 : un transparent que l'analyse refuse n'est plus contrôlé
  par le repli du polycopié (il donnait des faux positifs sur `slide{titre}`) ;
  ce trou n'est pas signalé par `verifier` (#74).

---

## v0.9.0 — 2026-10-07

`.agents-ignore` vaut désormais pour toutes les commandes, pas seulement
pour `synchroniser` : un document rangé (`attic/`, `archived/`) ne produit
plus de trouvailles. Sur les quatre cours, seul `calcul-differentiel-edo`
exclut quelque chose (`attic/`) : ses autres trouvailles sont identiques.

### Changé

- **`.agents-ignore` respecté par toutes les commandes** (#75) : jusqu'ici,
  seul `synchroniser` le lisait, et `verifier` lancé sans argument parcourait
  aussi les documents rangés (`attic/`, `archived/`). Le parcours des
  racines (`lecture.sources`) saute désormais ses préfixes, pour `verifier`
  (et donc `verifier-pr.yml`), `nettoyer`, `--mesure` et `extraire`. Un
  fichier ou un dossier nommé explicitement reste lu. Effet de bord voulu :
  C5 et P12, qui croisent les labels de tout le cours, ne voient plus ceux des
  fichiers exclus. Mesuré sur `calcul-differentiel-edo` (`attic/` exclu) :
  180 trouvailles en moins, toutes sous `attic/` ; les 60 autres sont
  identiques.

---

## v0.8.0 — 2026-10-01

Extraction pour les règles de jugement (sprint S7, décision 0007) :
**nouvelle commande `extraire`**, qui prépare la relecture de P1, P3, P4 et
P7 sans rien juger — les boîtes du polycopié et la carte des sections, en
JSON, avec leur propre contrat (`schemas/extraire-1.schema.json`).
`verifier` est inchangé : sur les quatre cours du corpus, les 457
trouvailles restent identiques, empreintes et messages compris. Éprouvée
par le rôle `judgment-reviewer` d'`ocourses/agents`, en local puis sur
Albert (journal dans `.agents/roadmap/sprints/S7-extraction.md`). Les
conventions `≥ v2.7.0` y renvoient.

- **Contrat d'`extraire`** (S7.3) : schéma JSON publié avec le paquet
  (`schemas/extraire-1.schema.json`) — chaque champ des boîtes et de la
  carte des sections décrit, aucun verdict. Testé comme celui de
  `verifier` : sortie validée contre le schéma et comparée à une référence
  (`tests/contrat/extraction.json`). Les extractions des trois polycopiés
  réels y sont conformes.
- **`extraire` : la carte des sections** (S7.2), pour P7 et P4 en fin de
  section — chaque titre dans l'ordre de lecture (fichiers inclus, groupes
  `{…}` et environnements comme `appendix` traversés), son ouverture (texte,
  introduction de chapitre, `\minitoc`), son contenu, ses hypothèses, ce qui
  la termine. Titres extraits = titres comptés indépendamment, fichier par
  fichier (mesure 88, calcul-diff 93 + 1 dans un fichier refusé, signalé,
  automatique 30). Un paragraphe fait de commandes seules (`\clearpage`)
  n'est plus du texte, ni en amorce ni en reprise.
- **`ocots-lint extraire`** (S7.1, décision 0007) : l'inventaire des boîtes
  du polycopié, en JSON, pour juger P1, P3 et P4 sans relire le fichier
  entier — empreinte, famille, section (titres posés par `\def` résolus,
  contexte hérité du fichier qui inclut), label et citations dans tout le
  cours, paragraphe d'amorce, preuve (rattachée par-dessus une note ou un
  `\index`), paragraphe de reprise, et ce qui précède et suit. **Aucun
  verdict.** Sur les trois polycopiés : 260, 213 et 77 boîtes, autant que
  d'ouvertures comptées indépendamment ; en 1 à 2,5 s. `verifier` inchangé.
---

## v0.7.0 — 2026-09-30

Labels et renvois (sprint S6) : **nouvelle règle C5**, croisée sur tout le
cours. Un label jamais cité nulle part (polycopié, TD, transparents,
examens), un préfixe qui ne nomme pas l'objet étiqueté (table lue dans les
conventions), une hypothèse citée par `\ref` au lieu de `\eqref`. Contrat
inchangé (JSON au schéma 1, sortie texte, codes de sortie) ; une règle de
plus. Sur les quatre cours du corpus : 252 → 457 trouvailles, toutes les
205 nouvelles en C5 et relues ; aucune trouvaille existante ne change
d'empreinte ni de message (journal dans
`.agents/roadmap/sprints/S6-journal.md`). À lancer depuis la racine du
cours. Les conventions `≥ v2.6.0` donnent la table des préfixes ; avant,
l'outil lit sa copie embarquée et le dit sur la sortie d'erreur.

- **C5 : hypothèse citée par `\ref`** (S6.4) — une hypothèse (famille
  `hypothese` du vocabulaire, alias compris) se cite avec `\eqref`, qui la
  rend « (H1) ». Signalé à l'endroit du renvoi. Aucun cas au corpus : la
  règle verrouille l'usage.
- **Vocabulaire embarqué à jour du template `v1.5.0`** (`ancienne_syntaxe`) :
  pour un cours dont le template n'a pas encore `vocabulaire.json`, les
  labels de l'ancienne syntaxe (`\begin{theorem}{Titre}{clé}` → `thm:clé`)
  sont lus aussi. Sur le corpus : 6 labels C5 « jamais cité » de plus
  (4 calcul-diff, 2 mesure), tous dans des transparents.
- **C5 : préfixe qui ne nomme pas l'objet** (S6.3) — `exo:` sur un
  exercice (C5 veut `ex:`), `ex:` sur un exemple (`exa:`), label sans
  préfixe… La table est celle de C5, lue dans `conventions/communes.md`
  (qui donne désormais le nom LaTeX de chaque objet,
  ocots-conventions#28), sinon dans la copie embarquée
  `donnees/prefixes.json`, comparée chaque semaine au `main` des
  conventions (workflow `amont`). Un alias du template suit sa cible ; un
  objet absent de la table n'est pas vérifié. Sur le corpus : 90
  trouvailles nouvelles, relues ; les existantes ne bougent pas.
- **Nouvelle règle C5 : label jamais cité dans le cours** (S6.2 ; P12 pour
  le polycopié). Les renvois sont lus dans tout le dossier courant, quel que
  soit le périmètre vérifié ; seuls les labels du périmètre sont signalés.
  Garantie `heuristique` : un renvoi écrit par une macro propre au cours
  n'est pas lu (limite écrite ; aucune dans les cours aujourd'hui). Sur le
  corpus : 109 trouvailles C5 nouvelles, relues, aucun faux positif ; les
  252 trouvailles existantes ne bougent pas.
- **Lecture des labels et des renvois** (S6.1, décision 0006), pas encore
  utilisée par une règle : `labels.lire` sur l'arbre — `\label{…}`,
  `label=…` des boîtes du template, ancienne syntaxe (`{titre}{clé}`,
  `<clé>`) avec le préfixe que publie le vocabulaire (`ancienne_syntaxe`) ;
  `\ref`, `\eqref`, `\cref` (listes comprises), `\autoref`,
  `\hyperref[…]`… Chaque label porte l'objet qu'il désigne (boîte,
  équation, figure, section…). `labels.index_du_cours` croise tout le cours.
  Rien dans les commentaires ni les verbatims ; repli pour un fichier
  refusé.
---

## v0.6.0 — 2026-09-30

Le vocabulaire vient du template (sprint S5) : plus aucun nom
d'environnement du template dans l'outil. Il lit `template/vocabulaire.json`
du cours (`ocots-latex-template` ≥ `v1.2.0`), par familles, avec repli sur
une copie embarquée. Contrat inchangé (JSON au schéma 1, sortie texte,
codes de sortie ; une nouvelle cause de sortie `2` : vocabulaire illisible).
Sur les quatre cours du corpus : 242 → 252 trouvailles — 11 C6 apparues
(des `myexample` finis sans `\qedhere`, que l'ancienne liste ignorait), 1
faux positif P3 disparu (transparent rangé hors de `slides/`) ; aucune
autre trouvaille ne change d'empreinte ni de message (bilan dans
`.agents/roadmap/sprints/S5-vocabulaire.md`).

- CI **Amont**, chaque lundi (et à la demande) : la suite de tests contre le
  `main` du template, `couverture` contre le `main` des conventions. En
  échec, une issue `[amont] …` est ouverte. Outil inchangé.
- **Un transparent se reconnaît à sa classe** (S5.4) : P3 ne s'applique
  pas à un fichier qui déclare `\documentclass{beamer}` (support
  « slides » du vocabulaire du template), où qu'il soit rangé ; un fichier
  qui déclare une autre classe reçoit P3, même sous `slides/`. Sans
  `\documentclass` (chapitre inclus), le dossier `slides/` décide, comme
  avant. Limite levée (`limites/` → `accepte/`) :
  `beamer_hors_dossier_slides`. Sur le corpus : un faux positif P3 en
  moins (automatique, `td/td4/slides-td4-rk.tex`).
- **C6 lit le vocabulaire** (S5.2, étape 3) : les environnements qui posent
  un symbole de fin sont ceux que le template marque `symbole_de_fin` —
  preuves, exemples, **et leurs alias** (`myexample`, `prooffin`…), que
  l'ancienne liste ignorait. Sur le corpus : 11 trouvailles C6 nouvelles,
  toutes des `myexample` finis par une équation hors texte ou une liste sans
  `\qedhere` (transparents de calcul-diff) — le même défaut que C6 signale
  déjà pour `example`. Plus aucun nom d'environnement du template dans le
  code de l'outil.
- **P2, P3, P5 lus par familles** (S5.2, étape 2) : une boîte est un
  environnement d'une famille marquée boîte dans le vocabulaire du template,
  plus une liste de noms codée en dur. Sont désormais vues : `conjecture`,
  `citedtheorem`, `hypothesis`, `openquestion`, `difficulty` (et variantes) ;
  un environnement ajouté au template du cours l'est sans modifier l'outil.
  Tolérances de P2 par famille : une série d'exercices, alias compris
  (`exercise` puis `myexercisecb`), et l'entrée dans une remarque. P5 compte
  `remark*` comme une remarque (l'ancien code ne comptait que `remark`).
  Mesure C3 « ancienne syntaxe » : résultats et définitions du vocabulaire,
  sans leurs alias. Sur le corpus : aucune trouvaille ni mesure ne change.
- **Vocabulaire du template** (S5.2, étape 1 ; S5.3) : `ocots-lint` lit
  `template/vocabulaire.json` dans le dossier courant — les environnements du
  template du cours, par famille. À défaut, sa copie embarquée (celle du
  template `main` à cette version) : en silence sans dossier `template/`,
  avec **un** avertissement par exécution sur la sortie d'erreur si le
  `template/` n'a pas de vocabulaire (template antérieur à `v1.2.0`, ou
  sous-module non initialisé). Un vocabulaire illisible ou d'un schéma
  inconnu arrête la commande (sortie `2`, message qui dit quoi faire),
  plutôt que de rendre zéro trouvaille. Les règles n'en dépendent pas
  encore : trouvailles inchangées.
- **`verifier --nouvelles` lit la révision de base avec ses sous-modules**
  (`template/`, `conventions/`), à leur commit épinglé, quand ce commit est
  présent localement. Avant, la base était lue sans template : la voie des
  guillemets (C4) y différait, et le vocabulaire des boîtes, lu dans le
  template à partir de S5, aurait pu faire apparaître de fausses
  trouvailles nouvelles.
- Instantanés du corpus (outil de mainteneur) : les sous-modules sont
  extraits et notés ; la **voie** de chaque trouvaille est comparée.

---

## v0.5.1 — 2026-09-30

- **`verifier-pr.yml` suit la bascule de runner d'`ocourses`** : l'entrée
  `runs-on` est désormais vide par défaut. Le job tourne alors sur le runner
  de la variable `OCOURSES_RUNNER` du dépôt appelant si elle est définie,
  sinon sur `ubuntu-latest`, comme avant. Une entrée `runs-on` renseignée
  garde la priorité. Avant, un cours privé basculé sur Occidata par
  `ocourses/agents` (`bin/runner-switch`) gardait ce job sur `ubuntu-latest`,
  où il ne démarrait plus une fois le quota épuisé
  (mesure-integration-enseignants#325). Outil inchangé.

---

## v0.5.0 — 2026-09-29

Lecture par arbre syntaxique (sprint S4). C4, P2 et P3 ne regardent plus que
la prose ; les fichiers que l'analyse refuse sont lus comme avant, avec un
avertissement. Contrat inchangé (JSON au schéma 1, sortie texte, codes de
sortie). Sur les quatre cours du corpus : 231 → 242 trouvailles — 16 P2 et
1 C4 apparues, 6 faux positifs P3 disparus ; aucune trouvaille existante ne
change d'empreinte ni de message (bilan dans
`.agents/roadmap/sprints/S4-arbre.md`). Nouvelle dépendance : `pylatexenc`
2.

- **C6 : `\qedhere` avant un saut de ligne espacé** (S4.6) : pour une
  preuve finie par une formule `\[…\]`, un `\\[1em]` dans la formule
  n'est plus pris pour son ouverture ; un `\qedhere` placé avant lui n'est
  plus ignoré. Trouvailles du corpus inchangées. P5 et C6 restent lus par
  les masques : l'arbre n'y changerait aucune trouvaille du corpus.
- **P3 lu sur l'arbre syntaxique** (S4.5) : une formule hors texte
  **ponctuée** termine la phrase qui l'introduit — « … définie par
  `\[ f(x) = 0. \]` » suivi d'une boîte n'est plus une phrase qui se jette
  dans la boîte. Ponctuation lue en fin de formule, après `\\`, `\quad`,
  `\label`… ou dans un `\text{.}`. Une formule non ponctuée reste
  transparente, comme avant. Limite levée : `amorce_en_maths` (`limites/` →
  `accepte/`). Le saut de ligne espacé `\\[0.2em]` n'est plus pris pour une
  formule. Sur le corpus : aucune trouvaille nouvelle, 6 faux positifs en
  moins. Repli sur les masques pour un fichier refusé.
- **P2 lu sur l'arbre syntaxique** (S4.4) : deux boîtes sœures
  s'enchaînent aussi quand seule une **mise en page** les sépare —
  espacement (`\medskip`, `\bigskip`, `\vspace`…), figure (`figure`,
  `center`, `tikzpicture`), `\label`. Limites levées (`limites/` →
  `signale/`) : `medskip_entre`, `figure_entre`. Choix conservateur : tout le
  reste rompt la chaîne — prose, `\pause` (idiome SL6), titre, formule,
  commande inconnue. Deux boîtes écrites dans un verbatim ne sont plus
  signalées. Sur le corpus : 16 trouvailles de plus, toutes des boîtes
  séparées seulement par un espacement ou une figure.
- **Tolérances de P2 pour les boîtes étoilées** : `remark*` est une
  remarque, `exercise*` un exercice — entrer dans une remarque étoilée et
  enchaîner des exercices étoilés sont tolérés comme leurs versions
  numérotées. L'ancien code comparait les noms étoile comprise.
- **C4 lu sur l'arbre syntaxique** (S4.3) : les contrôles de typographie ne
  portent plus que sur la prose. Limites levées (fixtures passées de
  `limites/` à `accepte/`) : `~:` dans `\ensuremath`, `\url` et `\verb` ;
  `minted` et `Verbatim` sont aussi écartés. Défaut de l'ancienne lecture
  corrigé : `\\[0.2em]` (saut de ligne espacé) n'est plus pris pour le début
  d'une formule hors texte, qui masquait la prose jusqu'au `\]` suivant.
- **Repli** : pour un fichier que l'analyse syntaxique refuse, C4 garde les
  masques par regex, et `verifier` le signale par un avertissement (position
  de l'erreur), en texte comme en JSON.
- Issues de `synchroniser` : la rubrique « Exemptions à revoir » devient
  « À revoir », puisqu'elle reçoit aussi ces avertissements.
- Test de parité restreint aux règles encore lues par les masques, et aux
  fixtures : sur un cours réel, la référence est désormais le corpus figé
  (`instantane`) ; `OCOTS_LINT_CORPUS` n'est plus lu.
- **`nettoyer` lu sur l'arbre**, avec le même texte que C4 (repli compris) :
  il ne corrige plus que la prose. Il ne touche plus aux commentaires (17
  corrections en moins dans le corpus, toutes dans du texte commenté, que C4
  n'a jamais signalé), ni à `\url`, `\verb` et aux environnements verbatim
  (une URL « nettoyée » ne mène plus nulle part). Un `~:` que C4 signale est
  désormais toujours corrigeable par `nettoyer` : la voie `mecanique` suit
  C4, ce qu'un test vérifie sur toutes les fixtures.
- **Lecture par arbre syntaxique** (S4.2), pas encore utilisée par les
  règles : `ocots_lint.arbre`, sur `pylatexenc` 2 (nouvelle dépendance,
  `>=2.10,<3`), en mode strict. Nœuds typés (texte, commentaire, macro,
  environnement, maths, verbatim, groupe, special) avec leur position ;
  `lstlisting`, `minted`, `Verbatim` et `\url` lus tel quel ; un fichier
  refusé porte l'erreur et sa position (décision 0004). Sorties de
  `verifier` inchangées.
- **Instantanés du corpus** (outil de mainteneur, hors CLI) :
  `python -m ocots_lint.instantane figer|verifier` fige les trouvailles d'un
  cours à un commit, puis vérifie qu'elles n'ont pas bougé — filet de
  sécurité de S4. `reference.extraire` accepte un dépôt autre que le dossier
  courant.

---

## v0.4.1 — 2026-09-28

Correctif trouvé par la démo sur `ocourses/ocots-demo` (sprint S3).

- **`synchroniser` ne recrée pas une issue qu'une PR ouverte cite**
  (« Closes #N », ou « #N » dans son corps). Trouvé par la démo sur
  `ocourses/ocots-demo` : la file ferme l'issue quand l'agent de correction
  ouvre sa PR, et, tant que la PR attend sa relecture, les trouvailles
  restent actives sur la branche de base — le lundi suivant rouvrait l'issue.
  La PR d'exemptions du tri est couverte de la même façon.

---

## v0.4.0 — 2026-09-28

Voie mécanique (sprint S3, étape 2) : ce que `nettoyer` sait corriger ne
passe plus par un tri de modèle.

- **`synchroniser` : une issue `[nettoyer] <fichier>` pour la voie
  mécanique** (label `conventions-mecanique`), à côté de `[conventions]
  <fichier>` qui ne garde que ce qui demande un jugement. La correction se
  fait sans modèle, par PR sur la branche `ocots-lint/nettoyer/<fichier>` ;
  tant qu'une PR est ouverte sur cette branche, l'issue n'est pas recréée.

---

## v0.3.0 — 2026-09-28

Sprint S3, partie outil : tout ce que le processus de relecture demande
de déterministe. La détection ne change pas : sortie texte identique à
`bin/verifier` (conventions `v2.0.0`).

- `nettoyer` ne corrige plus une ligne exemptée pour la règle
  (`% ocots-lint: ignore C4 — …`) : l'exemption dit que la forme est voulue.

- **`verifier --nouvelles <réf>`** : seulement les trouvailles absentes de
  la révision git `<réf>` (par empreinte). Retirer une exemption fait
  réapparaître la trouvaille.
- **Workflow réutilisable `verifier-pr.yml`** pour les PR des cours :
  annotations des seules trouvailles nouvelles ; `runs-on` en paramètre.
  Testé sur ce dépôt à chaque PR.
- **Nouvelle commande `comparer`** : trouvailles apparues et disparues entre
  deux sorties JSON (deux versions de l'outil, ou deux révisions du cours),
  bilan par règle, issues à créer ou à fermer.

- **Nouvelle commande `synchroniser`** : une issue par fichier en
  infraction, à partir d'un plan calculé par une fonction pure et testée
  (`--dry-run` pour le voir). Remplace le détecteur en bash des agents, avec
  les mêmes titres et labels. Chaque issue porte un bloc JSON (empreintes,
  voies) pour les agents et les avertissements d'exemption du fichier ; un
  rejet déjà rendu n'est pas redemandé ; une analyse en échec ne touche rien.
- **Voie de chaque trouvaille** (`mecanique`, `correction`, `tri`), en JSON
  (champ `voie`, ajout compatible au schéma 1) et dans les issues.

- **Nouvelle commande `exempter`** : pose une exemption en n'ajoutant qu'une
  ligne de commentaire (par `FICHIER:LIGNE` ou `FICHIER@EMPREINTE`), refuse
  sans trouvaille active ou dans un verbatim, vérifie le résultat.
  `exempter --controler` vérifie qu'un diff ne fait qu'ajouter des
  directives valides.
- Une directive seule sur sa ligne couvre désormais la prochaine ligne qui
  n'est pas un commentaire seul : plusieurs directives s'empilent au-dessus
  d'une même ligne (auparavant, la seconde cassait la première).

- **Empreintes** : chaque trouvaille a une identité stable, indépendante du
  numéro de ligne (règle, fichier, ligne signalée et voisines non vides,
  commentaires retirés). En JSON (`empreinte`) et en SARIF
  (`partialFingerprints`).
- **Contrat JSON versionné** : `"schema": 1`, schéma publié avec le paquet
  (`schemas/verifier-1.schema.json`). Chaque trouvaille porte sa garantie,
  son empreinte et son exemption ; les avertissements sur les exemptions y
  figurent (`avertissements`). Le champ `fichier` est désormais en POSIX.
- Sorties texte et JSON figées par des références (`tests/contrat/`).

---

## v0.2.0 — 2026-09-28

Sprint S2 : registre des garanties, couverture, exemptions, formats pour la
CI, `nettoyer`. Sans exemption dans les sources, `verifier` reste identique
à `bin/verifier` (conventions `v2.0.0`).

- **Nouvelle commande `nettoyer`**, portée à l'identique de `bin/nettoyer`
  (corrections `C4` : `~:`, guillemets en `\enquote` si `csquotes` est
  chargé), sur la lecture commune. Parité testée en aperçu et en
  `--appliquer`, sur des copies.
- **Formats de sortie** : `verifier --format json|sarif|github`. `github`
  produit des annotations de workflow, affichées dans la PR même sur un dépôt
  privé ; `sarif` (2.1.0, validé contre le schéma) porte les exemptions comme
  suppressions. Un signal est un avertissement, une trouvaille heuristique
  une erreur. La sortie texte reste le défaut.
- **Exemptions** : `% ocots-lint: ignore P5 — raison` exempte une trouvaille
  justifiée (sur sa ligne, ou seule sur la ligne précédente). Raison
  obligatoire ; directives invalides ou inutiles signalées ;
  `--sans-exemptions` pour tout revoir.
- **Registre des vérificateurs** : chaque règle outillée déclare sa garantie
  (`exact`, `heuristique`, `signal`, `mesure`). `P2`, `C4`, `C6` sont
  heuristiques ; `P3`, `P5` des signaux.
- **Nouvelle commande `couverture`** : chaque règle des conventions du cours,
  avec sa garantie ou « non outillée » ; `--markdown` pour un rapport, avec
  un lien vers la règle à la révision exacte. Sortie `2` si l'outil cite une
  règle absente de ces conventions.
- Les tests vérifient que toute règle outillée existe dans les conventions
  épinglées (sous-module passé à `v2.0.0`).

---

## v0.1.0 — 2026-09-28

Première version : parité avec `ocots-conventions/bin/verifier`
(conventions `88c6a56`).

- Commande `ocots-lint verifier`, arguments et sorties identiques à
  `bin/verifier` : règles `P2`, `P3`, `P5`, `C4`, `C6`, options `--list` et
  `--mesure`.
- Un module par règle, sur une lecture commune (`lecture.py`).
- Fixtures `signale/` et `accepte/` pour chaque règle et pour les mesures.
- Limites connues écrites comme tests attendus en échec :
  - `P2` : `\medskip` ou figure seule entre deux boîtes, boîte ouverte par
    une macro ;
  - `P3` : amorce qui se termine par une équation en display, signalée à
    tort ; amorce non motivée (jugement) ;
  - `C4` : `\verb`, `\url` et `\ensuremath`, signalés à tort.
- Test de parité avec l'ancien outil, sur les fixtures et sur un corpus
  local (`OCOTS_LINT_CORPUS`).
- CI : tests sur Python 3.10 à 3.13, ruff ; un tag `vX.Y.Z` crée la release
  GitHub à partir de ce CHANGELOG.
