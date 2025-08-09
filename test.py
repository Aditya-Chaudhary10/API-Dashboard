# dashboard.py — Demo Dashboard (full black) + fixed Select/Spinner + CSV export + transcript parsing
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from datetime import datetime
import json
import re
from io import StringIO

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Demo Dashboard",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = "http://127.0.0.1:8000"

# ── Global theme + robust SELECT/SPINNER fixes ────────────────────────────────
st.markdown("""
<style>
/* Base + white strip killer */
html, body, .stApp, [data-testid="stAppViewContainer"] { background:#000 !important; color:#e9edf3 !important; }
section.main .block-container { max-width:1180px; padding:0.5rem 1rem 3rem !important; }
[data-testid="stHeader"]{ background:#000 !important; }
[data-testid="stToolbar"]{ background:transparent !important; }
header{ background:#000 !important; }

/* Sidebar base */
[data-testid="stSidebar"]{ background:#000 !important; border-right:1px solid #121212; }
[data-testid="stSidebar"] *{ color:#e9edf3 !important; }

/* ---- universal inputs ---- */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
  background:#0b0b0b !important; color:#fff !important;
  border:1px solid #2a2f3a !important; border-radius:10px !important;
}
[data-testid="stTextInput"] input::placeholder{ color:#6b7381 !important; }
[data-testid="stNumberInput"] input{ text-align:center; }

/* number steppers (both states) */
[data-testid="stNumberInput"] button{
  background:#0b0b0b !important; color:#9aa4b2 !important;
  border:1px solid #2a2f3a !important; border-radius:10px !important;
}
[data-testid="stNumberInput"] button:disabled{
  opacity:1 !important; background:#0b0b0b !important; color:#555 !important; border-color:#2a2f3a !important;
}

/* ---- SELECTBOX: Streamlit + BaseWeb + portal menu ---- */
/* surface */
[data-testid="stSelectbox"] div[role="combobox"],
[data-baseweb="select"] > div{
  background:#0b0b0b !important; color:#fff !important;
  border:1px solid #2a2f3a !important; border-radius:10px !important; outline:none !important;
}
/* focus ring */
[data-testid="stSelectbox"] div[role="combobox"]:focus,
[data-testid="stSelectbox"] div[role="combobox"]:focus-within,
[data-baseweb="select"] > div:focus,
[data-baseweb="select"] > div:focus-within{
  border-color:#3a6df0 !important;
  box-shadow:0 0 0 3px rgba(58,109,240,.25) !important;
}
/* inner text + caret */
[data-testid="stSelectbox"] div[role="combobox"] *,
[data-baseweb="select"] *{
  color:#e9edf3 !important; background:transparent !important;
}
[data-testid="stSelectbox"] svg, [data-baseweb="select"] svg{
  fill:#e9edf3 !important; color:#e9edf3 !important;
}
/* dropdown portal (menu) */
[data-baseweb="popover"], [data-baseweb="menu"]{
  background:#0b0b0b !important; color:#fff !important;
  border:1px solid #2a2f3a !important; border-radius:10px !important;
}
div[role="listbox"]{ background:#0b0b0b !important; color:#fff !important; border:1px solid #2a2f3a !important; }
div[role="option"]{ background:transparent !important; color:#fff !important; }
div[role="option"][aria-selected="true"], div[role="option"]:hover{ background:#121212 !important; }

/* ---- Spinner / Status ---- */
[data-testid="stSpinner"], [data-testid="stStatus"], div[role="status"]{
  background:#0b0b0b !important; color:#e9edf3 !important;
  border:1px solid #2a2f3a !important; border-radius:8px !important;
}
[data-testid="stSpinner"] svg, [data-testid="stStatus"] svg, div[role="status"] svg{
  stroke:#87b0ff !important; fill:#87b0ff !important;
}

/* Title */
.hero{ display:flex; gap:.8rem; align-items:center; margin:.25rem 0 .5rem 0; }
.hero h1{
  margin:0; padding:0;
  background:linear-gradient(90deg,#ffffff 0%, #87b0ff 55%, #70ffd3 100%);
  -webkit-background-clip:text; background-clip:text; color:transparent;
  font-weight:900; letter-spacing:.4px;
}
.subtle{ color:#9aa4b2; margin-top:-.25rem; }

/* Section card */
.section{
  background:linear-gradient(180deg, rgba(16,16,16,.85), rgba(8,8,8,.85));
  border:1px solid #171717; border-radius:16px;
  padding:1.1rem 1.2rem; box-shadow:0 0 0 1px rgba(255,255,255,0.02) inset, 0 10px 20px rgba(0,0,0,.35);
  margin:1rem 0;
}
.section h2{ margin:0; padding:0; display:flex; align-items:center; gap:.6rem; }
.section h2 .emoji{ font-size:1.25rem; }

/* Metrics */
[data-testid="stMetric"]{ background:transparent !important; }
[data-testid="stMetricValue"]{ color:#fff !important; font-size:2.25rem !important; font-weight:900 !important; opacity:1 !important; }
[data-testid="stMetricLabel"]{ color:#cfd6df !important; font-weight:700 !important; opacity:1 !important; }
[data-testid="stMetricDelta"]{ font-size:.95rem !important; font-weight:800 !important; opacity:1 !important; }
[data-testid="stMetricDelta"] [style*="rgb(0, 128, 0)"]{ color:#45d27d !important; }
[data-testid="stMetricDelta"] [style*="rgb(255, 0, 0)"]{ color:#ff6b7a !important; }

/* Cards & call list */
.card,.call-card{ background:#0b0b0b; border:1px solid #1a1a1a; border-radius:14px; padding:1rem; transition:.15s ease; }
.call-card:hover{ background:#121212; border-color:#2c2c2c; }
.badge{ padding:.25rem .5rem; border-radius:.45rem; font-size:.8rem; font-weight:700; display:inline-block; }
.success-badge{ background:rgba(40,167,69,.18); color:#45d27d; border:1px solid rgba(40,167,69,.35); }
.error-badge{ background:rgba(220,53,69,.18); color:#ff6b7a; border:1px solid rgba(220,53,69,.35); }
.neutral-badge{ background:rgba(255,193,7,.14); color:#ffd666; border:1px solid rgba(255,193,7,.30); }
.sentiment-chip{ padding:.25rem .5rem; border-radius:.45rem; font-weight:700; border:1px solid #344052; }

/* Buttons */
.stButton > button{
  background:#2a66cc !important; color:#fff !important; border:1px solid #2a66cc !important;
  border-radius:10px !important; padding:.45rem .95rem; font-weight:800;
}
.stButton > button:hover{ background:#255ab6 !important; border-color:#255ab6 !important; }

/* DataFrame & scrollbars */
[data-testid="stDataFrame"] div[role="grid"]{ background:#0b0b0b !important; color:#e9edf3 !important; }
*::-webkit-scrollbar{ width:12px; height:12px; }
*::-webkit-scrollbar-thumb{ background:#1f1f1f; border-radius:10px; border:2px solid #000; }
*::-webkit-scrollbar-track{ background:#000; }
</style>
""", unsafe_allow_html=True)

# ── API helpers ────────────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def fetch_analytics_data(agent_id=None):
    url = f"{API_BASE_URL}/analytics/summary"
    if agent_id and agent_id != "all": url += f"?agent_id={agent_id}"
    r = requests.get(url);  return r.json() if r.status_code == 200 else None

@st.cache_data(ttl=60)
def fetch_calls_data(agent_id=None, limit=100):
    url = f"{API_BASE_URL}/calls?limit={limit}"
    if agent_id and agent_id != "all": url += f"&agent_id={agent_id}"
    r = requests.get(url);  return r.json() if r.status_code == 200 else []

@st.cache_data(ttl=300)
def fetch_agents_data():
    r = requests.get(f"{API_BASE_URL}/agents")
    return r.json() if r.status_code == 200 else []

def fetch_call_details(call_id):
    r = requests.get(f"{API_BASE_URL}/calls/{call_id}")
    return r.json() if r.status_code == 200 else None

# ── formatting & extraction ────────────────────────────────────────────────────
def format_duration(seconds):
    if not seconds: return "0:00"
    m, s = divmod(int(seconds), 60); return f"{m}:{s:02d}"

def format_timestamp(ts_ms):
    return datetime.fromtimestamp(ts_ms/1000).strftime("%d/%m/%Y %H:%M") if ts_ms else "N/A"

def sentiment_color(s):
    return {"Positive":"#45d27d","Negative":"#ff6b7a","Neutral":"#ffd666"}.get(s,"#9aa4b2")

def transcript_to_text(details: dict) -> str:
    obj = details.get("transcript_object")
    if obj and isinstance(obj, list):
        return "\n".join(f"{e.get('role','')}: {e.get('content','')}" for e in obj)
    return details.get("transcript","") or ""

def extract_from_transcript(text: str) -> dict:
    if not text: return {"extracted_name":"","extracted_phone_numbers":"","extracted_emails":""}
    phones = [re.sub(r'\s+','',p) for p in re.findall(r'(?:\+?\\d[\\d\\-\\s().]{7,}\\d)', text)]
    phones = list(dict.fromkeys(phones))
    emails = list(dict.fromkeys(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}', text)))
    m = re.search(r'(?:my name is|this is|i am|I am)\\s+([A-Z][a-z]+(?:\\s[A-Z][a-z]+)*)', text, re.I)
    return {
        "extracted_name": (m.group(1).strip() if m else ""),
        "extracted_phone_numbers": ", ".join(phones[:5]),
        "extracted_emails": ", ".join(emails[:5]),
    }

# ── components ────────────────────────────────────────────────────────────────
def call_card(call, idx):
    call_time = format_timestamp(call.get("start_timestamp"))
    duration = format_duration((call.get("duration_ms",0) or 0)/1000)
    status = call.get("call_status","unknown")
    ok = call.get("call_analysis",{}).get("call_successful",False)
    sent = call.get("call_analysis",{}).get("user_sentiment","Unknown")
    status_badge = '<span class="badge success-badge">✓ Successful</span>' if ok else '<span class="badge error-badge">✗ Unsuccessful</span>'
    sent_chip = f'<span class="sentiment-chip" style="color:{sentiment_color(sent)};background:{sentiment_color(sent)}22;">{sent}</span>'
    st.markdown(f"""
      <div class="call-card">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div>
            <strong style="color:#fff">{call_time}</strong><br>
            <small style="color:#aab3bf">Duration: {duration} &nbsp;|&nbsp; Status: {status}</small>
          </div>
          <div style="text-align:right">{status_badge}<br>{sent_chip}</div>
        </div>
      </div>
    """, unsafe_allow_html=True)
    if st.button("View Details", key=f"v_{call.get('call_id',idx)}"):
        st.session_state.selected_call_id = call.get("call_id")
        st.session_state.show_call_details = True
        st.rerun()

def call_details_ui(call_id):
    d = fetch_call_details(call_id)
    if not d:
        st.error("Failed to load call details"); return

    st.markdown(f"""<div class="section"><h2><span class="emoji">📞</span>Call Details: {call_id[:8]}…</h2>""", unsafe_allow_html=True)
    if st.button("← Back to Dashboard"): st.session_state.show_call_details=False; st.session_state.selected_call_id=None; st.rerun()

    c1,c2,c3 = st.columns(3)
    with c1: st.metric("Duration", format_duration((d.get("duration_ms",0) or 0)/1000))
    with c2: st.metric("Status", "✅ Successful" if d.get("call_analysis",{}).get("call_successful") else "❌ Failed")
    with c3: st.metric("Sentiment", d.get("call_analysis",{}).get("user_sentiment","Unknown"))

    t1,t2,t3,t4 = st.tabs(["📋 Summary","📝 Transcript","📊 Analytics","🔗 Media"])
    with t1:
        st.subheader("Call Summary")
        st.write(d.get("call_analysis",{}).get("call_summary","No summary available"))
        a,b = st.columns(2)
        with a:
            st.write(f"**Call ID:** {d.get('call_id','N/A')}")
            st.write(f"**Agent ID:** {d.get('agent_id','N/A')}")
            st.write(f"**Call Type:** {d.get('call_type','N/A')}")
            st.write(f"**Start Time:** {format_timestamp(d.get('start_timestamp'))}")
        with b:
            st.write(f"**End Time:** {format_timestamp(d.get('end_timestamp'))}")
            st.write(f"**Disconnection Reason:** {d.get('disconnection_reason','N/A')}")
            st.write(f"**In Voicemail:** {'Yes' if d.get('call_analysis',{}).get('in_voicemail') else 'No'}")

    with t2:
        st.subheader("Transcript")
        obj = d.get("transcript_object",[])
        if obj:
            for e in obj:
                role = "🤖 Agent" if e.get("role")=="agent" else ("👤 User" if e.get("role")=="user" else e.get("role",""))
                st.markdown(f"**{role}:** {e.get('content','')}")
        else:
            st.text_area("Transcript", d.get("transcript","No transcript available"), height=300)

    with t3:
        st.subheader("Performance Analytics")
        lat = d.get("latency",{})
        rows=[]
        for k,v in lat.items():
            if isinstance(v,dict) and "p50" in v:
                rows.append({"Metric":k.replace("_"," ").title(),"P50":v.get("p50",0),"P90":v.get("p90",0),"P95":v.get("p95",0)})
        if rows:
            df = pd.DataFrame(rows)
            fig = px.bar(df, x="Metric", y=["P50","P90","P95"], barmode="group", template="plotly_dark", title="Latency Distribution")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e9edf3"))
            st.plotly_chart(fig, use_container_width=True)
    with t4:
        st.subheader("Media & Downloads")
        if d.get("recording_url"):
            st.audio(d["recording_url"]); st.markdown(f"[📥 Download Recording]({d['recording_url']})")
        if d.get("public_log_url"): st.markdown(f"[📄 View Public Log]({d['public_log_url']})")
        if d.get("knowledge_base_retrieved_contents_url"):
            st.markdown(f"[📚 Knowledge Base Contents]({d['knowledge_base_retrieved_contents_url']})")
    st.markdown("</div>", unsafe_allow_html=True)

# ── CSV export ────────────────────────────────────────────────────────────────
def build_calls_csv(calls_list):
    rows=[]
    for c in calls_list:
        cid = c.get("call_id")
        d = fetch_call_details(cid) or {}
        tx = transcript_to_text(d)
        ent = extract_from_transcript(tx)
        rows.append({
            "call_id": cid,
            "agent_id": d.get("agent_id"),
            "call_type": d.get("call_type"),
            "start_time": format_timestamp(d.get("start_timestamp")),
            "duration_sec": int((d.get("duration_ms",0) or 0)/1000),
            "call_successful": d.get("call_analysis",{}).get("call_successful",False),
            "user_sentiment": d.get("call_analysis",{}).get("user_sentiment","Unknown"),
            "from_number": d.get("from_number") or "web_call",
            "to_number": d.get("to_number") or "web_call",
            "extracted_name": ent["extracted_name"],
            "extracted_phone_numbers": ent["extracted_phone_numbers"],
            "extracted_emails": ent["extracted_emails"],
        })
    df = pd.DataFrame(rows)
    buf = StringIO(); df.to_csv(buf, index=False)
    return df, buf.getvalue().encode("utf-8")

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    if "show_call_details" not in st.session_state: st.session_state.show_call_details=False
    if "selected_call_id" not in st.session_state: st.session_state.selected_call_id=None

    # Hero
    st.markdown('<div class="hero"><span style="font-size:1.35rem">🎧</span><h1>Demo Dashboard</h1></div>', unsafe_allow_html=True)
    st.markdown('<div class="subtle">Monitor your voice AI agents, calls, and performance metrics</div>', unsafe_allow_html=True)

    # Sidebar filters
    st.sidebar.header("Filters")
    agents = fetch_agents_data()
    agent_options = ["all"] + [a.get("agent_id", f"Agent {i}") for i,a in enumerate(agents)]
    selected_agent = st.sidebar.selectbox("Select Agent", agent_options)
    limit = st.sidebar.number_input("Max calls to export", min_value=10, max_value=1000, value=100, step=10)
    if st.sidebar.button("🔄 Refresh Data"): st.cache_data.clear(); st.rerun()

    analytics = fetch_analytics_data(None if selected_agent=="all" else selected_agent)
    calls = fetch_calls_data(None if selected_agent=="all" else selected_agent, limit=limit)

    if st.session_state.show_call_details and st.session_state.selected_call_id:
        call_details_ui(st.session_state.selected_call_id); return

    # Key Metrics
    st.markdown('<div class="section"><h2><span class="emoji">📊</span>Key Metrics</h2>', unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("Total Calls", (analytics or {}).get("total_calls",0))
    with c2:
        sr = (analytics or {}).get("success_rate",0.0); sc = (analytics or {}).get("successful_calls",0)
        st.metric("Success Rate", f"{sr:.1f}%", delta=f"{sc} successful")
    with c3:
        avg = (analytics or {}).get("average_duration_seconds",0)
        st.metric("Avg Duration", format_duration(avg), delta=f"Total {format_duration((analytics or {}).get('total_duration_seconds',0))}")
    with c4: st.metric("Active Agents", len(agents))
    st.markdown("</div>", unsafe_allow_html=True)

    # Analytics charts
    st.markdown('<div class="section"><h2><span class="emoji">📈</span>Analytics</h2>', unsafe_allow_html=True)
    ch1,ch2 = st.columns(2)
    with ch1:
        sent = (analytics or {}).get("sentiment_breakdown",{})
        if sent:
            df = pd.DataFrame(list(sent.items()), columns=["Sentiment","Count"])
            fig = px.pie(df, values="Count", names="Sentiment",
                         template="plotly_dark", title="User Sentiment Distribution",
                         color="Sentiment",
                         color_discrete_map={"Positive":"#45d27d","Negative":"#ff6b7a","Neutral":"#ffd666","Unknown":"#9aa4b2"})
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font=dict(color="#e9edf3"),
                              legend=dict(orientation="v", yanchor="middle", y=.5, xanchor="left", x=1.0))
            st.plotly_chart(fig, use_container_width=True)
    with ch2:
        total = (analytics or {}).get("total_calls",0); succ = (analytics or {}).get("successful_calls",0)
        df = pd.DataFrame({"Status":["Successful","Unsuccessful"], "Count":[succ, max(total-succ,0)]})
        fig = px.pie(df, values="Count", names="Status", template="plotly_dark", title="Call Success Rate",
                     color="Status", color_discrete_map={"Successful":"#45d27d","Unsuccessful":"#ff6b7a"})
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="#e9edf3"),
                          legend=dict(orientation="v", yanchor="middle", y=.5, xanchor="left", x=1.0))
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # Call history & export
    st.markdown('<div class="section"><h2><span class="emoji">📞</span>Call History & Export</h2>', unsafe_allow_html=True)
    toolbar = st.columns([3,1])
    with toolbar[0]:
        search = st.text_input("🔎 Search calls...", placeholder="Search by call ID, agent ID, sentiment, etc.")
    with toolbar[1]:
        do_export = st.button("⬇️ Export Calls CSV", use_container_width=True)
    filtered = calls if not search else [c for c in calls if search.lower() in str(c).lower()]
    st.write(f"Showing {len(filtered)} calls")
    if do_export:
        with st.spinner("Building CSV (fetching each call’s details)…"):
            df, csv_bytes = build_calls_csv(filtered)
        st.success(f"Prepared {len(df)} rows.")
        st.download_button("Download CSV", data=csv_bytes,
                           file_name=f"retell_calls_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                           mime="text/csv", use_container_width=True)

    for i, call in enumerate(filtered[:20]):
        call_card(call, i)
    if len(filtered) > 20:
        st.info(f"Showing first 20 of {len(filtered)} calls. Use search to narrow results.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="subtle" style="margin-top:1rem">*Demo Dashboard powered by Retell AI API*</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
