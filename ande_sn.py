import streamlit as st
from fichiers_RZ.routing import analyse_donnee
from fichiers_RZ.barre_navigation import barre_de_navigation, barre_accueil
from fichiers_RZ.a_propos import propos
from fichiers_RZ.accueil import page_accueil
from fichiers_RZ.facture import facturation
from fichiers_promoteurs.fiche_vente_promoteurs import vente_promoteur
from fichiers_RZ.style import style_ande_sarl
from fichiers_promoteurs.fiche_paie_promoteurs import fiche_de_paie
from fichiers_promoteurs.donnees_promoteurs import charger_donnees_promoteur
from fichiers_RZ.facture import charger_donnees_factures
from fichiers_RZ.connexion import NDAO, OMAR, MANSOUR, IBRAHIMA, DJIBRIL

st.set_page_config(
    page_title="Ingénieur NDAO", layout="wide", page_icon="ndao abdoulaye.png"
)

#===================STYLE CSS ====================#
style_ande_sarl()

# ======================== GESTION DE LA CONNEXION ======================== #

if "authentifie" not in st.session_state:
    st.session_state.authentifie = False

if "afficher_login" not in st.session_state:
    st.session_state.afficher_login = False

if st.session_state.authentifie:
    st.session_state.afficher_login = False

    # Afficher la barre de navigation
    barre_de_navigation()

    # Récupérer la page sélectionnée
    menu = st.session_state.get("menu", "ACCUEIL")

    # Afficher uniquement la page À PROPOS
    if menu == "A PROPOS":
        propos()

    if menu == "ACCUEIL":
        page_accueil()

    if menu == "FACTURE RZ":
        conlonne_bouton=st.columns(3)
        if st.session_state.get("utilisateur") in [OMAR,NDAO,DJIBRIL]:

            # Bouton actualiser les factures
            if conlonne_bouton[0].button("🔃 SPV", key="actualiser_factures"):
                charger_donnees_factures.clear()
            if conlonne_bouton[1].button("🔃 TATAS", key="actualiser_donnees_tata"):
                charger_donnees_promoteur.clear()

            st.markdown("<h4 style='text-align: center;'>FACTURES & VERSEMENTS DES RZ ET PROMOTEURS</h4>", unsafe_allow_html=True)
            facturation()

        elif st.session_state.get("utilisateur") in [MANSOUR,IBRAHIMA]:

            # Bouton actualiser les factures
            if conlonne_bouton[0].button("🔃 TATAS", key="actualiser_donnees_tata"):
                charger_donnees_promoteur.clear()
            st.markdown("<h4 style='text-align: center;'>VENTES DES PROMOTEURS</h4>", unsafe_allow_html=True)
            facturation()
        else:
            st.warning("Vous n'avez pas accès à cette page.")

    if menu == "ROUTING":
        if st.session_state.get("utilisateur") == NDAO :
            analyse_donnee()
        else:
            st.warning("Cette page est en production...")

    if menu == "FICHE":
        if st.session_state.get("utilisateur") == DJIBRIL:
            st.warning("Vous n'avez pas accès à cette page")
        else:
            fiche_de_paie()
    if menu == "TATAS":
        conlonne_bouton=st.columns(3)
        # Bouton actualiser les factures
        if conlonne_bouton[0].button("🔃 TATAS", key="actualiser_donnees_tata"):
            charger_donnees_promoteur.clear()
        st.markdown("<h4 style='text-align: center;'>VENTES DES PROMOTEURS</h4>", unsafe_allow_html=True)
        vente_promoteur()
else:
    barre_accueil()
    if not st.session_state.afficher_login:
        if st.session_state.get("menu_accueil") != "A PROPOS" and st.session_state.get("menu_accueil") != "ACCUEIL":
            st.warning("Veuillez vous connecter pour accéder à votre espace.")

