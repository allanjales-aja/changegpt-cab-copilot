import streamlit as st
import uuid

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
from config.settings import (
    CURRENT_PROVIDER,
    MODEL_NAME,
    MODEL_PROVIDER,
    PUTER_MODEL
)
from services.history_analysis_service import (
    calculate_metrics
)
from services.benchmark_service import (
    execute_benchmark,
    evaluate_scenario,
    load_scenarios
)
from services.benchmark_history_service import (
    save_benchmark_results
)
from services.framework_validation_service import (
    validate_framework
)
from services.retrieval_service import (
    retrieve_knowledge
)
from services.risk_service import (
    prepare_change_analysis
)
from services.puter_component_service import (
    render_puter_component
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

if MODEL_PROVIDER == "puter":
    auth_result = render_puter_component(
        "",
        "",
        "puter-auth-check",
        action="auth"
    )
    if isinstance(auth_result, dict):
        st.session_state["puter_signed_in"] = auth_result.get(
            "signed_in",
            False
        )

st.subheader(
    "Assessment Engine Benchmark"
)

if MODEL_PROVIDER == "puter":
    st.caption(
        "Puter.js generates benchmark responses in the browser; "
        "knowledge retrieval still uses the configured Gemini embeddings."
    )

if st.button(
    "Run Benchmark",
    disabled=st.session_state.get("puter_benchmark_running", False)
):
    if MODEL_PROVIDER == "puter":
        if not st.session_state.get("puter_signed_in", False):
            st.warning("Sign in to Puter.js before running the benchmark.")
        else:
            scenarios = load_scenarios()
            if not scenarios:
                st.warning("No benchmark scenarios were found.")
            else:
                st.session_state["puter_benchmark_scenarios"] = scenarios
                st.session_state["puter_benchmark_results"] = []
                st.session_state["puter_benchmark_index"] = 0
                st.session_state["puter_benchmark_prompt"] = None
                st.session_state["puter_benchmark_request_id"] = uuid.uuid4().hex
                st.session_state["puter_benchmark_running"] = True
                st.session_state["puter_benchmark_error"] = None
                st.session_state.pop("benchmark_results", None)
                st.rerun()
    else:
        with st.spinner("Running benchmark..."):
            results = execute_benchmark()
            save_benchmark_results(results)
        st.session_state["benchmark_results"] = results

if (
    MODEL_PROVIDER == "puter"
    and st.session_state.get("puter_benchmark_running", False)
):
    scenarios = st.session_state["puter_benchmark_scenarios"]
    index = st.session_state["puter_benchmark_index"]
    results = st.session_state["puter_benchmark_results"]
    scenario = scenarios[index]

    if st.session_state["puter_benchmark_prompt"] is None:
        prompt, _ = prepare_change_analysis(
            scenario["title"],
            scenario["description"],
            scenario["system"],
            scenario["environment"],
            scenario["downtime"],
            scenario["rollback"]
        )
        st.session_state["puter_benchmark_prompt"] = prompt

    st.progress(
        index / len(scenarios),
        text=f"Benchmark scenario {index + 1} of {len(scenarios)}"
    )
    benchmark_response = render_puter_component(
        st.session_state["puter_benchmark_prompt"],
        PUTER_MODEL,
        st.session_state["puter_benchmark_request_id"]
    )

    if isinstance(benchmark_response, dict):
        if benchmark_response.get("error"):
            st.session_state["puter_benchmark_running"] = False
            st.session_state["puter_benchmark_error"] = benchmark_response["error"]
        else:
            results.append(
                evaluate_scenario(
                    scenario,
                    benchmark_response["text"],
                    provider="puter",
                    model=PUTER_MODEL
                )
            )
            st.session_state["puter_benchmark_index"] = index + 1
            st.session_state["puter_benchmark_prompt"] = None
            if index + 1 == len(scenarios):
                save_benchmark_results(results)
                st.session_state["puter_benchmark_running"] = False
                st.session_state["benchmark_results"] = results
            else:
                st.session_state["puter_benchmark_request_id"] = uuid.uuid4().hex
            st.rerun()

if st.session_state.get("puter_benchmark_error"):
    st.error(
        f"Puter.js benchmark failed: {st.session_state['puter_benchmark_error']}"
    )
    if st.button("Retry failed benchmark scenario"):
        st.session_state["puter_benchmark_error"] = None
        st.session_state["puter_benchmark_request_id"] = uuid.uuid4().hex
        st.session_state["puter_benchmark_running"] = True
        st.rerun()

results_to_display = st.session_state.get("benchmark_results")
if results_to_display:
    passed = sum(
        result["benchmark_pass"]
        for result in results_to_display
    )
    total = len(results_to_display)
    framework_passed = sum(
        result.get("framework_pass", False)
        for result in results_to_display
    )
    success_rate = passed / total * 100

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Passed", passed)
    with col2:
        st.metric("Total", total)
    with col3:
        st.metric("Success Rate", f"{success_rate:.0f}%")
    with col4:
        st.metric("Framework", framework_passed)

    st.dataframe(results_to_display)
    st.success("Benchmark completed.")
    st.info("Benchmark results saved.")

st.subheader("RFC Assessment")

st.caption(
    f"Provider: {CURRENT_PROVIDER} | Model: {MODEL_NAME}"
)

if MODEL_PROVIDER == "puter":
    st.info(
        "Puter.js runs in your browser. The AI request will use your "
        "Puter account and usage allowance."
    )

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

def display_assessment(result, title, description, system, environment, downtime, rollback, knowledge):
    with st.expander(
        "Knowledge Retrieved"
    ):
        st.text_area(
            "Knowledge Retrieved",
            knowledge,
            height=300,
            label_visibility="collapsed"
        )

    st.success("Analysis Completed")

    with st.expander(
        "Retrieved Knowledge",
        expanded=False
    ):
        st.write(
            f"Retrieved Characters: {len(knowledge)}"
        )
        st.text(knowledge)

    st.markdown(result)

    parsed = parse_assessment(result)

    validation_report = validate_framework(
        result,
        parsed,
        environment,
        rollback
    )

    with st.expander(
        "Framework Validation"
    ):
        st.json(validation_report)

    record = {
        "timestamp": datetime.now().isoformat(),
        "title": title,
        "description": description,
        "system": system,
        "environment": environment,
        "downtime": downtime,
        "rollback": rollback,
        "provider": CURRENT_PROVIDER,
        "model": MODEL_NAME,
        "risk_score": parsed["risk_score"],
        "risk_level": parsed["risk_level"],
        "business_impact": parsed["business_impact"],
        "cab_opinion": parsed["cab_opinion"],
        "assessment": result
    }

    save_assessment(record)

    st.info("Assessment saved successfully.")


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

    if MODEL_PROVIDER == "puter":
        prompt, knowledge = prepare_change_analysis(
            title,
            description,
            system,
            environment,
            downtime,
            rollback
        )
        st.session_state["puter_prompt"] = prompt
        st.session_state["puter_knowledge"] = knowledge
        st.session_state["puter_request_id"] = uuid.uuid4().hex
        st.session_state["puter_assessment_pending"] = True
        st.rerun()
    else:
        with st.spinner("Analyzing change..."):
            result = analyze_change(
                title,
                description,
                system,
                environment,
                downtime,
                rollback
            )

        knowledge = retrieve_knowledge(
            title,
            description,
            system,
            environment,
            downtime,
            rollback
        )
        display_assessment(
            result,
            title,
            description,
            system,
            environment,
            downtime,
            rollback,
            knowledge
        )

if (
    MODEL_PROVIDER == "puter"
    and st.session_state.get("puter_assessment_pending", False)
):
    puter_result = render_puter_component(
        st.session_state["puter_prompt"],
        PUTER_MODEL,
        st.session_state["puter_request_id"]
    )

    if isinstance(puter_result, dict):
        st.session_state["puter_assessment_pending"] = False

        if puter_result.get("error"):
            st.error(
                f"Puter.js error: {puter_result['error']}"
            )
        else:
            display_assessment(
                puter_result["text"],
                title,
                description,
                system,
                environment,
                downtime,
                rollback,
                st.session_state["puter_knowledge"]
            )