import streamlit as st
import pandas as pd
from datetime import datetime
import os

# Configuration de la page
st.set_page_config(page_title="Macab Froid SARL - Gestion SOBRAGUI", layout="wide")

if 'deja_enregistre' not in st.session_state:
    st.session_state.deja_enregistre = False

# --- CHARGEMENT DES DONNÉES PARC ---
@st.cache_data
def load_data():
    try:
        # Tentative de lecture du fichier parc
        df = pd.read_csv('liste_frigos_sobragui.csv', encoding='latin-1', sep=None, engine='python', dtype=str)
        df.columns = df.columns.str.strip()
        df = df.fillna("")
        return df
    except Exception:
        return None

df_parc = load_data()

# --- NAVIGATION & LOGOS SIDEBAR ---
st.sidebar.title("🚀 Menu Principal")

# UTILISATION DE VOTRE LOGO DANS LA SIDEBAR
if os.path.exists("logo_macab_froid.png"):
    st.sidebar.image("logo_macab_froid.png", use_container_width=True)
elif os.path.exists("logo_macab_froid.jpg"):
    st.sidebar.image("logo_macab_froid.jpg", use_container_width=True)
else:
    st.sidebar.error("Logo Macab Froid non trouvé.")

page = st.sidebar.radio("Navigation :", ["📝 Saisie Technicien", "🔒 Espace Administrateur"])

# --- PAGE TECHNICIEN ---
if page == "📝 Saisie Technicien":
    st.sidebar.title("🛠️ Interface Technicien")
    st.sidebar.write("**Macab Froid SARL**")

    if df_parc is not None:
        # Identification dynamique des colonnes
        col_pdv = next((c for c in df_parc.columns if "PDV" in c.upper()), "PDV")
        col_code = next((c for c in df_parc.columns if "CODE" in c.upper()), "Code Client")
        
        liste_pdv = sorted([str(x).strip() for x in df_parc[col_pdv].unique() if str(x).strip() != ""])
        
        def reset_save(): st.session_state.deja_enregistre = False

        search_pdv = st.sidebar.selectbox("🏠 Sélectionner le PDV", liste_pdv, on_change=reset_save)
        infos = df_parc[df_parc[col_pdv] == search_pdv].iloc[0]
        
        def clean_val(val):
            v = str(val).strip()
            return v if v and v.lower() != "nan" else "Non renseigné"

        # --- SECTION DÉTAILS DE L’UNITÉ ---
        st.sidebar.markdown("### 📋 Détails de l’unité")
        st.sidebar.markdown(f"**PDV :** {search_pdv}")
        st.sidebar.markdown(f"**Code Client :** {clean_val(infos.get(col_code))}")
        st.sidebar.markdown(f"**Type Frigo :** {clean_val(infos.get('Type Frigo'))}")
        st.sidebar.markdown(f"**Locataires :** {clean_val(infos.get('Noms du Tenanciers'))}")
        st.sidebar.markdown(f"**📍 Ville :** {clean_val(infos.get('Ville'))}")
        st.sidebar.markdown(f"**🏘️ Quartier/Commune :** {clean_val(infos.get('Commune et Quartier'))}")
        
        col_tel = next((c for c in df_parc.columns if any(x in c.lower() for x in ["tel", "contact", "n°"])), None)
        st.sidebar.markdown(f"**📞 Téléphone :** {clean_val(infos[col_tel]) if col_tel else 'N/A'}")
        
        st.sidebar.markdown("---")
        technicien = st.sidebar.text_input("Nom du Technicien")
    else:
        st.sidebar.error("Fichier source 'liste_frigos_sobragui.csv' introuvable.")

    # --- EN-TÊTE PRINCIPAL (DISPOSITION DEMANDÉE) ---
    col_macab, col_titre, col_sobragui = st.columns([1, 3, 1])
    
    with col_macab:
        # Logo Macab Froid à gauche
        if os.path.exists("logo_macab_froid.png"):
            st.image("logo_macab_froid.png", width=120)
        elif os.path.exists("logo_macab_froid.jpg"):
            st.image("logo_macab_froid.jpg", width=120)

    with col_titre:
        # Titre centré
        st.markdown("<h2 style='text-align: center;'>Suivi Parc Réfrigérateurs - SOBRAGUI SA</h2>", unsafe_allow_html=True)

    with col_sobragui:
        # Logo Sobragui à droite
        if os.path.exists("logo_sobragui.png"):
            st.image("logo_sobragui.png", width=120)

    tab1, tab2 = st.tabs(["📝 Nouvelle Intervention", "📊 Historique Rapide"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🔧 Dépannage")
            opts_d = ["Charge en gaz", "Remplacement Compresseur", "Remplacement Ventilateur", "Remplacement Evaporateur", "Remplacement Condensateur", "Remplacement Boîte de démarrage", "Remplacement Ampoule"]
            sels_d = [st.checkbox(o) for o in opts_d]
        with col2:
            st.subheader("🧼 Entretien")
            opts_e = ["Débouchage", "Lavage", "Soufflage"]
            sels_e = [st.checkbox(o) for o in opts_e]

        obs = st.text_area("Observations")

        if st.session_state.deja_enregistre:
            st.success(f"✅ Intervention enregistrée pour {search_pdv} !")
            if st.button("Faire une nouvelle saisie"):
                st.session_state.deja_enregistre = False
                st.rerun()
        else:
            if st.button("💾 Enregistrer l'intervention"):
                if not technicien:
                    st.warning("Veuillez saisir le nom du technicien.")
                else:
                    actions = [opt for opt, sel in zip(opts_d + opts_e, sels_d + sels_e) if sel]
                    new_data = {
                        "Date": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "Action": ", ".join(actions),
                        "PDV": search_pdv,
                        "Type de frigos": infos.get('Type Frigo', ''),
                        "Code client": infos.get(col_code, ''),
                        "Technicien": technicien,
                        "Tenanciers": infos.get('Noms du Tenanciers', ''),
                        "Telephone": infos.get(col_tel, '') if col_tel else '',
                        "Ville": infos.get('Ville', ''),
                        "Quartier/Commune": infos.get('Commune et Quartier', ''),
                        "Observations": obs if obs else "RAS"
                    }
                    f_suivi = 'suivi_interventions_macab.csv'
                    pd.DataFrame([new_data]).to_csv(f_suivi, mode='a', index=False, header=not os.path.exists(f_suivi), encoding='utf-8-sig', sep=';')
                    st.session_state.deja_enregistre = True
                    st.rerun()

    with tab2:
        st.subheader("📋 Historique des interventions")
        f_suivi = 'suivi_interventions_macab.csv'
        if os.path.exists(f_suivi):
            try:
                df_h = pd.read_csv(f_suivi, sep=';', encoding='utf-8-sig', on_bad_lines='skip')
                if not df_h.empty:
                    st.dataframe(df_h.fillna(""), use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"Erreur historique : {e}")

# --- PAGE ADMINISTRATEUR ---
else:
    st.header("🔒 Espace Administrateur")
    password = st.text_input("Mot de passe", type="password")
    if password == "MACAB2026":
        f_suivi = 'suivi_interventions_macab.csv'
        if os.path.exists(f_suivi):
            df_admin = pd.read_csv(f_suivi, sep=';', encoding='utf-8-sig')
            st.dataframe(df_admin.fillna(""), use_container_width=True)
            csv = df_admin.to_csv(index=False, sep=';').encode('utf-8-sig')
            st.download_button("📥 Télécharger Rapport", data=csv, file_name="Rapport_Macab.csv")