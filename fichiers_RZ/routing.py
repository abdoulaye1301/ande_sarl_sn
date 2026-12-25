import streamlit as st
import pandas as pd
from fichiers_RZ.localisation_clients_map import carte_clients
from .Commandes_rz import commandes
from .Livraison_rz import livraisons
from .Visite_rz import client_visite
from .suivi_des_rz import suivi_rz
from .etude_marche import etude_de_marche
from .client_servi_par import client_non_servi
from .stock_restant import suivi_stock_client
from .connexion import NDAO,OMAR,MANSOUR,DJIBRIL,IBRAHIMA

@st.cache_data(ttl=None, show_spinner="Chargement des données...")
def charger_donnees():
    # FORMULAIRE V2
    url = "https://kf.kobotoolbox.org/api/v2/assets/asxA38YMJVZGntjmeDnzX3/export-settings/esWDF8FVQTJAsqGfXmENWr4/data.xlsx"
   
    # FORMULAIRE V3
    url_v3 = "https://kf.kobotoolbox.org/api/v2/assets/aSTzvyvHDrFiGKq4GRKNXR/export-settings/es3owh6HFuPNexbmDpqsX6R/data.xlsx"


    # Charger toutes les feuilles du formulaire V2
    donnees = pd.read_excel(url,
        sheet_name=["KAMLAC RZ V2","groupe_produits","groupe_produits_restant","groupe_produits_concurrent"],
        engine="openpyxl")
    
    # Charger toutes les feuilles du formulaire V3
    donnees_v3 = pd.read_excel(url_v3,
        sheet_name=["Formulaire RZ V3","groupe_produits","groupe_produits_concurrent"],engine="openpyxl")
    
    #=======================La partie de la feuille KAMLAC RZ V2=======================#
    df11 = donnees["KAMLAC RZ V2"]
    nom_colonnes_RZ_ande = ["today", "_submitted_by", "secteur", "telephone","client","type_client", "point_de_vente", 
                                 "Opération", "Commentaire sur la fermeture du pdv","Prenom et Nom du fournisseur", 
                                 "Telephone du fournisseur", "Commentaire","Commentaire veille concurrentielle",
                                 "_Position_latitude", "_Position_longitude", "_Position_altitude", "_Position_precision","_index"]
    df1 = df11[nom_colonnes_RZ_ande]
    #----------------Renommer les colonnes -------------------#
    df1["today"] = df1["today"].dt.date
    df1=df1.sort_values(by="today", ascending=False)
    mois_fr = {1: "Janvier",2: "Février",3: "Mars",4: "Avril",5: "Mai",6: "Juin",7: 
               "Juillet",8: "Août",9: "Septembre",10: "Octobre",11: "Novembre",12: "Décembre"
               }
    df1.insert(18, "Mois", df1["today"].apply(lambda x: mois_fr[x.month]))
    df1.insert(19, "Semaine", df1["today"].apply(lambda x: x.isocalendar()[1]))
    df1.insert(3,"Zone", df1["_submitted_by"].apply(lambda x: "KEUR MASSAR" if x=="coly_ibrahima" else ("KEUR MASSAR N 2" if x=="ndiaye_ngouye"
                                                                            else ("PARCELLES" if x=="ba_mamadou" else ("DAKAR PLATEAU" if x=="mame_mareme_ndiaye" 
                                                                            else ("CASTOR" if x=="sow_seynabou" else ("PNR" if x=="ndiaye_aminata" 
                                                                            else ("GUEDIAWAYE" if x=="NDACK NDAO" else x))))))))
    df1["_submitted_by"] = df1["_submitted_by"].apply(lambda x: "IBRAHIMA COLY" if x=="coly_ibrahima" else ("NGOUYE NDIAYE" if x=="ndiaye_ngouye"
                                                                            else ("MAMADOU BA" if x=="ba_mamadou" else ("MAME MAREME NDIAYE" if x=="mame_mareme_ndiaye" 
                                                                            else ("SEYNABOU SOW" if x=="sow_seynabou" else ("AMINATA NDIAYE" if x=="ndiaye_aminata" 
                                                                            else ("NDACK NDAO" if x=="NDACK NDAO" else x)))))))
    df1=df1.rename(columns={
            "today": "Date","_submitted_by": "RZ", "secteur": "Secteur", "telephone": "Téléphone",
            "client": "Client", "type_client": "Type de client", "point_de_vente": "Point de vente",
            "Opération": "Operation", "Commentaire sur la fermeture du pdv": "Commentaire fermeture pdv",
            "Prenom et Nom du fournisseur": "Fournisseur", "Telephone du fournisseur": "Telephone Fournisseur", "Commentaire": "Commentaire",
            "Commentaire veille concurrentielle": "Commentaire concurrentiel", "_Position_latitude": "Latitude", "_Position_longitude": "Longitude",
            "_Position_altitude": "Altitude", "_Position_precision": "Précision", "_index": "ID_KAMLAC_RZ"
        })
    #=======================La partie de la feuille groupe_produits=======================#
    df22 = donnees["groupe_produits"]
    nom_colonnes_groupe_produits = ["Produit", "Quantites", "Prix Unitaire", "_parent_index"]
    df2 = df22[nom_colonnes_groupe_produits]
    df2=df2.rename(columns={ "Produit": "Produit", "Quantites": "Quantité", 
        "Prix Unitaire": "Prix Unitaire", "_parent_index": "ID_KAMLAC_RZ"
        })
    #=======================La partie de la feuille groupe_produits_restant=======================#
    df33 = donnees["groupe_produits_restant"]
    nom_colonnes_groupe_produits_restant = ["Produit Restant", "Quantite Restante", "_parent_index"]
    
    df3 = df33[nom_colonnes_groupe_produits_restant]
    df3=df3.rename(columns={"_parent_index": "ID_KAMLAC_RZ"})
    
    #=======================La partie de la feuille groupe_produits_concurrent=======================#
    df44 = donnees["groupe_produits_concurrent"]
    nom_colonnes_groupe_produits_concurrent = ["Produit Concurrencé", "Produit concurrent", "Prix du carton", 
                                               "Image produit concurrent_URL","_parent_index"]
    df4 = df44[nom_colonnes_groupe_produits_concurrent]
    df4=df4.rename(columns={
        "Produit Concurrencé": "Produit", "Produit concurrent": "Produit concurrent", 
        "Prix du carton": "Prix du carton", "Image produit concurrent_URL": "Image", "_parent_index": "ID_KAMLAC_RZ"
        })

    #============Jointure des feuilles pour obtenir un DataFrame complet============#
    donnees_routing1 = df1.merge(df2, on="ID_KAMLAC_RZ", how="left")
    donnees_routing = donnees_routing1[["Date","RZ", "Zone", "Secteur","Client","Type de client", "Point de vente",
            "Operation", "Commentaire fermeture pdv","Fournisseur", "Telephone Fournisseur", "Commentaire",
            "Commentaire concurrentiel", "Latitude", "Longitude","Altitude", "Précision","ID_KAMLAC_RZ","Mois", 
            "Semaine","Produit", "Quantité", "Prix Unitaire"]]
    donnees_routing["Prix Total"] = donnees_routing["Quantité"] * donnees_routing["Prix Unitaire"]
    # Définir les bornes du slider
    date1 = donnees_routing["Date"].unique().tolist()

    #-------------------Représentation géographique---------------
    localisation = donnees_routing[["Date","Zone", "Secteur","Client","Type de client", "Point de vente","Latitude", "Longitude"]].dropna()
    localisation = localisation[(localisation["Latitude"] != 0) & (localisation["Longitude"] != 0)]
    localisation = localisation.drop_duplicates(subset=["Client"],keep="first")
    localisation = localisation.rename(columns={"Latitude": "lat", "Longitude": "lon"})
            # Attribuer une couleur à chaque zone
    zones = localisation["Zone"].unique()

    palette = [
        [255, 0, 0, 200],       # Rouge
        [0, 102, 255, 200],     # Bleu
        [0, 180, 0, 200],       # Vert
        [255, 165, 0, 200],     # Orange
        [153, 50, 204, 200],    # Violet
        [255, 105, 180, 200],   # Rose
        [0, 180, 180, 200],     # Turquoise
        [180, 100, 0, 200],     # Marron
        [255, 215, 0, 200],     # Jaune
        [128, 128, 128, 200],   # Gris
    ]

    couleurs = {
        zone: palette[i % len(palette)]
        for i, zone in enumerate(zones)
    }

    localisation["couleur"] = localisation["Zone"].map(couleurs)
    # Marqueur PNG transparent
    icon_url = (
        "https://raw.githubusercontent.com/pointhi/"
        "leaflet-color-markers/master/img/marker-icon.png"
    )

    localisation["icon_data"] = [{"url": icon_url,"width": 25, "height": 41,"anchorY": 41}] * len(localisation)

    #-------------------Stock restant---------------
    donnees_stock_restant1 = donnees_routing1.merge(df3, on="ID_KAMLAC_RZ", how="inner")
    donnees_stock_restant=donnees_stock_restant1[["Date", "Zone","Secteur","Client", "Produit Restant", "Quantite Restante","Produit", "Quantité", "Mois", "Semaine"]]
    #------------Produit concurrent--------
    donnees_produits_concurrent1=df1.merge(df4, on="ID_KAMLAC_RZ", how="inner")
    donnees_produits_concurrent=donnees_produits_concurrent1[["Date","Zone","Secteur","Client","Produit", "Produit concurrent", "Prix du carton", "Image",  "Mois", "Semaine"]]
    
    return donnees_routing, donnees_stock_restant, donnees_produits_concurrent,localisation,couleurs,date1


# ----------Fonction pour analyser les données----------
def analyse_donnee():

    conlonne=st.columns(4)
    conlon=st.columns(5)
    #col=st.columns(5)
    # Bouton en dehors de la fonction mise en cache
    if conlonne[0].button("🔃 RZ"):
        charger_donnees.clear()

    # les differentes donnees
    Routing_RZ, Stock_restant, Produits_concurrent, localisation, couleurs,date1 = charger_donnees()

    #----------Afficher la carte des clients avec les zones----------
    if st.session_state.get("utilisateur") == NDAO :
        if conlonne[3].button("Afficher la carte"):
            carte_clients(localisation, couleurs)
        opera=conlon[0].selectbox("",["Routing","Commande","Livraison","Données","Etude","Stock client","Client non servi"])
    elif st.session_state.get("utilisateur") in [OMAR,DJIBRIL]:
        opera=conlon[0].selectbox("",["Commande","Livraison"])


    if st.session_state.get("utilisateur") == NDAO :
        if opera=="Routing":
            navi=conlon[1].selectbox("",["COLLECTIF","INDIVIDUEL"])
        #else:
         #   navi=conlon[1].selectbox("",["Doc Actuel","Nouveau Doc"])
        #if navi=="Nouveau Doc":
            #-------------IMPORTATION DE NOUVEAU DOCUMENT-----------
         #   uploaded_file = st.file_uploader("📁 Choisir un fichier (CSV ou Excel)", type=["csv", "xlsx"])
          #  if uploaded_file is not None:
           #     try:
            #        # Vérifier le type de fichier
             #       if uploaded_file.name.endswith(".csv"):
              #          Chargement = pd.read_csv(uploaded_file)
               #     else:
                #        Chargement = pd.read_excel(uploaded_file, engine='openpyxl', sheet_name="KAMLAC")
                 #   st.success("✅ Fichier chargé avec succès !")
                #except Exception as e:
                 #   st.error(f"Erreur lors du chargement du fichier : {e}")
                #if opera=="Commande" :
                 #   commandes(Chargement,date1,conlon)
                #elif opera == "Livraison" :
                 #   livraisons(Chargement,date1,conlon)
                #elif opera == "Données":
                 #   client_visite(Routing_RZ,conlon,date1)
        #else:
        if opera=="Commande" :
            commandes(Routing_RZ,date1,conlon)
        elif opera == "Livraison" :
            livraisons(Routing_RZ,date1,conlon)
        elif opera == "Routing" :
            suivi_rz(Routing_RZ,conlon,date1,navi)
        elif opera== "Donn.es":
            client_visite(Routing_RZ,conlon,date1)
        elif opera == "Etude" :
            etude_de_marche(Produits_concurrent,conlon,date1)
        elif opera == "Stock client" :
            #st.write("LES DONNEES DES STOCK RESTANT CHEZ LES CLIENTS")
            suivi_stock_client(Stock_restant,conlon)
        elif opera == "Client non servi" :
            client_non_servi(Routing_RZ,conlon)
    
    elif st.session_state.get("utilisateur") in [OMAR,DJIBRIL]:
        if opera=="Commande" :
            commandes(Routing_RZ,date1,conlon)
        elif opera == "Livraison" :
            livraisons(Routing_RZ,date1,conlon)
