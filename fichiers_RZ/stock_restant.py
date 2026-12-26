import streamlit as st
import pandas as pd
from io import BytesIO

def convertir_nombre(serie):
    """Convertit les quantités en valeurs numériques."""
    return pd.to_numeric(
        serie.astype(str)
        .str.replace("\u00a0", "", regex=False)
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False),
        errors="coerce"
    )

def preparer_donnees(df):

    colonnes_requises = ["Date", "Zone", "Secteur", "Client","Produit Restant", 
        "Quantite Restante","Produit", "Quantité", "Mois", "Semaine"]
    manquantes = [col for col in colonnes_requises if col not in df.columns]

    if manquantes:
        st.error(f"Colonnes manquantes dans les données : {manquantes}")
        return None, None
    data = df.copy()

    # Conversion de la date
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")

    # Conversion numérique
    data["Quantite Restante"] = convertir_nombre(data["Quantite Restante"])

    data["Quantité"] = convertir_nombre(data["Quantité"])

    # Nettoyage des colonnes textuelles
    for col in ["Zone", "Secteur", "Client","Produit Restant", "Produit"]:
        data[col] = (data[col].fillna("").astype(str).str.strip())
    data = data.dropna(subset=["Date"])

    # =========================================
    # 1. EXTRACTION DES RELEVES DE STOCK
    # =========================================

    # IMPORTANT :
    # On sélectionne les colonnes AVANT le renommage
    # pour éviter deux colonnes appelées Produit.

    stocks = data.loc[
        (data["Client"] != "") & (data["Produit Restant"] != "") & (data["Quantite Restante"].notna()),
        ["Date","Zone","Secteur","Client","Produit Restant","Quantite Restante"]].copy()

    stocks = stocks.rename(columns={"Produit Restant": "Produit","Quantite Restante": "Stock actuel"})
    # Un seul relevé par client, produit et date
    stocks = stocks.sort_values("Date").drop_duplicates(subset=["Date", "Client", "Produit"],keep="first")

    # =========================================
    # 2. EXTRACTION DES LIVRAISONS
    # =========================================

    livraisons = data.loc[
        (data["Client"] != "") & (data["Produit"] != "") & (data["Quantité"].notna()),
        ["Date","Client","Produit","Quantité"]].copy()
    # Regroupement des livraisons
    livraisons = livraisons.groupby(["Date", "Client", "Produit"],as_index=False)["Quantité"].sum()

    return stocks, livraisons

def calculer_suivi_stock(stocks, livraisons):

    resultats = []
    stocks = stocks.sort_values("Date")
    for (client, produit), groupe in stocks.groupby(["Client", "Produit"]):
        groupe = groupe.sort_values("Date").reset_index(drop=True)
        liv = livraisons[(livraisons["Client"] == client) &(livraisons["Produit"] == produit)]
        stock_precedent = None
        date_precedente = None
        for _, ligne in groupe.iterrows():
            date_actuelle = ligne["Date"]
            stock_actuel = ligne["Stock actuel"]

            if date_precedente is None:
                quantite_livree = None
                consomme = None
                jours = None
                moyenne = None
            else:
                # Livraisons entre deux passages
                liv_periode = liv[(liv["Date"] >= date_precedente) &(liv["Date"] <= date_actuelle)]
                quantite_livree = liv_periode["Quantité"].sum()
                jours = (date_actuelle - date_precedente).days

                # Consommation réelle
                consomme = stock_precedent + quantite_livree - stock_actuel
                if jours > 0:
                    moyenne = consomme / jours
                else:
                    moyenne = None

            resultats.append({
                "Date": date_actuelle,
                "Zone": ligne["Zone"],
                "Secteur": ligne["Secteur"],
                "Client": client,
                "Produit": produit,
                "Stock précédent": stock_precedent,
                "Stock actuel": stock_actuel,
                "Livré": quantite_livree,
                "Qte vendu": consomme,
                "Jours écoulés": jours,
                "Consommation moyenne/jour": moyenne
            })

            stock_precedent = stock_actuel
            date_precedente = date_actuelle

    suivi = pd.DataFrame(resultats)
    return suivi

def calculer_indicateurs(stock_actuel):

    data = stock_actuel.copy()
    # Conversion numérique
    colonnes = ["Stock actuel","Livré","Qte vendu","Consommation moyenne/jour"]
    for col in colonnes:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    # ------------------------------------
    # JOURS DE COUVERTURE
    # ------------------------------------

    consommation = data["Consommation moyenne/jour"]
    data["Jours de couverture"] = (data["Stock actuel"] /consommation.where(consommation > 0)).round(0)

    # ------------------------------------
    # ALERTE DE REAPPROVISIONNEMENT
    # ------------------------------------

    def alerte_stock(row):

        stock = row["Stock actuel"]
        couverture = row["Jours de couverture"]

        if pd.isna(stock):
            return "À vérifier"

        if stock <= 0:
            return "Rupture"

        if pd.isna(couverture):
            return "Données insuffisantes"

        if couverture <= 3:
            return "Urgent (<= 3j)"

        if couverture <= 6:
            return "À surveiller (<= 6j)"

        return "Suffisant (> 6j)"

    data["Alerte"] = data.apply(alerte_stock, axis=1)

    # ------------------------------------
    # ANALYSE DE ROTATION
    # ------------------------------------

    def rotation(row):

        moyenne = row["Consommation moyenne/jour"]
        couverture = row["Jours de couverture"]

        if pd.isna(moyenne) or moyenne <= 0:
            return "Aucune consommation récente"

        if pd.isna(couverture):
            return "À vérifier"

        if couverture <= 7:
            return "Rapide (<= 7j)"

        if couverture >= 15:
            return "Lente (>= 15j)"

        return "Normale (7j < x < 15j)"

    data["Analyse rotation"] = data.apply(rotation, axis=1)

    return data

# Stock actuel par client et produit
# =====================================================
# TABLEAU UNIQUE : STOCK ACTUEL ET ANALYSE DE ROTATION
# =====================================================

def afficher_tableau_stock(data):

    st.markdown("### 📦 Stock actuel et analyse de rotation par client et produit")

    colonnes = [
        "Date",
        "Secteur",
        "Client",
        "Produit",
        "Stock actuel",
        "Livré",
        "Qte vendu",
        "Consommation moyenne/jour",
        "Jours de couverture",
        "Alerte",
        "Analyse rotation"
    ]

    tableau = data[colonnes].copy()

    # Trier : les produits nécessitant une intervention apparaissent en premier
    tableau = tableau.sort_values(
        "Jours de couverture",
        ascending=True,
        na_position="last"
    )

    st.dataframe(
        tableau,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
            "Secteur": st.column_config.TextColumn("Secteur"),
            "Client": st.column_config.TextColumn("Client"),
            "Produit": st.column_config.TextColumn("Produit"),
            "Stock actuel": st.column_config.NumberColumn(
                "Stock actuel", format="%.0f"
            ),
            "Livré": st.column_config.NumberColumn(
                "Qte livrée", format="%.0f"
            ),
            "Qte vendu": st.column_config.NumberColumn(
                "Qte vendue", format="%.0f"
            ),
            "Consommation moyenne/jour": st.column_config.NumberColumn(
                "Conso./jour", format="%.2f"
            ),
            "Jours de couverture": st.column_config.NumberColumn(
                "Couverture", format="%.0f"
            ),
            "Alerte": st.column_config.TextColumn("Alerte"),
            "Analyse rotation": st.column_config.TextColumn("Rotation")
        }
    )
# Alertes de réapprovisionnement
#def afficher_alertes(data):

 #   st.markdown("### 🚨 Alertes de réapprovisionnement")

  #  alertes = data[
   #     data["Alerte"].isin([
    #        "Rupture", "Urgent (<= 3j)","À surveiller (<= 6j)"])].copy()

    #if alertes.empty:

    #    st.success("Aucun client ne nécessite actuellement un réapprovisionnement selon les seuils définis (> 6j).")

    #else:

     #   st.dataframe(
      #      alertes[["Zone","Secteur","Client","Produit",
       #             "Stock actuel","Consommation moyenne/jour","Jours de couverture","Alerte"]
        #    ].sort_values("Jours de couverture",na_position="last"
         #   ),
          #  use_container_width=True,
           # hide_index=True
        #)

# Comparaison du stock d'un produit chez tous les clients
def afficher_comparaison(data):

    st.markdown("---")
    st.markdown("### 🏪 Comparaison du stock d'un produit chez tous les clients")

    produits = sorted(data["Produit"].dropna().unique().tolist())

    if not produits:
        st.warning("Aucun produit disponible.")
        return

    produit = st.selectbox("Sélectionner un produit",produits,key="produit_comparaison_stock")

    comparaison = data[data["Produit"] == produit].copy()

    comparaison = comparaison.sort_values("Stock actuel",ascending=True)

    # Indicateurs du produit
    c1, c2, c3 = st.columns(3)

    c1.metric("Nombre de clients",comparaison["Client"].nunique())

    c2.metric("Stock total",f"{comparaison['Stock actuel'].sum():,.0f}")

    c3.metric("Clients en alerte",comparaison["Alerte"].isin([
        "Rupture","Urgent (<= 3j)","À surveiller (<= 6j)"]).sum())

    # Tableau comparatif
    st.dataframe(
        comparaison[
            ["Client","Stock actuel","Livré","Qte vendu", "Consommation moyenne/jour","Jours de couverture","Alerte"]],
        use_container_width=True, hide_index=True
    )

    # Graphique
    st.markdown("#### Comparaison graphique des stocks")
    graphique = comparaison[["Client", "Stock actuel"]].set_index("Client")
    st.bar_chart(graphique)


#def afficher_rotation(data):

    #st.markdown("---")
    #st.markdown("### 🔄 Analyse de rotation des produits")

    #rotation = data[["Date","Secteur","Client","Produit","Stock actuel","Qte vendu","Consommation moyenne/jour","Jours de couverture","Analyse rotation"]].copy()

    #rotation = rotation.sort_values("Jours de couverture",ascending=False,na_position="last")
    #st.dataframe(rotation,use_container_width=True,hide_index=True)

    # Synthèse par produit
    st.markdown("#### Synthèse de rotation par produit")

    synthese = (
        data.groupby("Produit")
        .agg(
            Nombre_clients=("Client", "nunique"),
            Stock_total=("Stock actuel", "sum"),
            Conso_moyenne_totale=("Consommation moyenne/jour", "sum")
        ).reset_index()
    )

    st.dataframe(synthese,use_container_width=True,hide_index=True)


def exporter_stock(data, historique):

    output = BytesIO()

    with pd.ExcelWriter(output,engine="openpyxl") as writer:

        data.to_excel(writer,sheet_name="Stock actuel",index=False)

        historique.to_excel(writer,sheet_name="Historique",index=False)

        alertes = data[data["Alerte"].isin(["Rupture","Réapprovisionnement urgent","À surveiller"])]
        alertes.to_excel(writer,sheet_name="Alertes",index=False)
    return output.getvalue()


# =====================================================
# FONCTION PRINCIPALE
# =====================================================

def suivi_stock_client(df,col):
    #st.title("📦 Suivi des stocks chez les clients")
    if df is None or df.empty:
        st.warning("Aucune donnée disponible.")
        return

    # ------------------------------------
    # 1. PREPARATION
    # ------------------------------------

    stocks, livraisons = preparer_donnees(df)
    if stocks is None or stocks.empty:
        st.warning("Aucun relevé de stock valide trouvé.")
        return

    # ------------------------------------
    # 2. CALCUL HISTORIQUE
    # ------------------------------------

    historique = calculer_suivi_stock(stocks,livraisons)
    if historique.empty:
        st.warning("Aucun historique disponible.")
        return

    # ------------------------------------
    # 3. DERNIER STOCK DE CHAQUE CLIENT
    # ------------------------------------

    stock_actuel = (historique.sort_values("Date",ascending=False).drop_duplicates(subset=["Client", "Produit"],keep="first").copy())

    # ------------------------------------
    # 4. INDICATEURS
    # ------------------------------------

    stock_global = calculer_indicateurs(stock_actuel)

    # ------------------------------------
    # 5. FILTRES
    # ------------------------------------

    #st.markdown("### 🔎 Filtres")

    #col1, col2, col3 = st.columns(3)
    with col[1]:
        visionage = st.multiselect(
            "",["Stock et rotation","Comparaison stock","Historique passages"],
            default=["Stock et rotation"]
        )
    with col[2]:
        zones = ["Toutes"] + sorted(stock_global["Zone"].dropna().unique().tolist())
        zone = st.selectbox("Zone",zones,key="filtre_stock_zone")
    donnees_filtrees = stock_global.copy()

    if zone != "Toutes":
        donnees_filtrees = donnees_filtrees[donnees_filtrees["Zone"] == zone]

    with col[3]:
        secteurs = ["Tous"] + sorted(donnees_filtrees["Secteur"].dropna().unique().tolist())
        secteur = st.selectbox("Secteur",secteurs,key="filtre_stock_secteur")

    if secteur != "Tous":
        donnees_filtrees = donnees_filtrees[donnees_filtrees["Secteur"] == secteur]

    with col[4]:

        clients = ["Tous"] + sorted(donnees_filtrees["Client"].dropna().unique().tolist())

        client = st.selectbox("Client",clients,key="filtre_stock_client")

    if client != "Tous":
        donnees_filtrees = donnees_filtrees[donnees_filtrees["Client"] == client]

    # ------------------------------------
    # 6. INDICATEURS GENERAUX
    # ------------------------------------

    st.markdown("### 📌 Situation actuelle")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Clients",donnees_filtrees["Client"].nunique())

    c2.metric("Produits",donnees_filtrees["Produit"].nunique())

    c3.metric("Stock total",f"{donnees_filtrees['Stock actuel'].sum():,.0f}")

    c4.metric(
        "Clients à réapprovisionner",
        donnees_filtrees[
            donnees_filtrees["Alerte"].isin(["Rupture","Urgent (<= 3j)"])]["Client"].nunique())

    # ------------------------------------
    # 7. TABLEAU PRINCIPAL
    # ------------------------------------
    if "Stock et rotation" in visionage :
        afficher_tableau_stock(donnees_filtrees)

    # ------------------------------------
    # 8. ALERTES
    # ------------------------------------
    
    #if "Alertes" in visionage :
     #   afficher_alertes(donnees_filtrees)

    # ------------------------------------
    # 9. COMPARAISON GLOBALE
    # ------------------------------------

    # On utilise stock_global et non donnees_filtrees
    # pour comparer le produit chez TOUS les clients.

    if "Comparaison stock" in visionage :
        afficher_comparaison(stock_global)

  

    # ------------------------------------
    # 11. HISTORIQUE
    # ------------------------------------

    if "Historique passages" in visionage :
        
        st.markdown("---")
        st.markdown("### 📅 Historique des passages")

        historique_affiche = historique.copy()

        if zone != "Toutes":
            historique_affiche = historique_affiche[ historique_affiche["Zone"] == zone]

        if secteur != "Tous":
            historique_affiche = historique_affiche[historique_affiche["Secteur"] == secteur]

        if client != "Tous":
            historique_affiche = historique_affiche[historique_affiche["Client"] == client]

        st.dataframe(
            historique_affiche.sort_values(
                ["Client", "Produit", "Date"],
                ascending=[True, True, False]
            ),
            use_container_width=True,
            hide_index=True
        )

        # ------------------------------------
    # 12. EXPORT EXCEL
    # ------------------------------------

    st.markdown("---")
    #st.markdown("### 📥 Exportation")

    fichier = exporter_stock(
        stock_global,
        historique
    )

    st.download_button(
        label="Télécharger le suivi complet des stocks",
        data=fichier,
        file_name="suivi_stock_clients.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        use_container_width=True
    )
