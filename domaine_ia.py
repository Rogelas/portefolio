import math
import pandas as pd
import streamlit as st

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="Laboratoire IA - L3 MSI UNIKIN", page_icon="🧠", layout="wide"
)

st.markdown(
    """
    <div style="text-align: center;">
        <h1 style="font-size: 2.5rem; font-weight: bold; color: black; margin-bottom: 2px;">
            🧠 Laboratoire Interactif d'Intelligence Artificielle
        </h1>
        <p style="font-size: 1.5rem; font-weight: bold; color: gray;">
            Intelligence Artificielle Symbolique : Implémentations en Python pure
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    " 1. Recherche A* (Graphes)/",
    " 2. Perceptron (Neurone)",
    " 3. Naive Bayes (Probabilités)",
    " 4. Arbre ID3 (Entropie & Gain)",
])

# ==============================================================================
# ONGLET 1 : ALGORITHME A*
# ==============================================================================
with tab1:
    st.header("Recherche de chemin optimal avec A*")
    st.write(
        "Modifiez les estimations heuristiques $h(n)$ pour observer leur impact sur le chemin choisi."
    )

    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.subheader("Paramètres du Graphe")
        st.info(
            "Arcs fixes : A→B (2), A→C (5), B→C (1), B→D (6), C→D (2)"
        )
        h_a = st.number_input("Heuristique h(A)", value=6, min_value=0)
        h_b = st.number_input("Heuristique h(B)", value=4, min_value=0)
        h_c = st.number_input("Heuristique h(C)", value=2, min_value=0)
        h_d = st.number_input(
            "Heuristique h(D) [But]", value=0, min_value=0, disabled=True
        )

    with col_g2:
        st.subheader("Exécution et Résultat")
        graphe = {
            "A": {"B": 2, "C": 5},
            "B": {"C": 1, "D": 6},
            "C": {"D": 2},
            "D": {},
        }
        heuristique = {"A": h_a, "B": h_b, "C": h_c, "D": h_d}

        ouverte = [(heuristique["A"], 0, "A", ["A"])]
        fermee = set()
        historique = []
        chemin_final, cout_final = None, None

        while ouverte:
            ouverte.sort(key=lambda x: x)
            f, g, courant, chemin = ouverte.pop(0)
            historique.append(
                f"Exploration de **{courant}** | g={g}, h={heuristique[courant]} ➔ **f={f}**"
            )

            if courant == "D":
                chemin_final, cout_final = chemin, g
                break

            if courant in fermee:
                continue
            fermee.add(courant)

            for voisin, cout in graphe[courant].items():
                if voisin not in fermee:
                    nouveau_g = g + cout
                    nouveau_f = nouveau_g + heuristique[voisin]
                    ouverte.append(
                        (nouveau_f, nouveau_g, voisin, chemin + [voisin])
                    )

        for etape in historique:
            st.markdown(f"- {etape}")

        if chemin_final:
            st.success(
                f"**Chemin optimal :** {' ➔ '.join(chemin_final)} | **Coût total :** {cout_final}"
            )

# ==============================================================================
# ONGLET 2 : PERCEPTRON SIMPLE
# ==============================================================================
with tab2:
    st.header("Apprentissage d'un neurone artificiel (Perceptron)")
    st.write(
        "Entraînez un neurone à apprendre une porte logique en ajustant les poids."
    )

    col_p1, col_p2 = st.columns(2)

    with col_p1:
        porte = st.selectbox("Choisir la porte logique", ["ET (AND)", "OU (OR)"])
        w1_init = st.number_input("Poids initial w1", value=0.2, step=0.1)
        w2_init = st.number_input("Poids initial w2", value=-0.1, step=0.1)
        eta = st.slider("Taux d'apprentissage (η)", 0.1, 1.0, 0.5, 0.1)
        epochs = st.slider("Nombre maximum d'époques", 1, 20, 10)

    with col_p2:
        donnees_porte = (
            [(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1)]
            if porte == "ET (AND)"
            else [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)]
        )

        w1, w2, biais, seuil = w1_init, w2_init, 0.0, 0.5
        logs = []

        for epoch in range(epochs):
            erreurs = 0
            for x1, x2, y_att in donnees_porte:
                z = (x1 * w1) + (x2 * w2) + biais
                y_pred = 1 if z >= seuil else 0
                err = y_att - y_pred
                if err != 0:
                    w1 += eta * err * x1
                    w2 += eta * err * x2
                    erreurs += 1
            logs.append({
                "Époque": epoch + 1,
                "Erreurs": erreurs,
                "w1": round(w1, 3),
                "w2": round(w2, 3),
            })
            if erreurs == 0:
                break

        st.dataframe(pd.DataFrame(logs), width="stretch", hide_index=True)
        st.success(
            f"**Poids finaux après entraînement :** w1 = `{w1:.2f}`, w2 = `{w2:.2f}`"
        )

# ==============================================================================
# ONGLET 3 : CLASSIFIEUR NAIVE BAYES (AVEC LISSAGE DE LAPLACE)
# ==============================================================================
with tab3:
    st.header("Classification probabiliste (Naive Bayes)")

    clients_db = [
        {"Revenu": "Élevé", "Historique": "Bon", "Rembourse": "Oui"},
        {"Revenu": "Élevé", "Historique": "Bon", "Rembourse": "Oui"},
        {"Revenu": "Moyen", "Historique": "Bon", "Rembourse": "Oui"},
        {"Revenu": "Moyen", "Historique": "Bon", "Rembourse": "Oui"},
        {"Revenu": "Élevé", "Historique": "Mauvais", "Rembourse": "Oui"},
        {"Revenu": "Moyen", "Historique": "Mauvais", "Rembourse": "Oui"},
        {"Revenu": "Moyen", "Historique": "Mauvais", "Rembourse": "Non"},
        {"Revenu": "Moyen", "Historique": "Mauvais", "Rembourse": "Non"},
        {"Revenu": "Élevé", "Historique": "Mauvais", "Rembourse": "Non"},
        {"Revenu": "Moyen", "Historique": "Bon", "Rembourse": "Non"},
    ]

    col_nb1, col_nb2 = st.columns(2)

    with col_nb1:
        st.subheader("Base de données d'entraînement")
        st.dataframe(pd.DataFrame(clients_db), width="stretch", hide_index=True)

    with col_nb2:
        st.subheader("Tester un nouveau client")
        rev_test = st.selectbox(
            "Revenu du client",
            ["Élevé", "Moyen", "Faible (Jamais vu dans la base)"],
        )
        hist_test = st.selectbox("Historique bancaire", ["Bon", "Mauvais"])
        lissage = st.toggle(
            "Activer le Lissage de Laplace (α = 1)",
            value=True,
            help="Évite que les probabilités tombent à zéro face à une catégorie inconnue.",
        )

        # Nettoyage de la valeur sélectionnée
        rev_val = "Faible" if "Faible" in rev_test else rev_test
        nouveau_client = {"Revenu": rev_val, "Historique": hist_test}

        # Nombre de modalités possibles par critère (ex: Élevé, Moyen, Faible = 3)
        modalites = {"Revenu": 3, "Historique": 2}
        alpha = 1 if lissage else 0

        total = len(clients_db)
        scores = {}

        for c in ["Oui", "Non"]:
            lignes_c = [l for l in clients_db if l["Rembourse"] == c]
            prob_c = len(lignes_c) / total
            vraisemblance = 1.0

            for critere, val in nouveau_client.items():
                nb = sum(1 for l in lignes_c if l[critere] == val)
                # Application de la formule de Laplace
                numerateur = nb + alpha
                denominateur = len(lignes_c) + (alpha * modalites[critere])
                vraisemblance *= numerateur / denominateur

            scores[c] = prob_c * vraisemblance

        st.metric("Score P(Oui | Client)", f"{scores['Oui']:.4f}")
        st.metric("Score P(Non | Client)", f"{scores['Non']:.4f}")

        if scores["Oui"] == 0 and scores["Non"] == 0:
            st.warning(
                "⚠️ **Probabilité nulle détectée !** Activez le lissage de Laplace pour corriger ce blocage."
            )
        elif scores["Oui"] > scores["Non"]:
            st.success("✅ **Décision : Prêt accordé (Rembourse = Oui)**")
        else:
            st.error("❌ **Décision : Prêt refusé (Rembourse = Non)**")

# ==============================================================================
# ONGLET 4 : ARBRE DE DÉCISION (ID3)
# ==============================================================================
with tab4:
    st.header("Sélection de la racine d'un Arbre de Décision (ID3)")

    def entropie(donnees):
        tot = len(donnees)
        if tot == 0:
            return 0
        oui = sum(1 for l in donnees if l["Rembourse"] == "Oui")
        non = tot - oui
        ent = 0.0
        for count in [oui, non]:
            if count > 0:
                p = count / tot
                ent -= p * math.log2(p)
        return ent

    def gain_info(donnees, attribut):
        ent_globale = entropie(donnees)
        tot = len(donnees)
        valeurs = set(l[attribut] for l in donnees)
        ent_pond = 0.0
        for val in valeurs:
            sous_ens = [l for l in donnees if l[attribut] == val]
            ent_pond += (len(sous_ens) / tot) * entropie(sous_ens)
        return ent_globale - ent_pond

    ent_s = entropie(clients_db)
    g_hist = gain_info(clients_db, "Historique")
    g_rev = gain_info(clients_db, "Revenu")

    c1, c2, c3 = st.columns(3)
    c1.metric("Entropie Globale H(S)", f"{ent_s:.4f}")
    c2.metric("Gain(S, Historique)", f"{g_hist:.4f}")
    c3.metric("Gain(S, Revenu)", f"{g_rev:.4f}")

    racine = "Historique" if g_hist > g_rev else "Revenu"
    st.info(
        f"🌳 **Conclusion mathématique :** L'attribut **{racine}** maximise le gain d'information. Il doit être placé à la **racine de l'arbre**."
    )

st.divider()
col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h6>
                                    🤖 ⃣ Recherche A* (Graphes): <br> 
                                    • Jeux vidéo;
                                    • Navigation GPS et cartographie;
                                    • Robotique et logistique. 
                                </h6>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            Trouver le chemin le plus court et le plus rapide.
             Il combine la distance parcourue et une estimation du reste à parcourir (heuristique)
              pour éviter les impasses et économiser du temps de calcul.
        """)

with col2:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h6>
                                    🤖️ ⃣ Perceptron (Neurone):<br> 
                                    • Finance et banque;
                                    • Messagerie et cybersécurité;
                                    • Médecine;
                                    • Vision par ordinateur (en réseau);
                                    • Traitement du langage.
                                </h6>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            • C'est un algorithme léger qui demande peu de puissance de calcul pour apprendre à partir d'exemples simples.
            • C'est la fondation du Deep Learning : Seul, il ne résout que des problèmes simples (linéairement séparables). Mais assemblé en plusieurs couches, il devient capable de résoudre des problèmes très complexes (reconnaissance vocale & faciale, conduite autonome etc.).

        """)
col3, col4 = st.columns(2)
with col3:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h6>
                                   🤖️  ️⃣ Naive Bayes (Probabilités) :<br>
                                    • Filtrage anti-spam;
                                    • Analyse de sentiments (avis clients);
                                    • Diagnostic médical préliminaire;
                                </h6>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
                Classer des textes très rapidement.
                 Il calcule la probabilité qu'un élément appartienne à une catégorie en supposant que chaque indice (mot, symptôme) est indépendant, 
                 ce qui le rend ultra-léger et efficace sur de gros volumes.
        """)

with col4:
    with st.container(border=True):
        st.markdown("""<div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
                                <h6>
                                    🤖️ ⃣ Arbre ID3 (Entropie & Gain):<br>
                                    • Octroi de crédits bancaires
                                    • Marketing et ciblage client
                                    • Systèmes de recommandation simples
                                </h6>      
                            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
                Prendre des décisions transparentes et explicables. Il trie les critères du plus important au moins important (gain d'information) pour créer des règles simples de type "Si... Alors..." faciles à comprendre par un humain.
        """)
st.divider()
st.markdown("""
    <div style="text-align: center; color:white;margin-bottom: 2rem;border-radius: 12px;background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);">
            © RHO²-Tech & Solutions | @ Innovation à Intelligence Artifficielle @
    </div>
""", unsafe_allow_html=True)