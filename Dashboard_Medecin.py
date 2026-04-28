import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import streamlit as st
import pandas as pd
import json
import os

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


def import_plotly_express():
    """Import Plotly Express lazily to avoid module-load crashes."""
    try:
        import plotly.express as px
        return px
    except (MemoryError, ImportError, Exception):
        return None


def update_patient_status(patient_index: int, new_status: str):
    st.session_state.patients[patient_index]["Statut"] = new_status
    # Sauvegarde dans le fichier JSON
    save_patients(st.session_state.patients)
    st.success("Le statut du dossier a été mis à jour.")


def main():
    st.title("📊 Analyse & Prise en Charge")

    # Chargement des données depuis le fichier JSON
    if "patients" not in st.session_state:
        st.session_state.patients = load_patients()
    
    if not st.session_state.patients:
        st.session_state.patients = load_patients()

    if not st.session_state.patients:
        st.warning("Aucun patient dans la file d'attente.")
        return

    df = pd.DataFrame(st.session_state.patients)
    status_counts = df["Statut"].value_counts().reindex(["En attente", "Pris en charge", "Terminé"]).fillna(0).astype(int)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Patients", len(df))
    col2.metric("En attente", int(status_counts["En attente"]))
    col3.metric("Pris en charge", int(status_counts["Pris en charge"]))

    st.markdown("---")
    chart_col1, chart_col2 = st.columns(2)

    px = import_plotly_express()
    if px is None:
        st.warning("Plotly n'a pas pu être chargé. Les graphiques sont remplacés par des visuels Streamlit simples.")

    with chart_col1:
        if px:
            fig_status = px.bar(
                x=status_counts.index,
                y=status_counts.values,
                title="Répartition par statut",
                color=status_counts.index,
                color_discrete_sequence=["#D4AF37", "#1E1E1E", "#777777"],
            )
            st.plotly_chart(fig_status, use_container_width=True)
        else:
            st.subheader("Répartition par statut")
            st.bar_chart(status_counts)

    with chart_col2:
        if px:
            fig_pathologies = px.pie(
                df,
                names="Maladie",
                title="Répartition des pathologies",
                color_discrete_sequence=["#D4AF37", "#1E1E1E", "#777777", "#b39ddb", "#4db6ac", "#f06292"],
            )
            st.plotly_chart(fig_pathologies, use_container_width=True)
        else:
            st.subheader("Répartition des pathologies")
            st.bar_chart(df["Maladie"].value_counts())

    st.subheader("🚨 File d'attente prioritaire")
    df_sorted = df.sort_values(by="Gravité", ascending=False)
    st.table(df_sorted)

    st.subheader("🔧 Mise à jour de statut patient")
    patient_indices = list(df_sorted.index)
    patient_labels = [
        f"{df_sorted.at[i, 'Nom']} — {df_sorted.at[i, 'Maladie']} ({df_sorted.at[i, 'Statut']})"
        for i in patient_indices
    ]
    selected_index = st.selectbox("Choisir un patient", patient_indices, format_func=lambda i: patient_labels[patient_indices.index(i)])
    status_options = ["En attente", "Pris en charge", "Terminé"]
    current_status = df_sorted.at[selected_index, "Statut"]
    selected_status = st.selectbox("Nouveau statut", status_options, index=status_options.index(current_status) if current_status in status_options else 0)

    if st.button("Mettre à jour le statut"):
        update_patient_status(selected_index, selected_status)
        st.rerun()


if __name__ == "__main__":
    main()
