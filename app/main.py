import json
from pathlib import Path
from typing import Optional, Literal
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

# Chemins calculés à partir de l'emplacement du fichier,
# pour que ça marche quel que soit le dossier où on lance l'API
BASE_DIR= Path(__file__).resolve().parent.parent

model = joblib.load(BASE_DIR / "models"/ "churn_model.joblib")
THRESHOLD = json.load(open(BASE_DIR/ "models" / "config.json"))["threshold"]

app = FastAPI(title="Churn Prediction API")

YesNo = Literal["Yes","No"]

ServiceInternet = Literal["Yes","No", "No internet service"]

class Customer(BaseModel):
    gender: Literal["Male","Female"]
    SeniorCitizen: Literal[0, 1]
    Partner: YesNo
    Dependents: YesNo
    tenure: int
    PhoneService: YesNo
    MultipleLines: Literal["Yes", "No", "No phone service"]
    InternetService: Literal["DSL", "Fiber optic", "No"]
    OnlineSecurity: ServiceInternet
    OnlineBackup: ServiceInternet
    DeviceProtection: ServiceInternet
    TechSupport: ServiceInternet
    StreamingTV: ServiceInternet
    StreamingMovies: ServiceInternet
    Contract: Literal["Month-to-month", "One year", "Two year"]
    PaperlessBilling: YesNo
    PaymentMethod: Literal[
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    ]
    MonthlyCharges: float
    TotalCharges: Optional[float] = None
    
@app.get("/")
def health():
    return {"status":"ok"}

@app.post("/predict")

def predict(customer : Customer):
    df = pd.DataFrame([customer.model_dump()])
    
    proba = float( model.predict_proba(df)[0,1])
    return {
        "churn_probability": round(proba,3),
        "prediction" : "Churn" if proba >= THRESHOLD else "Reste",
        "threshold": THRESHOLD
    }
