import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

# ==============================================================================
# 1. CONFIGURATION DE LA PAGE
# ==============================================================================
st.set_page_config(
    page_title=" Télécoms RDC - B2B PME & SOHO Command Center",
    page_icon="",
    layout="wide"
)

# Style personnalisé aux couleurs d'Orange
st.markdown("""
    <style>
    .stMetric {
        background-color: #f8f9fa;
        border-left: 5px solid #FF7900;
        padding: 10px;
        border-radius: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# ==============================================================================
# 2. GÉNÉRATION DES DONNÉES B2B PME & SOHO (KINSHASA & PROVINCES)
# ==============================================================================
@st.cache_data
def load_orange_b2b_data():
    np.random.seed(101)
    n_clients = 350

    communes_b2b = [
        {"commune": "Gombe", "lat": -4.3050, "lon": 15.3050, "densite_eco": 95},
        {"commune": "Limete (Zone Ind.)", "lat": -4.3650, "lon": 15.3450, "densite_eco": 88},
        {"commune": "Ngaliema", "lat": -4.3550, "lon": 15.2550, "densite_eco": 82},
        {"commune": "Kalamu (Victoire)", "lat": -4.3450, "lon": 15.3150, "densite_eco": 78},
        {"commune": "Lemba", "lat": -4.4050, "lon": 15.3250, "densite_eco": 70},
        {"commune": "Matete", "lat": -4.3950, "lon": 15.3550, "densite_eco": 68},
        {"commune": "Ndjili / Masina", "lat": -4.4000, "lon": 15.3900, "densite_eco": 65},
        {"commune": "Kintambo", "lat": -4.3350, "lon": 15.2750, "densite_eco": 74},
        {"commune": "Bandalungwa", "lat": -4.3480, "lon": 15.2800, "densite_eco": 72},
        {"commune": "Mont-Ngafula", "lat": -4.4300, "lon": 15.2700, "densite_eco": 60}
    ]
    df_zones = pd.DataFrame(communes_b2b)

    segments = ["SOHO (Indépendant / Cabinet / Boutique)", "Petite Entreprise (5-20 emp.)", "Moyenne Entreprise (20-100 emp.)"]
    secteurs = ["Commerce & Distribution", "Services & Conseil", "Santé & Pharmacies", "Hôtellerie & Restauration", "Éducation & Écoles", "BTP & Logistique", "ONG & Associations"]
    offres = ["Fibre Pro / Flybox B2B", "Flotte Mobile Pro", "Orange Money Entreprise (Marchand)", "Pack Convergent (Fibre + Flotte + Cloud)"]
    commerciaux = ["Jean-Marc K. (Team Gombe)", "Sarah M. (Team Limete/Est)", "Patrick L. (Team Ouest)", "Grace N. (Team Centre)", "David T. (Chasseur SOHO)"]
    statuts_projet = ["Déployé & Actif", "Installation Fibre en cours", "Attente Validation Technique", "Nouveau Prospect (Devis)"]

    data = []
    for i in range(1, n_clients + 1):
        zone = df_zones.iloc[np.random.randint(0, len(df_zones))]
        seg = np.random.choice(segments, p=[0.45, 0.35, 0.20])
        sect = np.random.choice(secteurs)
        offre = np.random.choice(offres, p=[0.30, 0.30, 0.20, 0.20])
        comm = np.random.choice(commerciaux)
        statut_p = np.random.choice(statuts_projet, p=[0.65, 0.12, 0.08, 0.15])

        # Revenu Mensuel Moyen (ARPU en USD) selon segment et offre
        base_arpu = {"SOHO (Indépendant / Cabinet / Boutique)": 65, "Petite Entreprise (5-20 emp.)": 220, "Moyenne Entreprise (20-100 emp.)": 650}[seg]
        mult_offre = {"Fibre Pro / Flybox B2B": 1.1, "Flotte Mobile Pro": 1.0, "Orange Money Entreprise (Marchand)": 0.8, "Pack Convergent (Fibre + Flotte + Cloud)": 1.5}[offre]
        arpu = round(base_arpu * mult_offre * np.random.uniform(0.8, 1.4), 2)

        # Indicateurs comportementaux pour le modèle de Churn (Fidélisation)
        anciennete_mois = np.random.randint(1, 48)
        tickets_incidents = np.random.poisson(1.2)
        baisse_trafic_pct = np.random.uniform(-10, 45)  # % de baisse de consommation data/voix
        delai_installation_jours = np.random.randint(2, 25) if statut_p != "Nouveau Prospect (Devis)" else 0

        # Simulation réaliste du risque de résiliation (Churn)
        score_risque_brut = (tickets_incidents * 12) + (baisse_trafic_pct * 0.9) - (anciennete_mois * 0.4) + (delai_installation_jours * 0.6)
        churn_reel = 1 if score_risque_brut > 35 else 0

        data.append({
            "id_client": f"ORG-B2B-{i:04d}",
            "entreprise": f"{sect.split()[0]} {zone['commune'][:5]} #{i}",
            "commune": zone["commune"],
            "lat": zone["lat"] + np.random.normal(0, 0.006),
            "lon": zone["lon"] + np.random.normal(0, 0.006),
            "segment": seg,
            "secteur": sect,
            "offre_principale": offre,
            "commercial": comm,
            "statut_deploiement": statut_p,
            "arpu_usd": arpu,
            "anciennete_mois": anciennete_mois,
            "tickets_incidents": tickets_incidents,
            "baisse_trafic_pct": round(baisse_trafic_pct, 1),
            "delai_installation_jours": delai_installation_jours,
            "churn_historique": churn_reel
        })

    df = pd.DataFrame(data)

    # ==========================================================================
    # MODÈLE MACHINE LEARNING : PRÉDICTION DU RISQUE DE CHURN (FIDÉLISATION)
    # ==========================================================================
    features = df[["arpu_usd", "anciennete_mois", "tickets_incidents", "baisse_trafic_pct", "delai_installation_jours"]]
    target = df["churn_historique"]

    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(features, target)

    # Probabilité de résiliation (%) pour chaque client actif
    df["proba_churn_pct"] = np.round(rf_model.predict_proba(features)[:, 1] * 100, 1)
    df["niveau_alerte_churn"] = pd.cut(
        df["proba_churn_pct"],
        bins=[-1, 30, 65, 100],
        labels=["🟢 Sain (Fidèle)", "🟠 À Surveiller", "🔴 Risque Élevé (Action Urgente)"]
    )

    # Potentiel d'Upsell (Vente additionnelle si pas encore en Pack Convergent)
    df["opportunite_upsell"] = np.where(
        (df["offre_principale"] != "Pack Convergent (Fibre + Flotte + Cloud)") & (df["proba_churn_pct"] < 40),
        "Oui — Migrer vers Pack Convergent",
        "Non — Priorité Rétention / Déploiement"
    )

    return df

df_b2b = load_orange_b2b_data()

# ==============================================================================
# 3. BARRE LATÉRALE (FILTRES DÉPARTEMENT PME & SOHO)
# ==============================================================================
st.sidebar.title(" TELECOMS RDC — B2B")
st.sidebar.markdown("**Département PME & SOHO**")
st.sidebar.divider()

seg_sel = st.sidebar.multiselect("Segments B2B :", df_b2b["segment"].unique(), default=df_b2b["segment"].unique())
offre_sel = st.sidebar.multiselect("Offres Télécoms / ICT :", df_b2b["offre_principale"].unique(), default=df_b2b["offre_principale"].unique())
comm_sel = st.sidebar.multiselect("Commerciaux B2B :", df_b2b["commercial"].unique(), default=df_b2b["commercial"].unique())

df_filtered = df_b2b[
    (df_b2b["segment"].isin(seg_sel)) &
    (df_b2b["offre_principale"].isin(offre_sel)) &
    (df_b2b["commercial"].isin(comm_sel))
]

# ==============================================================================
# 4. EN-TÊTE & KPI STRATÉGIQUES (DIRECTION B2B)
# ==============================================================================
st.title(" Télécoms RDC — Pilotage Stratégique PME & SOHO")
st.markdown("*Tableau de bord de direction : Conquête commerciale, Animation des ventes, Performance ARPU & Prévention du Churn (ML).*")

actifs = df_filtered[df_filtered["statut_deploiement"] != "Nouveau Prospect (Devis)"]
prospects = df_filtered[df_filtered["statut_deploiement"] == "Nouveau Prospect (Devis)"]
revenu_mensuel = actifs["arpu_usd"].sum()
arpu_moyen = actifs["arpu_usd"].mean() if len(actifs) > 0 else 0
clients_risque = len(actifs[actifs["proba_churn_pct"] >= 65])

k1, k2, k3, k4 = st.columns(4)
k1.metric("Revenu Mensuel Parc (MRR)", f"${revenu_mensuel:,.0f}", f"ARPU Moyen : ${arpu_moyen:.1f}")
k2.metric("Parc Clients Actifs PME/SOHO", f"{len(actifs)} entreprises", f"+{len(prospects)} prospects en pipeline")
k3.metric("Alertes Résiliation (Churn ML)", f"{clients_risque} clients", "Action rétention requise", delta_color="inverse")
k4.metric("Opportunités d'Upsell", f"{len(actifs[actifs['opportunite_upsell'].str.startswith('Oui')])}", "Potentiel Pack Convergent")

st.divider()

# ==============================================================================
# 5. LES 4 AXES DU POSTE DE CHEF DE DÉPARTEMENT PME & SOHO
# ==============================================================================
axe1, axe2, axe3, axe4 = st.tabs([
    "🌍 Axe 1 : Parts de Marché & Conquête",
    "👥 Axe 2 : Animation Force de Vente",
    "📊 Axe 3 : Pilotage Stratégique & ARPU",
    "🛡️ Axe 4 : Projets & Fidélisation (ML)"
])

# ------------------------------------------------------------------------------
# AXE 1 : COMMERCIALISATION ET DÉVELOPPEMENT DES PARTS DE MARCHÉ
# ------------------------------------------------------------------------------
with axe1:
    st.subheader("Cartographie de pénétration B2B et ciblage des zones économiques (Kinshasa)")
    c1, c2 = st.columns([1.5, 1])

    with c1:
        if df_filtered.empty:
            st.warning("Aucune donnée géographique à afficher pour cette sélection.")
        else:
            fig_map = px.scatter_map(
                df_filtered,
                lat="lat",
                lon="lon",
                color="segment",
                size="arpu_usd",
                hover_name="entreprise",
                hover_data={
                    "commune": True,
                    "offre_principale": True,
                    "arpu_usd": True,
                    "statut_deploiement": True,
                    "lat": False,
                    "lon": False
                },
                color_discrete_sequence=["#FF7900", "#111111", "#00A88F"],
                zoom=11,
                center={"lat": -4.355, "lon": 15.310},
                height=480,
                map_style="carto-positron",
                title="Répartition spatiale des clients actifs et prospects PME/SOHO"
            )
            fig_map.update_layout(margin={"r": 0, "t": 35, "l": 0, "b": 0})
            st.plotly_chart(fig_map, use_container_width=True)

    with c2:
        secteur_df = (
            df_filtered.groupby("secteur", as_index=False)["arpu_usd"]
            .sum()
            .sort_values(by="arpu_usd", ascending=True)
        )
        fig_sect = px.bar(
            secteur_df,
            x="arpu_usd",
            y="secteur",
            orientation="h",
            title="Chiffre d'Affaires Mensuel par Secteur d'Activité ($)",
            color_discrete_sequence=["#FF7900"],
            template="plotly_white"
        )
        st.plotly_chart(fig_sect, use_container_width=True)
        st.info(
            "💡 Recommandation Conquête : Fort potentiel de croissance identifié sur les SOHO "
            "(Pharmacies, Cabinets, Boutiques) à Lemba, Matete et Kalamu via l'offre combinée "
            "Flybox Pro + Orange Money Marchand."
        )

# ------------------------------------------------------------------------------
# AXE 2 : ENCADREMENT ET ANIMATION DE LA FORCE DE VENTE
# ------------------------------------------------------------------------------
with axe2:
    st.subheader("Performance individuelle des commerciaux et suivi des objectifs")

    # Agrégation par commercial
    perf_comm = df_filtered.groupby("commercial").agg(
        Clients_Actifs=("id_client",
                        lambda x: (df_filtered.loc[x.index, "statut_deploiement"] != "Nouveau Prospect (Devis)").sum()),
        Prospects_Pipeline=("id_client", lambda x: (
                    df_filtered.loc[x.index, "statut_deploiement"] == "Nouveau Prospect (Devis)").sum()),
        CA_Mensuel_USD=("arpu_usd", "sum"),
        ARPU_Moyen=("arpu_usd", "mean")
    ).reset_index()

    # Simulation d'un objectif mensuel fixé par le Chef de Département ($18,000 par commercial)
    perf_comm["Objectif_USD"] = 18000
    perf_comm["Taux_Atteinte_Pct"] = np.round((perf_comm["CA_Mensuel_USD"] / perf_comm["Objectif_USD"]) * 100, 1)

    col_v1, col_v2 = st.columns([1.3, 1])
    with col_v1:
        fig_perf = go.Figure()
        fig_perf.add_trace(go.Bar(
            x=perf_comm["commercial"],
            y=perf_comm["CA_Mensuel_USD"],
            name="CA Réalisé ($)",
            marker_color="#FF7900"
        ))
        fig_perf.add_trace(go.Scatter(
            x=perf_comm["commercial"],
            y=perf_comm["Objectif_USD"],
            mode="lines+markers",
            name="Objectif Département ($18k)",
            line=dict(color="#0f172a", dash="dash", width=3)
        ))
        fig_perf.update_layout(
            title="Réalisé vs Objectif Mensuel par Commercial ($)",
            template="plotly_white",
            height=400
        )
        st.plotly_chart(fig_perf, use_container_width=True)

    with col_v2:
        st.markdown("#### 🎯 Tableau de pilotage et coaching équipe")
        st.dataframe(
            perf_comm[["commercial", "Clients_Actifs", "Prospects_Pipeline", "CA_Mensuel_USD", "Taux_Atteinte_Pct"]]
            .sort_values(by="Taux_Atteinte_Pct", ascending=False),
            use_container_width=True
        )
        st.warning(
            "⚠️ Action Managériale : Accompagner en binôme terrain les commerciaux sous 85 % "
            "d'atteinte sur la transformation de leurs devis en attente."
        )

# ------------------------------------------------------------------------------
# AXE 3 : PILOTAGE STRATÉGIQUE ET ANALYSE DE LA PERFORMANCE
# ------------------------------------------------------------------------------
with axe3:
    st.subheader("Analyse du Mix Produits, de l'ARPU et des Leviers de Croissance (Upsell)")
    p1, p2 = st.columns(2)

    with p1:
        mix_offre = actifs.groupby(["segment", "offre_principale"], as_index=False)["arpu_usd"].sum()
        fig_mix = px.bar(
            mix_offre,
            x="segment",
            y="arpu_usd",
            color="offre_principale",
            title="Revenu Mensuel ($) par Segment et par Offre",
            barmode="stack",
            template="plotly_white",
            color_discrete_sequence=["#FF7900", "#222222", "#00A88F", "#FFB400"]
        )
        st.plotly_chart(fig_mix, use_container_width=True)

    with p2:
        fig_box = px.box(
            actifs,
            x="offre_principale",
            y="arpu_usd",
            color="offre_principale",
            title="Distribution de l'ARPU ($) par Gamme d'Offre",
            template="plotly_white",
            color_discrete_sequence=["#FF7900", "#222222", "#00A88F", "#FFB400"]
        )
        fig_box.update_layout(showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)

    # Affiché en pleine largeur sous les deux graphiques
    st.markdown("### 🚀 Liste des clients éligibles au Cross-Selling / Upselling (Pack Convergent)")
    upsell_list = actifs[actifs["opportunite_upsell"].str.startswith("Oui", na=False)][
        ["id_client", "entreprise", "commune", "segment", "offre_principale", "arpu_usd", "commercial"]
    ].sort_values(by="arpu_usd", ascending=False)
    st.dataframe(upsell_list, use_container_width=True, height=250)

# ------------------------------------------------------------------------------
# AXE 4 : GESTION DE PROJETS & FIDÉLISATION CLIENT (MACHINE LEARNING CHURN)
# ------------------------------------------------------------------------------
with axe4:
    st.subheader("Suivi des déploiements techniques & Prévention prédictive du Churn (Random Forest)")
    f1, f2 = st.columns([1, 1.4])

    with f1:
        statut_counts = df_filtered["statut_deploiement"].value_counts().reset_index()
        statut_counts.columns = ["Statut Projet", "Nombre"]
        fig_proj = px.pie(
            statut_counts,
            names="Statut Projet",
            values="Nombre",
            hole=0.45,
            title="État d'avancement des déploiements B2B",
            template="plotly_white",
            color_discrete_sequence=["#00A88F", "#FF7900", "#E74C3C", "#3498DB"]
        )
        st.plotly_chart(fig_proj, use_container_width=True)

        retard_install = df_filtered[
            (df_filtered["statut_deploiement"].isin(["Installation Fibre en cours", "Attente Validation Technique"]))
            & (df_filtered["delai_installation_jours"] > 12)
            ]
        st.error(
            f"🚨 {len(retard_install)} projets B2B dépassent le SLA d'installation de 12 jours "
            "(Coordination requise avec la Direction Technique)."
        )

    with f2:
        st.markdown("#### 🛡️ Alertes Prédictives de Résiliation (Clients à forte valeur à sauver)")
        churn_alerts = actifs[actifs["proba_churn_pct"] >= 50][
            [
                "id_client", "entreprise", "commune", "offre_principale", "arpu_usd",
                "tickets_incidents", "baisse_trafic_pct", "proba_churn_pct",
                "niveau_alerte_churn", "commercial"
            ]
        ].sort_values(by=["proba_churn_pct", "arpu_usd"], ascending=False)
        st.dataframe(churn_alerts, use_container_width=True, height=350)

        csv_churn = churn_alerts.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Exporter le Plan d'Action Rétention (CSV)",
            data=csv_churn,
            file_name="Plan_Retention_B2B_OrangeRDC.csv",
            mime="text/csv",
            use_container_width=True
        )
