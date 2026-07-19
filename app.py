"""
PE Deal Scanner
---------------
AI-powered private equity deal assessment tool.
Generates investment memos, comparable deals, and fund fit analysis.

Run: streamlit run app.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from sectors import SECTORS, get_sector_multiples, get_deal_type_context
from deal_engine import generate_deal_memo, generate_comparables
st.session_state.setdefault("scanned", False)

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PE Deal Scanner",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=DM+Serif+Display&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .stApp { background-color: #0a0e1a; color: #e2e8f0; }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1629 0%, #0a0e1a 100%);
        border-right: 1px solid #1e2d4a;
    }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }

    .hero {
        background: linear-gradient(135deg, #0f1629 0%, #162040 100%);
        border: 1px solid #1e2d4a;
        border-radius: 12px;
        padding: 2rem 2.5rem;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
    }
    .hero::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #f59e0b, #ef4444, #8b5cf6);
    }
    .hero h1 {
        font-family: 'DM Serif Display', serif;
        font-size: 2rem;
        color: #f1f5f9;
        margin: 0 0 0.4rem 0;
    }
    .hero p { color: #64748b; margin: 0; font-size: 0.9rem; }

    .verdict-buy {
        background: rgba(16, 185, 129, 0.12);
        border: 2px solid #10b981;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
        text-align: center;
    }
    .verdict-watch {
        background: rgba(245, 158, 11, 0.12);
        border: 2px solid #f59e0b;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
        text-align: center;
    }
    .verdict-pass {
        background: rgba(239, 68, 68, 0.12);
        border: 2px solid #ef4444;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
        text-align: center;
    }
    .verdict-label {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #94a3b8;
        margin-bottom: 0.3rem;
    }
    .verdict-text-buy { font-size: 2rem; font-weight: 800; color: #10b981; }
    .verdict-text-watch { font-size: 2rem; font-weight: 800; color: #f59e0b; }
    .verdict-text-pass { font-size: 2rem; font-weight: 800; color: #ef4444; }

    .metric-card {
        background: #0f1629;
        border: 1px solid #1e2d4a;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 0.75rem;
    }
    .metric-label {
        font-size: 0.7rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.3rem;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #f1f5f9;
    }
    .metric-sub {
        font-size: 0.75rem;
        color: #94a3b8;
        margin-top: 0.2rem;
    }

    .section-card {
        background: #0f1629;
        border: 1px solid #1e2d4a;
        border-radius: 10px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    .section-title {
        font-size: 0.7rem;
        font-weight: 700;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid #1e2d4a;
    }

    .memo-content {
        background: #0f1629;
        border: 1px solid #1e2d4a;
        border-radius: 10px;
        padding: 2rem;
        line-height: 1.8;
        color: #cbd5e1;
    }
    .memo-content h2 {
        color: #f1f5f9;
        font-size: 1rem;
        font-weight: 600;
        margin: 1.5rem 0 0.5rem 0;
        padding-bottom: 0.4rem;
        border-bottom: 1px solid #1e2d4a;
    }
    .memo-content h2:first-child { margin-top: 0; }

    .deal-badge {
        display: inline-block;
        padding: 0.2rem 0.7rem;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        background: rgba(139, 92, 246, 0.15);
        color: #a78bfa;
        border: 1px solid rgba(139, 92, 246, 0.3);
    }

    .stButton > button {
        background: linear-gradient(135deg, #7c3aed, #4f46e5) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        width: 100% !important;
        padding: 0.65rem !important;
        font-size: 0.9rem !important;
    }
    .stButton > button:hover { opacity: 0.85 !important; }

    .stTextInput > div > div > input {
        background: #0f1629 !important;
        border: 1px solid #1e2d4a !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #7c3aed !important;
        box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.15) !important;
    }

    .stSelectbox > div > div {
        background: #0f1629 !important;
        border: 1px solid #1e2d4a !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }
    .stTextArea > div > div > textarea {
        background: #0f1629 !important;
        border: 1px solid #1e2d4a !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        background: #0f1629;
        border-radius: 8px;
        padding: 4px;
        gap: 4px;
        border: 1px solid #1e2d4a;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 6px;
        color: #64748b;
        font-size: 0.85rem;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: #162040 !important;
        color: #e2e8f0 !important;
    }

    .comp-card {
        background: #0f1629;
        border: 1px solid #1e2d4a;
        border-left: 3px solid #7c3aed;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.75rem;
    }

    .info-bar {
        background: rgba(124, 58, 237, 0.08);
        border: 1px solid rgba(124, 58, 237, 0.25);
        border-radius: 8px;
        padding: 0.85rem 1.2rem;
        color: #a78bfa;
        font-size: 0.85rem;
        margin-bottom: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 0.5rem 0 1.5rem 0; border-bottom: 1px solid #1e2d4a; margin-bottom: 1.5rem;">
        <div style="font-size: 1.1rem; font-weight: 700; color: #f1f5f9;">🔍 PE Deal Scanner</div>
        <div style="font-size: 0.75rem; color: #64748b; margin-top: 0.25rem;">AI-powered deal assessment</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**🏢 Target Company**")
    company_name = st.text_input(
        "Company",
        placeholder="e.g. Revolut, Babylon Health...",
        label_visibility="collapsed"
    )

    st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)
    st.markdown("**🏭 Sector**")
    selected_sector = st.selectbox(
        "Sector",
        list(SECTORS.keys()),
        format_func=lambda x: f"{SECTORS[x]['icon']} {x}",
        label_visibility="collapsed"
    )

    st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)
    st.markdown("**💼 Deal Type**")
    deal_type = st.selectbox(
        "Deal Type",
        ["Leveraged Buyout (LBO)", "Growth Equity", "Venture Capital", "Distressed / Turnaround", "Buy & Build Platform"],
        label_visibility="collapsed"
    )

    st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)
    st.markdown("**📐 Estimated Deal Size**")
    deal_size = st.selectbox(
        "Deal Size",
        ["< £50M (Small Cap)", "£50M - £250M (Mid Market)", "£250M - £1B (Large Cap)", "> £1B (Mega Cap)"],
        label_visibility="collapsed"
    )

    st.markdown("<div style='margin-top:1.5rem'></div>", unsafe_allow_html=True)
    scan_clicked = st.button("🔍 Scan Deal", use_container_width=True)
if scan_clicked and company_name:
    st.session_state.scanned = True
    st.session_state.company_name = company_name
    st.session_state.selected_sector = selected_sector
    st.session_state.deal_type = deal_type
    st.session_state.deal_size = deal_size

    st.markdown("""
    <div style="margin-top:2rem; padding-top:1.5rem; border-top:1px solid #1e2d4a;
                font-size:0.75rem; color:#64748b; line-height:1.7;">
        <strong style="color:#94a3b8;">Sectors covered</strong><br>
        💻 Technology<br>
        🏥 Healthcare<br>
        🏢 Business Services<br>
        🛒 Consumer & Retail<br>
        🏦 Financial Services<br>
        ⚙️ Industrials
    </div>
    """, unsafe_allow_html=True)

# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🔍 PE Deal Scanner</h1>
    <p>AI-generated investment memos, deal comparables & fund fit analysis for private equity professionals</p>
</div>
""", unsafe_allow_html=True)

# Welcome state
if not st.session_state.scanned or not company_name:
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="section-card" style="text-align:center; padding:1.8rem;">
            <div style="font-size:2rem; margin-bottom:0.75rem;">📋</div>
            <div style="font-weight:600; color:#f1f5f9; margin-bottom:0.4rem;">Deal Memo</div>
            <div style="font-size:0.8rem; color:#64748b;">Full investment memo with thesis, financials, risks and exit options</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="section-card" style="text-align:center; padding:1.8rem;">
            <div style="font-size:2rem; margin-bottom:0.75rem;">🔄</div>
            <div style="font-weight:600; color:#f1f5f9; margin-bottom:0.4rem;">Comparable Deals</div>
            <div style="font-size:0.8rem; color:#64748b;">AI-generated comparable transactions with multiples and rationale</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="section-card" style="text-align:center; padding:1.8rem;">
            <div style="font-size:2rem; margin-bottom:0.75rem;">🎯</div>
            <div style="font-weight:600; color:#f1f5f9; margin-bottom:0.4rem;">Fund Fit Analysis</div>
            <div style="font-size:0.8rem; color:#64748b;">Assess whether the deal fits your fund's thesis and portfolio</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-bar">
        💡 Enter a company name in the sidebar, select the sector and deal type, then click <strong>Scan Deal</strong> to generate your assessment.
    </div>
    """, unsafe_allow_html=True)

    # Example deals
    st.markdown("""
    <div class="section-card">
        <div class="section-title">Example Companies to Scan</div>
        <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:1.5rem;">
            <div>
                <div style="font-size:0.72rem; color:#64748b; margin-bottom:0.5rem; text-transform:uppercase; letter-spacing:0.05em;">💻 Technology</div>
                <div style="font-size:0.85rem; color:#cbd5e1; line-height:1.8;">Revolut<br>Monzo<br>Darktrace<br>Deliveroo</div>
            </div>
            <div>
                <div style="font-size:0.72rem; color:#64748b; margin-bottom:0.5rem; text-transform:uppercase; letter-spacing:0.05em;">🏥 Healthcare</div>
                <div style="font-size:0.85rem; color:#cbd5e1; line-height:1.8;">Babylon Health<br>Bupa<br>Medicover<br>EMIS Group</div>
            </div>
            <div>
                <div style="font-size:0.72rem; color:#64748b; margin-bottom:0.5rem; text-transform:uppercase; letter-spacing:0.05em;">🏢 Business Services</div>
                <div style="font-size:0.85rem; color:#cbd5e1; line-height:1.8;">Capita<br>Serco<br>Conduent<br>Equiniti</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Deal Scan Results ─────────────────────────────────────────────────────────
if st.session_state.scanned and company_name:
    sector_info = SECTORS[selected_sector]
    multiples = get_sector_multiples(selected_sector)
    deal_context = get_deal_type_context(deal_type)

    # Company header
    initials = "".join([w[0] for w in company_name.split()[:2]]).upper()

    col_head, col_badge = st.columns([3, 1])
    with col_head:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:1rem; margin-bottom:1.5rem;">
            <div style="width:52px; height:52px; border-radius:10px; background:{sector_info['color']}18;
                        border:1px solid {sector_info['color']}40; display:flex; align-items:center;
                        justify-content:center; font-size:1.3rem; font-weight:700; color:{sector_info['color']}; flex-shrink:0;">
                {initials}
            </div>
            <div>
                <div style="font-family:'DM Serif Display',serif; font-size:1.8rem; color:#f1f5f9;">{company_name}</div>
                <div style="color:#64748b; font-size:0.82rem; margin-top:0.15rem;">
                    {sector_info['icon']} {selected_sector} &nbsp;·&nbsp;
                    <span class="deal-badge">{deal_type}</span> &nbsp;·&nbsp;
                    {deal_size}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Tabs
    tab1, tab2 = st.tabs(["📋 Investment Memo", "🔄 Comparable Deals"])

    # ── Tab 1: Investment Memo ────────────────────────────────────────────────
    with tab1:
        with st.spinner(f"Generating deal memo for {company_name}..."):
            memo, verdict = generate_deal_memo(
                company=company_name,
                sector=selected_sector,
                deal_type=deal_type,
                deal_size=deal_size,
                multiples=multiples,
                deal_context=deal_context,
            )

        # Verdict + multiples row
        v_col, m1, m2, m3 = st.columns([1.2, 1, 1, 1])

        with v_col:
            v = verdict.upper().strip()
            verdict_class = "buy" if "BUY" in v else "pass" if "PASS" in v else "watch"
            verdict_display = "BUY" if "BUY" in v else "PASS" if "PASS" in v else "WATCH"
            st.markdown(f"""
            <div class="verdict-{verdict_class}">
                <div class="verdict-label">Deal Verdict</div>
                <div class="verdict-text-{verdict_class}">{verdict_display}</div>
            </div>
            """, unsafe_allow_html=True)

        for col, multiple in zip([m1, m2, m3], multiples[:3]):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">{multiple['name']}</div>
                    <div class="metric-value">{multiple['range']}</div>
                    <div class="metric-sub">Sector benchmark</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)

        if memo.startswith("⚠️"):
            st.error(memo)
        else:
            st.markdown(f'<div class="memo-content">{memo}</div>', unsafe_allow_html=True)
            st.download_button(
                "⬇️ Download Deal Memo",
                data=f"# PE Deal Memo: {company_name}\n\n**Sector:** {selected_sector}\n**Deal Type:** {deal_type}\n**Deal Size:** {deal_size}\n**Verdict:** {verdict_display}\n\n---\n\n{memo}",
                file_name=f"{company_name.replace(' ','_')}_Deal_Memo.md",
                mime="text/markdown"
            )

    # ── Tab 2: Comparables ────────────────────────────────────────────────────
    with tab2:
        with st.spinner("Finding comparable transactions..."):
            comps = generate_comparables(
                company=company_name,
                sector=selected_sector,
                deal_type=deal_type,
            )

        if comps.startswith("⚠️"):
            st.error(comps)
        else:
            st.markdown(f'<div class="memo-content">{comps}</div>', unsafe_allow_html=True)

    