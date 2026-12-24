<!-- LTeX: language=fr-FR -->

# Backlog

Stories non planifiées. Une story entre dans un sprint au moment où on le
prépare ; une story reportée d'un sprint revient ici avec son numéro et la
raison.

## Règles candidates à un vérificateur

Repérées comme probablement mécaniques ; à confirmer en lisant la règle.

- `SL8`, second alinéa — page de titre recomposée à la main (logo en
  dur au lieu de `\ocotslogos`) : un signal possible, mais la raison
  (QR code de mesure, chapitre 1) ne se voit pas ; reporté de S8.
- `TD7` — plusieurs `\solution` dans un même `exercise` d'un TD (deux
  questions disparaissaient du sujet de mesure, ocourses/conventions#26) :
  aucun `\solution` au corpus depuis ; critère d'entrée, un cas réel.
- `EX3`, second alinéa — total des `points` : le template le calcule
  désormais ; rien à vérifier sauf demande de l'auteur.
- `C3` — les mesures actuelles (ancienne syntaxe `{titre}{label}`,
  `\emph{\textbf{…}}`) deviennent bloquantes quand le corpus est propre.

## Outillage

- `extraire --exercices` : le texte **entre** les exercices (le paragraphe
  « Objectifs » qui ouvre un TD, « Pour aller plus loin » qui le ferme)
  n'est pas extrait ; TD4 (ouverture, alternance des thèmes) demande de lire
  la source. Constaté à l'essai local de S8.7 sur `td/td2/`. Critère
  d'entrée : un agent qui juge TD4 de travers faute de ce texte.

- Verdicts de jugement conservés (option C de la décision 0007) : l'agent
  consigne son verdict par empreinte de boîte, une passe suivante ne rejuge
  que ce qui a changé. Critère d'entrée : une seconde passe sur un chapitre
  déjà relu, où rejuger tout coûte.
- Réessai du rôle `judgment-reviewer` sur Albert avec le rôle corrigé
  (agents#43), même chapitre que S7.4 (mesure#381) : critère, aucun P4 sur
  un exemple et le point P1 trouvé.
- Sortie compacte d'`extraire` (sans indentation, champs vides omis) :
  critère d'entrée, un agent gêné par la taille sur un chapitre long ;
  aujourd'hui, extraction ≈ taille de la source.

- `verifier` sur une copie de travail : ignorer les dossiers ignorés par git
  (ex. `.claude/worktrees/`, copies de cours entières), qui doublent
  aujourd'hui les trouvailles en local — constaté en S4.0 sur le cours de
  mesure (42 au lieu de 21). La CI et `synchroniser` partent d'un clone
  propre et ne sont pas touchés.
- Prose française (`C1`, orthographe) : brancher LTeX/LanguageTool plutôt
  que de réécrire des règles de langue.
- Cohérence terminologique (`C2`) : table de variantes par cours, comptée par
  l'outil.
- Intégration `pre-commit`.
- Journal de compilation instrumenté (ébauche initiale de S6) : un `.sty`
  injecté à une compilation de vérification, qui voit le document tel que
  LaTeX l'a composé. Écarté par la décision 0006 (la source donne tous les
  labels mesurés). Critère de retour : un cas réel que la source ne peut pas
  lire — par exemple une boîte ouverte par une macro
  (`P2/limites/boite_par_macro.tex`) trouvée dans un cours.
- C5 : un renvoi écrit par une macro propre au cours
  (`\newcommand{\thmref}[1]{…\ref{#1}}`) n'est pas lu, le label est
  signalé à tort (`C5/limites/renvoi_par_macro.tex`). Aucun cours n'en
  définit (S6.2). Critère d'entrée : un cas réel.
- Transparents : un fichier **sans classe**, inclus par un transparent rangé
  hors de `slides/`, reçoit P3 (reconnaître un fichier par le document qui
  l'inclut). Non constaté au corpus (S5.4).
