# dashboard.py — full-black Streamlit dashboard (sidebar + charts + metrics), no COST metric
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime
import json
import matplotlib.pyplot as plt
# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Retell AI Dashboard",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = "http://127.0.0.1:8000"

# ── Global dark/black CSS (app, sidebar, inputs, charts, scrollbars, metrics) ─
st.markdown("""
<style>
/* App background */
html, body, .stApp, [data-testid="stAppViewContainer"], section.main > div {
  background: #000 !important; color: #e9edf3 !important;
}

/* Sidebar full dark */
[data-testid="stSidebar"], [data-testid="stSidebarNav"] {
  background: #000 !important; color: #e9edf3 !important;
}
[data-testid="stSidebar"] * { color: #e9edf3 !important; }
[data-testid="stSidebar"] select, [data-testid="stSidebar"] button, [data-testid="stSidebar"] input {
  background: #0a0a0a !important; border: 1px solid #2a2f3a !important; color: #fff !important; border-radius: 8px !important;
}

/* Headings brighter */
h1, h2, h3, h4, h5, h6 { color: #f2f5f8 !important; }

/* Tabs */
button[role="tab"] span { color: #c9d2dc !important; opacity: 1 !important; }
button[role="tab"][aria-selected="true"] span { color: #ffffff !important; font-weight: 700 !important; }

/* Metrics (fix washed-out numbers) */
[data-testid="stMetricValue"] { color: #ffffff !important; font-size: 2.1rem !important; font-weight: 800 !important; opacity: 1 !important; }
[data-testid="stMetricLabel"] { color: #cfd6df !important; font-weight: 600 !important; opacity: 1 !important; }
[data-testid="stMetricDelta"] { font-size: 0.95rem !important; font-weight: 700 !important; opacity: 1 !important; }
[data-testid="stMetricDelta"] [style*="rgb(0, 128, 0)"] { color: #45d27d !important; }
[data-testid="stMetricDelta"] [style*="rgb(255, 0, 0)"] { color: #ff6b7a !important; }

/* Cards */
.call-card, .metric-card {
  background: #0a0a0a !important; border: 1px solid #1f1f1f !important; border-radius: 12px !important;
  padding: 1rem !important; margin-bottom: 0.6rem !important;
}
.call-card:hover { background: #121212 !important; border-color: #323232 !important; }

/* Badges */
.badge { padding:.25rem .5rem; border-radius:.35rem; font-size:.8rem; font-weight:700; display:inline-block; }
.success-badge { background: rgba(40,167,69,.18); color: #45d27d; border: 1px solid rgba(40,167,69,.35); }
.error-badge   { background: rgba(220,53,69,.18); color: #ff6b7a; border: 1px solid rgba(220,53,69,.35); }
.neutral-badge { background: rgba(255,193,7,.14); color: #ffd666; border: 1px solid rgba(255,193,7,.30); }
.sentiment-chip { padding:.25rem .5rem; border-radius:.35rem; font-weight:700; border:1px solid #344052; }

/* Inputs */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] div[role="combobox"] {
  background: #0a0a0a !important; color: #ffffff !important;
  border: 1px solid #2a2f3a !important; border-radius: 8px !important;
}
[data-testid="stTextInput"] input::placeholder { color: #6b7381 !important; }

/* Buttons */
.stButton > button { background: #2a66cc !important; color: #fff !important; border: 1px solid #2a66cc !important; border-radius: 8px !important; }
.stButton > button:hover { background: #255ab6 !important; border-color: #255ab6 !important; }

/* Tables */
[data-testid="stDataFrame"] div[role="grid"] { background: #0a0a0a !important; color: #e9edf3 !important; }

/* Scrollbars (dark) */
*::-webkit-scrollbar { width: 12px; height: 12px; }
*::-webkit-scrollbar-thumb { background: #1f1f1f; border-radius: 10px; border: 2px solid #000; }
*::-webkit-scrollbar-track { background: #000; }

/* Section spacing */
section.main .block-container { padding-top: 1.25rem !important; }
</style>
""", unsafe_allow_html=True)

# ── Data helpers ───────────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def fetch_analytics_data(agent_id=None):
    try:
        url = f"{API_BASE_URL}/analytics/summary"
        if agent_id and agent_id != "all":
            url += f"?agent_id={agent_id}"
        r = requests.get(url)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None

@st.cache_data(ttl=60)
def fetch_calls_data(agent_id=None, limit=100):
    try:
        url = f"{API_BASE_URL}/calls?limit={limit}"
        if agent_id and agent_id != "all":
            url += f"&agent_id={agent_id}"
        r = requests.get(url)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []

@st.cache_data(ttl=300)
def fetch_agents_data():
    try:
        r = requests.get(f"{API_BASE_URL}/agents")
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []

def fetch_call_details(call_id):
    try:
        r = requests.get(f"{API_BASE_URL}/calls/{call_id}")
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None

# ── Formatting helpers ────────────────────────────────────────────────────────
def format_duration(seconds):
    if seconds is None: return "0:00"
    m = int(seconds // 60); s = int(seconds % 60)
    return f"{m}:{s:02d}"

def format_timestamp(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000).strftime("%d/%m/%Y %H:%M") if ts_ms else "N/A"

def sentiment_color(s):
    return {"Positive":"#45d27d","Negative":"#ff6b7a","Neutral":"#ffd666"}.get(s,"#9aa4b2")

# ── UI components ──────────────────────────────────────────────────────────────
def display_call_card(call, index):
    call_time = format_timestamp(call.get("start_timestamp"))
    duration = format_duration((call.get("duration_ms", 0) or 0) / 1000)
    call_status = call.get("call_status", "unknown")
    ok = call.get("call_analysis", {}).get("call_successful", False)
    user_sentiment = call.get("call_analysis", {}).get("user_sentiment", "Unknown")

    status_badge = '<span class="badge success-badge">✓ Successful</span>' if ok \
                   else '<span class="badge error-badge">✗ Unsuccessful</span>'

    sentiment_chip = f'<span class="sentiment-chip" style="color:{sentiment_color(user_sentiment)}; background:{sentiment_color(user_sentiment)}22;">{user_sentiment}</span>'

    card_html = f"""
    <div class="call-card">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <strong style="color:#ffffff;">{call_time}</strong><br>
          <small style="color:#aab3bf;">Duration: {duration} &nbsp;|&nbsp; Status: {call_status}</small>
        </div>
        <div style="text-align:right;">
          {status_badge}<br>
          {sentiment_chip}
        </div>
      </div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)
    if st.button("View Details", key=f"btn_{call.get('call_id', index)}"):
        st.session_state.selected_call_id = call.get("call_id")
        st.session_state.show_call_details = True
        st.rerun()

def display_call_details(call_id):
    call_details = fetch_call_details(call_id)
    if not call_details:
        st.error("Failed to load call details"); return

    st.header(f"📞 Call Details: {call_id[:8]}…")

    if st.button("← Back to Dashboard"):
        st.session_state.show_call_details = False
        st.session_state.selected_call_id = None
        st.rerun()

    # ── NO COST METRIC HERE ──
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Duration", format_duration((call_details.get("duration_ms", 0) or 0) / 1000))
    with c2:
        ok = call_details.get("call_analysis", {}).get("call_successful", False)
        st.metric("Status", "✅ Successful" if ok else "❌ Failed")
    with c3:
        st.metric("Sentiment", call_details.get("call_analysis", {}).get("user_sentiment", "Unknown"))

    tab1, tab2, tab3, tab4 = st.tabs(["📋 Summary", "📝 Transcript", "📊 Analytics", "🔗 Media"])

    with tab1:
        st.subheader("Call Summary")
        st.write(call_details.get("call_analysis", {}).get("call_summary", "No summary available"))
        i1, i2 = st.columns(2)
        with i1:
            st.write(f"**Call ID:** {call_details.get('call_id','N/A')}")
            st.write(f"**Agent ID:** {call_details.get('agent_id','N/A')}")
            st.write(f"**Call Type:** {call_details.get('call_type','N/A')}")
            st.write(f"**Start Time:** {format_timestamp(call_details.get('start_timestamp'))}")
        with i2:
            st.write(f"**End Time:** {format_timestamp(call_details.get('end_timestamp'))}")
            st.write(f"**Disconnection Reason:** {call_details.get('disconnection_reason','N/A')}")
            st.write(f"**In Voicemail:** {'Yes' if call_details.get('call_analysis', {}).get('in_voicemail') else 'No'}")

    with tab2:
        st.subheader("Call Transcript")
        transcript_obj = call_details.get("transcript_object", [])
        if transcript_obj:
            for entry in transcript_obj:
                role = entry.get("role", "unknown")
                content = entry.get("content", "")
                prefix = "🤖 Agent" if role == "agent" else "👤 User" if role == "user" else role.title()
                st.markdown(f"**{prefix}:** {content}")
        else:
            st.text_area("Transcript", call_details.get("transcript", "No transcript available"), height=300)

    with tab3:
        st.subheader("Performance Analytics")
        latency = call_details.get("latency", {})
        if latency:
            rows = []
            for metric_type, values in latency.items():
                if isinstance(values, dict) and "p50" in values:
                    rows.append({
                        "Metric": metric_type.replace("_"," ").title(),
                        "P50": values.get("p50", 0),
                        "P90": values.get("p90", 0),
                        "P95": values.get("p95", 0),
                    })
            if rows:
                df = pd.DataFrame(rows)
                fig = px.bar(df, x="Metric", y=["P50","P90","P95"], title="Latency Distribution",
                             barmode="group", template="plotly_dark")
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#e9edf3"), legend=dict(font=dict(color="#e9edf3"))
                )
                st.plotly_chart(fig, use_container_width=True)

        token_usage = call_details.get("llm_token_usage", {})
        if token_usage:
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Average Tokens", token_usage.get("average", 0))
            with c2: st.metric("Total Requests", token_usage.get("num_requests", 0))
            with c3: st.metric("Total Tokens", sum(token_usage.get("values", [])))

    with tab4:
        st.subheader("Media & Downloads")
        rec = call_details.get("recording_url")
        if rec:
            st.audio(rec); st.markdown(f"[📥 Download Recording]({rec})")
        else:
            st.info("No recording available for this call")
        if call_details.get("public_log_url"):
            st.markdown(f"[📄 View Public Log]({call_details['public_log_url']})")
        if call_details.get("knowledge_base_retrieved_contents_url"):
            st.markdown(f"[📚 Knowledge Base Contents]({call_details['knowledge_base_retrieved_contents_url']})")

        if st.button("📋 Prepare Raw Call Data"):
            st.download_button(
                label="Download JSON",
                data=json.dumps(call_details, indent=2),
                file_name=f"call_{call_id[:8]}.json",
                mime="application/json"
            )

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    if "show_call_details" not in st.session_state:
        st.session_state.show_call_details = False
    if "selected_call_id" not in st.session_state:
        st.session_state.selected_call_id = None

    if st.session_state.show_call_details and st.session_state.selected_call_id:
        display_call_details(st.session_state.selected_call_id)
        return

    st.title("🎧 Retell AI Dashboard")
    st.markdown("Monitor your voice AI agents, calls, and performance metrics")

    st.sidebar.header("Filters")
    agents = fetch_agents_data()
    agent_options = ["all"] + [a.get("agent_id", f"Agent {i}") for i, a in enumerate(agents)]
    selected_agent = st.sidebar.selectbox("Select Agent", agent_options)

    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear(); st.rerun()

    analytics = fetch_analytics_data(selected_agent if selected_agent != "all" else None)
    calls = fetch_calls_data(selected_agent if selected_agent != "all" else None)

    if not analytics:
        st.error("Failed to load analytics data"); return

    st.header("📊 Key Metrics")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Calls", analytics.get("total_calls", 0))
    with c2:
        sr = analytics.get("success_rate", 0.0)
        st.metric("Success Rate", f"{sr:.1f}%", delta=f"{analytics.get('successful_calls', 0)} successful")
    with c3:
        avg = analytics.get("average_duration_seconds", 0)
        st.metric("Avg Duration", format_duration(avg),
                  delta=f"Total {format_duration(analytics.get('total_duration_seconds', 0))}")
    with c4:
        st.metric("Active Agents", len(agents))

    st.header("📈 Analytics")
    cc1, cc2 = st.columns(2)
    with cc1:
        sentiment_data = analytics.get("sentiment_breakdown", {})
        if sentiment_data:
            df = pd.DataFrame(list(sentiment_data.items()), columns=["Sentiment", "Count"])
            fig = px.pie(df, values="Count", names="Sentiment", title="User Sentiment Distribution",
                         template="plotly_dark",
                         color="Sentiment",
                         color_discrete_map={
                             "Positive": "#45d27d", "Negative": "#ff6b7a",
                             "Neutral":  "#ffd666", "Unknown": "#9aa4b2",
                         })
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e9edf3"), legend=dict(font=dict(color="#e9edf3"))
            )
            st.plotly_chart(fig, use_container_width=True)
    with cc2:
        total = analytics.get("total_calls", 0)
        succ = analytics.get("successful_calls", 0)
        df = pd.DataFrame({"Status": ["Successful", "Unsuccessful"],
                           "Count": [succ, max(total - succ, 0)]})
        fig = px.pie(df, values="Count", names="Status", title="Call Success Rate",
                     template="plotly_dark",
                     color="Status",
                     color_discrete_map={"Successful": "#45d27d", "Unsuccessful": "#ff6b7a"})
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e9edf3"), legend=dict(font=dict(color="#e9edf3"))
        )
        st.plotly_chart(fig, use_container_width=True)

    st.header("📞 Call History")
    if calls:
        search = st.text_input("🔍 Search calls...", placeholder="Search by call ID, agent ID, etc.")
        filtered = calls if not search else [c for c in calls if search.lower() in str(c).lower()]
        st.write(f"Showing {len(filtered)} calls")
        for i, call in enumerate(filtered[:20]):
            display_call_card(call, i)
        if len(filtered) > 20:
            st.info(f"Showing first 20 of {len(filtered)} calls. Use search to narrow results.")
    else:
        st.info("No call data available")

    st.markdown("---")
    st.markdown("*Dashboard powered by Retell AI API*")

if __name__ == "__main__":
    main()
