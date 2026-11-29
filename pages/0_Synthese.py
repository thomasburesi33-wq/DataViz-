"""Synthèse : le sujet, la figure-clé et le brief pour la DSI (présentation uniquement)."""
import streamlit as st

# --- Sujet de l'analyse ---
st.title("Quelle politique d'usage de l'IA pour nos développeurs ?")

st.markdown(
    """
**Commanditaire :** la DSI d'un grand groupe industriel français, présent en Europe
et engagé dans une démarche RSE.

**Sa question :** quels outils d'IA autoriser ou fournir à ses développeurs, pour quelles
tâches, avec quel accompagnement, et comment concilier cela avec ses engagements RSE ?

**Notre analyse :** comparer les répondants vivant en France à ceux de pays européens
voisins : usage de l'IA, freins, confiance, outils, impact sur le travail et politiques
des entreprises.
"""
)

st.markdown("#### En une phrase")
st.markdown(
    "Les répondants vivant en France utilisent moins l'IA au travail et expriment plus "
    "de réserves que leurs voisins européens, mais ceux qui l'utilisent lui font autant "
    "confiance : le levier pour la DSI est un accès encadré et accompagné, pas la "
    "conviction."
)
st.info(
    "Les répondants sont des **volontaires** de l'enquête Stack Overflow : ils ne "
    "représentent ni l'ensemble des développeurs, ni ceux du groupe. Les écarts décrits "
    "sont des associations, pas des causes."
)

# --- Source des données ---
st.subheader("Source")
st.markdown(
    """
- **Enquête Stack Overflow 2026** : [restitution officielle](https://survey.stackoverflow.co/2026)
- Données brutes : archive officielle
  [StackExchange/Survey](https://github.com/StackExchange/Survey), dossier `packages/archive/2026`
  (`survey_results_public.csv` et `survey_results_schema.csv`)
"""
)

# =====================================================================================
# Tableau de bord : la France face à ses voisins européens sur l'IA
# Question : les répondants vivant en France se distinguent-ils de leurs voisins
# européens dans leur rapport à l'IA, et sur quoi (usage, freins, confiance) ?
# =====================================================================================
import altair as alt  # noqa: E402  (fourni avec Streamlit, aucune dépendance à ajouter)

from analysis import accueil  # noqa: E402
from ui import common  # noqa: E402

st.divider()

survey = common.load_year(2026)  # lecture mise en cache, téléchargée si absente

# --- Filtres interactifs (barre latérale) ---
with st.sidebar:
    st.subheader("Filtres")
    # Seuls les 8 pays européens de comparaison sont proposés (choix du groupe).
    europe = st.multiselect(
        "Pays européens comparés à la France",
        accueil.EUROPE_DEFAUT,
        default=accueil.EUROPE_DEFAUT,
        format_func=lambda c: accueil.NOMS_FR.get(c, c),
        key="accueil_europe",
        help="Choix limité aux 8 pays européens de comparaison",
    )
    ages = st.multiselect(
        "Tranches d'âge", sorted(survey["Age"].dropna().unique()), default=[],
        key="accueil_ages", help="Vide = tous les âges",
    )

if not europe:
    st.warning("Choisissez au moins un pays européen dans la barre latérale.")
    st.stop()

# --- Calculs : tous dans analysis/accueil.py ---
selection = accueil.filtrer(survey, europe, ages)
tableau = accueil.tableau_france_europe(selection)
resume = accueil.ecarts(tableau)
vue_par_defaut = list(europe) == accueil.EUROPE_DEFAUT and not ages

n_fr = int((selection["Zone"] == "France").sum())
n_eu = int((selection["Zone"] == "Europe").sum())
pays_txt = ", ".join(accueil.NOMS_FR.get(c, c) for c in europe)
age_txt = "tous âges" if not ages else ", ".join(ages)
legende_source = (
    f"Source : enquête Stack Overflow 2026 · répondants volontaires vivant en France "
    f"(n = {common.fmt(n_fr, '{:,}')}) et dans {len(europe)} pays européens "
    f"(n = {common.fmt(n_eu, '{:,}')}) · {age_txt} · chaque part est calculée sur les "
    "répondants à la question (bases dans l'onglet Données). Non représentatif de "
    "l'ensemble des développeurs."
)

# --- Garde-fou : pas de figure sur un effectif trop faible ---
trop_petits = accueil.bases_insuffisantes(tableau)
if not trop_petits.empty:
    st.warning(
        f"Avec ces filtres, au moins un indicateur repose sur moins de "
        f"{accueil.MIN_REPONDANTS} répondants ({int(trop_petits['base'].min())} au plus "
        f"bas) : la marge d'erreur dépasserait ±10 points, trop pour comparer la France "
        "à l'Europe. Élargissez les tranches d'âge ou les pays."
    )
    st.stop()

constat, explorer, donnees_tab = st.tabs(["Le constat", "Explorer", "Données"])

# =====================================================================================
# Onglet 1 · Le constat : 4 indicateurs + la figure-clé
# =====================================================================================
with constat:
    for col, ligne in zip(st.columns(4), resume.itertuples()):
        col.metric(
            ligne.indicateur,
            f"{ligne.France:.0%}",
            delta=f"{ligne.ecart_points:+.1f} pts vs Europe".replace(".", ","),
            delta_color="off",
            help=f"Europe : {ligne.Europe:.0%}",
        )

    # Le titre n'affirme le constat que sur la population par défaut, où il a été vérifié ;
    # pour une autre sélection, il décrit ce que montre la figure.
    titre = (
        "En France, plus de réserves envers l'IA, mais autant de confiance chez ceux "
        "qui l'utilisent"
        if vue_par_defaut
        else "France et Europe : usage de l'IA, freins et confiance (sélection filtrée)"
    )

    # Figure en haltères : la France en couleur (le message), l'Europe en gris (le contexte).
    donnees = tableau.dropna(subset=["part"])
    ordre = [i[0] for i in accueil.INDICATEURS]
    couleurs = alt.Scale(domain=["France", "Europe"], range=["#257de0", "#a3a3a3"])
    y = alt.Y("indicateur:N", sort=ordre, title=None, axis=alt.Axis(labelLimit=320))
    x = alt.X("part:Q", title="Part des répondants",
              axis=alt.Axis(format="%", tickCount=6), scale=alt.Scale(zero=True, nice=True))
    infobulle = [
        alt.Tooltip("indicateur:N", title="Indicateur"),
        alt.Tooltip("Zone:N"),
        alt.Tooltip("part:Q", title="Part", format=".1%"),
        alt.Tooltip("n:Q", title="Répondants concernés"),
        alt.Tooltip("base:Q", title="Base (n)"),
        alt.Tooltip("base_texte:N", title="Base"),
    ]
    trait = alt.Chart(donnees).mark_line(color="#d9d9d9", strokeWidth=3).encode(
        x=x, y=y, detail="indicateur:N")
    points = alt.Chart(donnees).mark_circle(size=220, opacity=1).encode(
        x=x, y=y, tooltip=infobulle,
        color=alt.Color("Zone:N", scale=couleurs, legend=alt.Legend(title=None, orient="top")))

    # Valeurs au-dessus du point France, en dessous du point Europe : jamais superposées.
    def _valeurs(zone: str, decalage: int) -> alt.Chart:
        return alt.Chart(donnees).transform_filter(alt.datum.Zone == zone).mark_text(
            dy=decalage, fontSize=11, fontWeight="bold").encode(
            x=x, y=y, color=alt.Color("Zone:N", scale=couleurs, legend=None),
            text=alt.Text("part:Q", format=".0%"))

    st.altair_chart(
        (trait + points + _valeurs("France", -16) + _valeurs("Europe", 16))
        .properties(height=340, title=titre),
        width="stretch",
    )

    # Population étudiée sous la figure, recalculée selon les filtres.
    st.markdown(
        f"**👥 Population étudiée : {common.fmt(n_fr + n_eu, '{:,}')} répondants** "
        f"· France : **{common.fmt(n_fr, '{:,}')}** "
        f"· Europe : **{common.fmt(n_eu, '{:,}')}** ({pays_txt}) · Âge : {age_txt}"
    )
    st.caption(legende_source)

    # --- Le brief pour la DSI : synthèse des 4 axes ---
    st.divider()
    st.subheader("Le brief pour la DSI")
    if not vue_par_defaut:
        st.caption("Le brief est rédigé et vérifié sur la population par défaut (8 pays, "
                   "tous âges) ; les chiffres de la figure sont ceux de votre sélection.")

    # Chiffres du brief : toujours calculés sur la population par défaut.
    ref = accueil.ecarts(accueil.tableau_france_europe(
        accueil.filtrer(survey, accueil.EUROPE_DEFAUT))).set_index("indicateur")
    usage_fr = 1 - ref.loc["N'utilisent pas l'IA au travail", "France"]
    usage_eu = 1 - ref.loc["N'utilisent pas l'IA au travail", "Europe"]
    env_fr = ref.loc["Citent l'environnement comme frein", "France"]
    env_eu = ref.loc["Citent l'environnement comme frein", "Europe"]
    conf_fr = ref.loc["Font confiance si le résultat est vérifiable", "France"]

    savons, savons_pas, recommandons = st.columns(3)
    with savons.container(border=True):
        st.markdown(
            "**Ce que nous savons**\n\n"
            f"- Usage au travail plus faible en France : {usage_fr:.0%} contre "
            f"{usage_eu:.0%} chez les voisins (axe 1).\n"
            f"- L'environnement est un frein cité par {env_fr:.0%} des répondants "
            f"français ({env_eu:.0%} en Europe), derrière la sécurité et l'emploi (axe 2).\n"
            "- L'usage se concentre sur quelques assistants, et une option européenne "
            "existe déjà dans les usages (axe 3).\n"
            "- L'IA est jugée utile pour coder, déboguer et documenter, beaucoup moins "
            "pour concevoir ou communiquer (axe 4).\n"
            f"- {conf_fr:.0%} des utilisateurs français lui font confiance quand le "
            "résultat est vérifiable."
        )
    with savons_pas.container(border=True):
        st.markdown(
            "**Ce que nous ne savons pas**\n\n"
            "- **Pourquoi** ces écarts existent : l'enquête décrit, elle n'explique pas.\n"
            "- Si les répondants ressemblent aux développeurs du groupe : ce sont des "
            "volontaires, pas un échantillon représentatif.\n"
            "- L'utilité et les erreurs sont **déclarées**, pas mesurées.\n"
            "- L'évolution dans le temps : une seule année (2026) est analysée."
        )
    with recommandons.container(border=True):
        st.markdown(
            "**Ce que nous recommandons**\n\n"
            "1. **Fournir** un assistant de code, d'abord pour coder, déboguer et "
            "documenter, avec une formation entre pairs.  \n"
            f"*Règle* : au moins {usage_eu:.0%} des développeurs l'utilisent au travail "
            "(niveau européen), mesuré par une enquête interne à 6 et 12 mois.\n"
            "2. **Encadrer** : toute production de l'IA est relue par un humain.  \n"
            "*Règle* : 100 % du code généré relu avant fusion, incidents liés à l'IA "
            "suivis chaque trimestre.\n"
            "3. **Répondre au frein RSE** : publier la consommation des outils et "
            "privilégier les modèles les plus sobres.  \n"
            "*Règle* : un bilan publié chaque année ; la part de développeurs citant "
            "l'environnement comme frein est suivie dans l'enquête interne.\n"
            "4. **Garder la main sur les fournisseurs** : licences sur les outils les plus "
            "utilisés et une option européenne, en contrats d'un an.  \n"
            "*Règle* : revue annuelle des contrats au regard de l'usage réel."
        )

    st.markdown(
        "**Niveau de confiance : moyen.** Les constats vont dans le même sens d'un axe à "
        "l'autre et chaque part repose sur au moins "
        f"{accueil.MIN_REPONDANTS} répondants, mais il s'agit de volontaires, de "
        "réponses déclaratives et d'une seule année."
    )

    st.markdown("**Le détail, axe par axe**")
    for col, (page, libelle) in zip(st.columns(4), [
        ("pages/1_Axe_1.py", "Adoption"),
        ("pages/2_Axe_2.py", "Freins"),
        ("pages/3_Axe_3.py", "Outils"),
        ("pages/4_Axe_4.py", "Usages"),
    ]):
        col.page_link(page, label=libelle, icon="➡️")

# =====================================================================================
# Onglet 2 · Explorer : un indicateur, pays par pays (graphique natif)
# =====================================================================================
with explorer:
    choix = st.selectbox("Indicateur à explorer", ordre, key="accueil_explorer")
    detail = accueil.par_pays(selection, choix)
    affiches = detail[detail["base"] >= accueil.MIN_REPONDANTS]
    st.subheader(f"{choix}, pays par pays")
    st.bar_chart(affiches.set_index("pays")["part"], horizontal=True,
                 x_label="Part des répondants", y_label="", color="#257de0")
    masques = detail[detail["base"] < accueil.MIN_REPONDANTS]
    if not masques.empty:
        st.info("Masqués car sous " + str(accueil.MIN_REPONDANTS) + " répondants : "
                + ", ".join(f"{r.pays} (n = {r.base})" for r in masques.itertuples()))
    st.caption(
        "Source : enquête Stack Overflow 2026 · répondants volontaires ayant répondu à la "
        f"question, par pays ({age_txt}) : "
        + ", ".join(f"{r.pays} n = {r.base}" for r in affiches.itertuples())
        + ". Non représentatif de l'ensemble des développeurs."
    )

# =====================================================================================
# Onglet 3 · Données : la table derrière la figure-clé
# =====================================================================================
with donnees_tab:
    st.markdown("La table derrière la figure-clé : une ligne par indicateur et par zone.")
    st.dataframe(
        tableau.assign(marge=tableau["base"].map(accueil.marge_erreur))[
            ["indicateur", "Zone", "part", "n", "base", "marge", "base_texte"]],
        hide_index=True,
        column_config={
            "part": st.column_config.NumberColumn("Part", format="percent"),
            "n": st.column_config.NumberColumn("Ont coché la réponse"),
            "base": st.column_config.NumberColumn("Base (répondants à la question)"),
            "marge": st.column_config.NumberColumn("Marge d'erreur max (±)",
                                                   format="percent"),
            "base_texte": "Qui a répondu",
        },
    )
    st.caption(legende_source)
