import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Configuration de la page du Tableau de Bord
st.set_page_config(page_title="Dashboard Recettes RDC", layout="wide")

st.title("TABLEAU DE BORD BI Suivi des Recettes Publiques de l'État (Fictif)")
st.markdown("*Outil d'aide à la décision conçu pour le Ministère des Finances*")


# 1. Génération des données fictives des régies (DGI, DGDA, DGRAD)
@st.cache_data
def generer_donnees():
    np.random.seed(42)
    provinces = ["Kinshasa", "Haut-Katanga", "Kongo-Central", "Lualaba", "Nord-Kivu"]
    regies = ["DGI", "DGDA", "DGRAD"]

    dates = pd.date_range(start="2026-01-01", end="2026-09-30", freq="ME")

    donnees = []
    for date in dates:
        for prov in provinces:
            for regie in regies:
                recette_reelle = np.random.uniform(10, 150)  # en Millions USD
                cible_budget = recette_reelle * np.random.uniform(0.85, 1.15)
                donnees.append([date, prov, regie, round(recette_reelle, 2), round(cible_budget, 2)])

    return pd.DataFrame(donnees, columns=["Date", "Province", "Régie", "Recettes_Réelles_M$", "Cible_Budgétaire_M$"])


df = generer_donnees()

# 2. Barre latérale (Sidebar) pour les filtres dynamiques
st.sidebar.header("🔍 Filtres de l'Administration")
regie_selectionnee = st.sidebar.multiselect("Sélectionner la Régie Financière :", options=df["Régie"].unique(),
                                            default=df["Régie"].unique())
province_selectionnee = st.sidebar.multiselect("Sélectionner la Province :", options=df["Province"].unique(),
                                               default=df["Province"].unique())

# Application des filtres au DataFrame
df_filtre = df[(df["Régie"].isin(regie_selectionnee)) & (df["Province"].isin(province_selectionnee))]

# 3. Calcul des Indicateurs Clés de Performance (KPI)
total_reelles = df_filtre["Recettes_Réelles_M$"].sum()
total_cibles = df_filtre["Cible_Budgétaire_M$"].sum()
taux_realisation = (total_reelles / total_cibles) * 100 if total_cibles > 0 else 0

# Affichage des KPI dans des cartes visuelles
kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric(label="💰 Total Recettes Mobilisées", value=f"{total_reelles:,.2f} M$ USD")
kpi2.metric(label="🎯 Cible Budgétaire Fixée", value=f"{total_cibles:,.2f} M$ USD")
kpi3.metric(label="📈 Taux Global de Réalisation", value=f"{taux_realisation:.2f} %",
            delta=f"{taux_realisation - 100:.2f} % vs Cible")

st.markdown("---")

# 4. Graphiques Interactifs (Modélisation BI en 2 colonnes)
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Évolution Mensuelle des Recettes vs Objectifs")
    df_mensuel = df_filtre.groupby("Date")[["Recettes_Réelles_M$", "Cible_Budgétaire_M$"]].sum().reset_index()
    fig_line = px.line(df_mensuel, x="Date", y=["Recettes_Réelles_M$", "Cible_Budgétaire_M$"],
                       labels={"value": "Millions USD", "variable": "Indicateur"},
                       title="Performance Temporelle (2026)",
                       color_discrete_sequence=["#1f77b4", "#ff7f0e"])
    st.plotly_chart(fig_line, use_container_width=True)

with col2:
    st.subheader("🏢 Mobilisation des Recettes par Province")
    df_prov = df_filtre.groupby("Province")["Recettes_Réelles_M$"].sum().reset_index()
    fig_bar = px.bar(df_prov, x="Province", y="Recettes_Réelles_M$",
                     title="Classement des Provinces contributrices",
                     color="Recettes_Réelles_M$", color_continuous_scale="Viridis")
    st.plotly_chart(fig_bar, use_container_width=True)

# 5. Affichage de la base de données brute filtrée
st.subheader("📋 Vue granulaire des transactions financières de l'État")
st.dataframe(df_filtre, use_container_width=True)

# 6. Bouton d'exportation de la base de données filtrée
st.markdown("### 📥 Exporter les données")
csv = df_filtre.to_csv(index=False).encode('utf-8')

st.download_button(
    label="💾 Télécharger les données filtrées au format CSV",
    data=csv,
    file_name='Recettes_Etat_Filtrees_RDC.csv',
    mime='text/csv',
)
