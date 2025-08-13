from datetime import date
import streamlit

# ...

# Replace the line where you define delai_depot with the following code:
delai_depot = streamlit.date_input("Délai dépôt", value="today").strftime("%d/%m/%Y")
streamlit.write(delai_depot)
