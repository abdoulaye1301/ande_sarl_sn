import streamlit as st
import pandas as pd
import io

#======fonction données brutes routing==========
def client_non_servi(donnee,col):
    nomColRetenuUsine = ["Zone","Secteur","Client","Type de client","Commentaire"]
    nomColRetenuAutre = ["Zone","Secteur","Client","Type de client","Commentaire","Fournisseur","Telephone Fournisseur"]
    nomColRetenuFermer = ["Zone","Secteur","Client","Type de client","Commentaire fermeture pdv"]
    donnee=donnee.sort_values(by="Operation", ascending=False)
    donnee=donnee.drop_duplicates(subset=["Client"],keep="first")

    donnee_client_usine = donnee[donnee["Operation"]=="Servi par l'usine"]
    donnee_client_usine = donnee_client_usine[nomColRetenuUsine]

    donnee_client_autre = donnee[donnee["Operation"]=="Servi par une autre"]
    donnee_client_autre = donnee_client_autre[nomColRetenuAutre]

    donnee_client_fermer = donnee[donnee["Operation"]=="Point de vente fermé"]
    donnee_client_fermer = donnee_client_fermer[nomColRetenuFermer]

     # Définir les bornes du slider
    choix_client=col[4].selectbox("",["Servi par l'usine","Servi par une autre","Point de vente fermé"]) 
    #start_date=col[2].selectbox("Début",date1)
    #end_date=col[3].selectbox("Fin",date1)

    # Filtrer les données selon la plage sélectionnée
    #donnee_client_usine = donnee_client_usine[(donnee_client_usine["Date"] >= start_date) & (donnee_client_usine["Date"] <= end_date)]
    if choix_client == "Servi par l'usine" :
        st.dataframe(donnee_client_usine)
    elif choix_client == "Servi par une autre" :
        st.dataframe(donnee_client_autre)
    elif choix_client == "Point de vente fermé" :
        st.dataframe(donnee_client_fermer)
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
                    file_name="CLIENT usine.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            