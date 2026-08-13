import streamlit as st
import pandas as pd


def render(backend):
    st.header("🏠 Agent Orchestrator")
    st.caption("Central dashboard for routing to and monitoring all agents.")

    agents = backend.get_agent_registry()

    cols = st.columns(3)
    for i, agent in enumerate(agents):
        with cols[i % 3]:
            status_emoji = "🟢" if agent["status"] == "online" else "🟡"
            with st.container():
                st.markdown(f"**{status_emoji} {agent['name']}**")
                st.caption(agent["description"])
                st.text(f"Status: {agent['status']}")

    st.markdown("---")
    st.subheader("Select an agent to interact with")
    selected = st.selectbox("Agent", [a["name"] for a in agents], key="orchestrator_agent")
    if st.button("Go to agent"):
        st.info(f"[stub] Would route to: {selected}. Use the tabs above to open it directly for now.")

    st.markdown("---")
    st.subheader("Recent Agent Interactions")
    interactions = backend.get_recent_interactions(limit=10)
    st.dataframe(pd.DataFrame(interactions), use_container_width=True)