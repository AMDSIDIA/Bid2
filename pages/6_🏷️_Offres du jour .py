import datetime
import pandas
import streamlit
import streamlit_autorefresh

from other_functions import sidebar, database_connect_function


def offre_du_jour(_connection, _cursor):

    streamlit_autorefresh.st_autorefresh(interval=5000, key="autorefresh")

    with streamlit.sidebar:
        sidebar()

    streamlit.subheader("Offres du jour")
    streamlit.markdown(1 * "<br />", unsafe_allow_html=True)
    streamlit.divider()

    with streamlit.container():
        query = ("SELECT id, commentaire, pays, bailleur, intitule_offre, objectifs, profil_expert,"
                 "montant, duree_mission, delai_depot, lien_tdr, offre_trouve_par, heure_depot, nom_de_site,"
                 "type_offre, date, valider "
                 "FROM  nouvel_offre WHERE date = %s AND est_pas_assistant = %s ORDER BY id DESC LIMIT 80")
        _cursor.execute(query, (datetime.datetime.today().strftime("%d/%m/%Y"), "Valider"))
        result = _cursor.fetchall()

        if result:
            # To dataframe
            df = pandas.DataFrame(result,
                                  columns=["ID", "Commentaire", "Pays", "Bailleur", "Intitule Offre", "Objectifs",
                                           "Profil d'expert",
                                           "Montant", "Durée mission", "Delai depot", "Lien TDR", "Agent",
                                           "Heure depot", "Nom du site", "Type d'offre", "Date", "Avis"])


            # Create a styled DataFrame
            def highlight_row(row):
                if row['Avis'] == 'Non approuvé':
                    return ['background-color: #F18F7F'] * len(row)
                elif row['Avis'] == 'Approuvé':
                    return ['background-color: #9CF17F'] * len(row)
                else:
                    return [''] * len(row)  # No highlight for other cases

            styled_df = df.style.apply(highlight_row, axis=1)
            streamlit.write(styled_df)
            
            if streamlit.button("Actualiser"):
                streamlit.rerun()





# =========================================================
# ----------------- Function launch -----------------------
# ========================================================


# Connection
c = database_connect_function()
offre_du_jour(c, c.cursor())

