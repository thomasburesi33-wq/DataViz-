"""Point d'entrée de l'application : le menu de navigation (présentation uniquement).

Lancer avec : uv run streamlit run app.py
Chaque page vit dans pages/ ; ce fichier ne fait que nommer les pages dans le menu.
"""
import streamlit as st

st.set_page_config(page_title="IA et développeurs · DSI", layout="wide")

menu = st.navigation([
    st.Page("pages/0_Synthese.py", title="Synthèse", default=True),
    st.Page("pages/1_Axe_1.py", title="Adoption"),
    st.Page("pages/2_Axe_2.py", title="Freins"),
    st.Page("pages/3_Axe_3.py", title="Outils"),
    st.Page("pages/4_Axe_4.py", title="Usages"),
    # st.Page("pages/5_Axe_5.py", title="…", icon="…"),  # à ajouter quand l'axe 5 existe
])
menu.run()
