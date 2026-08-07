import streamlit as st
import pandas as pd


def render(backend):
    st.header("💳 Credit Risk Agent")
    st.caption("Agent Bricks + ML model + ai_forecast()")

    sub1, sub2 = st.tabs(["Loan Applications", "Score an Applicant"])

    with sub1:
        st.subheader("Pending Applications")
        apps = backend.get_loan_applications()
        st.dataframe(pd.DataFrame(apps), use_container_width=True, hide_index=True)

    with sub2:
        st.subheader("Credit Score, Default Risk & Explainability")
        with st.form("credit_form"):
            income = st.number_input("Annual income ($)", min_value=0, value=75000)
            loan_amount = st.number_input("Loan amount ($)", min_value=0, value=25000)
            debt = st.number_input("Existing debt ($)", min_value=0, value=5000)
            years_employed = st.number_input("Years employed", min_value=0.0, value=4.0)
            submitted = st.form_submit_button("Evaluate applicant")

        if submitted:
            applicant = {
                "annual_income": income,
                "loan_amount": loan_amount,
                "existing_debt": debt,
                "employment_years": years_employed,
            }
            score = backend.calculate_credit_score(applicant)
            default_pred = backend.predict_default_probability(applicant)
            shap = backend.get_shap_explanation("current")

            c1, c2 = st.columns(2)
            c1.metric("Credit score", score["credit_score"], score["band"])
            c2.metric("Default probability", f"{default_pred['probability']*100:.1f}%")

            st.subheader("Explainable AI — Feature Contributions (SHAP)")
            shap_df = pd.DataFrame({
                "feature": shap["feature_names"],
                "shap_value": shap["shap_values"],
            }).sort_values("shap_value")
            st.bar_chart(shap_df.set_index("feature"))
