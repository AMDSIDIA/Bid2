import datetime
import time
import pandas
import streamlit
import streamlit_authenticator

from other_functions import sidebar, database_connect_function, check_ability


def valider_offre_assistant(_connection, _cursor):

    with streamlit.sidebar:
        sidebar()

    streamlit.subheader("Valider offre assistant")
    streamlit.markdown(1 * "<br />", unsafe_allow_html=True)
    streamlit.divider()

    with streamlit.container():
        query = ("SELECT id, commentaire, pays, bailleur, intitule_offre, objectifs, profil_expert,"
                 "montant, duree_mission, delai_depot, lien_tdr, offre_trouve_par, heure_depot, nom_de_site,"
                 "type_offre, date, est_pas_assistant "
                 "FROM  nouvel_offre WHERE est_pas_assistant = %s AND date = %s ORDER BY id DESC LIMIT 80")
        _cursor.execute(query, ("Non valider", datetime.datetime.today().strftime("%d/%m/%Y")))
        result = _cursor.fetchall()

        # To dataframe
        df = pandas.DataFrame(result,
                              columns=["ID", "Commentaire", "Pays", "Bailleur", "Intitule Offre", "Objectifs",
                                       "Profil d'expert",
                                       "Montant", "Durée mission", "Delai depot", "Lien TDR", "Agent",
                                       "Heure depot", "Nom du site", "Type d'offre", "Date", "Valider"])

        streamlit.markdown(2 * "<br />", unsafe_allow_html=True)
        streamlit.subheader("Amender")
        streamlit.markdown("<br />", unsafe_allow_html=True)
        # To data editor
        streamlit.data_editor(df, key="validate_assistant", height=500,
                                          num_rows="dynamic", use_container_width=True,
                                          column_config={

                                              "Lien TDR": (
                                                  streamlit.column_config.LinkColumn(
                                                      width="medium"
                                                  )
                                              ),

                                              "Type d'offre": (
                                                  streamlit.column_config.SelectboxColumn(
                                                      options=["AO", "AMI", "Avis general"]
                                                  )
                                              ),

                                              "Valider": (
                                                  streamlit.column_config.SelectboxColumn(
                                                      options=["Valider", "Non valider"]
                                                  )
                                              ),

                                              "Agent": (
                                                  streamlit.column_config.SelectboxColumn(
                                                      options=["test", "admin"]
                                                  )
                                              )
                                          }, disabled=["ID", "Agent", "Pays", "Bailleur", "Intitule Offre",
                                                       "Objectifs", "Profil d'expert"])




        # Changes handling
        edited_rows = streamlit.session_state.validate_assistant.get("edited_rows")
        streamlit.write(edited_rows)

        col1, col2 = streamlit.columns(2)
        streamlit.markdown(2 * "<br />", unsafe_allow_html=True)
        with col1:
            if streamlit.button("Actualiser"):
                streamlit.rerun()
        with col2:
            if streamlit.button("Appliquer les changements"):
                # Update edited rows


                with streamlit.spinner("En cours..."):
                    for index, row_data in edited_rows.items():
                        value = row_data.get("Valider")
                        id = int(df.iloc[index]["ID"])
                        streamlit.write(id)
                        streamlit.write(value)
                        _cursor.execute("UPDATE nouvel_offre SET est_pas_assistant = %s WHERE id = %s", (value, id))
                        _connection.commit()
                        streamlit.success("Effectués !")

                with streamlit.spinner("Actualisations..."):
                    time.sleep(4)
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
    if check_ability(streamlit.session_state.userdata, c.cursor()) in ["Admin", "Super admin"]:
        valider_offre_assistant(c, c.cursor())
    else:
        streamlit.error("Vous n'avez pas l'ablilitation requise")
        sidebar()
