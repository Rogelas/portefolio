#[theme]
primaryColor = "#1E3A8A"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F3F4F6"
textColor = "#1F2937"
font = "sans serif"

import streamlit as st

st.set_page_config(page_title="Portail Institutionnel", page_icon="🏢", layout="wide")

# Injection CSS pour centrer les titres
st.markdown("""
    <style>
    .main-title { text-align: center; color: #1E3A8A; font-weight: 800; font-size: 2.8rem; margin-bottom: 5px; }
    .sub-title { text-align: center; color: #4B5563; font-size: 1.3rem; margin-bottom: 30px; }
    .section-card { background-color: #F3F4F6; padding: 20px; border-radius: 10px; border-left: 5px solid #1E3A8A; }
    </style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">🏛️ Portail Numérique de l\'Organisation</h1>', unsafe_allow_html=True)
st.markdown("""
    <div style="text-align: center;font-size: 1.5rem; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
       Hub central de pilotage et de recherche de nos travaux d'expertise
    </div>
""", unsafe_allow_html=True)
st.divider()

# Section de Bienvenue
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📢 À la une")
    st.markdown(
        """
        <div class="section-card">
            <h4>Lancement de la plateforme BI Analytics, Modélisation IA et Développement Full Stack v2.0</h4>
            <p>Ce portail centralise nos productions intellectuelles, nos rapports sectoriels, 
            ainsi que les outils de modélisation d'IA basés sur nos bases de données réelle et simulaire.</p>
        </div>
        """, unsafe_allow_html=True
    )

    st.write("")
    st.markdown("### 🎯 Nos Objectifs Stratégiques")
    st.markdown("- **Transparence & Diffusion :** Rendre accessible nos articles et rapports de recherche.")
    st.markdown(
        "- **Pilotage par la Data :** Mettre à disposition nos Livrables, Analyses & Modélisation de données et Codes Experts.")
    st.markdown("- **Performance :** Suivre les indicateurs clés de performance (KPI) du secteur en temps réel.")

with col2:
    st.markdown("### 🧭 Guide de Navigation")
    st.info(
        "**🏢 Organisation**\n\nConsultez nos communiqués officiels, revues de presse, publications et articles de fond.")
    st.success(
        "**💼 Mes Travaux**\n\nExplorez nos bases de données de production, nos graphiques interactifs et livrables techniques.")

st.divider()
st.markdown("""<div style="text-align: center;font-size: 1.rem; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
      © 2026 Direction de la Stratégie, du BI Analytics, de la Data Science & Machine-Learning et du Développement Full Stack. Tous droits réservés.
    </div>""", unsafe_allow_html=True)

