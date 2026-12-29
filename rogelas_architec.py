
import streamlit as st
#import os
#import datetime

st.set_page_config(
    page_title="Portfolio-Rogelas | Data & Full Stack (Python pure)",
    page_icon="⚡",
    layout="wide"
        )
st.markdown('<meta name="google" content="notranslate">', unsafe_allow_html=True)
import streamlit as st

st.markdown("""
<style>
/* 1. FOND PRINCIPAL : Dégradé Glacier & Ardoise claire (animation 15s) */
[data-testid="stAppViewContainer"] > .main,
[data-testid="stMain"] {
    background: linear-gradient(-45deg, #ffffff, #f8fafc, #f1f5f9, #e2e8f0, #f0f9ff);
    background-size: 400% 400%;
    animation: skyBlueShift 15s ease-in-out infinite;
}

@keyframes skyBlueShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

[data-testid="stHeader"] {
    background-color: rgba(0, 0, 0, 0) !important;
}

/* 2. SIDEBAR : Force le fond Bleu Marine sur TOUS les conteneurs internes */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child,
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"],
[data-testid="stSidebarNav"] {
    background-color: #0f172a !important;
}

/* Force tout le texte et les liens de navigation de la sidebar en BLANC */
[data-testid="stSidebar"] *,
[data-testid="stSidebarNav"] span,
[data-testid="stSidebarNav"] p,
[data-testid="stSidebarNav"] a {
    color: #f8fafc !important;
}

/* Élément actif dans le menu de navigation (ex: MVP : LogStock Solution) */
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: rgba(2, 132, 199, 0.35) !important;
    border-left: 3px solid #38bdf8 !important;
    border-radius: 6px !important;
}

/* Survol des éléments du menu */
[data-testid="stSidebarNav"] a:hover {
    background-color: rgba(255, 255, 255, 0.08) !important;
    border-radius: 6px !important;
}

/* 3. TEXTES PRINCIPAUX : Bleu nuit très lisible */
[data-testid="stMain"] h1, 
[data-testid="stMain"] h2, 
[data-testid="stMain"] h3, 
[data-testid="stMain"] h4,
[data-testid="stMain"] p, 
[data-testid="stMain"] li,
[data-testid="stMain"] label {
    color: #0f172a !important;
}

/* 4. CARTES SOMBRES (ex: Organisation, Mes Travaux) : Texte blanc */
[data-testid="stMain"] div[style*="background"] h1,
[data-testid="stMain"] div[style*="background"] h2,
[data-testid="stMain"] div[style*="background"] h3,
[data-testid="stMain"] div[style*="background"] h4,
[data-testid="stMain"] div[style*="background"] p,
[data-testid="stMain"] div[style*="background"] span,
[data-testid="stMain"] div[style*="background"] div {
    color: #f8fafc !important;
}

/* Exception pour l'encadré clair "À la une" (texte foncé) */
[data-testid="stMain"] div[style*="border-left"] h1,
[data-testid="stMain"] div[style*="border-left"] h2,
[data-testid="stMain"] div[style*="border-left"] h3,
[data-testid="stMain"] div[style*="border-left"] h4,
[data-testid="stMain"] div[style*="border-left"] p {
    color: #0f172a !important;
}

/* 5. BOUTONS HARMONISÉS : Bleu professionnel avec effet au survol */
[data-testid="stMain"] .stButton > button,
[data-testid="stMain"] .stDownloadButton > button {
    background-color: #0284c7 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.5rem 1.2rem !important;
    font-weight: 600 !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 2px 6px rgba(2, 132, 199, 0.25) !important;
}

[data-testid="stMain"] .stButton > button:hover,
[data-testid="stMain"] .stDownloadButton > button:hover {
    background-color: #0369a1 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(2, 132, 199, 0.35) !important;
}

[data-testid="stMain"] .stButton > button p {
    color: #ffffff !important;
}

/* 6. GRAPHIQUES : Encadrés dans des cartes blanches épurées */
[data-testid="stPlotlyChart"], 
[data-testid="stArrowVegaLiteChart"],
[data-testid="stPyplot"] {
    background-color: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
    padding: 12px !important;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04) !important;
}
</style>
""", unsafe_allow_html=True)
import streamlit as st

# 1. Initialisation sécurisée de st.session_state
if "cv_bytes" not in st.session_state:
    st.session_state.cv_bytes = None
if "cv_name" not in st.session_state:
    st.session_state.cv_name = "CV_Rogelas.pdf"

# 2. Définition des pages avec des TITRES UNIQUES (correspondant exactement aux fichiers GitHub)
page_accueil = st.Page("accueil.py", title="Stack d'Accueil", icon="👨‍💻", default=True)
page_profil = st.Page("profil.py", title="Profil, Stack-Tech & Expertises", icon="🎓")

page_bi1 = st.Page("e-commerce_dash.py", title="BI : E-Commerce Analytics", icon="📱")
page_bi2 = st.Page("telecom_dash.py", title="BI : Télécom Analytics", icon="📊")
page_bi3 = st.Page("banking_dash.py", title="BI : Banking Analytics", icon="📊")

page_ds2 = st.Page("oms_modele_isolation.py", title="ML : Détection d'Anomalies", icon="🧠")
page_ds3 = st.Page("machine_learning.py", title="ML : Modèles Prédictifs", icon="🧠")
page_cerveau_ia = st.Page("domaine_ia.py", title="Laboratoire IA", icon="🧠")

page_datatech1 = st.Page("logstock_form.py", title="MVP : LogStock Solution", icon="🏢")
page_datatech2 = st.Page("microfinance.py", title="MVP : Scoring Microfinance", icon="🏦")
page_datatech3 = st.Page("form.py", title="MVP : Collecte Terrain", icon="🚀")
page_datatech4 = st.Page("digit_orange.py", title="BI & ML : Marketing Digitale", icon="🚀")
page_datatech5 = st.Page("telecom-pme.py", title="BI & ML : Pilotage PME & SOHO", icon="🚀")
page_datatech6 = st.Page("pme.py", title="MVP BI & ML : Microfinance", icon="🏦")
page_datatech7 = st.Page("mini_crm.py", title="MVP BI & ML : Délégation Commerciale", icon="🚀")

# 3. Création du menu de navigation
pg = st.navigation({
    "Profil & Domaine d'Expertise": [page_accueil, page_profil],
    "Démos Interactives BI Analytics": [page_bi1, page_bi2, page_bi3],
    "Démos Interactives Machine Learning (IA)": [page_ds2, page_ds3, page_cerveau_ia],
    "Produit MVP | RHO²-Tech & Solutions": [
        page_datatech1, page_datatech2, page_datatech3,
        page_datatech4, page_datatech5, page_datatech6, page_datatech7
    ]
})

# 4. Barre latérale (Liens rapides & Coordonnées)
with st.sidebar:
    st.markdown("### Liens rapides")
    st.markdown("🔗 [Mon GitHub](https://github.com/Rogelas/portefolio)")
    st.divider()
    st.subheader("📞 Coordonnées directes")

    telephone_pro = "+243 828 084 383"
    email_pro = "rogelasmubiayi@gmail.com"

    st.markdown(
        f"📍 **Kinshasa, RDC** (Disponible Remote)\n\n"
        f"📞 **{telephone_pro}**\n\n"
        f"📧 **{email_pro}**"
    )

    numero_wa = telephone_pro.replace("+", "").replace(" ", "").replace("-", "")
    lien_whatsapp = (
        f"https://wa.me{numero_wa}"
        "?text=Bonjour,%20j'ai%20consult%C3%A9%20votre%20portfolio%20Data%20%26%20Full-Stack%20et%20je%20souhaite%20%C3%A9changer."
    )
    st.link_button("💬 Contacter sur WhatsApp", lien_whatsapp, use_container_width=True)

# 5. Exécution de la page sélectionnée
pg.run()
