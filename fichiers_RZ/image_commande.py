
import streamlit as st
import matplotlib.pyplot as plt
from io import BytesIO


def generate_png_report(df, date_max):

    # Vérification du DataFrame
    if df is None or df.empty:

        fig, ax = plt.subplots(figsize=(12, 3))
        ax.axis("off")

        ax.text(
            0.5, 0.65,
            f"Commande du {date_max}",
            ha="center",
            fontsize=16,
            weight="bold",
            transform=ax.transAxes
        )

        ax.text(
            0.5, 0.35,
            "Aucune commande disponible pour cette date.",
            ha="center",
            va="center",
            fontsize=13,
            color="red",
            transform=ax.transAxes
        )

        buffer = BytesIO()

        plt.savefig(
            buffer,
            format="png",
            bbox_inches="tight",
            dpi=200
        )

        plt.close(fig)
        buffer.seek(0)

        return buffer

    # Création de l'image si les données existent
    fig, ax = plt.subplots(
        figsize=(12, len(df) * 0.6 + 1.5)
    )

    ax.axis("off")

    ax.text(
        0.45, 0.9,
        f"Commande du {date_max}",
        ha="center",
        fontsize=14,
        transform=ax.transAxes,
        weight="bold"
    )

    # Création du tableau
    table = ax.table(
        cellText=df.values,
        colLabels=df.columns,
        cellLoc="center",
        loc="center"
    )

    table.scale(1, 1.5)

    buffer = BytesIO()

    plt.savefig(
        buffer,
        format="png",
        bbox_inches="tight",
        dpi=200
    )

    plt.close(fig)

    buffer.seek(0)

    return buffer
