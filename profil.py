
import streamlit as st
from PIL import Image
import os
import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="Profil",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- INITIALISATION DE LA MÉMOIRE (SESSION STATE) ---
if "cv_bytes" not in st.session_state:
    st.session_state.cv_bytes = None
    st.session_state.cv_name = "CV_Expert_Data_FullStack.pdf"

if "profile_pic" not in st.session_state:
    st.session_state.profile_pic = None

if "messages_recus" not in st.session_state:
    st.session_state.messages_recus = []

# --- BARRE LATÉRALE : ADMINISTRATION & GESTION ---
import streamlit as st
from pathlib import Path

with st.sidebar:
    # 1. PHOTO DE PROFIL PERMANENTE (depuis GitHub)
    photo_path = Path("roro.jpg")
    if photo_path.exists():
        st.image(str(photo_path), caption="Roger Tshinkobo Mubiayi", use_container_width=True)
    else:
        st.warning("Photo roro.jpg introuvable.")

    st.divider()

    # 2. TÉLÉCHARGEMENT DIRECT DU CV PERMANENT (depuis GitHub)
    cv_path = Path("TSHINKOBO MUBIAYI Roger.pdf")
    if cv_path.exists():
        with open(cv_path, "rb") as f:
            cv_bytes = f.read()

        st.download_button(
            label="📄 Télécharger mon CV (PDF)",
            data=cv_bytes,
            file_name="CV_Roger_Tshinkobo_Mubiayi.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    else:
        st.warning("Fichier CV introuvable.")

with st.sidebar:
    st.header("⚙️ Administration du Profil")
    st.markdown("Mise à jour des fichiers en direct :")

    # 1. Importer une photo de profil
    uploaded_pic = st.file_uploader(
        "📸 Photo de profil (PNG, JPG)",
        type=["png", "jpg", "jpeg"]
    )
    if uploaded_pic is not None:
        st.session_state.profile_pic = Image.open(uploaded_pic)
        st.success("Photo mise à jour !")

    st.divider()

    # 2. Importer un CV (PDF)
    uploaded_cv = st.file_uploader(
        "📄 Importer votre CV (PDF)",
        type=["pdf"]
    )
    if uploaded_cv is not None:
        st.session_state.cv_bytes = uploaded_cv.getvalue()
        st.session_state.cv_name = uploaded_cv.name
        st.success(f"CV '{uploaded_cv.name}' prêt à l'export !")

    st.divider()
    st.markdown("### 🌐 Polyvalence Sectorielle")
    st.caption("Finance • Télécoms • Santé • Logistique • Industrie • Énergie • Commerce • Institutions Publiques")
    st.info(
        "💡 **Astuce Déploiement :** Photo.jpg et CV.pdf dans le même dossier de l'application.py pour qu'ils se chargent automatiquement au démarrage.")

    # Affichage discret des demandes de contact reçues durant la session
    if st.session_state.messages_recus:
        st.divider()
        st.markdown(f"📬 **Demandes reçues ({len(st.session_state.messages_recus)})**")
        for msg in st.session_state.messages_recus:
            st.caption(f"• {msg['objet']} - {msg['nom']} ({msg['email']})")

# ==============================================================================
# 1. BANNIÈRE D'ACCUEIL STRATÉGIQUE (EN TOUT HAUT DE LA PAGE)
# ==============================================================================
st.markdown("""<h1 style="text-align: center; font-size: 2.5rem; font-weight: bold; color: black; margin-bottom: 2px;">
                        Profil | Formations | Expertises
                    </h1>""", unsafe_allow_html=True)
st.markdown(
    """
    <div style="text-align: center;padding: 2rem; margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
        <h1 style="font-size: 2.5rem; font-weight: bold; color: white; margin-bottom: 2px;">
            Analyste Quantitatif | BI Analyst | Data Scientist & Machine Learning | Data Engineer | Développeur Full-Stack   
        </h1>
    </div>

    """,unsafe_allow_html=True)
st.divider()
st.markdown(
    "## Allier la rigueur scientifique, l'excellence logicielle et la performance économique pour bâtir les solutions numériques de demain.")
with st.container(border=True):
    st.markdown("""
    Expert hybride en **Data Science & Machine Learning, Analyse Quantitatives & Business Intelligente et Ingénierie Full-Stack**, j'interviens sur l'intégralité de la chaîne de valeur technologique : de la formalisation mathématiques au déploiement d'architectures (**IA de calcul symbolique & données numériques**), **Front-End et Back-End** robustes, scalables et orientées utilisateur.

    Ma maîtrise transversale de la donnée et du développement logiciel constitue un levier de croissance universel, applicable à **tous les secteurs d'activité** (Finances, Industries, Télécoms, Energie, Santé, Logistique, Commerce et Institutions publiques).
    """)

c_emploi, c_freelance, c_invest = st.columns(3, gap="medium")

with c_emploi:
    st.info("""
    **🏢 Recrutement & Leadership**  
    Apport immédiat d'une expertise rare pour piloter vos projets data/logiciels de bout en bout et aligner votre architecture technique sur vos enjeux stratégiques.
    """)

with c_freelance:
    st.info("""
    **🚀 Missions & Conseil ROI**  
    Livraison rapide de solutions clés en main : BI décisionnelle, modèles ML en production, APIs (IA) de calcul haute performance et applications web complètes.
    """)

with c_invest:
    st.info("""
    **🤝 Partenariats & Investisseurs**  
    Co-construction de produits technologiques scalables (SaaS, moteurs d'aide à la décision) fondés sur une ingénierie mathématique et logicielle solide.
    """)

st.divider()
# ==============================================================================
# 2. IDENTITÉ, CV (EXPORT) & PRISE DE RENDEZ-VOUS
# ==============================================================================
st.markdown("""<h2 style="font-size: 2.5rem;  font-weight: bold; color: black; margin-bottom: 5px;"> 
                        TSHINKOBO MUBIAYI Roger
                    </h2>""", unsafe_allow_html=True)
col_photo, col_bio = st.columns([1, 2.6], gap="large")

with col_photo:
    if st.session_state.profile_pic is not None:
        st.image(st.session_state.profile_pic, width=250, caption="Photo de profil")
    elif os.path.exists("photo.jpg"):
        st.image("photo.jpg", width=250, caption="Photo de profil")
    else:
        st.image(
            "https://flaticon.com",
            width=220,
            caption="Importez votre photo via le menu à gauche"
        )
with col_bio:
    st.markdown("### 🎓 Parcours Académique & Formations")
    with st.container(border=True):
        st.markdown("Licencié en Mathématiques, Statistique et Informatique de la faculté de Sciences"
                 " et Technologies de l'Université de Kinshasa (UNIKIN), spécialisé en Analyse Quantitatives, en Intelligence d'Affaires (BI Analytics) "
                 " en Ingénierie de Données Massives (Data Engineer/Data Cleaning), "
                 " en Science de Données Massives (Big Data Science) & Machine-Learning (IA) et Développement Full Stack ")

    st.markdown(
        "`Python | R | SQL | Power BI | Stata | Microsoft Office :` -` Machine Learning` - `Business Intelligente` - `Calcul Symbolique & Numérique` - `Data Base` - `Data Where House` - `APIs REST/GraphQL` - `Front & Back-End`")
    st.markdown(
        "📍 **Localisation :** Kinshasa, RDC (Disponible à l'international / Remote)  |  "
        "📞 **Contact :** +234 828 084 383/892 862 634 |"
        "📧 **Email :** rogelasmubiayi@gmail.com |  "
        "🚀 **Streamlit :**  | "
        "🔗 **LinkedIn / GitHub :** [Votre Profil](#)")

    st.divider()
    st.subheader("📞 Coordonnées directes")
    telephone_pro = st.text_input("Numéro de téléphone / WhatsApp personnel", value="+243 828 084 383")
    email_pro = st.text_input("Email personnel", value="rogelasmubiayi@gmail.com")

    # Affichage propre des coordonnées (adapté au format RDC +243)
    st.markdown(f"📍 **Kinshasa, RDC** (Disponible Remote)  |  📞 **{telephone_pro}**  |  📧 **{email_pro}**")

    st.write("")

    # Nettoyage du numéro pour le lien WhatsApp (ex: +243 81... -> 24381...)
    numero_wa = telephone_pro.replace("+", "").replace(" ", "").replace("-", "")
    lien_whatsapp = f"https://wa.me{numero_wa}?text=Bonjour,%20j'ai%20consult%C3%A9%20votre%20portfolio%20Data%20%26%20Full-Stack%20et%20je%20souhaite%20%C3%A9changer."

    # --- LIGNE D'ACTION : EXPORT CV + CONTACT WHATSAPP ---
    col_btn_cv, col_btn_wa = st.columns([1.2, 1])

    with col_btn_cv:
        if st.session_state.cv_bytes is not None:
            st.download_button(
                label="📥 Télécharger mon CV (PDF)",
                data=st.session_state.cv_bytes,
                file_name=st.session_state.cv_name,
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )
        elif os.path.exists("cv.pdf"):
            with open("cv.pdf", "rb") as file:
                st.download_button(
                    label="📥 Télécharger mon CV (PDF)",
                    data=file,
                    file_name="CV_Expert_Data_FullStack.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
        else:
            st.warning("⚠️ Importez votre CV (PDF) à gauche.")

    with col_btn_wa:
        st.link_button(
            label="💬 Contacter sur WhatsApp",
            url=lien_whatsapp,
            use_container_width=True
        )

    # --- SECTION CONTACT / PRISE DE RENDEZ-VOUS DIRECTE ---
    with st.expander("📅 **Planifier un entretien / Proposer une opportunité (Recruteur, Client, Investisseur)**",
                     expanded=False):
        st.markdown("Sélectionnez la nature de votre démarche pour initier un échange direct :")
        with st.form("contact_form", clear_on_submit=True):
            c_form1, c_form2 = st.columns(2)
            with c_form1:
                nom_contact = st.text_input("Votre Nom / Organisation *")
                email_contact = st.text_input("Votre Email professionnel *")
            with c_form2:
                objet_contact = st.selectbox(
                    "Objet de la prise de contact *",
                    [
                        "🏢 Opportunité d'emploi / Recrutement",
                        "🚀 Mission Freelance / Conseil technique",
                        "🤝 Partenariat stratégique / Investissement",
                        "💡 Autre demande d'expertise"
                    ]
                )
                date_souhaitee = st.date_input("Date d'échange souhaitée", min_value=datetime.date.today())

            message_contact = st.text_area("Contexte, enjeux techniques ou objectifs du projet *")
            submitted = st.form_submit_button("📤 Envoyer la demande de rendez-vous", type="primary")

            if submitted:
                if nom_contact and email_contact and message_contact:
                    st.session_state.messages_recus.append({
                        "nom": nom_contact,
                        "email": email_contact,
                        "objet": objet_contact,
                        "date": str(date_souhaitee),
                        "message": message_contact
                    })
                    st.success(
                        f"Merci {nom_contact} ! Votre demande ({objet_contact}) pour le {date_souhaitee} a bien été enregistrée. Je vous répondrai sous 24h.")
                else:
                    st.error("Veuillez remplir tous les champs obligatoires (*).")
st.divider()


st.markdown(
    """
    <div style="text-align: center;padding: 1rem; margin-bottom: 1.5rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
        <h1 style="font-size: 2.5rem; font-weight: bold; color: white; margin-bottom: 2px;">
             RHO²-Tech & Solutions
        </h1>
        <p style="font-size: 1.5rem; font-weight: bold; color: white;">
            Transformez vos données brutes en décisions stratégiques grâce à l'Intelligence Artificielle.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
with col_kpi1:
    with st.container(border=True):
        st.metric(label="Projets livrés", value="120+", delta="98% de satisfaction")
with col_kpi2:
    with st.container(border=True):
        st.metric(label="Clients actifs", value="45", delta="Afrique & Europe")
with col_kpi3:
    with st.container(border=True):
        st.metric(label="Précision moyenne IA", value="96.4%", delta="+2.1% cette année")
with col_kpi4:
    with st.container(border=True):
        st.metric(label="Disponibilité API", value="99.9%", delta="Support 24/7")

st.write("")  # Espacement vertical

# ==============================================================================
# 3. DOMAINES D'EXPERTISE TECHNIQUE (4 PILIERS)
# ==============================================================================
st.markdown("""<h2 style="font-size: 2.5rem;text-align: center; font-weight: bold; color: black; margin-bottom: 5px;">
            🎯 Domaines d'Expertise Technique
        </h2>""", unsafe_allow_html=True)
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
       Nous accompagnons les entreprises de la collecte des données jusqu'au déploiement en production.
    </div>
""", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

with col1:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h4>
                                    🤖 Data Science & ML
                                </h4>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        * Modélisation prédictive & prescriptive
        * Deep Learning, NLP & Computer Vision
        * Feature engineering & optimisation
        * MLOps & mise en production de modèles
        """)

with col2:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h4>
                                    📊 Business Intelligence
                                </h4>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        * Conception de tableaux de bord décisionnels
        * Modélisation Data Warehouse & ETL
        * Définition et suivi des KPIs stratégiques
        * Reporting automatisé (Power BI, Tableau, Streamlit)
        """)

with col3:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h4>
                                    🧮 Connecteurs Intelligents (IA)
                                </h4>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        * Moteurs de calcul formel (SymPy, Algorithme Expert etc.)
        * Simulation & analyse numérique (Machine-Learning/Deep-Learning)
        * Architecture d'APIs haute performance (FastAPI & Docker)
        * Résolution d'équations & optimisation complexe
        """)

with col4:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h4>
                                    💻 Dev Front & Back-End
                                </h4>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        * Architectures Back-End scalables & bases de données
        * Interfaces utilisateurs modernes & réactives
        * Intégration fluide des modèles IA dans le web
        * Sécurisation, tests et déploiement Cloud/Docker
        """)
st.divider()

# ==========================================
# SECTION 4 : À PROPOS & QUESTIONS FRÉQUENTES
# ==========================================
col_about, col_faq = st.columns([1, 1])

with col_about:
    st.header("Pourquoi nous choisir ?")
    st.write("""
        Notre équipe d'ingénieurs combine une maîtrise technique pointue avec une approche orientée résultats. 
        Chaque solution est conçue pour être **rapide, sécurisée et facile à prendre en main** par vos équipes métier.
    """)
    st.info("💡 **Besoin d'une démonstration ?** Contactez notre équipe technique à l'adresse : """
            "rogelasmubiayi@gmail.com | +243 892 862 634")

with col_faq:
    st.header("Questions fréquentes (FAQ)")
    with st.expander("Combien de temps dure le développement d'une application ?"):
        st.write("Un prototype fonctionnel est généralement livré en 1 à 2 semaines. Un déploiement complet en production prend entre 3 et 6 semaines selon la complexité des données.")
    with st.expander("Mes données restent-elles confidentielles ?"):
        st.write("Oui. Toutes nos architectures peuvent être hébergées directement sur vos propres serveurs locaux ou sur un cloud privé sécurisé par clé API.")
    with st.expander("Proposez-vous une formation pour nos équipes ?"):
        st.write("Chaque livraison inclut une documentation complète et une session de formation pratique pour vos administrateurs et utilisateurs.")
st.divider()
# ==============================================================================
# 4. APPROCHE MULTI-SECTORIELLE
#== == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == ==
st.markdown("""<h2 style="font-size: 2.5rem;text-align: center; font-weight: bold; color: black; margin-bottom: 5px;">
            🌍 Adaptabilité Multi-Sectorielle
        </h2>""", unsafe_allow_html=True)

st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
       Mon approche diagnostique des données me permet de m'adapter rapidement aux règles métiers de n'importe quelle industrie :
    </div>
""", unsafe_allow_html=True)
sec1, sec2, sec3 = st.columns(3)
with sec1:
    st.info(
        "🏦 Finance, Assurance & Télécoms\n\nScoring de crédit, détection de fraude, prévision du churn client et tarification dynamique.")
with sec2:
    st.info(
        "🏭 Industrie, Énergie & Logistique\n\nMaintenance prédictive, optimisation de chaînes d'approvisionnement et modélisation physique/numérique.")
with sec3:
    st.info(
        "🏥 Santé, Commerce & Secteur Public\n\nAnalyse épidémiologique, moteurs de recommandation, pilotage budgétaire et aide à la décision.")
st.divider()

#== == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == ==
#5.EXPÉRIENCES PROFESSIONNELLES
#== == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == == ==
st.markdown("""<h2 style="font-size: 2.5rem;text-align: center; font-weight: bold; color: black; margin-bottom: 5px;">
            💼 Parcours & Réalisations Clés
        </h2>""", unsafe_allow_html=True)
with st.expander("📌 Data Scientist & Développeur APIs (IA) Scientifiques — Projet / Entreprise (2024 - jusqu'aujourd'hui)",
                 expanded=True):
    st.markdown("""
* Mission : Conception des plateformes d'aide à la décision intégrant des moteurs de calcul symbolique/numérique et des modèles prédictifs.
* Réalisations :
* Développement d'APIs REST (IA) rapides exposant des modèles de Machine Learning et des solveurs mathématiques.
* Création d'une interface web Full-Stack permettant aux utilisateurs métiers de simuler des scénarios en temps réel.
""")
with st.expander("📌 BI Analyst & Ingénieur Data — Projet / Entreprise (2023 - jusqu'aujourd'hui)"):
    st.markdown("""
* Mission : Structuration des flux de données et déploiement de solutions de Business Intelligence multi-départements.
* Réalisations :
* Automatisation des pipelines ETL réduisant le temps de production des rapports de 60%.
* Conception de tableaux de bord interactifs pour le suivi des performances opérationnelles et financières.
""")
with st.expander("📌 Développeur Full-Stack — Projet / Entreprise (2021 - jusqu'aujourd'hui)"):
    st.markdown("""
* Mission : Développement d'applications web complètes orientées données.
* Réalisations :
* Architecture de bases de données relationnelles et NoSQL.
* Développement des interfaces Front-End et de la logique serveur Back-End.
""")

#--- PIED DE PAGE - --
st.divider()
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
       © Portfolio Exécutif | Data Science & Machine Learning (IA), Business Intelligente & Ingénierie Full-Stack.<br>
            © RHO²-Tech & Solutions | Tous droits réservés - Kinshasa & International
    </div>
""", unsafe_allow_html=True)

