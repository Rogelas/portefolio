import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.ensemble import IsolationForest

# Configuration de la page
st.set_page_config(page_title="OMS RDC - Surveillance & Cartographie SIMR", layout="wide")
st.markdown(
    """
    <div style="text-align: center; margin-bottom: 2rem;border-radius: 12px;">
        <h1 style="font-size: 2.5rem; font-weight: bold; color: black; margin-bottom: 2px;">
            cd OMS RDC <br> Tableau de Bord Prédictif & Cartographique (SIMR) 
        </h1>
    </div>
    """, unsafe_allow_html=True)
st.markdown(
    """
    <div style="text-align: center; margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(#1E3A8A 0%,#3B82F6 100%,135deg);">
        Prototype d'aide à la décision : Détection d'anomalies par IA, modélisation prédictive et ciblage géographique à Kinshasa.<br>
        Secteur : Santé
    </div>
    """, unsafe_allow_html=True)

# --- 1. DONNÉES TEMPORELLES & MODÉLISATION IA ---
np.random.seed(42)
semaines = pd.date_range(start="2026-01-01", periods=45, freq="W")
cas = np.random.poisson(lam=18, size=45) + np.sin(np.linspace(0, 3 * np.pi, 45)) * 5
cas = np.maximum(0, np.round(cas))
cas[-3:] = [34, 48, 65]  # Injection d'une flambée récente

df_hist = pd.DataFrame({
    "Semaine": semaines,
    "Cas": cas,
    "Type": "Historique SIMR"
})

# Détection d'anomalies (Isolation Forest)
iso = IsolationForest(contamination=0.08, random_state=42)
df_hist["Anomalie"] = iso.fit_predict(df_hist[["Cas"]])
df_hist["Statut"] = np.where(df_hist["Anomalie"] == -1, "Alerte Flambée (IA)", "Normal")

# Prévision mathématique à +4 semaines
semaines_fut = pd.date_range(start=semaines[-1] + pd.Timedelta(days=7), periods=4, freq="W")
df_prev = pd.DataFrame({
    "Semaine": semaines_fut,
    "Cas": np.array([78, 95, 115, 138]),
    "Type": "Prévision Mathématique (+4 sem)",
    "Statut": "Projection"
})

df_total = pd.concat([df_hist, df_prev], ignore_index=True)

# --- 2. DONNÉES GÉOGRAPHIQUES (ZONES DE SANTÉ DE KINSHASA) ---
df_geo = pd.DataFrame({
    "Zone_de_Sante": ["Lemba", "Limete", "Masina I", "Binza Météo", "Gombe", "N'djili", "Kalamu II", "Matete"],
    "lat": [-4.395, -4.368, -4.382, -4.355, -4.305, -4.405, -4.342, -4.392],
    "lon": [15.325, 15.345, 15.395, 15.255, 15.305, 15.375, 15.315, 15.352],
    "Cas_Actifs": np.array([22, 14, 38, 6, 4, 31, 12, 15]),
    "Completude_Rapport": np.array([92.0, 88.5, 79.0, 95.0, 98.0, 81.5, 86.0, 90.0]),
    "Niveau_Risque": ["Élevé", "Modéré", "Critique", "Faible", "Faible", "Critique", "Modéré", "Modéré"]
})

st.divider()
# --- 3. AFFICHAGE DES INDICATEURS CLÉS (KPIs) ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Cas Hebdomadaires (S45)", "65 cas", "+35% vs S44", delta_color="inverse")
c2.metric("Complétude Moyenne (Kinshasa)", f"{df_geo['Completude_Rapport'].mean():.1f}%", "Seuil OMS : 80%")
c3.metric("Zones en Alerte Critique", "2 zones", "Masina I, N'djili", delta_color="inverse")
c4.metric("Projection à 4 semaines", "138 cas/sem", "Sans riposte", delta_color="inverse")

st.divider()

# --- 4. VISUALISATIONS CÔTE À CÔTE AVEC PLOTLY EXPRESS (px) ---
col_gauche, col_droite = st.columns([1.2, 1])

with col_gauche:
    st.subheader("📈 Dynamique Épidémiologique & Prévision IA")

    # Courbe principale (Historique vs Prévision)
    fig_line = px.line(
        df_total, x="Semaine", y="Cas", color="Type",
        markers=True,
        color_discrete_map={
            "Historique SIMR": "#0072CE",
            "Prévision Mathématique (+4 sem)": "#FF8200"
        },
        labels={"Cas": "Nombre de cas", "Semaine": "Semaine Épidémiologique"}
    )

    # Ajout des points d'alerte IA détectés par Isolation Forest
    alertes = df_hist[df_hist["Statut"] == "Alerte Flambée (IA)"]
    if not alertes.empty:
        fig_alertes = px.scatter(alertes, x="Semaine", y="Cas")
        fig_alertes.update_traces(
            marker=dict(color="red", size=14, symbol="diamond"),
            name="Alerte Précoce (IA)",
            showlegend=True
        )
    fig_line.add_traces(fig_alertes.data)

    fig_line.update_layout(
        template="plotly_white",
        hovermode="x unified",
        legend_title_text=""
    )
    st.plotly_chart(fig_line, use_container_width=True)

with col_droite:
    st.subheader("🗺️ Ciblage Géographique des Zones à Risque")

    fig_map = px.scatter_map(
        df_geo,
        lat="lat",
        lon="lon",
        size="Cas_Actifs",
        color="Niveau_Risque",
        hover_name="Zone_de_Sante",
        hover_data={"Cas_Actifs": True, "Completude_Rapport": True, "lat": False, "lon": False},
        color_discrete_map={
            "Critique": "#D90429",
            "Élevé": "#FF8200",
            "Modéré": "#FFB703",
            "Faible": "#0072CE"
        },
        size_max=28,
        zoom=10.5,
        center={"lat": float(df_geo["lat"].mean()), "lon": float(df_geo["lon"].mean())},
        map_style="carto-positron",  # Plus rapide, stable et parfaitement assorti au fond clair
        height=450
    )
    fig_map.update_layout(
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        legend_title_text="Niveau de Risque"
    )
    st.plotly_chart(fig_map, use_container_width=True)

# --- 5. SYNTHÈSE OPÉRATIONNELLE ---
st.info(
    "💡 **Analyse décisionnelle :** Bien que la zone de **Masina I** présente le plus grand nombre de cas (38), son taux de complétude des rapports n'est que de **79 %**, ce qui suggère une probable sous-estimation. Une mission d'investigation prioritaire est recommandée sur l'axe **Masina I – N'djili**."
)
