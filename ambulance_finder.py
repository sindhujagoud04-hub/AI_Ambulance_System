
from geopy.distance import geodesic
from data import ambulances


def find_nearest_ambulance(
    patient_lat,
    patient_lon,
    max_distance_km=20
):
    # Only available ambulances
    available = ambulances[
        ambulances["status"] == "Available"
    ].copy()

    if available.empty:
        return None

    nearby_ambulances = []

    for _, ambulance in available.iterrows():

        distance = geodesic(
            (patient_lat, patient_lon),
            (
                ambulance["latitude"],
                ambulance["longitude"]
            )
        ).kilometers

        if distance <= max_distance_km:

            nearby_ambulances.append({
                "ambulance_id": ambulance["ambulance_id"],
                "latitude": ambulance["latitude"],
                "longitude": ambulance["longitude"],
                "status": ambulance["status"],
                "type": ambulance["type"],
                "distance_km": round(distance, 2)
            })

    if not nearby_ambulances:
        return None

    nearby_ambulances.sort(
        key=lambda x: x["distance_km"]
    )

    return nearby_ambulances[0]
