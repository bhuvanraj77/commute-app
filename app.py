import streamlit as st

st.set_page_config(
    page_title="Employee Commute Tracker",
    page_icon="🌱",
    layout="centered"
)

st.title("🌱 Employee Commute & Carbon Tracker")

st.caption("Reporting Period: 2026-27")

st.success("Application is running successfully!")

page = st.radio(
    "Select a section",
    ["Employee form", "HR dashboard"],
    horizontal=True
)

if page == "Employee form":
    st.header("Employee Commute Form")
    st.info("Employee form coming soon.")

else:
    st.header("HR Dashboard")
    st.info("HR dashboard coming soon.")
