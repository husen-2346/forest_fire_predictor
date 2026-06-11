from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib
import os
import json

app = FastAPI(
    title="Forest Fire Prediction API",
    description="API for predicting forest fires using a Random Forest model.",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for frontend access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Model and Feature Columns
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
FEATURES_PATH = os.path.join(BASE_DIR, "feature_columns.pkl")

model = None
feature_columns = None

@app.on_event("startup")
def load_artifacts():
    global model, feature_columns
    try:
        model = joblib.load(MODEL_PATH)
        feature_columns = joblib.load(FEATURES_PATH)
        print("Model and features loaded successfully.")
    except Exception as e:
        print(f"Error loading model/features: {e}")
        # Not raising an exception here to allow the server to start, 
        # but prediction will fail if these are not loaded.

class PredictionRequest(BaseModel):
    temperature: float = Field(..., gt=0, description="Temperature must be greater than 0")
    rh: float = Field(..., ge=0, le=100, description="RH must be between 0 and 100")
    ws: float = Field(..., ge=0, description="Wind speed must be >= 0")
    rain: float = Field(..., ge=0, description="Rain must be >= 0")
    ffmc: float = Field(...)
    dmc: float = Field(...)
    dc: float = Field(...)
    isi: float = Field(...)

class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    risk_level: str

@app.get("/")
def read_root():
    return {"message": "Welcome to the Forest Fire Prediction API"}

@app.post("/predict", response_model=PredictionResponse)
def predict_fire(data: PredictionRequest):
    if model is None or feature_columns is None:
        raise HTTPException(status_code=500, detail="Model is not loaded. Please train the model first.")
        
    try:
        # Construct the feature array in the exact order the model was trained
        input_data = [
            data.temperature,
            data.rh,
            data.ws,
            data.rain,
            data.ffmc,
            data.dmc,
            data.dc,
            data.isi
        ]
        
        # Predict class
        prediction = model.predict([input_data])[0]
        # Predict probability
        probabilities = model.predict_proba([input_data])[0]
        
        # Determine confidence (probability of the predicted class)
        # Class 1 is Fire, Class 0 is Not Fire
        is_fire = prediction == 1
        confidence = probabilities[1] if is_fire else probabilities[0]
        confidence_percent = round(confidence * 100, 1)
        
        prediction_str = "Fire" if is_fire else "Not Fire"
        
        # Risk level is based on the probability of FIRE
        fire_prob_percent = probabilities[1] * 100
        
        if fire_prob_percent <= 35:
            risk_level = "Low Risk"
        elif fire_prob_percent <= 70:
            risk_level = "Medium Risk"
        else:
            risk_level = "High Risk"
            
        return PredictionResponse(
            prediction=prediction_str,
            confidence=confidence_percent,
            risk_level=risk_level
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error making prediction: {str(e)}")

# Endpoint to fetch feature importances for frontend charting
@app.get("/feature-importance")
def get_feature_importance():
    importance_path = os.path.join(BASE_DIR, 'feature_importance.json')
    if os.path.exists(importance_path):
        with open(importance_path, 'r') as f:
            return json.load(f)
    raise HTTPException(status_code=404, detail="Feature importance not found.")
