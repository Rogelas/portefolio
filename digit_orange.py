import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from astropy.io.ascii import write
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from scipy.optimize import minimize

st.set_page_config(page_title="Télécoms RDC | Geo-Paid Media & Churn AI", layout="wide", page_icon="🟠")


# Chargement des données enrichies
@st.cache_data
def load_data():
    return pd.read_parquet("orange_kinshasa_geomarketing.parquet")


df = load_data()

# --- SIDEBAR : FILTRES MÉTIERS ---
st.sidebar.title("data télécom RDC - Pilotage")
st.sidebar.markdown("**Direction Communication & Digital**")

district_sel = st.sidebar.multiselect("Districts de Kinshasa", options=df["District"].unique(),
                                      default=df["District"].unique())
canal_sel = st.sidebar.multiselect("Canaux Paid Media", options=df["Canal_Acquisition"].unique(),
                                   default=df["Canal_Acquisition"].unique())
service_sel = st.sidebar.multiselect("Offre Internet", options=df["Service_Internet"].unique(),
                                     default=df["Service_Internet"].unique())

df_filt = df[(df["District"].isin(district_sel)) & (df["Canal_Acquisition"].isin(canal_sel)) & (
    df["Service_Internet"].isin(service_sel))]

# --- EN-TÊTE & KPIs ---
st.markdown("""<h1 style="text-align: center; font-size: 2.5rem; font-weight: bold; color: black; margin-bottom: 2px;">
                       📡 Geo-Paid Media, ROI & Churn Optimizer — Kinshasa
                    </h1>""", unsafe_allow_html=True)
st.markdown("""
    <div style="text-align: center; color:gray;">
       Croisement des Campagnes Publicitaires Digitales, de la donnée Client CRM et de la Qualité Réseau des 24 communes<br>
       Secteur : Télécommunication
    </div>
""", unsafe_allow_html=True)
st.divider()
k1, k2, k3, k4, k5 = st.columns(5)
budget_total = df_filt["CPA_USD"].sum()
revenu_ltv = df_filt["LTV_Estimee_USD"].sum()
roas_global = revenu_ltv / budget_total if budget_total > 0 else 0
taux_churn = df_filt["Churn_Num"].mean() * 100
arpu_moyen = df_filt["Frais_Mensuels"].mean()

k1.metric("Investissement Paid Media", f"{budget_total:,.0f} $")
k2.metric("CPA Moyen", f"{df_filt['CPA_USD'].mean():.2f} $")
k3.metric("ARPU Mensuel Moyen", f"{arpu_moyen:.2f} $")
k4.metric("ROAS Global (LTV/Spend)", f"{roas_global:.1f}x")
k5.metric("Taux de Churn", f"{taux_churn:.1f} %", delta_color="inverse")
st.divider()

# --- ONGLETS DE L'APPLICATION ---
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ 1. Géomarketing (24 Communes)",
    "🤖 2. IA Prédictive (Scoring Churn & LTV)",
    "💰 3. Optimiseur de Budget Pub (SciPy)",
    "🔄 4. Réconciliation Online-to-Offline"
])

# ==========================================
# TAB 1 : GÉOMARKETING & QUALITÉ RÉSEAU
# ==========================================
with tab1:
    geo_agg = df_filt.groupby(["Commune", "District", "lat", "lon", "Reseau_QoS"]).agg(
        Clients=("ID_Client", "count"),
        Spend_USD=("CPA_USD", "sum"),
        CPA_Moyen=("CPA_USD", "mean"),
        ARPU_Moyen=("Frais_Mensuels", "mean"),
        LTV_Moyenne=("LTV_Estimee_USD", "mean"),
        Taux_Churn=("Churn_Num", "mean")
    ).reset_index()

    geo_agg["ROAS"] = (geo_agg["LTV_Moyenne"] / geo_agg["CPA_Moyen"]).round(2)
    geo_agg["Taux_Churn_Pct"] = (geo_agg["Taux_Churn"] * 100).round(1)

    # Détection des zones de gaspillage publicitaire
    geo_agg["Diagnostic_Media"] = np.where(
        (geo_agg["Reseau_QoS"] < 65) & (geo_agg["Taux_Churn_Pct"] > 25),
        "🚨 Stop Pub (Réseau faible = Fort Churn)",
        np.where(geo_agg["ROAS"] >= 120, "🌟 Scaler Budget (Haute Rentabilité)", "✅ Maintenir")
    )

    c_map, c_mat = st.columns([1.3, 1])
    with c_map:
        st.subheader("Carte de Rentabilité Publicitaire (ROAS par Commune)")
        fig_map = px.scatter_mapbox(
            geo_agg, lat="lat", lon="lon", size="Spend_USD", color="ROAS",
            hover_name="Commune",
            hover_data={"District": True, "Clients": True, "CPA_Moyen": ":.2f", "Taux_Churn_Pct": True,
                        "Reseau_QoS": True, "lat": False, "lon": False},
            color_continuous_scale=px.colors.diverging.RdYlGn,
            zoom=10.3, height=480
        )
        fig_map.update_layout(mapbox_style="carto-positron",template="plotly_white", margin={"r": 0, "t": 0, "l": 0, "b": 0})
        st.plotly_chart(fig_map, use_container_width=True)

    with c_mat:
        st.subheader("Matrice : Qualité Réseau vs Churn Client")
        fig_sc = px.scatter(
            geo_agg, x="Reseau_QoS", y="Taux_Churn_Pct", size="Spend_USD", color="Diagnostic_Media",
            text="Commune", height=480,
            labels={"Reseau_QoS": "Score Qualité Réseau Orange (/100)", "Taux_Churn_Pct": "Taux de Désabonnement (%)"}
        )
        fig_sc.add_vline(x=65, line_dash="dash", line_color="red", annotation_text="Seuil QoS Minimum")
        st.plotly_chart(fig_sc, use_container_width=True)
    st.divider()
    st.subheader("📋 Plan d'Action Média par Commune")
    st.dataframe(geo_agg[["Commune", "District", "Diagnostic_Media", "Clients", "Spend_USD", "CPA_Moyen", "ARPU_Moyen",
                          "ROAS", "Taux_Churn_Pct", "Reseau_QoS"]].sort_values(by="ROAS", ascending=False),
                 use_container_width=True)

# ==========================================
# TAB 2 : MACHINE LEARNING (PRÉDICTION CHURN)
# ==========================================
with tab2:
    st.subheader("🤖 Modèle Prédictif de Rétention (Random Forest)")
    st.markdown(
        "Permet au Responsable Digital Marketing d'identifier **quels segments acquis en publicité risquent de résilier** afin d'ajuster le ciblage Meta/Google.")

    # Préparation rapide du modèle ML sur vos colonnes réelles + Commune
    features = ["Anciennete_Mois", "Frais_Mensuels", "Reseau_QoS", "CPA_USD", "Type_Contrat", "Service_Internet",
                "Canal_Acquisition", "Commune"]
    df_ml = df[features + ["Churn_Num"]].dropna().copy()

    encoders = {}
    for col in ["Type_Contrat", "Service_Internet", "Canal_Acquisition", "Commune"]:
        le = LabelEncoder()
        df_ml[col] = le.fit_transform(df_ml[col])
        encoders[col] = le

    X = df_ml[features]
    y = df_ml["Churn_Num"]

    rf = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
    rf.fit(X, y)

    col_imp, col_sim = st.columns([1, 1])
    with col_imp:
        st.markdown("**Facteurs clés expliquant le désabonnement :**")
        imp_df = pd.DataFrame({"Variable": features, "Importance": rf.feature_importances_}).sort_values("Importance",
                                                                                                         ascending=True)
        fig_imp = px.bar(imp_df, x="Importance", y="Variable", orientation="h", color="Importance",
                         color_continuous_scale="Oranges")
        st.plotly_chart(fig_imp, use_container_width=True)

    with col_sim:
        st.markdown("**Simulateur de Risque d'un Nouveau Prospect Acquis :**")
        s_commune = st.selectbox("Commune ciblée", options=encoders["Commune"].classes_)
        s_canal = st.selectbox("Canal Publicitaire", options=encoders["Canal_Acquisition"].classes_)
        s_service = st.selectbox("Offre vendue", options=encoders["Service_Internet"].classes_)
        s_contrat = st.selectbox("Engagement", options=encoders["Type_Contrat"].classes_)
        s_frais = st.slider("Frais Mensuels ($)", 10.0, 120.0, 45.0)

        qos_val = df[df["Commune"] == s_commune]["Reseau_QoS"].iloc[0]
        cpa_val = df[df["Canal_Acquisition"] == s_canal]["CPA_USD"].mean()

        input_data = pd.DataFrame([[
            1, s_frais, qos_val, cpa_val,
            encoders["Type_Contrat"].transform([s_contrat])[0],
            encoders["Service_Internet"].transform([s_service])[0],
            encoders["Canal_Acquisition"].transform([s_canal])[0],
            encoders["Commune"].transform([s_commune])[0]
        ]], columns=features)

        proba_churn = rf.predict_proba(input_data)[0][1] * 100
        st.metric("Probabilité de Churn à 3 mois", f"{proba_churn:.1f} %")
        if proba_churn > 40:
            st.error("⚠️ Risque élevé : Éviter l'acquisition payante sur ce segment sans offre d'engagement annuel.")
        else:
            st.success("✅ Segment sain : Rentabilité LTV sécurisée pour investissement Paid Media.")

# ==========================================
# TAB 3 : OPTIMISATION BUDGÉTAIRE (SCIPY)
# ==========================================
with tab3:
    st.subheader("💰 Allocation Optimale du Budget Paid Media (Recherche Opérationnelle)")
    budget_cible = st.slider("Définir le budget publicitaire mensuel à répartir ($)", 5000, 50000, 20000, step=1000)

    canal_stats = df.groupby("Canal_Acquisition").agg(
        CPA=("CPA_USD", "mean"),
        LTV=("LTV_Estimee_USD", "mean"),
        Part_Actuelle=("CPA_USD", "sum")
    ).reset_index()
    canal_stats["Part_Actuelle"] /= canal_stats["Part_Actuelle"].sum()
    canal_stats["Rendement_Margin"] = canal_stats["LTV"] / canal_stats["CPA"]


    # Fonction objectif : maximiser la LTV avec rendements décroissants (racine carrée du budget)
    def objective(budgets):
        acquisitions = budgets / canal_stats["CPA"].values
        # Effet de saturation publicitaire modélisé par puissance 0.85
        ltv_generee = np.sum((acquisitions ** 0.85) * canal_stats["LTV"].values)
        return -ltv_generee


    constraints = ({'type': 'eq', 'fun': lambda b: np.sum(b) - budget_cible})
    bounds = [(budget_cible * 0.05, budget_cible * 0.55) for _ in range(len(canal_stats))]
    init_guess = np.array([budget_cible / len(canal_stats)] * len(canal_stats))

    res = minimize(objective, init_guess, method='SLSQP', bounds=bounds, constraints=constraints)
    canal_stats["Budget_Actuel_Simule"] = (canal_stats["Part_Actuelle"] * budget_cible).round(0)
    canal_stats["Budget_Opti_IA"] = res.x.round(0)
    canal_stats["Gain_Diff"] = canal_stats["Budget_Opti_IA"] - canal_stats["Budget_Actuel_Simule"]

    fig_opt = go.Figure(data=[
        go.Bar(name='Répartition Historique ($)', x=canal_stats["Canal_Acquisition"],
               y=canal_stats["Budget_Actuel_Simule"], marker_color='gray'),
        go.Bar(name='Allocation Optimisée IA ($)', x=canal_stats["Canal_Acquisition"], y=canal_stats["Budget_Opti_IA"],
               marker_color='#FF7900')
    ])
    fig_opt.update_layout(barmode='group',template="plotly_white", title="Réallocation Budgétaire Recommandée par Canal")
    st.plotly_chart(fig_opt, use_container_width=True)

st.dataframe(canal_stats[["Canal_Acquisition", "CPA", "LTV", "Budget_Actuel_Simule", "Budget_Opti_IA", "Gain_Diff"]],
             use_container_width=True)
#== == == == == == == == == == == == == == == == == == == == ==
#TAB 4: ONLINE - TO - OFFLINE(SANKEY)
#== == == == == == == == == == == == == == == == == == == == ==
with tab4:
    st.subheader("🔄 Parcours d'Acquisition Online-to-Offline (O2O)")
    st.markdown("Visualisation du lien entre les campagnes digitales et la conversion finale en agence ou sur le terrain.")
    sankey_df = df_filt.groupby(["Canal_Acquisition", "Parcours_O2O", "Desabonnement"]).size().reset_index(name="Count")
    all_nodes = list(
        pd.concat([sankey_df["Canal_Acquisition"], sankey_df["Parcours_O2O"], sankey_df["Desabonnement"]]).unique())
    node_map = {name: i for i, name in enumerate(all_nodes)}
    sources = list(sankey_df["Canal_Acquisition"].map(node_map)) + list(sankey_df["Parcours_O2O"].map(node_map))
    targets = list(sankey_df["Parcours_O2O"].map(node_map)) + list(sankey_df["Desabonnement"].map(node_map))
    values = list(sankey_df["Count"]) + list(sankey_df["Count"])
    fig_sankey = go.Figure(data=[go.Sankey(
        node=dict(pad=15, thickness=20, label=all_nodes, color="#FF7900"),
        link=dict(source=sources, target=targets, value=values)
    )])
    fig_sankey.update_layout(title_text="Tunnel : Canal Digital ➔ Point de Conversion Kinshasa ➔ Rétention",template="plotly_white", font_size=12,
                             height=450)
    st.plotly_chart(fig_sankey, use_container_width=True)
