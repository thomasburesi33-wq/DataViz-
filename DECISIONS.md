# Décisions de conception

## Sources de données

- **Une seule source : l'enquête Stack Overflow 2026**, en microdonnées (une ligne par
  répondant) : `survey_results_public.csv` (30 903 répondants × 212 colonnes, dont 794 en France)
  et `survey_results_schema.csv` (intitulé de chaque question), archive officielle
  [StackExchange/Survey](https://github.com/StackExchange/Survey), dossier `packages/archive/2026`.
- Raison : c'est le jeu de données du sujet ; il donne les réponses individuelles (on peut filtrer
  et recalculer chaque part avec sa base), couvre en détail l'IA (usage, outils, freins, confiance,
  utilité par tâche, erreurs, politique de l'entreprise) et pose les mêmes questions, la même année,
  en France et chez ses voisins.
- Pas d'autre source : mélanger des enquêtes aux questions et aux populations différentes
  fausserait les comparaisons ; les statistiques publiques (type Eurostat) portent sur les
  entreprises, pas sur les développeurs, et ne sont pas disponibles répondant par répondant.

## Population

- **Comparaison : la France face à 8 pays européens** (Allemagne, Royaume-Uni, Pays-Bas, Espagne,
  Italie, Pologne, Suède, Suisse), liste fixée dans `analysis/accueil.py` (`EUROPE_DEFAUT`) et
  reprise par tous les axes. Raisons : ce sont les grands pays européens les plus représentés dans
  l'enquête, donc chacun reste affichable seul ; ce sont les marchés où un groupe industriel
  français présent en Europe recrute et se compare ; « toute l'Europe » ajouterait des pays sous
  le seuil d'effectif et mélangerait des contextes très différents. Le filtre de pays ne propose
  que ces 8 pays.
- Les répondants sont des volontaires d'une enquête en ligne : chaque page le rappelle, aucune part
  n'est présentée comme celle de tous les développeurs.
- Une question à choix multiples a pour base les répondants **ayant répondu à cette question**,
  pas toute la population : la phrase de population sous la figure donne cette base.

## Effectif minimal

- **Seuil : 100 répondants par zone et par indicateur** (`accueil.MIN_REPONDANTS`), utilisé par
  la Synthèse et les axes 1, 3 et 4. La marge d'erreur d'une part calculée sur n répondants vaut
  au plus environ 1/√n, soit ±10 points pour n = 100 ; les écarts France / Europe étudiés sont de
  7 à 15 points. En dessous, un écart pourrait n'être que du bruit.
- Le seuil générique de 30 répondants (`config.MIN_N`), hérité du squelette, ne sert qu'à
  signaler un résultat indicatif (par exemple un outil peu cité, comme Mistral Vibe à l'axe 3) :
  pour comparer deux zones, il est trop faible (±18 points de marge).

## Comparaison avec 2025

- **Pas de comparaison 2025 / 2026 dans l'application.** Elle est optionnelle et exige une
  harmonisation écrite (`docs/harmonisation_2025_2026.md`). Cette harmonisation montre que la
  question centrale n'est pas comparable : `AISelect` porte le même nom mais pose une autre
  question (fréquence d'usage en choix unique en 2025, types d'outils en choix multiples en 2026).
  Comparer aurait fait passer un changement de questionnaire pour une évolution des usages.
  L'évolution dans le temps figure donc dans « Ce que nous ne savons pas ».

## Données et reproductibilité

- Environnement géré par **uv** (`pyproject.toml` + `uv.lock`), Python 3.12, versions épinglées :
  le même environnement sur macOS, Linux et Windows.
- Données téléchargées depuis `media.githubusercontent.com` (et non le lien « raw », qui renvoie un
  pointeur Git LFS). Téléchargement atomique et contrôle de taille.
- L'application télécharge les données si elles manquent : un clone frais ou un déploiement
  fonctionne sans étape manuelle.
- Une intégration continue (GitHub Actions) vérifie l'installation et les tests sur les trois
  systèmes à chaque push.
- `uv.lock` est généré par GitHub Actions (`.github/workflows/lock.yml`) à chaque modification de
  `pyproject.toml` sur `main`, s'il n'a pas été commité avec : le verrou ne peut pas diverger des
  dépendances déclarées.

## Cache et session

- Cache sur le chargement uniquement (`ui.common.load_year`, `@st.cache_data`) : lire 120 Mo à
  chaque interaction rendrait l'application inutilisable, alors que les filtres et les calculs
  prennent quelques millisecondes. Les mettre en cache n'apporterait rien et risquerait
  d'afficher un résultat périmé (voir `ARCHITECTURE.md`).

## Navigation

- `app.py` ne contient que le menu (`st.navigation`, une `st.Page` par page) ; le tableau de
  bord principal est dans `pages/0_Synthese.py`. Raison : nommer les pages en un mot, avec accents
  (Synthèse, Adoption, Freins, Outils, Usages), sans renommer les fichiers des axes, donc sans
  conflit avec les branches de chacun. `streamlit run app.py` reste la commande de lancement.
- Le groupe compte quatre membres : quatre axes.

## Graphiques

- Barres horizontales pour les parts : les libellés des modalités, souvent longs, restent lisibles.
- **La France porte le message, en bleu `#257de0`.** L'Europe, qui sert de contexte, est en gris
  `#a3a3a3` sur la Synthèse et en orange `#f47230` sur les axes 1, 3 et 4, où les barres
  groupées demandent deux teintes bien distinctes.
- Valeur affichée au bout de chaque barre, grille discrète, pas d'axe secondaire.
- Libellés traduits en français (pays, tranches d'âge via `accueil.AGES_FR`) ; les valeurs de
  l'enquête restent en anglais dans les calculs.

## Tableau de bord principal (Synthèse)

- **Message** : parmi les répondants, ceux qui vivent en France utilisent moins l'IA, citent plus
  souvent l'environnement comme frein et ont plus de réserves que leurs voisins européens, mais
  font autant confiance à l'IA quand ils l'utilisent. Le frein est l'accès et l'accompagnement,
  pas la conviction (hypothèse, non démontrée par l'enquête).
- **Indicateurs (4)** : n'utilisent pas l'IA (`AISelect`), environnement comme frein et aucune
  réserve (`AIAvoid`), confiance si le résultat est vérifiable (`AITrust`). Chacun est affiché
  pour la France avec son écart en points avec l'Europe : c'est cet écart qui porte le message.
- **Figure-clé** : haltères France / Europe. L'écart se lit directement sur la longueur du trait.
  Une seule figure-clé : les autres preuves sont le rôle des axes.
- **Onglets** : « Le constat » (indicateurs, figure-clé et brief, ouvert par défaut), « Explorer »
  (un indicateur pays par pays, graphique natif) et « Données » (la table derrière la figure, avec
  la marge d'erreur).
- **Effectif minimal** : 100 répondants (voir plus haut). Les écarts de la population par défaut
  reposent sur 490 à 650 répondants en France (marge ±4 à ±4,5 points). Sous le seuil, la page
  avertit et n'affiche pas de figure (`st.warning` puis `st.stop`) ; dans « Explorer », les pays
  sous ce seuil sont masqués et nommés.
- **Titre de la figure** : il n'affirme le constat que pour la population par défaut (8 pays, tous
  âges), où il a été vérifié. Avec d'autres filtres, il devient descriptif.
- **Brief pour la DSI** : « Ce que nous savons », « Ce que nous ne savons pas », « Ce que nous
  recommandons », niveau de confiance (moyen) et liens vers les axes. Ses chiffres sont toujours
  calculés sur la population par défaut, pour rester vrais quels que soient les filtres.
  Chaque recommandation est une règle vérifiable (indicateur, seuil, suivi) : par exemple, atteindre
  le niveau européen d'usage de l'IA au travail, mesuré par une enquête interne à 6 et 12 mois.

## Axes

### Axe 1 · Adoption

- **Question** : qui utilise l'IA au travail, quels types d'outils, à quelle fréquence, et qui
  se forme ?
- **Questions de l'enquête** : `AISelect` (types d'outils, choix multiples), `AIFreq_1…4`
  (fréquence par type d'outil, posée à ceux qui l'ont coché), `AIDaily` (temps quotidien),
  `LearnAI` et `LearnAIHow` (formation).
- **Effectif et précision** : même seuil de 100 répondants ; la marge d'erreur à 95 %
  (1,96 écart-type) est donnée dans les infobulles.
- **Mise à l'épreuve** : l'écart d'usage (75 % en France contre 82 %) est vérifié pays par pays,
  par niveau d'expérience et à composition égale, dans un onglet dédié.
- **Brief** : les phrases sont étiquetées motif, constat ou hypothèse, pour séparer le vérifié du
  supposé.

### Axe 2 · Freins

- **Question** : quels sont les freins à l'adoption de l'IA, et comment la France se positionne
  sur les enjeux RSE ?
- **Question de l'enquête** : `AIAvoid` (raisons d'éviter l'IA, choix multiples), base = les
  répondants à la question.
- **Filtre propre à l'axe** : tranche d'âge (`Age`).
- **Figure-clé** : barres horizontales des freins, triées ; l'option « Je n'évite pas l'IA » est
  retirée de la figure, car ce n'est pas un frein.
- **Effectif minimal** : la page n'affiche pas de figure sous 50 répondants filtrés.

### Axe 3 · Outils

- **Question** : quels assistants de code et quels fournisseurs de modèles sont utilisés ?
  Y a-t-il une option européenne (Mistral) ? Pourquoi les développeurs changent-ils d'outil ?
- **Questions de l'enquête** : `AICodeAgentHaveWorkedWith` (assistants de code),
  `LLMHaveWorkedWith` (fournisseurs de modèles), `AIToolSwitch` (changement d'outil).
- **Option européenne** : Mistral AI (modèles) et Mistral Vibe (assistant), suivis à part et pays
  par pays (`mistral_par_pays`).
- **Figures comparées en une seule vue** : barres horizontales groupées en Altair, France et
  Europe côte à côte pour chaque option, construites dans la page (`ui/charts.py` non modifié,
  pas de conflit avec les autres branches).
- **Lecture pour la DSI** : calculée sur la sélection affichée (licences prioritaires, option
  européenne, contrats réévaluables).

### Axe 4 · Usages, impact et organisation

- **Question** : pour quelles tâches l'IA est-elle jugée utile, à quel prix en erreurs, et
  comment les entreprises comparables encadrent-elles son usage ?
- **Population** : France face aux 8 pays européens de l'accueil (`analysis/accueil.py`),
  même seuil de 100 répondants (marge d'erreur ≤ ±10 points).
- **Satisfaction** : « améliorée » = Somewhat ou Greatly improved, « dégradée » = Somewhat ou
  Greatly decreased (`AISat_1…7`), même tâche que `AIImpact_k`.
- **Taille d'entreprise** : deux groupes, 1 000 salariés et plus / moins de 1 000 ; les
  indépendants sont écartés (pas d'organisation à encadrer). Pas de filtre de taille : la
  comparaison par taille est faite dans la vue « Politique selon la taille », seule à
  l'exploiter dans le brief.
- **Figure-clé** : barres par tâche, France en bleu, Europe en orange (matplotlib, comme le
  recommande le cours). Le titre n'affirme le constat que sur la vue par défaut.
- **Onglets** : « Le constat » (4 indicateurs + figure-clé), « Explorer » (satisfaction par
  tâche, erreurs coûteuses, politique selon la taille), « Données » (toutes les tables).
- **Limites** : perceptions déclarées par des volontaires, pas des gains mesurés ; aucune
  cause démontrée ; secteur industriel non isolable.
