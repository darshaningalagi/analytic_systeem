import pandas as pd
import numpy as np

# ── helpers ──────────────────────────────────────────────────────────────────

def safe_div(a, b, default=0):
    return a / b if b else default

# ── KPI summary ──────────────────────────────────────────────────────────────

def compute_kpis(df):
    total     = len(df)
    abandoned = df["abandoned"].sum()
    resolved  = df["resolved"].sum()

    aht_sec = df[df["abandoned"] == 0]["handle_time_sec"].mean()
    awt_sec = df["wait_time_sec"].mean()

    csat_df  = df[df["csat_score"].notna()]
    csat_avg = csat_df["csat_score"].mean() if len(csat_df) else 0

    fcr_rate = safe_div(df["first_call_resolution"].sum(), total) * 100
    sl_calls = df[df["wait_time_sec"] <= 20].shape[0]          # answered in ≤20 s
    sl_pct   = safe_div(sl_calls, total - abandoned) * 100

    total_cost = df["call_cost_usd"].sum()

    return {
        "Total Calls":            total,
        "Abandoned Calls":        int(abandoned),
        "Abandonment Rate (%)":   round(safe_div(abandoned, total) * 100, 2),
        "Resolved Calls":         int(resolved),
        "Resolution Rate (%)":    round(safe_div(resolved, total - abandoned) * 100, 2),
        "Avg Handle Time (min)":  round(aht_sec / 60, 2),
        "Avg Wait Time (sec)":    round(awt_sec, 1),
        "Service Level (%)":      round(sl_pct, 2),
        "FCR Rate (%)":           round(fcr_rate, 2),
        "CSAT Score (avg)":       round(csat_avg, 2),
        "Total Cost (USD)":       round(total_cost, 2),
        "Cost per Call (USD)":    round(safe_div(total_cost, total), 2),
    }

# ── call volume by hour ───────────────────────────────────────────────────────

def hourly_volume(df):
    return df.groupby("hour").size().reset_index(name="call_count")

# ── call volume by day of week ────────────────────────────────────────────────

def dow_volume(df):
    order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    v = df.groupby("day_of_week").size().reset_index(name="call_count")
    v["day_of_week"] = pd.Categorical(v["day_of_week"], categories=order, ordered=True)
    return v.sort_values("day_of_week")

# ── daily volume (for forecasting) ───────────────────────────────────────────

def daily_volume(df):
    return df.groupby("date").size().reset_index(name="call_count")

# ── monthly volume ────────────────────────────────────────────────────────────

def monthly_volume(df):
    order = ["January","February","March","April","May","June",
             "July","August","September","October","November","December"]
    v = df.groupby("month").size().reset_index(name="call_count")
    v["month"] = pd.Categorical(v["month"], categories=order, ordered=True)
    return v.sort_values("month")

# ── AHT by channel ────────────────────────────────────────────────────────────

def aht_by_channel(df):
    d = df[df["abandoned"] == 0]
    return (
        d.groupby("channel")["handle_time_sec"]
         .mean()
         .reset_index()
         .rename(columns={"handle_time_sec": "avg_handle_time_sec"})
         .assign(avg_handle_time_min=lambda x: round(x["avg_handle_time_sec"] / 60, 2))
    )

# ── call reason distribution ──────────────────────────────────────────────────

def reason_distribution(df):
    return df.groupby("call_reason").size().reset_index(name="count").sort_values("count", ascending=False)

# ── agent performance ─────────────────────────────────────────────────────────

def agent_performance(df):
    answered = df[df["abandoned"] == 0]
    grp = answered.groupby("agent_id")
    perf = pd.DataFrame({
        "total_calls":     df.groupby("agent_id").size(),
        "handled_calls":   grp.size(),
        "avg_handle_min":  grp["handle_time_sec"].mean().div(60).round(2),
        "avg_wait_sec":    df.groupby("agent_id")["wait_time_sec"].mean().round(1),
        "resolved":        grp["resolved"].sum(),
        "fcr_count":       grp["first_call_resolution"].sum(),
        "avg_csat":        grp["csat_score"].mean().round(2),
        "total_cost":      grp["call_cost_usd"].sum().round(2),
    }).reset_index()
    perf["resolution_rate"] = (perf["resolved"] / perf["handled_calls"] * 100).round(2)
    perf["fcr_rate"]        = (perf["fcr_count"] / perf["handled_calls"] * 100).round(2)
    return perf.fillna(0)

# ── sentiment distribution ────────────────────────────────────────────────────

def sentiment_dist(df):
    return df.groupby("sentiment").size().reset_index(name="count")

# ── outcome distribution ──────────────────────────────────────────────────────

def outcome_dist(df):
    return df.groupby("outcome").size().reset_index(name="count").sort_values("count", ascending=False)

# ── wait time buckets ─────────────────────────────────────────────────────────

def wait_time_buckets(df):
    bins   = [0, 30, 60, 120, 180, 300, float("inf")]
    labels = ["0-30s","31-60s","1-2min","2-3min","3-5min","5min+"]
    df2 = df.copy()
    df2["wait_bucket"] = pd.cut(df2["wait_time_sec"], bins=bins, labels=labels, right=False)
    return df2.groupby("wait_bucket", observed=True).size().reset_index(name="count")

# ── channel mix ───────────────────────────────────────────────────────────────

def channel_mix(df):
    return df.groupby("channel").size().reset_index(name="count")

# ── cost by call reason ───────────────────────────────────────────────────────

def cost_by_reason(df):
    return (
        df.groupby("call_reason")["call_cost_usd"]
          .agg(["mean","sum"])
          .reset_index()
          .rename(columns={"mean":"avg_cost","sum":"total_cost"})
          .sort_values("total_cost", ascending=False)
    )
