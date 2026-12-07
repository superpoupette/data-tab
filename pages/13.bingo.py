import gspread
import pandas as pd
import streamlit as st

from google.oauth2.service_account import Credentials


# --------------------------------------------------
# Configuration générale
# --------------------------------------------------

st.set_page_config(
    page_title="Bingo",
    page_icon="🎯",
    layout="wide"
)


# --------------------------------------------------
# Configuration Google Sheets
# --------------------------------------------------

SHEET_ID_SUCCES = "1rec6RNx7eViF3XxYovrVdGmsu22PXP0GoLDNVc0JNJg"


@st.cache_resource
def get_sheet_bingo():

    credentials = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets"
        ]
    )

    client = gspread.authorize(credentials)

    return client.open_by_key(
        SHEET_ID_SUCCES
    ).worksheet("bingo")


@st.cache_data(ttl=300)
def load_bingo_google_sheet():

    sheet = get_sheet_bingo()

    data = sheet.get_all_records()

    return pd.DataFrame(data)


# --------------------------------------------------
# Chargement des données
# --------------------------------------------------

try:

    tableau = load_bingo_google_sheet()

except Exception as erreur:

    st.error(
        f"Impossible de charger le Bingo depuis Google Sheets : {erreur}"
    )

    st.stop()


# --------------------------------------------------
# Vérification des colonnes
# --------------------------------------------------

COLONNES_ATTENDUES = [
    "Année",
    "Type",
    "Numéro",
    "Case",
    "Titre",
    "Auteur",
    "Date",
    "Image",
]

colonnes_manquantes = [
    colonne
    for colonne in COLONNES_ATTENDUES
    if colonne not in tableau.columns
]

if colonnes_manquantes:

    st.error(
        "Colonnes manquantes dans Google Sheets : "
        + ", ".join(colonnes_manquantes)
    )

    st.stop()


# --------------------------------------------------
# Affichage du Bingo
# --------------------------------------------------

st.title("🎯 Bingo")

st.markdown(
    f"**Nombre de cases :** {len(tableau)}"
)

st.dataframe(
    tableau[COLONNES_ATTENDUES],
    use_container_width=True,
    hide_index=True
)
