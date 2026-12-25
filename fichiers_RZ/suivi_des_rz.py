import streamlit as st
import pandas as pd
import io

#======fonction données brutes routing==========
def suivi_rz(donnee,col,date1,navi):
     # Définir les bornes du slider
    start_date=col[3].selectbox("Début",date1)
    end_date=col[4].selectbox("Fin",date1)
    # Filtrer les données selon la plage sélectionnée
    donnee = donnee[(donnee["Date"] >= start_date) & (donnee["Date"] <= end_date)]
    if navi=="COLLECTIF":
        agent=col[2].selectbox("RZ",["TOUS"])
    else:
        agent=col[2].selectbox("RZ",donnee["RZ"].unique().tolist())
    if agent != "TOUS":
        donnee=donnee[donnee["RZ"]==agent]

    clients_unique_visite=donnee.drop_duplicates(subset=["Client"],keep="first")

    # ==========RESUME DES VISITES COLLECTIFS DES RZ ============
    visite_collectif = (
        clients_unique_visite.groupby("RZ")
                .agg(
                    Nombre_clients=("Client", "count"),
                    Clients_partenaires=(
                        "Point de vente",
                        lambda x: (x == "Client Partenaire").sum()
                    )
                )
                .reset_index()
            )

    # Calcul du taux de clients partenaires
    visite_collectif["Taux partenaires (%)"] = (
        (visite_collectif["Clients_partenaires"] /
        visite_collectif["Nombre_clients"]) * 100
    ).round(2)
     
    # ==========RESUME DES VISITES INDIVIDUEL DE CHAQUE RZ ============
    clients_unique_visite_ind=clients_unique_visite[clients_unique_visite["RZ"]==agent]
    visite_individuel = (
        clients_unique_visite_ind.groupby("Secteur")
                .agg(
                    Nombre_clients=("Client", "count"),
                    Clients_partenaires=(
                        "Point de vente",
                        lambda x: (x == "Client Partenaire").sum()
                    )
                )
                .reset_index()
            )

    
    #pdv_visite=donnee_agre[["RZ","Nombre_clients","Taux partenaires (%)"]]
    colon=st.columns([.2,2,.2])
    if navi=="COLLECTIF": 
        nb_client_visi=visite_collectif["Nombre_clients"].sum()
        pdv_partenaire=visite_collectif["Clients_partenaires"].sum()
        pourcentage=((pdv_partenaire / nb_client_visi) * 100).round(2)
        colon[1].markdown(f"<h5 style='text-align: center;'>Nombre de clients visités est de {nb_client_visi} soit {pourcentage}% partenaires</h5>", unsafe_allow_html=True)
            
        colon[1].dataframe(visite_collectif)
    else:
        # Calcul du taux de clients partenaires
        visite_individuel["Taux partenaires (%)"] = (
            (visite_individuel["Clients_partenaires"] /
            visite_individuel["Nombre_clients"]) * 100
        ).round(2)

        nb_client_visi=visite_individuel["Nombre_clients"].sum()
        pdv_partenaire=visite_individuel["Clients_partenaires"].sum()
        pourcentage=((pdv_partenaire / nb_client_visi) * 100).round(2)
        colon[1].markdown(f"<h5 style='text-align: center;'>Nombre de clients visités par {agent} est de {nb_client_visi} soit {pourcentage}% partenaires</h5>", unsafe_allow_html=True)
        colon[1].dataframe(visite_individuel)
    st.dataframe(donnee)
     # Afficher les résultats
   
            
    