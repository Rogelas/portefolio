
import streamlit as st
#import os
#import datetime

st.set_page_config(
    page_title="Portfolio-Rogelas | Data & Full Stack (Python pure)",
    page_icon="⚡",
    layout="wide"
        )
st.markdown('<meta name="google" content="notranslate">', unsafe_allow_html=True)

st.markdown("""
<style>
/* 1. FOND PRINCIPAL : Dégradé SkyBlue animé sur 15s (sans toucher à la sidebar) */
[data-testid="stAppViewContainer"] > .main,
[data-testid="stMain"] {
    background: linear-gradient(-45deg, #ffffff, #e0f2fe, #bae6fd, #f0f9ff, #7dd3fc);
    background-size: 400% 400%;
    animation: skyBlueShift 15s ease-in-out infinite;
}

@keyframes skyBlueShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Barre du haut transparente */
[data-testid="stHeader"] {
    background-color: rgba(0, 0, 0, 0) !important;
}

/* 2. SIDEBAR : Force le fond Bleu Marine et garde tout le texte en BLANC */
[data-testid="stSidebar"] {
    background-color: #0f172a !important; /* Bleu marine professionnel */
}
[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}

/* 3. TEXTE PRINCIPAL : Foncé uniquement sur le fond SkyBlue */
[data-testid="stMain"] h1, 
[data-testid="stMain"] h2, 
[data-testid="stMain"] h3, 
[data-testid="stMain"] p, 
[data-testid="stMain"] label {
    color: #0f172a !important;
}

/* 4. TES 3 CONTENEURS DU HAUT (Cartes bleu marine) : Remet le texte en BLANC */
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] p,
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] h1,
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] h2,
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] h3,
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] span {
    color: #ffffff !important;
}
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
page_datatech6 = st.Page("pme.py", title="MVP BI & ML : Microfinance ", icon="🏦")
page_datatech7 = st.Page("mini_crm.py", title="MVP BI & ML : Délégation Commerciale  ", icon="🚀")

# Création du menu de navigation
pg = st.navigation({
    "Profil & Domaine d'Expertise": [page_accueil, page_profil],
    "Démos Interactives BI Analytics": [page_bi1, page_bi2, page_bi3],
    "Démos Interactives Machine Learning (IA)": [page_ds2, page_ds3, page_cerveau_ia],
    "Produit MVP | RHO²-Tech & Solutions": [page_datatech1, page_datatech2,
                                            page_datatech3,page_datatech4,
                                            page_datatech5, page_datatech6,page_datatech7]
        })

pg.run()
with st.sidebar:
    st.markdown("### Liens rapides")
    st.markdown("🔗 [Mon GitHub](https://github.com/Rogelas/portefolio)")
    st.divider()
    st.subheader("📞 Coordonnées directes")
    telephone_pro = st.text_input("Numéro de téléphone / WhatsApp personnel", value="+243 828 084 383")
    email_pro = st.text_input("Email personnel", value="rogelasmubiayi@gmail.com")
    st.markdown(f"📍 **Kinshasa, RDC** (Disponible Remote)  |  📞 **{telephone_pro}**  |  📧 **{email_pro}**")
    st.write("")

        # 3. Correction du slash manquant après wa.me
    numero_wa = telephone_pro.replace("+", "").replace(" ", "").replace("-", "")
    lien_whatsapp = f"https://wa.me{numero_wa}?text=Bonjour,%20j'ai%20consult%C3%A9%20votre%20portfolio%20Data%20%26%20Full-Stack%20et%20je%20souhaite%20%C3%A9changer."
