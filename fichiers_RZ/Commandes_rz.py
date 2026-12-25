import streamlit as st
from .image_commande import generate_png_report


#==============Foction commande============
def commandes(donnees_routing,date1,col):

    # Sélectionner la plage de dates
    end_date=col[2].selectbox("Selectionnez une date",date1)
    
    # Filtrer les données selon la plage sélectionnée
    donnee = donnees_routing[(donnees_routing["Date"] == end_date) & (donnees_routing["Operation"] == "Commande")]
    donnee_agre = (
        donnee.groupby(["RZ","Secteur","Produit"])
        .agg({"Quantité": "sum"})
        .reset_index()
    )
    if donnee_agre is not None:
        donnee_ordre = donnee_agre.sort_values(by=["RZ"], ascending=False)
        png_bytes = generate_png_report(donnee_ordre, date_max=end_date)

        # ✅ Afficher l'aperçu de l'image directement dans l'interface
        st.image(png_bytes, caption="", use_container_width=True)
        st.download_button(
            label="📥 Télécharger le rapport en PNG",
            data=png_bytes,
            file_name=f"Commandes_du__{end_date}.png",
            mime="image/png"
        )
    else:
        st.warning("Il n'y aucune commande aujourd'hui")
