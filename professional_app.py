
import streamlit as st
import pandas as pd
import uuid

from streamlit_geolocation import streamlit_geolocation

from data import ambulances
from database import (
    create_database,
    save_emergency,
    get_all_emergencies
)
from ambulance_finder import find_nearest_ambulance
from hospital_finder import (
    find_nearest_hospital,
    find_nearby_hospitals
)
from map_view import create_emergency_map
from streamlit_folium import st_folium


# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="EMS Pro | Emergency Command Center",
    page_icon="🚑",
    layout="wide",
    initial_sidebar_state="expanded"
)

create_database()


# =========================================
# PROFESSIONAL CSS
# =========================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background-color: #172D46;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 3px 10px rgba(15,40,70,0.05);
}

[data-testid="stMetricValue"] {
    color: #173B63;
    font-weight: 800;
}

h1, h2, h3 {
    color: #193B5A !important;
    font-weight: 750;
}

.stButton > button,
.stFormSubmitButton > button {
    background-color: #D62839;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 650;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #A91D2C;
    color: white;
}

[data-testid="stForm"] {
    background: #FFFFFF;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
}

hr {
    border-color: #DCE4EE;
}
</style>
""", unsafe_allow_html=True)


# =========================================
# DATABASE
# =========================================

def load_emergency_data():

    records = get_all_emergencies()

    columns = [
        "ID",
        "Emergency ID",
        "Patient Name",
        "Age",
        "Emergency Type",
        "Severity",
        "Latitude",
        "Longitude",
        "Contact",
        "Created At"
    ]

    if records:
        return pd.DataFrame(records, columns=columns)

    return pd.DataFrame(columns=columns)


# =========================================
# SIDEBAR
# =========================================

with st.sidebar:

    st.markdown("# 🚑 EMS PRO")
    st.caption("EMERGENCY MANAGEMENT SYSTEM")

    st.divider()

    page = st.radio(
        "MAIN MENU",
        [
            "Overview",
            "Emergency Requests",
            "Ambulance Dispatch",
            "Live Monitoring",
            "Hospitals",
            "Reports & Analytics"
        ]
    )

    st.divider()

    st.caption("SYSTEM STATUS")
    st.success("● System Online")

    st.caption("Version 2.0.0")
    st.caption("Academic Project | 2026")


# =========================================
# HEADER
# =========================================

header1, header2 = st.columns([4, 1])

with header1:
    st.title("🚑 Emergency Command Center")
    st.caption(
        "AI-POWERED AMBULANCE & HOSPITAL COORDINATION SYSTEM"
    )

with header2:
    st.success("SYSTEM ONLINE")

st.divider()


# =========================================
# COMMON DATA
# =========================================

emergency_df = load_emergency_data()

available = len(
    ambulances[ambulances["status"] == "Available"]
)

busy = len(ambulances) - available


# =========================================
# PAGE 1: OVERVIEW
# =========================================

if page == "Overview":

    st.subheader("Operational Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Requests", len(emergency_df))
    col2.metric("Available Ambulances", available)
    col3.metric("Busy Ambulances", busy)
    col4.metric("Hospital Search", "Live OSM")

    st.divider()

    left, right = st.columns([1.3, 1])

    with left:

        st.subheader("Recent Emergency Requests")

        if not emergency_df.empty:

            st.dataframe(
                emergency_df[
                    [
                        "Emergency ID",
                        "Patient Name",
                        "Emergency Type",
                        "Severity"
                    ]
                ].head(5),
                width="stretch",
                hide_index=True
            )

        else:
            st.info("No emergency requests registered.")

    with right:

        st.subheader("Ambulance Fleet Status")

        st.dataframe(
            ambulances[
                ["ambulance_id", "status", "type"]
            ],
            width="stretch",
            hide_index=True
        )

    st.divider()

    st.subheader("Hospital Network")

    st.info(
        "Real nearby hospitals are searched through "
        "OpenStreetMap on the Hospitals page."
    )


# =========================================
# PAGE 2: EMERGENCY REGISTRATION
# =========================================

elif page == "Emergency Requests":

    st.subheader("🚨 Register New Emergency")
    st.caption("Enter patient information and location.")

    st.markdown("#### 📍 Patient Location")

    location = streamlit_geolocation()

    if location and location.get("latitude") is not None:

        latitude = float(location["latitude"])
        longitude = float(location["longitude"])

        st.success("GPS location detected!")

        c1, c2 = st.columns(2)

        c1.metric("Latitude", f"{latitude:.6f}")
        c2.metric("Longitude", f"{longitude:.6f}")

    else:

        st.warning(
            "GPS unavailable. Allow location permission "
            "or enter coordinates manually."
        )

        c1, c2 = st.columns(2)

        with c1:
            latitude = st.number_input(
                "Patient Latitude",
                value=17.3850,
                format="%.6f",
                key="manual_latitude"
            )

        with c2:
            longitude = st.number_input(
                "Patient Longitude",
                value=78.4867,
                format="%.6f",
                key="manual_longitude"
            )

    st.divider()

    with st.form("professional_emergency_form"):

        patient_name = st.text_input("Patient Full Name")

        c1, c2 = st.columns(2)

        with c1:
            age = st.number_input(
                "Patient Age",
                min_value=0,
                max_value=120,
                value=25
            )

        with c2:
            contact = st.text_input("Contact Number")

        c1, c2 = st.columns(2)

        with c1:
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

        with c2:
            severity = st.selectbox(
                "Emergency Severity",
                ["Critical", "High", "Medium", "Low"]
            )

        submitted = st.form_submit_button(
            "🚑 Register Emergency",
            use_container_width=True
        )

    if submitted:

        if not patient_name.strip():
            st.error("Please enter patient name.")

        elif (
            not contact.strip().isdigit()
            or len(contact.strip()) != 10
        ):
            st.error("Enter a valid 10-digit contact number.")

        else:

            emergency = {
                "Emergency ID": (
                    "EMG-" + uuid.uuid4().hex[:8].upper()
                ),
                "Patient Name": patient_name.strip(),
                "Age": int(age),
                "Emergency Type": emergency_type,
                "Severity": severity,
                "Latitude": latitude,
                "Longitude": longitude,
                "Contact": contact.strip()
            }

            save_emergency(emergency)

            st.success("Emergency registered successfully!")

            st.info(
                f"Emergency ID: {emergency['Emergency ID']}"
            )

            st.rerun()

    st.divider()

    st.subheader("📋 Registered Emergency Requests")

    records_df = load_emergency_data()

    if not records_df.empty:

        st.dataframe(
            records_df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No emergency requests registered yet.")



# =========================================
# PAGE 3: AMBULANCE DISPATCH
# =========================================

elif page == "Ambulance Dispatch":

    st.subheader("🚑 Ambulance Dispatch Center")

    st.caption(
        "Emergency allocation and ambulance assignment dashboard."
    )

    # FLEET METRICS
    total_ambulances = len(ambulances)

    available_ambulances = len(
        ambulances[ambulances["status"] == "Available"]
    )

    busy_ambulances = total_ambulances - available_ambulances

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Fleet", total_ambulances)
    c2.metric("Available", available_ambulances)
    c3.metric("Currently Busy", busy_ambulances)

    st.divider()

    # AMBULANCE TABLE
    st.subheader("🚑 Ambulance Fleet Status")

    st.dataframe(
        ambulances,
        width="stretch",
        hide_index=True
    )

    st.divider()

    # EMERGENCY SELECTION
    st.subheader("📋 Select Emergency for Dispatch")

    emergency_df = load_emergency_data()

    if emergency_df.empty:

        st.warning(
            "No registered emergencies. Register a patient first."
        )

    else:

        # Keep assignments during Streamlit reruns
        if "dispatch_assignments" not in st.session_state:
            st.session_state.dispatch_assignments = {}

        assigned_ids = list(
            st.session_state.dispatch_assignments.keys()
        )

        pending_df = emergency_df[
            ~emergency_df["Emergency ID"].isin(assigned_ids)
        ]

        if pending_df.empty:

            st.success("All registered emergencies have assignments.")

        else:

            selected_id = st.selectbox(
                "Select Emergency ID",
                pending_df["Emergency ID"].tolist(),
                key="dispatch_emergency"
            )

            selected = pending_df[
                pending_df["Emergency ID"] == selected_id
            ].iloc[0]

            # PATIENT DETAILS
            st.markdown("### Patient Information")

            c1, c2, c3 = st.columns(3)

            c1.metric("Patient", selected["Patient Name"])
            c2.metric("Age", int(selected["Age"]))
            c3.metric("Severity", selected["Severity"])

            st.write("**Emergency Type:**", selected["Emergency Type"])

            st.write(
                "**Patient Location:**",
                f'{selected["Latitude"]}, {selected["Longitude"]}'
            )

            st.divider()

            # FIND NEAREST AMBULANCE
            st.subheader("🔍 Ambulance Recommendation")

            result = find_nearest_ambulance(
                float(selected["Latitude"]),
                float(selected["Longitude"])
            )

            if result:

                ambulance_id = result["ambulance_id"]

                st.success("Available ambulance identified!")

                c1, c2, c3 = st.columns(3)

                c1.metric("Recommended Ambulance", ambulance_id)

                c2.metric(
                    "Distance",
                    f'{result["distance_km"]:.2f} KM'
                )

                c3.metric(
                    "Ambulance Type",
                    result["type"]
                )

                st.info(
                    "Distance is calculated as a straight-line "
                    "estimate, not actual road travel distance."
                )

                # DISPATCH BUTTON
                st.divider()

                if st.button(
                    "🚑 Confirm Ambulance Dispatch",
                    use_container_width=True
                ):

                    # Verify ambulance is still available
                    ambulance_index = ambulances.index[
                        ambulances["ambulance_id"] == ambulance_id
                    ]

                    if (
                        len(ambulance_index) > 0
                        and ambulances.loc[
                            ambulance_index[0], "status"
                        ] == "Available"
                    ):

                        # Update simulated ambulance status
                        ambulances.loc[
                            ambulance_index[0], "status"
                        ] = "Busy"

                        # Save assignment in session
                        st.session_state.dispatch_assignments[
                            selected_id
                        ] = ambulance_id

                        st.success(
                            f"Ambulance {ambulance_id} assigned successfully!"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Ambulance is no longer available. "
                            "Please refresh and try again."
                        )

            else:

                st.error(
                    "No available ambulances found."
                )

    # DISPATCH HISTORY
    st.divider()

    st.subheader("📑 Dispatch Assignments")

    if (
        "dispatch_assignments" in st.session_state
        and st.session_state.dispatch_assignments
    ):

        dispatch_rows = []

        for emergency_id, ambulance_id in (
            st.session_state.dispatch_assignments.items()
        ):

            patient = emergency_df[
                emergency_df["Emergency ID"] == emergency_id
            ]

            if not patient.empty:

                dispatch_rows.append({
                    "Emergency ID": emergency_id,
                    "Patient Name": patient.iloc[0]["Patient Name"],
                    "Ambulance ID": ambulance_id,
                    "Severity": patient.iloc[0]["Severity"],
                    "Status": "Dispatched"
                })

        st.dataframe(
            pd.DataFrame(dispatch_rows),
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No ambulance assignments yet.")





# =========================================
# PAGE 4: LIVE MONITORING
# =========================================

elif page == "Live Monitoring":

    st.subheader("🗺️ Emergency Location Monitoring")

    emergency_df = load_emergency_data()

    if not emergency_df.empty:

        selected_id = st.selectbox(
            "Select Patient Emergency",
            emergency_df["Emergency ID"].tolist(),
            key="monitor_emergency"
        )

        selected = emergency_df[
            emergency_df["Emergency ID"] == selected_id
        ].iloc[0]

        patient_lat = float(selected["Latitude"])
        patient_lon = float(selected["Longitude"])

        # Find nearby ambulance within 20 KM
        ambulance = find_nearest_ambulance(
            patient_lat,
            patient_lon,
            max_distance_km=20
        )

        # Store hospital search result
        if "monitor_hospital" not in st.session_state:
            st.session_state.monitor_hospital = None

        if "monitor_hospital_id" not in st.session_state:
            st.session_state.monitor_hospital_id = None

        if st.session_state.monitor_hospital_id != selected_id:
            st.session_state.monitor_hospital = None
            st.session_state.monitor_hospital_id = selected_id

        hospital = st.session_state.monitor_hospital

        # Emergency map
        emergency_map = create_emergency_map(
            patient_lat,
            patient_lon,
            ambulance,
            hospital
        )

        st_folium(
            emergency_map,
            width=1100,
            height=600,
            key=f"monitor_map_{selected_id}"
        )

        st.caption(
            "Red: Patient | Green: Available Ambulance | "
            "Gray: Busy Ambulance | Blue: Hospital"
        )

        st.divider()

        c1, c2 = st.columns(2)

        # AMBULANCE DETAILS
        with c1:

            st.subheader("🚑 Nearest Ambulance")

            if ambulance:

                st.success("Nearby ambulance found!")

                st.write(
                    "**Ambulance:**",
                    ambulance["ambulance_id"]
                )

                st.metric(
                    "Distance",
                    f'{ambulance["distance_km"]:.2f} KM'
                )

                st.write(
                    "**Type:**",
                    ambulance["type"]
                )

            else:

                st.warning(
                    "No available ambulance found within 20 KM."
                )

        # HOSPITAL DETAILS
        with c2:

            st.subheader("🏥 Nearest Hospital")

            if hospital:

                st.success("Hospital found!")

                st.write(
                    "**Hospital:**",
                    hospital["hospital_name"]
                )

                st.metric(
                    "Distance",
                    f'{hospital["distance_km"]:.2f} KM'
                )

                st.write(
                    "**Address:**",
                    hospital.get(
                        "address",
                        "Address not available"
                    )
                )

            else:

                st.info(
                    "Hospital search not performed yet."
                )

                if st.button(
                    "🔍 Find Nearest Hospital",
                    key="monitor_find_hospital"
                ):

                    with st.spinner(
                        "Searching nearby hospitals..."
                    ):

                        result = find_nearest_hospital(
                            patient_lat,
                            patient_lon
                        )

                    st.session_state.monitor_hospital = result

                    if result:

                        st.success(
                            f'Found: {result["hospital_name"]}'
                        )

                    else:

                        st.warning(
                            "No hospital found or hospital server unavailable."
                        )

                    st.rerun()

        st.caption(
            "Hospital listings use OpenStreetMap. "
            "Distances are straight-line estimates. "
            "Live bed availability is not provided."
        )

    else:

        st.info(
            "Register an emergency first to display Live Monitoring."
        )


# =========================================
# PAGE 5: REAL HOSPITAL SEARCH
# =========================================

elif page == "Hospitals":

    st.subheader("🏥 Nearby Real Hospitals")

    st.caption(
        "Search OpenStreetMap for hospitals within 10 km."
    )

    location = streamlit_geolocation()

    if location and location.get("latitude") is not None:

        patient_lat = float(location["latitude"])
        patient_lon = float(location["longitude"])

        st.success("GPS location detected successfully!")

    else:

        st.warning(
            "GPS unavailable. Enter your location manually."
        )

        c1, c2 = st.columns(2)

        with c1:
            patient_lat = st.number_input(
                "Latitude",
                value=17.3850,
                format="%.6f",
                key="hospital_lat"
            )

        with c2:
            patient_lon = st.number_input(
                "Longitude",
                value=78.4867,
                format="%.6f",
                key="hospital_lon"
            )

    c1, c2 = st.columns(2)

    with c1:
        radius_km = st.selectbox(
            "Search Radius",
            [5, 10, 15, 20, 25],
            index=1
        )

    with c2:
        st.metric("Search Area", f"{radius_km} KM")

    if st.button(
        "🔍 Find Nearby Real Hospitals",
        use_container_width=True
    ):

        with st.spinner(
            "Connecting to OpenStreetMap and searching..."
        ):

            nearby = find_nearby_hospitals(
                patient_lat,
                patient_lon,
                radius=radius_km * 1000
            )

        if not nearby.empty:

            st.success(
                f"Found {len(nearby)} mapped hospitals "
                f"within {radius_km} km."
            )

            st.dataframe(
                nearby[
                    [
                        "hospital_name",
                        "distance_km",
                        "address",
                        "phone",
                        "latitude",
                        "longitude"
                    ]
                ],
                width="stretch",
                hide_index=True
            )

            st.divider()

            st.subheader("⭐ Nearest Hospital")

            nearest = nearby.iloc[0]

            st.markdown(f"### 🏥 {nearest['hospital_name']}")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Distance",
                f"{nearest['distance_km']} KM"
            )

            c2.metric(
                "Phone",
                nearest["phone"]
            )

            c3.metric(
                "Beds Available",
                "Unknown"
            )

            st.write("**Address:**", nearest["address"])

            st.map(
                nearby.rename(
                    columns={
                        "latitude": "lat",
                        "longitude": "lon"
                    }
                ),
                latitude="lat",
                longitude="lon",
                size=100
            )

            st.caption(
                "Hospital data is provided by OpenStreetMap "
                "contributors. Listings may be incomplete. "
                "Distances are straight-line estimates."
            )

        else:

            st.error(
                "No hospitals were returned. The Overpass "
                "servers may be unavailable, or no hospitals "
                "may be mapped in this search area. Try again."
            )


# =========================================
# PAGE 6: ANALYTICS
# =========================================

elif page == "Reports & Analytics":

    st.subheader("📊 Emergency Performance Analytics")

    emergency_df = load_emergency_data()

    if not emergency_df.empty:

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Emergencies", len(emergency_df))

        c2.metric(
            "Critical Cases",
            len(
                emergency_df[
                    emergency_df["Severity"] == "Critical"
                ]
            )
        )

        c3.metric(
            "High Severity",
            len(
                emergency_df[
                    emergency_df["Severity"] == "High"
                ]
            )
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            st.subheader("Emergency Type Distribution")

            st.bar_chart(
                emergency_df["Emergency Type"].value_counts()
            )

        with right:

            st.subheader("Severity Distribution")

            st.bar_chart(
                emergency_df["Severity"].value_counts()
            )

        st.divider()

        st.subheader("Patient Age Distribution")

        st.bar_chart(
            emergency_df["Age"].value_counts().sort_index()
        )

        st.divider()

        st.subheader("Complete Emergency Records")

        st.dataframe(
            emergency_df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info(
            "Register emergency records to view analytics."
        )


# =========================================
# FOOTER
# =========================================

st.divider()

st.caption(
    "EMS PRO | AI-Powered Ambulance & Emergency "
    "Coordination System | Version 2.0.0"
)

st.caption(
    "Academic demonstration. Ambulance records are simulated. "
    "Hospital listings use OpenStreetMap and may be incomplete. "
    "Not for real-world emergency dispatch."
)
