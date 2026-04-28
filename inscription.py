import streamlit as st
import pandas as pd
import json
import os

MALADIES = {
    "Choléra (Urgence Critique)": 10,
    "Paludisme Grave": 9,
    "Méningite": 8,
    "Drépanocytose": 7,
    "Fièvre Typhoïde": 5,
    "Consultation Routine": 2,
}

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


def show_current_queue():
    if "patients" not in st.session_state or not st.session_state.patients:
        return

    df = pd.DataFrame(st.session_state.patients)
    df_sorted = df.sort_values(by="Gravité", ascending=False)
    st.markdown("### File d'attente actuelle")
    st.dataframe(df_sorted, use_container_width=True)

    status_counts = df["Statut"].value_counts().reindex(["En attente", "Pris en charge", "Terminé"]).fillna(0).astype(int)
    st.write(
        {
            "En attente": int(status_counts["En attente"]),
            "Pris en charge": int(status_counts["Pris en charge"]),
            "Terminé": int(status_counts["Terminé"]),
        }
    )


def main():
    st.title("📝 Enregistrement Prioritaire")

    with st.form("inscription_form"):
        nom = st.text_input("Nom complet du patient")
        choix = st.selectbox("Pathologie suspectée", list(MALADIES.keys()))
        message = st.text_area("Observations particulières")
        submitted = st.form_submit_button("Valider mon enregistrement de luxe")

    if submitted:
        if not nom.strip():
            st.error("Merci de saisir le nom complet du patient avant de valider.")
            return

        nouveau = {
            "Nom": nom.strip(),
            "Maladie": choix,
            "Gravité": MALADIES[choix],
            "Statut": "En attente",
            "Notes": message.strip(),
        }

        # Chargement et mise à jour des patients
        patients = load_patients()
        patients.append(nouveau)
        save_patients(patients)
        
        # Mise à jour aussi dans session_state pour l'affichage immédiat
        if "patients" not in st.session_state:
            st.session_state.patients = []
        st.session_state.patients = patients
        
        st.success(f"Votre dossier a été transmis. Priorité : {MALADIES[choix]}")
        st.info("Le patient a bien été ajouté à la file d'attente.")


if __name__ == "__main__":
    main()