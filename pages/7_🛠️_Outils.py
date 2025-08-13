import streamlit
import streamlit_authenticator

from other_functions import sidebar, database_connect_function, check_ability
import time


def outils(_connection, _cursor):

    with streamlit.sidebar:
        sidebar()

    streamlit.subheader("Outils")
    streamlit.markdown(1 * "<br />", unsafe_allow_html=True)
    streamlit.divider()


    streamlit.markdown(2 * "<br />", unsafe_allow_html=True)

    with streamlit.container():
        streamlit.write("Optimisation par suppression des fiches TDR")
        with streamlit.expander("A quoi ça consiste ?"):
            streamlit.write("Cela consiste à supprimer les fiches TDR qui ont déjà été stockés définitivement")
            streamlit.warning("Les fiches supprimés ne seront plus accessibles sur cette plateforme !")

        date_offer = streamlit.date_input("Date limite partir de laquelle supprimé",
                                          value="today").strftime("%d/%m/%Y")
        if streamlit.button("Optimiser"):
            with streamlit.spinner("En cours"):
                query = "SELECT id, tdr_file_name FROM nouvel_offre WHERE date < %s"
                _cursor.execute(query, (date_offer,))
                rows = _cursor.fetchall()
                for row in rows:
                    _cursor.execute("UPDATE nouvel_offre SET tdr = NULL, tdr_file_name = NULL WHERE id = %s",
                                    (row[0],))
                    _connection.commit()

                streamlit.success("Supprimés !")
                with streamlit.spinner("Finalisation..."):
                    time.sleep(2)
                    streamlit.rerun()













# =========================================================
# ----------------- Function launch -----------------------
# ========================================================


# Connection
c = database_connect_function()

# Authentication
# Get user data
cursor = c.cursor()
query = "SELECT nom, prenom, mail, password FROM users"
cursor.execute(query)
result = cursor.fetchall()

# Create user data dict
data = {"usernames": {}}
for row in result:
    username = row[1]  # prenom
    name = row[2]  # On utilise le mail pour plus d'unicité que le 'nom + prenom'
    email = row[2]
    password = row[3]

    data["usernames"][name] = {
        "name": name,
        "email": email,
        "password": password
    }

# Authentication
with streamlit.container():
    left, middle, right = streamlit.columns(3)

    with left, right:
        streamlit.empty()
    with middle:
        authenticator = streamlit_authenticator.Authenticate(data, "bid", "bd", 30)
        name, authentication_status, username = authenticator.login('main')
        try:
            streamlit.session_state.userdata = name
        except TypeError:
            streamlit.empty()

if not authentication_status:
    with streamlit.container():
        left, middle, right = streamlit.columns(3)

        with left, right:
            streamlit.empty()
        with middle:
            streamlit.warning("Identifiants incorrects")


elif authentication_status:
    if check_ability(streamlit.session_state.userdata, c.cursor()) in ["Super admin", "Admin"]:
        outils(c, c.cursor())
    else:
        streamlit.error("Vous n'avez pas l'ablilitation requise")
        sidebar()

