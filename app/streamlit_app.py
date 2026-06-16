import streamlit as st
from src.pipeline import run_blog_pipeline

st.set_page_config(page_title="AI Blog Writer Agent", page_icon="✍️")

st.title("✍️ AI Blog Writer Agent")
st.caption("Multi-agent pipeline: planner, researcher, writer, and critic, orchestrated with LangGraph and CrewAI.")

topic = st.text_input("Blog topic")
max_revisions = st.sidebar.slider("Max revision loops", min_value=0, max_value=5, value=2)

if st.button("Generate blog post") and topic:
    with st.spinner("Planning, researching, writing, and reviewing..."):
        final_state = None
        try:
            final_state = run_blog_pipeline(topic, max_revisions=max_revisions)
        except Exception as exc:
            st.error(f"Something went wrong: {exc}")

    if final_state:
        with st.expander("Outline"):
            for section in final_state["outline"]:
                st.markdown(f"**{section['heading']}**")
                for point in section.get("key_points", []):
                    st.markdown(f"- {point}")

        st.subheader("Revisions")
        status = "approved" if final_state["is_approved"] else "max revisions reached"
        st.write(f"{final_state['revision_count']} draft(s) generated, {status}.")

        st.subheader("Final Post")
        st.markdown(final_state["final_post"])
