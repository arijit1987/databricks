import streamlit as st
import pandas as pd


def render(backend):
    st.header("📈 Investment Advisory Agent")
    st.caption("Agent Bricks + ai_analyze_sentiment()")

    account_id = st.text_input("Account ID", value="ACC1234", key="inv_account")

    if st.button("Load portfolio"):
        portfolio = backend.get_portfolio(account_id)
        risk = backend.analyze_portfolio_risk(account_id)
        rebalance = backend.get_rebalancing_recommendation(account_id)

        st.metric("Total portfolio value", f"${portfolio['total_value']:,.2f}")

        holdings_df = pd.DataFrame(portfolio["holdings"])
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Holdings")
            st.dataframe(holdings_df, use_container_width=True, hide_index=True)
        with c2:
            st.subheader("Allocation")
            st.bar_chart(holdings_df.set_index("ticker")["allocation_pct"])

        st.subheader("Risk Assessment")
        c1, c2, c3 = st.columns(3)
        c1.metric("Risk level", risk["risk_level"])
        c2.metric("Volatility score", risk["volatility_score"])
        c3.metric("Diversification score", risk["diversification_score"])

        st.subheader("Rebalancing Recommendation")
        st.info(rebalance["recommendation"])
        st.dataframe(pd.DataFrame(rebalance["suggested_trades"]), use_container_width=True, hide_index=True)

        st.subheader("Market Sentiment")
        tickers = [h["ticker"] for h in portfolio["holdings"]]
        sentiment = backend.get_market_sentiment(tickers)
        sentiment_df = pd.DataFrame(sentiment).T.reset_index().rename(columns={"index": "ticker"})
        st.dataframe(sentiment_df, use_container_width=True, hide_index=True)
