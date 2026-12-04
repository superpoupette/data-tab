import streamlit as st
import pandas as pd
import html

import streamlit.components.v1 as components

from scripts.watchlist.load_watchlist import (
    load_movies_google_sheet,
    load_series_google_sheet,
    load_documentaires_google_sheet
)

# ==========================
# CONFIGURATION
# ==========================

st.set_page_config(
    page_title="Mediatheque",
    page_icon="🍿",
    layout="wide"
)

st.title("🍿 Médiathèque")


# ==========================
# CHARGEMENT DES DONNÉES
# ==========================

@st.cache_data(ttl=300)
def charger_donnees():

    movies = load_movies_google_sheet().copy()
    series_all = load_series_google_sheet().copy()
    documentaires = load_documentaires_google_sheet().copy()

    # ==========================
    # NORMALISATION DES TYPES
    # ==========================

    if "type" not in series_all.columns:
        series_all["type"] = "series"

    series_all["type"] = (
        series_all["type"]
        .fillna("series")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Type des films
    movies["type"] = "movie"

    # Type des documentaires
    documentaires["type"] = "documentaire"

    # ==========================
    # HARMONISATION DES DATES
    # ==========================

    for df, colonnes in [
        (movies, ["watched_at"]),
        (series_all, ["last_watch"]),
        (documentaires, ["watched_at"])
    ]:

        for colonne in colonnes:

            if colonne in df.columns:

                df[colonne] = pd.to_datetime(
                    df[colonne],
                    errors="coerce"
                )

    # ==========================
    # HARMONISATION DES NOTES
    # ==========================

    if "rating" in movies.columns:

        movies["rating"] = pd.to_numeric(
            movies["rating"],
            errors="coerce"
        )

    if "rating" in documentaires.columns:

        documentaires["rating"] = pd.to_numeric(
            documentaires["rating"],
            errors="coerce"
        )

    # ==========================
    # COLONNES COMMUNES
    # ==========================

    for df in [movies, series_all, documentaires]:

        for colonne in [
            "title",
            "status",
            "poster_path",
            "style"
        ]:

            if colonne not in df.columns:
                df[colonne] = ""

            df[colonne] = (
                df[colonne]
                .fillna("")
                .astype(str)
                .str.strip()
            )

    # ==========================
    # COLONNES PROPRES AUX FILMS
    # ==========================

    if "watched_at" not in movies.columns:
        movies["watched_at"] = pd.NaT

    if "rating" not in movies.columns:
        movies["rating"] = pd.NA

    # ==========================
    # COLONNES PROPRES AUX SÉRIES
    # ==========================

    if "watched_at" not in series_all.columns:
        series_all["watched_at"] = pd.NaT

    if "last_watch" not in series_all.columns:
        series_all["last_watch"] = pd.NaT

    # ==========================
    # COLONNES PROPRES AUX DOCUMENTAIRES
    # ==========================

    if "watched_at" not in documentaires.columns:
        documentaires["watched_at"] = pd.NaT

    if "rating" not in documentaires.columns:
        documentaires["rating"] = pd.NA

    # ==========================
    # HARMONISATION DES DATES
    # ==========================

    movies["date_affichage"] = movies["watched_at"]
    series_all["date_affichage"] = series_all["last_watch"]
    documentaires["date_affichage"] = documentaires["watched_at"]

    # ==========================
    # HARMONISATION DES NOTES
    # ==========================

    movies["note_affichage"] = movies["rating"]
    series_all["note_affichage"] = pd.NA
    documentaires["note_affichage"] = documentaires["rating"]

    # ==========================
    # HARMONISATION DES STATUTS
    # ==========================

    movies["statut_affichage"] = movies["status"]
    series_all["statut_affichage"] = series_all["status"]
    documentaires["statut_affichage"] = documentaires["status"]

    # ==========================
    # FUSION DES DONNÉES
    # ==========================

    df = pd.concat(
        [movies, series_all, documentaires],
        ignore_index=True,
        sort=False
    )

    # ==========================
    # LIBELLÉS DES TYPES
    # ==========================

    types = {
        "movie": "Film",
        "series": "Série",
        "anime": "Animé",
        "documentaire": "Documentaire"
    }

    df["type_affichage"] = (
        df["type"]
        .map(types)
        .fillna("Autre")
    )

    # ==========================
    # LIBELLÉS DES STATUTS
    # ==========================

    statuts = {
        "watched": "Vu",
        "to_watch": "À voir",
        "continuing": "En cours",
        "up_to_date": "À jour",
        "stopped": "Stoppé"
    }

    df["statut_libelle"] = (
        df["statut_affichage"]
        .map(statuts)
        .fillna(df["statut_affichage"])
    )

    return df


df_affiches = charger_donnees()


# ==========================
# FILTRES RESPONSIVES
# ==========================

st.markdown(
    """
    <style>

    /* Ordinateur : filtres sur une seule ligne */
    @media (min-width: 901px) {
        div[data-testid="stHorizontalBlock"]:has(
            [data-testid="stSelectbox"],
            [data-testid="stTextInput"]
        ) {
            flex-wrap: nowrap !important;
        }
    }

    /* Téléphone : 2 lignes de filtres */
    @media (max-width: 600px) {

        div[data-testid="stHorizontalBlock"]:has(
            [data-testid="stSelectbox"],
            [data-testid="stTextInput"]
        ) {
            display: grid !important;
            grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
            gap: 8px !important;
        }

        div[data-testid="stHorizontalBlock"]:has(
            [data-testid="stSelectbox"],
            [data-testid="stTextInput"]
        ) > div[data-testid="column"] {
            width: 100% !important;
            min-width: 0 !important;
            flex: unset !important;
        }
    }

    </style>
    """,
    unsafe_allow_html=True
)


col1, col2, col3, col4, col5, col6 = st.columns(
    [1.2, 1.1, 0.9, 1.1, 0.9, 2]
)

with col1:

    critere_tri = st.selectbox(
        "Trier par",
        [
            "Date de visionnage",
            "Titre",
            "Note"
        ]
    )

with col2:

    ordre_tri = st.selectbox(
        "Ordre de tri",
        [
            "Décroissant",
            "Croissant"
        ]
    )

with col3:

    type_selectionne = st.selectbox(
        "Type",
        [
            "Tous",
            "Film",
            "Série",
            "Animé",
            "Documentaire"
        ]
    )

with col4:

    statuts_disponibles = sorted(
        [
            s for s in df_affiches["statut_libelle"].unique()
            if s and s != "nan"
        ]
    )

    statut_selectionne = st.selectbox(
        "Statut",
        ["Tous"] + statuts_disponibles
    )

with col5:

    annees_disponibles = sorted(
        df_affiches["date_affichage"]
        .dropna()
        .dt.year
        .unique(),
        reverse=True
    )

    annee_selectionnee = st.selectbox(
        "Année",
        ["Toutes"] + annees_disponibles
    )

with col6:

    recherche = st.text_input(
        "Rechercher",
        placeholder="Titre d'un film, d'une série ou d'un documentaire..."
    )


# ==========================
# APPLICATION DES FILTRES
# ==========================

df_filtre = df_affiches.copy()

# Filtre par type
if type_selectionne != "Tous":

    df_filtre = df_filtre[
        df_filtre["type_affichage"] == type_selectionne
    ]

# Filtre par statut
if statut_selectionne != "Tous":

    df_filtre = df_filtre[
        df_filtre["statut_libelle"] == statut_selectionne
    ]
# Filtre par année de visionnage
if annee_selectionnee != "Toutes":

    df_filtre = df_filtre[
        df_filtre["date_affichage"].dt.year == annee_selectionnee
    ]

# Recherche par titre
if recherche.strip():

    masque = df_filtre["title"].str.contains(
        recherche.strip(),
        case=False,
        na=False,
        regex=False
    )

    df_filtre = df_filtre[masque]


# ==========================
# APPLICATION DU TRI
# ==========================

ascending = ordre_tri == "Croissant"

if critere_tri == "Date de visionnage":

    df_filtre = df_filtre.sort_values(
        "date_affichage",
        ascending=ascending,
        na_position="last"
    )

elif critere_tri == "Titre":

    df_filtre = df_filtre.sort_values(
        "title",
        ascending=ascending,
        na_position="last",
        key=lambda s: s.str.lower()
    )

elif critere_tri == "Note":

    df_filtre = df_filtre.sort_values(
        "note_affichage",
        ascending=ascending,
        na_position="last"
    )


# ==========================
# NOMBRE DE RÉSULTATS
# ==========================

st.caption(
    f"{len(df_filtre)} élément(s) affiché(s) "
    f"sur {len(df_affiches)} au total"
)

st.divider()


# ==========================
# GRILLE RESPONSIVE DES AFFICHES
# ==========================

cartes_html = ""

for _, element in df_filtre.iterrows():

    # --------------------------
    # AFFICHE
    # --------------------------

    poster_path = element.get("poster_path", "")

    if pd.notna(poster_path) and str(poster_path).strip():

        poster_path = str(poster_path).strip()

        # URL complète ou chemin TMDB
        if poster_path.startswith(("https://", "http://")):

            poster_url = poster_path

        else:

            poster_url = (
                "https://image.tmdb.org/t/p/w500"
                + (
                    poster_path
                    if poster_path.startswith("/")
                    else "/" + poster_path
                )
            )

        affiche_html = f"""
            <img
                src="{html.escape(poster_url, quote=True)}"
                class="poster"
                loading="lazy"
            >
        """

    else:

        affiche_html = """
            <div class="pas-affiche">
                🎞️ Pas d'affiche
            </div>
        """

    # --------------------------
    # TITRE
    # --------------------------

    titre = html.escape(
        str(element.get("title", "Sans titre"))
    )

    # --------------------------
    # DATE
    # --------------------------

    date_vue = element.get("date_affichage")

    if pd.notna(date_vue):

        date_affichee = pd.Timestamp(
            date_vue
        ).strftime("%d/%m/%Y")

    else:

        date_affichee = "Non visionné"

    # --------------------------
    # NOTE
    # --------------------------

    note = element.get("note_affichage")

    if pd.notna(note) and str(note).strip():

        try:
            note_affichee = f"⭐ {float(note):g}/5"
        except (ValueError, TypeError):
            note_affichee = ""

    else:

        note_affichee = ""

    informations = html.escape(
        date_affichee
        + (f"  {note_affichee}" if note_affichee else "")
    )

    # --------------------------
    # CARTE COMPLÈTE
    # --------------------------

    cartes_html += f"""
        <div class="carte">
            {affiche_html}

            <div class="titre">
                {titre}
            </div>

            <div class="informations">
                {informations}
            </div>
        </div>
    """


# ==========================
# HTML ET CSS RESPONSIVES
# ==========================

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

.grille {{
    display: grid;
    grid-template-columns: repeat(8, minmax(0, 1fr));
    gap: 18px 12px;
    width: 100%;
}}

.carte {{
    min-width: 0;
    text-align: center;
    overflow: hidden;
}}

.poster {{
    display: block;
    width: 100%;
    aspect-ratio: 2 / 3;
    object-fit: cover;
    border-radius: 8px;
}}

.pas-affiche {{
    width: 100%;
    aspect-ratio: 2 / 3;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    background-color: rgba(128,128,128,0.12);
    border-radius: 8px;
    color: gray;
    font-size: 13px;
    padding: 5px;
}}

.titre {{
    color: white;
    text-align: center;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.2;
    margin-top: 4px;
    overflow-wrap: anywhere;
}}

.informations {{
    color: white;
    opacity: 0.75;
    text-align: center;
    font-size: 11px;
    line-height: 1.2;
    margin-top: 3px;
    overflow-wrap: anywhere;
}}

/* Tablette */
@media (max-width: 900px) {{
    .grille {{
        grid-template-columns: repeat(4, minmax(0, 1fr));
    }}
}}

/* Téléphone : 3 affiches par ligne */
@media (max-width: 600px) {{
    .grille {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 16px 8px;
    }}

    .titre {{
        font-size: 12px;
    }}

    .informations {{
        font-size: 10px;
    }}
}}

</style>

</head>

<body>

<div class="grille">
    {cartes_html}
</div>

</body>
</html>
"""


# ==========================
# AFFICHAGE
# ==========================

nb_elements = len(df_filtre)

if nb_elements > 0:

    # Hauteur calculée avec 3 affiches par ligne
    # pour éviter que les dernières lignes soient coupées
    nb_lignes_mobile = (nb_elements + 2) // 3

    hauteur = max(
        300,
        nb_lignes_mobile * 260 + 50
    )

else:

    hauteur = 100
    st.info("Aucun élément ne correspond à ces filtres.")


components.html(
    html_page,
    height=hauteur,
    scrolling=False
)
