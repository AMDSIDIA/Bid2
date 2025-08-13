import base64

import streamlit
import time

streamlit.set_page_config(page_title="BMS", page_icon=":dizzy:", layout="wide")

# --- CSS STUFF ------------------
streamlit.markdown(f"""
    <style>
        [data-testid="stAppViewContainer"] > .main {{
            background-image: url("data:image/jpeg;base64,{base64.b64encode(open('background.png', 'rb').read()).decode()}");
            background-size: center;  # Cover the entire container
            background-position: left;  # Position the background image at the top
            background-repeat: repeat;
            background-attachment: local;
        }}

        [data-testid="stHeader"] {{
            background-color : rgba(0, 0, 0, 0);
        }}
        
        .title_style {{
            text-align : center;
            color : white;
            font-size : 40px;
            font-weight : bold; 
        }}
        
        .sub_title_style {{
            text-align : center;
            color : yellow;
            font-size : 20px;
            font-weight : bold; 
        }}
        
        rest {{
            text-align : center;
            color : yellow;
            font-size : 20px;
            font-weight : bold; 
        }}
    </style>
""", unsafe_allow_html=True)


col1, col2, col3 = streamlit.columns([1, 4, 1])
with col2:
    streamlit.markdown("""
            <span class ='title_style'>
                Bid Management System 
            </span>
    """, unsafe_allow_html=True)
    streamlit.markdown("""
            <span class ='sub_title_style'>
                Hello, Bienvenu (e) !..🎈
            </span>
    """, unsafe_allow_html=True)

streamlit.markdown(2 * "<br />", unsafe_allow_html=True)
col_s_1, col_s_2, col_s_3 = streamlit.columns((3))
with col_s_2:
    # Logo
    streamlit.image(open("logo.jpg", "rb").read(), width=400)

    # Add a placeholder
    streamlit.markdown(4 * "<br />", unsafe_allow_html=True)
    latest_iteration = streamlit.empty()
    bar = streamlit.progress(0)
    for i in range(100):
        # Update the progress bar with each iteration.
        bar.progress(i + 1)
        time.sleep(0.03)

    streamlit.markdown(f"""
            <span class ='rest'>
                Terminé ! 🎉
            </span>
    """, unsafe_allow_html=True)

    streamlit.markdown(1 * "<br />", unsafe_allow_html=True)

    # Home
    streamlit.page_link("pages/1_🏚️_Accueil.py", label="Continuer", icon="📲")
