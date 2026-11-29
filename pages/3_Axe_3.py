"""Axe 3 — Outils et modèles : quoi fournir ? Uniquement de la présentation.

Question de la DSI : quels assistants de code et quels fournisseurs de modèles
fournir, y a-t-il une option européenne (Mistral), et pourquoi les développeurs
changent-ils d'outil ?
La logique est dans analysis/axe_3.py. Les clés de widgets de cet axe commencent par axe3_.
"""
import streamlit as st

st.set_page_config(page_title="Axe 3 · Outils et modèles", layout="wide")

import textwrap  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402

from analysis import accueil, axe_3, config, load  # noqa: E402
from ui import common  # noqa: E402

FRANCE_COULEUR = "#257de0"  # le message
EUROPE_COULEUR = "#f47230"  # Europe en orange

st.title("Axe 3 · Outils et modèles : quoi fournir ?")
st.caption("Quels assistants de code et quels fournisseurs de modèles fournir, "
           "y a-t-il une option européenne, et pourquoi les développeurs changent-ils "
           "d'outil ? · Enquête Stack Overflow 2026")

survey = common.load_year(config.MAIN_YEAR)

# --- Filtres (barre latérale), chacun avec sa valeur par défaut ---
with st.sidebar:
    st.subheader("Filtres de l'axe 3")
    europe = st.multiselect(
        "Pays européens comparés à la France", accueil.EUROPE_DEFAUT,
        default=accueil.EUROPE_DEFAUT, format_func=lambda c: accueil.NOMS_FR.get(c, c),
        key="axe3_europe")
    roles = st.multiselect("Poste", sorted(survey["Role"].dropna().unique()),
                           default=[], key="axe3_roles", help="Vide = tous les postes")

if not europe:
    st.warning("Choisissez au moins un pays européen dans la barre latérale.")
    st.stop()

# --- Calculs : tous dans analysis/axe_3.py ---
selection = axe_3.filtrer_population(survey, europe, roles)
common.stop_if_empty(selection)
france = selection[selection["Zone"] == "France"]
europe_sel = selection[selection["Zone"] == "Europe"]
if france.empty:
    st.warning("Aucun répondant en France ne correspond à ces filtres.")
    st.stop()

agents_comp = axe_3.code_agents_compare(selection)
llms_comp = axe_3.llm_vendors_compare(selection)
switch_comp = axe_3.switch_compare(selection)
k_fr, k_eu = axe_3.kpis(france), axe_3.kpis(europe_sel)
vue_par_defaut = list(europe) == accueil.EUROPE_DEFAUT and not roles

n_fr = int((selection["Zone"] == "France").sum())
n_eu = int((selection["Zone"] == "Europe").sum())
filtres_txt = "tous postes" if not roles else ", ".join(roles)

def legende(question: str, base_fr: int, base_eu: int | None = None) -> None:
    """Légende-source sous chaque figure : source, population, dénominateur."""
    eu = "" if base_eu is None else f" et dans {len(europe)} pays européens (n = {base_eu})"
    st.caption(
        f"Source : enquête Stack Overflow 2026 · répondants volontaires vivant en France "
        f"(n = {base_fr}){eu} ayant répondu à la question « {question} » · {filtres_txt}. "
        "Non représentatif de l'ensemble des développeurs."
    )

def _ecart(part_fr: float | None, part_eu: float | None) -> str | None:
    """Écart France − Europe en points de pourcentage, pour st.metric."""
    if part_fr is None or part_eu is None:
        return None
    return f"{100 * (part_fr - part_eu):+.1f} pts vs Europe".replace(".", ",")

def barres_comparees(table, titre: str, xlabel: str = "Part des répondants",
                     figsize_hauteur: float = 0.62) -> None:
    """Barres horizontales groupées France / Europe à partir d'une table longue
    (colonnes option, Zone, share), dans le style de la figure-clé de l'axe 4 :
    France en bleu et gras, Europe en orange. Ne calcule rien."""
    large = table.pivot(index="option", columns="Zone", values="share").dropna()
    large = large.sort_values("France")
    fig, ax = plt.subplots(figsize=(9, figsize_hauteur * max(len(large), 3) + 1.6))
    y = range(len(large))
    h = 0.38
    barres_fr = ax.barh([i + h / 2 for i in y], large["France"], height=h,
                        color=FRANCE_COULEUR, label="France")
    barres_eu = ax.barh([i - h / 2 for i in y], large["Europe"], height=h,
                        color=EUROPE_COULEUR, label="Europe")
    ax.bar_label(barres_fr, labels=[f"{v:.0%}" for v in large["France"]], padding=3,
                 fontsize=9, color=FRANCE_COULEUR, fontweight="bold")
    ax.bar_label(barres_eu, labels=[f"{v:.0%}" for v in large["Europe"]], padding=3,
                 fontsize=8, color=EUROPE_COULEUR)
    ax.set_yticks(list(y), large.index)
    ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax.set_xlim(0, 1)
    ax.set_xlabel(xlabel, color="#666666")
    ax.set_title(textwrap.fill(titre, 70), loc="left", fontsize=12, fontweight="bold",
                 pad=24)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2,
              fontsize=9)
    for cote in ("top", "right", "left"):
        ax.spines[cote].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis="x", color="#eeeeee")
    ax.set_axisbelow(True)
    fig.tight_layout()
    common.show_figure(fig)

# --- Garde-fou : pas de figure sous l'effectif minimal ---
base_min = int(min(
    france[axe_3.QUESTION_AGENTS].notna().sum(),
    france[axe_3.QUESTION_LLMS].notna().sum(),
))
if base_min < accueil.MIN_REPONDANTS:
    st.warning(
        f"Avec ces filtres, seulement {base_min} répondants en France ont répondu aux "
        f"questions sur les outils : sous le minimum de {accueil.MIN_REPONDANTS}, "
        "la marge d'erreur dépasserait ±10 points. Élargissez les filtres."
    )
    st.stop()

constat, explorer, donnees_tab = st.tabs(["Le constat", "Explorer", "Données"])

# =====================================================================================
# Onglet 1 · Le constat
# =====================================================================================
with constat:
    m_fr, m_eu = k_fr["mistral_llm"], k_eu["mistral_llm"]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Assistant n°1 en France", k_fr["top_agent"] or "—",
                common.fmt(k_fr["top_agent_share"], "{:.0%}"), delta_color="off",
                help=f"Europe : {k_eu['top_agent'] or '—'} "
                     f"({common.fmt(k_eu['top_agent_share'], '{:.0%}')})")
    col2.metric("Fournisseur n°1 en France", k_fr["top_llm"] or "—",
                common.fmt(k_fr["top_llm_share"], "{:.0%}"), delta_color="off",
                help=f"Europe : {k_eu['top_llm'] or '—'} "
                     f"({common.fmt(k_eu['top_llm_share'], '{:.0%}')})")
    col3.metric("Ont changé d'outil IA (France)",
                common.fmt(k_fr["share_switched"], "{:.0%}"),
                _ecart(k_fr["share_switched"], k_eu["share_switched"]), delta_color="off")
    col4.metric("Mistral AI (UE) — France",
                "—" if m_fr is None else common.fmt(m_fr[1], "{:.0%}"),
                None if m_fr is None else _ecart(m_fr[1], None if m_eu is None else m_eu[1]),
                delta_color="off")

    # Figure-clé : les fournisseurs de modèles, où la France se distingue par Mistral AI.
    titre = ("Mistral AI, option européenne : près de trois fois plus citée en France "
             "que chez ses voisins"
             if vue_par_defaut else
             "Fournisseurs de modèles IA utilisés dans l'année écoulée")
    llms_fig = llms_comp.assign(option=llms_comp["option"].replace(
        {axe_3.EUROPEAN_LLM: f"{axe_3.EUROPEAN_LLM} (UE)"}))
    barres_comparees(llms_fig, titre)

    st.markdown(
        f"**👥 Population étudiée : {common.fmt(n_fr + n_eu, '{:,}')} répondants** "
        f"· France : **{common.fmt(n_fr, '{:,}')}** · Europe : **{common.fmt(n_eu, '{:,}')}** "
        f"· {filtres_txt}"
    )
    legende("Fournisseurs de modèles IA utilisés (choix multiples)",
            int(france[axe_3.QUESTION_LLMS].notna().sum()),
            int(europe_sel[axe_3.QUESTION_LLMS].notna().sum()))

    st.markdown(
        """
- **Licences prioritaires** : Claude Code et GitHub Copilot dominent en France comme
  chez les voisins — ce sont les outils à contractualiser en premier.
- **Option européenne** : la demande Mistral existe en France bien plus qu'ailleurs ;
  une politique « européenne d'abord » est crédible si elle est accompagnée.
- **Fidélité faible** : une majorité d'utilisateurs a changé d'outil dans l'année,
  d'abord pour la qualité — prévoir des contrats réévaluables.
"""
    )

# =====================================================================================
# Onglet 2 · Explorer : un point de vue par graphique
# =====================================================================================
with explorer:
    vue = st.radio(
        "Vue", ["Assistants de code", "Raisons du changement d'outil",
                "Mistral AI par pays"],
        horizontal=True, key="axe3_vue")

    if vue == "Assistants de code":
        st.subheader("Quels assistants de code sont réellement utilisés ?")
        agents_fig = agents_comp.assign(option=agents_comp["option"].replace(
            {axe_3.EUROPEAN_AGENT: f"{axe_3.EUROPEAN_AGENT} (UE)"}))
        barres_comparees(agents_fig,
                         "Assistants de code utilisés dans l'année écoulée "
                         "(choix multiples)")
        legende("Assistants de code utilisés (choix multiples)",
                int(france[axe_3.QUESTION_AGENTS].notna().sum()),
                int(europe_sel[axe_3.QUESTION_AGENTS].notna().sum()))
        row = axe_3.code_agents_table(france)
        row = row.loc[row["option"] == axe_3.EUROPEAN_AGENT]
        if not row.empty:
            n_mistral_vibe = int(row["n"].iloc[0])
            message = (f"⚠️ {axe_3.EUROPEAN_AGENT} : n = {n_mistral_vibe} répondants en "
                       "France — ordre de grandeur indicatif, à ne pas sur-interpréter.")
            (st.warning if n_mistral_vibe < config.MIN_N else st.caption)(message)

    elif vue == "Raisons du changement d'outil":
        st.subheader("Pourquoi les développeurs changent-ils d'outil ?")
        REASONS_FR = {
            "better output quality": "Meilleure qualité des résultats",
            "my organization required or recommended a different tool":
                "Mon entreprise a imposé ou recommandé un autre outil",
            "better integration with my workflow or development environment":
                "Meilleure intégration à mon flux de travail",
            "lower cost": "Coût plus faible",
            "another reason (write in)": "Autre raison",
            "the previous tool became too expensive, limited, or unavailable":
                "L'outil précédent est devenu trop cher, limité ou indisponible",
            "better support for agents, automation, or coding workflows":
                "Meilleur support des agents et de l'automatisation",
            "access to a preferred model or provider":
                "Accès à un modèle ou fournisseur préféré",
            "better security, privacy, or compliance":
                "Meilleure sécurité, confidentialité, conformité",
            "for a specific feature": "Pour une fonctionnalité précise",
        }
        if switch_comp.empty:
            st.info("Aucun répondant n'a changé d'outil IA dans cette population.")
        else:
            switch_fig = switch_comp.assign(
                option=switch_comp["option"].map(REASONS_FR)
                .fillna(switch_comp["option"]))
            barres_comparees(switch_fig,
                             "Raisons du changement d'outil IA, parmi ceux qui ont changé",
                             xlabel="Part des répondants ayant changé d'outil")
            legende("Raisons du changement d'outil (parmi ceux qui ont changé)",
                    int(france[axe_3.QUESTION_SWITCH].str.startswith(
                        axe_3.SWITCH_YES, na=False).sum()),
                    int(europe_sel[axe_3.QUESTION_SWITCH].str.startswith(
                        axe_3.SWITCH_YES, na=False).sum()))

    else:
        st.subheader("L'option européenne Mistral AI, pays par pays")
        mp = axe_3.mistral_par_pays(selection).dropna(subset=["part"])
        if mp.empty:
            st.info("Aucune donnée sur les fournisseurs de modèles dans cette population.")
        else:
            data = mp.iloc[::-1]  # la plus grande barre en haut
            fig, ax = plt.subplots(figsize=(9, 0.55 * len(data) + 1.6))
            couleurs = [FRANCE_COULEUR if p == "France" else "#c2c2c2"
                        for p in data["pays"]]
            barres = ax.barh(data["pays"], data["part"], color=couleurs, height=0.7)
            ax.bar_label(barres, labels=[f"{v:.0%}" for v in data["part"]], padding=3,
                         fontsize=9, color="#191919")
            ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
            ax.set_xlim(0, max(float(data["part"].max()) * 1.15, 0.05))
            ax.set_xlabel("Part des répondants utilisant Mistral AI", color="#666666")
            ax.set_title("Mistral AI, choix européen : la France nettement en tête",
                         loc="left", fontsize=12, fontweight="bold")
            for cote in ("top", "right", "left"):
                ax.spines[cote].set_visible(False)
            ax.tick_params(length=0)
            ax.grid(axis="x", color="#eeeeee")
            ax.set_axisbelow(True)
            fig.tight_layout()
            common.show_figure(fig)
            legende("Utilisation de Mistral AI par pays (choix multiples)",
                    int(mp["base"].sum()) - int(mp.loc[mp["pays"] != "France", "base"].sum())
                    if (mp["pays"] == "France").any() else 0)

# =====================================================================================
# Onglet 3 · Données : les tables derrière les figures
# =====================================================================================
with donnees_tab:
    pct = st.column_config.NumberColumn(format="percent")
    schema = common.load_schema(config.MAIN_YEAR)
    for col in (axe_3.QUESTION_AGENTS, axe_3.QUESTION_LLMS, axe_3.QUESTION_SWITCH):
        st.caption(f"`{col}` — {load.question_text(schema, col)}")
    st.markdown("**Fournisseurs de modèles** (table de la figure-clé)")
    st.dataframe(llms_comp, hide_index=True, column_config={"share": pct})
    st.markdown("**Assistants de code** — une ligne par option et par zone")
    st.dataframe(agents_comp, hide_index=True, column_config={"share": pct})
    st.markdown("**Raisons du changement d'outil** — une ligne par raison et par zone")
    st.dataframe(switch_comp, hide_index=True, column_config={"share": pct})
    st.markdown("**Mistral AI par pays**")
    st.dataframe(axe_3.mistral_par_pays(selection), hide_index=True,
                 column_config={"part": pct})