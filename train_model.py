
import pandas as pd
import joblib
import os

from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

# Simulated training dataset
data = {
    "emergency_type": [
        "Accident", "Accident", "Accident", "Accident",
        "Heart Attack", "Heart Attack", "Heart Attack",
        "Breathing Problem", "Breathing Problem",
        "Stroke", "Stroke", "Burn Injury",
        "Burn Injury", "Other", "Other", "Other",
        "Accident", "Heart Attack", "Breathing Problem",
        "Other"
    ],

    "conscious": [
        "No", "Yes", "Yes", "Yes",
        "No", "Yes", "Yes",
        "No", "Yes",
        "No", "Yes", "Yes",
        "Yes", "Yes", "Yes", "Yes",
        "Yes", "No", "Yes", "Yes"
    ],

    "breathing": [
        "No", "Yes", "Yes", "Yes",
        "No", "Yes", "Yes",
        "No", "Yes",
        "Yes", "Yes", "Yes",
        "Yes", "Yes", "Yes", "Yes",
        "Yes", "No", "No", "Yes"
    ],

    "bleeding": [
        "Heavy", "Heavy", "Mild", "None",
        "None", "None", "None",
        "None", "None",
        "None", "None", "Heavy",
        "Mild", "None", "None", "None",
        "Mild", "None", "None", "None"
    ],

    "age": [
        30, 25, 40, 20, 65, 55, 45, 60, 35, 70,
        50, 25, 30, 40, 20, 60, 35, 65, 45, 28
    ],

    "severity": [
        "Critical", "High", "Medium", "Low",
        "Critical", "High", "Medium",
        "Critical", "High",
        "Critical", "High", "High",
        "Medium", "Medium", "Low", "Low",
        "Medium", "Critical", "High", "Low"
    ]
}

df = pd.DataFrame(data)

X = df.drop("severity", axis=1)
y = df["severity"]

categorical_features = [
    "emergency_type",
    "conscious",
    "breathing",
    "bleeding"
]

numerical_features = ["age"]

preprocessor = ColumnTransformer([
    ("categorical", OneHotEncoder(handle_unknown="ignore"),
     categorical_features),
    ("numerical", "passthrough", numerical_features)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        random_state=42
    ))
])

model.fit(X, y)

os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/severity_model.pkl")

print("AI model trained successfully!")
print("Model saved in models/severity_model.pkl")

print("\nTraining data distribution:")
print(y.value_counts())
