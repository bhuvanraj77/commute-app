from textwrap import dedent
import re

import streamlit as st
from supabase import create_client


# =====================================================
# AUTHENTICATION SESSION
# =====================================================

def initialize_auth():

    defaults = {
        "authenticated": False,
        "auth_role": None,
        "auth_user_id": None,
        "auth_employee_id": None,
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
# SUPABASE AUTHENTICATION
# =====================================================

def authenticate(email, password):

    # Create a separate client for each login attempt.
    # Do not cache an authenticated client globally.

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
# FULL-SCREEN LOGIN STYLING
# =====================================================

def apply_login_style(role):

    accent = (
        "#34D399"
        if role == "employee"
        else "#60A5FA"
    )

    st.markdown(
        f"""
        <style>

        @import url(
            'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
        );

        .stApp {{
            background:
                radial-gradient(
                    ellipse at 10% 90%,
                    rgba(5, 150, 105, 0.35),
                    transparent 48%
                ),
                radial-gradient(
                    ellipse at 90% 10%,
                    rgba(67, 56, 202, 0.30),
                    transparent 48%
                ),
                radial-gradient(
                    ellipse at 60% 80%,
                    rgba(14, 116, 144, 0.18),
                    transparent 45%
                ),
                linear-gradient(
                    135deg,
                    #030712,
                    #0F172A,
                    #071E23
                );

            background-size: 180% 180%;
            animation: gradientMotion 18s ease infinite;
            min-height: 100vh;
            color: #F8FAFC;
        }}

        @keyframes gradientMotion {{
            0% {{
                background-position: 0% 50%;
            }}
            50% {{
                background-position: 100% 50%;
            }}
            100% {{
                background-position: 0% 50%;
            }}
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        [data-testid="stToolbar"],
        [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stSidebarCollapseButton"],
        #MainMenu,
        footer {{
            display: none !important;
        }}

        .block-container {{
            max-width: 460px !important;
            min-height: 100vh;
            min-height: 100dvh;
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 2rem 1rem !important;
            margin: auto;
        }}

        .login-heading {{
            text-align: center;
            margin-bottom: 22px;
            font-family: 'Inter', sans-serif;
        }}

        .login-logo {{
            width: 64px;
            height: 64px;
            border-radius: 20px;
            margin: 0 auto 20px auto;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(255,255,255,0.12);
            box-shadow: 0 0 30px {accent}22;
        }}

        .login-brand {{
            color: {accent};
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 3px;
            margin-bottom: 14px;
        }}

        .login-heading h1 {{
            font-size: 30px;
            font-weight: 800;
            letter-spacing: -1.2px;
            color: #F8FAFC;
            margin: 0;
            padding: 0;
        }}

        .login-heading p {{
            color: #94A3B8;
            font-size: 13px;
            margin: 10px 0 0 0;
            line-height: 1.6;
        }}

        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 24px !important;
            border-color: rgba(
                148, 163, 184, 0.20
            ) !important;
            background: rgba(15, 23, 42, 0.78);
            backdrop-filter: blur(24px);
            -webkit-backdrop-filter: blur(24px);
            box-shadow:
                0 30px 80px rgba(0,0,0,0.45),
                inset 0 1px 0 rgba(255,255,255,0.04);
        }}

        [data-testid="stVerticalBlockBorderWrapper"]
        > div {{
            padding: 22px !important;
        }}

        [data-testid="stForm"] {{
            border: none;
            padding: 0;
        }}

        [data-testid="stWidgetLabel"] p {{
            color: #CBD5E1;
            font-weight: 500;
            font-size: 13px;
        }}

        [data-baseweb="input"] {{
            background: #0B1220 !important;
            border: 1px solid #334155 !important;
            border-radius: 11px !important;
            min-height: 48px;
        }}

        [data-baseweb="input"]:focus-within {{
            border-color: {accent} !important;
            box-shadow: 0 0 0 3px {accent}18;
        }}

        input {{
            color: #F8FAFC !important;
            font-size: 14px !important;
        }}

        input::placeholder {{
            color: #64748B !important;
        }}

        [data-testid="stFormSubmitButton"] button {{
            background: {accent} !important;
            color: #071A20 !important;
            border: none !important;
            border-radius: 11px !important;
            min-height: 48px;
            font-weight: 700;
            margin-top: 10px;
            transition: all 0.2s ease;
        }}

        [data-testid="stFormSubmitButton"]
        button:hover {{
            filter: brightness(1.10);
            box-shadow: 0 5px 25px {accent}30;
            transform: translateY(-1px);
        }}

        .stButton > button {{
            background: transparent;
            color: {accent};
            border: none;
            font-size: 13px;
            font-weight: 500;
        }}

        .stButton > button:hover {{
            color: #F8FAFC;
            border: none;
        }}

        .login-footer {{
            text-align: center;
            font-size: 11px;
            color: #94A3B8;
            line-height: 1.8;
            margin-top: 12px;
        }}

        @media (max-width: 480px) {{

            .block-container {{
                padding: 1rem !important;
            }}

            [data-testid="stVerticalBlockBorderWrapper"]
            > div {{
                padding: 12px !important;
            }}

            .login-heading h1 {{
                font-size: 25px;
            }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            .stApp {{
                animation: none;
            }}

            * {{
                transition: none !important;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# EMPLOYEE LOGIN PAGE
# =====================================================

def employee_login(database):

    apply_login_style("employee")

    with st.container(border=True):

        st.markdown(
            """
            <div class="login-heading">

                <div class="login-logo">
                    🌿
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
            """,
            unsafe_allow_html=True
        )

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

            if not employee_id or not password:

                st.error(
                    "Enter your employee ID and password."
                )

            elif not re.fullmatch(
                r"[A-Z0-9_-]{1,32}",
                employee_id
            ):

                st.error(
                    "Invalid employee ID or password."
                )

            else:

                try:

                    with st.spinner("Signing in..."):

                        email = (
                            employee_id.lower()
                            + "@"
                            + st.secrets[
                                "EMPLOYEE_AUTH_DOMAIN"
                            ]
                        )

                        # Prevent an HR account from being
                        # accepted through employee login.

                        if email.lower() == str(
                            st.secrets["HR_AUTH_EMAIL"]
                        ).lower():

                            raise ValueError(
                                "Invalid employee account."
                            )

                        user = authenticate(
                            email,
                            password
                        )

                        if user is None:
                            raise ValueError(
                                "Invalid credentials."
                            )

                        result = (
                            database.table("employees")
                            .select("employee_id")
                            .eq("employee_id", employee_id)
                            .eq("is_active", True)
                            .execute()
                        )

                        if not result.data:
                            raise ValueError(
                                "Employee is inactive."
                            )

                    st.session_state.update({
                        "authenticated": True,
                        "auth_role": "employee",
                        "auth_user_id": str(user.id),
                        "auth_employee_id": employee_id,
                        "hr_authenticated": False
                    })

                    st.rerun()

                except Exception:

                    st.error(
                        "Unable to sign in. Check your "
                        "employee ID and password, "
                        "or contact your administrator."
                    )

        st.divider()

        st.button(
            "HR administrator? Sign in here →",
            key="open_hr_login",
            on_click=switch_login,
            args=("hr",),
            use_container_width=True
        )

    show_login_footer()


# =====================================================
# HR LOGIN PAGE
# =====================================================

def hr_login():

    apply_login_style("hr")

    with st.container(border=True):

        st.markdown(
            """
            <div class="login-heading">

                <div class="login-logo">
                    🛡️
                </div>

                <div class="login-brand">
                    COMMUTETRACK ADMIN
                </div>

                <h1>HR Administration</h1>

                <p>
                    Sign in to your secure
                    <br>
                    sustainability workspace.
                </p>

            </div>
            """,
            unsafe_allow_html=True
        )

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

        st.divider()

        st.button(
            "← Back to Employee Login",
            key="open_employee_login",
            on_click=switch_login,
            args=("employee",),
            use_container_width=True
        )

    show_login_footer()


# =====================================================
# LOGIN FOOTER
# =====================================================

def show_login_footer():

    st.markdown(
        """
        <div class="login-footer">

            CommuteTrack © 2026
            <br>

            Sustainable Mobility · Carbon Intelligence
            <br>

            Internship demonstration

        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# APPLICATION ACCESS GATE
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

    # Prevent all dashboard and commute-form code
    # from executing before successful login.

    st.stop()
