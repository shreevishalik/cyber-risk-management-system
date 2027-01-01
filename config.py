"""Shared configuration and constants for the Cybersecurity Risk Management System."""

from pathlib import Path

APP_TITLE = "Cybersecurity Risk Assessment & Management System"
COMPANY_NAME = "NovaCart Retail Ltd."
COMPANY_SUMMARY = (
    "Fictional mid-sized online retail company storing customer profiles, "
    "delivery addresses, order histories, support tickets, and payment processor tokens."
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EXPORTS_DIR = BASE_DIR / "exports"
DEFAULT_DB_PATH = DATA_DIR / "risk_register.db"

# Official NIST CSF 2.0 Functions (mapped at Function level; no invented control IDs)
NIST_CSF_FUNCTIONS = (
    "Govern",
    "Identify",
    "Protect",
    "Detect",
    "Respond",
    "Recover",
)

NIST_FUNCTION_DESCRIPTIONS = {
    "Govern": "Set cybersecurity risk management strategy, policies, oversight, and vendor expectations.",
    "Identify": "Understand assets, suppliers, vulnerabilities, and risks facing the organisation.",
    "Protect": "Put safeguards in place to reduce the chance or impact of cybersecurity events.",
    "Detect": "Monitor systems and find potential cybersecurity incidents quickly.",
    "Respond": "Take coordinated action to contain and manage detected incidents.",
    "Recover": "Restore affected systems, data, and operations safely after an incident.",
}

TREATMENT_OPTIONS = (
    "Mitigate",
    "Transfer",
    "Avoid",
    "Accept",
)

STATUS_OPTIONS = (
    "Open",
    "In Progress",
    "Closed",
)

CATEGORY_OPTIONS = (
    "Access Control",
    "Application Security",
    "Availability & Resilience",
    "Cloud Security",
    "Data Protection",
    "Endpoint Security",
    "Governance & Compliance",
    "Incident Response",
    "Malware & Threats",
    "Physical Security",
    "Social Engineering",
    "Third-Party Risk",
)

LEVEL_ORDER = ("High", "Medium", "Low")

# Bold accent colours for badges, charts, and text highlights
LEVEL_COLORS = {
    "High": "#C62828",
    "Medium": "#E68A00",
    "Low": "#2E7D32",
}

# Soft background fills for readable tables, Excel cells, and Word tables
LEVEL_BG_COLORS = {
    "High": "#FADBD8",
    "Medium": "#FDEBD0",
    "Low": "#D5F5E3",
}

LIKELIHOOD_LABELS = {
    1: "Rare",
    2: "Unlikely",
    3: "Possible",
    4: "Likely",
    5: "Almost Certain",
}

IMPACT_LABELS = {
    1: "Negligible",
    2: "Minor",
    3: "Moderate",
    4: "Major",
    5: "Severe",
}

