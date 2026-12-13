import streamlit as st
import pandas as pd
import pydeck as pdk


def carte_clients(localisation, couleurs):
    if localisation.empty:
        st.warning("Aucune coordonnée géographique valide.")
    else:
        #col= st.columns([.5,1.5])
        #periode=localisation["Date"].unique()
        #min_date = periode.min()
        #max_date = periode.max()

        #zone=col[0].selectbox(
         #           "Zone",["Tous"] + localisation["Zone"].dropna().unique().tolist()
          #      )
            # Slider Streamlit pour filtrer une plage de dates
        #start_date, end_date = col[1].slider(
         #   "Sélectionnez la période",
          #  min_value=min_date,
           # max_value=max_date,
            #value=(min_date, max_date),  # valeur par défaut (tout)
            #format="DD/MM/YYYY"
        #)
        #if zone=="Tous":
         #   localisation=localisation[(localisation["Date"]>=start_date) & (localisation["Date"]<=end_date)]
        #else:
         #   localisation=localisation[(localisation["Zone"]==zone) & (localisation["Date"]>=start_date) & (localisation["Date"]<=end_date)]
        # Marqueurs géographiques
        couche_points = pdk.Layer(
            "ScatterplotLayer",
            data=localisation,
            get_position="[lon, lat]",
            get_fill_color="couleur",
            get_line_color=[255, 255, 255, 255],
            get_line_width=2,
            line_width_min_pixels=2,
            get_radius=50,
            radius_min_pixels=3,
            radius_max_pixels=8,
            radius_units="meters",
            stroked=True,
            filled=True,
            pickable=True,
            auto_highlight=True,
        )

        carte = pdk.Deck(
            layers=[couche_points],

            initial_view_state=pdk.ViewState(
                latitude=localisation["lat"].mean(),
                longitude=localisation["lon"].mean(),
                zoom=10,
                pitch=0,
            ),

            tooltip={
                "html": """
                    <div style="padding:12px; font-size:13px;
                                min-width:200px;">
                        <h4 style="color:#0066cc; margin-bottom:8px;">
                            {Client}
                        </h4>
                        <b>Date :</b> {Date}<br/>
                        <b>Zone :</b> {Zone}<br/>
                        <b>Secteur :</b> {Secteur}<br/>
                        <b>Type de client :</b> {Type de client}<br/>
                        <b>Point de vente :</b> {Point de vente}
                    </div>
                """,
                "style": {
                    "backgroundColor": "white",
                    "color": "#222",
                    "border": "1px solid #ddd",
                    "borderRadius": "8px",
                    "padding": "8px"
                }
            },

            # Fond classique OpenStreetMap
            map_style="https://basemaps.cartocdn.com/gl/voyager-gl-style/style.json"
        )


        # ------------------- Légende -------------------

        st.subheader("Légende des zones")

        colonnes = st.columns(3)

        for i, (zone, couleur) in enumerate(couleurs.items()):

            with colonnes[i % 3]:
                st.markdown(
                    f"""
                    <div style="display:flex;align-items:center;gap:8px;
                                margin-bottom:8px;">
                        <div style="width:15px;height:15px;
                        background-color:rgb({couleur[0]},
                        {couleur[1]},{couleur[2]});
                        border:2px solid white;
                        border-radius:50%;"></div>
                        <span>{zone}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        # Afficher la carte avec la légende
        st.pydeck_chart(carte, use_container_width=True)

