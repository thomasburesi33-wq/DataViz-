"""
Axe 2 — Freins et confiance.
"""
from __future__ import annotations
import pandas as pd
from analysis import indicators

QUESTION = "AIAvoid" 
AXIS_FILTER = "Age"

# Liste des 8 pays européens + la France
PAYS_CIBLES = [
    "France", "Germany", "United Kingdom", "Netherlands", 
    "Spain", "Italy", "Poland", "Sweden", "Switzerland"
]

# Traductions des pays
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

# Traductions des freins
TRADUCTION_AIAVOID = {
    "I do not avoid using AI at work or school": "Je n'évite pas l'IA",
    "Issues with privacy or security": "Problèmes de confidentialité/sécurité",
    "Concern over losing job skills or training an AI to replace you": "Peur de perdre ses compétences",
    "Moral or ethical concerns": "Préoccupations morales/éthiques",
    "Environmental concerns": "Préoccupations environnementales",
    "Difficulty or lack of training": "Manque de formation",
    "Other, please specify:": "Autre"
}

# Traductions des tranches d'âge (⚠️ à adapter si les libellés exacts dans votre CSV sont différents)
TRADUCTION_AGE = {
    "Under 18 years old": "Moins de 18 ans",
    "18-24 years old": "18-24 ans",
    "25-34 years old": "25-34 ans",
    "35-44 years old": "35-44 ans",
    "45-54 years old": "45-54 ans",
    "55-64 years old": "55-64 ans",
    "65 years or older": "65 ans ou plus",
    "Prefer not to say": "Préfère ne pas répondre"
}

def filter_axis(df: pd.DataFrame, values: list[str]) -> pd.DataFrame:
    return df[df[AXIS_FILTER].isin(values)] if values else df

def filter_countries(df: pd.DataFrame, values: list[str]) -> pd.DataFrame:
    if not values:
        return pd.DataFrame() 
    return df[df['Country'].isin(values)]

def main_table(df: pd.DataFrame) -> pd.DataFrame:
    df_table = indicators.share_multi(df, QUESTION)
    if 'option' in df_table.columns:
        df_table['option'] = df_table['option'].replace(TRADUCTION_AIAVOID)
    return df_table