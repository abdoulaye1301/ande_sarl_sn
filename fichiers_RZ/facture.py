import streamlit as st
import pandas as pd
from fichiers_promoteurs.donnees_promoteurs import charger_donnees_promoteur
from fichiers_RZ.connexion import NDAO, OMAR, MANSOUR, IBRAHIMA, DJIBRIL

@st.cache_data(ttl=None, show_spinner="Chargement des données...")
def charger_donnees_factures():
    # Colonne "Numero_semaine" pour extraire le numéro de semaine à partir de la colonne "Date"
    mois_fr = {
                1: "JANVIER", 2: "FÉVRIER", 3: "MARS",
                4: "AVRIL", 5: "MAI", 6: "JUIN",
                7: "JUILLET", 8: "AOÛT", 9: "SEPTEMBRE",
                10: "OCTOBRE", 11: "NOVEMBRE", 12: "DÉCEMBRE"
            }
      # Chargement des données depuis le fichier Excel
    donnee_RZ_ANDE = pd.read_excel("https://kf.kobotoolbox.org/api/v2/assets/aJj8LNSp65GUsBF4HSYaeq/export-settings/esuMq6M4dz43tSTpXb3N7rV/data.xlsx", engine='openpyxl')
    colonne_rz=["today","Date","Opération","Equipe","Agent","Montant","Remise","Mode de versement","_submitted_by"]
    donnee_RZ = donnee_RZ_ANDE[colonne_rz]
    donnee_RZ = donnee_RZ.rename(
        columns={
            "today": "Date Remplissage","Opération": "Operation",
            "Equipe": "Equipe","Agent": "Agent","Montant": "Montant",
            "Remise": "Remise","Mode de versement": "Mode de versement",
            "_submitted_by": "Superviseur"
        })

    # Colonne "Numero_semaine" pour extraire le numéro de semaine à partir de la colonne "Date"
    donnee_RZ["Numero_semaine"] = donnee_RZ["Date"].dt.isocalendar().week
    # Colonne "Mois" pour extraire le mois à partir de la colonne "Date"
    donnee_RZ["Mois"] = donnee_RZ["Date"].dt.month.map(mois_fr)
    donnee_RZ["Date"] = pd.to_datetime(donnee_RZ["Date"]).dt.date
    donnee_RZ["Date Remplissage"] = pd.to_datetime(donnee_RZ["Date Remplissage"]).dt.date
    donnee_RZ["Superviseur"] = donnee_RZ["Superviseur"].apply(lambda x: "DJIBRIL DIOP" if x == "diop_djibril" else x)
    #donnee_RZ["Semaine"] = donnee_RZ["Date"].apply(lambda x: pd.Timestamp(x).isocalendar().week)
    donnee_RZ_ordo = donnee_RZ.sort_values(by="Date", ascending=False)
    return mois_fr, donnee_RZ_ordo

def facturation():
    
    # ========================VERSEMENT DES RZ AVEC DJIBRIL================================#

    #----------------------Chargement des données-------------------------#
    mois_fr, donnee_RZ_ordo = charger_donnees_factures()
    Chargement,Team_Leader=charger_donnees_promoteur()
    #=======================Filtrage des données par mois et semaine================================#
    
    colo=st.columns(3)

    num_semaine = Chargement["Numero_semaine"].unique()
    

    #choix_equipe = colo[0].selectbox("Choisir l'équipe", donnee_RZ_ordo["Equipe"].unique().tolist())
    #donnee_RZ_ordo_1 = donnee_RZ_ordo[donnee_RZ_ordo["Equipe"] == choix_equipe]
    if st.session_state.get("utilisateur") in [NDAO]:
        periode = colo[0].selectbox("", ["Jour", "Semaine","Mois"])
    else:
        periode = colo[0].selectbox("", ["Semaine"])

    if periode == "Jour":
        semaine = colo[1].selectbox("", num_semaine)
        dat = colo[2].selectbox("", Chargement[Chargement["Numero_semaine"] == semaine]["Date"].dropna().unique())
        stationnement = Team_Leader[(Team_Leader["Date"] == dat)]
        transport = Team_Leader[(Team_Leader["Date"] == dat)]
        donne_vente = Chargement[(Chargement["Operation"] == "Vente") & (Chargement["Date"] == dat)]

        
        descente_T1 = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Date'] == dat) & (Chargement['tata'] == "TATA 1")]
        stock_descente_T1 = descente_T1.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()

        descente_T2 = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Date'] == dat) & (Chargement['tata'] == "TATA 2")]
        stock_descente_T2 = descente_T2.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()

        #----------DJIBRIL DIOP----------------#
        donnee_RZ_ = donnee_RZ_ordo[(donnee_RZ_ordo["Date"] == dat)]
        
        total_versement_rz=donnee_RZ_ordo[(donnee_RZ_ordo["Equipe"] == "RZ") & (donnee_RZ_ordo["Operation"] == "VERSEMENT") & 
                                        (donnee_RZ_ordo["Date"] == dat)]["Montant"].sum()
        total_versement_tata=donnee_RZ_ordo[(donnee_RZ_ordo["Equipe"] == "TATA") & (donnee_RZ_ordo["Operation"] == "VERSEMENT") &
                                         (donnee_RZ_ordo["Date"] == dat)]["Montant"].sum()
    elif periode == "Semaine":
        #-----------PROMOTEURS----------------#
        semaine = colo[2].selectbox("", num_semaine)
        avant_dernier_semaine = semaine - 1

        stationnement = Team_Leader[(Team_Leader["Numero_semaine"] == semaine)]
        transport = Team_Leader[(Team_Leader["Numero_semaine"] == semaine)]
        donne_vente = Chargement[(Chargement["Operation"] == "Vente") & (Chargement["Numero_semaine"] == semaine)]

        
        min_dat = Chargement[Chargement["Numero_semaine"] == semaine]["Date"].dropna().unique()[0]
        descente_T1 = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Numero_semaine'] == semaine) & (Chargement['Date'] == min_dat) & (Chargement['tata'] == "TATA 1")]
        stock_descente_T1 = descente_T1.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()

        descente_T2 = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Numero_semaine'] == semaine) & (Chargement['Date'] == min_dat) & (Chargement['tata'] == "TATA 2")]
        stock_descente_T2 = descente_T2.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()

        #----------DJIBRIL DIOP----------------#
        donnee_RZ_ = donnee_RZ_ordo[(donnee_RZ_ordo["Numero_semaine"] == semaine)]
        
        
        #----------AVANT DERNIER SEMAINE----------------#
        donnee_RZ_avant = donnee_RZ_ordo[(donnee_RZ_ordo["Numero_semaine"] == avant_dernier_semaine)]
            
        total_versement_rz=donnee_RZ_ordo[(donnee_RZ_ordo["Equipe"] == "RZ") & (donnee_RZ_ordo["Operation"] == "VERSEMENT") & 
                                          (donnee_RZ_ordo["Numero_semaine"] == semaine)]["Montant"].sum()
        total_versement_tata=donnee_RZ_ordo[(donnee_RZ_ordo["Equipe"] == "TATA") & (donnee_RZ_ordo["Operation"] == "VERSEMENT") &
                                          (donnee_RZ_ordo["Numero_semaine"] == semaine)]["Montant"].sum()
    elif periode == "Mois":
        #-----------------PROMOTEURS----------------#
        mois = colo[2].selectbox("", Chargement["Mois"].unique())
        stationnement = Team_Leader[(Team_Leader["Mois"] == mois)]
        transport = Team_Leader[(Team_Leader["Mois"] == mois)]
        donne_vente = Chargement[(Chargement["Operation"] == "Vente") & (Chargement["Mois"] == mois)]
        
        min_dat = Chargement[Chargement["Mois"] == mois]["Date"].dropna().unique()[0]
        descente_T1 = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Mois'] == mois) & (Chargement['Date'] == min_dat) & (Chargement['tata'] == "TATA 1")]
        stock_descente_T1 = descente_T1.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()
        
        descente_T2 = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Mois'] == mois) & (Chargement['Date'] == min_dat) & (Chargement['tata'] == "TATA 2")]
        stock_descente_T2 = descente_T2.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()


        #----------------DJIBRIL DIOP----------------#
        donnee_RZ_ = donnee_RZ_ordo[donnee_RZ_ordo["Mois"] == mois]
    
    
    #----------------AVANT DERNIER SEMAINE----------------#
    if periode == "Semaine":
        donnee_facture_avant=donnee_RZ_avant[(donnee_RZ_avant["Operation"]=="FACTURE") & (donnee_RZ_avant["Equipe"] == "RZ")]
        donnee_versement_avant=donnee_RZ_avant[(donnee_RZ_avant["Operation"]=="VERSEMENT") & (donnee_RZ_avant["Equipe"] == "RZ")]

        total_versement_rz_avant=donnee_versement_avant[(donnee_versement_avant["Equipe"] == "RZ")]["Montant"].sum()
        total_facture_rz_avant=donnee_facture_avant[(donnee_facture_avant["Equipe"] == "RZ")]["Montant"].sum()

        difference_facture_versement = total_facture_rz_avant - total_versement_rz_avant
     #----------------DJIBRIL DIOP----------------#

    donnee_facture=donnee_RZ_[(donnee_RZ_["Operation"]=="FACTURE") & (donnee_RZ_["Equipe"] == "RZ")]
    donnee_versement=donnee_RZ_[(donnee_RZ_["Operation"]=="VERSEMENT") & (donnee_RZ_["Equipe"] == "RZ")]

    total_versement_rz=donnee_versement[(donnee_versement["Equipe"] == "RZ")]["Montant"].sum()
    total_versement_tata=donnee_versement[(donnee_versement["Equipe"] == "TATA")]["Montant"].sum()
    total_versement_tata_1=donnee_versement[(donnee_versement["Equipe"] == "TATA") & (donnee_versement["Agent"] == "IBRAHIMA COLY")]["Montant"].sum()
    total_versement_tata_2=donnee_versement[(donnee_versement["Equipe"] == "TATA") & (donnee_versement["Agent"] == "MANSOUR SANE")]["Montant"].sum()
    
    donnee_agre = (
                    donne_vente.groupby(["tata"])
                    .agg({"Quantites_Cartons": "sum", "Montant": "sum"})
                    .reset_index()
                )
    donnee_agre = donnee_agre.rename(
        columns={
            "Quantites_Cartons": "Quantités",
            "Montant": "Montant A verser",
        }
    )
    donnee_ordre = donnee_agre.sort_values(by=["tata"], ascending=False)
    
    ca_restant=descente_T2["Montant"].sum() + descente_T1["Montant"].sum()
    rest=stock_descente_T2.sum() + stock_descente_T1.sum()

    
    colo_versement=st.columns(4)
    with colo_versement[0]:
        st.markdown(
                    """
                    <style>[data-testid="stMetric"] {text-align: center;}
                    [data-testid="stMetricLabel"] {display: flex;justify-content: center;}
                    [data-testid="stMetricValue"] {display: flex;justify-content: center;}
                    </style>
                    """,
                    unsafe_allow_html=True
                )
        if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL, IBRAHIMA]:
            st.metric("CA TATA 1", f"{donnee_ordre[donnee_ordre['tata'] == 'TATA 1']['Montant A verser'].sum():,.2f}".replace(",", " ")+" F")
        
        if st.session_state.get("utilisateur") in [NDAO, OMAR]:
            st.metric("STOCK RESTANT (TATAS)", f"{rest:,.2f}".replace(",", " "))
            st.metric("CA RESTANT (TATAS)", f"{ca_restant:,.2f}".replace(",", " ")+" F")
        if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL]:
            st.metric("**VERSEMENT D (TATA 1)**", f"{total_versement_tata_1:,.0f}".replace(",", " ")+" F")
            
    with colo_versement[1]:
        st.markdown(
                    """
                    <style>[data-testid="stMetric"] {text-align: center;}
                    [data-testid="stMetricLabel"] {display: flex;justify-content: center;}
                    [data-testid="stMetricValue"] {display: flex;justify-content: center;}
                    </style>
                    """,
                    unsafe_allow_html=True
                )
        if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL,MANSOUR]:
            st.metric("CA TATA 2", f"{donnee_ordre[donnee_ordre['tata'] == 'TATA 2']['Montant A verser'].sum():,.2f}".replace(",", " ")+" F")
        
        if st.session_state.get("utilisateur") in [NDAO, OMAR]:
            st.metric("QTE VENDUE (TATAS)", f"{donnee_ordre['Quantités'].sum():,.2f}".replace(",", " "))
            st.metric("CA TOTALE (TATAS)", f"{donnee_ordre['Montant A verser'].sum():,.2f}".replace(",", " ")+" F")
        if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL]:
            st.metric("**VERSEMENT D (TATA 2)**", f"{total_versement_tata_2:,.0f}".replace(",", " ")+" F")

    with colo_versement[2]:
        st.markdown(
                    """
                    <style>[data-testid="stMetric"] {text-align: center;}
                    [data-testid="stMetricLabel"] {display: flex;justify-content: center;}
                    [data-testid="stMetricValue"] {display: flex;justify-content: center;}
                    </style>
                    """,
                    unsafe_allow_html=True
                ) 
        #if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL]:
            #st.metric("**VERSEMENT D (TATAS)**", f"{total_versement_tata:,.0f}".replace(",", " ")+" F")
        if st.session_state.get("utilisateur") in [NDAO, OMAR, IBRAHIMA, DJIBRIL]:
            st.metric("STATIONNEMENT TATA 1", f"{stationnement[stationnement['team_leader'] == 'IBRAHIMA COLY']['Stationnement'].sum():,.0f}".replace(",", " ")+" F")
        if st.session_state.get("utilisateur") in [NDAO, OMAR, MANSOUR, DJIBRIL]:
            st.metric("STATIONNEMENT TATA 2", f"{stationnement[stationnement['team_leader'] == 'ALIOUNE BADARA (MANSOUR) SANE']['Stationnement'].sum():,.0f}".replace(",", " ")+" F")
            
        if st.session_state.get("utilisateur") in [NDAO, OMAR]:            
            st.metric("TRANSPORT TOTALE", f"{transport['Transport'].sum():,.0f}".replace(",", " ")+" F")
        if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL]:
            if (st.session_state.get("utilisateur") in [NDAO]) or ((st.session_state.get("utilisateur") in [DJIBRIL,OMAR]) and (total_versement_rz_avant == total_facture_rz_avant)):
                st.metric("**VERSEMENT D (RZ)**", f"{total_versement_rz:,.0f}".replace(",", " ")+" F")
            elif st.session_state.get("utilisateur") in [NDAO] :
                st.metric("**FACTURE + VENTE TATAS**", f"{total_facture_rz_avant + donnee_ordre['Montant A verser'].sum():,.2f}".replace(",", " ")+" F")
            else :
                st.error(f"Il y'a des versements des RZ de la semaine {avant_dernier_semaine} non renségnés, veillez selectionner semaine {avant_dernier_semaine} afin de les compléter.")
    with colo_versement[3]:
        st.markdown(
                    """
                    <style>[data-testid="stMetric"] {text-align: center;}
                    [data-testid="stMetricLabel"] {display: flex;justify-content: center;}
                    [data-testid="stMetricValue"] {display: flex;justify-content: center;}
                    </style>
                    """,
                    unsafe_allow_html=True
                )
        if st.session_state.get("utilisateur") in [NDAO, OMAR, IBRAHIMA, DJIBRIL]:
            st.metric("TRANSPORT TATA 1", f"{transport[transport['team_leader'] == 'IBRAHIMA COLY']['Transport'].sum():,.0f}".replace(",", " ")+" F")
        if st.session_state.get("utilisateur") in [NDAO, OMAR, MANSOUR, DJIBRIL]:
            st.metric("TRANSPORT TATA 2", f"{transport[transport['team_leader'] == 'ALIOUNE BADARA (MANSOUR) SANE']['Transport'].sum():,.0f}".replace(",", " ")+" F")

        if st.session_state.get("utilisateur") in [NDAO, OMAR]:                 
            st.metric("STATIONNEMENT TOTALE", f"{stationnement['Stationnement'].sum():,.0f}".replace(",", " ")+" F")
        if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL]:
            if (st.session_state.get("utilisateur") in [NDAO]) or ((st.session_state.get("utilisateur") in [DJIBRIL,OMAR]) and (total_versement_rz_avant == total_facture_rz_avant)) :
                st.metric("**VERSEMENT D (RZ + TATAS)**", f"{total_versement_rz + total_versement_tata:,.0f}".replace(",", " ")+" F")
            else :
                st.error(f"Veillez compléter le versement de la semaine {avant_dernier_semaine} afin de voir le montant versé par les équipes")
        

    #-------------DJIBRIL DIOP----------------#
    facture_agent = donnee_facture.groupby("Agent").agg(
        Facure=pd.NamedAgg(column="Montant", aggfunc="sum"),
        Remise=pd.NamedAgg(column="Remise", aggfunc="sum")
    ).reset_index()

    versement_agent = donnee_versement.groupby("Agent").agg(
        Versement=pd.NamedAgg(column="Montant", aggfunc="sum")
    ).reset_index()


   
    agregation = pd.merge(facture_agent, versement_agent, on="Agent", how="outer").fillna(0)

    agregation["Solde"] = agregation["Facure"] - agregation["Remise"] - agregation["Versement"]

    # Calcul de la ligne TOTAL
    if st.session_state.get("utilisateur") in [NDAO,OMAR]:
        total = pd.DataFrame([{
            "Agent": "TOTAL",
            "Facure": agregation["Facure"].sum(),
            "Remise": agregation["Remise"].sum(),
            "Versement": agregation["Versement"].sum(),
            "Solde": agregation["Solde"].sum()
        }])

        # Ajouter TOTAL à la fin
        agregation = pd.concat([agregation, total], ignore_index=True)

    # Formater les montants avec des espaces entre les milliers
    colonnes_montants = ["Facure", "Remise", "Versement", "Solde"]

    for col in colonnes_montants:
        agregation[col] = agregation[col].apply(
            lambda x: f"{x:,.0f}".replace(",", " ")
        )

    # Affichage des factures, remises, versements et soldes par agent
    col1, col2 = st.columns([2, 2])
    if st.session_state.get("utilisateur") in [NDAO, OMAR, DJIBRIL]:

        colonnes_detail = ["Date", "Agent", "Operation", "Montant", "Remise", "Mode de versement"]
        donnee_RZ_ = donnee_RZ_[colonnes_detail].sort_values(by="Date", ascending=False)
        donnee_RZ_["Montant"] = donnee_RZ_["Montant"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        donnee_RZ_["Remise"] = donnee_RZ_["Remise"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        donnee_RZ_["Remise"] = donnee_RZ_["Remise"].apply(lambda x: 0 if x =="nan" else x)

        if  (st.session_state.get("utilisateur") in [NDAO]) or ((st.session_state.get("utilisateur") in [DJIBRIL,OMAR]) and (total_versement_rz_avant == total_facture_rz_avant)) :
            with col1:
                st.markdown("<h4 style='text-align: center;'>Factures & Versements par RZ</h4>", unsafe_allow_html=True)   
                st.dataframe(agregation,hide_index=True)
            # Affichage du détail des opérations
            with col2:
                #if st.button("Détail", key="detail"):
                st.markdown("<h4 style='text-align: center;'>Détail des opérations</h4>", unsafe_allow_html=True)
                st.write(donnee_RZ_)
        else :
            st.error(f"Veillez compléter le versement de la semaine {avant_dernier_semaine} afin que vous puissiez voir les détails de cette semaine, merci.")

