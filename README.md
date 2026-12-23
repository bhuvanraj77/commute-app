
# 🌿 CommuteTrack — Employee Commute & Carbon Intelligence

An employee commuting and carbon emission tracking platform designed to help organizations measure, monitor and understand the environmental impact of employee transportation.

## Live Application

[Launch CommuteTrack](https://bhuvan-commute-tracker.streamlit.app/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-3FCF8E?logo=supabase&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)

---

## 1. Project Overview

Employee commuting contributes to an organization's indirect greenhouse gas emissions. Collecting transportation information manually through spreadsheets can lead to inconsistent calculations, incomplete submissions and inefficient reporting.

CommuteTrack provides a centralized digital platform for collecting employee commute information, calculating estimated carbon emissions and presenting organization-level sustainability insights.

The platform focuses on employee commuting under Scope 3, Category 7 of greenhouse gas accounting.

This project is developed as an internship and academic demonstration using fictional employee data.

## 2. Project Objectives

- Digitize employee commute data collection.
- Standardize transportation emission calculations.
- Estimate weekly and annual carbon emissions.
- Provide employees with personalized environmental insights.
- Enable HR administrators to monitor participation and emissions.
- Identify pending submissions and transport modes requiring review.
- Generate structured CSV reports.
- Provide a responsive and accessible user experience.

## 3. Key Features

### Employee Portal

- Employee ID and password authentication.
- Personalized employee workspace.
- Three-step commute submission workflow.
- Multiple transportation modes and fuel types.
- Vehicle occupancy-based calculations.
- Weekly, monthly average and annual emission estimates.
- Existing submission updates.
- Personalized lower-carbon transportation suggestions.
- Employee profile and profile picture management.
- Persistent light and dark theme preferences.
- Reduced animation settings.
- Carbon emission display unit preferences.
- Employee password change functionality.
- Responsive desktop and mobile interface.

### HR Administration Portal

- Separate HR authentication.
- Organization-wide sustainability dashboard.
- Employee response tracking.
- Carbon emission analytics.
- Department-wise emission analysis.
- Transportation mode analysis.
- Employee record search and filtering.
- Pending response monitoring.
- Identification of submissions requiring manual review.
- Downloadable CSV reports.
- Reporting period information.

## 4. Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application logic and calculations |
| Streamlit | Interactive web application |
| Supabase | Database and authentication services |
| PostgreSQL | Relational database |
| Pandas | Data processing and reporting |
| Plotly | Interactive charts and analytics |
| Pillow | Profile image processing |
| HTML and CSS | Custom interface styling |
| GitHub | Source code management |
| Streamlit Community Cloud | Application deployment |

## 5. System Architecture

```mermaid
flowchart TD
    E[Employee] --> UI[Streamlit Web Application]
    H[HR Administrator] --> UI
    UI --> AUTH[Authentication Module]
    AUTH --> SA[Supabase Authentication]
    SA --> AUTH
    AUTH --> ROLE{Authorized Role}
    ROLE -->|Employee| EP[Employee Workspace]
    ROLE -->|HR| HR[HR Dashboard]
    EP --> CALC[Carbon Calculation Engine]
    EP --> PREF[Preferences Module]
    CALC --> DB[(Supabase PostgreSQL)]
    PREF --> DB
    EP --> DB
    HR --> DB
    HR --> ANALYTICS[Pandas and Plotly Analytics]
    ANALYTICS --> REPORT[CSV Reports]
```

The application follows a modular architecture that separates authentication, emission calculations, preference management and presentation logic.

## 6. Project Structure

```text
commute-app/
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── auth.py
├── calc.py
├── preferences.py
├── requirements.txt
├── .gitignore
└── README.md
```

| File | Responsibility |
|------|----------------|
| app.py | Employee portal, HR dashboard and application workflows |
| auth.py | Authentication, role handling and session management |
| calc.py | Carbon emission calculation engine |
| preferences.py | Employee preferences and profile image processing |
| requirements.txt | Python dependencies |
| config.toml | Streamlit appearance and application configuration |
| .gitignore | Exclusion of sensitive and unnecessary local files |
| README.md | Project documentation |

## 7. Database Design

The application uses Supabase PostgreSQL for persistent data storage.

| Table | Purpose |
|-------|---------|
| employees | Employee identification, department and active status |
| emission_factors | Transportation-specific emission factors |
| commute_submissions | Employee commute information and calculated emissions |
| employee_preferences | User-specific appearance and profile preferences |

### Entity Relationship Diagram

```mermaid
erDiagram
    EMPLOYEES ||--o{ COMMUTE_SUBMISSIONS : submits
    EMISSION_FACTORS ||--o{ COMMUTE_SUBMISSIONS : determines
    AUTH_USERS ||--o| EMPLOYEE_PREFERENCES : owns

    EMPLOYEES {
        string employee_id PK
        string name
        string department
        boolean is_active
    }

    EMISSION_FACTORS {
        string transport_code PK
        string mode
        string fuel
        decimal kg_per_km
        string basis
    }

    COMMUTE_SUBMISSIONS {
        string id PK
        string employee_id FK
        string transport_code FK
        string period
        decimal one_way_km
        int days_per_week
        int occupants
        string other_description
        decimal weekly_kg
        decimal annual_kg
        string status
        timestamp submitted_at
    }

    AUTH_USERS {
        uuid id PK
        string email
    }

    EMPLOYEE_PREFERENCES {
        uuid user_id
        string theme
        boolean reduce_motion
        string impact_unit
        string avatar
    }
```

This diagram represents the logical data model. AUTH_USERS represents the user accounts managed by Supabase Authentication.

A unique employee and reporting period combination prevents duplicate commute submissions for the same reporting period.

## 8. Carbon Emission Methodology

The calculation engine estimates emissions using commuting distance, frequency, transportation emission factors and vehicle occupancy.

### Weekly Travel Distance

```text
Weekly Distance = One-Way Distance × 2 × Commuting Days
```

### Vehicle-Based Emissions

```text
Weekly Emissions =
(Weekly Distance × Emission Factor) / Vehicle Occupants
```

### Passenger-Based Emissions

```text
Weekly Emissions =
Weekly Distance × Passenger Emission Factor
```

### Annual Emissions

```text
Annual Emissions = Weekly Emissions × 48
```

### Monthly Average Emissions

```text
Monthly Average = Annual Emissions / 12
```

### Conversion to Tonnes

```text
Tonnes CO2e = Kilograms CO2e / 1000
```

### Calculation Assumptions

- A return journey is included for every commuting day.
- The reporting year contains 48 assumed working weeks.
- The reported commuting pattern is assumed to remain consistent.
- Vehicle emissions are allocated equally among occupants.
- Passenger-based emission factors are not divided by occupancy.
- Walking and cycling are assigned zero operational transport emissions.
- Unlisted transportation modes require manual review.
- Final weekly and annual results are rounded to three decimal places.
- Annual emissions are calculated before rounding weekly emissions.

The 48-week assumption is a project-specific modeling decision rather than a universal greenhouse gas accounting requirement.

## 9. Supported Transportation Modes

| Transportation Mode | Factor (kg CO2e/km) | Calculation Basis |
|---------------------|--------------------:|-------------------|
| Petrol Car | 0.20751 | Vehicle |
| Diesel Car | 0.21411 | Vehicle |
| CNG Car | 0.20905 | Vehicle |
| Petrol Two-Wheeler | 0.14323 | Vehicle |
| Cab / Auto | 0.18558 | Passenger |
| Bus | 0.12800 | Passenger |
| Metro | 0.02870 | Passenger |
| Train | 0.03989 | Passenger |
| Walking / Cycling | 0.00000 | Zero |
| Other | Not assigned | Manual review |

These are the configured project emission factors. Their source, geographical applicability, reporting year and accounting boundaries should be validated before using the platform for formal corporate greenhouse gas reporting.

## 10. Example Calculation

Consider an employee commuting by petrol car:

- One-way distance: 10 km
- Commuting days: 5 days per week
- Vehicle occupants: 1
- Emission factor: 0.20751 kg CO2e/km

```text
Weekly Distance = 10 × 2 × 5
                = 100 km

Weekly Emissions = 100 × 0.20751
                 = 20.751 kg CO2e

Annual Emissions = 20.751 × 48
                 = 996.048 kg CO2e

Annual Emissions = 0.996048 tonnes CO2e
```

## 11. Application Workflow

### Employee Workflow

1. Sign in using employee credentials.
2. Access the employee workspace.
3. Select a transportation mode.
4. Enter commuting distance and frequency.
5. Provide vehicle occupancy where applicable.
6. Review the estimated carbon footprint.
7. Submit commute information.
8. View personal environmental insights.

### HR Workflow

1. Sign in using authorized HR credentials.
2. Access the administration dashboard.
3. Monitor employee participation.
4. Analyze calculated carbon emissions.
5. Review department and transport statistics.
6. Identify pending and unlisted transport submissions.
7. Download CSV reports.

## 12. Security Implementation

The application includes the following security controls:

- Supabase email and password authentication.
- Separate employee and HR application roles.
- Active employee verification.
- Server-side authentication checks.
- Employee-specific data filtering.
- Row Level Security enabled on application tables.
- Restricted direct table grants for public application roles.
- Server-side storage of API credentials.
- Password input masking.
- Input validation.
- Session state clearing during logout.
- Spreadsheet formula injection risk mitigation in CSV exports.
- Profile image format, size and dimension validation.
- Sensitive configuration exclusion through Git ignore rules.

The application currently uses a privileged server-side database client. Consequently, employee data isolation also depends on application-level authorization and query filtering.

This implementation is intended for academic demonstration and is not represented as a production-certified security system.

## 13. Installation and Setup

### Prerequisites

- Python
- Git
- Supabase project
- Configured database tables
- Supabase Authentication accounts

### Clone the Repository

```bash
git clone https://github.com/bhuvanraj77/commute-app.git
cd commute-app
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Secrets

Create a local file named:

```text
.streamlit/secrets.toml
```

Add the following configuration using your own project values:

```toml
SUPABASE_URL = "YOUR_SUPABASE_PROJECT_URL"
SUPABASE_KEY = "YOUR_SERVER_SIDE_SECRET_KEY"
SUPABASE_AUTH_KEY = "YOUR_PUBLISHABLE_KEY"
EMPLOYEE_AUTH_DOMAIN = "YOUR_EMPLOYEE_AUTH_DOMAIN"
HR_AUTH_EMAIL = "YOUR_HR_AUTH_EMAIL"
```

Never commit actual API keys, account passwords or secrets to GitHub.

The Supabase database tables, emission factors, permissions and authentication accounts must be configured before running the application.

### Run the Application

```bash
streamlit run app.py
```

Open the local application URL displayed in the terminal.

## 14. Cloud Deployment

The application is deployed using Streamlit Community Cloud.

Deployment configuration:

- Repository: bhuvanraj77/commute-app
- Branch: main
- Entry point: app.py
- Dependencies: requirements.txt
- Database: Supabase PostgreSQL
- Authentication: Supabase Auth

Application credentials are configured through Streamlit Cloud Secrets rather than committed source files.

## 15. Testing and Validation

The following scenarios were manually tested during development:

| Test Scenario | Result |
|---------------|--------|
| Valid employee authentication | Passed |
| Valid HR authentication | Passed |
| Employee commute submission | Passed |
| Existing submission update | Passed |
| Vehicle occupancy calculation | Passed |
| Passenger-based calculation | Passed |
| Zero-emission transportation | Passed |
| Unlisted transportation handling | Passed |
| Duplicate submission prevention | Passed |
| HR dashboard functionality | Passed |
| CSV report downloads | Passed |
| Employee data isolation | Passed |
| HR access restriction | Passed |
| Logout and protected page access | Passed |
| Desktop interface | Passed |
| Mobile interface | Passed |

These results represent manual functional testing during project development, not independent security certification or automated test coverage.

## 16. Current Limitations

- Annual estimates depend on a consistent commuting pattern.
- The current implementation uses a fixed reporting period.
- Emission factors require source and applicability verification for formal reporting.
- Unlisted transport submissions are flagged for review; a dedicated review resolution workflow is not implemented.
- Advanced session expiration and inactivity management are not implemented.
- Database operations depend on privileged backend access and application-level authorization.
- Dependency versions are not currently pinned.
- The demonstration uses fictional employee data.

## 17. Future Enhancements

- Multi-year reporting and historical comparisons.
- Multi-modal commute tracking.
- Automated emission factor updates with source references.
- Advanced session management.
- Database-level employee authorization.
- Automated testing and continuous integration.
- HR manual review resolution workflow.
- Employee sustainability goals and progress tracking.
- Organization-specific reporting configuration.
- Integration with enterprise employee management systems.

## 18. Developer

**Bhuvan Raj R**

B.Tech — Computer Science and Engineering  
Dayananda Sagar University, Bengaluru

GitHub: [bhuvanraj77](https://github.com/bhuvanraj77)

## 19. Disclaimer

CommuteTrack is an academic and internship demonstration project. Its carbon emission estimates are based on configured emission factors and stated assumptions.

The application should not be treated as an independently verified greenhouse gas inventory, certified environmental reporting platform or production-ready enterprise security system.

---

**CommuteTrack — Measure your commute. Understand your impact. Build a sustainable workplace.**
