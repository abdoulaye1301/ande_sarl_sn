import streamlit as st
from fichiers_RZ.connexion import NDAO, OMAR, MANSOUR, IBRAHIMA, DJIBRIL


def stock_depart(statio, colone):
    if st.session_state.get("utilisateur") in [NDAO, OMAR]:
        prom = colone[4].selectbox(" ", ["TATA 1","TATA 2"])
    elif st.session_state.get("utilisateur") == MANSOUR :
        prom = "TATA 2"
    elif st.session_state.get("utilisateur") == IBRAHIMA :
        prom = "TATA 1"
    
    statio1= statio[(statio["tata"] == prom) & (statio["Operation"] == "Stock Lundi")]
    donnee_agre = (
        statio1.groupby(["tata", "Produit"])
        .agg({"Quantites_Cartons": "sum",
            "Montant": "sum"})
        .reset_index()
    )
    donnee_agre = donnee_agre.rename(
        columns={
            "Quantites_Cartons": "Quantités",
        }
    )
    donnee_ordre = donnee_agre.drop(["tata"], axis=1)
    ndao=f"{donnee_agre[donnee_agre['tata'] ==prom]['Montant'].sum():,.2f}".replace(",", " ")+" XOF"
    donnee_ordre["Montant"] = donnee_ordre["Montant"].apply(lambda x: f"{x:,.0f}".replace(",", " "))
    st.dataframe(donnee_ordre)
    st.markdown(f"<h2 style='text-align: center;'> MONTANT DE DEPART DU {prom} : {ndao}</h2><br>", unsafe_allow_html=True)