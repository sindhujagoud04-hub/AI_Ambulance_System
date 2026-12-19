
import pandas as pd

# Simulated ambulance information
ambulances = pd.DataFrame({
    "ambulance_id": ["AMB101", "AMB102", "AMB103", "AMB104", "AMB105"],
    "latitude": [17.3850, 17.4000, 17.3600, 17.4200, 17.3750],
    "longitude": [78.4867, 78.4700, 78.4900, 78.4500, 78.5100],
    "status": ["Available", "Busy", "Available", "Available", "Busy"],
    "type": ["Basic", "Advanced", "Basic", "Advanced", "Basic"]
})

# Simulated hospital information
hospitals = pd.DataFrame({
    "hospital_id": ["H101", "H102", "H103", "H104"],
    "hospital_name": [
        "City General Hospital",
        "Sunrise Hospital",
        "Emergency Care Hospital",
        "Metro Multi Speciality Hospital"
    ],
    "latitude": [17.3900, 17.4100, 17.3550, 17.4300],
    "longitude": [78.4800, 78.4600, 78.4950, 78.4400],
    "beds_available": [12, 8, 15, 5]
})
