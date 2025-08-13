import time
import streamlit
from streamlit_authenticator.utilities.hasher import Hasher
import streamlit_authenticator
import pandas
from other_functions import database_connect_function, check_ability, sidebar

# ===========================================
# =============== inscription_function ============
# ===========================================
def inscription_function(_connection, _cursor):

    with streamlit.sidebar:
        sidebar()

    streamlit.subheader("Inscription")
    streamlit.write(streamlit.session_state.userdata)

    streamlit.markdown(2 * "<br />", unsafe_allow_html=True)
    with streamlit.container():
        query = "SELECT ID, nom, prenom, mail, password, rule FROM users ORDER BY id"
        _cursor.execute(query)
        result = _cursor.fetchall()

        # Conversion en DataFrame
        df = pandas.DataFrame(result, columns=["ID", "Nom", "Prenom", "Adresse mail", "Mot de passe", "Role"])

        # Affichage via data_editor
        streamlit.data_editor(
            df,
            key="add_user_df",
            num_rows="dynamic",
            use_container_width=True,
            height=500,
            column_config={
                "Nom": streamlit.column_config.TextColumn(required=True),
                "Prenom": streamlit.column_config.TextColumn(required=True),
                "Adresse mail": streamlit.column_config.TextColumn(required=True),
                "Mot de passe": streamlit.column_config.TextColumn(
                    help="Vous pouvez modifier le mot de passe. L'application se chargera de le crypter !",
                    width="medium"
                ),
                "Role": streamlit.column_config.SelectboxColumn(
                    options=["Super admin", "Admin", "Chargé d'ajout offre", "Assistant", "Expert"]
                )
            },
            disabled=["ID"]
        )

        # Récupération des modifications apportées via le data_editor
        edited_rows = streamlit.session_state.add_user_df.get("edited_rows")
        added_rows = streamlit.session_state.add_user_df.get("added_rows")
        deleted_rows = streamlit.session_state.add_user_df.get("deleted_rows")

    streamlit.markdown('<br />', unsafe_allow_html=True)
    col1, col2, col3 = streamlit.columns([2, 1, 2])
    with col1:
        if streamlit.button("Actualiser"):
            streamlit.rerun()
    with col3:
        # Traitement des modifications
        if streamlit.button("Appliquer les changements"):
            # Traitement des lignes éditées
            streamlit.write(edited_rows)
            with streamlit.spinner("En cours..."):
                for index, row_data in edited_rows.items():
                    id = df.iloc[index]["ID"]
                    prenom = row_data.get("Prenom")
                    nom = row_data.get("Nom")
                    mail = row_data.get("Adresse mail")
                    password = row_data.get("Mot de passe")
                    rule = row_data.get("Role")
                    # Mise à jour des champs un par un
                    if nom is not None:
                        query = f"UPDATE users SET nom = '{nom}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.success("Nom modifié !")
                    if prenom is not None:
                        query = f"UPDATE users SET prenom = '{prenom}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.success("Prénom modifié !")
                    if mail is not None:
                        query = f"UPDATE users SET mail = '{mail}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.success("Mail modifié !")
                    if password is not None:
                        # Passage du mot de passe dans une liste et récupération du premier élément pour éviter l'erreur
                        hashed_pw = Hasher([password]).generate()[0]
                        query = f"UPDATE users SET password = '{hashed_pw}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.success("Mot de passe modifié !")
                    if rule is not None:
                        query = f"UPDATE users SET rule = '{rule}' WHERE ID = {id}"
                        _cursor.execute(query)
                        streamlit.success("Accès modifié !")
            # Insertion des nouvelles lignes
            streamlit.write(added_rows)
            with streamlit.spinner("En cours..."):
                for added_row in added_rows:
                    nom = added_row.get("Nom")
                    prenom = added_row.get("Prenom")
                    mail = added_row.get("Adresse mail")
                    password = added_row.get("Mot de passe")
                    rule = added_row.get("Role")
                    _cursor.execute("SELECT * FROM users WHERE mail = %s", (mail,))
                    if _cursor.fetchone():
                        streamlit.error("Utilisateur déjà existant !")
                    else:
                        if nom and prenom and mail and password and rule:
                            # Passage du mot de passe dans une liste et récupération du premier élément
                            hashed_pw = Hasher([password]).generate()[0]
                            values = (nom, prenom, mail, hashed_pw, rule)
                            query = "INSERT INTO users(nom, prenom, mail, password, rule) VALUES(%s, %s, %s, %s, %s)"
                            _cursor.execute(query, values)
                            streamlit.success("Ajout effectué avec succès !")
                        else:
                            streamlit.error("Erreur : Veuillez remplir tous les champs.")
            # Suppression des lignes
            for index in deleted_rows:
                id = df.iloc[index]["ID"]
                query = f"DELETE FROM users WHERE id = {id};"
                _cursor.execute(query)
                streamlit.success("Ligne supprimée !")
            # Commit des changements dans la base de données
            _connection.commit()
            with streamlit.spinner("Actualisations..."):
                time.sleep(4)
                streamlit.rerun()

# =========================================================
# ----------------- Function launch -----------------------
# =========================================================

# Connection
c = database_connect_function()

# Récupération des données utilisateur pour l'authentification
cursor = c.cursor()
query = "SELECT nom, prenom, mail, password FROM users"
cursor.execute(query)
result = cursor.fetchall()

# Création du dictionnaire des données utilisateur
data = {"usernames": {}}
for row in result:
    username = row[1]  # Utilisation du prénom comme identifiant
    name = row[2]      # On utilise le mail pour plus d'unicité
    email = row[2]
    password = row[3]

    data["usernames"][name] = {
        "name": name,
        "email": email,
        "password": password
    }

# Authentification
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
        inscription_function(c, c.cursor())
    else:
        streamlit.error("Vous n'avez pas l'abilitation requise")
        sidebar()
