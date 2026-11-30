# Cadrage du projet

## Thème et commanditaire

- **Thème** : IA (usage de l'IA par les développeurs).
- **Commanditaire** : la DSI d'un grand groupe industriel français, présent en Europe et engagé
  dans une démarche RSE.
- **Sa question** : quels outils d'IA autoriser ou fournir à ses développeurs, pour quelles
  tâches, avec quel accompagnement, et comment concilier cela avec ses engagements RSE ?
- **Notre angle** : comparer les répondants vivant en France à ceux de 8 pays européens voisins
  (Allemagne, Royaume-Uni, Pays-Bas, Espagne, Italie, Pologne, Suède, Suisse), sur l'enquête
  Stack Overflow 2026.

## Message du tableau de bord principal

Une phrase affirmative, vérifiée sur les données (population par défaut), qui sert de titre à la
figure-clé de la Synthèse (`pages/0_Synthese.py`) :

> En France, plus de réserves envers l'IA, mais autant de confiance chez ceux qui l'utilisent.

Conséquence pour la DSI : le frein est l'accès et l'accompagnement, pas la conviction
(hypothèse, détaillée dans le brief de la Synthèse).

## Les quatre axes

Le groupe compte quatre membres : quatre axes, un par membre. L'axe 5 du squelette a été supprimé.

| Axe | Nom dans le menu | Question explorée | Responsable | Fichiers |
| --- | --- | --- | --- | --- |
| 1 | Adoption | Qui utilise l'IA au travail, quels types d'outils, à quelle fréquence, et qui se forme ? | Baptiste Lemaître | `analysis/axe_1.py`, `pages/1_Axe_1.py` |
| 2 | Freins | Quels sont les freins à l'adoption de l'IA, et comment la France se positionne sur les enjeux RSE ? | Nathan Rullaud | `analysis/axe_2.py`, `pages/2_Axe_2.py` |
| 3 | Outils | Quels assistants de code et fournisseurs de modèles sont utilisés, existe-t-il une option européenne (Mistral), et pourquoi change-t-on d'outil ? | Jean-Christophe Chalaud | `analysis/axe_3.py`, `pages/3_Axe_3.py` |
| 4 | Usages | Pour quelles tâches l'IA est-elle utile, à quel prix en erreurs, et comment les entreprises comparables l'encadrent-elles ? | Thomas Buresi | `analysis/axe_4.py`, `pages/4_Axe_4.py` |

La Synthèse (tableau de bord principal, `pages/0_Synthese.py` et `analysis/accueil.py`) relie
les quatre axes dans le brief pour la DSI ; `app.py` ne contient que le menu.

## Maquette

Chaque page suit la même structure, issue du cours :

- un titre et la question de la page ;
- une barre latérale de filtres (pays parmi les 8, tranches d'âge, filtre propre à l'axe) ;
- trois onglets : « Le constat » (indicateurs `st.metric` + figure-clé au titre affirmatif),
  « Explorer » (vues de nuance) et « Données » (tables derrière les figures) ;
- sous chaque figure : la population étudiée (qui, année, nombre de répondants) et la
  légende-source ;
- la France en bleu (le message), l'Europe en couleur de contexte.

## Calendrier

| Date | Étape |
| --- | --- |
| 25/11/2026 | Socle commun (squelette, CI, environnement uv) |
| 27/11/2026 | Cadrage validé, page principale et premières versions des 4 axes |
| 29/11/2026 | Axes fusionnés sur `main`, Synthèse avec le brief, menu de navigation |
| 30/11/2026 16:00 | Remise finale |
