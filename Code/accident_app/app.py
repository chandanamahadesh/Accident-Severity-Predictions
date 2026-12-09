from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
from datetime import datetime
import pandas as pd
import numpy as np
import joblib
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# File paths
USERS_FILE = 'data/users.json'
PREDICTIONS_FILE = 'data/predictions.json'
DATASET_FILE = 'data/accident_data_corrected.csv'

# Load ML models
models = {}
try:
    models['ensemble'] = joblib.load('models/ensemble_model.pkl')
    models['scaler'] = joblib.load('models/scaler.pkl')
    models['label_encoders'] = joblib.load('models/label_encoders.pkl')
    models['target_encoder'] = joblib.load('models/target_encoder.pkl')
    models['feature_columns'] = joblib.load('models/feature_columns.pkl')
    print("✓ Models loaded successfully")
except Exception as e:
    print(f"✗ Error loading models: {e}")

# Helper Functions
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

def load_json(filepath):
    """Load JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_json(filepath, data):
    """Save JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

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

def predict_severity(form_data):
    """
    EXACT COPY from Testing.py - predict function
    """
    try:
        # Prepare input dictionary
        input_dict = {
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
        for col, encoder in models['label_encoders'].items():
            if col in df.columns:
                df[col] = encoder.transform(df[col].astype(str))
        
        # Drop Time of Day
        df = df.drop(['Time of Day'], axis=1)
        
        # Reorder columns to match training
        df = df[models['feature_columns']]
        
        # Scale
        X_scaled = models['scaler'].transform(df)
        
        # Predict
        prediction = models['ensemble'].predict(X_scaled)[0]
        probabilities = models['ensemble'].predict_proba(X_scaled)[0]
        
        severity = models['target_encoder'].inverse_transform([prediction])[0]
        confidence = max(probabilities) * 100
        
        prob_dict = {
            models['target_encoder'].classes_[i]: probabilities[i] * 100
            for i in range(len(models['target_encoder'].classes_))
        }
        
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

# Initialize JSON files
init_json_files()

# Routes
@app.route('/')
def index():
    # Show landing page for guests
    if 'user_id' not in session:
        return render_template('index.html')
    
    # Redirect logged-in users
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('home'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users_data = load_json(USERS_FILE)
        
        # Check in users
        for user in users_data.get('users', []):
            if user['username'] == username and check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = 'user'
                flash('Login successful!', 'success')
                return redirect(url_for('home'))
        
        # Check in admins
        for admin in users_data.get('admins', []):
            if admin['username'] == username and check_password_hash(admin['password_hash'], password):
                session['user_id'] = admin['id']
                session['username'] = admin['username']
                session['role'] = 'admin'
                flash('Admin login successful!', 'success')
                return redirect(url_for('admin_dashboard'))
        
        flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'user')
        
        users_data = load_json(USERS_FILE)
        
        # Check if username exists
        all_users = users_data.get('users', []) + users_data.get('admins', [])
        if any(u['username'] == username for u in all_users):
            flash('Username already exists', 'danger')
            return redirect(url_for('signup'))
        
        # Create new user
        new_user = {
            'id': f"{role}_{len(users_data.get(role + 's', []))}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'username': username,
            'email': email,
            'password_hash': generate_password_hash(password),
            'role': role,
            'created_at': datetime.now().isoformat()
        }
        
        if role == 'admin':
            users_data.setdefault('admins', []).append(new_user)
        else:
            users_data.setdefault('users', []).append(new_user)
        
        save_json(USERS_FILE, users_data)
        flash('Account created successfully! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('login'))

@app.route('/home')
@login_required
def home():
    return render_template('home.html')

@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    if request.method == 'POST':
        # Get form data
        form_data = request.form.to_dict()
        
        # Make prediction
        result = predict_severity(form_data)
        
        if result:
            # Save prediction log
            predictions_data = load_json(PREDICTIONS_FILE)
            
            log_entry = {
                'id': f"pred_{len(predictions_data.get('predictions', []))}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                'user_id': session['user_id'],
                'username': session['username'],
                'timestamp': datetime.now().isoformat(),
                'input_data': form_data,
                'result': result
            }
            
            predictions_data.setdefault('predictions', []).append(log_entry)
            save_json(PREDICTIONS_FILE, predictions_data)
            
            return jsonify({'success': True, 'result': result})
        else:
            return jsonify({'success': False, 'error': 'Prediction failed'})
    
    return render_template('prediction.html')

@app.route('/maps')
@login_required
def maps():
    return render_template('maps.html')

@app.route('/api/accidents')
@login_required
def get_accidents():
    """API endpoint to get accident data for maps"""
    try:
        df = pd.read_csv(DATASET_FILE)
        # Return first 500 records with relevant columns
        data = df[['State Name', 'City Name', 'Number of Casualties', 'Number of Fatalities', 
                   'Accident Severity']].head(500).to_dict('records')
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    # Load dataset
    try:
        df = pd.read_csv(DATASET_FILE)
        
        # Calculate statistics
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
        
        # Load prediction logs
        predictions_data = load_json(PREDICTIONS_FILE)
        recent_predictions = predictions_data.get('predictions', [])[-20:]  # Last 20
        recent_predictions.reverse()
        
        return render_template('admin_dashboard.html', stats=stats, recent_predictions=recent_predictions)
    
    except Exception as e:
        flash(f'Error loading dashboard: {e}', 'danger')
        return render_template('admin_dashboard.html', stats={}, recent_predictions=[])

@app.route('/api/chart-data')
@admin_required
def get_chart_data():
    """API endpoint to get data for charts"""
    try:
        df = pd.read_csv(DATASET_FILE)
        
        chart_data = {
            'severity': df['Accident Severity'].value_counts().to_dict(),
            'states': df['State Name'].value_counts().head(10).to_dict(),
            'weather': df['Weather Conditions'].value_counts().to_dict(),
            'vehicle_types': df['Vehicle Type Involved'].value_counts().to_dict(),
            'time_analysis': df.groupby('Month').size().to_dict()
        }
        
        return jsonify({'success': True, 'data': chart_data})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)