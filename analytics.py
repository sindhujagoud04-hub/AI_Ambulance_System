
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from database import get_all_emergencies


def show_analytics():

    st.header("📊 Emergency Analytics Dashboard")

    records = get_all_emergencies()

    if not records:
        st.info("No emergency records available for analytics.")
        return

    columns = [
        "ID", "Emergency ID", "Patient Name", "Age",
        "Emergency Type", "Severity", "Latitude",
        "Longitude", "Contact", "Created At"
    ]

    df = pd.DataFrame(records, columns=columns)

    # Total emergencies
    st.subheader("📌 Emergency Statistics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Emergencies", len(df))

    with col2:
        critical = len(df[df["Severity"] == "Critical"])
        st.metric("Critical Cases", critical)

    with col3:
        high = len(df[df["Severity"] == "High"])
        st.metric("High Severity Cases", high)

    st.divider()

    # Emergency type chart
    st.subheader("🚨 Emergency Types")

    type_counts = df["Emergency Type"].value_counts()

    fig1, ax1 = plt.subplots()

    type_counts.plot(
        kind="bar",
        ax=ax1
    )

    ax1.set_xlabel("Emergency Type")
    ax1.set_ylabel("Number of Cases")
    ax1.set_title("Emergency Type Analysis")

    st.pyplot(fig1)
    plt.close(fig1)

    st.divider()

    # Severity chart
    st.subheader("⚠️ Emergency Severity Analysis")

    severity_counts = df["Severity"].value_counts()

    fig2, ax2 = plt.subplots()

    severity_counts.plot(
        kind="pie",
        autopct="%1.1f%%",
        ax=ax2
    )

    ax2.set_ylabel("")
    ax2.set_title("Emergency Severity Distribution")

    st.pyplot(fig2)
    plt.close(fig2)

    st.divider()

    # Age analysis
    st.subheader("👥 Patient Age Analysis")

    fig3, ax3 = plt.subplots()

    df["Age"].plot(
        kind="hist",
        bins=10,
        ax=ax3
    )

    ax3.set_xlabel("Patient Age")
    ax3.set_ylabel("Number of Patients")
    ax3.set_title("Patient Age Distribution")

    st.pyplot(fig3)
    plt.close(fig3)

    st.divider()

    # Emergency records
    st.subheader("📋 Complete Emergency Records")

    st.dataframe(df, width="stretch")
