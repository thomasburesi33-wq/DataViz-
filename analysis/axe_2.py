"""
Axe 2 — Freins et confiance.
"""
from __future__ import annotations
import pandas as pd
from analysis import indicators

QUESTION = "AIAvoid" 
AXIS_FILTER = "Age"

# Liste des 8 pays européens + la France (les noms doivent correspondre EXACTEMENT à ta colonne 'Country' dans le CSV)
PAYS_CIBLES = [
    "France", "Germany", "United Kingdom", "Netherlands", 
    "Spain", "Italy", "Poland", "Sweden", "Switzerland"
]

# Dictionnaire de traduction des pays pour l'affichage
TRADUCTION_PAYS = {
    "France": "France",
    "Germany": "Allemagne",
    "United Kingdom": "Royaume-Uni",
    "Netherlands": "Pays-Bas",
    "Spain": "Espagne",
    "Italy": "Italie",
    "Poland": "Pologne",
    "Sweden": "Suède",
    "Switzerland": "Suisse"
}

TRADUCTION_AIAVOID = {
    "I do not avoid using AI at work or school": "Je n'évite pas l'IA",
    "Issues with privacy or security": "Problèmes de confidentialité/sécurité",
    "Concern over losing job skills or training an AI to replace you": "Peur de perdre ses compétences",
    "Moral or ethical concerns": "Préoccupations morales/éthiques",
    "Environmental concerns": "Préoccupations environnementales",
    "Difficulty or lack of training": "Manque de formation",
    "Other, please specify:": "Autre"
}

def filter_axis(df: pd.DataFrame, values: list[str]) -> pd.DataFrame:
    return df[df[AXIS_FILTER].isin(values)] if values else df

def filter_countries(df: pd.DataFrame, values: list[str]) -> pd.DataFrame:
    """Filtre le dataframe sur les pays sélectionnés."""
    if not values:
        return pd.DataFrame() # Si aucune sélection, on renvoie un dataframe vide
    return df[df['Country'].isin(values)]

def main_table(df: pd.DataFrame) -> pd.DataFrame:
    """Renvoie la table traduite en français pour la figure principale."""
    df_table = indicators.share_multi(df, QUESTION)
    if 'option' in df_table.columns:
        df_table['option'] = df_table['option'].replace(TRADUCTION_AIAVOID)
    return df_table