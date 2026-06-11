# Forest Fire Prediction System

## Project Overview
This project is a complete machine learning web application designed to predict whether a forest fire is likely to occur based on specific environmental conditions. Developed for an MCA AAT evaluation, it showcases an end-to-end implementation including data preprocessing, machine learning model training, a robust FastAPI backend, and a modern, responsive Glassmorphism-themed frontend.

---

## Dataset Description
- **Dataset Source:** Algerian Forest Fire Dataset
- **Target Variable:** `Classes` (Mapped to 1 for `fire`, 0 for `not fire`)
- **Note:** The dataset requires specific preprocessing to drop mid-file text headers and fix broken string inputs (e.g., "14.6 9" in the DC column).

### Features Used For Training
The Random Forest Classifier relies purely on primary environmental metrics and explicitly avoids derived index fields (like BUI and FWI) that could introduce data leakage:
1. **Temperature** (°C)
2. **RH** (Relative Humidity %)
3. **Ws** (Wind Speed km/h)
4. **Rain** (mm)
5. **FFMC** (Fine Fuel Moisture Code)
6. **DMC** (Duff Moisture Code)
7. **DC** (Drought Code)
8. **ISI** (Initial Spread Index)

*Note: Temporal features (`day`, `month`, `year`) and derived indices (`BUI`, `FWI`) are excluded.*

---

## Project Structure
```text
forest-fire-predictor/
├── backend/
│   ├── main.py                # FastAPI server and prediction endpoint
│   ├── train_model.py         # ML pipeline: data cleaning, training, saving
│   ├── requirements.txt       # Backend Python dependencies
│   ├── model.pkl              # Saved Random Forest model
│   ├── feature_columns.pkl    # Serialized list of required feature columns
│   └── feature_importance.json# Exported feature weights for UI chart
├── frontend/
│   ├── index.html             # Main dashboard UI
│   ├── style.css              # Glassmorphism styling and responsiveness
│   └── script.js              # API communication, dynamic chart, history
├── dataset/
│   └── forestfires.csv        # The raw Algerian forest fire dataset
└── README.md                  # This documentation file
```

---

## Installation & Setup Steps

Follow these exact steps to build and run the project locally.

### Step 1: Prepare the Dataset
1. Create a `dataset` folder inside `forest-fire-predictor`.
2. Move your `Algerian_forest_fires_dataset.csv` into `forest-fire-predictor/dataset/` and rename it to `forestfires.csv`.

### Step 2: Install Backend Dependencies
Open your terminal (PowerShell or Command Prompt), navigate to the `forest-fire-predictor/backend/` folder, and run:
```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Train the Machine Learning Model
Before starting the backend, you must train the model and generate the `.pkl` files.
In the `backend` folder, run:
```bash
python train_model.py
```
*You will see the model accuracy, precision, recall, F1 score, and a confusion matrix in the console. The files `model.pkl`, `feature_columns.pkl`, and `feature_importance.json` will be generated.*

### Step 4: Run the Backend (FastAPI)
Start the FastAPI server using Uvicorn. While still inside the `backend` folder, run:
```bash
uvicorn main:app --reload
```
*The API will be available at `http://127.0.0.1:8000`.*

### Step 5: Run the Frontend
1. Keep the backend running in the terminal.
2. Open the `frontend` folder in your file explorer.
3. Simply double-click `index.html` to open it in your web browser (e.g., Chrome/Edge).
4. Enter the required parameters and click "Predict Fire Risk".

---

## API Documentation

### `POST /predict`
Endpoint to submit environmental conditions and receive a fire risk analysis.

**Request Body (JSON):**
```json
{
  "temperature": 35,
  "rh": 45,
  "ws": 20,
  "rain": 0,
  "ffmc": 88,
  "dmc": 45,
  "dc": 120,
  "isi": 12
}
```

**Response (JSON):**
```json
{
  "prediction": "Fire",
  "confidence": 91.4,
  "risk_level": "High Risk"
}
```

---

## Future Scope
- **Real-time Weather API Integration:** Auto-fetch temperature and humidity.
- **Satellite Monitoring & GIS Mapping:** Visualize fire-prone zones on a live map.
- **SMS Alerts:** Integrate Twilio to send emergency texts for High-Risk areas.
- **Mobile Application:** Expand the platform to Android/iOS using Flutter/React Native.
- **Forest Department Dashboard:** Add an admin panel to track historical incidents and dispatcher logic.

---
<<<<<<< HEAD

=======
*Developed for AAT / MCA Mini-Project.*
>>>>>>> a34c909 (initial commit)
