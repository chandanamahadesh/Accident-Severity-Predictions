
import joblib
import pandas as pd
import numpy as np

# Load models
ensemble = joblib.load('saved_models/ensemble_model.pkl')
scaler = joblib.load('saved_models/scaler.pkl')
label_encoders = joblib.load('saved_models/label_encoders.pkl')
target_encoder = joblib.load('saved_models/target_encoder.pkl')
feature_columns = joblib.load('saved_models/feature_columns.pkl')

def predict(input_dict):
    """
    Predict accident severity from input parameters
    
    Returns: (severity, confidence, probabilities)
    """
    # Create DataFrame
    df = pd.DataFrame([input_dict])
    
    # Feature engineering (same as training)
    df['Hour'] = pd.to_datetime(df['Time of Day'], format='%H:%M', errors='coerce').dt.hour
    df['Is_Peak_Hour'] = df['Hour'].isin([7,8,9,10,17,18,19,20]).astype(int)
    df['Is_Night'] = ((df['Hour'] >= 22) | (df['Hour'] <= 5)).astype(int)
    df['Is_Weekend'] = df['Day of Week'].isin(['Saturday', 'Sunday']).astype(int)
    
    df['Fatal_Ratio'] = df['Number of Fatalities'] / (df['Number of Casualties'] + 1)
    df['Impact_Score'] = (df['Number of Fatalities'] * 20) + (df['Number of Casualties'] * 5) + (df['Number of Vehicles Involved'] * 2)
    df['Has_Fatalities'] = (df['Number of Fatalities'] > 0).astype(int)
    df['High_Casualties'] = (df['Number of Casualties'] >= 5).astype(int)
    df['Multiple_Fatalities'] = (df['Number of Fatalities'] >= 2).astype(int)
    
    df['Dangerous_Weather'] = df['Weather Conditions'].isin(['Foggy', 'Rainy', 'Stormy', 'Hazy']).astype(int)
    df['Bad_Road'] = df['Road Condition'].isin(['Wet', 'Under Construction', 'Damaged']).astype(int)
    df['Poor_Visibility'] = df['Lighting Conditions'].isin(['Dark', 'Dusk', 'Dawn']).astype(int)
    df['Excessive_Speed'] = (df['Speed Limit (km/h)'] > 90).astype(int)
    df['Alcohol_Risk'] = (df['Alcohol Involvement'] == 'Yes').astype(int)
    df['Multi_Vehicle'] = (df['Number of Vehicles Involved'] >= 3).astype(int)
    df['Dangerous_Location'] = df['Accident Location Details'].isin(['Curve', 'Bridge', 'Intersection']).astype(int)
    
    df['Total_Risk_Score'] = (
        df['Multiple_Fatalities'] * 10 +
        df['Has_Fatalities'] * 5 +
        df['High_Casualties'] * 5 +
        df['Dangerous_Weather'] * 2 +
        df['Bad_Road'] * 2 +
        df['Poor_Visibility'] * 2 +
        df['Excessive_Speed'] * 3 +
        df['Alcohol_Risk'] * 5 +
        df['Dangerous_Location'] * 2 +
        df['Multi_Vehicle'] * 2
    )
    
    # Encode categoricals
    for col, encoder in label_encoders.items():
        if col in df.columns:
            df[col] = encoder.transform(df[col].astype(str))
    
    # Drop unnecessary columns
    df = df.drop(['Time of Day'], axis=1)
    
    # Reorder columns to match training
    df = df[feature_columns]
    
    # Scale
    X_scaled = scaler.transform(df)
    
    # Predict
    prediction = ensemble.predict(X_scaled)[0]
    probabilities = ensemble.predict_proba(X_scaled)[0]
    
    severity = target_encoder.inverse_transform([prediction])[0]
    confidence = max(probabilities) * 100
    
    prob_dict = {
        target_encoder.classes_[i]: probabilities[i] * 100
        for i in range(len(target_encoder.classes_))
    }
    
    return severity, confidence, prob_dict
