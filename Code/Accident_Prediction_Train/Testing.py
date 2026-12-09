"""
TEST SCRIPT - Verify Model Predictions
All values are now 100% valid from the training data!
"""

import sys
sys.path.append('saved_models')

import joblib
import pandas as pd
import numpy as np

print("="*80)
print("  MODEL PREDICTION TEST")
print("="*80)

# Load models
print("\n[1] Loading Models...")
ensemble = joblib.load('saved_models/ensemble_model.pkl')
scaler = joblib.load('saved_models/scaler.pkl')
label_encoders = joblib.load('saved_models/label_encoders.pkl')
target_encoder = joblib.load('saved_models/target_encoder.pkl')
feature_columns = joblib.load('saved_models/feature_columns.pkl')
print("✓ All models loaded successfully")

# Test cases with 100% VALID values
print("\n[2] Testing Predictions...")

test_cases = [
    {
        'name': '🔴 FATAL Case (3 fatalities)',
        'State Name': 'Maharashtra',
        'City Name': 'Mumbai',
        'Year': 2023,
        'Month': 'January',
        'Day of Week': 'Monday',
        'Time of Day': '14:30',
        'Number of Vehicles Involved': 3,
        'Vehicle Type Involved': 'Car',
        'Number of Casualties': 5,
        'Number of Fatalities': 3,  # ← HIGH fatalities = FATAL
        'Weather Conditions': 'Foggy',
        'Road Type': 'National Highway',
        'Road Condition': 'Wet',
        'Lighting Conditions': 'Dark',
        'Traffic Control Presence': 'Signs',
        'Speed Limit (km/h)': 100,
        'Driver Age': 35,
        'Driver Gender': 'Male',
        'Driver License Status': 'Valid',
        'Alcohol Involvement': 'Yes',
        'Accident Location Details': 'Curve'
    },
    {
        'name': '🟡 SERIOUS Case (1 fatality)',
        'State Name': 'Karnataka',
        'City Name': 'Bangalore',
        'Year': 2023,
        'Month': 'June',
        'Day of Week': 'Friday',
        'Time of Day': '18:00',
        'Number of Vehicles Involved': 2,
        'Vehicle Type Involved': 'Two-Wheeler',  
        'Number of Casualties': 4,
        'Number of Fatalities': 1,  # ← 1 fatality = SERIOUS
        'Weather Conditions': 'Rainy',
        'Road Type': 'State Highway',
        'Road Condition': 'Wet',
        'Lighting Conditions': 'Dusk',
        'Traffic Control Presence': 'Signals',
        'Speed Limit (km/h)': 80,
        'Driver Age': 28,
        'Driver Gender': 'Male',
        'Driver License Status': 'Valid',
        'Alcohol Involvement': 'No',
        'Accident Location Details': 'Intersection'
    },
    {
        'name': '🟢 MINOR Case (0 fatalities)',
        'State Name': 'Tamil Nadu',
        'City Name': 'Chennai',
        'Year': 2023,
        'Month': 'March',
        'Day of Week': 'Sunday',
        'Time of Day': '10:00',
        'Number of Vehicles Involved': 2,
        'Vehicle Type Involved': 'Car',
        'Number of Casualties': 2,
        'Number of Fatalities': 0,  # ← NO fatalities = MINOR
        'Weather Conditions': 'Clear',
        'Road Type': 'Urban Road',
        'Road Condition': 'Dry',
        'Lighting Conditions': 'Daylight',
        'Traffic Control Presence': 'Signals',
        'Speed Limit (km/h)': 60,
        'Driver Age': 45,
        'Driver Gender': 'Female',
        'Driver License Status': 'Valid',
        'Alcohol Involvement': 'No',
        'Accident Location Details': 'Straight Road'
    }
]

def predict(input_dict):
    """Prediction function"""
    # Create DataFrame
    df = pd.DataFrame([input_dict])
    
    # Feature engineering (EXACT same as training)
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
    
    # Drop Time of Day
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

# Test each case
print("\n" + "="*80)
print(f"{'Test Case':<35} {'Expected':<12} {'Predicted':<12} {'Confidence':<12} {'Result'}")
print("="*80)

all_passed = True

for case in test_cases:
    name = case.pop('name')
    expected = 'Fatal' if '🔴' in name else ('Serious' if '🟡' in name else 'Minor')
    
    severity, confidence, probs = predict(case)
    
    result = '✅ PASS' if severity == expected else '❌ FAIL'
    if severity != expected:
        all_passed = False
    
    print(f"{name:<35} {expected:<12} {severity:<12} {confidence:>6.1f}%      {result}")

print("="*80)

# Detailed probabilities
print("\n[3] Detailed Probabilities for Each Case:\n")

# Recreate test cases
test_cases = [
    {
        'name': '🔴 FATAL Case (3 fatalities)',
        'State Name': 'Maharashtra',
        'City Name': 'Mumbai',
        'Year': 2023,
        'Month': 'January',
        'Day of Week': 'Monday',
        'Time of Day': '14:30',
        'Number of Vehicles Involved': 3,
        'Vehicle Type Involved': 'Car',
        'Number of Casualties': 5,
        'Number of Fatalities': 3,
        'Weather Conditions': 'Foggy',
        'Road Type': 'National Highway',
        'Road Condition': 'Wet',
        'Lighting Conditions': 'Dark',
        'Traffic Control Presence': 'Signs',
        'Speed Limit (km/h)': 100,
        'Driver Age': 35,
        'Driver Gender': 'Male',
        'Driver License Status': 'Valid',
        'Alcohol Involvement': 'Yes',
        'Accident Location Details': 'Curve'
    },
    {
        'name': '🟡 SERIOUS Case (1 fatality)',
        'State Name': 'Karnataka',
        'City Name': 'Bangalore',
        'Year': 2023,
        'Month': 'June',
        'Day of Week': 'Friday',
        'Time of Day': '18:00',
        'Number of Vehicles Involved': 2,
        'Vehicle Type Involved': 'Two-Wheeler',
        'Number of Casualties': 4,
        'Number of Fatalities': 1,
        'Weather Conditions': 'Rainy',
        'Road Type': 'State Highway',
        'Road Condition': 'Wet',
        'Lighting Conditions': 'Dusk',
        'Traffic Control Presence': 'Signals',
        'Speed Limit (km/h)': 80,
        'Driver Age': 28,
        'Driver Gender': 'Male',
        'Driver License Status': 'Valid',
        'Alcohol Involvement': 'No',
        'Accident Location Details': 'Intersection'
    },
    {
        'name': '🟢 MINOR Case (0 fatalities)',
        'State Name': 'Tamil Nadu',
        'City Name': 'Chennai',
        'Year': 2023,
        'Month': 'March',
        'Day of Week': 'Sunday',
        'Time of Day': '10:00',
        'Number of Vehicles Involved': 2,
        'Vehicle Type Involved': 'Car',
        'Number of Casualties': 2,
        'Number of Fatalities': 0,
        'Weather Conditions': 'Clear',
        'Road Type': 'Urban Road',
        'Road Condition': 'Dry',
        'Lighting Conditions': 'Daylight',
        'Traffic Control Presence': 'Signals',
        'Speed Limit (km/h)': 60,
        'Driver Age': 45,
        'Driver Gender': 'Female',
        'Driver License Status': 'Valid',
        'Alcohol Involvement': 'No',
        'Accident Location Details': 'Straight Road'
    }
]

for case in test_cases:
    case_name = case.pop('name')
    severity, confidence, probs = predict(case)
    
    print(f"{case_name}:")
    print(f"  Prediction: {severity} ({confidence:.1f}% confidence)")
    print(f"  Probabilities:")
    for sev, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
        bar = '█' * int(prob / 5)
        print(f"    {sev:<8}: {prob:>5.1f}% {bar}")
    print()
