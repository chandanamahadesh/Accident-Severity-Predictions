# Accident Severity Prediction

A machine learning web application that predicts how severe a road accident is likely to be, based on conditions such as weather, road type, lighting, and time.

## Features
- Predicts accident severity using trained ML models (individual models and an ensemble)
- User signup and login
- Prediction form with results page
- Saves prediction history

## Tech Stack
- Python, Flask
- Pandas, NumPy, scikit-learn, Joblib
- HTML templates

## Project Structure
- app.py: Flask app and routes
- utils.py: helper functions
- config.py: settings
- templates/: HTML pages (signup, prediction)
- saved_models/: trained models, encoders, and scaler (.pkl)
- data/: dataset and app data

## How to Run
1. Install requirements: pip install flask pandas numpy scikit-learn joblib
2. Run: python app.py
3. Open http://127.0.0.1:5000 in your browser
