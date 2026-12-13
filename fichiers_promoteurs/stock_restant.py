import streamlit as st
import pandas as pd
from fichiers_RZ.connexion import NDAO, OMAR, MANSOUR, IBRAHIMA, DJIBRIL
from .Image_stock_tata import generate_png_report

def stock_retant_tata(Chargement, periode, semaine, dat, mois, colone, datea):
    if periode == "Jour":
        donne_vente = Chargement[(Chargement["Operation"] == "Vente") & (Chargement["Numero_semaine"] == semaine) & (Chargement["Date"] == dat)]
    elif periode == "Semaine":
        donne_vente = Chargement[(Chargement["Operation"] == "Vente") & (Chargement["Numero_semaine"] == semaine)]
    elif periode == "Mois":
        donne_vente = Chargement[(Chargement["Operation"] == "Vente") & (Chargement["Mois"] == mois)]


    #-----------------------------------------------------------------#
    
    st.markdown(f"<h4 style='text-align: center;'>Stock restant après les ventes du {datea}</h4><br>", unsafe_allow_html=True)

    if st.session_state.get("utilisateur") in [OMAR,NDAO, MANSOUR, IBRAHIMA, DJIBRIL]:
            
        if st.session_state.get("utilisateur") in [NDAO,OMAR,DJIBRIL] :
            if periode == "Semaine" :
                prom = colone[4].selectbox("", ["TATA 1", "TATA 2","Tous les TATAS"])
            elif periode == "Mois" :
                prom = colone[4].selectbox("", ["TATA 1", "TATA 2","Tous les TATAS"])
            else:
                prom = colone[3].selectbox("", ["TATA 1", "TATA 2","Tous les TATAS"])
        elif st.session_state.get("utilisateur") == MANSOUR:
            st.success("Welcome MANSOUR")
            prom = "TATA 2"
        elif st.session_state.get("utilisateur") == IBRAHIMA:
            st.success("Welcome IBRAHIMA")
            prom = "TATA 1"
        if periode == "Jour" :
            if prom == "Tous les TATAS":
                stock_lundi = Chargement[(Chargement['Operation'] == 'Stock Lundi') & (Chargement['Numero_semaine'] == semaine)]
                ventes = Chargement[(Chargement['Operation'] == 'Vente') & (Chargement['Numero_semaine'] == semaine) & (Chargement["Date"] <= dat)]
                descente = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Numero_semaine'] == semaine) & (Chargement['Date'] == dat)]
            else:
                stock_lundi = Chargement[(Chargement['Operation'] == 'Stock Lundi') & (Chargement['Numero_semaine'] == semaine) & (Chargement['tata'] == prom)]
                ventes = Chargement[(Chargement['Operation'] == 'Vente') & (Chargement['Numero_semaine'] == semaine) & (Chargement["Date"] <= dat) & (Chargement['tata'] == prom)]
                descente = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Numero_semaine'] == semaine) & (Chargement['Date'] == dat) & (Chargement['tata'] == prom)]
    
        elif periode == "Semaine":
            if prom == "Tous les TATAS":
                stock_lundi = Chargement[(Chargement['Operation'] == 'Stock Lundi') & (Chargement['Numero_semaine'] == semaine)]
                ventes = Chargement[(Chargement['Operation'] == 'Vente') & (Chargement['Numero_semaine'] == semaine)]
                min_dat = Chargement[Chargement["Numero_semaine"] == semaine]["Date"].dropna().unique()[0]
                descente = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Numero_semaine'] == semaine) & (Chargement['Date'] == min_dat)]
            else:
                stock_lundi = Chargement[(Chargement['Operation'] == 'Stock Lundi') & (Chargement['Numero_semaine'] == semaine) & (Chargement['tata'] == prom)]
                ventes = Chargement[(Chargement['Operation'] == 'Vente') & (Chargement["Numero_semaine"] == semaine) & (Chargement['tata'] == prom)]
                min_dat = Chargement[(Chargement["Numero_semaine"] == semaine) & (Chargement['tata'] == prom)]["Date"].dropna().unique()[0]
                descente = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Numero_semaine'] == semaine) & (Chargement['Date'] == min_dat) & (Chargement['tata'] == prom)]
        elif periode == "Mois":
            if prom == "Tous les TATAS":
                stock_lundi = Chargement[(Chargement['Operation'] == 'Stock Lundi') & (Chargement['Mois'] == mois)]
                ventes = Chargement[(Chargement['Operation'] == 'Vente') & (Chargement['Mois'] == mois)]
                min_dat = Chargement[Chargement["Mois"] == mois]["Date"].dropna().unique()[0]
                descente = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Mois'] == mois) & (Chargement['Date'] == min_dat)]
            else:
                stock_lundi = Chargement[(Chargement['Operation'] == 'Stock Lundi') & (Chargement['Mois'] == mois) & (Chargement['tata'] == prom)]
                ventes = Chargement[(Chargement['Operation'] == 'Vente') & (Chargement["Mois"] == mois) & (Chargement['tata'] == prom)]
                min_dat = Chargement[(Chargement["Mois"] == mois) & (Chargement['tata'] == prom)]["Date"].dropna().unique()[0]
                descente = Chargement[(Chargement['Operation'] == 'Stock Descente') & (Chargement['Mois'] == mois) & (Chargement['Date'] == min_dat) & (Chargement['tata'] == prom)]
        
        # Regrouper par tata et produit
        if prom == "Tous les TATAS":
            stock_init = stock_lundi.groupby(['Produit'])['Quantites_Cartons'].sum()
            ventes_total = ventes.groupby(['Produit'])['Quantites_Cartons'].sum()
            stock_descente = descente.groupby(['Produit'])['Quantites_Cartons'].sum()
            montant_restant = descente.groupby(['Produit'])['Montant'].sum()
            
            stock_Theorique = stock_init.subtract(ventes_total, fill_value=0)

            df_final = stock_Theorique.reset_index().rename(columns={'Quantites_Cartons': 'Stock Théorique'})
            df_final['Stock Restant'] = df_final.apply(
                lambda row: stock_descente.get((row['Produit']), 0), axis=1
            )
            df_final['Montant Restant'] = df_final.apply(
                lambda row: montant_restant.get((row['Produit']), 0), axis=1
            )

        else:
            stock_init = stock_lundi.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()
            ventes_total = ventes.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()
            stock_descente = descente.groupby(['tata', 'Produit'])['Quantites_Cartons'].sum()
            montant_restant = descente.groupby(['tata', 'Produit'])['Montant'].sum()

            stock_Theorique = stock_init.subtract(ventes_total, fill_value=0)

            df_final = stock_Theorique.reset_index().rename(columns={'Quantites_Cartons': 'Stock Théorique'})
            df_final['Stock Restant'] = df_final.apply(
                lambda row: stock_descente.get((row['tata'], row['Produit']), 0), axis=1
            )
            df_final['Montant Restant'] = df_final.apply(
                lambda row: montant_restant.get((row['tata'], row['Produit']), 0), axis=1
            )

        df_final['Stock Théorique'] = df_final['Stock Théorique'].astype(float).round(2)
        df_final['Stock Restant'] = df_final['Stock Restant'].astype(float).round(2)
        df_final['Montant Restant'] = df_final['Montant Restant'].astype(float).round(2)
            
        df_final["Montant Restant"] = df_final["Montant Restant"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        
        df_final['Statut'] = df_final.apply(
            lambda row: 'OK' if row['Stock Théorique'] == row['Stock Restant'] else 'Différence',
            axis=1
        )
        
        if prom == "Tous les TATAS":
            st.dataframe(df_final)
            donn = df_final[["Produit", "Stock Restant"]].copy()
            donn["TATA"] = "TATA 1 & 2"
        else:
            df_final1 = df_final.drop("tata", axis=1).copy()
            st.dataframe(df_final1)
            donn = df_final[["tata", "Produit", "Stock Restant"]].sort_values(by=["tata"], ascending=False)
            donn = donn.rename(columns={"tata": "TATA", "Produit": "Produit", "Stock Restant": "Stock Restant"})

        #-----------------------------------------------------------------#
        #---------------------------- Rapport de Omar et Tous les TATAS ---#
        if prom == "Tous les TATAS":
            donnee_agr_total = donne_vente.groupby(["Produit"]).agg({"Quantites_Cartons": "sum"}).reset_index()
            donnee_agr_total["TATA"] = "TATA 1 & 2"
            donnee_ordr = donnee_agr_total
        else:
            #===block else ========
            donnee_agr = (
                donne_vente.groupby(["tata","Produit"])
                .agg({"Quantites_Cartons": "sum"})
                .reset_index()
            )
            donnee_agr = donnee_agr.rename(
                columns={
                    "tata": "TATA",
                    "Quantites_Cartons": "Quantités vendues"
                }
            )
            donnee_ordr = donnee_agr.sort_values(by=["TATA"], ascending=False)

        #===block else ========


        st.markdown(f"<br><h4 style='text-align: center;'>Rapport des ventes du {datea}</h4>", unsafe_allow_html=True)
        
        if prom == "Tous les TATAS":
            donne_vente_sum = donne_vente.groupby(["Produit"])["Quantites_Cartons"].sum().reset_index()
            donne_vente_sum = donne_vente_sum.rename(columns={"Quantites_Cartons": "Quantités vendues"})
            donnee_ordr = pd.merge(donn, donne_vente_sum, on=["Produit"], how="left")
            if "TATA" in donnee_ordr.columns:
                donnee_ordr = donnee_ordr.drop("TATA", axis=1)
        else:
            donnee_ordr = pd.merge(donn, donnee_ordr, on=["TATA", "Produit"], how="left")

        if prom == "Tous les TATAS":
            filtre = donnee_ordr.copy()
        else:
            filtre = donnee_ordr[(donnee_ordr["TATA"] == prom)]
            
        filtre['Quantités vendues'] = filtre['Quantités vendues'].fillna(0)
        
        quantite_total = filtre['Quantités vendues'].sum().round(2)
        stock_restant_total = filtre['Stock Restant'].sum().round(2)
        
        total_row = {
            "Produit": "TOTAL", 
            "Stock Restant": stock_restant_total,
            "Quantités vendues": quantite_total
        }
        if prom != "Tous les TATAS":
            total_row["TATA"] = ""

        df_final_total = pd.concat([filtre, pd.DataFrame([total_row])], ignore_index=True)
        df_final_total["Stock Restant"] = df_final_total["Stock Restant"].round(2)
        df_final_total["Quantités vendues"] = df_final_total["Quantités vendues"].round(2)
        
        if "TATA" in df_final_total.columns:
            df_final_total1 = df_final_total.drop("TATA", axis=1).copy()
        else:
            df_final_total1 = df_final_total.copy()

        

        if periode == "Jour":
            if prom == "Tous les TATAS":
                zone_str = "Toutes les zones"
                nb_promoteurs = len(Chargement[(Chargement["Numero_semaine"] == semaine) & (Chargement['Date'] == dat) & (Chargement['Prenom_Nom_Promoteur'] != "Autre") & (Chargement['Prenom_Nom_Promoteur'].notna())]["Prenom_Nom_Promoteur"].unique())
                commente = ["Rapport global TATA 1 & 2"]
                ca_realise = Chargement[(Chargement["Numero_semaine"] == semaine) & (Chargement['Date'] == dat) & (Chargement['Operation'] == "Vente")]["Montant"].sum()
            else:
                zone_vals = Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine) & (Chargement['Date'] == dat)]["zone"].dropna().unique()
                zone_str = str(zone_vals[0]) if len(zone_vals) > 0 else "Non définie"
                nb_promoteurs = len(Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine) & (Chargement['Date'] == dat) & (Chargement['Prenom_Nom_Promoteur'] != "Autre") & (Chargement['Prenom_Nom_Promoteur'].notna())]["Prenom_Nom_Promoteur"].unique())
                if st.session_state.get("utilisateur") == DJIBRIL:
                    if prom=="TATA 1" and nb_promoteurs < 12 :
                        nb_promoteurs = 12
                    elif prom=="TATA 2" and nb_promoteurs < 15 :
                        nb_promoteurs = 15
                commente = Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine) & (Chargement['Date'] == dat)]["Commentaire"].dropna().unique().tolist()
                ca_realise = Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine) & (Chargement['Date'] == dat) & (Chargement['Operation'] == "Vente")]["Montant"].sum()
        elif periode == "Semaine":
            if prom == "Tous les TATAS":
                zone_str = "Toutes les zones"
                nb_promoteurs = len(Chargement[(Chargement["Numero_semaine"] == semaine) & (Chargement['Prenom_Nom_Promoteur'] != "Autre") & (Chargement['Prenom_Nom_Promoteur'].notna())]["Prenom_Nom_Promoteur"].unique())
                commente = ["Rapport global TATA 1 & 2"]
                ca_realise = Chargement[(Chargement["Numero_semaine"] == semaine) & (Chargement['Operation'] == "Vente")]["Montant"].sum()
            else:
                zone_vals = Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine)]["zone"].dropna().unique()
                zone_str = str(zone_vals[0]) if len(zone_vals) > 0 else "Non définie"
                nb_promoteurs = len(Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine) & (Chargement['Prenom_Nom_Promoteur'] != "Autre") & (Chargement['Prenom_Nom_Promoteur'].notna())]["Prenom_Nom_Promoteur"].unique())
                commente = Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine)]["Commentaire"].dropna().unique().tolist()
                ca_realise = Chargement[(Chargement['tata'] == prom) & (Chargement["Numero_semaine"] == semaine) & (Chargement['Operation'] == "Vente")]["Montant"].sum()
        elif periode == "Mois":
            if prom == "Tous les TATAS":
                zone_str = "Toutes les zones"
                nb_promoteurs = len(Chargement[(Chargement["Mois"] == mois) & (Chargement['Prenom_Nom_Promoteur'] != "Autre") & (Chargement['Prenom_Nom_Promoteur'].notna())]["Prenom_Nom_Promoteur"].unique())
                commente = ["Rapport global TATA 1 & 2"]
                ca_realise = Chargement[(Chargement["Mois"] == mois) & (Chargement['Operation'] == "Vente")]["Montant"].sum()
            else:
                zone_vals = Chargement[(Chargement['tata'] == prom) & (Chargement["Mois"] == mois)]["zone"].dropna().unique()
                zone_str = str(zone_vals[0]) if len(zone_vals) > 0 else "Non définie"
                nb_promoteurs = len(Chargement[(Chargement['tata'] == prom) & (Chargement["Mois"] == mois) & (Chargement['Prenom_Nom_Promoteur'] != "Autre") & (Chargement['Prenom_Nom_Promoteur'].notna())]["Prenom_Nom_Promoteur"].unique())
                commente = Chargement[(Chargement['tata'] == prom) & (Chargement["Mois"] == mois)]["Commentaire"].dropna().unique().tolist()
                ca_realise = Chargement[(Chargement['tata'] == prom) & (Chargement["Mois"] == mois) & (Chargement['Operation'] == "Vente")]["Montant"].sum()
        if not commente: 
            commente.append("Aucune observation") 

        png_bytes = generate_png_report(df_final_total1, datea, zone_str, nb_promoteurs, commente[0], ca_realise,periode, prom)
        st.image(png_bytes, caption="", use_container_width=True)
        st.download_button(
            label="📥 Télécharger le rapport en PNG",
            data=png_bytes,
            file_name=f"rapport_{prom.lower().replace(' ', '_')}_du_{datea}.png",
            mime="image/png"
        )
    else:
        st.error("Accès refusé, code d'accès incorrect.")