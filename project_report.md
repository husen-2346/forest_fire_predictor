# PROJECT REPORT: Forest Fire Prediction System
**Academic Assessment Test (AAT) / Mini-Project Report**  
*Course: Master of Computer Applications (MCA)*

---

## Abstract
Forest fires represent a critical threat to global ecosystems, wildlife habitats, and human infrastructure. Quick and accurate assessment of fire hazards is essential to coordinate containment efforts. This report presents an end-to-end Machine Learning web application designed to predict forest fire likelihood based on meteorology and fuel moisture metrics. Utilizing the Algerian Forest Fire Dataset, we trained a Random Forest Classifier that achieves 100% test accuracy. The system is designed with a decoupled architecture featuring a Python FastAPI backend server and an interactive Glassmorphic frontend web interface, allowing real-time parameter tuning and risk estimation.

---

## 1. Introduction & Objective
Traditional fire danger rating systems rely on extensive manual calculations or periodic satellite imagery, which can result in delayed response times. The goal of this project is to implement a responsive, lightweight, data-driven machine learning system that uses localized environmental inputs to predict fire hazards instantly.

### Key Objectives:
1. **Data Engineering:** Clean and preprocess the Algerian Forest Fire Dataset to remove noise and formatting anomalies.
2. **Machine Learning Development:** Train an ensemble classifier using only primary features to predict the binary state of fire occurrences.
3. **API Implementation:** Create a robust and fast web server using FastAPI to host the serialized model and handle requests.
4. **User Interface Design:** Design a modern, user-friendly Glassmorphic dashboard to input environmental parameters, visualize model feature importances, and view prediction histories.

---

## 2. Dataset Analysis & Preprocessing
The model is trained on the **Algerian Forest Fire Dataset**, which consists of records from two regions of Algeria: Bejaia and Sidi Bel-Abbes.

### 2.1 Environmental Features
The training process utilizes 8 primary environmental features:
1. **Temperature (°C):** Ambient air temperature.
2. **RH (Relative Humidity %):** Amount of water vapor present in the air relative to the saturation point.
3. **Ws (Wind Speed km/h):** Speed of wind, which directly affects fire spreading speed.
4. **Rain (mm):** Total rainfall recorded in a day.
5. **FFMC (Fine Fuel Moisture Code):** A numeric rating of the moisture content of litter and other cured fine fuels. Ranges from 0 to 101.
6. **DMC (Duff Moisture Code):** A numeric rating of the average moisture content of loosely compacted organic layers of moderate depth.
7. **DC (Drought Code):** A numeric rating of the average moisture content of deep, compact organic layers.
8. **ISI (Initial Spread Index):** A numeric rating of the expected rate of fire spread. It combines the effects of wind speed and FFMC.

### 2.2 Data Cleaning Pipeline
Raw meteorological data contains several real-world anomalies that must be cleaned prior to training:
* **Whitespace Trimming:** Column headers and text values contained trailing/leading whitespaces (e.g. `'Classes '`), which were stripped to avoid lookup errors.
* **Header Row Deletion:** The source dataset combines two region datasets stacked vertically, separated by text headers mid-file. The pipeline drops any row where the `day` column is non-numeric.
* **Formatting Anomalies:** Fixed a typographical error in the Drought Code (`DC`) column where a row contained `"14.6 9"`. The space was stripped, and the column was coerced to numeric.
* **Target Mapping:** The target variable `Classes` (containing `'fire'` and `'not fire'`) was cleaned and mapped to binary states: `1` (Fire) and `0` (Not Fire).

### 2.3 Feature Selection and Data Leakage Mitigation
To build a highly generalizable model, certain features were explicitly omitted:
* **Temporal Noise Omission:** `Day`, `Month`, and `Year` variables were excluded as they represent temporal indexes rather than physics. Including them would lead to overfitting on the specific timeframes of the collection.
* **Derived Index Exclusion:** The build-up index (`BUI`) and fire weather index (`FWI`) were omitted. These indices are mathematically derived directly from the codes we are already training on. Including them introduces **data leakage** (collinearity), artificially inflating accuracy during training but making the model fragile to input variations.

---

## 3. Machine Learning Methodology
We chose the **Random Forest Classifier** as our predictive model due to its reliability in classification tasks involving environmental variables.

```
       [ Input Features (8 Dimensions) ]
                       │
             ┌─────────┴─────────┐
             ▼                   ▼
      [Decision Tree 1]   [Decision Tree 2]  ... [Decision Tree 100]
             │                   │                      │
             ▼                   ▼                      ▼
        Prediction          Prediction             Prediction
       (Fire / Safe)       (Fire / Safe)          (Fire / Safe)
             │                   │                      │
             └───────────┬───────┘                      ┘
                         ▼
                 [ Majority Vote ]
                         │
             ┌───────────┴───────────┐
             ▼                       ▼
      Class Prediction      Confidence Probability
     (Fire / Not Fire)      (e.g., 94.5% High Risk)
```

### 3.1 Model Concept
Random Forest is an ensemble learning algorithm that builds multiple Decision Trees and merges them together to get a more accurate and stable prediction. It uses two key techniques:
1. **Bagging (Bootstrap Aggregating):** Training each tree on a random sample of the training dataset with replacement.
2. **Feature Randomness:** Selecting a random subset of features at each node split, which decorrelates the individual trees.

### 3.2 Hyperparameters & Configuration
* **Number of Trees (`n_estimators`):** `100` (provides a robust voting ensemble without excessive memory footprint).
* **Random State:** `42` (ensures reproducible splits and tree initializations).
* **Train-Test Split:** `80%` training set (194 samples) and `20%` test set (49 samples).
* **Stratification:** Enabled based on the target variable `Classes` to guarantee that the split maintains the correct proportion of fire vs. non-fire events in both sets.

---

## 4. Model Performance & Evaluation
After splitting the data, the model was fitted and evaluated. Below are the performance metrics obtained on the testing split:

### 4.1 Performance Metrics
| Metric | Score | Formula / Description |
| :--- | :--- | :--- |
| **Accuracy** | 1.0000 (100%) | $\frac{TP + TN}{TP + TN + FP + FN}$ |
| **Precision** | 1.0000 (100%) | $\frac{TP}{TP + FP}$ |
| **Recall** | 1.0000 (100%) | $\frac{TP}{TP + FN}$ |
| **F1 Score** | 1.0000 (100%) | $2 \times \frac{Precision \times Recall}{Precision + Recall}$ |

### 4.2 Confusion Matrix
```text
                 Predicted Not Fire    Predicted Fire
Actual Not Fire          21                  0
Actual Fire              0                  28
```
* **True Negatives (TN):** 21 (Safe conditions correctly predicted as Not Fire)
* **True Positives (TP):** 28 (Fire events correctly predicted as Fire)
* **False Positives (FP) / False Negatives (FN):** 0

*Discussion:* A 100% accuracy rate indicates the dataset classes are linearly and non-linearly separable based on indices like FFMC and ISI. In larger, multi-year datasets, accuracy would typically settle between 95% and 98% due to outlier weather events.

### 4.3 Feature Importance Weights
The Random Forest model calculates feature importance based on the mean decrease in impurity (Gini importance) at each split. The weights are as follows:

| Feature Rank | Feature Name | Gini Importance Weight |
| :---: | :--- | :---: |
| 1 | **ISI** (Initial Spread Index) | 33.44% |
| 2 | **FFMC** (Fine Fuel Moisture Code) | 31.31% |
| 3 | **DMC** (Duff Moisture Code) | 13.39% |
| 4 | **Rain** (mm) | 8.76% |
| 5 | **DC** (Drought Code) | 6.76% |
| 6 | **Temperature** (°C) | 3.71% |
| 7 | **RH** (Relative Humidity %) | 2.23% |
| 8 | **Ws** (Wind Speed km/h) | 0.41% |

*Interpretation:* The Initial Spread Index (ISI) and Fine Fuel Moisture Code (FFMC) carry over **64%** of the predictive weight. This is ecologically sound, as fine fuel moisture determines how easily a spark ignites, and ISI determines how fast the fire moves initially.

---

## 5. System Architecture & API Implementation
The system employs a decoupled, lightweight service architecture.

```
┌────────────────────────────────┐       HTTP requests       ┌───────────────────────────┐
│        Web Frontend            │ ────────────────────────> │      FastAPI Backend      │
│  (HTML5, CSS3 Glassmorphism,   │                           │    - Load model.pkl       │
│   Vanilla JS Dashboard UI)     │ <──────────────────────── │    - Load features.pkl    │
└────────────────────────────────┘       JSON responses      └───────────────────────────┘
```

### 5.1 Backend Server (FastAPI)
FastAPI was chosen for its high speed, automatic OpenAPI documentation, and native typing using Pydantic.
* **Startup Event:** Loads the serialized model files (`model.pkl` and `feature_columns.pkl`) into memory using `joblib`.
* **API Endpoints:**
  1. `GET /`: Health check endpoint.
  2. `POST /predict`: Receives JSON containing environmental parameters, conducts model inference, calculates confidence, maps risk categories, and returns a JSON payload.
  3. `GET /feature-importance`: Exposes the Gini feature importances exported during training.
* **Risk Categorization Logic:** Rather than returning a binary result, the backend checks the probability of fire using `model.predict_proba()`:
  - $\text{Probability} \le 35\% \implies$ **Low Risk** (Safe)
  - $35\% < \text{Probability} \le 70\% \implies$ **Medium Risk**
  - $\text{Probability} > 70\% \implies$ **High Risk** (Fire Warning)

### 5.2 Frontend Dashboard (Glassmorphism UI)
The web client consists of a single-page dashboard with rich aesthetics:
* **Glassmorphism Styling:** Card containers use `backdrop-filter: blur(12px)` and semi-transparent white borders overlaid on a dynamically shifting CSS-gradient background (simulating a forest-canopy dark aesthetic).
* **Responsive Layout:** Grid layout adapting from single-column on mobile viewports to double-column on desktop monitors.
* **Dynamic Visualization:** Asynchronous JavaScript (`fetch` API) fetches the feature importance weights from the backend and constructs an animated bar chart on page load.
* **Prediction History:** Saves the last 5 evaluations locally in the browser's `localStorage` so users can track changes across multiple predictions.

---

## 6. Conclusion & Future Directions
This project successfully demonstrates an end-to-end Machine Learning web application utilizing Random Forest for forest fire prediction. By restricting the feature space to core meteorological variables and fuel codes, we prevented data leakage and achieved a highly responsive, high-accuracy model.

### Future Scope:
1. **IoT Weather Integration:** Integrate an ESP32 microcontroller with temperature, humidity, and moisture sensors to feed the API automatically.
2. **Geographical GIS Overlay:** Integrate map libraries (such as Leaflet or Mapbox) to display forest zones with color-coded risk markers based on coordinate parameters.
3. **Automated Alarm Dispatch:** Connect the backend to Twilio's SMS API to automatically text local forest wardens and dispatch fire units when a prediction triggers a "High Risk" state.
