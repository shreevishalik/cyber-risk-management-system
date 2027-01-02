"""Cinematic dark-crimson landing page (Home) for RiskMiden."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

import streamlit as st

from config import APP_TITLE, BASE_DIR, COMPANY_NAME
from scoring import summarize_levels
from ui.theme import BRAND_NAME, BRAND_TAGLINE, LOGO_SVG, compact_html

GUARDIAN_IMAGE_PATH = BASE_DIR / "assets" / "cyber_guardian.png"


def _load_guardian_data_uri() -> str:
    """Return a base64 data URI for the local hero illustration, if present."""
    if GUARDIAN_IMAGE_PATH.exists():
        encoded = base64.b64encode(GUARDIAN_IMAGE_PATH.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{encoded}"
    return ""


def _build_dotted_world_map_svg() -> str:
    """Generate a lightweight dotted world map silhouette in subtle crimson dots."""
    # Coarse latitude/longitude continent dot clusters (x: 0..36, y: 0..18)
    continents = [
        # North America
        (3, 3, 9, 4), (4, 4, 10, 5), (5, 5, 10, 6), (6, 6, 10, 7), (7, 7, 9, 8), (8, 8, 9, 9),
        # Greenland
        (11, 2, 13, 3),
        # South America
        (9, 10, 12, 11), (10, 11, 13, 13), (10, 13, 12, 15), (10, 15, 11, 16),
        # Europe
        (17, 3, 21, 5), (16, 4, 20, 6),
        # Africa
        (16, 7, 21, 9), (17, 9, 21, 11), (18, 11, 20, 13), (18, 13, 19, 14),
        # Asia
        (21, 3, 30, 5), (22, 5, 31, 7), (23, 7, 30, 9), (25, 9, 29, 10),
        # Japan / SE Asia islands
        (31, 6, 32, 7), (28, 10, 31, 11),
        # Australia
        (29, 12, 33, 14),
    ]
    dots: set[tuple[int, int]] = set()
    for x0, y0, x1, y1 in continents:
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                dots.add((gx, gy))

    circles = []
    for gx, gy in sorted(dots):
        cx = 20 + gx * 14
        cy = 18 + gy * 13
        opacity = 0.55 if (gx + gy) % 3 == 0 else 0.28
        r = 2.0 if (gx, gy) in {(8, 6), (18, 5), (25, 7), (19, 9), (31, 13)} else 1.5
        circles.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#E11D2E" fill-opacity="{opacity}"/>')

    return (
        '<svg class="nr-world-map" viewBox="0 0 520 260" fill="none" aria-hidden="true">'
        + "".join(circles)
        + '<circle cx="272" cy="83" r="14" stroke="#E11D2E" stroke-opacity="0.38" stroke-width="1"/>'
        + '<circle cx="272" cy="83" r="4" fill="#FF3B4D" fill-opacity="0.75"/>'
        + "</svg>"
    )


def render_landing_page(risks: list[dict[str, Any]]) -> None:
    """Render the full-screen dark crimson cinematic hero and below-fold sections."""
    counts = summarize_levels(risks)
    open_count = sum(1 for r in risks if r["status"] == "Open")
    in_progress_count = sum(1 for r in risks if r["status"] == "In Progress")

    data_uri = _load_guardian_data_uri()
    if data_uri:
        figure_html = (
            f'<img src="{data_uri}" alt="Futuristic side-profile cyber guardian helmet with crimson rim lighting" '
            f'class="nr-hero-figure"/>'
        )
    else:
        figure_html = (
            '<div style="width:260px;height:260px;border-radius:50%;'
            'border:1px solid rgba(225,29,46,0.45);display:flex;align-items:center;'
            'justify-content:center;background:rgba(225,29,46,0.08);">'
            f'{LOGO_SVG}</div>'
        )

    map_svg = _build_dotted_world_map_svg()

    html_content = f"""
<div class="nr-landing-shell">
  <nav class="nr-topbar" aria-label="Primary navigation">
    <a class="nr-topbar-brand" href="?page=home" target="_self">
      {LOGO_SVG}
      <div>
        <div class="nr-topbar-name">{BRAND_NAME}</div>
        <div class="nr-topbar-tag">{BRAND_TAGLINE}</div>
      </div>
    </a>
    <div class="nr-topbar-links">
      <a href="?page=dashboard" target="_self">Dashboard</a>
      <a href="?page=register" target="_self">Risk Register</a>
      <a href="?page=reports" target="_self">Reports</a>
    </div>
    <a class="nr-topbar-cta" href="?page=dashboard" target="_self">Open Dashboard</a>
  </nav>

  <section class="nr-hero-stage" aria-label="Hero">
    <div class="nr-hero-grid-bg"></div>
    <div class="nr-hero-glow"></div>
    {map_svg}
    <div class="nr-watermark" aria-hidden="true">SECURE</div>

    <div class="nr-hero-left">
      <h1 class="nr-hero-headline">Know Your<br>Risks.</h1>
      <div class="nr-hero-sub">Cyber Risk Management System</div>
      <p class="nr-hero-copy">
        Identify, score, and prioritise customer-data risks in one local workspace aligned with NIST CSF 2.0.
      </p>
      <a class="nr-hero-btn" href="?page=dashboard" target="_self">
        <span>Start Assessing</span>
        <span aria-hidden="true">&rarr;</span>
      </a>
    </div>

    <div class="nr-hero-figure-wrap">
      {figure_html}
    </div>

    <div class="nr-hero-right" aria-label="Live database metrics">
      <div class="nr-glass-card float-a">
        <div class="nr-glass-top">
          <span class="nr-glass-label">Total Risks</span>
          <span class="nr-glass-dot" style="background:#FFFFFF;"></span>
        </div>
        <div class="nr-glass-value">{len(risks)}</div>
        <div class="nr-glass-meta">Live SQLite register</div>
      </div>
      <div class="nr-glass-card float-b">
        <div class="nr-glass-top">
          <span class="nr-glass-label">High Risks</span>
          <span class="nr-glass-dot" style="background:#FF4D5E;box-shadow:0 0 8px #FF4D5E;"></span>
        </div>
        <div class="nr-glass-value" style="color:#FF6B7A;">{counts["High"]}</div>
        <div class="nr-glass-meta">Score 15–25 · Priority</div>
      </div>
      <div class="nr-glass-card float-c">
        <div class="nr-glass-top">
          <span class="nr-glass-label">Open Risks</span>
          <span class="nr-glass-dot" style="background:#FFB020;box-shadow:0 0 8px #FFB020;"></span>
        </div>
        <div class="nr-glass-value" style="color:#FFC454;">{open_count}</div>
        <div class="nr-glass-meta">{in_progress_count} more In Progress</div>
      </div>
    </div>
  </section>

  <div class="nr-land-sec-head">
    <div class="nr-eyebrow">Platform Capabilities</div>
    <h2 class="nr-land-sec-title">Built for Clear Security Decisions</h2>
    <div class="nr-land-sec-sub">Every metric, chart, and report reads directly from your local database.</div>
  </div>

  <div class="nr-feat-grid">
    <a class="nr-feat-card" href="?page=register" target="_self">
      <div class="nr-feat-icon">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FF4D5E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/><line x1="9" y1="10" x2="9" y2="20"/></svg>
      </div>
      <div class="nr-feat-title">Risk Register</div>
      <div class="nr-feat-desc">Search and filter every risk by severity, category, NIST CSF 2.0 function, owner, treatment, and status.</div>
    </a>
    <a class="nr-feat-card" href="?page=dashboard" target="_self">
      <div class="nr-feat-icon">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FF4D5E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/></svg>
      </div>
      <div class="nr-feat-title">5×5 Risk Matrix</div>
      <div class="nr-feat-desc">Visualise likelihood × impact exposure and compare inherent risks against residual targets after controls.</div>
    </a>
    <a class="nr-feat-card" href="?page=manage" target="_self">
      <div class="nr-feat-icon">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FF4D5E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>
      </div>
      <div class="nr-feat-title">Controls &amp; Lifecycle</div>
      <div class="nr-feat-desc">Add, update, and safely retire risks with automatic scoring, validation, and NIST CSF 2.0 Function mapping.</div>
    </a>
    <a class="nr-feat-card" href="?page=reports" target="_self">
      <div class="nr-feat-icon">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FF4D5E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>
      </div>
      <div class="nr-feat-title">Audit-Ready Reports</div>
      <div class="nr-feat-desc">Export formula-safe Excel registers and editable Word assessment reports generated from live data.</div>
    </a>
  </div>

  <div class="nr-land-sec-head" style="margin-top:2.2rem;">
    <div class="nr-eyebrow">Methodology</div>
    <h2 class="nr-land-sec-title">End-to-End Assessment Workflow</h2>
  </div>

  <div class="nr-workflow" aria-label="Risk management workflow">
    <div class="nr-wf-step"><span class="nr-wf-num">01</span><span class="nr-wf-label">Identify</span></div>
    <span class="nr-wf-arrow">&rsaquo;</span>
    <div class="nr-wf-step"><span class="nr-wf-num">02</span><span class="nr-wf-label">Assess</span></div>
    <span class="nr-wf-arrow">&rsaquo;</span>
    <div class="nr-wf-step"><span class="nr-wf-num">03</span><span class="nr-wf-label">Treat</span></div>
    <span class="nr-wf-arrow">&rsaquo;</span>
    <div class="nr-wf-step"><span class="nr-wf-num">04</span><span class="nr-wf-label">Monitor</span></div>
    <span class="nr-wf-arrow">&rsaquo;</span>
    <div class="nr-wf-step"><span class="nr-wf-num">05</span><span class="nr-wf-label">Report</span></div>
  </div>

  <footer class="nr-footer">
    <span><strong>Fictional Data Notice:</strong> All scenarios, assets, owners, and figures for {COMPANY_NAME} are fictional and created for portfolio demonstration.</span>
    <span>{APP_TITLE}</span>
  </footer>
</div>
"""
    st.markdown(compact_html(html_content), unsafe_allow_html=True)
