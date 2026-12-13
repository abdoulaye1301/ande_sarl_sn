
import streamlit as st
import pandas as pd

@st.cache_data(ttl=None, show_spinner="Chargement des données...")
def charger_donnees_promoteur():
    #Chargement = pd.read_excel("Donnees_Promoteurs.xlsx", engine='openpyxl')
    donnee_promoteur_ande=pd.ExcelFile("https://kf.kobotoolbox.org/api/v2/assets/afxRhMSWSYvHTNh8VJJ6Q8/export-settings/esgmhxWNou7EgDaaTirMNgU/data.xlsx", engine='openpyxl')

    # Importer les trois feuilles
    team_leader_ande = pd.read_excel(donnee_promoteur_ande, sheet_name="PROMOTEUR")
    groupe_promoteur = pd.read_excel(donnee_promoteur_ande, sheet_name="group_xe4ga41")
    groupe_produits = pd.read_excel(donnee_promoteur_ande, sheet_name="groupe_produits")

    #=======TEAM LEADER========================#
    colonne_Team_Leader = ["today","Operation","zone","Transport","Stationnement","Commentaire","_submission_time","_submitted_by","_index"
    ]
    Team_Leader = team_leader_ande[colonne_Team_Leader]
    Team_Leader = Team_Leader.rename(
        columns={"today": "Date Remplissage","Operation": "Operation",
            "zone": "zone","Transport": "Transport","Stationnement": "Stationnement",
            "Commentaire": "Commentaire", "_submission_time": "Date","_submitted_by": "team_leader","_index": "ID_Team_Leader"
        })
    # Colonne "Numero_semaine" pour extraire le numéro de semaine à partir de la colonne "Date"
    Team_Leader["Numero_semaine"] = Team_Leader["Date"].dt.isocalendar().week
    mois_fr = {
                1: "JANVIER", 2: "FÉVRIER", 3: "MARS",
                4: "AVRIL", 5: "MAI", 6: "JUIN",
                7: "JUILLET", 8: "AOÛT", 9: "SEPTEMBRE",
                10: "OCTOBRE", 11: "NOVEMBRE", 12: "DÉCEMBRE"
            }
    # Colonne "Mois" pour extraire le mois à partir de la colonne "Date"
    Team_Leader["Mois"] = Team_Leader["Date"].dt.month.map(mois_fr)
    Team_Leader["Date"] = pd.to_datetime(Team_Leader["Date"]).dt.date
    Team_Leader["Date Remplissage"] = pd.to_datetime(Team_Leader["Date Remplissage"]).dt.date
    Team_Leader["team_leader"] = Team_Leader["team_leader"].apply(lambda x: "ALIOUNE BADARA (MANSOUR) SANE" if x == "sane_mansour" 
                                                                  else ("IBRAHIMA COLY" if x=="coly_ibrahima" else x))

    # =======================PROMOTEUR================================#
    colonne_promoteur = ["Prenom Nom","Precisez","_index","_parent_index"]
    groupe_promoteur = groupe_promoteur[colonne_promoteur]
    groupe_promoteur = groupe_promoteur.rename(
        columns={
            "Prenom Nom": "Prenom_Nom_Promoteur","Precisez": "Precisez",
            "_index": "ID_Promoteur","_parent_index": "ID_Team_Leader"
        })
    
    #========================PRODUITS================================#
    colonne_produits = ["Produit",
    "Quantites_Cartons","Montant","_index","_parent_index"]
    groupe_produits = groupe_produits[colonne_produits]
    groupe_produits = groupe_produits.rename(
        columns={
            "Produit": "Produit","Quantites_Cartons": "Quantites_Cartons",
            "Montant": "Montant","_index": "ID_Produit","_parent_index": "ID_Promoteur"
        }
    )

    # ==========Effectuer les jointures sur la clé commune============== #
    donnee_promoteur_ande = Team_Leader.merge(
        groupe_promoteur,on="ID_Team_Leader", how="left"
    ).merge(groupe_produits,on="ID_Promoteur",how="left")
    donnee_promoteur_ande["tata"] = donnee_promoteur_ande["team_leader"].apply(lambda x: "TATA 2" if x == "ALIOUNE BADARA (MANSOUR) SANE" 
                                                                               else ("TATA 1" if x=="IBRAHIMA COLY" else x))
    colonne_finale =["Date","Date Remplissage","tata","team_leader","Operation","zone","Prenom_Nom_Promoteur",
                    "Precisez","Produit","Quantites_Cartons","Montant","Transport","Stationnement","Commentaire","Numero_semaine","Mois"]

    Chargement=donnee_promoteur_ande[colonne_finale]
    # Trier de la date la plus récente à la plus ancienne
    Chargement = Chargement.sort_values( by="Date",ascending=False)
    return Chargement,Team_Leader

