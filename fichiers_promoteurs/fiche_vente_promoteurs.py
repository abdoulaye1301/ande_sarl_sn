
import streamlit as st
from .detail import detail_donnees_promoteurs
from .donnees_promoteurs import charger_donnees_promoteur
from .stock_depart import stock_depart
from .stock_restant import stock_retant_tata
from fichiers_RZ.connexion import DJIBRIL


def vente_promoteur():
    Chargement,Team_Leader=charger_donnees_promoteur()


    num_semaine = Chargement["Numero_semaine"].unique()

    colone= st.columns([1,1.5,.5,1,1])
    # Choix de l’onglet
    if st.session_state.get("utilisateur")==DJIBRIL:
        menu = colone[0].selectbox(" ", ["STOCK RESTANT", "STOCK DEPART"], index=0, key="menu_vente_promoteur")
    else:
        menu = colone[0].selectbox(" ", ["STOCK RESTANT", "STOCK DEPART","DETAIL VENTE"], index=0, key="menu_vente_promoteur")
    if menu == "STOCK DEPART":
        periode = "Semaine"
    elif menu == "STOCK RESTANT":
        periode = colone[1].selectbox("", ["Jour","Semaine","Mois"])
    elif menu == "DETAIL VENTE":
        periode="Jour"
    if periode == "Jour":
        semaine = colone[2].selectbox("", num_semaine)
        if menu != "STOCK DEPART":
            min_date = Chargement[Chargement["Numero_semaine"] == semaine]["Date"].dropna().unique()
            dat = colone[4].selectbox("", min_date)
            datea = dat.strftime("%d-%m-%Y")
            statio = Chargement[(Chargement["Date"] == dat)]
    elif periode == "Semaine":
        if menu == "STOCK RESTANT":
            semaine = colone[3].selectbox("", num_semaine)
        elif menu == "STOCK DEPART":
            semaine = colone[2].selectbox("", num_semaine)
        statio = Chargement[(Chargement["Numero_semaine"] == semaine)]
        datea = semaine
    elif periode == "Mois":
        if menu == "STOCK RESTANT":
            mois = colone[3].selectbox("", Chargement["Mois"].unique())
        statio = Chargement[(Chargement["Mois"] == mois)]
        datea = mois
        #---
    if menu == "STOCK RESTANT":
        if periode == "Mois":
            dat=""
            semaine=""
            stock_retant_tata(Chargement, periode, semaine, dat, mois, colone, datea)
        elif periode == "Semaine":
            dat=""
            mois=""
            stock_retant_tata(Chargement, periode, semaine, dat, mois, colone, datea)
        else:
            mois=""
            stock_retant_tata(Chargement, periode, semaine, dat, mois, colone, datea)
    elif menu == "STOCK DEPART":
        if periode == "Semaine":
            stock_depart(statio, colone)
        else:
            st.warning("Le stock de départ n'est disponible que pour la période 'Semaine'. " \
            "Veuillez sélectionner 'Semaine' pour afficher le stock de départ.")
    elif menu == "DETAIL VENTE":
        detail_donnees_promoteurs(Chargement, periode, dat, colone)