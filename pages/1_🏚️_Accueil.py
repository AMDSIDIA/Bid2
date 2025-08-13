import streamlit
import streamlit_authenticator
from other_functions import database_connect_function, sidebar

# --- CSS STUFF ------------------
streamlit.markdown(f"""
    <style>
        .title {{
            text-align : center;
            color : yellow;
            font-size : 20px;
            font-weight : bold; 
        }}
    </style>
""", unsafe_allow_html=True)

# Connection
connection = database_connect_function()

# Authentication
# Get user data
cursor = connection.cursor()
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
            pass

if not authentication_status:
    with streamlit.container():
        left, middle, right = streamlit.columns(3)

        with left, right:
            streamlit.empty()
        with middle:
            streamlit.warning("Identifiants incorrects")


elif authentication_status:

    # Session state variables

    with streamlit.sidebar:

        sidebar()
        # Abilitation
        with streamlit.expander("Profil"):
            query = "SELECT nom, prenom, rule FROM users WHERE mail = %s"
            cursor.execute(query, (name,))
            profile = cursor.fetchone()
            streamlit.write(f"Nom : {profile[0]}")
            streamlit.write(f"Prénom : {profile[1]}")
            streamlit.write(f"Rôle : {profile[2]}")

        # Logout button
        authenticator.logout("Se deconnecter", "main")

    # --- Page content (HOME) ----
    # =============================

    # ======= Css Style ===========
    streamlit.markdown("""
        <style>
            .center_it {
                text-align: center;
                color : #3590E0;
            }
        </style>
    """, unsafe_allow_html=True)

    # ====== End Css ==============

    # ---- Page title --------
    streamlit.markdown(f"<div class='center_it'><h2>Bid Management System II </h2></div>",
                       unsafe_allow_html=True)
    streamlit.video(open("background_1.mp4", "rb").read(), start_time=0)










