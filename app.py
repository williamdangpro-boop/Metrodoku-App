import streamlit as st
import pandas as pd
from google.oauth2.service_account import Credentials
import gspread

# --- 1. Configuration de la page ---
st.set_page_config(page_title="Classement Metrodoku", page_icon="🏆")
st.title("🏆 Classement Metrodoku")

# --- 2. Connexion à Google Sheets ---
# On récupère les secrets configurés dans Streamlit Cloud
scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
credentials = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=scopes)
gc = gspread.authorize(credentials)

# On ouvre le Google Sheet (il faut qu'il s'appelle exactement "MetrodokuScores")
sh = gc.open("MetrodokuScores")
worksheet = sh.sheet1

# --- 3. Formulaire pour ajouter un score ---
st.subheader("Ajouter un score du jour")
with st.form("score_form"):
    nom = st.text_input("Ton prénom (attention aux majuscules, garde toujours la même orthographe)")
    score_jour = st.number_input("Score obtenu", min_value=0)
    submit = st.form_submit_button("Valider mon score")

if submit and nom:
    # On ajoute une nouvelle ligne dans le tableau
    worksheet.append_row([nom, score_jour])
    st.success(f"Bravo ! Le score de {score_jour} a été ajouté pour {nom} !")

# --- 4. Calcul et affichage du classement général ---
st.markdown("---")
st.subheader("📊 Classement Général")

# On récupère toutes les données du tableau
data = worksheet.get_all_records()

if data:
    # On transforme les données en tableau de données (DataFrame)
    df = pd.DataFrame(data)
    
    # On s'assure que les scores sont bien reconnus comme des nombres
    df['Score'] = pd.to_numeric(df['Score'])
    
    # On regroupe par 'Nom', on fait la somme des 'Score', et on trie du plus grand au plus petit
    classement = df.groupby('Nom')['Score'].sum().reset_index()
    classement = classement.sort_values(by='Score', ascending=False).reset_index(drop=True)
    
    # On fait commencer le classement à 1 au lieu de 0
    classement.index = classement.index + 1
    
    # On affiche le joli tableau
    st.dataframe(classement, use_container_width=True)
else:
    st.info("Aucun score n'a encore été enregistré. Soyez le premier !")