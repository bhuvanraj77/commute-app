import streamlit as st
import pandas as pd
import hmac

from supabase import create_client
from datetime import datetime, timezone
from calc import calculate_emissions, REPORTING_PERIOD


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Employee Commute Tracker",
    page_icon="🌱",
    layout="wide"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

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


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def fetch_rows(table, filters=None, order_by="employee_id"):
    """Retrieve database records in batches."""

    rows = []
    page_size = 500
    start = 0

    while True:

        query = supabase.table(table).select("*")

        for column, value in (filters or {}).items():
            query = query.eq(column, value)

        batch = (
            query.order(order_by)
            .range(start, start + page_size - 1)
            .execute()
            .data
        )

        rows.extend(batch)

        if len(batch) < page_size:
            break

        start += page_size

    return rows


def safe_csv_value(value):
    """Protect spreadsheet exports from formula injection."""

    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or value.startswith(("\t", "\r", "\n")):

            return "'" + value

    return value


def convert_to_csv(dataframe):
    """Convert a DataFrame into an Excel-friendly CSV."""

    export_df = dataframe.copy()

    for column in export_df.columns:

        export_df[column] = export_df[column].map(
            safe_csv_value
        )

    return export_df.to_csv(
        index=False,
        na_rep=""
    ).encode("utf-8-sig")


def download_report(label, dataframe, filename, key):
    """Create a reusable CSV download button."""

    st.download_button(
        label=label,
        data=convert_to_csv(dataframe),
        file_name=filename,
        mime="text/csv",
        key=key,
        use_container_width=True
    )


# ==========================================
# APPLICATION HEADER
# ==========================================

st.title("🌱 Employee Commute & Carbon Tracker")

st.caption(
    f"Reporting Period: {REPORTING_PERIOD}"
)

st.caption(
    "Scope 3 | Category 7 | Employee Commuting"
)

st.info(
    "Internship demonstration — fictional employee data only."
)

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
        "Enter your employee ID and provide "
        "your usual commuting details."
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
            .select(
                "employee_id,name,department,is_active"
            )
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

    col1.write(
        f"**Employee ID:** {employee_id}"
    )

    col2.write(
        f"**Department:** {employee['department']}"
    )

    st.divider()

    # Load emission factors from Supabase
    try:

        factors = fetch_rows(
            "emission_factors",
            order_by="transport_code"
        )

        if not factors:

            st.error("No emission factors available.")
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

    # Commuting distance
    one_way_km = st.number_input(
        "One-way commuting distance (km)",
        min_value=0.01,
        max_value=150.0,
        value=10.0,
        step=0.5,
        format="%.2f"
    )

    # Commuting days
    days_per_week = st.number_input(
        "Commuting days per week",
        min_value=1,
        max_value=7,
        value=5,
        step=1
    )

    occupants = 1
    other_description = None

    # Occupancy for vehicle-based factors
    if basis == "vehicle":

        max_occupants = (
            2
            if transport_code == "two_wheeler_petrol"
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

        st.warning(
            "Carbon emissions: Pending review"
        )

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

    # Save employee submission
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
# HR DASHBOARD
# ==========================================

else:

    st.header("HR Sustainability Dashboard")

    # Initialize authentication state
    if "hr_authenticated" not in st.session_state:

        st.session_state.hr_authenticated = False

    # HR login
    if not st.session_state.hr_authenticated:

        with st.form("hr_login"):

            password = st.text_input(
                "Enter HR password",
                type="password"
            )

            login = st.form_submit_button(
                "Login",
                type="primary"
            )

        if login:

            if hmac.compare_digest(
                password.encode("utf-8"),
                str(
                    st.secrets["HR_PASSWORD"]
                ).encode("utf-8")
            ):

                st.session_state.hr_authenticated = True
                st.rerun()

            else:

                st.error("Incorrect HR password.")

        st.stop()

    # Logout
    col1, col2 = st.columns([4, 1])

    col1.success("HR access granted.")

    if col2.button("Logout"):

        st.session_state.hr_authenticated = False
        st.rerun()

    # Refresh dashboard
    if st.button("Refresh dashboard"):
        st.rerun()

    # Retrieve database records
    try:

        employee_rows = fetch_rows(
            "employees",
            filters={"is_active": True}
        )

        submission_rows = fetch_rows(
            "commute_submissions",
            filters={"period": REPORTING_PERIOD},
            order_by="id"
        )

        factor_rows = fetch_rows(
            "emission_factors",
            order_by="transport_code"
        )

    except Exception:

        st.error("Unable to load dashboard data.")
        st.stop()

    # Create employee DataFrame
    employees_df = pd.DataFrame(
        employee_rows,
        columns=[
            "employee_id",
            "name",
            "department",
            "is_active"
        ]
    )

    # Create submissions DataFrame
    submissions_df = pd.DataFrame(
        submission_rows,
        columns=[
            "id",
            "employee_id",
            "period",
            "transport_code",
            "one_way_km",
            "days_per_week",
            "occupants",
            "other_description",
            "weekly_kg",
            "annual_kg",
            "status",
            "submitted_at"
        ]
    )

    # Create emission factors DataFrame
    factors_df = pd.DataFrame(
        factor_rows,
        columns=[
            "transport_code",
            "mode",
            "fuel",
            "kg_per_km",
            "basis"
        ]
    )

    # Include active employees only
    submissions_df = submissions_df[
        submissions_df["employee_id"].isin(
            employees_df["employee_id"]
        )
    ].copy()

    # Merge employee information
    report_df = submissions_df.merge(
        employees_df[
            ["employee_id", "name", "department"]
        ],
        on="employee_id",
        how="left"
    )

    # Merge transport information
    report_df = report_df.merge(
        factors_df[
            [
                "transport_code",
                "mode",
                "fuel",
                "basis",
                "kg_per_km"
            ]
        ],
        on="transport_code",
        how="left"
    )

    # Convert emissions into numeric values
    for column in ["weekly_kg", "annual_kg"]:

        report_df[column] = pd.to_numeric(
            report_df[column],
            errors="coerce"
        )

    # Readable transport names
    report_df["transport"] = (
        report_df["mode"]
        .fillna("Unknown")
        .astype(str)
    )

    fuel_mask = (
        report_df["fuel"].notna()
        & report_df["fuel"].ne("")
    )

    report_df.loc[fuel_mask, "transport"] = (
        report_df.loc[fuel_mask, "mode"].astype(str)
        + " - "
        + report_df.loc[fuel_mask, "fuel"].astype(str)
    )

    # ======================================
    # RESPONSE STATISTICS
    # ======================================

    total_employees = len(employees_df)

    responded_ids = set(
        report_df["employee_id"]
    )

    responded_count = len(responded_ids)

    pending_df = employees_df[
        ~employees_df["employee_id"].isin(
            responded_ids
        )
    ].copy()

    pending_count = len(pending_df)

    review_df = report_df[
        report_df["status"] == "needs_review"
    ].copy()

    calculated_df = report_df[
        (report_df["status"] == "submitted")
        & report_df["weekly_kg"].notna()
        & report_df["annual_kg"].notna()
    ].copy()

    review_count = len(review_df)

    calculated_count = len(calculated_df)

    unclassified_count = (
        responded_count
        - calculated_count
        - review_count
    )

    response_rate = (
        responded_count / total_employees * 100
        if total_employees > 0
        else 0
    )

    st.subheader("Employee Response Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Active employees",
        total_employees
    )

    c2.metric(
        "Responses received",
        responded_count
    )

    c3.metric(
        "Pending employees",
        pending_count
    )

    c4.metric(
        "Response rate",
        f"{response_rate:.1f}%"
    )

    st.progress(
        min(response_rate / 100, 1.0)
    )

    st.caption(
        f"{responded_count} of {total_employees} "
        "active employees have responded."
    )

    if unclassified_count > 0:

        st.warning(
            f"{unclassified_count} response(s) contain "
            "unexpected or incomplete emission data."
        )

    # ======================================
    # CARBON EMISSION STATISTICS
    # ======================================

    st.divider()

    st.subheader("Carbon Emission Summary")

    total_weekly = (
        calculated_df["weekly_kg"].sum()
        if calculated_count > 0
        else None
    )

    total_annual = (
        calculated_df["annual_kg"].sum()
        if calculated_count > 0
        else None
    )

    annual_tonnes = (
        total_annual / 1000
        if total_annual is not None
        else None
    )

    average_annual = (
        total_annual / calculated_count
        if calculated_count > 0
        else None
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Weekly emissions",
        f"{total_weekly:,.3f} kg"
        if total_weekly is not None
        else "N/A"
    )

    c2.metric(
        "Annual emissions",
        f"{total_annual:,.3f} kg"
        if total_annual is not None
        else "N/A"
    )

    c3.metric(
        "Annual emissions (tonnes)",
        f"{annual_tonnes:,.3f} t"
        if annual_tonnes is not None
        else "N/A"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Calculated responses",
        calculated_count
    )

    c2.metric(
        "Needs review",
        review_count
    )

    c3.metric(
        "Average annual per calculated respondent",
        f"{average_annual:,.3f} kg"
        if average_annual is not None
        else "N/A"
    )

    st.caption(
        "All emissions are expressed as CO₂e. "
        "Annual totals use 48 working weeks."
    )

    st.info(
        "Emission totals include calculated responses "
        "only. Pending and needs-review records are "
        "not treated as zero emissions."
    )

    # ======================================
    # ANALYTICS CHARTS
    # ======================================

    st.divider()

    st.subheader("Commute Analytics")

    if report_df.empty:

        st.info(
            "No employee submissions available yet."
        )

    else:

        chart1, chart2 = st.columns(2)

        with chart1:

            st.markdown("#### Transport usage")

            transport_counts = (
                report_df.groupby("transport")
                .size()
                .rename("Employees")
                .sort_values(ascending=False)
            )

            st.bar_chart(transport_counts)

        with chart2:

            st.markdown(
                "#### Annual emissions by transport"
            )

            if calculated_df.empty:

                st.info(
                    "No calculated emissions available."
                )

            else:

                transport_emissions = (
                    calculated_df.groupby("transport")
                    ["annual_kg"]
                    .sum()
                    .sort_values(ascending=False)
                )

                st.bar_chart(
                    transport_emissions.rename(
                        "Annual kg CO₂e"
                    )
                )

        st.markdown(
            "#### Annual emissions by department"
        )

        if not calculated_df.empty:

            department_emissions = (
                calculated_df.groupby("department")
                ["annual_kg"]
                .sum()
                .sort_values(ascending=False)
            )

            st.bar_chart(
                department_emissions.rename(
                    "Annual kg CO₂e"
                )
            )

        else:

            st.info(
                "Department emission data unavailable."
            )

    # Employee response status chart
    st.markdown("#### Employee response status")

    status_chart = pd.DataFrame({
        "Status": [
            "Calculated",
            "Needs review",
            "Pending",
            "Data issue"
        ],
        "Employees": [
            calculated_count,
            review_count,
            pending_count,
            max(unclassified_count, 0)
        ]
    }).set_index("Status")

    st.bar_chart(status_chart)

    # ======================================
    # EMPLOYEE RECORDS
    # ======================================

    st.divider()

    st.subheader("Employee Records")

    tab1, tab2, tab3 = st.tabs([
        "All responses",
        "Pending employees",
        "Needs review"
    ])

    display_columns = [
        "employee_id",
        "name",
        "department",
        "transport",
        "one_way_km",
        "days_per_week",
        "occupants",
        "weekly_kg",
        "annual_kg",
        "status",
        "submitted_at"
    ]

    # All responses
    with tab1:

        st.write(
            f"Total responses: {responded_count}"
        )

        if report_df.empty:

            st.info("No responses received yet.")

        else:

            department_options = [
                "All departments"
            ] + sorted(
                report_df["department"]
                .dropna()
                .unique()
                .tolist()
            )

            selected_department = st.selectbox(
                "Filter by department",
                department_options
            )

            filtered_df = report_df.copy()

            if selected_department != "All departments":

                filtered_df = filtered_df[
                    filtered_df["department"]
                    == selected_department
                ]

            search = st.text_input(
                "Search employee name or ID"
            ).strip()

            if search:

                filtered_df = filtered_df[
                    filtered_df["name"]
                    .fillna("")
                    .str.contains(
                        search,
                        case=False,
                        regex=False
                    )
                    |
                    filtered_df["employee_id"]
                    .astype(str)
                    .str.contains(
                        search,
                        case=False,
                        regex=False
                    )
                ]

            st.dataframe(
                filtered_df[display_columns],
                use_container_width=True,
                hide_index=True
            )

            download_report(
                "Download filtered responses",
                filtered_df[display_columns],
                f"filtered_responses_{REPORTING_PERIOD}.csv",
                "filtered_download"
            )

    # Pending employees
    with tab2:

        st.write(
            f"Pending employees: {pending_count}"
        )

        if pending_df.empty:

            st.success(
                "All active employees have responded."
            )

        else:

            st.dataframe(
                pending_df[
                    ["employee_id", "name", "department"]
                ],
                use_container_width=True,
                hide_index=True
            )

    # Needs-review records
    with tab3:

        st.write(
            f"Records requiring review: {review_count}"
        )

        if review_df.empty:

            st.success(
                "No records require manual review."
            )

        else:

            st.warning(
                "These responses have no calculated "
                "carbon emissions."
            )

            st.dataframe(
                review_df[[
                    "employee_id",
                    "name",
                    "department",
                    "transport",
                    "other_description",
                    "one_way_km",
                    "days_per_week",
                    "status"
                ]],
                use_container_width=True,
                hide_index=True
            )

    # ======================================
    # CSV REPORT GENERATION
    # ======================================

    st.divider()

    st.subheader("📥 Download HR Reports")

    st.write(
        "Download commuting and carbon emission "
        "reports in CSV format for further analysis."
    )

    st.caption(
        f"Reporting period: {REPORTING_PERIOD} | "
        "Active employees only"
    )

    # Report 1: Complete employee commute report
    complete_report = report_df[[
        "employee_id",
        "name",
        "department",
        "period",
        "transport_code",
        "transport",
        "basis",
        "kg_per_km",
        "one_way_km",
        "days_per_week",
        "occupants",
        "other_description",
        "weekly_kg",
        "annual_kg",
        "status",
        "submitted_at"
    ]].copy()

    # Report 2: Pending employees
    pending_report = pending_df[[
        "employee_id",
        "name",
        "department"
    ]].copy()

    pending_report["period"] = REPORTING_PERIOD
    pending_report["status"] = "pending"

    # Report 3: Needs-review records
    review_report = complete_report[
        complete_report["status"] == "needs_review"
    ].copy()

    # Report 4: Carbon emission summary
    summary_report = pd.DataFrame([{
        "reporting_period": REPORTING_PERIOD,
        "active_employees": total_employees,
        "responses_received": responded_count,
        "pending_employees": pending_count,
        "response_rate_percent": round(response_rate, 2),
        "calculated_responses": calculated_count,
        "needs_review": review_count,
        "data_issues": unclassified_count,
        "weekly_emissions_kg_co2e": (
            round(total_weekly, 3)
            if total_weekly is not None
            else None
        ),
        "annual_emissions_kg_co2e": (
            round(total_annual, 3)
            if total_annual is not None
            else None
        ),
        "annual_emissions_tonnes_co2e": (
            round(annual_tonnes, 6)
            if annual_tonnes is not None
            else None
        ),
        "average_annual_kg_co2e": (
            round(average_annual, 3)
            if average_annual is not None
            else None
        ),
        "working_weeks": 48,
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat()
    }])

    # Report 5: Department-wise emissions
    department_report = (
        calculated_df.groupby(
            "department",
            dropna=False
        )
        .agg(
            calculated_employees=(
                "employee_id", "nunique"
            ),
            weekly_emissions_kg_co2e=(
                "weekly_kg", "sum"
            ),
            annual_emissions_kg_co2e=(
                "annual_kg", "sum"
            )
        )
        .reset_index()
    )

    department_report[
        "annual_emissions_tonnes_co2e"
    ] = (
        department_report[
            "annual_emissions_kg_co2e"
        ] / 1000
    ).round(6)

    department_report["period"] = REPORTING_PERIOD

    # Report 6: Transport-wise emissions
    transport_report = (
        calculated_df.groupby(
            ["transport_code", "transport"],
            dropna=False
        )
        .agg(
            calculated_employees=(
                "employee_id", "nunique"
            ),
            weekly_emissions_kg_co2e=(
                "weekly_kg", "sum"
            ),
            annual_emissions_kg_co2e=(
                "annual_kg", "sum"
            )
        )
        .reset_index()
    )

    transport_report[
        "annual_emissions_tonnes_co2e"
    ] = (
        transport_report[
            "annual_emissions_kg_co2e"
        ] / 1000
    ).round(6)

    transport_report["period"] = REPORTING_PERIOD

    # Round grouped emission totals
    for dataframe in [
        department_report,
        transport_report
    ]:

        for column in [
            "weekly_emissions_kg_co2e",
            "annual_emissions_kg_co2e"
        ]:

            dataframe[column] = (
                dataframe[column].round(3)
            )

    # ======================================
    # DOWNLOAD BUTTONS
    # ======================================

    left, right = st.columns(2)

    with left:

        st.markdown("#### Employee Reports")

        st.caption(
            f"Complete commute report: "
            f"{len(complete_report)} records"
        )

        download_report(
            "📥 Download complete commute report",
            complete_report,
            f"commute_report_{REPORTING_PERIOD}.csv",
            "complete_report_download"
        )

        st.caption(
            f"Pending employees: {pending_count}"
        )

        download_report(
            "📥 Download pending employees",
            pending_report,
            f"pending_employees_{REPORTING_PERIOD}.csv",
            "pending_report_download"
        )

        st.caption(
            f"Needs-review records: {review_count}"
        )

        download_report(
            "📥 Download needs-review report",
            review_report,
            f"needs_review_{REPORTING_PERIOD}.csv",
            "review_report_download"
        )

    with right:

        st.markdown("#### Sustainability Reports")

        st.caption(
            "Overall response and emission statistics"
        )

        download_report(
            "📥 Download carbon emission summary",
            summary_report,
            f"carbon_summary_{REPORTING_PERIOD}.csv",
            "summary_report_download"
        )

        st.caption(
            "Calculated emissions grouped by department"
        )

        download_report(
            "📥 Download department emissions",
            department_report,
            f"department_emissions_{REPORTING_PERIOD}.csv",
            "department_report_download"
        )

        st.caption(
            "Calculated emissions grouped by transport"
        )

        download_report(
            "📥 Download transport emissions",
            transport_report,
            f"transport_emissions_{REPORTING_PERIOD}.csv",
            "transport_report_download"
        )

    st.info(
        "CSV files can be opened using Microsoft Excel "
        "or Google Sheets. Missing emission values "
        "are exported as blank cells, not zero."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Employee Commute & Carbon Tracker | 2026-27"
)
