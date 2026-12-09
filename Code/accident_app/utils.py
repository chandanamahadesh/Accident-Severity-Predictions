import joblib
import pandas as pd
import numpy as np
from datetime import datetime
from functools import wraps
from flask import session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os

# File paths
USERS_FILE = 'data/users.json'
PREDICTIONS_FILE = 'data/predictions.json'

# =============================================
# AUTHENTICATION FUNCTIONS
# =============================================

def hash_password(password):
    """Hash a password for storing"""
    return generate_password_hash(password)

def verify_password(password_hash, password):
    """Verify a stored password against one provided by user"""
    return check_password_hash(password_hash, password)

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin access required', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged in user info"""
    if 'user_id' in session:
        return {
            'id': session['user_id'],
            'username': session['username'],
            'role': session.get('role', 'user')
        }
    return None

# =============================================
# JSON FILE OPERATIONS
# =============================================

def load_json(filepath):
    """Load JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}

def save_json(filepath, data):
    """Save JSON file"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

def init_json_files():
    """Initialize JSON files if they don't exist"""
    if not os.path.exists('data'):
        os.makedirs('data')
    
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w') as f:
            json.dump({'users': [], 'admins': []}, f)
    
    if not os.path.exists(PREDICTIONS_FILE):
        with open(PREDICTIONS_FILE, 'w') as f:
            json.dump({'predictions': []}, f)

# =============================================
# ML MODEL LOADING
# =============================================

_models_cache = {}

def load_models():
    """Load all ML models (cached)"""
    if _models_cache:
        return _models_cache
    
    try:
        _models_cache['ensemble'] = joblib.load('models/ensemble_model.pkl')
        _models_cache['scaler'] = joblib.load('models/scaler.pkl')
        _models_cache['label_encoders'] = joblib.load('models/label_encoders.pkl')
        _models_cache['target_encoder'] = joblib.load('models/target_encoder.pkl')
        _models_cache['feature_columns'] = joblib.load('models/feature_columns.pkl')
        print("✓ Models loaded successfully")
        return _models_cache
    except Exception as e:
        print(f"✗ Error loading models: {e}")
        return None

# =============================================
# FEATURE ENGINEERING - EXACT MATCH TO TRAINING
# =============================================

def engineer_features(input_dict):
    """
    Engineer features EXACTLY as done in training
    This must match Train.py lines 128-161
    """
    df = pd.DataFrame([input_dict])
    
    # Time features - EXACT MATCH
    df['Hour'] = pd.to_datetime(df['Time of Day'], format='%H:%M', errors='coerce').dt.hour
    df['Is_Peak_Hour'] = df['Hour'].isin([7,8,9,10,17,18,19,20]).astype(int)  # ← 8 hours!
    df['Is_Night'] = ((df['Hour'] >= 22) | (df['Hour'] <= 5)).astype(int)
    df['Is_Weekend'] = df['Day of Week'].isin(['Saturday', 'Sunday']).astype(int)
    
    # Impact features - EXACT MATCH
    df['Fatal_Ratio'] = df['Number of Fatalities'] / (df['Number of Casualties'] + 1)
    df['Impact_Score'] = (df['Number of Fatalities'] * 20) + (df['Number of Casualties'] * 5) + (df['Number of Vehicles Involved'] * 2)  # ← Correct weights!
    df['Has_Fatalities'] = (df['Number of Fatalities'] > 0).astype(int)
    df['High_Casualties'] = (df['Number of Casualties'] >= 5).astype(int)
    df['Multiple_Fatalities'] = (df['Number of Fatalities'] >= 2).astype(int)
    
    # Risk features - EXACT MATCH
    df['Dangerous_Weather'] = df['Weather Conditions'].isin(['Foggy', 'Rainy', 'Stormy', 'Hazy']).astype(int)  # ← Includes Hazy!
    df['Bad_Road'] = df['Road Condition'].isin(['Wet', 'Under Construction', 'Damaged']).astype(int)
    df['Poor_Visibility'] = df['Lighting Conditions'].isin(['Dark', 'Dusk', 'Dawn']).astype(int)  # ← Includes Dawn!
    df['Excessive_Speed'] = (df['Speed Limit (km/h)'] > 90).astype(int)  # ← Greater than 90, not >=
    df['Alcohol_Risk'] = (df['Alcohol Involvement'] == 'Yes').astype(int)
    df['Multi_Vehicle'] = (df['Number of Vehicles Involved'] >= 3).astype(int)
    df['Dangerous_Location'] = df['Accident Location Details'].isin(['Curve', 'Bridge', 'Intersection']).astype(int)
    
    # Total risk score - EXACT MATCH with correct weights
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
    
    return df

# =============================================
# PREDICTION FUNCTION
# =============================================

def predict_severity(form_data):
    """Make prediction using ensemble model - EXACT MATCH TO TRAINING"""
    try:
        # Load models
        models = load_models()
        if not models:
            return None
        
        # Prepare data
        input_data = {
            'State Name': form_data['state'],
            'City Name': form_data['city'],
            'Year': int(form_data['year']),
            'Month': form_data['month'],
            'Day of Week': form_data['day'],
            'Time of Day': form_data['time'],
            'Number of Vehicles Involved': int(form_data['vehicles']),
            'Vehicle Type Involved': form_data['vehicle_type'],
            'Number of Casualties': int(form_data['casualties']),
            'Number of Fatalities': int(form_data['fatalities']),
            'Weather Conditions': form_data['weather'],
            'Road Type': form_data['road_type'],
            'Road Condition': form_data['road_condition'],
            'Lighting Conditions': form_data['lighting'],
            'Traffic Control Presence': form_data['traffic_control'],
            'Speed Limit (km/h)': int(form_data['speed']),
            'Driver Age': int(form_data['driver_age']),
            'Driver Gender': form_data['driver_gender'],
            'Driver License Status': form_data['license_status'],
            'Alcohol Involvement': form_data['alcohol'],
            'Accident Location Details': form_data['location_details']
        }
        
        # Engineer features (EXACT match to training)
        df = engineer_features(input_data)
        
        # Encode categorical variables
        categorical_cols = ['State Name', 'City Name', 'Month', 'Day of Week', 
                           'Vehicle Type Involved', 'Weather Conditions', 'Road Type',
                           'Road Condition', 'Lighting Conditions', 'Traffic Control Presence',
                           'Driver Gender', 'Driver License Status', 'Alcohol Involvement',
                           'Accident Location Details']
        
        for col in categorical_cols:
            if col in df.columns and col in models['label_encoders']:
                le = models['label_encoders'][col]
                try:
                    df[col] = le.transform(df[col].astype(str))
                except:
                    # Handle unseen labels
                    df[col] = 0
        
        # Drop Time of Day (not used in model)
        df = df.drop(['Time of Day'], axis=1)
        
        # Reorder columns to match training
        feature_cols = models['feature_columns']
        df = df[feature_cols]
        
        # Scale features
        X_scaled = models['scaler'].transform(df)
        
        # Predict
        prediction = models['ensemble'].predict(X_scaled)[0]
        probabilities = models['ensemble'].predict_proba(X_scaled)[0]
        
        # Decode prediction
        severity = models['target_encoder'].inverse_transform([prediction])[0]
        
        # Get class probabilities
        classes = models['target_encoder'].classes_
        prob_dict = {classes[i]: float(probabilities[i] * 100) for i in range(len(classes))}
        
        confidence = float(max(probabilities) * 100)
        
        return {
            'severity': severity,
            'confidence': confidence,
            'probabilities': prob_dict
        }
    
    except Exception as e:
        print(f"Prediction error: {e}")
        import traceback
        traceback.print_exc()
        return None

# =============================================
# DATA PROCESSING
# =============================================

def load_dataset():
    """Load the accident dataset"""
    try:
        df = pd.read_csv('data/accident_data_corrected.csv')
        return df
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return None

def get_valid_values(column_name):
    """Get valid values for a specific column from encoders"""
    try:
        models = load_models()
        if models and column_name in models['label_encoders']:
            le = models['label_encoders'][column_name]
            return list(le.classes_)
        return []
    except:
        return []

def save_prediction_log(user_id, username, input_data, result):
    """Save prediction to logs"""
    try:
        predictions_data = load_json(PREDICTIONS_FILE)
        
        log_entry = {
            'id': f"pred_{len(predictions_data.get('predictions', []))}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'user_id': user_id,
            'username': username,
            'timestamp': datetime.now().isoformat(),
            'input_data': input_data,
            'result': result
        }
        
        predictions_data.setdefault('predictions', []).append(log_entry)
        save_json(PREDICTIONS_FILE, predictions_data)
        return True
    except Exception as e:
        print(f"Error saving prediction log: {e}")
        return False

# =============================================
# VISUALIZATION DATA PREPARATION
# =============================================

def get_dashboard_stats():
    """Get statistics for dashboard"""
    try:
        df = load_dataset()
        if df is None:
            return {}
        
        stats = {
            'total_accidents': len(df),
            'fatal_count': len(df[df['Accident Severity'] == 'Fatal']),
            'serious_count': len(df[df['Accident Severity'] == 'Serious']),
            'minor_count': len(df[df['Accident Severity'] == 'Minor']),
            'total_casualties': int(df['Number of Casualties'].sum()),
            'total_fatalities': int(df['Number of Fatalities'].sum())
        }
        
        stats['fatal_percentage'] = round((stats['fatal_count'] / stats['total_accidents']) * 100, 1)
        stats['serious_percentage'] = round((stats['serious_count'] / stats['total_accidents']) * 100, 1)
        stats['minor_percentage'] = round((stats['minor_count'] / stats['total_accidents']) * 100, 1)
        
        return stats
    except Exception as e:
        print(f"Error getting dashboard stats: {e}")
        return {}

def prepare_chart_data():
    """Prepare data for all charts"""
    try:
        df = load_dataset()
        if df is None:
            return {}
        
        chart_data = {
            'severity': df['Accident Severity'].value_counts().to_dict(),
            'states': df['State Name'].value_counts().head(10).to_dict(),
            'weather': df['Weather Conditions'].value_counts().to_dict(),
            'vehicle_types': df['Vehicle Type Involved'].value_counts().to_dict(),
            'time_analysis': df.groupby('Month').size().to_dict(),
            'road_types': df['Road Type'].value_counts().to_dict()
        }
        
        return chart_data
    except Exception as e:
        print(f"Error preparing chart data: {e}")
        return {}

# =============================================
# VALIDATION FUNCTIONS
# =============================================

def validate_prediction_input(data):
    """Validate prediction form input"""
    errors = []
    
    # Check required fields
    required_fields = ['state', 'city', 'year', 'month', 'day', 'time', 'vehicles', 
                      'vehicle_type', 'casualties', 'fatalities', 'weather', 'road_type',
                      'road_condition', 'lighting', 'traffic_control', 'speed', 'driver_age',
                      'driver_gender', 'license_status', 'alcohol', 'location_details']
    
    for field in required_fields:
        if field not in data or not data[field]:
            errors.append(f"Missing required field: {field}")
    
    # Validate numeric ranges
    try:
        year = int(data.get('year', 0))
        if year < 2018 or year > 2025:
            errors.append("Year must be between 2018 and 2025")
    except:
        errors.append("Invalid year")
    
    try:
        vehicles = int(data.get('vehicles', 0))
        if vehicles < 1 or vehicles > 5:
            errors.append("Number of vehicles must be between 1 and 5")
    except:
        errors.append("Invalid number of vehicles")
    
    try:
        casualties = int(data.get('casualties', 0))
        fatalities = int(data.get('fatalities', 0))
        if casualties < 0 or casualties > 10:
            errors.append("Casualties must be between 0 and 10")
        if fatalities < 0 or fatalities > 5:
            errors.append("Fatalities must be between 0 and 5")
        if fatalities > casualties:
            errors.append("Fatalities cannot exceed casualties")
    except:
        errors.append("Invalid casualties or fatalities")
    
    try:
        speed = int(data.get('speed', 0))
        if speed < 30 or speed > 120:
            errors.append("Speed limit must be between 30 and 120 km/h")
    except:
        errors.append("Invalid speed")
    
    try:
        age = int(data.get('driver_age', 0))
        if age < 18 or age > 70:
            errors.append("Driver age must be between 18 and 70")
    except:
        errors.append("Invalid driver age")
    
    return errors

# =============================================
# UTILITY FUNCTIONS
# =============================================

def format_datetime(dt_string):
    """Format datetime string for display"""
    try:
        dt = datetime.fromisoformat(dt_string)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        return dt_string

def get_severity_color(severity):
    """Get color code for severity level"""
    colors = {
        'Fatal': '#dc2626',
        'Serious': '#f59e0b',
        'Minor': '#22c55e'
    }
    return colors.get(severity, '#6b7280')