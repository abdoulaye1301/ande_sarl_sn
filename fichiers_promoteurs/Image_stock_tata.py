import streamlit as st
from matplotlib.patches import Rectangle
from matplotlib.patches import FancyBboxPatch
import textwrap
import matplotlib.pyplot as plt
from io import BytesIO
from matplotlib.image import imread
from fichiers_RZ.connexion import DJIBRIL

def generate_png_report(df, date_str, zone_str, nb_promoteurs, commentaire,chiffre_affaires,periode, prom):
    fig, ax = plt.subplots(figsize=(12, len(df) * 0.6+1.5))
    ax.axis('off')
    if commentaire:
        comment_box = FancyBboxPatch(
            (0.63, 0.78),
            0.35,
            0.18,
            boxstyle="round,pad=0.01",
            transform=ax.transAxes,
            linewidth=1,
            edgecolor='#008000',
            facecolor='#f0f0f0',
            zorder=1
        )
        ax.add_patch(comment_box)
    wrapped_comment = textwrap.fill(commentaire, width=45)
    ax.text(0.8, 0.88, wrapped_comment,
    transform=ax.transAxes,
    fontsize=11,
    weight='bold',
    va='center',
    ha='center',
    style='italic',
    color='red',
    wrap=True,
    zorder=2) 
    
    header_x = 0.001
    header_y = 0.76
    header_width = 0.996
    header_height = 0.24


    rect = Rectangle(
        (header_x, header_y),
        header_width,
        header_height,
        transform=ax.transAxes,
        fill=False,
        edgecolor='#008000',
        linewidth=1.8
    )
    ax.add_patch(rect)

    plt.text(0.45, 0.95, f"Rapport {prom} - ANDE", ha='center', fontsize=14, transform=ax.transAxes, weight='bold')
    if periode=="Jour":
        plt.text(0.01, 0.89, f"Date : {date_str}", ha='left', fontsize=12, transform=ax.transAxes, weight='bold')
        plt.text(0.01, 0.84, f"Zone : {zone_str}", ha='left', fontsize=12, transform=ax.transAxes, weight='bold')
        plt.text(0.01, 0.79, f"Nombre de promoteurs : {nb_promoteurs}", ha='left', fontsize=12, transform=ax.transAxes, weight='bold')
    elif periode=="Semaine":
        plt.text(0.01, 0.89, f"Senaine : {date_str}", ha='left', fontsize=12, transform=ax.transAxes, weight='bold')
    else:
        plt.text(0.01, 0.89, f"Mois : {date_str}", ha='left', fontsize=12, transform=ax.transAxes, weight='bold')
    # Logo placé au milieu, entre les informations et le commentaire
    chemin_logo = "logo_ande.jpeg"

    try:
        logo = imread(chemin_logo)

        # Position du logo dans la zone d'en-tête
        logo_ax = fig.add_axes([0.43, 0.710, 0.12, 0.12])
        logo_ax.imshow(logo)
        logo_ax.axis("off")

    except FileNotFoundError:
        print(f"Logo introuvable : {chemin_logo}")
    table = ax.table(cellText=df.values,
                    colLabels=df.columns,
                    cellLoc='center',
                    loc='center')
    
    # Mettre les noms des colonnes en gras
    for j in range(len(df.columns)):
        cell = table[0, j]
        cell.set_text_props(weight='bold')
        cell.set_facecolor('#D9F2E6')  # Vert clair facultatif
        cell.set_edgecolor('#008000')
        cell.set_linewidth(1.2)


    table.scale(1, 1.5)
    # Mettre toutes les bordures du tableau en vert
    for cell in table.get_celld().values():
        cell.set_edgecolor('#008000')
        cell.set_linewidth(1.2)
    # Réserver un espace en bas pour le chiffre d'affaires
    plt.subplots_adjust(bottom=0.15)


    stock_col_idx = df.columns.get_loc("Stock Restant")
    for i in range(len(df)):
        val = df.iloc[i, stock_col_idx]
        if isinstance(val, (int, float)) and val < 10:
            cell = table[i + 1, stock_col_idx]
            cell.set_text_props(color='white', weight='bold')
            cell.set_facecolor('#FF5C5C')
            
    total_row_index = len(df)
    for j in range(len(df.columns)):
        cell = table[total_row_index, j]
        cell.set_text_props(weight='bold')
        cell.set_facecolor("#74E9A3")

    
    # Chiffre d'affaires réalisé, centré sous le tableau
    if st.session_state.get("utilisateur") != DJIBRIL:
    #if password != OMAR:
        chiffre_affaires_formate = f"{chiffre_affaires:,.0f}".replace(",", " ")

        fig.text(
            0.5, 0.055,
            f"Chiffre d'affaires réalisé : {chiffre_affaires_formate} FCFA",
            ha="center",
            va="center",
            fontsize=16,
            weight="bold",
            color="#006400",
            bbox=dict(
                boxstyle="round,pad=0.4",
                facecolor="#E8F5E9",
                edgecolor="#74E9A3"
            )
        )
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches='tight', dpi=200)
    plt.close()
    buffer.seek(0)
    return buffer