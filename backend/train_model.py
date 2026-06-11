import pandas as pd
import numpy as np
import json
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import os

def load_and_clean_data(filepath):
    print(f"Loading dataset from: {filepath}")
    df = pd.read_csv(filepath)
    
    # Clean column names (strip leading/trailing whitespaces)
    df.columns = df.columns.str.strip()
    
    # Drop rows 124, 125, 126 which are text headers in the middle of the dataset
    # By observing the dataset, rows 122 and 123 (index 122, 123) are data.
    # The string 'Sidi-Bel Abbes Region Dataset' is in row index 122/123/124.
    # A safer way: drop any row where 'day' is not numeric or is null, except if it can be coerced
    df = df[pd.to_numeric(df['day'], errors='coerce').notnull()]
    
    # Fix the typo in row index 165 (line 170 in raw file) which has '14.6 9' in DC column
    # We will clean the 'DC' column by replacing any space with empty string and converting to numeric
    if df['DC'].dtype == 'object':
        df['DC'] = df['DC'].str.replace(' ', '')
    
    # Clean 'Classes' column
    df['Classes'] = df['Classes'].str.strip()
    
    # Map classes to 1 (fire) and 0 (not fire)
    # The raw dataset has 'fire' and 'not fire' (with possible extra spaces)
    df['Classes'] = df['Classes'].map({'fire': 1, 'not fire': 0})
    
    # Drop any remaining rows with NaN in target (if any unrecognized classes exist)
    df.dropna(subset=['Classes'], inplace=True)
    
    # Convert all necessary columns to numeric
    features = ['Temperature', 'RH', 'Ws', 'Rain', 'FFMC', 'DMC', 'DC', 'ISI']
    for col in features:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        
    df.dropna(subset=features, inplace=True)
    
    return df

def main():
    # Adjust path assuming this script is run from inside the 'backend' folder
    # and dataset is in '../dataset/forestfires.csv'
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, '..', 'dataset', 'forestfires.csv')
    
    if not os.path.exists(data_path):
        print(f"Error: Dataset not found at {data_path}")
        print("Please ensure you have copied Algerian_forest_fires_dataset.csv to dataset/forestfires.csv")
        return
        
    df = load_and_clean_data(data_path)
    
    features = ['Temperature', 'RH', 'Ws', 'Rain', 'FFMC', 'DMC', 'DC', 'ISI']
    X = df[features]
    y = df['Classes']
    
    # Split dataset: 80% Training, 20% Testing
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Testing set: {X_test.shape[0]} samples")
    
    # Train RandomForestClassifier
    print("Training RandomForestClassifier...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = clf.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)
    
    print("\n--- Model Evaluation ---")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    print(f"Confusion Matrix:\n{cm}")
    
    # Save model
    model_path = os.path.join(base_dir, 'model.pkl')
    joblib.dump(clf, model_path)
    print(f"\nSaved model to {model_path}")
    
    # Save feature names
    feature_cols_path = os.path.join(base_dir, 'feature_columns.pkl')
    joblib.dump(features, feature_cols_path)
    print(f"Saved feature columns to {feature_cols_path}")
    
    # Save feature importances
    importances = clf.feature_importances_
    importance_dict = {feat: float(imp) for feat, imp in zip(features, importances)}
    # Sort by importance descending
    importance_dict = dict(sorted(importance_dict.items(), key=lambda item: item[1], reverse=True))
    
    importance_path = os.path.join(base_dir, 'feature_importance.json')
    with open(importance_path, 'w') as f:
        json.dump(importance_dict, f, indent=4)
    print(f"Saved feature importances to {importance_path}")

if __name__ == "__main__":
    main()
