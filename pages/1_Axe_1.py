"""Axe 1 · Adoption : où en sont les développeurs ? (présentation uniquement).

Question de la DSI : qui utilise l'IA au travail, quels types d'outils, à quelle fréquence,
et qui se forme ? La logique est dans analysis/axe_1.py. Les clés de widgets de cet axe
commencent par axe1_.
"""
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Axe 1 · Adoption de l'IA", layout="wide")

from analysis import accueil  # noqa: E402  (set_page_config doit passer en premier)
from analysis import axe_1 as axe  # noqa: E402
from analysis.axe_1 import fr_n, fr_pct, fr_pts  # noqa: E402
from ui import common  # noqa: E402

FRANCE_COULEUR = "#257de0"  # le message
EUROPE_COULEUR = "#f47230"  # Europe en orange, comme les autres axes
TRAIT = "#d9d9d9"
ZONES = alt.Scale(domain=["France", "Europe"], range=[FRANCE_COULEUR, EUROPE_COULEUR])


@st.cache_data(show_spinner="Préparation des indicateurs de l'axe…")
def donnees_axe() -> pd.DataFrame:
    """Enquête 2026 et colonnes de l'axe, calculées une seule fois pour tous les visiteurs."""
    return axe.preparer(common.load_year(2026))


st.title("Axe 1 · Adoption : où en sont les développeurs ?")
st.markdown(
    "**Question de la DSI :** qui utilise l'IA au travail, quels types d'outils, à quelle "
    "fréquence, et qui se forme ? C'est l'état des lieux de départ de la politique d'usage."
    "\n\nLa **France** (bleu) est comparée à ses **voisins européens** (orange). Chaque part "
    "est calculée parmi les répondants ayant répondu à la question."
)

survey = donnees_axe()

# --- Filtres (barre latérale), chacun avec sa valeur par défaut ---
with st.sidebar:
    st.subheader("Filtres de l'axe 1")
    europe = st.multiselect(
        "Pays européens comparés à la France", accueil.EUROPE_DEFAUT,
        default=accueil.EUROPE_DEFAUT, format_func=lambda c: accueil.NOMS_FR.get(c, c),
        key="axe1_europe", help="Choix limité aux 8 pays européens de comparaison",
    )
    ages = st.multiselect(
        "Tranches d'âge", [a for a in axe.AGES_FR if a in set(survey["Age"].dropna())],
        format_func=axe.AGES_FR.get, key="axe1_ages", help="Vide = tous les âges",
    )
    experiences = st.multiselect(
        "Expérience professionnelle", axe.EXPERIENCES, key="axe1_experiences",
        help="Années de travail déclarées. Vide = toutes",
    )
    postes = st.multiselect(
        "Poste", axe.POSTES, key="axe1_postes",
        help="Les 41 postes de l'enquête regroupés en 5 familles. Vide = tous",
    )
    situations = st.multiselect(
        "Situation professionnelle", list(axe.SITUATIONS_FR.values()), key="axe1_situations",
        help="Salariés, indépendants, étudiants… Vide = toutes",
    )

if not europe:
    st.warning("Choisissez au moins un pays européen dans la barre latérale.")
    st.stop()

# --- Calculs : tous dans analysis/axe_1.py ---
sel = axe.filtrer(survey, europe, ages, experiences, postes, situations)
vue_par_defaut = (list(europe) == accueil.EUROPE_DEFAUT
                  and not (ages or experiences or postes or situations))

n_fr = int((sel["Zone"] == "France").sum())
n_eu = int((sel["Zone"] == "Europe").sum())
pays_txt = ", ".join(accueil.NOMS_FR.get(c, c) for c in europe)
filtres_txt = " · ".join(
    [", ".join(axe.AGES_FR[a] for a in ages) if ages else "tous âges"]
    + ([", ".join(experiences)] if experiences else [])
    + ([", ".join(postes)] if postes else [])
    + ([", ".join(situations)] if situations else [])
)


def pts(valeur: float) -> str:
    """Écart en points pour st.metric, au format des autres pages : « -6,8 pts vs Europe »."""
    return f"{valeur:+.1f} pts vs Europe".replace(".", ",")


def population(indicateurs: list[str]) -> None:
    """Sous chaque figure : population étudiée, puis la légende-source (qui, année, n)."""
    t = axe.tableau(sel, indicateurs)
    bases = {z: t.loc[t["Zone"] == z, "base"] for z in ("France", "Europe")}

    def plage(serie: pd.Series) -> str:
        lo, hi = int(serie.min()), int(serie.max())
        return f"n = {fr_n(lo)}" if lo == hi else f"n = {fr_n(lo)} à {fr_n(hi)}"

    principal_fr, principal_eu = int(bases["France"].iloc[0]), int(bases["Europe"].iloc[0])
    st.markdown(
        f"**👥 Population étudiée : {fr_n(principal_fr + principal_eu)} répondants** "
        f"· France : **{fr_n(principal_fr)}** · Europe : **{fr_n(principal_eu)}** "
        f"({pays_txt}) · {filtres_txt}"
    )
    qui = " ; ".join(dict.fromkeys(t["base_texte"]))
    st.caption(
        f"Source : enquête Stack Overflow 2026 · Population : répondants volontaires vivant "
        f"en France ({plage(bases['France'])}) et dans {len(europe)} pays européens "
        f"({plage(bases['Europe'])}) · base : {qui} · {filtres_txt}. "
        "Non représentatif de l'ensemble des développeurs."
    )


def haltere(indicateurs: list[str], titre: str) -> None:
    """Figure en haltères : France en bleu, Europe en orange, une ligne par indicateur.
    Un indicateur dont une zone est sous le seuil d'effectif n'est pas tracé."""
    t = axe.tableau(sel, indicateurs)
    trop_petits = set(t.loc[t["base"] < axe.MIN_REPONDANTS, "indicateur"])
    donnees = t[~t["indicateur"].isin(trop_petits)].dropna(subset=["part"])
    if donnees.empty:
        st.info("Effectifs insuffisants pour tracer cette figure avec ces filtres.")
        return
    donnees = donnees.assign(marge_txt=donnees["marge"].map(lambda m: "± " + fr_pct(m, 1)))
    ordre = [axe.libelle(i) for i in indicateurs]
    y = alt.Y("indicateur:N", sort=ordre, title=None, axis=alt.Axis(labelLimit=320))
    x = alt.X("part:Q", title="Part des répondants",
              axis=alt.Axis(format="%", tickCount=6), scale=alt.Scale(domain=[0, 1]))
    infobulle = [alt.Tooltip("indicateur:N", title="Indicateur"), alt.Tooltip("Zone:N"),
                 alt.Tooltip("part:Q", title="Part", format=".1%"),
                 alt.Tooltip("marge_txt:N", title="Marge d'erreur (95 %)"),
                 alt.Tooltip("n:Q", title="Répondants concernés"),
                 alt.Tooltip("base:Q", title="Base (n)"),
                 alt.Tooltip("base_texte:N", title="Base")]
    trait = alt.Chart(donnees).mark_line(color=TRAIT, strokeWidth=3).encode(
        x=x, y=y, detail="indicateur:N")
    points = alt.Chart(donnees).mark_circle(size=220, opacity=1).encode(
        x=x, y=y, tooltip=infobulle,
        color=alt.Color("Zone:N", scale=ZONES, legend=alt.Legend(title=None, orient="top")))

    # Valeurs au-dessus du point France, en dessous du point Europe : jamais superposées.
    def _valeurs(zone: str, decalage: int) -> alt.Chart:
        return alt.Chart(donnees).transform_filter(alt.datum.Zone == zone).mark_text(
            dy=decalage, fontSize=11, fontWeight="bold").encode(
            x=x, y=y, color=alt.Color("Zone:N", scale=ZONES, legend=None),
            text=alt.Text("part:Q", format=".0%"))

    st.altair_chart(
        (trait + points + _valeurs("France", -16) + _valeurs("Europe", 16))
        .properties(height=alt.Step(56), title=titre),
        width="stretch",
    )
    if trop_petits:
        st.info(f"Masqué car sous {axe.MIN_REPONDANTS} répondants dans une zone : "
                + ", ".join(sorted(trop_petits)))
    population(indicateurs)


# --- Garde-fou : pas de figure sous l'effectif minimal ---
base_fr = axe.part(sel[sel["Zone"] == "France"], "utilise_ia")[2]
base_eu = axe.part(sel[sel["Zone"] == "Europe"], "utilise_ia")[2]
if min(base_fr, base_eu) < axe.MIN_REPONDANTS:
    st.warning(
        f"Avec ces filtres, seulement {fr_n(min(base_fr, base_eu))} répondants dans une zone "
        f"ont répondu à la question sur l'usage de l'IA au travail : sous le minimum de "
        f"{axe.MIN_REPONDANTS}, la marge d'erreur dépasserait ±10 points. Élargissez les "
        "filtres."
    )
    st.stop()

adoption = axe.ecart(sel, "utilise_ia")
quotidien = axe.ecart(sel, "quotidien")
formation = axe.ecart(sel, "forme_travail")

constat, explorer, donnees_tab = st.tabs(["Le constat", "Explorer", "Données"])

# =====================================================================================
# Onglet 1 · Le constat : 4 indicateurs et 3 figures
# =====================================================================================
with constat:
    for col, (code, titre_kpi) in zip(st.columns(4), [
        ("utilise_ia", "Utilisent l'IA au travail"),
        ("outil_1", "Utilisent un assistant de code"),
        ("quotidien", "Utilisateurs quotidiens"),
        ("forme_travail", "Formés à l'IA au travail"),
    ]):
        e = axe.ecart(sel, code)
        col.metric(titre_kpi, common.fmt(e["france"], "{:.0%}"), delta=pts(e["ecart"]),
                   delta_color="off",
                   help=f"Europe : {common.fmt(e['europe'], '{:.0%}')} · base France "
                        f"n = {e['base_france']} ({axe.INDICATEURS[code][2]})")

    if vue_par_defaut:
        st.markdown(
            "**En une phrase :** en France, moins de développeurs ont adopté l'IA au travail "
            "que chez leurs voisins européens, mais ceux qui l'ont adoptée s'en servent "
            "autant : le retard se joue à l'entrée, avec une formation au travail plus rare."
        )

    st.divider()

    # --- Figure 1 : l'adoption ---
    st.subheader("Qui utilise l'IA, et quels outils ?")
    haltere(["utilise_ia", "outil_1", "outil_2", "outil_3", "outil_4"],
            "Les Français adoptent moins l'IA au travail, pour chaque type d'outil"
            if vue_par_defaut else "Usage de l'IA au travail, par type d'outil")
    outils = [axe.ecart(sel, f"outil_{k}") for k in range(1, 5)]
    st.markdown(
        f"**Et alors ?** L'écart d'adoption ({fr_pts(adoption['ecart'])}, à ± "
        f"{fr_pts(adoption['marge']).lstrip('+')} près) "
        + ("dépasse la marge d'erreur" if adoption["significatif"]
           else "reste dans la marge d'erreur")
        + f". La France est en dessous sur {sum(o['ecart'] < 0 for o in outils)} types "
        f"d'outils sur 4, dont les agents et workflows automatisés, les plus avancés "
        f"({fr_pct(outils[2]['france'])} contre {fr_pct(outils[2]['europe'])}). Pour la DSI, "
        "la marge de progression est d'abord dans le nombre d'utilisateurs."
    )

    st.divider()

    # --- Figure 2 : l'intensité ---
    st.subheader("À quelle fréquence ?")
    haltere(["quotidien", "quotidien_1", "quotidien_2", "plus_2h"],
            "Une fois adoptée, l'IA est utilisée aussi souvent en France qu'en Europe"
            if vue_par_defaut else "Fréquence d'usage chez les utilisateurs")
    plus_2h = axe.ecart(sel, "plus_2h")
    st.markdown(
        "**Et alors ?** Chez ceux qui utilisent l'IA, l'usage quotidien est "
        + ("comparable" if not quotidien["significatif"] else "différent")
        + f" ({fr_pts(quotidien['ecart'])}, à ± {fr_pts(quotidien['marge']).lstrip('+')} "
        f"près), tout comme le temps passé : {fr_pct(plus_2h['france'])} des utilisateurs "
        f"quotidiens y consacrent plus de 2 h par jour, contre {fr_pct(plus_2h['europe'])}. "
        "Il ne s'agit pas d'intensifier l'usage, mais d'embarquer les non-utilisateurs."
    )

    st.divider()

    # --- Figure 3 : la formation ---
    st.subheader("Qui se forme, et comment ?")
    haltere(["forme", "forme_travail", "moyen_1", "moyen_3", "moyen_2"],
            "Les Français se forment moins à l'IA, surtout au travail"
            if vue_par_defaut else "Formation à l'IA l'an dernier")
    forme = axe.ecart(sel, "forme")
    collegues, outils_ia = axe.ecart(sel, "moyen_1"), axe.ecart(sel, "moyen_3")
    st.markdown(
        f"**Et alors ?** {fr_pct(forme['france'])} des répondants français se sont formés à "
        f"l'IA l'an dernier, contre {fr_pct(forme['europe'])} ; au travail, "
        f"{fr_pct(formation['france'])} contre {fr_pct(formation['europe'])} "
        f"({fr_pts(formation['ecart'])}). Ceux qui se forment apprennent plus souvent auprès de "
        f"leurs collègues ({fr_pct(collegues['france'])} contre {fr_pct(collegues['europe'])}) "
        f"et moins par les outils d'IA eux-mêmes ({fr_pct(outils_ia['france'])} contre "
        f"{fr_pct(outils_ia['europe'])}) : en France, la formation passe davantage par l'équipe."
    )

# =====================================================================================
# Onglet 2 · Explorer : par pays, par profil, répartitions, mise à l'épreuve
# =====================================================================================
with explorer:
    vue = st.radio(
        "Vue", ["Pays par pays", "Par profil", "Répartition des réponses", "Mise à l'épreuve"],
        horizontal=True, key="axe1_vue")

    if vue in ("Pays par pays", "Par profil"):
        themes = list(dict.fromkeys(t for t, _, _ in axe.INDICATEURS.values()))
        gauche, droite = st.columns([2, 1])
        with droite:
            theme = st.radio("Thème", themes, key="axe1_theme", horizontal=True)
        with gauche:
            choix = st.selectbox(
                "Indicateur", [c for c, (t, _, _) in axe.INDICATEURS.items() if t == theme],
                format_func=axe.libelle, key=f"axe1_indicateur_{theme}")

    if vue == "Pays par pays":
        detail = axe.par_pays(sel, choix)
        affiches = detail[detail["base"] >= axe.MIN_REPONDANTS].dropna(subset=["part"])
        moyenne = axe.part(sel[sel["Zone"] == "Europe"], choix)[0]
        st.subheader(f"{axe.libelle(choix)}, pays par pays")
        barres = alt.Chart(affiches).mark_bar(cornerRadiusEnd=4, height=18).encode(
            x=alt.X("part:Q", title="Part des répondants",
                    axis=alt.Axis(format="%", tickCount=6), scale=alt.Scale(domain=[0, 1])),
            y=alt.Y("pays:N", sort="-x", title=None),
            color=alt.condition(alt.datum.france, alt.value(FRANCE_COULEUR),
                                alt.value(EUROPE_COULEUR)),
            tooltip=[alt.Tooltip("pays:N", title="Pays"),
                     alt.Tooltip("part:Q", title="Part", format=".1%"),
                     alt.Tooltip("base:Q", title="Base (n)")])
        etiquettes = barres.mark_text(align="left", dx=4, fontSize=11).encode(
            text=alt.Text("part:Q", format=".0%"), color=alt.value("#191919"))
        couches = barres + etiquettes
        if moyenne is not None:
            couches += alt.Chart(pd.DataFrame({"m": [moyenne]})).mark_rule(
                strokeDash=[4, 3], color="#666666").encode(x="m:Q")
        st.altair_chart(couches.properties(height=34 * max(len(affiches), 3)),
                        width="stretch")
        st.caption("Pointillés : ensemble des pays européens retenus.")
        masques = detail[detail["base"] < axe.MIN_REPONDANTS]
        if not masques.empty:
            st.info("Masqués car sous " + str(axe.MIN_REPONDANTS) + " répondants : "
                    + ", ".join(f"{r.pays} (n = {r.base})" for r in masques.itertuples()))
        st.caption(
            "Source : enquête Stack Overflow 2026 · Population : répondants volontaires "
            f"({axe.INDICATEURS[choix][2]}), par pays ({filtres_txt}) : "
            + ", ".join(f"{r.pays} n = {fr_n(r.base)}" for r in affiches.itertuples())
            + ". Non représentatif de l'ensemble des développeurs.")

    elif vue == "Par profil":
        comparer = st.radio("Comparer selon", list(axe.SEGMENTS), key="axe1_comparer",
                            horizontal=True)
        colonne = axe.SEGMENTS[comparer]
        detail = axe.par_segment(sel, choix, colonne)
        traces = detail[detail["affiche"]].dropna(subset=["part"])
        st.subheader(f"{axe.libelle(choix)}, selon {comparer.lower()}")
        if traces.empty:
            st.info("Aucun groupe n'atteint le seuil d'effectif avec ces filtres.")
        else:
            ordre = list(dict.fromkeys(traces["segment"]))
            barres = alt.Chart(traces).mark_bar(cornerRadiusEnd=4).encode(
                y=alt.Y("segment:N", sort=ordre, title=None),
                yOffset=alt.YOffset("Zone:N", sort=["France", "Europe"]),
                x=alt.X("part:Q", title="Part des répondants",
                        axis=alt.Axis(format="%", tickCount=6), scale=alt.Scale(domain=[0, 1])),
                color=alt.Color("Zone:N", scale=ZONES,
                                legend=alt.Legend(title=None, orient="top")),
                tooltip=[alt.Tooltip("segment:N", title=comparer), alt.Tooltip("Zone:N"),
                         alt.Tooltip("part:Q", title="Part", format=".1%"),
                         alt.Tooltip("base:Q", title="Base (n)")])
            etiquettes = barres.mark_text(align="left", dx=4, fontSize=10).encode(
                text=alt.Text("part:Q", format=".0%"), color=alt.value("#191919"))
            st.altair_chart((barres + etiquettes).properties(height=alt.Step(24)),
                            width="stretch")
        masques = detail[~detail["affiche"]]
        if not masques.empty:
            st.info("Masqués car sous " + str(axe.MIN_REPONDANTS) + " répondants : "
                    + ", ".join(f"{r.segment} · {r.Zone} (n = {r.base})"
                                for r in masques.itertuples()))
        bases = detail.groupby("Zone")["base"].sum()
        st.caption(
            "Source : enquête Stack Overflow 2026 · Population : répondants volontaires "
            f"vivant en France (n = {fr_n(int(bases.get('France', 0)))}) et dans "
            f"{len(europe)} pays européens (n = {fr_n(int(bases.get('Europe', 0)))}) · "
            f"{axe.INDICATEURS[choix][2]} ayant renseigné « {comparer.lower()} » · "
            f"{filtres_txt}. Non représentatif de l'ensemble des développeurs.")

    elif vue == "Répartition des réponses":
        questions = {
            "Temps passé chaque jour avec l'IA": ("AIDaily", axe.TEMPS_QUOTIDIEN_FR,
                                                  "utilisateurs quotidiens d'IA"),
            "Formation à l'IA l'an dernier": ("LearnAI", axe.FORMATION_FR,
                                              "répondants à la question sur la formation"),
            **{f"Fréquence d'usage : {lib[0].lower() + lib[1:]}":
               (freq, axe.FREQUENCES_FR, "utilisateurs de ce type d'outil")
               for _, lib, freq in axe.OUTILS},
        }
        question = st.selectbox("Question", list(questions), key="axe1_repartition")
        colonne, libelles, qui = questions[question]
        rep = axe.repartition(sel, colonne, libelles).dropna(subset=["part"])
        st.subheader(question)
        if rep.empty or rep.groupby("Zone")["base"].first().min() < axe.MIN_REPONDANTS:
            st.info(f"Moins de {axe.MIN_REPONDANTS} répondants dans une zone pour cette "
                    "question avec ces filtres.")
        else:
            teintes = ["#cfe3fa", "#9cc5f3", "#5fa3ea", "#257de0", "#1559a8"][:len(libelles)]
            # Légende écrite à la main : la légende Altair écrase les barres empilées.
            st.markdown(" &nbsp; ".join(
                f"<span style='color:{c}'>■</span> {lib}"
                for c, lib in zip(teintes, libelles.values())), unsafe_allow_html=True)
            st.altair_chart(alt.Chart(rep).mark_bar().encode(
                y=alt.Y("Zone:N", sort=["France", "Europe"], title=None,
                        scale=alt.Scale(paddingInner=0.3)),
                x=alt.X("part:Q", stack="normalize", title="Part des répondants",
                        axis=alt.Axis(format="%")),
                color=alt.Color("reponse:N", legend=None,
                                scale=alt.Scale(domain=list(libelles.values()),
                                                range=teintes)),
                order=alt.Order("ordre:Q"),
                tooltip=[alt.Tooltip("Zone:N"), alt.Tooltip("reponse:N", title="Réponse"),
                         alt.Tooltip("part:Q", title="Part", format=".1%"),
                         alt.Tooltip("n:Q", title="Répondants"),
                         alt.Tooltip("base:Q", title="Base (n)")],
            ).properties(height=alt.Step(48)), width="stretch")
            bases = rep.groupby("Zone")["base"].first()
            st.caption(
                "Source : enquête Stack Overflow 2026 · Population : répondants volontaires "
                f"({qui}) vivant en France (n = {fr_n(int(bases['France']))}) et dans "
                f"{len(europe)} pays européens (n = {fr_n(int(bases['Europe']))}) · "
                f"{filtres_txt}. Non représentatif de l'ensemble des développeurs.")

    else:  # Mise à l'épreuve
        st.markdown(
            "**L'affirmation éprouvée :** *« en France, moins de répondants utilisent l'IA au "
            "travail qu'en Europe »*. Chaque test pourrait la faire tomber ; ils sont "
            "recalculés selon les filtres."
        )
        preuves = axe.table_de_preuves(sel)
        verdicts = {True: "✅ Tient", False: "❌ Ne tient pas"}
        st.table(
            preuves.assign(tient=preuves["tient"].map(
                lambda v: verdicts.get(v, "— Non calculable")))
            .rename(columns={"test": "Test", "resultat": "Résultat", "tient": "Verdict"})
            .set_index("Test"))

        st.subheader("L'écart tient-il dans chaque groupe ?")
        segment = st.radio("Découper selon", list(axe.SEGMENTS), key="axe1_segment_epreuve",
                           horizontal=True, index=1)
        ecarts = axe.ecarts_par_segment(sel, "utilise_ia", axe.SEGMENTS[segment])
        if ecarts.empty:
            st.info(f"Aucun groupe ne compte {axe.MIN_REPONDANTS} répondants dans chaque "
                    "zone.")
        else:
            ecarts = ecarts.assign(bas=ecarts["ecart"] - ecarts["marge"],
                                   haut=ecarts["ecart"] + ecarts["marge"])
            y = alt.Y("segment:N", sort=list(ecarts["segment"]), title=None)
            x = alt.X("ecart:Q", title="Écart France − Europe (points), avec sa marge "
                      "d'erreur", axis=alt.Axis(tickCount=8))
            moustaches = alt.Chart(ecarts).mark_rule(color="#9cc5f3", strokeWidth=3).encode(
                y=y, x="bas:Q", x2="haut:Q")
            points = alt.Chart(ecarts).mark_circle(size=160, color=FRANCE_COULEUR,
                                                   opacity=1).encode(
                y=y, x=x, tooltip=[alt.Tooltip("segment:N", title=segment),
                                   alt.Tooltip("ecart:Q", title="Écart (pts)", format="+.1f"),
                                   alt.Tooltip("france:Q", title="France", format=".0%"),
                                   alt.Tooltip("europe:Q", title="Europe", format=".0%"),
                                   alt.Tooltip("base_france:Q", title="France n"),
                                   alt.Tooltip("base_europe:Q", title="Europe n")])
            zero = alt.Chart(pd.DataFrame({"z": [0]})).mark_rule(color="#666666").encode(
                x="z:Q")
            st.altair_chart((zero + moustaches + points).properties(
                height=max(60 * len(ecarts), 120)), width="stretch")
            st.caption(
                "Lecture : un point à gauche de la ligne verticale signifie moins "
                "d'utilisateurs en France ; si le trait ne coupe pas la ligne, l'écart dépasse "
                "la marge d'erreur. Chaque groupe est plus petit que l'ensemble, donc sa marge "
                "est plus large : c'est la régularité du signe qui compte.")
            st.caption(
                "Source : enquête Stack Overflow 2026 · Population : répondants volontaires "
                f"ayant répondu sur l'usage de l'IA au travail · {filtres_txt} · groupes d'au "
                f"moins {axe.MIN_REPONDANTS} répondants par zone : "
                + ", ".join(f"{r.segment} (France n = {fr_n(r.base_france)}, Europe "
                            f"n = {fr_n(r.base_europe)})" for r in ecarts.itertuples()) + ".")

        st.subheader("Le statut de chaque affirmation")
        st.table(pd.DataFrame([
            ("Moins de répondants utilisent l'IA au travail en France qu'en Europe", "Motif",
             "Tient dans les tests ci-dessus : marge d'erreur, 8 pays, groupes, composition"),
            ("L'écart touche chaque type d'outil, dont les agents", "Constat",
             "Calculé sur 648 répondants en France ; écarts au-delà de la marge d'erreur"),
            ("Les utilisateurs français s'en servent aussi souvent", "Constat",
             "Écart de l'usage quotidien dans la marge d'erreur (488 utilisateurs en France)"),
            ("Les Français se forment moins à l'IA au travail", "Constat",
             "Écart de −7 points, au-delà de la marge d'erreur (794 répondants en France)"),
            ("Le retard vient de l'accès et de la formation en entreprise", "Hypothèse",
             "Plausible (écart concentré chez les salariés, quasi nul chez les étudiants), "
             "non démontré : l'enquête ne dit pas ce que l'employeur fournit ou autorise"),
        ], columns=["Affirmation", "Niveau", "Sur quoi elle repose"]).set_index("Affirmation"))
        st.caption("Statuts vérifiés sur la population par défaut (8 pays, tous profils).")

# =====================================================================================
# Onglet 3 · Données : les tables derrière les figures, et d'où elles viennent
# =====================================================================================
with donnees_tab:
    st.markdown("**Toutes les valeurs de l'axe** : une ligne par indicateur et par zone.")
    complet = axe.tableau(sel, list(axe.INDICATEURS))
    st.dataframe(
        complet[["indicateur", "Zone", "part", "n", "base", "marge", "base_texte"]],
        hide_index=True,
        column_config={
            "indicateur": "Indicateur",
            "part": st.column_config.NumberColumn("Part", format="percent"),
            "n": st.column_config.NumberColumn("Ont coché la réponse"),
            "base": st.column_config.NumberColumn("Base (répondants à la question)"),
            "marge": st.column_config.NumberColumn("Marge d'erreur (±, 95 %)",
                                                   format="percent"),
            "base_texte": "Qui a répondu",
        },
    )
    st.download_button(
        "Télécharger la table (CSV)", complet.to_csv(index=False).encode("utf-8"),
        file_name="axe1_adoption_ia.csv", mime="text/csv", key="axe1_telecharger",
    )

    st.markdown("**Qui répond à quoi, avec vos filtres** : le questionnaire est filtré, "
                "chaque part est donc calculée sur sa propre base.")
    st.dataframe(axe.entonnoir(sel), hide_index=True,
                 column_config={"etape": "Étape du questionnaire",
                                "France": st.column_config.NumberColumn("France"),
                                "Europe": st.column_config.NumberColumn("Europe")})

    st.markdown("**Les questions de l'enquête**")
    st.table(pd.DataFrame([
        ("AISelect", "Do you currently use AI tools or AI agents in your role at work?",
         "Choix multiples", "Répondants arrivés à la section IA"),
        ("AIFreq_1 à 4", "How often do you use each of these AI tools or AI agents in your "
         "role at work?", "Une fréquence par outil", "Ceux qui ont coché l'outil dans AISelect"),
        ("AIDaily", "How much of your workday do you use AI tools to help you work?",
         "Choix unique", "Ceux qui utilisent au moins un outil chaque jour"),
        ("LearnAI", "In the last year, did you spend time learning AI programming or "
         "AI-enabled tooling on your own or at work?", "Choix unique", "Tous les répondants"),
        ("LearnAIHow", "How did you learn to code for AI in the past year?", "Choix multiples",
         "Ceux qui se sont formés (LearnAI = oui)"),
        ("Age, WorkExp, Role, Employment", "Âge, années d'expérience professionnelle, poste, "
         "situation professionnelle", "Segments", "Tous les répondants"),
    ], columns=["Colonne", "Question (texte original)", "Type", "Posée à"]).set_index("Colonne"))

    with st.expander("D'où viennent les données, et ce qu'elles ne disent pas"):
        st.markdown(
            "- **Producteur** : Stack Overflow, enquête annuelle auprès des développeurs "
            "([restitution officielle](https://survey.stackoverflow.co/2026)).\n"
            "- **Collecte** : questionnaire en ligne rempli par des **volontaires**, plus "
            "engagés que la moyenne : les parts décrivent ces répondants, pas l'ensemble de "
            "la profession.\n"
            "- **Unité** : une ligne = un répondant.\n"
            "- **Qui manque** : les développeurs qui ne fréquentent pas Stack Overflow, et "
            "ceux qui ont arrêté le questionnaire avant les questions sur l'IA.\n"
            "- **Marge d'erreur** : intervalle de confiance à 95 % d'une part, "
            "1,96 × √(p(1 − p)/n) ; pas de figure sous 100 répondants par zone."
        )

    with st.expander("Journal d'exploration : je remarque, je me demande"):
        st.markdown(
            "Observations de l'exploration, sur la population par défaut.\n\n"
            "1. **Je remarque** que 25 % des répondants français n'utilisent pas l'IA au "
            "travail, contre 18 % en Europe. **Je me demande** si cela tient à leur profil.\n"
            "2. **Je remarque** que la France est la dernière des 9 pays, au coude à coude avec "
            "le Royaume-Uni (76 %), loin de l'Espagne (89 %). **Je me demande** si l'écart vient "
            "d'un seul pays de comparaison.\n"
            "3. **Je remarque** que les 4 types d'outils sont moins cités en France, les "
            "chatbots (54 % contre 63 %) et les agents (17 % contre 24 %) surtout. **Je me "
            "demande** si les utilisateurs français sont aussi moins assidus.\n"
            "4. **Je remarque** que, parmi les utilisateurs, 72 % s'en servent chaque jour des "
            "deux côtés. **Je me demande** si le temps passé diffère.\n"
            "5. **Je remarque** que la part des plus de 2 h par jour est proche (49 % contre "
            "51 %). **Je me demande** si l'écart d'adoption se concentre dans un groupe.\n"
            "6. **Je remarque** que l'écart est de −9 points chez les salariés, mais quasi nul "
            "chez les étudiants (62 % des deux côtés). **Je me demande** si c'est "
            "l'entreprise qui fait la différence.\n"
            "7. **Je remarque** que 30 % des Français ne se sont pas formés à l'IA, contre "
            "25 %. **Je me demande** où se fait la différence : seul ou au travail ?\n"
            "8. **Je remarque** que les Français formés apprennent plus par leurs collègues "
            "(43 % contre 38 %) et moins par les outils d'IA (43 % contre 51 %). **Je me "
            "demande** si la formation entre pairs est un levier pour la DSI."
        )

    st.caption(
        f"Source : enquête Stack Overflow 2026 · Population : répondants volontaires vivant en "
        f"France (n = {fr_n(n_fr)}) et dans {len(europe)} pays européens (n = {fr_n(n_eu)}) "
        f"· {filtres_txt}. Non représentatif de l'ensemble des développeurs."
    )
