import streamlit as st
import pandas as pd

st.set_page_config(page_title="CRUD Interactif & Modale", layout="wide")

# 1. CSS CIBLÉ SUR LA MODALE ET SES BOUTONS
st.html("""
<style>
    .st-key-form_modale_client {
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        padding: 1.5rem;
        border-radius: 14px;
        border: 1px solid #cbd5e1;
    }
    .st-key-form_modale_client [data-testid="stTextInput"] input,
    .st-key-form_modale_client [data-testid="stNumberInput"] input {
        border-radius: 8px !important;
        border: 1px solid #94a3b8 !important;
    }
    [data-testid="stDialog"] [role="dialog"] {
        border-radius: 18px !important;
        border-top: 5px solid #6d28d9 !important;
    }
</style>
""")

# Données initiales (à remplacer par votre requête SELECT SQLite/PostgreSQL)
if "clients" not in st.session_state:
    st.session_state.clients = pd.DataFrame([
        {"Nom": "Patrick Mutombo", "Téléphone": "+243 900 111 222", "Ville": "Kinshasa", "Segment": "Particulier", "ARPU ($)": 25.0, "Risque": "Aucun"},
        {"Nom": "Sarah Ngalula", "Téléphone": "+243 900 333 444", "Ville": "Lubumbashi", "Segment": "PME / Corporate", "ARPU ($)": 120.0, "Risque": "Retard paiement"},
        {"Nom": "David Tshisekedi", "Téléphone": "+243 900 555 666", "Ville": "Goma", "Segment": "Agent Mobile Money", "ARPU ($)": 85.0, "Risque": "Usage atypique"}
    ])

# 2. FENÊTRE POP-UP POLYVALENTE (CRÉATION OU ÉDITION/SUPPRESSION)
@st.dialog("📋 Fiche Dossier Client", width="large")
def modale_gestion_client(index_ligne=None):
    est_edition = index_ligne is not None
    donnees = st.session_state.clients.iloc[index_ligne] if est_edition else None

    st.caption("Modifiez ou supprimez cet enregistrement." if est_edition else "Saisissez les informations du nouvel abonné.")

    with st.form("form_modale_client", border=False):
        c1, c2 = st.columns(2)
        villes = ["Kinshasa", "Lubumbashi", "Goma", "Matadi"]
        segments = ["Particulier", "PME / Corporate", "Agent Mobile Money"]
        options_risque = ["Aucun", "Retard paiement", "Usage atypique", "Multi-SIM"]

        with c1:
            nom = st.text_input("Nom & Post-nom *", value=donnees["Nom"] if est_edition else "", placeholder="Ex: Jean Kabila")
            idx_ville = villes.index(donnees["Ville"]) if est_edition and donnees["Ville"] in villes else 0
            ville = st.selectbox("Zone géographique", villes, index=idx_ville)

        with c2:
            telephone = st.text_input("Numéro mobile *", value=donnees["Téléphone"] if est_edition else "", placeholder="+243 900 000 000")
            revenu = st.number_input("ARPU mensuel ($)", min_value=0.0, value=float(donnees["ARPU ($)"]) if est_edition else 20.0, step=5.0)

        segment = st.segmented_control(
            "Segment client",
            options=segments,
            default=donnees["Segment"] if est_edition and donnees["Segment"] in segments else "Particulier"
        )

        # Pré-sélection des badges de risque existants
        risques_init = [r.strip() for r in donnees["Risque"].split(",") if r.strip() in options_risque] if est_edition else ["Aucun"]
        risques = st.pills("Indicateurs de vigilance", options=options_risque, selection_mode="multi", default=risques_init)

        st.markdown("<br>", unsafe_allow_html=True)

        # Boutons d'action adaptés au contexte (Création vs Édition/Suppression)
        if est_edition:
            b1, b2, b3 = st.columns([2, 1.5, 1])
            sauvegarder = b1.form_submit_button("💾 Enregistrer les modifications", type="primary", use_container_width=True)
            supprimer = b2.form_submit_button("🗑️ Supprimer le client", use_container_width=True)
            annuler = b3.form_submit_button("Annuler", use_container_width=True)
        else:
            b1, b2 = st.columns([3, 1])
            sauvegarder = b1.form_submit_button("➕ Créer le dossier", type="primary", use_container_width=True)
            supprimer = False
            annuler = b2.form_submit_button("Annuler", use_container_width=True)

        if annuler:
            st.rerun()

        if supprimer and est_edition:
            # Remplacer par DELETE FROM abonnes WHERE id = ?
            st.session_state.clients = st.session_state.clients.drop(index=index_ligne).reset_index(drop=True)
            st.toast("🗑️ Client supprimé de la base.")
            st.rerun()

        if sauvegarder:
            if not nom.strip() or not telephone.strip():
                st.error("⚠️ Le nom et le numéro de téléphone sont obligatoires.")
            else:
                nouvelle_data = {
                    "Nom": nom.strip(),
                    "Téléphone": telephone.strip(),
                    "Ville": ville,
                    "Segment": segment,
                    "ARPU ($)": revenu,
                    "Risque": ", ".join(risques) if risques else "Aucun"
                }
                if est_edition:
                    # Remplacer par UPDATE abonnes SET ... WHERE id = ?
                    for col, val in nouvelle_data.items():
                        st.session_state.clients.at[index_ligne, col] = val
                    st.toast(f"✅ Fiche de {nom} mise à jour !")
                else:
                    # Remplacer par INSERT INTO abonnes ...
                    st.session_state.clients = pd.concat([pd.DataFrame([nouvelle_data]), st.session_state.clients], ignore_index=True)
                    st.toast(f"✅ {nom} ajouté avec succès !")
                st.rerun()

# 3. BARRE D'ACTION ET TABLEAU INTERACTIF
st.markdown("""<h1 style="text-align: center; font-size: 2.5rem; font-weight: bold; color: black; margin-bottom: 2px;">
                        📊 Gestionnaire Interactif — Abonnés & Risques
                    </h1>""", unsafe_allow_html=True)

col_info, col_btn_add, col_btn_edit = st.columns([3, 1, 1])
with col_info:
    st.info("💡 **Astuce :** Cochez une ligne dans le tableau ci-dessous pour modifier ou supprimer le client.")

# Tableau avec sélection de ligne activée
evenement = st.dataframe(
    st.session_state.clients,
    use_container_width=True,
    hide_index=True,
    on_select="rerun",
    selection_mode="single-row",
    key="tableau_clients"
)

# Récupération de l'index de la ligne cochée par l'utilisateur
lignes_selectionnees = evenement.selection.rows

with col_btn_add:
    if st.button("➕ Nouveau Client", type="primary", use_container_width=True):
        modale_gestion_client(index_ligne=None)

with col_btn_edit:
    # Le bouton Éditer/Supprimer s'active uniquement lorsqu'une ligne est cochée
    if st.button("✏️ Éditer / Supprimer", disabled=len(lignes_selectionnees) == 0, use_container_width=True):
        modale_gestion_client(index_ligne=lignes_selectionnees[0])

st.divider()
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
            © RHO²-Tech & Solutions | Tous droits réservés - Kinshasa & International
    </div>
""", unsafe_allow_html=True)