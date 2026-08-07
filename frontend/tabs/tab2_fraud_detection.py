import streamlit as st
import pandas as pd


def render(backend):
    st.header("🚨 Fraud Detection Agent")
    st.caption("Agent Bricks + ML model + AI functions")

    sub1, sub2, sub3 = st.tabs(["Live Monitoring", "Alerts & Investigation", "Score a Transaction"])

    with sub1:
        st.subheader("Real-time Transaction Feed")
        txns = backend.get_live_transactions(limit=20)
        st.dataframe(pd.DataFrame(txns), use_container_width=True, hide_index=True)

    with sub2:
        st.subheader("Active Fraud Alerts")
        alerts = backend.get_fraud_alerts()
        for alert in alerts:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                c1.markdown(f"**{alert['transaction_id']}** — {alert['merchant']} — ${alert['amount']:,.2f}")
                c2.metric("Risk score", alert["risk_score"])
                if c3.button("Investigate", key=f"inv_{alert['transaction_id']}"):
                    result = backend.investigate_transaction(alert["transaction_id"])
                    st.warning(result["narrative"])
                    st.caption(f"Recommended action: {result['recommended_action']}")

    with sub3:
        st.subheader("Manual Anomaly Check")
        with st.form("score_txn_form"):
            amount = st.number_input("Amount ($)", min_value=0.0, value=250.0)
            location = st.text_input("Location", value="New York, US")
            channel = st.selectbox("Channel", ["card_present", "online", "wire", "atm"])
            submitted = st.form_submit_button("Score transaction")
        if submitted:
            result = backend.score_transaction_fraud(
                {"amount": amount, "location": location, "channel": channel}
            )
            st.metric("Risk score", result["risk_score"])
            if result["is_anomaly"]:
                st.error("⚠️ Flagged as anomaly")
            else:
                st.success("✅ Looks normal")
            st.write("Reasons:", ", ".join(result["reasons"]))
            st.caption(f"Model: {result['model_version']}")
