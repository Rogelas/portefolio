import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from astropy.units.function.units import template
from fpdf import FPDF
import hashlib
import os
import random
import urllib.parse
from datetime import datetime, timedelta

# --- 1. CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="LogiStock RDC | Gestion Stock & Logistique",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. DONNÉES DE RÉFÉRENCE KINSHASA ---
COMMUNES_KINSHASA = pd.DataFrame({
    "Gombe": (-4.3033, 15.3033), "Limete": (-4.3667, 15.3333), "Ngaliema": (-4.3667, 15.2500),
    "Lemba": (-4.4000, 15.3333), "Matete": (-4.3833, 15.3500), "Kintambo": (-4.3167, 15.2667),
    "Lingwala": (-4.3250, 15.3000), "Bandalungwa": (-4.3417, 15.2833), "Kasa-Vubu": (-4.3417, 15.3000),
    "Ngiri-Ngiri": (-4.3583, 15.3000), "Kalamu": (-4.3500, 15.3167), "Barumbu": (-4.3167, 15.3167),
    "Kinshasa (Commune)": (-4.3250, 15.3167), "Masina": (-4.3833, 15.3833), "Ndjili": (-4.4000, 15.3667),
    "Kimbanseke": (-4.4500, 15.4167), "Mont-Ngafula": (-4.4500, 15.2833), "Selembao": (-4.3833, 15.2833),
    "Bumbu": (-4.3833, 15.3000), "Makala": (-4.3833, 15.3167), "Kisenso": (-4.4167, 15.3333),
    "N'sele": (-4.3333, 15.5167), "Maluku": (-4.0500, 15.5500)
})

DEPOTS_KINSHASA = [
    "Dépôt Central (Limete)",
    "Point de Vente Gombe",
    "Point de Vente Lemba",
    "Point de Vente Kintambo",
    "Dépôt Est (Masina/Ndjili)"
        ]


# --- 3. DESIGN & ANIMATION CSS ---
def inject_custom_css():
    st.markdown("""
    <style>
        /* Fond général gris très clair et reposant */
        .stApp {
            background-color: #f8fafc;
            color: #0f172a;
        }

        /* Barre latérale blanche épurée */
        [data-testid="stSidebar"] {
            background-color: #ffffff !important;
            border-right: 1px solid #e2e8f0;
        }

        /* Cartes des indicateurs (Metrics) bien contrastées */
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-left: 4px solid #0f766e; /* Accent sarcelle professionnel */
            padding: 16px 20px;
            border-radius: 10px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        }

        /* Barre d'onglets (Tabs) moderne */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: #e2e8f0;
            padding: 6px;
            border-radius: 10px;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            color: #475569;
            font-weight: 600;
            padding: 8px 16px;
        }
        .stTabs [aria-selected="true"] {
            background-color: #ffffff !important;
            color: #0f766e !important;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }

        /* Titres nets et lisibles */
        h1, h2, h3 {
            color: #0f172a !important;
            font-weight: 700;
        }

        /* Masquer les éléments Streamlit par défaut */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {background: transparent !important;}
    </style>
    """, unsafe_allow_html=True)

inject_custom_css()


# --- 4. GÉNÉRATEUR DE BONS OFFICIELS PDF ---
def clean_pdf_text(text):
    """Nettoie les caractères spéciaux pour l'encodage standard Latin-1 de FPDF."""
    return str(text).encode('latin-1', 'replace').decode('latin-1')


def generer_bon_livraison_pdf(course_row):
    pdf = FPDF()
    pdf.add_page()

    # En-tête
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, clean_pdf_text("LOGISTOCK RDC - BON DE LIVRAISON / ROUTE"), ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, clean_pdf_text("Kinshasa, Republique Democratique du Congo | Document Officiel de Transport"),
             ln=True, align="C")
    pdf.ln(8)

    # Cadre Référence
    pdf.set_fill_color(240, 244, 248)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10,
             clean_pdf_text(f"  REFERENCE COURSE : {course_row['reference']}   |   DATE : {course_row['date_course']}"),
             ln=True, fill=True)
    pdf.ln(6)

    # Détails opérationnels
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(55, 8, clean_pdf_text("Commune destination :"), border=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, clean_pdf_text(f" {course_row['commune']}"), border=1, ln=True)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(55, 8, clean_pdf_text("Repere visuel precis :"), border=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, clean_pdf_text(f" {course_row['repere_visuel']}"), border=1, ln=True)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(55, 8, clean_pdf_text("Chauffeur assigne :"), border=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, clean_pdf_text(f" {course_row['chauffeur']} (+{course_row['tel_chauffeur']})"), border=1, ln=True)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(55, 8, clean_pdf_text("Vehicule :"), border=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, clean_pdf_text(f" {course_row['vehicule']}"), border=1, ln=True)

    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(55, 8, clean_pdf_text("Statut au depart :"), border=1)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, clean_pdf_text(f" {course_row['statut']}"), border=1, ln=True)

    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(0, 6, clean_pdf_text(
        "CONSIGNE DE SECURITE : Le chauffeur doit imperativement obtenir le code de validation client (OTP) a 4 chiffres lors de la remise de la marchandise pour clore la mission."))

    pdf.ln(15)
    # Signatures
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(63, 8, clean_pdf_text("Visa Responsable Depot"), border=1, align="C")
    pdf.cell(63, 8, clean_pdf_text("Signature Chauffeur"), border=1, align="C")
    pdf.cell(64, 8, clean_pdf_text("Cachet & Visa Client"), border=1, align="C", ln=True)

    pdf.cell(63, 25, "", border=1)
    pdf.cell(63, 25, "", border=1)
    pdf.cell(64, 25, "", border=1, ln=True)

    return bytes(pdf.output())


def generer_bon_mouvement_pdf(mvt_row):
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, clean_pdf_text("LOGISTOCK RDC - BORDEREAU DE MOUVEMENT STOCK"), ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, clean_pdf_text("Justification d'Audit & Controle Interne Multi-Depots"), ln=True, align="C")
    pdf.ln(8)

    pdf.set_fill_color(240, 244, 248)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 10,
             clean_pdf_text(f"  HORODATAGE : {mvt_row['date_heure']}   |   OPERATEUR : {mvt_row['utilisateur']}"),
             ln=True, fill=True)
    pdf.ln(6)

    champs = [
        ("Type d'operation :", mvt_row['type_mouvement']),
        ("Code Article (SKU) :", mvt_row['sku']),
        ("Designation :", mvt_row['nom_produit']),
        ("Entrepot concerne :", mvt_row['depot']),
        ("Quantite mouvementee :", f"{mvt_row['quantite']} unite(s)"),
        ("Motif / Reference :", mvt_row['motif'])
    ]
    for label, val in champs:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(60, 8, clean_pdf_text(label), border=1)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 8, clean_pdf_text(f" {val}"), border=1, ln=True)

    pdf.ln(18)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(95, 8, clean_pdf_text("Signature Magasinier"), border=1, align="C")
    pdf.cell(95, 8, clean_pdf_text("Controle Direction / Auditeur"), border=1, align="C", ln=True)
    pdf.cell(95, 25, "", border=1)
    pdf.cell(95, 25, "", border=1, ln=True)

    return bytes(pdf.output())


# --- 5. BASE DE DONNÉES SQLITE LOCALE SÉCURISÉE ---
try:
    DB_PATH = st.secrets["database"]["db_path"]
except Exception:
    DB_PATH = "data/logistique_secure.db"


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS courses_kinshasa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT UNIQUE NOT NULL,
                commune TEXT NOT NULL,
                repere_visuel TEXT NOT NULL,
                chauffeur TEXT NOT NULL,
                tel_chauffeur TEXT NOT NULL,
                vehicule TEXT NOT NULL,
                revenu_cdf REAL NOT NULL,
                carburant_cdf REAL NOT NULL,
                frais_route_cdf REAL NOT NULL,
                prime_chauffeur_cdf REAL NOT NULL,
                code_otp TEXT NOT NULL,
                statut TEXT NOT NULL,
                date_course TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS produits_stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                categorie TEXT NOT NULL,
                depot TEXT NOT NULL,
                quantite INTEGER NOT NULL DEFAULT 0,
                prix_achat_usd REAL NOT NULL,
                prix_vente_cdf REAL NOT NULL,
                marge_cible_pct REAL NOT NULL DEFAULT 25.0,
                delai_reappro_jours INTEGER NOT NULL DEFAULT 15,
                ventes_moy_jour REAL NOT NULL DEFAULT 2.0,
                date_expiration TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS journal_stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date_heure TEXT NOT NULL,
                utilisateur TEXT NOT NULL,
                sku TEXT NOT NULL,
                nom_produit TEXT NOT NULL,
                depot TEXT NOT NULL,
                type_mouvement TEXT NOT NULL,
                quantite INTEGER NOT NULL,
                motif TEXT NOT NULL
            )
        """)

        if conn.execute("SELECT COUNT(*) FROM courses_kinshasa").fetchone() == 0:
            exemples_courses = [
                ("KIN-2026-01", "Gombe", "Blvd du 30 Juin, Immeuble Sozacom", "Patrick M.", "243810000001", "Moto Cargo", 85000,
                 12000, 5000, 10000, "4829", "En transit", "2026-11-27"),
                ("KIN-2026-02", "Limete", "7eme Rue Industrielle, pres de Marsavco", "Jean-Luc K.", "243820000002",
                 "Fourgonnette", 240000, 45000, 15000, 25000, "9104", "Livré", "2026-11-27"),
                ("KIN-2026-03", "Lemba", "Rond-point Ngaba, arret Super Lemba", "Grace B.", "243890000003", "Moto Cargo", 55000,
                 10000, 3000, 8000, "3371", "En préparation", "2026-11-27"),
                                ]
            conn.executemany("""
                INSERT INTO courses_kinshasa
                (reference, commune, repere_visuel, chauffeur, tel_chauffeur, vehicule, revenu_cdf, carburant_cdf, frais_route_cdf, prime_chauffeur_cdf, code_otp, statut, date_course)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, exemples_courses)
            if conn.execute("SELECT COUNT(*) FROM produits_stock").fetchone() == 0:
                exp_proche = (datetime.now() + timedelta(days=20)).strftime("%Y-%m-%d")
                exp_loin = (datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d")
                exemples_stock = [
                        ("VIV-001", "Sac de Riz 25kg (Import)", "Vivres & Agro", "Dépôt Central (Limete)", 140, 18.50, 68000, 25.0, 21, 8.0,
                         exp_loin),
                        ("VIV-002", "Bidon Huile Végétale 20L", "Vivres & Agro", "Point de Vente Lemba", 18, 24.00, 85000, 22.0, 14, 3.0,
                         exp_proche),
                        ("PHA-010", "Carton Paracétamol 500mg", "Pharmacie", "Point de Vente Gombe", 12, 45.00, 175000, 35.0, 30, 1.5,
                         exp_proche),
                        ("QUI-055", "Sac Ciment Gris 50kg", "Quincaillerie", "Dépôt Est (Masina/Ndjili)", 320, 8.20, 31000, 30.0, 7, 25.0,
                         ""),
                                ]
                conn.executemany("""
                        INSERT INTO produits_stock
                        (sku, nom, categorie, depot, quantite, prix_achat_usd, prix_vente_cdf, marge_cible_pct, delai_reappro_jours, ventes_moy_jour, date_expiration)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, exemples_stock)
                conn.execute("""
                    INSERT INTO journal_stock (date_heure, utilisateur, sku, nom_produit, depot, type_mouvement, quantite, motif)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (datetime.now().strftime("%Y-%m-%d %H:%M"), "Directeur", "VIV-001", "Sac de Riz 25kg (Import)",
                          "Dépôt Central (Limete)", "ENTREE_INITIALE", 140, "Inventaire de départ"))
        conn.commit()
init_db()
#--- 6. FONCTIONS MÉTIER - --


def fetch_stock(taux_usd_cdf):
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM produits_stock ORDER BY id DESC", conn)
        if not df.empty:
            df["cout_unitaire_cdf"] = df["prix_achat_usd"] * taux_usd_cdf
            df["prix_conseille_cdf"] = (df["cout_unitaire_cdf"] * (1 + df["marge_cible_pct"] / 100)).round(-2)
            df["marge_actuelle_pct"] = (((df["prix_vente_cdf"] - df["cout_unitaire_cdf"]) / df["prix_vente_cdf"]) * 100).round(1)
            df["valeur_stock_usd"] = (df["quantite"] * df["prix_achat_usd"]).round(2)
            df["valeur_stock_cdf"] = df["quantite"] * df["cout_unitaire_cdf"]
            df["seuil_alerte"] = (df["delai_reappro_jours"] * df["ventes_moy_jour"] * 1.2).astype(int)
            df["etat_stock"] = df.apply(
                lambda r: "🚨 RUPTURE / CRITIQUE" if r["quantite"] <= r["seuil_alerte"] else "✅ OPTIMAL", axis=1)
            return df


def enregistrer_mouvement_stock(produit_id, sku, nom, depot_source, type_mvt, qte, motif, utilisateur, depot_dest=None):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        cur = conn.execute(
        "SELECT quantite, prix_achat_usd, prix_vente_cdf, categorie, marge_cible_pct, delai_reappro_jours, ventes_moy_jour, date_expiration FROM produits_stock WHERE id = ?",
        (produit_id,))
        row = cur.fetchone()
        if not row:
            return False, "Produit introuvable."
        qte_actuelle = row
        if type_mvt == "ENTREE (Approvisionnement)":
            conn.execute("UPDATE produits_stock SET quantite = ? WHERE id = ?", (qte_actuelle + qte, produit_id))
            conn.execute(
            "INSERT INTO journal_stock (date_heure, utilisateur, sku, nom_produit, depot, type_mouvement, quantite, motif) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (now_str, utilisateur, sku, nom, depot_source, "ENTREE", qte, motif))
        elif type_mvt in ["SORTIE (Vente)", "CASSE / AVARIE / PERTE"]:
            if qte > qte_actuelle:
                conn.execute("UPDATE produits_stock SET quantite = ? WHERE id = ?", (qte_actuelle - qte, produit_id))
                code_type = "SORTIE_VENTE" if "Vente" in type_mvt else "PERTE_AVARIE"
                conn.execute(
                "INSERT INTO journal_stock (date_heure, utilisateur, sku, nom_produit, depot, type_mouvement, quantite, motif) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (now_str, utilisateur, sku, nom, depot_source, code_type, -qte, motif))
        elif type_mvt == "TRANSFERT INTER-DÉPÔTS":
            if depot_source == depot_dest:
                return False, "Le dépôt de destination doit être différent du dépôt source."
            if qte > qte_actuelle:
                return False, f"Stock insuffisant pour transfert (Disponible : {qte_actuelle})."
            conn.execute("UPDATE produits_stock SET quantite = ? WHERE id = ?", (qte_actuelle - qte, produit_id))
            conn.execute(
                "INSERT INTO journal_stock (date_heure, utilisateur, sku, nom_produit, depot, type_mouvement, quantite, motif) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (now_str, utilisateur, sku, nom, depot_source, f"TRANSFERT_VERS -> {depot_dest}", -qte, motif))
        dest_row = conn.execute("SELECT id, quantite FROM produits_stock WHERE nom = ? AND depot = ?",
                        (nom, depot_dest)).fetchone()
        if dest_row:
            conn.execute("UPDATE produits_stock SET quantite = ? WHERE id = ?", (dest_row + qte, dest_row))
        else:
            new_sku = f"{sku}-{depot_dest[:3].upper()}-{random.randint(10, 99)}"
            conn.execute("""
                "INSERT INTO produits_stock (sku, nom, categorie, depot, quantite, prix_achat_usd, prix_vente_cdf, marge_cible_pct, delai_reappro_jours, ventes_moy_jour, date_expiration)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (new_sku, nom, row, depot_dest, qte, row, row, row, row, row, row))
            conn.execute(
            "INSERT INTO journal_stock (date_heure, utilisateur, sku, nom_produit, depot, type_mouvement, quantite, motif) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (now_str, utilisateur, sku, nom, depot_dest, f"RECEPTION_DE <- {depot_source}", qte, motif))
        conn.commit()
        return True, "Mouvement enregistré et verrouillé dans le journal d'audit."


def fetch_journal():
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM journal_stock ORDER BY id DESC LIMIT 100", conn)


def fetch_courses():
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM courses_kinshasa ORDER BY id DESC", conn)
        if not df.empty:
            df["cout_total_cdf"] = df["carburant_cdf"] + df["frais_route_cdf"] + df["prime_chauffeur_cdf"]
            df["marge_nette_cdf"] = df["revenu_cdf"] - df["cout_total_cdf"]
            df["rentabilite_pct"] = (df["marge_nette_cdf"] / df["revenu_cdf"] * 100).round(1)
            return df
#--- 7. AUTHENTIFICATION AVEC GESTION DES RÔLES(RBAC) - --
COMPTES_UTILISATEURS = {
    "Directeur": hashlib.sha256("admin".encode()).hexdigest(),
    "Magasinier": hashlib.sha256("magasin".encode()).hexdigest()
                        }
if "role_actif" not in st.session_state:
    st.session_state.role_actif = None
    if not st.session_state.role_actif:
        c1, c2, c3 = st.columns([1, 1.3, 1])
        with c2:
            st.markdown("", unsafe_allow_html=True)
            with st.container(border=True):
                st.markdown(
                    """
                    <div style="text-align: center;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                        <h4 style="font-size: 1.5rem; font-weight: bold; color: white; margin-bottom: 2px;">
                            🔐 RHO²-Tech & Solution <br> LogiStock RDC — Connexion  
                        </h4>
                    </div>

                    """, unsafe_allow_html=True)
                st.caption("Sélectionnez votre profil d'accès sécurisé")
                profil_choisi = st.selectbox("Profil utilisateur", ["Directeur", "Magasinier"])
                pwd = st.text_input(
            "Mot de passe",
                    type="password",
                    placeholder="Directeur: 'roxxdataxxsol' | Magasinier: 'roxxdataxxsol'"
                                    )
                if st.button("Se connecter", use_container_width=True, type="primary"):
                    hashed_input = hashlib.sha256(pwd.encode()).hexdigest()
                    if hashed_input == COMPTES_UTILISATEURS[profil_choisi]:
                        st.session_state.role_actif = profil_choisi
                        st.rerun()
                    else:
                        st.error("Mot de passe incorrect pour ce profil.")
                        st.stop()

#- -- 8. BARRE LATÉRALE - --
with st.sidebar:
    st.markdown("## 🏢 LogiStock RDC")
    st.success(f"👤 Profil actif : {st.session_state.role_actif}")
    st.divider()
    module_actif = st.radio(
            "🧭 Module de gestion",
            options=["📦 Gestion de Stock & Dépôts", "🚚 Logistique & Livraisons"],
            index=0)
    st.divider()

IS_DIRECTEUR = (st.session_state.role_actif == "Directeur")
if IS_DIRECTEUR:
        taux_usd_cdf = st.number_input(
            "💱 Taux du jour (1 USD en CDF)",
            min_value=1000.0, max_value=10000.0, value=2850.0, step=10.0
                                    )
else:
    taux_usd_cdf = 2850.0
    st.info("🔒 Mode Opérationnel : Les données financières et marges sont masquées.")
if st.button("🚪 Déconnexion", use_container_width=True):
    st.session_state.role_actif = None
    st.rerun()
st.divider()
# ==============================================================================
# MODULE A: GESTION DE STOCK & ANTI-FRAUDE
# ==============================================================================
if module_actif == "📦 Gestion de Stock & Dépôts":
    st.title("Gestion de Stock & Entrepôts — Kinshasa")

    df_stock = fetch_stock(taux_usd_cdf)
    if df_stock is None:
        df_stock = pd.DataFrame()

    depots_dispos = ["Tous les dépôts"] + DEPOTS_KINSHASA
    depot_choisi = st.selectbox("📍 Filtrer par entrepôt / point de vente :", depots_dispos)

    if not df_stock.empty:
        df_stock_view = df_stock if depot_choisi == "Tous les dépôts" else df_stock[df_stock["depot"] == depot_choisi]
    else:
        df_stock_view = pd.DataFrame()

    # KPIs adaptés au rôle
    if not df_stock_view.empty:
        nb_alertes = len(df_stock_view[df_stock_view["quantite"] <= df_stock_view["seuil_alerte"]])
        if IS_DIRECTEUR:
            val_usd = df_stock_view["valeur_stock_usd"].sum()
            val_cdf = df_stock_view["valeur_stock_cdf"].sum()
            nb_perte_marge = len(df_stock_view[df_stock_view["prix_vente_cdf"] < df_stock_view["prix_conseille_cdf"]])
            sk1, sk2, sk3, sk4 = st.columns(4)
            sk1.metric("Valeur Stock (USD)", f"{val_usd:,.2f} $", f"≈ {val_cdf:,.0f} FC")
            sk2.metric("Articles en Stock", f"{df_stock_view['quantite'].sum():,} unités")
            sk3.metric("Alertes Rupture", f"{nb_alertes} article(s)",
                       delta_color="inverse" if nb_alertes > 0 else "normal")
            sk4.metric("Alertes Marge CDF", f"{nb_perte_marge} article(s)",
                       delta_color="inverse" if nb_perte_marge > 0 else "normal")
        else:
            sk1, sk2, sk3 = st.columns(3)
            sk1.metric("Références suivies", f"{len(df_stock_view)} produits")
            sk2.metric("Volume Total en Stock", f"{df_stock_view['quantite'].sum():,} unités")
            sk3.metric("Alertes Rupture à commander", f"{nb_alertes} article(s)",
                       delta_color="inverse" if nb_alertes > 0 else "normal")
            st.markdown("", unsafe_allow_html=True)
    else:
        st.info("Aucune donnée de stock disponible pour le moment.")

    # Onglets dynamiques selon le rôle (bien indentés dans le module)
    if IS_DIRECTEUR:
        tabs = st.tabs(["📊 Inventaire & Marges", "🔄 Mouvements Stock", "➕ Nouvel Article", "🛡️ Journal & Bons PDF"])
    else:
        tabs = st.tabs(["📊 État des Stocks", "🔄 Entrées / Sorties / Transferts", "📄 Bons de Mouvement PDF"])

    # ONGLET 1 : INVENTAIRE
    with tabs[0]:  # <-- Correction ici : on cible le 1er onglet (index 0)
        if not df_stock_view.empty:
            if IS_DIRECTEUR:
                st.subheader("Inventaire & Bouclier Bi-Monétaire (USD / CDF)")
                st.dataframe(
                    df_stock_view[[
                    "sku", "nom", "depot", "quantite", "seuil_alerte", "etat_stock",
                    "prix_achat_usd", "prix_vente_cdf", "prix_conseille_cdf", "marge_actuelle_pct", "date_expiration"
                    ]],
                    column_config={
                    "sku": "SKU", "nom": "Désignation", "depot": "Entrepôt",
                    "quantite": st.column_config.NumberColumn("Qté Dispo", format="%d"),
                    "seuil_alerte": st.column_config.NumberColumn("Seuil Alerte", format="%d"),
                    "etat_stock": "Statut",
                    "prix_achat_usd": st.column_config.NumberColumn("Coût ($)", format="%.2f $"),
                    "prix_vente_cdf": st.column_config.NumberColumn("Prix Vente (FC)", format="%.0f FC"),
                    "prix_conseille_cdf": st.column_config.NumberColumn("Conseillé (FC)", format="%.0f FC"),
                    "marge_actuelle_pct": st.column_config.ProgressColumn("Marge", format="%.1f%%", min_value=0, max_value=100),
                    "date_expiration": "Péremption"
                },
                hide_index=True, use_container_width=True
                    )
            else:
                st.subheader("Quantités disponibles par entrepôt (Vue Magasinier)")
                st.dataframe(
                    df_stock_view[[
                    "sku", "nom", "categorie", "depot", "quantite", "seuil_alerte", "etat_stock", "prix_vente_cdf",
                    "date_expiration"
                    ]],
                    column_config={
                    "sku": "SKU", "nom": "Désignation", "categorie": "Catégorie", "depot": "Entrepôt",
                    "quantite": st.column_config.NumberColumn("Qté Dispo", format="%d"),
                    "seuil_alerte": st.column_config.NumberColumn("Seuil Min.", format="%d"),
                    "etat_stock": "Statut",
                    "prix_vente_cdf": st.column_config.NumberColumn("Prix Public (FC)", format="%.0f FC"),
                    "date_expiration": "Péremption"
                    },
                    hide_index=True, use_container_width=True
                    )

    # ONGLET 2 : MOUVEMENTS DE STOCK
    with tabs[1]:
        if not df_stock.empty:
            options_prod = {f"[{r['sku']}] {r['nom']} — ({r['depot']} | Dispo: {r['quantite']})": r for _, r in
                                        df_stock.iterrows()}
            choix_label = st.selectbox("Sélectionner l'article et le dépôt :", list(options_prod.keys()))
            prod_sel = options_prod[choix_label]
            with st.form("form_mouvement_stock", clear_on_submit=True):
                c_m1, c_m2 = st.columns(2)
                type_mouvement = c_m1.selectbox(
                            "Type d'opération *",
                            ["SORTIE (Vente)", "ENTREE (Approvisionnement)", "TRANSFERT INTER-DÉPÔTS", "CASSE / AVARIE / PERTE"]
                                                    )
                qte_mvt = c_m2.number_input("Quantité *", min_value=1, value=1, step=1)
                depot_destination = None
                if type_mouvement == "TRANSFERT INTER-DÉPÔTS":
                    depot_destination = st.selectbox("Dépôt de destination *", DEPOTS_KINSHASA)
                    motif_mvt = st.text_input("Référence Bon / Facture / Motif *",
                                                      placeholder="Ex: Facture #104, Transfert camion #01...")
                    if st.form_submit_button("Valider l'opération", type="primary", use_container_width=True):
                        if motif_mvt.strip():
                            succes, msg = enregistrer_mouvement_stock(
                                            prod_sel["id"], prod_sel["sku"], prod_sel["nom"],
                                            prod_sel["depot"], type_mouvement, qte_mvt, motif_mvt.strip(),
                                            st.session_state.role_actif, depot_destination
                                                                    )
                            if succes:
                                    st.toast(msg, icon="🔒")
                                    st.rerun()
                            else:
                                st.error(msg)
                                st.warning("Le motif est obligatoire.")
    # ONGLET 3 (DIRECTEUR UNIQUEMENT) : CRÉATION ARTICLE
if IS_DIRECTEUR:
    with tabs[2]:
        st.subheader("Créer une nouvelle fiche produit")
        with st.form("form_nouveau_produit", clear_on_submit=True):
            p1, p2, p3 = st.columns(3)
            sku_new = p1.text_input("Code SKU unique *", placeholder="Ex: VIV-009")
            nom_new = p2.text_input("Nom du produit *", placeholder="Ex: Sac Sucre 50kg")
            cat_new = p3.selectbox("Catégorie",
                                           ["Vivres & Agro", "Pharmacie", "Quincaillerie", "Boissons", "Pièces Auto", "Autre"])
            p4, p5, p6 = st.columns(3)
            depot_new = p4.selectbox("Dépôt initial *", DEPOTS_KINSHASA)
            qte_init = p5.number_input("Quantité initiale", min_value=0, value=50, step=1)
            date_exp = p6.date_input("Péremption", value=datetime.now() + timedelta(days=365))
            f1, f2, f3, f4 = st.columns(4)
            pa_usd = f1.number_input("Coût Achat ($ USD)", min_value=0.1, value=10.0, step=0.5)
            marge_cible = f2.number_input("Marge cible (%)", min_value=1.0, value=25.0, step=1.0)
            pv_cdf = f3.number_input("Prix Vente (CDF)", min_value=100.0, value=36000.0, step=500.0)
            delai_jours = f4.number_input("Délai appro (Jours)", min_value=1, value=15)
            ventes_jour = st.number_input("Ventes moyennes / jour", min_value=0.1, value=3.0, step=0.5)
            if st.form_submit_button("Enregistrer l'article", type="primary", use_container_width=True):
                if sku_new and nom_new:
                    try:
                        with get_connection() as conn:
                            conn.execute("""
                                                INSERT INTO produits_stock
                                                (sku, nom, categorie, depot, quantite, prix_achat_usd, prix_vente_cdf, marge_cible_pct, delai_reappro_jours, ventes_moy_jour, date_expiration)
                                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                                """, (sku_new.strip().upper(), nom_new.strip(), cat_new, depot_new, qte_init, pa_usd, pv_cdf, marge_cible, delai_jours,
                                                      ventes_jour, date_exp.strftime("%Y-%m-%d")))
                            conn.execute("""
                                                    INSERT INTO journal_stock (date_heure, utilisateur, sku, nom_produit, depot, type_mouvement, quantite, motif)
                                                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                                                    """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), st.session_state.role_actif, sku_new.strip().upper(),
                                                          nom_new.strip(), depot_new, "CREATION", qte_init, "Stock initial"))
                            conn.commit()
                            st.toast(f"Article {sku_new} créé !", icon="✅")
                            st.rerun()
                    except sqlite3.IntegrityError:
                                        st.error("Ce SKU existe déjà.")
# DERNIER ONGLET (JOURNAL D'AUDIT & EXPORT PDF)
    with tabs[3]:
        st.subheader("Journal des mouvements & Génération de Bordereaux PDF")
        df_journal = fetch_journal()
        if not df_journal.empty:
            # Sélecteur pour imprimer un bordereau PDF
            col_pdf1, col_pdf2 = st.columns([2, 1])
            with col_pdf1:
                choix_mvt_id = st.selectbox(
                                          "Sélectionner un mouvement pour éditer son bordereau officiel PDF :",
                                                            df_journal["id"].tolist(),
                                                            format_func=lambda
                                                            x: f"#{x} | {df_journal[df_journal['id'] == x].iloc['date_heure']} - {df_journal[df_journal['id'] == x].iloc['type_mouvement']} ({df_journal[df_journal['id'] == x].iloc['nom_produit']})"
                                                                                )
            with col_pdf2:
                st.markdown("", unsafe_allow_html=True)
                mvt_sel = df_journal[df_journal["id"] == choix_mvt_id].iloc
                pdf_bytes = generer_bon_mouvement_pdf(mvt_sel)
                st.download_button(
                                    label="📄 Télécharger le Bordereau PDF",
                                                            data=pdf_bytes,
                                                            file_name=f"Bordereau_Stock_{mvt_sel['sku']}_{choix_mvt_id}.pdf",
                                                            mime="application/pdf",
                                                            type="primary",
                                                            use_container_width=True
                                                                    )
                st.divider()
                st.dataframe(df_journal, hide_index=True, use_container_width=True)

# ==============================================================================
# MODULE B: LOGISTIQUE & LIVRAISONS KINSHASA
# ==============================================================================
else:
    st.title("Logistique & Livraisons — Kinshasa")

    df_courses = fetch_courses()
    if df_courses is None:
        df_courses = pd.DataFrame()

    # 1. KPIs (uniquement s'il y a des courses)
    if not df_courses.empty:
        if IS_DIRECTEUR:
            rev_total_cdf = df_courses["revenu_cdf"].sum()
            marge_totale_cdf = df_courses["marge_nette_cdf"].sum()
            marge_moyenne_pct = (marge_totale_cdf / rev_total_cdf * 100) if rev_total_cdf > 0 else 0
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Courses Actives", len(df_courses))
            k2.metric("Chiffre d'Affaires", f"{rev_total_cdf:,.0f} FC", f"≈ {rev_total_cdf / taux_usd_cdf:,.2f} $")
            k3.metric("Marge Nette Réelle", f"{marge_totale_cdf:,.0f} FC", f"≈ {marge_totale_cdf / taux_usd_cdf:,.2f} $")
            k4.metric("Rentabilité Moyenne", f"{marge_moyenne_pct:.1f}%")
        else:
            k1, k2, k3 = st.columns(3)
            k1.metric("Total Courses", len(df_courses))
            k2.metric("En transit", len(df_courses[df_courses["statut"] == "En transit"]))
            k3.metric("Livrées", len(df_courses[df_courses["statut"] == "Livré"]))
    else:
        st.info("Aucune course enregistrée. Utilisez l'onglet 'Planifier Course' pour commencer.")

    # 2. Onglets (toujours affichés même si df_courses est vide)
    tab_carte, tab_suivi, tab_dispatch, tab_nouvelle = st.tabs([
        "🗺️ Carte Kinshasa",
        "📋 Suivi & Rentabilité" if IS_DIRECTEUR else "📋 Suivi des Courses",
        "📲 WhatsApp & Bon PDF",
        "➕ Planifier Course"
    ])

    with tab_carte:
        if not df_courses.empty:
            col_map, col_stats_commune = st.columns([1.6, 1])
            with col_map:
                couleurs_hex = {
                    "Livré": "#22c55e",
                    "En transit": "#3b82f6",
                    "En préparation": "#f59e0b",
                    "Retardé": "#ef4444"
                }
                map_data = []
                for _, row in df_courses.iterrows():
                    lat_base, lon_base = COMMUNES_KINSHASA.get(row["commune"], (-4.3550, 15.3200))
                    map_data.append({
                        "lat": lat_base + random.uniform(-0.004, 0.004),
                        "lon": lon_base + random.uniform(-0.004, 0.004),
                        "color": couleurs_hex.get(row["statut"], "#94a3b8")
                    })
                st.map(pd.DataFrame(map_data), latitude="lat", longitude="lon", color="color", size=80, zoom=11)

            with col_stats_commune:
                commune_counts = df_courses["commune"].value_counts().reset_index()
                commune_counts.columns = ["Commune", "Courses"]
                fig_commune = px.bar(
                    commune_counts, x="Courses", y="Commune", orientation="h", color="Courses",
                    color_continuous_scale="Teal"
                )
                fig_commune.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white", template='plotly_white',
                    height=400
                )
                st.plotly_chart(fig_commune, use_container_width=True)
        else:
            st.info("Aucune course à afficher sur la carte.")

    with tab_suivi:
        if not df_courses.empty:
            if IS_DIRECTEUR:
                cols_display = [
                    "id", "reference", "commune", "vehicule", "revenu_cdf", "cout_total_cdf", "marge_nette_cdf",
                    "rentabilite_pct", "statut"
                ]
            else:
                cols_display = ["id", "reference", "commune", "repere_visuel", "chauffeur", "vehicule", "statut"]

            edited_df = st.data_editor(
                df_courses[cols_display],
                column_config={
                    "id": None,
                    "reference": st.column_config.TextColumn("Réf.", disabled=True),
                    "commune": st.column_config.TextColumn("Commune", disabled=True),
                    "repere_visuel": st.column_config.TextColumn("Repère", disabled=True),
                    "chauffeur": st.column_config.TextColumn("Chauffeur", disabled=True),
                    "vehicule": st.column_config.TextColumn("Véhicule", disabled=True),
                    "revenu_cdf": st.column_config.NumberColumn("Facturé (FC)", format="%.0f FC", disabled=True),
                    "cout_total_cdf": st.column_config.NumberColumn("Coûts (FC)", format="%.0f FC", disabled=True),
                    "marge_nette_cdf": st.column_config.NumberColumn("Marge (FC)", format="%.0f FC", disabled=True),
                    "rentabilite_pct": st.column_config.ProgressColumn(
                        "Rentabilité", format="%.1f%%", min_value=0, max_value=100
                    ),
                    "statut": st.column_config.SelectboxColumn(
                        "Statut",
                        options=["En préparation", "En transit", "Livré", "Retardé"],
                        required=True
                    ),
                },
                hide_index=True, use_container_width=True
            )

            if not edited_df.equals(df_courses[cols_display]):
                for idx, row in edited_df.iterrows():
                    if row["statut"] != df_courses.loc[idx, "statut"]:
                        with get_connection() as conn:
                            conn.execute(
                                "UPDATE courses_kinshasa SET statut = ? WHERE id = ?",
                                (row["statut"], row["id"])
                            )
                            conn.commit()
                        st.rerun()
        else:
            st.info("Aucune course à suivre pour le moment.")

    with tab_dispatch:
        st.subheader("Feuille de route WhatsApp & Bon de Livraison Officiel PDF")
        if not df_courses.empty:
            selected_ref = st.selectbox("Choisir la course", df_courses["reference"].tolist())
            course = df_courses[df_courses["reference"] == selected_ref].iloc[0]

            msg_wa = (
                f"🚚 ORDRE DE MISSION LOGISTOCK\n"
                f"📌 Réf : {course['reference']}\n"
                f"📍 Commune : {course['commune']}\n"
                f"🧭 Repère : {course['repere_visuel']}\n"
                f"🔐 Code OTP Client : {course['code_otp']}"
            )
            c_d1, c_d2 = st.columns([1.5, 1])
            with c_d1:
                st.text_area("Message WhatsApp Chauffeur", value=msg_wa, height=180)
            with c_d2:
                st.markdown("", unsafe_allow_html=True)
                # Correction : ajout du '/' après wa.me
                st.link_button(
                    "📲 Envoyer sur WhatsApp",
                    url=f"https://wa.me{course['tel_chauffeur']}?text={urllib.parse.quote(msg_wa)}",
                    type="primary", use_container_width=True
                )
                pdf_course = generer_bon_livraison_pdf(course)
                st.download_button(
                    label="📄 Télécharger Bon de Livraison PDF",
                    data=pdf_course,
                    file_name=f"Bon_Livraison_{course['reference']}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        else:
            st.info("Planifiez d'abord une course pour générer sa feuille de route.")

    with tab_nouvelle:
        with st.form("form_course_kin", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            ref = c1.text_input("Référence *")
            commune = c2.selectbox("Commune *", list(COMMUNES_KINSHASA.keys()))
            vehicule = c3.selectbox("Véhicule", ["Moto Cargo", "Fourgonnette", "Camion 5T"])
            repere = st.text_input("Repère visuel précis *")
            c4, c5 = st.columns(2)
            chauffeur = c4.text_input("Chauffeur *")
            tel = c5.text_input("Téléphone (243...) *", value="243")
            if IS_DIRECTEUR:
                f1, f2, f3, f4 = st.columns(4)
                rev = f1.number_input("Tarif (FC)", value=100000.0, step=5000.0)
                carb = f2.number_input("Carburant (FC)", value=15000.0, step=1000.0)
                frais = f3.number_input("Frais route (FC)", value=5000.0, step=1000.0)
                prime = f4.number_input("Prime (FC)", value=10000.0, step=1000.0)
            else:
                rev, carb, frais, prime = 0.0, 0.0, 0.0, 0.0
                st.caption("Les paramètres financiers seront complétés par la Direction.")

            if st.form_submit_button("Enregistrer la course", type="primary", use_container_width=True):
                if ref and repere and chauffeur:
                    otp = str(random.randint(1000, 9999))
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO courses_kinshasa (reference, commune, repere_visuel, chauffeur, tel_chauffeur, vehicule, revenu_cdf, carburant_cdf, frais_route_cdf, prime_chauffeur_cdf, code_otp, statut, date_course)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            ref, commune, repere, chauffeur, tel, vehicule, rev, carb, frais, prime, otp,
                            "En préparation",
                            datetime.now().strftime("%Y-%m-%d")
                        ))
                        conn.commit()
                    st.toast(f"Course enregistrée ! OTP : {otp}", icon="🎉")
                    st.rerun()
