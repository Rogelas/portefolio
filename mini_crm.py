import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
from scipy.spatial.distance import cdist
from datetime import datetime

# ==============================================================================
# 1. CONFIGURATION DE LA PAGE
# ==============================================================================
st.set_page_config(
    page_title=" Mini-CRM mobile Kinshasa - Sales & Geomarketing Intelligence",
    page_icon="🥜",
    layout="wide"
)

# ==============================================================================
# 2. DONNÉES SPATIALES DE KINSHASA (24 COMMUNES & LIEUX INFLUENTS RÉELS)
# ==============================================================================
@st.cache_data
def generate_initial_data():
    communes_data = [
        {"commune": "Gombe", "lat": -4.3050, "lon": 15.3050, "zone": "Lukunga", "pouvoir_achat": 95, "densite": 60, "quartiers": ["Centre-Ville", "Socimat", "Gare Centrale", "Haut Commandement"]},
        {"commune": "Ngaliema", "lat": -4.3550, "lon": 15.2550, "zone": "Lukunga", "pouvoir_achat": 88, "densite": 80, "quartiers": ["Ma Campagne", "Binza Pigeon", "Delvaux", "Kintambo Magasin", "Joli Parc"]},
        {"commune": "Kintambo", "lat": -4.3350, "lon": 15.2750, "zone": "Lukunga", "pouvoir_achat": 70, "densite": 85, "quartiers": ["Wenze", "Tshinkela", "Itimbiri"]},
        {"commune": "Barumbu", "lat": -4.3150, "lon": 15.3250, "zone": "Lukunga", "pouvoir_achat": 60, "densite": 90, "quartiers": ["Bon Marché", "Ndolo", "Bitshakutshaku"]},
        {"commune": "Kinshasa", "lat": -4.3250, "lon": 15.3150, "zone": "Lukunga", "pouvoir_achat": 65, "densite": 92, "quartiers": ["Grand Marché", "Madimba", "Boyoma"]},
        {"commune": "Lingwala", "lat": -4.3300, "lon": 15.3000, "zone": "Lukunga", "pouvoir_achat": 68, "densite": 88, "quartiers": ["Pakadjuma", "Singa Mopepe", "Wenze"]},
        {"commune": "Mont-Ngafula", "lat": -4.4300, "lon": 15.2700, "zone": "Lukunga", "pouvoir_achat": 72, "densite": 70, "quartiers": ["Triangle", "Maman Mobutu", "Kimwenza", "Cité Verte"]},
        {"commune": "Limete", "lat": -4.3650, "lon": 15.3450, "zone": "Mont-Amba", "pouvoir_achat": 82, "densite": 85, "quartiers": ["Résidentiel", "Industriel", "Kingabwa", "Mombele", "Funa"]},
        {"commune": "Lemba", "lat": -4.4050, "lon": 15.3250, "zone": "Mont-Amba", "pouvoir_achat": 75, "densite": 90, "quartiers": ["Super Lemba", "UNIKIN", "Righini", "Livulu", "Salongo"]},
        {"commune": "Matete", "lat": -4.3950, "lon": 15.3550, "zone": "Mont-Amba", "pouvoir_achat": 65, "densite": 95, "quartiers": ["Marché Matete", "Kinsaku", "Babu", "Anunga"]},
        {"commune": "Kisenso", "lat": -4.4250, "lon": 15.3450, "zone": "Mont-Amba", "pouvoir_achat": 48, "densite": 88, "quartiers": ["Regideso", "Mujinga", "Bikanga"]},
        {"commune": "Ngaba", "lat": -4.3900, "lon": 15.3150, "zone": "Mont-Amba", "pouvoir_achat": 55, "densite": 96, "quartiers": ["Rond-Point Ngaba", "Mpila", "Bula-Mbemba"]},
        {"commune": "Kalamu", "lat": -4.3450, "lon": 15.3150, "zone": "Funa", "pouvoir_achat": 72, "densite": 94, "quartiers": ["Victoire", "Matonge", "Kauka", "Yolo Nord", "Yolo Sud"]},
        {"commune": "Kasa-Vubu", "lat": -4.3400, "lon": 15.3050, "zone": "Funa", "pouvoir_achat": 68, "densite": 93, "quartiers": ["Gambela", "Assossa", "Katanga"]},
        {"commune": "Ngiri-Ngiri", "lat": -4.3550, "lon": 15.3000, "zone": "Funa", "pouvoir_achat": 60, "densite": 95, "quartiers": ["24 Novembre", "Elengesa", "Saïo"]},
        {"commune": "Bandalungwa", "lat": -4.3480, "lon": 15.2800, "zone": "Funa", "pouvoir_achat": 74, "densite": 89, "quartiers": ["Makelele", "Tshibangu", "Bisengo", "Adoula"]},
        {"commune": "Bumbu", "lat": -4.3750, "lon": 15.2950, "zone": "Funa", "pouvoir_achat": 52, "densite": 94, "quartiers": ["Mbudi", "Kwango", "Mbandaka"]},
        {"commune": "Selembao", "lat": -4.3800, "lon": 15.2750, "zone": "Funa", "pouvoir_achat": 50, "densite": 90, "quartiers": ["Upn", "Badiadingi", "Herady"]},
        {"commune": "Makala", "lat": -4.3750, "lon": 15.3080, "zone": "Funa", "pouvoir_achat": 50, "densite": 92, "quartiers": ["Mabulu", "Kabila", "Bagata"]},
        {"commune": "Ndjili", "lat": -4.4050, "lon": 15.3750, "zone": "Tshangu", "pouvoir_achat": 60, "densite": 95, "quartiers": ["Quartier 1", "Quartier 7", "Sainte-Thérèse", "Marché Liberté"]},
        {"commune": "Masina", "lat": -4.3950, "lon": 15.4050, "zone": "Tshangu", "pouvoir_achat": 55, "densite": 98, "quartiers": ["Pascal", "Petro-Congo", "Sans Fil", "Abattoir"]},
        {"commune": "Kimbanseke", "lat": -4.4350, "lon": 15.4150, "zone": "Tshangu", "pouvoir_achat": 45, "densite": 96, "quartiers": ["Mokali", "Kingasani", "Esanga"]},
        {"commune": "Nsele", "lat": -4.3600, "lon": 15.5200, "zone": "Tshangu", "pouvoir_achat": 50, "densite": 55, "quartiers": ["Bibwa", "Kinkole", "Mpasa"]},
        {"commune": "Maluku", "lat": -4.2500, "lon": 15.6500, "zone": "Tshangu", "pouvoir_achat": 40, "densite": 35, "quartiers": ["Centre Maluku", "Menkao"]}
    ]
    df_communes = pd.DataFrame(communes_data)

    lieux_influents = [
        {"nom": "Siège ManiTech (Av. Colonel Mondjiba)", "type": "Siège / Dépôt", "lat": -4.3275, "lon": 15.2760, "poids": 100},
        {"nom": "Grand Marché (Zando)", "type": "Marché Grossiste", "lat": -4.3210, "lon": 15.3130, "poids": 98},
        {"nom": "Marché de la Liberté (Masina/Ndjili)", "type": "Marché Grossiste", "lat": -4.3940, "lon": 15.3820, "poids": 95},
        {"nom": "Marché Gambela", "type": "Marché Grossiste", "lat": -4.3410, "lon": 15.3040, "poids": 92},
        {"nom": "Marché de Matete", "type": "Marché Grossiste", "lat": -4.3945, "lon": 15.3560, "poids": 90},
        {"nom": "Campus UNIKIN & Intendance", "type": "Université / Cantines", "lat": -4.4180, "lon": 15.3080, "poids": 88},
        {"nom": "Rond-Point Victoire (Matonge)", "type": "Hub Commercial & Restos", "lat": -4.3435, "lon": 15.3145, "poids": 90},
        {"nom": "Kintambo Magasin (Supermarchés)", "type": "Zone Supermarchés", "lat": -4.3310, "lon": 15.2740, "poids": 89},
        {"nom": "Ma Campagne / Pigeon (Supermarchés)", "type": "Zone Supermarchés", "lat": -4.3620, "lon": 15.2580, "poids": 91},
        {"nom": "Boulevard du 30 Juin (Gombe)", "type": "Supermarchés & Bureaux", "lat": -4.3040, "lon": 15.3020, "poids": 94},
        {"nom": "Place Commerciale Limete (7e Rue)", "type": "Zone Industrielle & Restos", "lat": -4.3630, "lon": 15.3420, "poids": 87},
        {"nom": "Rond-Point Ngaba", "type": "Carrefour Flux", "lat": -4.3910, "lon": 15.3140, "poids": 85},
        {"nom": "UPN (Carrefour)", "type": "Carrefour & Étudiants", "lat": -4.3820, "lon": 15.2680, "poids": 84},
        {"nom": "Marché Pascal (Masina)", "type": "Marché Populaire", "lat": -4.3960, "lon": 15.4120, "poids": 86},
        {"nom": "Cliniques Universitaires & Hôpital Général", "type": "Hôpitaux", "lat": -4.3160, "lon": 15.2980, "poids": 80}
    ]
    df_poi = pd.DataFrame(lieux_influents)

    np.random.seed(42)
    pdv_list = []
    types_pdv = ["Supermarché / Supérette", "Grossiste Alimentaire", "Alimentation Générale", "Boutique de Quartier", "Restaurant / Nganda"]

    idx = 1
    for _, row in df_communes.iterrows():
        nb_pdv = int(row["densite"] / 8)
        for _ in range(nb_pdv):
            quartier = np.random.choice(row["quartiers"])
            lat = row["lat"] + np.random.normal(0, 0.008)
            lon = row["lon"] + np.random.normal(0, 0.008)

            if row["pouvoir_achat"] > 80:
                t_pdv = np.random.choice(types_pdv, p=[0.40, 0.15, 0.25, 0.10, 0.10])
            elif row["pouvoir_achat"] > 60:
                t_pdv = np.random.choice(types_pdv, p=[0.15, 0.25, 0.30, 0.15, 0.15])
            else:
                t_pdv = np.random.choice(types_pdv, p=[0.05, 0.20, 0.25, 0.35, 0.15])

            if t_pdv == "Restaurant / Nganda":
                prod_phare = "Sauce Pili-Pili"
            elif row["pouvoir_achat"] >= 75:
                prod_phare = np.random.choice(["Miel Naturel", "Confiture", "Pâte d'Arachide"], p=[0.4, 0.35, 0.25])
            else:
                prod_phare = np.random.choice(["Pâte d'Arachide", "Sauce Pili-Pili"], p=[0.65, 0.35])

            coords_pdv = np.array([[lat, lon]])
            coords_pois = df_poi[["lat", "lon"]].values
            dist_min_km = np.min(cdist(coords_pdv, coords_pois)) * 111.0

            base_vol = {"Grossiste Alimentaire": 120, "Supermarché / Supérette": 85, "Alimentation Générale": 45, "Restaurant / Nganda": 35, "Boutique de Quartier": 20}[t_pdv]
            volume_estime = int(base_vol * (row["pouvoir_achat"] / 70) * np.random.uniform(0.7, 1.4))
            statut_client = np.random.choice(["Client Actif", "Prospect Chaud", "À Démarcher"], p=[0.35, 0.30, 0.35])

            pdv_list.append({
                "id_pdv": f"KIN-{idx:03d}",
                "nom_pdv": f"{t_pdv.split()[0]} {quartier} #{np.random.randint(1, 50)}",
                "commune": row["commune"],
                "zone_administrative": row["zone"],
                "quartier": quartier,
                "type_pdv": t_pdv,
                "lat": lat,
                "lon": lon,
                "pouvoir_achat_zone": row["pouvoir_achat"],
                "densite_zone": row["densite"],
                "dist_lieu_influent_km": round(dist_min_km, 2),
                "volume_mensuel_estime": volume_estime,
                "produit_prioritaire": prod_phare,
                "statut": statut_client
            })
            idx += 1

    return df_communes, df_poi, pd.DataFrame(pdv_list)

# Fonction de recalcul dynamique du Machine Learning et des Scores
def compute_ml_scoring(df):
    df = df.copy()
    scaler = MinMaxScaler()
    features = df[["pouvoir_achat_zone", "densite_zone", "volume_mensuel_estime", "dist_lieu_influent_km"]].copy()
    features["proximite_poi"] = 1 / (features["dist_lieu_influent_km"] + 0.2)
    features_scaled = scaler.fit_transform(
        features[["pouvoir_achat_zone", "densite_zone", "volume_mensuel_estime", "proximite_poi"]]
    )
    weights = np.array([0.25, 0.20, 0.35, 0.20])
    df["score_attractivite"] = np.round((features_scaled @ weights) * 100, 1)

    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df["cluster_id"] = kmeans.fit_predict(features_scaled)
    cluster_means = df.groupby("cluster_id")["score_attractivite"].mean().sort_values(ascending=False)
    mapping_clusters = {
        cluster_means.index[0]: "🥇 Priorité 1 : Grands Comptes & Haut Rendement",
        cluster_means.index[1]: "🥈 Priorité 2 : Forte Rotation & Proximité",
        cluster_means.index[2]: "🥉 Priorité 3 : Maillage & Développement"
    }
    df["segment_ml"] = df["cluster_id"].map(mapping_clusters)
    return df


df_communes, df_poi, initial_pdv = generate_initial_data()

if "df_pdv" not in st.session_state:
    st.session_state["df_pdv"] = compute_ml_scoring(initial_pdv)

if "rapports_terrain" not in st.session_state:
    st.session_state["rapports_terrain"] = pd.DataFrame([
        {
            "Horodatage": "2026-12-09 08:45",
            "Commercial": "Agent 1 (Zone Mont-Amba)",
            "Commune": "Lemba",
            "Point de Vente": "Alimentation Super Lemba #12",
            "Action": "Commande enregistrée",
            "Pâte Arachide (cartons)": 15,
            "Pili-Pili (cartons)": 10,
            "Confiture (cartons)": 5,
            "Miel (cartons)": 4,
            "Visibilité Rayon": "Bonne (Tête de gondole)",
            "Observations": "Forte demande étudiante autour de l'UNIKIN."
        }
    ])

# IMPORTANT : Toujours récupérer df_pdv en dehors du if !
df_pdv = st.session_state["df_pdv"]

# ==============================================================================
# 3. BARRE LATÉRALE (FILTRES OPÉRATIONNELS)
# ==============================================================================
st.sidebar.title("Mini-CRM Sales Radar")
st.sidebar.markdown("Outil de Ciblage & Délégation Commerciale (Kinshasa)")
st.sidebar.divider()

zones_sel = st.sidebar.multiselect(
    "Districts / Zones de Kinshasa",
    options=df_pdv["zone_administrative"].unique(),
    default=df_pdv["zone_administrative"].unique()
)

communes_dispo = df_pdv[df_pdv["zone_administrative"].isin(zones_sel)]["commune"].unique()
communes_sel = st.sidebar.multiselect(
    "Communes ciblées (24 communes)",
    options=sorted(communes_dispo),
    default=sorted(communes_dispo)
)

produits_sel = st.sidebar.multiselect(
    "Gamme ManiTech à pousser",
    options=df_pdv["produit_prioritaire"].unique(),
    default=df_pdv["produit_prioritaire"].unique()
)

statut_sel = st.sidebar.multiselect(
    "Statut des points de vente",
    options=df_pdv["statut"].unique(),
    default=df_pdv["statut"].unique()
)

score_min = st.sidebar.slider("Score d'attractivité minimum (0-100)", 0, 100, 30)

df_filtered = df_pdv[
    (df_pdv["zone_administrative"].isin(zones_sel)) &
    (df_pdv["commune"].isin(communes_sel)) &
    (df_pdv["produit_prioritaire"].isin(produits_sel)) &
    (df_pdv["statut"].isin(statut_sel)) &
    (df_pdv["score_attractivite"] >= score_min)
]

# ==============================================================================
# 4. EN-TÊTE & INDICATEURS CLÉS (KPI)
# ==============================================================================
st.title("🥜 DÉLÉGATION COMMERCIALE RDC — Plateforme d'Intelligence Commerciale (Kinshasa)")
st.markdown(
    "Pilotage quantitatif des équipes terrain, scoring Machine Learning, "
    "optimisation des tournées et remontée terrain en temps réel."
)

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "Points de Vente Ciblés",
    f"{len(df_filtered)} PDV",
    f"{len(df_filtered[df_filtered['statut'] != 'Client Actif'])} prospects"
)
col2.metric("Potentiel Mensuel Estimé", f"{df_filtered['volume_mensuel_estime'].sum():,} cartons", "Base sélectionnée")
col3.metric(
    "Score Moyen d'Attractivité",
    f"{df_filtered['score_attractivite'].mean():.1f} / 100" if len(df_filtered) > 0 else "0 / 100"
)
col4.metric("Visites Enregistrées Aujourd'hui", f"{len(st.session_state['rapports_terrain'])}", "Remontée terrain")

st.divider()

# ==============================================================================
# 5. ONGLETS MÉTIER (4 ONGLETS DONT LA SAISIE TERRAIN EN DIRECT)
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ 1. Cartographie & Lieux Influents",
    "🤖 2. Segmentation ML & Ciblage",
    "🚚 3. Optimisation des Tournées",
    "📱 4. Saisie Terrain en Direct (CRM)"
])

# ------------------------------------------------------------------------------
# ONGLET 1 : CARTOGRAPHIE INTERACTIVE
# ------------------------------------------------------------------------------
with tab1:
    st.subheader("Carte stratégique des points de vente et pôles d'influence à Kinshasa")
    st.caption(
        "Les marqueurs rouges indiquent les lieux influents (marchés grossistes, supermarchés, UNIKIN, hubs) "
        "autour desquels concentrer la force de vente."
    )

    if df_filtered.empty:
        st.warning("Aucun point de vente ne correspond aux filtres sélectionnés.")
    else:
        fig_map = px.scatter_map(
            df_filtered,
            lat="lat",
            lon="lon",
            color="segment_ml",
            size="volume_mensuel_estime",
            hover_name="nom_pdv",
            hover_data={
                "commune": True,
                "quartier": True,
                "produit_prioritaire": True,
                "score_attractivite": True,
                "dist_lieu_influent_km": True,
                "lat": False,
                "lon": False
            },
            color_discrete_map={
                "🥇 Priorité 1 : Grands Comptes & Haut Rendement": "#2ecc71",
                "🥈 Priorité 2 : Forte Rotation & Proximité": "#f39c12",
                "🥉 Priorité 3 : Maillage & Développement": "#3498db"
            },
            zoom=10.8,
            center={"lat": -4.365, "lon": 15.335},
            map_style="carto-positron",
            height=550
        )

        fig_map.add_trace(go.Scattermap(
            lat=df_poi["lat"],
            lon=df_poi["lon"],
            mode="markers+text",
            marker=dict(size=14, color="#D90429"),
            text=df_poi["nom"],
            textposition="top center",
            name="Lieux Influents (Pôles de trafic)"
        ))

        fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
        st.plotly_chart(fig_map, use_container_width=True)

# ------------------------------------------------------------------------------
# ONGLET 2 : ANALYSE QUANTITATIVE & MACHINE LEARNING
# ------------------------------------------------------------------------------
with tab2:
    st.subheader("Segmentation algorithmique (K-Means) & Recommandation par commune")
    c1, c2 = st.columns(2)

    with c1:
        top_communes = (
            df_filtered.groupby("commune", as_index=False)["volume_mensuel_estime"]
            .sum()
            .sort_values(by="volume_mensuel_estime", ascending=False)
            .head(12)
        )
        fig_bar = px.bar(
            top_communes,
            x="volume_mensuel_estime",
            y="commune",
            orientation="h",
            title="Top des Communes par Potentiel de Volume (Cartons/mois)",
            color="volume_mensuel_estime",
            color_continuous_scale="Viridis",
            template="plotly_white"
        )
        fig_bar.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        fig_sunburst = px.sunburst(
            df_filtered,
            path=["segment_ml", "produit_prioritaire"],
            values="volume_mensuel_estime",
            title="Allocation Produits Recommandée par Segment ML",
            template="plotly_white"
        )
        st.plotly_chart(fig_sunburst, use_container_width=True)

    # Tableau affiché en pleine largeur sous les deux graphiques
    st.markdown("### 📋 Liste prioritaire des cibles à affecter aux commerciaux")
    st.dataframe(
        df_filtered[[
            "id_pdv", "nom_pdv", "commune", "quartier", "type_pdv",
            "produit_prioritaire", "score_attractivite", "volume_mensuel_estime", "statut"
        ]].sort_values(by="score_attractivite", ascending=False),
        use_container_width=True
    )

# ------------------------------------------------------------------------------
# ONGLET 3 : OPTIMISATION DES TOURNÉES (RECHERCHE OPÉRATIONNELLE)
# ------------------------------------------------------------------------------
with tab3:
    st.subheader("Planificateur de tournée terrain optimale (Algorithme du plus proche voisin)")
    st.markdown(
        "Génère l'itinéraire optimal d'un commercial partant du Siège ManiTech (Av. Colonel Mondjiba) "
        "afin de minimiser le temps de trajet et les coûts de transport."
    )

    col_opt1, col_opt2 = st.columns([1, 2])
    with col_opt1:
        communes_uniques = sorted(df_pdv["commune"].unique())
        default_idx = communes_uniques.index("Lemba") if "Lemba" in communes_uniques else 0
        commune_tournee = st.selectbox("Choisir la commune de mission :", communes_uniques, index=default_idx)
        nb_visites = st.slider("Nombre de points de vente à visiter dans la journée :", 3, 12, 6)

        cibles = (
            df_pdv[df_pdv["commune"] == commune_tournee]
            .sort_values(by="score_attractivite", ascending=False)
            .head(nb_visites)
            .copy()
        )

        depart = pd.DataFrame([{
            "nom_pdv": "0. DÉPART : Siège ManiTech (Av. Colonel Mondjiba)",
            "quartier": "Kintambo / Ngaliema",
            "lat": -4.3275,
            "lon": 15.2760,
            "produit_prioritaire": "Chargement Stock",
            "volume_mensuel_estime": 0,
            "score_attractivite": 100
        }])

        non_visites = cibles.copy()
        itineraire = [depart.iloc[0].to_dict()]
        curr_lat, curr_lon = depart.iloc[0]["lat"], depart.iloc[0]["lon"]
        distance_totale_km = 0.0

        while len(non_visites) > 0:
            coords_curr = np.array([[curr_lat, curr_lon]])
            coords_rest = non_visites[["lat", "lon"]].values
            dists = cdist(coords_curr, coords_rest)[0] * 111.0
            idx_min = np.argmin(dists)
            distance_totale_km += dists[idx_min]

            prochain = non_visites.iloc[idx_min].to_dict()
            prochain["ordre_visite"] = len(itineraire)
            itineraire.append(prochain)

            curr_lat, curr_lon = prochain["lat"], prochain["lon"]
            non_visites = non_visites.drop(non_visites.index[idx_min])

        df_route = pd.DataFrame(itineraire).reset_index(drop=True)

        st.success(f"Distance estimée de la tournée : {distance_totale_km:.1f} km")
        st.info(f"Volume cumulé ciblé : {cibles['volume_mensuel_estime'].sum()} cartons")

        csv_export = df_route[
            ["nom_pdv", "quartier", "produit_prioritaire", "volume_mensuel_estime", "score_attractivite"]
        ].to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Télécharger la feuille de route (CSV)",
            data=csv_export,
            file_name=f"feuille_de_route_ManiTech_{commune_tournee}.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col_opt2:
        fig_route = go.Figure(go.Scattermap(
            lat=df_route["lat"],
            lon=df_route["lon"],
            mode="lines+markers+text",
            line=dict(width=3, color="#e74c3c"),
            marker=dict(size=12, color=["black"] + ["#2ecc71"] * (len(df_route) - 1)),
            text=["Départ" if i == 0 else f"Étape {i}: {row['nom_pdv']}" for i, row in df_route.iterrows()],
            textposition="top right",
            name="Itinéraire Optimisé"
        ))

        fig_route.update_layout(
            map_style="carto-positron",
            map=dict(
                center=dict(lat=float(df_route["lat"].mean()), lon=float(df_route["lon"].mean())),
                zoom=12
            ),
            margin={"r": 0, "t": 0, "l": 0, "b": 0},
            height=450
        )
        st.plotly_chart(fig_route, use_container_width=True)

        st.markdown("### 📝 Feuille de route ordonnée pour le commercial")
        st.table(df_route[["nom_pdv", "quartier", "produit_prioritaire", "volume_mensuel_estime", "score_attractivite"]])

# ------------------------------------------------------------------------------
# ONGLET 4 : FORMULAIRE DE SAISIE TERRAIN EN DIRECT (MOBILE / TABLETTE)
# ------------------------------------------------------------------------------
with tab4:
    st.subheader("📱 Remontée Terrain & Reporting Journalier Automatisé")
    st.markdown(
        "Formulaire conçu pour être utilisé sur smartphone par les commerciaux après chaque visite en point de vente. "
        "Chaque validation met automatiquement à jour la base de données et le reporting de la direction."
    )

    col_form, col_feed = st.columns([1.1, 1.4])

    with col_form:
        with st.form("form_visite_terrain", clear_on_submit=True):
            st.markdown("#### ✍️ Enregistrer une visite client / prospect")
            commercial_nom = st.selectbox(
                "Commercial / Équipe :",
                [
                    "Délégué Principal (Supervision)",
                    "Agent 1 (Zone Lukunga)",
                    "Agent 2 (Zone Mont-Amba)",
                    "Agent 3 (Zone Funa)",
                    "Agent 4 (Zone Tshangu)"
                ]
            )
            mode_pdv = st.radio(
                "Type de point de vente :",
                ["Point de vente existant dans la base", "Nouveau prospect découvert sur le terrain"],
                horizontal=True
            )
            communes_form = sorted(df_communes["commune"].unique())
            idx_lemba = communes_form.index("Lemba") if "Lemba" in communes_form else 0
            commune_visite = st.selectbox("Commune :", communes_form, index=idx_lemba)

            if mode_pdv == "Point de vente existant dans la base":
                pdv_commune_list = df_pdv[df_pdv["commune"] == commune_visite]["nom_pdv"].tolist()
                nom_pdv_saisi = st.selectbox("Sélectionner le point de vente :", pdv_commune_list)
                type_nouveau_pdv = None
                quartier_saisi = None
            else:
                nom_pdv_saisi = st.text_input(
                    "Nom de la boutique / Supermarché :",
                    placeholder="Ex: Alimentation Chez Mama Pauline"
                )
                quartier_saisi = st.text_input("Quartier / Avenue :", placeholder="Ex: Righini / Av. Kikwit")
                type_nouveau_pdv = st.selectbox(
                    "Catégorie :",
                    [
                        "Supermarché / Supérette",
                        "Grossiste Alimentaire",
                        "Alimentation Générale",
                        "Boutique de Quartier",
                        "Restaurant / Nganda"
                    ]
                )

            # Champs communs aux deux modes (sortis du else)
            resultat_visite = st.selectbox(
                "Résultat de la visite :",
                [
                    "Commande enregistrée",
                    "Réassortiment urgent (Rupture rayon)",
                    "Prospection positive (À relancer)",
                    "Refus / Objection prix"
                ]
            )
            st.markdown("Quantités commandées (en cartons) :")
            q1, q2 = st.columns(2)
            qty_arachide = q1.number_input("🥜 Pâte d'Arachide", min_value=0, max_value=500, value=0, step=1)
            qty_pilipili = q2.number_input("🌶️ Sauce Pili-Pili", min_value=0, max_value=500, value=0, step=1)
            qty_confiture = q1.number_input("🍓 Confiture", min_value=0, max_value=500, value=0, step=1)
            qty_miel = q2.number_input("🍯 Miel Naturel", min_value=0, max_value=500, value=0, step=1)

            visibilite_rayon = st.select_slider(
                "État de visibilité ManiTech en rayon :",
                options=["Absent", "Mal placé (Fond de rayon)", "Correct", "Bonne (Tête de gondole)"]
            )
            notes_terrain = st.text_area(
                "Observations terrain (concurrence, attentes client, prix) :",
                placeholder="Ex: Le gérant demande un format familial pour la pâte d'arachide..."
            )

            submitted = st.form_submit_button("✅ Valider et envoyer au siège ManiTech", use_container_width=True)

            if submitted:
                if mode_pdv == "Nouveau prospect découvert sur le terrain" and not nom_pdv_saisi.strip():
                    st.error("Veuillez saisir le nom du nouveau point de vente.")
                else:
                    total_cartons = qty_arachide + qty_pilipili + qty_confiture + qty_miel
                    horodatage = datetime.now().strftime("%Y-%m-%d %H:%M")

                    # 1. Ajout au journal de reporting en direct
                    nouveau_rapport = pd.DataFrame([{
                        "Horodatage": horodatage,
                        "Commercial": commercial_nom,
                        "Commune": commune_visite,
                        "Point de Vente": nom_pdv_saisi,
                        "Action": resultat_visite,
                        "Pâte Arachide (cartons)": qty_arachide,
                        "Pili-Pili (cartons)": qty_pilipili,
                        "Confiture (cartons)": qty_confiture,
                        "Miel (cartons)": qty_miel,
                        "Visibilité Rayon": visibilite_rayon,
                        "Observations": notes_terrain
                    }])
                    st.session_state["rapports_terrain"] = pd.concat(
                        [nouveau_rapport, st.session_state["rapports_terrain"]], ignore_index=True
                    )

                    # 2. Mise à jour dynamique de la base spatiale + Recalcul ML
                    if mode_pdv == "Nouveau prospect découvert sur le terrain":
                        info_com = df_communes[df_communes["commune"] == commune_visite].iloc[0]
                        lat_new = info_com["lat"] + np.random.normal(0, 0.004)
                        lon_new = info_com["lon"] + np.random.normal(0, 0.004)
                        dist_min_km = np.min(cdist(np.array([[lat_new, lon_new]]), df_poi[["lat", "lon"]].values)) * 111.0

                        dict_q = {
                            "Pâte d'Arachide": qty_arachide,
                            "Sauce Pili-Pili": qty_pilipili,
                            "Confiture": qty_confiture,
                            "Miel Naturel": qty_miel
                        }
                        prod_top = max(dict_q, key=dict_q.get) if total_cartons > 0 else "Pâte d'Arachide"

                        nouveau_pdv_row = pd.DataFrame([{
                            "id_pdv": f"KIN-{len(st.session_state['df_pdv']) + 1:03d}",
                            "nom_pdv": nom_pdv_saisi,
                            "commune": commune_visite,
                            "zone_administrative": info_com["zone"],
                            "quartier": quartier_saisi if quartier_saisi else "Centre",
                            "type_pdv": type_nouveau_pdv,
                            "lat": lat_new,
                            "lon": lon_new,
                            "pouvoir_achat_zone": info_com["pouvoir_achat"],
                            "densite_zone": info_com["densite"],
                            "dist_lieu_influent_km": round(dist_min_km, 2),
                            "volume_mensuel_estime": max(total_cartons * 2, 25),
                            "produit_prioritaire": prod_top,
                            "statut": "Client Actif" if total_cartons > 0 else "Prospect Chaud"
                        }])
                        updated_df = pd.concat([st.session_state["df_pdv"], nouveau_pdv_row], ignore_index=True)
                        st.session_state["df_pdv"] = compute_ml_scoring(updated_df)
                    else:
                        if total_cartons > 0:
                            idx_match = st.session_state["df_pdv"][
                                st.session_state["df_pdv"]["nom_pdv"] == nom_pdv_saisi
                            ].index
                            st.session_state["df_pdv"].loc[idx_match, "statut"] = "Client Actif"
                            st.session_state["df_pdv"].loc[idx_match, "volume_mensuel_estime"] = total_cartons
                            st.session_state["df_pdv"] = compute_ml_scoring(st.session_state["df_pdv"])

                    st.success(
                        f"Visite enregistrée pour {nom_pdv_saisi} ({total_cartons} cartons). "
                        "La carte et le modèle ML ont été mis à jour !"
                    )
                    st.rerun()

    # Colonne droite : Synthèse en direct (en dehors de with col_form !)
    with col_feed:
        st.markdown("#### 📊 Synthèse Instantanée de la Journée (Direction)")
        df_rep = st.session_state["rapports_terrain"]
        tot_arachide = df_rep["Pâte Arachide (cartons)"].sum()
        tot_pilipili = df_rep["Pili-Pili (cartons)"].sum()
        tot_confiture = df_rep["Confiture (cartons)"].sum()
        tot_miel = df_rep["Miel (cartons)"].sum()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🥜 Arachide", f"{tot_arachide} crt")
        m2.metric("🌶️ Pili-Pili", f"{tot_pilipili} crt")
        m3.metric("🍓 Confiture", f"{tot_confiture} crt")
        m4.metric("🍯 Miel", f"{tot_miel} crt")

        df_ventes_jour = pd.DataFrame({
            "Produit": ["Pâte d'Arachide", "Sauce Pili-Pili", "Confiture", "Miel Naturel"],
            "Cartons Commandés": [tot_arachide, tot_pilipili, tot_confiture, tot_miel]
        })
        fig_jour = px.bar(
            df_ventes_jour,
            x="Produit",
            y="Cartons Commandés",
            color="Produit",
            title="Volume des Commandes Enregistrées en Direct Aujourd'hui",
            template="plotly_white",
            height=260
        )
        fig_jour.update_layout(showlegend=False, margin={"t": 40, "b": 10})
        st.plotly_chart(fig_jour, use_container_width=True)

        st.markdown("#### 🕒 Fil d'actualité des visites terrain")
        st.dataframe(df_rep, use_container_width=True, height=230)

        csv_rapport_jour = df_rep.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📤 Exporter le Rapport Journalier Complet (CSV)",
            data=csv_rapport_jour,
            file_name=f"Rapport_Journalier_ManiTech_{datetime.now().strftime('%Y-%m-%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
