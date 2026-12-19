
import folium


def create_emergency_map(
    patient_lat,
    patient_lon,
    nearest_ambulance=None,
    nearest_hospital=None
):

    # Create map centered on patient
    emergency_map = folium.Map(
        location=[patient_lat, patient_lon],
        zoom_start=13,
        control_scale=True
    )

    # =====================================
    # PATIENT MARKER
    # =====================================

    folium.Marker(
        location=[patient_lat, patient_lon],
        popup="Emergency Patient",
        tooltip="Patient Location",
        icon=folium.Icon(
            color="red",
            icon="user",
            prefix="fa"
        )
    ).add_to(emergency_map)

    # =====================================
    # NEAREST REAL HOSPITAL MARKER
    # =====================================

    if nearest_hospital:

        hospital_lat = float(nearest_hospital["latitude"])
        hospital_lon = float(nearest_hospital["longitude"])

        folium.Marker(
            location=[
                hospital_lat,
                hospital_lon
            ],
            popup=(
                f'Hospital: {nearest_hospital["hospital_name"]}<br>'
                f'Distance: {nearest_hospital["distance_km"]} KM<br>'
                f'Address: {nearest_hospital["address"]}'
            ),
            tooltip=nearest_hospital["hospital_name"],
            icon=folium.Icon(
                color="blue",
                icon="plus-sign",
                prefix="glyphicon"
            )
        ).add_to(emergency_map)

        # Patient to hospital connection
        folium.PolyLine(
            locations=[
                [patient_lat, patient_lon],
                [hospital_lat, hospital_lon]
            ],
            color="blue",
            weight=4,
            tooltip="Patient to nearest hospital"
        ).add_to(emergency_map)

        # Fit map to patient and hospital
        emergency_map.fit_bounds([
            [patient_lat, patient_lon],
            [hospital_lat, hospital_lon]
        ])

    # =====================================
    # MAP LEGEND
    # =====================================

    legend = """
    <div style="
        position: fixed;
        bottom: 25px;
        left: 25px;
        width: 180px;
        background-color: white;
        border: 2px solid #ccc;
        z-index: 9999;
        padding: 10px;
        border-radius: 8px;
        font-size: 13px;
    ">
        <b>Map Legend</b><br>
        <span style="color:red;">●</span> Patient<br>
        <span style="color:blue;">●</span> Nearest Real Hospital
    </div>
    """

    emergency_map.get_root().html.add_child(
        folium.Element(legend)
    )

    return emergency_map
