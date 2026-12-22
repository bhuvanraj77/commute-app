import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Employee Commute Tracker",
    page_icon="🌱",
    layout="centered"
)

st.title("🌱 Employee Commute & Carbon Tracker")
st.caption("Reporting Period: 2026-27")

# Connect to Supabase
@st.cache_resource
def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

# Test database connection
try:
    supabase = get_supabase()

    employees = supabase.table("employees").select(
        "employee_id"
    ).execute()

    factors = supabase.table("emission_factors").select(
        "transport_code"
    ).execute()

    submissions = supabase.table("commute_submissions").select(
        "id"
    ).execute()

    st.success("Supabase connected successfully!")

    col1, col2, col3 = st.columns(3)

    col1.metric("Employees", len(employees.data))
    col2.metric("Emission Factors", len(factors.data))
    col3.metric("Submissions", len(submissions.data))

except Exception:
    st.error("Database connection failed.")
    st.info("Check Streamlit Secrets and Supabase permissions.")
    st.stop()

st.divider()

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
