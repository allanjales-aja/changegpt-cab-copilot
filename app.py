import streamlit as st

from services.risk_service import (
    analyze_change
)
from services.history_service import (
    save_assessment
)
from services.parser_service import (
    parse_assessment
)
from datetime import datetime
from config.settings import MODEL_NAME
from services.history_analysis_service import (
    calculate_metrics
)
from services.benchmark_service import (
    execute_benchmark
)

st.set_page_config(
    page_title="ChangeGPT CAB Copilot",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ ChangeGPT CAB Copilot")

metrics = calculate_metrics()

st.subheader(
    "Historical Analysis"
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total RFCs",
        metrics["total"]
    )

with col2:
    st.metric(
        "Average Score",
        metrics["average_score"]
    )

with col3:
    st.metric(
        "Critical RFCs",
        metrics["critical"]
    )

with col4:
    st.metric(
        "Production RFCs",
        metrics["production"]
    )

st.subheader(
    "Assessment Benchmark"
)

if st.button(
    "Run Benchmark"
):

    with st.spinner(
        "Running benchmark..."
    ):

        results = execute_benchmark()

    st.success(
        "Benchmark completed."
    )

    st.dataframe(results)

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
    
    parsed = parse_assessment(
    result
    )
    
    record = {
    "timestamp": datetime.now().isoformat(),
    "title": title,
    "description": description,
    "system": system,
    "environment": environment,
    "downtime": downtime,
    "rollback": rollback,
    "provider": "gemini",
    "model": MODEL_NAME,
    "risk_score":
        parsed["risk_score"],

    "risk_level":
        parsed["risk_level"],

    "business_impact":
        parsed["business_impact"],

    "cab_opinion":
        parsed["cab_opinion"],

    "assessment": result
    }

    save_assessment(record)
    
    st.info(
    "Assessment saved successfully."
    )