import streamlit as st

# ─── Configuración global ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Automation Tool",
    page_icon="🔵",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS Global (se aplica a TODAS las páginas) ────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=DM+Sans:wght@400;500;700&display=swap');

:root {
    --blue:        #0000FF;
    --blue-dark:   #0000CC;
    --blue-light:  #3333FF;
    --blue-ghost:  rgba(0, 0, 255, 0.07);
    --blue-border: rgba(0, 0, 255, 0.18);
    --white:       #FFFFFF;
    --gray-50:     #F8F9FC;
    --gray-100:    #EEF0F6;
    --gray-400:    #9399B2;
    --gray-700:    #3D4166;
    --text-main:   #111827;
    --radius:      10px;
    --shadow:      0 2px 16px rgba(0,0,255,0.08);
}

html, body, [class*="css"] {
    font-family: 'Inter', 'DM Sans', sans-serif;
    color: var(--text-main);
}

.stApp { background-color: var(--gray-50); }

[data-testid="stSidebar"] { background: var(--blue) !important; border-right: none; }
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] a { color: white !important; opacity: 0.85; transition: opacity 0.2s; }
[data-testid="stSidebar"] a:hover { opacity: 1; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 { color: white !important; }
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.2) !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255,255,255,0.15) !important; border-radius: 8px; }
[data-testid="stSidebarNav"] a { border-radius: 8px; transition: background 0.2s; }
[data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,0.10) !important; }

.stButton > button[kind="primary"],
.stButton > button {
    background-color: var(--blue) !important;
    color: white !important; border: none !important;
    border-radius: var(--radius) !important; font-weight: 600 !important;
    letter-spacing: 0.3px;
    transition: background 0.2s, transform 0.15s, box-shadow 0.2s !important;
    padding: 0.5rem 1.4rem !important;
}
.stButton > button:hover {
    background-color: var(--blue-dark) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(0,0,255,0.25) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

.stTextInput input, .stTextArea textarea, .stSelectbox select {
    border: 1.5px solid var(--blue-border) !important;
    border-radius: var(--radius) !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 3px rgba(0,0,255,0.12) !important;
}

[data-testid="metric-container"] {
    background: white; border: 1px solid var(--blue-border);
    border-radius: var(--radius); padding: 1rem 1.2rem; box-shadow: var(--shadow);
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: var(--blue) !important; font-weight: 700;
}

.streamlit-expanderHeader {
    background: var(--blue-ghost) !important; border-radius: var(--radius) !important;
    font-weight: 600; color: var(--blue-dark) !important;
}

.stDataFrame thead tr th { background-color: var(--blue) !important; color: white !important; }
.stAlert { border-radius: var(--radius) !important; }

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--gray-100); }
::-webkit-scrollbar-thumb { background: var(--blue-light); border-radius: 99px; }

hr { border-color: var(--blue-border) !important; }
.stProgress > div > div { background: var(--blue) !important; }
.stSpinner > div { border-top-color: var(--blue) !important; }
</style>
""", unsafe_allow_html=True)

# ─── Contenido del Home ────────────────────────────────────────────────────────
st.markdown("""
<style>
.hero-wrap {
    background: linear-gradient(135deg, #0000FF 0%, #0000CC 60%, #000099 100%);
    border-radius: 16px; padding: 3rem 2.5rem 2.5rem;
    color: white; position: relative; overflow: hidden; margin-bottom: 2rem;
}
.hero-wrap::before {
    content: ''; position: absolute; top: -60px; right: -60px;
    width: 280px; height: 280px; border-radius: 50%; background: rgba(255,255,255,0.05);
}
.hero-wrap::after {
    content: ''; position: absolute; bottom: -80px; left: 40%;
    width: 200px; height: 200px; border-radius: 50%; background: rgba(255,255,255,0.04);
}
.hero-title {
    font-family: 'DM Sans', sans-serif; font-size: 2.4rem; font-weight: 700;
    letter-spacing: -0.5px; margin: 0 0 0.5rem 0;
}
.hero-sub {
    font-size: 1.05rem; opacity: 0.82; margin: 0 0 1.6rem 0;
    font-weight: 300; max-width: 580px; line-height: 1.6;
}
.hero-badge {
    display: inline-block; background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.3); border-radius: 99px;
    padding: 0.25rem 0.85rem; font-size: 0.78rem; font-weight: 600;
    letter-spacing: 1px; text-transform: uppercase; margin-bottom: 1rem;
}
.card-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 1.2rem; margin-bottom: 2rem;
}
.tool-card {
    background: white; border: 1px solid rgba(0,0,255,0.12);
    border-radius: 12px; padding: 1.5rem;
    transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
    cursor: default; position: relative; overflow: hidden;
}
.tool-card:hover {
    transform: translateY(-3px); box-shadow: 0 8px 28px rgba(0,0,255,0.12);
    border-color: rgba(0,0,255,0.35);
}
.tool-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0;
    height: 3px; background: #0000FF; border-radius: 12px 12px 0 0;
}
.tool-card.soon {
    background: #FAFBFF; border: 1.5px dashed rgba(0,0,255,0.15); opacity: 0.6;
}
.tool-card.soon::before { display: none; }
.tool-card.soon:hover { transform: none; box-shadow: none; }
.card-top {
    display: flex; align-items: flex-start;
    justify-content: space-between; margin-bottom: 0.7rem;
}
.card-icon { font-size: 1.8rem; }
.card-status-live {
    display: inline-flex; align-items: center; gap: 0.3rem;
    background: #D1FAE5; color: #065F46; border-radius: 99px;
    padding: 0.15rem 0.6rem; font-size: 0.7rem; font-weight: 700;
}
.card-status-live::before {
    content: ''; width: 6px; height: 6px; border-radius: 50%;
    background: #10B981; display: inline-block;
}
.card-status-soon {
    display: inline-flex; align-items: center; gap: 0.3rem;
    background: #F3F4F6; color: #6B7280; border-radius: 99px;
    padding: 0.15rem 0.6rem; font-size: 0.7rem; font-weight: 600;
}
.card-title { font-weight: 700; font-size: 1rem; color: #111827; margin-bottom: 0.35rem; }
.card-desc  { font-size: 0.875rem; color: #6B7280; line-height: 1.5; }
.card-tag {
    display: inline-block; margin-top: 0.8rem;
    background: rgba(0,0,255,0.08); color: #0000CC;
    border-radius: 99px; padding: 0.15rem 0.65rem;
    font-size: 0.73rem; font-weight: 600;
}
.stats-bar {
    display: flex; gap: 1rem; background: white;
    border: 1px solid rgba(0,0,255,0.1); border-radius: 12px;
    padding: 1.2rem 1.6rem; margin-bottom: 2rem; flex-wrap: wrap;
}
.stat-item  { flex: 1; min-width: 120px; text-align: center; }
.stat-num   { font-size: 1.6rem; font-weight: 700; color: #0000FF; display: block; }
.stat-label { font-size: 0.78rem; color: #9399B2; text-transform: uppercase; letter-spacing: 0.8px; font-weight: 500; }
.stat-divider { width: 1px; background: rgba(0,0,255,0.1); align-self: stretch; }
.section-header {
    font-size: 1.05rem; font-weight: 700; color: #111827;
    margin: 0 0 1rem 0; display: flex; align-items: center; gap: 0.5rem;
}
.section-header::after {
    content: ''; flex: 1; height: 1px; background: rgba(0,0,255,0.1); margin-left: 0.5rem;
}
.footer {
    text-align: center; padding: 1.5rem 0 0.5rem; color: #9399B2;
    font-size: 0.8rem; border-top: 1px solid rgba(0,0,255,0.08); margin-top: 2rem;
}
</style>
""", unsafe_allow_html=True)

# HERO
st.markdown("""
<div class="hero-wrap">
    <div class="hero-badge">🔵 Purchasing Interface</div>
    <div class="hero-title">Automation Tools</div>
    <div class="hero-sub">
        A centralized platform for management and task automation in Ariba and SAP .
        Execute tasks, monitor results, and manage queues all in one place.
    </div>
</div>
""", unsafe_allow_html=True)

# STATS BAR
st.markdown("""
<div class="stats-bar">
    <div class="stat-item">
        <span class="stat-num">4</span>
        <span class="stat-label">Live tools</span>
    </div>
    <div class="stat-divider"></div>
    <div class="stat-item">
        <span class="stat-num">100%</span>
        <span class="stat-label">Automated</span>
    </div>
    <div class="stat-divider"></div>
    <div class="stat-item">
        <span class="stat-num">Ariba</span>
        <span class="stat-label">SAP</span>
    </div>
    <div class="stat-divider"></div>
    <div class="stat-item">
        <span class="stat-num">⚡</span>
        <span class="stat-label">Made for Buyers</span>
    </div>
</div>
""", unsafe_allow_html=True)

# TOOLS
st.markdown('<div class="section-header">📦 Available Tools</div>', unsafe_allow_html=True)

st.markdown("""
<div class="card-grid">
    <div class="tool-card">
        <div class="card-top">
            <span class="card-icon">📋</span>
            <span class="card-status-live">Live</span>
        </div>
        <div class="card-title">Massive PRs Assignment</div>
        <div class="card-desc">Assign or reassign PRs to a buyer in the selected Ariba scope. Supports up to 100 tickets per run.</div>
        <span class="card-tag">Ariba PRs</span>
    </div>
    <div class="tool-card">
        <div class="card-top">
            <span class="card-icon">🏢</span>
            <span class="card-status-live">Live</span>
        </div>
        <div class="card-title">Vendor Payment Terms</div>
        <div class="card-desc">Retrieve vendor name and payment terms directly from SAP via XK03. Up to 10 vendors per run.</div>
        <span class="card-tag">SAP GUI · ME2L</span>
    </div>
    <div class="tool-card">
        <div class="card-top">
            <span class="card-icon">🎯</span>
            <span class="card-status-live">Live</span>
        </div>
        <div class="card-title">Search POs</div>
        <div class="card-desc">Search PRs in Ariba and extract the associated PO number and creation date — supports up to 100 tickets per run.</div>
        <span class="card-tag">Ariba POs</span>
    </div>
    <div class="tool-card">
        <div class="card-top">
            <span class="card-icon">📧</span>
            <span class="card-status-live">Live</span>
        </div>
        <div class="card-title">Mails</div>
        <div class="card-desc">Look up suppliers mails inside internal platform through ERP or Name.</div>
        <span class="card-tag">Vendor Contacts</span>
    </div>
</div>
""", unsafe_allow_html=True)

# HOW TO GET STARTED — igual que el original: st.columns de Python
st.markdown('<div class="section-header">🚀 How to get started</div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.info("**1. Open Chrome in debug mode**\n\nRun Chrome with `--remote-debugging-port=9222` before using the Ariba tools.")
with col2:
    st.info("**2. Log in to Ariba**\n\nAuthenticate manually in the debug Chrome window before running.")
with col3:
    st.info("**3. Open SAP GUI**\n\nLog in to SAP and enable scripting under GUI Options → Accessibility.")
with col4:
    st.info("**4. Pick a tool and run**\n\nSelect any tool from the left sidebar, fill in the fields, and hit Run.")

# FOOTER
st.markdown("""
<div class="footer">
    Automation Tools · Developed by sro · Purchasing
</div>
""", unsafe_allow_html=True)