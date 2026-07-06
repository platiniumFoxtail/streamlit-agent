"""
Streamlit Frontend for AI Community Support Navigator.

Premium, commercial-grade interface featuring:
- Modern SaaS aesthetics (Inter font, soft shadows, pill tags)
- Animated Hero section
- Dynamic Agent Pipeline Visualization
- Advanced Resource Cards with visual score bars
- Interactive empty states

All operations are local — no external API keys required.
"""

import sys
import os
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from agents.coordinator import CoordinatorAgent
from mcp_server.tools import list_categories, _load_resources

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Community Support AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CUSTOM CSS (PREMIUM SAAS THEME)
# ============================================================

st.html("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global theme & Typography */
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif !important;
    }
    
    .stApp {
        background-color: #f8fafc;
    }
    
    /* Animated Hero Section */
    .hero-container {
        background: linear-gradient(-45deg, #3b82f6, #2563eb, #1d4ed8, #4f46e5);
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
        padding: 3.5rem 3rem;
        border-radius: 20px;
        margin-bottom: 2.5rem;
        color: white;
        box-shadow: 0 10px 30px rgba(37, 99, 235, 0.2);
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    @keyframes gradientBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .hero-container h1 {
        font-size: 2.8rem;
        font-weight: 800;
        margin: 0 0 0.5rem 0;
        letter-spacing: -0.02em;
        color: white !important;
    }
    .hero-container p {
        font-size: 1.15rem;
        font-weight: 400;
        opacity: 0.9;
        margin: 0;
        max-width: 700px;
        line-height: 1.6;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
        padding: 0.4rem 1rem;
        border-radius: 30px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255,255,255,0.3);
    }
    
    /* Modern Resource Cards */
    .resource-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1.8rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .resource-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.05), 0 10px 10px -5px rgba(0, 0, 0, 0.02);
        border-color: #cbd5e1;
    }
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        margin-bottom: 1rem;
    }
    .card-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0 0 0.4rem 0;
    }
    .card-subtitle {
        color: #64748b;
        font-size: 0.95rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Visual Score Bar */
    .score-container {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
    }
    .score-value {
        font-size: 1.8rem;
        font-weight: 800;
        line-height: 1;
    }
    .score-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        color: #94a3b8;
        margin-top: 0.2rem;
        letter-spacing: 0.05em;
    }
    
    /* Pill Tags */
    .pill-tag {
        display: inline-flex;
        align-items: center;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 0.4rem;
        margin-bottom: 0.4rem;
    }
    .tag-category { background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe; }
    .tag-emergency { background: #fef2f2; color: #dc2626; border: 1px solid #fecaca; animation: pulse 2s infinite; }
    .tag-service { background: #f8fafc; color: #475569; border: 1px solid #e2e8f0; }
    
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0.4); }
        70% { box-shadow: 0 0 0 6px rgba(220, 38, 38, 0); }
        100% { box-shadow: 0 0 0 0 rgba(220, 38, 38, 0); }
    }
    
    /* Commercial Stats Dashboard */
    .stat-dashboard {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin-bottom: 2rem;
    }
    .stat-box {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1.5rem;
        text-align: left;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        display: flex;
        flex-direction: column;
    }
    .stat-icon {
        width: 40px;
        height: 40px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        margin-bottom: 1rem;
    }
    .stat-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.2;
    }
    .stat-label {
        font-size: 0.85rem;
        font-weight: 500;
        color: #64748b;
        margin-top: 0.2rem;
    }
    
    /* Pipeline Stepper */
    .pipeline-container {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.03);
        margin-bottom: 2rem;
    }
    .stepper {
        display: flex;
        justify-content: space-between;
        align-items: center;
        position: relative;
    }
    .stepper::before {
        content: '';
        position: absolute;
        top: 24px;
        left: 0;
        right: 0;
        height: 3px;
        background: #e2e8f0;
        z-index: 1;
    }
    .step {
        position: relative;
        z-index: 2;
        display: flex;
        flex-direction: column;
        align-items: center;
        width: 120px;
    }
    .step-icon {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: white;
        border: 3px solid #e2e8f0;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        font-weight: bold;
        color: #94a3b8;
        transition: all 0.4s ease;
    }
    .step.active .step-icon {
        border-color: #3b82f6;
        color: #3b82f6;
        box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.2);
    }
    .step.completed .step-icon {
        background: #3b82f6;
        border-color: #3b82f6;
        color: white;
    }
    .step-label {
        margin-top: 0.8rem;
        font-size: 0.85rem;
        font-weight: 600;
        color: #64748b;
        text-align: center;
    }
    .step.active .step-label { color: #0f172a; }
    .step.completed .step-label { color: #3b82f6; }
    
    /* Expanders styling override */
    .streamlit-expanderHeader {
        font-weight: 600 !important;
        color: #1e293b !important;
        background-color: #f8fafc !important;
        border-radius: 8px !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.8rem 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        transition: all 0.2s;
        box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.2);
    }
    .stButton > button:hover {
        background: #1d4ed8;
        color: white;
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(37, 99, 235, 0.3);
    }
    
    /* Suggestion Chips */
    .chip-container {
        display: flex;
        flex-wrap: wrap;
        gap: 0.8rem;
        margin-top: 1rem;
    }
    .suggestion-chip {
        background: white;
        border: 1px solid #e2e8f0;
        padding: 0.8rem 1.2rem;
        border-radius: 12px;
        font-size: 0.9rem;
        font-weight: 500;
        color: #475569;
        cursor: pointer;
        transition: all 0.2s;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .suggestion-chip:hover {
        border-color: #3b82f6;
        color: #2563eb;
        background: #eff6ff;
        transform: translateY(-2px);
        box-shadow: 0 4px 6px rgba(59, 130, 246, 0.1);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: white;
        border-right: 1px solid #e2e8f0;
    }
    
    /* Hide default UI */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""")


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown("### ⚙️ Search Controls")
    st.markdown("---")

    # City selector
    cities = [
        "Any City", "New York", "Los Angeles", "Chicago", "Houston",
        "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"
    ]
    selected_city = st.selectbox("📍 City", cities, index=0)

    # Category selector
    categories_list = [
        "Any Category", "Food Bank", "Shelter", "Mental Health",
        "Legal Aid", "Employment", "Disaster Relief", "Senior Support",
        "Youth Programs", "Financial Assistance", "Blood Donation"
    ]
    selected_category = st.selectbox("📂 Category", categories_list, index=0)

    # Emergency toggle
    st.html("<br>")
    is_emergency = st.toggle("🚨 Emergency Mode", value=False, help="Prioritizes 24/7 urgent care resources")

    st.markdown("---")
    st.markdown("### 📊 Database Insights")

    # Load stats
    resources = _load_resources()
    total = len(resources)
    cats = len(set(r.get("category", "") for r in resources))
    cities_count = len(set(r.get("city", "") for r in resources))

    # Sidebar Mini-dashboard
    st.html(f"""
    <div style="background: #f8fafc; padding: 1rem; border-radius: 12px; border: 1px solid #e2e8f0;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
            <span style="color: #64748b; font-size: 0.9rem;">Organizations</span>
            <span style="color: #0f172a; font-weight: 700;">{total}</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
            <span style="color: #64748b; font-size: 0.9rem;">Categories</span>
            <span style="color: #0f172a; font-weight: 700;">{cats}</span>
        </div>
        <div style="display: flex; justify-content: space-between;">
            <span style="color: #64748b; font-size: 0.9rem;">Cities Covered</span>
            <span style="color: #0f172a; font-weight: 700;">{cities_count}</span>
        </div>
    </div>
    """)


# ============================================================
# MAIN CONTENT & HERO
# ============================================================

st.html("""
<div class="hero-container">
    <div class="hero-badge">✨ Powered by 6 Collaborative AI Agents</div>
    <h1>Community Support Navigator</h1>
    <p>Describe your situation in natural language, and our multi-agent system will analyze your needs, search the database, and rank the best humanitarian resources for you instantly.</p>
</div>
""")

# Query input
placeholder_parts = []
if selected_city != "Any City":
    placeholder_parts.append(f"in {selected_city}")
if selected_category != "Any Category":
    placeholder_parts.append(f"for {selected_category.lower()}")

placeholder = f"I need help {' '.join(placeholder_parts)}..." if placeholder_parts else "E.g., I lost my job and need food and rent assistance in Chicago..."

user_query = st.text_area(
    "How can we assist you today?",
    placeholder=placeholder,
    height=120,
    label_visibility="collapsed",
)

def build_query(raw_query, city, category, emergency):
    query = raw_query.strip()
    if not query:
        parts = ["I need"] if not emergency else ["I need emergency"]
        parts.append(category.lower() if category != "Any Category" else "community support")
        if city != "Any City":
            parts.append(f"in {city}")
        query = " ".join(parts)
    else:
        if city != "Any City" and city.lower() not in query.lower():
            query += f" in {city}"
        if emergency and "emergency" not in query.lower():
            query = "URGENT: " + query
    return query

# Action Row
col1, col2, col3 = st.columns([1, 1.5, 1])
with col2:
    search_clicked = st.button("🚀 Find Matching Resources", use_container_width=True)

# ============================================================
# DYNAMIC PIPELINE ANIMATION
# ============================================================

def render_stepper(step_index):
    """Renders the HTML for the commercial pipeline stepper based on current step."""
    steps = [
        {"icon": "🧠", "label": "Intent Analysis"},
        {"icon": "🔍", "label": "Database Search"},
        {"icon": "⚖️", "label": "Smart Matching"},
        {"icon": "💡", "label": "Guidance Generation"},
        {"icon": "📊", "label": "Report Assembly"}
    ]
    
    html = '<div class="pipeline-container"><h3 style="margin-top:0; color:#0f172a; font-size:1.1rem; margin-bottom:1.5rem;">🤖 Multi-Agent Execution Pipeline</h3><div class="stepper">'
    
    for i, step in enumerate(steps):
        if i < step_index:
            state_class = "completed"
        elif i == step_index:
            state_class = "active"
        else:
            state_class = ""
            
        html += f"""
        <div class="step {state_class}">
            <div class="step-icon">{step['icon']}</div>
            <div class="step-label">{step['label']}</div>
        </div>
        """
    html += '</div></div>'
    return html


# ============================================================
# PROCESS QUERY
# ============================================================

if search_clicked:
    full_query = build_query(user_query, selected_city, selected_category, is_emergency)

    if len(full_query.strip()) < 3:
        st.error("Please enter a query or select options from the sidebar.")
    else:
        # Dynamic Pipeline Visualization (Simulated for visual wow-factor since backend is too fast)
        pipeline_placeholder = st.empty()
        
        for i in range(5):
            pipeline_placeholder.html(render_stepper(i))
            time.sleep(0.3)  # Brief delay to let user see the agents "working"
            
        # Initialize and run coordinator
        start_time = time.time()
        coordinator = CoordinatorAgent()
        results = coordinator.run(full_query)
        total_time = time.time() - start_time
        
        # Show final completed state
        pipeline_placeholder.html(render_stepper(5))

        # ============================================================
        # RESULTS DISPLAY - COMMERCIAL DASHBOARD
        # ============================================================

        recommendations = results.get("recommendations", [])
        intent = results.get("intent", {})

        # STATS DASHBOARD
        avg_score = sum(r.get("match_score", 0) for r in recommendations) / max(len(recommendations), 1)
        urgency = intent.get("urgency", "low").capitalize()
        urgency_color = "#dc2626" if urgency == "High" else ("#d97706" if urgency == "Medium" else "#16a085")

        st.html(f"""
        <div class="stat-dashboard">
            <div class="stat-box">
                <div class="stat-icon" style="background:#eff6ff; color:#3b82f6;">🏢</div>
                <div class="stat-value">{len(recommendations)}</div>
                <div class="stat-label">Resources Matched</div>
            </div>
            <div class="stat-box">
                <div class="stat-icon" style="background:#f0fdf4; color:#22c55e;">🎯</div>
                <div class="stat-value">{avg_score:.0f}<span style="font-size:1rem;color:#94a3b8;">/100</span></div>
                <div class="stat-label">Avg Match Score</div>
            </div>
            <div class="stat-box">
                <div class="stat-icon" style="background:#fef2f2; color:{urgency_color};">⚡</div>
                <div class="stat-value" style="color:{urgency_color};">{urgency}</div>
                <div class="stat-label">Detected Urgency</div>
            </div>
            <div class="stat-box">
                <div class="stat-icon" style="background:#f8fafc; color:#64748b;">⏱️</div>
                <div class="stat-value">{total_time:.1f}s</div>
                <div class="stat-label">Agent Processing Time</div>
            </div>
        </div>
        """)

        # INTENT EXPANDER
        if intent:
            with st.expander("🧠 **Agent Insight:** How your request was understood", expanded=False):
                st.html(f"""
                <div style="display:flex; gap: 2rem;">
                    <div style="flex:1;">
                        <p style="margin:0; color:#64748b; font-size:0.85rem; font-weight:600;">EXTRACTED CITY</p>
                        <p style="font-size:1.1rem; font-weight:500; color:#0f172a;">📍 {intent.get('city', 'Not specified')}</p>
                    </div>
                    <div style="flex:2;">
                        <p style="margin:0; color:#64748b; font-size:0.85rem; font-weight:600;">CATEGORIES NEEDED</p>
                        <p style="font-size:1.1rem; font-weight:500; color:#0f172a;">📂 {', '.join(intent.get('categories', []))}</p>
                    </div>
                    <div style="flex:2;">
                        <p style="margin:0; color:#64748b; font-size:0.85rem; font-weight:600;">IDENTIFIED NEEDS</p>
                        <p style="font-size:1.1rem; font-weight:500; color:#0f172a;">💡 {', '.join(intent.get('needs', []))}</p>
                    </div>
                </div>
                """)

        # ============================================================
        # PREMIUM RESOURCE CARDS
        # ============================================================
        
        st.html("<h2 style='font-size: 1.8rem; font-weight: 700; color: #0f172a; margin: 2rem 0 1rem 0;'>🏆 Best Recommended Options</h2>")

        if not recommendations:
            st.info("No matching resources found. Try broadening your search or selecting 'Any City'.")
        else:
            for i, rec in enumerate(recommendations[:10]):  # Show top 10
                score = rec.get("match_score", 0)
                
                # Dynamic score colors
                if score >= 80:
                    score_color = "#22c55e" # Green
                elif score >= 50:
                    score_color = "#f59e0b" # Orange
                else:
                    score_color = "#ef4444" # Red

                emergency_tag = '<span class="pill-tag tag-emergency">🚨 24/7 Emergency Support</span>' if rec.get("emergency") else ""
                category_tag = f'<span class="pill-tag tag-category">📂 {rec.get("category", "")}</span>'
                
                services_html = "".join([f'<span class="pill-tag tag-service">{svc}</span>' for svc in rec.get("services", [])[:4]])
                if len(rec.get("services", [])) > 4:
                    services_html += f'<span class="pill-tag tag-service">+{len(rec.get("services", [])) - 4} more</span>'

                st.html(f"""
                <div class="resource-card">
                    <div class="card-header">
                        <div>
                            <div class="card-subtitle">
                                <span>📍 {rec.get('city', '')}, {rec.get('state', '')}</span>
                                <span>•</span>
                                <span>{rec.get('address', 'Address not listed')}</span>
                            </div>
                            <h3 class="card-title">{i+1}. {rec.get('name', 'Unknown')}</h3>
                            <div style="margin-top: 0.8rem;">
                                {emergency_tag}
                                {category_tag}
                                {services_html}
                            </div>
                        </div>
                        <div class="score-container">
                            <div class="score-value" style="color: {score_color};">{score}</div>
                            <div class="score-label">Match Score</div>
                        </div>
                    </div>
                </div>
                """)

                with st.expander(f"View Full Details & AI Reasoning", expanded=(i == 0)):
                    col_info, col_ai = st.columns([1, 1.2])
                    
                    with col_info:
                        st.html(f"""
                        <h4 style="color:#0f172a; margin-top:0;">Contact Details</h4>
                        <p style="margin:0; color:#475569;">📞 <b>Phone:</b> {rec.get('phone', 'N/A')}</p>
                        <p style="margin:0; color:#475569;">🌐 <b>Website:</b> <a href="{rec.get('website', '#')}">{rec.get('website', 'N/A')}</a></p>
                        <p style="margin:0; color:#475569;">🕒 <b>Hours:</b> {rec.get('opening_hours', 'N/A')}</p>
                        """)
                        
                        languages = rec.get("languages", [])
                        if languages:
                            st.html(f"<p style='margin:0; color:#475569; margin-top:0.5rem;'>🗣️ <b>Languages:</b> {', '.join(languages)}</p>")

                        accessibility = rec.get("accessibility", [])
                        if accessibility:
                            st.html(f"<p style='margin:0; color:#475569;'>♿ <b>Accessibility:</b> {', '.join(accessibility)}</p>")

                    with col_ai:
                        st.html("<h4 style='color:#0f172a; margin-top:0;'>💡 AI Reasoning</h4>")
                        st.info(rec.get("reasoning", "No reasoning available."))

                        next_steps = rec.get("next_steps", [])
                        if next_steps:
                            st.html("<p style='font-weight:600; font-size:0.9rem; margin:1rem 0 0.5rem 0; color:#333;'>Action Steps:</p>")
                            for step in next_steps:
                                st.html(f"<div style='background:#f8fafc; border-left:3px solid #3b82f6; padding:0.5rem 1rem; margin-bottom:0.4rem; font-size:0.9rem; color:#475569;'>{step}</div>")

        # ============================================================
        # AGENT TIMELINE LOGS
        # ============================================================
        st.html("<br>")
        timeline = results.get("timeline", [])
        
        if timeline:
            with st.expander("🛠️ **View System Architecture Logs** (Developer Trace)", expanded=False):
                st.html("<div style='background:#0f172a; padding:1.5rem; border-radius:12px; font-family:monospace;'>")
                for log in timeline:
                    agent = log.get("agent", "")
                    action = log.get("action", "")
                    details = log.get("details", "")
                    duration = log.get("duration_ms", 0)
                    
                    if action == "completed": color = "#22c55e"
                    elif action == "started": color = "#3b82f6"
                    elif action == "tool_call": color = "#eab308"
                    elif action == "warning": color = "#ef4444"
                    else: color = "#a855f7"

                    st.html(f"""
                    <div style="margin-bottom:0.5rem; border-left:2px solid {color}; padding-left:1rem;">
                        <span style="color:{color}; font-weight:bold;">[{agent}]</span> 
                        <span style="color:#e2e8f0;">{action}</span>
                        <span style="color:#64748b; font-size:0.8rem;">({duration:.0f}ms)</span>
                        <br><span style="color:#94a3b8; font-size:0.9rem;">{details}</span>
                    </div>
                    """)
                st.html("</div>")

        # ============================================================
        # DOWNLOAD REPORTS
        # ============================================================
        st.html("<hr style='border:none; border-top:1px solid #e2e8f0; margin:2.5rem 0;'>")
        st.html("<h3 style='font-size:1.4rem; font-weight:700; color:#0f172a; margin-bottom:1rem;'>📥 Export Results</h3>")

        reports = results.get("reports", {})
        dl1, dl2, dl3 = st.columns(3)

        with dl1:
            md_content = reports.get("markdown", {}).get("content", "")
            if md_content:
                st.download_button("📄 Download PDF/Markdown", data=md_content, file_name="community_report.md", mime="text/markdown", use_container_width=True)

        with dl2:
            json_content = reports.get("json", {}).get("content", "")
            if json_content:
                st.download_button("📋 Download JSON API Format", data=json_content, file_name="community_report.json", mime="application/json", use_container_width=True)

        with dl3:
            csv_result = reports.get("csv", {}).get("save_result", {})
            csv_path = csv_result.get("filepath", "")
            if csv_path and os.path.exists(csv_path):
                with open(csv_path, "r", encoding="utf-8") as f:
                    csv_data = f.read()
                st.download_button("📊 Download Excel/CSV Data", data=csv_data, file_name="community_resources.csv", mime="text/csv", use_container_width=True)

        st.session_state["last_results"] = results

# ============================================================
# INTERACTIVE EMPTY STATE
# ============================================================
if not search_clicked and "last_results" not in st.session_state:
    st.html("<h3 style='font-size:1.3rem; font-weight:600; color:#475569; margin-top:2rem;'>💡 Try an AI-assisted query:</h3>")
    
    st.html("""
    <div class="chip-container">
        <div class="suggestion-chip">💼 "I lost my job and need food and rent assistance in Chicago"</div>
        <div class="suggestion-chip">🧠 "I need mental health support and counseling in New York"</div>
        <div class="suggestion-chip">🚨 "Emergency shelter needed in Houston tonight"</div>
        <div class="suggestion-chip">⚖️ "Legal aid for immigration case in Los Angeles"</div>
    </div>
    <p style="color:#94a3b8; font-size:0.85rem; margin-top:1rem;">* Copy/paste a prompt above into the search box to see the agents in action.</p>
    """)
