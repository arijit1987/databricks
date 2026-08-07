import streamlit as st
import pandas as pd


def render(backend):
    st.header("📊 Agent Performance Monitor")
    st.caption("Response times, accuracy, cost tracking (ready for AI Gateway)")

    metrics = backend.get_agent_metrics()
    df = pd.DataFrame(metrics)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total calls today", int(df["calls_today"].sum()))
    c2.metric("Avg accuracy", f"{df['accuracy'].mean()*100:.1f}%")
    c3.metric("Avg cost/call", f"${df['cost_per_call'].mean():.4f}")

    st.subheader("Per-Agent Metrics")
    st.dataframe(df, width="stretch", hide_index=True)

    st.subheader("Response Time Trend")
    selected_agent = st.selectbox("Agent", df["name"].tolist(), key="performance_agent")
    series = backend.get_response_time_series(selected_agent)
    series_df = pd.DataFrame(series)
    st.line_chart(series_df.set_index("hour"))
