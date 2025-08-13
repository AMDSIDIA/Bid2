import mysql.connector
import os
import webbrowser

import pycountry
import streamlit


def database_connect_function():
    try:
        # Establish a connection to the MySQL database
        connection = mysql.connector.connect(
            host="srv735.hstgr.io",
            user="u152993259_stat02",
            password="1234_@*Ab*@_4321",
            database="u152993259_stat02"
        )
        return connection
    except mysql.connector.Error as err:
        if err.errno == 1226:
            streamlit.error("Trop de traffics en cours... veuillez réessayer plus tard (1h minimum)")
        else:
            streamlit.error(f"Erreur de connection: {err}")
        return None


# Open file
def open_file(file_object, file_name):
    # Create the "temp" directory if it doesn't exist
    os.makedirs("temp", exist_ok=True)

    # Write file data to a temporary file
    temp_file_path = os.path.join("temp", file_name)
    with open(temp_file_path, "wb") as temp_file:
        temp_file.write(file_object.read())

    # Open the temporary file
    webbrowser.open(temp_file_path)


def check_ability(user_datas, cursor):
    # Get user information based on user_datas
    query = "SELECT * FROM users WHERE mail = %s"
    cursor.execute(query, (user_datas,))
    result = cursor.fetchone()

    return result[5]


@streamlit.cache_data
def sidebar():
    # Logo
    streamlit.image(open("logo.jpg", "rb").read())
    streamlit.markdown("<br />", unsafe_allow_html=True)

    # Moteur de recherche
    streamlit.write("[🔍 Moteur de recherche](https://bidsearch.streamlit.app/)")
    
    # Home
    streamlit.page_link("pages/1_🏚️_Accueil.py", label="Accueil", icon="🏚️")

    # Insciption
    streamlit.page_link("pages/2_🚹_Inscription.py", label="Inscription", icon="🚹")

    # Ajout Offre
    streamlit.page_link("pages/3_➕_Ajouter une Offre.py", label="Ajouter une offre", icon="➕")

    # Valider Offre assistant
    streamlit.page_link("pages/4_✅_Valider offre assistant.py", label="Valider offre assistant", icon="✅")

    # Valider offre finale
    streamlit.page_link("pages/5_🎗️_Valider offre finale.py", label="Valider offre finale", icon="🎗️")

    # Offre du jour
    streamlit.page_link("pages/6_🏷️_Offres du jour .py", label="Offres du jour", icon="🏷️")

    # Outils
    streamlit.page_link("pages/7_🛠️_Outils.py", label="Outils", icon="🛠️")

    # Monter une offre
    streamlit.page_link("pages/8_↗️_Voir plus.py", label="Voir plus...", icon="↗️")


@streamlit.cache_data
def get_country_names():
    countries = list(pycountry.countries)
    country_names = [country.name for country in countries]
    return country_names

