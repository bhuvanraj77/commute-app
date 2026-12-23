from html import escape
from textwrap import dedent

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from auth import require_login, logout, change_employee_password
from preferences import load_preferences, save_preferences, prepare_avatar, avatar_markup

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
    initial_sidebar_state="auto"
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


# Authenticate before rendering any workspace UI.
current_role = require_login(supabase)
if current_role not in ("employee", "hr"):
    st.stop()


# =====================================================
# 2. CUSTOM UI STYLING
# =====================================================

st.html(dedent("""
    <style>

    .stApp {
        background: #0B1120;
        color: #F1F5F9;
    }

    .block-container {
        width: 100%;
        max-width: 1500px;
        min-height: auto;
        box-sizing: border-box;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263449;
    }

    [data-testid="stTextInput"] [data-baseweb="input"],
    [data-testid="stNumberInput"] [data-baseweb="input"],
    [data-testid="stTextArea"] [data-baseweb="textarea"],
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background-color: #111C2D;
        border-color: #334155;
        color: #F1F5F9;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextArea"] textarea {
        color: #F1F5F9;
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
    """))


if current_role == "hr":
    BG, PANEL, BORDER = "#F5F8F7", "#FFFFFF", "#E2E8E5"
    GREEN, TEXT, MUTED = "#087F5B", "#172B26", "#64748B"
    AMBER, BLUE = "#D97706", "#6366F1"
    CHART_COLORS = ["#087F5B", "#6366F1", "#0EA5E9", "#F59E0B", "#EC4899", "#14B8A6", "#84CC16", "#94A3B8", "#A855F7", "#F97316"]
    st.html(dedent("""
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {background:#F5F8F7;color:#172B26;color-scheme:light;}
    [data-testid="stHeader"] {background:#F5F8F7;color:#172B26;}
    .block-container {max-width:1600px;padding:3.5rem 2rem 2rem;}
    [data-testid="stSidebar"] {background:#EAF3EF;border-right:1px solid #DCE8E2;}
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {background:#EAF3EF;}
    .stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp p,.stApp label,.stApp [data-testid="stMarkdownContainer"] {color:#172B26;}
    .stApp [data-testid="stCaptionContainer"] p {color:#64748B;}
    .hero {background:transparent;border:0;border-radius:0;padding:0;margin:0 0 12px;}
    .hero h1 {color:#172B26;font-size:2rem;letter-spacing:-.04em;}
    .hero p {color:#64748B;}
    .eyebrow {color:#087F5B;letter-spacing:1px;}
    [data-testid="stMetric"] {background:#fff;border:1px solid #E2E8E5;border-radius:12px;padding:16px;min-height:108px;box-shadow:0 2px 6px #172B2606;}
    [data-testid="stMetricLabel"] p {color:#64748B;font-size:.82rem;}
    [data-testid="stMetricValue"] {color:#172B26;font-size:clamp(1.15rem,2vw,1.85rem);font-weight:700;}
    [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"][style*="border"] {background:#fff;border-color:#E2E8E5!important;border-radius:12px;}
    [data-testid="stTextInput"] [data-baseweb="input"], [data-testid="stTextInput"] [data-baseweb="input"] > div, [data-testid="stSelectbox"] [data-baseweb="select"] > div {background:#fff;color:#172B26;border-color:#DCE8E2;}
    [data-testid="stTextInput"] input {color:#172B26;}
    [data-baseweb="popover"], [data-baseweb="menu"], [role="option"] {background:#fff!important;color:#172B26!important;}
    .stButton > button,.stDownloadButton > button {background:#fff;color:#087F5B;border:1px solid #DCE8E2;}
    .stButton > button p,.stDownloadButton > button p {color:inherit;}
    .stButton > button:hover,.stDownloadButton > button:hover {background:#E0F2E9;border-color:#087F5B;color:#087F5B;}
    [data-testid="stSidebar"] .stRadio [role="radiogroup"] {gap:5px;}
    [data-testid="stSidebar"] .stRadio label {padding:9px 10px;border-radius:7px;}
    [data-testid="stSidebar"] .stRadio label:has(input:checked) {background:#D2E9DF;}
    [data-testid="stSidebar"] .stRadio label:hover {background:#DCEDE5;}
    [data-testid="stDataFrame"] {border:1px solid #E2E8E5;border-radius:10px;}
    [data-testid="stAlert"] {background:#EAF3EF;color:#172B26;}
    [data-baseweb="tab-list"] {background:transparent;}
    [data-baseweb="tab"] {color:#475569;}
    [data-baseweb="tab"][aria-selected="true"] {color:#087F5B;}
    .hr-brand {display:flex;align-items:center;gap:10px;margin:8px 0 20px;}
    .hr-brand-icon {background:#087F5B;color:white;border-radius:9px;padding:9px;font-size:19px;}
    .hr-brand strong {font-size:17px;color:#172B26;}
    .hr-brand small {display:block;color:#64748B;font-size:12px;}
    [data-testid="stSidebar"], [data-testid="stSidebar"] [data-testid="stSidebarContent"] {background:#fff;}
    .st-key-hr_menu [data-testid="stVerticalBlock"] {gap:.25rem;}
    .st-key-hr_menu button {justify-content:flex-start;border:0;min-height:40px;box-shadow:none;}
    .st-key-hr_menu button[kind="primary"] {background:#E1F2E9!important;color:#087F5B!important;font-weight:650;}
    .st-key-hr_menu button[kind="secondary"] {background:transparent;color:#334155;}
    .hr-period {background:#F1F7F4;padding:14px;border-radius:12px;margin:12px 0;}
    .hr-period small {color:#52665E;}
    .hr-period h3 {margin:4px 0;}
    .hr-hero {background:#064E3B;padding:24px;border-radius:16px;color:white;}
    .hr-hero h2,.hr-hero p {color:white!important;margin:6px 0;}
    .hr-hero small {color:#A7F3D0;letter-spacing:1px;}
    .hr-track {height:7px;background:#367864;border-radius:9px;margin-top:16px;overflow:hidden;}
    .hr-track span {display:block;height:100%;background:#6EE7B7;border-radius:9px;}
    .stApp [data-testid="stAlert"], .stApp [data-testid="stAlert"] [data-baseweb="notification"] {background:#EAF3EF!important;color:#172B26!important;}
    .stApp [data-testid="stAlert"] p {color:#172B26!important;}
    .stApp [data-testid="stCaptionContainer"] p {color:#52665E!important;}
    .stApp hr {border-color:#E2E8E5!important;}
    [data-testid="stMetric"] {min-height:92px;transition:box-shadow .2s ease;}
    [data-testid="stMetric"]:hover {box-shadow:0 4px 14px #172B2610;}
    @media(prefers-reduced-motion:reduce){[data-testid="stMetric"]{transition:none;}}
    @media(max-width:768px){.block-container{padding:3rem 1rem 1rem;}.hero h1{font-size:1.5rem;}}
    </style>
    """))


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
        width="stretch"
    )


def hero(title, subtitle, eyebrow):

    st.html(dedent(f"""
        <div class="hero">
            <div class="eyebrow">{escape(str(eyebrow))}</div>
            <h1>{escape(str(title))}</h1>
            <p>{escape(str(subtitle))}</p>
        </div>
        """))


def format_number(value, decimals=3):

    if value is None or pd.isna(value):
        return "N/A"

    return f"{value:,.{decimals}f}"


def style_chart(fig, height=350):

    fig.update_layout(
        template="plotly_white" if current_role == "hr" else "plotly_dark",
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
            bgcolor=PANEL if current_role == "hr" else "#111827",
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
        theme=None,
        width="stretch",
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
# 5–6. AUTHENTICATED WORKSPACE AND SIDEBAR
# =====================================================

page = "HR dashboard" if current_role == "hr" else "Employee form"

if current_role == "hr":
    hr_groups = {
        "WORKSPACE": [("Overview", "dashboard"), ("Carbon analytics", "monitoring")],
        "WORKFORCE": [("Employee records", "group"), ("Pending responses", "schedule"), ("Needs review", "fact_check")],
        "REPORTING": [("Reports", "description")],
        "PREFERENCES": [("Settings", "settings")],
    }
    hr_pages = [name for group in hr_groups.values() for name, _ in group]
    if st.session_state.get("hr_page") not in hr_pages:
        st.session_state.hr_page = "Overview"
    def hr_navigate(name):
        st.session_state.hr_page = name
    hr_section = st.session_state.hr_page
    with st.sidebar:
        st.html('<div class="hr-brand"><span class="hr-brand-icon">🌿</span><div><strong>CommuteTrack</strong><small>HR workspace</small></div></div>')
        with st.container(key="hr_menu"):
            for group, items in hr_groups.items():
                st.caption(group)
                for name, symbol in items:
                    st.button(name, icon=f":material/{symbol}:", key="hr_nav_"+name, type="primary" if hr_section == name else "secondary", width="stretch", on_click=hr_navigate, args=(name,))
        st.html(f'<div class="hr-period"><small>REPORTING PERIOD</small><h3>{escape(str(REPORTING_PERIOD))}</h3><small>Scope 3 · Category 7</small></div>')
        st.markdown("**HR Administrator**")
        if st.button("Sign out", key="workspace_logout", width="stretch", icon=":material/logout:"):
            logout()
        st.caption("Internship demonstration · Fictional employee data only")
# =====================================================
# 7. EMPLOYEE PORTAL
# =====================================================

if page == "Employee form":
    st.html(dedent("""
    <style>
    .stApp,[data-testid="stMain"],[data-testid="stAppViewContainer"],[data-testid="stHeader"] {background:#F5F8F7;color:#172B26;color-scheme:light;}
    .block-container {max-width:900px;padding:3rem 1.5rem 2rem;}
    [data-testid="stSidebar"],[data-testid="stSidebarContent"] {background:#EAF3EF;border-color:#DCE8E2;}
    .stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label {color:#172B26;}
    .stApp [data-testid="stCaptionContainer"] p {color:#64748B;}
    .st-key-employee_wizard {background:white;border:1px solid #E2E8E5;border-radius:20px;padding:clamp(12px,3vw,32px);}
    .stButton > button {background:white;color:#087F5B;border:1px solid #DCE8E2;border-radius:9px;}
    .stButton > button[kind="primary"] {background:#087F5B;color:white;border-color:#087F5B;}
    .stButton > button p {color:inherit;}
    [data-testid="stNumberInput"] [data-baseweb="input"], [data-testid="stNumberInput"] [data-baseweb="input"] > div,[data-testid="stTextArea"] [data-baseweb="textarea"], [data-testid="stTextArea"] textarea,[data-testid="stNumberInput"] input {background:#fff!important;color:#172B26!important;border-color:#DCE8E2;}
    [data-testid="stNumberInput"] button {background:#EAF3EF;color:#087F5B;}
    [data-testid="stMetric"] {background:#F5F8F7;border:1px solid #E2E8E5;border-radius:12px;padding:14px;}
    [data-testid="stMetricValue"] {color:#087F5B;font-size:clamp(1rem,3vw,1.6rem);}
    [data-testid="stMetricLabel"] p {color:#64748B;}
    @media(max-width:600px){.block-container{padding:3rem .8rem 1rem;}.wizard-step{font-size:10px!important;}}
    .wizard-steps {display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0 24px;}
    .wizard-step {text-align:center;font-size:12px;color:#64748B;border-bottom:3px solid #E2E8E5;padding:8px 0;}
    .wizard-step.active {color:#087F5B;border-color:#087F5B;font-weight:700;}
    .emp-confirm {text-align:center;padding:24px 12px 16px;}
    .emp-confirm-icon {display:grid;place-items:center;margin:0 auto 18px;width:76px;height:76px;border-radius:50%;background:#DDF3E9;color:#087F5B;font-size:42px;font-weight:700;}
    .emp-confirm h2 {font-size:clamp(1.5rem,4vw,2rem);margin:0 0 10px;}
    .emp-confirm p {color:#52665E!important;line-height:1.6;}
    .emp-confirm-ref {background:#F5F8F7;border:1px solid #DCE8E2;border-radius:12px;padding:16px;text-align:center;color:#172B26;}
    .stApp [data-testid="stAlert"] [data-baseweb="notification"] {background:#F0F5F2!important;color:#172B26!important;border:1px solid #CBDAD3;}
    .stApp [data-testid="stAlert"] p {color:#172B26!important;}
    /* Employee-only visual polish. Keep editable carets and keyboard focus. */
    .stApp {caret-color:transparent;}
    .stApp input,.stApp textarea,.stApp [contenteditable="true"] {caret-color:#087F5B;}
    .stApp [data-testid="stCaptionContainer"] p {color:#52665E!important;}
    .emp-brand {display:flex;align-items:center;gap:11px;padding:8px 0 14px;}
    .emp-logo {display:grid;place-items:center;width:44px;height:44px;flex-shrink:0;background:#087F5B;color:white;border-radius:12px;font-size:23px;}
    .emp-brand strong {display:block;font-size:19px;color:#172B26;letter-spacing:-.5px;}
    .emp-brand small {display:block;font-size:12px;color:#52665E;}
    .emp-card {background:#fff;border:1px solid #D5E4DC;border-radius:14px;padding:17px;box-shadow:0 3px 12px #173D2610;overflow-wrap:anywhere;}
    .emp-label {font-size:10px;font-weight:800;letter-spacing:1.1px;color:#087F5B;margin-bottom:14px;}
    .emp-profile {display:flex;align-items:center;gap:10px;margin-bottom:15px;}
    .emp-avatar {display:grid;place-items:center;flex-shrink:0;width:42px;height:42px;border-radius:50%;background:#DDF3E9;color:#086548;font-weight:800;}
    .emp-name {font-size:16px;font-weight:700;color:#172B26;}
    .emp-muted {font-size:12px;color:#52665E;line-height:1.6;}
    .emp-dept {border-top:1px solid #E2E8E5;padding-top:12px;color:#172B26;font-size:14px;font-weight:600;}
    .emp-period {font-size:27px;font-weight:800;color:#172B26;letter-spacing:-.6px;margin-bottom:4px;}
    .emp-tag {display:inline-block;background:#E0F2E9;color:#086548;font-size:11px;font-weight:700;padding:5px 9px;border-radius:20px;margin-top:10px;}
    [data-testid="stSidebar"] hr {border-color:#D5E4DC;}
    .st-key-employee_wizard [data-baseweb="input"],.st-key-employee_wizard [data-baseweb="textarea"] {border:1px solid #CBDAD3!important;border-radius:9px!important;box-shadow:none!important;}
    .st-key-employee_wizard [data-baseweb="input"]:focus-within,.st-key-employee_wizard [data-baseweb="textarea"]:focus-within {border-color:#087F5B!important;box-shadow:0 0 0 2px #087F5B25!important;}
    </style>
    """))
    employee_id = st.session_state.get("auth_employee_id")
    if not employee_id:
        logout()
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

    state = st.session_state
    pref_user = state["auth_user_id"]
    if state.get("preferences_owner") != pref_user:
        try:
            prefs = load_preferences(supabase, pref_user)
            state.preferences_available = True
        except Exception:
            prefs = {}
            state.preferences_available = False
        state.update(preferences_owner=pref_user, employee_theme=prefs.get("theme", "Light"), employee_reduce_motion=prefs.get("reduce_motion", False), employee_impact_unit=prefs.get("impact_unit", "kg CO₂e"), employee_avatar=prefs.get("avatar"))
    def persist(values):
        try:
            save_preferences(supabase, pref_user, values)
            return True
        except Exception:
            st.error("Could not save preferences. Check database setup and retry.")
            return False
    if state.employee_theme == "Dark":
        st.html("""<style>
        .stApp,[data-testid="stMain"],[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#101C19!important;color:#E5F5ED!important;color-scheme:dark;}
        [data-testid="stSidebar"],[data-testid="stSidebarContent"],.st-key-employee_mobile_nav{background:#142820!important;border-color:#355449!important;}
        .stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp p,.stApp label,.emp-name,.emp-dept,.emp-period,.emp-brand strong,.emp-info-row strong{color:#E5F5ED!important;}
        .emp-muted,.emp-brand small,.emp-info-row span,.fp-label,.emp-group,.wizard-step,.stApp [data-testid="stCaptionContainer"] p{color:#A9C5B8!important;}
        .emp-card,.emp-page-card,.emp-footprint,.emp-tip,.emp-confirm-ref,.st-key-employee_wizard,.st-key-employee_preferences,.st-key-employee_account,[data-testid="stMetric"],.st-key-employee_summary [data-testid="stMetric"]{background:#1B3028!important;border-color:#355449!important;color:#E5F5ED!important;}
        .stButton > button,.stDownloadButton > button{background:#20392F!important;color:#B7F5D8!important;border-color:#45685A!important;}
        .stButton > button[kind="primary"]{background:#087F5B!important;color:white!important;}
        .stButton > button p,.stDownloadButton > button p{color:inherit!important;}
        [data-baseweb="input"],[data-baseweb="input"] > div,[data-baseweb="textarea"],input,textarea,[data-baseweb="select"] > div,[data-testid="stNumberInput"] button{background:#20392F!important;color:#E5F5ED!important;border-color:#45685A!important;}
        [data-testid="stMetricValue"],.fp-value,.emp-label,.wizard-step.active{color:#6EE7B7!important;}
        [data-testid="stAlert"] [data-baseweb="notification"]{background:#20392F!important;color:#E5F5ED!important;}
        .stApp [data-testid="stAlert"] p,.emp-confirm p{color:#E5F5ED!important;}
        [data-testid="stFileUploaderDropzone"]{background:#20392F!important;color:#E5F5ED!important;}
        </style>""")
    if "employee_page" not in state:
        state.employee_page = "Home"
    def employee_navigate(target):
        state.employee_page = target
    pages = ["Home", "Commute", "Impact", "Profile", "Settings"]
    icons = ["⌂", "🚗", "🌿", "👤", "⚙"]
    st.html("""<style>

    .emp-page-card {background:#fff;border:1px solid #D5E4DC;border-radius:16px;padding:18px;box-shadow:0 3px 12px #173D2609;}
    .emp-page-card h3 {margin:0 0 8px;font-size:1rem;}
    .emp-info-row {display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-top:1px solid #E2E8E5;font-size:14px;overflow-wrap:anywhere;}
    .emp-info-row span {color:#52665E;}
    .emp-profile-hero {display:flex;align-items:center;gap:14px;margin-bottom:16px;}
    .emp-profile-hero .emp-avatar {width:56px;height:56px;font-size:20px;}
    .emp-status {font-size:13px;font-weight:700;color:#086548;background:#E0F2E9;border-radius:20px;padding:5px 10px;display:inline-block;}
    .st-key-employee_preferences,.st-key-employee_account {background:white;border:1px solid #D5E4DC;border-radius:16px;padding:16px;}
    .st-key-employee_preferences [role="radio"][aria-checked="true"] {accent-color:#087F5B;}
    .st-key-employee_preferences [data-baseweb="radio"] > div:first-child {border-color:#087F5B!important;}
    .st-key-employee_preferences [data-baseweb="radio"]:has(input:checked) > div:first-child {background:#087F5B!important;}
    .st-key-employee_preferences [data-baseweb="checkbox"] > div:first-child {background:#CBDAD3!important;}
    .st-key-employee_preferences [data-baseweb="checkbox"]:has(input:checked) > div:first-child {background:#087F5B!important;}
    @media(max-width:700px){
      .block-container {padding:3rem 12px 24px!important;}
      .block-container h1 {font-size:1.65rem!important;line-height:1.2!important;}
      .block-container h2 {font-size:1.3rem!important;line-height:1.25!important;}
      .block-container [data-testid="stVerticalBlock"] {gap:.65rem;}
      .st-key-employee_mobile_nav {padding:4px 0!important;}
      .st-key-employee_mobile_nav button {min-height:44px!important;height:44px!important;border-radius:9px!important;}
      .st-key-employee_mobile_nav button p {font-size:11px!important;line-height:1.15!important;white-space:normal!important;margin:0!important;}
      .emp-home,.emp-intro {padding:16px!important;border-radius:15px!important;}
      .emp-home h2,.emp-home p,.emp-intro p {margin:4px 0!important;padding:0!important;}
      .emp-page-card {padding:14px;}
      .st-key-employee_summary [data-testid="stHorizontalBlock"] {flex-wrap:nowrap!important;gap:8px!important;}
      .st-key-employee_summary [data-testid="stColumn"] {flex:1 1 0!important;min-width:0!important;width:auto!important;}
      .st-key-employee_summary [data-testid="stMetric"] {padding:10px!important;min-height:0!important;background:white!important;}
      .st-key-employee_summary [data-testid="stMetricValue"] {font-size:1rem!important;white-space:normal!important;overflow-wrap:anywhere;}
      .st-key-employee_summary [data-testid="stMetricLabel"] p {font-size:12px!important;}
      .st-key-employee_wizard .wizard-steps {margin-bottom:8px!important;}
      .st-key-employee_wizard [class*="st-key-modecard_"] button p {font-size:11px!important;line-height:1.25!important;}
    }
    .st-key-employee_mobile_nav {display:none;}
    /* Desktop: keep the original profile/reporting sidebar and move navigation to the workspace. */
    @media(min-width:701px){
      .st-key-employee_mobile_nav {display:block;position:static;padding:0 0 10px;border-bottom:1px solid #DCE8E2;}
      .st-key-employee_mobile_nav [data-testid="stHorizontalBlock"] {flex-wrap:nowrap;gap:8px;}
      .st-key-employee_mobile_nav [data-testid="stColumn"] {flex:1 1 0;min-width:0;}
      .st-key-employee_mobile_nav button {min-height:44px;padding:8px 4px;}
      .st-key-employee_sidebar_navigation {display:none!important;}
    }
    .emp-home {background:linear-gradient(120deg,#064e3b,#087f5b);border-radius:20px;padding:24px;color:white;}
    .emp-home h2,.emp-home p {color:white!important;}
    @media(max-width:700px){
      .st-key-employee_mobile_nav {display:block;position:sticky;top:3rem;z-index:20;background:#F5F8F7;padding:6px 0;border-bottom:1px solid #DCE8E2;}
      .st-key-employee_mobile_nav [data-testid="stHorizontalBlock"] {display:flex!important;flex-wrap:nowrap!important;gap:4px!important;}
      .st-key-employee_mobile_nav [data-testid="stColumn"] {flex:1 1 0!important;min-width:0!important;width:auto!important;}
      .st-key-employee_mobile_nav button {min-height:52px!important;padding:3px!important;}
      .st-key-employee_mobile_nav button p {font-size:10px!important;white-space:pre-line;}
      .st-key-employee_wizard [data-testid="stHorizontalBlock"] {flex-wrap:nowrap!important;gap:6px!important;}
      .st-key-employee_wizard [data-testid="stColumn"] {flex:1 1 0!important;min-width:0!important;width:auto!important;}
      .st-key-employee_wizard [class*="st-key-modecard_"] button {height:auto!important;min-height:76px!important;}
      .st-key-employee_wizard [class*="st-key-modecard_"] button p {font-size:11px!important;}
      .st-key-employee_wizard h3 {font-size:1.25rem!important;}
      .st-key-employee_wizard {padding:12px!important;}
    }
    </style>""")
    with st.container(key="employee_mobile_nav"):
        for col, label, icon in zip(st.columns(5), pages, icons):
            col.button(label, icon={"Home":":material/home:","Commute":":material/route:","Impact":":material/eco:","Profile":":material/person:","Settings":":material/settings:"}[label], key=f"mobile_nav_{label}", type="primary" if state.employee_page == label else "secondary", width="stretch", on_click=employee_navigate, args=(label,))
    # Render the profile using the already verified employee record.
    initials = "".join(part[0] for part in str(employee["name"]).split()[:2]).upper() or "E"
    with st.sidebar:
        st.html(dedent(f"""
            <div class="emp-brand"><div class="emp-logo" aria-hidden="true">🌿</div>
            <div><strong>CommuteTrack</strong><small>Carbon Intelligence Platform</small></div></div>
            <div class="emp-card">
                <div class="emp-label">EMPLOYEE WORKSPACE</div>
                <div class="emp-profile"><div class="emp-avatar">{avatar_markup(state.employee_avatar, initials)}</div>
                    <div><div class="emp-name">{escape(str(employee['name']))}</div>
                    <div class="emp-muted">{escape(str(employee_id))}</div></div></div>
                <div class="emp-dept"><div class="emp-muted">Department</div>{escape(str(employee['department']))}</div>
                <div class="emp-tag">Employee portal</div>
            </div>
        """))
        st.html(dedent(f"""
            <div class="emp-card"><div class="emp-label">REPORTING PERIOD</div>
                <div class="emp-period">{escape(str(REPORTING_PERIOD))}</div>
                <div class="emp-muted">Scope 3 · Category 7</div>
                <div class="emp-tag">Employee commuting</div></div>
        """))
        with st.container(key="employee_sidebar_navigation"):
            st.caption("NAVIGATION")
            for label, icon in zip(pages, icons):
                st.button(f"{icon} {label}", key=f"desktop_nav_{label}", type="primary" if state.employee_page == label else "secondary", width="stretch", on_click=employee_navigate, args=(label,))
        if st.button("Sign out", key="workspace_logout", width="stretch"):
            logout()
        st.caption("Internship demonstration · Fictional employee data only")

    st.html("""<style>
    .block-container {max-width:1250px;padding-top:3.5rem;}
    .emp-intro {background:linear-gradient(115deg,#064e3b,#087f5b);border-radius:20px;padding:24px 28px;margin-bottom:8px;box-shadow:0 8px 24px #064e3b18;}
    .emp-intro h1 {color:white!important;font-size:clamp(1.5rem,3vw,2.2rem);margin:0;padding:0;}
    .emp-intro p {color:#d1fae5!important;margin:8px 0 0;}
    .wizard-steps {grid-template-columns:repeat(3,1fr);margin:0 0 16px;}
    .wizard-step {font-size:13px;padding:10px 2px;}
    .wizard-step span {display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:#eaf3ef;margin-right:5px;}
    .wizard-step.active span {background:#087f5b;color:white;}
    .st-key-employee_wizard {box-shadow:0 8px 30px #173d2609;animation:empEnter .3s ease-out;}
    .emp-group {font-size:11px;font-weight:800;letter-spacing:1px;color:#52665e;margin:10px 0 0;}
    .st-key-employee_wizard [class*="st-key-modecard_"] button {min-height:104px;height:104px;white-space:normal;padding:10px 6px;transition:transform .18s,box-shadow .18s,background .18s;}
    .st-key-employee_wizard [class*="st-key-modecard_"] button p {white-space:pre-line;font-size:13px;line-height:1.45;}
    .st-key-employee_wizard [class*="st-key-modecard_"] button[kind="primary"] {background:#e0f2e9!important;color:#065f46!important;border:2px solid #087f5b;}
    .st-key-employee_wizard button:not(:disabled):hover {transform:translateY(-2px);box-shadow:0 5px 12px #087f5b18;border-color:#087f5b;}
    .st-key-employee_wizard button:focus-visible {outline:3px solid #087f5b;outline-offset:3px;}
    .st-key-employee_wizard button:disabled {background:#e5ebe8!important;color:#52665e!important;border-color:#dce8e2!important;opacity:.8;}
    .emp-footprint {background:white;border:1px solid #dce8e2;border-radius:18px;padding:22px;box-shadow:0 6px 24px #173d2609;}
    .emp-footprint h3 {font-size:19px;margin:0 0 8px;}
    .emp-footprint .fp-value {font-size:clamp(1.4rem,2.5vw,2rem);font-weight:800;color:#087f5b;overflow-wrap:anywhere;}
    .emp-footprint .fp-label {font-size:13px;color:#52665e;}
    .emp-footprint hr {border:0;border-top:1px solid #dce8e2;margin:16px 0;}
    .emp-tip {background:#edf7f2;border:1px solid #cce5d8;border-radius:14px;padding:18px;color:#172b26;line-height:1.6;}
    .emp-confirm-icon {animation:empPop .45s ease-out;}
    @keyframes empEnter {from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}
    @keyframes empPop {from{transform:scale(.7);opacity:0}to{transform:scale(1);opacity:1}}
    @media(max-width:700px){.block-container{padding:3rem .8rem 1rem}.emp-intro{padding:18px}.wizard-step span{display:grid;margin:0 auto 5px}.st-key-employee_wizard [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important}.st-key-employee_wizard [data-testid="stColumn"]{min-width:0!important;flex:1 1 42%!important;}.st-key-employee_wizard [class*="st-key-modecard_"] button{min-height:96px;height:96px;}}
    @media(prefers-reduced-motion:reduce){.st-key-employee_wizard,.emp-confirm-icon{animation:none}.st-key-employee_wizard button{transition:none!important;transform:none!important;}}
    </style>""")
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


    state = st.session_state
    if "wizard_draft" not in state:
        state.wizard_draft = {"step": 0, "transport": None, "distance": 10.0, "days": 5, "occupants": {}, "other": ""}
    draft = state.wizard_draft
    draft["step"] = min(2, max(0, draft["step"]))
    if draft["transport"] not in factor_map:
        draft["step"] = 0
    step = draft["step"]

    def move_to(target):
        draft["step"] = target
        st.rerun()

    def footprint_panel(emissions, provisional=False):
        annual = emissions["annual_kg"] if emissions and emissions["status"] != "needs_review" else None
        monthly_text = f"{annual / 12:,.3f}" if annual is not None else "—"
        annual_text = f"{annual:,.3f}" if annual is not None else "—"
        note = ("Pending HR review; no factor is assigned." if emissions and emissions["status"] == "needs_review" else
                "Choose a transport mode to begin." if emissions is None else
                "Preview using draft distance and travel days. Confirm them in Details." if provisional else
                "Based on your current commute details.")
        st.html(f"""<div class="emp-footprint"><h3>🌿 Your carbon footprint</h3><div class="fp-label">Estimated commuting emissions</div><hr>
        <div class="fp-label">Monthly average</div><div class="fp-value">{monthly_text}</div><div class="fp-label">kg CO₂e / month</div><hr>
        <div class="fp-label">Annual footprint</div><div class="fp-value">{annual_text}</div><div class="fp-label">kg CO₂e / year</div><hr>
        <div class="fp-label">{escape(note)}<br>48 working weeks · annual ÷ 12 for monthly average.</div></div>""")

    def suggestion(receipt):
        code = receipt["transport_code"]
        annual = receipt["annual_kg"]
        if receipt["status"] == "needs_review":
            return "If a shared shuttle or public transport is available, consider whether it fits your route. Your current footprint is awaiting HR review, so savings cannot yet be estimated."
        if annual == 0:
            return "Your current commute already has zero operational emissions under this methodology. Keep walking or cycling whenever it is safe and practical."
        if code.startswith("car_") and receipt["occupants"] < 7:
            candidate = factor_map.get(code)
            if candidate and candidate["basis"] == "vehicle":
                try:
                    alt = calculate_emissions(one_way_km=receipt["one_way_km"], days_per_week=receipt["days_per_week"], occupants=receipt["occupants"]+1, kg_per_km=candidate["kg_per_km"], basis=candidate["basis"])
                    if alt["annual_kg"] is not None and alt["annual_kg"] < annual:
                        return f"If your vehicle has a spare seat and a colleague shares your route, carpooling with one more person could reduce your estimated annual footprint by {annual-alt['annual_kg']:,.3f} kg CO₂e, assuming the same vehicle, distance and travel days."
                except ValueError:
                    pass
        for alternative in (["walk_cycle", "metro", "train", "bus"] if receipt["one_way_km"] <= 3 else ["metro", "train", "bus"]):
            factor = factor_map.get(alternative)
            if not factor or alternative == code or factor["basis"] not in ("passenger", "zero"):
                continue
            try:
                alt = calculate_emissions(one_way_km=receipt["one_way_km"], days_per_week=receipt["days_per_week"], occupants=1, kg_per_km=factor["kg_per_km"], basis=factor["basis"])
            except ValueError:
                continue
            if alt["annual_kg"] is not None and alt["annual_kg"] < annual:
                return f"If safe and available on your route, consider {transport_label(alternative).lower()}. At the same distance and frequency, the estimated annual reduction is {annual-alt['annual_kg']:,.3f} kg CO₂e."
        return "Keep choosing the commute that works for you. If remote work is available, avoiding an occasional commute could reduce travel emissions."

    # Read-only personal summary; never retrieve another employee's response.
    if state.get("employee_reduce_motion", False):
        st.html("<style>.st-key-employee_wizard,.emp-confirm-icon{animation:none!important}.st-key-employee_wizard button{transition:none!important;transform:none!important}</style>")
    if state.employee_page != "Commute":
        saved = None
        read_failed = False
        if state.employee_page in ("Home", "Impact"):
            try:
                records = fetch_rows("commute_submissions", filters={"employee_id": employee_id, "period": REPORTING_PERIOD}, order_by="id")
                saved = records[0] if records else None
            except Exception:
                read_failed = True
                st.warning("Unable to load your saved response. Please try again.")
        if state.employee_page == "Home":
            first_name = escape(str(employee["name"]).split()[0])
            st.html(f'<div class="emp-home"><h2>Welcome, {first_name}!</h2><p>Every journey makes a difference.</p></div>')
            response_status = "Status unavailable" if read_failed else "Awaiting HR review" if saved and saved["status"] == "needs_review" else "Response submitted" if saved else "Not submitted yet"
            st.html(f'<div class="emp-page-card"><div class="emp-muted">Reporting period · {escape(str(REPORTING_PERIOD))}</div><h3>Your response</h3><span class="emp-status">{escape(response_status)}</span></div>')
            st.button("Track or update my commute →", type="primary", width="stretch", on_click=employee_navigate, args=("Commute",))
        if state.employee_page in ("Home", "Impact"):
            if state.employee_page == "Impact":
                st.title("My carbon footprint")
            if saved:
                annual = saved.get("annual_kg")
                if saved.get("status") == "submitted" and annual is not None:
                    annual = float(annual)
                    unit = state.get("employee_impact_unit", "kg CO₂e")
                    divisor = 1000 if unit == "t CO₂e" else 1
                    with st.container(key="employee_summary"):
                        c1,c2 = st.columns(2)
                        c1.metric("Monthly average", f"{annual/12/divisor:,.3f} {unit}")
                        c2.metric("Annual footprint", f"{annual/divisor:,.3f} {unit}")
                    if state.employee_page == "Impact" and saved.get("weekly_kg") is not None:
                        st.metric("Weekly footprint", f"{float(saved['weekly_kg'])/divisor:,.3f} {unit}")
                    st.caption("Saved response · 48 working weeks · monthly average = annual ÷ 12.")
                else:
                    st.info("A calculated footprint is not available yet.")
                saved_mode = transport_label(saved["transport_code"]) if saved["transport_code"] in factor_map else "Unknown"
                st.html(f'<div class="emp-page-card"><h3>Current commute</h3><div class="emp-info-row"><span>Transport</span><strong>{escape(saved_mode)}</strong></div><div class="emp-info-row"><span>One-way distance</span><strong>{escape(str(saved.get("one_way_km", "—")))} km</strong></div><div class="emp-info-row"><span>Travel days / week</span><strong>{escape(str(saved.get("days_per_week", "—")))}</strong></div></div>')
                if state.employee_page == "Impact":
                    st.html(f'<div class="emp-tip"><strong>Explore a greener commute</strong><p>{escape(suggestion(saved))}</p></div>')
            elif not read_failed:
                st.info("Submit your commute to see your personal carbon footprint.")
        elif state.employee_page == "Profile":
            st.title("My profile")
            st.html(f"""<div class="emp-page-card"><div class="emp-profile-hero"><div class="emp-avatar">{avatar_markup(state.employee_avatar, initials)}</div><div><div class="emp-name">{escape(str(employee['name']))}</div><div class="emp-muted">Employee workspace</div><span class="emp-status">Active account</span></div></div><h3>Personal information</h3><div class="emp-info-row"><span>Employee ID</span><strong>{escape(str(employee_id))}</strong></div><div class="emp-info-row"><span>Department</span><strong>{escape(str(employee['department']))}</strong></div><div class="emp-info-row"><span>Reporting period</span><strong>{escape(str(REPORTING_PERIOD))}</strong></div></div>""")
            st.html('<div class="emp-page-card"><h3>Account support</h3><div class="emp-muted">Your profile is managed by HR. Contact your HR administrator to correct your personal information.</div></div>')
        elif state.employee_page == "Settings":
            st.title("Settings")
            st.caption("Personalise your workspace.")
            if not state.preferences_available:
                st.warning("Preferences storage is unavailable. Run the supplied SQL and sign in again.")
            with st.container(key="employee_preferences"):
                st.subheader("Appearance & accessibility")
                theme = st.radio("Workspace theme", ["Light", "Dark"], index=int(state.employee_theme == "Dark"), horizontal=True)
                motion = st.toggle("Reduce animations", value=state.employee_reduce_motion)
                unit = st.radio("Carbon display units", ["kg CO₂e", "t CO₂e"], index=int(state.employee_impact_unit == "t CO₂e"), horizontal=True)
                st.caption("Display only. Emission calculations remain in kilograms.")
                if st.button("Save preferences", type="primary", width="stretch"):
                    if persist({"theme":theme,"reduce_motion":motion,"impact_unit":unit}):
                        state.update(employee_theme=theme, employee_reduce_motion=motion, employee_impact_unit=unit)
                        st.rerun()
            with st.container(border=True):
                st.subheader("Profile picture")
                st.html(f'<div class="emp-avatar" style="width:88px;height:88px">{avatar_markup(state.employee_avatar, initials)}</div>')
                upload = st.file_uploader("Choose a photo (maximum 5 MB)", type=["jpg","jpeg","png","webp"])
                c1,c2 = st.columns(2)
                if c1.button("Save picture", disabled=upload is None, width="stretch"):
                    try:
                        picture = prepare_avatar(upload)
                    except Exception:
                        st.error("Invalid image. Choose a JPG, PNG or WebP under 5 MB.")
                    else:
                        if persist({"avatar":picture}):
                            state.employee_avatar = picture
                            st.rerun()
                if c2.button("Remove picture", disabled=not state.employee_avatar, width="stretch"):
                    if persist({"avatar":None}):
                        state.employee_avatar = None
                        st.rerun()
            with st.container(border=True):
                st.subheader("Account security")
                with st.form("employee_password_change", clear_on_submit=True):
                    old = st.text_input("Current password", type="password")
                    new = st.text_input("New password", type="password")
                    confirm = st.text_input("Confirm new password", type="password")
                    if st.form_submit_button("Change password"):
                        if len(new) < 12 or new != confirm or new == old or not old:
                            st.error("Use a different password of at least 12 characters and confirm it correctly.")
                        elif change_employee_password(employee_id, pref_user, old, new):
                            logout()
                        else:
                            st.error("Password change failed. Check your current password or contact HR.")
            with st.container(key="employee_account"):
                st.subheader("Your data")
                if st.button("Prepare my commute report"):
                    try:
                        rows = fetch_rows("commute_submissions", filters={"employee_id":employee_id}, order_by="id")
                        state.employee_export = convert_to_csv(pd.DataFrame(rows)) if rows else None
                        if not rows: st.info("No commute records available.")
                    except Exception:
                        st.error("Unable to prepare your report.")
                if state.get("employee_export"):
                    st.download_button("Download my commute CSV", state.employee_export, "my_commute.csv", "text/csv", width="stretch")
                st.caption("CommuteTrack · Scope 3, Category 7 · 48 working weeks")
                if st.button("Sign out", key="employee_settings_logout", width="stretch"):
                    logout()
        st.stop()

    receipt = state.get("employee_submission_receipt")
    if receipt and receipt["employee_id"] == employee_id and receipt["period"] == REPORTING_PERIOD:
        with st.container(key="employee_wizard"):
            st.html(f"""<div class="emp-confirm" role="status"><div class="emp-confirm-icon" aria-hidden="true">✓</div><h2>You're all set, {escape(str(employee['name']).split()[0])}!</h2><p>Your commute response has been saved successfully.</p></div>""")
            if receipt["status"] == "needs_review":
                st.info("Your transport details are saved. Emissions are pending HR review.")
            else:
                c1,c2 = st.columns(2)
                c1.metric("Monthly average", f"{receipt['annual_kg']/12:,.3f} kg CO₂e")
                c2.metric("Annual footprint", f"{receipt['annual_kg']:,.3f} kg CO₂e")
            st.html(f'<div class="emp-tip"><strong>🌱 A small change, a meaningful impact</strong><p>{escape(suggestion(receipt))}</p></div>')
            st.caption("You can update your response for this reporting period if your commute changes.")
            if st.button("Edit my response", key="receipt_edit", width="stretch"):
                state.pop("employee_submission_receipt", None)
                move_to(0)
        st.stop()

    st.html('<div class="emp-intro"><h1>Let’s track your commute.</h1><p>Three simple steps to understand your travel footprint.</p></div>')
    st.html("""<style>@media(max-width:700px){[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .emp-footprint):has(> [data-testid="stColumn"] .st-key-employee_wizard){flex-direction:column!important;}[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .emp-footprint):has(> [data-testid="stColumn"] .st-key-employee_wizard)>[data-testid="stColumn"]{width:100%!important;flex:1 1 auto!important;}[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .emp-footprint):has(> [data-testid="stColumn"] .st-key-employee_wizard)>[data-testid="stColumn"]:has(.emp-footprint){order:-1;} .emp-footprint{padding:12px!important}.emp-footprint hr{margin:6px 0!important}.emp-footprint .fp-value{font-size:1.2rem!important}.st-key-employee_wizard [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important}.st-key-employee_wizard [data-testid="stColumn"]{flex:1 1 0!important;min-width:0!important;width:auto!important}.st-key-employee_wizard [class*="st-key-modecard_"] button{height:auto!important;min-height:76px!important}}</style>""")
    main, side = st.columns([2.2, 1], gap="large")
    with main, st.container(key="employee_wizard"):
        labels = ["Transport", "Details", "Review & submit"]
        st.html('<div class="wizard-steps">' + ''.join(f'<div class="wizard-step {"active" if i <= step else ""}" {"aria-current=step" if i == step else ""}><span>{"✓" if i < step else i+1}</span>{label}</div>' for i,label in enumerate(labels)) + '</div>')
        if step == 0:
            st.subheader("How do you travel to work?")
            st.caption("Choose your usual mode of transport.")
            groups = [("Public transport", ["bus","metro","train"]), ("Walk or cycle", ["walk_cycle"]), ("Two-wheeler and cab", ["two_wheeler_petrol","cab_auto"]), ("Private car", ["car_petrol","car_diesel","car_cng"])]
            hints = {"bus":("🚌","Shared road transport"),"metro":("🚇","Urban rail"),"train":("🚆","Rail commute"),"walk_cycle":("🚶","Active travel"),"two_wheeler_petrol":("🏍️","Petrol two-wheeler"),"cab_auto":("🚕","Hired transport"),"car_petrol":("🚗","Petrol powered"),"car_diesel":("🚗","Diesel powered"),"car_cng":("🚗","CNG powered"),"other":("⋯","Requires HR review")}
            known = {code for _, codes in groups for code in codes}
            extra = [code for code in factor_map if code not in known and code != "other"]
            if extra: groups.append(("Additional transport", extra))
            groups.append(("Other transport", ["other"]))
            for group,codes in groups:
                codes = [code for code in codes if code in factor_map]
                if not codes: continue
                st.html(f'<div class="emp-group">{escape(group.upper())}</div>')
                for start in range(0,len(codes),3):
                    cols = st.columns(3)
                    for col,code in zip(cols,codes[start:start+3]):
                        icon,hint = hints.get(code,("•","Available transport"))
                        selected = draft["transport"] == code
                        with col, st.container(key=f"modecard_{code}"):
                            if st.button(f"{icon} {transport_label(code)} {'✓' if selected else ''}  \n{hint}", key=f"wizard_mode_{code}", type="primary" if selected else "secondary", width="stretch"):
                                draft["transport"] = code
                                st.rerun()
            if st.button("Continue →", type="primary", disabled=draft["transport"] not in factor_map, width="stretch"):
                move_to(1)
        transport_code = draft["transport"]
        selected_factor = factor_map.get(transport_code)
        basis = selected_factor["basis"] if selected_factor else None
        if step == 1:
            st.subheader("Tell us about your journey")
            st.caption(transport_label(transport_code))
            draft["distance"] = st.number_input("One-way commuting distance (km)", min_value=0.01,max_value=150.0,value=draft["distance"],step=0.5,format="%.2f",key="wizard_distance_input")
            draft["days"] = st.number_input("Commuting days per week",min_value=1,max_value=7,value=draft["days"],step=1,key="wizard_days_input")
            if basis == "vehicle":
                draft["occupants"][transport_code] = st.number_input("Number of people in vehicle",min_value=1,max_value=2 if transport_code == "two_wheeler_petrol" else 7,value=draft["occupants"].get(transport_code,1),step=1,key=f"wizard_occupants_{transport_code}",help="Include yourself in the total.")
            if basis == "none":
                draft["other"] = st.text_area("Describe your mode of transport",value=draft["other"],max_chars=500,key="wizard_other_input",placeholder="Example: Electric company shuttle").strip()
                st.warning("This transport requires manual review. Emissions will not be estimated.")
        one_way_km = draft["distance"]
        days_per_week = draft["days"]
        occupants = draft["occupants"].get(transport_code,1) if basis == "vehicle" else 1
        other_description = draft["other"] if basis == "none" else None
        emissions = None
        if selected_factor:
            try:
                emissions = calculate_emissions(one_way_km=one_way_km, days_per_week=days_per_week, occupants=occupants, kg_per_km=selected_factor["kg_per_km"], basis=basis)
            except ValueError as error:
                st.error(str(error))
        valid = emissions is not None and (basis != "none" or bool(other_description))
        if step == 1:
            left,right = st.columns(2)
            if left.button("← Back",width="stretch"): move_to(0)
            if right.button("Continue →",type="primary",disabled=not valid,width="stretch"): move_to(2)
        if step == 2:
            st.subheader("Review and submit")
            st.write(f"Transport: {transport_label(transport_code)}")
            st.write(f"One-way distance: {one_way_km:.2f} km · {days_per_week} days per week")
            if basis == "vehicle": st.write(f"Vehicle occupants: {occupants}")
            if basis == "none": st.write(f"Transport description: {other_description}")
            st.metric("Weekly travel distance",f"{one_way_km*2*days_per_week:,.2f} km")
            st.caption("Submitting again updates your existing response for this reporting period.")
            if st.button("← Back to details",width="stretch"): move_to(1)
            if st.button(
                "Submit commute details",
                type="primary",
                disabled=not valid,
                width="stretch"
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

                except Exception:

                    st.error(
                        "Unable to save your submission. "
                        "Please try again or contact HR."
                    )
                else:
                    st.session_state["employee_submission_receipt"] = submission.copy()
                    st.rerun()
    with side:
        footprint_panel(emissions, provisional=step == 0)


# =====================================================
# 8. HR WORKSPACE
# =====================================================

elif current_role == "hr":

    # =================================================
    # 9. HR DASHBOARD HEADER
    # =================================================

    subtitles = {"Overview":"Your organisation’s commute performance at a glance.", "Carbon analytics":"Explore emissions and calculation coverage.", "Employee records":"Search and filter submitted commute responses.", "Pending responses":"Monitor employees awaiting submission.", "Needs review":"Inspect responses requiring emission review.", "Reports":"Export sustainability records and summaries.", "Settings":"Administrator account and reporting configuration."}
    heading, action = st.columns([4, 1])
    with heading:
        hero("Sustainability overview" if hr_section == "Overview" else hr_section, subtitles[hr_section], "HR WORKSPACE / " + hr_section.upper())
    with action:
        if st.button("Refresh", icon=":material/refresh:", key="hr_refresh", width="stretch"):
            st.rerun()
    if hr_section == "Settings":
        with st.container(border=True):
            st.subheader("Administrator account")
            st.markdown("**HR Administrator**")
            st.caption("Administrator access · Contact your account administrator for credential changes.")
        with st.container(border=True):
            st.subheader("Reporting configuration")
            st.write(f"Reporting period: {REPORTING_PERIOD}")
            st.write("Working weeks: 48")
            st.write("GHG classification: Scope 3 · Category 7")
            st.caption("Read-only configuration.")
        st.stop()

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

    # =================================================
    # 14. EXECUTIVE OVERVIEW
    # =================================================

    if hr_section == "Overview":
        st.html(f'<div class="hr-hero"><small>EMPLOYEE PARTICIPATION</small><h2>{response_rate:.1f}%</h2><p>{responded_count} of {total_employees} active employees responded</p><div class="hr-track"><span style="width:{max(0,min(response_rate,100)):.2f}%"></span></div></div>')
        cols = st.columns(4)
        for col, label, value in zip(cols, ["Active employees", "Responses received", "Annual footprint", "Pending employees"], [total_employees, responded_count, f"{format_number(annual_tonnes)} t" if annual_tonnes is not None else "N/A", pending_count]):
            col.metric(label, value)
        if unclassified_count > 0:
            st.warning(f"{unclassified_count} response(s) contain unexpected or incomplete emission data.")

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

        st.button("View carbon analytics", icon=":material/arrow_forward:", key="hr_to_analytics", on_click=hr_navigate, args=("Carbon analytics",))

    # =================================================
    # 15. INTERACTIVE ANALYTICS
    # =================================================

    if hr_section == "Carbon analytics":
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


        with st.container(border=True):

            st.markdown(
                "#### Calculated emissions coverage (active workforce)"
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

    if hr_section == 'Employee records':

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
                width="stretch",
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


    if hr_section == 'Pending responses':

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
                width="stretch",
                hide_index=True,
                column_config={
                    "employee_id": "Employee ID",
                    "name": "Employee name",
                    "department": "Department"
                }
            )


    if hr_section == 'Needs review':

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
                width="stretch",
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

    if hr_section == "Reports":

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

st.html(dedent(f"""
    <div class="footer">
        CommuteTrack · Carbon Intelligence Platform
        <br>
        Scope 3 · Category 7 · Employee Commuting
        <br>
        Reporting Period {escape(str(REPORTING_PERIOD))}
    </div>
    """))
