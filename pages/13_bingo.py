import gspread
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import html
import base64
import mimetypes

from pathlib import Path
from datetime import date, datetime
from google.oauth2.service_account import Credentials


# --------------------------------------------------
# CONFIGURATION GÉNÉRALE
# --------------------------------------------------

st.set_page_config(
    page_title="Bingo",
    page_icon="🎯",
    layout="wide"
)

st.title("Bingo")


# --------------------------------------------------
# CONFIGURATION GOOGLE SHEETS
# --------------------------------------------------

SHEET_ID_SUCCES = "1rec6RNx7eViF3XxYovrVdGmsu22PXP0GoLDNVc0JNJg"

# Le dossier "images/succes" est situé à la racine du projet,
# comme dans la page Succès.
BASE_DIR = Path(__file__).resolve().parent.parent
DOSSIER_IMAGES_SUCCES = BASE_DIR / "images" / "succes"

IMAGES_DEFAUT_SUCCES = {
    "sport": "sport.png",
    "dessin": "dessin.png",
    "danse": "danse.png",
    "creatif": "creatif.png",
    "divers": "divers.png",
    "bienetre": "bienetre.png",
    "culture": "culture.png",
}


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


@st.cache_resource
def get_sheet_objectif():

    credentials = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets"
        ]
    )

    client = gspread.authorize(credentials)

    return client.open_by_key(
        SHEET_ID_SUCCES
    ).worksheet("objectif")


@st.cache_data(ttl=300)
def load_objectif_google_sheet():

    sheet = get_sheet_objectif()

    data = sheet.get_all_records()

    return pd.DataFrame(data)


@st.cache_data
def charger_images_succes():

    images = {}

    if not DOSSIER_IMAGES_SUCCES.exists():
        return images

    extensions_autorisees = {".png", ".jpg", ".jpeg", ".webp"}

    for chemin in DOSSIER_IMAGES_SUCCES.iterdir():

        if chemin.is_file() and chemin.suffix.lower() in extensions_autorisees:
            try:
                images[chemin.name] = chemin.read_bytes()
            except OSError:
                pass

    return images


def image_succes_en_data_uri(nom_image, categorie, images):

    nom_fichier = ""

    if nom_image is not None and not pd.isna(nom_image):
        nom_fichier = Path(str(nom_image).strip()).name

    contenu_image = images.get(nom_fichier) if nom_fichier else None

    # Si l'image personnalisée n'existe pas, on utilise celle de la catégorie.
    if contenu_image is None:
        categorie_normalisee = (
            str(categorie).strip().casefold()
            if categorie is not None and not pd.isna(categorie)
            else ""
        )
        nom_defaut = IMAGES_DEFAUT_SUCCES.get(categorie_normalisee, "")
        contenu_image = images.get(nom_defaut) if nom_defaut else None
        nom_fichier = nom_defaut

    if contenu_image is None:
        return ""

    mime_type = mimetypes.guess_type(nom_fichier)[0] or "image/png"
    contenu_base64 = base64.b64encode(contenu_image).decode("ascii")

    return f"data:{mime_type};base64,{contenu_base64}"


# --------------------------------------------------
# CHARGEMENT DES DONNÉES
# --------------------------------------------------

try:

    tableau = load_bingo_google_sheet()

except Exception as erreur:

    st.error(
        f"Impossible de charger le Bingo depuis Google Sheets : {erreur}"
    )

    st.stop()


# --------------------------------------------------
# VÉRIFICATION DES COLONNES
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
# PRÉPARATION DES DONNÉES
# --------------------------------------------------

tableau = tableau[COLONNES_ATTENDUES].copy()


# --------------------------------------------------
# FILTRES ANNÉE ET TYPE
# --------------------------------------------------

col_annee, col_type = st.columns(2)


# Années disponibles

annees_disponibles = sorted(
    pd.to_numeric(
        tableau["Année"],
        errors="coerce"
    )
    .dropna()
    .astype(int)
    .unique()
    .tolist(),
    reverse=True
)


# Types disponibles

types_disponibles = sorted(
    tableau["Type"]
    .dropna()
    .astype(str)
    .str.strip()
    .loc[lambda s: s != ""]
    .unique()
    .tolist(),
    key=str.casefold
)


# Vérification des données disponibles

if not annees_disponibles:

    st.warning("Aucune année disponible dans le Bingo.")
    st.stop()

# La catégorie Succès est proposée même si elle n'existe pas
# dans la colonne Type de la feuille "bingo".
if not any(t.casefold() == "succès" for t in types_disponibles):
    types_disponibles.append("Succès")

types_disponibles = sorted(types_disponibles, key=str.casefold)


# Sélection de l'année

with col_annee:

    index_annee = (
        annees_disponibles.index(2027)
        if 2027 in annees_disponibles
        else 0
    )

    annee_selectionnee = st.selectbox(
        "Année",
        options=annees_disponibles,
        index=index_annee
    )


# Sélection du type

with col_type:

    index_type = next(
        (
            i
            for i, t in enumerate(types_disponibles)
            if t.casefold() == "livres"
        ),
        0
    )

    type_selectionne = st.selectbox(
        "Type",
        options=types_disponibles,
        index=index_type
    )


# --------------------------------------------------
# APPLICATION DES FILTRES
# --------------------------------------------------

if type_selectionne.casefold() == "succès":

    try:
        objectifs = load_objectif_google_sheet()

    except Exception as erreur:
        st.error(
            f"Impossible de charger les objectifs depuis Google Sheets : {erreur}"
        )
        st.stop()

    colonnes_objectif_attendues = ["nom", "bingo"]
    colonnes_objectif_manquantes = [
        colonne
        for colonne in colonnes_objectif_attendues
        if colonne not in objectifs.columns
    ]

    if colonnes_objectif_manquantes:
        st.error(
            "Colonnes manquantes dans la feuille « objectif » : "
            + ", ".join(colonnes_objectif_manquantes)
        )
        st.stop()

    # Seuls les objectifs dont la colonne "bingo" contient l'année
    # sélectionnée sont affichés. Les cellules vides sont ignorées.
    objectifs["annee_bingo"] = pd.to_numeric(
        objectifs["bingo"],
        errors="coerce"
    )

    objectifs = objectifs[
        objectifs["annee_bingo"] == annee_selectionnee
    ].copy()

    images_succes = charger_images_succes()

    lignes_succes = []

    for _, objectif in objectifs.iterrows():

        image_data_uri = image_succes_en_data_uri(
            objectif.get("image", ""),
            objectif.get("categorie", ""),
            images_succes
        )

        lignes_succes.append({
            "Année": annee_selectionnee,
            "Type": "Succès",
            "Numéro": "",
            "Case": objectif.get("nom", ""),
            "Titre": "",
            "Auteur": "",
            "Date": "",
            "Image": image_data_uri,
        })

    tableau = pd.DataFrame(
        lignes_succes,
        columns=COLONNES_ATTENDUES
    )

else:

    tableau = tableau[
        (
            pd.to_numeric(
                tableau["Année"],
                errors="coerce"
            ) == annee_selectionnee
        )
        &
        (
            tableau["Type"].astype(str).str.strip()
            == type_selectionne
        )
    ].copy()


# --------------------------------------------------
# CONVERSION DES DATES
# --------------------------------------------------

def afficher_date(valeur):

    if valeur is None:
        return ""

    try:

        if pd.isna(valeur):
            return ""

    except (TypeError, ValueError):
        return ""

    if isinstance(valeur, (datetime, date)):

        return valeur.strftime("%d/%m/%Y")

    valeur = str(valeur).strip()

    if not valeur:
        return ""

    date_convertie = pd.to_datetime(
        valeur,
        dayfirst=True,
        errors="coerce"
    )

    if pd.notna(date_convertie):

        return date_convertie.strftime("%d/%m/%Y")

    return valeur


# --------------------------------------------------
# CONVERSION DES URLS D'IMAGES
# --------------------------------------------------

def obtenir_url_image(image):

    if pd.isna(image):
        return ""

    image = str(image).strip()

    if not image:
        return ""

    # Chemin relatif TMDB (affiches de films)
    if image.startswith("/"):
        return "https://image.tmdb.org/t/p/w500" + image

    # URL complète (Spotify, Babelio, etc.)
    return image


# --------------------------------------------------
# CONSTRUCTION DE LA GRILLE
# --------------------------------------------------

cartes_html = ""

for _, element in tableau.iterrows():

    # ----------------------------------
    # IMAGE : URL EXTERNE OU CHEMIN TMDB
    # ----------------------------------

    image_url = obtenir_url_image(
        element.get("Image", "")
    )

    # Choix du format selon le type

    type_contenu = str(
        element.get("Type", "")
    ).strip().casefold()

    if type_contenu == "livres":

        classe_image = "bingo-image-livre"

    elif type_contenu == "albums":

        classe_image = "bingo-image-album"

    else:

        classe_image = "bingo-image-film"

    if image_url:

        image_url = html.escape(
            image_url,
            quote=True
        )

        image_html = f"""
            <img
                src="{image_url}"
                class="bingo-image {classe_image}"
                loading="lazy"
                alt="Couverture ou affiche"
            >
        """

    else:

        image_html = f"""
            <div class="bingo-image-absente {classe_image}"></div>
        """


    # ----------------------------------
    # CASE
    # ----------------------------------

    texte_case = element.get("Case", "")

    if pd.isna(texte_case):
        texte_case = ""

    texte_case = html.escape(
        str(texte_case).strip()
    )


    # ----------------------------------
    # TITRE - AUTEUR
    # ----------------------------------

    titre = element.get("Titre", "")

    if pd.isna(titre):
        titre = ""

    titre = str(titre).strip()

    auteur = element.get("Auteur", "")

    if pd.isna(auteur):
        auteur = ""

    auteur = str(auteur).strip()

    titre_auteur = " – ".join(
        valeur
        for valeur in [titre, auteur]
        if valeur
    )

    titre_auteur = html.escape(titre_auteur)


    # ----------------------------------
    # DATE
    # ----------------------------------

    date_affichee = html.escape(
        afficher_date(element.get("Date"))
    )


    # ----------------------------------
    # CARTE COMPLÈTE
    # ----------------------------------

    cartes_html += f"""
        <div class="bingo-carte">

            <div class="bingo-zone-image {classe_image}-zone">
                {image_html}
            </div>

            <div class="bingo-case">
                {texte_case}
            </div>

            <div class="bingo-titre-auteur">
                {titre_auteur}
            </div>

            <div class="bingo-date">
                {date_affichee}
            </div>

        </div>
    """


# --------------------------------------------------
# HTML ET CSS RESPONSIVES
# --------------------------------------------------

html_page = f"""
<!DOCTYPE html>
<html>

<head>

<meta name="viewport" content="width=device-width, initial-scale=1.0">

<style>

* {{
    box-sizing: border-box;
}}

html, body {{

    margin: 0;
    padding: 0;

    background: transparent;

    font-family: sans-serif;
}}


/* ==========================
   GRILLE
   ========================== */

.bingo-grille {{

    display: grid;

    grid-template-columns: repeat(6, minmax(0, 1fr));

    gap: 20px 12px;

    width: 100%;
}}


/* ==========================
   CARTE
   ========================== */

.bingo-carte {{

    min-width: 0;

    text-align: center;

    overflow: hidden;
}}


/* ==========================
   ZONE IMAGE
   ========================== */

/* Films : format portrait actuel */

.bingo-zone-image.bingo-image-film-zone {{

    aspect-ratio: 2 / 3;

}}


/* Livres : légèrement moins haut */

.bingo-zone-image.bingo-image-livre-zone {{

    aspect-ratio: 2 / 2.7;

}}


/* Albums : format carré */

.bingo-zone-image.bingo-image-album-zone {{

    aspect-ratio: 1 / 1;

}}


/* Style commun de la zone image */

.bingo-zone-image {{

    width: 100%;

    overflow: hidden;

    border-radius: 8px;

    background-color: rgba(128,128,128,0.18);
}}


/* ==========================
   IMAGES
   ========================== */

.bingo-image {{

    display: block;

    width: 100%;
    height: 100%;

    object-fit: contain;

    border-radius: 8px;
}}


/* Image absente */

.bingo-image-absente {{

    width: 100%;
    height: 100%;

    background-color: rgba(128,128,128,0.18);

    border-radius: 8px;
}}


/* ==========================
   TEXTE CASE
   ========================== */

.bingo-case {{

    color: white;

    text-align: center;

    font-size: 13px;

    font-weight: 600;

    line-height: 1.3;

    margin-top: 6px;

    min-height: 34px;

    overflow-wrap: anywhere;
}}


/* ==========================
   TITRE - AUTEUR
   ========================== */

.bingo-titre-auteur {{

    color: white;

    text-align: center;

    font-size: 12px;

    font-weight: 400;

    line-height: 1.3;

    margin-top: 3px;

    overflow-wrap: anywhere;
}}


/* ==========================
   DATE
   ========================== */

.bingo-date {{

    color: white;

    opacity: 0.75;

    text-align: center;

    font-size: 11px;

    line-height: 1.2;

    margin-top: 4px;

    min-height: 16px;

    overflow-wrap: anywhere;
}}


/* ==========================
   TABLETTE
   ========================== */

@media (max-width: 900px) {{

    .bingo-grille {{

        grid-template-columns: repeat(4, minmax(0, 1fr));

    }}

}}


/* ==========================
   TÉLÉPHONE
   ========================== */

@media (max-width: 600px) {{

    .bingo-grille {{

        grid-template-columns: repeat(3, minmax(0, 1fr));

        gap: 16px 8px;

    }}

    .bingo-case {{

        font-size: 12px;

    }}

    .bingo-titre-auteur {{

        font-size: 11px;

    }}

    .bingo-date {{

        font-size: 10px;

    }}

}}

</style>

</head>


<body>

<div class="bingo-grille">

    {cartes_html}

</div>

</body>

</html>
"""


# --------------------------------------------------
# AFFICHAGE
# --------------------------------------------------

nb_elements = len(tableau)

st.caption(
    f"{nb_elements} case(s) affichée(s) "
    f"pour {type_selectionne} – {annee_selectionnee}"
)


if nb_elements > 0:

    nb_lignes_mobile = (nb_elements + 2) // 3

    hauteur = max(
        300,
        nb_lignes_mobile * 300 + 50
    )

else:

    hauteur = 100

    st.info(
        "Aucune case ne correspond à ces filtres."
    )


components.html(
    html_page,
    height=hauteur,
    scrolling=False
)