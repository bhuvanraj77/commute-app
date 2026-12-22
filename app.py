import streamlit as st
from supabase import create_client
from datetime import datetime, timezone
from calc import calculate_emissions, REPORTING_PERIOD
import hmac

# Page configuration
st.set_page_config(
    page_title="Employee Commute Tracker",
    page_icon="🌱",
    layout="centered"
)

# Database connection
@st.cache_resource
def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

try:
    supabase = get_supabase()
except Exception:
    st.error("Unable to connect to the database.")
    st.stop()

# Application header
st.title("🌱 Employee Commute & Carbon Tracker")
st.caption(f"Reporting Period: {REPORTING_PERIOD}")
st.caption("Scope 3 | Category 7 | Employee Commuting")
st.info("Internship demonstration — fictional employee data only.")

page = st.radio(
    "Select a section",
    ["Employee form", "HR dashboard"],
    horizontal=True
)

st.divider()

# ==========================================
# EMPLOYEE PORTAL
# ==========================================

if page == "Employee form":

    st.header("Employee Commute Form")

    st.write(
        "Enter your employee ID and provide your "
        "usual commuting details."
    )

    employee_id = st.text_input(
        "Employee ID",
        placeholder="Example: DW001"
    ).strip().upper()

    if not employee_id:
        st.info("Enter your employee ID to continue.")
        st.stop()

    # Verify employee
    try:
        result = (
            supabase.table("employees")
            .select("employee_id,name,department,is_active")
            .eq("employee_id", employee_id)
            .eq("is_active", True)
            .execute()
        )

        if not result.data:
            st.error("Invalid or inactive employee ID.")
            st.stop()

        employee = result.data[0]

    except Exception:
        st.error("Unable to verify employee ID.")
        st.stop()

    st.success(f"Welcome, {employee['name']}!")

    col1, col2 = st.columns(2)
    col1.write(f"**Employee ID:** {employee_id}")
    col2.write(
        f"**Department:** {employee['department']}"
    )

    st.divider()

    # Retrieve emission factors from database
    try:
        factors = (
            supabase.table("emission_factors")
            .select("*")
            .order("mode")
            .execute()
            .data
        )

        if not factors:
            st.error("No emission factors are available.")
            st.stop()

    except Exception:
        st.error("Unable to load transport options.")
        st.stop()

    factor_map = {
        row["transport_code"]: row
        for row in factors
    }

    def transport_label(code):
        row = factor_map[code]

        if row["fuel"]:
            return f"{row['mode']} - {row['fuel']}"

        return row["mode"]

    # Transport selection
    transport_code = st.selectbox(
        "Mode of transport",
        options=list(factor_map.keys()),
        format_func=transport_label,
        index=None,
        placeholder="Select your transport"
    )

    if transport_code is None:
        st.stop()

    selected_factor = factor_map[transport_code]
    basis = selected_factor["basis"]

    # Commute inputs
    one_way_km = st.number_input(
        "One-way commuting distance (km)",
        min_value=0.01,
        max_value=150.0,
        value=10.0,
        step=0.5,
        format="%.2f"
    )

    days_per_week = st.number_input(
        "Commuting days per week",
        min_value=1,
        max_value=7,
        value=5,
        step=1
    )

    occupants = 1
    other_description = None

    # Occupancy applies only to vehicle factors
    if basis == "vehicle":

        max_occupants = (
            2 if transport_code == "two_wheeler_petrol"
            else 7
        )

        occupants = st.number_input(
            "Number of people in vehicle",
            min_value=1,
            max_value=max_occupants,
            value=1,
            step=1,
            help="Include yourself in the total."
        )

    # Unlisted transport
    if basis == "none":
        other_description = st.text_area(
            "Describe your mode of transport",
            max_chars=500
        ).strip()

        st.warning(
            "This transport requires manual review. "
            "Emissions will not be estimated."
        )

    # Calculate emissions
    try:
        emissions = calculate_emissions(
            one_way_km=one_way_km,
            days_per_week=days_per_week,
            occupants=occupants,
            kg_per_km=selected_factor["kg_per_km"],
            basis=basis
        )

    except ValueError as error:
        st.error(str(error))
        st.stop()

    st.divider()
    st.subheader("Your Carbon Footprint")

    weekly_distance = (
        one_way_km * 2 * days_per_week
    )

    st.write(
        f"Weekly travel distance: "
        f"**{weekly_distance:.2f} km**"
    )

    if emissions["status"] == "needs_review":
        st.warning("Carbon emissions: Pending review")

    else:
        col1, col2 = st.columns(2)

        col1.metric(
            "Weekly emissions",
            f"{emissions['weekly_kg']:.3f} kg"
        )

        col2.metric(
            "Annual emissions",
            f"{emissions['annual_kg']:.3f} kg"
        )

        st.caption(
            "Emissions expressed in kg CO₂e. "
            "Annual estimate uses 48 working weeks."
        )

    # Submit or update response
    if st.button(
        "Submit commute details",
        type="primary",
        use_container_width=True
    ):

        if basis == "none" and not other_description:
            st.error(
                "Please describe your mode of transport."
            )
            st.stop()

        submission = {
            "employee_id": employee_id,
            "period": REPORTING_PERIOD,
            "transport_code": transport_code,
            "one_way_km": float(one_way_km),
            "days_per_week": int(days_per_week),
            "occupants": int(occupants),
            "other_description": other_description,
            "weekly_kg": emissions["weekly_kg"],
            "annual_kg": emissions["annual_kg"],
            "status": emissions["status"],
            "submitted_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        try:
            (
                supabase.table("commute_submissions")
                .upsert(
                    submission,
                    on_conflict="employee_id,period"
                )
                .execute()
            )

            st.success(
                "Your commute details have been "
                "saved successfully!"
            )

            st.caption(
                "Submitting again will update your "
                "existing response for this period."
            )

        except Exception:
            st.error(
                "Unable to save your submission. "
                "Please try again or contact HR."
            )

# ==========================================
# HR PORTAL
# ==========================================

else:

    st.header("HR Dashboard")

    password = st.text_input(
        "Enter HR password",
        type="password"
    )

    if not password:
        st.info("Enter the HR password to continue.")

    elif hmac.compare_digest(
        password.encode("utf-8"),
        str(st.secrets["HR_PASSWORD"]).encode("utf-8")
    ):
        st.success("HR access granted.")
        st.info("HR analytics dashboard coming soon.")

    else:
        st.error("Incorrect password.")

# Footer
st.divider()
st.caption(
    "Employee Commute & Carbon Tracker | 2026-27"
)
