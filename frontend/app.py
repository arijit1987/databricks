import streamlit as st
from config import BACKEND_MODE

# Stage A: stub_backend (offline, mock data)
# Stage B: switch to live_backend once Databricks access/quota is available
if BACKEND_MODE == "live":
    from backend import live_backend as backend
else:
    from backend import stub_backend as backend

from tabs import (
    tab0_databricks_status,
    tab1_orchestrator,
    tab2_fraud_detection,
    tab3_credit_risk,
    tab4_customer_service,
    tab5_investment_advisory,
    tab6_compliance,
    tab7_genie_analytics,
    tab8_performance_monitor,
)

st.set_page_config(page_title="AI Finance Platform", page_icon="🏦", layout="wide")

st.sidebar.title("🏦 AI Finance Platform")
st.sidebar.caption(f"Backend mode: `{BACKEND_MODE}`")
st.sidebar.markdown("---")
st.sidebar.markdown(
    "Multi-agent dashboard for fraud, credit, customer service, "
    "investment advisory, compliance, and analytics."
)

tab_labels = [
    "🏠 Orchestrator",
    "🚨 Fraud Detection",
    "💳 Credit Risk",
    "💬 Customer Service",
    "📈 Investment Advisory",
    "🔍 Compliance",
    "🧠 Genie Analytics",
    "📊 Performance Monitor",
    "🔎 Databricks Status",
]

tabs = st.tabs(tab_labels)

with tabs[0]:
    tab1_orchestrator.render(backend)
with tabs[1]:
    tab2_fraud_detection.render(backend)
with tabs[2]:
    tab3_credit_risk.render(backend)
with tabs[3]:
    tab4_customer_service.render(backend)
with tabs[4]:
    tab5_investment_advisory.render(backend)
with tabs[5]:
    tab6_compliance.render(backend)
with tabs[6]:
    tab7_genie_analytics.render(backend)
with tabs[7]:
    tab8_performance_monitor.render(backend)
with tabs[8]:
    tab0_databricks_status.render(backend)
