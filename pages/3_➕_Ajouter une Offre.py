import mimetypes
import time
import pandas
import streamlit
import streamlit_authenticator

from other_functions import sidebar, get_country_names, database_connect_function, check_ability


with streamlit.sidebar:
    sidebar()


def add_offer_1(_connection, _cursor):

    streamlit.subheader("Ajouter une offre")

    streamlit.markdown(2 * "<br />", unsafe_allow_html=True)
    intitule_offre = streamlit.text_area("Intitulé de l'offre *", key="intitule_offre")

    streamlit.markdown("<br />", unsafe_allow_html=True)
    commentaire = streamlit.text_area("Commentaire")

    streamlit.markdown("<br />", unsafe_allow_html=True)
    col1, col2 = streamlit.columns(2)
    with col1:
        countries = get_country_names()
        pays = streamlit.multiselect("Pays *", countries, placeholder="Vous pouvez choisir plusieurs pays")
    with col2:
        bailleur = streamlit.text_area("Bailleur *")
    objectifs = streamlit.text_area("Objectifs *")
    profil_expert = streamlit.text_area("Profil d'expert", placeholder="NP")

    streamlit.markdown("<br />", unsafe_allow_html=True)
    col3, col4, col5 = streamlit.columns(3)
    with col3:
        montant = streamlit.text_input("Montant", placeholder="NP")
    with col4:
        duree_mission = streamlit.text_input("Durée de la mission", placeholder="NP")
    with col5:
        delai_depot = streamlit.date_input("Délai dépôt", value="today").strftime("%d/%m/%Y")

    lien_tdr = streamlit.text_area("Lien TDR")

    streamlit.markdown("<br />", unsafe_allow_html=True)
    col6, co7 = streamlit.columns(2)
    with col6:
        fichier_tdr = streamlit.file_uploader("Fichier TDR ")
        if fichier_tdr:
            fichier_tdr_read = fichier_tdr.read()
    with co7:
        heure_depot = streamlit.text_input("Heure de dépôt", placeholder="NP")


    streamlit.markdown("<br />", unsafe_allow_html=True)
    col9, col10, col11 = streamlit.columns(3)
    with col9:
        nom_du_site = streamlit.text_input("Nom du site", placeholder="NP")
    with col10:
        type_offre = streamlit.selectbox("Type d'offre", ["AO", "AMI", "Avis General"])
    with col11:
        date_offer = streamlit.date_input("Date", value="today").strftime("%d/%m/%Y")

    streamlit.markdown("<br />", unsafe_allow_html=True)
    if streamlit.button("Enregistrer"):
        pays_str = ",".join(pays)
        streamlit.write("---")
        with streamlit.spinner("En cours..."):

            verify = True
            candidates = (bailleur, intitule_offre, objectifs)
            query_0 = "SELECT bailleur, intitule_offre, objectifs FROM nouvel_offre"
            _cursor.execute(query_0, )
            query_0_result = _cursor.fetchall()
            for offers in query_0_result:
                if offers == candidates:
                    verify = False

            if verify:
                if intitule_offre and pays and bailleur and objectifs:
                    if fichier_tdr or lien_tdr:
                        user_mail = streamlit.session_state.userdata
                        _cursor.execute("SELECT nom, prenom FROM users WHERE mail = %s", (user_mail,))
                        userdata = _cursor.fetchone()
                        userdata = list(userdata)[0] + " " + list(userdata)[1]
                        if check_ability(user_mail, c.cursor()) == "Assistant":
                            values = (
                                commentaire, pays_str, bailleur, intitule_offre, objectifs, profil_expert, montant,
                                duree_mission,
                                delai_depot, "NP" if fichier_tdr is None else fichier_tdr_read,
                                "NP" if fichier_tdr is None else fichier_tdr.name,
                                lien_tdr, userdata, heure_depot, nom_du_site, type_offre, date_offer, "Non valider")
                            query = ("INSERT INTO nouvel_offre(commentaire, pays, bailleur, intitule_offre, objectifs,"
                                     "profil_expert, montant, duree_mission, delai_depot, tdr,"
                                     "tdr_file_name, lien_tdr, "
                                     "offre_trouve_par,"
                                     "heure_depot, nom_de_site, type_offre, date, est_pas_assistant) "
                                     "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "
                                     "%s, %s, %s, %s, %s, %s, %s, %s)")
                            _cursor.execute(query, values)
                            _connection.commit()
                            streamlit.success("Ajout effectué en tant qu'assistant !")
                        elif check_ability(streamlit.session_state.userdata, c.cursor()) != "Assistant":
                            values = (
                                commentaire, pays_str, bailleur, intitule_offre, objectifs, profil_expert, montant,
                                duree_mission,
                                delai_depot, "NP" if fichier_tdr is None else fichier_tdr_read,
                                "NP" if fichier_tdr is None else fichier_tdr.name,
                                lien_tdr, userdata, heure_depot, nom_du_site, type_offre, date_offer, "Valider")
                            query = ("INSERT INTO nouvel_offre(commentaire, pays, bailleur, intitule_offre, objectifs,"
                                     "profil_expert, montant, duree_mission, delai_depot, tdr,"
                                     "tdr_file_name, lien_tdr, "
                                     "offre_trouve_par,"
                                     "heure_depot, nom_de_site, type_offre, date, est_pas_assistant) "
                                     "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "
                                     "%s, %s, %s, %s, %s, %s, %s, %s)")
                            _cursor.execute(query, values)
                            _connection.commit()
                            streamlit.success("Ajout effectué !")
                            with streamlit.spinner("Actualisations..."):
                                time.sleep(4)
                                streamlit.rerun()
                    else:
                        streamlit.error("Veuillez entrer au moins le lien TDR ou la fiche TDR")
                else:
                    streamlit.error("Veuillez renseigner les champs obligatoires !")
            else:
                streamlit.error("Cette offre a le même Intitulé, le même Bailleur et les mêmes Objectifs "
                                "qu'une offre déjà enregistrée !")







def add_offer_2(_connection, _cursor):

    streamlit.markdown(3 * "<br />", unsafe_allow_html=True)
    streamlit.divider()
    with streamlit.container():
        query_1 = ("SELECT id, commentaire, pays, bailleur, intitule_offre, objectifs, profil_expert,"
                 "montant, duree_mission, delai_depot, lien_tdr, offre_trouve_par, heure_depot, nom_de_site,"
                 "type_offre, date FROM  nouvel_offre ORDER BY id DESC LIMIT 80")
        _cursor.execute(query_1, )
        result = _cursor.fetchall()

        # To dataframe
        df = pandas.DataFrame(result,
                              columns=["ID", "Commentaire", "Pays", "Bailleur", "Intitule Offre", "Objectifs",
                                       "Profil d'expert",
                                       "Montant", "Durée mission", "Delai depot", "Lien TDR", "Agent",
                                       "Heure depot", "Nom du site", "Type d'offre", "Date"])

        # To data editor
        streamlit.data_editor(df, key="add_offer_df", height=500,
                                          num_rows="dynamic", use_container_width=True,
                                          column_config={

                                              "Bailleur": (
                                                  streamlit.column_config.TextColumn(
                                                      width="medium"
                                                  )
                                              ),

                                              "Intitule Offre": (
                                                  streamlit.column_config.TextColumn(
                                                      width="medium"
                                                  )
                                              ),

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

                                              "Agent": (
                                                  streamlit.column_config.SelectboxColumn(
                                                      options=["test", "admin"]
                                                  )
                                              )
                                          }, disabled=["ID", "Agent"])

        # Changes handling
        edited_rows = streamlit.session_state.add_offer_df.get("edited_rows")
        deleted_rows = streamlit.session_state.add_offer_df.get("deleted_rows")

    # TDR Options
    streamlit.markdown('<br />', unsafe_allow_html=True)
    col1, col2 = streamlit.columns([2, 1])
    with col1:
        if streamlit.button("Actualiser"):
            streamlit.rerun()
        with streamlit.expander("TDR"):
            tab1, tab2 = streamlit.tabs(["Télécharger", "Modifier"])
            with tab1:
                tdr_id = streamlit.text_input("ID de l'offre", key="T")
                if streamlit.button("Créer le lien"):
                    _cursor.execute("SELECT tdr, tdr_file_name FROM nouvel_offre WHERE id = %s", (tdr_id,))
                    result = _cursor.fetchone()
                    if result:
                        tdr_data = result[0]
                        file_name = result[1]

                        # Determine the file extension from the file name
                        file_extension = mimetypes.guess_extension(mimetypes.guess_type(file_name)[0])

                        # Set appropriate MIME type based on the file extension
                        if file_extension == '.pdf':
                            mime_type = "application/pdf"
                        elif file_extension == '.docx':
                            mime_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        elif file_extension == '.zip':
                            mime_type = "application/zip"
                        else:
                            # Default to binary data if file type is not recognized
                            mime_type = "application/octet-stream"

                        # Create download button with appropriate MIME type
                        streamlit.download_button("Télécharger fichier", data=tdr_data, file_name=file_name,
                                                  mime=mime_type)
                    else:
                        streamlit.error("Aucun fichier trouvé pour cet ID.")

            with tab2:
                # Change the tdr file
                tdr_id = streamlit.text_input("ID de l'offre", key="M")
                c_file = streamlit.file_uploader("Uploader la fiche")
                if streamlit.button("Changer"):
                    if c_file:
                        # Assuming tdr is a BLOB type in your database
                        _cursor.execute("UPDATE nouvel_offre SET tdr = %s, tdr_file_name = %s WHERE id = %s",
                                        (c_file.read(), c_file.name, tdr_id))
                        _connection.commit()  # Remember to commit the transaction
                        streamlit.success("Fiche modifiée !")
                    else:
                        streamlit.error("Aucun fichier")

    # Update
    with col2:
        # Updates
        if streamlit.button("Appliquer les changements"):
            # Update edited rows
            streamlit.write(edited_rows)
            with streamlit.spinner("En cours..."):
                for index, row_data in edited_rows.items():
                    id = df.iloc[index]["ID"]
                    commentaire = row_data.get("Commentaire")
                    pays = row_data.get("Pays")
                    bailleur = row_data.get("Bailleur")
                    intitule_offre = row_data.get("Intitule Offre")
                    objectifs = row_data.get("Objectifs")
                    profil_expert = row_data.get("Profil d'expert")
                    montant = row_data.get("Montant")
                    duree_mission = row_data.get("Durée mission")
                    delai_depot = row_data.get("Delai depot")
                    lien_tdr = row_data.get("Lien TDR")
                    offre_trouve_par = row_data.get("Agent")
                    heure_depot = row_data.get("Heure depot")
                    nom_du_site = row_data.get("Nom du site")
                    type_offre = row_data.get("Type d'offre")
                    date_offer = row_data.get("Date")
                    # Construct and execute SQL query for each edited field
                    if commentaire is not None:
                        query = f"UPDATE nouvel_offre SET commentaire = '{commentaire}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Commentaire en cours de modification !")
                    if pays is not None:
                        query = f"UPDATE nouvel_offre SET pays = '{pays}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Pays en cours de modification !")
                    if bailleur is not None:
                        query = f"UPDATE nouvel_offre SET bailleur = '{bailleur}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Bailleur en cours de modification !")
                    if intitule_offre is not None:
                        query = f"UPDATE nouvel_offre SET intitule_offre = '{intitule_offre}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Intitule Offre en cours de modification !")
                    if objectifs is not None:
                        query = f"UPDATE nouvel_offre SET objectifs = '{objectifs}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Objectifs en cours de modification !")
                    if profil_expert is not None:
                        query = f"UPDATE nouvel_offre SET profil_expert = '{profil_expert}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Profil d'expert en cours de modification !")
                    if montant is not None:
                        query = f"UPDATE nouvel_offre SET montant = '{montant}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Montant en cours de modification !")
                    if duree_mission is not None:
                        query = f"UPDATE nouvel_offre SET duree_mission = '{duree_mission}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Durée mission en cours de modification !")
                    if delai_depot is not None:
                        query = f"UPDATE nouvel_offre SET delai_depot = '{delai_depot}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Delai depot en cours de modification !")
                    if lien_tdr is not None:
                        query = f"UPDATE nouvel_offre SET lien_tdr = '{lien_tdr}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Lien TDR en cours de modification !")
                    if offre_trouve_par is not None:
                        query = f"UPDATE nouvel_offre SET offre_trouve_par = '{offre_trouve_par}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Offre trouvée par en cours de modification !")
                    if heure_depot is not None:
                        query = f"UPDATE nouvel_offre SET heure_depot = '{heure_depot}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Heure depot en cours de modification !")
                    if nom_du_site is not None:
                        query = f"UPDATE nouvel_offre SET nom_du_site = '{nom_du_site}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Nom du site en cours de modification !")
                    if type_offre is not None:
                        query = f"UPDATE nouvel_offre SET type_offre = '{type_offre}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Type d'offre en cours de modification !")
                    if date_offer is not None:
                        query = f"UPDATE nouvel_offre SET date = '{date_offer}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.info("Date en cours de modification !")

            # Delete deleted rows
            for index in deleted_rows:
                id = df.iloc[index]["ID"]
                query = f"DELETE FROM nouvel_offre WHERE id = {id};"
                _cursor.execute(query)
                streamlit.info("Ligne en cours de suppression !")

            user_mail = streamlit.session_state.userdata
            _cursor.execute("SELECT nom, prenom FROM users WHERE mail = %s", (user_mail,))
            userdata = _cursor.fetchone()
            userdata = list(userdata)[0] + " " + list(userdata)[1]
            _cursor.execute("SELECT id FROM nouvel_offre WHERE offre_trouve_par = %s", (userdata,))
            ids = _cursor.fetchall()

            if id in ids:
                # Commit the changes to the database
                _connection.commit()
            elif id not in ids:
                streamlit.error("Alerte !", icon="❌")
                streamlit.error("Vous n'êtes pas autorisé à modifier des offres que vous n'avez pas ajoutés !")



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
    if check_ability(streamlit.session_state.userdata, c.cursor()) in ["Super admin", "Admin", "Chargé d'ajout offre",
                                                                       "Assistant"]:
        add_offer_1(c, c.cursor())
        add_offer_2(c, c.cursor())
    else:
        streamlit.error("Vous n'avez pas l'abilitation requise")
        sidebar()







