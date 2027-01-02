"""Dark Crimson cybersecurity design system for RiskMiden.

Pure presentation layer: zero database, scoring, or export logic lives here.
All dynamic text passed into HTML helpers is escaped via html.escape().
"""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

BRAND_NAME = "RiskMiden"
BRAND_TAGLINE = "CYBER RISK MANAGEMENT"

CRIMSON_COLORS = {
    "bg": "#0B0204",
    "sidebar": "#0D0406",
    "card": "#14080B",
    "card_alt": "#1A0B0F",
    "border": "rgba(255, 255, 255, 0.09)",
    "border_crimson": "rgba(225, 29, 46, 0.34)",
    "accent": "#E11D2E",
    "accent_bright": "#FF3B4D",
    "text": "#FFFFFF",
    "body": "#B8B3B8",
    "muted": "#8F888E",
    "grid": "rgba(255, 255, 255, 0.06)",
    "High": {
        "hex": "#FF4D5E",
        "bg": "rgba(225, 29, 46, 0.16)",
        "border": "rgba(255, 77, 94, 0.45)",
        "cell": "rgba(225, 29, 46, 0.24)",
    },
    "Medium": {
        "hex": "#FFB020",
        "bg": "rgba(255, 176, 32, 0.14)",
        "border": "rgba(255, 176, 32, 0.45)",
        "cell": "rgba(255, 176, 32, 0.20)",
    },
    "Low": {
        "hex": "#34D399",
        "bg": "rgba(52, 211, 153, 0.13)",
        "border": "rgba(52, 211, 153, 0.42)",
        "cell": "rgba(52, 211, 153, 0.16)",
    },
}

STATUS_COLORS = {
    "Open": {
        "hex": "#FF6B7A",
        "bg": "rgba(225, 29, 46, 0.14)",
        "border": "rgba(255, 77, 94, 0.40)",
    },
    "In Progress": {
        "hex": "#FBBF24",
        "bg": "rgba(251, 191, 36, 0.13)",
        "border": "rgba(251, 191, 36, 0.40)",
    },
    "Closed": {
        "hex": "#34D399",
        "bg": "rgba(52, 211, 153, 0.13)",
        "border": "rgba(52, 211, 153, 0.40)",
    },
}

# Original hexagonal shield-node logo SVG (no external assets)
LOGO_SVG = (
    '<svg width="32" height="32" viewBox="0 0 36 36" fill="none" aria-hidden="true">'
    '<path d="M18 3L31 9.2V18.6C31 25.4 25.5 30.8 18 33C10.5 30.8 5 25.4 5 18.6V9.2L18 3Z" '
    'fill="rgba(225,29,46,0.16)" stroke="#E11D2E" stroke-width="2"/>'
    '<path d="M18 9L25 12.4V18.2C25 22.4 22.1 25.5 18 26.8C13.9 25.5 11 22.4 11 18.2V12.4L18 9Z" '
    'fill="rgba(225,29,46,0.28)" stroke="rgba(255,255,255,0.65)" stroke-width="1"/>'
    '<circle cx="18" cy="18" r="2.8" fill="#FFFFFF"/>'
    '</svg>'
)

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --nr-bg: #0B0204;
    --nr-card: #14080B;
    --nr-card-alt: #1A0B0F;
    --nr-accent: #E11D2E;
    --nr-accent-bright: #FF3B4D;
    --nr-border: rgba(255, 255, 255, 0.09);
    --nr-border-red: rgba(225, 29, 46, 0.36);
    --nr-text: #FFFFFF;
    --nr-body: #B8B3B8;
    --nr-muted: #8F888E;
    --font-display: 'Space Grotesk', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    --font-body: 'Manrope', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

html, body, [class*="css"] {
    font-family: var(--font-body);
    color: var(--nr-text);
    -webkit-font-smoothing: antialiased;
}

.stApp {
    background-color: var(--nr-bg);
    background-image:
        radial-gradient(ellipse 65% 42% at 52% -6%, rgba(225, 29, 46, 0.14), transparent 72%),
        radial-gradient(ellipse 50% 45% at 88% 35%, rgba(160, 12, 28, 0.10), transparent 70%);
    background-attachment: fixed;
}

[data-testid="stDeployButton"],
#MainMenu {
    visibility: hidden;
}
header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Keyframes (gentle only) */
@keyframes nrFadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes nrGlowPulse {
    0%, 100% { opacity: 0.72; transform: translate(-50%, -50%) scale(1); }
    50% { opacity: 1; transform: translate(-50%, -50%) scale(1.06); }
}
@keyframes nrFloatA {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-7px); }
}
@keyframes nrFloatB {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-5px); }
}

/* Inner pages spacing */
.block-container {
    padding-top: 1.9rem !important;
    padding-bottom: 3rem !important;
    max-width: 1320px;
}

/* Sidebar (visible on inner pages) */
section[data-testid="stSidebar"] {
    background-color: #0D0406;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255, 255, 255, 0.08) !important;
    margin: 0.9rem 0 !important;
}
section[data-testid="stSidebar"] .stCaption {
    font-family: var(--font-display) !important;
    font-size: 0.68rem !important;
    letter-spacing: 0.12em !important;
    color: #8F888E !important;
}
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    justify-content: flex-start !important;
    gap: 0.55rem;
    border-radius: 7px !important;
    padding: 0.55rem 0.85rem !important;
    font-family: var(--font-body) !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    transition: all 0.18s ease !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid transparent !important;
    color: #B8B3B8 !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background: rgba(225, 29, 46, 0.10) !important;
    border-color: rgba(225, 29, 46, 0.28) !important;
    color: #FFFFFF !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: linear-gradient(90deg, rgba(225, 29, 46, 0.24) 0%, rgba(225, 29, 46, 0.06) 100%) !important;
    border: 1px solid rgba(225, 29, 46, 0.45) !important;
    border-left: 3px solid #E11D2E !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    box-shadow: 0 0 18px rgba(225, 29, 46, 0.16) !important;
}
section[data-testid="stSidebar"] details {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 7px;
}

/* Sidebar brand */
.nr-side-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.2rem 0 0.3rem 0;
}
.nr-side-name {
    font-family: var(--font-display);
    font-size: 1rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.01em;
    line-height: 1.1;
}
.nr-side-sub {
    font-size: 0.63rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: #E11D2E;
    margin-top: 0.12rem;
}

/* Inner page headers */
.nr-page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-bottom: 1rem;
    margin-bottom: 1.35rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.09);
    gap: 1rem;
    flex-wrap: wrap;
}
.nr-eyebrow {
    font-family: var(--font-display);
    font-size: 0.70rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #E11D2E;
    margin-bottom: 0.25rem;
}
.nr-page-title {
    font-family: var(--font-display);
    font-size: 1.75rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.025em;
    line-height: 1.15;
    margin: 0;
}
.nr-page-sub {
    font-size: 0.9rem;
    color: #B8B3B8;
    margin-top: 0.3rem;
}
.nr-org-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    font-family: var(--font-display);
    font-size: 0.73rem;
    color: #E5E0E2;
    background: #14080B;
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 999px;
    padding: 0.34rem 0.85rem;
    white-space: nowrap;
}
.nr-org-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #E11D2E;
    box-shadow: 0 0 8px rgba(225, 29, 46, 0.8);
}

/* Main area buttons */
.stMain .stButton > button[kind="primary"],
.stMain .stDownloadButton > button[kind="primary"] {
    background: #E11D2E !important;
    color: #FFFFFF !important;
    border: 1px solid #E11D2E !important;
    border-radius: 7px !important;
    font-family: var(--font-display) !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.25rem !important;
    box-shadow: 0 6px 24px rgba(225, 29, 46, 0.30) !important;
    transition: all 0.2s ease !important;
}
.stMain .stButton > button[kind="primary"]:hover,
.stMain .stDownloadButton > button[kind="primary"]:hover {
    background: #F4283A !important;
    border-color: #F4283A !important;
    box-shadow: 0 8px 32px rgba(225, 29, 46, 0.48) !important;
    transform: translateY(-1px);
}
.stMain .stButton > button[kind="secondary"] {
    background: #180B0E !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.16) !important;
    border-radius: 7px !important;
    font-family: var(--font-display) !important;
    font-size: 0.84rem !important;
    transition: all 0.18s ease !important;
}
.stMain .stButton > button[kind="secondary"]:hover {
    border-color: rgba(225, 29, 46, 0.55) !important;
    box-shadow: 0 0 18px rgba(225, 29, 46, 0.18) !important;
}

/* Inner KPI cards (calmer crimson styling) */
.nr-kpi-grid-5 {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 0.9rem;
    margin-bottom: 1.35rem;
}
.nr-kpi-grid-4 {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.9rem;
    margin-bottom: 1.25rem;
}
@media (max-width: 1080px) {
    .nr-kpi-grid-5 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .nr-kpi-grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 560px) {
    .nr-kpi-grid-5,
    .nr-kpi-grid-4 { grid-template-columns: 1fr; }
}
.nr-kpi-card {
    background: #14080B;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 10px;
    padding: 1.05rem 1.15rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
}
.nr-kpi-card::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: #E11D2E;
}
.nr-kpi-card:hover {
    transform: translateY(-2px);
    border-color: rgba(255, 255, 255, 0.18);
}
.nr-kpi-card.crimson::before { background: #E11D2E; }
.nr-kpi-card.crimson:hover { box-shadow: 0 8px 26px rgba(225, 29, 46, 0.14); }
.nr-kpi-card.high::before { background: #FF4D5E; }
.nr-kpi-card.high .nr-kpi-value { color: #FF7582; }
.nr-kpi-card.high:hover { border-color: rgba(255, 77, 94, 0.45); }
.nr-kpi-card.medium::before { background: #FFB020; }
.nr-kpi-card.medium .nr-kpi-value { color: #FFC454; }
.nr-kpi-card.medium:hover { border-color: rgba(255, 176, 32, 0.45); }
.nr-kpi-card.low::before { background: #34D399; }
.nr-kpi-card.low .nr-kpi-value { color: #5CE4B2; }
.nr-kpi-card.low:hover { border-color: rgba(52, 211, 153, 0.45); }
.nr-kpi-label {
    font-family: var(--font-display);
    font-size: 0.70rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #9C9499;
    margin-bottom: 0.4rem;
}
.nr-kpi-value {
    font-family: var(--font-display);
    font-size: 1.9rem;
    font-weight: 700;
    color: #FFFFFF;
    font-variant-numeric: tabular-nums;
    line-height: 1.05;
}
.nr-kpi-meta {
    font-size: 0.79rem;
    color: #A59EA3;
    margin-top: 0.4rem;
}

/* Section labels */
.nr-section-title {
    font-family: var(--font-display);
    font-size: 1.02rem;
    font-weight: 600;
    color: #FFFFFF;
    letter-spacing: -0.01em;
    margin: 0.25rem 0 0.15rem 0;
}
.nr-section-desc {
    font-size: 0.84rem;
    color: #A59EA3;
    margin-bottom: 0.7rem;
}

/* Semantic pill badges (always with text label) */
.nr-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    padding: 0.22rem 0.64rem;
    border-radius: 999px;
    font-family: var(--font-display);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    white-space: nowrap;
    border: 1px solid transparent;
}
.nr-badge-dot {
    width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0;
}
.nr-badge-high {
    color: #FF828E; background: rgba(225, 29, 46, 0.18); border-color: rgba(255, 77, 94, 0.48);
}
.nr-badge-high .nr-badge-dot { background: #FF4D5E; }
.nr-badge-medium {
    color: #FFC961; background: rgba(255, 176, 32, 0.15); border-color: rgba(255, 176, 32, 0.45);
}
.nr-badge-medium .nr-badge-dot { background: #FFB020; }
.nr-badge-low {
    color: #63E6B5; background: rgba(52, 211, 153, 0.14); border-color: rgba(52, 211, 153, 0.42);
}
.nr-badge-low .nr-badge-dot { background: #34D399; }
.nr-status-open {
    color: #FF8C97; background: rgba(225, 29, 46, 0.14); border-color: rgba(255, 77, 94, 0.40);
}
.nr-status-open .nr-badge-dot { background: #FF4D5E; }
.nr-status-in-progress {
    color: #FCD34D; background: rgba(251, 191, 36, 0.14); border-color: rgba(251, 191, 36, 0.40);
}
.nr-status-in-progress .nr-badge-dot { background: #FBBF24; }
.nr-status-closed {
    color: #63E6B5; background: rgba(52, 211, 153, 0.14); border-color: rgba(52, 211, 153, 0.40);
}
.nr-status-closed .nr-badge-dot { background: #34D399; }

/* Surfaces & charts */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #14080B;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    border-radius: 11px !important;
}
div[data-testid="stPlotlyChart"] {
    background: #14080B;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 11px;
    padding: 0.45rem 0.65rem 0.2rem 0.65rem;
}
[data-testid="stDataFrame"] {
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 11px;
    overflow: hidden;
    background: #14080B;
}

/* Inputs & tabs */
div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > textarea,
div[data-baseweb="select"] > div {
    background-color: #0E0507 !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
    border-radius: 7px !important;
    color: #FFFFFF !important;
}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="textarea"] > textarea:focus,
div[data-baseweb="select"] > div:focus-within {
    border-color: rgba(225, 29, 46, 0.65) !important;
    box-shadow: 0 0 0 1px rgba(225, 29, 46, 0.28) !important;
}
span[data-baseweb="tag"] {
    background-color: rgba(225, 29, 46, 0.18) !important;
    border: 1px solid rgba(225, 29, 46, 0.40) !important;
    color: #FFFFFF !important;
}
button[data-baseweb="tab"] {
    font-family: var(--font-display) !important;
    font-size: 0.85rem !important;
    color: #9C9499 !important;
    padding: 0.58rem 1rem !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}
div[data-baseweb="tab-highlight"] {
    background-color: #E11D2E !important;
}

/* Detail metadata & preview pills */
.nr-detail-meta {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.9rem;
    padding: 0.95rem 0;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    margin: 0.85rem 0;
}
@media (max-width: 768px) {
    .nr-detail-meta { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.nr-meta-key {
    font-family: var(--font-display);
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: #8F888E;
    margin-bottom: 0.2rem;
}
.nr-meta-val {
    font-size: 0.88rem;
    font-weight: 500;
    color: #FFFFFF;
}
.nr-score-preview {
    background: #0E0507;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 8px;
    padding: 0.7rem 0.9rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 0.35rem 0 0.85rem 0;
    font-size: 0.85rem;
    color: #B8B3B8;
}
.nr-score-preview strong {
    font-family: var(--font-display);
    color: #FFFFFF;
}

/* Export deliverable cards */
.nr-file-tag {
    display: inline-block;
    font-family: var(--font-display);
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    padding: 0.2rem 0.58rem;
    border-radius: 4px;
    background: rgba(225, 29, 46, 0.16);
    border: 1px solid rgba(225, 29, 46, 0.40);
    color: #FF6B7A;
    margin-bottom: 0.55rem;
}
.nr-file-spec {
    list-style: none;
    padding: 0;
    margin: 0.7rem 0 1.15rem 0;
}
.nr-file-spec li {
    font-size: 0.86rem;
    color: #C8C2C7;
    padding: 0.34rem 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}
.nr-file-spec li:last-child { border-bottom: none; }

hr {
    border-color: rgba(255, 255, 255, 0.08) !important;
    margin: 1.25rem 0 !important;
}

/* Full-bleed Landing Page Styles */
.nr-landing-shell {
    width: 100%;
    max-width: 1360px;
    margin: 0 auto;
    padding: 0 2rem 3rem 2rem;
    box-sizing: border-box;
}
.nr-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1.3rem 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    gap: 1rem;
    flex-wrap: wrap;
    position: relative;
    z-index: 20;
    animation: nrFadeUp 0.65s ease both;
}
.nr-topbar-brand {
    display: flex;
    align-items: center;
    gap: 0.68rem;
    text-decoration: none !important;
}
.nr-topbar-name {
    font-family: var(--font-display);
    font-size: 1.12rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.02em;
    line-height: 1.05;
}
.nr-topbar-tag {
    font-family: var(--font-display);
    font-size: 0.58rem;
    font-weight: 600;
    letter-spacing: 0.16em;
    color: #B8B3B8;
    margin-top: 0.14rem;
}
.nr-topbar-links {
    display: flex;
    align-items: center;
    gap: 1.85rem;
    flex-wrap: wrap;
}
.nr-topbar-links a {
    color: #C9C3C8 !important;
    text-decoration: none !important;
    font-family: var(--font-body);
    font-size: 0.9rem;
    font-weight: 500;
    transition: color 0.18s ease;
    position: relative;
}
.nr-topbar-links a:hover {
    color: #FFFFFF !important;
}
.nr-topbar-links a::after {
    content: "";
    position: absolute;
    left: 0; bottom: -5px;
    width: 0; height: 1.5px;
    background: #E11D2E;
    transition: width 0.2s ease;
}
.nr-topbar-links a:hover::after {
    width: 100%;
}
.nr-topbar-cta {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.58rem 1.18rem;
    border-radius: 6px;
    border: 1px solid rgba(225, 29, 46, 0.72);
    background: rgba(225, 29, 46, 0.08);
    color: #FFFFFF !important;
    text-decoration: none !important;
    font-family: var(--font-display);
    font-size: 0.84rem;
    font-weight: 600;
    transition: all 0.22s ease;
}
.nr-topbar-cta:hover {
    background: #E11D2E;
    border-color: #E11D2E;
    box-shadow: 0 0 26px rgba(225, 29, 46, 0.45);
    transform: translateY(-1px);
}

/* Layered Hero Stage */
.nr-hero-stage {
    position: relative;
    min-height: 76vh;
    display: grid;
    grid-template-columns: 1.05fr 1.15fr 0.78fr;
    align-items: center;
    overflow: hidden;
    padding: 2rem 0 1.5rem 0;
    isolation: isolate;
}
.nr-hero-grid-bg {
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(rgba(255, 255, 255, 0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.025) 1px, transparent 1px);
    background-size: 46px 46px;
    mask-image: radial-gradient(ellipse 85% 85% at 50% 45%, #000 35%, transparent 100%);
    -webkit-mask-image: radial-gradient(ellipse 85% 85% at 50% 45%, #000 35%, transparent 100%);
    z-index: 0;
    pointer-events: none;
}
.nr-hero-glow {
    position: absolute;
    left: 53%;
    top: 48%;
    width: 660px;
    height: 660px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(225, 29, 46, 0.32) 0%, rgba(155, 12, 28, 0.14) 38%, transparent 70%);
    transform: translate(-50%, -50%);
    animation: nrGlowPulse 6.5s ease-in-out infinite;
    z-index: 1;
    pointer-events: none;
}
.nr-world-map {
    position: absolute;
    left: 38%;
    bottom: 6%;
    width: 560px;
    max-width: 70%;
    opacity: 0.36;
    z-index: 1;
    pointer-events: none;
}
.nr-watermark {
    position: absolute;
    left: 50%;
    top: 40%;
    transform: translate(-44%, -50%);
    font-family: var(--font-display);
    font-size: clamp(6rem, 16.5vw, 15.8rem);
    font-weight: 700;
    letter-spacing: 0.02em;
    line-height: 0.85;
    color: rgba(225, 29, 46, 0.24);
    background: linear-gradient(180deg, rgba(225, 29, 46, 0.42) 0%, rgba(110, 12, 24, 0.10) 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    user-select: none;
    white-space: nowrap;
    z-index: 2;
    pointer-events: none;
}
.nr-hero-left {
    position: relative;
    z-index: 5;
    padding-right: 1rem;
    animation: nrFadeUp 0.75s ease 0.08s both;
}
.nr-hero-headline {
    font-family: var(--font-display);
    font-size: clamp(2.8rem, 5.2vw, 4.5rem);
    font-weight: 700;
    line-height: 1.02;
    letter-spacing: -0.03em;
    color: #FFFFFF;
    margin: 0 0 0.75rem 0;
}
.nr-hero-sub {
    font-family: var(--font-display);
    font-size: clamp(1.15rem, 1.9vw, 1.55rem);
    font-weight: 600;
    color: #E11D2E;
    margin: 0 0 0.85rem 0;
    letter-spacing: -0.01em;
}
.nr-hero-copy {
    font-size: 0.98rem;
    line-height: 1.62;
    color: #B8B3B8;
    max-width: 410px;
    margin: 0 0 1.65rem 0;
}
.nr-hero-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.9rem 1.8rem;
    border-radius: 7px;
    background: #E11D2E;
    color: #FFFFFF !important;
    text-decoration: none !important;
    font-family: var(--font-display);
    font-size: 0.96rem;
    font-weight: 600;
    letter-spacing: 0.01em;
    box-shadow: 0 10px 32px rgba(225, 29, 46, 0.42);
    transition: all 0.22s ease;
}
.nr-hero-btn:hover {
    background: #F72B3D;
    box-shadow: 0 14px 42px rgba(225, 29, 46, 0.62);
    transform: translateY(-2px);
}
.nr-hero-figure-wrap {
    position: relative;
    z-index: 3;
    display: flex;
    align-items: flex-end;
    justify-content: center;
    min-height: 500px;
    animation: nrFadeUp 0.9s ease 0.14s both;
}
.nr-hero-figure {
    width: 100%;
    max-width: 440px;
    height: auto;
    display: block;
    object-fit: contain;
    mix-blend-mode: normal;
    mask-image: linear-gradient(to bottom, #000 82%, transparent 100%);
    -webkit-mask-image: linear-gradient(to bottom, #000 82%, transparent 100%);
    filter: drop-shadow(0 0 36px rgba(225, 29, 46, 0.28)) contrast(1.04) saturate(1.06);
    transform: translateY(12px);
}
.nr-hero-right {
    position: relative;
    z-index: 5;
    display: flex;
    flex-direction: column;
    gap: 1rem;
    align-items: flex-end;
    animation: nrFadeUp 0.85s ease 0.22s both;
}
.nr-glass-card {
    width: 100%;
    max-width: 245px;
    background: rgba(24, 10, 14, 0.58);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(255, 255, 255, 0.13);
    border-radius: 12px;
    padding: 1rem 1.18rem;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45);
    transition: border-color 0.22s ease, box-shadow 0.22s ease;
}
.nr-glass-card:hover {
    border-color: rgba(225, 29, 46, 0.55);
    box-shadow: 0 16px 40px rgba(225, 29, 46, 0.20);
}
.nr-glass-card.float-a { animation: nrFloatA 5.8s ease-in-out infinite; }
.nr-glass-card.float-b { animation: nrFloatB 6.6s ease-in-out 0.9s infinite; margin-right: 1.5rem; }
.nr-glass-card.float-c { animation: nrFloatA 7.2s ease-in-out 1.6s infinite; }
.nr-glass-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.35rem;
}
.nr-glass-label {
    font-family: var(--font-display);
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: #B8B3B8;
}
.nr-glass-dot {
    width: 7px; height: 7px; border-radius: 50%;
}
.nr-glass-value {
    font-family: var(--font-display);
    font-size: 2rem;
    font-weight: 700;
    line-height: 1.05;
    color: #FFFFFF;
    font-variant-numeric: tabular-nums;
}
.nr-glass-meta {
    font-size: 0.77rem;
    color: #9C9499;
    margin-top: 0.28rem;
}

/* Below-the-fold Landing Sections */
.nr-land-sec-head {
    text-align: center;
    margin: 2.8rem 0 1.4rem 0;
}
.nr-land-sec-title {
    font-family: var(--font-display);
    font-size: 1.55rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.02em;
    margin: 0.25rem 0 0.35rem 0;
}
.nr-land-sec-sub {
    font-size: 0.92rem;
    color: #A59EA3;
}
.nr-feat-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
}
.nr-feat-card {
    background: rgba(20, 8, 11, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 12px;
    padding: 1.3rem 1.25rem;
    text-decoration: none !important;
    display: block;
    transition: all 0.22s ease;
}
.nr-feat-card:hover {
    border-color: rgba(225, 29, 46, 0.50);
    background: rgba(28, 11, 16, 0.95);
    box-shadow: 0 12px 32px rgba(225, 29, 46, 0.14);
    transform: translateY(-3px);
}
.nr-feat-icon {
    width: 38px;
    height: 38px;
    border-radius: 9px;
    background: rgba(225, 29, 46, 0.15);
    border: 1px solid rgba(225, 29, 46, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 0.9rem;
}
.nr-feat-title {
    font-family: var(--font-display);
    font-size: 1rem;
    font-weight: 600;
    color: #FFFFFF;
    margin-bottom: 0.35rem;
}
.nr-feat-desc {
    font-size: 0.85rem;
    line-height: 1.55;
    color: #A59EA3;
}
.nr-workflow {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.6rem;
    background: rgba(20, 8, 11, 0.86);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 12px;
    padding: 1.1rem 1.5rem;
    flex-wrap: wrap;
}
.nr-wf-step {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.nr-wf-num {
    font-family: var(--font-display);
    font-size: 0.70rem;
    font-weight: 700;
    color: #FF6B7A;
    background: rgba(225, 29, 46, 0.16);
    border: 1px solid rgba(225, 29, 46, 0.36);
    border-radius: 5px;
    padding: 0.16rem 0.45rem;
}
.nr-wf-label {
    font-family: var(--font-display);
    font-size: 0.92rem;
    font-weight: 600;
    color: #FFFFFF;
}
.nr-wf-arrow {
    color: #E11D2E;
    font-family: var(--font-display);
    font-size: 1.1rem;
    font-weight: 700;
}
.nr-footer {
    margin-top: 2.8rem;
    padding-top: 1.2rem;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.6rem;
    font-size: 0.8rem;
    color: #8F888E;
}
.nr-footer strong { color: #D4CED2; }

/* Responsive Landing */
@media (max-width: 1080px) {
    .nr-hero-stage {
        grid-template-columns: 1fr 1fr;
        gap: 1.5rem;
    }
    .nr-hero-right {
        grid-column: 1 / -1;
        flex-direction: row;
        justify-content: center;
        align-items: stretch;
        flex-wrap: wrap;
    }
    .nr-glass-card.float-b { margin-right: 0; }
    .nr-feat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 720px) {
    .nr-landing-shell { padding: 0 1.1rem 2.2rem 1.1rem; }
    .nr-topbar-links { gap: 1rem; }
    .nr-hero-stage {
        grid-template-columns: 1fr;
        min-height: auto;
        text-align: center;
        padding-top: 1.5rem;
    }
    .nr-hero-left { padding-right: 0; }
    .nr-hero-copy { margin-left: auto; margin-right: auto; }
    .nr-hero-figure-wrap { min-height: 280px; }
    .nr-watermark { top: 46%; left: 50%; transform: translate(-50%, -50%); }
    .nr-glass-card { max-width: 100%; flex: 1 1 140px; }
    .nr-feat-grid { grid-template-columns: 1fr; }
    .nr-workflow { justify-content: center; gap: 0.9rem; }
}

/* Respect reduced motion preference */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation: none !important;
        transition: none !important;
    }
}
</style>
"""

LANDING_CHROME_CSS = """
<style>
header[data-testid="stHeader"] {
    height: 0 !important;
    min-height: 0 !important;
}
section[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {
    display: none !important;
}
.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}
</style>
"""


def compact_html(markup: str) -> str:
    """Strip blank lines and leading spaces so Markdown never treats HTML as code."""
    return "\n".join(line.strip() for line in markup.splitlines() if line.strip())


def inject_theme(is_landing: bool = False) -> None:
    """Apply base crimson theme, optionally hiding sidebar chrome for the hero landing page."""
    st.markdown(compact_html(BASE_CSS), unsafe_allow_html=True)
    if is_landing:
        st.markdown(compact_html(LANDING_CHROME_CSS), unsafe_allow_html=True)


def render_sidebar_brand(company_name: str) -> None:
    """Render the original RiskMiden brand mark inside the inner-page sidebar."""
    st.markdown(
        compact_html(
            f"""
            <div class="nr-side-brand">
                {LOGO_SVG}
                <div>
                    <div class="nr-side-name">{html.escape(BRAND_NAME)}</div>
                    <div class="nr-side-sub">{html.escape(company_name.upper())}</div>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_page_header(
    title: str,
    subtitle: str,
    org_badge: str,
    eyebrow: str = "RISK CONSOLE",
) -> None:
    """Render a consistent header bar on inner console pages."""
    st.markdown(
        compact_html(
            f"""
            <div class="nr-page-header">
                <div>
                    <div class="nr-eyebrow">{html.escape(eyebrow)}</div>
                    <h1 class="nr-page-title">{html.escape(title)}</h1>
                    <div class="nr-page-sub">{html.escape(subtitle)}</div>
                </div>
                <div class="nr-org-pill">
                    <span class="nr-org-dot"></span>
                    <span>{html.escape(org_badge)}</span>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_kpi_row(cards: list[dict[str, str]]) -> None:
    """Render a responsive row of calm crimson-accented KPI cards."""
    grid_cls = "nr-kpi-grid-5" if len(cards) == 5 else "nr-kpi-grid-4"
    parts = [f'<div class="{grid_cls}">']
    for card in cards:
        variant = html.escape(card.get("variant", "crimson"))
        label = html.escape(card["label"])
        value = html.escape(card["value"])
        meta = html.escape(card.get("meta", ""))
        parts.append(
            f'<div class="nr-kpi-card {variant}">'
            f'<div class="nr-kpi-label">{label}</div>'
            f'<div class="nr-kpi-value">{value}</div>'
            f'<div class="nr-kpi-meta">{meta}</div>'
            f'</div>'
        )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_section_heading(title: str, description: str = "") -> None:
    """Render a clean display-font section label with optional subtitle."""
    desc_html = (
        f'<div class="nr-section-desc">{html.escape(description)}</div>'
        if description
        else ""
    )
    st.markdown(
        f'<div class="nr-section-title">{html.escape(title)}</div>{desc_html}',
        unsafe_allow_html=True,
    )


def badge_html(level: str, text: str | None = None) -> str:
    """Return a semantic pill badge for a risk level (always with text label)."""
    cls = level.lower() if level in ("High", "Medium", "Low") else "low"
    display = html.escape(text if text is not None else level)
    return (
        f'<span class="nr-badge nr-badge-{cls}">'
        f'<span class="nr-badge-dot"></span>{display}</span>'
    )


def status_badge_html(status: str) -> str:
    """Return a semantic pill badge for risk status (always with text label)."""
    slug = status.lower().replace(" ", "-")
    if slug not in ("open", "in-progress", "closed"):
        slug = "open"
    return (
        f'<span class="nr-badge nr-status-{slug}">'
        f'<span class="nr-badge-dot"></span>{html.escape(status)}</span>'
    )


def apply_plotly_style(fig: Any, title: str, height: int = 360) -> Any:
    """Apply the calmer dark crimson styling to Plotly charts."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(
                family="Space Grotesk, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
                size=14,
                color="#FFFFFF",
            ),
            x=0.01,
            xanchor="left",
            y=0.95,
        ),
        font=dict(
            family="Manrope, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
            size=11.5,
            color="#B8B3B8",
        ),
        paper_bgcolor="#14080B",
        plot_bgcolor="#14080B",
        height=height,
        hoverlabel=dict(
            bgcolor="#0B0204",
            bordercolor="#E11D2E",
            font=dict(
                family="Manrope, -apple-system, sans-serif",
                size=12,
                color="#FFFFFF",
            ),
        ),
        legend=dict(font=dict(color="#D4CED2")),
    )
    return fig
