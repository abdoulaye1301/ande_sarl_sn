import streamlit as st
import pandas as pd
import io

#======fonction données brutes routing==========
def client_visite(donnee,col,date1):
     # Définir les bornes du slider
    start_date=col[2].selectbox("Début",date1)
    end_date=col[3].selectbox("Fin",date1)

    # Filtrer les données selon la plage sélectionnée
    donnee = donnee[(donnee["Date"] >= start_date) & (donnee["Date"] <= end_date)]
    st.subheader("Contenu de la feuille sélectionnée :")
    st.dataframe(donnee)
     # Afficher les résultats
    #st.write(f"Résultats entre {start_date} et {end_date} :")
    nom_nouvelle_feuille = "KAMLAC"
    # Copie de toutes les feuilles existantes dans un nouveau Excel
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        donnee.to_excel(writer, index=False, sheet_name='Feuille1')
    output.seek(0)  # repositionner au début du fichier
    memorise_nouvelle_feuille = output
    st.download_button(
                    label="📥 Télécharger",
                    data=memorise_nouvelle_feuille,
                    file_name="KAMLAC_RZ.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            
    