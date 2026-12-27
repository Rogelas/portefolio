import streamlit as st
#
import pandas as pd
#
import plotly.express as px
#
import io

# Configuration de la page
st.set_page_config(page_title="Dashboard BI - Télécom", page_icon="📊", layout="wide")


# Chargement des données
@st.cache_data
def charger_donnees():
    df = pd.read_parquet("data_telecom.parquet")
    df["Total_Facture"] = pd.to_numeric(df["Total_Facture"], errors="coerce").fillna(0)
    df["Profil_Senior"] = df["Senior"].map({1: "Senior", 0: "Non-Senior"}).fillna("Inconnu")
    return df


# Fonction de conversion en Excel (en mémoire)
@st.cache_data
def convertir_en_excel(dataframe):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name="Donnees_Filtrees")
    return output.getvalue()


df = charger_donnees()

# --- BARRE LATÉRALE (FILTRES & EXPORT) ---
st.sidebar.header("🎛️ Filtres Globaux")

contrat_filtre = st.sidebar.multiselect(
    "Type de Contrat",
    options=df["Type_Contrat"].unique(),
    default=df["Type_Contrat"].unique()
)

internet_filtre = st.sidebar.multiselect(
    "Service Internet",
    options=df["Service_Internet"].unique(),
    default=df["Service_Internet"].unique()
)

paiement_filtre = st.sidebar.multiselect(
    "Mode de Paiement",
    options=df["Mode_Paiement"].unique(),
    default=df["Mode_Paiement"].unique()
)

df_filtre = df[
    (df["Type_Contrat"].isin(contrat_filtre)) &
    (df["Service_Internet"].isin(internet_filtre)) &
    (df["Mode_Paiement"].isin(paiement_filtre))
    ]

# Préparation des fichiers d'exportation
csv_data = df_filtre.to_csv(index=False, sep=";").encode("utf-8-sig")
excel_data = convertir_en_excel(df_filtre)

st.sidebar.divider()
st.sidebar.header("📥 Exporter les données")
st.sidebar.caption(f"{len(df_filtre)} lignes sélectionnées")

st.sidebar.download_button(
    label="📄 Télécharger en CSV",
    data=csv_data,
    file_name="export_telecom_filtre.csv",
    mime="text/csv",
    use_container_width=True
)

st.sidebar.download_button(
    label="📊 Télécharger en Excel (.xlsx)",
    data=excel_data,
    file_name="export_telecom_filtre.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True
)

# --- EN-TÊTE ET KPIs ---
st.markdown(
    """
    <div style="text-align: center; margin-bottom: 20px; ">
        <h1 style="font-size: 2.5rem; font-weight: bold; color: #1E293B; margin-bottom: 5px;">
             📊 TABLEAU DE BORD BI <br>   Analyse Télécom 
        </h1>
    </div>

    """,unsafe_allow_html=True
)
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(345deg,#5B82F6,#3E5A8A 0% 100%);">
      Pilotage de la Performance Commerciale et Désabonnement Client (Churn)
    </div>
""", unsafe_allow_html=True)
st.divider()

col_1, col_2, col_3,col_4 = st.columns(4)
total_clients = len(df_filtre)
taux_churn = (df_filtre["Desabonnement"].isin(["Yes", "Oui", 1]).mean() * 100) if total_clients > 0 else 0
revenu_mensuel = df_filtre["Frais_Mensuels"].sum()
anciennete_moy = df_filtre["Anciennete_Mois"].mean() if total_clients > 0 else 0

col_1.metric("👥 Total Clients", f"{total_clients:,}".replace(",", " "))
col_2.metric("⚠️ Taux de Désabonnement", f"{taux_churn:.1f} %")
col_3.metric("💰 Revenu Mensuel (MRR)", f"{revenu_mensuel:,.2f} $".replace(",", " "))
col_4.metric("⏳ Ancienneté Moyenne", f"{anciennete_moy:.1f} mois")

st.divider()

# --- CRÉATION DES ONGLETS THÉMATIQUES ---
tab_general, tab_demo, tab_finance = st.tabs([
    "📋 Services & Contrats",
    "👥 Démographie",
    "💰 Finances & Facturation"
])

# ==========================================
# ONGLET 1 : SERVICES & CONTRATS
# ==========================================
with tab_general:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""       
                    <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                    Désabonnement par Type de Contrat
                    </h3>
                    """"", unsafe_allow_html=True)
        fig_contrat = px.histogram(
            df_filtre, x="Type_Contrat", color="Desabonnement",
            barmode="group", text_auto=True,
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        st.plotly_chart(fig_contrat, use_container_width=True)

    with c2:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Impact des Services Internet sur le Churn
                        </h3>
                        """"", unsafe_allow_html=True)
        fig_internet = px.histogram(
            df_filtre, x="Service_Internet", color="Desabonnement",
            barnorm="percent", text_auto=".1f",
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        fig_internet.update_yaxes(title_text="Pourcentage (%)")
        st.plotly_chart(fig_internet, use_container_width=True)

# ==========================================
# ONGLET 2 : DÉMOGRAPHIE
# ==========================================
with tab_demo:
    st.markdown("""       
                    <h2 style="text-align: center; font-size: 1.5rem; color: #1E293B;">
                    Analyse du profil client et impact sur la rétention
                    </h2>
                    """"", unsafe_allow_html=True)

    d1, d2 = st.columns(2)
    with d1:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Répartition et Churn par Genre
                        </h3>
                        """"", unsafe_allow_html=True)
        fig_genre = px.histogram(
            df_filtre, x="Genre", color="Desabonnement",
            barmode="group", text_auto=True,
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        st.plotly_chart(fig_genre, use_container_width=True)

    with d2:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Taux de Churn : Seniors vs Non-Seniors
                        </h3>
                        """"", unsafe_allow_html=True)

        fig_senior = px.histogram(
            df_filtre, x="Profil_Senior", color="Desabonnement",
            barnorm="percent", text_auto=".1f",
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        fig_senior.update_yaxes(title_text="Pourcentage (%)")
        st.plotly_chart(fig_senior, use_container_width=True)

    d3, d4 = st.columns(2)
    with d3:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Situation Familiale (En Couple)
                        </h3>
                        """"", unsafe_allow_html=True)
        fig_couple = px.histogram(
            df_filtre, x="En_Couple", color="Desabonnement",
            barmode="group", text_auto=True,
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        st.plotly_chart(fig_couple, use_container_width=True)

    with d4:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Impact des Personnes à Charge
                        </h3>
                        """"", unsafe_allow_html=True)
        fig_charge = px.histogram(
            df_filtre, x="Personnes_a_Charge", color="Desabonnement",
            barnorm="percent", text_auto=".1f",
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        fig_charge.update_yaxes(title_text="Pourcentage (%)")
        st.plotly_chart(fig_charge, use_container_width=True)

# ==========================================
# ONGLET 3 : FINANCES & FACTURATION
# ==========================================
with tab_finance:
    st.markdown("""       
                    <h2 style="text-align: center; font-size: 1.5rem; color: #1E293B;">
                    Analyse des revenus, modes de paiement et facturation
                    </h2>
                    """"", unsafe_allow_html=True)

    f1, f2 = st.columns(2)
    with f1:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Distribution des Frais Mensuels par Statut
                        </h3>
                        """"", unsafe_allow_html=True)
        fig_box = px.box(
            df_filtre, x="Desabonnement", y="Frais_Mensuels",
            color="Desabonnement",
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        st.plotly_chart(fig_box, use_container_width=True)

    with f2:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Chiffre d'Affaires Total par Type de Contrat
                        </h3>
                        """"", unsafe_allow_html=True)

        fig_ca_contrat = px.pie(
            df_filtre, names="Type_Contrat", values="Total_Facture",
            hole=0.4
        )
        fig_ca_contrat.update_traces(
            textinfo='percent+label',  # Affiche le pourcentage et le nom de la catégorie
            textposition='inside',  # Force le texte à l'intérieur des parts
            marker=dict(line=dict(color='#FFFFFF', width=2))  # Bordure blanche entre les parts
        )
        st.plotly_chart(fig_ca_contrat, use_container_width=True)

    f3, f4 = st.columns(2)
    with f3:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Revenu Mensuel (MRR) par Mode de Paiement
                        </h3>
                        """"", unsafe_allow_html=True)
        df_paiement = df_filtre.groupby(["Mode_Paiement", "Desabonnement"], as_index=False)["Frais_Mensuels"].sum()
        fig_paiement_rev = px.bar(
            df_paiement, x="Mode_Paiement", y="Frais_Mensuels",
            color="Desabonnement", barmode="stack",
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        st.plotly_chart(fig_paiement_rev, use_container_width=True)

    with f4:
        st.markdown("""       
                        <h3 style="text-align: center; font-size: 1.5rem; color: #1E293B; font-style: italic;">
                        Facturation Électronique vs Churn
                        </h3>
                        """"", unsafe_allow_html=True)

        fig_fact_elec = px.histogram(
            df_filtre, x="Facturation_Electronique", color="Desabonnement",
            barnorm="percent", text_auto=".1f",
            color_discrete_sequence=["#2ecc71", "#e74c3c"]
        )
        fig_fact_elec.update_yaxes(title_text="Pourcentage (%)")
        st.plotly_chart(fig_fact_elec, use_container_width=True)

# --- TABLEAU DE DONNÉES ET EXPORT EN BAS DE PAGE ---
with st.expander("🔍 Explorer et exporter les données brutes filtrées"):
    col_exp1, col_exp2, _ = st.columns([1, 1, 3])
    col_exp1.download_button(
        label="📄 Export CSV",
        data=csv_data,
        file_name="export_telecom_filtre.csv",
        mime="text/csv",
        key="btn_csv_bottom"
    )
    col_exp2.download_button(
        label="📊 Export Excel",
        data=excel_data,
        file_name="export_telecom_filtre.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="btn_excel_bottom"
    )
    st.dataframe(df_filtre, use_container_width=True)
st.divider()
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(345deg,#5B82F6,#3E5A8A 0% 100%);">
       © Pilotage Opérationnel | Business Intelligente (cross selling).
    </div>
""", unsafe_allow_html=True)