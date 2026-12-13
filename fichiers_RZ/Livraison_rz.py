import streamlit as st

#==============Fonction livraison=========
def livraisons(donnee_livraison,date1,col):
    # Sélectionner la plage de dates
    end_date=col[2].selectbox("Selectionnez une date",date1)
    # Filtrer les données selon la plage sélectionnée
    donnee = donnee_livraison[(donnee_livraison["Date"] == end_date) & (donnee_livraison["Operation"] == "Livraison")]

    #------Regroupement par secteur------------
    donnee_agre = (
        donnee.groupby(["Date", "RZ", "Secteur","Produit"])
        .agg({"Quantité": "sum", "Prix Total": "sum"})
        .reset_index()
        )
    #------Regroupement par RZ------------
    donnee_agre_par_RZ = (
        donnee.groupby(["RZ","Secteur"])
        .agg({"Prix Total": "sum"})
        .reset_index()
        )
    donnee_agre_par_RZ=donnee_agre_par_RZ.rename(columns={ "Prix Total": "Montant"})
    donnee_agre["Prix Total"]=donnee_agre["Prix Total"].apply( lambda x: f"{x:,.0f}".replace(",", " "))
    donnee_agre_par_RZ["Montant"]=donnee_agre_par_RZ["Montant"].apply(lambda x: f"{x:,.0f}".replace(",", " "))

    donnee_ordre = donnee_agre.sort_values(by=["Date", "RZ"], ascending=False)
    st.markdown("<h4 style='text-align: center;'>Livraisons regroupées par RZ & produt</h4>", unsafe_allow_html=True)        
    st.dataframe(donnee_ordre)

    donnee_ordre = donnee_agre.sort_values(by=["RZ"], ascending=False)
    st.markdown("<h4 style='text-align: center;'>Livraisons regroupées par secteur</h4>", unsafe_allow_html=True)   
    st.dataframe(donnee_agre_par_RZ)