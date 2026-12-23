import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from auth import require_login, logout

from datetime import datetime, timezone
from supabase import create_client
from calc import calculate_emissions, REPORTING_PERIOD


# =====================================================
# 1. APPLICATION CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="CommuteTrack | Carbon Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

BG = "#0B1120"
PANEL = "#162133"
BORDER = "#263449"
GREEN = "#34D399"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
AMBER = "#FBBF24"
BLUE = "#60A5FA"

CHART_COLORS = [
    "#34D399",
    "#60A5FA",
    "#A78BFA",
    "#FBBF24",
    "#F472B6",
    "#22D3EE",
    "#FB923C",
    "#94A3B8",
    "#818CF8",
    "#2DD4BF"
]


# =====================================================
# 2. CUSTOM UI STYLING
# =====================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #0B1120;
        color: #F1F5F9;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263449;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            #162133,
            #111C2D
        );
        border: 1px solid #263449;
        border-radius: 14px;
        padding: 20px;
        min-height: 125px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    [data-testid="stMetricValue"] {
        color: #F1F5F9;
        font-weight: 700;
    }

    .hero {
        background: linear-gradient(
            120deg,
            #111C2D,
            #102C2A
        );
        border: 1px solid #263449;
        border-radius: 18px;
        padding: 28px;
        margin-bottom: 24px;
    }

    .hero h1 {
        color: #F1F5F9;
        font-size: 2.1rem;
        margin: 0;
        padding: 0;
    }

    .hero p {
        color: #94A3B8;
        font-size: 0.95rem;
        margin-top: 10px;
    }

    .eyebrow {
        color: #34D399;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 10px;
    }

    .brand-title {
        color: #F1F5F9;
        font-size: 1.65rem;
        font-weight: 800;
        margin-bottom: 2px;
    }

    .brand-subtitle {
        color: #94A3B8;
        font-size: 0.8rem;
        margin-bottom: 24px;
    }

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 9px;
        min-height: 44px;
        font-weight: 600;
        border: 1px solid #334155;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        border-color: #34D399;
    }

    .stButton > button[kind="primary"] {
        background-color: #34D399;
        color: #052E26;
        border-color: #34D399;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #263449;
        border-radius: 10px;
    }

    .footer {
        text-align: center;
        color: #64748B;
        font-size: 0.8rem;
        padding: 20px 0;
    }

    @media (max-width: 768px) {

        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
            padding-top: 1rem;
        }

        .hero {
            padding: 18px;
        }

        .hero h1 {
            font-size: 1.5rem;
        }

        [data-testid="stMetric"] {
            padding: 12px;
            min-height: 100px;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.5rem;
        }
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 3. DATABASE CONNECTION
# =====================================================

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


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def fetch_rows(
    table,
    filters=None,
    order_by="employee_id"
):
    """Retrieve records using database pagination."""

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
    """Reduce spreadsheet formula-injection risk."""

    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or value.startswith(("\t", "\r", "\n")):

            return "'" + value

    return value


def convert_to_csv(dataframe):

    export_df = dataframe.copy()

    for column in export_df.columns:

        export_df[column] = export_df[column].map(
            safe_csv_value
        )

    return export_df.to_csv(
        index=False,
        na_rep=""
    ).encode("utf-8-sig")


def download_report(
    label,
    dataframe,
    filename,
    key
):

    st.download_button(
        label=label,
        data=convert_to_csv(dataframe),
        file_name=filename,
        mime="text/csv",
        key=key,
        use_container_width=True
    )


def hero(title, subtitle, eyebrow):

    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">{eyebrow}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def format_number(value, decimals=3):

    if value is None or pd.isna(value):
        return "N/A"

    return f"{value:,.{decimals}f}"


def style_chart(fig, height=350):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(
            color=TEXT,
            family="Arial, sans-serif",
            size=12
        ),
        height=height,
        margin=dict(
            l=20,
            r=20,
            t=25,
            b=20
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.12
        ),
        hoverlabel=dict(
            bgcolor="#111827",
            font_color=TEXT
        )
    )

    fig.update_xaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER
    )

    fig.update_yaxes(
        gridcolor=BORDER,
        zerolinecolor=BORDER
    )

    return fig


def show_chart(fig, key):

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True
        },
        key=key
    )


def grouped_emission_report(
    dataframe,
    group_columns
):

    result = (
        dataframe.groupby(
            group_columns,
            dropna=False
        )
        .agg(
            calculated_employees=(
                "employee_id",
                "nunique"
            ),
            weekly_emissions_kg_co2e=(
                "weekly_kg",
                "sum"
            ),
            annual_emissions_kg_co2e=(
                "annual_kg",
                "sum"
            )
        )
        .reset_index()
    )

    result[
        "annual_emissions_tonnes_co2e"
    ] = (
        result["annual_emissions_kg_co2e"] / 1000
    ).round(6)

    for column in [
        "weekly_emissions_kg_co2e",
        "annual_emissions_kg_co2e"
    ]:

        result[column] = result[column].round(3)

    result["period"] = REPORTING_PERIOD

    return result


# =====================================================
# 5. SESSION STATE
# =====================================================

if "hr_authenticated" not in st.session_state:
    st.session_state.hr_authenticated = False


# =====================================================
# 6. SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand-title">
            🌿 CommuteTrack
        </div>
        <div class="brand-subtitle">
            Carbon Intelligence Platform
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption("WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Employee form",
            "HR dashboard"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("REPORTING PERIOD")

    st.subheader(REPORTING_PERIOD)

    st.caption(
        "Scope 3 · Category 7"
    )

    st.caption(
        "Employee commuting emissions"
    )

    st.divider()

    st.caption("APPLICATION STATUS")

    if st.session_state.hr_authenticated:

        st.success("HR session active")

        if st.button(
            "Logout HR session",
            use_container_width=True,
            key="sidebar_logout"
        ):

            st.session_state.hr_authenticated = False
            st.rerun()

    else:

        st.info("Employee / guest session")

    st.divider()

    st.caption(
        "Internship demonstration"
    )

    st.caption(
        "Fictional employee data only"
    )


# =====================================================
# 7. EMPLOYEE PORTAL
# =====================================================

if page == "Employee form":

    hero(
        "Employee Commute Form",
        "Track your daily travel and understand "
        "your commuting carbon footprint.",
        "EMPLOYEE WORKSPACE"
    )

    st.info(
        "Provide your usual commuting details "
        "for the current reporting period."
    )

    st.subheader("01 · Employee verification")

    employee_id = st.text_input(
        "Employee ID",
        placeholder="Example: DW001"
    ).strip().upper()

    if not employee_id:

        st.caption(
            "Enter your employee ID to continue."
        )

        st.stop()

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

            st.error(
                "Invalid or inactive employee ID."
            )

            st.stop()

        employee = result.data[0]

    except Exception:

        st.error(
            "Unable to verify employee ID."
        )

        st.stop()

    st.success(
        f"Welcome, {employee['name']}!"
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Employee ID",
        employee_id
    )

    c2.metric(
        "Department",
        employee["department"]
    )

    st.divider()

    st.subheader("02 · Commuting details")

    # Retrieve emission factors from Supabase
    try:

        factors = fetch_rows(
            "emission_factors",
            order_by="transport_code"
        )

        if not factors:

            st.error(
                "No emission factors available."
            )

            st.stop()

    except Exception:

        st.error(
            "Unable to load transport options."
        )

        st.stop()

    factor_map = {
        row["transport_code"]: row
        for row in factors
    }

    def transport_label(code):

        row = factor_map[code]

        if row["fuel"]:

            return (
                f"{row['mode']} - {row['fuel']}"
            )

        return row["mode"]

    transport_code = st.selectbox(
        "Mode of transport",
        options=list(factor_map.keys()),
        format_func=transport_label,
        index=None,
        placeholder="Select your transport"
    )

    if transport_code is None:

        st.caption(
            "Choose a transport mode to continue."
        )

        st.stop()

    selected_factor = factor_map[transport_code]
    basis = selected_factor["basis"]

    c1, c2 = st.columns(2)

    with c1:

        one_way_km = st.number_input(
            "One-way commuting distance (km)",
            min_value=0.01,
            max_value=150.0,
            value=10.0,
            step=0.5,
            format="%.2f"
        )

    with c2:

        days_per_week = st.number_input(
            "Commuting days per week",
            min_value=1,
            max_value=7,
            value=5,
            step=1
        )

    occupants = 1
    other_description = None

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
            key=f"occupants_{transport_code}",
            help="Include yourself in the total."
        )

    if basis == "none":

        other_description = st.text_area(
            "Describe your mode of transport",
            max_chars=500,
            placeholder=(
                "Example: Electric company shuttle"
            )
        ).strip()

        st.warning(
            "This transport requires manual review. "
            "Emissions will not be estimated."
        )

    # Calculate emissions using existing calc.py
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

    st.subheader("03 · Your carbon footprint")

    weekly_distance = (
        one_way_km * 2 * days_per_week
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Weekly travel distance",
        f"{weekly_distance:,.2f} km"
    )

    if emissions["status"] == "needs_review":

        c2.metric(
            "Weekly emissions",
            "N/A"
        )

        c3.metric(
            "Annual emissions",
            "N/A"
        )

        st.warning(
            "Carbon emissions: Pending review"
        )

    else:

        c2.metric(
            "Weekly emissions",
            f"{emissions['weekly_kg']:,.3f} kg"
        )

        c3.metric(
            "Annual emissions",
            f"{emissions['annual_kg']:,.3f} kg"
        )

        if basis == "zero":

            st.success(
                "Your selected transport has zero "
                "operational commuting emissions "
                "under the current methodology."
            )

    st.caption(
        "Emissions expressed in kg CO₂e. "
        "Annual estimates use 48 working weeks."
    )

    st.divider()

    st.subheader("04 · Submit your response")

    st.caption(
        "Submitting again updates your existing "
        "response for this reporting period."
    )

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

        except Exception:

            st.error(
                "Unable to save your submission. "
                "Please try again or contact HR."
            )


# =====================================================
# 8. HR AUTHENTICATION
# =====================================================

else:

    if not st.session_state.hr_authenticated:

        hero(
            "HR Access Portal",
            "Sign in to access sustainability analytics, "
            "employee records and reporting tools.",
            "RESTRICTED WORKSPACE"
        )

        left, center, right = st.columns(
            [1, 2, 1]
        )

        with center:

            with st.container(border=True):

                st.subheader("🔒 HR Login")

                st.caption(
                    "Enter your authorized HR password."
                )

                with st.form("hr_login"):

                    password = st.text_input(
                        "HR password",
                        type="password",
                        placeholder="Enter password"
                    )

                    login = st.form_submit_button(
                        "Sign in to dashboard",
                        type="primary",
                        use_container_width=True
                    )

                if login:

                    expected_password = str(
                        st.secrets["HR_PASSWORD"]
                    )

                    if password and hmac.compare_digest(
                        password.encode("utf-8"),
                        expected_password.encode("utf-8")
                    ):

                        st.session_state.hr_authenticated = True
                        st.rerun()

                    else:

                        st.error(
                            "Incorrect HR password."
                        )

                st.caption(
                    "Authorized HR access only."
                )

        st.stop()

    # =================================================
    # 9. HR DASHBOARD HEADER
    # =================================================

    hero(
        "Sustainability Overview",
        "Monitor employee commuting, participation "
        "and organizational carbon emissions.",
        "HR ANALYTICS WORKSPACE"
    )

    c1, c2, c3 = st.columns([3, 1, 1])

    c1.success("HR access granted.")

    if c2.button(
        "Refresh dashboard",
        use_container_width=True
    ):
        st.rerun()

    if c3.button(
        "Logout",
        use_container_width=True,
        key="dashboard_logout"
    ):

        st.session_state.hr_authenticated = False
        st.rerun()

    # =================================================
    # 10. RETRIEVE DATABASE RECORDS
    # =================================================

    try:

        employee_rows = fetch_rows(
            "employees",
            filters={"is_active": True}
        )

        submission_rows = fetch_rows(
            "commute_submissions",
            filters={
                "period": REPORTING_PERIOD
            },
            order_by="id"
        )

        factor_rows = fetch_rows(
            "emission_factors",
            order_by="transport_code"
        )

    except Exception:

        st.error(
            "Unable to load dashboard data."
        )

        st.stop()

    employees_df = pd.DataFrame(
        employee_rows,
        columns=[
            "employee_id",
            "name",
            "department",
            "is_active"
        ]
    )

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

    # Active employees only
    submissions_df = submissions_df[
        submissions_df["employee_id"].isin(
            employees_df["employee_id"]
        )
    ].copy()

    report_df = submissions_df.merge(
        employees_df[
            [
                "employee_id",
                "name",
                "department"
            ]
        ],
        on="employee_id",
        how="left"
    )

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

    for column in [
        "weekly_kg",
        "annual_kg"
    ]:

        report_df[column] = pd.to_numeric(
            report_df[column],
            errors="coerce"
        )

    report_df["transport"] = (
        report_df["mode"]
        .fillna("Unknown")
        .astype(str)
    )

    fuel_mask = (
        report_df["fuel"].notna()
        & report_df["fuel"].ne("")
    )

    report_df.loc[
        fuel_mask,
        "transport"
    ] = (
        report_df.loc[
            fuel_mask,
            "mode"
        ].astype(str)
        + " - "
        + report_df.loc[
            fuel_mask,
            "fuel"
        ].astype(str)
    )

    # =================================================
    # 11. DASHBOARD STATISTICS
    # =================================================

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

    # =================================================
    # 12. REPORT DATA PREPARATION
    # =================================================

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

    pending_report = pending_df[[
        "employee_id",
        "name",
        "department"
    ]].copy()

    pending_report["period"] = REPORTING_PERIOD
    pending_report["status"] = "pending"

    review_report = complete_report[
        complete_report["status"] == "needs_review"
    ].copy()

    summary_report = pd.DataFrame([{
        "reporting_period": REPORTING_PERIOD,
        "active_employees": total_employees,
        "responses_received": responded_count,
        "pending_employees": pending_count,
        "response_rate_percent": round(
            response_rate, 2
        ),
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

    department_report = grouped_emission_report(
        calculated_df,
        ["department"]
    )

    transport_report = grouped_emission_report(
        calculated_df,
        ["transport_code", "transport"]
    )

    # =================================================
    # 13. HR DASHBOARD NAVIGATION
    # =================================================

    overview_tab, analytics_tab, records_tab, reports_tab = (
        st.tabs([
            "Overview",
            "Analytics",
            "Employee records",
            "Download reports"
        ])
    )

    # =================================================
    # 14. EXECUTIVE OVERVIEW
    # =================================================

    with overview_tab:

        st.subheader(
            "Employee participation"
        )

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
            f"{responded_count} of "
            f"{total_employees} active employees "
            "have responded."
        )

        if unclassified_count > 0:

            st.warning(
                f"{unclassified_count} response(s) "
                "contain unexpected or incomplete "
                "emission data."
            )

        st.divider()

        st.subheader(
            "Carbon emission performance"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Weekly emissions",
            f"{format_number(total_weekly)} kg"
            if total_weekly is not None
            else "N/A"
        )

        c2.metric(
            "Annual emissions",
            f"{format_number(total_annual)} kg"
            if total_annual is not None
            else "N/A"
        )

        c3.metric(
            "Annual emissions (tonnes)",
            f"{format_number(annual_tonnes)} t"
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
            "Average annual per respondent",
            f"{format_number(average_annual)} kg"
            if average_annual is not None
            else "N/A"
        )

        st.caption(
            "Average is based on calculated "
            "respondents only."
        )

        st.info(
            "Emission totals include calculated "
            "responses only. Pending and needs-review "
            "records are not treated as zero emissions."
        )

        st.divider()

        st.subheader(
            "Participation and emissions coverage"
        )

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.markdown(
                    "#### Employee response status"
                )

                status_df = pd.DataFrame({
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
                })

                status_df = status_df[
                    status_df["Employees"] > 0
                ]

                if not status_df.empty:

                    fig = go.Figure(
                        data=[
                            go.Pie(
                                labels=status_df["Status"],
                                values=status_df["Employees"],
                                hole=0.72,
                                sort=False,
                                marker=dict(
                                    colors=[
                                        {
                                            "Calculated": GREEN,
                                            "Needs review": AMBER,
                                            "Pending": "#64748B",
                                            "Data issue": "#F87171"
                                        }[status]
                                        for status
                                        in status_df["Status"]
                                    ]
                                ),
                                textinfo="percent",
                                hovertemplate=(
                                    "%{label}: "
                                    "%{value} employees"
                                    "<extra></extra>"
                                )
                            )
                        ]
                    )

                    fig.add_annotation(
                        text=(
                            f"<b>{total_employees}</b>"
                            "<br>Employees"
                        ),
                        x=0.5,
                        y=0.5,
                        showarrow=False,
                        font=dict(
                            size=20,
                            color=TEXT
                        )
                    )

                    show_chart(
                        fig,
                        "response_donut"
                    )

                else:

                    st.info(
                        "No employee data available."
                    )

        with right:

            with st.container(border=True):

                st.markdown(
                    "#### Calculated emissions coverage"
                )

                coverage = (
                    calculated_count
                    / total_employees
                    * 100
                    if total_employees > 0
                    else 0
                )

                fig = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=coverage,
                        number={
                            "suffix": "%",
                            "valueformat": ".1f"
                        },
                        gauge={
                            "axis": {
                                "range": [0, 100]
                            },
                            "bar": {
                                "color": GREEN
                            },
                            "bgcolor": BORDER,
                            "borderwidth": 0,
                            "steps": [
                                {
                                    "range": [0, 100],
                                    "color": BORDER
                                }
                            ]
                        }
                    )
                )

                show_chart(
                    fig,
                    "coverage_gauge"
                )

                st.caption(
                    f"{calculated_count} of "
                    f"{total_employees} active employees "
                    "have calculated emissions."
                )

    # =================================================
    # 15. INTERACTIVE ANALYTICS
    # =================================================

    with analytics_tab:

        st.subheader(
            "Commute intelligence"
        )

        if report_df.empty:

            st.info(
                "No employee submissions available yet."
            )

        else:

            left, right = st.columns(2)

            with left:

                with st.container(border=True):

                    st.markdown(
                        "#### Transport mode usage"
                    )

                    usage_df = (
                        report_df.groupby("transport")
                        .size()
                        .reset_index(name="Employees")
                    )

                    fig = px.pie(
                        usage_df,
                        names="transport",
                        values="Employees",
                        hole=0.55,
                        color_discrete_sequence=(
                            CHART_COLORS
                        )
                    )

                    fig.update_traces(
                        textinfo="label+percent",
                        textposition="inside"
                    )

                    show_chart(
                        fig,
                        "transport_usage"
                    )

            with right:

                with st.container(border=True):

                    st.markdown(
                        "#### Annual emissions by transport"
                    )

                    if transport_report.empty:

                        st.info(
                            "No calculated emissions available."
                        )

                    else:

                        chart_df = (
                            transport_report.sort_values(
                                "annual_emissions_kg_co2e"
                            )
                        )

                        fig = px.bar(
                            chart_df,
                            x="annual_emissions_kg_co2e",
                            y="transport",
                            orientation="h",
                            text_auto=".3f",
                            labels={
                                "annual_emissions_kg_co2e":
                                    "Annual kg CO₂e",
                                "transport":
                                    "Transport"
                            },
                            color_discrete_sequence=[
                                GREEN
                            ]
                        )

                        fig.update_traces(
                            marker_line_width=0,
                            textposition="auto"
                        )

                        show_chart(
                            fig,
                            "transport_emissions"
                        )

            with st.container(border=True):

                st.markdown(
                    "#### Annual emissions by department"
                )

                if department_report.empty:

                    st.info(
                        "No calculated department "
                        "emissions available."
                    )

                else:

                    chart_df = (
                        department_report.sort_values(
                            "annual_emissions_kg_co2e",
                            ascending=False
                        )
                    )

                    fig = px.bar(
                        chart_df,
                        x="department",
                        y="annual_emissions_kg_co2e",
                        text_auto=".3f",
                        labels={
                            "department":
                                "Department",
                            "annual_emissions_kg_co2e":
                                "Annual kg CO₂e"
                        },
                        color_discrete_sequence=[
                            BLUE
                        ]
                    )

                    show_chart(
                        fig,
                        "department_emissions"
                    )

            st.caption(
                "Transport usage includes all responses. "
                "Emission charts include calculated "
                "responses only."
            )

    # =================================================
    # 16. EMPLOYEE RECORDS
    # =================================================

    with records_tab:

        st.subheader(
            "Employee response management"
        )

        all_tab, pending_tab, review_tab = st.tabs([
            f"All responses ({responded_count})",
            f"Pending ({pending_count})",
            f"Needs review ({review_count})"
        ])

        with all_tab:

            if report_df.empty:

                st.info(
                    "No responses received yet."
                )

            else:

                left, right = st.columns(2)

                department_options = [
                    "All departments"
                ] + sorted(
                    report_df["department"]
                    .dropna()
                    .unique()
                    .tolist()
                )

                with left:

                    selected_department = st.selectbox(
                        "Filter by department",
                        department_options
                    )

                with right:

                    search = st.text_input(
                        "Search employee name or ID",
                        placeholder="Example: DW001"
                    ).strip()

                filtered_df = report_df.copy()

                if selected_department != "All departments":

                    filtered_df = filtered_df[
                        filtered_df["department"]
                        == selected_department
                    ]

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

                st.caption(
                    f"Showing {len(filtered_df)} of "
                    f"{responded_count} responses"
                )

                st.dataframe(
                    filtered_df[display_columns],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "employee_id": "Employee ID",
                        "name": "Employee name",
                        "department": "Department",
                        "transport": "Transport",
                        "one_way_km":
                            st.column_config.NumberColumn(
                                "Distance (km)",
                                format="%.2f"
                            ),
                        "days_per_week":
                            "Days / week",
                        "occupants":
                            "Occupants",
                        "weekly_kg":
                            st.column_config.NumberColumn(
                                "Weekly CO₂e (kg)",
                                format="%.3f"
                            ),
                        "annual_kg":
                            st.column_config.NumberColumn(
                                "Annual CO₂e (kg)",
                                format="%.3f"
                            ),
                        "status": "Status",
                        "submitted_at": "Submitted at"
                    }
                )

                download_report(
                    "Download filtered responses",
                    filtered_df[display_columns],
                    f"filtered_responses_{REPORTING_PERIOD}.csv",
                    "filtered_download"
                )

        with pending_tab:

            if pending_df.empty:

                st.success(
                    "All active employees have responded."
                )

            else:

                st.warning(
                    f"{pending_count} employees "
                    "have not yet submitted."
                )

                st.dataframe(
                    pending_df[[
                        "employee_id",
                        "name",
                        "department"
                    ]],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "employee_id": "Employee ID",
                        "name": "Employee name",
                        "department": "Department"
                    }
                )

        with review_tab:

            if review_df.empty:

                st.success(
                    "No records require manual review."
                )

            else:

                st.warning(
                    f"{review_count} response(s) "
                    "require manual emission review."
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
                    hide_index=True,
                    column_config={
                        "employee_id": "Employee ID",
                        "name": "Employee name",
                        "department": "Department",
                        "transport": "Transport",
                        "other_description":
                            "Transport description",
                        "one_way_km": "Distance (km)",
                        "days_per_week": "Days / week",
                        "status": "Status"
                    }
                )

    # =================================================
    # 17. CSV REPORT CENTER
    # =================================================

    with reports_tab:

        st.subheader(
            "Sustainability report center"
        )

        st.caption(
            f"Reporting period: {REPORTING_PERIOD} "
            "| Active employees only"
        )

        st.info(
            "Download reports for internal analysis "
            "using Microsoft Excel or Google Sheets."
        )

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.markdown(
                    "#### Complete commute report"
                )

                st.caption(
                    f"{len(complete_report)} records"
                )

                download_report(
                    "Download complete commute report",
                    complete_report,
                    f"commute_report_{REPORTING_PERIOD}.csv",
                    "complete_report_download"
                )

            with st.container(border=True):

                st.markdown(
                    "#### Pending employees"
                )

                st.caption(
                    f"{pending_count} employees"
                )

                download_report(
                    "Download pending employees",
                    pending_report,
                    f"pending_employees_{REPORTING_PERIOD}.csv",
                    "pending_report_download"
                )

            with st.container(border=True):

                st.markdown(
                    "#### Needs-review report"
                )

                st.caption(
                    f"{review_count} records"
                )

                download_report(
                    "Download needs-review report",
                    review_report,
                    f"needs_review_{REPORTING_PERIOD}.csv",
                    "review_report_download"
                )

        with right:

            with st.container(border=True):

                st.markdown(
                    "#### Carbon emission summary"
                )

                st.caption(
                    "Overall sustainability metrics"
                )

                download_report(
                    "Download carbon emission summary",
                    summary_report,
                    f"carbon_summary_{REPORTING_PERIOD}.csv",
                    "summary_report_download"
                )

            with st.container(border=True):

                st.markdown(
                    "#### Department emission report"
                )

                st.caption(
                    "Calculated emissions by department"
                )

                download_report(
                    "Download department emissions",
                    department_report,
                    f"department_emissions_{REPORTING_PERIOD}.csv",
                    "department_report_download"
                )

            with st.container(border=True):

                st.markdown(
                    "#### Transport emission report"
                )

                st.caption(
                    "Calculated emissions by transport"
                )

                download_report(
                    "Download transport emissions",
                    transport_report,
                    f"transport_emissions_{REPORTING_PERIOD}.csv",
                    "transport_report_download"
                )

        st.divider()

        st.caption(
            "All emission values use CO₂e. "
            "Unknown emissions are exported as blank "
            "cells, not zero."
        )

        st.caption(
            "Reports contain fictional demonstration "
            "data and should be handled responsibly."
        )


# =====================================================
# 18. APPLICATION FOOTER
# =====================================================

st.divider()

st.markdown(
    f"""
    <div class="footer">
        CommuteTrack · Carbon Intelligence Platform
        <br>
        Scope 3 · Category 7 · Employee Commuting
        <br>
        Reporting Period {REPORTING_PERIOD}
    </div>
    """,
    unsafe_allow_html=True
)
