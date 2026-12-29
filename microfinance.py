import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
from scipy.spatial.distance import cdist
from datetime import datetime

# ==============================================================================
# 1. CONFIGURATION DE LA PAGE
# ==============================================================================
st.set_page_config(
    page_title="Kinshasa Microfinance - Credit Scoring & Pilotage Terrain",
    page_icon="🏦",
    layout="wide"
)

# ==============================================================================
# 2. DONNÉES SPATIALES & PORTEFEUILLE MICROFINANCE (24 COMMUNES DE KINSHASA)
# ==============================================================================
@st.cache_data
def generate_microfinance_data():
    # Les 24 communes de Kinshasa avec profil économique informel / PME
    communes_data = [
        {"commune": "Gombe", "lat": -4.3050, "lon": 15.3050, "zone": "Lukunga", "activite_eco": 95, "quartiers": ["Centre-Ville", "Gare Centrale", "Socimat"]},
        {"commune": "Ngaliema", "lat": -4.3550, "lon": 15.2550, "zone": "Lukunga", "activite_eco": 85, "quartiers": ["Ma Campagne", "Binza Pigeon", "Delvaux", "Kintambo Magasin"]},
        {"commune": "Kintambo", "lat": -4.3350, "lon": 15.2750, "zone": "Lukunga", "activite_eco": 78, "quartiers": ["Wenze", "Tshinkela", "Itimbiri"]},
        {"commune": "Barumbu", "lat": -4.3150, "lon": 15.3250, "zone": "Lukunga", "activite_eco": 75, "quartiers": ["Bon Marché", "Ndolo"]},
        {"commune": "Kinshasa", "lat": -4.3250, "lon": 15.3150, "zone": "Lukunga", "activite_eco": 92, "quartiers": ["Grand Marché (Zando)", "Madimba", "Boyoma"]},
        {"commune": "Lingwala", "lat": -4.3300, "lon": 15.3000, "zone": "Lukunga", "activite_eco": 74, "quartiers": ["Pakadjuma", "Singa Mopepe"]},
        {"commune": "Mont-Ngafula", "lat": -4.4300, "lon": 15.2700, "zone": "Lukunga", "activite_eco": 70, "quartiers": ["Triangle", "Maman Mobutu", "Cité Verte"]},
        {"commune": "Limete", "lat": -4.3650, "lon": 15.3450, "zone": "Mont-Amba", "activite_eco": 88, "quartiers": ["Industriel", "Kingabwa", "Mombele", "Funa"]},
        {"commune": "Lemba", "lat": -4.4050, "lon": 15.3250, "zone": "Mont-Amba", "activite_eco": 82, "quartiers": ["Super Lemba", "UNIKIN", "Righini", "Livulu"]},
        {"commune": "Matete", "lat": -4.3950, "lon": 15.3550, "zone": "Mont-Amba", "activite_eco": 86, "quartiers": ["Marché Matete", "Kinsaku", "Anunga"]},
        {"commune": "Kisenso", "lat": -4.4250, "lon": 15.3450, "zone": "Mont-Amba", "activite_eco": 60, "quartiers": ["Regideso", "Mujinga"]},
        {"commune": "Ngaba", "lat": -4.3900, "lon": 15.3150, "zone": "Mont-Amba", "activite_eco": 79, "quartiers": ["Rond-Point Ngaba", "Mpila"]},
        {"commune": "Kalamu", "lat": -4.3450, "lon": 15.3150, "zone": "Funa", "activite_eco": 87, "quartiers": ["Victoire", "Matonge", "Kauka", "Yolo"]},
        {"commune": "Kasa-Vubu", "lat": -4.3400, "lon": 15.3050, "zone": "Funa", "activite_eco": 85, "quartiers": ["Gambela", "Assossa"]},
        {"commune": "Ngiri-Ngiri", "lat": -4.3550, "lon": 15.3000, "zone": "Funa", "activite_eco": 76, "quartiers": ["24 Novembre", "Elengesa"]},
        {"commune": "Bandalungwa", "lat": -4.3480, "lon": 15.2800, "zone": "Funa", "activite_eco": 78, "quartiers": ["Makelele", "Tshibangu", "Bisengo"]},
        {"commune": "Bumbu", "lat": -4.3750, "lon": 15.2950, "zone": "Funa", "activite_eco": 68, "quartiers": ["Mbudi", "Kwango"]},
        {"commune": "Selembao", "lat": -4.3800, "lon": 15.2750, "zone": "Funa", "activite_eco": 66, "quartiers": ["UPN", "Badiadingi"]},
        {"commune": "Makala", "lat": -4.3750, "lon": 15.3080, "zone": "Funa", "activite_eco": 65, "quartiers": ["Mabulu", "Kabila"]},
        {"commune": "Ndjili", "lat": -4.4050, "lon": 15.3750, "zone": "Tshangu", "activite_eco": 84, "quartiers": ["Quartier 1", "Quartier 7", "Sainte-Thérèse"]},
        {"commune": "Masina", "lat": -4.3950, "lon": 15.4050, "zone": "Tshangu", "activite_eco": 85, "quartiers": ["Pascal", "Petro-Congo", "Marché Liberté"]},
        {"commune": "Kimbanseke", "lat": -4.4350, "lon": 15.4150, "zone": "Tshangu", "activite_eco": 64, "quartiers": ["Mokali", "Kingasani"]},
        {"commune": "Nsele", "lat": -4.3600, "lon": 15.5200, "zone": "Tshangu", "activite_eco": 62, "quartiers": ["Bibwa", "Kinkole"]},
        {"commune": "Maluku", "lat": -4.2500, "lon": 15.6500, "zone": "Tshangu", "activite_eco": 55, "quartiers": ["Centre Maluku", "Menkao"]}
    ]
    df_communes = pd.DataFrame(communes_data)

    # Bassins commerciaux majeurs (Pôles de micro-entrepreneurs à Kinshasa)
    poles_eco = [
        {"nom": "Grand Marché (Zando)", "lat": -4.3210, "lon": 15.3130},
        {"nom": "Marché de la Liberté", "lat": -4.3940, "lon": 15.3820},
        {"nom": "Marché Gambela", "lat": -4.3410, "lon": 15.3040},
        {"nom": "Marché de Matete", "lat": -4.3945, "lon": 15.3560},
        {"nom": "Rond-Point Victoire", "lat": -4.3435, "lon": 15.3145},
        {"nom": "Marché Pascal (Masina)", "lat": -4.3960, "lon": 15.4120},
        {"nom": "Rond-Point Ngaba", "lat": -4.3910, "lon": 15.3140},
        {"nom": "UPN Carrefour", "lat": -4.3820, "lon": 15.2680},
        {"nom": "Kintambo Magasin", "lat": -4.3310, "lon": 15.2740},
        {"nom": "Zone Industrielle Limete", "lat": -4.3630, "lon": 15.3420}
    ]
    df_poles = pd.DataFrame(poles_eco)

    np.random.seed(2026)
    n_clients = 360
    activites = [
        "Vendeuse Vivres / Marché", "Boutique / Alimentation", "Quincaillerie / Pièces",
        "Pharmacie / Dépôt Pharmaceutique", "Restaurant / Malewa / Terrasse",
        "Salon Coiffure / Couture", "Transport / Moto-Taxi / Cambiste", "Atelier / Menuiserie"
    ]
    produits_credit = ["Micro-Crédit Fonds de Roulement", "Crédit Groupe Solidaire (Likelemba Pro)", "Crédit Équipement PME", "Crédit Express Mobile Money"]
    agents = ["Agent 1 (Lukunga)", "Agent 2 (Mont-Amba)", "Agent 3 (Funa)", "Agent 4 (Tshangu)"]

    clients = []
    for i in range(1, n_clients + 1):
        com_row = df_communes.iloc[np.random.randint(0, len(df_communes))]
        quartier = np.random.choice(com_row["quartiers"])
        lat = com_row["lat"] + np.random.normal(0, 0.007)
        lon = com_row["lon"] + np.random.normal(0, 0.007)
        act = np.random.choice(activites)
        prod = np.random.choice(produits_credit, p=[0.45, 0.25, 0.15, 0.15])
        agent = [a for a in agents if com_row["zone"] in a][0]

        # Variables financières et comportementales
        anciennete_activite_mois = np.random.randint(6, 120)
        cycles_rembourses = np.random.randint(0, 8)
        montant_pret_usd = int(np.random.choice([250, 500, 1000, 1500, 2500, 4000, 6000, 10000], p=[0.15, 0.25, 0.20, 0.15, 0.10, 0.07, 0.05, 0.03]))
        revenu_net_mensuel_usd = int(montant_pret_usd * np.random.uniform(0.35, 1.1))
        epargne_garantie_usd = int(montant_pret_usd * np.random.uniform(0.10, 0.35))
        ratio_endettement = round((montant_pret_usd / 6) / max(revenu_net_mensuel_usd, 1), 2)
        jours_retard_max = int(np.random.choice([0, 0, 0, 2, 5, 12, 25, 45], p=[0.45, 0.15, 0.10, 0.10, 0.08, 0.05, 0.04, 0.03]))

        # Définition réaliste du défaut de paiement (PAR > 30 jours)
        score_risque_brut = (jours_retard_max * 2.2) + (ratio_endettement * 35) - (cycles_rembourses * 4) - (epargne_garantie_usd / max(montant_pret_usd, 1) * 30)
        defaut_reel = 1 if (score_risque_brut > 22 or jours_retard_max >= 30) else 0

        clients.append({
            "id_client": f"MFI-{i:04d}",
            "nom_client": f"Entrepreneur {quartier} #{i}",
            "commune": com_row["commune"],
            "zone": com_row["zone"],
            "quartier": quartier,
            "lat": lat,
            "lon": lon,
            "activite": act,
            "produit_credit": prod,
            "agent_credit": agent,
            "anciennete_activite_mois": anciennete_activite_mois,
            "cycles_rembourses": cycles_rembourses,
            "montant_pret_usd": montant_pret_usd,
            "revenu_net_mensuel_usd": revenu_net_mensuel_usd,
            "epargne_garantie_usd": epargne_garantie_usd,
            "ratio_endettement": ratio_endettement,
            "jours_retard": jours_retard_max,
            "defaut_historique": defaut_reel
        })

    return df_communes, df_poles, pd.DataFrame(clients)

def train_and_score_portfolio(df):
    df = df.copy()
    features = df[["anciennete_activite_mois", "cycles_rembourses", "montant_pret_usd", "revenu_net_mensuel_usd", "epargne_garantie_usd", "ratio_endettement", "jours_retard"]]
    target = df["defaut_historique"]

    # Modèle Random Forest pour la probabilité de défaut (PD)
    rf = RandomForestClassifier(n_estimators=120, random_state=42)
    rf.fit(features, target)

    proba_defaut = rf.predict_proba(features)[:, 1]
    df["proba_defaut_pct"] = np.round(proba_defaut * 100, 1)
    # Score de crédit sur 1000 (1000 = excellent payeur, 0 = très risqué)
    df["credit_score"] = np.round((1 - proba_defaut) * 1000).astype(int)

    df["statut_risque"] = pd.cut(
        df["credit_score"],
        bins=[-1, 450, 720, 1001],
        labels=["🔴 Risque Élevé (Recouvrement)", "🟠 Risque Modéré (Suivi Rapproché)", "🟢 Sain (Éligible Renouvellement +20%)"]
    )

    # Segmentation K-Means des clients (Valeur vs Risque)
    scaler = MinMaxScaler()
    X_clust = scaler.fit_transform(df[["montant_pret_usd", "credit_score", "epargne_garantie_usd"]])
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df["cluster"] = kmeans.fit_predict(X_clust)

    means = df.groupby("cluster")["montant_pret_usd"].mean().sort_values(ascending=False)
    map_seg = {
        means.index[0]: "💎 PME / Grossistes Fidèles (Haut Volume)",
    means.index[1]: "🏪 Commerçants Réguliers (Cœur de Portefeuille)",
    means.index[2]: "🌱 Micro-Entrepreneurs & Nouveaux Cycles"
    }
    df["segment_client"] = df["cluster"].map(map_seg)
    return df, rf
df_communes, df_poles, raw_clients = generate_microfinance_data()
if "df_mfi" not in st.session_state:
    scored_df, model_rf = train_and_score_portfolio(raw_clients)
    st.session_state["df_mfi"] = scored_df
    st.session_state["model_rf"] = model_rf
    if "journal_terrain_mfi" not in st.session_state:
        st.session_state["journal_terrain_mfi"] = pd.DataFrame([
        {
        "Horodatage": "2026-12-09 09:15",
        "Agent": "Agent 2 (Mont-Amba)",
        "Commune": "Matete",
        "Client": "Entrepreneur Marché Matete #14",
        "Opération": "Remboursement Échéance",
        "Montant ($)": 180,
        "Observations": "Paiement ponctuel via Mobile Money, souhaite augmenter son prochain cycle."
        }
        ])
df_mfi = st.session_state["df_mfi"]
model_rf = st.session_state["model_rf"]
#==============================================================================
#3. BARRE LATÉRALE (FILTRES OPÉRATIONNELS)
#==============================================================================
st.sidebar.title("🏦 Kinshasa Microfinance")
st.sidebar.markdown("Plateforme Risque, Crédit & Terrain")
st.sidebar.divider()
zones_sel = st.sidebar.multiselect("Districts de Kinshasa :", df_mfi["zone"].unique(), default=df_mfi["zone"].unique())
communes_dispo = sorted(df_mfi[df_mfi["zone"].isin(zones_sel)]["commune"].unique())
communes_sel = st.sidebar.multiselect("Communes (24 communes) :", communes_dispo, default=communes_dispo)
produits_sel = st.sidebar.multiselect("Produits de Crédit :", df_mfi["produit_credit"].unique(), default=df_mfi["produit_credit"].unique())
risque_sel = st.sidebar.multiselect("Niveau de Risque :", df_mfi["statut_risque"].unique(), default=df_mfi["statut_risque"].unique())
df_filtered = df_mfi[
(df_mfi["zone"].isin(zones_sel)) &
(df_mfi["commune"].isin(communes_sel)) &
(df_mfi["produit_credit"].isin(produits_sel)) &
(df_mfi["statut_risque"].isin(risque_sel))
]
#==============================================================================
#4. EN-TÊTE & INDICATEURS CLÉS BANCAIRES / MICROFINANCE (PAR30, ENCOURS)
#==============================================================================
st.title("🏦 Kinshasa Microfinance — Pilotage Crédit, Risque & Terrain")
st.markdown("Outil d'aide à la décision : Géomarketing des marchés, Credit Scoring (Machine Learning), Optimisation du Recouvrement et Collecte Mobile.")
encours_total = df_filtered["montant_pret_usd"].sum()
epargne_totale = df_filtered["epargne_garantie_usd"].sum()
#Calcul du PAR30 (Portefeuille à Risque > 30 jours de retard)
encours_par30 = df_filtered[df_filtered["jours_retard"] >= 30]["montant_pret_usd"].sum()
par30_pct = (encours_par30 / encours_total * 100) if encours_total > 0 else 0
score_moyen = df_filtered["credit_score"].mean() if len(df_filtered) > 0 else 0
k1, k2, k3, k4 = st.columns(4)
k1.metric("Encours de Crédit Actif", f"${encours_total:,.0f}", f"{len(df_filtered)} emprunteurs")
k2.metric("Épargne de Garantie Mobilisée", f"${epargne_totale:,.0f}", f"{(epargne_totale/max(encours_total,1)*100):.1f}% de couverture")
k3.metric("PAR > 30 jours (Risque)", f"{par30_pct:.2f}%", f"${encours_par30:,.0f} à recouvrer", delta_color="inverse")
k4.metric("Credit Score Moyen (ML)", f"{score_moyen:.0f} / 1000", "Seuil sain > 720")
st.divider()
#==============================================================================
#5. ONGLETS MÉTIER (LES 4 PILIERS DE LA MICROFINANCE MODERNE)
#==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
"🗺️ 1. Cartographie & Bassins Commerciaux",
"🧠 2. Simulateur Credit Scoring (ML)",
"🚚 3. Tournées de Recouvrement & Visites",
"📱 4. Collecte Terrain & Nouveaux Dossiers"
])
#------------------------------------------------------------------------------
#ONGLET 1 : GÉOMARKETING & RISQUE PAR COMMUNE
#------------------------------------------------------------------------------
with tab1:
    st.subheader("Répartition spatiale de l'encours et des zones de risque à Kinshasa")
    c1, c2 = st.columns([1.5, 1])
    with c1:
        fig_map = px.scatter_map(
        df_filtered,
        lat="lat",
        lon="lon",
        color="statut_risque",
        size="montant_pret_usd",
        hover_name="nom_client",
        hover_data={"commune": True, "activite": True, "montant_pret_usd": True, "credit_score": True, "jours_retard": True, "lat": False, "lon": False},
        color_discrete_map={
        "🟢 Sain (Éligible Renouvellement +20%)": "#2ecc71",
        "🟠 Risque Modéré (Suivi Rapproché)": "#f39c12",
        "🔴 Risque Élevé (Recouvrement)": "#e74c3c"
        },
        zoom=10.8,
        center={"lat": -4.365, "lon": 15.335},
        height=500
        )
        # Ajout des grands marchés de Kinshasa
        fig_map.add_trace(go.Scattermap(
            lat=df_poles["lat"],
            lon=df_poles["lon"],
            mode="markers+text",
            marker=dict(size=14, color="#0f172a"),
            text=df_poles["nom"],
            textposition="top center",
            name="Grands Marchés & Pôles"
        ))

        fig_map.update_layout(
            map_style="carto-positron",  # ou "open-street-map" (mais jamais mapbox_style)
            margin={"r": 0, "t": 0, "l": 0, "b": 0}
        )
        st.plotly_chart(fig_map, width="stretch")

    with c2:
        encours_com = df_filtered.groupby("commune", as_index=False)["montant_pret_usd"].sum().sort_values(by="montant_pret_usd", ascending=True).tail(12)
        fig_bar = px.bar(
        encours_com,
        x="montant_pret_usd",
        y="commune",
        orientation="h",
        title="Top 12 Communes par Encours de Crédit ($)",
        color="montant_pret_usd",
        color_continuous_scale="Blues"
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        st.info("💡 Stratégie d'expansion : Les marchés périphériques (Liberté, Pascal, Ngaba, Matete) offrent les meilleurs taux de renouvellement sur les crédits solidaires (Likelemba Pro).")
#------------------------------------------------------------------------------
#ONGLET 2 : SIMULATEUR D'OCTROI DE CRÉDIT EN DIRECT (MACHINE LEARNING)
#------------------------------------------------------------------------------
with tab2:
    st.subheader("🧠 Comité de Crédit Instantané : Évaluation d'un dossier par Machine Learning")
    st.markdown("Testez la solvabilité d'un commerçant de Kinshasa avant de décaisser les fonds.")
    col_sim1, col_sim2 = st.columns([1, 1.2])
    with col_sim1:
        with st.form("form_scoring_credit"):
            st.markdown("#### Paramètres financiers du demandeur")
            s_montant = st.number_input("Montant du crédit sollicité ($ USD) :", min_value=100, max_value=25000, value=1500, step=100)
            s_revenu = st.number_input("Bénéfice net mensuel estimé de l'activité ($ USD) :", min_value=50, max_value=20000, value=650, step=50)
            s_epargne = st.number_input("Épargne de garantie bloquée ($ USD) :", min_value=0, max_value=10000, value=300, step=50)
            s_anciennete = st.slider("Ancienneté du commerce (mois) :", 1, 120, 24)
            s_cycles = st.slider("Nombre de crédits déjà remboursés chez nous :", 0, 10, 2)
            s_retard = st.slider("Retard max constaté sur le cycle précédent (jours) :", 0, 60, 0)
            calc_btn = st.form_submit_button("🔍 Calculer le Score de Crédit & Décision", use_container_width=True)
    with col_sim2:
        ratio_calc = round((s_montant / 6) / max(s_revenu, 1), 2)
        input_df = pd.DataFrame([{
        "anciennete_activite_mois": s_anciennete,
        "cycles_rembourses": s_cycles,
        "montant_pret_usd": s_montant,
        "revenu_net_mensuel_usd": s_revenu,
        "epargne_garantie_usd": s_epargne,
        "ratio_endettement": ratio_calc,
        "jours_retard": s_retard
        }])
        proba_def = model_rf.predict_proba(input_df)[0][1]
        score_pred = int(round((1 - proba_def) * 1000))
        # Jauge visuelle du Credit Score
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score_pred,
            domain={'x': (0, 1), 'y': (0, 1)},
            title={'text': "Score de Solvabilité (0 - 1000)"},
            gauge={
                'axis': {'range': (0, 1000)},
                'bar': {'color': "#2c3e50"},
                'steps': [
                    {'range': (0, 450), 'color': "#e74c3c"},
                    {'range': (450, 720), 'color': "#f39c12"},
                    {'range': (720, 1000), 'color': "#2ecc71"}
                ]
            }
        ))

        fig_gauge.update_layout(height=300, margin={"t": 40, "b": 10})
        st.plotly_chart(fig_gauge, use_container_width=True)
        if score_pred >= 720:
            st.success(f"✅ AVIS FAVORABLE (Score : {score_pred}/1000) — Risque de défaut faible ({proba_def*100:.1f}%). Accord recommandé pour ${s_montant:,}.")
        elif score_pred >= 450:
            montant_ajuste = int(s_montant * 0.7)
            st.warning(f"⚠️ ACCORD CONDITIONNEL (Score : {score_pred}/1000) — Risque modéré ({proba_def*100:.1f}%). Recommandation : réduire le montant à ${montant_ajuste:,} ou exiger une caution solidaire.")
        else:
            st.error(f"❌ DOSSIER REJETÉ / AJOURNÉ (Score : {score_pred}/1000) — Risque de défaut élevé ({proba_def*100:.1f}%). Ratio d'endettement ({ratio_calc}) ou historique de retard trop risqué.")
#------------------------------------------------------------------------------
#ONGLET 3 : OPTIMISATION DES TOURNÉES DE RECOUVREMENT & PROSPECTION
#------------------------------------------------------------------------------
with tab3:
    st.subheader("🚚 Planificateur d'itinéraire optimal pour Agent de Crédit / Recouvrement")
    st.markdown("Optimise les visites quotidiennes dans une commune pour recouvrer les impayés prioritaires et renouveler les meilleurs clients en minimisant les frais de transport.")
    col_r1, col_r2 = st.columns([1, 2])
    with col_r1:
        com_mission = st.selectbox("Commune de mission :", sorted(df_mfi["commune"].unique()), index=sorted(df_mfi["commune"].unique()).index("Kalamu"))
        objectif_mission = st.radio("Priorité de la tournée :", ["Recouvrement (Clients en retard / risqués)", "Fidélisation (Renouvellement crédits sains)"])
        nb_etapes = st.slider("Nombre de clients à visiter :", 3, 10, 6)
        sub_df = df_mfi[df_mfi["commune"] == com_mission].copy()
        if "Recouvrement" in objectif_mission:
            cibles = sub_df.sort_values(by=["jours_retard", "proba_defaut_pct"], ascending=False).head(nb_etapes)
        else:
            cibles = sub_df.sort_values(by=["credit_score", "montant_pret_usd"], ascending=False).head(nb_etapes)
# Départ Agence Centrale (Gombe)
    agence = pd.DataFrame([{
    "nom_client": "0. DÉPART : Agence Centrale (Gombe)",
    "quartier": "Centre-Ville",
    "lat": -4.3080,
    "lon": 15.3060,
    "montant_pret_usd": 0,
    "credit_score": 1000,
    "jours_retard": 0
    }])
    non_visites = cibles.copy()
    route = [agence.iloc[0].to_dict()]
    c_lat, c_lon = agence.iloc[0]["lat"], agence.iloc[0]["lon"]
    dist_km = 0.0
    while len(non_visites) > 0:
        d = cdist(np.array([[c_lat, c_lon]]), non_visites[["lat", "lon"]].values)[0] * 111.0
        idx_m = np.argmin(d)
        dist_km += d[idx_m]
        nxt = non_visites.iloc[idx_m].to_dict()
        route.append(nxt)
        c_lat, c_lon = nxt["lat"], nxt["lon"]
        non_visites = non_visites.drop(non_visites.index[idx_m])
        df_route = pd.DataFrame(route)
        st.info(f"Distance totale estimée : {dist_km:.1f} km")
        st.success(f"Encours concerné par la tournée : ${cibles['montant_pret_usd'].sum():,}")
    with col_r2:
        if df_route.empty:
            st.warning("Aucun client à afficher sur cet itinéraire.")
        else:
            df_route = df_route.reset_index(drop=True)
            couleur_mission = "#e74c3c" if "Recouvrement" in objectif_mission else "#2ecc71"

            fig_r = go.Figure(go.Scattermap(
                lat=df_route["lat"],
                lon=df_route["lon"],
                mode="lines+markers+text",
                line=dict(width=3, color=couleur_mission),
                marker=dict(
                    size=12,
                    color=["black"] + [couleur_mission] * (len(df_route) - 1)
                ),
                text=["Agence" if idx == 0 else f"{idx}. {r['nom_client']}" for idx, r in df_route.iterrows()],
                textposition="top right"
            ))

            fig_r.update_layout(
                map_style="carto-positron",  # ou "open-street-map"
                map=dict(
                    center=dict(
                        lat=float(df_route["lat"].mean()),
                        lon=float(df_route["lon"].mean())
                    ),
                    zoom=12
                ),
                margin={"r": 0, "t": 0, "l": 0, "b": 0},
                height=420
            )

            st.plotly_chart(fig_r, use_container_width=True)
            st.table(df_route[["nom_client", "quartier", "montant_pret_usd", "jours_retard", "credit_score"]])
#------------------------------------------------------------------------------
#ONGLET 4 : SAISIE TERRAIN EN DIRECT (AGENTS DE CRÉDIT MOBILE)
#------------------------------------------------------------------------------
with tab4:
    st.subheader("📱 Application Mobile Agent de Crédit : Remontée Terrain en Temps Réel")
    col_t1, col_t2 = st.columns([1.1, 1.4])
    with col_t1:
        with st.form("form_terrain_mfi", clear_on_submit=True):
            st.markdown("#### ✍️ Enregistrer une opération terrain")
            ag_nom = st.selectbox("Agent de crédit :", ["Agent 1 (Lukunga)", "Agent 2 (Mont-Amba)", "Agent 3 (Funa)", "Agent 4 (Tshangu)"])
            com_op = st.selectbox("Commune :", sorted(df_communes["commune"].unique()), index=sorted(df_communes["commune"].unique()).index("Matete"))
            type_op = st.selectbox("Type d'opération :", ["Remboursement Échéance", "Nouvelle Demande de Crédit", "Visite de Recouvrement (Promesse de paiement)", "Dépôt Épargne"])
            client_nom = st.text_input("Nom du client / Commerçant :", placeholder="Ex: Mama Béatrice (Dépôt Vivres)")
            montant_op = st.number_input("Montant ($ USD) :", min_value=10, max_value=20000, value=250, step=10)
            obs_op = st.text_area("Observation terrain / Garanties :", placeholder="Ex: Stock bien fourni, activité régulière au marché...")
            sub_op = st.form_submit_button("✅ Synchroniser avec l'Agence", use_container_width=True)
            if sub_op and client_nom.strip():
                new_entry = pd.DataFrame([{
                "Horodatage": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Agent": ag_nom,
                "Commune": com_op,
                "Client": client_nom,
                "Opération": type_op,
                "Montant ($)": montant_op,
                "Observations": obs_op
                }])
                st.session_state["journal_terrain_mfi"] = pd.concat([new_entry, st.session_state["journal_terrain_mfi"]], ignore_index=True)
# Si nouvelle demande de crédit, ajout direct au portefeuille scoré
    if type_op == "Nouvelle Demande de Crédit":
        info_c = df_communes[df_communes["commune"] == com_op].iloc[0]
        new_cli = pd.DataFrame([{
                "id_client": f"MFI-{len(st.session_state['df_mfi'])+1:04d}",
                "nom_client": client_nom,
                "commune": com_op,
                "zone": info_c["zone"],
                "quartier": info_c["quartiers"][0],
                "lat": info_c["lat"] + np.random.normal(0, 0.003),
                "lon": info_c["lon"] + np.random.normal(0, 0.003),
                "activite": "Boutique / Alimentation",
                "produit_credit": "Micro-Crédit Fonds de Roulement",
                "agent_credit": ag_nom,
                "anciennete_activite_mois": 18,
                "cycles_rembourses": 0,
                "montant_pret_usd": montant_op,
                "revenu_net_mensuel_usd": int(montant_op * 0.5),
                "epargne_garantie_usd": int(montant_op * 0.2),
                "ratio_endettement": 0.33,
                "jours_retard": 0,
                "defaut_historique": 0
                }])
        updated_mfi, updated_rf = train_and_score_portfolio(pd.concat([st.session_state["df_mfi"], new_cli], ignore_index=True))
        st.session_state["df_mfi"] = updated_mfi
        st.session_state["model_rf"] = updated_rf
        st.success(f"Opération enregistrée pour {client_nom} (${montant_op}).")
        st.rerun()
    with col_t2:
        st.markdown("#### 📊 Journal en direct des opérations terrain")
        df_j = st.session_state["journal_terrain_mfi"]
        st.metric("Volume Total Collecté / Demandé Aujourd'hui", f"${df_j['Montant ($)'].sum():,}")
        st.dataframe(df_j, use_container_width=True, height=300)
        csv_j = df_j.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Exporter le Journal Terrain (CSV)", data=csv_j, file_name="Journal_Microfinance_Kinshasa.csv", mime="text/csv", use_container_width=True)
