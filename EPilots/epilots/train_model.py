import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

def train():
    # Load dataset
    csv_path = 'Air_Landings_Statistics.csv'
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found.")
        return

    # Clean headers (handle leading/trailing spaces)
    data = pd.read_csv(csv_path, encoding='latin-1')
    data.columns = data.columns.str.strip()
    
    # Selected Features
    features = [
        'Landing_Count', 'Total_Landed_Weight', 'Landing_ Aircraft_ Type', 
        'Aircraft_Model', 'Aircraft_Body_Type', 'GEO_Region', ' Airline_Name'
    ]
    # Re-strip again just in case or use precise names from analysis
    # From view_file: ' Airline_Name', 'Landing_ Aircraft_ Type' (extra space in middle or start)
    
    # Correcting based on exact view_file output:
    # 1: Activity_Id,Landing_Airport, Airline_Name,Operating_Airline_IATA_Code, ... GEO_Region,Landing_ Aircraft_ Type,Aircraft_Body_Type,Aircraft Manufacturer,Aircraft_Model,Aircraft_Version,Landing_Count,Total_Landed_Weight,Landing_Status
    
    target_features = [
        'Landing_Count', 
        'Total_Landed_Weight', 
        'Landing_ Aircraft_ Type', 
        'Aircraft_Model', 
        'Aircraft_Body_Type', 
        'GEO_Region', 
        ' Airline_Name'
    ]

    # Preprocessing
    encoders = {}
    for col in target_features:
        if data[col].dtype == 'object':
            data[col] = data[col].astype(str).str.lower().str.strip()
            le = LabelEncoder()
            data[col] = le.fit_transform(data[col])
            encoders[col] = le
        else:
            data[col] = pd.to_numeric(data[col], errors='coerce').fillna(0)

    X = data[target_features]
    y = data['Landing_Status']

    # Train Model
    print("Training RandomForestClassifier...")
    model = RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42)
    model.fit(X, y)

    # Save
    joblib.dump(model, 'model.pkl')
    joblib.dump(encoders, 'encoders.pkl')
    print("Model and Encoders saved successfully.")

if __name__ == "__main__":
    train()
