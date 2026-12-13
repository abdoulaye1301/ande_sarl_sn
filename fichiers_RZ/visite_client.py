import streamlit as st
import matplotlib.pyplot as plt
from io import BytesIO


# 🔧 Fonction pour créer l'image avec les infos en haut
def generate_png_report(df,date_max):
    fig, ax = plt.subplots(figsize=(12, len(df) * 0.6+1.5))
    ax.axis('off')
    # ✅ Texte commentaire à droite du cadre
    # retour à la ligne pour le commentaire
    #df["Commentaire"] = df["Commentaire"].apply(
        # lambda x: (textwrap.wrap(x, width=30)) if isinstance(x, str) else x)
        #textwrap.fill(commentaire, width=45)
    # Dimensions du rectangle d’en-tête (valeurs relatives à l’axe)
    header_x = 0.001    # gauche
    header_y = 0.85    # position verticale bas du bloc
    header_width = 0.996
    header_height = 0.12

    # ✅ Dessiner le rectangle d'encadrement
    #rect = Rectangle((header_x, header_y), header_width, header_height,
    #               transform=ax.transAxes,
    #              fill=False, color='black', linewidth=1.5)
    #ax.add_patch(rect)
    # En-tête
    plt.text(0.45, 0.9, f"Commande du {date_max}", ha='center', fontsize=14, transform=ax.transAxes, weight='bold')
    # Tableau matplotlib
    table = ax.table(cellText=df.values,
                    colLabels=df.columns,
                    cellLoc='center',
                    loc='center')

    table.scale(1, 1.5)
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200)
    plt.close()
    buffer.seek(0)
    return buffer



#======fonction visite==========
def client_visite(donnee_visite):
    
    st.write(donnee_visite)

