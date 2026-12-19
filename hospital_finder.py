
import requests
import pandas as pd
import streamlit as st
from geopy.distance import geodesic

PHOTON_URL = "https://photon.komoot.io/api/"


@st.cache_data(ttl=300, show_spinner=False)
def find_nearby_hospitals(patient_lat, patient_lon, radius=10000):

    headers = {
        "User-Agent": "EMSProAcademicProject/1.0",
        "Accept": "application/json"
    }

    hospital_list = []

    # Search both commonly used OSM hospital tags
    hospital_tags = [
        "amenity:hospital",
        "healthcare:hospital"
    ]

    for tag in hospital_tags:

        params = {
            "q": "hospital",
            "lat": patient_lat,
            "lon": patient_lon,
            "limit": 50,
            "osm_tag": tag,
            "lang": "en"
        }

        try:
            response = requests.get(
                PHOTON_URL,
                params=params,
                headers=headers,
                timeout=20
            )

            response.raise_for_status()

            data = response.json()

            for feature in data.get("features", []):

                properties = feature.get("properties", {})
                coordinates = feature.get(
                    "geometry", {}
                ).get("coordinates", [])

                if len(coordinates) < 2:
                    continue

                lon = float(coordinates[0])
                lat = float(coordinates[1])

                distance = geodesic(
                    (patient_lat, patient_lon),
                    (lat, lon)
                ).kilometers

                if distance > radius / 1000:
                    continue

                name = properties.get(
                    "name",
                    "Unnamed Hospital"
                )

                address_parts = [
                    properties.get("street"),
                    properties.get("city"),
                    properties.get("postcode"),
                    properties.get("state")
                ]

                address = ", ".join(
                    str(part)
                    for part in address_parts
                    if part
                )

                hospital_list.append({
                    "hospital_id": str(
                        properties.get("osm_id", "")
                    ),
                    "hospital_name": name,
                    "latitude": lat,
                    "longitude": lon,
                    "distance_km": round(distance, 2),
                    "address": address or "Address not available",
                    "phone": properties.get(
                        "phone",
                        "Not available"
                    ),
                    "beds_available": "Not provided"
                })

        except requests.RequestException as error:
            print("Photon connection error:", error)

        except ValueError as error:
            print("Photon response error:", error)

    df = pd.DataFrame(hospital_list)

    if not df.empty:

        df = df.drop_duplicates(
            subset=["hospital_name", "latitude", "longitude"]
        )

        df = df.sort_values(
            "distance_km"
        ).reset_index(drop=True)

    return df


def find_nearest_hospital(patient_lat, patient_lon):

    hospitals_df = find_nearby_hospitals(
        patient_lat,
        patient_lon,
        radius=10000
    )

    if hospitals_df.empty:
        return None

    return hospitals_df.iloc[0].to_dict()
