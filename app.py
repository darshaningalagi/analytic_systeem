"""
Call Center Analytics & Predictive Intelligence System
======================================================
Run:  streamlit run app.py
"""

import warnings
warnings.filterwarnings("ignore")

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime

from generate_data import generate_call_center_data
import analytics as an

# ── page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Call Center Analytics & Predictive Intelligence",
    page_icon="📞",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── colour palette ────────────────────────────────────────────────────────────
BLUE   = "#1a73e8"
GREEN  = "#34a853"
ORANGE = "#fbbc04"
RED    = "#ea4335"
PURPLE = "#8e44ad"
TEAL   = "#00897b"
COLORS = [BLUE, GREEN, ORANGE, RED, PURPLE, TEAL,
          "#e67e22","#2ecc71","#e74c3c","#3498db"]

# ── custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .block-container { padding-top: 1rem; }
    h1 { color: #1a73e8; font-size: 2rem; }
    h2 { color: #1a1a2e; font-size: 1.4rem; }
    .kpi-card {
        background: white;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 4px solid #1a73e8;
        margin-bottom: 10px;
    }
    .kpi-value { font-size: 1.7rem; font-weight: 700; color: #1a73e8; }
    .kpi-label { font-size: 0.82rem; color: #666; font-weight: 500; }
    .section-header {
        background: linear-gradient(90deg, #1a73e8, #00897b);
        color: white;
        padding: 10px 18px;
        border-radius: 8px;
        margin: 20px 0 12px 0;
        font-size: 1.05rem;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab"] { font-size: 0.95rem; font-weight: 500; }
    .stTabs [aria-selected="true"] { color: #1a73e8 !important; border-bottom: 3px solid #1a73e8; }
</style>
""", unsafe_allow_html=True)

# ── sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📞 Call Center Analytics")
    st.markdown("---")
    st.markdown("### 📂 Data Source")
    data_source = st.radio("Choose data source:", ["Use Sample Data", "Upload CSV"])

    df_raw = None
    if data_source == "Upload CSV":
        uploaded = st.file_uploader("Upload call center CSV", type=["csv"])
        if uploaded:
            df_raw = pd.read_csv(uploaded, parse_dates=["timestamp","date"])
            st.success(f"✅ Loaded {len(df_raw):,} records")
    else:
        n = st.slider("Number of records", 500, 5000, 2000, 500)
        if st.button("🔄 Generate Sample Data", type="primary"):
            st.session_state["df"] = generate_call_center_data(n)
        if "df" not in st.session_state:
            st.session_state["df"] = generate_call_center_data(2000)
        df_raw = st.session_state["df"]

    st.markdown("---")
    if df_raw is not None:
        st.markdown("### 🔍 Filters")
        channels   = st.multiselect("Channel", df_raw["channel"].unique(), default=list(df_raw["channel"].unique()))
        agents     = st.multiselect("Agent", sorted(df_raw["agent_id"].unique()), default=list(df_raw["agent_id"].unique()))
        date_range = st.date_input("Date Range", [df_raw["date"].min(), df_raw["date"].max()])

    st.markdown("---")
    st.markdown("<small>**Call Center Analytics v1.0**<br>Powered by Python · Streamlit · Plotly</small>", unsafe_allow_html=True)

# ── guard ──────────────────────────────────────────────────────────────────────
if df_raw is None:
    st.title("📞 Call Center Analytics & Predictive Intelligence System")
    st.info("👈 Please generate sample data or upload a CSV from the sidebar.")
    st.stop()

# ── apply filters ──────────────────────────────────────────────────────────────
df = df_raw.copy()
if "channels" in dir() and channels:
    df = df[df["channel"].isin(channels)]
if "agents" in dir() and agents:
    df = df[df["agent_id"].isin(agents)]
if "date_range" in dir() and len(date_range) == 2:
    df = df[(df["date"] >= pd.Timestamp(date_range[0])) &
            (df["date"] <= pd.Timestamp(date_range[1]))]

# ── title ──────────────────────────────────────────────────────────────────────
st.title("📞 Call Center Analytics & Predictive Intelligence System")
st.markdown(f"**Dataset:** {len(df):,} calls &nbsp;|&nbsp; "
            f"**Period:** {df['date'].min().strftime('%b %d, %Y')} – {df['date'].max().strftime('%b %d, %Y')}")

# ── KPIs ───────────────────────────────────────────────────────────────────────
kpis = an.compute_kpis(df)
st.markdown('<div class="section-header">📊 Key Performance Indicators</div>', unsafe_allow_html=True)

kpi_items = list(kpis.items())
cols = st.columns(6)
borders = [BLUE,RED,GREEN,ORANGE,PURPLE,TEAL,BLUE,RED,GREEN,ORANGE,PURPLE,TEAL]
for i, (label, value) in enumerate(kpi_items[:6]):
    with cols[i]:
        st.markdown(f"""
        <div class="kpi-card" style="border-left-color:{borders[i]}">
            <div class="kpi-value" style="color:{borders[i]}">{value:,}</div>
            <div class="kpi-label">{label}</div>
        </div>""", unsafe_allow_html=True)

cols2 = st.columns(6)
for i, (label, value) in enumerate(kpi_items[6:12]):
    with cols2[i]:
        st.markdown(f"""
        <div class="kpi-card" style="border-left-color:{borders[i+6]}">
            <div class="kpi-value" style="color:{borders[i+6]}">{value}</div>
            <div class="kpi-label">{label}</div>
        </div>""", unsafe_allow_html=True)

# ── TABS ───────────────────────────────────────────────────────────────────────
tabs = st.tabs([
    "📈 Call Volume",
    "⏱️ Handling Time",
    "📋 Service Level",
    "👤 Agent Performance",
    "😊 Customer Insights",
    "💰 Cost Analysis",
    "🔮 Forecasting",
    "📄 Raw Data",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 – CALL VOLUME
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[0]:
    st.markdown('<div class="section-header">📈 Call Volume Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    # Hourly
    with c1:
        hv = an.hourly_volume(df)
        fig = px.bar(hv, x="hour", y="call_count",
                     title="Calls by Hour of Day",
                     color="call_count", color_continuous_scale="Blues",
                     labels={"hour":"Hour","call_count":"Calls"})
        fig.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig, use_container_width=True)

    # Day of Week
    with c2:
        dv = an.dow_volume(df)
        fig = px.bar(dv, x="day_of_week", y="call_count",
                     title="Calls by Day of Week",
                     color="call_count", color_continuous_scale="Teal",
                     labels={"day_of_week":"Day","call_count":"Calls"})
        fig.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    # Monthly
    with c3:
        mv = an.monthly_volume(df)
        fig = px.line(mv, x="month", y="call_count",
                      title="Monthly Call Volume",
                      markers=True,
                      labels={"month":"Month","call_count":"Calls"})
        fig.update_traces(line_color=BLUE, line_width=2.5)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

    # Channel mix
    with c4:
        cm = an.channel_mix(df)
        fig = px.pie(cm, names="channel", values="count",
                     title="Call Channel Distribution",
                     color_discrete_sequence=COLORS, hole=0.4)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

    # Call reason
    st.markdown("#### 📌 Call Reason Distribution")
    rd = an.reason_distribution(df)
    fig = px.bar(rd, x="count", y="call_reason", orientation="h",
                 title="Call Volume by Reason",
                 color="count", color_continuous_scale="Sunset",
                 labels={"call_reason":"Reason","count":"Calls"})
    fig.update_layout(height=420, showlegend=False, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 – HANDLING TIME
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    st.markdown('<div class="section-header">⏱️ Average Handling Time Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    answered = df[df["abandoned"] == 0]

    with c1:
        ac = an.aht_by_channel(df)
        fig = px.bar(ac, x="channel", y="avg_handle_time_min",
                     title="Avg Handle Time by Channel (min)",
                     color="channel", color_discrete_sequence=COLORS,
                     text="avg_handle_time_min")
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        aht_agent = answered.groupby("agent_id")["handle_time_sec"].mean().div(60).round(2).reset_index()
        aht_agent.columns = ["agent_id","avg_handle_min"]
        aht_agent = aht_agent.sort_values("avg_handle_min")
        fig = px.bar(aht_agent, x="avg_handle_min", y="agent_id", orientation="h",
                     title="Avg Handle Time by Agent (min)",
                     color="avg_handle_min", color_continuous_scale="RdYlGn_r",
                     labels={"avg_handle_min":"AHT (min)","agent_id":"Agent"})
        fig.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.histogram(answered, x=answered["handle_time_sec"].div(60),
                           nbins=40, title="Handle Time Distribution (min)",
                           labels={"x":"Handle Time (min)"},
                           color_discrete_sequence=[BLUE])
        fig.update_layout(height=360)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        wt = an.wait_time_buckets(df)
        fig = px.bar(wt, x="wait_bucket", y="count",
                     title="Wait Time Distribution",
                     color="count", color_continuous_scale="Oranges",
                     labels={"wait_bucket":"Wait Bucket","count":"Calls"})
        fig.update_layout(height=360, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 – SERVICE LEVEL
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    st.markdown('<div class="section-header">📋 Service Level & Abandonment Analysis</div>', unsafe_allow_html=True)

    # Monthly service level
    daily = df.copy()
    daily["month"] = pd.to_datetime(daily["date"]).dt.to_period("M").astype(str)
    sl_monthly = daily.groupby("month").apply(
        lambda x: pd.Series({
            "total": len(x),
            "abandoned": x["abandoned"].sum(),
            "sl_calls": (x["wait_time_sec"] <= 20).sum(),
        })
    ).reset_index()
    sl_monthly["abandon_rate"] = (sl_monthly["abandoned"] / sl_monthly["total"] * 100).round(2)
    sl_monthly["service_level"] = (sl_monthly["sl_calls"] / (sl_monthly["total"] - sl_monthly["abandoned"]) * 100).round(2)

    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=sl_monthly["month"], y=sl_monthly["service_level"],
                             name="Service Level %", marker_color=GREEN))
        fig.add_hline(y=80, line_dash="dash", line_color=RED,
                      annotation_text="Target 80%")
        fig.update_layout(title="Monthly Service Level (%)", height=380,
                          yaxis_range=[0,105])
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=sl_monthly["month"], y=sl_monthly["abandon_rate"],
                             name="Abandonment Rate %", marker_color=RED))
        fig.add_hline(y=5, line_dash="dash", line_color=ORANGE,
                      annotation_text="Target ≤5%")
        fig.update_layout(title="Monthly Abandonment Rate (%)", height=380)
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fcr_ch = df.groupby("channel")["first_call_resolution"].mean().mul(100).round(2).reset_index()
        fig = px.bar(fcr_ch, x="channel", y="first_call_resolution",
                     title="FCR Rate by Channel (%)",
                     color="channel", color_discrete_sequence=COLORS,
                     text="first_call_resolution",
                     labels={"first_call_resolution":"FCR %"})
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(height=360, showlegend=False, yaxis_range=[0,100])
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        od = an.outcome_dist(df)
        fig = px.bar(od, x="outcome", y="count",
                     title="Call Outcome Distribution",
                     color="outcome", color_discrete_sequence=COLORS,
                     labels={"outcome":"Outcome","count":"Calls"})
        fig.update_layout(height=360, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 – AGENT PERFORMANCE
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    st.markdown('<div class="section-header">👤 Agent Performance Analysis</div>', unsafe_allow_html=True)
    ap = an.agent_performance(df)

    c1, c2 = st.columns(2)
    with c1:
        ap_sort = ap.sort_values("avg_csat", ascending=False)
        fig = px.bar(ap_sort, x="agent_id", y="avg_csat",
                     title="Agent CSAT Score",
                     color="avg_csat", color_continuous_scale="RdYlGn",
                     range_color=[1,5],
                     text="avg_csat",
                     labels={"agent_id":"Agent","avg_csat":"CSAT"})
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(height=400, showlegend=False, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.scatter(ap, x="avg_handle_min", y="resolution_rate",
                         size="handled_calls", color="avg_csat",
                         hover_name="agent_id",
                         color_continuous_scale="RdYlGn",
                         range_color=[1,5],
                         title="Handle Time vs Resolution Rate",
                         labels={"avg_handle_min":"Avg Handle Time (min)",
                                 "resolution_rate":"Resolution Rate (%)","avg_csat":"CSAT"})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        ap_fcr = ap.sort_values("fcr_rate", ascending=False)
        fig = px.bar(ap_fcr, x="agent_id", y="fcr_rate",
                     title="Agent FCR Rate (%)",
                     color="fcr_rate", color_continuous_scale="Blues",
                     text="fcr_rate",
                     labels={"agent_id":"Agent","fcr_rate":"FCR %"})
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(height=380, showlegend=False, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        fig = px.bar(ap.sort_values("total_calls", ascending=False),
                     x="agent_id", y="total_calls",
                     title="Total Calls Handled per Agent",
                     color="total_calls", color_continuous_scale="Purples",
                     labels={"agent_id":"Agent","total_calls":"Calls"})
        fig.update_layout(height=380, showlegend=False, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### 📋 Full Agent Leaderboard")
    display_cols = ["agent_id","total_calls","handled_calls","avg_handle_min",
                    "avg_wait_sec","resolution_rate","fcr_rate","avg_csat","total_cost"]
    st.dataframe(
        ap[display_cols].sort_values("avg_csat", ascending=False)
          .style.background_gradient(subset=["avg_csat","resolution_rate","fcr_rate"], cmap="RdYlGn")
          .format({"avg_handle_min":"{:.2f}","avg_wait_sec":"{:.1f}",
                   "resolution_rate":"{:.1f}%","fcr_rate":"{:.1f}%",
                   "avg_csat":"{:.2f}","total_cost":"${:.2f}"}),
        use_container_width=True, height=450
    )

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 – CUSTOMER INSIGHTS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    st.markdown('<div class="section-header">😊 Customer Satisfaction & Sentiment</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        csat_dist = df[df["csat_score"].notna()]["csat_score"].value_counts().sort_index().reset_index()
        csat_dist.columns = ["score","count"]
        color_map = {1:"#ea4335",2:"#fbbc04",3:"#34a853",4:"#1a73e8",5:"#8e44ad"}
        fig = px.bar(csat_dist, x="score", y="count",
                     title="CSAT Score Distribution",
                     color="score",
                     color_discrete_map=color_map,
                     labels={"score":"CSAT Score","count":"Calls"})
        fig.update_layout(height=370, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        sd = an.sentiment_dist(df)
        fig = px.pie(sd, names="sentiment", values="count",
                     title="Customer Sentiment Distribution",
                     color="sentiment",
                     color_discrete_map={"Positive":GREEN,"Neutral":ORANGE,"Negative":RED},
                     hole=0.45)
        fig.update_layout(height=370)
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        csat_reason = df[df["csat_score"].notna()].groupby("call_reason")["csat_score"].mean().round(2).reset_index()
        csat_reason = csat_reason.sort_values("csat_score")
        fig = px.bar(csat_reason, x="csat_score", y="call_reason", orientation="h",
                     title="Avg CSAT by Call Reason",
                     color="csat_score", color_continuous_scale="RdYlGn",
                     range_color=[1,5],
                     labels={"call_reason":"Reason","csat_score":"Avg CSAT"})
        fig.update_layout(height=380, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        csat_ch = df[df["csat_score"].notna()].groupby("channel")["csat_score"].mean().round(2).reset_index()
        fig = px.bar(csat_ch, x="channel", y="csat_score",
                     title="Avg CSAT by Channel",
                     color="channel", color_discrete_sequence=COLORS,
                     text="csat_score",
                     labels={"channel":"Channel","csat_score":"Avg CSAT"})
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
        fig.update_layout(height=380, showlegend=False, yaxis_range=[0,6])
        st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 6 – COST ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[5]:
    st.markdown('<div class="section-header">💰 Cost Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        cost_ch = df.groupby("channel")["call_cost_usd"].agg(["mean","sum"]).reset_index()
        cost_ch.columns = ["channel","avg_cost","total_cost"]
        fig = make_subplots(specs=[[{"secondary_y":True}]])
        fig.add_trace(go.Bar(x=cost_ch["channel"], y=cost_ch["total_cost"],
                             name="Total Cost", marker_color=BLUE), secondary_y=False)
        fig.add_trace(go.Scatter(x=cost_ch["channel"], y=cost_ch["avg_cost"],
                                 name="Avg Cost/Call", mode="lines+markers",
                                 line=dict(color=RED, width=2)), secondary_y=True)
        fig.update_layout(title="Cost Analysis by Channel", height=380)
        fig.update_yaxes(title_text="Total Cost (USD)", secondary_y=False)
        fig.update_yaxes(title_text="Avg Cost/Call (USD)", secondary_y=True)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        cbr = an.cost_by_reason(df)
        fig = px.bar(cbr, x="total_cost", y="call_reason", orientation="h",
                     title="Total Cost by Call Reason (USD)",
                     color="avg_cost", color_continuous_scale="Reds",
                     labels={"call_reason":"Reason","total_cost":"Total Cost"},
                     text="total_cost")
        fig.update_traces(texttemplate="$%{text:.0f}", textposition="outside")
        fig.update_layout(height=380, showlegend=False, yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        cost_monthly = df.copy()
        cost_monthly["month"] = pd.to_datetime(cost_monthly["date"]).dt.to_period("M").astype(str)
        mc = cost_monthly.groupby("month")["call_cost_usd"].sum().reset_index()
        fig = px.area(mc, x="month", y="call_cost_usd",
                      title="Monthly Total Cost (USD)",
                      labels={"month":"Month","call_cost_usd":"Total Cost"},
                      color_discrete_sequence=[TEAL])
        fig.update_layout(height=360)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        cost_agent = df.groupby("agent_id")["call_cost_usd"].sum().reset_index().sort_values("call_cost_usd", ascending=False)
        fig = px.bar(cost_agent, x="agent_id", y="call_cost_usd",
                     title="Total Cost Generated per Agent (USD)",
                     color="call_cost_usd", color_continuous_scale="Oranges",
                     labels={"agent_id":"Agent","call_cost_usd":"Total Cost (USD)"})
        fig.update_layout(height=360, showlegend=False, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 7 – FORECASTING
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[6]:
    st.markdown('<div class="section-header">🔮 Predictive Analytics – Call Volume Forecasting</div>', unsafe_allow_html=True)

    forecast_days = st.slider("Forecast horizon (days)", 7, 90, 30)

    try:
        from prophet import Prophet

        daily_vol = an.daily_volume(df)
        prophet_df = daily_vol.rename(columns={"date":"ds","call_count":"y"})
        prophet_df["ds"] = pd.to_datetime(prophet_df["ds"])

        with st.spinner("Training forecasting model..."):
            m = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False,
                changepoint_prior_scale=0.1,
                seasonality_prior_scale=10,
                interval_width=0.90,
            )
            m.fit(prophet_df)
            future   = m.make_future_dataframe(periods=forecast_days)
            forecast = m.predict(future)

        st.success(f"✅ Model trained on {len(prophet_df)} days | Forecasting {forecast_days} days ahead")

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=prophet_df["ds"], y=prophet_df["y"],
                                 mode="markers", name="Historical",
                                 marker=dict(color=BLUE, size=5, opacity=0.7)))
        fig.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat"],
                                 mode="lines", name="Forecast",
                                 line=dict(color=RED, width=2)))
        fig.add_trace(go.Scatter(
            x=pd.concat([forecast["ds"], forecast["ds"][::-1]]),
            y=pd.concat([forecast["yhat_upper"], forecast["yhat_lower"][::-1]]),
            fill="toself", fillcolor="rgba(255,100,100,0.15)",
            line=dict(color="rgba(255,100,100,0)"),
            name="90% Confidence Interval"))
        fig.update_layout(title="Call Volume Forecast", height=480,
                          xaxis_title="Date", yaxis_title="Call Volume",
                          hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            comp_fig = m.plot_components(forecast)
            st.pyplot(comp_fig, use_container_width=True)

        with c2:
            future_only = forecast[forecast["ds"] > prophet_df["ds"].max()]
            st.markdown("#### 📅 Forecast Summary")
            summary = future_only[["ds","yhat","yhat_lower","yhat_upper"]].copy()
            summary.columns = ["Date","Predicted Calls","Lower Bound","Upper Bound"]
            summary["Date"] = summary["Date"].dt.strftime("%Y-%m-%d")
            for c in ["Predicted Calls","Lower Bound","Upper Bound"]:
                summary[c] = summary[c].round(0).astype(int)
            st.dataframe(summary.set_index("Date"), use_container_width=True, height=400)

    except ImportError:
        st.warning("⚠️ Prophet is not installed. Showing simple moving average forecast instead.")

        daily_vol = an.daily_volume(df)
        daily_vol["date"] = pd.to_datetime(daily_vol["date"])
        daily_vol = daily_vol.sort_values("date")
        ma7  = daily_vol["call_count"].rolling(7).mean()
        ma30 = daily_vol["call_count"].rolling(30).mean()

        # Simple linear extrapolation
        from numpy.polynomial import polynomial as P
        x = np.arange(len(daily_vol))
        coef = np.polyfit(x, daily_vol["call_count"], 1)
        last_date = daily_vol["date"].iloc[-1]
        future_dates = pd.date_range(last_date + pd.Timedelta("1D"), periods=forecast_days)
        x_fut = np.arange(len(daily_vol), len(daily_vol)+forecast_days)
        y_fut = np.polyval(coef, x_fut)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=daily_vol["date"], y=daily_vol["call_count"],
                                 mode="lines", name="Actual", line=dict(color=BLUE, width=1.5)))
        fig.add_trace(go.Scatter(x=daily_vol["date"], y=ma7,
                                 mode="lines", name="7-day MA", line=dict(color=ORANGE, width=2)))
        fig.add_trace(go.Scatter(x=daily_vol["date"], y=ma30,
                                 mode="lines", name="30-day MA", line=dict(color=GREEN, width=2)))
        fig.add_trace(go.Scatter(x=future_dates, y=y_fut,
                                 mode="lines", name="Trend Forecast",
                                 line=dict(color=RED, width=2, dash="dash")))
        fig.update_layout(title="Call Volume Trend & Forecast", height=480,
                          xaxis_title="Date", yaxis_title="Call Volume")
        st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 8 – RAW DATA
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[7]:
    st.markdown('<div class="section-header">📄 Raw Data Explorer</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([3,1])
    with col2:
        csv = df.to_csv(index=False)
        st.download_button("⬇️ Download CSV", data=csv,
                           file_name="call_center_data.csv", mime="text/csv",
                           type="primary")

    search = st.text_input("🔍 Search agent or call reason", "")
    display_df = df.copy()
    if search:
        mask = (display_df["agent_id"].str.contains(search, case=False, na=False) |
                display_df["call_reason"].str.contains(search, case=False, na=False))
        display_df = display_df[mask]

    st.dataframe(
        display_df.sort_values("timestamp", ascending=False)
          .drop(columns=["date"], errors="ignore"),
        use_container_width=True, height=520
    )
    st.caption(f"Showing {len(display_df):,} of {len(df):,} records")

# ── footer ─────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center><small>📞 Call Center Analytics & Predictive Intelligence System &nbsp;|&nbsp; "
    "Built with Python · Streamlit · Plotly · Prophet</small></center>",
    unsafe_allow_html=True
)
