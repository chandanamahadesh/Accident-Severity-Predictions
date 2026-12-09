import os

class Config:
    """Application configuration"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-change-this-in-production-12345'
    DEBUG = True
    
    # Google Maps API Key
    GOOGLE_MAPS_API_KEY = 'YOUR_GOOGLE_MAPS_API_KEY_HERE'
    
    # File paths
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Data files
    USERS_FILE = os.path.join(BASE_DIR, 'data', 'users.json')
    PREDICTIONS_FILE = os.path.join(BASE_DIR, 'data', 'predictions.json')
    DATASET_FILE = os.path.join(BASE_DIR, 'data', 'accident_data_corrected.csv')
    
    # Model files
    MODELS_DIR = os.path.join(BASE_DIR, 'models')
    ENSEMBLE_MODEL = os.path.join(MODELS_DIR, 'ensemble_model.pkl')
    SCALER_MODEL = os.path.join(MODELS_DIR, 'scaler.pkl')
    LABEL_ENCODERS = os.path.join(MODELS_DIR, 'label_encoders.pkl')
    TARGET_ENCODER = os.path.join(MODELS_DIR, 'target_encoder.pkl')
    FEATURE_COLUMNS = os.path.join(MODELS_DIR, 'feature_columns.pkl')
    
    # Session settings
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour in seconds
    
    # Upload settings (if needed in future)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Pagination
    PREDICTIONS_PER_PAGE = 20
    
    # Application info
    APP_NAME = 'Road Accident Severity Prediction System'
    APP_VERSION = '1.0.0'
    APP_AUTHOR = 'Your Name'
    
    # Valid input values for validation
    VALID_STATES = [
        'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chandigarh',
        'Chhattisgarh', 'Delhi', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh',
        'Jammu and Kashmir', 'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh',
        'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha',
        'Puducherry', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana',
        'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal'
    ]
    
    VALID_CITIES = [
        'Ahmedabad', 'Bangalore', 'Chennai', 'Coimbatore', 'Durgapur', 'Dwarka',
        'Jaipur', 'Jodhpur', 'Kanpur', 'Kolkata', 'Lucknow', 'Madurai',
        'Mangalore', 'Mumbai', 'Mysore', 'Nagpur', 'New Delhi', 'Pune',
        'Rohini', 'Siliguri', 'Surat', 'Tirupati', 'Udaipur', 'Unknown',
        'Vadodara', 'Varanasi', 'Vijayawada', 'Visakhapatnam'
    ]
    
    VALID_MONTHS = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    
    VALID_DAYS = [
        'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
    ]
    
    VALID_VEHICLE_TYPES = [
        'Auto-Rickshaw', 'Bus', 'Car', 'Cycle', 'Pedestrian', 'Truck', 'Two-Wheeler'
    ]
    
    VALID_WEATHER = ['Clear', 'Foggy', 'Hazy', 'Rainy', 'Stormy']
    
    VALID_ROAD_TYPES = ['National Highway', 'State Highway', 'Urban Road', 'Village Road']
    
    VALID_ROAD_CONDITIONS = ['Damaged', 'Dry', 'Under Construction', 'Wet']
    
    VALID_LIGHTING = ['Dark', 'Dawn', 'Daylight', 'Dusk']
    
    VALID_TRAFFIC_CONTROL = ['Police Checkpost', 'Signals', 'Signs']
    
    VALID_GENDERS = ['Male', 'Female']
    
    VALID_LICENSE_STATUS = ['Valid', 'Expired']
    
    VALID_ALCOHOL = ['No', 'Yes']
    
    VALID_LOCATION_DETAILS = ['Bridge', 'Curve', 'Intersection', 'Straight Road']
    
    # Severity color mapping
    SEVERITY_COLORS = {
        'Fatal': '#dc2626',      # Red
        'Serious': '#f59e0b',    # Yellow/Orange
        'Minor': '#22c55e'       # Green
    }