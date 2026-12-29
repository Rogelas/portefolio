import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Configuration de la page en mode Large
st.set_page_config(
    page_title="PROGRES-BANK Dashboard",
    page_icon="📊",
    layout="wide"
)

# Style CSS pour forcer le centrage absolu de l'en-tête
st.markdown("""
    <style>
    .main-title-container {
        text-align: center;
        margin-bottom: 30px;
        padding-top: 10px;
    }
    .title-main { 
        color: #1E3A8A; 
        font-weight: 800; 
        font-size: 2.8rem;
        margin-bottom: 0px; 
    }
    .subtitle-main { 
        color: #1F2937; 
        font-size: 1.3rem; 
        font-weight: 600;
        margin-top: 5px;
        margin-bottom: 5px; 
    }
    .caption-main { 
        color: #6B7280; 
        font-size: 1rem; 
        font-style: italic;
    }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# GÉNÉRATION DES DONNÉES EXACTES DU DASHBOARD
# ==========================================
dates = [
    "2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
    "2025-11", "2025-12",
    "2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06", "2026-07"
]

# I. Volumétrie & II. Acquisition
df_mensuel = pd.DataFrame({
    "Date": dates,
    "Nouveaux Clients":[1300, 760, 1140, 920, 890, 1600, 1080, 1240,
                         1080, 870, 1400, 750, 1000, 680, 1220, 860, 1360,1030, 1245]})

# III. Pénétration Géographique
agences = ["Gombe", "Kinshasa Central", "Lubumbashi", "Limete", "Goma", "Matadi", "Kisangani", "Mbuji-Mayi", "Inconnu"]
clients_agence = [4153, 3833, 3037, 2598, 2098, 1669, 1519, 1418, 54]
df_geo_base = pd.DataFrame({"Agence": agences, "Clients": clients_agence})

# IV. Utilisation des canaux de distribution
canaux = ["Deposit", "Card Payment", "Withdrawal", "Transfer In", "Transfer Out", "Fee"]
utilisateurs = [24.2, 20.05, 19.49, 15.32, 14.19, 6.74]
df_canaux = pd.DataFrame({"Canal": canaux, "Utilisateurs": utilisateurs}).sort_values(by="Utilisateurs", ascending=True)

# ==========================================
# BARRE LATÉRALE DE FILTRES (SIDEBAR)
# ==========================================
st.sidebar.header("🎯 Filtres Dynamiques")

# Filtre 1 : Sélection de la plage de dates
st.sidebar.subheader("Période d'analyse")
start_date, end_date = st.sidebar.select_slider(
    "Choisissez la plage temporelle :",
    options=dates,
    value=(dates[0], dates[-1])
)

# Filtre 2 : Sélection des agences
st.sidebar.subheader("Régions & Agences")
all_agences = ["Toutes les agences"] + agences
selected_agence = st.sidebar.selectbox("Filtrer par agence physique :", all_agences)

# Application des filtres sur les DataFrames
df_mensuel_filtered = df_mensuel[(df_mensuel["Date"] >= start_date) & (df_mensuel["Date"] <= end_date)]

if selected_agence == "Toutes les agences":
    df_geo_filtered = df_geo_base.sort_values(by="Clients", ascending=True)
else:
    df_geo_filtered = df_geo_base[df_geo_base["Agence"] == selected_agence]

# ==========================================
# EN-TÊTE PRINCIPAL CENTRÉ
# ==========================================
st.markdown(f"""
    <div class="main-title-container">
        <h1 class="title-main">PROGRES-BANK</h1>
        <h3 class="subtitle-main">TABLEAU DE BORD OPÉRATIONNEL DES FLUX ET ACQUISITIONS CLIENTS</h3>
    </div>
    """, unsafe_allow_html=True)
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(345deg,#5B82F6,#3E5A8A 0% 100%);">
      Pilotage de la Performance Commerciale et du Marché
    </div>
""", unsafe_allow_html=True)
st.divider()
# ==========================================
# LIGNE 1 : GRAPHIQUES TEMPORELS
# ==========================================
col1, col2 = st.columns(2)

with col1:
    st.markdown("<h5 style='text-align: center; margin-bottom: 0;'>I. VOLUMÉTRIE DES TRANSACTIONS MENSUELLES</h5>",
                unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray; font-size: 0.85rem;'>Analyse de la récurrence des opérations de guichet</p>",
        unsafe_allow_html=True)

    fig1 = px.bar(df_mensuel_filtered, x="Date", y="Nouveaux Clients", text="Nouveaux Clients",
                  color_discrete_sequence=['#1E3A8A'])
    fig1.update_traces(textposition="outside", textfont_size=9)
    fig1.update_layout(showlegend=False, yaxis_title="Nombre total de transactions", xaxis_title=None,template="plotly_white",
                       plot_bgcolor="rgba(0,0,0,0)", height=380, margin=dict(t=30, b=10, l=10, r=10))
    fig1.update_xaxes(tickangle=-45)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.markdown(
        "<h5 style='text-align: center; margin-bottom: 0;'>II. DYNAMIQUE D'ACQUISITION DES CLIENTS</h5>",
        unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray; font-size: 0.85rem;'>Suivi de l'efficacité des campagnes d'ouverture de comptes</p>",
        unsafe_allow_html=True)

    fig2 = px.line(df_mensuel_filtered, x="Date", y="Nouveaux Clients", text="Nouveaux Clients", markers=True)
    fig2.update_traces(line_color="#0284C7", line_width=2.5, marker=dict(size=8, color="#0284C7"),
                       textposition="top center", textfont_size=9)
    fig2.update_layout(yaxis_title="Nombre de nouveaux clients", xaxis_title=None,template="plotly_white",
                       plot_bgcolor="rgba(0,0,0,0)", height=380, margin=dict(t=30, b=10, l=10, r=10))
    fig2.update_xaxes(tickangle=-45)
    st.plotly_chart(fig2, use_container_width=True)

# ==========================================
# LIGNE 2 : STRUCTURE GÉOGRAPHIQUE & MARCHÉ
# ==========================================
col3, col4 = st.columns(2)

with col3:
    st.markdown("<h5 style='text-align: center; margin-bottom: 0;'>III. PÉNÉTRATION GÉOGRAPHIQUE PAR AGENCE</h5>",
                unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray; font-size: 0.85rem;'>Volume de clients uniques par succursale ou agence physique</p>",
        unsafe_allow_html=True)

    fig3 = px.bar(df_geo_filtered, x="Clients", y="Agence", orientation="h", text="Clients")
    fig3.update_traces(marker_color="#701A75", textposition="outside", textfont_size=10)
    fig3.update_layout(xaxis_title="Nombre total de clients", yaxis_title=None,template="plotly_white",
                       plot_bgcolor="rgba(0,0,0,0)", height=380, margin=dict(t=20, b=10, l=10, r=10))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.markdown("<h5 style='text-align: center; margin-bottom: 0;'>VI. RÉPARTITION DES CLIENTS PAR SEGMENT MARCHÉ</h5>",
                unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray; font-size: 0.85rem;'>Structure de l'exposition commerciale du portefeuille global</p>",
        unsafe_allow_html=True)

    segments = ["Retail", "MSME", "Affluent", "Corporate"]
    parts = [52.4, 26.6, 14.0, 7.0]
    colors_pie = ["#60A5FA", "#2563EB", "#1D4ED8", "#1E3A8A"]

    fig4 = go.Figure(data=[go.Pie(labels=segments, values=parts, hole=.6, marker=dict(colors=colors_pie))])
    fig4.update_traces(textinfo="label+percent", textposition="inside", insidetextorientation="horizontal")
    fig4.update_layout(showlegend=False, height=380,template="plotly_white", margin=dict(t=20, b=10, l=10, r=10))
    st.plotly_chart(fig4, use_container_width=True)

# ==========================================
# LIGNE 3 : CANAUX DE DISTRIBUTION & TYPOLOGIES
# ==========================================
col5, col6 = st.columns(2)

with col5:
    st.markdown("<h5 style='text-align: center; margin-bottom: 0;'>V. MIX DE TYPOLOGIE DES TRANSACTIONS</h5>",
                unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray; font-size: 0.85rem;'>Analyse de la ventilation des opérations de paiement</p>",
        unsafe_allow_html=True)

    typo = ["Mobile", "POS", "ATM", "Branch", "Internet Banking"]
    parts_typo = [21.8, 20.1, 20.3, 19.7, 18.1]
    colors_typo = ["#F43F5E", "#DC2626", "#E11D48", "#991B1B", "#881337"]

    fig5 = go.Figure(data=[go.Pie(labels=typo, values=parts_typo, hole=.6, marker=dict(colors=colors_typo))])
    fig5.update_traces(textinfo="label+percent", textposition="inside")
    fig5.update_layout(showlegend=False, height=380,template="plotly_white", margin=dict(t=20, b=10, l=10, r=10))
    st.plotly_chart(fig5, use_container_width=True)

with col6:
    st.markdown("<h5 style='text-align: center; margin-bottom: 0;'>IV. UTILISATION DES CANAUX DE DISTRIBUTION</h5>",
                unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray; font-size: 0.85rem;'>Analyse du niveau d'adoption de la stratégie de digitalisation</p>",
        unsafe_allow_html=True)

    fig6 = px.bar(df_canaux, x="Utilisateurs", y="Canal", orientation="h", text="Utilisateurs")
    fig6.update_traces(marker_color="#38BDF8", textposition="outside", textfont_size=10)
    fig6.update_layout(xaxis_title="Nombre d'utilisateurs uniques", yaxis_title=None,
                       plot_bgcolor="rgba(0,0,0,0)",template="plotly_white", height=380, margin=dict(t=20, b=10, l=10, r=10))
    st.plotly_chart(fig6, use_container_width=True)

st.divider()
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(345deg,#5B82F6,#3E5A8A 0% 100%);">
       © Pilotage Opérationnel | Business Intelligence.
    </div>
""", unsafe_allow_html=True)