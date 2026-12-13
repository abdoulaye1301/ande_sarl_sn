
import streamlit as st
from .donnees_promoteurs import charger_donnees_promoteur
from fichiers_RZ.connexion import NDAO, MANSOUR, IBRAHIMA


OMAR = ""

def detail_donnees_promoteurs(Chargement, periode, dat, colone):
   
    # Choix de l’onglet
    if periode == "Jour":
        donne_vente = Chargement[(Chargement["Operation"] == "Vente") & (Chargement["Date"] == dat)]
    

    donnee = donne_vente
    if st.session_state.get("utilisateur") in [NDAO]:
        division_colone=colone[1].columns(2)
        choix= division_colone[1].selectbox("", ["Promoteur","Produit"])
        menu_tata = division_colone[0].selectbox("", ["TATA 1","TATA 2"])
    elif st.session_state.get("utilisateur") == MANSOUR :
        menu_tata = "TATA 2"
        choix= colone[1].selectbox("", ["Promoteur","Produit"])
    elif st.session_state.get("utilisateur") == IBRAHIMA :
        menu_tata = "TATA 1"
        choix= colone[1].selectbox("", ["Promoteur","Produit"])
    donnee1 = donnee[(donnee["tata"] == menu_tata)]
    #donnee1 = donnee.copy()
    nom_promo=donnee1["Prenom_Nom_Promoteur"].dropna().unique().tolist()
    produit_list=donnee1[donnee1["Operation"] == "Vente"]["Produit"].dropna().unique().tolist()
    if st.session_state.get("utilisateur") in [NDAO, MANSOUR, IBRAHIMA]:
        
        if choix == "Promoteur":
            if periode == "Jour":
                promoteur = colone[3].selectbox("", nom_promo)
                donnee2 = donnee1[(donnee["Prenom_Nom_Promoteur"] == promoteur)]
                donne_vente = donnee2[donnee2["Operation"] == "Vente"]
                if promoteur=="Autre":
                    donnee_agre = (
                        donne_vente.groupby(["tata","zone","Precisez","Produit"])
                        .agg({"Quantites_Cartons": "sum", "Montant": "sum"})
                        .reset_index()
                    )
                    st.subheader("Ventes des promoteurs")
                    donnee_agre = donnee_agre.rename(
                        columns={
                            "tata": "TATA",
                            "Precisez": "RZ",
                            "Quantites_Cartons": "Quantités",
                            "Montant": "Montant A verser",
                        }
                    )
                    donnee_ordre = donnee_agre.sort_values(by=["TATA","RZ"], ascending=False)
                else:
                    donnee_agre = (
                        donne_vente.groupby(["tata","zone","Prenom_Nom_Promoteur","Produit"])
                        .agg({"Quantites_Cartons": "sum", "Montant": "sum"})
                        .reset_index()
                    )
                    st.subheader("Ventes des promoteurs")
                    donnee_agre = donnee_agre.rename(
                        columns={
                            "tata": "TATA",
                            "Prenom_Nom_Promoteur": "Promoteur",
                            "Quantites_Cartons": "Quantités",
                            "Montant": "Montant A verser",
                        }
                    )
                    donnee_ordre = donnee_agre.sort_values(by=["TATA","Promoteur"], ascending=False)
            
        elif choix == "Produit":
            menu_prin=colone[3].selectbox("", produit_list)
            donnee2 = donnee1[(donnee["Produit"] == menu_prin)]
            donne_vente = donnee2[donnee2["Operation"] == "Vente"]
            donnee_agre = (
                donne_vente.groupby(["tata","zone","Prenom_Nom_Promoteur","Produit"])
                .agg({"Quantites_Cartons": "sum", "Montant": "sum"})
                .reset_index()
            )
            st.subheader("Ventes de promoteurs")
            if periode == "Jour":
                donnee_agre = donnee_agre.rename(
                    columns={
                        "tata": "TATA",
                        "Prenom_Nom_Promoteur": "Promoteur",
                        "Quantites_Cartons": "Quantités",
                        "Montant": "Montant A verser",
                    }
                )
            donnee_ordre = donnee_agre.sort_values(by=["TATA","Promoteur"], ascending=False)

        affichage=donnee_ordre.drop(["TATA", "zone"], axis=1)
        affichage["Montant A verser"] = affichage["Montant A verser"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
        st.dataframe(affichage)
        
        colone= st.columns(3)
        if periode == "Jour":
            ndao = f"{donnee_ordre['Montant A verser'].sum():,.0f}".replace(",", " ")+" XOF"
            st.markdown(f"<h2 style='text-align: center;'> MONTANT DE VENTES DU {menu_tata} : {ndao}</h2><br>", unsafe_allow_html=True)
    else:
        st.warning("Vous n'avez pas accès à cette page.")