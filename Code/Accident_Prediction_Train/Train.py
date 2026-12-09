import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import warnings
import os

warnings.filterwarnings('ignore')

# ======================================================
# STEP 1: LOAD DATASET
# ======================================================
df = pd.read_csv('accident_data.csv')
print("Dataset Loaded")

# ======================================================
# STEP 2: INTELLIGENT RELABELING
# ======================================================
def intelligent_relabel(row):
    fatalities = row['Number of Fatalities']
    casualties = row['Number of Casualties']
    vehicles = row['Number of Vehicles Involved']
    speed = row['Speed Limit (km/h)']
    alcohol = row['Alcohol Involvement']
    weather = row['Weather Conditions']
    road = row['Road Condition']
    lighting = row['Lighting Conditions']
    location = row['Accident Location Details']

    if fatalities >= 3:
        return 'Fatal'
    if fatalities >= 2 and casualties >= 4:
        return 'Fatal'
    if fatalities >= 2 and alcohol == 'Yes':
        return 'Fatal'
    if fatalities >= 2 and speed >= 100:
        return 'Fatal'
    if fatalities >= 2 and weather in ['Foggy', 'Stormy']:
        return 'Fatal'

    if fatalities >= 1:
        return 'Serious'
    if casualties >= 7:
        return 'Serious'
    if casualties >= 5 and alcohol == 'Yes':
        return 'Serious'
    if casualties >= 5 and speed >= 90:
        return 'Serious'
    if casualties >= 4 and vehicles >= 4:
        return 'Serious'
    if casualties >= 4 and lighting == 'Dark':
        return 'Serious'

    return 'Minor'

df['Corrected_Severity'] = df.apply(intelligent_relabel, axis=1)
df.to_csv('accident_data_corrected.csv', index=False)

# ======================================================
# STEP 3: FEATURE ENGINEERING
# ======================================================
df['Hour'] = pd.to_datetime(df['Time of Day'], format='%H:%M', errors='coerce').dt.hour
df['Is_Peak_Hour'] = df['Hour'].isin([7,8,9,10,17,18,19,20]).astype(int)
df['Is_Night'] = ((df['Hour'] >= 22) | (df['Hour'] <= 5)).astype(int)
df['Is_Weekend'] = df['Day of Week'].isin(['Saturday','Sunday']).astype(int)

df['Fatal_Ratio'] = df['Number of Fatalities'] / (df['Number of Casualties'] + 1)
df['Impact_Score'] = (df['Number of Fatalities']*20) + (df['Number of Casualties']*5)
df['Has_Fatalities'] = (df['Number of Fatalities'] > 0).astype(int)
df['High_Casualties'] = (df['Number of Casualties'] >= 5).astype(int)
df['Multiple_Fatalities'] = (df['Number of Fatalities'] >= 2).astype(int)

df['Dangerous_Weather'] = df['Weather Conditions'].isin(['Foggy','Rainy','Stormy']).astype(int)
df['Bad_Road'] = df['Road Condition'].isin(['Wet','Under Construction']).astype(int)
df['Poor_Visibility'] = df['Lighting Conditions'].isin(['Dark','Dusk','Dawn']).astype(int)
df['Excessive_Speed'] = (df['Speed Limit (km/h)'] > 90).astype(int)
df['Alcohol_Risk'] = (df['Alcohol Involvement'] == 'Yes').astype(int)
df['Multi_Vehicle'] = (df['Number of Vehicles Involved'] >= 3).astype(int)

df['Total_Risk_Score'] = (
    df['Multiple_Fatalities']*10 +
    df['Has_Fatalities']*5 +
    df['High_Casualties']*5 +
    df['Dangerous_Weather']*2 +
    df['Bad_Road']*2 +
    df['Poor_Visibility']*2 +
    df['Excessive_Speed']*3 +
    df['Alcohol_Risk']*5 +
    df['Multi_Vehicle']*2
)

# ======================================================
# STEP 4: ENCODING
# ======================================================
label_encoders = {}
categorical_cols = [
    'State Name','City Name','Month','Day of Week',
    'Vehicle Type Involved','Weather Conditions','Road Type',
    'Road Condition','Lighting Conditions','Traffic Control Presence',
    'Driver Gender','Driver License Status','Alcohol Involvement',
    'Accident Location Details'
]

for col in categorical_cols:
    if col in df.columns:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col].astype(str))
        label_encoders[col] = le

# ======================================================
# STEP 5: DATA PREPARATION
# ======================================================
X = df.drop(['Accident Severity','Corrected_Severity','Time of Day'], axis=1)
y = df['Corrected_Severity']

le_target = LabelEncoder()
y_encoded = le_target.fit_transform(y)

X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# ======================================================
# STEP 6: TRAIN & EVALUATE MODELS
# ======================================================
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Decision Tree": DecisionTreeClassifier(max_depth=20),
    "Random Forest": RandomForestClassifier(n_estimators=300, max_depth=20),
    "XGBoost": XGBClassifier(n_estimators=300, max_depth=10, learning_rate=0.05,
                             eval_metric='mlogloss', use_label_encoder=False),
    "SVM": SVC(kernel='rbf', probability=True),
    "Naive Bayes": GaussianNB()
}

trained_models = {}

for name, model in models.items():
    print(f"\n================ {name} ================")
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    print(f"Accuracy: {accuracy_score(y_test, y_pred)*100:.2f}%")
    print("Classification Report:")
    print(classification_report(y_test, y_pred, target_names=le_target.classes_))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    trained_models[name] = model

# ======================================================
# STEP 7: ENSEMBLE MODEL
# ======================================================
ensemble = VotingClassifier(
    estimators=[
        ('lr', trained_models['Logistic Regression']),
        ('dt', trained_models['Decision Tree']),
        ('rf', trained_models['Random Forest']),
        ('xgb', trained_models['XGBoost']),
        ('svm', trained_models['SVM']),
        ('nb', trained_models['Naive Bayes'])
    ],
    voting='soft',
    weights=[1,1,2,3,2,1]
)

ensemble.fit(X_train, y_train)
ensemble_pred = ensemble.predict(X_test)

print("\n================ ENSEMBLE MODEL ================")
print(f"Accuracy: {accuracy_score(y_test, ensemble_pred)*100:.2f}%")
print(classification_report(y_test, ensemble_pred, target_names=le_target.classes_))
print(confusion_matrix(y_test, ensemble_pred))

# ======================================================
# STEP 8: SAVE MODELS
# ======================================================
os.makedirs('saved_models', exist_ok=True)

joblib.dump(ensemble, 'saved_models/ensemble_model.pkl')
joblib.dump(trained_models, 'saved_models/all_models.pkl')
joblib.dump(scaler, 'saved_models/scaler.pkl')
joblib.dump(label_encoders, 'saved_models/label_encoders.pkl')
joblib.dump(le_target, 'saved_models/target_encoder.pkl')
joblib.dump(X.columns.tolist(), 'saved_models/feature_columns.pkl')

print("\n✅ All models trained, evaluated, and saved successfully")
