
import streamlit as st
import pandas as pd
import uuid
from data import ambulances, hospitals
from ambulance_finder import find_nearest_ambulance
from hospital_finder import find_nearest_hospital
from database import create_database, save_emergency, get_all_emergencies

create_database()

st.set_page_config(
    page_title="AI Ambulance System",
    page_icon="🚑",
    layout="wide"
)

st.title("🚑 AI-Powered Ambulance & Emergency Coordination System")

st.markdown("### Emergency Management Dashboard")

# Dashboard metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Ambulances", len(ambulances))

with col2:
    available = len(
        ambulances[ambulances["status"] == "Available"]
    )
    st.metric("Available Ambulances", available)

with col3:
    st.metric("Total Hospitals", len(hospitals))

st.divider()

# Ambulance details
st.subheader("🚑 Ambulance Information")
st.dataframe(ambulances, width="stretch")

# Hospital details
st.subheader("🏥 Hospital Information")
st.dataframe(hospitals, width="stretch")

st.success("Emergency coordination dashboard is working!")



# =====================================
# EMERGENCY PATIENT REGISTRATION
# =====================================

st.divider()

st.header("🚨 Emergency Patient Registration")

with st.form("emergency_form"):

    patient_name = st.text_input("Patient Name")

    age = st.number_input(
        "Patient Age",
        min_value=0,
        max_value=120,
        value=25
    )

    emergency_type = st.selectbox(
        "Emergency Type",
        [
            "Accident",
            "Heart Attack",
            "Breathing Problem",
            "Stroke",
            "Burn Injury",
            "Other"
        ]
    )

    severity = st.selectbox(
        "Emergency Severity",
        ["Critical", "High", "Medium", "Low"]
    )

    col1, col2 = st.columns(2)

    with col1:
        latitude = st.number_input(
            "Patient Latitude",
            value=17.3850,
            format="%.6f"
        )

    with col2:
        longitude = st.number_input(
            "Patient Longitude",
            value=78.4867,
            format="%.6f"
        )

    contact = st.text_input("Contact Number")

    submitted = st.form_submit_button(
        "🚑 Register Emergency"
    )


if submitted:

    if not patient_name.strip():
        st.error("Please enter patient name.")

    elif len(contact.strip()) < 10:
        st.error("Please enter a valid contact number.")

    else:

        st.session_state["emergency"] = {
            "Emergency ID": "EMG-" + str(uuid.uuid4())[:6].upper(),
            "Patient Name": patient_name,
            "Age": age,
            "Emergency Type": emergency_type,
            "Severity": severity,
            "Latitude": latitude,
            "Longitude": longitude,
            "Contact": contact
        }

        save_emergency(st.session_state["emergency"])

        st.success("Emergency Registered Successfully!")

        st.write(
            "Emergency ID:",
            st.session_state["emergency"]["Emergency ID"]
        )

        st.json(st.session_state["emergency"])


# =====================================
# NEAREST AMBULANCE SELECTION
# =====================================

from ambulance_finder import find_nearest_ambulance

st.divider()

st.header("🚑 Nearest Ambulance Finder")

if "emergency" in st.session_state:

    emergency = st.session_state["emergency"]

    result = find_nearest_ambulance(
        emergency["Latitude"],
        emergency["Longitude"]
    )

    if result:

        st.success("Nearest available ambulance found!")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Ambulance ID",
                result["ambulance_id"]
            )

        with col2:
            st.metric(
                "Distance",
                f'{result["distance_km"]:.2f} KM'
            )

        with col3:
            st.metric(
                "Ambulance Type",
                result["type"]
            )

    else:
        st.warning("No available ambulances!")

else:
    st.info("Please register an emergency first.")


# =====================================
# INTERACTIVE EMERGENCY MAP
# =====================================

from map_view import create_emergency_map
from streamlit_folium import st_folium

st.divider()

st.header("🗺️ Emergency Location Tracking Map")

if "emergency" in st.session_state:

    emergency = st.session_state["emergency"]

    patient_lat = emergency["Latitude"]
    patient_lon = emergency["Longitude"]

    ambulance = find_nearest_ambulance(
        patient_lat,
        patient_lon
    )

    hospital = find_nearest_hospital(
        patient_lat,
        patient_lon
    )

    emergency_map = create_emergency_map(
        patient_lat,
        patient_lon,
        ambulance,
        hospital
    )

    st_folium(
        emergency_map,
        width=1000,
        height=550
    )

    st.caption(
        "Red: Patient | Green: Available Ambulance | "
        "Gray: Busy Ambulance | Blue: Hospital"
    )

else:
    st.info("Register an emergency to display the map.")

st.divider()

st.header("📋 Emergency Records Database")

records = get_all_emergencies()

if records:
    import pandas as pd

    columns = [
        "ID", "Emergency ID", "Patient Name", "Age",
        "Emergency Type", "Severity", "Latitude",
        "Longitude", "Contact", "Created At"
    ]

    records_df = pd.DataFrame(records, columns=columns)

    st.dataframe(records_df, width="stretch")

else:
    st.info("No emergency records found.")


# =====================================
# EMERGENCY COORDINATION REPORT
# =====================================

st.divider()

st.header("🚨 Emergency Coordination Report")

if "emergency" in st.session_state:

    emergency = st.session_state["emergency"]

    ambulance = find_nearest_ambulance(
        emergency["Latitude"],
        emergency["Longitude"]
    )

    hospital = find_nearest_hospital(
        emergency["Latitude"],
        emergency["Longitude"]
    )

    st.subheader("👤 Patient Details")

    st.write("Patient:", emergency["Patient Name"])
    st.write("Emergency ID:", emergency["Emergency ID"])
    st.write("Emergency Type:", emergency["Emergency Type"])
    st.write("Severity:", emergency["Severity"])

    st.divider()

    st.subheader("🚑 Ambulance Assignment")

    if ambulance:

        st.success("Available ambulance identified!")

        st.write("Ambulance ID:", ambulance["ambulance_id"])
        st.write("Ambulance Type:", ambulance["type"])
        st.write(
            "Distance:",
            round(ambulance["distance_km"], 2),
            "KM"
        )

    else:
        st.error("No available ambulance found.")

    st.divider()

    st.subheader("🏥 Hospital Assignment")

    if hospital:

        st.success("Hospital with available beds identified!")

        st.write("Hospital:", hospital["hospital_name"])
        st.write("Available Beds:", hospital["beds_available"])
        st.write(
            "Distance:",
            round(hospital["distance_km"], 2),
            "KM"
        )

    else:
        st.error("No hospital with available beds found.")

    st.divider()

    if ambulance and hospital:

        st.success("Emergency Coordination Analysis Completed!")

        st.info(
            "The system has identified a nearby ambulance "
            "and a hospital with available beds. "
            "This is a simulated recommendation, not a real dispatch."
        )

else:

    st.info("Please register an emergency first.")

from analytics import show_analytics

st.divider()

show_analytics()

