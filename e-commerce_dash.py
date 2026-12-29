import streamlit as st
import pandas as pd
import plotly.express as px
#from astropy.units.function.units import template

# Configuration de la page
st.set_page_config(page_title="B2C/B2B", page_icon="📱", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_parquet("iphone_data.parquet")
    df["Sale_Date"] = pd.to_datetime(df["Sale_Date"])
    df["Total_Revenue"] = df["Quantity"] * df["Price"]
    df["Month"] = df["Sale_Date"].dt.to_period("M").astype(str)
    # Traduction des jours pour l'analyse de saisonnalité Retail
    jours = {0: "Lundi", 1: "Mardi", 2: "Mercredi", 3: "Jeudi", 4: "Vendredi", 5: "Samedi", 6: "Dimanche"}
    df["Day_Name"] = df["Sale_Date"].dt.dayofweek.map(jours)
    df["Day_Num"] = df["Sale_Date"].dt.dayofweek
    return df

df = load_data()

# --- BARRE LATÉRALE (FILTRES) ---
st.sidebar.header("Filtres Retail")
countries = st.sidebar.multiselect("Pays", options=df["Country"].unique(), default=df["Country"].unique())
models = st.sidebar.multiselect("Modèle d'iPhone", options=df["iPhone_Model"].unique(), default=df["iPhone_Model"].unique())
payments = st.sidebar.multiselect("Méthode de paiement", options=df["Payment_Method"].unique(), default=df["Payment_Method"].unique())

df_filtered = df[
    (df["Country"].isin(countries)) &
    (df["iPhone_Model"].isin(models)) &
    (df["Payment_Method"].isin(payments))
]

# --- CALCUL DES KPIs RETAIL ---
total_rev = df_filtered["Total_Revenue"].sum()
total_orders = df_filtered["Order_ID"].nunique()
unique_customers = df_filtered["Customer_Name"].nunique()

# Panier moyen (AOV - Average Order Value)
aov = total_rev / total_orders if total_orders > 0 else 0

# Taux de rétention (Clients ayant passé plus d'1 commande)
orders_per_customer = df_filtered.groupby("Customer_Name")["Order_ID"].nunique()
repeat_customers = (orders_per_customer > 1).sum()
retention_rate = (repeat_customers / unique_customers * 100) if unique_customers > 0 else 0

# Unités par transaction (UPT - Units Per Transaction)
upt = df_filtered["Quantity"].sum() / total_orders if total_orders > 0 else 0

# --- AFFICHAGE DES KPIs ---

st.markdown(
    """
    <div style="text-align: center; margin-bottom: 20px; ">
        <h1 style="font-size: 2.8rem; font-weight: bold; color: #1E293B; margin-bottom: 5px;">
            📱 Tableau de Bord Retail & E-Commerce — Ventes IPhones
        </h1>
    </div> """,unsafe_allow_html=True)
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(345deg, #3E5A8A 0%, #5B82F6 100%);">
      Suivi de la performance commerciale, de la fidélisation client et de la saisonnalité.
    </div>
""", unsafe_allow_html=True)
st.divider()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Chiffre d'affaires", f"{total_rev:,.0f} $")
col2.metric("Panier Moyen (AOV)", f"{aov:,.0f} $")
col3.metric("Unités / Commande (UPT)", f"{upt:.2f} U")
col4.metric("Clients Uniques", f"{unique_customers:,} client")
col5.metric("Taux de Rétention", f"{retention_rate:.1f} %")

st.divider()

# --- ONGLETS THÉMATIQUES ---
tab1, tab2, tab3 = st.tabs(["📈 Ventes & Produits", "👥 Analyse Clientèle", "📅 Saisonnalité"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Top Modèles & Stockage (Mix Produit)")
        mix = df_filtered.groupby(["iPhone_Model", "Storage"], as_index=False)["Total_Revenue"].sum()
        fig_mix = px.bar(
            mix, x="iPhone_Model", y="Total_Revenue", color="Storage", barmode="group",
            labels={"iPhone_Model": "Modèle", "Total_Revenue": "Revenu ($)", "Storage": "Capacité"}
        )
        fig_mix.update_layout(template="plotly_white")
        st.plotly_chart(fig_mix, use_container_width=True)

    with c2:
        st.subheader("Performance par Pays")
        geo = df_filtered.groupby("Country", as_index=False)["Total_Revenue"].sum()
        fig_geo = px.pie(geo, names="Country", values="Total_Revenue", hole=0.4)
        fig_geo.update_traces(
            textinfo='percent+label',  # Affiche le pourcentage et le nom de la catégorie
            textposition='inside',  # Force le texte à l'intérieur des parts
            marker=dict(line=dict(color='#FFFFFF', width=2))  # Bordure blanche entre les parts
        )
        fig_geo.update_layout(template="plotly_white")
        st.plotly_chart(fig_geo, use_container_width=True)

    cc, cd = st.columns(2)
    with cc:
        st.subheader("Performace Pays Achat_produits")
        cros = df.groupby(["Country","iPhone_Model"],as_index=False)["Total_Revenue"].sum()
        fig_cros = px.bar(cros, x="Total_Revenue", y="Country",
                          color="iPhone_Model", barmode="group", orientation="h",
                          labels={"Total_Revenue":"Revenu ($)","Country":"Pays"})
        fig_cros.update_layout(template="plotly_white")
        st.plotly_chart(fig_cros, use_container_width=True)
    with cd:
        st.subheader("Pays & Canaux de Paiement")
        pp = df.groupby(["Country","Payment_Method"],as_index=False)["Total_Revenue"].sum()
        fig_pp = px.bar(pp, x="Country", y="Total_Revenue", color="Payment_Method", barmode="group",
                        labels={"Country":"Pays","Total_Revenue":"Revenu ($)"})
        fig_pp.update_layout(template='plotly_white')
        st.plotly_chart(fig_pp, use_container_width=True)

with tab2:
    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Top 10 de Meilleurs Clients\n\n(Valeur Vie/LTV)")
        top_clients = (
            df_filtered.groupby("Customer_Name", as_index=False)
            .agg(Total_Depense=("Total_Revenue", "sum"), Commandes=("Order_ID", "nunique"))
            .sort_values(by="Total_Depense", ascending=False)
            .head(10)
        )
        fig_clients = px.bar(
            top_clients, x="Total_Depense", y="Customer_Name", orientation="h", text="Commandes",
            labels={"Total_Depense": "Dépense Totale ($)", "Customer_Name": "Client"}
        )
        fig_clients.update_layout(yaxis={'categoryorder':'total ascending'}, template='plotly_white')
        st.plotly_chart(fig_clients, use_container_width=True)

    with c4:
        st.subheader("Canaux de paiement\n\n(Online vs Physique)")
        pay = df_filtered.groupby("Payment_Method", as_index=False)["Total_Revenue"].sum()
        fig_pay = px.bar(
            pay, x="Payment_Method", y="Total_Revenue", color="Payment_Method",
            labels={"Payment_Method": "Moyen de paiement", "Total_Revenue": "Revenu ($)"}
        )
        fig_pay.update_layout(template='plotly_white')
        st.plotly_chart(fig_pay, use_container_width=True)

    cb, ca = st.columns(2)
    with cb:
        st.subheader("Pays & Canaux d'Achats")
        can = df.groupby(["Country","Payment_Method"], as_index=False)["Total_Revenue"].sum().sort_values('Country')
        fig_can = px.bar(can, x="Country", y="Total_Revenue", color="Payment_Method",
                         labels={"Country":"Pays","Total_Revenue":"Revenu ($)"})
        fig_can.update_layout(template='plotly_white')
        st.plotly_chart(fig_can, use_container_width=True)
    with ca:
        st.subheader("Produits & Canaux de Sortie")
        pn = df.groupby(['Country','Payment_Method'],as_index=False)['iPhone_Model'].value_counts().reset_index()
        fig_pn = px.bar(pn, x='Payment_Method', y='Country', color='iPhone_Model',
                        labels={'iPhone_Model':'Modèle_Iphone_plus_achetés',
                                'Country':'Pays','Payment_Method':"Canaux d'achats"})
        fig_pn.update_layout(template='plotly_white')
        st.plotly_chart(fig_pn, use_container_width=True)


with tab3:
    c5, c6 = st.columns(2)
    with c5:
        st.subheader("Évolution Mensuelle")
        monthly = df_filtered.groupby("Month", as_index=False)["Total_Revenue"].sum()
        fig_month = px.line(monthly, x="Month", y="Total_Revenue", markers=True)
        fig_month.update_layout(template='plotly_white')
        st.plotly_chart(fig_month, use_container_width=True)

    with c6:
        st.subheader("Pics d'activité par Jour de la Semaine")
        daily = (
            df_filtered.groupby(["Day_Num", "Day_Name"], as_index=False)["Total_Revenue"]
            .sum()
            .sort_values("Day_Num")
        )
        fig_day = px.bar(
            daily, x="Day_Name", y="Total_Revenue",
            labels={"Day_Name": "Jour", "Total_Revenue": "Revenu ($)"}
        )
        fig_day.update_layout(template='plotly_white')
        st.plotly_chart(fig_day, use_container_width=True)
    c15, c16 = st.columns(2)
    with c15:
        st.subheader("Vente Croisée (Jours)")
        jv = df.groupby(["Day_Name","Payment_Method"], as_index=False)["iPhone_Model"].value_counts().reset_index()
        fig_jv = px.bar(jv, x='Day_Name', y="iPhone_Model", color='Payment_Method',
                        labels={'iPhone_Model':'Modèle_Iphone',
                                                 "Payment_Method":"Canaux d'Achats",
                                                 "Day_Name":"Jours"})
        fig_jv.update_layout(template='plotly_white')
        st.plotly_chart(fig_jv, use_container_width=True)
    with c16:
        st.subheader("Evolution de vente produits (Mois)")
        mv = df.groupby(["Month","Country"])["iPhone_Model"].value_counts().reset_index()
        fig_mv = px.line(mv, x='Month', y='iPhone_Model', color='Country', markers=True)
        fig_mv.update_layout(templete='plotly_white')
        st.plotly_chart(fig_mv, use_container_width=True)

st.divider()
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(345deg, #3E5A8A 0%, #5B82F6 100%);">
       © Pilotage Opérationnel | Business Intelligente (Cross Selling).
    </div>
""", unsafe_allow_html=True)