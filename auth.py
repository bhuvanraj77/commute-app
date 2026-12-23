import re
from uuid import uuid4
from textwrap import dedent

import streamlit as st
from supabase import create_client


# =====================================================
# 1. AUTHENTICATION SESSION
# =====================================================

def initialize_auth():

    defaults = {
        "authenticated": False,
        "auth_role": None,
        "auth_user_id": None,
        "auth_employee_id": None,
        "hr_authenticated": False,
        "login_page": "employee"
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def logout():

    st.session_state.clear()
    st.rerun()


def switch_login(role):

    st.session_state["login_page"] = role

    st.session_state.pop(
        "employee_login_password", None
    )

    st.session_state.pop(
        "hr_login_password", None
    )


# =====================================================
# 2. SUPABASE AUTHENTICATION
# =====================================================

def authenticate(email, password):

    auth_client = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_AUTH_KEY"]
    )

    response = auth_client.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    if not response.user or not response.session:
        return None

    if (response.user.email or "").lower() != email.lower():
        return None

    return response.user


# =====================================================
# 3. MODERN LOGIN PAGE STYLING
# =====================================================

def apply_login_style(role):
    st.html(dedent("""
    <style>
    .stApp {background:radial-gradient(ellipse at 10% 85%,#D5EDE2,transparent 50%),radial-gradient(ellipse at 90% 10%,#E0F2E9,transparent 45%),#F5F8F7!important;color:#172B26;color-scheme:light;}
    [data-testid="stMain"],[data-testid="stAppViewContainer"] {background:transparent!important;}
    [data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],#MainMenu,footer {display:none!important;}
    .block-container {max-width:1050px!important;min-height:100vh;min-height:100dvh;display:flex;flex-direction:column;justify-content:center;padding:32px 24px!important;margin:auto;box-sizing:border-box;}
    .st-key-login_card {background:#FFFFFF;border:1px solid #DCE8E2;border-radius:24px;padding:clamp(20px,4vw,44px);box-shadow:0 18px 60px #064E3B12;}
    .st-key-login_card [data-testid="stHorizontalBlock"] {align-items:center;gap:32px;}
    .login-story {background:radial-gradient(circle at 90% 10%,#148B68,transparent 55%),#064E3B;border-radius:18px;padding:36px 28px;min-height:430px;display:flex;flex-direction:column;justify-content:center;box-sizing:border-box;color:white;}
    .login-story h2 {color:white!important;font-size:32px;line-height:1.15;letter-spacing:-1px;margin:24px 0 12px;padding:0;}
    .login-story p {color:#D1FAE5!important;font-size:15px;line-height:1.65;}
    .story-brand {font-size:20px;font-weight:750;color:white;}
    .story-art {width:150px;height:150px;margin:24px auto 0;display:block;}
    .story-kicker {font-size:11px;letter-spacing:1.5px;color:#A7F3D0;font-weight:700;margin-top:24px;}
    .login-heading {text-align:left;margin-bottom:16px;}
    .login-logo {width:52px;height:52px;border-radius:14px;background:#DDF3E9;color:#087F5B;display:flex;align-items:center;justify-content:center;margin-bottom:16px;font-size:26px;}
    .login-brand {color:#087F5B;font-size:11px;font-weight:750;letter-spacing:1.6px;margin-bottom:8px;}
    .login-heading h1 {color:#172B26!important;font-size:30px!important;letter-spacing:-1px;margin:0;padding:0;}
    .login-heading p {color:#52665E!important;font-size:14px;line-height:1.6;margin-top:10px;}
    [data-testid="stForm"] {border:none!important;background:transparent!important;padding:0!important;}
    [data-testid="stWidgetLabel"] p {color:#172B26!important;font-weight:600;}
    [data-testid="stTextInput"] [data-baseweb="input"] {background:#fff!important;border:1px solid #DCE8E2!important;border-radius:10px;min-height:46px;box-shadow:none!important;}
    [data-testid="stTextInput"] [data-baseweb="input"]:focus-within {border-color:#087F5B!important;box-shadow:0 0 0 3px #087F5B22!important;}
    [data-testid="stTextInput"] [data-baseweb="base-input"],[data-testid="stTextInput"] [data-baseweb="input"] > div,[data-testid="stTextInput"] input,[data-testid="stTextInput"] button {background:#fff!important;color:#172B26!important;}
    [data-testid="stTextInput"] input {caret-color:#087F5B!important;}
    [data-testid="stTextInput"] input::placeholder {color:#64748B!important;opacity:1;}
    input:-webkit-autofill {-webkit-box-shadow:0 0 0 1000px white inset!important;-webkit-text-fill-color:#172B26!important;}
    [data-testid="stFormSubmitButton"] button {background:#087F5B!important;color:white!important;border:1px solid #087F5B!important;border-radius:10px;min-height:46px;font-weight:700;}
    [data-testid="stFormSubmitButton"] button p {color:white!important;}
    [data-testid="stFormSubmitButton"] button:hover {background:#066649!important;}
    .stButton > button {background:#F5F8F7!important;color:#087F5B!important;border:1px solid #DCE8E2!important;border-radius:10px;min-height:42px;}
    .stButton > button p {color:#087F5B!important;}
    .stButton > button:hover {background:#DDF3E9!important;}
    .login-divider {height:1px;background:#DCE8E2;margin:8px 0;}
    .login-footer {text-align:center;color:#52665E;font-size:12px;line-height:1.7;margin-top:12px;}
    [data-testid="stAlert"] {background:#FFF1F2!important;border:1px solid #FECDD3!important;border-radius:10px;color:#9F1239!important;}
    [data-testid="stAlert"] p,[data-testid="stAlert"] svg {color:#9F1239!important;}
    [data-testid="stSpinner"] p {color:#52665E!important;}
    .stApp {caret-color:transparent;}
    .stApp input,.stApp textarea {caret-color:#087F5B;}
    @media(max-width:700px){.block-container{padding:20px 12px!important;}.st-key-login_card{padding:20px;}.login-story{min-height:auto;padding:22px;}.story-art,.story-kicker{display:none;}.login-story h2{font-size:23px;margin:12px 0;}.st-key-login_card [data-testid="stHorizontalBlock"]{flex-wrap:wrap;gap:20px;}.st-key-login_card [data-testid="stColumn"]{width:100%!important;flex:1 1 100%!important;min-width:0!important;}}
    @media(max-height:650px){.block-container{justify-content:flex-start;}}
    </style>
    """))


def login_story():
    st.html(dedent("""
    <section class="login-story">
      <div class="story-brand">🌿 CommuteTrack</div>
      <svg class="story-art" viewBox="0 0 160 160" aria-hidden="true">
        <circle cx="80" cy="80" r="76" fill="#FFFFFF" opacity=".08"/>
        <circle cx="80" cy="80" r="58" fill="#FFFFFF" opacity=".08"/>
        <path d="M79 130 Q76 75 115 33" stroke="#A7F3D0" stroke-width="4" fill="none"/>
        <path d="M83 92 Q29 96 27 45 Q75 44 83 92" fill="#34D399"/>
        <path d="M91 72 Q89 24 135 20 Q138 65 91 72" fill="#A7F3D0"/>
        <path d="M79 119 Q36 121 37 88 Q73 87 79 119" fill="#6EE7B7"/>
        <path d="M83 111 Q114 75 137 92 Q122 126 83 111" fill="#10B981"/>
      </svg>
      <h2>Every journey makes a difference.</h2>
      <p>Measure your commute. Understand your impact. Build a sustainable workplace.</p>
      <div class="story-kicker">CARBON INTELLIGENCE PLATFORM</div>
    </section>
    """))


# =====================================================
# 4. EMPLOYEE LOGIN HEADER
# =====================================================

def employee_login_header():

    st.html(dedent("""
        <div class="login-heading">
            <div class="login-logo">
                <span class="brand-icon" aria-hidden="true">🌿</span>
            </div>
            <div class="login-brand">
                COMMUTETRACK
            </div>
            <h1>Welcome back</h1>
            <p>
                Sign in to your employee workspace
                <br>
                and track your sustainable commute.
            </p>
        </div>
    """))


# =====================================================
# 5. HR LOGIN HEADER
# =====================================================

def hr_login_header():

    st.html(dedent("""
        <div class="login-heading">
            <div class="login-logo">
                <span class="brand-icon" aria-hidden="true">🛡️</span>
            </div>
            <div class="login-brand">
                COMMUTETRACK ADMIN
            </div>
            <h1>HR Administration</h1>
            <p>
                Sign in to your administration
                <br>
                and sustainability workspace.
            </p>
        </div>
    """))


# =====================================================
# 6. EMPLOYEE LOGIN PAGE
# =====================================================

def employee_login(database):

    apply_login_style("employee")

    with st.container(
        key="login_card",
        border=False
    ):

        story, form = st.columns([1, 1], gap="large")
        with story:
            login_story()
        with form:
            employee_login_header()

            with st.form(
                "employee_login_form",
                clear_on_submit=True
            ):

                employee_id = st.text_input(
                    "Employee ID",
                    placeholder="Enter your employee ID",
                    key="employee_login_id"
                ).strip().upper()

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="employee_login_password"
                )

                submitted = st.form_submit_button(
                    "Sign in →",
                    use_container_width=True
                )

            if submitted:
                attempt = uuid4().hex[:10]
                stage = "form_submitted"
                print(f"[employee-auth {attempt}] {stage}", flush=True)

                if not employee_id or not password:
                    print(f"[employee-auth {attempt}] missing_input", flush=True)

                    st.error(
                        "Enter your employee ID and password."
                    )

                elif not re.fullmatch(
                    r"[A-Z0-9_-]{1,32}",
                    employee_id
                ):

                    print(f"[employee-auth {attempt}] invalid_id_format", flush=True)
                    st.error(
                        "Invalid employee ID or password."
                    )

                else:

                    try:

                        with st.spinner("Signing in..."):

                            stage = "email_mapping"
                            print(f"[employee-auth {attempt}] {stage}", flush=True)
                            email = (
                                employee_id.lower()
                                + "@"
                                + str(
                                    st.secrets[
                                        "EMPLOYEE_AUTH_DOMAIN"
                                    ]
                                )
                            )

                            # HR accounts must not be accepted
                            # through the employee login.

                            if email.lower() == str(
                                st.secrets["HR_AUTH_EMAIL"]
                            ).lower():

                                raise ValueError(
                                    "Invalid employee account."
                                )

                            stage = "auth_client_creation"
                            print(f"[employee-auth {attempt}] {stage}", flush=True)
                            auth_client = create_client(
                                st.secrets["SUPABASE_URL"],
                                st.secrets["SUPABASE_AUTH_KEY"]
                            )
                            stage = "auth_request"
                            print(f"[employee-auth {attempt}] {stage}", flush=True)
                            response = auth_client.auth.sign_in_with_password({
                                "email": email,
                                "password": password
                            })
                            stage = "auth_response"
                            print(f"[employee-auth {attempt}] {stage}", flush=True)
                            user = response.user
                            if not user or not response.session:
                                user = None
                            elif (user.email or "").lower() != email.lower():
                                user = None

                            if user is None:

                                raise ValueError(
                                    "Invalid credentials."
                                )

                            # Verify that the employee exists
                            # and is currently active.

                            stage = "employee_lookup"
                            print(f"[employee-auth {attempt}] {stage}", flush=True)
                            result = (
                                database.table("employees")
                                .select("employee_id")
                                .eq(
                                    "employee_id",
                                    employee_id
                                )
                                .eq("is_active", True)
                                .execute()
                            )

                            if not result.data:

                                raise ValueError(
                                    "Employee is inactive."
                                )

                        stage = "session_creation"
                        print(f"[employee-auth {attempt}] {stage}", flush=True)
                        st.session_state.update({
                            "authenticated": True,
                            "auth_role": "employee",
                            "auth_user_id": str(user.id),
                            "auth_employee_id": employee_id,
                            "hr_authenticated": False
                        })

                        print(f"[employee-auth {attempt}] success", flush=True)
                        st.rerun()

                    except Exception as exc:
                        # Log only allowlisted error codes, never raw exception text.
                        allowed_codes = {
                            "invalid_credentials", "email_not_confirmed",
                            "user_banned", "over_request_rate_limit",
                            "unexpected_failure", "42501", "PGRST301",
                            "PGRST205", "PGRST204", "42P01"
                        }
                        code = getattr(exc, "code", None)
                        safe_code = code if isinstance(code, str) and code in allowed_codes else "unclassified"
                        print(
                            f"[employee-auth {attempt}] failed stage={stage} "
                            f"type={type(exc).__name__} code={safe_code}",
                            flush=True
                        )

                        st.error(
                            "Unable to sign in. Check your "
                            "employee ID and password, "
                            f"or contact your administrator. Reference: {attempt}"
                        )

            st.html(
                '<div class="login-divider"></div>'
            )

            st.button(
                "HR administrator? Sign in here →",
                key="open_hr_login",
                on_click=switch_login,
                args=("hr",),
                use_container_width=True
            )

    show_login_footer()


# =====================================================
# 7. HR LOGIN PAGE
# =====================================================

def hr_login():

    apply_login_style("hr")

    with st.container(
        key="login_card",
        border=False
    ):

        story, form = st.columns([1, 1], gap="large")
        with story:
            login_story()
        with form:
            hr_login_header()

            with st.form(
                "hr_login_form",
                clear_on_submit=True
            ):

                username = st.text_input(
                    "Username",
                    placeholder="Enter HR username",
                    key="hr_login_username"
                ).strip().lower()

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter HR password",
                    key="hr_login_password"
                )

                submitted = st.form_submit_button(
                    "Sign in to dashboard →",
                    use_container_width=True
                )

            if submitted:

                if not username or not password:

                    st.error(
                        "Enter your username and password."
                    )

                else:

                    try:

                        expected_email = str(
                            st.secrets["HR_AUTH_EMAIL"]
                        ).lower()

                        expected_username = (
                            expected_email.split("@")[0]
                        )

                        if username not in (
                            expected_username,
                            expected_email
                        ):

                            raise ValueError(
                                "Invalid credentials."
                            )

                        with st.spinner(
                            "Verifying HR credentials..."
                        ):

                            user = authenticate(
                                expected_email,
                                password
                            )

                        if user is None:

                            raise ValueError(
                                "Invalid credentials."
                            )

                        st.session_state.update({
                            "authenticated": True,
                            "auth_role": "hr",
                            "auth_user_id": str(user.id),
                            "auth_employee_id": None,
                            "hr_authenticated": True
                        })

                        st.rerun()

                    except Exception:

                        st.error(
                            "Unable to sign in. "
                            "Check your username and password."
                        )

            st.html(
                '<div class="login-divider"></div>'
            )

            st.button(
                "← Back to Employee Login",
                key="open_employee_login",
                on_click=switch_login,
                args=("employee",),
                use_container_width=True
            )

    show_login_footer()


# =====================================================
# 8. LOGIN FOOTER
# =====================================================

def show_login_footer():

    st.html(dedent("""
        <div class="login-footer">
            <strong>CommuteTrack © 2026</strong>
            <br>
            Sustainable Mobility · Carbon Intelligence
        </div>
    """))


# =====================================================
# 9. APPLICATION ACCESS GATE
# =====================================================

def require_login(database):

    initialize_auth()

    if st.session_state["authenticated"]:

        if st.session_state["auth_role"] in (
            "employee",
            "hr"
        ):

            return st.session_state["auth_role"]

        logout()

    if st.session_state["login_page"] == "hr":

        hr_login()

    else:

        employee_login(database)

    # Prevent the dashboard and employee commute
    # form from loading before authentication.

    st.stop()
