import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/predict"

st.set_page_config(page_title="Churn Prediction", page_icon="📉")
st.title("Prédiction de churn client")
st.write("Renseigne les informations du client pour estimer son risque de départ.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Profil")
    gender = st.selectbox("Genre", ["Female", "Male"])
    senior = st.selectbox("Senior (65 ans et +)", [0, 1], format_func=lambda x: "Oui" if x else "Non")
    partner = st.selectbox("En couple", ["Yes", "No"])
    dependents = st.selectbox("Personnes à charge", ["Yes", "No"])
    tenure = st.slider("Ancienneté (mois)", 0, 72, 12)

    st.subheader("Facturation")
    contract = st.selectbox("Contrat", ["Month-to-month", "One year", "Two year"])
    paperless = st.selectbox("Facture électronique", ["Yes", "No"])
    payment = st.selectbox("Moyen de paiement", [
        "Electronic check", "Mailed check",
        "Bank transfer (automatic)", "Credit card (automatic)",
    ])
    monthly = st.number_input("Frais mensuels", 0.0, 200.0, 70.0)
    total = st.number_input("Total payé", 0.0, 10000.0, float(monthly * tenure))

with col2:
    st.subheader("Services")
    phone = st.selectbox("Service téléphonique", ["Yes", "No"])
    multiple = st.selectbox("Lignes multiples", ["No", "Yes", "No phone service"])
    internet = st.selectbox("Service internet", ["DSL", "Fiber optic", "No"])

    options = ["Yes", "No", "No internet service"]
    security = st.selectbox("Sécurité en ligne", options)
    backup = st.selectbox("Sauvegarde en ligne", options)
    protection = st.selectbox("Protection des appareils", options)
    support = st.selectbox("Support technique", options)
    tv = st.selectbox("Streaming TV", options)
    movies = st.selectbox("Streaming films", options)

if st.button("Prédire", type="primary"):
    data = {
        "gender": gender, "SeniorCitizen": senior, "Partner": partner,
        "Dependents": dependents, "tenure": tenure, "PhoneService": phone,
        "MultipleLines": multiple, "InternetService": internet,
        "OnlineSecurity": security, "OnlineBackup": backup,
        "DeviceProtection": protection, "TechSupport": support,
        "StreamingTV": tv, "StreamingMovies": movies, "Contract": contract,
        "PaperlessBilling": paperless, "PaymentMethod": payment,
        "MonthlyCharges": monthly, "TotalCharges": total,
    }
    try:
        r = requests.post(API_URL, json=data, timeout=10)
        r.raise_for_status()
        result = r.json()
        proba = result["churn_probability"]

        st.metric("Probabilité de churn", f"{proba:.1%}")
        st.progress(min(proba, 1.0))
        if result["prediction"] == "Churn":
            st.error("Client à risque : une action de rétention est recommandée.")
        else:
            st.success("Client peu susceptible de partir.")
        st.caption(f"Seuil de décision utilisé : {result['threshold']}")
    except requests.exceptions.RequestException as e:
        st.error(f"Erreur de connexion à l'API : {e}")