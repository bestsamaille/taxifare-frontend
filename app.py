import datetime

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Prédiction de tarif de taxi", page_icon="🚕", layout="centered")

st.title("🚕 Prédiction de tarif de taxi")
st.caption("Renseignez les informations de la course pour obtenir une estimation du tarif.")

# --- Configuration de l'API ---
with st.sidebar:
    st.header("⚙️ Configuration")
    try:
        default_api_url = st.secrets["API_URL"]
    except (KeyError, FileNotFoundError):
        # default_api_url = "http://localhost:8000/predict"
        st.error("Secret `API_URL` introuvable. Créez `.streamlit/secrets.toml` avec votre URL d'API.")
        st.stop()
    api_url = st.text_input("URL de l'API", value=default_api_url)
    timeout = st.number_input("Timeout (secondes)", min_value=1, max_value=120, value=10)

# --- Formulaire ---
with st.form("prediction_form"):
    st.subheader("🕒 Date et heure de prise en charge")
    col_d, col_t = st.columns(2)
    pickup_date = col_d.date_input("Date", value=datetime.date(2013, 7, 6))
    pickup_time = col_t.time_input("Heure", value=datetime.time(17, 18))

    st.subheader("📍 Départ")
    col1, col2 = st.columns(2)
    pickup_latitude = col1.number_input("Latitude", value=40.783282, format="%.6f", key="plat")
    pickup_longitude = col2.number_input("Longitude", value=-73.950655, format="%.6f", key="plon")

    st.subheader("🏁 Arrivée")
    col3, col4 = st.columns(2)
    dropoff_latitude = col3.number_input("Latitude", value=40.769802, format="%.6f", key="dlat")
    dropoff_longitude = col4.number_input("Longitude", value=-73.984365, format="%.6f", key="dlon")

    st.subheader("👥 Passagers")
    passenger_count = st.number_input("Nombre de passagers", min_value=1, max_value=8, value=1, step=1)

    submitted = st.form_submit_button("Estimer le tarif", use_container_width=True)

# --- Appel de l'API ---
if submitted:
    pickup_datetime = f"{pickup_date.strftime('%Y-%m-%d')} {pickup_time.strftime('%H:%M:%S')} UTC"

    params = {
        "pickup_datetime": pickup_datetime,
        "pickup_longitude": pickup_longitude,
        "pickup_latitude": pickup_latitude,
        "dropoff_longitude": dropoff_longitude,
        "dropoff_latitude": dropoff_latitude,
        "passenger_count": int(passenger_count),
    }

    try:
        with st.spinner("Appel de l'API en cours..."):
            response = requests.get(api_url, params=params, timeout=timeout)
            response.raise_for_status()
            fare = response.json()["fare"]

        st.success("Estimation obtenue !")
        st.metric("Tarif estimé", f"{fare:.2f} $")

        # Carte du trajet
        st.subheader("🗺️ Trajet")
        map_df = pd.DataFrame(
            {
                "lat": [pickup_latitude, dropoff_latitude],
                "lon": [pickup_longitude, dropoff_longitude],
            }
        )
        st.map(map_df, zoom=11)

        with st.expander("Voir la requête envoyée"):
            st.json(params)

    except requests.exceptions.ConnectionError:
        st.error(f"Impossible de se connecter à l'API : {api_url}")
    except requests.exceptions.Timeout:
        st.error("Le délai d'attente de l'API est dépassé.")
    except requests.exceptions.HTTPError as e:
        st.error(f"Erreur HTTP de l'API : {e}")
        with st.expander("Détails"):
            st.code(response.text)
    except (KeyError, ValueError):
        st.error("Réponse inattendue de l'API (champ « fare » manquant ou JSON invalide).")
