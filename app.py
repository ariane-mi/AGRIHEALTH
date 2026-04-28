import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import streamlit as st
import pandas as pd
import json
import os

# Fichier de stockage des données
DATA_FILE = "patients_data.json"

def load_patients():
    """Charge les patients depuis le fichier JSON."""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []

def save_patients(patients):
    """Sauvegarde les patients dans le fichier JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(patients, f, ensure_ascii=False, indent=2)

st.set_page_config(page_title="AfriHealth Luxury", layout="wide")

# Chargement des données au démarrage
if "patients" not in st.session_state:
    st.session_state.patients = load_patients()

st.markdown("""
    <style>
    [data-testid="stSidebar"] { background-image: linear-gradient(#1e1e1e, #D4AF37); color: white; }
    .stTitle { font-size: 50px; color: #D4AF37; text-align: center; font-family: 'Playfair Display'; }
    .welcome-text { text-align: center; font-size: 20px; color: #888; margin-bottom: 30px; }
    .sidebar .stButton>button { background-color: #D4AF37; color: #1E1E1E; }
    </style>
    """, unsafe_allow_html=True)

with st.sidebar:
    st.title("AFRIHEALTH LUXURY")
    page = st.radio("Navigation", ["Accueil", "Inscription", "Tableau de Bord Médecin"])
    st.write("Gestion des patients, priorisation et suivi en un seul endroit.")

if page == "Accueil":
    st.title("🌍 AFRIHEALTH LUXURY")
    st.markdown("<p class='welcome-text'>L'excellence médicale au cœur de l'Afrique.</p>", unsafe_allow_html=True)
    st.image(
        "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?auto=format&fit=crop&w=1000&q=80",
        width=1000,
    )

    if st.session_state.patients:
        df = pd.DataFrame(st.session_state.patients)
        st.subheader("Résumé de la file d'attente")
        status_counts = df["Statut"].value_counts().reindex(["En attente", "Pris en charge", "Terminé"]).fillna(0).astype(int)
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Patients", len(df))
        col2.metric("En attente", int(status_counts["En attente"]))
        col3.metric("Pris en charge", int(status_counts["Pris en charge"]))

        st.subheader("File d'attente prioritaire")
        df_sorted = df.sort_values(by="Gravité", ascending=False)
        st.table(df_sorted)
    else:
        st.info("Il n'y a aucun patient enregistré pour le moment.")

    st.markdown("<p class='welcome-text'>Utilisez le menu à gauche pour ajouter un patient ou consulter le tableau de bord du médecin.</p>", unsafe_allow_html=True)

elif page == "Inscription":
    import inscription
    inscription.main()

elif page == "Tableau de Bord Médecin":
    try:
        import Dashboard_Medecin
        Dashboard_Medecin.main()
    except MemoryError:
        st.error("❌ Erreur de mémoire lors du chargement du tableau de bord. Veuillez redémarrer l'application.")
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement du tableau de bord: {str(e)}")

else:
    st.error("Page inconnue. Veuillez sélectionner une option valide dans la navigation.")
