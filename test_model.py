
import joblib
import pandas as pd

model = joblib.load("models/severity_model.pkl")

patient = pd.DataFrame([{
    "emergency_type": "Accident",
    "conscious": "No",
    "breathing": "No",
    "bleeding": "Heavy",
    "age": 35
}])

prediction = model.predict(patient)

print("AI Emergency Severity:", prediction[0])
