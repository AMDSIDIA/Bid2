import streamlit
from other_functions import sidebar, database_connect_function, check_ability


def voir_plus():

    with streamlit.sidebar:
        sidebar()

    streamlit.subheader("Liens utiles")
    streamlit.markdown(1 * "<br />", unsafe_allow_html=True)
    streamlit.divider()

    with streamlit.container():
        streamlit.write("[🔍 Moteur de recherche](https://bidsearch.streamlit.app/)")
        streamlit.write("[📲 Monitoring](http://monitoringamdi.pythonanywhere.com/)")
        streamlit.write("[📟 Dashboard](https://lookerstudio.google.com/reporting/cb0bdfc4-5b2b-4820-92cb-8da792c56b62/page/3aVuD)")


voir_plus()
