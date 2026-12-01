import streamlit as st

from services.risk_service import (
    analyze_change
)

st.set_page_config(
    page_title="ChangeGPT CAB Copilot",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ChangeGPT CAB Copilot")

st.subheader("RFC Assessment")

title = st.text_input("Change Title")

description = st.text_area("Change Description")

system = st.text_input("Affected System")

rollback = st.selectbox(
    "Rollback Available?",
    ["Yes", "No"]
)

if st.button("Analyze Change"):

    with st.spinner("Analyzing change..."):

        result = analyze_change(
            title,
            description,
            system,
            rollback
        )

    st.success("Analysis Completed")
    
    st.markdown(result)