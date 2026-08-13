import streamlit as st


def render(backend):
    st.header("🔍 Compliance Agent")
    st.caption("Agent Bricks + ai_extract() + ai_classify()")

    sub1, sub2, sub3, sub4 = st.tabs(["AML Screening", "KYC Verification", "Watchlist Check", "SAR Generation"])

    with sub1:
        st.subheader("AML Transaction Screening")
        amount = st.number_input("Transaction amount ($)", min_value=0.0, value=9500.0)
        country = st.text_input("Origin country", value="Unknown")
        if st.button("Screen transaction"):
            result = backend.screen_aml_transaction({"amount": amount, "country": country})
            flagged = result.get("flagged", False)
            if flagged:
                st.error("⚠️ Flagged for review")
            else:
                st.success("✅ No issues found")
            risk_factors = result.get("risk_factors", []) or []
            st.write("Risk factors:", ", ".join(risk_factors))

    with sub2:
        st.subheader("KYC Document Verification")
        uploaded = st.file_uploader("Upload ID document (stub — not actually parsed)")
        if st.button("Verify document"):
            result = backend.verify_kyc_document({"file": uploaded})
            st.json(result.get("extracted_fields", {}))
            st.write("Status:", result.get("verification_status", "unknown"))

    with sub3:
        st.subheader("Watchlist Check")
        name = st.text_input("Full name to check")
        if st.button("Check watchlist") and name:
            result = backend.check_watchlist(name)
            if result.get("match_found", False):
                st.error("Match found")
            else:
                st.success("No match found")

    with sub4:
        st.subheader("Generate SAR (Suspicious Activity Report)")
        case_id = st.text_input("Case ID", value="CASE-001")
        if st.button("Generate report"):
            report = backend.generate_sar_report(case_id)
            st.write(report.get("report_summary", "(no summary)"))
            st.caption(f"Status: {report.get('status', 'unknown')}")
