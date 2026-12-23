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

    accent = (
        "#34D399"
        if role == "employee"
        else "#60A5FA"
    )

    glow = (
        "rgba(16, 185, 129, 0.22)"
        if role == "employee"
        else "rgba(59, 130, 246, 0.22)"
    )

    st.html(dedent(f"""
        <style>

        /* ==========================================
           FULL SCREEN ABSTRACT BACKGROUND
        ========================================== */

        .stApp {{
            background:
                radial-gradient(
                    ellipse at 10% 90%,
                    rgba(5, 150, 105, 0.30),
                    transparent 45%
                ),
                radial-gradient(
                    ellipse at 90% 10%,
                    rgba(67, 56, 202, 0.30),
                    transparent 48%
                ),
                radial-gradient(
                    ellipse at 65% 75%,
                    rgba(14, 116, 144, 0.18),
                    transparent 45%
                ),
                linear-gradient(
                    135deg,
                    #030712,
                    #0F172A,
                    #071E23
                ) !important;

            background-size: 180% 180% !important;

            animation: gradientMotion
                18s ease infinite;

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


        /* ==========================================
           HIDE DEFAULT STREAMLIT ELEMENTS
        ========================================== */

        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stSidebarCollapseButton"],
        #MainMenu,
        footer {{

            display: none !important;
        }}


        /* ==========================================
           CENTER LOGIN PAGE
        ========================================== */

        [data-testid="stMain"] {{
            min-height: 100vh;
            min-height: 100dvh;
        }}

        .block-container {{

            width: 100% !important;

            max-width: 440px !important;

            min-height: 100vh !important;
            min-height: 100dvh !important;

            box-sizing: border-box;

            display: flex !important;

            flex-direction: column !important;

            justify-content: center !important;

            margin: auto !important;

            padding: 24px 16px !important;
        }}

        [data-testid="stVerticalBlock"] {{
            gap: 12px !important;
        }}


        /* ==========================================
           GLASSMORPHISM LOGIN CARD
        ========================================== */

        .st-key-login_card {{

            background:
                rgba(15, 23, 42, 0.84) !important;

            border:
                1px solid rgba(
                    148, 163, 184, 0.22
                ) !important;

            border-radius: 24px !important;

            padding: 26px !important;

            backdrop-filter: blur(24px);

            -webkit-backdrop-filter: blur(24px);

            box-shadow:
                0 30px 80px rgba(0, 0, 0, 0.42),
                0 0 45px {glow};

            box-sizing: border-box;
        }}

        .st-key-login_card
        [data-testid="stVerticalBlockBorderWrapper"] {{

            border: none !important;

            background: transparent !important;
        }}


        /* ==========================================
           LOGIN HEADER
        ========================================== */

        .login-heading {{

            text-align: center;

            margin: 0 0 10px 0;

            font-family:
                Inter,
                -apple-system,
                BlinkMacSystemFont,
                "Segoe UI",
                sans-serif;
        }}

        .login-logo {{

            width: 56px;

            height: 56px;

            border-radius: 17px;

            margin: 0 auto 14px auto;

            display: flex;

            align-items: center;

            justify-content: center;

            color: {accent};

            background: {glow};

            border:
                1px solid rgba(
                    255, 255, 255, 0.10
                );

            box-shadow: 0 0 28px {glow};
        }}

        .login-logo svg {{

            width: 28px;

            height: 28px;
        }}

        .login-brand {{

            color: {accent};

            font-size: 10px;

            font-weight: 700;

            letter-spacing: 2.8px;

            margin-bottom: 10px;
        }}

        .login-heading h1 {{

            color: #F8FAFC !important;

            font-size: 28px !important;

            font-weight: 750 !important;

            letter-spacing: -0.9px;

            line-height: 1.2;

            margin: 0 !important;

            padding: 0 !important;
        }}

        .login-heading p {{

            color: #94A3B8 !important;

            font-size: 13px;

            font-weight: 400;

            line-height: 1.6;

            margin: 10px 0 0 0 !important;
        }}


        /* ==========================================
           LOGIN FORM
        ========================================== */

        [data-testid="stForm"] {{

            border: none !important;

            background: transparent !important;

            padding: 0 !important;

            margin: 0 !important;
        }}

        [data-testid="stWidgetLabel"] p {{

            color: #CBD5E1 !important;

            font-weight: 500 !important;

            font-size: 13px !important;
        }}

        [data-testid="stTextInput"] {{

            margin-bottom: 2px;
        }}


        /* ==========================================
           INPUT FIELDS
        ========================================== */

        [data-baseweb="input"] {{

            background: #0B1220 !important;

            border:
                1px solid #334155 !important;

            border-radius: 11px !important;

            min-height: 46px;

            overflow: hidden;
        }}

        [data-baseweb="base-input"] {{

            background: #0B1220 !important;

            border: none !important;
        }}

        [data-testid="stTextInput"] input {{

            background-color: #0B1220 !important;

            color: #F8FAFC !important;

            font-size: 14px !important;

            caret-color: {accent};
        }}

        [data-testid="stTextInput"]
        input::placeholder {{

            color: #64748B !important;

            opacity: 1;
        }}

        [data-baseweb="input"]:focus-within {{

            border-color: {accent} !important;

            box-shadow: 0 0 0 3px {glow};
        }}

        [data-testid="stTextInput"] button {{

            background: #0B1220 !important;

            color: #94A3B8 !important;

            border: none !important;
        }}

        [data-testid="stTextInput"] button:hover {{

            color: {accent} !important;
        }}

        input:-webkit-autofill {{

            -webkit-box-shadow:
                0 0 0 1000px #0B1220 inset !important;

            -webkit-text-fill-color:
                #F8FAFC !important;
        }}


        /* ==========================================
           PRIMARY SIGN IN BUTTON
        ========================================== */

        [data-testid="stFormSubmitButton"] button {{

            background: {accent} !important;

            color: #071A20 !important;

            border: none !important;

            border-radius: 11px !important;

            min-height: 46px;

            font-size: 14px !important;

            font-weight: 700 !important;

            margin-top: 6px;

            transition:
                transform 0.2s ease,
                box-shadow 0.2s ease,
                filter 0.2s ease;
        }}

        [data-testid="stFormSubmitButton"]
        button p {{

            color: #071A20 !important;

            font-weight: 700 !important;
        }}

        [data-testid="stFormSubmitButton"]
        button:hover {{

            filter: brightness(1.08);

            box-shadow: 0 5px 25px {glow};

            transform: translateY(-1px);
        }}

        [data-testid="stFormSubmitButton"]
        button:active {{

            transform: translateY(0);
        }}


        /* ==========================================
           EMPLOYEE / HR SWITCH BUTTON
        ========================================== */

        .stButton > button {{

            background: transparent !important;

            color: {accent} !important;

            border: none !important;

            border-radius: 8px !important;

            min-height: 34px;

            padding: 4px !important;

            font-size: 13px !important;

            font-weight: 500;
        }}

        .stButton > button p {{

            color: {accent} !important;

            font-size: 13px !important;
        }}

        .stButton > button:hover {{

            background:
                rgba(255, 255, 255, 0.04)
                !important;
        }}

        .login-divider {{

            height: 1px;

            background:
                rgba(148, 163, 184, 0.16);

            margin: 4px 0;
        }}


        /* ==========================================
           LOGIN FOOTER
        ========================================== */

        .login-footer {{

            text-align: center;

            color: #94A3B8;

            font-size: 11px;

            line-height: 1.8;

            margin-top: 8px;
        }}

        .login-footer strong {{

            color: #CBD5E1;

            font-weight: 500;
        }}


        /* ==========================================
           ALERT MESSAGES
        ========================================== */

        [data-testid="stAlert"] {{

            border-radius: 10px !important;

            font-size: 13px !important;
        }}


        /* ==========================================
           MOBILE RESPONSIVENESS
        ========================================== */

        @media (max-width: 480px) {{

            .block-container {{

                max-width: 100% !important;

                padding: 18px 16px !important;
            }}

            .st-key-login_card {{

                padding: 20px !important;

                border-radius: 20px !important;
            }}

            .login-heading h1 {{

                font-size: 25px !important;
            }}

            .login-logo {{

                width: 48px;

                height: 48px;
            }}

            .login-heading p {{

                font-size: 12px;
            }}
        }}


        /* ==========================================
           SMALL HEIGHT SCREENS
        ========================================== */

        @media (max-height: 650px) {{

            .block-container {{

                justify-content: flex-start !important;

                padding-top: 18px !important;

                padding-bottom: 18px !important;
            }}

            .st-key-login_card {{

                padding: 18px !important;
            }}

            .login-logo {{

                width: 44px;

                height: 44px;

                margin-bottom: 8px;
            }}
        }}


        /* ==========================================
           ACCESSIBILITY
        ========================================== */

        @media (prefers-reduced-motion: reduce) {{

            .stApp {{

                animation: none !important;
            }}

            * {{

                transition: none !important;
            }}
        }}

        /* Final login layout and input corrections */
        .brand-icon {{
            font-size: 28px;
            line-height: 1;
        }}

        [data-testid="stMainBlockContainer"],
        .block-container {{
            min-height: 100vh !important;
            min-height: 100dvh !important;
            box-sizing: border-box !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: center !important;
            padding: 24px 16px !important;
        }}

        .block-container > [data-testid="stVerticalBlock"] {{
            flex: 0 0 auto !important;
            width: 100%;
        }}

        .st-key-login_card [data-testid="stTextInput"]
        [data-baseweb="input"],
        .st-key-login_card [data-testid="stTextInput"]
        [data-baseweb="input"] > div,
        .st-key-login_card [data-testid="stTextInput"]
        [data-baseweb="base-input"],
        .st-key-login_card [data-testid="stTextInput"] button {{
            background: #0B1220 !important;
            background-color: #0B1220 !important;
        }}

        .st-key-login_card [data-testid="stTextInput"]
        [data-baseweb="input"] {{
            border: 1px solid #334155 !important;
            box-shadow: none !important;
        }}

        .st-key-login_card [data-testid="stTextInput"]
        [data-baseweb="input"]:focus-within {{
            border-color: {accent} !important;
            box-shadow: 0 0 0 3px {glow} !important;
        }}

        .st-key-login_card [data-testid="stTextInput"] button {{
            align-self: stretch !important;
            border: 0 !important;
            box-shadow: none !important;
        }}

        @media (max-height: 700px) {{
            [data-testid="stMainBlockContainer"],
            .block-container {{
                justify-content: flex-start !important;
                padding: 16px !important;
            }}
        }}

        </style>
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
