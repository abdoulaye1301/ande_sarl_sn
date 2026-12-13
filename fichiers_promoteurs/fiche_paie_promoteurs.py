
import streamlit as st
import pandas as pd
from .donnees_promoteurs import charger_donnees_promoteur
from .PDF_fiche_tata import pdf_paie_mensuelle, pdf_paie_semaine, pdf_vente_mensuelle, pdf_vente_semaine
from fichiers_RZ.facture import charger_donnees_factures

#-----------------MON DE PASSE------------------------
#NDAO = st.secrets["credentials"]["ndao"]
#OMAR = st.secrets["credentials"]["omar"]
#MANSOUR = st.secrets["credentials"]["mansour"]
#IBRAHIMA = st.secrets["credentials"]["ibrahima"]
#DJIBRIL = st.secrets["credentials"]["djibril"]
NDAO="NDAO1"
OMAR="ANDE"
MANSOUR="NDAO"
IBRAHIMA="COLY01"
DJIBRIL="DIOP"

def fiche_de_paie():

    #=======================Chargement des données================================#

    # Données RZ
    mois_fr, donnee_RZ = charger_donnees_factures()
    # Données promoteurs
    Chargement, Team_Leader = charger_donnees_promoteur()
    
    #--------------------------FICHE DE PAIE---------------------------------------#
    colone= st.columns(7)
    
    
    num_semaine = Chargement["Numero_semaine"].unique()
    
    if st.session_state.get("utilisateur") in [OMAR,NDAO]:
        periode = colone[0].selectbox("", ["Semaine","Mois"])
    else:
        periode = colone[0].selectbox("", ["Mois"])
    
    if periode=="Semaine":
        semaine = colone[2].selectbox("", num_semaine)
        tata = colone[4].selectbox("", ["TATA 1","TATA 2"])
        if tata == "TATA 1":
            st.markdown(f"<h2 style='text-align: center;'>FICHE DE PAIE IBRAHIMA COLY</h2>", unsafe_allow_html=True)
        elif tata == "TATA 2":
            st.markdown(f"<h2 style='text-align: center;'>FICHE DE PAIE MANSOUR SANE</h2>", unsafe_allow_html=True)
        Donnees_Mens = Chargement[(Chargement["Operation"] == "Vente") & (Chargement['Numero_semaine'] == semaine) & (Chargement['tata'] == tata)]
        Donnees_Mens_resu = Chargement[(Chargement["Operation"] == "Vente") & (Chargement['Numero_semaine'] == semaine)]
        
        stationnement = Team_Leader[(Team_Leader["Numero_semaine"] == semaine)]
        transport = Team_Leader[(Team_Leader["Numero_semaine"] == semaine)]
    elif periode=="Mois":
        
        mois = colone[2].selectbox("", Chargement["Mois"].unique())
        
        if st.session_state.get("utilisateur") == MANSOUR :
            st.markdown(f"<h2 style='text-align: center;'>FICHE DE PAIE MANSOUR</h2>", unsafe_allow_html=True)
            tata="TATA 2"
            Donnees_Mens = Chargement[(Chargement["Operation"] == "Vente") & (Chargement['Mois'] == mois) & (Chargement['tata'] == tata)]
        elif st.session_state.get("utilisateur") == IBRAHIMA :
            st.markdown(f"<h2 style='text-align: center;'>FICHE DE PAIE IBRAHIMA COLY</h2>", unsafe_allow_html=True)
            tata="TATA 1"
            Donnees_Mens = Chargement[(Chargement["Operation"] == "Vente") & (Chargement['Mois'] == mois) & (Chargement['tata'] == tata)]
        elif st.session_state.get("utilisateur") in [OMAR,NDAO]:
            tata = colone[4].selectbox("", ["TATA 1","TATA 2"])
            if tata == "TATA 2":
                st.markdown(f"<h2 style='text-align: center;'>FICHE DE PAIE MANSOUR</h2>", unsafe_allow_html=True)
            elif tata == "TATA 1":
                st.markdown(f"<h2 style='text-align: center;'>FICHE DE PAIE IBRAHIMA COLY</h2>", unsafe_allow_html=True)
            Donnees_Mens = Chargement[(Chargement["Operation"] == "Vente") & (Chargement['Mois'] == mois) & (Chargement['tata'] == tata)]
            Donnees_Mens_resu = Chargement[(Chargement["Operation"] == "Vente") & (Chargement['Mois'] == mois)]
            
            stationnement = Team_Leader[(Team_Leader["Mois"] == mois)]
            transport = Team_Leader[(Team_Leader["Mois"] == mois)]
    
    if periode == "Semaine" :
        
        data_semaine = Donnees_Mens[
            (Donnees_Mens["Numero_semaine"] == semaine) &
            (Donnees_Mens["Prenom_Nom_Promoteur"] != "Autre") &
            (Donnees_Mens["Prenom_Nom_Promoteur"].notna())
        ]
        data_semaine_resu = Donnees_Mens_resu[
                        (Donnees_Mens_resu["Numero_semaine"] == semaine) &
                        (Donnees_Mens_resu["Prenom_Nom_Promoteur"] != "Autre") &
                        (Donnees_Mens_resu["Prenom_Nom_Promoteur"].notna())
                    ]

        if data_semaine.empty or data_semaine["Date"].isna().all():
            st.warning(f"Les informations de la semaine {semaine} ne sont pas encore disponible")
            st.stop()
        jour_min = data_semaine["Date"].min().day
        jour_max = data_semaine["Date"].max().day
        mois_num = data_semaine["Date"].min().month
        mois_max = data_semaine["Date"].max().month
        annee=data_semaine["Date"].min().year

        mois_lettre = mois_fr[mois_num]
        mois_lettre_max = mois_fr[mois_max]
        if mois_num != mois_max:
            texte_periode = f"DU {jour_min} {mois_lettre} AU {jour_max} {mois_lettre_max} {annee}"
        else:
            texte_periode = f"DU {jour_min} AU {jour_max} {mois_lettre} {annee}"
        st.markdown(f"""<h4 style='text-align: center;'>FICHE DE PAIE {tata} {texte_periode}</h4>""", unsafe_allow_html=True)

        suivi = data_semaine.groupby(
            ['Prenom_Nom_Promoteur']
        ).agg(
            {
                'Date': 'nunique',
                'Quantites_Cartons': 'sum'
            }
        ).reset_index()

        suivi.rename(columns={
            'Prenom_Nom_Promoteur': 'Nom',
            'Date': 'Jours travaillés',
            'Quantites_Cartons': 'Quantité vendue'
        }, inplace=True)
        suivi_ventes = suivi.copy()

        suivi["Salaire"] = suivi["Jours travaillés"].apply(lambda x: 5000 * x)
        # Calcule des primes en fonction de la quantité vendue
        suivi["Quantité vendue"] = (625 * suivi["Jours travaillés"]
                                    ).where((suivi["Jours travaillés"] > 0) &
                                    (suivi["Quantité vendue"] / suivi["Jours travaillés"] >= 3),0)
        
        # Calcule des objectifs en fonction des jours travaillés
        suivi_ventes["Objectif"] = (3 * suivi_ventes["Jours travaillés"]).where((suivi_ventes["Jours travaillés"] > 0),0)

        total = suivi['Salaire'].sum()
        prime = suivi['Quantité vendue'].sum()
        objectif = suivi_ventes['Objectif'].sum()

        #=========SOMME DES SALAIRES DES DEUX TATAS============
        suivi_resu = data_semaine_resu.groupby(
            ['Prenom_Nom_Promoteur']
        ).agg(
            {
                'Date': 'nunique',
                'Quantites_Cartons': 'sum'
            }
        ).reset_index()

        suivi_resu.rename(columns={
            'Prenom_Nom_Promoteur': 'Nom',
            'Date': 'Jours travaillés',
            'Quantites_Cartons': 'Quantité vendue'
        }, inplace=True)
        suivi_resu['Quantité vendue'] = pd.to_numeric(
            suivi_resu['Quantité vendue'].astype(str).str.replace(',', '.', regex=False),
            errors='coerce'
        ).fillna(0)

        suivi_resu["Salaire"] = suivi_resu["Jours travaillés"].apply(lambda x: 5000 * x)
        
        # Calcule des primes en fonction de la quantité vendue
        suivi_resu["Quantité vendue"] = (625 * suivi_resu["Jours travaillés"]
                                    ).where((suivi_resu["Jours travaillés"] > 0) &
                                    (suivi_resu["Quantité vendue"] / suivi_resu["Jours travaillés"] >= 3),0)

        total_resu = suivi_resu['Salaire'].sum()
        Prime_resu = suivi_resu['Quantité vendue'].sum()

        affichage=suivi.copy()
        affichage["Nom"] = affichage["Nom"].str.upper()
        affichage=affichage.rename(columns={
            'Quantité vendue': 'Prime',
        })

        
        affichage["Salaire"] = affichage["Salaire"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        affichage["Prime"] = affichage["Prime"].apply(lambda x: f"{x:,.0f}".replace(",", " "))

        st.dataframe(affichage)
        if st.session_state.get("utilisateur") in [OMAR,NDAO]:
            st.metric(f"TOTAL À PAYER", f"{total+prime:,.0f} F".replace(",", " "))

        #=========REGROUPEMENT DES DONNÉES ET LA LIGNE TOTAL POUR LA FICHE DE PAIE ET LA FICHE DE VENTE============
        df_total = suivi.copy()
        df_total.loc[len(df_total)] = ["TOTAL", "", prime, total]
        df_total_ventes = suivi_ventes.copy()
        df_total_ventes.loc[len(df_total_ventes)] = ["TOTAL", "", suivi_ventes['Quantité vendue'].sum(), objectif]

        
        #-------------------------GÉNÉRATION DES FICHIERS PDF---------------------------------------#
        pdf_file_ventes = pdf_vente_semaine(df_total_ventes, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max)

        pdf_file = pdf_paie_semaine(df_total, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max)

        colon_bouton= st.columns(2)
        if mois_num != mois_max:
            colon_bouton[0].download_button(
                label="📥 Télécharger la fiche de paie PDF",
                data=pdf_file,
                file_name=f"FICHE DE PAIE {tata} DU {jour_min:02d} {mois_num} AU {jour_max:02d} {mois_lettre_max} {annee}.pdf",
                mime="application/pdf"
            )
            colon_bouton[1].download_button(
                label="📥 Télécharger la fiche de vente PDF",
                data=pdf_file_ventes,
                file_name=f"FICHE DE VENTE {tata} DU {jour_min:02d} {mois_num} AU {jour_max:02d} {mois_lettre_max} {annee}.pdf",
                mime="application/pdf"
            )
        else:
            colon_bouton[0].download_button(
                label="📥 Télécharger la fiche de paie",
                data=pdf_file,
                file_name=f"FICHE DE PAIE {tata} DU {jour_min:02d} AU {jour_max:02d} {mois_lettre}.pdf",
                mime="application/pdf"
            )
            colon_bouton[1].download_button(
                label="📥 Télécharger la fiche de vente",
                data=pdf_file_ventes,
                file_name=f"FICHE DE VENTE {tata} DU {jour_min:02d} AU {jour_max:02d} {mois_lettre}.pdf",
                mime="application/pdf"
            )
        
        #==================RESUME SALAIRE & VERSEMENT POUR NDAO & OMAR====================
        donnee_RZ_Livr= donnee_RZ[(donnee_RZ["Operation"] == "FACTURE") & (donnee_RZ["Numero_semaine"] == semaine) & (donnee_RZ["Equipe"] == "RZ")]
        CA_donnee_RZ=donnee_RZ_Livr["Montant"].sum()

        colonnne= st.columns(3)
        colonnne[0].metric("CA RZ", f"{CA_donnee_RZ:,.2f}".replace(",", " ")+" F")
        colonnne[1].metric("CA TATA", f"{Donnees_Mens_resu['Montant'].sum():,.2f}".replace(",", " ")+" F")
        colonnne[2].metric("CA TOTAL (RZ + TATA)", f"{CA_donnee_RZ+Donnees_Mens_resu['Montant'].sum():,.2f}".replace(",", " ")+" XOF")
        colonnne[0].metric("REMISE", f"{donnee_RZ_Livr["Remise"].sum():,.2f}".replace(",", " ")+" F")

        colonnne[1].metric("TRANSPORT TATA", f"{transport['Transport'].sum():,.0f}".replace(",", " ")+" F")
        colonnne[2].metric("STATIONNEMENT", f"{stationnement['Stationnement'].sum():,.0f}".replace(",", " ")+" F")
        st.markdown("---")
        st.markdown(f"<h4 style='text-align: center;'>SALAIRES TATAS : {total_resu + Prime_resu:,.2f}".replace(",", " ")+" F</h4>", unsafe_allow_html=True)
        #Depenses = transport["Transport"].sum() + stationnement["Stationnement"].sum() + total
        #st.markdown(f"<h3 style='text-align: center;'>SALAIRES + TRANSPORT + STATIONNEMENT : {Depenses:,.2f}".replace(",", " ")+" XOF</h3>", unsafe_allow_html=True)
        
        mnt_verser = (CA_donnee_RZ + Donnees_Mens_resu['Montant'].sum()) - donnee_RZ_Livr["Remise"].sum()
        st.markdown(f"<h2 style='text-align: center;'>MONTANT À VERSER : {mnt_verser:,.2f}".replace(",", " ")+" F</h2>", unsafe_allow_html=True)
    
    elif periode == "Mois":
        data_mois = Donnees_Mens[
            (Donnees_Mens["Mois"] == mois) &
            (Donnees_Mens["Prenom_Nom_Promoteur"] != "Autre") &
            (Donnees_Mens["Prenom_Nom_Promoteur"].notna())
        ]
        
        if st.session_state.get("utilisateur") in [OMAR,NDAO] :
            data_mois_resu = Donnees_Mens_resu[
                            (Donnees_Mens_resu["Mois"] == mois) &
                            (Donnees_Mens_resu["Prenom_Nom_Promoteur"] != "Autre") &
                            (Donnees_Mens_resu["Prenom_Nom_Promoteur"].notna())
                        ]
        

        if data_mois.empty or data_mois["Date"].isna().all():
            st.warning(f"Les informations du mois {mois} ne sont pas encore disponible")
            st.stop()
        jour_min = data_mois["Date"].min().day
        jour_max = data_mois["Date"].max().day
        mois_num = data_mois["Date"].min().month
        mois_max = data_mois["Date"].max().month
        annee=data_mois["Date"].min().year

        mois_lettre = mois_fr[mois_num]
        mois_lettre_max = mois_fr[mois_max]
        if mois_num != mois_max:
            texte_periode = f"DU {jour_min} {mois_lettre} AU {jour_max} {mois_lettre_max} {annee}"
        else:
            texte_periode = f"DU {jour_min} AU {jour_max} {mois_lettre} {annee}"
        st.markdown(f"""<h4 style='text-align: center;'>FICHE DE PAIE {tata} {texte_periode}</h4>""", unsafe_allow_html=True)
        
        suivi = data_mois.groupby(
            ['Prenom_Nom_Promoteur']
        ).agg(
            {
                'Date': 'nunique',
                'Quantites_Cartons': 'sum'
            }
        ).reset_index()

        suivi.rename(columns={
            'Prenom_Nom_Promoteur': 'Nom',
            'Date': 'Jours travaillés',
            'Quantites_Cartons': 'Quantité vendue'
        }, inplace=True)
        
        suivi_ventes=suivi.copy()

        suivi["Salaire"] = suivi.apply(lambda x: 0 if x["Nom"].strip().upper() == "NGOUYE NDIAYE" else 5000 * x["Jours travaillés"],
                axis=1)
        # Calcule des primes en fonction de la quantité vendue
        suivi["Quantité vendue"] = (625 * suivi["Jours travaillés"]
                                    ).where((suivi["Jours travaillés"] > 0) &
                                    (suivi["Quantité vendue"] / suivi["Jours travaillés"] >= 3),0)
        suivi["Quantité vendue"] = suivi.apply(lambda x: 0 if x["Nom"].strip().upper() == "NGOUYE NDIAYE" else x["Quantité vendue"],axis=1)
        # Calcule des montants nets a payer FIXES + COMMISSION
        suivi["NET A PAYER"] = suivi.apply(lambda x: 0 if x["Nom"].strip().upper() == "NGOUYE NDIAYE" else x["Quantité vendue"]+x["Salaire"],axis=1)
        # Calcule des objectifs en fonction des jours travaillés
        suivi_ventes["Objectif"] = (3 * suivi_ventes["Jours travaillés"]).where((suivi_ventes["Jours travaillés"] > 0),0)

        total = suivi["Salaire"].sum()
        prime = suivi['Quantité vendue'].sum()
        total_net = suivi["NET A PAYER"].sum()
        objectif = suivi_ventes['Objectif'].sum()

        #============SALAIRES TOTAL DES DEUX TATAS==========
        
        if st.session_state.get("utilisateur") in [OMAR,NDAO] :
            suivi_Moi_resu = data_mois_resu.groupby(
                ['Prenom_Nom_Promoteur']
            ).agg(
                {
                    'Date': 'nunique',
                    'Quantites_Cartons': 'sum'
                }
            ).reset_index()

            suivi_Moi_resu.rename(columns={
                'Prenom_Nom_Promoteur': 'Nom',
                'Date': 'Jours travaillés',
                'Quantites_Cartons': 'Quantité vendue'
            }, inplace=True)
            suivi_Moi_resu['Quantité vendue'] = pd.to_numeric(
                suivi_Moi_resu['Quantité vendue'].astype(str).str.replace(',', '.', regex=False),
                errors='coerce'
            ).fillna(0)
            
            suivi_Moi_resu["Salaire"] = suivi_Moi_resu["Jours travaillés"].apply(lambda x: 5000 * x)
            
            # Calcule des primes en fonction de la quantité vendue
            suivi_Moi_resu["Quantité vendue"] = (625 * suivi_Moi_resu["Jours travaillés"]
                                        ).where((suivi_Moi_resu["Jours travaillés"] > 0) &
                                        (suivi_Moi_resu["Quantité vendue"] / suivi_Moi_resu["Jours travaillés"] >= 3),0)
            
            total_Mois_resu = suivi_Moi_resu["Salaire"].sum()
            Prime_Mois_resu = suivi_Moi_resu["Quantité vendue"].sum()
            
        affichage=suivi.copy()
        
        affichage["Nom"] = affichage["Nom"].str.upper()
        affichage=affichage.rename(columns={
                    'Quantité vendue': 'Prime',
                })
        affichage["Salaire"] = affichage["Salaire"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        affichage["Prime"] = affichage["Prime"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        affichage["NET A PAYER"] = affichage["NET A PAYER"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        
        st.dataframe(affichage)
        if st.session_state.get("utilisateur") in [OMAR,NDAO]:
            st.metric("TOTAL À PAYER", f"{total+prime:,.0f} FCFA".replace(",", " "))

        
        
        df_total = suivi.copy()
        df_total.loc[len(df_total)] = ["TOTAL", "", prime, total,total_net]

        df_total_ventes = suivi_ventes.copy()
        df_total_ventes.loc[len(df_total_ventes)] = ["TOTAL", "", suivi_ventes['Quantité vendue'].sum(), objectif]

        

        pdf_file_ventes = pdf_vente_mensuelle(df_total_ventes, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max)

        pdf_file = pdf_paie_mensuelle(df_total, tata, jour_min, jour_max, mois_lettre, annee, mois_lettre_max, mois_num, mois_max)
        colonnne_bouton= st.columns(2)
        if mois_num != mois_max:
            colonnne_bouton[0].download_button(
                label="📥 Télécharger la fiche de paie",
                data=pdf_file,
                file_name=f"FICHE DE PAIE {tata} DU {jour_min:02d} {mois_num} AU {jour_max:02d} {mois_lettre_max} {annee}.pdf",
                mime="application/pdf"
            )
            colonnne_bouton[1].download_button(
                label="📥 Télécharger la fiche de ventes",
                data=pdf_file_ventes,
                file_name=f"FICHE DE VENTES {tata} DU {jour_min:02d} {mois_num} AU {jour_max:02d} {mois_lettre_max} {annee}.pdf",
                mime="application/pdf"
            )
        else:
            colonnne_bouton[0].download_button(
                label="📥 Télécharger la fiche de paie",
                data=pdf_file,
                file_name=f"FICHE DE PAIE {tata} DU {jour_min:02d} AU {jour_max:02d} {mois_lettre}.pdf",
                mime="application/pdf"
            )
            colonnne_bouton[1].download_button(
                label="📥 Télécharger la fiche de ventes",
                data=pdf_file_ventes,
                file_name=f"FICHE DE VENTES {tata} DU {jour_min:02d} AU {jour_max:02d} {mois_lettre}.pdf",
                mime="application/pdf"
            )
        if st.session_state.get("utilisateur") in [OMAR, NDAO]:
            donnee_RZ_Livr= donnee_RZ[(donnee_RZ["Operation"] == "FACTURE") & (donnee_RZ["Mois"] == mois) & (donnee_RZ["Equipe"] == "RZ")]
            CA_donnee_RZ=donnee_RZ_Livr["Montant"].sum()

            colonnne= st.columns(3)
            colonnne[0].metric("CA RZ", f"{CA_donnee_RZ:,.2f}".replace(",", " ")+" XOF")
            colonnne[1].metric("CA TATA", f"{Donnees_Mens_resu['Montant'].sum():,.2f}".replace(",", " ")+" XOF")
            colonnne[2].metric("CA TOTAL (RZ + TATA)", f"{CA_donnee_RZ+Donnees_Mens_resu['Montant'].sum():,.2f}".replace(",", " ")+" XOF")
            colonnne[0].metric("REMISE", f"{donnee_RZ_Livr["Remise"].sum():,.2f}".replace(",", " ")+" XOF")

            colonnne[1].metric("TRANSPORT TATA", f"{transport['Transport'].sum():,.0f}".replace(",", " ")+" XOF")
            colonnne[2].metric("STATIONNEMENT", f"{stationnement['Stationnement'].sum():,.0f}".replace(",", " ")+" XOF")
            st.markdown("---")
            st.markdown(f"<h4 style='text-align: center;'>SALAIRES TATAS : {total_Mois_resu + Prime_Mois_resu:,.2f}".replace(",", " ")+" XOF</h4>", unsafe_allow_html=True)
            #Depenses = transport["Transport"].sum() + stationnement["Stationnement"].sum() + total
            #st.markdown(f"<h3 style='text-align: center;'>SALAIRES + TRANSPORT + STATIONNEMENT : {Depenses:,.2f}".replace(",", " ")+" XOF</h3>", unsafe_allow_html=True)
            
            mnt_verser = (CA_donnee_RZ + Donnees_Mens_resu['Montant'].sum()) - donnee_RZ_Livr["Remise"].sum()
            st.markdown(f"<h2 style='text-align: center;'>MONTANT VERSER : {mnt_verser:,.2f}".replace(",", " ")+" XOF</h2>", unsafe_allow_html=True)

    else:
        st.warning("Veuillez sélectionner une période valide (Mois).")
