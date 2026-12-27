
import streamlit as st
import os
import datetime

st.set_page_config(
    page_title="Portfolio-Rogelas | Data & Full Stack (Python pure)",
    page_icon="⚡",
    layout="wide"
)
st.markdown('<meta name="google" content="notranslate">', unsafe_allow_html=True)

primaryColor = "#2563EB"
backgroundColor = "#F8FAFC"
secondaryBackgroundColor = "#FFFFFF"
textColor = "#0F172A"
font = "sans serif"

import os
import streamlit as st

if os.path.exists("style/main.css"):
    with open("style/main.css", "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
        st.markdown("""
        <style>
            .stApp { background-color: #F8FAFC; color: #0F172A; }
            [data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid #E2E8F0; }
            #MainMenu, footer { visibility: hidden; }
        </style>
        """, unsafe_allow_html=True)

st.markdown("""
<style>
    /* 1. Fond global et typographie */
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
    }

    /* 2. Barre latérale (Sidebar) épurée */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    /* 3. Cartes et conteneurs (st.container(border=True) et métriques) */
    [data-testid="stMetric"], div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }

    /* 4. Boutons principaux modernes */
    .stButton > button, .stDownloadButton > button, .stLinkButton > a {
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.2s ease;
    }

    /* 5. Expanders (ex: formulaire de contact) */
    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
    }

    /* 6. Masquer le menu hamburger et le pied de page Streamlit par défaut */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# 1. Initialisation sécurisée de st.session_state
if "cv_bytes" not in st.session_state:
    st.session_state.cv_bytes = None
if "cv_name" not in st.session_state:
    st.session_state.cv_name = "CV_Rogelas.pdf"
if "messages_recus" not in st.session_state:
    st.session_state.messages_recus = []

# 2. Définition des pages avec des TITRES UNIQUES
page_accueil = st.Page("accueil.py", title="Stack d'Accueil", icon="👨‍💻", default=True)
page_profil = st.Page("profil.py", title="Profil,Stack-Tech & Expertises ", icon="🎓")

page_bi1 = st.Page("e-commerce_dash.py", title="BI : E-Commerce Analytics", icon="📱")
page_bi2 = st.Page("telecom_dash.py", title="BI : Télécom Analytics", icon="📊")
page_bi3 = st.Page("banking_dash.py", title="BI : Banking Analytics", icon="📊")

page_ds2 = st.Page("oms_modele_isolation.py", title="ML : Détection d'Anomalies", icon="🧠")
page_ds3 = st.Page("machine_learning.py", title="ML : Modèles Prédictifs", icon="🧠")
page_cerveau_ia = st.Page("domaine_ia.py", title="Laboratoire IA", icon="🧠")

page_datatech1 = st.Page("logstock_form.py", title="MVP : LogStock Solution", icon="🏢")
page_datatech2 = st.Page("microfinance.py", title="MVP : Scoring Microfinance", icon="🏦")
page_datatech3 = st.Page("form.py", title="MVP : Collecte Terrain", icon="🚀")
page_datatech4 = st.Page("digit_orange.py", title="BI & ML : Marketing Digitale ", icon="🚀")
page_datatech5 = st.Page("telecom-pme.py", title="BI & ML : Pilotage PME & SOHO", icon="🚀")
page_datatech6 = st.Page("pme.py", title="BI & ML : Microfinance ", icon="🏦")




# Création du menu de navigation
pg = st.navigation({
    "Profil & Domaine d'Expertise": [page_accueil, page_profil],
    "Démos Interactives BI Analytics": [page_bi1, page_bi2, page_bi3],
    "Démos Interactives Machine Learning (IA)": [page_ds2, page_ds3, page_cerveau_ia],
    "Produit MVP | RHO²-Tech & Solutions": [page_datatech1, page_datatech2,
                                            page_datatech3,page_datatech4,
                                            page_datatech5, page_datatech6] })
pg.run()
with st.sidebar:
    st.markdown("### Liens rapides")
    st.markdown("🔗 [Mon GitHub](https://github.com/rogelas/portefolio)")
    st.markdown("💼 [Mon Portfolio Interactif Data, BI & IA](https://rhogelas.streamlit.app)")
    st.divider()
    st.subheader("📞 Coordonnées directes")
    telephone_pro = st.text_input("Numéro de téléphone / WhatsApp personnel", value="+243 828 084 383")
    email_pro = st.text_input("Email personnel", value="rogelasmubiayi@gmail.com")
    st.markdown(f"📍 **Kinshasa, RDC** (Disponible Remote)  |  📞 **{telephone_pro}**  |  📧 **{email_pro}**")
    st.write("")

        # 3. Correction du slash manquant après wa.me
    numero_wa = telephone_pro.replace("+", "").replace(" ", "").replace("-", "")
    lien_whatsapp = f"https://wa.me{numero_wa}?text=Bonjour,%20j'ai%20consult%C3%A9%20votre%20portfolio%20Data%20%26%20Full-Stack%20et%20je%20souhaite%20%C3%A9changer."
