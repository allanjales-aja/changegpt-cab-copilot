import streamlit as st

from services.risk_service import (
    analyze_change
)
from services.history_service import (
    save_assessment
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

environment = st.selectbox(
    "Environment",
    [
        "Production",
        "UAT",
        "QA",
        "Development"
    ]
)

downtime = st.text_input(
    "Expected Downtime"
)

rollback = st.selectbox(
    "Rollback Available?",
    ["Yes", "No"]
)

if st.button("Analyze Change"):

    errors = []

    if not title:
        errors.append("Change Title is required")

    if not description:
        errors.append("Change Description is required")

    if not system:
        errors.append("Affected System is required")

    if not downtime:
        errors.append("Expected Downtime is required")

    if errors:
        for error in errors:
            st.warning(error)

        st.stop()

    with st.spinner("Analyzing change..."):

        result = analyze_change(
            title,
            description,
            system,
            environment,
            downtime,
            rollback
        )

    st.success("Analysis Completed")
    
    st.markdown(result)
    
    record = {
    "title": title,
    "description": description,
    "system": system,
    "environment": environment,
    "downtime": downtime,
    "rollback": rollback,
    "provider": "gemini",
    "assessment": result
    }

    save_assessment(record)
    
    st.info(
    "Assessment saved successfully."
    )