import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# ==========================================
# 1. CONFIGURATION DE LA PAGE
# ==========================================
st.set_page_config(
    page_title="BANKING RDC | PME & Géomarketing Command Center",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
        )

# Style personnalisé aux couleurs UBA (Rouge, Noir, Blanc)
st.markdown("""
    <style>
    .main {background-color: #f8f9fa;}
    .stMetric {background-color: #ffffff; padding: 15px; border-radius: 8px; border-left: 5px solid #D61A21; box-shadow: 0 2px 4px rgba(0,0,0,0.05);text-align: center}
    h1, h2, h3 {color: #1E1E1E;}
    .uba-badge {background-color: #D61A21; color: white; padding: 4px 10px; border-radius: 4px; font-weight: bold; font-size: 0.85em;text-align: center;}
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# 2. GÉNÉRATEUR DE DONNÉES KINSHASA (24 COMMUNES & QUARTIERS)
# ==========================================
@st.cache_data
def generate_kinshasa_pme_data(n_pme=450, seed=42):
    np.random.seed(seed)

    # Référentiel des 24 communes de Kinshasa avec coordonnées GPS réelles et quartiers d'affaires
    communes_data = [
        ("Gombe", "Centre-Ville / Socimat", -4.3033, 15.3014, "Hub Financier & Import"),
        ("Limete", "Industriel / 1ère Rue", -4.3547, 15.3372, "Zone Industrielle & Logistique"),
        ("Ngaliema", "Kintambo Magasin / Ma Campagne", -4.3422, 15.2631, "Résidentiel & Commerce"),
        ("Kintambo", "Wenze / Jamaïque", -4.3267, 15.2756, "Commerce Général"),
        ("Barumbu", "Bon Marché / Bitshaku-Tshaku", -4.3164, 15.3247, "Pièces Auto & Quincaillerie"),
        ("Kinshasa", "Marché Central / Somba Zikita", -4.3197, 15.3136, "Gros & Demi-Gros"),
        ("Lingwala", "24 Novembre / Huileries", -4.3275, 15.3042, "Services & Imprimerie"),
        ("Kasa-Vubu", "Gambela / Victoire", -4.3414, 15.3081, "Commerce & Distribution"),
        ("Kalamu", "Matonge / Yolo", -4.3489, 15.3169, "Services, Hôtellerie & Loisirs"),
        ("Bandalungwa", "Tshibangu / Moulaert", -4.3481, 15.2869, "PME Services & Restauration"),
        ("Lemba", "Super Lemba / Intendance", -4.3964, 15.3339, "Éducation, Santé & Commerce"),
        ("Matete", "Quartier Maziba / Marché", -4.3917, 15.3519, "Commerce de Proximité"),
        ("Ngaba", "Rond-Point Ngaba", -4.3961, 15.3214, "Agroalimentaire & Transport"),
        ("Makala", "Mabulu / Wenze", -4.3831, 15.3056, "Artisanat & Commerce"),
        ("Selembao", "Cité Verte / Madiata", -4.3761, 15.2864, "Construction & Dépôts"),
        ("Bumbu", "Assossa / Lubudi", -4.3683, 15.2989, "Commerce Local"),
        ("Masina", "Pascal / Quartier 1", -4.3856, 15.3917, "Grande Distribution & Dépôts"),
        ("Ndjili", "Quartier 7 / Sainte-Thérèse", -4.3958, 15.3742, "Commerce & Transport"),
        ("Kimbanseke", "Kingasani / Mokali", -4.4325, 15.4125, "Micro-entreprises & Négoce"),
        ("Nsele", "Kinkole / Bibwa", -4.3583, 15.5167, "Agro-industrie & Pêche"),
        ("Maluku", "Cité Maluku / Menkao", -4.0536, 15.5458, "Industrie & Agro-business"),
        ("Mont-Ngafula", "Mitendi / Mbudi", -4.4389, 15.2681, "BTP, Carrières & Écoles"),
        ("Kisenso", "Regideso / Amba", -4.4167, 15.3417, "Commerce de détail"),
        ("Ngiri-Ngiri", "Elengesa / Saïo", -4.3578, 15.3053, "Menuiserie & Quincaillerie")
    ]

    secteurs = ["Import/Export & Négoce", "Pharmacie & Santé", "BTP & Quincaillerie",
                "Transport & Logistique", "Écoles & Services", "Supermarché & Agro"]
    statuts = ["Client Actif UBA", "Prospect Chaud (Call Memo)", "Prospect Froid"]

    records = []
    for i in range(n_pme):
        # Pondération réaliste vers les zones à forte densité économique
        weights = [0.14, 0.12, 0.08, 0.05, 0.06, 0.07, 0.04, 0.06, 0.06, 0.04,
                   0.05, 0.04, 0.03, 0.02, 0.02, 0.02, 0.04, 0.03, 0.01, 0.01, 0.005, 0.02, 0.015, 0.02]
        weights = np.array(weights) / sum(weights)
        idx = np.random.choice(len(communes_data), p=weights)
        commune, quartier, base_lat, base_lon, profil_zone = communes_data[idx]

        # Dispersion géographique légère autour du quartier
        lat = base_lat + np.random.normal(0, 0.006)
        lon = base_lon + np.random.normal(0, 0.006)

        secteur = np.random.choice(secteurs)
        statut = np.random.choice(statuts, p=[0.45, 0.30, 0.25])

        # Variables financières mensuelles (en USD)
        ca_mensuel = np.round(np.random.lognormal(mean=9.8, sigma=0.85), -2)  # ~5k$ à 150k$
        ca_mensuel = np.clip(ca_mensuel, 3000, 250000)

        taux_bancarisation_flux = np.random.uniform(0.35, 0.95) if statut == "Client Actif UBA" else np.random.uniform(
            0.10, 0.50)
        depot_moyen = np.round(ca_mensuel * taux_bancarisation_flux * np.random.uniform(0.25, 0.55), -1)
        anciennete_mois = np.random.randint(6, 96)
        incidents_paiement = np.random.choice([0, 1, 2, 3], p=[0.72, 0.16, 0.08, 0.04])
        ratio_endettement = np.round(np.random.uniform(0.05, 0.65), 2)

        # Équipement digital UBA
        a_tpe = "Oui" if (statut == "Client Actif UBA" and np.random.rand() > 0.45) else "Non"
        a_uba_connect = "Oui" if (statut == "Client Actif UBA" and np.random.rand() > 0.40) else "Non"

        # Simulation de la variable cible historique pour entraîner le ML (Défaut / Risque élevé)
        risque_latent = (
                (incidents_paiement * 0.35) +
                (ratio_endettement * 0.45) -
                (np.log1p(anciennete_mois) * 0.05) -
                (taux_bancarisation_flux * 0.20)
        )
        defaut_historique = 1 if risque_latent > 0.38 else 0

        records.append({
            "ID_PME": f"KIN-PME-{1000 + i}",
            "Raison_Sociale": f"ETS {secteur.split()[0].upper()} {commune[:4].upper()}-{i + 1}",
            "Commune": commune,
            "Quartier_Axe": quartier,
            "Profil_Zone": profil_zone,
            "Latitude": lat,
            "Longitude": lon,
            "Secteur": secteur,
            "Statut": statut,
            "CA_Mensuel_USD": ca_mensuel,
            "Depot_Moyen_USD": depot_moyen,
            "Taux_Captation_Flux": np.round(taux_bancarisation_flux * 100, 1),
            "Anciennete_Mois": anciennete_mois,
            "Incidents_12M": incidents_paiement,
            "Ratio_Endettement": ratio_endettement,
            "TPE_POS": a_tpe,
            "UBA_Connect": a_uba_connect,
            "Defaut_Historique": defaut_historique
        })

    return pd.DataFrame(records)


# ==========================================
# 3. MODÈLE MACHINE LEARNING (SCORING CRÉDIT & APPÉTENCE)
# ==========================================
@st.cache_resource
def train_ml_models(df):
    features = ["CA_Mensuel_USD", "Depot_Moyen_USD", "Taux_Captation_Flux",
                "Anciennete_Mois", "Incidents_12M", "Ratio_Endettement"]
    X = df[features]
    y = df["Defaut_Historique"]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = RandomForestClassifier(n_estimators=150, max_depth=6, random_state=42)
    clf.fit(X_scaled, y)

    # Calcul de la probabilité de défaut et transformation en Score UBA (300 - 850)
    proba_defaut = clf.predict_proba(X_scaled)[:, 1]
    score_credit = np.round(850 - (proba_defaut * 550)).astype(int)

    # Calcul du potentiel Cross-Selling (TPE / Crédit BFR / Change)
    potentiel_revenu = (df["CA_Mensuel_USD"] * (1 - df["Taux_Captation_Flux"] / 100) * 0.018).round(0)

    return clf, scaler, features, proba_defaut, score_credit, potentiel_revenu


# Chargement et enrichissement des données
df_raw = generate_kinshasa_pme_data()
clf, scaler, feature_cols, proba_defaut, score_credit, potentiel_revenu = train_ml_models(df_raw)
df = df_raw.copy()
df["Proba_Defaut_%"] = np.round(proba_defaut * 100, 1)
df["Score_Credit_UBA"] = score_credit
df["Revenu_Additionnel_Estime_USD"] = potentiel_revenu
df["Categorie_Risque"] = pd.cut(
    df["Score_Credit_UBA"],
    bins=[0, 550, 700, 900],
    labels=["Risque Élevé (Surveillance/Recouvrement)", "Risque Modéré (Garanties Exigées)",
            "Faible Risque (Éligible Crédit Express)"]
            )

# ==========================================
# 4. BARRE LATÉRALE (FILTRES MÉTIER)
# ==========================================
st.sidebar.markdown("## 🏦 BANKING RDC | Pilotage PME")
st.sidebar.caption("Outil d'aide à la décision : Prospection, Crédit & Risques")

selected_communes = st.sidebar.multiselect(
    "📍 Filtrer par Commune (24 communes) :",
    options=sorted(df["Commune"].unique()),
    default=[]
)

selected_secteurs = st.sidebar.multiselect(
    "🏭 Secteur d'activité :",
    options=sorted(df["Secteur"].unique()),
    default=[]
)

selected_statuts = st.sidebar.multiselect(
    "🤝 Statut Relation Client :",
    options=df["Statut"].unique(),
    default=list(df["Statut"].unique())
)

min_ca = st.sidebar.slider("💰 CA Mensuel Minimum (USD) :", 3000, 100000, 3000, step=2000)

# Application des filtres
df_filtered = df[
    (df["Statut"].isin(selected_statuts)) &
    (df["CA_Mensuel_USD"] >= min_ca)
    ]
if selected_communes:
    df_filtered = df_filtered[df_filtered["Commune"].isin(selected_communes)]
if selected_secteurs:
    df_filtered = df_filtered[df_filtered["Secteur"].isin(selected_secteurs)]

# ==========================================
# 5. EN-TÊTE & KPIS STRATÉGIQUES
# ==========================================
st.markdown(
    """
    <div style="text-align: center;padding: 1rem; margin-bottom: 1.5rem;border-radius: 12px;">
        <h1 style="font-size: 2.5rem; font-weight: bold; color: black; margin-bottom: 2px;">
             BANKING Kinshasa — PME & Géomarketing Command Center
        </h1>
        <p>
            PROTOTYPE DÉMONSTRATEUR - CLIENTÈLE PME <br> Secteur : Banque & Microfinances
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
st.markdown(
    "Pilotage intelligent du portefeuille PME sur les 24 communes de Kinshasa : Ciblage spatial, Cross-Selling digital et Scoring ML.")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("PME Analysées (Cible)", f"{len(df_filtered)} entreprises",
              f"{len(df_filtered[df_filtered['Statut'] != 'Client Actif UBA'])} prospects")
with col2:
    st.metric("Encours Dépôts Moyens", f"${df_filtered['Depot_Moyen_USD'].sum():,.0f}", "Flux captés")
with col3:
    taux_tpe = (df_filtered[df_filtered["TPE_POS"] == "Oui"].shape[0] / max(1, len(df_filtered))) * 100
    st.metric("Taux Équipement TPE / Digital", f"{taux_tpe:.1f}%", "Potentiel Cross-Sell")
with col4:
    st.metric("Gain Net Mensuel Estimé (PNB)", f"+${df_filtered['Revenu_Additionnel_Estime_USD'].sum():,.0f}/mois",
              "Via captation flux")
st.divider()
#== == == == == == == == == == == == == == == == == == == == ==
#6. ONGLETS MÉTIER(GÉOMARKETING, BI, ML, SIMULATEUR)
#== == == == == == == == == == == == == == == == == == == == ==
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ 1. Géomarketing Kinshasa (24 Communes)",
    "📊 2. BI & Opportunités Cross-Selling",
    "🤖 3. Scoring ML & Prévention Risques",
    "🧮 4. Simulateur Express Dossier Crédit"
])
#--- TAB 1: GÉOMARKETING - --
with tab1:
    st.subheader("Cartographie du Potentiel Économique & Tournées Terrain")
    c_map, c_rank = st.columns([2, 1])
    with c_map:
        if df_filtered.empty:
            st.warning("Aucune PME à afficher sur la carte pour cette sélection.")
        else:
            fig_map = px.scatter_map(
                df_filtered,
                lat="Latitude",
                lon="Longitude",
                color="Statut",
                size="CA_Mensuel_USD",
                hover_name="Raison_Sociale",
                hover_data={
                    "Commune": True,
                    "Quartier_Axe": True,
                    "Secteur": True,
                    "CA_Mensuel_USD": ":$,.0f",
                    "Score_Credit_UBA": True,
                    "Latitude": False,
                    "Longitude": False
                },
                color_discrete_map={
                    "Client Actif UBA": "#D61A21",
                    "Prospect Chaud (Call Memo)": "#FFA500",
                    "Prospect Froid": "#2B5B84"
                },
                zoom=10.8,
                center={"lat": -4.355, "lon": 15.325},
                map_style="carto-positron",
                height=520
            )
            fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
            st.plotly_chart(fig_map, use_container_width=True)

    with c_rank:
        st.markdown("#### Top Communes à fort potentiel de collecte")
        commune_agg = (
            df_filtered.groupby("Commune")
            .agg(
                Nb_PME=("ID_PME", "count"),
                Potentiel_PNB=("Revenu_Additionnel_Estime_USD", "sum"),
                CA_Total=("CA_Mensuel_USD", "sum")
            )
            .sort_values("Potentiel_PNB", ascending=False)
            .head(10)
            .reset_index()
        )
        fig_bar_com = px.bar(
            commune_agg,
            x="Potentiel_PNB",
            y="Commune",
            orientation="h",
            text_auto="$.2s",
            color="Potentiel_PNB",
            color_continuous_scale=["#ffcccc", "#D61A21"],
            template="plotly_white"
        )
        fig_bar_com.update_layout(
            yaxis={'categoryorder': 'total ascending'},
            showlegend=False,
            height=480,
            margin=dict(l=0, r=0, t=10, b=0)
        )
        st.plotly_chart(fig_bar_com, use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 2 : BI & CROSS-SELLING
# ------------------------------------------------------------------------------
with tab2:
    st.subheader("Analyse Sectorielle & Ciblage Produits UBA (TPE, UBA Connect, Change)")
    b1, b2 = st.columns(2)

    with b1:
        sec_agg = df_filtered.groupby("Secteur")[["CA_Mensuel_USD", "Depot_Moyen_USD"]].mean().reset_index()
        fig_sec = px.bar(
            sec_agg,
            x="Secteur",
            y=["CA_Mensuel_USD", "Depot_Moyen_USD"],
            barmode="group",
            title="Écart CA Mensuel vs Dépôts Bancarisés (Marge de captation)",
            color_discrete_sequence=["#1E1E1E", "#D61A21"],
            template="plotly_white"
        )
        st.plotly_chart(fig_sec, use_container_width=True)

    with b2:
        fig_scatter = px.scatter(
            df_filtered,
            x="CA_Mensuel_USD",
            y="Taux_Captation_Flux",
            color="TPE_POS",
            size="Revenu_Additionnel_Estime_USD",
            hover_name="Raison_Sociale",
            title="Ciblage Vente Croisée : PME à fort CA mais faible bancarisation",
            color_discrete_map={"Oui": "#2E8B57", "Non": "#D61A21"},
            template="plotly_white"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    # Tableau affiché en pleine largeur sous les deux graphiques
    st.markdown("#### 📋 Liste d'actions prioritaires (Plan de Call Memos de la semaine)")
    top_targets = (
        df_filtered[df_filtered["TPE_POS"] == "Non"]
        .sort_values("Revenu_Additionnel_Estime_USD", ascending=False)[
            [
                "ID_PME", "Raison_Sociale", "Commune", "Quartier_Axe", "Secteur",
                "Statut", "CA_Mensuel_USD", "Score_Credit_UBA", "Revenu_Additionnel_Estime_USD"
            ]
        ]
        .head(10)
    )
    st.dataframe(top_targets, use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 3 : MACHINE LEARNING & RISQUES
# ------------------------------------------------------------------------------
with tab3:
    st.subheader("Modèle Prédictif Random Forest : Scoring Crédit & Early Warning System")
    m1, m2 = st.columns([1.2, 1])

    with m1:
        fig_hist = px.histogram(
            df_filtered,
            x="Score_Credit_UBA",
            color="Categorie_Risque",
            nbins=25,
            title="Distribution des Scores de Solvabilité PME (Échelle 300 - 850)",
            color_discrete_map={
                "Faible Risque (Éligible Crédit Express)": "#2E8B57",
                "Risque Modéré (Garanties Exigées)": "#FFA500",
                "Risque Élevé (Surveillance/Recouvrement)": "#D61A21"
            },
            template="plotly_white"
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with m2:
        importances = pd.DataFrame({
            "Critère Financier": feature_cols,
            "Poids dans la décision (%)": np.round(clf.feature_importances_ * 100, 1)
        }).sort_values("Poids dans la décision (%)", ascending=True)

        fig_imp = px.bar(
            importances,
            x="Poids dans la décision (%)",
            y="Critère Financier",
            orientation="h",
            title="Explicabilité du Modèle (Facteurs clés du risque)",
            color_discrete_sequence=["#1E1E1E"],
            template="plotly_white"
        )
        st.plotly_chart(fig_imp, use_container_width=True)

# ------------------------------------------------------------------------------
# TAB 4 : SIMULATEUR INTERACTIF EN ENTRETIEN
# ------------------------------------------------------------------------------
with tab4:
    st.subheader("Simulateur d'Instruction de Crédit PME (Test en direct)")
    st.markdown(
        "Entrez les paramètres financiers relevés lors d'une visite terrain à Kinshasa "
        "pour obtenir un pré-diagnostic Comité de Crédit :"
    )

    s1, s2, s3 = st.columns(3)
    with s1:
        sim_ca = st.number_input("Chiffre d'affaires mensuel observé (USD) :", 1000, 500000, 25000, step=1000)
        sim_depot = st.number_input("Solde créditeur moyen / Dépôts (USD) :", 0, 300000, 8500, step=500)
    with s2:
        sim_anc = st.slider("Ancienneté de l'activité (Mois) :", 3, 120, 36)
        sim_inc = st.selectbox("Incidents de paiement sur 12 mois :", [0, 1, 2, 3])
    with s3:
        sim_end = st.slider("Ratio d'endettement actuel (%) :", 0, 80, 20) / 100.0

    # Calcul et affichage des résultats en pleine largeur sous les 3 colonnes de saisie
    st.divider()
    sim_capt = np.clip((sim_depot / max(1, sim_ca)) * 100 * 2.2, 10, 100)
    input_df = pd.DataFrame([[sim_ca, sim_depot, sim_capt, sim_anc, sim_inc, sim_end]], columns=feature_cols)
    input_scaled = scaler.transform(input_df)
    sim_proba = clf.predict_proba(input_scaled)[0][1]
    sim_score = int(np.round(850 - (sim_proba * 550)))
    plafond_recommande = np.round(
        sim_ca * 0.45 if sim_score >= 700 else (sim_ca * 0.25 if sim_score >= 550 else 0), -2
    )

    res1, res2, res3 = st.columns(3)
    res1.metric("Score Crédit Prédit", f"{sim_score} / 850")
    res2.metric("Probabilité de Défaut (12M)", f"{sim_proba * 100:.1f}%")
    res3.metric("Ligne de Crédit / Découvert Conseillé", f"${plafond_recommande:,.0f}")

    if sim_score >= 700:
        st.success(
            "✅ Avis Favorable (Fast-Track) : Dossier solide. Recommandation : Ouverture ligne de crédit BFR "
            "+ déploiement UBA Connect & TPE."
        )
    elif sim_score >= 550:
        st.warning(
            "⚠️ Avis Réservé (Garanties Réelles Exigées) : Exiger domiciliation intégrale des recettes "
            "et hypothèque/nantissement avant passage en Comité."
        )
    else:
        st.error(
            "🛑 Risque Élevé (Rejet Crédit) : Orienter uniquement vers des produits de collecte "
            "(compte courant, TPE) sans engagement de crédit pendant 6 mois."
        )
